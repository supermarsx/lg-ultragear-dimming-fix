# Installation & runtime commands

Run these from the folder containing the EXE. Use the [CLI overview](../cli.md) for global flags.

## Install and diagnose

The table shows arguments after `.\lg-ultragear-dimming-fix.exe`.

| Command | What it does |
| --- | --- |
| `detect [--pattern TEXT] [--regex]` | List matching displays. Match by substring unless you opt into a regular expression. |
| `probe [--pattern TEXT] [--regex]` | Inspect monitor, config, profile and service status. |
| `install` | Install the profile and service. Select one component with `--profile-only` or `--service-only`. |
| `apply` | Apply the selected profile once; does not install a service. |
| `watch [--pattern TEXT] [--regex]` | Run the display watcher in the foreground until Ctrl+C. Don't run it alongside the service simply to get a second watcher. |
| `uninstall` | Remove the service. `--profile` removes profiles without removing the service; `--full` also removes the tool's profiles and config directory. [Read rollback first](../troubleshoot.md#uninstall-and-restore). |
| `reinstall [--pattern TEXT] [--regex]` | Clean reinstall. Back up your settings first. |

`install` and `apply` accept `--pattern`, `--regex`, `--profile-path PATH`, `--per-user` and `--skip-hdr`. The latter skips the advanced-color association, not the Windows HDR setting itself. Install-only overrides are `--force`, `--skip-hash-check` and `--skip-detect`; leave these off unless you need the specific override. For one-shot notifications, `apply` accepts `--toast` or `--no-toast`.

## Service, tray and diagnostics

| Group | Subcommands |
| --- | --- |
| `service` | `install [--pattern TEXT] [--service-name NAME]`, `start`, `stop`, `status`, `uninstall`, `run` (service entry point; use `watch` for foreground operation). |
| `tray` | `run`, to open the tray companion. |
| `test` | `profile` to check the ICC, `monitors [--pattern TEXT] [--regex]` to test detection, `toast [--title TEXT] [--body TEXT]` for notification delivery. |
