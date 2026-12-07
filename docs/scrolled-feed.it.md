# Scrolled: dati dal vivo da un tuo indirizzo web

*[English](scrolled-feed.md)*

L'app [Scrolled](scrolled.it.md) può leggere testo da internet in due modi:

- **insegna feed:** un'insegna mostra il testo letto da un indirizzo web, aggiornato ogni N
  secondi;
- **insegne remote:** tutto l'elenco delle insegne si scarica da un indirizzo web, aggiornato
  ogni N minuti.

Questa pagina è il contratto tra il badge e il server che scrivi tu. Tutto quello che c'è qui
viene dal sorgente dell'app (`apps/scrolled/feeds.py`, `net.py`, `config.py`) e dal client
HTTP del firmware (`fetch.AsyncFetch`, firmware 3.0.2).

## 1. Cosa manda il badge

| | |
|---|---|
| Metodo | `GET`, HTTP/1.1, senza corpo |
| Indirizzi | `http://` o `https://`, `:porta` facoltativa, qualsiasi percorso e query string. Niente spazi |
| Intestazioni | `Host`, `Connection: keep-alive`, uno `User-Agent` di Safari desktop. Niente cookie né intestazioni di autenticazione |
| HTTPS | TLS senza controllo del certificato (i certificati autofirmati funzionano) |
| Quando | la prima volta appena il WiFi è attivo, poi ogni `every`. Dopo un errore riprova entro 60 s |
| Quanti | uno scaricamento alla volta. Le insegne con lo stesso indirizzo, campo e modello condividono lo scaricamento |

Per proteggere l'indirizzo, metti un token nella query string
(`https://example.org/badge?k=…`) e controllalo sul server. Il token resta scritto in
`scrolled.json`.

## 2. Cosa accetta il badge

| | |
|---|---|
| Stato | **esattamente 200**. I redirect (301/302/307/308) **non** vengono seguiti e contano come errore. Usa l'indirizzo finale |
| Corpo | con `Content-Length`, `Transfer-Encoding: chunked` oppure fino alla chiusura della connessione |
| Dimensione | al massimo 256 KB (limite del firmware). Tienilo **sotto qualche KB**: il badge ha poca memoria e una risposta JSON viene letta tutta |
| Intestazioni | al massimo 4 KB in tutto |
| Codifica | UTF-8 |
| Tempo | 15 s senza dati vuol dire errore |

Se lo scaricamento non riesce, l'insegna tiene l'ultimo testo che aveva: prima del primo
successo è il testo d'attesa (`"text"`, predefinito `...`). Il menu (B tenuto) mostra lo
stato del WiFi, e A/C riprova subito.

## 3. Insegna feed (`"mode": "feed", "source": "url"`)

```json
{"mode": "feed", "source": "url", "url": "https://example.org/badge.txt",
 "every": 60, "template": "{}", "text": "..."}
```

| Chiave | Significato | Predefinito |
|---|---|---|
| `url` | l'indirizzo (obbligatorio) | |
| `field` | solo JSON: percorso del valore con i punti, per esempio `data.items.0.title`. I numeri sono posizioni nelle liste | tutto il corpo come testo |
| `template` | il testo dell'insegna; `{}` è sostituito dal valore | `{}` |
| `every` | secondi tra due scaricamenti, da 30 a 86400 | 300 |
| `text` | mostrato fino al primo scaricamento riuscito | `...` |
| `direction`, `speed`, colori, effetto, LED | come in un'insegna di testo | |

### Risposta in testo semplice

Senza `field`, tutto il corpo è il testo:

```
HTTP/1.1 200 OK
Content-Type: text/plain; charset=utf-8

Sala riunioni B: libera fino alle 15:30 [check]
```

### Risposta JSON

Con `field`, il corpo deve essere JSON e si usa il valore che sta in `field`:

```json
{"room": {"name": "B", "status": "libera fino alle 15:30"}, "people": 3}
```

