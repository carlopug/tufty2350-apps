# Multi Badge Editor: note tecniche

Specifica di quello che l'editor web riproduce dell'app `multi_badge` per Tufty 2350.
È scritta per chi deve modificare l'editor o l'app, anche un LLM in una sessione futura.
La fonte di verità è sempre il codice dell'app (`apps/multi_badge/__init__.py`): se le due
cose divergono, ha ragione l'app e questo file va aggiornato.

Le regole marcate **[misurato]** sono state verificate al pixel contro l'app vera eseguita
nel simulatore ufficiale <https://try.badgewa.re/> (novembre 2026).

## 1. Formato di `badge.json`

```json
{ "config": { ...layout comune... }, "profiles": [ { ...profilo... }, ... ] }
```

L'app cerca `badge.json`, poi `badge.example.json`, nella propria cartella
(`/system/apps/multi_badge`, che diventa la directory corrente). Formati vecchi ancora letti:
un array di profili, oppure un singolo oggetto profilo, entrambi senza `config`.
Con un array vuoto o un valore non valido si ottiene un solo profilo di default.

### `config` (comune a tutti i profili)

| Chiave | Default | Intervallo | Note |
|---|---|---|---|
| `BADGE_HEIGHT` | 170 | 100–220 | altezza della scheda frontale; il bordo inferiore resta a y=228 |
| `BADGE_BG_COLOR` | `#FCFCFC` | | colore della scheda, se il profilo non lo personalizza |
| `LOGO_X` / `LOGO_Y` | 106 / 18 | 0–212 / 0–132 | angolo del riquadro logo 108×108 |
| `NAME_Y` | 132 | 0–240 | y del nome (vedi §3) |
| `ROLE_TEXT_Y` | 179 | 0–240 | y del testo del ruolo |
| `ROLE_BG_COLOR` | `#141E2D` | | colore della pillola del ruolo |
| `PAGE_TRANSITION` | `wipe` | `wipe` / `none` | qualsiasi altro valore diventa `wipe` |
| `PAGE_TRANSITION_MS` | 160 | 80–1000 | durata della tendina |
| `PAGE_TRANSITION_COLOR` | `#141E2D` | | colore della tendina |

I numeri passano da `int()` e poi vengono limitati all'intervallo; se la conversione fallisce
si usa il default.

### Profilo

| Chiave | Default | Dove si vede |
|---|---|---|
| `ID` | `""` | da nessuna parte: dà il nome al file di cache del QR |
| `NAME` | `Your Name` | fronte e retro |
| `ROLE` | `Role` | pillola del fronte; `TITLE` nel vCard |
| `LOGO` | `""` | percorso relativo alla cartella dell'app, es. `assets/logos/x.png` |
| `LOGO_LABEL` | `LOGO` | testo mostrato nel riquadro se il logo manca o non si carica |
| `PHONE`, `EMAIL` | `""` | retro (con `-` se vuoti) e vCard |
| `FIRST_NAME`, `LAST_NAME`, `COMPANY`, `WEBSITE` | `""` | solo nel vCard del QR |
| `NAME_FONT_NAME` | `DynaPuff-Medium.af` | `.af` aggiunto se manca; se non esiste si usa il default |
| `NAME_FONT_SIZE` | 22 | 8–32 |
| `NAME_SHADOW` | `true` | accetta anche `"true"`/`"false"` come stringhe |
| `ROLE_FONT_NAME` | `MonaSans-Medium.af` | |
| `ROLE_FONT_SIZE` | 14 | 8–32 |
| `BG_COLOR` | `#FFFFFF` | sfondo animato dietro la scheda |
| `ROLE_TEXT_COLOR` | `#FFFFFF` | testo nella pillola |
| `BADGE_BG_COLOR`, `ROLE_BG_COLOR` | assenti | se presenti sostituiscono il valore di `config` |
| `NAME_Y`, `ROLE_TEXT_Y` | assenti | come sopra; conta la **presenza** della chiave, 0 è valido |

