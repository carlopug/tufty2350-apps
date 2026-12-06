# Modulo di SVILUPPO per i test sul badge vero (non fa parte delle app).
#
# Copiato nella cartella di un'app, le permette di ricevere comandi dalla
# seriale USB e di rispondere, senza toccare i tasti:
#   snap        congela il fotogramma (RGBA); poi "chunk N" ne invia il pezzo N in base64
#   fps         fotogrammi al secondo e tempo medio fra due fotogrammi
#   <azione>    esegue un'azione registrata dall'app (es. next, up, b)
# Lato PC: dev_checks/badge_snap/snap.py.
#
# L'app lo usa solo se il file c'e':
#   try:
#       import devsnap
#   except ImportError:
#       devsnap = None
#   ...alla fine di update():  if devsnap: devsnap.poll(AZIONI)

import binascii
import select
import sys
import time

_poll = select.poll()
_poll.register(sys.stdin, select.POLLIN)
_buf = ""
_last = None
_acc = 0
_n = 0


CHUNK = 3 * 1024
_frame = None


def _snap():
    # Copia ferma del fotogramma: il PC poi la chiede a pezzi con "chunk N".
    # Inviarla tutta di fila perde dati (l'uscita USB scarta quando e' piena).
    global _frame
    n = screen.stride * screen.height
    _frame = bytes(memoryview(screen.raw)[:n])
    print("SNAP-BEGIN", screen.width, screen.height, screen.stride, (n + CHUNK - 1) // CHUNK)


def _chunk(i):
    a = i * CHUNK
    sys.stdout.write("C %d " % i)
    sys.stdout.write(binascii.b2a_base64(_frame[a:a + CHUNK]))


def _cmd(c, actions):
    global _acc, _n
    if c == "snap":
        _snap()
    elif c.startswith("chunk "):
        _chunk(int(c[6:]))
    elif c == "fps":
        ms = _acc / _n / 1000 if _n else 0
        print("FPS %.1f frame=%.1fms n=%d" % (1000 / ms if ms else 0, ms, _n))
        _acc = _n = 0
    elif c in actions:
        actions[c]()
        print("OK", c)
    elif c:
        print("ERR", c)


def poll(actions):
    global _buf, _last, _acc, _n
    now = time.ticks_us()
    if _last is not None:
        _acc += time.ticks_diff(now, _last)
        _n += 1
    _last = now
    while _poll.poll(0):
        ch = sys.stdin.read(1)
        if ch in ("\n", "\r"):
            c, _buf = _buf.strip(), ""
            _cmd(c, actions)
        else:
            _buf += ch
