# FAQ & earlier versions

## Which monitors are supported?

The original project notes cite UltraGear LCD models including 27GL850, 27GL83A, 27GN950, 27GN850, 27GN800, 34GN850, 38GN950, 32GN650, and 32GP850. Treat this as a historical list, not a compatibility guarantee for the current firmware, driver, and input. DDC/CI support is separate. If in doubt, start with `detect` and try profile-only on one display.

## Does it work with HDR or a particular GPU?

The Windows Color System approach isn't tied to NVIDIA or AMD. What matters is the Windows color mode, driver, link and monitor. SDR is a useful baseline; compare HDR separately because the pipeline and the result can change.

## Will it affect colors or gaming?

ICC tuning can change the appearance of content and is not a substitute for calibration. It doesn't change your game's frame cap, refresh rate, or variable-refresh setting, but the project does not publish an independent latency or FPS benchmark. Compare the profile with your original in the applications you care about.

## Can I restore the old behavior?

Yes: stop the service if present and put back the original Windows association. A profile change does not flash monitor firmware. If you also changed DDC/CI settings, undo those separately using the monitor's normal controls. See [uninstall and restore](troubleshoot.md#uninstall-and-restore). For warranty terms and panel-care advice, check the manufacturer for your model rather than relying on a software README.

## Foreground watcher or background service?

`watch` runs in your terminal until Ctrl+C. The Windows service runs in the background and can reapply on supported events without keeping a terminal open. Choose one when diagnosing so you can tell what handled an event.

## Do I need scripts, an MSI or a prebuilt ICC?

No. Use the current standalone EXE or extract it from the ZIP. It contains the installer menu and generates profiles. An MSI in Release assets is an alternative way to install the launcher machine-wide; it does not apply the profile or service. Older releases only have an EXE and ZIP. The older batch and PowerShell installation helpers are archival, not required. The optional README quick-install command is just a downloader for the same native EXE.

## Earlier versions and credits

The original LG 27GS60QC-B color profile came from [StuffAround](https://github.com/StuffAround/LG_27GS60QC-B_AutodimmingFix). The current native release generates its own profiles. Older automation scripts remain in [legacy/](https://github.com/supermarsx/lg-ultragear-dimming-fix/tree/main/legacy).

The [full original README](https://github.com/supermarsx/lg-ultragear-dimming-fix/blob/1ef82c50f5596920ad74a105081af1be2fb901bb/readme.md) remains available for historical reference, including its OLED service-menu discussion and original examples. It contains older compatibility claims and packaging details; use the current guides for installation, permissions and rollback.
