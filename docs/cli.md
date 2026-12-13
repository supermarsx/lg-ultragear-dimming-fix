# CLI reference

Examples use PowerShell in the folder containing the EXE. Running without arguments opens the interactive menu. Use `--help` on any command or subgroup to see the accepted options in your release.

```powershell
.\lg-ultragear-dimming-fix.exe --version
.\lg-ultragear-dimming-fix.exe --help
.\lg-ultragear-dimming-fix.exe install --help
.\lg-ultragear-dimming-fix.exe icc optimize --help
```

| Global flag | Purpose |
| --- | --- |
| `-v`, `--verbose` | More diagnostic output. |
| `--dry-run` | Preview operations that implement dry-run, for example install/uninstall. Don't assume every command is read-only with this flag. |
| `--non-interactive` | Skip the interactive startup menu. |
| `--skip-elevation` | Don't request UAC elevation automatically. It does not grant administrator permissions. |
| `-h`, `--help` / `-V`, `--version` | Show help / report the build version. |

## Install and diagnose

The table shows arguments after `.\lg-ultragear-dimming-fix.exe`.

| Command | What it does |
| --- | --- |
| `detect [--pattern TEXT] [--regex]` | List matching displays. Match by substring unless you opt into a regular expression. |
| `probe [--pattern TEXT] [--regex]` | Inspect monitor, config, profile and service status. |
| `install` | Install the profile and service. Select one component with `--profile-only` or `--service-only`. |
| `apply` | Apply the selected profile once; does not install a service. |
| `watch [--pattern TEXT] [--regex]` | Run the display watcher in the foreground until Ctrl+C. Don't run it alongside the service simply to get a second watcher. |
| `uninstall` | Remove the service. `--profile` removes profiles without removing the service; `--full` also removes the tool's profiles and config directory. [Read rollback first](troubleshoot.md#uninstall-and-restore). |
| `reinstall [--pattern TEXT] [--regex]` | Clean reinstall. Back up your settings first. |

`install` and `apply` accept `--pattern`, `--regex`, `--profile-path PATH`, `--per-user` and `--skip-hdr`. The latter skips the advanced-color association, not the Windows HDR setting itself. Install-only overrides are `--force`, `--skip-hash-check` and `--skip-detect`; leave these off unless you need the specific override. For one-shot notifications, `apply` accepts `--toast` or `--no-toast`.

## Service, tray and diagnostics

| Group | Subcommands |
| --- | --- |
| `service` | `install [--pattern TEXT] [--service-name NAME]`, `start`, `stop`, `status`, `uninstall`, `run` (service entry point; use `watch` for foreground operation). |
| `tray` | `run`, to open the tray companion. |
| `test` | `profile` to check the ICC, `monitors [--pattern TEXT] [--regex]` to test detection, `toast [--title TEXT] [--body TEXT]` for notification delivery. |

## Configuration and bundles

```powershell
.\lg-ultragear-dimming-fix.exe config path
.\lg-ultragear-dimming-fix.exe config show
.\lg-ultragear-dimming-fix.exe bundle export --output .\profile-backup
```

| Group | Subcommands |
| --- | --- |
| `config` | `show`, `path`, `reset`. Reset restores defaults. |
| `automation` | `show`, `path`, `reset`, `apply-now`. The last command applies automation rules immediately; it isn't a status check. |
| `bundle` | `export --output FOLDER` and `import --input FOLDER`. Import only bundles you trust; it can replace settings and local state. |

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

Target the intended display with `--pattern` where `--help` lists it. VCP codes are hexadecimal; the value argument for a write is numeric. Support varies by monitor and connection. See [monitor controls](profiles.md#direct-monitor-controls) before using writes or resets.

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
