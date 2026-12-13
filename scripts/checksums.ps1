#Requires -Version 5.1
[CmdletBinding()]
param([switch]$Verify)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$dist = Join-Path (Split-Path $PSScriptRoot -Parent) 'dist'
$files = @('lg-ultragear-dimming-fix.exe', 'lg-ultragear-dimming-fix.msi', 'lg-ultragear-dimming-fix.zip', 'VERSION')
$lines = foreach ($name in $files) {
    $path = Join-Path $dist $name
    if (-not (Test-Path -LiteralPath $path -PathType Leaf) -or (Get-Item -LiteralPath $path).Length -eq 0) {
        throw "Missing or empty release artifact: $name"
    }
    $hash = (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()
    "$hash  $name"
}
$expected = ($lines -join [char]10) + [char]10
$manifest = Join-Path $dist 'SHA256SUMS.txt'
if ($Verify) {
    if (-not (Test-Path -LiteralPath $manifest -PathType Leaf) -or [IO.File]::ReadAllText($manifest) -cne $expected) {
        throw 'SHA256SUMS.txt does not match the exact release files.'
    }
    Write-Host '[checksums] All four release asset digests match.'
} else {
    [IO.File]::WriteAllText($manifest, $expected, [Text.Encoding]::ASCII)
    Write-Host '[checksums] Wrote SHA256SUMS.txt.'
}
