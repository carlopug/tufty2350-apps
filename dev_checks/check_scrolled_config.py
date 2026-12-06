"""Controllo desktop di apps/scrolled/config.py (lettura e controllo di scrolled.json).

    python dev_checks/check_scrolled_config.py   (dalla radice del repo)

Stampa OK se tutto passa. Nessun hardware: config.py, jsoncheck.py e lingua.py
non usano le API Badgeware.
"""
import json
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(QUI, "..", "apps", "scrolled")
sys.path.insert(0, APP)
os.chdir(APP)  # sul badge la cartella di lavoro e' quella dell'app (lang/, file di esempio)

import config as C  # noqa: E402
import timefmt as T  # noqa: E402
import effects as E  # noqa: E402
import feeds as F  # noqa: E402
import lingua as L  # noqa: E402
import icons as I  # noqa: E402

TESTS = []


def test(f):
    TESTS.append(f)
    return f


def parse(d, lang="en"):
    L.carica(lang)
    return C.parse(json.dumps(d) if not isinstance(d, str) else d)


def ok(d):
    cfg, err = parse(d)
    assert err is None, err
    return cfg


def errore(d, *pezzi, lang="en"):
    cfg, err = parse(d, lang)
    assert cfg is None and err, "doveva fallire: %r" % (d,)
    for p in pezzi:
        assert p in err, "%r non contiene %r" % (err, p)
    return err


TXT = {"mode": "text", "text": "CIAO"}


@test
def esempio_valido():
    with open(C.EXAMPLE) as f:
        cfg, err = C.parse(f.read())
    assert err is None, err
    modes = [s["mode"] for s in cfg["slots"]]
    for m in C.MODES:
        assert m in modes, "l'esempio deve mostrare la modalita' " + m


@test
def default_applicati():
    s = ok({"slots": [TXT]})["slots"][0]
    assert s["led"] == {"shape": "round", "pitch": 5, "off_color": (20, 20, 20)}
    assert s["font"] == "yesterday" and s["size"] == "auto" and s["direction"] == "rtl"
    assert "edge" not in s


@test
def defaults_e_sovrascrittura_per_insegna():
    cfg = ok({"defaults": {"led": {"pitch": 6}, "font": "sins"},
              "slots": [TXT, dict(TXT, led={"shape": "square"}, font="nope")]})
    a, b = cfg["slots"]
    assert a["led"]["pitch"] == 6 and a["font"] == "sins"
    assert b["led"] == {"shape": "square", "pitch": 6, "off_color": (20, 20, 20)}
    assert b["font"] == "nope"


@test
def colori_brevi_e_lunghi():
    s = ok({"slots": [dict(TXT, colors=["#f00", "#00FF7f"])]})["slots"][0]
    assert s["colors"] == [(255, 0, 0), (0, 255, 127)]
    errore({"slots": [dict(TXT, colors=["rosso"])]}, "sign 1", "colors", "#rrggbb")
    errore({"slots": [dict(TXT, colors=[])]}, "1 to 7")
    errore({"slots": [dict(TXT, colors=["#fff"] * 8)]}, "1 to 7")


@test
def chiave_sconosciuta_con_insegna():
    errore({"slots": [TXT, dict(TXT, speeed=3)]}, "sign 2", "speeed")
    errore({"slots": [dict(TXT, led={"pitc": 4})]}, "sign 1 > led", "pitc")
    errore({"slots": [{"mode": "clock", "text": "x"}]}, "unknown setting", "text")
    errore({"slots": [TXT], "slot": []}, "file", "slot")
    errore({"slots": [dict(TXT, edge={"on": True})]}, "sign 1", "edge")  # il bordo non c'e' piu'
    errore({"defaults": {"edge": {}}, "slots": [TXT]}, "defaults", "edge")


@test
def valori_fuori_misura():
    errore({"slots": [dict(TXT, speed=0)]}, "speed", "1 to 200")
    errore({"slots": [dict(TXT, led={"pitch": 2})]}, "pitch")
    errore({"slots": [dict(TXT, led={"pitch": 4.5})]}, "pitch")
    errore({"slots": [dict(TXT, direction="up")]}, "rtl, ltr, static")
    errore({"slots": [dict(TXT, moving_gradient="yes")]}, "true or false")
    errore({"slots": [dict(TXT, speed=True)]}, "speed")


@test
def testo_obbligatorio_e_non_vuoto():
    errore({"slots": [{"mode": "text"}]}, "\"text\" is missing")
    errore({"slots": [{"mode": "text", "text": "   "}]}, "must be a text")
    errore({"slots": [{"text": "x"}]}, "\"mode\" is missing")


