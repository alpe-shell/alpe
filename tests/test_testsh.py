#!/usr/bin/env python3
"""Alpe: der Schritt «Dienst: PAM und Richtlinie» in tools/test.sh (Plan 0.8 Nr. 136; Nachtlauf vom 27.11.2026, 1.10).

    python3 tests/test_testsh.py

tools/test.sh führt «go test -count=1 ./internal/pam ./internal/clipolicy» als eigenen Schritt aus, abgeschottet:
eigenes HOME und alle XDG-Ordner in einem Temp-Ordner, ohne Session-Bus und Display, die Go-Caches vor dem Wechsel
von HOME festgehalten. Der Test schneidet den Schritt aus tools/test.sh heraus und führt ihn mit einer Attrappe für
go aus (kein echter Go-Lauf, nichts im echten HOME): Die Attrappe hält fest, mit welchen Argumenten, in welchem Ordner
und mit welcher Umgebung «go test» lief. Dazu: mit ALPE_SKIP_GO übersprungen, der Temp-Ordner wird aufgeräumt, ein
Fehlschlag von go test zählt als Fehlschlag des Laufs.

Dazu der Test des Umzugs in Teilen (Nachtlauf vom 07.12.2026, Teil 1): tools/test.sh startet tests/test_umzug_*.py im
Hintergrund nebeneinander, jeden mit eigenem TMPDIR, HOME darunter und den XDG-Ordnern ausserhalb dieses HOME (Nachtlauf
vom 08.12.2026, 1.3; nur XDG_RUNTIME_DIR im HOME), ohne Session-Bus und Display, und sammelt sie nach den übrigen Tests in fester Reihenfolge ein. Der Test schneidet die beiden Blöcke heraus
und führt sie mit zwei Attrappen-Teilen aus, die aufeinander warten (laufen sie nacheinander, bemerken sie es).

Dazu (Nachtlauf vom 10.12.2026, Teil 1): jeder Test unter tests/ mit einem Wächter auf das HOME des Prozesses (Wortlaut
«liegt nicht unter einem Temp-Ordner»; ausser den Teilen des Umzugs und diesem Test) steht in tools/test.sh im Zweig mit
eigenem Temp-HOME – sonst bricht er in der CI ab, wo HOME nicht im Temp-Ordner liegt. Seit Plan 0.8 Nr. 159 (3) zählt
dazu auch jeder Aufruf von heim_pruefen( mit dem HOME des Prozesses (direkt oder über einen so zugewiesenen Namen).
"""
import json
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


if not shutil.which("bash"):
    print("bash fehlt – übersprungen")
    sys.exit(0)

text = open(os.path.join(REPO, "tools", "test.sh"), encoding="utf-8").read()

# Nachtlauf vom 10.12.2026, Teil 1 (CI zu 59fe68a, Lauf 47996607573): tests/test_hypr_einrichten.py und
# tests/test_hypr_einrichten_anlegen.py brachen im Job «tests» und «fedora» mit «ABBRUCH» ab (das HOME des Runners liegt
# nicht im Temp-Ordner), weil tools/test.sh sie mit dem HOME des Aufrufers startete – am PC unsichtbar, weil test-commit.sh
# immer ein Temp-HOME setzt. Jeder Test mit diesem Wächter (ausser den Teilen tests/test_umzug_*.py, die tools/test.sh mit
# eigenem TMPDIR und HOME darunter startet, und diesem Test selbst) muss im Zweig mit eigenem Temp-HOME stehen.
import fnmatch  # noqa: E402
zweig = re.search(r"^[ \t]*(tests/test_get\.py[^)\n]*)\)", text, re.M)
muster = zweig.group(1).split("|") if zweig else []

