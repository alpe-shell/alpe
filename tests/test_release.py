"""Prüft tools/release-pruefen.sh: Tag gegen Brand.qml und CHANGELOG.md, Inhalt unter dem obersten Eintrag (Plan G1,
0.8 Nr. 156 (10)), und dass das Skript nur prüft – nichts schreibt, keinen Tag setzt, nichts hochlädt (Fallen für git,
gh, curl und wget vorne im PATH, Stand jedes Testbaums sowie eines beobachteten Ordners mit HOME, TMPDIR und XDG_* des
Skripts vorher/nachher, auch beim Lauf auf das Repository).

    python3 tests/test_release.py

Jede Prüfung zählt ihren Fehler und läuft weiter (kein Abbruch mit Traceback auf einem älteren Stand des Skripts).
"""
import os, re, shutil, subprocess, sys, tempfile

# Nachtlauf vom 09.12.2026, Teil 2: alle Temp-Ordner dieses Tests liegen unter einem eigenen Ordner, der am Ende weggeht
# (vorher blieben sie je Lauf unter TMPDIR liegen; tests/test_temp_ordner.py prüft das)
import atexit  # noqa: E402
tempfile.tempdir = tempfile.mkdtemp(prefix="alpe-test-release-")
atexit.register(shutil.rmtree, tempfile.tempdir, True)

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(HERE, "tools", "release-pruefen.sh")
checks = 0
failures = 0


def expect(got, want, what):
    global checks, failures
    checks += 1
    if got == want:
        print("ok    " + what.splitlines()[0])
    else:
        failures += 1
        print("FEHLER %s: %r statt %r" % (what, got, want))


# Fallen: ein Aufruf von git, gh, curl oder wget aus dem Skript wird festgehalten und endet mit 97
FALLEN = os.path.join(tempfile.tempdir, "fallen")
FALLEN_PROTOKOLL = os.path.join(tempfile.tempdir, "fallen.txt")
os.makedirs(FALLEN)
for _name in ("git", "gh", "curl", "wget"):
    with open(os.path.join(FALLEN, _name), "w") as handle:
        handle.write('#!/bin/bash\nprintf "FALLE %s %%s\\n" "$*" >> "%s"\nexit 97\n' % (_name, FALLEN_PROTOKOLL))
    os.chmod(os.path.join(FALLEN, _name), 0o755)
veraendert = []
laeufe = []
# Beobachteter Ordner: HOME, TMPDIR und XDG_* des Skripts liegen darin (Befund 3 der Prüfung zu Teil 2 vom 11.12.2026 –
# eine Umleitung nach «$HOME/…» oder «$TMPDIR/…» ginge an den Fallen vorbei)
BEOBACHTET = os.path.join(tempfile.tempdir, "beobachtet")
UMGEBUNG = {"HOME": os.path.join(BEOBACHTET, "heim"), "TMPDIR": os.path.join(BEOBACHTET, "tmp"),
            "XDG_CONFIG_HOME": os.path.join(BEOBACHTET, "heim", ".config"),
            "XDG_DATA_HOME": os.path.join(BEOBACHTET, "heim", ".local", "share"),
            "XDG_STATE_HOME": os.path.join(BEOBACHTET, "heim", ".local", "state"),
            "XDG_CACHE_HOME": os.path.join(BEOBACHTET, "heim", ".cache"),
            "XDG_RUNTIME_DIR": os.path.join(BEOBACHTET, "laufzeit")}
for _ordner in UMGEBUNG.values():
    os.makedirs(_ordner, exist_ok=True)
os.chmod(UMGEBUNG["XDG_RUNTIME_DIR"], 0o700)


