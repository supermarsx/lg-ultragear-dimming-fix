# Troubleshooting & rollback

## Start with the narrowest check

| Symptom | Check |
| --- | --- |
| No matching display | Run `detect`, check the reported model name, and narrow your monitor pattern. DDC/CI discovery is separate from Windows display discovery. |
| Profile doesn't stick after reconnecting | Run `service status` and `probe`. Try `apply` once after the monitor is fully awake. If that works, review reapply timing and which display matched. |
| Still dims in some modes | Compare SDR and HDR separately. Check normal monitor picture and energy-saving settings. If the behavior is firmware-controlled, an ICC profile may not fix it. |
| DDC/CI list is empty or a command is unsupported | Check whether DDC/CI is available and enabled for your monitor and whether a dock/adapter is involved. Don't guess raw codes as a workaround. |
| Access denied or a locked EXE | Run an administrator terminal for install/removal. Close Event Viewer or related consoles if they are holding the service's files open. Reboot only if Windows still holds a lock or cleanup is scheduled. |

## Uninstall and restore

First back up your config if you might use it again. Choose one removal path:

```powershell
# Remove the background service; keep installed profiles and configuration.
.\lg-ultragear-dimming-fix.exe uninstall

# Remove tool-managed profiles; leave the service installed.
.\lg-ultragear-dimming-fix.exe uninstall --profile

# Remove the service, tool-managed profiles and its ProgramData directory.
.\lg-ultragear-dimming-fix.exe uninstall --full
```

For profile-only removal, stop any running reapply service first if you don't want it to recreate the profiles. If you supplied a custom profile, keep the original file outside the Windows color store. A full uninstall does not remove a copy of the downloaded ZIP or EXE from your Downloads folder.

In Windows **Color Management** (`colorcpl`), select the exact display and set your former profile as default, or restore the display's normal Windows association if you didn't previously use a custom profile. Default associations may differ across displays and HDR/SDR modes. Restore any DDC/CI changes separately through the monitor's normal controls.

## Report a problem

Use [GitHub Issues](https://github.com/supermarsx/lg-ultragear-dimming-fix/issues). Include your app version, exact monitor model, Windows build, HDR/SDR, connection type, and whether you used profile-only or the service. A brief explanation of what `detect` and `probe` show is usually more useful than a full dump. Remove serial numbers, device identifiers, paths and other personal details before posting.
