# Configuration reference

Use `config show` and `config path` before editing. The values below are the defaults in release 26.8, not a recommended replacement for an existing setup. Back up your config first, and change one setting at a time. Use `automation show` and `automation path` for the separate automation rules. For all six sections and their defaults, see [Automation & guardrails](automation.md).

## Display targeting and profile selection

| Setting | Type | Default | Meaning |
| --- | --- | --- | --- |
| `monitor_match` | String | `"LG ULTRAGEAR"` | Display name pattern to match (case-insensitive contains). |
| `monitor_match_regex` | Boolean | `false` | Use regex matching for `monitor_match` instead of substring. |
| `profile_name` | String | `"lg-ultragear-dynamic-cmx.icm"` | ICC profile filename (looked up in Windows color store). |
| `icc_active_preset` | String | `"gamma22"` | Active ICC preset: `gamma22`, `gamma24`, `reader`, or `custom`. `custom` uses `profile_name` + `icc_gamma`. |
| `icc_generate_specialized_profiles` | Boolean | `true` | Keep Gamma 2.2 and 2.4 specialized profiles generated and up to date. |
| `icc_per_monitor_profiles` | Boolean | `true` | Generate separate ICC files per matched monitor and embed identity metadata. |
| `icc_hdr_preset` | String | `"gamma22"` | Preferred preset when HDR/advanced color mode is active. |
| `icc_sdr_preset` | String | `"gamma22"` | Preferred preset when SDR mode is active. |
| `icc_schedule_day_preset` | String | `""` | Optional day preset (used when both day and night presets are set). |
| `icc_schedule_night_preset` | String | `""` | Optional night preset (used when both day and night presets are set). |

## Tone curves, luminance and live tuning

