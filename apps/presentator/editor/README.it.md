# Presentator Editor

*[English](README.md)*

Un editor visuale per il `comandi.json` dell'app [`presentator`](../../../README.md#presentator--presentator_dongle),
in una sola pagina HTML.

**Aprilo online:** <https://carlopug.github.io/tufty2350-apps/apps/presentator/editor/>

Funziona anche senza rete: scarica [`index.html`](index.html) e aprilo nel browser. La pagina
è anche sul badge, in `apps/presentator/editor/`. Non manda niente a un server e non dipende
da nulla di esterno, tranne il font Mona Sans dell'interfaccia (senza rete si usa il font di
sistema).

## Cosa fa

- Gruppi e comandi si aggiungono, duplicano, eliminano e riordinano, e un comando si può
  spostare in un altro gruppo.
- Ogni comando è **semplice** (indirizzo, programma + attesa, testo, tasti) oppure **macro**
  (passi riordinabili). «Semplice → Macro» converte senza cambiare nulla di ciò che arriva al
  dongle (stessi byte). «Macro → Semplice» funziona solo quando i passi lo permettono.
- Una tastierina inserisce modificatori, tasti con nome, F1–F12 e tasti multimediali nel campo
  selezionato. I nomi sono in inglese o in italiano, secondo la lingua delle chiavi del file.
- **Controllo dal vivo con gli stessi messaggi del badge.** Per ogni comando mostra:
  - errore o «pronto»;
  - byte usati su 6000;
  - con quali tastiere del PC (IT/US/UK) funziona;
  - quali caratteri la tastiera scelta non sa scrivere.

  Segnala anche i nomi lunghi che il badge taglia e i caratteri assenti dal font.
- **Anteprima 320×240** delle schermate «Invia comandi» e «Comandi > gruppo», con i font veri
  del firmware. ▲/▼/A/B sono cliccabili. B su un comando valido mostra «Scrittura sul PC…», su
  uno con errori mostra «Voce non valida», come il badge.
- **JSON rotto:** l'editor mostra l'errore come il badge («JSON, riga N: …»), con il testo da
  correggere e il pulsante «Vai alla riga».
- La lingua delle chiavi del file (EN `groups/name/keys…` o IT `gruppi/nome/tasti…`) resta
  quella del file aperto e si può cambiare in «Chiavi nel file».
- Interfaccia in inglese e italiano. L'anteprima usa la stessa lingua, con i testi presi da
  `lang/*.json` dell'app.

Il **layout della tastiera del PC** e la lingua del badge non sono nel JSON: si scelgono sul
badge in «Lingua e tastiera». Nell'editor il layout serve solo per i controlli. Con
l'interfaccia in italiano è predefinito IT, altrimenti US come sul badge, e la scelta viene
ricordata.

## Uso con il badge

1. Collega il Tufty via USB e premi due volte reset: compare come unità.
2. In **Chrome o Edge**, fai clic su **Apri cartella app…** e scegli `apps/presentator`
   sull'unità. La cartella vale solo se contiene `comandi.py`, `comandi.mpy` o
   `comandi.example.json`.
3. Modifica, poi **Salva**: `comandi.json` va direttamente nella cartella.
4. Espelli l'unità e premi reset sul badge.

Gli altri browser non possono scrivere in una cartella. Lì **Salva** scarica `comandi.json`:
copialo in `apps/presentator/`. L'editor non modifica mai gli esempi e non legge mai
`chiave.txt`.

## Ricostruire la pagina

`index.html` è generato. Il sorgente da modificare è `src/editor.html`, e `build.py` aggiunge:
- le tabelle di tastiera, **importando `comandi.py` dell'app**: layout it/us/uk, tasti con nome
  e multimediali, modificatori, alias delle chiavi, limite di 6000 byte;
- i testi del badge da `apps/presentator/lang/*.json`;
- i due esempi `comandi.example.json` e `comandi.example.it.json`, mai il `comandi.json`
  personale;
- i font del firmware `nope`, `yesterday` e `sins` in `fonts/`.

```sh
python apps/presentator/editor/build.py            # -> apps/presentator/editor/index.html
python apps/presentator/editor/tests/oracolo.py    # editor e comandi.py dell'app a confronto (Playwright + Chromium)
```

Ricostruisci la pagina ogni volta che cambia `apps/presentator`. Il test confronta la pagina
con il vero `comandi.carica()` sugli esempi e su circa 85 casi limite, con 3 tastiere e 2
lingue:
- errori del file, nomi, byte per il dongle, messaggi e riga di descrizione devono coincidere;
- un file riscritto dall'editor deve avere lo stesso significato per il badge;
- «converti in macro» deve dare gli stessi byte;
- lo stato mostrato dal vivo nell'editor deve coincidere con `carica()` sul testo salvato.

## File

| File | Contenuto |
|---|---|
| `index.html` | l'editor completo; font, tabelle di tastiera, testi ed esempi sono inclusi |
| `src/editor.html` | il sorgente della pagina |
| `build.py` | costruisce `index.html` dal sorgente e dall'app |
| `tests/oracolo.py` | confronta l'editor con `comandi.py` dell'app |
| `NOTE-TECNICHE.md` | note tecniche: cosa riproduce l'editor e come |
| `fonts/` | i font del firmware (`.ppf`) e la loro licenza |

## Crediti e licenze

- Editor: [MIT](../../../LICENSE), come il resto del repo.
- Font del firmware (`.ppf`), da [pimoroni/tufty2350](https://github.com/pimoroni/tufty2350)
  (`romfs/fonts`), © Pimoroni Ltd, MIT ([licenza](fonts/LICENSE-tufty2350.txt)).
