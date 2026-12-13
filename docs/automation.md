# Automation & guardrails

Use `automation path` to locate `automation.toml`, and `automation show` to inspect the effective configuration. The tables show release 26.8 defaults. Settings are grouped by TOML section; leave out optional values rather than using `null`, which TOML doesn't support.

Some values are bounded when loaded: ambient and app-rule polling use at least 500 ms, sensor timeout at least 100 ms, smoothing is 0–1, lux hysteresis is nonnegative, tray brightness step is 1–100, DDC rollback lasts at least 1,000 ms, and the metrics window is at least one observation.

## Ambient light and schedules

TOML section: `[ambient]`. Disabled by default. DDC brightness is a rough proxy, not a sensor measurement in lux. The environment and manual modes can use a numeric input; commands run as the account hosting the watcher or service, potentially LocalSystem. Leave command-backed sensing off unless you control both the command and config. Values below are configurable thresholds and presets, not measured display outputs.

| Setting | Default |
| --- | --- |
| `enabled` | `false` |
| `sensor_enabled` | `true` |
| `sensor_method` | `"ddc_brightness"` |
| `sensor_command` | `""` |
| `sensor_poll_interval_ms` | `4000` |
| `sensor_timeout_ms` | `1500` |
| `sensor_scale` | `1.0` |
| `sensor_offset` | `0.0` |
| `sensor_smoothing_alpha` | `0.35` |
| `lux_day_threshold` | `220.0` |
| `lux_night_threshold` | `80.0` |
| `lux_hysteresis` | `10.0` |
| `day_preset` | `"gamma22"` |
| `evening_preset` | `"reader"` |
| `night_preset` | `"reader"` |
| `unknown_sensor_preset` | `"reader"` |
| `day_start` | `"08:00"` |
| `evening_start` | `"18:00"` |
| `night_start` | `"22:30"` |
| `allow_time_fallback` | `true` |
| `day_luminance_cd_m2` | `180.0` |
| `evening_luminance_cd_m2` | `140.0` |
| `night_luminance_cd_m2` | `110.0` |

## Per-app rules

TOML section: `[app_rules]`. Disabled by default and starts with an empty rule list. Matching supports `contains`, `exact`, and `regex`. Each entry is an `[[app_rules.rules]]` table. Example-rule defaults are shown below; no example rule is installed automatically.

| Setting | Default |
| --- | --- |
| `enabled` | `false` |
| `poll_interval_ms` | `3000` |
| `match_mode` | `"contains"` |
| `case_sensitive` | `false` |
| `override_ambient` | `true` |
| `rules` | `[]` |

### Per-rule keys

| Setting | Default |
| --- | --- |
| `enabled` | `true` |
| `name` | `"Example Rule"` |
| `process_pattern` | `"examplegame"` |
| `preset` | `"reader"` |
| `tuning_preset` | `"reader_balanced"` |
| `luminance_override` | Unset |
| `ddc_brightness` | Unset |
| `priority` | `0` |

## Tray controls

TOML section: `[tray]`. Controls the optional tray companion. See [runtime commands](cli/operations.md#service-tray-and-diagnostics) to launch it explicitly.

| Setting | Default |
| --- | --- |
| `enabled` | `false` |
| `auto_start_with_watch` | `false` |
| `tooltip` | `"LG UltraGear Quick Mode"` |
| `menu_refresh_ms` | `5000` |
| `brightness_step` | `10` |
| `show_apply_action` | `true` |
| `show_reader_toggle` | `true` |
| `show_ab_toggle` | `true` |
| `show_brightness_controls` | `true` |
| `show_exit_action` | `true` |

## Health and recovery

TOML section: `[health]`. Controls profile-presence checks and recovery around startup and wake/session events. Cleanup of stale profiles is off by default.

| Setting | Default |
| --- | --- |
| `enabled` | `true` |
| `startup_self_heal` | `true` |
| `wake_self_heal` | `true` |
| `run_every_event` | `true` |
| `verify_profile_presence` | `true` |
| `regenerate_if_missing` | `true` |
| `cleanup_stale_profiles` | `false` |

## DDC write safety

TOML section: `[ddc_safety]`. Configures confirmation and rollback for risky VCP writes. Keep the existing safety behavior unless you have tested your exact monitor, input, and rollback path.

| Setting | Default |
| --- | --- |
| `rollback_timer_enabled` | `true` |
| `rollback_timeout_ms` | `15000` |
| `keep_key` | `"K"` |
| `risky_vcp_codes` | `"04,06,0A,60,D6,DC,14"` |
| `require_confirm_before_risky` | `true` |

## Local metrics

TOML section: `[metrics]`. Controls local diagnostic counters and apply-latency collection. The rolling window is a count of observations.

| Setting | Default |
| --- | --- |
| `enabled` | `true` |
| `collect_latency` | `true` |
| `collect_success_rate` | `true` |
| `rolling_window` | `120` |

## Separate DDC guardrails file

`ddc_guardrails.toml` is separate from the `[ddc_safety]` automation section. It can apply brightness range limits and risky-write confirmation. By default the limits are off; if enabled, both brightness values are bounded to 0–100 and the maximum cannot be below the minimum.

| Setting | Default |
| --- | --- |
| `enabled` | `false` |
| `min_brightness` | `15` |
| `max_brightness` | `90` |
| `confirm_risky_writes` | `true` |
