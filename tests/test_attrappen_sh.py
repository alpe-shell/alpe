#!/usr/bin/env python3
"""Alpe: keine Testattrappe unter /bin/sh, die ihre Argumente mit echo ausgibt (Nachtlauf vom 09.12.2026, Teil 1.3).

    python3 tests/test_attrappen_sh.py

Anlass (Teil 5 vom 08.12.2026, U1 und U4): Auf Ubuntu ist /bin/sh dash, und dessen echo wandelt «\\n» und «\\\\» in den
Argumenten um. Eine Attrappe «#!/bin/sh» mit «echo "… $*"» protokolliert dort etwas anderes als am PC (bash als sh) – der
Test wird nur auf GitHub rot. Gemeldet wird hier statisch, in jeder Datei tests/*.py:
- eine Zeichenkette, die ein Skript mit «#!/bin/sh» (auch /bin/dash, «env sh») enthält, in dem echo ein Argument mit «$»
  bekommt (Parameter, «$*», «$@», «$1» …);
- ein Helfer, der «#!/bin/sh» mit einem Rumpf aus einer Variablen verbindet («"#!/bin/sh\\n" + rumpf»): der Rumpf ist
  statisch nicht bekannt, also muss der Helfer bash nehmen.
Ein Skript ohne echo mit «$» (etwa «echo neu», «printf "%s\\n" "$*"») bleibt erlaubt. Die Erkennung prüft sich zuerst an
Mustern selbst, damit sie nicht still blind wird. Unlesbare Dateien sind ein FEHLER, kein Abbruch.
"""
import ast
import glob
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
failures = 0


def check(cond, msg, extra=None):
    global failures
    print(("ok    " if cond else "FEHLER ") + msg)
    if not cond and extra is not None:
        print("       " + str(extra))   # ganz: jede Fundstelle soll in der Ausgabe stehen
    failures += 0 if cond else 1


SHEBANG = re.compile(r"#!\s*(?:/bin/sh|/bin/dash|/usr/bin/env\s+(?:sh|dash))(?![\w-])")
# echo als Befehl, danach bis zum Ende seiner Argumente (; & | > oder Zeilenende) ein «$»; ein «$» erst im Ziel einer
# Umleitung («echo Alpe > "$b/…"») ist kein Argument
ECHO_MIT_ARG = re.compile(r"(?<![\w-])echo(?![\w-])[^;&|>\n]*\$")


def zeilen(skript):
    """Zeilen eines Skripts; «\\n» als zwei Zeichen (Skript in printf) trennt ebenfalls."""
    return [z for teil in skript.split("\n") for z in teil.split("\\n")]


def echo_mit_argument(skript):
    return [z.strip() for z in zeilen(skript) if ECHO_MIT_ARG.search(z)]


def funde(quelltext, name="<test>"):
    """[(Zeile, Art, Auszug)] für einen Python-Quelltext."""
    baum = ast.parse(quelltext, name)
    eltern = {}
    for knoten in ast.walk(baum):
        for kind in ast.iter_child_nodes(knoten):
            eltern[kind] = knoten
    aus = []
    for knoten in ast.walk(baum):
        if not (isinstance(knoten, ast.Constant) and isinstance(knoten.value, str)):
            continue
        m = SHEBANG.search(knoten.value)
        if not m:
            continue
        skript = knoten.value[m.start():]
        echos = echo_mit_argument(skript)
        if echos:
            aus.append((knoten.lineno, "echo mit Argument unter /bin/sh", echos[0]))
            continue
        # Helfer: nur die Shebang-Zeile als Text, der Rumpf kommt aus einer Variablen oder einem Aufruf
        rest = zeilen(skript)[1:]
        vater = eltern.get(knoten)
        if (not any(z.strip() for z in rest) and isinstance(vater, ast.BinOp) and isinstance(vater.op, ast.Add)
                and vater.left is knoten and not isinstance(vater.right, ast.Constant)):
            aus.append((knoten.lineno, "Rumpf aus einer Variablen unter /bin/sh (statisch unbekannt)", knoten.value.strip()))
    return aus


# --- Selbstprüfung der Erkennung --------------------------------------------------------------------------------------
MUSTER = [
    ('x = \'#!/bin/sh\\necho "dnf $*" >>"%s"\\n\' % p', True),
    ('x = "#!/bin/sh\\n" + rumpf', True),
    ('h.write("#!/bin/sh\\n" + body + "\\n")', True),
    ('x = \'#!/usr/bin/env sh\\nset -e\\necho "$1"\\n\'', True),
    ('x = \'#!/bin/sh\\ncase "$*" in *a*) echo "FALLE $*" ;; esac\\n\'', True),
    ('x = \'#!/bin/bash\\necho "dnf $*" >>"%s"\\n\' % p', False),
    ('x = "#!/bin/bash\\n" + rumpf', False),
    ('x = \'#!/bin/sh\\nprintf "%%s\\\\n" "dnf $*" >>"%s"\\n\' % p', False),
    ('x = "#!/bin/sh\\necho neu\\n"', False),
    ('x = \'printf "#!/bin/sh\\\\necho %%s\\\\n" "${A:-neu}" > "$b"\'', False),
    ('x = "#!/bin/sh\\nexit 0\\n"', False),
    ('x = \'#!/bin/sh\\necho Alpe > "$b/datei" && echo "{}" > "$b/m.json"\\n\'', False),
    ('x = \'#!/bin/sh\\necho "$q" >> "%s"\\n\' % p', True),
    ('x = "#!/bin/shell-artig\\necho $*\\n"', False),
]
for quelle, erwartet in MUSTER:
    try:
        gefunden = bool(funde(quelle))
    except SyntaxError as fehler:
        gefunden = "SyntaxError: %s" % fehler
    check(gefunden is erwartet, "Selbstprüfung: %s %s" % ("gemeldet" if erwartet else "nicht gemeldet", quelle), gefunden)

# --- alle Tests ------------------------------------------------------------------------------------------------------
# ohne diese Datei selbst: ihre Muster und ihr Docstring enthalten die gesuchten Fälle
dateien = sorted(p for p in glob.glob(os.path.join(HIER, "*.py")) if os.path.abspath(p) != os.path.abspath(__file__))
check(len(dateien) >= 40, "tests/*.py gefunden (%d Dateien, ohne diese)" % len(dateien))
alle = []
for pfad in dateien:
    try:
        with open(pfad, encoding="utf-8") as handle:
            text = handle.read()
        for zeile, art, auszug in funde(text, pfad):
            alle.append("%s:%d: %s – %s" % (os.path.relpath(pfad, os.path.dirname(HIER)), zeile, art, auszug))
    except (OSError, UnicodeDecodeError, SyntaxError) as fehler:
        check(False, "lesbar und gültiges Python: %s" % os.path.relpath(pfad, os.path.dirname(HIER)), fehler)
check(alle == [], "keine Testattrappe unter /bin/sh gibt ihre Argumente mit echo aus (dash wandelt «\\n», «\\\\»); "
                  "%d Fundstelle(n)" % len(alle), "\n       ".join(alle))

print()
if failures:
    print("%d Prüfung(en) fehlgeschlagen" % failures)
    sys.exit(1)
print("alle Prüfungen bestanden")
