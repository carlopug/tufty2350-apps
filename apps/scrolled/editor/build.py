"""Builds the single-file editor (index.html) from src/editor.html.

Everything the page needs is taken from the app itself, so the editor can never
drift from what the badge accepts:
- the rules of scrolled.json (modes, keys, defaults, choices, limits), read by
  importing apps/scrolled/config.py, effects.py, feeds.py and icons.py (pure
  modules: they run in CPython);
- the few drawing constants of the badge-only modules (ledtext.py, modes/*.py),
  read from the source text;
- the badge texts from apps/scrolled/lang/*.json (error messages, weather words);
- the example scrolled.example.json (never the personal scrolled.json);
- the 37 firmware pixel fonts in fonts/ (.ppf, from pimoroni/tufty2350 romfs/fonts, MIT).

Usage: python build.py [--app <apps/scrolled>] [--fonts <dir with .ppf>] [--out <file>]
"""

from __future__ import annotations

import argparse
import base64
import importlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_APP = HERE.parent  # l'editor sta dentro la cartella dell'app
DEFAULT_FONTS = HERE / "fonts"


def constant(path: Path, name: str):
    m = re.search(r"^%s = (.+?)(?:\s+#.*)?$" % name, path.read_text(encoding="utf-8"), re.M)
    if not m:
        raise SystemExit(f"{name} not found in {path}")
    return eval(m.group(1), {})  # noqa: S307 - a literal from our own source


def app_tables(app: Path) -> dict:
    sys.path.insert(0, str(app))
    try:
        C = importlib.import_module("config")
        E = importlib.import_module("effects")
        F = importlib.import_module("feeds")
        I = importlib.import_module("icons")  # noqa: E741
    finally:
        sys.path.pop(0)
    return {
        "modes": list(C.MODES),
        "directions": list(C.DIRECTIONS),
        "shapes": list(C.SHAPES),
        "effects": list(C.EFFECTS),
        "maxColors": C.MAX_COLORS,
        "endMessage": C.END_MESSAGE,
        "defaultLed": C.DEFAULT_LED,
        "defaultStyle": C.DEFAULT_STYLE,
        "defaultText": C.DEFAULT_TEXT,
        "modeKeys": {k: list(v) for k, v in C.MODE_KEYS.items()},
        "styleModes": list(C.STYLE_MODES),
        "sources": list(C.SOURCES),
        "dstRules": list(C.DST_RULES),
        "defaultNetwork": C.DEFAULT_NETWORK,
        "templates": F.TEMPLATES,
        "every": F.EVERY,
        "fx": {k: getattr(E, k) for k in ("BLINK_MS", "WAVE_MS", "WAVE_STEP", "BOUNCE_MS", "BOUNCE_HOP",
                                          "SHAKE_MS", "TYPE_MS", "TYPE_HOLD")},
        "icons": {k: list(v) for k, v in I.ICONS.items()},
        "iconPalette": I.PALETTE,
        "iconH": I.ICON_H,
        "fallbackFont": constant(app / "ledtext.py", "FALLBACK_FONT"),
        "gradientSpeed": constant(app / "ledtext.py", "GRADIENT_SPEED"),
        "gap": constant(app / "modes" / "fixed.py", "GAP"),
        "spaceW": constant(app / "modes" / "fixed.py", "SPACE_W"),
        "countdownBlink": constant(app / "modes" / "countdown.py", "BLINK_MS"),
        "endSpeed": constant(app / "modes" / "countdown.py", "END_SPEED"),
        "countBlink": constant(app / "modes" / "count.py", "BLINK_MS"),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--app", type=Path, default=DEFAULT_APP)
    parser.add_argument("--fonts", type=Path, default=DEFAULT_FONTS)
    parser.add_argument("--out", type=Path, default=HERE / "index.html")
    args = parser.parse_args()
    app = args.app.resolve()

    template = (HERE / "src" / "editor.html").read_text(encoding="utf-8")
    lang = {}
    for f in sorted((app / "lang").glob("*.json")):
        lang[f.stem] = json.loads(f.read_text(encoding="utf-8"))
    example = (app / "scrolled.example.json").read_text(encoding="utf-8")
    fonts = {p.stem: base64.b64encode(p.read_bytes()).decode("ascii") for p in sorted(args.fonts.glob("*.ppf"))}
    if "yesterday" not in fonts or "sins" not in fonts:
        raise SystemExit(f"firmware fonts not found in {args.fonts}")

    replacements = {
        "/*__APP__*/{}": json.dumps(app_tables(app), ensure_ascii=False),
        "/*__BADGE_LANG__*/{}": json.dumps(lang, ensure_ascii=False),
        '/*__EXAMPLE__*/""': json.dumps(example, ensure_ascii=False),
        "/*__FONTS__*/{}": json.dumps(fonts),
    }
    for marker, value in replacements.items():
        if template.count(marker) != 1:
            raise SystemExit(f"marker {marker!r} not found exactly once in the template")
        template = template.replace(marker, value)

    args.out.write_text(template, encoding="utf-8", newline="\n")
    print(f"{args.out.name}: {args.out.stat().st_size / 1024:.0f} KB, {len(fonts)} fonts")


if __name__ == "__main__":
    main()
