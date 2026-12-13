# Why it helps

If a monitor dims after a bright document sits on screen, then brightens again when you switch windows, it can look as if Windows is moving the brightness slider. It may instead be a change in how the monitor responds to the image. There's no single trigger across all UltraGear displays.

| What you notice | What to compare |
| --- | --- |
| A mostly white app looks dimmer when maximized | Compare a small and a large bright window at the same monitor brightness. Average picture level (APL) is one possible factor. |
| A static document slowly gets darker | Compare the same static desktop with ordinary interaction. Static-content dimming and power saving are distinct from content-dependent peak brightness limits. |
| Brightness changes only in games, video, or HDR | Test one known SDR app first. HDR and Windows Advanced Color may use a different color pipeline. |
| Color or brightness changes after wake/reconnect | Check which profile is associated with that display. Losing an association isn't the same thing as panel dimming. |

## Where the app fits

The app generates or imports an ICC profile and associates that profile with the matching Windows display. Its tuning presets change tonal response, including how near-black, midtones, and highlights are mapped. On some display and app combinations, that can make brightness transitions less noticeable. The optional service handles a Windows problem: reapplying a profile when an association needs refreshing.

The change isn't a firmware patch. It won't necessarily remove hardware brightness limits, and it can alter color accuracy or compress highlight detail. Windows also treats [ICC profiles differently under Advanced Color](https://learn.microsoft.com/en-us/windows/win32/wcs/advanced-color-icc-profiles), so an SDR result does not predict every HDR app.

## A fair comparison

1. Note the display's normal picture mode, brightness, and default Windows profile. Keep those stable for the test.
2. Start on one monitor in SDR. Compare the same document, game scene, or window size with the original profile and the new one. Check dark detail and bright text, not just peak brightness.
3. Start with a subtle tuning preset. If there's no improvement, restore the original profile rather than assuming a stronger preset will help.

Normal on-screen settings such as energy saving and picture mode are worth checking first. The old README also discussed a separate OLED service-menu workaround (CPC/LEA). That is not part of this app or a recommended step here: hidden service options vary by model and can affect panel-care behavior. This guide keeps the tests within Windows and the monitor's normal controls.

[Choose a profile](profiles.md) · [Run diagnostics](troubleshoot.md)