@test
def lista_insegne():
    errore({}, "slots")
    errore({"slots": []}, "slots")
    errore([1, 2], "object")
    errore({"slots": [TXT], "start": 2}, "start")
    assert ok({"slots": [TXT, TXT], "start": 2})["start"] == 1


@test
def countdown():
    s = ok({"slots": [{"mode": "countdown", "duration": "1:02:03"}]})["slots"][0]
    assert s["duration"] == 3723 and s["end_message"] == C.END_MESSAGE
    s = ok({"slots": [{"mode": "countdown", "target": "2026-12-31 23:59"}]})["slots"][0]
    assert s["target"] == (2026, 12, 31, 23, 59, 0)
    errore({"slots": [{"mode": "countdown"}]}, "duration", "target")
    errore({"slots": [{"mode": "countdown", "duration": "05:00", "target": "2026-12-31 23:59"}]}, "either")
    errore({"slots": [{"mode": "countdown", "duration": "5:75"}]}, "MM:SS")
    errore({"slots": [{"mode": "countdown", "duration": "00:00"}]}, "MM:SS")
    errore({"slots": [{"mode": "countdown", "target": "31/12/2026"}]}, "YYYY-MM-DD")


@test
def pixelart():
    s = ok({"slots": [{"mode": "pixelart", "rows": ["R.", "RRR"], "palette": {"R": "#f00"}}]})["slots"][0]
    assert s["rows"] == ["R..", "RRR"] and s["palette"] == {"R": (255, 0, 0)}
    errore({"slots": [{"mode": "pixelart", "rows": ["RX"], "palette": {"R": "#f00"}}]}, "\"X\"")
    errore({"slots": [{"mode": "pixelart", "rows": []}]}, "rows")
    errore({"slots": [{"mode": "pixelart", "rows": ["R"], "palette": {"RR": "#f00"}}]}, "RR")
    errore({"slots": [{"mode": "pixelart", "rows": ["R"], "palette": {"R": "#f00"}, "font": "sins"}]}, "font")


@test
def json_rotto_con_riga():
    errore('{\n "slots": [\n  {"mode": "text" "text": "x"}\n ]\n}', "line 3", "comma")
    errore('{"slots": [1,]}', "extra comma")


@test
def lingua_dal_file_anche_se_rotto():
    assert C.guess_language('{"language": "it", "slots": [') == "it"
    assert C.guess_language('{"slots": []}') is None
    err = errore({"slots": [dict(TXT, speed=0)]}, "insegna 1", "da 1 a 200", lang="it")
    assert "sign" not in err


@test
def lingue_allineate():
    en = json.load(open("lang/en.json", encoding="utf-8"))
    it = json.load(open("lang/it.json", encoding="utf-8"))
    assert set(en) == set(it)
    # i font del firmware non hanno lettere accentate
    for k, v in it.items():
        assert all(ord(c) < 128 for c in v), "carattere non ASCII in it.json: " + k


@test
def niente_metodi_assenti_in_micropython():
    # CPython li ha, MicroPython no: errore solo sul badge
    vietati = (".ljust(", ".rjust(", ".zfill(", ".center(", ".title(", ".capitalize(", ".expandtabs(")
    for root, _, files in os.walk("."):
        for n in files:
            if n.endswith(".py"):
                testo = open(os.path.join(root, n), encoding="utf-8").read()
                for v in vietati:
                    assert v not in testo, "%s usa %s" % (n, v)


@test
def testi_orologio():
    assert T.clock((2026, 12, 4, 9, 5, 7, 4), True, True) == ("09:05:07", True)
    assert T.clock((2026, 12, 4, 0, 5, 8, 4), False, False) == ("12:05", True)
    assert T.clock((2026, 12, 4, 13, 5, 9, 4), False, False) == ("1:05", False)
    assert T.clock((2021, 1, 1, 0, 0, 0, 4), True, False) == ("--:--", True)  # ora mai impostata


@test
def testi_durata():
    assert T.span(0) == "00:00" and T.span(59) == "00:59" and T.span(3599) == "59:59"
    assert T.span(3600) == "1:00:00" and T.span(86399) == "23:59:59"
    assert T.span(86400 + 3 * 3600 + 4 * 60 + 5) == "1d 03:04"
    assert T.span(-5) == "00:00"


@test
def date_in_secondi():
    import calendar
    for d in ((1970, 1, 1, 0, 0, 0), (2026, 2, 28, 23, 59, 59), (2028, 2, 29, 12, 0, 0),
              (2026, 12, 31, 23, 59, 0), (2099, 12, 31, 23, 59, 59)):
        assert T.epoch(*d) == calendar.timegm(d + (0, 0, 0)), d
    assert T.seconds_until((2026, 12, 31, 23, 58, 0, 3), (2027, 1, 1, 0, 0, 0)) == 120


