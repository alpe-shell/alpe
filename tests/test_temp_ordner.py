#!/usr/bin/env python3
"""Alpe: kein Test lässt Temp-Ordner liegen (Nachtlauf vom 09.12.2026, Teil 2; «Offen notiert» vom 08.12.: tools/test.sh
liess je Lauf rund 70 Ordner tmp* unter TMPDIR liegen).

    python3 tests/test_temp_ordner.py

Ursache waren elf Tests, die Ordner mit tempfile.mkdtemp() anlegten und nie entfernten (test_brightness, test_design,
test_device, test_fetch, test_hyprlock, test_hyprpick, test_kwin, test_radar, test_release, test_sport, test_tools; gemessen
mit eigenem TMPDIR je Test). Statisch geprüft wird jede Datei tests/test_*.py, die tempfile.mkdtemp() aufruft: Sie legt
entweder ihren eigenen Ordner als tempfile.tempdir an und entfernt ihn am Ende («tempfile.tempdir = tempfile.mkdtemp(…)»
und «atexit.register(shutil.rmtree, tempfile.tempdir, …)»), oder jedes Ergebnis von mkdtemp() steht in einer Variablen,
die an shutil.rmtree() geht. Die Erkennung prüft sich zuerst an Mustern. Unlesbare Dateien sind ein FEHLER, kein Abbruch.
"""
import ast
import glob
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
failures = 0


def check(cond, msg, extra=None):
    global failures
    print(("ok    " if cond else "FEHLER ") + msg)
    if not cond and extra is not None:
        print("       " + str(extra))
    failures += 0 if cond else 1


def ist_aufruf(knoten, modul, name):
    f = knoten.func if isinstance(knoten, ast.Call) else None
    return (isinstance(f, ast.Attribute) and f.attr == name and isinstance(f.value, ast.Name) and f.value.id == modul)


def ist_tempdir(knoten):
    return (isinstance(knoten, ast.Attribute) and knoten.attr == "tempdir" and isinstance(knoten.value, ast.Name)
            and knoten.value.id == "tempfile")


def offene_ordner(quelltext, name="<test>"):
    """[(Zeile, Auszug)] der mkdtemp()-Aufrufe, deren Ordner nicht sicher weggeht; [] wenn die Datei ihren eigenen Ordner
    als tempfile.tempdir anlegt und per atexit entfernt."""
    baum = ast.parse(quelltext, name)
    eigener = any(isinstance(k, ast.Assign) and any(ist_tempdir(t) for t in k.targets) and ist_aufruf(k.value, "tempfile",
                                                                                                    "mkdtemp")
                  for k in ast.walk(baum))
    atexit_weg = any(ist_aufruf(k, "atexit", "register") and k.args and isinstance(k.args[0], ast.Attribute)
                     and k.args[0].attr == "rmtree" and len(k.args) > 1 and ist_tempdir(k.args[1]) for k in ast.walk(baum))
    if eigener and atexit_weg:
        return []
    # entfernt: Namen, die an shutil.rmtree() gehen – direkt, als Laufvariable einer Schleife «for p in …: shutil.rmtree(p)»
    # (dann jeder Name in «…», etwa «[tmp] + heime»), oder per «liste.append(name)» in eine solche Liste
    entfernt = {k.args[0].id for k in ast.walk(baum)
                if ist_aufruf(k, "shutil", "rmtree") and k.args and isinstance(k.args[0], ast.Name)}
    for k in ast.walk(baum):
        if isinstance(k, ast.For) and isinstance(k.target, ast.Name) and k.target.id in entfernt:
            entfernt |= {n.id for n in ast.walk(k.iter) if isinstance(n, ast.Name)}
    for k in ast.walk(baum):
        f = k.func if isinstance(k, ast.Call) else None
        if (isinstance(f, ast.Attribute) and f.attr == "append" and isinstance(f.value, ast.Name) and f.value.id in entfernt
                and k.args and isinstance(k.args[0], ast.Name)):
            entfernt.add(k.args[0].id)
    eltern = {}
    for k in ast.walk(baum):
        for kind in ast.iter_child_nodes(k):
            eltern[kind] = k
    aus = []
    for k in ast.walk(baum):
        if not ist_aufruf(k, "tempfile", "mkdtemp"):
            continue
        # unter einem Ordner, der selbst weggeht (dir=tmp)
        if any(w.arg == "dir" and isinstance(w.value, ast.Name) and w.value.id in entfernt for w in k.keywords):
            continue
        vater = eltern.get(k)
        namen = [t.id for t in vater.targets if isinstance(t, ast.Name)] if isinstance(vater, ast.Assign) else []
        if not namen or not any(n in entfernt for n in namen):
            aus.append((k.lineno, ast.get_source_segment(quelltext, vater) or "mkdtemp()"))
    return aus