- `"field": "room.status"` dà `libera fino alle 15:30`;
- `"field": "people"` con `"template": "[smile] {} in laboratorio"` dà `[smile] 3 in laboratorio`.

Il valore deve essere un testo, un numero oppure `true`/`false` (mostrati come
`True`/`False`). Un percorso che non esiste, un oggetto o una lista contano come errore, e
l'insegna tiene il testo precedente. I numeri si scrivono così:
- numeri interi senza decimali: `21.0` diventa `21`;
- sotto 10, fino a 4 decimali senza gli zeri finali: `1.08260` diventa `1.0826`;
- altrimenti 2 decimali: `160.123` diventa `160.12`.

### Come viene ripulito il testo

Il testo si ripulisce **dopo** aver applicato il modello:
- le lettere accentate diventano semplici: `città` diventa `citta`, `€` sparisce;
- le virgolette curve diventano dritte, `…` diventa `...`;
- a capo e tabulazioni diventano spazi, e più spazi di fila diventano uno;
- ogni altro carattere fuori dall'ASCII stampabile sparisce;
- il testo si ferma a 300 caratteri;
- un risultato vuoto conta come errore.

### Icone

`[nome]` dentro il testo diventa un'icona a LED, anche nel testo scaricato:

`heart star smile sun moon cloud partly rain snow fog bolt drop fire note coffee bell clock
wifi check cross right left up down euro dollar`

Un nome che non è nell'elenco resta testo normale. Esempio di risposta:
`[sun] 21C  [up] EUR/USD 1.0826  [bell] Pranzo alle 13:00`.

## 4. Insegne remote (`"remote"`)

In `scrolled.json`:

```json
"remote": {"url": "https://example.org/signs.json", "every": 15}
```

- `every` è in **minuti**, da 5 a 1440 (predefinito 60).
- La risposta è un file Scrolled completo, con lo stesso formato e gli stessi controlli di
  `scrolled.json`. `"slots"` è obbligatorio. `defaults` vale per le insegne scaricate, e
  `language` viene ignorato.
- `network` e `remote` vengono sempre dal file sul badge, mai dallo scaricamento.
- Se la risposta è valida, le sue insegne sostituiscono quelle del badge e se ne salva una
  copia in `/scrolled_remote.json`. Quella copia si usa all'avvio, anche senza WiFi, ma solo
  finché `remote.url` resta lo stesso: se cambi indirizzo, il badge mostra le sue insegne
  fino al primo scaricamento dal nuovo.
- Se la risposta non è valida, il badge tiene le sue insegne, mostra l'errore in un breve
  messaggio e riprova dopo 60 s.
- L'[editor web](../apps/scrolled/editor/README.it.md) scrive file in questo formato e mostra gli
  stessi errori del badge.

Un file remoto può contenere insegne feed: così un indirizzo gestisce l'elenco e altri
forniscono i valori dal vivo.

## 5. Fonti già pronte (senza server)

- `"source": "weather"` vuole `lat`, `lon` e `name`, e legge Open-Meteo. Il modello usa
  `{name} {icon} {temp} {sky}`.
- `"source": "exchange"` vuole `from` e `to`, e legge Frankfurter. Il modello usa
  `{from} {to} {rate}`.

## 6. Un server minimo

Libreria standard di Python, testo semplice:

```python
from http.server import BaseHTTPRequestHandler, HTTPServer
import time

class Badge(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/badge.txt":
            self.send_error(404)
            return
        body = time.strftime("[clock] %H:%M  [heart] ciao dal laboratorio").encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

HTTPServer(("0.0.0.0", 8080), Badge).serve_forever()
```

L'insegna: `{"mode": "feed", "source": "url", "url": "http://192.168.1.57:8080/badge.txt", "every": 30}`.

Va bene anche un file statico, purché l'indirizzo risponda 200 senza redirect. Esempi: un
file su GitHub Pages, `raw.githubusercontent.com`, oppure un endpoint di Home Assistant o
Node-RED. Per controllare un indirizzo usa `curl -i <url>`: la prima riga deve essere
`HTTP/1.1 200`.
