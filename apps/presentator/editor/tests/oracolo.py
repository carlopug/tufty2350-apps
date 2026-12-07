"""Checks the editor against the badge code itself (apps/presentator/comandi.py).

For every case (a comandi.json text), every PC layout (it/us/uk) and every badge
language (en/it), the page's carica() must give exactly what comandi.carica()
gives on the badge: same file error, same group/command names, same bytes for the
dongle, same error message and same description line.

It also checks that the editor's model does not change the meaning of a file:
- document -> text written by the editor -> comandi.carica() gives the same result;
- for the examples the written JSON is identical (as data) to the original;
- "convert to macro" produces the same bytes as the simple command.

Run without -I (Playwright lives in the user site-packages):
    PYTHONIOENCODING=utf-8 python tests/oracolo.py [extra comandi.json ...]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

# lingua.py opens lang/*.json without an encoding: on the badge that is UTF-8,
# on Windows it would be cp1252. Re-run in UTF-8 mode, like the badge.
if not sys.flags.utf8_mode:
    import subprocess
    sys.exit(subprocess.run([sys.executable, "-X", "utf8", *sys.argv], check=False).returncode)

HERE = Path(__file__).resolve().parent
APP = HERE.parent.parent  # editor/ lives inside apps/presentator
PAGE = (HERE.parent / "index.html").as_uri()
sys.path.insert(0, str(APP))
import comandi as C  # noqa: E402
import lingua as L  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402


def group(*cmds, name="G"):
    return json.dumps({"groups": [{"name": name, "commands": list(cmds)}]}, ensure_ascii=False)


COMMANDS = [
    {"name": "accents", "text": "àèéìòù € £ ° § ~ ` ¬ ¦ áéíóú ÁÉ"},
    {"name": "plus", "keys": "CTRL+PLUS PIU SHIFT+plus"},
    {"name": "media+mod", "keys": "CTRL+VOLUP"},
    {"name": "media", "keys": "VOLUP volgiu MUTE PLAY NEXTTRACK TRACCIAPREC"},
    {"name": "steps+url", "steps": [["keys", "A"]], "url": "x"},
    {"steps": [["keys", "A"]], "url": "x"},
    {"name": "pause float", "steps": [["pause", 500.5]]},
    {"name": "pause bool", "steps": [["pause", True]]},
    {"name": "pause big", "steps": [["pausa", 99999], ["pause", -5]]},
    {"name": "empty text", "text": ""},
    {"name": "step wait", "steps": [["wait", 3]]},
    {"name": "step num", "steps": [[5, "x"]]},
    {"name": "step list", "steps": [[["a"], "x"]]},
    {"name": "step object", "steps": [[{"a": 1}, "x"]]},
    {"name": "steps empty", "steps": []},
    {"name": "steps one", "steps": [["keys"]]},
    {"name": "steps str", "steps": "keys"},
    {"name": "step empty value", "steps": [["text", ""]]},
    {"name": "all step types", "steps": [["keys", "WIN+R"], ["pause", 500], ["text", "calc"], ["keys", "ENTER"],
                                         ["url", "https://x.it"], ["open", "notepad"], ["tasti", "F5"],
                                         ["testo", "ok"], ["pausa", 10], ["apri", "calc"]]},
    {"name": "wait float", "open": "notepad", "wait": 1.5},
    {"name": "wait null", "open": "notepad", "wait": None},
    {"name": "wait bool", "open": "notepad", "wait": True},
    {"name": "wait str", "open": "notepad", "wait": "100"},
    {"name": "wait alone", "keys": "A", "wait": 5},
    {"name": "unknown", "link": "http"},
    {"nome": 5, "tasti": "WIN"},
    {"name": "many keys", "keys": "WIN ALT+F4 ctrl+shift+t a A 1 ! ? é è ò"},
    {"name": "lone plus", "keys": "A +"},
    {"name": "combo plus", "keys": "CTRL++"},
    {"name": "k2", "keys": "CTRL+SHIFT+ESC F12 MAIUSC+TAB altgr+e GUI CONTROL+INS"},
    {"name": "spaces", "keys": "   "},
    {"name": "k4", "keys": "CTRL+FOO"},
    {"name": "k5", "keys": "FOO+A"},
    {"name": "k6", "keys": "WIN+CTRL"},
    {"name": "k7", "keys": "SHIFT+#"},
    {"name": "k8", "keys": "ctrl+é"},
    {"name": "ß", "keys": "ß"},
    {"name": "long", "text": "a" * 2990},
    {"name": "too long", "text": "a" * 3000},
    {"name": "crlf", "text": "a\r\nb"},
    {"name": "tab", "text": "a\tb"},
    {"name": "desc", "text": "0123456789 0123456789\n0123456789 0123456789"},
    {"name": "desc30", "text": "012345678901234567890123456789"},
    {"name": "emoji", "text": "ok 😀"},
    {"name": "everything", "url": "https://x.it/a?b=%d", "open": "notepad", "wait": 200, "text": "hi", "keys": "ENTER"},
    {"name": "open+text", "open": "notepad", "text": "hi"},
    {"name": "only name"},
    {"name": "url empty", "url": ""},
    {"name": "url num", "url": 5},
    {"name": "text cr only", "text": "\r"},
    {"name": "percent", "text": "100% %s %d"},
    5,
    [],
    "str",
    None,
]

TEXTS = {
    "broken (simulator)": '{"gruppi": [\n  {"nome": "Siti",\n   "comandi": [\n     {"nome": "Google" "url": "https://www.google.it"}\n   ]}\n]}\n',
    "wrong entries (simulator)": ('{"gruppi": [{"nome": "Prove", "comandi": ['
                                  '{"nome": "Valida", "tasti": "WIN+D"},'
                                  '{"nome": "Tasto sconosciuto", "tasti": "CTRL+PIPPO"},'
                                  '{"nome": "Carattere tilde", "testo": "a~b"},'
                                  '{"nome": "Campo sbagliato", "link": "https://x.it"}]}]}\n'),
    "trailing comma obj": '{"groups": [{"name": "a", "commands": [],}]}',
    "trailing comma arr": '{"groups": [{"name": "a", "commands": [{"name": "x", "keys": "A"},]}]}',
    "missing bracket": '{"groups": [{"name": "a", "commands": [{"name": "x", "keys": "A"}}]}',
    "newline in string": '{"groups": [{"name": "a\nb", "commands": []}]}',
    "unclosed": '{"groups": [{"name": "abc',
    "truncated": '{"groups": [',
    "empty": "",
    "after": '{"groups": []} x',
    "bad value": '{"groups": [{"name": abc, "commands": []}]}',
    "key not string": "{groups: []}",
    "top list": "[1, 2]",
    "groups not list": '{"groups": 5}',
    "no groups": '{"groups": []}',
    "no commands": '{"groups": [{"name": "x"}]}',
    "group not dict": '{"groups": [5]}',
    "empty group": '{"groups": [{"name": "x", "commands": []}]}',
    "group no name": '{"groups": [{"commands": [{"keys": "A"}]}, {"name": 7, "commands": []}]}',
    "NaN": '{"groups": [{"name": "x", "commands": [{"name": "a", "open": "n", "wait": NaN}]}]}',
    "exp number": '{"groups": [{"name": "x", "commands": [{"name": "a", "open": "n", "wait": 1e3}]}]}',
    "leading zero": '{"groups": [{"name": "x", "commands": [{"name": "a", "open": "n", "wait": 01}]}]}',
    "raw tab": '{"groups": [{"name": "x", "commands": [{"name": "a", "text": "x\ty"}]}]}',
    "dup keys": '{"groups": [{"name": "x", "commands": [{"name": "a", "name": "b", "keys": "A"}]}]}',
    "mixed langs": '{"groups": [{"nome": "G", "commands": [{"nome": "x", "tasti": "A", "name": "y"}]}], "extra": 1}',
    "escapes": '{"groups": [{"name": "q\\"\\u00e8\\/", "commands": [{"name": "\\ud83d\\ude00", "text": "a\\nb\\\\"}]}]}',
    "unicode escape bad": '{"groups": [{"name": "\\u00g0", "commands": []}]}',
    "true false null": '{"groups": [{"name": null, "commands": [{"name": true, "keys": "A"}]}]}',
    "spaces only": "   \n  ",
    "number top": "5",
}


def python_result(text: str, layout: str):
    C.imposta_layout(layout)
    gruppi, err = C.carica(text)
    if err:
        return {"error": err}
    return {"groups": [{"name": g["nome"], "items": [
        {"name": v["nome"], "hex": v["dati"].hex() if v["dati"] is not None else None,
         "err": v["errore"], "info": v["info"]} for v in g["comandi"]]} for g in gruppi]}


JS_RESULT = """([text, layout, lang]) => {
  const r = PE.carica(text, layout, lang);
  if (r.error) return {error: r.error};
  return {groups: r.groups.map(g => ({name: g.name, items: g.items.map(v => ({
    name: v.name, hex: PE.hex(v.bytes && !v.err ? v.bytes : null), err: v.err, info: v.info}))}))};
}"""

# document -> text written by the editor (null when the editor shows the "fix the JSON" view)
JS_REWRITE = """(text) => {
  const r = PE.carica(text, "us", "en");
  if (r.error && !r.noGroup) return null;
  return PE.docToText(PE.docFromRaw(PE.pyJsonLoads(text)));
}"""

# simple commands: hex of the command and of its "convert to macro" version
JS_CONVERT = """([raw, layout]) => {
  const c = PE.cmdFromRaw(raw);
  if (c.kind !== "simple") return null;
  const a = PE.compileSafe(PE.cmdToRaw(c, "en"), layout);
  const m = {kind: "macro", name: c.name, steps: PE.simpleToSteps(c), extra: c.extra};
  const b = PE.compileSafe(PE.cmdToRaw(m, "en"), layout);
  const back = PE.stepsToSimple(m.steps);
  return [a.error ? "E:" + a.error.key : PE.hex(a.bytes), b.error ? "E:" + b.error.key : PE.hex(b.bytes), back !== null];
}"""


def main() -> int:
    cases = {}
    for name in ("comandi.example.json", "comandi.example.it.json", "comandi.json"):
        p = APP / name
        if p.exists():
            cases[name] = p.read_text(encoding="utf-8")
    for extra in sys.argv[1:]:
        cases[Path(extra).name] = Path(extra).read_text(encoding="utf-8")
    cases.update(TEXTS)
    cases["single commands"] = group(*COMMANDS)
    for i, c in enumerate(COMMANDS):
        cases[f"command {i}"] = group(c)
    cases["italian keys"] = json.dumps({"gruppi": [{"nome": "G", "comandi": [
        {"nome": "x", "tasti": "INVIO", "attesa": 3}, {"nome": "y", "passi": [["pausa", 5], ["tasti", "VOLSU"]]}]}]})

    failures = 0
    checks = 0
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(PAGE)
        for lang in ("en", "it"):
            L.carica(lang, cartella=str(APP / "lang"))
            for layout in ("it", "us", "uk"):
                for name, text in cases.items():
                    py = python_result(text, layout)
                    js = page.evaluate(JS_RESULT, [text, layout, lang])
                    checks += 1
                    if py != js:
                        failures += 1
                        print(f"DIFF [{lang}/{layout}] {name}")
                        print("   py:", json.dumps(py, ensure_ascii=False)[:600])
                        print("   js:", json.dumps(js, ensure_ascii=False)[:600])
        print(f"carica: {checks - failures}/{checks} identical")

        # the editor's rewrite keeps the meaning (and, for the examples, the data)
        L.carica("en", cartella=str(APP / "lang"))
        bad = 0
        n = 0
        for name, text in cases.items():
            out = page.evaluate(JS_REWRITE, text)
            if out is None:
                continue
            n += 1
            for layout in ("it", "us", "uk"):
                if python_result(out, layout) != python_result(text, layout):
                    bad += 1
                    print(f"REWRITE CHANGES MEANING [{layout}] {name}\n{out[:400]}")
                    break
            if name.startswith("comandi.") and json.loads(out) != json.loads(text):
                bad += 1
                print(f"REWRITE CHANGES DATA {name}")
        print(f"rewrite: {n - bad}/{n} unchanged")

        # what the editor shows live (caricaObj of its model) == carica() of the text it saves
        live_bad = 0
        for name, text in cases.items():
            for layout in ("it", "us", "uk"):
                same = page.evaluate("""([text, layout]) => {
                  const r = PE.carica(text, "us", "en");
                  if (r.error && !r.noGroup) return true;
                  const doc = PE.docFromRaw(PE.pyJsonLoads(text));
                  const a = PE.caricaObj(PE.docToRaw(doc), layout, "en"), b = PE.carica(PE.docToText(doc), layout, "en");
                  const norm = (x) => JSON.stringify(x, (k, v) => (k === "error" && v && v.key ? v.key : v));
                  return norm(a) === norm(b);
                }""", [text, layout])
                if not same:
                    live_bad += 1
                    print(f"LIVE VIEW DIFFERS [{layout}] {name}")
        print(f"live view: {'OK' if not live_bad else live_bad}")
        bad += live_bad
        failures += bad

        # convert to macro: same bytes
        raws = list(COMMANDS)
        for name in ("comandi.example.json", "comandi.example.it.json", "comandi.json"):
            if name in cases:
                d = json.loads(cases[name])
                for g in d.get("groups", d.get("gruppi", [])):
                    raws += g.get("commands", g.get("comandi", []))
        conv_bad = 0
        conv_n = 0
        for raw in raws:
            for layout in ("it", "us", "uk"):
                r = page.evaluate(JS_CONVERT, [raw, layout])
                if r is None:
                    continue
                conv_n += 1
                a, b, back = r
                if a != b and not a.startswith("E:"):
                    conv_bad += 1
                    print(f"CONVERT DIFF [{layout}] {raw}: {a[:60]} / {b[:60]}")
        print(f"convert: {conv_n - conv_bad}/{conv_n} same bytes")
        failures += conv_bad
        browser.close()
    print("OK" if not failures else f"{failures} FAILURES")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
