# Scrolled Editor

*[English](README.md)*

Un editor visuale per lo `scrolled.json` dell'app [Scrolled](../../../docs/scrolled.it.md), in una
sola pagina HTML.

**Aprilo online:** <https://carlopug.github.io/tufty2350-apps/apps/scrolled/editor/>

Funziona anche offline: scarica [`index.html`](index.html) e aprilo in un browser. Non manda
niente a nessun server. L'unica richiesta esterna è il font Mona Sans dell'interfaccia; senza
rete si usa il font di sistema.

## Cosa fa

- **Insegne:** si aggiungono, duplicano, eliminano e riordinano. Ognuna ha un tipo: testo,
  orologio, countdown, contatore, pixel art o feed. Cambiando tipo restano colori, font e LED.
- **Un modulo per ogni tipo.** Ogni impostazione può restare «predefinita» (assente dal file e
  presa da `defaults`) oppure avere un valore proprio:
  - **testo:** testo con le icone `[nome]`, che si inseriscono con un clic, direzione e
    velocità;
  - **stile:** font (i 37 font a pixel del firmware), dimensione, riempimento, da 1 a 7 colori,
    colori in movimento, effetto e sua velocità;
  - **LED:** forma, dimensione e colore dei LED spenti;
  - **countdown:** una durata, oppure una data e un'ora;
  - **pixel art:** si disegna su una griglia, con tavolozza e misure modificabili, oppure si
    scrivono le righe come testo;
  - **feed:** indirizzo web e campo JSON, meteo (latitudine, longitudine, nome) oppure cambio
    tra due valute, con modello del testo e intervallo.
- **Impostazioni del file:** lingua del badge e insegna iniziale, predefiniti comuni, `network`
  (ora da internet, fuso orario, ora legale europea) e `remote` (insegne scaricate da un
  indirizzo web).
- **Anteprima animata 320×240** che ridisegna la matrice LED come il badge: font del firmware,
  forma dei LED, sfumature (anche in movimento), effetti e icone, l'orologio con l'ora del PC,
  countdown e contatore che scorrono, i feed con dati d'esempio. A e C cambiano insegna, B mette
  in pausa. Con un file sbagliato l'anteprima mostra la schermata d'errore del badge.
- **Stessi controlli e stessi messaggi del badge.**
  - Nell'elenco, un pallino rosso segna un'insegna che il badge rifiuterebbe, uno arancione
    un'insegna accettata ma con avvertimenti.
  - Avvertimenti: caratteri che il font non ha, nomi tra parentesi quadre che non sono icone,
    font inesistenti.
- **JSON rotto:** l'editor mostra il testo con l'errore del badge (`JSON, riga N: …`) e il
  pulsante **Vai alla riga**. **Usa il testo** torna al modulo quando il file è a posto.
- Le impostazioni che non conosce restano nel file, con il pulsante **Rimuovi**.
- Interfaccia in italiano e inglese. Gli errori sono nella lingua del file, come sul badge.

## Usarlo con il badge

1. Collega il Tufty via USB e fai doppio tap su reset, così compare come unità disco.
2. In **Chrome o Edge**, fai clic su **Apri cartella app…** e scegli `apps/scrolled` su
   quell'unità. La cartella vale solo se contiene `config.py`, `config.mpy` o
   `scrolled.example.json`.
3. Modifica, poi **Salva**: `scrolled.json` finisce direttamente nella cartella. Il file
   d'esempio non viene mai toccato.
4. Espelli l'unità e premi reset sul badge.

Gli altri browser non possono scrivere in una cartella. Lì **Salva** scarica `scrolled.json`:
copialo in `apps/scrolled/`.

## Ricostruire la pagina

`index.html` è generato. Il sorgente modificabile è `src/editor.html`, e `build.py` vi
inserisce:
- le regole di `scrolled.json`, importando i moduli puri dell'app (`config.py`, `effects.py`,
  `feeds.py`, `icons.py`): modi, chiavi, valori ammessi, predefiniti, icone;
- alcune costanti di disegno dei moduli del badge, lette dal loro sorgente (`ledtext.py`,
  `modes/*.py`);
- i testi del badge da `apps/scrolled/lang/*.json`;
- l'esempio `scrolled.example.json`, mai lo `scrolled.json` personale;
- i 37 font a pixel del firmware in `fonts/`.

```sh
python apps/scrolled/editor/build.py            # -> apps/scrolled/editor/index.html
python apps/scrolled/editor/tests/oracolo.py    # editor e config.py dell'app a confronto (Playwright + Chromium)
```

La pagina va ricostruita a ogni modifica di `apps/scrolled`. Il test genera circa 28.000 file,
validi e sbagliati, in italiano e inglese. Controlla che l'editor e il vero `config.py` diano
lo stesso errore o la stessa configurazione su ognuno. Poi riapre nell'editor ogni file
valido, lo riscrive e controlla che il badge lo legga allo stesso modo.

## File

| File | Contenuto |
|---|---|
| `index.html` | l'editor intero; font, regole, testi ed esempio sono incorporati |
| `src/editor.html` | il sorgente della pagina |
| `build.py` | costruisce `index.html` dal sorgente e dall'app |
| `tests/oracolo.py` | confronta l'editor con il `config.py` dell'app |
| `NOTE-TECNICHE.md` | note tecniche: cosa riproduce l'editor e come |
| `fonts/` | i font a pixel del firmware (`.ppf`) e la loro licenza |

## Crediti e licenze

- Editor: [MIT](../../../LICENSE), come il resto del repo.
- Font a pixel del firmware (`.ppf`), da [pimoroni/tufty2350](https://github.com/pimoroni/tufty2350)
  (`romfs/fonts`), © Pimoroni Ltd, MIT ([licenza](fonts/LICENSE-tufty2350.txt)).