- Vecchi nomi ancora accettati: `JOB`, `JOB_FONT_NAME`, `JOB_FONT_SIZE`, usati solo se manca
  la chiave `ROLE*` corrispondente.
- Colori: `"#RRGGBB"`, `"RRGGBB"` oppure `[r, g, b]`.
- L'editor scrive sempre `"#RRGGBB"` maiuscolo, con le chiavi in quest'ordine:
  1. i campi del profilo nell'ordine della tabella;
  2. `NAME_Y` subito dopo `NAME_SHADOW`;
  3. `ROLE_TEXT_Y` dopo `ROLE_FONT_SIZE`;
  4. `BADGE_BG_COLOR` e `ROLE_BG_COLOR` dopo `BG_COLOR`.
- Indentazione di 2 spazi, caratteri non ASCII scritti come `\uXXXX`, a capo finale.
- Le chiavi sconosciute vengono scartate al salvataggio.

Font del firmware (`/system/assets/fonts`): `DynaPuff-Medium.af`, `IndieFlower-Regular.af`,
`MonaSans-Medium.af`. Il testo dei contatti e del segnaposto del logo usa sempre Mona Sans.

## 2. Font Alright Fonts (`.af`)

Formato vettoriale di pico_vector, interi big-endian:

```
0   "af!?"            magia
4   u16 flags         0 = conteggi punti a 8 bit, 1 = a 16 bit
6   u16 glyph_count
8   u16 path_count    totale di controllo
10  u16 point_count   totale di controllo
12  glyph_count × { u16 codepoint, i8 x, i8 y, u8 w, u8 h, u8 advance, u8 path_count }
    per ogni glifo e ogni suo path: numero di punti (u8 o u16)
    per ogni glifo, path e punto: (i8 x, i8 y)
```

- Coordinate in unità −128..127, con y verso il basso. In pixel: `valore × size / 128`.
- I path sono poligoni chiusi già appiattiti; si riempiono con la regola even-odd.
- Non c'è kerning: l'avanzamento è solo `advance`.
- **[misurato]** I caratteri che non sono nel font vengono saltati, con avanzamento zero.
  I tre font del firmware **non hanno le lettere accentate** (à è é ì ò ù…): sul badge
  «Niccolò» diventa «Niccol». Il vCard del QR invece le contiene, perché è UTF-8.
- `screen.measure_text(testo, size)` restituisce come larghezza l'ingombro reale dei contorni.
  **[misurato]** Come altezza restituisce `size`, non l'ingombro dei glifi: lo si vede dalla
  centratura verticale del testo segnaposto del logo.

## 3. Regole di disegno (schermo 320×240)

- **Testo.** **[misurato]** `screen.text(msg, x, y, size)` mette la linea di base a `y + size`:
  `y` è il bordo superiore di una riga alta `size`.
- **Testo centrato.** `x = 160 − larghezza/2`. L'ombra del nome è lo stesso testo spostato di
  (+2, +2), colore `rgba(20,40,60,100)`, disegnato prima del testo nero.
- **Riduzione automatica.** Se il testo è più largo del limite, la dimensione scende di 1 px
  alla volta finché entra, senza scendere sotto il minimo:

  | Testo | Dimensione iniziale | Larghezza max | Minimo |
  |---|---|---|---|
  | nome | `NAME_FONT_SIZE` | 270 | 12 |
  | ruolo | `ROLE_FONT_SIZE` | 238 | 10 |
  | telefono | 16 | 232 | 10 |
  | email | 15 | 232 | 9 |
  | testo segnaposto del logo | 24 | 88 | 12 |

  Il retro usa la stessa dimensione del nome calcolata per il fronte.
- **Bordi.** **[misurato]** `shape.stroke(n)` disegna il bordo **all'interno** della forma:
  una corona larga n px sopra il colore della forma stessa. Sulla scheda bianca un bordo
  `rgba(20,30,45,100)` appare grigio `#A1A5AB`.
