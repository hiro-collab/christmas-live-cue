# Christmas Live Cue

[日本語の説明](README.md) · **[Open on a PC (English / 日本語)](https://hiro-collab.github.io/christmas-live-cue/)**

Put snowflakes, a growing holly wreath, or a swinging bell on a wall and control the scene live from your PC. You can also try it without a projector. Tested in Google Chrome on Windows; other browsers have not been tested.


## Start in your browser

1. [Open the app](https://hiro-collab.github.io/christmas-live-cue/), select **English** if needed, then click **Open projection window**. If Chrome blocks the pop-up, allow it for this site and try again.
2. Back in the control window, select **Snow**, **Holly**, or **Bell**, then click **Start projection**. The startup guide disappears from the projection window when the scene begins.
3. Use **Pause** to hold the current image or **Blackout** (**Esc**) to stop and turn the output black. **Resume from black** brings the scene back.

Switch **English** / **日本語** on the opening screen or at the top of the control panel. Both use the same URL. If you switch while projecting, you will be asked before the projection stops. Setup, scene selection, playback, and blackout are available in English; some advanced controls and the technical guide remain in Japanese.

Use the top keyboard diagram for live cues. The keys can also be clicked. Use the lower settings for preparation and fine adjustments.

## What you can project

**Snow**: Snow crystals drift, change size independently, and twinkle using a redrawn 128×128×60 texture array, with centre, size, and variable-speed rotation timed against the reference motion. Passing flakes light up the message. Snow now starts at about one-third of its previous displayed size; the minimum and maximum are unchanged. Press **V** to show or hide it.

![Snowflakes, with a soft-particle variation in the corner](gallery/snow.jpg)

**Holly**: Grow a wreath of leaves and red berries. Use the wreath zoom on the control panel to change its projected size without altering growth. The message size can extend beyond the screen edges. **O** shakes the left branches, **Shift+O** the right, **N** extends the ribbon, **/** retracts it, and **V** toggles the message.

![Holly wreath, with a partly open variation in the corner](gallery/holly.jpg)

**Bell**: Swing the bell; press **W** for a warm flash, **K** for a star flash, or **G** to switch between metal and glass. Choose a transition with **5** (fade), **6** (swipe), or **7** (radial). **T** cycles through them. **N** toggles the bell light and **L** toggles the surrounding glow.

![Golden bell, with a glass variation in the corner](gallery/bell.jpg)

## Use it offline

[Download the ZIP](https://github.com/hiro-collab/christmas-live-cue/raw/refs/heads/main/Christmas-Live-Cue.zip), extract it, and open **`Start.html`** in Chrome. Keep the other files in the same folder. No internet connection is needed once the ZIP is extracted.

## Use a projector

1. In Windows, press **Win+P** and choose **Extend**.
2. On the app’s opening screen, check **Start with a black screen (for live shows)**, then click **Open projection window**.
3. Move just the projection window to the projector display. Double-click the output or press **F** in that window for full screen (**Shift+F** in Snow or Holly with 3 key rows on). Keep the controls on your PC display.

## For creators

[Shared projection web-app baseline](PROJECTION-BASELINE.md) documents what future apps should inherit from Halloween and Christmas.

## Credits and license

Created by **mamo**. The original code, documentation, and snowflake artwork are [MIT licensed](LICENSE). See [RIGHTS.md](RIGHTS.md) for third-party materials and exceptions.
