"""Pilota un'app sul badge vero via seriale e ne salva le schermate (vedi devsnap.py).

    python dev_checks/badge_snap/snap.py PORTA CARTELLA passo [passo ...]

PORTA e' la porta seriale USB del badge (per esempio COMn su Windows, /dev/ttyACM0 su Linux).

Passi:
    snap:NOME     salva CARTELLA/NN_NOME.png (320x240 ingrandito x2, pixel esatti)
    wait:MS       aspetta MS millisecondi
    fps           stampa fps e durata del fotogramma misurati sul badge
    altro         invia il comando cosi' com'e' (azioni dell'app: next, prev, up, b...)

Il badge deve avere l'app aperta con devsnap.py nella sua cartella.
"""
import base64
import os
import sys
import time

import serial
from PIL import Image


def leggi_riga(s, timeout=10):
    # readline() con timeout puo' restituire mezza riga: accumulo fino all'a capo
    fine = time.time() + timeout
    buf = b""
    while time.time() < fine:
        buf += s.readline()
        if buf.endswith(b"\n"):
            return buf.decode("utf-8", "replace").rstrip("\r\n")
    raise TimeoutError("nessuna risposta dal badge (ricevuto: %r)" % buf[:80])


def aspetta(s, prefisso, timeout=10):
    while True:
        r = leggi_riga(s, timeout)
        if r.startswith(prefisso):
            return r
        if r.strip():
            print("   badge:", r)


def snap(s, percorso, chunk=3 * 1024):
    s.write(b"snap\n")
    testa = aspetta(s, "SNAP-BEGIN", 15).split()
    w, h, stride, n = int(testa[1]), int(testa[2]), int(testa[3]), int(testa[4])
    totale = stride * h
    dati = bytearray()
    for i in range(n):
        atteso = min(chunk, totale - i * chunk)
        for tentativo in range(5):
            s.write(b"chunk %d\n" % i)
            r = aspetta(s, "C %d " % i, 10)
            try:
                pezzo = base64.b64decode(r.split(" ", 2)[2])
            except (ValueError, IndexError):
                pezzo = b""
            if len(pezzo) == atteso:
                dati += pezzo
                break
        else:
            raise RuntimeError("pezzo %d rovinato 5 volte di fila" % i)
    righe = b"".join(bytes(dati[y * stride:y * stride + w * 4]) for y in range(h))
    img = Image.frombytes("RGBA", (w, h), righe).convert("RGB")
    img.resize((w * 2, h * 2), Image.NEAREST).save(percorso)
    print("  ", os.path.basename(percorso), flush=True)


def main():
    porta, out, passi = sys.argv[1], sys.argv[2], sys.argv[3:]
    os.makedirs(out, exist_ok=True)
    n = len([f for f in os.listdir(out) if f.endswith(".png")])
    with serial.Serial(porta, 115200, timeout=0.5) as s:
        s.reset_input_buffer()
        for p in passi:
            if p.startswith("snap:"):
                n += 1
                snap(s, os.path.join(out, "%02d_%s.png" % (n, p[5:])))
            elif p.startswith("wait:"):
                time.sleep(int(p[5:]) / 1000)
            else:
                s.write(p.encode() + b"\n")
                r = aspetta(s, "FPS" if p == "fps" else ("OK", "ERR"))
                print("  ", p, "->", r)


if __name__ == "__main__":
    main()
