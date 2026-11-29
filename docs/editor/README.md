# Multi Badge Editor

A visual editor for the `badge.json` of the [`multi_badge`](../../README.md#multi_badge) app,
in a single HTML page.

**Open it online:** <https://carlopug.github.io/tufty2350-apps/editor/>

It works offline too: download [`index.html`](index.html) and open it in a browser. Nothing is
sent to a server, and the page has no external dependencies except the Mona Sans web font for
the interface (the system font is used without a network).

## What it does

- Edit profiles (add, duplicate, delete, reorder) and the shared layout settings.
- Live preview of the 320×240 screen, drawn with the badge's own fonts and layout rules.
  - Click ▲/▼ to change profile and B to flip the badge.
  - The QR code is identical, pixel for pixel, to the one the badge generates.
  - The part of the screen that the field you are editing changes is highlighted.
- Warnings for the problems the badge would hide:
  - vCard too long for the QR code, or QR modules only 1 px wide;
  - text shrunk to fit;
  - characters the badge fonts do not have (the firmware fonts have no accented letters);
  - missing logos;
  - duplicate IDs.
- English and Italian interface (switch in the top-right corner).

## Using it with the badge

1. Connect the Tufty over USB and double-press reset, so it shows up as a drive.
2. In **Chrome or Edge**, click **Open app folder** and pick `apps/multi_badge` on that drive
   (picking the drive itself also works).
3. Edit, then **Save**: `badge.json` and any new logo go straight into the folder.
4. Eject the drive and press reset on the badge.

Other browsers cannot write to a folder. There, **Save** downloads `badge.json` and the new
logos: copy them to `apps/multi_badge/` and `apps/multi_badge/assets/logos/`.

## Files

| File | Content |
|---|---|
| `index.html` | the whole editor; fonts, QR encoder and example are embedded |
| `NOTE-TECNICHE.md` | technical notes in Italian: `badge.json` format, `.af` font format, drawing rules measured on the simulator, QR details |
| `fonts/OFL-*.txt` | licences of the embedded fonts |

## Credits and licences

- Editor: [MIT](../../LICENSE), like the rest of this repo.
- Embedded badge fonts, in the Alright Fonts (`.af`) format that the Badgeware firmware uses,
  as distributed by Pimoroni with the firmware. All three are under the SIL Open Font
  License 1.1:
  - DynaPuff, © The DynaPuff Project Authors ([licence](fonts/OFL-DynaPuff.txt));
  - Indie Flower, © The Indie Flower Authors ([licence](fonts/OFL-IndieFlower.txt));
  - Mona Sans, © The Mona Sans Project Authors ([licence](fonts/OFL-MonaSans.txt)).
- QR encoder: [qrcode-generator](https://github.com/kazuhikoarase/qrcode-generator) by
  Kazuhiko Arase (MIT, header kept in the page). Its mask selection is replaced with the one
  from uQR, so that the result matches the badge.