# Plan 0.8 Nr. 159 (3): auch ein Aufruf von heim_pruefen( (tests/umzug_baeume.py) mit dem HOME des Prozesses ist ein
# solcher Wächter – direkt (heim_pruefen(os.environ["HOME"]), os.getenv, os.path.expanduser("~"), Path.home()) oder über
# einen Namen, dem die Datei so ein HOME zuweist (heim0 = os.path.realpath(os.environ.get("HOME", "")); heim_pruefen(heim0))
PROZESS_HOME = re.compile(r"""os\.environ\s*\[\s*["']HOME["']\s*\]|os\.environ\.get\(\s*["']HOME["']|os\.getenv\(\s*["']HOME["']"""
                          r"""|os\.path\.expanduser\(\s*["']~|Path\.home\(\s*\)""")


def erstes_argument(inhalt, start):
    """Erstes Argument eines Aufrufs, dessen Klammer bei START öffnet (bis zum ersten Komma bzw. zur Klammer auf Ebene 0)."""
    tiefe, i = 0, start + 1
    while i < len(inhalt):
        c = inhalt[i]
        if c in "([{":
            tiefe += 1
        elif c in ")]}":
            if tiefe == 0:
                break
            tiefe -= 1
        elif c == "," and tiefe == 0:
            break
        i += 1
    return inhalt[start + 1:i].strip()


def prozess_home_waechter(inhalt):
    """Ruft INHALT heim_pruefen( mit dem HOME des Prozesses auf?"""
    for m in re.finditer(r"\bheim_pruefen\(", inhalt):
        arg = erstes_argument(inhalt, m.end() - 1)
        if PROZESS_HOME.search(arg):
            return True
        if re.fullmatch(r"[A-Za-z_]\w*", arg):
            for z in re.finditer(r"^[ \t]*%s[ \t]*=[ \t]*(.+)$" % re.escape(arg), inhalt, re.M):
                if PROZESS_HOME.search(z.group(1)):
                    return True
    return False


# Selbstprobe der Erkennung (rot vor Nr. 159 (3): die Prüfung kannte nur den Wortlaut des Wächters)
for probe, soll in (('baeume.heim_pruefen(os.environ["HOME"], "Lauf")', True),
                    ("heim_pruefen(os.environ.get('HOME', ''))", True),
                    ('heim_pruefen(os.path.realpath(os.getenv("HOME")))', True),
                    ('b.heim_pruefen(os.path.expanduser("~"))', True),
                    ("heim_pruefen(pathlib.Path.home())", True),
                    ('heim0 = os.path.realpath(os.environ.get("HOME", "") or "/")\nbaeume.heim_pruefen(heim0, "x")', True),
                    ('heim = baeume.neues_heim("p-")\nbaeume.heim_pruefen(heim, "Lauf von get.sh")', False),
                    ('baeume.heim_pruefen(h)\nzusatz = {"HOME": h}', False),
                    ('def heim_pruefen(heim, wozu="Lauf"):\n    pass', False)):
    check(prozess_home_waechter(probe) == soll,
          "Selbstprobe Nr. 159 (3): %s %r" % ("erkannt" if soll else "nicht gemeldet", probe.splitlines()[-1]))

waechter = []
for name in sorted(os.listdir(os.path.join(REPO, "tests"))):
    if (not (name.startswith("test_") and name.endswith(".py")) or name.startswith("test_umzug_")
            or name == os.path.basename(__file__)):
        continue
    try:
        inhalt = open(os.path.join(REPO, "tests", name), encoding="utf-8").read()
    except (OSError, UnicodeDecodeError) as fehler:
        inhalt = ""
        check(False, "tests/%s lesbar" % name, fehler)
    if "liegt nicht unter einem Temp-Ordner" in inhalt or prozess_home_waechter(inhalt):
        waechter.append("tests/" + name)
ohne = [t for t in waechter if not any(fnmatch.fnmatchcase(t, m) for m in muster)]
check(zweig is not None and len(waechter) >= 4 and not ohne,
      "tools/test.sh: jeder Test mit HOME-Wächter (%d: %s) läuft mit eigenem Temp-HOME (Zweig %s)"
      % (len(waechter), ", ".join(waechter), "|".join(muster)), ohne)

m = re.search(r'^step "Dienst: PAM und Richtlinie[^\n]*\n.*?^fi\n', text, re.M | re.S)
check(m is not None, "tools/test.sh hat den Schritt «Dienst: PAM und Richtlinie»")
if not m:
    sys.exit(1)
