#!/usr/bin/env python3
"""Alpe: der Schritt «Skripte (bash -n)» in tools/test.sh (V2, Plan 0.8 Nr. 149 (1); Nachtlauf vom 01.12.2026).

    python3 tests/test_testsh_skripte.py

Bis V2 stand dort «bash -n get.sh install.sh bootstrap.sh tools/*.sh tools/alpe» – bash prüft so nur die erste
Datei, die übrigen sind Argumente. Jetzt läuft «bash -n» je Datei, auch über packaging/*/*.sh. Der Test schneidet den
Schritt aus tools/test.sh heraus und führt ihn in einem Temp-Baum mit eigenen Dateien aus (nichts aus dem Repository
ausser dem Text des Schritts, eigenes HOME): je ein Fall mit einem Syntaxfehler an jeder Stelle der Liste muss genau
einen Fehlschlag zählen und die Datei nennen; ohne Fehler zählt er keinen.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
failures = 0


def check(cond, msg, extra=None):
    global failures
    print(("ok    " if cond else "FEHLER ") + msg)
    if not cond and extra is not None:
        print("       " + str(extra)[-800:])
    failures += 0 if cond else 1


text = open(os.path.join(REPO, "tools", "test.sh"), encoding="utf-8").read()
m = re.search(r'^step "Skripte \(bash -n\)"\n(.*?^done\n)', text, re.M | re.S)
check(m is not None, "tools/test.sh hat den Schritt «Skripte (bash -n)» mit einer Schleife")
if not m:
    sys.exit(1)
schritt = m.group(1)
check("packaging/*/*.sh" in schritt, "der Schritt nimmt packaging/*/*.sh mit")
check(not re.search(r"bash -n [^\"\n]*\.sh [^\n]*\.sh", schritt), "kein «bash -n» mit mehreren Dateien in einem Aufruf")

dateien = ["get.sh", "install.sh", "bootstrap.sh", "tools/werkzeug.sh", "tools/alpe", "packaging/fedora/vendor.sh",
           "packaging/arch/hilfe.sh"]
tmp = tempfile.mkdtemp(prefix="alpe-test-testsh-skripte-")
try:
    heim = os.path.join(tmp, "heim")
    os.makedirs(heim)
    umgebung = {k: v for k, v in os.environ.items() if k not in ("DBUS_SESSION_BUS_ADDRESS", "WAYLAND_DISPLAY", "DISPLAY")}
    umgebung.update(HOME=heim, XDG_CONFIG_HOME=heim + "/.config", XDG_CACHE_HOME=heim + "/.cache",
                    XDG_DATA_HOME=heim + "/.local/share", XDG_STATE_HOME=heim + "/.local/state")
    rahmen = ("set -uo pipefail\nfails=0\n"
              "step() { :; }\n"
              "run() { \"$@\" || { fails=$((fails + 1)); printf 'fehlgeschlagen: %s\\n' \"$*\"; }; }\n"
              + schritt + 'echo "fails=$fails"\n')

    def lauf(kaputt):
        baum = os.path.join(tmp, "baum")
        shutil.rmtree(baum, ignore_errors=True)
        for name in dateien:
            pfad = os.path.join(baum, name)
            os.makedirs(os.path.dirname(pfad), exist_ok=True)
            with open(pfad, "w", encoding="utf-8") as handle:
                handle.write("if then fi (\n" if name == kaputt else "#!/usr/bin/env bash\necho gut\n")
        return subprocess.run(["bash", "-c", rahmen], cwd=baum, env=umgebung, capture_output=True, text=True, timeout=60)

    aus = lauf(None)
    check(aus.returncode == 0 and aus.stdout.strip().endswith("fails=0"), "ohne Syntaxfehler: kein Fehlschlag",
          [aus.stdout, aus.stderr])
    for name in dateien:
        aus = lauf(name)
        check(aus.stdout.strip().endswith("fails=1") and ("fehlgeschlagen: bash -n %s" % name) in aus.stdout,
              "Syntaxfehler in %s: genau ein Fehlschlag, die Datei ist genannt" % name, [aus.stdout, aus.stderr])
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print("\n%s" % ("alle Prüfungen bestanden" if not failures else "%d FEHLER" % failures))
sys.exit(1 if failures else 0)
