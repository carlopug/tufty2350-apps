# Scrolled

*[English](scrolled.md)*

Un'insegna LED per il Tufty 2350, ispirata alle app di insegne LED per smartphone. Lo
schermo diventa una matrice di LED tondi o quadrati. Mostra testo scorrevole con colori ed
effetti, un orologio, un countdown, un contatore, pixel art e testi presi da internet.

![Scrolled: un'icona in un testo, l'effetto onda, un countdown](images/scrolled.png)

- Le insegne si scrivono in un file JSON, `scrolled.json`. Sul badge si cambia insegna e si
  regolano velocità, effetto e LED.
- L'interfaccia è in **inglese e italiano**. I messaggi d'errore sono nella lingua del file.
- Sul badge va a circa 30 fps.

> **Editor web:** [Scrolled Editor](https://carlopug.github.io/tufty2350-apps/apps/scrolled/editor/)
> modifica `scrolled.json` nel browser, con un'anteprima animata della matrice LED e gli stessi
> controlli e messaggi d'errore del badge. In Chrome o Edge salva direttamente in
> `apps/scrolled` sul badge collegato via USB. Vedi [`apps/scrolled/editor`](../apps/scrolled/editor/README.it.md).

## Tasti

| Tasto | Azione |
|---|---|
| A / C | insegna precedente / successiva |
| SU / GIÙ | più veloce / più lento (testo scorrevole) |
| B | pausa e ripresa. Countdown e contatore: avvio e stop; a countdown finito, riparte |
| B (tenuto) | menu delle impostazioni dell'insegna corrente |
| HOME | torna al menu delle app |

Nel menu SU/GIÙ sceglie la voce, A/C ne cambia il valore con l'anteprima dal vivo, B
chiude. Le voci sono:
- per l'insegna corrente: direzione, effetto, velocità dell'effetto, colori in movimento,
  forma dei LED, dimensione dei LED;
- per tutta l'app: luci posteriori (spente, accese, pulsanti) e lingua;
- stato del WiFi, se un'insegna usa la rete: A/C riprova e scarica di nuovo i dati;
- ripristino, che torna ai valori del file.

### Le modifiche sul badge sono temporanee

La velocità (SU/GIÙ) e le impostazioni dell'insegna corrente cambiate dal menu sono
**regolazioni al volo**: durano finché esci dall'app o riavvii il badge. Per tenere una
modifica, scrivila in `scrolled.json`, con l'[editor web](../apps/scrolled/editor/README.it.md)
oppure a mano. Il file è l'unico posto dove le insegne si impostano in modo stabile, come
nelle altre app di questo repo.

Sul badge (`/state`) si salvano solo le impostazioni di tutta l'app: luci posteriori e
lingua. L'app parte sempre dall'insegna indicata da `start` nel file.

## Il file delle insegne

L'app legge `apps/scrolled/scrolled.json`. Se manca, legge `scrolled.example.json`. Per
iniziare si usa l'editor web, oppure si copia l'esempio come `scrolled.json` e si modifica
la copia. Il file personale è
escluso da git.

```json
{
  "language": "it",
  "start": 1,
  "defaults": {"font": "yesterday", "led": {"shape": "round", "pitch": 5}},
  "slots": [
    {"mode": "text", "text": "CIAO MAKER! [smile]", "colors": ["#7dffb0", "#4dd6ff"], "effect": "wave"},
    {"mode": "clock", "h24": true, "seconds": false},
    {"mode": "countdown", "duration": "05:00", "end_message": "ZERO!"}
  ]
}
```

Il controllo è severo. Se qualcosa non va, il badge mostra la riga e il motivo, per esempio
`JSON, riga 7: manca una virgola o '}'` oppure `insegna 2: "speed" deve essere un numero da
1 a 200`.

### Chiavi del file

| Chiave | Significato | Predefinito |
|---|---|---|
| `slots` | l'elenco delle insegne (obbligatorio, almeno una) | |
| `language` | `en` o `it`: interfaccia e messaggi d'errore | `en` |
| `start` | l'insegna mostrata a ogni avvio, contando da 1 | `1` |
| `defaults` | stile e `led` comuni a tutte le insegne | |
| `network` | ora da internet, vedi [sotto](#ora-da-internet) | |
| `remote` | insegne scaricate da un indirizzo web, vedi [scrolled-feed.it.md](scrolled-feed.it.md) | |

### Tipi di insegna (`mode`)

| `mode` | Chiavi | Predefiniti |
|---|---|---|
| `text` | `text` (obbligatoria), `direction` `rtl`/`ltr`/`static`, `speed` da 1 a 200 LED al secondo | `rtl`, `25` |
| `clock` | `h24`, `seconds` | `true`, `true` |
| `countdown` | `duration` `"MM:SS"` o `"HH:MM:SS"`, **oppure** `target` `"AAAA-MM-GG HH:MM"`; `end_message` | `"ZERO!"` |
| `count` | `start` (secondi, da 0 a 359999), `up` | `0`, `true` |
| `pixelart` | `rows` (testi, fino a 64×48, `.` è spento) e `palette` (un carattere → colore) | |
| `feed` | testo dal vivo da internet, vedi [scrolled-feed.it.md](scrolled-feed.it.md) | |

`duration` funziona anche se l'ora del badge non è impostata. `target` richiede l'ora giusta.

### Stile (tutti i tipi tranne `pixelart`)

| Chiave | Significato | Predefinito |
|---|---|---|
| `font` | uno dei font del firmware, per esempio `yesterday`, `sins`, `nope` | `yesterday` |
| `size` | `"auto"` oppure una scala da 1 a 20 | `"auto"` |
| `fill` | con `"auto"`: quota dell'altezza della matrice occupata dalle lettere, da 0,2 a 1,0 | `0.8` |
| `colors` | da 1 a 7 colori `"#rrggbb"` o `"#rgb"`. Con più colori il testo è sfumato | giallo, rosa, azzurro |
| `moving_gradient` | la sfumatura scorre lungo il testo | `false` |
| `effect` | `none`, `blink`, `wave`, `bounce`, `shake`, `typewriter` | `none` |
| `effect_speed` | da 0,25 a 4 | `1` |

### LED (`led`, in un'insegna o in `defaults`)

| Chiave | Significato | Predefinito |
|---|---|---|
| `shape` | `round` (tondi) o `square` (quadrati) | `round` |
| `pitch` | dimensione del LED in pixel dello schermo, da 3 a 12. Più piccolo vuol dire più LED: 5 dà 64×48 | `5` |
| `off_color` | colore dei LED spenti | `"#141414"` |

### Icone

`[nome]` in un testo diventa una piccola icona a LED, alta quanto le lettere. Le icone
funzionano nelle insegne di testo, nel messaggio finale del countdown e nei feed, anche nel
testo scaricato:

`heart star smile sun moon cloud partly rain snow fog bolt drop fire note coffee bell clock
wifi check cross right left up down euro dollar`

I font del firmware non hanno lettere accentate: si scrive `e'` oppure si usa un'icona. Un
nome che non è nell'elenco resta testo normale.

## WiFi

Usano la rete solo le insegne che ne hanno bisogno: i feed, `remote`, oppure un orologio o un
countdown con `target` quando l'ora del badge non è impostata. Senza di loro l'app non accende
mai il WiFi.

Le reti sono quelle salvate da [`wifi_config`](wifi-config.md) (`/secrets.py`, poi
`/multi_secrets.py`). L'app le prova in ordine, fino a 15 s ciascuna, e riprova ogni 5 minuti.
Una rete "non trovata" si riprova entro quei 15 s, perché la prima risposta dopo
l'accensione della radio può essere sbagliata. Con la password sbagliata si passa subito
alla rete successiva.
Mentre si collega o scarica, l'app non si blocca mai.

### Ora da internet

```json
"network": {"utc_offset": 1, "dst": "eu"}
```

| Chiave | Significato | Predefinito |
|---|---|---|
| `ntp` | `true`: prende sempre l'ora da internet; `false`: mai | solo se l'ora non è impostata |
| `utc_offset` | ore di differenza da UTC, da −12 a 14 (anche `5.5`) | `0` |
| `dst` | `eu` per l'ora legale europea, oppure `none` | `none` |

### Dati dal vivo

Meteo (Open-Meteo), cambi tra valute (Frankfurter) e testo da un tuo indirizzo web: vedi
[scrolled-feed.it.md](scrolled-feed.it.md).

## Test

```sh
python dev_checks/check_scrolled_config.py
```

Controlla con CPython sul PC la lettura di `scrolled.json`: file validi e sbagliati, numeri
di riga, le due lingue, effetti, formati dell'ora, icone e testi dei feed.