def stand(root):
    """Stand eines Testbaums: je Eintrag Art, Inhalt (Datei) bzw. Ziel (Verweis), Inode, Änderungszeit, Rechte."""
    aus = {}
    for ort, ordner, dateien in os.walk(root):
        for name in ordner + dateien + ([""] if ort == root else []):
            p = os.path.join(ort, name) if name else ort
            st = os.lstat(p)
            inhalt = os.readlink(p) if os.path.islink(p) else (open(p, "rb").read() if os.path.isfile(p) else b"")
            aus[os.path.relpath(p, root)] = (inhalt, st.st_ino, st.st_mtime_ns, st.st_mode)
    return aus


def repo(brand=None, changelog="# Änderungen\n\n## 1.1 (Dezember 2026)\n\n- neu\n\n## 1.0 (November 2026)\n"):
    root = tempfile.mkdtemp()
    os.makedirs(os.path.join(root, "tools"))
    shutil.copy(SCRIPT, os.path.join(root, "tools", "release-pruefen.sh"))
    os.makedirs(os.path.join(root, "shell", "Common"))
    if brand:
        with open(os.path.join(root, "shell", "Common", "Brand.qml"), "w") as handle:
            handle.write('Singleton {\n    readonly property string version: "%s"\n}\n' % brand)
    if changelog is not None:
        with open(os.path.join(root, "CHANGELOG.md"), "w") as handle:
            handle.write(changelog)
    return root


def run(root, *args, baum=True):
    """Das Skript in ROOT mit den Fallen vorne im PATH und HOME/TMPDIR/XDG_* im beobachteten Ordner; jede Änderung im
    beobachteten Ordner und (mit BAUM) am Testbaum wird festgehalten."""
    vorher = stand(root) if baum else {}
    vorher_b = stand(BEOBACHTET)
    env = dict(os.environ, PATH=FALLEN + os.pathsep + os.environ.get("PATH", "/usr/bin:/bin"), **UMGEBUNG)
    out = subprocess.run(["bash", os.path.join(root, "tools", "release-pruefen.sh"), *args], capture_output=True,
                         text=True, env=env, stdin=subprocess.DEVNULL, cwd=UMGEBUNG["HOME"])
    laeufe.append(args)
    nachher = stand(root) if baum else {}
    nachher_b = stand(BEOBACHTET)
    veraendert.extend("%s: %s" % (args, rel) for rel in sorted(set(vorher) | set(nachher))
                      if vorher.get(rel) != nachher.get(rel))
    veraendert.extend("%s: beobachtet/%s" % (args, rel) for rel in sorted(set(vorher_b) | set(nachher_b))
                      if vorher_b.get(rel) != nachher_b.get(rel))
    return out.returncode, out.stdout, out.stderr


def fehler_zeilen(out):
    return [z for z in out.splitlines() if z.startswith("FEHLER")]


# --- Tag gegen Brand.qml und den obersten Eintrag ----------------------------------------------------------------------
code, out, _err = run(repo(brand="1.1"), "v1.1")
expect((code, [z.split(":")[0] for z in out.splitlines()]), (0, ["ok    Brand.qml", "ok    CHANGELOG.md", "ok    CHANGELOG.md"]),
       "Quellbaum: alles passt – drei Zeilen «ok» (Brand.qml, oberster Eintrag, Inhalt), Rückgabewert 0")
code, out, _err = run(repo(brand="1.0"), "v1.1")
expect((code, "Brand.qml hat Version «1.0»" in out), (1, True), "Brand.qml veraltet")
code, out, _err = run(repo(brand="1.1", changelog="## 1.0 (November 2026)\n\n- alt\n"), "v1.1")
expect((code, "CHANGELOG.md ist «1.0»" in out), (1, True), "CHANGELOG ohne neuen Eintrag")
code, out, _err = run(repo(), "v1.1")
expect((code, "Brand.qml hat Version «?»" in out), (1, True), "Brand.qml fehlt")
code, out, _err = run(repo(brand="1.1"), "neu")
expect((code, "«neu» ist kein Versions-Tag" in out, "ok" in out), (1, True, False),
       "kein Versions-Tag: Rückgabewert 1 mit eigener Meldung, vor jeder anderen Prüfung")