schritt = m.group(0)
check("go test -count=1 ./internal/pam ./internal/clipolicy" in schritt, "der Schritt ruft go test -count=1 für ./internal/pam und ./internal/clipolicy auf")
check(text.index(schritt) > text.index('step "Hintergrunddienst (go test)"'), "eigener Schritt nach dem bisherigen Go-Schritt")
# In der CI läuft tools/test.sh mit ALPE_SKIP_GO; die Pakete laufen dort im Go-Schritt mit. Wie in test_makefile.py:
# Schritte sind die Blöcke ab «      - »; Kommentare zählen nicht; genau ein Schritt nach setup-go, ohne ALPE_SKIP_GO.
workflow = open(os.path.join(REPO, ".github", "workflows", "tests.yml"), encoding="utf-8").read()
schritte = ["\n".join(re.sub(r"(^|\s)#.*$", "", z) for z in s.splitlines()) for s in re.split(r"\n(?=      - )", workflow)]
setup_go = [i for i, s in enumerate(schritte) if "actions/setup-go@" in s]
mit_pam = [i for i, s in enumerate(schritte)
           if re.search(r"^\s*\(cd core && go test -count=1 \./internal/pam \./internal/clipolicy\)\s*$", s, re.M)]
check(len(mit_pam) == 1 and setup_go and mit_pam[0] > setup_go[0] and "ALPE_SKIP_GO" not in schritte[mit_pam[0]],
      "CI: genau ein Schritt nach setup-go führt ./internal/pam und ./internal/clipolicy aus, ohne ALPE_SKIP_GO "
      "(tools/test.sh überspringt sie dort)")

# Attrappe für go: «go env X» liefert einen Cache-Pfad unter dem HOME, in dem es gefragt wird – so zeigt der Test, ob die
# Caches vor dem Wechsel von HOME festgehalten werden (Plan 0.8 Nr. 40; Prüfung zu 1.10). «go test …» schreibt
# Argumente, Ordner und Umgebung in eine Datei und endet mit $GO_ATTRAPPE_RC.
ATTRAPPE = r'''#!/bin/bash
if [ "$1" = env ]; then
    echo "$HOME/caches/$2"
    exit 0
fi
{
    echo "ARGS=$*"
    echo "PWD=$PWD"
    env | sort
} > "$GO_ATTRAPPE_LOG"
exit "${GO_ATTRAPPE_RC:-0}"
'''

HARNESS = r'''
set -uo pipefail
ALPE_DIR="$1"
fails=0
step() { echo "== $1"; }
run() { "$@" || { fails=$((fails + 1)); echo "fehlgeschlagen: $*"; }; }
source "$2"
echo "FAILS=$fails"
'''

