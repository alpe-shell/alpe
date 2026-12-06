#!/usr/bin/env python3
"""Alpe: der CI-Job «tests» in .github/workflows/tests.yml – PySide6-Essentials fest auf 6.12.0 (Plan 0.8 Nr. 157 (4),
Nachtlauf vom 09.12.2026, Teil 1.2).

    python3 tests/test_ci_tests.py

Mit PySide6-Essentials 6.12.1 wurde tests/test_svg.py im Job rot (Lauf 47635336414 und 47682440120: «Gegenprobe: eine
Datei mit fehlerhaften Pfaddaten wird mit Namen genannt … {}»). Bis der Fehler am PC unter 6.12.1 nachgestellt ist, hält
der Job die Fassung fest; der Kommentar darüber nennt die Frist. Wie tests/test_ci_fedora.py ohne YAML-Parser: der Block
des Jobs bis zum nächsten. Fehlt die Datei oder der Job, ist das ein FEHLER, kein Abbruch.
"""
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
failures = 0


def check(cond, msg, extra=None):
    global failures
    print(("ok    " if cond else "FEHLER ") + msg)
    if not cond and extra is not None:
        print("       " + str(extra)[-1500:])
    failures += 0 if cond else 1


try:
    with open(os.path.join(REPO, ".github", "workflows", "tests.yml"), encoding="utf-8") as handle:
        workflow = handle.read()
except OSError as fehler:
    workflow = ""
    check(False, "CI: .github/workflows/tests.yml lesbar", fehler)

job = re.search(r"^  tests:\n(.*?)(?=^  \S|\Z)", workflow, re.M | re.S)
check(job is not None, "CI: Job «tests» vorhanden")
block = job.group(1) if job else ""
# die pip-Zeilen ohne Kommentare
pip = [z.strip() for z in block.splitlines() if re.match(r"\s*pip3? install\b", z)]
pakete = [w for z in pip for w in z.split()[2:] if not w.startswith("-")]
pyside = [w for w in pakete if re.match(r"(?i)pyside6", w)]
check(len(pip) >= 1, "Job «tests» installiert die Python-Abhängigkeiten mit pip", pip)
check(pyside == ["PySide6-Essentials==6.12.0"],
      "Nr. 157 (4): PySide6-Essentials im Job «tests» genau auf 6.12.0 festgehalten (mit 6.12.1 war tests/test_svg.py rot)",
      pyside)
# der Kommentar unmittelbar vor dem Schritt nennt Grund und Frist
schritt = re.search(r"((?:^ {6}#.*\n)+)^ {6}- name: Python-Abhängigkeiten\n", block, re.M)
kommentar = schritt.group(1) if schritt else ""
check("6.12.1" in kommentar and "Frist" in kommentar and "nachgestellt" in kommentar and "Nr. 157 (4)" in kommentar,
      "der Kommentar über dem Schritt nennt 6.12.1, den Entscheid und die Frist (bis der Fehler am PC nachgestellt ist)",
      kommentar or block[:600])
# kein zweiter Weg, auf dem PySide6 ungepinnt ins Job kommt (etwa pip install PySide6 an anderer Stelle)
andere = [z for z in block.splitlines() if re.search(r"(?i)pyside6", z) and not z.strip().startswith("#")
          and "PySide6-Essentials==6.12.0" not in z]
check(andere == [], "im Job «tests» keine weitere Zeile, die PySide6 ohne Fassung holt", andere)

print()
if failures:
    print("%d Prüfung(en) fehlgeschlagen" % failures)
    sys.exit(1)
print("alle Prüfungen bestanden")
