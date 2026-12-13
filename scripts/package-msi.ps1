#Requires -Version 5.1
[CmdletBinding()]
param([string]$Wix = 'wix')

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$dist = Join-Path $root 'dist'
$exe = Join-Path $dist 'lg-ultragear-dimming-fix.exe'
if (-not (Test-Path -LiteralPath $exe -PathType Leaf)) {
    throw 'Build and stage the release EXE before packaging the MSI.'
}
$version = (Get-Content -LiteralPath (Join-Path $dist 'VERSION') -Raw).Trim()
if ($version -notmatch '^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$') {
    throw "Unsupported MSI version: $version"
}
$parts = @($version.Split('.') | ForEach-Object { [uint32]$_ })
# YY.0.N preserves ordering while keeping N in MSI's wider build field.
if ($parts[0] -gt 255 -or $parts[1] -gt 65535) {
    throw "MSI version components exceed Windows Installer limits: $version"
}
$msiVersion = '{0}.0.{1}' -f $parts[0], $parts[1]
$msi = Join-Path $dist 'lg-ultragear-dimming-fix.msi'
$tool = Get-Command $Wix -CommandType Application -ErrorAction Stop
$arguments = @('build', 'installer\lg-ultragear-dimming-fix.wxs', '-arch', 'x64',
    '-d', "MsiVersion=$msiVersion", '-d', "PayloadDir=$dist", '-out', $msi)
Push-Location $root
try {
    & $tool.Source @arguments
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $msi -PathType Leaf)) {
        throw "WiX did not produce the MSI (exit $LASTEXITCODE)."
    }
} finally {
    Pop-Location
}