code, out, _err = run(repo(brand="1.1"), "vx.y")
expect((code, "«vx.y» ist kein Versions-Tag" in out, "ok" in out), (1, True, False),
       "kein Versions-Tag «vx.y» (Punkt, aber keine Ziffern): Rückgabewert 1 mit eigener Meldung")
code, out, err = run(repo(brand="1.1"))
expect((code, out, "Aufruf:" in err), (2, "", True), "ohne Tag: Rückgabewert 2, Aufruf auf stderr erklärt")

# --- Plan G1 (0.8 Nr. 156 (10)): Inhalt unter dem obersten Eintrag ------------------------------------------------------
LEER = "FEHLER: unter dem obersten Eintrag in CHANGELOG.md («## 1.1») steht nichts"
for name, text in (("nur die Überschrift, darunter gleich der nächste Eintrag", "# Ä\n\n## 1.1\n\n## 1.0 (November 2026)\n\n- alt\n"),
                   ("nur Leerzeichen und Tabulatoren", "## 1.1\n   \n\t\n## 1.0\n- alt\n"),
                   ("nur ein HTML-Kommentar", "## 1.1\n<!-- kommt in G1 -->\n\n## 1.0\n- alt\n"),
                   ("nur ein HTML-Kommentar über drei Zeilen", "## 1.1\n<!--\n- Platzhalter\n-->\n\n## 1.0\n- alt\n"),
                   ("Überschrift am Ende der Datei", "# Ä\n\n## 1.1\n")):
    code, out, _err = run(repo(brand="1.1", changelog=text), "v1.1")
    expect((code, fehler_zeilen(out) and fehler_zeilen(out)[0].startswith(LEER), len(fehler_zeilen(out))), (1, True, 1),
           "G1: leerer oberster Abschnitt (%s) – Rückgabewert 1, genau diese Meldung" % name)
for name, text, zeilen in (("eine Zeile direkt unter der Überschrift, am Ende der Datei", "## 1.1 (Dezember 2026)\n- neu\n", 1),
                           ("Text mit einem Kommentar dahinter zählt", "## 1.1\nText <!-- Notiz -->\n\n## 1.0\n", 1),
                           ("zwei Zeilen, der Abschnitt darunter zählt nicht mit", "## 1.1\n\n- a\n- b\n\n## 1.0\n- c\n- d\n- e\n", 2),
                           ("eine Zeile nach einem Kommentar über mehrere Zeilen", "## 1.1\n<!--\nNotiz\n-->\n- neu\n", 1)):
    code, out, _err = run(repo(brand="1.1", changelog=text), "v1.1")
    expect((code, "ok    CHANGELOG.md: unter dem obersten Eintrag stehen %d Zeilen" % zeilen in out), (0, True),
           "G1: Abschnitt mit Inhalt (%s) – Rückgabewert 0, %d Zeilen gezählt" % (name, zeilen))
# Plan 0.8 Nr. 160 (3) (P3 (c)): die erste Überschrift «## » muss eine Nummer tragen – sonst bestünde «## Unveröffentlicht»
# mit Text über einer leeren «## 1.1» (rot vor Nr. 160 (3): Rückgabewert 0)
OHNE_NUMMER = "FEHLER: die erste Überschrift in CHANGELOG.md («## Unveröffentlicht») trägt keine Nummer"
for name, text in (("Text darüber, «## 1.1» darunter leer", "# Ä\n\n## Unveröffentlicht\n\n- neu\n\n## 1.1\n\n## 1.0\n- alt\n"),
                   ("«## 1.1» darunter mit Inhalt", "## Unveröffentlicht\n- a\n\n## 1.1\n- b\n")):
    code, out, _err = run(repo(brand="1.1", changelog=text), "v1.1")
    expect((code, any(z.startswith(OHNE_NUMMER) for z in fehler_zeilen(out))), (1, True),
           "Nr. 160 (3): erste Überschrift ohne Nummer (%s) – Rückgabewert 1 mit eigener Meldung" % name)
