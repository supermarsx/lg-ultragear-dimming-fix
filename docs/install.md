# Download & install

Use x64 Windows 10 or 11. The current release is an x86-64 build. The downloads below are the official release assets, not a separate Windows installer. Installation of the profile or Windows service requires administrator rights.

[**Standalone EXE**](https://github.com/supermarsx/lg-ultragear-dimming-fix/releases/latest/download/lg-ultragear-dimming-fix.exe){ .md-button .md-button--primary }
[**ZIP archive**](https://github.com/supermarsx/lg-ultragear-dimming-fix/releases/latest/download/lg-ultragear-dimming-fix.zip){ .md-button }

| Download | What it is |
| --- | --- |
| `lg-ultragear-dimming-fix.exe` | Runs the interactive menu and can install the profile and service itself. |
| `lg-ultragear-dimming-fix.zip` | Extract first. Contains the same EXE, README, license and version file. It does not contain a prebuilt ICC profile. |
| MSI / separate Setup EXE | Not provided by the current release. The legacy scripts aren't needed. |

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

For the ZIP, substitute its filename. If the hashes differ, don't run it. A match verifies that the file agrees with the published asset, not who authored it.

## Update or remove

Before changing a working setup, record the active Windows color profile and back up your config using [the bundle command](cli.md#configuration-and-bundles). See [rollback](troubleshoot.md#uninstall-and-restore) for the differences between removing the service, removing the profile, and a full uninstall.
