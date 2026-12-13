# Package managers

These are project-owned sources. They track stable releases automatically; they do not schedule unattended upgrades on your PC. Use the upgrade command for the manager you installed with. Use one installation channel at a time.

| Channel | Package contents | Upgrade command |
| --- | --- | --- |
| [Scoop](#scoop) | Standalone x64 EXE, shim, and Start Menu shortcut for your account | `scoop update lg-ultragear-dimming-fix` |
| [Chocolatey](#chocolatey) | Machine-wide x64 MSI, installed from the project's Pages feed | `choco upgrade lg-ultragear-dimming-fix --source="$source"` |
| [WinGet](#winget) | Machine-wide x64 MSI from a generated local manifest | Download the new manifest; the hosted upgrade source is not live yet. |

Neither channel applies a display profile or installs the reapply service as part of package installation. Open the app and choose what to set up. If you did enable the reapply service, it uses a separate copy of the executable; updating the package doesn't automatically replace or remove that copy. See [rollback](troubleshoot.md#uninstall-and-restore) before changing channels or removing an active setup.

## Scoop

Run from a regular Windows PowerShell session with [Scoop](https://scoop.sh/) and Git installed.

```powershell
scoop bucket add lg-ultragear-dimming-fix https://github.com/supermarsx/lg-ultragear-dimming-fix.git
scoop install lg-ultragear-dimming-fix/lg-ultragear-dimming-fix
```

To upgrade, fetch the current bucket and update the package:

```powershell
scoop update
scoop update lg-ultragear-dimming-fix
```

The bucket uses the checksummed standalone EXE. Removing the Scoop package doesn't remove any independently installed ICC profile or Windows service.

## Chocolatey

Use Chocolatey 2.x in an elevated PowerShell session. The source is specific to this project, not the Chocolatey community catalog.

```powershell
$source = 'https://supermarsx.github.io/lg-ultragear-dimming-fix/package-feed/chocolatey/index.json'
choco source add --name=lg-ultragear-dimming-fix --source="$source"
choco install lg-ultragear-dimming-fix --source="$source" -y
```

To upgrade:

```powershell
choco upgrade lg-ultragear-dimming-fix --source="$source" -y
```

Chocolatey installs the same machine-wide MSI as the [manual installer](install.md#msi-installation). An existing manually installed MSI may already own the files; don't install a second copy through another package manager.

## WinGet

[**Download the WinGet manifest**](https://supermarsx.github.io/lg-ultragear-dimming-fix/package-feed/winget/supermarsx.LGUltraGearDimmingFix.yaml){ .md-button }

The local manifest verifies and installs the published MSI. It is regenerated with the release, but a local file does not register a source for `winget upgrade`. If you allow local manifests, enable them once with `winget settings --enable LocalManifestFiles` from an elevated terminal, then use the downloaded file:

```powershell
winget install --manifest .\supermarsx.LGUltraGearDimmingFix.yaml
```

For a newer version, download the updated manifest and use `winget upgrade --manifest` with that file. The [project REST source adapter](https://github.com/supermarsx/lg-ultragear-dimming-fix/tree/main/packaging/winget) is ready for hosting; addable-source upgrades need a deployed HTTPS endpoint. Don't add this Pages URL as a WinGet source.
