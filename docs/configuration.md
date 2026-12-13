# Configuration reference

Use `config show` and `config path` before editing. The values below are the defaults in release 26.8, not a recommended replacement for an existing setup. Back up your config first, and change one setting at a time. Use `automation show` and `automation path` for the separate automation rules.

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
