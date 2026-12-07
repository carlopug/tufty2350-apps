"""Confronta il controllo dell'editor con quello vero del badge.

Per molti file scrolled.json (validi e sbagliati) esegue:
- config.parse() dell'app, con CPython (la lingua dei messaggi come in config.load());
- parseConfig() della pagina, in Chromium (Playwright).
Errore: lo stesso messaggio. File valido: la stessa configurazione.
Poi per ogni file valido: aperto nell'editor e riscritto (docToText), deve dare
ancora la stessa configurazione sul badge.

Uso: python tests/oracolo.py [index.html]
"""

from __future__ import annotations

import copy
import json
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent.parent
APP = HERE.parent  # editor/ sta dentro apps/scrolled
os.chdir(APP)
sys.path.insert(0, str(APP))
import config as C  # noqa: E402
import lingua as L  # noqa: E402


def badge(text):
    L.carica(C.guess_language(text) or L.PREDEFINITA)
    cfg, err = C.parse(text)
    return {"err": err, "cfg": norm(cfg) if cfg else None}


def norm(v):
    if isinstance(v, float) and v.is_integer():
        return int(v)
    if isinstance(v, (list, tuple)):
        return [norm(x) for x in v]
    if isinstance(v, dict):
        return {k: norm(x) for k, x in v.items()}
    return v


WEIRD = [None, True, False, 0, 1, 2.5, -3, 400, 1e9, "", " ", "x", "auto", "#fff", "#12345g", "#ff0000",
         [], ["#fff"], ["#fff"] * 8, {}, {"shape": "square"}, "05:00", "1:02:03", "00:00", "61:00", "1:60",
         "2026-12-31 10:00", "2026-12-31 10:00:05", "1999-01-01 00:00", "2026-13-01 00:00", "2026-12-31",
         "rtl", "static", "wave", "url", "weather", "exchange", "eur", "EURO", "https://x.org/a", "ftp://x",
         "https://a b", "eu", "none", "round", 0.2, 0.19, 4, 4.5, 12, 3.0, 30, 86400, 86401, 359999]
SLOT_KEYS = ["mode", "text", "direction", "speed", "font", "size", "fill", "colors", "moving_gradient", "effect",
             "effect_speed", "led", "h24", "seconds", "duration", "target", "end_message", "start", "up", "rows",
             "palette", "source", "url", "field", "template", "every", "lat", "lon", "name", "from", "to", "nope"]
BASE = {
    "text": {"mode": "text", "text": "HI [heart]"},
    "clock": {"mode": "clock"},
    "countdown": {"mode": "countdown", "duration": "01:00"},
    "count": {"mode": "count"},
    "pixelart": {"mode": "pixelart", "rows": ["AB", "B."], "palette": {"A": "#f00", "B": "#00ff00"}},
    "feed_url": {"mode": "feed", "source": "url", "url": "https://x.org/t"},
    "feed_weather": {"mode": "feed", "source": "weather", "lat": 1, "lon": 2},
    "feed_exchange": {"mode": "feed", "source": "exchange", "from": "EUR", "to": "USD"},
}


def cases():
    out = [(APP / "scrolled.example.json").read_text(encoding="utf-8")]
    for lang in ("en", "it"):
        for base in BASE.values():
            for k in SLOT_KEYS:
                for v in WEIRD:
                    s = copy.deepcopy(base)
                    s[k] = v
                    out.append(json.dumps({"language": lang, "slots": [s]}))
                s = copy.deepcopy(base)
                if k in s and k != "mode":
                    del s[k]
                    out.append(json.dumps({"language": lang, "slots": [s]}))
        for k, vals in {
            "led": [{"pitch": 3}, {"pitch": 2}, {"pitch": 7.5}, {"off_color": "#000"}, {"x": 1}, [], "round"],
            "network": [{"ntp": True}, {"ntp": 1}, {"utc_offset": 14.5}, {"utc_offset": -12}, {"dst": "us"}, {"tz": 1}, []],
            "remote": [{"url": "https://x.org/s.json"}, {"url": "https://x"}, {"every": 5}, {"url": "https://x", "every": 4}, {"url": "x"}, "x"],
            "defaults": [{"font": "sins"}, {"led": {"shape": "square"}}, {"effect": "wave", "colors": ["#fff", "#000"]}, {"mode": "text"}, {"size": 0}, []],
            "start": [0, 1, 2, 1.0, 1.5, True, "1"],
            "language": ["it", "en", "fr", 3, None],
            "slots": [[], {}, [1], None],
            "extra": [1],
        }.items():
            for v in vals:
                d = {"language": lang, "slots": [BASE["text"], BASE["clock"]]}
                d[k] = v
                out.append(json.dumps(d))
    out += ['{"slots": [{"mode": "text", "text": "a"},]}', '{"slots": [{"mode": "text" "text": "a"}]}', "[1, 2]", "",
            '{"slots": [{"mode": "text", "text": "a\nb"}]}', '{"slots": [{"mode": "text", "text": NaN}]}',
            '{"language": "it", "slots": [{"mode": "count", "start": 1e2}]}', '{"slots": [{"mode": "count", "start": Infinity}]}',
            '{"slots": [{"mode": "text", "text": "a", "speed": 1e400}]}', '{"a": 1} x']
    return out


def main():
    page_file = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "index.html"
    texts = cases()
    expected = [badge(t) for t in texts]
    bad = 0
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(page_file.resolve().as_uri())
        got = pg.evaluate("""(texts) => texts.map((t) => {
            const r = SE.parseConfig(t);
            return { err: r.err, cfg: r.cfg ? JSON.parse(JSON.stringify(r.cfg)) : null };
        })""", texts)
        for t, e, g in zip(texts, expected, got):
            if e != g:
                bad += 1
                if bad <= 15:
                    print("DIVERSO:", t[:160].replace("\n", " "))
                    print("  badge :", json.dumps(e)[:300])
                    print("  editor:", json.dumps(g)[:300])
        valid = [t for t, e in zip(texts, expected) if e["cfg"]]
        rewritten = pg.evaluate("""(texts) => texts.map((t) => {
            SE.setDocument(t, "test");
            return SE.currentText();
        })""", valid)
        rt_bad = 0
        for t, w in zip(valid, rewritten):
            if badge(t) != badge(w):
                rt_bad += 1
                if rt_bad <= 5:
                    print("RISCRITTO DIVERSO:", t[:160], "\n  ->", w[:300])
        b.close()
    print(f"{len(texts)} file: {len(texts) - bad} uguali, {bad} diversi; "
          f"{len(valid)} validi riscritti: {len(valid) - rt_bad} uguali, {rt_bad} diversi")
    if errs:
        print("errori nella pagina:", errs[:5])
    sys.exit(1 if bad or rt_bad or errs else 0)


if __name__ == "__main__":
    main()
