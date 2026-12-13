$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$productCode = '{{PRODUCT_CODE}}'
if ($productCode -notmatch '^\{[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\}$') { throw 'Invalid packaged MSI ProductCode.' }
Start-ChocolateyProcessAsAdmin -ExeToRun "$env:WINDIR\System32\msiexec.exe" -Statements "/x $productCode /qn /norestart" -ValidExitCodes @(0,1605,1614,1641,3010)
