#!/usr/bin/env python3
"""Alpe: tools/lockscreen.sh – fremde Programme über Variablen (E4.11-0), Sicherung des Layouts (E4.8c, E4.8c-2).

    python3 tests/test_lockscreen.py

Prüft tools/lockscreen.sh in einem Temp-Ordner, nie gegen das laufende System: eigenes HOME und XDG_*, eigenes
XDG_RUNTIME_DIR, ohne Session-Bus und Display. kreadconfig6, kwriteconfig6 und kscreenlocker_greet kommen über
ALPE_KREADCONFIG, ALPE_KWRITECONFIG und ALPE_GREETER als Attrappen, die jeden Aufruf in eine Liste schreiben. Vorne im
PATH liegen Fallen unter den echten Namen (kreadconfig6, kwriteconfig6, kscreenlocker_greet, qdbus6, systemctl, sudo,
pacman, dnf): Erreicht ein Aufruf eine Falle, ist der Test rot. Ohne ALPE_GREETER sucht das Skript den Greeter unter
festen Pfaden (dort hilft keine Falle); die Läufe, die ihn starten, laufen darum nur, wenn greeter() im Zweig für
ALPE_GREETER vor der Suche mit «return 1» endet (statische Prüfung, auch ohne echten Greeter trennscharf; sonst rot,
ohne Lauf). Das Verhalten bleibt dasselbe wie vorher (E4.11-0 ändert nur den Weg zu den Programmen).

E4.8c (Plan 0.8 Nr. 57): «hyprlock DATEI» legt layout.vorher.json nur an, wenn es sie noch nicht gibt (auch nicht als
Verweis); ein zweiter Aufruf lässt sie bytegleich und sagt das. E4.8c-2 (Nr. 149 (4)): sie liegt unter
~/.local/state/alpe; eine am alten Ort ~/.cache/alpe wird beim ersten Lauf kopiert (nie verschoben); ein abweichendes
Layout kommt in layout.vorher-<Zeitstempel>.json. (Die Wartungsseite leert ~/.cache/alpe weiter ganz – die alte Sicherung
dort ist bis zur ersten Übernahme ungeschützt, offen, nicht Teil dieses Tests.)

E4.11 (Plan 0.8 Nr. 86, Variante A): «install» kopiert nichts mehr nach ~/.local/share/plasma/shells; das Sperrpaket
kommt aus XDG_DATA_DIRS (hier ein Temp-Baum als «/usr/share»), ohne es brechen «install» und «use alpe» ab. Eine
Nutzerkopie wird genannt (mit oder ohne Marke), nie angefasst; eine eigene ~/.config/alpe/hyprlock.conf wird nur genannt.
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKRIPT = os.path.join(REPO, "tools", "lockscreen.sh")
failures = 0


def check(cond, msg, extra=None):
    global failures
    print(("ok    " if cond else "FEHLER ") + msg)
    if not cond and extra is not None:
        print("       " + str(extra)[-1500:])
    failures += 0 if cond else 1


tmp = tempfile.mkdtemp(prefix="alpe-test-lockscreen-")
try:
    heim = os.path.join(tmp, "heim")
    lauf = os.path.join(heim, "run")
    for d in (".config", ".local/share", ".local/state", ".cache"):
        os.makedirs(os.path.join(heim, d))
    os.makedirs(lauf, mode=0o700)
    liste = os.path.join(tmp, "aufrufe.txt")
    stubs = os.path.join(tmp, "stubs")
    fallen = os.path.join(tmp, "fallen")
    os.makedirs(stubs)
    os.makedirs(fallen)

    def skript(pfad, rumpf):
        with open(pfad, "w", encoding="utf-8") as handle:
            handle.write("#!/bin/bash\n" + rumpf)
        os.chmod(pfad, 0o755)

    # kreadconfig6: ShellPackage aus $ATTRAPPE_SHELL, Layout aus $ATTRAPPE_LAYOUT, sonst leer
    lesen = ('case "$*" in\n'
             '*"--key ShellPackage"*) printf "%s" "${ATTRAPPE_SHELL:-}" ;;\n'
             '*"--key Layout"*) printf "%s" "${ATTRAPPE_LAYOUT:-}" ;;\n'
             'esac\n')
    for name, rumpf in (("kreadconfig6", lesen), ("kwriteconfig6", ""), ("kscreenlocker_greet", "")):
        skript(os.path.join(stubs, name), 'echo "%s $*" >> "%s"\n%sexit 0\n' % (name, liste, rumpf))
    for name in ("kreadconfig6", "kwriteconfig6", "kscreenlocker_greet", "qdbus6", "systemctl", "sudo", "pacman", "dnf"):
        skript(os.path.join(fallen, name), 'echo "FALLE %s $*" >> "%s"\nexit 1\n' % (name, liste))

    basis = {k: v for k, v in os.environ.items() if k not in ("DBUS_SESSION_BUS_ADDRESS", "WAYLAND_DISPLAY", "DISPLAY",
                                                              "ALPE_SHELL_DIR", "ALPE_GREETER", "ALPE_KREADCONFIG",
                                                              "ALPE_KWRITECONFIG", "ALPE_LOCK_PROBE")}
    # E4.11: ein Temp-Baum als «/usr/share» über XDG_DATA_DIRS – nie das Sperrpaket des Rechners
    sys_share = os.path.join(tmp, "sys", "share")
    os.makedirs(sys_share)
    basis.update(HOME=heim, XDG_CONFIG_HOME=heim + "/.config", XDG_DATA_HOME=heim + "/.local/share",
                 XDG_DATA_DIRS=os.path.join(tmp, "leer") + ":" + sys_share,
                 XDG_STATE_HOME=heim + "/.local/state", XDG_CACHE_HOME=heim + "/.cache", XDG_RUNTIME_DIR=lauf,
                 PATH=fallen + ":" + os.environ.get("PATH", ""),
                 ALPE_KREADCONFIG=os.path.join(stubs, "kreadconfig6"),
                 ALPE_KWRITECONFIG=os.path.join(stubs, "kwriteconfig6"),
                 ALPE_GREETER=os.path.join(stubs, "kscreenlocker_greet"))

    def lock(*args, **extra):
        if os.path.exists(liste):
            os.remove(liste)
        aus = subprocess.run(["bash", SKRIPT, *args], capture_output=True, text=True, env=dict(basis, **extra), timeout=60)
        aufrufe = open(liste, encoding="utf-8").read().splitlines() if os.path.exists(liste) else []
        check(not [a for a in aufrufe if a.startswith("FALLE ")],
              "lockscreen.sh %s: kein Aufruf erreicht ein echtes Programm" % " ".join(args), aufrufe)
        return aus, aufrufe

    shell_lesen = "kreadconfig6 --file plasmashellrc --group Shell --key ShellPackage"
    stil_lesen = "kreadconfig6 --file kscreenlockerrc --group Greeter --group LnF --group General --key Style"

    aus, aufrufe = lock("status")
    check(aus.returncode == 0 and shell_lesen in aufrufe and stil_lesen in aufrufe
          and "Shell-Paket für den Sperrbildschirm: <Vorgabe: org.kde.plasma.desktop>" in aus.stdout,
          "status liest plasmashellrc und kscreenlockerrc über ALPE_KREADCONFIG", [aufrufe, aus.stdout])

    aus, aufrufe = lock("use", "kde")
    check(aus.returncode == 0 and aufrufe == ["kwriteconfig6 --file plasmashellrc --group Shell --key ShellPackage --delete"],
          "use kde: Eintrag über ALPE_KWRITECONFIG gelöscht", aufrufe)

    aus, aufrufe = lock("vorlage")
    check(aufrufe == ["kwriteconfig6 --file kscreenlockerrc --group Greeter --group LnF --group General --key Layout --delete"],
          "vorlage: eigenes Layout über ALPE_KWRITECONFIG gelöscht", aufrufe)

    # E4.11 (Plan 0.8 Nr. 86, Variante A): install kopiert nichts ins Home; ohne Systempaket Abbruch, nichts eingeschaltet
    nutzer_shells = os.path.join(heim, ".local/share/plasma/shells")
    aus, aufrufe = lock("install", ALPE_LOCK_PROBE="0")
    check(aus.returncode == 1 and "Sperrpaket von Alpe ist nicht installiert" in aus.stdout
          and not os.path.exists(nutzer_shells) and not [a for a in aufrufe if a.startswith("kwriteconfig6")],
          "E4.11: install ohne Systempaket: Abbruch mit Meldung, nichts kopiert, nichts geschrieben", [aus.stdout, aufrufe])
    aus, aufrufe = lock("use", "alpe")
    check(aus.returncode == 1 and "nicht installiert" in aus.stdout and not [a for a in aufrufe if "ShellPackage org.alpe" in a],
          "E4.11: use alpe ohne Systempaket: Abbruch, nichts eingeschaltet", [aus.stdout, aufrufe])
    system_paket = os.path.join(sys_share, "plasma", "shells", "org.alpe.desktop")
    os.makedirs(os.path.join(system_paket, "contents", "lockscreen"))
    open(os.path.join(system_paket, "alpe-sperrpaket"), "w").write("Alpe\n")
    # install ohne Probe: das Systempaket aus XDG_DATA_DIRS, nichts im Home, Stil einmalig auf hyprlock
    aus, aufrufe = lock("install", ALPE_LOCK_PROBE="0")
    check(aus.returncode == 0 and "Alpe-Design: " + system_paket in aus.stdout and not os.path.exists(nutzer_shells)
          and "kwriteconfig6 --file kscreenlockerrc --group Greeter --group LnF --group General --key Style hyprlock" in aufrufe
          and not [a for a in aufrufe if a.startswith("kscreenlocker_greet")],
          "E4.11: install (ohne Probe): Systempaket gefunden, nichts nach ~/.local/share/plasma/shells, Stil über "
          "ALPE_KWRITECONFIG, kein Greeter", [aus.stdout, aufrufe])
    aus, aufrufe = lock("status")
    check(aus.returncode == 0 and "Alpe-Design installiert: " + system_paket in aus.stdout and "Nutzerkopie" not in aus.stdout,
          "E4.11: status nennt das Systempaket", aus.stdout)
    # Eine Nutzerkopie (aus 1.0, ohne Marke) verdeckt das Paket: genannt, nie angefasst
    kopie = os.path.join(nutzer_shells, "org.alpe.desktop")
    shutil.rmtree(nutzer_shells, ignore_errors=True)   # (nur gegen einen alten Stand, der dorthin kopierte)
    os.makedirs(os.path.join(kopie, "contents"))
    open(os.path.join(kopie, "metadata.json"), "w").write("{}\n")
    aus, aufrufe = lock("install", ALPE_LOCK_PROBE="0")
    check(aus.returncode == 0 and "Nutzerkopie " + kopie + " ohne Marke" in aus.stdout
          and sorted(os.listdir(kopie)) == ["contents", "metadata.json"] and "Alpe-Design: " + kopie in aus.stdout,
          "E4.11: eine Nutzerkopie ohne Marke wird genannt (sie verdeckt das Paket) und bleibt unverändert", aus.stdout)
    open(os.path.join(kopie, "alpe-sperrpaket"), "w").write("Alpe\n")
    aus, aufrufe = lock("status")
    check("Nutzerkopie " + kopie + " (von «make sperrpaket»: Weg ohne Paket oder Entwicklung)" in aus.stdout,
          "E4.11: eine Nutzerkopie mit Marke heisst «von make sperrpaket»", aus.stdout)
    shutil.rmtree(nutzer_shells)
    # Eine eigene ~/.config/alpe/hyprlock.conf (1.0) liest der KDE-Sperrbildschirm nicht mehr – nur genannt
    eigene = os.path.join(heim, ".config", "alpe", "hyprlock.conf")
    os.makedirs(os.path.dirname(eigene), exist_ok=True)
    open(eigene, "w").write("# eigene\n")
    aus, aufrufe = lock("status")
    check(eigene + " wird nicht mehr gelesen" in aus.stdout and "Layout: Vorlage " + os.path.join(REPO, "lockscreen", "hyprlock.conf") in aus.stdout,
          "E4.11: eigene hyprlock.conf genannt, als Vorlage gilt die neutrale im Baum", aus.stdout)
    os.remove(eigene)

    text = open(SKRIPT, encoding="utf-8").read()
    # Statisch: greeter() endet im Zweig für ALPE_GREETER mit «return 1», bevor es die festen Pfade durchsucht
    rumpf = re.search(r"^greeter\(\) \{\n(.*?)^\}", text, re.S | re.M)
    zweig = re.search(r'if \[ -n "\$\{ALPE_GREETER:-\}" \]; then\n(.*?)\n\s*fi\n', rumpf.group(1), re.S) if rumpf else None
    sicher = bool(zweig and re.search(r"^\s*return 1\s*$", zweig.group(1), re.M)
                  and rumpf.group(1).index(zweig.group(0)) < rumpf.group(1).index("for candidate"))
    check(sicher, "greeter(): mit ALPE_GREETER «return 1» vor der Suche unter den festen Pfaden",
          rumpf.group(0) if rumpf else "greeter() nicht gefunden")
    # Statisch: kreadconfig6/kwriteconfig6 nur über die Variablen (ausser in Meldungen und Kommentaren)
    roh = [z for z in text.splitlines() if re.search(r"(^|[\s;&|($])k(read|write)config6 ", z)
           and "say " not in z and not z.lstrip().startswith("#")]
    check(not roh, "kreadconfig6/kwriteconfig6 nur über ALPE_KREADCONFIG/ALPE_KWRITECONFIG", roh)
    if not sicher:
        check(False, "Läufe mit dem Greeter nicht gestartet (ohne sicheren Zweig liefe womöglich der echte)")
    else:
        aus, aufrufe = lock("use", "alpe")
        check(aus.returncode == 0 and "kscreenlocker_greet --testing --shell org.alpe.desktop" in aufrufe
              and aufrufe[-1] == "kwriteconfig6 --file plasmashellrc --group Shell --key ShellPackage org.alpe.desktop",
              "use alpe: Probe über ALPE_GREETER, danach eingeschaltet", [aus.stdout, aufrufe])

        aus, aufrufe = lock("show", "1")
        check(aus.returncode == 0 and aufrufe == ["kscreenlocker_greet --testing --shell org.alpe.desktop"],
              "show: Ansicht über ALPE_GREETER", aufrufe)

        aus, aufrufe = lock("show", "1", ALPE_GREETER=os.path.join(tmp, "gibt-es-nicht"))
        check(aus.returncode == 2 and "kscreenlocker_greet nicht gefunden" in aus.stdout and aufrufe == [],
              "show mit ALPE_GREETER auf eine fehlende Datei: Meldung, rc 2, keine Suche unter den festen Pfaden",
              [aus.returncode, aus.stdout, aufrufe])

    # Ohne die Variablen nimmt das Skript die echten Namen aus dem PATH – hier die Fallen (Verhalten wie vorher)
    ohne = {k: v for k, v in basis.items() if k not in ("ALPE_KREADCONFIG", "ALPE_KWRITECONFIG")}
    if os.path.exists(liste):
        os.remove(liste)
    aus = subprocess.run(["bash", SKRIPT, "use", "kde"], capture_output=True, text=True, env=ohne, timeout=60)
    aufrufe = open(liste, encoding="utf-8").read().splitlines() if os.path.exists(liste) else []
    check(aufrufe == ["FALLE kwriteconfig6 --file plasmashellrc --group Shell --key ShellPackage --delete"],
          "ohne ALPE_KWRITECONFIG: kwriteconfig6 aus dem PATH wie vorher (hier die Falle)", aufrufe)

    # E4.11, Nachbesserung 1: die Erkennung in AlpeLockTab.qml (sh -c) findet das Paket wie Plasma – Nutzerkopie unter
    # XDG_DATA_HOME, dann jeder Eintrag von XDG_DATA_DIRS (getrennt erst nach dem Zusammensetzen in einer Variablen;
    # «${A}:${B}» ungetrennt verschmolz XDG_DATA_HOME mit dem ersten Eintrag)
    qml = open(os.path.join(REPO, "shell", "Modules", "Settings", "AlpeLockTab.qml"), encoding="utf-8").read()
    erkennung = next((m.group(1) for m in re.finditer(r'command: \["sh", "-c", \'(.*?)\'\]', qml) if "echo alpe=" in m.group(1)), None)
    check(erkennung is not None, "AlpeLockTab.qml: Befehl der Erkennung gefunden")
    if erkennung is not None:
        qh = os.path.join(tmp, "qml-heim")
        q_sys = os.path.join(tmp, "qml-sys")

        def paket(wurzel):
            pfad = os.path.join(wurzel, "plasma", "shells", "org.alpe.desktop", "contents", "lockscreen")
            os.makedirs(pfad, exist_ok=True)
            open(os.path.join(pfad, "LockScreen.qml"), "w").write("// Attrappe\n")

        def erkannt(**umgebung):
            env = {k: v for k, v in basis.items() if k not in ("XDG_DATA_HOME", "XDG_DATA_DIRS")}
            env.update(HOME=qh, PATH=stubs + ":" + basis["PATH"], **umgebung)
            aus = subprocess.run(["sh", "-c", erkennung], capture_output=True, text=True, env=env, timeout=30)
            return [z for z in aus.stdout.splitlines() if z.startswith("alpe=")]

        os.makedirs(qh)
        paket(os.path.join(qh, ".local", "share"))
        check(erkannt(XDG_DATA_DIRS=os.path.join(tmp, "leer") + ":" + os.path.join(tmp, "leer2")) == ["alpe=1"],
              "E4.11 N1: AlpeLockTab erkennt die Nutzerkopie unter ~/.local/share (XDG_DATA_HOME nicht gesetzt)")
        shutil.rmtree(os.path.join(qh, ".local"))
        paket(q_sys)
        check(erkannt(XDG_DATA_HOME=os.path.join(qh, "d"), XDG_DATA_DIRS=q_sys) == ["alpe=1"],
              "E4.11 N1: AlpeLockTab erkennt das Systempaket bei XDG_DATA_DIRS mit einem Eintrag")
        check(erkannt(XDG_DATA_HOME=os.path.join(qh, "d"), XDG_DATA_DIRS=os.path.join(tmp, "leer") + ":" + q_sys) == ["alpe=1"],
              "E4.11 N1: AlpeLockTab erkennt das Systempaket im zweiten Eintrag von XDG_DATA_DIRS")
        check(erkannt(XDG_DATA_HOME=os.path.join(qh, "d"), XDG_DATA_DIRS=os.path.join(tmp, "leer")) == ["alpe=0"],
              "E4.11 N1: AlpeLockTab ohne Paket: alpe=0")
        # XDG_DATA_DIRS nicht gesetzt: /usr/local/share und /usr/share (nur gelesen; erwartet wie auf diesem Rechner)
        da = any(os.path.isfile(os.path.join(d, "plasma", "shells", "org.alpe.desktop", "contents", "lockscreen", "LockScreen.qml"))
                 for d in ("/usr/local/share", "/usr/share"))
        check(erkannt(XDG_DATA_HOME=os.path.join(qh, "d")) == ["alpe=%d" % da],
              "E4.11 N1: AlpeLockTab ohne XDG_DATA_DIRS sucht unter /usr/local/share und /usr/share")

    # E4.8c: layout.vorher.json nur anlegen, wenn es sie nicht gibt. E4.8c-2 (Plan 0.8 Nr. 149 (4)): unter
    # ~/.local/state/alpe; weicht das Layout von allen Sicherungen ab, eine neue Datei mit Zeitstempel
    beispiel = os.path.join(REPO, "tests", "data", "hyprlock-beispiel.conf")
    sicher = os.path.join(heim, ".local", "state", "alpe")
    gesichert = os.path.join(sicher, "layout.vorher.json")
    cache_alt = os.path.join(heim, ".cache", "alpe", "layout.vorher.json")

    def summe(pfad):
        # fehlt die Datei: None (die Prüfung wird rot), kein Abbruch
        return hashlib.sha256(open(pfad, "rb").read()).hexdigest() if os.path.isfile(pfad) else None

    def zeitstempel():
        return sorted(f for f in os.listdir(sicher) if re.match(r"layout\.vorher-\d{8}-\d{6}(-\d+)?\.json$", f)) \
            if os.path.isdir(sicher) else []

    def inhalt(pfad):
        return open(pfad, encoding="utf-8").read() if os.path.isfile(pfad) else None

    aus, aufrufe = lock("hyprlock", beispiel)
    check(aus.returncode == 0 and not os.path.exists(gesichert) and "gesichert" not in aus.stdout,
          "hyprlock ohne bisheriges Layout: keine Sicherung", [aus.stdout, aufrufe])
    layout_schreiben = [a for a in aufrufe if a.startswith("kwriteconfig6 --file kscreenlockerrc --group Greeter --group LnF "
                                                           "--group General --key Layout {")]
    # (das Layout ist mehrzeiliges JSON; die Liste hat darum mehr Zeilen als Aufrufe)
    check(len(layout_schreiben) == 1
          and "kwriteconfig6 --file kscreenlockerrc --group Greeter --group LnF --group General --key Style hyprlock" in aufrufe,
          "hyprlock: Layout und Stil über ALPE_KWRITECONFIG geschrieben", aufrufe)

    aus, aufrufe = lock("hyprlock", beispiel, ATTRAPPE_LAYOUT='{"erstes": 1}')
    check(aus.returncode == 0 and inhalt(gesichert) == '{"erstes": 1}\n' and not os.path.exists(cache_alt)
          and "bisheriges Layout gesichert" in aus.stdout and zeitstempel() == [],
          "E4.8c-2: hyprlock mit bisherigem Layout: Sicherung unter ~/.local/state/alpe, nichts im Cache", [aus.stdout, aufrufe])
    vorher_summe = summe(gesichert)

    aus, aufrufe = lock("hyprlock", beispiel, ATTRAPPE_LAYOUT='{"zweites": 2}')
    staempel = zeitstempel()
    check(aus.returncode == 0 and summe(gesichert) == vorher_summe and "bleibt, wie sie ist" in aus.stdout
          and "bisheriges Layout gesichert" not in aus.stdout,
          "zweites hyprlock: Sicherung bytegleich, Meldung «bleibt»", [aus.stdout, aufrufe])
    check(len(staempel) == 1 and inhalt(os.path.join(sicher, staempel[0])) == '{"zweites": 2}\n'
          and "zusätzlich gesichert" in aus.stdout,
          "E4.8c-2: abweichendes Layout zusätzlich in layout.vorher-<Zeitstempel>.json gesichert", [aus.stdout, staempel])
    check(len([a for a in aufrufe if "--key Layout {" in a]) == 1, "zweites hyprlock: neues Layout trotzdem übernommen", aufrufe)
    for layout in ('{"zweites": 2}', '{"erstes": 1}'):
        aus, aufrufe = lock("hyprlock", beispiel, ATTRAPPE_LAYOUT=layout)
        check(zeitstempel() == staempel and "zusätzlich gesichert" not in aus.stdout and summe(gesichert) == vorher_summe,
              "E4.8c-2: Layout %s gleicht einer Sicherung: keine neue Datei, bestehende bytegleich" % layout,
              [aus.stdout, zeitstempel()])

    # Sicherung als Verweis: nicht durch den Verweis schreiben; das abweichende Layout kommt in eine neue Datei
    ziel = os.path.join(tmp, "fremd.json")
    with open(ziel, "w", encoding="utf-8") as handle:
        handle.write("fremd\n")
    if os.path.lexists(gesichert):   # (gegen einen alten Stand fehlt sie hier)
        os.remove(gesichert)
    os.makedirs(sicher, exist_ok=True)
    os.symlink(ziel, gesichert)
    aus, aufrufe = lock("hyprlock", beispiel, ATTRAPPE_LAYOUT='{"drittes": 3}')
    check(os.path.islink(gesichert) and inhalt(ziel) == "fremd\n" and "bleibt, wie sie ist" in aus.stdout
          and len(zeitstempel()) == 2,
          "Sicherung als Verweis: nicht durch den Verweis geschrieben, Meldung «bleibt», neue Datei mit Zeitstempel",
          [aus.stdout, inhalt(ziel), zeitstempel()])
    os.remove(gesichert)
    os.symlink(os.path.join(tmp, "gibt-es-nicht.json"), gesichert)
    aus, aufrufe = lock("hyprlock", beispiel, ATTRAPPE_LAYOUT='{"viertes": 4}')
    check(os.path.islink(gesichert) and not os.path.exists(os.path.join(tmp, "gibt-es-nicht.json"))
          and "bleibt, wie sie ist" in aus.stdout and len(zeitstempel()) == 3,
          "verwaister Verweis als Sicherung: kein Ziel angelegt", [aus.stdout, zeitstempel()])

    # E4.8c-2: eine Sicherung am alten Ort ~/.cache/alpe wird beim ersten Lauf kopiert (nie verschoben); danach nicht mehr
    shutil.rmtree(sicher, ignore_errors=True)
    os.makedirs(os.path.dirname(cache_alt), exist_ok=True)
    with open(cache_alt, "w", encoding="utf-8") as handle:
        handle.write('{"alt": 0}\n')
    cache_summe = summe(cache_alt)
    aus, aufrufe = lock("hyprlock", beispiel, ATTRAPPE_LAYOUT='{"fünftes": 5}')
    check(inhalt(gesichert) == '{"alt": 0}\n' and summe(cache_alt) == cache_summe and "vom alten Ort übernommen" in aus.stdout
          and len(zeitstempel()) == 1,
          "E4.8c-2: Sicherung aus ~/.cache/alpe nach ~/.local/state/alpe kopiert, das Original bleibt bytegleich; das "
          "abweichende Layout kommt in eine Datei mit Zeitstempel", [aus.stdout, inhalt(gesichert), zeitstempel()])
    with open(cache_alt, "w", encoding="utf-8") as handle:
        handle.write('{"alt": 9}\n')
    aus, aufrufe = lock("hyprlock", beispiel, ATTRAPPE_LAYOUT='{"fünftes": 5}')
    check(inhalt(gesichert) == '{"alt": 0}\n' and "vom alten Ort übernommen" not in aus.stdout and len(zeitstempel()) == 1,
          "E4.8c-2: zweiter Lauf kopiert den alten Ort nicht noch einmal", [aus.stdout, inhalt(gesichert)])

    # E4.8c-3 (Auflage zu E4.8c-2): entsteht eine nötige Sicherung nicht (~/.local/state/alpe schreibgeschützt), Abbruch
    # mit rc 1 vor dem Schreiben des Layouts – in allen drei Fällen (Zeitstempel, erste Sicherung, Übernahme aus dem Cache)
    def ohne_schreibrecht(**extra):
        os.chmod(sicher, 0o555)
        try:
            return lock("hyprlock", beispiel, **extra)
        finally:
            os.chmod(sicher, 0o755)

    def layout_geschrieben(aufrufe):
        return [a for a in aufrufe if "--key Layout {" in a or "--key Style" in a]

    aus, aufrufe = ohne_schreibrecht(ATTRAPPE_LAYOUT='{"sechstes": 6}')
    check(aus.returncode == 1 and "jetziges Layout nicht gesichert" in aus.stdout and not layout_geschrieben(aufrufe)
          and len(zeitstempel()) == 1,
          "E4.8c-3: Sicherung mit Zeitstempel scheitert: Abbruch, Layout nicht überschrieben", [aus.stdout, aufrufe])
    os.remove(gesichert)
    aus, aufrufe = ohne_schreibrecht(ATTRAPPE_LAYOUT='{"siebtes": 7}')
    check(aus.returncode == 1 and "nicht" in aus.stdout and not layout_geschrieben(aufrufe) and not os.path.exists(gesichert),
          "E4.8c-3: erste Sicherung (bzw. Übernahme aus dem Cache) scheitert: Abbruch, Layout nicht überschrieben",
          [aus.stdout, aufrufe])
    os.remove(cache_alt)
    aus, aufrufe = ohne_schreibrecht(ATTRAPPE_LAYOUT='{"achtes": 8}')
    check(aus.returncode == 1 and "bisheriges Layout nicht gesichert" in aus.stdout and not layout_geschrieben(aufrufe),
          "E4.8c-3: erste Sicherung scheitert: Abbruch, Layout nicht überschrieben", [aus.stdout, aufrufe])
    aus, aufrufe = lock("hyprlock", beispiel, ATTRAPPE_LAYOUT='{"achtes": 8}')
    check(aus.returncode == 0 and inhalt(gesichert) == '{"achtes": 8}\n' and len(layout_geschrieben(aufrufe)) == 2,
          "E4.8c-3: mit Schreibrecht wieder wie bisher", [aus.stdout, aufrufe])
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print("\n%s" % ("alle Prüfungen bestanden" if not failures else "%d FEHLER" % failures))
sys.exit(1 if failures else 0)
