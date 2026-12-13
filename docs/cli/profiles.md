# ICC & monitor commands

Profile generation and direct DDC/CI hardware commands are different operations. Work on a copy or select a specific display before applying changes.

## ICC commands

```powershell
.\lg-ultragear-dimming-fix.exe icc from-toml --output .\preview.icm
.\lg-ultragear-dimming-fix.exe icc validate --input .\preview.icm --detailed
.\lg-ultragear-dimming-fix.exe icc inspect --input .\preview.icm
```

| Subcommand | Options and behavior |
| --- | --- |
| `from-toml` | Requires `--output`. Optional `--input`, `--preset`, `--gamma`, `--luminance`, `--monitor-name`, `--serial`, `--manufacturer-id`, `--product-code`, `--device-key`. |
| `validate`, `inspect` | `--input FILE`, optional `--detailed`. |
| `normalize` | `--input FILE --output FILE`; rewrites the ICC through the parser. |
| `set-tag` | `--input FILE --output FILE --signature SIG`, optional `--type-signature SIG`; choose either `--payload-hex` or `--payload-text`. Work on a copy. |
| `remove-tag` | `--input FILE --output FILE --signature SIG`; removes the named tag from the output. |
| `import-i1` | `--input FILE`, optional `--output FILE`; imports and normalizes a profile exported from i1Profiler. |
| `optimize` | Optional `--input`, `--output`, `--tuning-preset`, `--gamma`, `--luminance`; `--apply` changes the active profile and can use `--pattern` / `--regex`. `--save-config` persists changes when using the default config path. |

## DDC/CI commands

Use `ddc list` and `ddc map` before making any change. Unlike ICC profile commands, DDC writes can change settings on the monitor itself.

| Purpose | Subcommands |
| --- | --- |
| Discovery | `list`, `map`, `version` |
| Read current values | `color-preset`, `display-mode`, `get-vcp CODE` |
| Change settings | `brightness VALUE`, `set-color-preset VALUE`, `set-display-mode VALUE`, `set-vcp CODE VALUE` |
| Reset settings | `reset-brightness-contrast`, `reset-color` |

Target the intended display with `--pattern` where `--help` lists it. VCP codes are hexadecimal; the value argument for a write is numeric. Support varies by monitor and connection. See [monitor controls](../profiles.md#direct-monitor-controls) before using writes or resets.

## ICC recipes

Generate examples to new files before applying them. The steps below don't change the active display profile:

```powershell
.\lg-ultragear-dimming-fix.exe icc optimize --tuning-preset anti_dim_balanced --output .\balanced.icm
.\lg-ultragear-dimming-fix.exe icc optimize --tuning-preset reader_balanced --luminance 160 --output .\reader.icm
.\lg-ultragear-dimming-fix.exe icc optimize --tuning-preset color_ycbcr444 --output .\ycbcr-style.icm
.\lg-ultragear-dimming-fix.exe icc optimize --tuning-preset unyellow_aggressive --output .\cooler-white.icm
.\lg-ultragear-dimming-fix.exe icc optimize --tuning-preset anti_fade_punch --output .\contrast.icm
```

Only add `--apply` when you want to affect a real display. Target it with a pattern you already checked using `detect`. Only add `--save-config` if you want to persist the overrides.

To validate or convert an existing profile without touching the original:

```powershell
.\lg-ultragear-dimming-fix.exe icc validate --input .\input.icc --detailed
.\lg-ultragear-dimming-fix.exe icc inspect --input .\input.icc --detailed
.\lg-ultragear-dimming-fix.exe icc normalize --input .\input.icc --output .\normalized.icc
.\lg-ultragear-dimming-fix.exe icc import-i1 --input .\i1-export.icc --output .\imported.icc
```
