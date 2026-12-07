"""Checks the editor against the badge code itself (apps/multi_badge).

For the example profiles and for edge cases (accents, separators, long vCards,
numeric and alphanumeric payloads) the page must give exactly what the app gives:
- buildVcard()  == build_vcard() of __init__.py (the rear QR payload);
- fnv1a()       == qr_fingerprint(), qrCacheKey() == qr_cache_key();
- qrMatrix()    == the module matrix of the app's own uQR.py, border included.

The four app functions are taken from __init__.py with ast and run under CPython,
because the module itself needs the badge to import.

Run without -I (Playwright lives in the user site-packages):
    python tests/oracolo.py [index.html]
"""

from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
APP = HERE.parent  # editor/ lives inside apps/multi_badge
sys.path.insert(0, str(APP))
from uQR import ERROR_CORRECT_L, QRCode  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

APP_FUNCTIONS = ("vcard_escape", "build_vcard", "qr_fingerprint", "qr_cache_key")


def app_functions():
    tree = ast.parse((APP / "__init__.py").read_text(encoding="utf-8"))
    body = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in APP_FUNCTIONS]
    missing = set(APP_FUNCTIONS) - {n.name for n in body}
    if missing:
        raise SystemExit("not found in __init__.py: " + ", ".join(sorted(missing)))
    ns = {}
    exec(compile(ast.Module(body=body, type_ignores=[]), "__init__.py", "exec"), ns)  # noqa: S102
    return ns


def uqr_matrix(payload):
    # same calls as generate_qr_bits() in __init__.py
    qr = QRCode(error_correction=ERROR_CORRECT_L, border=4)
    qr.add_data(payload, optimize=0)
    return ["".join("1" if c else "0" for c in row) for row in qr.get_matrix()]


def cases():
    example = json.loads((APP / "badge.example.json").read_text(encoding="utf-8"))
    keys = ("NAME", "FIRST_NAME", "LAST_NAME", "COMPANY", "ROLE", "PHONE", "EMAIL", "WEBSITE")
    profiles = [{k: p.get(k, "") for k in keys} | {"ID": p.get("ID", "")} for p in example["profiles"]]
    p = dict(profiles[-1])
    p.update(NAME="Niccolò Perché; à è ì ò ù, ç", COMPANY="Società Città", ID="Città è più bella!!")
    profiles.append(p)
    p = dict(profiles[0])
    p.update(WEBSITE="https://example.com/" + "x" * 220, COMPANY="Long, Company; Name\\ " * 4, ROLE="a\nb")
    profiles.append(p)
    p = dict.fromkeys(keys, "") | {"NAME": "Solo", "ID": "  --Solo  Name--  "}
    profiles.append(p)
    return profiles


def main():
    page_file = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "index.html"
    f = app_functions()
    profiles = cases()
    payloads = [f["build_vcard"](p) for p in profiles]
    payloads += ["A", "HELLO WORLD:42", "0123456789" * 3, "Città è più bella", "x" * 500]
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page()
        page.goto(page_file.as_uri())
        got = page.evaluate(
            """([profiles, payloads]) => ({
                vcards: profiles.map(buildVcard),
                keys: profiles.map(p => qrCacheKey(p.ID)),
                prints: payloads.map(fnv1a),
                matrices: payloads.map(t => { const m = qrMatrix(t); return m && m.rows.map(r => r.join("")); }),
            })""",
            [profiles, payloads],
        )
        browser.close()

    bad = 0

    def check(what, mine, theirs):
        nonlocal bad
        if mine != theirs:
            bad += 1
            print("DIVERSO", what, repr(mine)[:120], repr(theirs)[:120])

    for i, p in enumerate(profiles):
        check("vcard %d" % i, got["vcards"][i], payloads[i])
        check("cache key %r" % p["ID"], got["keys"][i], f["qr_cache_key"](p["ID"]))
    for i, t in enumerate(payloads):
        check("fingerprint %d" % i, got["prints"][i], f["qr_fingerprint"](t))
        check("qr %d" % i, got["matrices"][i], uqr_matrix(t))
    n = len(profiles) * 2 + len(payloads) * 2
    print("%d controlli: %d uguali, %d diversi" % (n, n - bad, bad))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
