# Download & install

Use x64 Windows 10 or 11. The current release is an x86-64 build. Use the official release assets. The standalone EXE has its own installer menu; the MSI, when listed in the release, installs the launcher. Installing either the machine-wide MSI, the profile, or the Windows service requires administrator rights.

[**Standalone EXE**](https://github.com/supermarsx/lg-ultragear-dimming-fix/releases/latest/download/lg-ultragear-dimming-fix.exe){ .md-button .md-button--primary }
[**ZIP archive**](https://github.com/supermarsx/lg-ultragear-dimming-fix/releases/latest/download/lg-ultragear-dimming-fix.zip){ .md-button }
[**MSI installer (x64)**](https://github.com/supermarsx/lg-ultragear-dimming-fix/releases/latest/download/lg-ultragear-dimming-fix.msi){ .md-button }

| Download | What it is |
| --- | --- |
| `lg-ultragear-dimming-fix.exe` | Runs the interactive menu and can install the profile and service itself. |
| `lg-ultragear-dimming-fix.zip` | Extract first. Contains the same EXE, README, license and version file. It does not contain a prebuilt ICC profile. |
| `lg-ultragear-dimming-fix.msi` | Installs the app in Program Files and adds a Start Menu shortcut. Does not apply a profile or install the service. Older releases, including 26.8, do not have an MSI. |

Using a package manager? See the [package-manager guide](package-managers.md).

## MSI installation

Download the MSI from [Release assets](https://github.com/supermarsx/lg-ultragear-dimming-fix/releases/latest) and open it directly, or install it from an elevated PowerShell session:

```powershell
msiexec /i ".\lg-ultragear-dimming-fix.msi"
```

Open **LG UltraGear Dimming Fix** from Start, and choose whether to apply the profile or set up the service. The MSI doesn't make those changes on its own. If you later remove the app and also want to undo its display changes, use the app's uninstall menu first. The MSI uninstall only removes the app and its shortcut.

## PowerShell quick start

If you want the one-liner, run the following in PowerShell. It executes the [project's downloader script](https://github.com/supermarsx/lg-ultragear-dimming-fix/blob/main/install.ps1), verifies the EXE against GitHub's published release digest, and shows the normal installer menu after UAC. It does not silently install the service. Manual downloads above use the same release and remain available if you prefer not to run a script from the web.

```powershell
irm https://raw.githubusercontent.com/supermarsx/lg-ultragear-dimming-fix/main/install.ps1 | iex
```

## Interactive installation

1. Note the monitor's existing default profile in **Color Management** (`colorcpl`) so you can restore it later.
2. Run the downloaded EXE, or extract the ZIP and open the EXE inside. Approve Windows elevation only if you trust the download.
3. Choose **Detect monitors** first in a multi-monitor setup. Choose **Install profile only** to try the color change without a background service, or **Install (profile + service)** to keep it reapplied across supported Windows display and session events.

## PowerShell installation

From the folder containing the EXE, use PowerShell. These are separate options, not a sequence to run all at once.

```powershell
.\lg-ultragear-dimming-fix.exe detect
.\lg-ultragear-dimming-fix.exe --dry-run install --profile-only
.\lg-ultragear-dimming-fix.exe install --profile-only
```

For persistent reapplication, choose the full install instead:

```powershell
.\lg-ultragear-dimming-fix.exe install
.\lg-ultragear-dimming-fix.exe service status
.\lg-ultragear-dimming-fix.exe probe
```

Use `--pattern "YOUR MODEL"` with `detect` and `install` to narrow the match before applying. Confirm which displays the pattern finds. `--service-only` leaves the profile installation to you and is not the recommended first run.

## Manual ICC installation

You can associate an existing `.icc` or `.icm` file without using the app's install command. The release ZIP does not include a prebuilt ICC profile. If you want to generate one without installing it, use [`icc from-toml`](cli.md#icc-commands).

1. Press **Win+R**, enter `colorcpl`, and select the intended monitor on the **Devices** tab.
2. Note the profile currently selected, then check **Use my settings for this device** if needed.
3. Choose **Add → Browse**, select the profile, then choose **Set as Default Profile**. Windows may ask for administrator approval when adding it to the system color store.
4. To undo the change, restore the former default on the same display. This route does not install auto-reapply, so check the association again after reconnecting.

## Verify the download

On the [release page](https://github.com/supermarsx/lg-ultragear-dimming-fix/releases/latest), expand **Assets** and compare the SHA-256 beside your exact download with the output below:

```powershell
Get-FileHash .\lg-ultragear-dimming-fix.exe -Algorithm SHA256
```

For the ZIP or MSI, substitute its filename. When present, `SHA256SUMS.txt` lists the SHA-256 of the EXE, ZIP, MSI and `VERSION` together. With all four files and the manifest in one folder, a shell with GNU coreutils can verify them in one pass:

```sh
sha256sum --check SHA256SUMS.txt
```

In PowerShell, compare the `Get-FileHash` output with the matching line in the manifest. If the hashes differ, don't run it. A match verifies that the file agrees with the published asset, not who authored it.

## Update or remove

Before changing a working setup, record the active Windows color profile and back up your config using [the bundle command](cli.md#configuration-and-bundles). See [rollback](troubleshoot.md#uninstall-and-restore) for the differences between removing the service, removing the profile, and a full uninstall.