@test
def effetti():
    for e in E.EFFECTS:
        for i in range(6):
            for t in range(0, 5000, 37):
                dy, vis = E.fx(e, i, 6, t, 1.0, 3)
                assert isinstance(dy, int) and abs(dy) <= 6 and vis in (True, False), (e, i, t)
    assert E.fx("none", 0, 1, 123, 1, 3) == (0, True)
    # macchina da scrivere: all'inizio nessuna lettera, poi tutte
    assert not E.fx("typewriter", 0, 5, 0, 1, 1)[1]
    assert all(E.fx("typewriter", i, 5, 5 * E.TYPE_MS + 1, 1, 1)[1] for i in range(5))
    # l'onda muove davvero le lettere, e non tutte insieme
    ys = [E.fx("wave", i, 6, 300, 1, 3)[0] for i in range(6)]
    assert len(set(ys)) > 1
    ok({"slots": [dict(TXT, effect="wave", effect_speed=2)]})
    errore({"slots": [dict(TXT, effect="spin")]}, "wave")


@test
def scelte_del_menu():
    s = ok({"slots": [TXT]})["slots"][0]
    o = C.with_overrides(s, {"pitch": 6, "shape": "square", "effect": "wave",
                             "direction": "static", "boh": 1})
    assert o["effect"] == "wave" and o["led"]["pitch"] == 6 and o["led"]["shape"] == "square"
    assert o["direction"] == "static" and "boh" not in o
    assert s["led"]["pitch"] == 5 and s["effect"] == "none"  # l'originale non cambia
    assert C.with_overrides(s, {"effect": "spin"})["effect"] == "none"  # valore non piu' valido
    p = ok({"slots": [{"mode": "pixelart", "rows": ["R"], "palette": {"R": "#f00"}}]})["slots"][0]
    assert "effect" not in C.with_overrides(p, {"effect": "wave"})


@test
def fuso_orario_e_ora_legale():
    import calendar
    import time
    for e in (0, 951782400, 1774746000, 1798761599, 4102444799):
        g = time.gmtime(e)
        assert T.from_epoch(e) == (g.tm_year, g.tm_mon, g.tm_mday, g.tm_hour, g.tm_min, g.tm_sec, g.tm_wday), e
    assert T.last_sunday(2026, 3) == 29 and T.last_sunday(2026, 10) == 25 and T.last_sunday(2027, 3) == 28
    # inverno UTC+1, estate UTC+2; cambio alle 01:00 UTC
    assert T.utc_to_local((2026, 12, 4, 20, 0, 0, 4), 1, "eu")[:6] == (2026, 12, 4, 21, 0, 0)
    assert T.utc_to_local((2026, 7, 1, 22, 30, 0, 2), 1, "eu")[:6] == (2026, 7, 2, 0, 30, 0)
    assert T.utc_to_local((2026, 3, 29, 0, 59, 0, 6), 1, "eu")[3] == 1
    assert T.utc_to_local((2026, 3, 29, 1, 0, 0, 6), 1, "eu")[3] == 3
    assert T.utc_to_local((2026, 7, 1, 12, 0, 0, 2), -5, "none")[3] == 7
    assert T.utc_to_local((2026, 1, 1, 0, 0, 0, 3), 5.5, "none")[3:5] == (5, 30)
    assert calendar.weekday(2026, 12, 4) == T.from_epoch(T.epoch(2026, 12, 4))[6]


@test
def feed_testi():
    t = lambda k, *a: {"w_clear": "clear", "w_rain": "rain"}.get(k, k)  # noqa: E731
    w = ok({"slots": [{"mode": "feed", "source": "weather", "lat": 41.9, "lon": 12.5, "name": "ROMA"}]})["slots"][0]
    assert F.request_url(w).startswith("https://api.open-meteo.com/v1/forecast?latitude=41.9&longitude=12.5")
    body = '{"current": {"temperature_2m": 3.8, "weather_code": 0}}'
    assert F.render(w, body, t) == "ROMA [sun] 4C clear"
    night = '{"current": {"temperature_2m": 3.8, "weather_code": 0, "is_day": 0}}'
    assert F.render(w, night, t) == "ROMA [moon] 4C clear"
    assert F.render(w, '{"current": {"temperature_2m": -0.6, "weather_code": 63}}', t) == "ROMA [rain] -1C rain"
    assert F.request_url(w).endswith("weather_code,is_day")
    assert F.render(w, "<html>", t) is None
    x = ok({"slots": [{"mode": "feed", "source": "exchange", "from": "eur", "to": "usd"}]})["slots"][0]
    assert x["from"] == "EUR" and F.request_url(x).endswith("base=EUR&quotes=USD")
    assert F.render(x, '[{"date":"2026-12-04","base":"EUR","quote":"USD","rate":1.0829}]', t) == "EUR/USD 1.0829"
    assert F.render(x, '[{"rate": 160.123}]', t) == "EUR/USD 160.12"
    u = ok({"slots": [{"mode": "feed", "source": "url", "url": "https://x.org/a", "template": "News: {}"}]})["slots"][0]
    assert F.render(u, "  Città  di\nprova…  ", t) == "News: Citta di prova..."
    j = ok({"slots": [{"mode": "feed", "source": "url", "url": "https://x.org/a", "field": "a.list.1.v"}]})["slots"][0]
    assert F.render(j, '{"a": {"list": [{"v": 1}, {"v": 2.5}]}}', t) == "2.5"
    assert F.render(j, '{"a": {"list": []}}', t) is None
    assert F.key(u) != F.key(j)
    assert F.fold("°C ✓ ok") == "C ok"



