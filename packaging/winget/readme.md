# Project-owned WinGet source

Publishing a stable release updates the catalog after the project’s Pages
workflow succeeds. The latest release must contain its x64, machine-wide MSI.
The publisher verifies the MSI against GitHub’s SHA-256 and reads its Windows
Installer identity before it advertises the package. Old EXE and ZIP releases
do not qualify. Catalog versions mirror the MSI version: release 26.9 is
26.0.9 in Windows Installer and WinGet.

## Install from a local manifest

When the [local manifest](https://supermarsx.github.io/lg-ultragear-dimming-fix/package-feed/winget/supermarsx.LGUltraGearDimmingFix.yaml)
exists, download it to your machine. In an elevated PowerShell, enable local
manifests once and then install:

```powershell
winget settings --enable LocalManifestFiles
winget install --manifest .\supermarsx.LGUltraGearDimmingFix.yaml
```

This fallback is not an addable source and does not discover updates on its own.

## Hosted source setup

Deploy this project's `packaging/winget` directory as its own HTTPS Worker
using `wrangler.toml`, for example with Cloudflare Git integration using an
owner-connected account. It reads only this project's GitHub Pages catalog.
No package-catalog key, Microsoft submission or shared feed is required. GitHub
Pages alone cannot implement WinGet's REST POST endpoint. Replace the example
URL below with the real deployed HTTPS endpoint after verifying `/information`
and a native Windows install/upgrade. The Worker is not deployed by Pages.

In elevated PowerShell:

```powershell
winget source add --name lg-ultragear-dimming-fix --arg https://<worker-host>/api --type Microsoft.Rest
winget search --id supermarsx.LGUltraGearDimmingFix --exact --source lg-ultragear-dimming-fix
winget install --id supermarsx.LGUltraGearDimmingFix --exact --source lg-ultragear-dimming-fix
winget upgrade --id supermarsx.LGUltraGearDimmingFix --exact --source lg-ultragear-dimming-fix
```

New releases appear automatically after Pages refreshes. The packages are
available to WinGet's normal upgrade flow; installing the package does not
schedule unattended Windows upgrades.

## Verify and regenerate

On Linux, install `msitools` (which provides `msiinfo`). Run from the repository root:

```bash
python3 -m unittest discover -s packaging/winget
node --test packaging/winget/worker.test.mjs
python3 packaging/winget/publish.py --check
python3 packaging/winget/publish.py --out site/package-feed/winget
```
