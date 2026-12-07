"""Builds the single-file editor (index.html) from src/editor.html.

Inlines, so the page works offline and from file:// with no fetch():
- the firmware's .af fonts (base64)
- badge.example.json and example.png of the multi_badge app (never the real badge.json)
- the patched qrcode-generator library from vendor/

Usage: python build.py [--app <path to apps/multi_badge>] [--fonts <dir with .af>]
"""

from __future__ import annotations

import argparse
import base64
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_APP = HERE.parent  # editor/ lives inside apps/multi_badge
DEFAULT_FONTS = HERE / "fonts"
FONT_NAMES = ("DynaPuff-Medium.af", "IndieFlower-Regular.af", "MonaSans-Medium.af")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--app", type=Path, default=DEFAULT_APP)
    parser.add_argument("--fonts", type=Path, default=DEFAULT_FONTS)
    parser.add_argument("--out", type=Path, default=HERE / "index.html")
    args = parser.parse_args()

    template = (HERE / "src" / "editor.html").read_text(encoding="utf-8")
    fonts = {name: base64.b64encode((args.fonts / name).read_bytes()).decode("ascii") for name in FONT_NAMES}
    example = json.loads((args.app / "badge.example.json").read_text(encoding="utf-8"))
    logo = base64.b64encode((args.app / "assets" / "logos" / "example.png").read_bytes()).decode("ascii")
    qrlib = (HERE / "vendor" / "qrcode-generator-1.4.4.patched.js").read_text(encoding="utf-8")

    replacements = {
        "/*__QRLIB__*/": qrlib,
        "/*__FONTS__*/{}": json.dumps(fonts),
        "/*__EXAMPLE_JSON__*/{}": json.dumps(example, ensure_ascii=False),
        '/*__EXAMPLE_LOGO__*/""': json.dumps(logo),
    }
    for marker, value in replacements.items():
        if template.count(marker) != 1:
            raise SystemExit(f"marker {marker!r} not found exactly once in the template")
        template = template.replace(marker, value)

    args.out.write_text(template, encoding="utf-8", newline="\n")
    print(f"{args.out.name}: {args.out.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
