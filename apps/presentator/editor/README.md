# Presentator Editor

*[Italiano](README.it.md)*

A visual editor for the `comandi.json` of the [`presentator`](../../../README.md#presentator--presentator_dongle)
app, in a single HTML page.

**Open it online:** <https://carlopug.github.io/tufty2350-apps/apps/presentator/editor/>

It works offline too: download [`index.html`](index.html) and open it in a browser. The page
is also on the badge, in `apps/presentator/editor/`. Nothing is sent to a server, and the page
has no external dependencies except the Mona Sans web font for the interface (the system font
is used without a network).

## What it does

- Add, duplicate, delete and reorder groups and commands, and move a command to another group.
- Each command is **simple** (address, program + wait, text, keys) or a **macro** (steps that
  can be reordered). "Simple → Macro" converts without changing what reaches the dongle (same
  bytes). "Macro → Simple" works only when the steps allow it.
- A key pad inserts modifiers, named keys, F1–F12 and media keys in the selected field. The
  names are in English or Italian, following the language of the file keys.
- **Live checks with the same messages as the badge.** For each command it shows:
  - error or "ready";
  - bytes used out of 6000;
  - which PC keyboards (IT/US/UK) it works with;
  - which characters the chosen keyboard cannot type.

  It also flags long names that the badge cuts and characters missing from the font.
- **320×240 preview** of the "Send commands" and "Commands > group" screens, with the real
  firmware fonts. ▲/▼/A/B are clickable. B on a valid command shows "Typing on the PC…", on a
  command with errors it shows "Invalid entry", like the badge.
- **Broken JSON:** the editor shows the error as the badge would ("JSON, line N: …"), with the
  text to fix and a "Go to line" button.
- The language of the file keys (EN `groups/name/keys…` or IT `gruppi/nome/tasti…`) stays the
  one of the opened file, and can be changed in "Keys in the file".
- English and Italian interface. The preview uses the same language, with the texts taken from
  the app's `lang/*.json`.

The **PC keyboard layout** and the badge language are not in the JSON: they are chosen on the
badge, in "Language and keyboard". In the editor the layout is used only for the checks. It
defaults to IT with the Italian interface and to US otherwise, as on the badge, and the choice
is remembered.

## Using it with the badge

1. Connect the Tufty over USB and double-press reset, so it shows up as a drive.
2. In **Chrome or Edge**, click **Open app folder…** and pick `apps/presentator` on that drive.
   The folder is accepted only if it contains `comandi.py`, `comandi.mpy` or
   `comandi.example.json`.
3. Edit, then **Save**: `comandi.json` goes straight into the folder.
4. Eject the drive and press reset on the badge.

Other browsers cannot write to a folder. There, **Save** downloads `comandi.json`: copy it to
`apps/presentator/`. The editor never changes the examples and never reads `chiave.txt`.

## Rebuilding the page

`index.html` is generated. The editable source is `src/editor.html`, and `build.py` fills in:
- the keyboard tables, by **importing the app's `comandi.py`**: it/us/uk layouts, named and
  media keys, modifiers, key aliases, the 6000-byte limit;
- the badge texts from `apps/presentator/lang/*.json`;
- the two examples `comandi.example.json` and `comandi.example.it.json`, never the personal
  `comandi.json`;
- the firmware pixel fonts `nope`, `yesterday` and `sins` in `fonts/`.

```sh
python apps/presentator/editor/build.py            # -> apps/presentator/editor/index.html
python apps/presentator/editor/tests/oracolo.py    # editor vs. the app's comandi.py (Playwright + Chromium)
```

Rebuild the page whenever `apps/presentator` changes. The test compares the page with the
real `comandi.carica()` on the examples and about 85 edge cases, with 3 keyboards and 2
languages:
- file errors, names, bytes for the dongle, messages and description line must be identical;
- a file written again by the editor must mean the same to the badge;
- "convert to macro" must give the same bytes;
- the state shown live in the editor must match `carica()` on the saved text.

## Files

| File | Content |
|---|---|
| `index.html` | the whole editor; fonts, keyboard tables, texts and examples are embedded |
| `src/editor.html` | the source of the page |
| `build.py` | builds `index.html` from the source and the app |
| `tests/oracolo.py` | compares the editor with the app's `comandi.py` |
| `NOTE-TECNICHE.md` | technical notes in Italian: what the editor reproduces and how |
| `fonts/` | the firmware pixel fonts (`.ppf`) and their licence |

## Credits and licences

- Editor: [MIT](../../../LICENSE), like the rest of this repo.
- Firmware pixel fonts (`.ppf`), from [pimoroni/tufty2350](https://github.com/pimoroni/tufty2350)
  (`romfs/fonts`), © Pimoroni Ltd, MIT ([licence](fonts/LICENSE-tufty2350.txt)).
