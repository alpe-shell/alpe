#!/usr/bin/env python3
"""Alpe: Prüfungen für die Doku (Nachtlauf vom 11.12.2026, Teil 4) – Verweise und Befehlsnamen gegen das CLI.

    python3 tests/test_doku.py

Für README.md, docs/plugins-anpassen.md, docs/nach-qt-update.md und (Plan 0.8 Nr. 160 (5)) docs/technik.md:
1. Verweise: jedes [Text](Ziel) ohne Schema (http:, https:, mailto:) und ohne reinen Anker zeigt auf eine Datei oder
   einen Ordner im Repository (relativ zur Datei, ein Anker «#…» wird abgeschnitten).
2. Befehle: in Code (`…` und Blöcke mit ```) nennt jedes «alpe WORT» – «alpe» als eigenes Wort, nicht alpe-dienst,
   alpe-shell oder Teil eines Pfads – einen Unterbefehl aus der obersten Fallunterscheidung von tools/alpe. Alles andere
   reichte tools/alpe an den Dienst weiter, dann gehört es in die Doku als «alpe-dienst …».
3. «alpe umzug …»: jede Option «--x» steht in tools/umzug.py als add_argument, ein Wort ohne «--» ist «aufraeumen».
4. Pfade: in Code genannte Pfade unter tools/, docs/, packaging/, shell/, plugins/, tests/ oder design/ gibt es (ohne
   Muster mit «*» oder «<…>»).
Jede Prüfung zählt ihren Fehler und läuft weiter; fehlt eine Datei, ist das ein Fehler, kein Abbruch.
"""
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Plan 0.8 Nr. 160 (5) (P6 (b)): dazu docs/technik.md
DATEIEN = ("README.md", os.path.join("docs", "plugins-anpassen.md"), os.path.join("docs", "nach-qt-update.md"),
           os.path.join("docs", "technik.md"))
failures = 0


def check(cond, msg, extra=None):
    global failures
    print(("ok    " if cond else "FEHLER ") + msg)
    if not cond and extra is not None:
        print("       " + str(extra)[:2000])
    failures += 0 if cond else 1


def lies(rel):
    try:
        with open(os.path.join(REPO, rel), encoding="utf-8") as handle:
            return handle.read()
    except OSError:
        return None


def unterbefehle():
    """Die Fälle der obersten Fallunterscheidung von tools/alpe (case "${1:-help}" in … esac, Zeilen ohne Einrückung)."""
    text = lies(os.path.join("tools", "alpe")) or ""
    namen, drin = set(), False
    for zeile in text.splitlines():
        if zeile.startswith('case "${1:-help}" in'):
            drin = True
            continue
        if drin and zeile.startswith("esac"):
            break
        m = re.match(r"^([a-z][a-z|-]*)\)", zeile) if drin else None
        if m:
            namen |= set(m.group(1).split("|"))
    return namen


def umzug_optionen():
    return set(re.findall(r'add_argument\(\s*"(--[a-z-]+)"', lies(os.path.join("tools", "umzug.py")) or ""))


def code_teile(text):
    """Inhalt der Blöcke mit ``` (je Zeile) und der Stellen `…` ausserhalb davon."""
    teile, block, rest = [], False, []
    for zeile in text.splitlines():
        if zeile.lstrip().startswith("```"):
            block = not block
            continue
        if block:
            teile.append(zeile)
        else:
            rest.append(zeile)
    teile += re.findall(r"`([^`\n]+)`", "\n".join(rest))
    return teile


BEFEHL = re.compile(r"(?<![\w/.~-])alpe[ \t]+([a-z][\w-]*)((?:[ \t]+[^\s`|;]+)*)")
PFAD = re.compile(r"(?<![\w/.~-])((?:tools|docs|packaging|shell|plugins|tests|design)/[\w./-]+)")

UNTER = unterbefehle()
OPTIONEN = umzug_optionen()
check(len(UNTER) >= 15 and {"umzug", "doctor", "restart", "log", "version"} <= UNTER and len(OPTIONEN) >= 8,
      "tools/alpe: %d Unterbefehle gelesen, tools/umzug.py: %d Optionen" % (len(UNTER), len(OPTIONEN)),
      (sorted(UNTER), sorted(OPTIONEN)))