MUSTER = [
    ("import tempfile\nt = tempfile.mkdtemp()\n", True),
    ("import os, tempfile\nos.environ['X'] = tempfile.mkdtemp()\n", True),
    ("import shutil, tempfile\nt = tempfile.mkdtemp()\ntry:\n    pass\nfinally:\n    shutil.rmtree(t)\n", False),
    ("import shutil, tempfile\nt = tempfile.mkdtemp()\nu = tempfile.mkdtemp()\nshutil.rmtree(t)\n", True),
    ("import atexit, shutil, tempfile\ntempfile.tempdir = tempfile.mkdtemp(prefix='a-')\n"
     "atexit.register(shutil.rmtree, tempfile.tempdir, True)\nos.environ['X'] = tempfile.mkdtemp()\n", False),
    ("import atexit, shutil, tempfile\ntempfile.tempdir = tempfile.mkdtemp(prefix='a-')\nx = tempfile.mkdtemp()\n", True),
    ("import tempfile\nwith tempfile.TemporaryDirectory() as t:\n    pass\n", False),
    ("import shutil, tempfile\nheime = []\nt = tempfile.mkdtemp()\nh = tempfile.mkdtemp()\nheime.append(h)\n"
     "for p in [t] + heime:\n    shutil.rmtree(p)\n", False),
    ("import shutil, tempfile\nt = tempfile.mkdtemp()\nh = tempfile.mkdtemp(dir=t)\nshutil.rmtree(t)\n", False),
    ("import shutil, tempfile\nt = tempfile.mkdtemp()\nh = tempfile.mkdtemp(dir=x)\nshutil.rmtree(t)\n", True),
    ("import shutil, tempfile\nheime = []\nh = tempfile.mkdtemp()\nandere = []\nandere.append(h)\n"
     "for p in heime:\n    shutil.rmtree(p)\n", True),
]
for quelle, erwartet in MUSTER:
    try:
        gefunden = bool(offene_ordner(quelle))
    except SyntaxError as fehler:
        gefunden = "SyntaxError: %s" % fehler
    check(gefunden is erwartet, "Selbstprüfung: %s – %r" % ("gemeldet" if erwartet else "nicht gemeldet", quelle), gefunden)

dateien = sorted(p for p in glob.glob(os.path.join(HIER, "test_*.py")) if os.path.abspath(p) != os.path.abspath(__file__))
check(len(dateien) >= 40, "tests/test_*.py gefunden (%d Dateien, ohne diese)" % len(dateien))
alle = []
for pfad in dateien:
    rel = os.path.relpath(pfad, os.path.dirname(HIER))
    try:
        with open(pfad, encoding="utf-8") as handle:
            quelltext = handle.read()
        alle += ["%s:%d: %s" % (rel, z, a.splitlines()[0][:100]) for z, a in offene_ordner(quelltext, pfad)]
    except (OSError, UnicodeDecodeError, SyntaxError) as fehler:
        check(False, "lesbar und gültiges Python: %s" % rel, fehler)
check(alle == [], "jeder Temp-Ordner aus tempfile.mkdtemp() geht am Ende weg (%d offen)" % len(alle), "\n       ".join(alle))

print()
if failures:
    print("%d Prüfung(en) fehlgeschlagen" % failures)
    sys.exit(1)
print("alle Prüfungen bestanden")
