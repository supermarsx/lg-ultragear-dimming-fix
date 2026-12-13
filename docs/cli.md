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

[Installation, status, service, tray, and diagnostics →](cli/operations.md)

## Configuration and bundles

[Settings, automation and backup commands →](cli/automation.md)

## ICC commands

[Profile generation, tag utilities and monitor commands →](cli/profiles.md)

## ICC recipes

[Examples for generating profiles without applying them →](cli/profiles.md#icc-recipes)
