# Compare solutions

Start with the least invasive option. A Windows color profile, a monitor brightness command, and a firmware brightness limit are three different things.

| Solution | What it changes | Reapplies this project's ICC profile? | Good first choice when… | Main limitation |
| --- | --- | --- | --- | --- |
| **Monitor OSD** | The display's own brightness, picture mode, or energy-saving settings | No | The change also happens outside Windows or on another input | Some models don't expose a setting for the behavior you see. Keep panel-care protections enabled. |
| **[Windows Color Management](https://learn.microsoft.com/en-us/windows/win32/wcs/windows-color-system)** | Associates an existing ICC profile with a display | No extra reapply service | You already have a trusted profile and the association stays put | Doesn't generate this project's tuning profiles or actively restore a lost association. |
| **[Windows HDR Calibration](https://support.microsoft.com/en-us/windows/hardware/display-graphics/calibrate-your-hdr-display-using-the-windows-hdr-calibration-app)** | Calibrates HDR output and creates a Windows profile for the display | No | Only HDR content looks wrong on a Windows 11 HDR setup | HDR-specific. Not an SDR dimming fix or a monitor power-control tool. |
| **[Monitorian](https://github.com/emoacht/Monitorian)** | Lets you adjust supported displays' brightness from Windows | No | You mainly want convenient manual brightness control | External displays need a compatible DDC/CI path. A brightness command doesn't replace a profile. |
| **[Original 27GS60QC-B profile](https://github.com/StuffAround/LG_27GS60QC-B_AutodimmingFix)** | A profile made for that specific monitor | Not through this app's service | You have that model and want to try the original project that inspired this one | Don't treat a model-specific profile as a universal match. |
| **LG UltraGear Dimming Fix, profile only** | Generates or applies a tunable ICC profile | No background reapply in this mode | You want a reversible single-display trial before adding a service | Behavior depends on the display, Windows color mode and app. It can affect color accuracy. |
| **LG UltraGear Dimming Fix, profile + service** | Applies the same ICC approach and can reapply it on display/session events | Yes, for supported events | The profile helps, but Windows drops the association after reconnect or unlock | Requires administrator installation and runs a LocalSystem service. Does not disable every panel-level limit. |

If changing the monitor OSD doesn't help and you can reproduce the problem on an SDR desktop, try [profile-only](install.md#powershell-installation) first. Add the service only if reapplying a working profile is the problem. See [why it helps](why.md) for a controlled comparison.
