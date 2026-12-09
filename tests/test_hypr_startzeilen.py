#!/usr/bin/env python3
"""Alpe: die eine Regel für die Startzeilen unter ~/.config/hypr (Plan 0.8 Nr. 160 (6), Nachtlauf vom 12.12.2026, Teil 3.2).

    python3 tests/test_hypr_startzeilen.py

«alpe doctor» liest tools/hypr-startzeilen.sh; get.sh läuft auch als «curl … | bash» ohne Checkout und trägt darum den Teil
zwischen den Marken «== hypr-startzeilen: Anfang …» und «== hypr-startzeilen: Ende ==» selbst. Hier: beide Teile sind Zeichen
für Zeichen gleich, jede Marke steht genau einmal, «alpe doctor» liest die Datei und benutzt startzeilen_zeilen, und das
Makefile installiert die Datei. Den Vergleich der Ausgaben (doctor gegen «get.sh --check» auf Bäumen mit Ordner-Verweisen)
macht tests/test_get.py. Liest nur Dateien des Repositorys, startet nichts.
"""
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANFANG = "# == hypr-startzeilen: Anfang (gleich in get.sh und tools/hypr-startzeilen.sh, Plan 0.8 Nr. 160 (6)) =="
ENDE = "# == hypr-startzeilen: Ende =="
failures = 0


def check(cond, msg, extra=None):
    global failures
    print(("ok    " if cond else "FEHLER ") + msg)
    if not cond and extra is not None:
        print("       %s" % (extra,))
    failures += 0 if cond else 1


def lies(rel):
    try:
        with open(os.path.join(REPO, rel), encoding="utf-8") as handle:
            return handle.read()
    except OSError:
        return ""


def teil(text):
    """Der Teil zwischen den Marken (samt Marken) oder None, wenn eine Marke fehlt oder doppelt ist."""
    zeilen = text.splitlines()
    if zeilen.count(ANFANG) != 1 or zeilen.count(ENDE) != 1:
        return None
    a, e = zeilen.index(ANFANG), zeilen.index(ENDE)
    return "\n".join(zeilen[a:e + 1]) if a < e else None


get = lies("get.sh")
helfer = lies("tools/hypr-startzeilen.sh")
t_get, t_helfer = teil(get), teil(helfer)
check(t_helfer is not None and "startzeilen_dateien()" in t_helfer and "startzeilen_zeilen()" in t_helfer
      and "START_RE=" in t_helfer,
      "Nr. 160 (6): tools/hypr-startzeilen.sh trägt die Marken genau einmal und darin START_RE, startzeilen_dateien und "
      "startzeilen_zeilen")
check(t_get is not None and t_get == t_helfer,
      "Nr. 160 (6): get.sh trägt den Teil zwischen den Marken Zeichen für Zeichen gleich wie tools/hypr-startzeilen.sh",
      None if t_get is None or t_helfer is None else [i for i, (x, y) in enumerate(zip(t_get.splitlines(), t_helfer.splitlines()), 1) if x != y][:5])
alpe = lies("tools/alpe")
check('. "$ALPE_DIR/tools/hypr-startzeilen.sh"' in alpe and "< <(startzeilen_zeilen)" in alpe
      and not re.search(r"grep -R[a-zA-Z]*[^\n]*dms", alpe),
      "Nr. 160 (6): «alpe doctor» liest tools/hypr-startzeilen.sh und nennt die Zeilen aus startzeilen_zeilen (kein eigenes "
      "grep -R mehr)")
make = lies("Makefile")
m = re.search(r"^TOOLS := (.*?)(?<!\\)\n", make, re.S | re.M)
check(m is not None and "hypr-startzeilen.sh" in m.group(1).split(),
      "Nr. 160 (6): das Makefile installiert tools/hypr-startzeilen.sh mit den übrigen Werkzeugen (TOOLS)")
print("alle Prüfungen bestanden" if failures == 0 else "%d Prüfung(en) fehlgeschlagen" % failures)
sys.exit(1 if failures else 0)