- **Ordine di disegno di un fotogramma** (`update()`):
  1. riempimento con `BG_COLOR`;
  2. ripple: tessere 8×8 nere con alfa 80–130, 16 livelli. Fase = distanza dal punto
     (160, 104) × 256/(2π·12), più il tempo × 256/(2π·400), con `ticks` in ms;
  3. ombra della scheda: la stessa forma spostata di (+5, +5), `rgba(20,30,45,90)`;
  4. scheda con `BADGE_BG_COLOR` e bordo di 3 px `rgba(20,30,45,100)`:
     - fronte: x 12, larghezza 296, y = 228 − `BADGE_HEIGHT`, raggio 14;
     - retro: rettangolo (12, 12, 296, 216);
  5. contenuto del fronte o del retro;
  6. tendina, se c'è un passaggio in corso.
- **Fronte.**
  - **Logo:**
    - ombra (+4, +4) `rgba(20,30,45,80)`;
    - riquadro bianco 108×108 con raggio 14 e bordo di 2 px;
    - l'immagine viene adattata in 100×100 a (LOGO_X+4, LOGO_Y+4) mantenendo le proporzioni;
    - senza immagine, il `LOGO_LABEL` in `rgb(20,30,45)` è centrato in quell'area.
  - **Nome** a `NAME_Y`.
  - **Pillola del ruolo:** (30, 169, 260, 36) con raggio 18, **fissa** (non segue `ROLE_TEXT_Y`).
    Il testo del ruolo è centrato orizzontalmente a `ROLE_TEXT_Y`.
  - **Pallini dei profili** a y=218, distanziati di 14 px:
    - quello attivo ha raggio 3, colore `rgb(20,30,45)`;
    - gli altri raggio 2, colore `rgb(130,135,145)`;
    - c'è un pallino anche quando il profilo è uno solo.
- **Retro.**
  - Nome a y=16.
  - Riquadri delle icone `rgb(235,237,240)` a (26, 47) e (26, 70), 24×22, raggio 6.
  - Icona telefono: poligono pieno. Icona email: rettangolo 18×14 con bordo di 2 px più il
    triangolo della patta.
  - Telefono a (58, 50) ed email a (58, 73), in `rgb(20,30,45)`.
  - QR: vedi §4.
- **Tendina** (tasto B, `PAGE_TRANSITION` = `wipe`):
  - `progress` = tempo trascorso / `PAGE_TRANSITION_MS`;
  - la faccia cambia quando `progress` arriva a 0,5;
  - larghezza = 296 × smoothstep(1 − |2·progress − 1|), centrata in x=160;
  - altezza da y=12 per 216 px.

  Con `none` la faccia cambia subito.
- **Non simulato dall'editor:** i tasti A/C tenuti premuti. Sul badge sostituiscono
  `BG_COLOR` con `color.oklch(255, chroma, 255)`, con `chroma` che varia di ±5 per fotogramma,
  e la scala esatta di oklch nel firmware non è nota.

## 4. QR del retro

Payload vCard 3.0, righe separate da CRLF e CRLF finale. I valori sono escapati come segue:
`\` → `\\`, a capo → `\n`, `;` → `\;`, `,` → `\,`.

```
BEGIN:VCARD
VERSION:3.0
N:<LAST_NAME>;<FIRST_NAME>;;;
FN:<NAME>
ORG:<COMPANY>                  solo se non vuoto
TITLE:<ROLE>                   solo se non vuoto
TEL;TYPE=CELL:<PHONE>          solo se non vuoto
EMAIL;TYPE=INTERNET:<EMAIL>    solo se non vuoto
URL:<WEBSITE>                  solo se non vuoto
END:VCARD
```

**Codifica (uQR).** Il badge usa uQR (porting MicroPython di python-qrcode) con questi parametri:
- correzione d'errore L, bordo di 4 moduli;
- `add_data(payload, optimize=0)`: un solo blocco, con il modo scelto sull'intero payload
  (numerico, alfanumerico o byte UTF-8; un vCard è sempre byte);
- versione minima che contiene i dati;
- maschera col punteggio `make_lost_point` più basso.

**Codifica (editor).** L'editor usa qrcode-generator (Kazuhiko Arase, MIT) con due modifiche:
la stessa scelta del modo e il porting di `make_lost_point`. La funzione originale di Arase
sceglie maschere diverse. Verificato con uQR eseguito in CPython: matrici identiche su 9
payload, dalla versione 1 alla 17.

**Disegno.**
- La dimensione della matrice comprende il bordo: per esempio 61 = versione 9 + 2×4.
- Scala = `130 // dimensione`. La matrice viene centrata in un quadrato bianco 130×130 a
  (95, 94), con un'ombra (+3, +3) `rgba(20,30,45,60)`.
