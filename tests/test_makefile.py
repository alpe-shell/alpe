#!/usr/bin/env python3
"""Alpe: Makefile in der Wurzel (Plan Abschnitt 1 und 6.1; Nachtlauf-Auftrag E1 2.2).

    python3 tests/test_makefile.py

Prüft in einem Temp-Ordner: «make build» baut den Dienst ohne eingebettete Oberfläche und mit der Version aus
Brand.qml; «make install DESTDIR=… PREFIX=/usr» legt den Baum nach 6.1 an (Werkzeuge nur aus der ausdrücklichen
Liste, keine Tests der Oberfläche), und die ganze Dateiliste stimmt mit dem Codeblock in Plan 6.1 überein; keine
Datei gehört zugleich dem Paket des Ursprungs (pacman -Ql, nur wenn es installiert ist; E1 2.8); «make dist» schreibt ein Quellarchiv mit vendorten Go-Modulen, aus dem sich der
Dienst ohne Netz bauen lässt. Ohne make, go oder git (oder mit ALPE_SKIP_GO) wird der Teil übersprungen – ausser mit
ALPE_GO_PFLICHT (Go-Schritt der CI, Plan 0.8 Nr. 137): dann ist das ein Fehler.
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
failures = 0


def check(cond, msg, out=None):
    global failures
    print(("ok    " if cond else "FEHLER ") + msg + ("" if cond or out is None else "\n" + out.stdout[-3000:] + out.stderr[-3000:]))
    failures += 0 if cond else 1


def make(*args, cwd=REPO, env=None):
    return subprocess.run(["make", "-s", "-C", cwd, *args], capture_output=True, text=True, env=env)


brand = re.search(r'readonly property string version:\s*"([^"]+)"', open(os.path.join(REPO, "shell", "Common", "Brand.qml"), encoding="utf-8").read()).group(1)
makefile = open(os.path.join(REPO, "Makefile"), encoding="utf-8").read()
for ziel in ("build", "install", "test", "dist"):
    check(re.search(r"^%s:" % ziel, makefile, re.M) is not None, "Makefile hat das Ziel «%s»" % ziel)
check("withshell" not in makefile.replace("ohne Tag «withshell»", ""), "Makefile baut den Dienst nie mit dem Tag withshell")
tools_liste = re.search(r"^TOOLS := (.*?)(?<!\\)\n", makefile, re.M | re.S).group(1).replace("\\\n", " ").split()
VERBOTEN = {"test.sh", "test-commit.sh", "node-tests.py", "namen-pruefen.sh", "namen-pruefen.py", "namen-ausnahmen.txt",
            "namen-verboten.txt", "werte-pruefen.py", "werte-ausnahmen.txt", "neue-dateien-pruefen.sh", "release-pruefen.sh",
            "standbild.py", "build-basemap.py", "radar-probe.py", "backend.sh"}
check(tools_liste and not set(tools_liste) & VERBOTEN and all(os.path.isfile(os.path.join(REPO, "tools", t)) for t in tools_liste),
      "Werkzeuge des Pakets: ausdrückliche Liste ohne Prüf- und Entwicklungsskripte (%s)" % " ".join(tools_liste))
# Jedes Werkzeug unter tools/ ist eingeordnet: im Paket oder ausdrücklich nicht.
alle = {t for t in os.listdir(os.path.join(REPO, "tools")) if os.path.isfile(os.path.join(REPO, "tools", t))}
check(alle <= set(tools_liste) | VERBOTEN, "jede Datei unter tools/ ist eingeordnet (Paket oder nicht): %s" % sorted(alle - set(tools_liste) - VERBOTEN))

# Plan 0.8 Nr. 124: In der CI läuft dieser Test nach dem Einrichten von Go noch einmal, ohne ALPE_SKIP_GO – sonst liefen
# Bau, Installation und Quellarchiv dort nie. Ohne YAML-Parser: Schritte sind die Blöcke, die mit «      - » beginnen.
workflow = open(os.path.join(REPO, ".github", "workflows", "tests.yml"), encoding="utf-8").read()
schritte = re.split(r"\n(?=      - )", workflow)
mit_test = [i for i, s in enumerate(schritte) if re.search(r"^\s*python3 tests/test_makefile\.py\s*$", s, re.M)]
setup_go = [i for i, s in enumerate(schritte) if "actions/setup-go@" in s]
check(len(mit_test) == 1 and setup_go and mit_test[0] > setup_go[0] and "ALPE_SKIP_GO" not in schritte[mit_test[0]]
      and "working-directory" not in schritte[mit_test[0]],
      "CI: tests/test_makefile.py läuft nach setup-go in der Wurzel, ohne ALPE_SKIP_GO (Bau, Installation, Quellarchiv)")


# Plan 0.8 Nr. 137: Kommentare zählen nicht (eine auskommentierte Zeile wirkt nicht).
def ohne_kommentar(block):
    return "\n".join(re.sub(r"(^|\s)#.*$", "", z) for z in block.splitlines())


schritte_ok = [ohne_kommentar(s) for s in schritte]
mit_version = [i for i, s in enumerate(schritte_ok) if re.search(r"^\s*python3 tests/test_version\.py\s*$", s, re.M)]
mit_test_ok = [i for i, s in enumerate(schritte_ok) if re.search(r"^\s*python3 tests/test_makefile\.py\s*$", s, re.M)]
check(len(mit_version) == 1 and setup_go and mit_version[0] > setup_go[0] and mit_version == mit_test_ok
      and "ALPE_SKIP_GO" not in schritte_ok[mit_version[0]],
      "CI: tests/test_version.py läuft im Go-Schritt mit (nach setup-go, ohne ALPE_SKIP_GO; Nr. 137)")
# nur der Teil vor «run:» des Go-Schritts (sonst zählte ein env: auf Job-Ebene des nächsten Jobs mit)
check(mit_test_ok and re.search(r'^\s+ALPE_GO_PFLICHT: "1"\s*$', schritte_ok[mit_test_ok[0]].split("\n        run:", 1)[0], re.M) is not None,
      "CI: im Go-Schritt ist ALPE_GO_PFLICHT gesetzt – fehlendes go, make oder git ist dort ein Fehler (Nr. 137)")
mit_skip = [i for i, s in enumerate(schritte_ok) if "ALPE_SKIP_GO" in s]
erster = [i for i, s in enumerate(schritte_ok) if re.search(r"^\s+run: bash tools/test\.sh\s*$", s, re.M)]
check(len(erster) == 1 and mit_skip == erster and erster[0] < setup_go[0],
      "CI: ALPE_SKIP_GO steht nur im ersten Schritt (tools/test.sh vor setup-go), nicht auf Job- oder Workflow-Ebene (Nr. 137)")
kopf = ohne_kommentar(workflow.split("\njobs:", 1)[0])
check(re.search(r"^permissions:\n  contents: read\s*$", kopf, re.M) is not None,
      "CI: permissions contents: read auf Ebene des Workflows (Nr. 137)")

# Plan 0.8 Nr. 137: Mit ALPE_GO_PFLICHT darf nichts still überspringen. Probe: beide Tests mit ALPE_SKIP_GO und
# ALPE_GO_PFLICHT müssen rot enden (ALPE_PFLICHT_PROBE verhindert, dass sich die Probe selbst wieder aufruft).
if not os.environ.get("ALPE_PFLICHT_PROBE"):
    leerer_pfad = tempfile.mkdtemp(prefix="alpe-leerer-pfad-")
    try:
        proben = (("mit ALPE_SKIP_GO", dict(os.environ, ALPE_GO_PFLICHT="1", ALPE_SKIP_GO="1", ALPE_PFLICHT_PROBE="1")),
                  # Kernfall: go, make und git fehlen (PATH auf einen leeren Ordner, Python über sys.executable)
                  ("ohne go, make und git", dict({k: v for k, v in os.environ.items() if k != "ALPE_SKIP_GO"},
                                                 PATH=leerer_pfad, ALPE_GO_PFLICHT="1", ALPE_PFLICHT_PROBE="1")))
        for art, probe_env in proben:
            for skript in ("test_version.py", "test_makefile.py"):
                probe = subprocess.run([sys.executable, os.path.join(REPO, "tests", skript)], capture_output=True, text=True,
                                       env=probe_env)
                check(probe.returncode == 1 and "FEHLER ALPE_GO_PFLICHT" in probe.stdout,
                      "ALPE_GO_PFLICHT %s: tests/%s endet rot mit der Pflicht-Meldung statt «übersprungen» (rc %d)"
                      % (art, skript, probe.returncode), probe)
    finally:
        shutil.rmtree(leerer_pfad, ignore_errors=True)

# Plan 0.8 Nr. 137: Im Go-Schritt der CI (ALPE_GO_PFLICHT) ist Fehlendes ein Fehler, kein Übersprung.
if os.environ.get("ALPE_GO_PFLICHT"):
    fehlt = [p for p in ("make", "go", "git") if not shutil.which(p)]
    check(not fehlt and not os.environ.get("ALPE_SKIP_GO"),
          "ALPE_GO_PFLICHT: make, go und git vorhanden, ALPE_SKIP_GO nicht gesetzt (fehlt: %s; ALPE_SKIP_GO: %s)"
          % (fehlt, os.environ.get("ALPE_SKIP_GO", "")))
if not shutil.which("make") or not shutil.which("go") or os.environ.get("ALPE_SKIP_GO"):
    print("make oder go fehlt, oder ALPE_SKIP_GO – Bau, Installation und Archiv übersprungen")
    sys.exit(1 if failures else 0)

tmp = tempfile.mkdtemp(prefix="alpe-make-")
try:
    env = dict(os.environ)
    # -mod=… aus der Umgebung stört den Bau aus dem Repository; anderes (etwa -modcacherw, CLAUDE.md) bleibt.
    flags = [f for f in env.get("GOFLAGS", "").split() if not f.startswith("-mod=")]
    env["GOFLAGS"] = " ".join(flags)
    # Die Go-Caches als feste Pfade, bevor einzelne Läufe unten HOME wechseln (CLAUDE.md; Teil 5 vom 08.12.2026: im Job
    # «fedora» sind GOMODCACHE und GOPATH nicht gesetzt – mit HOME im Temp-Ordner suchte go den Modul-Cache dort und
    # fand den Lizenztext von golang/freetype nicht)
    for name in ("GOMODCACHE", "GOCACHE", "GOPATH"):
        if not env.get(name):
            wert = subprocess.run(["go", "env", name], capture_output=True, text=True, env=env).stdout.strip()
            if wert:
                env[name] = wert
    bau = os.path.join(tmp, "bau")
    out = make("build", "BUILD=" + bau, env=env)
    dienst = os.path.join(bau, "alpe-dienst")
    check(out.returncode == 0 and os.access(dienst, os.X_OK), "make build: Dienst gebaut", out)
    if out.returncode == 0:
        version = subprocess.run([dienst, "version"], capture_output=True, text=True).stdout.strip()
        check(version == "alpe-dienst " + brand, "Version aus Brand.qml: %s" % version)
        info = subprocess.run(["go", "version", "-m", dienst], capture_output=True, text=True).stdout
        check("withshell" not in info and "-trimpath=true" in info, "ohne eingebettete Oberfläche (kein Tag withshell), -trimpath")

    wurzel = os.path.join(tmp, "wurzel")
    vorher = os.stat(dienst).st_mtime_ns if os.path.exists(dienst) else None
    out = make("install", "BUILD=" + bau, "DESTDIR=" + wurzel, "PREFIX=/usr", env=env)
    check(out.returncode == 0, "make install DESTDIR=… PREFIX=/usr läuft durch", out)
    check(vorher is not None and os.stat(dienst).st_mtime_ns == vorher,
          "make install baut den Dienst nicht neu (im Paketbau gingen sonst die GOFLAGS des Bauschritts verloren)")
    usr = os.path.join(wurzel, "usr")
    check(os.access(os.path.join(usr, "bin", "alpe-dienst"), os.X_OK), "/usr/bin/alpe-dienst")
    check(os.readlink(os.path.join(usr, "bin", "alpe")) == "../share/alpe/tools/alpe" if os.path.islink(os.path.join(usr, "bin", "alpe")) else False,
          "/usr/bin/alpe -> ../share/alpe/tools/alpe")
    share = os.path.join(usr, "share", "alpe")
    check(sorted(os.listdir(share)) == ["assets", "design", "hypr", "lockscreen", "plugins", "shell", "tools"],
          "/usr/share/alpe/{shell,plugins,tools,design,lockscreen,assets,hypr}")
    # Plan 7.12 (D4.1, P8/T30): die Vorlagen für Hyprland aus core/internal/config/embedded, bytegleich, 0644 – genau die
    # Liste HYPR_VORLAGEN des Makefile (PKGBUILD und Spec packen share/alpe ganz)
    m_hypr = re.search(r"^HYPR_VORLAGEN := (.*?)(?<!\\)\n", makefile, re.M | re.S)
    hypr_liste = m_hypr.group(1).replace("\\\n", " ").split() if m_hypr else []
    hypr_da = sorted(os.listdir(os.path.join(share, "hypr"))) if os.path.isdir(os.path.join(share, "hypr")) else []
    check(hypr_liste and hypr_da == sorted(hypr_liste)
          and all(open(os.path.join(share, "hypr", v), "rb").read()
                  == open(os.path.join(REPO, "core", "internal", "config", "embedded", v), "rb").read()
                  and os.stat(os.path.join(share, "hypr", v)).st_mode & 0o777 == 0o644 for v in hypr_da),
          "D4.1: /usr/share/alpe/hypr enthält genau die Vorlagen von HYPR_VORLAGEN, bytegleich, 0644 (Liste %s; da %s)"
          % (hypr_liste, hypr_da))
    check(os.listdir(os.path.join(share, "assets")) == ["fastfetch-logo.txt"]
          and os.path.isfile(os.path.join(share, "tools", "..", "assets", "fastfetch-logo.txt")),
          "Logo für fastfetch dort, wo tools/fastfetch.py es liest (../assets/fastfetch-logo.txt), sonst nichts aus assets/")
    check(sorted(os.listdir(os.path.join(share, "tools"))) == sorted(tools_liste), "unter /usr/share/alpe/tools genau die Werkzeuge der Liste")
    check(os.path.isfile(os.path.join(share, "shell", "shell.qml")) and not os.path.exists(os.path.join(share, "shell", "tests"))
          and not os.path.exists(os.path.join(share, "plugins", "claudeCodeUsage", "tests"))
          and not any(f.endswith(".py") for f in os.listdir(os.path.join(share, "shell", "translations"))),
          "Oberfläche und Plugins ohne Tests und ohne Übersetzungswerkzeuge")
    check(os.path.isfile(os.path.join(share, "design", "kde", "bilder", "jagged-peaks-wolkenzug.jpg")), "Design mit Standbild der Sperre")
    # E4.11 (Plan 6.1; Frage 3 vom 27.11.2026, Option (a)): unter share/alpe/lockscreen nur die Vorlage, kein Doppelgänger
    vorlage = os.path.join(share, "lockscreen", "hyprlock.conf")
    check(os.listdir(os.path.join(share, "lockscreen")) == ["hyprlock.conf"]
          and open(vorlage, "rb").read() == open(os.path.join(REPO, "lockscreen", "hyprlock.conf"), "rb").read(),
          "E4.11: /usr/share/alpe/lockscreen enthält nur die Vorlage hyprlock.conf (kein org.alpe.desktop)")
    sperr = os.path.join(usr, "share", "plasma", "shells", "org.alpe.desktop")
    check(all(os.path.isfile(os.path.join(sperr, *p)) for p in (("metadata.json",), ("contents", "lockscreen", "LockScreen.qml"),
                                                                ("contents", "lockscreen", "HyprlockView.qml"), ("contents", "lockscreen", "layout.js")))
          and '"Version": "%s"' % brand in open(os.path.join(sperr, "metadata.json"), encoding="utf-8").read(),
          "/usr/share/plasma/shells/org.alpe.desktop zusammengesetzt, Version aus Brand.qml")
    appid = "io.github.alpe_shell.Alpe"
    pakete = ["lib/systemd/user/alpe.service", "share/applications/%s.desktop" % appid, "share/applications/%s.Notepad.desktop" % appid,
              "share/applications/alpe-open.desktop", "share/icons/hicolor/scalable/apps/%s.svg" % appid,
              "share/bash-completion/completions/alpe-dienst", "share/zsh/site-functions/_alpe-dienst",
              "share/fish/vendor_completions.d/alpe-dienst.fish"]
    fehlt = [p for p in pakete if not os.path.isfile(os.path.join(usr, p))]
    check(not fehlt, "Unit, Desktop-Dateien, Symbol und Vervollständigungen nach 6.1 installiert (fehlt: %s)" % fehlt)
    if not fehlt:
        check(open(os.path.join(usr, "share", "bash-completion", "completions", "alpe-dienst"), encoding="utf-8").read().startswith("# bash completion")
              and "#compdef alpe-dienst" in open(os.path.join(usr, "share", "zsh", "site-functions", "_alpe-dienst"), encoding="utf-8").read()
              and "complete -c alpe-dienst" in open(os.path.join(usr, "share", "fish", "vendor_completions.d", "alpe-dienst.fish"), encoding="utf-8").read(),
              "Vervollständigungen aus dem gebauten Dienst (bash, zsh, fish)")
    # E4.7 (Plan 0.8 Nr. 139 (2)): Sperrpaket mit Marke; eine Kopie ohne Marke (aus 1.0) unter PREFIX → Abbruch, bevor
    # irgendetwas geschrieben ist; ALT_SPERRPAKET=ueberschreiben ersetzt sie; eine Kopie mit Marke wird überschrieben.
    check(os.path.isfile(os.path.join(sperr, "alpe-sperrpaket")), "Sperrpaket mit der Marke alpe-sperrpaket installiert")
    alt_wurzel = os.path.join(tmp, "wurzel-alt")
    alt_sperr = os.path.join(alt_wurzel, "usr", "share", "plasma", "shells", "org.alpe.desktop")
    os.makedirs(os.path.join(alt_sperr, "contents", "lockscreen"))
    for name, inhalt in (("metadata.json", '{"KPlugin": {"Id": "org.alpe.desktop", "Version": "1.0"}}\n'),
                         ("contents/lockscreen/Alt.qml", "// aus 1.0\n")):
        with open(os.path.join(alt_sperr, name), "w", encoding="utf-8") as handle:
            handle.write(inhalt)
    out = make("install", "BUILD=" + bau, "DESTDIR=" + alt_wurzel, "PREFIX=/usr", env=env)
    check(out.returncode != 0 and "Sperrpaket ohne die Marke" in out.stdout + out.stderr
          and "ALT_SPERRPAKET=ueberschreiben" in out.stdout + out.stderr
          and sorted(os.listdir(alt_wurzel)) == ["usr"] and sorted(os.listdir(os.path.join(alt_wurzel, "usr"))) == ["share"]
          and os.path.isfile(os.path.join(alt_sperr, "contents", "lockscreen", "Alt.qml"))
          and '"1.0"' in open(os.path.join(alt_sperr, "metadata.json"), encoding="utf-8").read(),
          "Sperrpaket ohne Marke unter PREFIX: Abbruch mit Meldung, nichts installiert, die Kopie bleibt unverändert", out)
    # E4.11 (Auflage zu E4.7): ALT_SPERRPAKET aus der Umgebung gilt nicht – nur auf der Befehlszeile
    out = make("install", "BUILD=" + bau, "DESTDIR=" + alt_wurzel, "PREFIX=/usr", env=dict(env, ALT_SPERRPAKET="ueberschreiben"))
    check(out.returncode != 0 and "aus der Umgebung gilt nicht" in out.stdout + out.stderr
          and sorted(os.listdir(os.path.join(alt_wurzel, "usr"))) == ["share"]
          and os.path.isfile(os.path.join(alt_sperr, "contents", "lockscreen", "Alt.qml")),
          "E4.11: ALT_SPERRPAKET=ueberschreiben aus der Umgebung: Abbruch wie ohne, die Kopie bleibt", out)
    # E4.11 (Auflage zu E4.7): scheitert ein Schritt vor dem Sperrpaket (hier: eine Datei, wo «install -d» den Ordner
    # share/alpe/assets anlegen will), bleibt die alte Kopie ganz erhalten – gelöscht wird sie erst direkt vor dem
    # Installieren des neuen Pakets
    # die Kopie ohne Marke frisch anlegen (gegen einen alten Stand hat der Fall davor sie schon ersetzt)
    shutil.rmtree(alt_sperr)
    os.makedirs(os.path.join(alt_sperr, "contents", "lockscreen"))
    for name, inhalt in (("metadata.json", '{"KPlugin": {"Id": "org.alpe.desktop", "Version": "1.0"}}\n'),
                         ("contents/lockscreen/Alt.qml", "// aus 1.0\n")):
        with open(os.path.join(alt_sperr, name), "w", encoding="utf-8") as handle:
            handle.write(inhalt)
    alt_dateien = sorted(os.path.relpath(os.path.join(d, f), alt_sperr) for d, _, fs in os.walk(alt_sperr) for f in fs)
    hindernis = os.path.join(alt_wurzel, "usr", "share", "alpe", "assets")
    os.makedirs(os.path.dirname(hindernis), exist_ok=True)
    if os.path.isdir(hindernis):   # (nur gegen einen alten Stand, der vorher schon installierte)
        shutil.rmtree(hindernis)
    with open(hindernis, "w", encoding="utf-8") as handle:
        handle.write("kein Ordner\n")
    try:
        out = make("install", "BUILD=" + bau, "DESTDIR=" + alt_wurzel, "PREFIX=/usr", "ALT_SPERRPAKET=ueberschreiben", env=env)
    finally:
        os.remove(hindernis)
    check(out.returncode != 0
          and sorted(os.path.relpath(os.path.join(d, f), alt_sperr) for d, _, fs in os.walk(alt_sperr) for f in fs) == alt_dateien
          and '"1.0"' in open(os.path.join(alt_sperr, "metadata.json"), encoding="utf-8").read(),
          "E4.11: ALT_SPERRPAKET=ueberschreiben, Abbruch vor dem Sperrpaket: die alte Kopie bleibt ganz", out)
    out = make("install", "BUILD=" + bau, "DESTDIR=" + alt_wurzel, "PREFIX=/usr", "ALT_SPERRPAKET=ueberschreiben", env=env)
    check(out.returncode == 0 and os.path.isfile(os.path.join(alt_sperr, "alpe-sperrpaket"))
          and not os.path.exists(os.path.join(alt_sperr, "contents", "lockscreen", "Alt.qml"))
          and '"Version": "%s"' % brand in open(os.path.join(alt_sperr, "metadata.json"), encoding="utf-8").read(),
          "ALT_SPERRPAKET=ueberschreiben: die Kopie ohne Marke wird ersetzt (keine Datei aus 1.0 bleibt)", out)
    out = make("install", "BUILD=" + bau, "DESTDIR=" + alt_wurzel, "PREFIX=/usr", env=env)
    check(out.returncode == 0, "zweites make install über ein Sperrpaket mit Marke läuft ohne Schalter durch", out)
    # N6 (Prüfer zu E4.9): über einer Entwicklungskopie (Marken alpe-sperrpaket und alpe-entwicklung) entpackt tar ohne
    # Aufräumen; die Marke alpe-entwicklung darf danach nicht liegen bleiben (sonst löschte «alpe entwicklung aus» die
    # Kopie vom Weg ohne Paket)
    with open(os.path.join(alt_sperr, "alpe-entwicklung"), "w", encoding="utf-8") as handle:
        handle.write("Alpe – Nutzerkopie von «alpe entwicklung ein» aus /srv/klon\n")
    out = make("install", "BUILD=" + bau, "DESTDIR=" + alt_wurzel, "PREFIX=/usr", env=env)
    check(out.returncode == 0 and not os.path.lexists(os.path.join(alt_sperr, "alpe-entwicklung"))
          and os.path.isfile(os.path.join(alt_sperr, "alpe-sperrpaket")),
          "N6: make install über einer Entwicklungskopie entfernt die liegengebliebene Marke alpe-entwicklung", out)

    # F1.12 (Plan 0.8 Nr. 152 (14)): PREFIX im Home (hier ein Temp-HOME) – liegt unter PREFIX/bin ein alpe, das nicht von
    # «make install» stammt (der Verweis von 1.0 ins Repository, eine eigene Datei), Abbruch vor jeder Datei; ALT_ALPE
    # aus der Umgebung gilt nicht; ALT_ALPE=ueberschreiben auf der Befehlszeile ersetzt es; der eigene Verweis von «make
    # install» geht ohne Schalter durch. PREFIX ausserhalb des Home (DESTDIR, PREFIX=/usr) ist nicht betroffen.
    heim = os.path.join(tmp, "heim")
    lokal = os.path.join(heim, ".local")
    bin_alpe = os.path.join(lokal, "bin", "alpe")
    os.makedirs(os.path.dirname(bin_alpe))
    os.symlink(os.path.join(heim, "alpe", "tools", "alpe"), bin_alpe)
    env_heim = dict(env, HOME=heim)
    out = make("install", "BUILD=" + bau, "PREFIX=" + lokal, env=env_heim)
    check(out.returncode != 0 and "stammt nicht von «make install»" in out.stdout + out.stderr
          and "ALT_ALPE=ueberschreiben" in out.stdout + out.stderr
          and sorted(os.listdir(lokal)) == ["bin"] and os.listdir(os.path.dirname(bin_alpe)) == ["alpe"]
          and os.readlink(bin_alpe) == os.path.join(heim, "alpe", "tools", "alpe"),
          "F1.12: make install mit PREFIX im Home und dem Verweis von 1.0 unter bin/alpe – Abbruch vor jeder Datei, der "
          "Verweis bleibt", out)
    out = make("install", "BUILD=" + bau, "PREFIX=" + lokal, env=dict(env_heim, ALT_ALPE="ueberschreiben"))
    check(out.returncode != 0 and "ALT_ALPE aus der Umgebung gilt nicht" in out.stdout + out.stderr
          and sorted(os.listdir(lokal)) == ["bin"],
          "F1.12: ALT_ALPE=ueberschreiben aus der Umgebung – Abbruch wie ohne", out)
    os.remove(bin_alpe)
    with open(bin_alpe, "w", encoding="utf-8") as handle:
        handle.write("#!/bin/sh\necho eigenes alpe\n")
    out = make("install", "BUILD=" + bau, "PREFIX=" + lokal, env=env_heim)
    check(out.returncode != 0 and "eigene Datei" in out.stdout + out.stderr and sorted(os.listdir(lokal)) == ["bin"]
          and open(bin_alpe, encoding="utf-8").read() == "#!/bin/sh\necho eigenes alpe\n",
          "F1.12: make install mit PREFIX im Home und einer eigenen Datei bin/alpe – Abbruch, die Datei bleibt", out)
    out = make("install", "BUILD=" + bau, "PREFIX=" + lokal, "ALT_ALPE=ueberschreiben", env=env_heim)
    check(out.returncode == 0 and os.readlink(bin_alpe) == "../share/alpe/tools/alpe"
          and os.path.isfile(os.path.join(lokal, "share", "alpe", "tools", "alpe")),
          "F1.12: ALT_ALPE=ueberschreiben auf der Befehlszeile – bin/alpe wird der Verweis von «make install»", out)
    out = make("install", "BUILD=" + bau, "PREFIX=" + lokal, env=env_heim)
    check(out.returncode == 0 and os.readlink(bin_alpe) == "../share/alpe/tools/alpe",
          "F1.12: zweites make install über den eigenen Verweis läuft ohne Schalter durch", out)
    fremd_wurzel = os.path.join(tmp, "wurzel-fremdes-alpe")
    os.makedirs(os.path.join(fremd_wurzel, "usr", "bin"))
    with open(os.path.join(fremd_wurzel, "usr", "bin", "alpe"), "w", encoding="utf-8") as handle:
        handle.write("fremd\n")
    out = make("install", "BUILD=" + bau, "DESTDIR=" + fremd_wurzel, "PREFIX=/usr", env=env_heim)
    check(out.returncode == 0 and os.readlink(os.path.join(fremd_wurzel, "usr", "bin", "alpe")) == "../share/alpe/tools/alpe",
          "F1.12: PREFIX ausserhalb des Home (Paketbau mit DESTDIR) – kein Abbruch", out)

    # Mit anderem PREFIX zeigen die Unit und seit E4.3c (Plan 0.8 Nr. 150 (3)) auch die Shell-Desktop-Datei auf den Baum
    # unter PREFIX (fester Pfad wie ExecStart); Notizblock und alpe-open rufen alpe-dienst aus dem PATH.
    anders = os.path.join(tmp, "wurzel-opt")
    out = make("install", "BUILD=" + bau, "DESTDIR=" + anders, "PREFIX=/opt/alpe", env=env)
    opt = os.path.join(anders, "opt", "alpe")
    check(out.returncode == 0
          and "ExecStart=/opt/alpe/bin/alpe start --session" in open(os.path.join(opt, "lib", "systemd", "user", "alpe.service"), encoding="utf-8").read()
          and "\nExec=/opt/alpe/bin/alpe start\n" in open(os.path.join(opt, "share", "applications", appid + ".desktop"), encoding="utf-8").read(),
          "PREFIX=/opt/alpe: ExecStart und Exec der Desktop-Datei zeigen auf /opt/alpe/bin/alpe start", out)
    check(all(os.path.isfile(os.path.join(usr, "share", "licenses", "alpe-shell", f)) for f in ("LICENSE", "NOTICE")),
          "/usr/share/licenses/alpe-shell/{LICENSE,NOTICE}")
    gpl_paket = os.path.join(usr, "share", "licenses", "alpe-shell", "GPL-3.0-only.txt")
    check(os.path.isfile(gpl_paket) and open(gpl_paket, "rb").read() == open(os.path.join(REPO, "LICENSES", "GPL-3.0-only.txt"), "rb").read(),
          "/usr/share/licenses/alpe-shell/GPL-3.0-only.txt = LICENSES/GPL-3.0-only.txt (go-udev im Dienst, NOTICE)")
    # FTL von golang/freetype: unverändert aus dem Modul (Original in Latin-1, darum Bytevergleich)
    ft_dir = subprocess.run(["go", "list", "-m", "-f", "{{.Dir}}", "github.com/golang/freetype"], cwd=os.path.join(REPO, "core"),
                            capture_output=True, text=True, env=env).stdout.strip()
    ftl_original = open(os.path.join(ft_dir, "licenses", "ftl.txt"), "rb").read() if ft_dir else b""
    ftl_paket = os.path.join(usr, "share", "licenses", "alpe-shell", "FTL.txt")
    check(ftl_original.startswith(b"                    The FreeType Project LICENSE") and os.path.isfile(ftl_paket)
          and open(ftl_paket, "rb").read() == ftl_original,
          "/usr/share/licenses/alpe-shell/FTL.txt = licenses/ftl.txt von golang/freetype, bytegleich")
    # Nachtlauf vom 08.12.2026, 1.2 (Befund vom Mac): die Lizenztexte von highlight (MIT) und ipp (Apache-2.0) im Code des
    # Dienstes unter licenses/alpe-shell/ mit ihrem Pfad im Quellbaum, bytegleich
    for rel in ("core/internal/highlight/COPYING", "core/pkg/ipp/LICENSE"):
        ziel = os.path.join(usr, "share", "licenses", "alpe-shell", rel)
        quelle = os.path.join(REPO, rel)
        check(os.path.isfile(ziel) and os.path.isfile(quelle) and open(ziel, "rb").read() == open(quelle, "rb").read(),
              "/usr/share/licenses/alpe-shell/%s = %s, bytegleich" % (rel, rel))

    # Jede Datei, auf die NOTICE «im Ordner» verweist, steht in der Dateiliste von make install (mit ihrem Pfad im
    # Quellbaum am Ende, bytegleich). Jede Fundstelle mit der wörtlichen Wendung «im Ordner» muss sich auflösen lassen –
    # ein neuer, anders formulierter Fall dieser Wendung fällt so auf. Verweise in anderer Form (etwa «Lizenztext
    # shell/…/Apache-2.0.txt», «OFL-Dateien bei den Schriften», «(plugins/claudeCodeUsage/LICENSE)») erfasst diese
    # Prüfung nicht (T1 der Prüfung zu 1.2, Nachtlauf vom 08.12.2026).
    def notice_im_ordner():
        """[(Fundstelle, [Pfade im Quellbaum])] aus NOTICE; Pfade leer, wenn die Stelle sich nicht auflösen lässt."""
        pfad_notice = os.path.join(REPO, "NOTICE")
        zeilen = open(pfad_notice, encoding="utf-8").read().splitlines() if os.path.isfile(pfad_notice) else []
        bloecke, kopf = [], ""
        for zeile in zeilen:
            einzug = len(zeile) - len(zeile.lstrip(" "))
            if not zeile.strip():
                continue
            if einzug == 0:
                kopf = zeile
            if einzug <= 2 or not bloecke:
                bloecke.append([kopf, zeile.strip()])
            else:
                bloecke[-1][1] += " " + zeile.strip()
        ergebnis = []
        for kopf, text in bloecke:
            for m in re.finditer(r"im Ordner", text):
                vorher = text[:m.start()]
                klammer = vorher[vorher.rfind("(") + 1:] if "(" in vorher else vorher
                kopf_pfad = re.search(r"\(([\w./-]+/)[,)]", kopf)
                erstes = text.split()[0]
                if erstes.endswith("/") and "/" in erstes[:-1]:
                    ordner = erstes
                elif erstes.endswith("/") and kopf_pfad:
                    ordner = kopf_pfad.group(1) + erstes
                elif "/" in erstes and not erstes.endswith("/") and erstes != kopf:
                    ordner = os.path.dirname(erstes) + "/"
                elif re.search(r"\(([\w./-]+/)[,)]", text):
                    ordner = re.search(r"\(([\w./-]+/)[,)]", text).group(1)
                else:
                    ordner = ""
                namen = [w.strip(",;") for w in klammer.split()
                         if re.fullmatch(r"[A-Z]{4,}|[\w.-]+\.(?:md|txt|NOTICE)", w.strip(",;"))]
                pfade = []
                if ordner and "jeweils" in klammer and not namen:
                    # «Lizenztext jeweils im Ordner»: in jedem Unterordner die Lizenztexte (LICENSE*, OFL*, COPYING*)
                    basis = os.path.join(REPO, ordner)
                    for unter in sorted(os.listdir(basis)) if os.path.isdir(basis) else []:
                        texte = sorted(f for f in os.listdir(os.path.join(basis, unter))
                                       if re.match(r"(LICENSE|OFL|COPYING)", f)) if os.path.isdir(os.path.join(basis, unter)) else []
                        pfade += [ordner + unter + "/" + f for f in texte] or [ordner + unter + "/(kein Lizenztext)"]
                elif ordner and namen:
                    pfade = [ordner + n for n in namen]
                ergebnis.append((text[:60], pfade))
        return ergebnis

    installiert = []
    for wurzel_ordner, _, dateien in os.walk(wurzel):
        installiert += [os.path.join(wurzel_ordner, f) for f in dateien]
    fundstellen = notice_im_ordner()
    # check() nimmt als drittes nur die Ausgabe eines Prozesses – Einzelheiten darum in der Meldung selbst
    check(len(fundstellen) >= 5, "NOTICE: Fundstellen «im Ordner» gefunden (%d; Schriften, Klänge, MaterialShapes, "
          "highlight, ipp)%s" % (len(fundstellen), "" if len(fundstellen) >= 5 else " – %s" % fundstellen))
    for stelle, pfade in fundstellen:
        fehlt = []
        for rel in pfade:
            quelle = os.path.join(REPO, rel)
            treffer = [p for p in installiert if p.endswith("/" + rel) and os.path.isfile(quelle)
                       and open(p, "rb").read() == open(quelle, "rb").read()]
            if not treffer:
                fehlt.append(rel)
        check(pfade != [] and fehlt == [],
              "NOTICE «im Ordner» (%s…): jede genannte Datei in der Dateiliste von make install, bytegleich (%d Dateien)%s"
              % (stelle, len(pfade), "" if pfade != [] and fehlt == [] else " – Pfade %s, fehlt %s" % (pfade, fehlt)))
    # Plan 0.8 Nr. 157 (5) (b): unabhängig vom Wortlaut von NOTICE – jede versionierte Datei, deren Name nach Lizenztext
    # aussieht (LICENSE*, LICENCE*, COPYING*, OFL*, *NOTICE*; Gross- und Kleinschreibung gleich; ohne tests/), liegt
    # bytegleich irgendwo in der Dateiliste von make install oder steht in LIZENZ_AUSNAHMEN mit Grund. So fällt ein dritter
    # Fall wie highlight/ipp (Befund vom Mac) auf, auch wenn NOTICE ihn anders nennt.
    LIZENZ_AUSNAHMEN = {
        "lockscreen/org.alpe.desktop/contents/lockscreen/fonts/OFL.txt":
            "derselbe Lizenztext von Alfa Slab One wie shell/Modules/Lock/Alpe/fonts/OFL.txt, nur mit CRLF; make ersetzt ihn "
            "beim Bau des Sperrpakets durch jenen (Makefile: cp -R $(LOCKVIEW)/fonts/.), der im Paket liegt",
    }
    lizenzartig = re.compile(r"(?i)^(licen[cs]e|copying|ofl)|notice")
    ls = subprocess.run(["git", "-C", REPO, "ls-files", "-z"], capture_output=True, text=True)
    versioniert = [p for p in ls.stdout.split("\0") if p] if ls.returncode == 0 else []
    check(ls.returncode == 0 and len(versioniert) > 100, "Nr. 157 (5): versionierte Dateien über git ls-files gelesen (%d)"
          % len(versioniert), ls)
    kandidaten = sorted(p for p in versioniert if not p.startswith("tests/") and lizenzartig.search(os.path.basename(p)))
    inhalte_paket = set()
    for p in installiert:
        if os.path.isfile(p) and not os.path.islink(p):
            with open(p, "rb") as handle:
                inhalte_paket.add(hashlib.sha256(handle.read()).hexdigest())
    nicht_im_paket = []
    for rel in kandidaten:
        try:
            with open(os.path.join(REPO, rel), "rb") as handle:
                im_paket = hashlib.sha256(handle.read()).hexdigest() in inhalte_paket
        except OSError:
            im_paket = False
        if not im_paket and rel not in LIZENZ_AUSNAHMEN:
            nicht_im_paket.append(rel)
    veraltet = sorted(a for a in LIZENZ_AUSNAHMEN if a not in kandidaten)
    # die Ausnahme gilt nur, solange ihr Text (CRLF → LF) bytegleich im Paket liegt
    crlf = "lockscreen/org.alpe.desktop/contents/lockscreen/fonts/OFL.txt"
    try:
        with open(os.path.join(REPO, crlf), "rb") as handle:
            crlf_lf = hashlib.sha256(handle.read().replace(b"\r\n", b"\n")).hexdigest()
    except OSError:
        crlf_lf = ""
    check(crlf_lf in inhalte_paket, "Nr. 157 (5): die Ausnahme %s – ihr Text mit LF statt CRLF liegt bytegleich im Paket" % crlf)
    check(len(kandidaten) >= 10 and nicht_im_paket == [] and veraltet == [],
          "Nr. 157 (5): jede versionierte Datei mit Lizenznamen (%d) liegt bytegleich im Paket oder steht mit Grund in "
          "LIZENZ_AUSNAHMEN (%d)%s" % (len(kandidaten), len(LIZENZ_AUSNAHMEN),
                                        "" if nicht_im_paket == [] and veraltet == [] else
                                        " – nicht im Paket: %s; Ausnahme ohne Datei: %s" % (nicht_im_paket, veraltet)))
    # APACHE-LICENSE-2.0 von sergi/go-diff aus dem Modul-Cache, zum Vergleich mit Archiv und Paket (Plan 0.8 Nr. 145)
    gd_dir = subprocess.run(["go", "list", "-m", "-f", "{{.Dir}}", "github.com/sergi/go-diff"], cwd=os.path.join(REPO, "core"),
                            capture_output=True, text=True, env=env).stdout.strip()
    godiff_original = open(os.path.join(gd_dir, "APACHE-LICENSE-2.0"), "rb").read() if gd_dir else b""
    # Im Repository gibt es kein core/vendor: dann auch keinen Ordner vendor/ unter den Lizenzen (Plan 0.8 Nr. 131)
    check(not os.path.exists(os.path.join(REPO, "core", "vendor"))
          and not os.path.exists(os.path.join(usr, "share", "licenses", "alpe-shell", "vendor")),
          "make install im Repository (ohne core/vendor): kein licenses/alpe-shell/vendor/")
    # Im Repository ohne Modul im Modul-Cache: verständlicher Abbruch statt «cannot stat /licenses/ftl.txt»
    out = make("install", "BUILD=" + bau, "DESTDIR=" + os.path.join(tmp, "wurzel-ohne-cache"), "PREFIX=/usr",
               env=dict(env, GOMODCACHE=os.path.join(tmp, "leerer-modcache-repo"), GOPROXY="off", GOFLAGS="-modcacherw"))
    check(out.returncode != 0 and "Lizenztext von github.com/golang/freetype fehlt" in out.stdout + out.stderr,
          "make install im Repository ohne Modul-Cache bricht mit einer Meldung zum Lizenztext ab", out)
    check(os.access(os.path.join(share, "tools", "alpe"), os.X_OK) and os.access(os.path.join(share, "shell", "scripts", "gtk.sh"), os.X_OK)
          and not os.access(os.path.join(share, "tools", "design.py"), os.X_OK),
          "Dateimodi wie im Repository (tools/alpe und shell/scripts/gtk.sh ausführbar, tools/design.py nicht)")
    # Installiert wird nur, was im Repository liegt (keine Zwischendateien aus dem Arbeitsbaum).
    if shutil.which("git"):
        im_repo = set(subprocess.run(["git", "-C", REPO, "ls-files", "shell"], capture_output=True, text=True).stdout.split())
        installiert = {os.path.relpath(os.path.join(d, f), os.path.join(share)) for d, _, fs in os.walk(os.path.join(share, "shell")) for f in fs}
        check(installiert <= im_repo, "unter /usr/share/alpe/shell nur Dateien aus dem Repository: %s" % sorted(installiert - im_repo)[:5])

    # Nachtlauf E1 2.8: die ganze Dateiliste gegen den Codeblock in Plan 6.1. Jede installierte Datei liegt unter
    # einem Eintrag, jeder Eintrag ist da. Ein Eintrag mit «/» am Ende ist ein Ordner, «{a,b}» steht für mehrere,
    # «…» in den Klammern heisst «weitere Dateien in diesem Ordner erlaubt».
    plan = open(os.path.join(REPO, "docs", "plan", "phase-a-plan.md"), encoding="utf-8").read()
    block = re.search(r"^### 6\.1 .*?^```\n(.*?)^```", plan, re.M | re.S).group(1)
    dateien, ordner, pflicht = set(), set(), set()
    for zeile in block.splitlines():
        if not zeile.startswith("/"):
            continue
        eintrag = zeile.split()[0]
        teile = re.match(r"(.*?)\{(.*?)\}(.*)$", eintrag)
        varianten = [teile.group(1) + v + teile.group(3) for v in teile.group(2).split(",")] if teile else [eintrag]
        for pfad in varianten:
            if pfad.endswith("…") or pfad.endswith("…/"):
                ordner.add(pfad[:pfad.rindex("/") + 1])
            elif pfad.endswith("/"):
                ordner.add(pfad)
                pflicht.add(pfad)
            else:
                dateien.add(pfad)
                pflicht.add(pfad)
    liste = sorted("/" + os.path.relpath(os.path.join(d, f), wurzel) for d, ds, fs in os.walk(wurzel)
                   for f in fs + [x for x in ds if os.path.islink(os.path.join(d, x))])
    ausserhalb = [p for p in liste if p not in dateien and not any(p.startswith(o) for o in ordner)]
    fehlend = [p for p in sorted(pflicht) if (p not in liste) if not p.endswith("/")] \
        + [o for o in sorted(pflicht) if o.endswith("/") and not any(p.startswith(o) for p in liste)]
    check(len(dateien) >= 10 and len(ordner) >= 6 and not ausserhalb and not fehlend,
          "Dateiliste von make install = Plan 6.1 (%d Dateien; ausserhalb von 6.1: %s; fehlt: %s)" % (len(liste), ausserhalb[:5], fehlend))
    # Kein Pfad gehört zugleich dem Paket des Ursprungs (nur gelesen mit pacman -Ql; Ordner wie /usr/share/applications
    # teilen sich alle Pakete und zählen nicht). Es darf während des Umzugs als Rückweg installiert bleiben (Plan 6.2).
    # alpe-namen-ausnahme: umzug-ende
    if shutil.which("pacman") and subprocess.run(["pacman", "-Q", "dux-shell"], capture_output=True).returncode == 0:
        fremd = {z.split(" ", 1)[1] for z in subprocess.run(["pacman", "-Ql", "dux-shell"], capture_output=True, text=True).stdout.splitlines()
                 if " " in z and not z.endswith("/")}
        check(fremd and not fremd & set(liste), "keine Datei zugleich im Paket dux-shell (%d Dateien dort): %s" % (len(fremd), sorted(fremd & set(liste))))
    else:
        print("pacman oder das Paket dux-shell fehlt – Abgleich mit dux-shell übersprungen")
    # alpe-namen-ausnahme: umzug-ende

    if shutil.which("git") and subprocess.run(["git", "-C", REPO, "rev-parse", "--git-dir"], capture_output=True).returncode == 0:
        # Erster Lauf ausdrücklich mit umask 022, der zweite unten mit 002 – sonst bewiese der Vergleich nichts,
        # wenn die Umgebung schon 002 hat.
        alt_umask = os.umask(0o022)
        try:
            out = make("dist", "BUILD=" + bau, env=env)
        finally:
            os.umask(alt_umask)
        # Name = Paketname und Version, ein Ordner gleichen Namens (Plan 0.8 Nr. 132)
        dist_name = "alpe-shell-%s" % brand
        archiv = os.path.join(bau, dist_name + ".tar.gz")
        check(out.returncode == 0 and os.path.isfile(archiv) and not os.path.exists(os.path.join(bau, "alpe-%s.tar.gz" % brand)),
              "make dist: Quellarchiv %s.tar.gz (nicht mehr alpe-%s.tar.gz)" % (dist_name, brand), out)
        if os.path.isfile(archiv):
            with tarfile.open(archiv) as handle:
                namen = handle.getnames()
                check("%s/core/vendor/modules.txt" % dist_name in namen and "%s/shell/shell.qml" % dist_name in namen
                      and "%s/COMMIT" % dist_name in namen and not any("/.git/" in n for n in namen),
                      "Archiv mit vendorten Go-Modulen und Datei COMMIT, ohne .git")
                check(namen and all(n == dist_name or n.startswith(dist_name + "/") for n in namen),
                      "alles im Archiv liegt im Ordner %s/" % dist_name)
                # Plan 0.8 Nr. 161 (8), Nachtlauf vom 13.12.2026, Teil 2.3: CLAUDE.md und docs/plan nicht im Archiv
                # (export-ignore in .gitattributes); die Doku für Nutzer unter docs/ schon.
                regeln_plan = [n for n in namen if n == "%s/CLAUDE.md" % dist_name or n.startswith("%s/docs/plan" % dist_name)]
                check(regeln_plan == [] and "%s/docs/plugins-anpassen.md" % dist_name in namen
                      and "%s/docs/nach-qt-update.md" % dist_name in namen and "%s/.gitattributes" % dist_name in namen,
                      "Archiv ohne CLAUDE.md und docs/plan, mit der Doku für Nutzer: %s" % regeln_plan[:5])
                ftl_name = "%s/core/vendor/github.com/golang/freetype/licenses/ftl.txt" % dist_name
                check(ftl_name in namen and handle.extractfile(ftl_name).read() == ftl_original,
                      "Archiv enthält licenses/ftl.txt von golang/freetype unverändert (go mod vendor legt sie nicht ab)")
                # Plan 0.8 Nr. 145: APACHE-LICENSE-2.0 von sergi/go-diff (go mod vendor übernimmt den Namen nicht)
                godiff_name = "%s/core/vendor/github.com/sergi/go-diff/APACHE-LICENSE-2.0" % dist_name
                check(godiff_name in namen and godiff_original.startswith(b"\n                                 Apache License")
                      and handle.extractfile(godiff_name).read() == godiff_original,
                      "Archiv enthält APACHE-LICENSE-2.0 von sergi/go-diff unverändert aus dem Modul-Cache (Nr. 145)")
                handle.extractall(os.path.join(tmp, "aus"), filter="data")
            # Reproduzierbar: ein zweiter Lauf mit anderer umask ergibt dasselbe Archiv.
            bau_b = os.path.join(tmp, "bau-b")
            alt_umask = os.umask(0o002)
            try:
                out_b = make("dist", "BUILD=" + bau_b, env=env)
            finally:
                os.umask(alt_umask)
            archiv_b = os.path.join(bau_b, os.path.basename(archiv))
            gleich = out_b.returncode == 0 and os.path.isfile(archiv_b) and open(archiv, "rb").read() == open(archiv_b, "rb").read()
            check(gleich, "make dist ist reproduzierbar (zweiter Lauf mit umask 002 bytegleich)", out_b)
            quelle = os.path.join(tmp, "aus", dist_name)
            # Bau aus dem Archiv wie im Paketbau: ohne Netz, mit den vendorten Modulen.
            env_vendor = dict(env, GOFLAGS="-mod=vendor", GOPROXY="off")
            out = make("build", "BUILD=" + os.path.join(tmp, "bau2"), cwd=quelle, env=env_vendor)
            check(out.returncode == 0 and subprocess.run([os.path.join(tmp, "bau2", "alpe-dienst"), "version"], capture_output=True, text=True).stdout.strip()
                  == "alpe-dienst " + brand, "aus dem Archiv ohne Netz gebaut (-mod=vendor, GOPROXY=off), Version stimmt", out)
            # Zwei künstliche Dateien in einem Paketordner des entpackten Archivs (Prüfung zu 2.5): «License.txt» (nicht gross
            # geschrieben) muss ins Paket, «license.go» (Go-Quelltext, gültig, falls neu gebaut wird) nicht.
            kunst = os.path.join(quelle, "core", "vendor", "github.com", "sergi", "go-diff", "diffmatchpatch")
            if os.path.isdir(kunst):
                with open(os.path.join(kunst, "License.txt"), "w", encoding="utf-8") as handle:
                    handle.write("Kuenstlicher Lizenztext (Test)\n")
                with open(os.path.join(kunst, "license.go"), "w", encoding="utf-8") as handle:
                    handle.write("package diffmatchpatch\n")
            # Installation aus dem Archiv wie im Paketbau: FTL aus dem vendor-Baum, ohne Modul-Cache
            wurzel2 = os.path.join(tmp, "wurzel2")
            out = make("install", "BUILD=" + os.path.join(tmp, "bau2"), "DESTDIR=" + wurzel2, "PREFIX=/usr", cwd=quelle,
                       env=dict(env_vendor, GOMODCACHE=os.path.join(tmp, "leerer-modcache")))
            ftl2 = os.path.join(wurzel2, "usr", "share", "licenses", "alpe-shell", "FTL.txt")
            check(out.returncode == 0 and os.path.isfile(ftl2) and open(ftl2, "rb").read() == ftl_original,
                  "make install aus dem Archiv: FTL.txt aus dem vendor-Baum, ohne Modul-Cache und Netz", out)
            # Plan 0.8 Nr. 131, 145: aus core/vendor/<Modul>/ alle Dateien, deren Name mit einem der neun Präfixe von «go mod
            # vendor» beginnt – bewusst ohne Rücksicht auf Gross- und Kleinschreibung (go selbst nimmt in den Elternordnern
            # nur gross geschriebene Namen, aus Paketordnern alle Dateien; cmd/go/internal/modcmd/vendor.go), ohne
            # Go-Quelltext – und die von make dist dazugelegte APACHE-LICENSE-2.0 von go-diff, unverändert nach
            # licenses/alpe-shell/vendor/<Modul>/ – genau diese, bytegleich, und nichts sonst in diesem Ordner.
            praefixe = ("AUTHORS", "CONTRIBUTORS", "COPYLEFT", "COPYING", "COPYRIGHT", "LEGAL", "LICENSE", "NOTICE", "PATENTS")
            vendor_quelle = os.path.join(quelle, "core", "vendor")
            erwartet = {os.path.relpath(os.path.join(d, f), vendor_quelle) for d, _, fs in os.walk(vendor_quelle) for f in fs
                        if f.upper().startswith(praefixe) and not f.endswith(".go")}
            erwartet.add("github.com/sergi/go-diff/APACHE-LICENSE-2.0")
            vendor_paket = os.path.join(wurzel2, "usr", "share", "licenses", "alpe-shell", "vendor")
            da = {os.path.relpath(os.path.join(d, f), vendor_paket) for d, _, fs in os.walk(vendor_paket) for f in fs}
            gleich_inhalt = all(open(os.path.join(vendor_quelle, p), "rb").read() == open(os.path.join(vendor_paket, p), "rb").read()
                                for p in erwartet & da)
            check(len(erwartet) >= 20 and da == erwartet and gleich_inhalt
                  and "github.com/pilebones/go-udev/LICENSE" in da and any(p.startswith("golang.org/x/") for p in da)
                  and all(os.stat(os.path.join(vendor_paket, p)).st_mode & 0o777 == 0o644 for p in da),
                  "make install aus dem Archiv: %d Lizenzdateien der vendorten Module unter licenses/alpe-shell/vendor/<Modul>/, "
                  "bytegleich, 0644 (nur im Paket: %s; fehlt: %s)" % (len(da), sorted(da - erwartet)[:3], sorted(erwartet - da)[:3]), out)
            # Nachtlauf vom 08.12.2026, 1.2: auch aus dem Archiv (wie im Paketbau) die Lizenztexte von highlight und ipp
            core_paket = os.path.join(wurzel2, "usr", "share", "licenses", "alpe-shell", "core")
            core_da = sorted(os.path.relpath(os.path.join(d, f), core_paket) for d, _, fs in os.walk(core_paket) for f in fs)
            check(core_da == ["internal/highlight/COPYING", "pkg/ipp/LICENSE"]
                  and all(open(os.path.join(core_paket, p), "rb").read() == open(os.path.join(quelle, "core", p), "rb").read()
                          and os.stat(os.path.join(core_paket, p)).st_mode & 0o777 == 0o644 for p in core_da),
                  "make install aus dem Archiv: licenses/alpe-shell/core/ genau highlight/COPYING und ipp/LICENSE, bytegleich, "
                  "0644 (da: %s)" % core_da, out)
            # Ausdrücklich die Fälle, die der Entscheid nennt: PATENTS der golang.org/x-Module, AUTHORS von freetype,
            # die Präfixe jenseits von LICENSE/COPYING/NOTICE, und go-diff mit seinem Apache-Text
            neue_praefixe = sorted({p.rsplit("/", 1)[-1].upper().split(".")[0].split("-")[0] for p in da}
                                   - {"LICENSE", "COPYING", "NOTICE", "APACHE"})
            check("github.com/golang/freetype/AUTHORS" in da and any(p.startswith("golang.org/x/") and p.endswith("/PATENTS") for p in da)
                  and {"github.com/sergi/go-diff/LICENSE", "github.com/sergi/go-diff/APACHE-LICENSE-2.0"} <= da
                  and open(os.path.join(vendor_paket, "github.com/sergi/go-diff/APACHE-LICENSE-2.0"), "rb").read() == godiff_original,
                  "make install: auch AUTHORS (freetype), PATENTS (golang.org/x) und APACHE-LICENSE-2.0 von go-diff "
                  "(weitere Präfixe im Paket: %s)" % neue_praefixe)
            # Die zwei künstlichen Dateien von oben: «License.txt» im Paket (Suche ohne Rücksicht auf die Schreibweise),
            # «license.go» nicht (Go-Quelltext)
            kunst_rel = "github.com/sergi/go-diff/diffmatchpatch/"
            check(os.path.isdir(kunst) and kunst_rel + "License.txt" in da and kunst_rel + "license.go" not in da,
                  "make install: «License.txt» im Paketordner kommt mit, «license.go» nicht (-iname, ohne *.go)")
    else:
        print("kein Git-Repository – make dist übersprungen")
        check(not os.environ.get("ALPE_GO_PFLICHT"), "ALPE_GO_PFLICHT: make dist darf nicht übersprungen werden (kein Git-Repository)")
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print("\n%s" % ("alle Prüfungen bestanden" if not failures else "%d FEHLER" % failures))
sys.exit(1 if failures else 0)
