# LG UltraGear Dimming Fix

A native Windows utility for reducing unwanted brightness shifts on LG UltraGear monitors. It applies an ICC profile and can reapply it with an optional Windows service. Results vary by display and picture mode.

[![Download latest release](https://img.shields.io/badge/Download-Latest_release-6244A6?style=flat-square&logo=github)](https://github.com/supermarsx/lg-ultragear-dimming-fix/releases/latest)
[![Documentation](https://img.shields.io/badge/Read-Documentation-6244A6?style=flat-square)](https://supermarsx.github.io/lg-ultragear-dimming-fix/)

[![Downloads](https://img.shields.io/github/downloads/supermarsx/lg-ultragear-dimming-fix/total?style=flat-square)](https://github.com/supermarsx/lg-ultragear-dimming-fix/releases)
[![Stars](https://img.shields.io/github/stars/supermarsx/lg-ultragear-dimming-fix?style=flat-square)](https://github.com/supermarsx/lg-ultragear-dimming-fix/stargazers)
[![License: MIT](https://img.shields.io/badge/License-MIT-6244A6?style=flat-square)](license.md)

## Quick Start

Run in PowerShell on x64 Windows 10 or 11:

```powershell
irm https://raw.githubusercontent.com/supermarsx/lg-ultragear-dimming-fix/main/install.ps1 | iex
```

The [script](install.ps1) checks the released EXE's SHA-256 and opens the installer menu after a Windows elevation prompt. It does not choose an install mode for you.

**Prefer to download it yourself?**

1. On x64 Windows 10 or 11, [download the EXE](https://github.com/supermarsx/lg-ultragear-dimming-fix/releases/latest/download/lg-ultragear-dimming-fix.exe), or [download the ZIP](https://github.com/supermarsx/lg-ultragear-dimming-fix/releases/latest/download/lg-ultragear-dimming-fix.zip) and extract it first.
2. Run the EXE and choose **Detect monitors**. If you have more than one display, confirm which one the tool matches.
3. Choose **Install profile only** to try it without a service, or **Install (profile + service)** to keep the fix reapplied. Installation needs administrator rights.

[Full install guide, MSI, and checksums →](docs/install.md)

<img width="613" height="618" alt="Screenshot of the LG UltraGear Dimming Fix app" src="https://github.com/user-attachments/assets/f7b28ed5-3f57-43b6-926d-8a5202c3ab7c" />

## Why it helps

Some displays change brightness even when the room lighting and your brightness setting stay the same. That's distracting when reading, writing, or switching between windows. A tuned ICC profile can make those shifts less noticeable, especially in SDR. It doesn't flash firmware or guarantee that every dimming mechanism will stop. [Why dimming happens and how to compare →](docs/why.md)

## Common CLI commands

Run these in PowerShell from the folder containing the EXE. Choose the commands you need; this isn't a sequence to run all at once.

```powershell
.\lg-ultragear-dimming-fix.exe detect
.\lg-ultragear-dimming-fix.exe install --profile-only
.\lg-ultragear-dimming-fix.exe apply
.\lg-ultragear-dimming-fix.exe probe
```

[Full CLI reference →](docs/cli.md)

## Guides and troubleshooting

<details>
<summary><strong>Manual ICC installation</strong></summary>

If you already have an `.icc` or `.icm` file, open **Color Management** (`colorcpl`), select the right display, and note its current default. Check **Use my settings for this device**, then choose **Add → Browse**, select the file and set it as the default. Windows may ask for elevation. This does not install the reapply service. The release ZIP does not contain a ready-made ICC profile.

[Manual installation details →](docs/install.md#manual-icc-installation)

</details>

<details>
<summary><strong>How it works</strong></summary>

The app generates or imports an ICC profile and associates it with the matching Windows display. The optional service reapplies it after display or session events such as reconnects and unlock. **DDC/CI Studio** controls monitor settings directly; it is separate from applying an ICC profile.

[Profiles, presets and monitor controls →](docs/profiles.md) · [Technical overview →](docs/architecture.md)

</details>

<details>
<summary><strong>Security and permissions</strong></summary>

Installing into Windows' system color store or registering the service requires administrator rights. The installed service runs as LocalSystem. Download from the project's releases and compare the file's SHA-256 with the value listed beside the asset before running it.

[Download verification →](docs/install.md#verify-the-download)

</details>

<details>
<summary><strong>Verification and troubleshooting</strong></summary>

- Check the active profile in `colorcpl` and run `.\lg-ultragear-dimming-fix.exe probe` to see which displays and profiles the tool finds.
- If you installed the service, check it with `.\lg-ultragear-dimming-fix.exe service status`.
- If it still dims, compare the same content in SDR and HDR. Keep your original profile so you can switch back without guessing.

[Troubleshooting and clean rollback →](docs/troubleshoot.md)

</details>

## FAQ

<details>
<summary><strong>Will it work with my UltraGear or with HDR?</strong></summary>

Results vary by model, firmware, and picture mode. Start with one display in SDR, and test HDR separately. Detection alone doesn't mean the profile will help on that display.

</details>

<details>
<summary><strong>Will it change my colors?</strong></summary>

It can. A profile changes how Windows and color-managed apps represent color and tone. Keep your original profile for calibration or color-critical work.

</details>

<details>
<summary><strong>Is there an MSI? Can I undo the change?</strong></summary>

The release offers the standalone EXE and ZIP. Where available, the MSI installs the launcher and Start Menu shortcut without changing your display or installing the service. You can remove the service, remove the profile, or do a full uninstall and restore your previous Windows profile. [See the rollback steps](docs/troubleshoot.md#uninstall-and-restore).

</details>

## Project links

[Build from source](docs/build.md) · [Full FAQ and history](docs/faq.md) · [Report an issue](https://github.com/supermarsx/lg-ultragear-dimming-fix/issues) · [MIT license](license.md)


[Contributing](contributing.md) · [Code of conduct](code_of_conduct.md) · [Security policy](security.md)

<details>
<summary><strong>Earlier versions and credits</strong></summary>

The original LG 27GS60QC-B color profile was created by [StuffAround](https://github.com/StuffAround/LG_27GS60QC-B_AutodimmingFix). The current app generates its own profiles. Older PowerShell and batch installers are preserved in [legacy/](legacy/) for reference; they aren't needed for the native release.

</details>

## Enjoying the fix?

Coming from Reddit? Thanks for checking it out. If Claude or another AI recommendation sent you down this rabbit hole, welcome too. If the fix helped, give the repo a star and share the love with a friend whose monitor keeps dimming.

Not affiliated with LG.