@test
def numeri_infiniti():
    # json accetta Infinity e NaN: devono dare un errore, non un'eccezione
    for v in ("Infinity", "-Infinity", "NaN"):
        for k in ('"start"', '"every"'):
            slot = '{"mode": "count", "start": %s}' % v if k == '"start"' else                 '{"mode": "feed", "source": "url", "url": "https://x.org", "every": %s}' % v
            cfg, err = C.parse('{"slots": [%s]}' % slot)
            assert cfg is None and "must be a number" in err, (v, k, err)


@test
def icone():
    for name, rows in I.ICONS.items():
        assert 1 <= len(rows) <= I.ICON_H, name
        assert all(len(r) == len(rows[0]) for r in rows), name
        assert all(c == "." or c in I.PALETTE for r in rows for c in r), name
        n = sum(w for _, rects in I.runs(name) for _, _, w, _ in rects)
        assert n == sum(c != "." for r in rows for c in r), name
    assert I.split("I [heart] U") == [("t", "I "), ("i", "heart"), ("t", " U")]
    assert I.split("[sun][moon]") == [("i", "sun"), ("i", "moon")]
    assert I.split("a [nope] b [") == [("t", "a [nope] b [")]
    assert I.split("[[star]]") == [("t", "["), ("i", "star"), ("t", "]")]
    assert not I.has_icons("[x]") and I.has_icons("ok [check]")
    for k in I.SKY_ICONS.values():
        assert k in I.ICONS
    assert I.sky_icon("w_clear", False) == "moon" and I.sky_icon("w_rain", False) == "rain"


@test
def feed_e_rete_nel_file():
    errore({"slots": [{"mode": "feed"}]}, "source")
    errore({"slots": [{"mode": "feed", "source": "rss"}]}, "url, weather, exchange")
    errore({"slots": [{"mode": "feed", "source": "url"}]}, "\"url\" is missing")
    errore({"slots": [{"mode": "feed", "source": "url", "url": "ftp://x"}]}, "web address")
    errore({"slots": [{"mode": "feed", "source": "weather", "lat": 1}]}, "lon")
    errore({"slots": [{"mode": "feed", "source": "weather", "lat": 1, "lon": 2, "url": "https://x"}]}, "not used")
    errore({"slots": [{"mode": "feed", "source": "exchange", "from": "EURO", "to": "USD"}]}, "currency")
    errore({"slots": [{"mode": "feed", "source": "url", "url": "https://x.org", "every": 5}]}, "every", "30 to 86400")
    s = ok({"slots": [{"mode": "feed", "source": "url", "url": "https://x.org"}]})["slots"][0]
    assert s["every"] == 300 and s["template"] == "{}" and s["text"] == "..." and s["direction"] == "rtl"
    cfg = ok({"slots": [TXT]})
    assert cfg["network"] == {"ntp": None, "utc_offset": 0, "dst": "none"} and cfg["remote"] is None
    cfg = ok({"slots": [TXT], "network": {"ntp": True, "utc_offset": 5.5, "dst": "eu"},
              "remote": {"url": "https://example.org/s.json"}})
    assert cfg["network"]["utc_offset"] == 5.5 and cfg["remote"] == {"url": "https://example.org/s.json", "every": 60}
    errore({"slots": [TXT], "network": {"dst": "us"}}, "network", "none, eu")
    errore({"slots": [TXT], "network": {"tz": 1}}, "network", "tz")
    errore({"slots": [TXT], "remote": {}}, "remote", "url")
    errore({"slots": [TXT], "remote": {"url": "https://x", "every": 1}}, "every")


def main():
    falliti = 0
    for t in TESTS:
        try:
            t()
        except Exception as e:
            falliti += 1
            print("FALLITO", t.__name__, "->", type(e).__name__, e)
    if falliti:
        print("{} test falliti su {}".format(falliti, len(TESTS)))
        sys.exit(1)
    print("OK ({} test)".format(len(TESTS)))


main()
