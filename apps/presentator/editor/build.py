"""Builds the single-file editor (index.html) from src/editor.html.

Everything the page needs is taken from the app itself, so the editor can never
drift from what the badge accepts:
- keyboard tables (layouts it/us/uk, named/media keys, modifiers, payload limit)
  read by importing apps/presentator/comandi.py (it runs in CPython);
- the badge texts from apps/presentator/lang/*.json (error messages, titles, legend);
- the two examples comandi.example.json / comandi.example.it.json
  (never the personal comandi.json, never chiave.txt);
- the firmware pixel fonts nope/yesterday/sins (.ppf, Pimoroni tufty2350, MIT).

Usage: python build.py [--app <apps/presentator>] [--fonts <dir with .ppf>] [--out <file>]
"""

from __future__ import annotations

import argparse
import base64
import importlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_APP = HERE.parent  # editor/ lives inside apps/presentator
DEFAULT_FONTS = HERE / "fonts"
FONT_NAMES = ("nope", "yesterday", "sins")
EXAMPLES = {"en": "comandi.example.json", "it": "comandi.example.it.json"}


def load_comandi(app: Path):
    """Imports comandi.py of the app (with its lingua/protocollo modules)."""
    sys.path.insert(0, str(app))
    try:
        return importlib.import_module("comandi")
    finally:
        sys.path.pop(0)


def keyboard_tables(app: Path) -> dict:
    C = load_comandi(app)
    layouts = {}
    for code in C.LAYOUTS:
        layouts[code] = {ch: list(v) for ch, v in C.costruisci_layout(code).items()}
    return {
        "layouts": layouts,
        "layoutOrder": list(C.LAYOUTS),
        "named": C.TASTI_NOMINATI,
        "media": C.TASTI_MEDIA,
        "modifiers": C.MODIFICATORI,
        "plus": list(C.TASTO_PIU),
        "aliases": C._ALIAS,  # noqa: SLF001 - the editor must use the very same table
        "maxPayload": C.P.MAX_PAYLOAD,
        "openWait": 1000,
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
    examples = {k: json.loads((app / name).read_text(encoding="utf-8")) for k, name in EXAMPLES.items()}
    fonts = {n: base64.b64encode((args.fonts / (n + ".ppf")).read_bytes()).decode("ascii") for n in FONT_NAMES}

    replacements = {
        "/*__KEYBOARD__*/{}": json.dumps(keyboard_tables(app), ensure_ascii=False),
        "/*__BADGE_LANG__*/{}": json.dumps(lang, ensure_ascii=False),
        "/*__EXAMPLES__*/{}": json.dumps(examples, ensure_ascii=False),
        "/*__FONTS__*/{}": json.dumps(fonts),
    }
    for marker, value in replacements.items():
        if template.count(marker) != 1:
            raise SystemExit(f"marker {marker!r} not found exactly once in the template")
        template = template.replace(marker, value)

    args.out.write_text(template, encoding="utf-8", newline="\n")
    print(f"{args.out.name}: {args.out.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
