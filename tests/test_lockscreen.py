#!/usr/bin/env python3
"""Alpe: tools/lockscreen.sh – fremde Programme über Variablen (E4.11-0; Nachtlauf vom 27.11.2026, 3.1).

    python3 tests/test_lockscreen.py

Prüft tools/lockscreen.sh in einem Temp-Ordner, nie gegen das laufende System: eigenes HOME und XDG_*, eigenes
XDG_RUNTIME_DIR, ohne Session-Bus und Display. kreadconfig6, kwriteconfig6 und kscreenlocker_greet kommen über
ALPE_KREADCONFIG, ALPE_KWRITECONFIG und ALPE_GREETER als Attrappen, die jeden Aufruf in eine Liste schreiben. Vorne im
PATH liegen Fallen unter den echten Namen (kreadconfig6, kwriteconfig6, kscreenlocker_greet, qdbus6, systemctl, sudo,
pacman, dnf): Erreicht ein Aufruf eine Falle, ist der Test rot. Ohne ALPE_GREETER sucht das Skript den Greeter unter
festen Pfaden; die Läufe, die ihn starten, laufen darum nur, wenn das Skript ALPE_GREETER kennt (sonst rot, ohne Lauf).
Das Verhalten bleibt dasselbe wie vorher (E4.11-0 ändert nur den Weg zu den Programmen).
"""
import os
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
            handle.write("#!/bin/sh\n" + rumpf)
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
    basis.update(HOME=heim, XDG_CONFIG_HOME=heim + "/.config", XDG_DATA_HOME=heim + "/.local/share",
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

    # install ohne Probe: kopiert ins Temp-XDG_DATA_HOME, stellt den Stil einmalig auf hyprlock
    aus, aufrufe = lock("install", ALPE_LOCK_PROBE="0")
    ziel = os.path.join(heim, ".local/share/plasma/shells/org.alpe.desktop")
    check(aus.returncode == 0 and os.path.isdir(ziel)
          and "kwriteconfig6 --file kscreenlockerrc --group Greeter --group LnF --group General --key Style hyprlock" in aufrufe
          and not [a for a in aufrufe if a.startswith("kscreenlocker_greet")],
          "install (ohne Probe): Paket im Temp-HOME, Stil über ALPE_KWRITECONFIG, kein Greeter", [aus.stdout, aufrufe])

    text = open(SKRIPT, encoding="utf-8").read()
    if "ALPE_GREETER" not in text:
        check(False, "lockscreen.sh kennt ALPE_GREETER nicht – Läufe mit dem Greeter nicht gestartet (sonst liefe der echte)")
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
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print("\n%s" % ("alle Prüfungen bestanden" if not failures else "%d FEHLER" % failures))
sys.exit(1 if failures else 0)
