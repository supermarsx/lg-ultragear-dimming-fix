# Screenshots

The Windows app is terminal-based. These are captures of the actual app, not an interactive demo. Options and device status can vary by version and display setup.

## Original main menu

![Original app main menu showing profile, service and monitor status, plus install, uninstall and maintenance choices](assets/app-original.webp){ width="613" loading="lazy" }

*Original project screenshot. This older build used different menu labels; follow the [current install guide](install.md) for today's steps.*

## ICC Studio

![ICC Studio in version 26.8, showing the active profile and tuning presets and the profile tools menu](assets/icc-studio.svg){ width="708" loading="lazy" }

Open **ICC Studio** to inspect and tune profiles. See [ICC commands](cli/profiles.md#icc-commands) for the corresponding CLI.

## DDC/CI Studio

![DDC/CI Studio in version 26.8, showing discovery, brightness, and monitor-control menu options](assets/ddc-studio.svg){ width="708" loading="lazy" }

Start with discovery and mapping. The [monitor controls guide](profiles.md#direct-monitor-controls) explains the difference between DDC/CI writes and Windows ICC changes.

## Service Diagnostics

![Service Diagnostics in version 26.8, showing the diagnostic menu and empty event history on a clean Windows runner](assets/service-diagnostics.svg){ width="807" loading="lazy" }

Use this screen to inspect the reapply service and its event history. See [Troubleshooting](troubleshoot.md) for what to check after a reconnect.

*These three views were captured from the released 26.8 executable on a clean Windows runner. No monitor was attached, and the capture did not install a profile or service or write monitor settings.*
