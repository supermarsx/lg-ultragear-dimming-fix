# Make display brightness less distracting

A native Windows utility for LG UltraGear displays that applies an ICC profile and can reapply it when Windows loses the association.
{ .lead }

<div class="docs-actions" markdown>

[Download latest release](https://github.com/supermarsx/lg-ultragear-dimming-fix/releases/latest){ .md-button .md-button--primary }
[Install guide](install.md){ .md-button }
[Screenshots](screenshots.md){ .md-button }
<button id="search-docs" class="md-button docs-search" type="button" aria-haspopup="dialog" hidden>Search the docs</button>

</div>

The app can help with unwanted brightness shifts, particularly in SDR. Results depend on the display model, picture mode and firmware. See [why dimming happens](why.md) for what to compare. It changes Windows color settings; it does not flash your monitor or promise to disable every firmware dimming behavior.

<div class="grid cards" markdown>

- **Get running**

    Choose the standalone EXE or ZIP, check monitor detection, and install with or without the background service.

    [Download & install](install.md)

- **Work from PowerShell**

    Find the commands for install, status, profile generation, service management, and monitor detection.

    [CLI reference](cli.md)

- **Tune one thing at a time**

    Understand ICC presets, SDR/HDR selection, DDC/CI, and where settings live.

    [Profiles & monitor controls](profiles.md)

- **Undo it cleanly**

    Restore the previous profile, troubleshoot reconnects, and know what full uninstall removes.

    [Troubleshooting & rollback](troubleshoot.md)

</div>

This guide describes the [26.8 release](https://github.com/supermarsx/lg-ultragear-dimming-fix/releases/tag/26.8). Check your installed version with `--version` and use the built-in `--help` for the final word on flags. Not affiliated with LG.
