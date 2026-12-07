# Presentator Editor: note tecniche

## 1. Il formato di comandi.json

Il riferimento è `apps/presentator/comandi.py` (commenti in testa e funzione `carica`).

```json
{"groups": [{"name": "…", "commands": [ {comando}, … ]}, …]}
```

Ogni chiave si può scrivere in inglese o in italiano: `groups/gruppi`, `name/nome`,
`commands/comandi`, `open/apri`, `wait/attesa`, `text/testo`, `keys/tasti`, `steps/passi`,
`pause/pausa`.

Un comando ha `name` e poi una di due forme.
- **Semplice:** `url`, `open` (+ `wait` in ms, predefinito 1000), `text`, `keys`. Sono tutti
  facoltativi, ma almeno uno serve, e vengono eseguiti sempre in quest'ordine.
  - `url` e `open` diventano Win+R, pausa 600 ms, testo, Invio e una pausa: 300 ms per `url`,
    `wait` per `open`.
- **Macro:** `steps: [[tipo, valore], …]`, con i tipi `keys`, `text`, `pause` (ms, intero),
  `url` e `open` (che attende sempre 1000 ms).
  - Accanto a `steps` è ammesso solo `name`. Il controllo è `len(cmd) > 2`, quindi
    `{"steps": …, "url": …}` senza nome passa e `url` viene ignorato.
- **`keys`:** combinazioni separate da spazi (`CTRL+SHIFT+T`). L'ultimo elemento può essere:
  - un tasto con nome;
  - un tasto multimediale, mai combinato con modificatori;
  - `PLUS`/`PIU`;
  - un modificatore da solo, come `WIN`;
  - un singolo carattere del layout.
- **Limite:** 6000 byte compilati per comando (`protocollo.MAX_PAYLOAD`).
- Il layout della tastiera del PC e la lingua dell'interfaccia sono impostazioni del badge
  (`State`), non del file.

## 2. Fedeltà al badge

`build.py` importa `comandi.py` e incorpora le sue tabelle. In JavaScript c'è solo il porting
della logica:
- `compila`, `_compila_passi` e `descrizione`;
- il parser severo `errore_json`, che dà la riga dell'errore;
- `carica`.

Dettagli di Python riprodotti apposta:
- I numeri JSON con decimali o esponente restano «float» (`PyFloat`). `pause` e `wait` con
  decimali danno quindi errore come sul badge. `true` vale come intero, perché `bool` è
  sottoclasse di `int`.
- `json.loads` di CPython accetta `NaN`/`Infinity` e rifiuta i caratteri di controllo dentro
  le stringhe. Il parser severo accetta invece qualunque parola che `float()` sa leggere.
- I messaggi usano `lingua.t()`. Una chiave mancante ricade sull'inglese, e se la
  formattazione `%` fallisce resta il testo senza argomenti.
- `str.split()` usa gli spazi di Python, e `upper()`/`lower()`/`isalpha()` lavorano sui code
  point.

Il test `tests/oracolo.py` usa come riferimento il `comandi.py` vero, eseguito con
**CPython**. Il badge usa MicroPython, il cui `json` può essere più tollerante (es. tab
dentro le stringhe, `01`, `NaN`) e i cui `upper()`/`isalpha()` potrebbero valere solo per
ASCII (es. `CTRL+É` come tasto). In questi casi limite l'editor può essere più severo del
badge. L'editor però non scrive mai file di questo tipo.

## 3. Modello dell'editor

Un comando caricato diventa **semplice** o **macro** solo se il modulo lo può rappresentare
senza perdite. Altrimenti resta **«JSON»** e si modifica come testo. Restano JSON, per
esempio:
- un oggetto non valido;
- i tipi sbagliati;
- `steps` insieme ad altri campi;
- le stringhe vuote;
- le chiavi duplicate fra inglese e italiano.

I campi sconosciuti vengono conservati e mostrati con il pulsante «Rimuovi», mai cancellati in
silenzio.

In scrittura valgono queste regole:
- un comando per riga, come negli esempi;
- le chiavi nella lingua del file;
- l'ordine è `name`, `url`, `open`, `wait`, `text`, `keys`, poi gli eventuali campi extra;
- un campo vuoto nel modulo non viene scritto;
- `wait` e `pause` sono interi.

Lo stesso valore serve sia a scrivere il file sia al controllo, quindi ciò che viene
controllato è esattamente ciò che si salva.

«Semplice → Macro» produce gli stessi byte. Con `wait` diverso da 1000, `open` diventa
`WIN+R`, pausa 600, testo, `ENTER`, pausa `wait`.

## 4. Anteprima

I font sono i `.ppf` del firmware: `nope` (testo), `yesterday` (titoli e voci) e `sins`
(legenda e stato). Il formato:
- intestazione `ppf!`;
- flag u16, numero di glifi u32, larghezza u16, altezza u16, nome di 32 byte;
- tabella dei glifi (codepoint u32 e larghezza u16);
- bitmap a 1 bit, MSB per primo, `ceil(larghezza/8)` byte per riga.

Ogni glifo avanza della sua larghezza + 1, e lo spazio vale `larghezza / 3`
(`picovector/pixel_font.cpp`). I font hanno 283 glifi, lettere accentate comprese.

Le coordinate sono quelle di `__init__.py`: testata, `disegna_lista`, legenda, toast e
schermata d'errore. Il confronto con il simulatore Pimoroni dà schermate identiche al pixel;
cambiano solo l'indicatore della batteria e l'antialias degli angoli.
