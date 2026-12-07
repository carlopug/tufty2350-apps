# Scrolled: live data from your own web address

*[Italiano](scrolled-feed.it.md)*

The [Scrolled](scrolled.md) app can read text from the internet in two ways:

- **feed sign:** one sign shows text read from a web address, refreshed every N seconds;
- **remote signs:** the whole list of signs is downloaded from a web address, refreshed
  every N minutes.

This page is the contract between the badge and the server you write. Everything here
comes from the app source (`apps/scrolled/feeds.py`, `net.py`, `config.py`) and from the
firmware HTTP client (`fetch.AsyncFetch`, firmware 3.0.2).

## 1. What the badge sends

| | |
|---|---|
| Method | `GET`, HTTP/1.1, no body |
| Addresses | `http://` or `https://`, optional `:port`, any path and query string. No spaces |
| Headers | `Host`, `Connection: keep-alive`, a desktop Safari `User-Agent`. No cookies, no authentication headers |
| HTTPS | TLS without certificate checks (self-signed certificates work) |
| When | the first time as soon as WiFi is up, then every `every`. After a failure it tries again within 60 s |
| How many | one download at a time. Signs with the same address, field and template share one download |

To keep a secret out of reach, put a token in the query string
(`https://example.org/badge?k=…`) and check it on the server. The token is stored in
`scrolled.json`.

## 2. What the badge accepts

| | |
|---|---|
| Status | **exactly 200**. Redirects (301/302/307/308) are **not** followed and count as an error. Use the final address |
| Body framing | `Content-Length`, `Transfer-Encoding: chunked` or close-delimited |
| Size | at most 256 KB (firmware limit). Keep it **under a few KB**: the badge has little memory and a JSON answer is parsed whole |
| Headers | at most 4 KB in total |
| Encoding | UTF-8 |
| Time | no data for 15 s means failure |

On failure the sign keeps the last text it had: the waiting text before the first success
(`"text"`, default `...`). The menu (hold B) shows the WiFi state, and A/C retries at once.

## 3. Feed sign (`"mode": "feed", "source": "url"`)

```json
{"mode": "feed", "source": "url", "url": "https://example.org/badge.txt",
 "every": 60, "template": "{}", "text": "..."}
```

| Key | Meaning | Default |
|---|---|---|
| `url` | the address (required) | |
| `field` | JSON only: dotted path to the value, e.g. `data.items.0.title`. Numbers are list positions | whole body as text |
| `template` | the sign text; `{}` is replaced by the value | `{}` |
| `every` | seconds between two downloads, 30 to 86400 | 300 |
| `text` | shown until the first successful download | `...` |
| `direction`, `speed`, colours, effect, LEDs | like a text sign | |

### Plain text answer

With no `field`, the whole body is the text:

```
HTTP/1.1 200 OK
Content-Type: text/plain; charset=utf-8

Meeting room B: free until 15:30 [check]
```

### JSON answer

With `field`, the body must be JSON and the value at `field` is used:

```json
{"room": {"name": "B", "status": "free until 15:30"}, "people": 3}
```

- `"field": "room.status"` gives `free until 15:30`;
- `"field": "people"` with `"template": "[smile] {} in the lab"` gives `[smile] 3 in the lab`.

The value must be a string, a number or `true`/`false` (shown as `True`/`False`). A missing path, an object or a list
counts as an error, and the sign keeps its old text. Numbers are written like this:
- whole numbers without decimals: `21.0` becomes `21`;
- below 10, up to 4 decimals with trailing zeros removed: `1.08260` becomes `1.0826`;
- otherwise 2 decimals: `160.123` becomes `160.12`.

### How the text is cleaned

The text is cleaned **after** the template is applied:
- accented letters become plain ones: `città` becomes `citta`, `€` is dropped;
- curly quotes become straight quotes, `…` becomes `...`;
- new lines and tabs become spaces, and repeated spaces become one;
- every other character outside printable ASCII is dropped;
- the text is cut to 300 characters;
- an empty result counts as an error.

### Icons

`[name]` inside the text becomes a LED icon, also in downloaded text:

`heart star smile sun moon cloud partly rain snow fog bolt drop fire note coffee bell clock
wifi check cross right left up down euro dollar`

A name that is not in the list stays as plain text. Example answer:
`[sun] 21C  [up] EUR/USD 1.0826  [bell] Lunch at 13:00`.

## 4. Remote signs (`"remote"`)

In `scrolled.json`:

```json
"remote": {"url": "https://example.org/signs.json", "every": 15}
```

- `every` is in **minutes**, from 5 to 1440 (default 60).
- The answer is a complete Scrolled file with the same format and the same checks as
  `scrolled.json`. `"slots"` is required. `defaults` applies to the downloaded signs, and
  `language` is ignored.
- `network` and `remote` always come from the file on the badge, never from the download.
- If the answer is valid, its signs replace the ones on the badge, and a copy is saved as
  `/scrolled_remote.json`. That copy is used at start-up, even without WiFi, but only while
  `remote.url` stays the same: after a change of address the badge shows its own signs until
  the first download from the new one.
- If the answer is not valid, the badge keeps its signs, shows the error in a short message
  and tries again after 60 s.
- The [web editor](../apps/scrolled/editor/README.md) writes files in this format, and it shows the
  same errors as the badge.

A remote file can contain feed signs, so one address can manage the whole list and others
can supply the live values.

## 5. Ready-made sources (no server needed)

- `"source": "weather"` takes `lat`, `lon` and `name`, and reads Open-Meteo. The template uses
  `{name} {icon} {temp} {sky}`.
- `"source": "exchange"` takes `from` and `to`, and reads Frankfurter. The template uses
  `{from} {to} {rate}`.

## 6. A minimal server

Python standard library, plain text:

```python
from http.server import BaseHTTPRequestHandler, HTTPServer
import time

class Badge(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/badge.txt":
            self.send_error(404)
            return
        body = time.strftime("[clock] %H:%M  [heart] hello from the lab").encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

HTTPServer(("0.0.0.0", 8080), Badge).serve_forever()
```

The sign: `{"mode": "feed", "source": "url", "url": "http://192.168.1.57:8080/badge.txt", "every": 30}`.

Static hosting also works, as long as the address answers 200 without a redirect. Examples:
a file on GitHub Pages, `raw.githubusercontent.com`, or a Home Assistant or Node-RED
endpoint. To check an address, run `curl -i <url>`: the first line must be
`HTTP/1.1 200`.
