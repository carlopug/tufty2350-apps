# Scrolled

*[Italiano](scrolled.it.md)*

A LED sign for the Tufty 2350, inspired by the LED sign apps for smartphones. The screen
becomes a matrix of round or square LEDs. On it you get scrolling text with colours and
effects, a clock, a countdown, a counter, pixel art, and live text from the internet.

![Scrolled: an icon in a text sign, the wave effect, a countdown](images/scrolled.png)

- Signs are written in a JSON file, `scrolled.json`. On the badge you switch sign and adjust
  speed, effect and LEDs.
- The interface is in **English and Italian**. Error messages use the language of the file.
- It runs at about 30 fps on the badge.

> **Web editor:** [Scrolled Editor](https://carlopug.github.io/tufty2350-apps/apps/scrolled/editor/)
> edits `scrolled.json` in the browser, with an animated preview of the LED matrix and the same
> checks and error messages as the badge. In Chrome or Edge it saves straight into
> `apps/scrolled` on the badge connected over USB. See [`apps/scrolled/editor`](../apps/scrolled/editor/README.md).

## Buttons

| Button | Action |
|---|---|
| A / C | previous / next sign |
| UP / DOWN | faster / slower (scrolling text) |
| B | pause and play. Countdown and counter: start and stop; at the end of a countdown, start again |
| B (hold) | settings menu for the current sign |
| HOME | back to the launcher |

In the menu, UP/DOWN chooses an item, A/C changes its value with a live preview, and B
closes. The menu items are:
- for the current sign: direction, effect, effect speed, moving colours, LED shape, LED size;
- for the whole app: rear lights (off, on, pulse) and language;
- WiFi state, when a sign needs the network: A/C tries again and downloads the data again;
- reset, which goes back to the values in the file.

### Changes on the badge are temporary

The speed (UP/DOWN) and the settings of the current sign changed from the menu are
**on-the-fly adjustments**: they last until you leave the app or restart the badge. To keep
a change, write it in `scrolled.json`, with the [web editor](../apps/scrolled/editor/README.md) or
by hand. The file is the only place where signs are set for good, as in the other apps of
this repo.

Only the settings of the whole app are saved on the badge (`/state`): rear lights and
language. The app always starts from the sign set by `start` in the file.

## The signs file

The app reads `apps/scrolled/scrolled.json`. If that file is missing it reads
`scrolled.example.json`. To start, use the web editor, or copy the example to
`scrolled.json` and edit the copy.
The personal file is git-ignored.

```json
{
  "language": "en",
  "start": 1,
  "defaults": {"font": "yesterday", "led": {"shape": "round", "pitch": 5}},
  "slots": [
    {"mode": "text", "text": "HELLO MAKERS! [smile]", "colors": ["#7dffb0", "#4dd6ff"], "effect": "wave"},
    {"mode": "clock", "h24": true, "seconds": false},
    {"mode": "countdown", "duration": "05:00", "end_message": "ZERO!"}
  ]
}
```

The check is strict. If something is wrong, the badge shows the line and the reason, for
example `JSON, line 7: missing a comma or '}'` or `sign 2: "speed" must be a number from
1 to 200`.

### File keys

| Key | Meaning | Default |
|---|---|---|
| `slots` | the list of signs (required, at least one) | |
| `language` | `en` or `it`: interface and error messages | `en` |
| `start` | the sign shown at every start, counted from 1 | `1` |
| `defaults` | style and `led` shared by all signs | |
| `network` | clock from the internet, see [below](#time-from-the-internet) | |
| `remote` | the signs downloaded from a web address, see [scrolled-feed.md](scrolled-feed.md) | |

### Sign types (`mode`)

| `mode` | Keys | Defaults |
|---|---|---|
| `text` | `text` (required), `direction` `rtl`/`ltr`/`static`, `speed` 1–200 LEDs per second | `rtl`, `25` |
| `clock` | `h24`, `seconds` | `true`, `true` |
| `countdown` | `duration` `"MM:SS"` or `"HH:MM:SS"`, **or** `target` `"YYYY-MM-DD HH:MM"`; `end_message` | `"ZERO!"` |
| `count` | `start` (seconds, 0–359999), `up` | `0`, `true` |
| `pixelart` | `rows` (texts, up to 64×48, `.` is off) and `palette` (one character → colour) | |
| `feed` | live text from the internet, see [scrolled-feed.md](scrolled-feed.md) | |

`duration` works even if the badge clock is not set. `target` needs the right time.

### Style (every type except `pixelart`)

| Key | Meaning | Default |
|---|---|---|
| `font` | one of the firmware fonts, e.g. `yesterday`, `sins`, `nope` | `yesterday` |
| `size` | `"auto"` or a scale from 1 to 20 | `"auto"` |
| `fill` | with `"auto"`: share of the matrix height used by the letters, 0.2–1.0 | `0.8` |
| `colors` | 1 to 7 colours `"#rrggbb"` or `"#rgb"`. With more than one, the text is a gradient | yellow, pink, blue |
| `moving_gradient` | the gradient flows along the text | `false` |
| `effect` | `none`, `blink`, `wave`, `bounce`, `shake`, `typewriter` | `none` |
| `effect_speed` | 0.25–4 | `1` |

### LEDs (`led`, in a sign or in `defaults`)

| Key | Meaning | Default |
|---|---|---|
| `shape` | `round` or `square` | `round` |
| `pitch` | LED size in screen pixels, 3–12. Smaller means more LEDs: 5 gives 64×48 | `5` |
| `off_color` | colour of the LEDs that are off | `"#141414"` |

### Icons

`[name]` in a text becomes a small LED icon as tall as the letters. Icons work in text
signs, in the countdown end message and in feeds, including downloaded text:

`heart star smile sun moon cloud partly rain snow fog bolt drop fire note coffee bell clock
wifi check cross right left up down euro dollar`

The firmware fonts have no accented letters: write `e'` or use an icon. A name that is not
in the list stays as plain text.

## WiFi

Only signs that need it use the network: feeds, `remote`, or a clock or `target` countdown
when the badge time is not set. Without them the app never turns WiFi on.

The networks are the ones saved by [`wifi_config`](wifi-config.md) (`/secrets.py`, then
`/multi_secrets.py`). The app tries them in order, up to 15 s each, and tries again every
5 minutes. A network reported as not found is tried again within those 15 s, because the
first answer after the radio turns on can be wrong. A wrong password moves on at once. The app never blocks while it connects or downloads.

### Time from the internet

```json
"network": {"utc_offset": 1, "dst": "eu"}
```

| Key | Meaning | Default |
|---|---|---|
| `ntp` | `true`: always set the time from the internet; `false`: never | only if the time is not set |
| `utc_offset` | hours from UTC, −12 to 14 (also `5.5`) | `0` |
| `dst` | `eu` for European summer time, or `none` | `none` |

### Live data

Weather (Open-Meteo), exchange rates (Frankfurter) and text from your own web address:
see [scrolled-feed.md](scrolled-feed.md).

## Tests

```sh
python dev_checks/check_scrolled_config.py
```

It checks the parsing of `scrolled.json` with desktop CPython: valid and broken files, line
numbers, both languages, effects, time formats, icons and feed text.
