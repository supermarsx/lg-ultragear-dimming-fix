#Requires -Version 5.1
[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidatePattern('^[0-9]+\.0\.[0-9]+$')][string]$Version,
    [Parameter(Mandatory)][ValidatePattern('^[a-fA-F0-9]{64}$')][string]$PackageDigest
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$id = 'lg-ultragear-dimming-fix'
$base = 'https://supermarsx.github.io/lg-ultragear-dimming-fix/package-feed/chocolatey'
$source = "$base/index.json"
$installed = Join-Path $env:ProgramFiles 'LG UltraGear Dimming Fix/lg-ultragear-dimming-fix.exe'
$shortcut = Join-Path ([Environment]::GetFolderPath('CommonPrograms')) 'LG UltraGear Dimming Fix.lnk'
$state = Join-Path $env:ProgramData 'LG-UltraGear-Monitor'
$service = 'lg-ultragear-color-svc'
$package = Join-Path $env:RUNNER_TEMP "$id.$Version.nupkg"
$parts = $Version.Split('.')
$tag = "$($parts[0]).$($parts[2])"
if ($env:GITHUB_ACTIONS -cne 'true' -or
    (Test-Path -LiteralPath $installed) -or (Test-Path -LiteralPath $shortcut) -or
    (Test-Path -LiteralPath $state) -or (Get-Service -Name $service -ErrorAction SilentlyContinue)) {
    throw 'Refusing to run the Chocolatey smoke outside a clean GitHub Actions runner.'
}
foreach ($n in 1..8) {
    try {
        $json = Invoke-RestMethod "$base/package.json" -TimeoutSec 10
        if ($json.id -cne $id -or $json.version -cne $Version -or $json.tag -cne $tag) { throw 'Waiting for expected package metadata.' }
        $result = choco search $id --exact --all-versions --source="$source" --limit-output --ignore-http-cache
        if ($LASTEXITCODE -ne 0 -or "$id|$Version" -notin $result) { throw 'Waiting for exact Chocolatey search result.' }
        Invoke-WebRequest "$base/flat/$id/$Version/$id.$Version.nupkg" -OutFile $package -TimeoutSec 15
        if ((Get-FileHash -LiteralPath $package -Algorithm SHA256).Hash -ine $PackageDigest) { throw 'Waiting for the exact generated package bytes.' }
        break
    } catch {
        if ($n -eq 8) { throw }
        Write-Host "Waiting for Pages: $_"
        Start-Sleep -Seconds 15
    }
}
$release = "https://github.com/supermarsx/lg-ultragear-dimming-fix/releases/download/$tag"
# GitHub serves release assets as attachments, which can return a byte array
# in Invoke-WebRequest.Content even when the file contains text.
$manifest = Join-Path $env:RUNNER_TEMP "$id.$Version.SHA256SUMS.txt"
Invoke-WebRequest "$release/SHA256SUMS.txt" -OutFile $manifest -UseBasicParsing -TimeoutSec 20
$checksums = Get-Content -LiteralPath $manifest -Raw -Encoding ASCII
$hashRows = [Regex]::Matches($checksums, '(?m)^([a-fA-F0-9]{64})  lg-ultragear-dimming-fix[.]exe\r?

try {
    choco install $id --version="$Version" --source="$source" --yes --no-progress
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $installed -PathType Leaf) -or
        -not (Test-Path -LiteralPath $shortcut -PathType Leaf)) {
        throw 'Chocolatey did not install the expected MSI executable and Start Menu shortcut.'
    }
    if ((Get-FileHash -LiteralPath $installed -Algorithm SHA256).Hash -ine $appHash) { throw 'Installed executable hash mismatch.' }
    $reported = (& $installed --version | Out-String).Trim()
    if ($LASTEXITCODE -ne 0 -or $reported -cne "$id 0.0.$tag") { throw "Unexpected installed version: $reported" }
    if ((Test-Path -LiteralPath $state) -or (Get-Service -Name $service -ErrorAction SilentlyContinue)) { throw 'Unexpected app state or service.' }
} finally {
    if (Test-Path -LiteralPath $installed) {
        choco uninstall $id --yes --no-progress
        if ($LASTEXITCODE -ne 0) { throw 'Chocolatey uninstall failed.' }
    }
}
if ((Test-Path -LiteralPath $installed) -or (Test-Path -LiteralPath $shortcut) -or
    (Test-Path -LiteralPath $state) -or (Get-Service -Name $service -ErrorAction SilentlyContinue)) {
    throw 'Chocolatey uninstall did not restore the clean runner.'
}
Write-Host "Verified hosted Chocolatey $id $Version, matching executable, and clean uninstall."
)
if ($hashRows.Count -ne 1) { throw 'Expected exactly one checksum for the release executable.' }
$appHash = $hashRows[0].Groups[1].Value

try {
    choco install $id --version="$Version" --source="$source" --yes --no-progress
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $installed -PathType Leaf) -or
        -not (Test-Path -LiteralPath $shortcut -PathType Leaf)) {
        throw 'Chocolatey did not install the expected MSI executable and Start Menu shortcut.'
    }
    if ((Get-FileHash -LiteralPath $installed -Algorithm SHA256).Hash -ine $appHash) { throw 'Installed executable hash mismatch.' }
    $reported = (& $installed --version | Out-String).Trim()
    if ($LASTEXITCODE -ne 0 -or $reported -cne "$id 0.0.$tag") { throw "Unexpected installed version: $reported" }
    if ((Test-Path -LiteralPath $state) -or (Get-Service -Name $service -ErrorAction SilentlyContinue)) { throw 'Unexpected app state or service.' }
} finally {
    if (Test-Path -LiteralPath $installed) {
        choco uninstall $id --yes --no-progress
        if ($LASTEXITCODE -ne 0) { throw 'Chocolatey uninstall failed.' }
    }
}
if ((Test-Path -LiteralPath $installed) -or (Test-Path -LiteralPath $shortcut) -or
    (Test-Path -LiteralPath $state) -or (Get-Service -Name $service -ErrorAction SilentlyContinue)) {
    throw 'Chocolatey uninstall did not restore the clean runner.'
}
Write-Host "Verified hosted Chocolatey $id $Version, matching executable, and clean uninstall."
