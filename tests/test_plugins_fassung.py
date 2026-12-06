#!/usr/bin/env python3
"""Alpe: «requires_alpe» der Plugins im Repository gegen die Version in shell/Common/Brand.qml (Plan 0.8 Nr. 156 (11)).

    python3 tests/test_plugins_fassung.py

Jedes plugins/*/plugin.json nennt «requires_alpe» gleich ">=" + Brand.version – hebt eine Fassung die Version an, fällt
ein vergessenes Plugin hier auf. Liest nur Dateien; eine fehlende oder unlesbare Datei ist ein FEHLER dieser Prüfung,
kein Abbruch.
"""
import glob
import json
import os
import re

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
failures = 0


def check(cond, msg, detail=""):
    global failures
    print(("ok    " if cond else "FEHLER ") + msg)
    if not cond and detail:
        print("       " + str(detail))
    failures += 0 if cond else 1


def lies(pfad):
    try:
        with open(pfad, encoding="utf-8") as handle:
            return handle.read()
    except (OSError, UnicodeDecodeError) as fehler:     # Prüfung zu 878160b: auch ungültiges UTF-8 ist ein FEHLER
        return fehler


brand_text = lies(os.path.join(REPO, "shell", "Common", "Brand.qml"))
m = re.search(r'readonly property string version:\s*"([^"]+)"', brand_text) if isinstance(brand_text, str) else None
brand = m.group(1) if m else None
check(brand is not None, "Brand.qml nennt die Version (%s)" % brand, brand_text if not isinstance(brand_text, str) else "")

plugins = sorted(glob.glob(os.path.join(REPO, "plugins", "*", "plugin.json")))
check(len(plugins) >= 1, "es gibt Plugins unter plugins/ (%d)" % len(plugins))
abweichend = []
for p in plugins:
    name = os.path.relpath(p, REPO)
    text = lies(p)
    try:
        daten = json.loads(text) if isinstance(text, str) else None
    except ValueError as fehler:
        daten, text = None, fehler
    wert = daten.get("requires_alpe") if isinstance(daten, dict) else None
    if brand is None or wert != ">=" + brand:
        abweichend.append((name, wert if daten is not None else text))
check(brand is not None and abweichend == [],
      "Nr. 156 (11): «requires_alpe» jedes Plugins ist \">=\" + Brand.version (\">=%s\")" % brand, abweichend)

print("\nalle Prüfungen bestanden" if failures == 0 else "\n%d FEHLER" % failures)
raise SystemExit(1 if failures else 0)