for rel in DATEIEN:
    text = lies(rel)
    if text is None:
        check(False, "%s: Datei fehlt" % rel)
        continue
    ordner = os.path.dirname(os.path.join(REPO, rel))
    # 1. Verweise
    falsch = []
    for ziel in re.findall(r"\]\(([^)\s]+)\)", text):
        if re.match(r"^(https?:|mailto:|#)", ziel):
            continue
        pfad = os.path.normpath(os.path.join(ordner, ziel.split("#", 1)[0]))
        if not (pfad + os.sep).startswith(REPO + os.sep) or not os.path.exists(pfad):
            falsch.append(ziel)
    check(not falsch, "%s: alle Verweise auf Dateien im Repository gibt es" % rel, falsch)
    # 2./3. Befehle
    unbekannt, optionen = [], []
    for teil in code_teile(text):
        for m in BEFEHL.finditer(teil):
            wort, rest = m.group(1), m.group(2)
            if wort not in UNTER:
                unbekannt.append(m.group(0).strip())
            if wort == "umzug":
                for w in rest.split():
                    if w.startswith("--"):
                        if w.split("=", 1)[0] not in OPTIONEN:
                            optionen.append(m.group(0).strip())
                    elif w != "aufraeumen" and not w.startswith(("<", "~", "/")):
                        optionen.append(m.group(0).strip())
    check(not unbekannt, "%s: jedes «alpe WORT» in Code nennt einen Unterbefehl von tools/alpe" % rel, unbekannt)
    check(not optionen, "%s: jedes «alpe umzug …» in Code nennt nur Optionen aus tools/umzug.py" % rel, optionen)
    # 4. Pfade
    fehlende = sorted({p.rstrip(".") for teil in code_teile(text) for p in PFAD.findall(teil)
                       if "*" not in p and "<" not in p and not os.path.exists(os.path.join(REPO, p.rstrip(".")))})
    check(not fehlende, "%s: jeder in Code genannte Pfad im Repository besteht" % rel, fehlende)

# 5. Nachtlauf vom 13.12.2026, Teil 5.3 (Plan 0.8 Nr. 161 (7)): docs/technik.md beschreibt 1.1; was nur Geschichte ist,
# steht im Abschnitt «## Bis 1.0». Vor ihm nennt der Text keine Teile von 1.0 mehr – den Quellbaum des Ursprungs im
# Home, die Schichten, BASE, den eigenen Bau des Dienstes (backend.sh build/use), die alte KWin-Brücke, Pfade unter
# quickshell/ oder den Einstellungsordner des Ursprungs als Ort von Alpe (rot vor Teil 5.3: der Hinweis «beschreiben
# noch den Weg von 1.0» und diese Stellen). tools/backend.sh selbst darf vorn stehen: bootstrap.sh --undo ruft es in
# einer Einrichtung von 1.0 noch auf. Die alten Namen sind zusammengesetzt, damit diese Datei selbst keine Fundstelle der
# Namensprüfung wird.
technik = lies(os.path.join("docs", "technik.md")) or ""
vorn, trenner, hinten = technik.partition("\n## Bis 1.0\n")
_u, _m = "d" + "ux", "d" + "ms"
alt_1_0 = ["~/%s-shell" % _u, "schichten/", "`BASE`", "backend.sh build", "backend.sh use", "%s-bridge.js" % _m,
           "`quickshell/", "~/.config/%s/settings" % _m, "~/.config/%s/plugins" % _m, "beschreiben noch den Weg von 1.0"]
reste = [(w, vorn[:vorn.find(w)].count("\n") + 1) for w in alt_1_0 if w in vorn]
check(trenner != "" and "backend.sh" in hinten and "`BASE`" in hinten and not reste,
      "docs/technik.md: Teile von 1.0 nur unter «## Bis 1.0» (Teil 5.3)", [bool(trenner), reste])

print()
print("%d FEHLER" % failures if failures else "alle Prüfungen bestanden")
sys.exit(1 if failures else 0)
