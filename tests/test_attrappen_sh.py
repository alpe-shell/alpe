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
Grenzen (Befund 10 der Prüfung zu Teil 2): nicht erkannt wird ein Kopf in einer benannten Konstanten (KOPF = "#!/bin/sh\\n"
und später KOPF + rumpf), ein Skript aus "\\n".join([…]) und eines, das über getrennte write()-Aufrufe entsteht.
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


# Platzhalter für einen statisch unbekannten Teil (Variable, Aufruf, Feld eines f-Strings, %s, {}); er enthält kein «$»
UNBEKANNT = "\x01"
PROZENT = re.compile(r"%(%|(?:\([^)]*\))?[-#0 +]*\d*(?:\.\d+)?[sdirfxXeEgGc])")
FORMAT_FELD = re.compile(r"\{\{|\}\}|\{[^{}]*\}")


def ist_format_aufruf(knoten):
    return (isinstance(knoten, ast.Call) and isinstance(knoten.func, ast.Attribute) and knoten.func.attr == "format")


def text(knoten):
    """Der Text, den KNOTEN ergibt, mit UNBEKANNT für jeden Teil, der nicht feststeht – für Zeichenketten, f-Strings,
    Verkettungen mit «+», «%»-Formatierung und «.format()»; None, wenn KNOTEN keine Zeichenkette baut (K1 der Prüfung
    zu Teil 1 vom 09.12.2026)."""
    if isinstance(knoten, ast.Constant):
        return knoten.value if isinstance(knoten.value, str) else None
    if isinstance(knoten, ast.JoinedStr):
        return "".join(t.value if isinstance(t, ast.Constant) else UNBEKANNT for t in knoten.values)
    if isinstance(knoten, ast.BinOp) and isinstance(knoten.op, ast.Add):
        links, rechts = text(knoten.left), text(knoten.right)
        if links is None and rechts is None:
            return None
        return (UNBEKANNT if links is None else links) + (UNBEKANNT if rechts is None else rechts)
    if isinstance(knoten, ast.BinOp) and isinstance(knoten.op, ast.Mod):
        vorlage = text(knoten.left)
        if vorlage is None:
            return None
        return PROZENT.sub(lambda m: "%" if m.group(1) == "%" else UNBEKANNT, vorlage)
    if ist_format_aufruf(knoten):
        vorlage = text(knoten.func.value)
        if vorlage is None:
            return None
        return FORMAT_FELD.sub(lambda m: {"{{": "{", "}}": "}"}.get(m.group(0), UNBEKANNT), vorlage)
    return None


def baut_text(knoten):
    return (isinstance(knoten, (ast.Constant, ast.JoinedStr)) or ist_format_aufruf(knoten)
            or (isinstance(knoten, ast.BinOp) and isinstance(knoten.op, (ast.Add, ast.Mod))))


def funde(quelltext, name="<test>"):
    """[(Zeile, Art, Auszug)] für einen Python-Quelltext. Geprüft wird je Ausdruck, der eine Zeichenkette baut, der ganze
    Text (nicht die Teile darin): ein Skript unter /bin/sh mit echo und «$»-Argument, oder eines, in dem eine Zeile mit
    einem unbekannten Teil beginnt (Rumpf aus einer Variablen, «"#!/bin/sh\\n" + rumpf», «"…\\n%s" % rumpf»,
    f"…\\n{rumpf}") – ein unbekannter Teil mitten in einer Zeile (etwa ein Pfad hinter «>>») ist ein Argument."""
    baum = ast.parse(quelltext, name)
    eltern = {}
    for knoten in ast.walk(baum):
        for kind in ast.iter_child_nodes(knoten):
            eltern[kind] = knoten
    def ist_teil(knoten):
        """KNOTEN ist Teil eines grösseren Textes (zählt mit dem Ganzen): Teil eines f-Strings, Operand von «+», Vorlage
        von «%» oder von «.format()». Die Werte rechts von «%» und die Argumente von format() sind kein Teil."""
        vater = eltern.get(knoten)
        if isinstance(vater, ast.JoinedStr):
            return True
        if isinstance(vater, ast.BinOp) and isinstance(vater.op, ast.Add):
            return True
        if isinstance(vater, ast.BinOp) and isinstance(vater.op, ast.Mod):
            return vater.left is knoten
        if isinstance(vater, ast.Attribute) and vater.attr == "format" and vater.value is knoten:
            return ist_format_aufruf(eltern.get(vater))
        return False

    aus = []
    for knoten in ast.walk(baum):
        if not baut_text(knoten) or ist_teil(knoten):
            continue
        t = text(knoten)
        if t is None:
            continue
        m = SHEBANG.search(t)
        if not m:
            continue
        skript = t[m.start():]
        echos = echo_mit_argument(skript)
        if echos:
            aus.append((knoten.lineno, "echo mit Argument unter /bin/sh", echos[0].replace(UNBEKANNT, "…")))
            continue
        if any(z.lstrip().startswith(UNBEKANNT) for z in zeilen(skript)[1:]):
            aus.append((knoten.lineno, "Rumpf aus einer Variablen unter /bin/sh (statisch unbekannt)",
                        skript.replace(UNBEKANNT, "…").strip()[:80]))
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
    # K1 der Prüfung zu Teil 1 vom 09.12.2026: f-Strings, Verkettung von Konstanten, Rumpf über % und .format()
    ('x = f\'#!/bin/sh\\necho "{name} $*" >>"{log}"\\n\'', True),
    ('x = f"#!/bin/sh\\n{rumpf}"', True),
    ('x = f"#!/bin/sh\\necho \'{punkt}\'\\nexit {code}\\n"', False),
    ('x = "#!/bin/sh\\n" + \'echo "$*"\\n\'', True),
    ('x = "#!/bin/sh\\n" + "exit 0\\n"', False),
    ('x = "#!/bin/sh\\n%s" % rumpf', True),
    ('x = "#!/bin/sh\\n{}".format(rumpf)', True),
    ('x = \'#!/bin/sh\\necho "{} $*"\\n\'.format(name)', True),
    ('x = \'#!/bin/sh\\nexit 0 >>"{}"\\n\'.format(pfad)', False),
    ('x = \'#!/bin/sh\\nprintf "%%s\\\\n" "$*" >>"%s"\\n\' % (p,)', False),
    ('x = ("#!/bin/sh\\n" + kopf) + \'echo "$*"\\n\'', True),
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
            quelltext = handle.read()
        for zeile, art, auszug in funde(quelltext, pfad):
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
