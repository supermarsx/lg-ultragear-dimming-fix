# LG UltraGear Dimming Fix

A native Windows utility for reducing unwanted brightness shifts on LG UltraGear monitors. It applies an ICC profile and can reapply it with an optional Windows service. Results vary by model and picture mode.

[![Download latest release](https://img.shields.io/badge/Download-Latest_release-6244A6?style=flat-square&logo=github)](https://github.com/supermarsx/lg-ultragear-dimming-fix/releases/latest)
[![Documentation](https://img.shields.io/badge/Read-Documentation-6244A6?style=flat-square)](https://supermarsx.github.io/lg-ultragear-dimming-fix/)

**Quick start:** On x64 Windows 10 or 11, download the EXE (or unzip the archive), then run it. Choose **Detect monitors**, then **Install profile only** to try it without a background service, or **Install (profile + service)** for persistence. Installing requires administrator rights.

## Guides

- [Download and installation](docs/install.md)
- [CLI reference](docs/cli.md)
- [ICC profiles and DDC/CI](docs/profiles.md)
- [Troubleshooting and rollback](docs/troubleshoot.md)
- [Build from source](docs/build.md)

The original 27GS60QC-B color profile was created by [StuffAround](https://github.com/StuffAround/LG_27GS60QC-B_AutodimmingFix). The current app generates its own profiles. Not affiliated with LG. [MIT license](license.md).