code, out, _err = run(repo(brand="1.1", changelog="# Änderungen\n\n## 1.1 (Dezember 2026)\n\n- neu\n"), "v1.1")
expect((code, "keine Nummer" in out), (0, False), "Nr. 160 (3): erste Überschrift mit Nummer – keine Meldung dazu")
# K3-1 der Prüfung zu 380503c: eine leere erste Überschrift «## » (mit Text darunter) über «## 1.1» umging die Prüfung
code, out, _err = run(repo(brand="1.1", changelog="## \n- neu\n\n## 1.1\n- b\n"), "v1.1")
expect((code, any("trägt keine Nummer" in z for z in fehler_zeilen(out))), (1, True),
       "K3-1: leere erste Überschrift «## » – Rückgabewert 1 mit der Meldung «trägt keine Nummer»")
code, out, err = run(repo(brand="1.1", changelog=None), "v1.1")
expect((code, len(fehler_zeilen(out)), "Traceback" in err), (1, 2, False),
       "ohne CHANGELOG.md: Rückgabewert 1, zwei Meldungen (Eintrag und Inhalt), kein Absturz")

# --- Das Repository selbst ------------------------------------------------------------------------------------------------
# Brand.qml und der oberste Eintrag stimmen überein. Nach jedem Versionssprung legt der Sprung-Commit nur die Überschrift der
# neuen Fassung an, der Inhalt folgt vor dem Tag (0.8 Nr. 141 (4)) – solange meldet das Skript genau das und endet mit 1
# (ein Tag schlüge dann fehl). Diese Ausnahme gilt dauerhaft und nur für diese eine Meldung.
oben = re.findall(r"(?m)^## ([0-9][0-9.]*)", open(os.path.join(HERE, "CHANGELOG.md"), encoding="utf-8").read())
fassung = oben[0] if oben else "?"
code, out, _err = run(HERE, "v" + fassung, baum=False)
ok_versionen = ("ok    Brand.qml: %s" % fassung in out and "ok    CHANGELOG.md: oberster Eintrag %s" % fassung in out)
leer_gemeldet = fehler_zeilen(out) == [z for z in fehler_zeilen(out) if z.startswith("FEHLER: unter dem obersten Eintrag")]
expect((ok_versionen, (code == 0 and not fehler_zeilen(out)) or (code == 1 and len(fehler_zeilen(out)) == 1 and leer_gemeldet)),
       (True, True), "dieses Repository: Brand.qml und CHANGELOG.md gleich (%s); Rückgabewert 0, oder 1 nur wegen des "
       "leeren Abschnitts\n%s" % (fassung, out))
if code == 1 and leer_gemeldet and fehler_zeilen(out):
    print("       Hinweis: «bash tools/release-pruefen.sh v%s» endet heute mit 1 – ein Tag v%s schlüge fehl, bis unter "
          "«## %s» im CHANGELOG etwas steht." % (fassung, fassung, fassung))

# --- prüft nur: nichts geschrieben, kein Tag, nichts hochgeladen (alle Läufe, auch der auf das Repository) -----------------
expect((veraendert, len(laeufe)), ([], 22),
       "prüft nur: weder ein Testbaum noch HOME, TMPDIR oder XDG_* des Skripts haben sich in einem der %d Läufe verändert "
       "(Inhalt, Inode, Zeit, Rechte)" % len(laeufe))
expect(open(FALLEN_PROTOKOLL).read() if os.path.exists(FALLEN_PROTOKOLL) else "", "",
       "prüft nur: kein Aufruf von git, gh, curl oder wget in einem der %d Läufe (Fallen vorne im PATH)" % len(laeufe))
print("%d von %d Prüfungen bestanden" % (checks - failures, checks) if failures else "alle %d Prüfungen bestanden" % checks)
sys.exit(1 if failures else 0)