- Con scala < 1, o se la generazione fallisce, compare «QR unavailable». Con scala 1
  (matrice oltre 65 moduli) il codice esce con moduli da 1 px, difficili da leggere:
  l'editor lo segnala.

**Cache su badge.**
- File: `/cache/multi_badge/qr_<chiave>.bin`, con intestazione `BQR1`, impronta FNV-1a a
  32 bit del payload e dimensione, poi i bit della matrice.
- Chiave: l'`ID` in minuscolo; ogni sequenza di caratteri fuori da `[a-z0-9_-]` diventa
  un solo `_`, e i `_` iniziali e finali vengono tolti.
- Senza ID si usa `profile_<fnv1a(vcard) in esadecimale>`. Se due profili hanno la stessa
  chiave, al secondo si aggiunge `_<fnv1a>`.
- La cache si rigenera da sola quando il payload cambia, perché l'impronta non coincide più.

## 5. File e salvataggio nell'editor

- **Chrome/Edge (File System Access).**
  - «Apri cartella app» chiede accesso in lettura e scrittura alla cartella scelta.
  - Cerca `badge.json`, oppure `badge.example.json`, nella cartella stessa e in
    `multi_badge/`, `apps/multi_badge/` e `system/apps/multi_badge/`. Si può quindi scegliere
    anche la radice dell'unità del badge.
  - «Salva» scrive `badge.json` e i loghi nuovi in `assets/logos/`, direttamente nella cartella.
  - L'API non funziona dentro un iframe (per esempio un Artifact di claude.ai): in quel caso
    si usa automaticamente il metodo degli altri browser.
- **Altri browser.**
  - La cartella si apre con `<input webkitdirectory>`.
  - «Salva» scarica `badge.json` più i loghi importati, da copiare a mano.
- **Solo `badge.json`.** I loghi non sono leggibili: «Carica loghi» associa i file scelti ai
  `LOGO` dei profili, in base al nome del file.
- **Importazione di un logo.** Imposta `LOGO = "assets/logos/<nome file>"`. Il file viene
  scritto o scaricato solo al salvataggio, e solo se qualche profilo lo usa ancora.
- **Avvisi nella pagina:**
  - QR troppo grande o con moduli da 1 px;
  - testo ridotto automaticamente;
  - font non presente nel firmware;
  - caratteri mancanti nei font;
  - logo non caricato nell'editor;
  - ID assente o chiave di cache QR duplicata.

## 6. Verifiche fatte

Gli script di verifica sono stati usati durante lo sviluppo e non fanno parte della pagina.

- **Lettura e scrittura:** il JSON prodotto è identico byte per byte a quello dell'editor
  desktop precedente in Python. Sono stati provati l'esempio, i formati vecchi, gli override
  a 0, gli accenti e le chiavi sconosciute.
- **QR:** le matrici sono identiche a quelle che uQR genera in CPython sugli stessi payload.
- **Confronto visivo col simulatore:** l'app è stata eseguita nel simulatore con lo sfondo
  congelato a `ticks = 0`. Il framebuffer catturato è stato confrontato con il canvas
  dell'editor.
  - Posizioni e dimensioni di testi, schede, icone, pillola e pallini coincidono, e il QR è
    identico al pixel.
  - Resta l'1,4–3,4% di pixel diversi, solo sull'antialiasing dei contorni del testo.
