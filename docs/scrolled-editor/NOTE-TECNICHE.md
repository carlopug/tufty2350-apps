# Scrolled Editor: note tecniche

## 1. Fedeltà al badge

Il riferimento è `apps/scrolled/config.py`. In JavaScript c'è il porting di:
- `parse`, cioè `_slot`, `_style`, `_led`, `_feed`, `_pixelart`, `_duration`, `_target`,
  `_network`, `_remote`, `_defaults`;
- `jsoncheck.errore_json`, il parser severo che dà la riga dell'errore;
- `guess_language`.

I messaggi vengono da `lang/*.json`, con lo stesso `lingua.t()`: una chiave mancante ricade
sull'inglese, e se la formattazione `%` fallisce resta il testo senza argomenti. La lingua
dei messaggi è quella che sceglie `config.load()`: `"language"` letto anche da un file rotto,
altrimenti inglese.

Dettagli di Python riprodotti:
- i numeri JSON con decimali o esponente restano «float» (`PyFloat`);
- `NaN`/`Infinity` sono accettati dal JSON e poi rifiutati dal controllo dei numeri;
- `true` non è un numero;
- i limiti dei messaggi sono scritti come li stampa Python (`0.2`, `1.0`, `4`).

`tests/oracolo.py` genera circa 28.000 file: l'esempio, ogni chiave di ogni tipo
d'insegna con circa 60 valori strani o mancanti, le sezioni del file e alcuni JSON rotti,
in inglese e in italiano. Su ognuno confronta l'editor in Chromium con il `config.py` vero
eseguito con CPython: lo stesso errore oppure la stessa configurazione. Poi riapre
nell'editor ogni file valido, lo riscrive e controlla che il badge lo legga allo stesso
modo. Il test ha trovato un bug dell'app: `Infinity` in un campo intero faceva fallire
`int()`. Ora `_number` lo rifiuta con un messaggio.

Il badge usa MicroPython, il cui `json` può essere più tollerante. In quei casi l'editor può
essere più severo del badge, ma non scrive mai file di quel tipo.

## 2. Modello dell'editor

Il documento è l'oggetto JSON stesso:
- l'ordine delle chiavi resta quello del file;
- le chiavi sconosciute restano dove sono;
- un'impostazione «predefinita» è una chiave assente;
- `led` e `defaults` compaiono nel file solo quando contengono qualcosa (`lazyObj`).

Il modulo serve solo se il JSON è un oggetto con `slots` fatto di oggetti; altrimenti
l'editor mostra il testo con l'errore.

Il testo salvato (`docToText`) è anche il testo controllato:
- le chiavi principali sono in ordine `language`, `start`, `network`, `remote`,
  `defaults`, `slots`, poi le altre;
- c'è un'insegna per riga;
- le righe della pixel art vanno a capo una per riga, come nell'esempio.

## 3. Anteprima

È il porting dei moduli grafici dell'app su una matrice di `ceil(320/p)×ceil(240/p)` LED.
Ogni pixel dello schermo prende il colore del suo LED solo dentro il foro della maschera:
- LED tondi: cerchio di raggio `0,45 p`;
- LED quadrati: un pixel di separazione.

Le maschere sono le stesse tessere di `matrix.make_tile`.

- **Font `.ppf`:** letti dal formato a pixel del firmware. Ogni glifo avanza della
  sua larghezza + 1, lo spazio vale `larghezza / 3`. `glyph_box` (righe accese di `HELO`) e
  `ink` (colonne accese) sono misurati sui bit, come sul badge.
- **`LedText`, `TextMode`, `FixedText`, orologio, countdown, contatore e pixel art:** stesse
  formule (scala automatica, posizione verticale, celle delle cifre, icone alte quanto le
  lettere, scala ridotta per i testi fermi troppo larghi).
- **Effetti:** il porting esatto di `effects.fx`. Per il tremolio usa `BigInt`, perché
  l'hash di Python lavora su interi senza limite.
- **Gradiente:** stessa geometria di `ledtext.paint` (due periodi quando è in movimento) e
  interpolazione lineare RGB per LED. Il pennello del firmware potrebbe dare sfumature
  leggermente diverse.
- **Feed:** il modello del testo riempito con dati d'esempio (meteo `[sun] 4`, cambio
  `1.0826`, «TESTO DAL WEB»).
- **Orologio:** usa l'ora del PC.
- **Schermata d'errore:** `draw_error()`, con il titolo «Problem in scrolled.json».