| Setting | Type | Default | Meaning |
| --- | --- | --- | --- |
| `icc_gamma` | Number | `2.05` | Gamma value used to generate the dynamic ICC transfer curves. Lower values brighten shadows/midtones; higher values darken them. |
| `icc_luminance_cd_m2` | Number | `120.0` | Target white luminance (cd/m^2) used for TRC shaping and encoded in ICC tags. |
| `icc_tuning_preset` | String | `"anti_dim_balanced"` | Tuning family to apply; see [Choosing a tuning preset](#choosing-a-tuning-preset). |
| `icc_tuning_overlay_manual` | Boolean | `true` | When true, manually configured ICC tuning fields override a selected tuning preset (only for fields changed from defaults). |
| `icc_black_lift` | Number | `0.0` | Lift near-black output to counter aggressive dimming. |
| `icc_midtone_boost` | Number | `0.0` | Midtone shaping amount (positive boosts mids, negative dips mids). |
| `icc_white_compression` | Number | `0.0` | Highlight compression amount to reduce clipping. |
| `icc_gamma_r` | Number | `1.0` | Red-channel gamma multiplier. |
| `icc_gamma_g` | Number | `1.0` | Green-channel gamma multiplier. |
| `icc_gamma_b` | Number | `1.0` | Blue-channel gamma multiplier. |
| `icc_vcgt_enabled` | Boolean | `false` | Add a VCGT tag with LUT-based tuning. |
| `icc_vcgt_strength` | Number | `0.0` | VCGT blend amount from identity to generated LUT (0..1). |
| `icc_target_black_cd_m2` | Number | `0.2` | Target black floor in cd/m^2 used while shaping curves. |
| `icc_auto_apply_on_change` | Boolean | `false` | Automatically regenerate and apply optimized ICC after each ICC Studio parameter edit. Intended for rapid testing/tuning workflows. |

## ICC tags and signaling

| Setting | Type | Default | Meaning |
| --- | --- | --- | --- |
| `icc_include_media_black_point` | Boolean | `true` | Include media black point tag (`bkpt`) based on target black luminance. |
| `icc_include_device_descriptions` | Boolean | `true` | Include device manufacturer/model description tags. |
| `icc_include_characterization_target` | Boolean | `true` | Include characterization target tag (`targ`). |
| `icc_include_viewing_cond_desc` | Boolean | `true` | Include viewing condition description tag (`vued`). |
| `icc_technology_signature` | String | `"vidm"` | Optional Technology tag signature (4-char ICC signature, empty disables). |
| `icc_ciis_signature` | String | `""` | Optional Colorimetric Intent Image State tag signature (empty disables). |
| `icc_cicp_enabled` | Boolean | `false` | Include CICP tag and payload. |
| `icc_cicp_primaries` | Integer | `1` | CICP color primaries code. |
| `icc_cicp_transfer` | Integer | `13` | CICP transfer characteristics code. |
| `icc_cicp_matrix` | Integer | `0` | CICP matrix coefficients code. |
| `icc_cicp_full_range` | Boolean | `true` | Sets the CICP full-range flag when the tag is enabled. |
| `icc_metadata_enabled` | Boolean | `false` | Include metadata tag (`meta`) with an empty dictionary payload. |
| `icc_include_calibration_datetime` | Boolean | `true` | Include calibration timestamp tag (`calt`). |
| `icc_include_chromatic_adaptation` | Boolean | `true` | Include chromatic adaptation matrix tag (`chad`). |
| `icc_include_chromaticity` | Boolean | `true` | Include chromaticity primaries tag (`chrm`). |
| `icc_include_measurement` | Boolean | `true` | Include measurement condition tag (`meas`). |
| `icc_include_viewing_conditions` | Boolean | `true` | Include viewing conditions tag (`view`). |
| `icc_include_spectral_scaffold` | Boolean | `false` | Include spectral scaffolding tags (`sdin`, `swpt`, `svcn`) using data payloads. |

## Service timing and refresh

| Setting | Type | Default | Meaning |
| --- | --- | --- | --- |
| `stabilize_delay_ms` | Integer | `1500` | Milliseconds to wait after a display/session event before reapplying. Gives the display time to stabilize after connect/wake. |
| `toggle_delay_ms` | Integer | `100` | Milliseconds to pause between disassociate and reassociate. Gives Windows time to process the profile removal. |
| `reapply_delay_ms` | Integer | `12000` | Milliseconds to wait after the event storm settles before reapplying. This gives the display time to fully initialize (backlight ramp, scaler sync, color pipeline). Default 12000 (12 seconds). |
| `refresh_display_settings` | Boolean | `false` | Whether to call `ChangeDisplaySettingsExW` as part of the refresh. |
| `refresh_broadcast_color` | Boolean | `true` | Whether to broadcast `WM_SETTINGCHANGE` with "Color" parameter. |
| `refresh_invalidate` | Boolean | `false` | Whether to call `InvalidateRect` to force window repaint. |
| `refresh_calibration_loader` | Boolean | `true` | Whether to trigger the Windows Calibration Loader scheduled task. |

## Notifications, brightness and logging

| Setting | Type | Default | Meaning |
| --- | --- | --- | --- |
| `toast_enabled` | Boolean | `true` | Show a Windows toast notification after each successful reapply. |
| `toast_title` | String | `"LG UltraGear"` | Toast title text. |
| `toast_body` | String | `"Color profile reapplied ✓"` | Toast body text. |
| `ddc_brightness_on_reapply` | Boolean | `false` | Automatically set DDC/CI brightness after each profile reapply. |
| `ddc_brightness_value` | Integer | `50` | DDC/CI brightness value (0–100) to set when `ddc_brightness_on_reapply` is enabled.  Also used by the TUI "Set DDC Brightness" maintenance action. |
| `verbose` | Boolean | `false` | Enable logging of every event (useful for debugging). |

## Default config.toml

```toml
monitor_match = "LG ULTRAGEAR"
monitor_match_regex = false
profile_name = "lg-ultragear-dynamic-cmx.icm"
icc_gamma = 2.05
icc_active_preset = "gamma22"
icc_generate_specialized_profiles = true
icc_luminance_cd_m2 = 120.0
icc_tuning_preset = "anti_dim_balanced"
icc_tuning_overlay_manual = true
icc_black_lift = 0.0
icc_midtone_boost = 0.0
icc_white_compression = 0.0
icc_gamma_r = 1.0
icc_gamma_g = 1.0
icc_gamma_b = 1.0
icc_vcgt_enabled = false
icc_vcgt_strength = 0.0
icc_target_black_cd_m2 = 0.2
icc_include_media_black_point = true
icc_include_device_descriptions = true
icc_include_characterization_target = true
icc_include_viewing_cond_desc = true
icc_technology_signature = "vidm"
icc_ciis_signature = ""
icc_cicp_enabled = false
icc_cicp_primaries = 1
icc_cicp_transfer = 13
icc_cicp_matrix = 0
icc_cicp_full_range = true
icc_metadata_enabled = false
icc_include_calibration_datetime = true
icc_include_chromatic_adaptation = true
icc_include_chromaticity = true
icc_include_measurement = true
icc_include_viewing_conditions = true
icc_include_spectral_scaffold = false
icc_per_monitor_profiles = true
icc_hdr_preset = "gamma22"
icc_sdr_preset = "gamma22"
icc_schedule_day_preset = ""
icc_schedule_night_preset = ""
icc_auto_apply_on_change = false
toast_enabled = true
toast_title = "LG UltraGear"
toast_body = "Color profile reapplied ✓"
stabilize_delay_ms = 1500
toggle_delay_ms = 100
reapply_delay_ms = 12000
refresh_display_settings = false
refresh_broadcast_color = true
refresh_invalidate = false
refresh_calibration_loader = true
ddc_brightness_on_reapply = false
ddc_brightness_value = 50
verbose = false
```

## Choosing a tuning preset

| Family | Presets |
| --- | --- |
| Anti-dim | `anti_dim_soft`, `anti_dim_balanced`, `anti_dim_aggressive`, `anti_dim_night` |
| Reading and white balance | `reader_balanced`, `unyellow_soft`, `unyellow_balanced`, `unyellow_aggressive` |
| Color-space style | `color_rgb_full`, `color_rgb_limited`, `color_ycbcr444`, `color_ycbcr422`, `color_ycbcr420`, `color_bt2020_pq` |
| Contrast and tonal | `black_depth`, `white_clarity`, `anti_fade_punch`, `anti_fade_cinematic` |
| Manual | `manual` uses your tuning values directly. |

These are profile-generation controls, not guaranteed GPU output modes or physical brightness measurements. See [Profiles](profiles.md) for mode selection and [ICC examples](cli.md#icc-recipes) for working on a copy.

## What to change first

- **Display targeting:** Narrow `monitor_match` and turn on `monitor_match_regex` only when you want regex syntax.
- **Profile switching:** Day/night selection, SDR/HDR defaults, and `icc_active_preset` are separate from `icc_tuning_preset`. `icc_tuning_overlay_manual` controls whether changed manual values layer on top of the selected tuning preset.
- **Reconnect timing:** Increase `reapply_delay_ms` if a slow display is not ready yet. Start from the default Windows refresh settings before changing broadcasts, invalidation, or Calibration Loader behavior.
- **Hardware brightness writes:** Leave `ddc_brightness_on_reapply` off unless you explicitly want the service to adjust brightness.
