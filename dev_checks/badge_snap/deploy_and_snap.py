"""Copia un'app sul badge (Disk Mode), aspetta che venga aperta e ne scatta le schermate.

    python dev_checks/badge_snap/deploy_and_snap.py [--rimuovi=ALTRA_APP] APP UNITA PORTA CARTELLA passo [passo ...]

UNITA e' la cartella in cui il PC monta il badge in Disk Mode (per esempio una lettera di
unita' su Windows o /media/<utente>/<nome> su Linux); PORTA e' la sua porta seriale USB
(per esempio COMn su Windows, /dev/ttyACM0 su Linux).

1. aspetta UNITA (doppio tap su RESET), copia apps/APP + devsnap.py in
   UNITA/apps/APP e verifica ogni file byte per byte (--rimuovi=X cancella UNITA/apps/X);
2. aspetta che l'unita' sparisca (RESET) e che l'app risponda sulla seriale;
3. esegue i passi come snap.py (snap:NOME, wait:MS, fps, azioni dell'app).
"""
import filecmp
import os
import shutil
import sys
import time

import serial

QUI = os.path.dirname(os.path.abspath(__file__))
sys.argv, ARGS = sys.argv[:1], sys.argv[1:]
import snap as S  # noqa: E402  (snap.py: funzioni snap/aspetta; il suo main non parte su import)

DRIVE = None  # impostata da main() con l'argomento UNITA


def copia(app):
    src = os.path.join(QUI, "..", "..", "apps", app)
    dst = os.path.join(DRIVE, "apps", app)
    n = 0
    for root, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        rel = os.path.relpath(root, src)
        os.makedirs(os.path.join(dst, rel), exist_ok=True)
        for f in files:
            a, b = os.path.join(root, f), os.path.join(dst, rel, f)
            shutil.copyfile(a, b)
            assert filecmp.cmp(a, b, shallow=False), "copia diversa: " + b
            n += 1
    shutil.copyfile(os.path.join(QUI, "devsnap.py"), os.path.join(dst, "devsnap.py"))
    print("copiati %d file + devsnap.py in %s" % (n, dst), flush=True)


def app_pronta(porta, timeout=900):
    fine = time.time() + timeout
    while time.time() < fine:
        try:
            with serial.Serial(porta, 115200, timeout=0.5) as s:
                s.reset_input_buffer()
                s.write(b"fps\n")
                t = time.time() + 2
                while time.time() < t:
                    r = s.readline().decode("utf-8", "replace")
                    if r.startswith("FPS"):
                        return
        except (serial.SerialException, OSError):
            pass
        time.sleep(1)
    raise TimeoutError("l'app non risponde sulla seriale")


def main():
    rimuovi = [a.split("=", 1)[1] for a in ARGS if a.startswith("--rimuovi=")]
    args = [a for a in ARGS if not a.startswith("--rimuovi=")]
    global DRIVE
    app, DRIVE, porta, out, passi = args[0], args[1], args[2], args[3], args[4:]
    print("aspetto l'unita'", DRIVE, "...", flush=True)
    while not os.path.isdir(os.path.join(DRIVE, "apps")):
        time.sleep(1)
    time.sleep(2)
    for r in rimuovi:
        d = os.path.join(DRIVE, "apps", r)
        if os.path.isdir(d) and r and r != app:
            shutil.rmtree(d)
            print("rimossa", d, flush=True)
    copia(app)
    print("COPIATO: espelli", DRIVE + ", premi RESET e apri l'app", flush=True)
    while os.path.isdir(os.path.join(DRIVE, "apps")):
        time.sleep(1)
    app_pronta(porta)
    print("app aperta, parto con i passi", flush=True)
    os.makedirs(out, exist_ok=True)
    n = 0
    with serial.Serial(porta, 115200, timeout=0.5) as s:
        s.reset_input_buffer()
        for p in passi:
            if p.startswith("snap:"):
                n += 1
                S.snap(s, os.path.join(out, "%02d_%s.png" % (n, p[5:])))
            elif p.startswith("wait:"):
                time.sleep(int(p[5:]) / 1000)
            else:
                s.write(p.encode() + b"\n")
                r = S.aspetta(s, "FPS" if p == "fps" else ("OK", "ERR"))
                print("  ", p, "->", r, flush=True)
    print("FINITO", flush=True)


main()
