# How it works

The current release is one native Rust executable. The interactive menu and CLI share the same implementation. No separate scripting runtime is needed to run the release. The optional distribution MSI installs the same executable and a Start Menu shortcut; profile and service setup still happens inside the app.

## Components

| Crate | Responsibility |
| --- | --- |
| `lg-cli` | Command parsing, elevation and the interactive menu, including ICC and DDC/CI tools. |
| `lg-core` | TOML config, automation rules, snapshots and shared state. |
| `lg-monitor` | WMI display discovery and Windows monitor configuration APIs for DDC/CI. |
| `lg-profile` | ICC generation, inspection and Windows Color System associations. |
| `lg-notify` | Windows toast notifications. |
| `lg-service` | Windows Service Control Manager integration and display/session event handling. |

## Profile path

1. The tool discovers displays with WMI, then chooses a substring or regular expression against the reported names. Check `detect` before using a broad pattern.
2. It selects a base profile and tuning preset, generates an ICC with `cmx` or uses a supplied profile, then installs it into the Windows color store.
3. Windows Color System associates the profile with matching display device keys. A reapply can disassociate and reassociate it and request a color refresh. Refresh broadcasts and the Windows Calibration Loader are configurable.
4. The service listens for device arrival/removal, display topology changes, unlock and logon. It debounces those events and reapplies when needed. It is not a continuous brightness polling loop.

DDC/CI is a separate route. It uses the Windows Monitor Configuration APIs (`dxva2.dll`) to read or write monitor VCP values. A WMI match does not prove that the same monitor is reachable by DDC through a dock or adapter.

## Where files live

| Item | Usual location |
| --- | --- |
| Installed service binary | `%ProgramData%\LG-UltraGear-Monitor\lg-ultragear-dimming-fix.exe` |
| Config | `%ProgramData%\LG-UltraGear-Monitor\config.toml`; confirm with `config path`. |
| Automation and state | Under the app's ProgramData directory; use `automation path` for the rules file. |
| Installed ICC profiles | `%WINDIR%\System32\spool\drivers\color`; names depend on preset, custom profile and per-monitor generation. |
| Release ZIP contents | EXE, version file, README and license. ICC profiles are generated or supplied at runtime. |

## Privileges and diagnostics

Installing a system color profile or registering a service needs administrator rights. The service runs as LocalSystem. UAC elevation is not the same as a signature or proof of provenance. Use the [official release and its SHA-256](install.md#verify-the-download).

Use `probe` and `service status` for a first check. Export bundles only when useful; they can contain settings and local state. Don't publish unredacted bundles or logs.

[Configuration reference](configuration.md) · [Build and release workflow](build.md)
