# Open the verified LG UltraGear Dimming Fix installer on x64 Windows.
& {
    $ErrorActionPreference = 'Stop'
    $arch = if ($env:PROCESSOR_ARCHITEW6432) { $env:PROCESSOR_ARCHITEW6432 } else { $env:PROCESSOR_ARCHITECTURE }
    if ($env:OS -ne 'Windows_NT' -or $arch -ne 'AMD64') {
        throw 'This installer requires x64 Windows.'
    }

    $repo = 'supermarsx/lg-ultragear-dimming-fix'
    $file = 'lg-ultragear-dimming-fix.exe'
    $release = Invoke-RestMethod -Uri "https://api.github.com/repos/$repo/releases/latest" -Headers @{
        Accept = 'application/vnd.github+json'
        'User-Agent' = 'LG-UltraGear-Dimming-Fix-QuickInstall'
    } -TimeoutSec 30
    $tag = [string]$release.tag_name
    if ($tag -cnotmatch '^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?$' -or $release.draft -ne $false -or
        $release.prerelease -ne $false -or -not $release.published_at) {
        throw 'GitHub did not return a published stable release.'
    }
    $asset = @($release.assets | Where-Object { $_.name -ceq $file })
    $url = "https://github.com/$repo/releases/download/$tag/$file"
    if ($asset.Count -ne 1 -or $asset[0].state -cne 'uploaded' -or $asset[0].browser_download_url -cne $url -or
        $asset[0].size -le 0 -or $asset[0].digest -cnotmatch '^sha256:[a-f0-9]{64}$') {
        throw 'The latest stable release has no verifiable Windows executable.'
    }
    $expected = ([string]$asset[0].digest).Substring(7)

    $work = Join-Path ([IO.Path]::GetTempPath()) ('LG-UltraGear-Setup-' + [Guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $work | Out-Null
    try {
        $exe = Join-Path $work $file
        Write-Host "Downloading LG UltraGear Dimming Fix $tag..."
        Invoke-WebRequest -Uri $url -OutFile $exe -UseBasicParsing -TimeoutSec 120
        if ((Get-Item -LiteralPath $exe).Length -ne $asset[0].size -or
            (Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash -ine $expected) {
            throw 'The executable did not match the published size and SHA-256. Nothing was run.'
        }
        Write-Host 'Download verified. Approve the Windows prompt to open the installer menu.'
        Start-Process -FilePath $exe -WorkingDirectory $work -Verb RunAs -Wait
    } finally {
        Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue
    }
}
