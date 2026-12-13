# Profiles & monitor controls

An ICC profile changes the way Windows represents color and tone. The app can generate a profile on demand, associate it with a matching display and ask Windows to reload it. It doesn't remove firmware safeguards. Results vary, and a profile can change color accuracy in managed apps. Keep your original profile for color-critical work.

## Pick a profile

Open **ICC Studio** from the interactive menu. Start with a subtle anti-dim tuning preset and try it on one display before changing every monitor. Check ordinary desktop content and your usual apps, not just a single white window. If colors or near-black detail look worse, switch back to your previous profile.

There are two layers:

- **Base profile:** `gamma22`, `gamma24`, `reader` or `custom`.
- **Tuning preset:** Adjusts the tone curve or color balance, for example `anti_dim_soft` or `reader_balanced`. Use `icc optimize --help` for the full list and accepted options.

The app resolves the day/night schedule first when both schedule presets are set, then the SDR/HDR mode preset, then the active base profile. Manual tuning can overlay the tuning preset if enabled. Behavior differs between SDR and HDR, so test them separately. An ICC luminance target is not a measurement of actual panel brightness.

## Configuration and persistence

Use `config path` and `automation path` rather than guessing file locations. Standard config is under `%ProgramData%\LG-UltraGear-Monitor`, and the ICC files are in the Windows color store under `%WINDIR%\System32\spool\drivers\color`.

| Setting | What to check |
| --- | --- |
| `monitor_match`, `monitor_match_regex` | Choose which monitors are targeted; verify with `detect` first. |
| `icc_sdr_preset`, `icc_hdr_preset` | Select a base profile per display mode. |
| `icc_schedule_day_preset`, `icc_schedule_night_preset` | Optional paired day/night presets. |
| `stabilize_delay_ms`, `toggle_delay_ms`, `reapply_delay_ms` | Timing for Windows to settle and reload an association. |
| `ddc_brightness_on_reapply` | Opt into a hardware brightness write on profile reapply. Leave off if you only want ICC changes. |

The optional Windows service runs as LocalSystem. It reacts to device arrival/removal, display topology changes, and session logon/unlock. On wake, a reconnect or unlock can trigger a reapply; it isn't a guarantee for every wake path or dock. Use `service status` and `probe` to see what happened.

## Direct monitor controls

DDC/CI Studio and the `ddc` CLI can read and write settings on monitors that expose DDC/CI. A dock, adapter, firmware or connection can limit what's available. Start with:

```powershell
.\lg-ultragear-dimming-fix.exe ddc list
.\lg-ultragear-dimming-fix.exe ddc map
.\lg-ultragear-dimming-fix.exe ddc get-vcp 10 --pattern "YOUR MODEL"
```

Code `10` is the brightness VCP code in hex. Replace `YOUR MODEL` with a match you already verified. Record your original setting before attempting a write, and don't send raw values to a code you don't understand. Reset operations can discard settings. Windows profile rollback does not restore values you changed on the monitor itself.
