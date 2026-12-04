# Christmas Live Cue

[日本語の説明](README.md)

Put snowflakes, a growing holly wreath, or a swinging bell on a wall and control the scene live from your PC. You can also try it without a projector. The current build was tested in Chromium; it has not been rechecked on a physical projector.

- **Use it online (no download):** [Open the web app](https://hiro-collab.github.io/christmas-live-cue/) in Google Chrome on your PC. This option needs an internet connection.
- **Use it offline:** Download and extract the Windows ZIP in advance. You’ll be able to run the app without an internet connection. [See the offline setup steps](#use-it-offline).

## Start in your browser

1. [Open the app](https://hiro-collab.github.io/christmas-live-cue/), select **English** if needed, then click **Open projection window**. If Chrome blocks the pop-up, allow it for this site and try again.
2. Back in the control window, select **Snow**, **Holly**, or **Bell**, then click **Start projection**. The startup guide disappears from the projection window when the scene begins.
3. Use **Pause** to hold the current image or **Blackout** (**Esc**) to stop and turn the output black. **Resume from black** brings the scene back.

Switch **English** / **日本語** on the opening screen or at the top of the control panel. Both use the same URL. If you switch while projecting, you will be asked before the projection stops. Setup, scene selection, playback, and blackout are available in English; some advanced controls and the technical guide remain in Japanese.

Press a key or click it on the keyboard diagram. Current settings are shown above the diagram. Text size and wreath zoom are available without opening **Details** (**P**).

If the image appears reversed, see [how to adjust it during projection](#use-a-projector).

![Keyboard-first control panel with Details closed](gallery/operator.jpg)

## What you can project

**Snow**: White crystals drift, turn, and twinkle. Choose the color of the halo with **Q–I**. Adjust flake size with **[ / ]** (hold to keep adjusting; default 0.5). **A** hides the message by setting its size to zero; **K** makes it larger than the projection width.

![Snowflakes, with a tinted halo in the corner](gallery/snow.jpg)

**Holly**: Grow a wreath with leaves and red berries. **O** shakes the entire wreath. **Z** holds or resumes growth; **C** grows it again from the start. **[ / ]** retract and grow the ribbon. Wreath zoom changes the projected size without changing growth.

![Holly wreath, with a partly open variation in the corner](gallery/holly.jpg)

**Bell**: Give the bell one swing with **← / →**. The lighting cues sit together: **H** surrounding glow, **J** warm flash, **K** star flash, and **L** bell light. **G** switches between metal and glass. **5–7** select fade, swipe, or radial for the next pattern change; **T** cycles through them.

![Golden bell, with a glass variation in the corner](gallery/bell.jpg)

## Use it offline

[Download the ZIP](https://github.com/hiro-collab/christmas-live-cue/raw/refs/heads/main/Christmas-Live-Cue.zip), extract it, and open **`Start.html`** in Chrome. Keep the other files in the same folder. No internet connection is needed once the ZIP is extracted.

Check the version on the opening screen, at the top of the control panel, or in `VERSION.txt` in the extracted folder.

## Use a projector

1. Connect the projector to your PC. In Windows, press **Win+P** and choose **Extend**.
2. On the app’s opening screen, check **Start with a black screen (for live shows)**, then click **Open projection window**.
3. Move just the projection window to the projector display. Double-click the output or press **F** in that window for full screen (**Shift+F** in Snow or Holly with 3 key rows on). Keep the controls on your PC display.
4. In the control window, pick a scene and click **Start projection**. Check the image from the audience side. If it is mirrored or upside down, tap **0** on the number row, or click **0** on the keyboard diagram, while the image is showing. Each press cycles through normal → left/right → up/down → both axes. Stop when the text reads correctly. Only the projected image flips; the controls stay upright.

## For creators

[Shared projection web-app baseline](PROJECTION-BASELINE.md) documents what future apps should inherit from Halloween and Christmas.

## Support

I don’t accept individual feature or modification requests or provide help with operating the app.

## Credits and license

**Make it your own.** You can change the text or colors in the control panel without editing any code. To change the effects themselves, you can edit the files in the extracted ZIP or the source on GitHub.

Created by **mamo**. The original code, documentation, and snowflake artwork are [MIT licensed](LICENSE). If you redistribute the code or a substantial portion of it, keep the copyright notice and the full license text. No on-screen credit is required when projecting. See [RIGHTS.md](RIGHTS.md) for third-party materials and exceptions.
