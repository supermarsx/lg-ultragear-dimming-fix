#Requires -Version 5.1
[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$dist = Join-Path (Split-Path $PSScriptRoot -Parent) 'dist'
$msi = Join-Path $dist 'lg-ultragear-dimming-fix.msi'
$installedDir = Join-Path $env:ProgramFiles 'LG UltraGear Dimming Fix'
$exe = Join-Path $installedDir 'lg-ultragear-dimming-fix.exe'
$shortcut = Join-Path ([Environment]::GetFolderPath('CommonPrograms')) 'LG UltraGear Dimming Fix.lnk'
$state = Join-Path $env:ProgramData 'LG-UltraGear-Monitor'
$service = 'lg-ultragear-color-svc'
$logDir = Join-Path ([IO.Path]::GetTempPath()) ('lg-msi-smoke-' + [Guid]::NewGuid().ToString('N'))
$msiexec = Join-Path $env:SystemRoot 'System32\msiexec.exe'
$log = Join-Path $logDir 'install.log'
$uninstallLog = Join-Path $logDir 'uninstall.log'

# This smoke test is for a disposable Windows CI runner, not a user's machine.
if ($env:GITHUB_ACTIONS -cne 'true' -or
    (Test-Path -LiteralPath $installedDir) -or (Test-Path -LiteralPath $shortcut) -or
    (Test-Path -LiteralPath $state) -or (Get-Service -Name $service -ErrorAction SilentlyContinue)) {
    throw 'Refusing to run the MSI smoke test outside clean GitHub Actions.'
}
& "$PSScriptRoot/checksums.ps1" -Verify
New-Item -Path $logDir -ItemType Directory | Out-Null
function Do-Msi([string]$Operation, [string]$LogFile) {
    $arguments = '{0} "{1}" /qn /norestart /l*v "{2}"' -f $Operation, $msi, $LogFile
    $proc = Start-Process -FilePath $msiexec -ArgumentList $arguments -Wait -PassThru
    if ($proc.ExitCode -ne 0) {
        if (Test-Path -LiteralPath $LogFile) { Get-Content -LiteralPath $LogFile -Tail 70 | Write-Host }
        throw "Windows Installer $Operation failed with exit code $($proc.ExitCode)."
    }
}
function Assert-NoDisplayChanges {
    if ((Test-Path -LiteralPath $state) -or (Get-Service -Name $service -ErrorAction SilentlyContinue)) {
        throw 'The MSI must not create application state or install the reapply service.'
    }
}
try {
    Do-Msi '/i' $log
    if (-not (Test-Path -LiteralPath $exe -PathType Leaf) -or -not (Test-Path -LiteralPath $shortcut -PathType Leaf)) {
        throw 'Expected executable or Start Menu shortcut is missing.'
    }
    $sourceHash = (Get-FileHash -LiteralPath (Join-Path $dist 'lg-ultragear-dimming-fix.exe')).Hash
    if ((Get-FileHash -LiteralPath $exe).Hash -cne $sourceHash) {
        throw 'Installed EXE differs from the release EXE.'
    }
    $wsh = New-Object -ComObject WScript.Shell
    if ($wsh.CreateShortcut($shortcut).TargetPath -ine $exe) {
        throw 'Start Menu shortcut does not launch the installed EXE.'
    }
    $actual = (& $exe --version | Out-String).Trim()
    $version = (Get-Content -LiteralPath (Join-Path $dist 'VERSION') -Raw).Trim()
    if ($LASTEXITCODE -ne 0 -or $actual -cne "lg-ultragear-dimming-fix 0.0.$version") {
        throw "Installed EXE reports unexpected version: $actual"
    }
    Assert-NoDisplayChanges
} finally {
    if (Test-Path -LiteralPath $exe) { Do-Msi '/x' $uninstallLog }
}
if ((Test-Path -LiteralPath $exe) -or (Test-Path -LiteralPath $shortcut)) {
    throw 'MSI uninstall left the installed executable or Start Menu shortcut.'
}
Assert-NoDisplayChanges
Remove-Item -LiteralPath $logDir -Recurse -Force
Write-Host '[msi] Verified install, matching standalone EXE, shortcut, and cleanup.'
