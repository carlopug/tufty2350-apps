# Multi Badge Editor

*[English](README.md)*

Un editor visuale per il `badge.json` dell'app [`multi_badge`](../../../README.md#multi_badge),
in una sola pagina HTML.

**Aprilo online:** <https://carlopug.github.io/tufty2350-apps/apps/multi_badge/editor/>

Funziona anche senza rete: scarica [`index.html`](index.html) e aprilo nel browser. La pagina
è anche sul badge, in `apps/multi_badge/editor/`. Non manda niente a un server e non dipende
da nulla di esterno, tranne il font Mona Sans dell'interfaccia (senza rete si usa il font di
sistema).

## Cosa fa

- Profili (aggiungi, duplica, elimina, riordina) e impostazioni di layout comuni.
- Anteprima dal vivo dello schermo 320×240, disegnata con i font e le regole di layout del badge.
  - ▲/▼ cambiano profilo e B gira il badge.
  - Il QR è identico, pixel per pixel, a quello che genera il badge.
  - La parte dello schermo modificata dal campo in cui stai scrivendo è evidenziata.
- Avvisi per i problemi che il badge nasconderebbe:
  - vCard troppo lungo per il QR, o moduli del QR larghi solo 1 px;
  - testo ridotto per entrare;
  - caratteri assenti dai font del badge (i font del firmware non hanno lettere accentate);
  - loghi mancanti;
  - ID duplicati.
- Interfaccia in inglese e italiano (selettore in alto a destra).

## Uso con il badge

1. Collega il Tufty via USB e premi due volte reset: compare come unità.
2. In **Chrome o Edge**, fai clic su **Apri cartella app** e scegli `apps/multi_badge`
   sull'unità (va bene anche l'unità intera).
3. Modifica, poi **Salva**: `badge.json` e gli eventuali loghi nuovi vanno direttamente nella
   cartella.
4. Espelli l'unità e premi reset sul badge.

Gli altri browser non possono scrivere in una cartella. Lì **Salva** scarica `badge.json` e i
loghi nuovi: copiali in `apps/multi_badge/` e in `apps/multi_badge/assets/logos/`.

## Ricostruire la pagina

`index.html` è generato. Il sorgente da modificare è `src/editor.html`, e `build.py` aggiunge:
- l'esempio `badge.example.json` e il logo d'esempio dell'app, mai il `badge.json` personale;
- i tre font del firmware in `fonts/`;
- il generatore di QR in `vendor/`.

```sh
python apps/multi_badge/editor/build.py            # -> apps/multi_badge/editor/index.html
python apps/multi_badge/editor/tests/oracolo.py    # editor e codice dell'app a confronto (Playwright + Chromium)
```

Ricostruisci la pagina ogni volta che cambia `apps/multi_badge`. Il test prende i profili
d'esempio e alcuni casi limite (accenti, separatori, vCard molto lunghi) e controlla che
l'editor dia lo stesso vCard, lo stesso nome e la stessa impronta della cache del QR, e lo
stesso QR, modulo per modulo, di `__init__.py` e `uQR.py` dell'app.

## File

| File | Contenuto |
|---|---|
| `index.html` | l'editor completo; font, generatore di QR ed esempio sono inclusi |
| `src/editor.html` | il sorgente della pagina |
| `build.py` | costruisce `index.html` dal sorgente e dall'app |
| `tests/oracolo.py` | confronta l'editor con il codice dell'app |
| `NOTE-TECNICHE.md` | note tecniche: formato di `badge.json`, formato dei font `.af`, regole di disegno misurate sul simulatore, dettagli del QR |
| `vendor/` | il generatore di QR, con la scelta della maschera del badge |
| `fonts/` | i font del firmware (`.af`) e le loro licenze |

## Crediti e licenze

- Editor: [MIT](../../../LICENSE), come il resto del repo.
- Font del badge, nel formato Alright Fonts (`.af`) usato dal firmware Badgeware, distribuiti
  da Pimoroni con il firmware. Tutti e tre sotto SIL Open Font License 1.1:
  - DynaPuff, © The DynaPuff Project Authors ([licenza](fonts/OFL-DynaPuff.txt));
  - Indie Flower, © The Indie Flower Authors ([licenza](fonts/OFL-IndieFlower.txt));
  - Mona Sans, © The Mona Sans Project Authors ([licenza](fonts/OFL-MonaSans.txt)).
- Generatore di QR: [qrcode-generator](https://github.com/kazuhikoarase/qrcode-generator) di
  Kazuhiko Arase (MIT, intestazione mantenuta nel file). La scelta della maschera è sostituita
  con quella di uQR, così il risultato coincide con il badge.