tmp = tempfile.mkdtemp(prefix="alpe-test-testsh-")
try:
    bin_dir = os.path.join(tmp, "bin")
    os.makedirs(bin_dir)
    with open(os.path.join(bin_dir, "go"), "w", encoding="utf-8") as handle:
        handle.write(ATTRAPPE)
    os.chmod(os.path.join(bin_dir, "go"), 0o755)
    alpe = os.path.join(tmp, "alpe")
    os.makedirs(os.path.join(alpe, "core"))
    schritt_datei = os.path.join(tmp, "schritt.sh")
    with open(schritt_datei, "w", encoding="utf-8") as handle:
        handle.write(schritt)
    temp_fuer_mktemp = os.path.join(tmp, "mktemp")
    os.makedirs(temp_fuer_mktemp)
    log = os.path.join(tmp, "go.log")
    echtes_heim = os.path.join(tmp, "echtes-heim")
    os.makedirs(echtes_heim)
    basis = {"PATH": bin_dir + ":" + os.environ.get("PATH", ""), "GO_ATTRAPPE_LOG": log, "TMPDIR": temp_fuer_mktemp,
             "HOME": echtes_heim, "XDG_CONFIG_HOME": echtes_heim + "/c", "XDG_DATA_HOME": echtes_heim + "/d",
             "XDG_STATE_HOME": echtes_heim + "/s", "XDG_CACHE_HOME": echtes_heim + "/k", "XDG_RUNTIME_DIR": echtes_heim + "/r",
             "DBUS_SESSION_BUS_ADDRESS": "unix:path=/nirgends", "WAYLAND_DISPLAY": "wayland-9", "DISPLAY": ":9"}

    def lauf(**extra):
        if os.path.exists(log):
            os.remove(log)
        return subprocess.run(["bash", "-c", HARNESS, "harness", alpe, schritt_datei], capture_output=True, text=True,
                              env=dict(basis, **extra))

    aus = lauf()
    check(aus.returncode == 0 and "FAILS=0" in aus.stdout and os.path.isfile(log), "Lauf mit go-Attrappe: grün", aus.stdout + aus.stderr)
    umgebung = {}
    if os.path.isfile(log):
        for zeile in open(log, encoding="utf-8").read().splitlines():
            if "=" in zeile:
                k, v = zeile.split("=", 1)
                umgebung.setdefault(k, v)
    check(umgebung.get("ARGS") == "test -count=1 ./internal/pam ./internal/clipolicy" and umgebung.get("PWD") == os.path.join(alpe, "core"),
          "go test -count=1 ./internal/pam ./internal/clipolicy im Ordner core", umgebung.get("ARGS"))
    heim = umgebung.get("HOME", "")
    check(heim.startswith(temp_fuer_mktemp + "/") and heim != echtes_heim, "eigenes HOME in einem Temp-Ordner (nicht das HOME des Aufrufers)", heim)
    erwartet = {"XDG_CONFIG_HOME": heim + "/.config", "XDG_DATA_HOME": heim + "/.local/share", "XDG_STATE_HOME": heim + "/.local/state",
                "XDG_CACHE_HOME": heim + "/.cache", "XDG_RUNTIME_DIR": heim + "/run"}
    check(heim and all(umgebung.get(k) == v for k, v in erwartet.items()), "alle XDG-Ordner im Temp-HOME",
          {k: umgebung.get(k) for k in erwartet})
    check(not {"DBUS_SESSION_BUS_ADDRESS", "WAYLAND_DISPLAY", "DISPLAY"} & set(umgebung), "ohne Session-Bus und Display",
          sorted({"DBUS_SESSION_BUS_ADDRESS", "WAYLAND_DISPLAY", "DISPLAY"} & set(umgebung)))
    check(all(umgebung.get(k) == echtes_heim + "/caches/" + k for k in ("GOMODCACHE", "GOCACHE", "GOPATH")),
          "Go-Caches vor dem Wechsel von HOME festgehalten (go env unter dem HOME des Aufrufers, nicht im Temp-HOME)",
          {k: umgebung.get(k) for k in ("GOMODCACHE", "GOCACHE", "GOPATH")})
    check(os.listdir(temp_fuer_mktemp) == [], "der Temp-Ordner wird danach entfernt", os.listdir(temp_fuer_mktemp))
    check(os.listdir(echtes_heim) == [], "im HOME des Aufrufers entsteht nichts", os.listdir(echtes_heim))

    aus = lauf(GO_ATTRAPPE_RC="1")
    check("FAILS=1" in aus.stdout and os.listdir(temp_fuer_mktemp) == [], "schlägt go test fehl, zählt der Schritt als Fehlschlag (und räumt auf)",
          aus.stdout + aus.stderr)

    aus = lauf(ALPE_SKIP_GO="1")
    check("FAILS=0" in aus.stdout and "ALPE_SKIP_GO gesetzt – übersprungen" in aus.stdout and not os.path.exists(log),
          "mit ALPE_SKIP_GO übersprungen", aus.stdout + aus.stderr)

    # ==== Umzug in Teilen (Nachtlauf vom 07.12.2026, Teil 1) =========================================================
    starten = re.search(r"^# == Umzug: Teile starten ==\n.*?^# == Ende Umzug: Teile starten ==\n", text, re.M | re.S)
    einsammeln = re.search(r"^# == Umzug: Teile einsammeln ==\n.*?^# == Ende Umzug: Teile einsammeln ==\n", text,
                           re.M | re.S)
    schleife = re.search(r"^for t in tests/test_\*\.py; do\n(.*?)^done\n", text, re.M | re.S)
    check(starten is not None and einsammeln is not None and schleife is not None
          and text.index(starten.group(0)) < text.index(schleife.group(0)) < text.index(einsammeln.group(0))
          and re.search(r"^\s*case \"\$t\" in tests/test_umzug_\*\.py\) continue ;; esac", schleife.group(1), re.M)
          and "tests/test_umzug.py" not in text,
          "tools/test.sh: Teile des Umzugs vor den übrigen Python-Tests gestartet, danach eingesammelt; die Schleife "
          "überspringt sie; keine Sonderbehandlung von tests/test_umzug.py mehr")
    # Attrappen-Teile: halten Umgebung, Rechte von XDG_RUNTIME_DIR und tempfile.gettempdir() fest, legen eine Marke an
    # und warten bis zu 30 s auf die Marke des anderen Teils; Rückgabewert aus UMZUG_ATTRAPPE_RC_<Name>
    TEIL = r'''import json, os, sys, tempfile, time
name = os.path.basename(__file__)[len("test_umzug_"):-3]
marken = os.environ["UMZUG_ATTRAPPE_MARKEN"]
open(os.path.join(marken, name), "w").close()
anderer = {"a": "b", "b": "a"}[name]
t0 = time.time()
while not os.path.exists(os.path.join(marken, anderer)) and time.time() - t0 < 30:
    time.sleep(0.05)
daten = dict(os.environ)
daten["_gettempdir"] = tempfile.gettempdir()
daten["_run_rechte"] = oct(os.stat(os.environ.get("XDG_RUNTIME_DIR", "/nirgends")).st_mode & 0o777)
daten["_xdg_da"] = all(os.path.isdir(os.environ.get(k, "/nirgends"))
                       for k in ("XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_STATE_HOME", "XDG_CACHE_HOME"))
daten["_nebeneinander"] = os.path.exists(os.path.join(marken, anderer))
daten["_stdin_tty"] = sys.stdin.isatty()
json.dump(daten, open(os.path.join(marken, name + ".json"), "w"))
print("Ausgabe von Teil %s" % name)
sys.exit(int(os.environ.get("UMZUG_ATTRAPPE_RC_" + name, "0")))
'''
    if starten and einsammeln:
        alpe2 = os.path.join(tmp, "alpe-umzug")
        os.makedirs(os.path.join(alpe2, "tests"))
        for n in ("a", "b"):
            with open(os.path.join(alpe2, "tests", "test_umzug_%s.py" % n), "w", encoding="utf-8") as handle:
                handle.write(TEIL)
        teil_datei = os.path.join(tmp, "umzug-schritt.sh")
        with open(teil_datei, "w", encoding="utf-8") as handle:
            handle.write('cd "$ALPE_DIR"\n' + starten.group(0) + 'echo "MITTE"\n' + einsammeln.group(0))
        marken = os.path.join(tmp, "marken")
        mk2 = os.path.join(tmp, "mktemp-umzug")

        def lauf_umzug(**extra):
            for o in (marken, mk2):
                shutil.rmtree(o, ignore_errors=True)
                os.makedirs(o)
            return subprocess.run(["bash", "-c", HARNESS, "harness", alpe2, teil_datei], capture_output=True, text=True,
                                  env=dict(basis, TMPDIR=mk2, UMZUG_ATTRAPPE_MARKEN=marken, **extra), timeout=120)

        aus = lauf_umzug()
        daten = {}
        for n in ("a", "b"):
            try:
                daten[n] = json.load(open(os.path.join(marken, n + ".json"), encoding="utf-8"))
            except (OSError, ValueError):
                daten[n] = {}
        check(aus.returncode == 0 and "FAILS=0" in aus.stdout and all(daten[n].get("_nebeneinander") for n in "ab"),
              "Umzug in Teilen: beide Teile laufen nebeneinander (jeder sieht die Marke des anderen), Lauf grün",
              aus.stdout + aus.stderr + str({n: daten[n].get("_nebeneinander") for n in "ab"}))
        ok_umgebung = True
        for n in "ab":
            d = daten[n]
            heim, tmpd = d.get("HOME", ""), d.get("TMPDIR", "")
            # Nachtlauf vom 08.12.2026, 1.3 (Befund vom Mac): XDG_CONFIG/DATA/STATE/CACHE_HOME liegen ausserhalb des HOME
            # des Teils, im Nachbarordner xdg/ seines Temp-Ordners (vorhanden); nur XDG_RUNTIME_DIR liegt im HOME
            teil_ordner = os.path.dirname(tmpd)
            ok_umgebung = ok_umgebung and (
                tmpd.startswith(mk2 + "/") and heim.startswith(tmpd + "/") and d.get("_gettempdir") == tmpd
                and all(d.get(k) == teil_ordner + v for k, v in (("XDG_CONFIG_HOME", "/xdg/config"),
                                                                ("XDG_DATA_HOME", "/xdg/data"),
                                                                ("XDG_STATE_HOME", "/xdg/state"),
                                                                ("XDG_CACHE_HOME", "/xdg/cache")))
                and not any(d.get(k, "").startswith(heim + "/") for k in ("XDG_CONFIG_HOME", "XDG_DATA_HOME",
                                                                          "XDG_STATE_HOME", "XDG_CACHE_HOME"))
                and d.get("_xdg_da") is True
                and d.get("XDG_RUNTIME_DIR") == heim + "/run" and d.get("_run_rechte") == "0o700"
                and not {"DBUS_SESSION_BUS_ADDRESS", "WAYLAND_DISPLAY", "DISPLAY"} & set(d) and not d.get("_stdin_tty"))
        check(ok_umgebung and daten["a"].get("TMPDIR") != daten["b"].get("TMPDIR"),
              "Umzug in Teilen: je Teil eigenes TMPDIR (verschieden, unter dem Temp-Ordner des Aufrufers), HOME darunter, "
              "XDG-Ordner ausserhalb dieses HOME im Nachbarordner xdg/ (vorhanden), XDG_RUNTIME_DIR im HOME (700), ohne "
              "Session-Bus, Display und Terminal",
              {n: {k: daten[n].get(k) for k in ("HOME", "TMPDIR", "_gettempdir", "XDG_CONFIG_HOME", "_xdg_da",
                                                "XDG_RUNTIME_DIR", "_run_rechte")}
               for n in "ab"})
        z = aus.stdout
        i_mitte = z.find("MITTE")
        i_a, i_b = z.find("== tests/test_umzug_a.py"), z.find("== tests/test_umzug_b.py")
        check(0 <= i_mitte < i_a < z.find("Ausgabe von Teil a") < i_b < z.find("Ausgabe von Teil b")
              and z.count("Ausgabe von Teil") == 2 and os.listdir(mk2) == [] and os.listdir(echtes_heim) == [],
              "Umzug in Teilen: Ausgabe erst beim Einsammeln, je Teil unter seinem Schritt in fester Reihenfolge; die "
              "Temp-Ordner sind danach weg, im HOME des Aufrufers entsteht nichts", z + str(os.listdir(mk2)))
        aus = lauf_umzug(UMZUG_ATTRAPPE_RC_a="3")
        check("FAILS=1" in aus.stdout and "python3 tests/test_umzug_a.py (Rückgabewert 3)" in aus.stdout
              and "test_umzug_b.py (Rückgabewert" not in aus.stdout and "Ausgabe von Teil b" in aus.stdout
              and os.listdir(mk2) == [],
              "Umzug in Teilen: ein roter Teil zählt als Fehlschlag (mit Rückgabewert), der andere wird weiter eingesammelt; "
              "aufgeräumt", aus.stdout + aus.stderr)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print("\n%s" % ("alle Prüfungen bestanden" if not failures else "%d FEHLER" % failures))
sys.exit(1 if failures else 0)
