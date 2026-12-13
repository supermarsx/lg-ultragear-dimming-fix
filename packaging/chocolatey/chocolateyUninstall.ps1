$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$tools = Split-Path -Parent $MyInvocation.MyCommand.Definition
$marker = Join-Path $tools 'installed-msi-product-code.txt'
if (-not (Test-Path -LiteralPath $marker -PathType Leaf)) {
    throw 'No saved MSI ProductCode. Remove the app in Windows Settings or with its exact MSI.'
}
$productCode = (Get-Content -LiteralPath $marker -Raw).Trim()
if ($productCode -notmatch '^\{[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\}$') { throw 'Invalid saved MSI ProductCode.' }
Start-ChocolateyProcessAsAdmin -ExeToRun "$env:WINDIR\System32\msiexec.exe" -Statements "/x $productCode /qn /norestart" -ValidExitCodes @(0,1605,1614,1641,3010)
