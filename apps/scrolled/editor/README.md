# Scrolled Editor

*[Italiano](README.it.md)*

A visual editor for the `scrolled.json` of the [Scrolled](../../../docs/scrolled.md) app, in a single
HTML page.

**Open it online:** <https://carlopug.github.io/tufty2350-apps/apps/scrolled/editor/>

It works offline too: download [`index.html`](index.html) and open it in a browser. Nothing is
sent to a server. The only external request is the Mona Sans web font of the interface; without
a network the system font is used.

## What it does

- **Signs:** add, duplicate, delete and reorder them. Each sign has a type: text, clock,
  countdown, counter, pixel art or feed. Changing the type keeps colours, font and LEDs.
- **A form for each type.** Every setting can stay "default" (left out of the file and taken
  from `defaults`) or have its own value:
  - **text:** text with `[name]` icons, inserted with a click, direction and speed;
  - **style:** font (the 37 firmware pixel fonts), size, fill, 1 to 7 colours, moving colours,
    effect and its speed;
  - **LEDs:** shape, size and colour of the LEDs that are off;
  - **countdown:** a duration, or a date and time;
  - **pixel art:** drawn on a grid, with an editable palette and size, or typed as rows;
  - **feed:** web address and JSON field, weather (latitude, longitude, name) or exchange rate,
    with text template and interval.
- **File settings:** badge language and first sign, shared defaults, `network` (time from the
  internet, time zone, European summer time) and `remote` (signs downloaded from a web address).
- **Animated 320×240 preview** that redraws the LED matrix like the badge: firmware fonts, LED
  shape, gradients (also moving), effects and icons, the clock with the PC time, countdown and
  counter running, feeds with sample data. A and C change sign, B pauses. With a broken file,
  the preview shows the badge's error screen.
- **The same checks and the same messages as the badge.**
  - In the list, a red dot marks a sign the badge would reject, an orange dot one that is
    accepted with warnings.
  - Warnings: characters the font does not have, names in square brackets that are not icons,
    fonts that do not exist.
- **Broken JSON:** the editor shows the text with the badge's error (`JSON, line N: …`) and a
  **Go to line** button. **Use the text** goes back to the form once the file is valid.
- Settings it does not know are kept, shown with a **Remove** button.
- English and Italian interface. Errors use the language of the file, as on the badge.

## Using it with the badge

1. Connect the Tufty over USB and double-press reset, so it shows up as a drive.
2. In **Chrome or Edge**, click **Open app folder…** and pick `apps/scrolled` on that drive.
   The folder is accepted only if it contains `config.py`, `config.mpy` or
   `scrolled.example.json`.
3. Edit, then **Save**: `scrolled.json` goes straight into the folder. The example file is
   never touched.
4. Eject the drive and press reset on the badge.

Other browsers cannot write to a folder. There, **Save** downloads `scrolled.json`: copy it to
`apps/scrolled/`.

## Rebuilding the page

`index.html` is generated. The editable source is `src/editor.html`, and `build.py` fills in:
- the rules of `scrolled.json`, by importing the app's pure modules (`config.py`, `effects.py`,
  `feeds.py`, `icons.py`): modes, keys, allowed values, defaults, icons;
- a few drawing constants of the badge modules, read from their source (`ledtext.py`,
  `modes/*.py`);
- the badge texts from `apps/scrolled/lang/*.json`;
- the example `scrolled.example.json`, never the personal `scrolled.json`;
- the 37 firmware pixel fonts in `fonts/`.

```sh
python apps/scrolled/editor/build.py            # -> apps/scrolled/editor/index.html
python apps/scrolled/editor/tests/oracolo.py    # editor vs. the app's config.py (Playwright + Chromium)
```

Rebuild the page whenever `apps/scrolled` changes. The test generates about 28,000 files,
valid and broken, in English and Italian. It checks that the editor and the real `config.py`
give the same error or the same configuration on each one. Then it reopens every valid file
in the editor, writes it again and checks that the badge reads it the same way.

## Files

| File | Content |
|---|---|
| `index.html` | the whole editor; fonts, rules, texts and example are embedded |
| `src/editor.html` | the source of the page |
| `build.py` | builds `index.html` from the source and the app |
| `tests/oracolo.py` | compares the editor with the app's `config.py` |
| `NOTE-TECNICHE.md` | technical notes in Italian: what the editor reproduces and how |
| `fonts/` | the firmware pixel fonts (`.ppf`) and their licence |

## Credits and licences

- Editor: [MIT](../../../LICENSE), like the rest of this repo.
- Firmware pixel fonts (`.ppf`), from [pimoroni/tufty2350](https://github.com/pimoroni/tufty2350)
  (`romfs/fonts`), © Pimoroni Ltd, MIT ([licence](fonts/LICENSE-tufty2350.txt)).
