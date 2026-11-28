#!/usr/bin/env python3
"""Alpe: tools/entfernen.sh – fremde Programme über Variablen (E4.15-0; Nachtlauf vom 27.11.2026, 3.1).

    python3 tests/test_entfernen.py

Prüft eine Kopie von tools/entfernen.sh in einem Temp-Ordner (das Skript entfernt mit --alles auch seinen eigenen
Baum; die Kopie liegt darum allein unter <tmp>/baum/tools, ohne .git und bootstrap.sh), nie gegen das laufende
System: eigenes HOME und XDG_*, eigenes XDG_RUNTIME_DIR, ohne Session-Bus und Display. systemctl, kwriteconfig6,
qdbus6, pacman, rpm und sudo kommen über ALPE_SYSTEMCTL, ALPE_KWRITECONFIG, ALPE_QDBUS, ALPE_PACMAN, ALPE_RPM und
ALPE_SUDO als Attrappen, die jeden Aufruf in eine Liste schreiben. Vorne im PATH liegen Fallen unter den echten Namen
(dazu dnf, kreadconfig6, loginctl): Erreicht ein Aufruf eine Falle, ist der Test rot. Mit --alles läuft es nur mit
--check (Pakete werden dabei abgefragt, nicht entfernt). Das Verhalten bleibt dasselbe wie vorher (E4.15-0 ändert nur
den Weg zu den Programmen); den Aufruf von sudo prüft der Test nur am Text, weil er an /dev/tty hängt.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUELLE = os.path.join(REPO, "tools", "entfernen.sh")
failures = 0


def check(cond, msg, extra=None):
    global failures
    print(("ok    " if cond else "FEHLER ") + msg)
    if not cond and extra is not None:
        print("       " + str(extra)[-1500:])
    failures += 0 if cond else 1


tmp = tempfile.mkdtemp(prefix="alpe-test-entfernen-")
try:
    heim = os.path.join(tmp, "heim")
    lauf = os.path.join(heim, "run")
    for d in (".config/alpe", ".local/share/alpe", ".local/state", ".cache"):
        os.makedirs(os.path.join(heim, d))
    os.makedirs(lauf, mode=0o700)
    with open(os.path.join(heim, ".config/alpe/pakete"), "w", encoding="utf-8") as handle:
        handle.write("kitty\nfastfetch\n")
    baum = os.path.join(tmp, "baum")
    os.makedirs(os.path.join(baum, "tools"))
    skript_kopie = os.path.join(baum, "tools", "entfernen.sh")
    shutil.copy2(QUELLE, skript_kopie)
    liste = os.path.join(tmp, "aufrufe.txt")
    stubs = os.path.join(tmp, "stubs")
    fallen = os.path.join(tmp, "fallen")
    os.makedirs(stubs)
    os.makedirs(fallen)

    def skript(pfad, rumpf):
        with open(pfad, "w", encoding="utf-8") as handle:
            handle.write("#!/bin/sh\n" + rumpf)
        os.chmod(pfad, 0o755)

    # pacman: «-Q PAKET» = installiert, «-Rs --print …» nennt die Pakete; rpm: «-q PAKET» = installiert
    antwort_pacman = 'case "$1" in -Rs) shift 2; for p in "$@"; do echo "$p-1.0"; done ;; esac\n'
    for name in ("systemctl", "kwriteconfig6", "qdbus6", "pacman", "rpm", "sudo"):
        skript(os.path.join(stubs, name), 'echo "%s $*" >> "%s"\n%sexit 0\n'
               % (name, liste, antwort_pacman if name == "pacman" else ""))
    for name in ("systemctl", "kwriteconfig6", "qdbus6", "pacman", "rpm", "sudo", "dnf", "kreadconfig6", "loginctl"):
        skript(os.path.join(fallen, name), 'echo "FALLE %s $*" >> "%s"\nexit 1\n' % (name, liste))

    basis = {k: v for k, v in os.environ.items()
             if k not in ("DBUS_SESSION_BUS_ADDRESS", "WAYLAND_DISPLAY", "DISPLAY", "ALPE_SHELL_DIR", "XDG_CURRENT_DESKTOP")
             and not k.startswith("ALPE_")}
    basis.update(HOME=heim, XDG_CONFIG_HOME=heim + "/.config", XDG_DATA_HOME=heim + "/.local/share",
                 XDG_STATE_HOME=heim + "/.local/state", XDG_CACHE_HOME=heim + "/.cache", XDG_RUNTIME_DIR=lauf,
                 PATH=fallen + ":" + os.environ.get("PATH", ""))
    for name, variable in (("systemctl", "ALPE_SYSTEMCTL"), ("kwriteconfig6", "ALPE_KWRITECONFIG"), ("qdbus6", "ALPE_QDBUS"),
                           ("pacman", "ALPE_PACMAN"), ("rpm", "ALPE_RPM"), ("sudo", "ALPE_SUDO")):
        basis[variable] = os.path.join(stubs, name)

    def entfernen(*args, **extra):
        if os.path.exists(liste):
            os.remove(liste)
        aus = subprocess.run(["bash", skript_kopie, *args], capture_output=True, text=True, env=dict(basis, **extra),
                             timeout=60, stdin=subprocess.DEVNULL)
        aufrufe = open(liste, encoding="utf-8").read().splitlines() if os.path.exists(liste) else []
        check(not [a for a in aufrufe if a.startswith("FALLE ")],
              "entfernen.sh %s: kein Aufruf erreicht ein echtes Programm" % " ".join(args), aufrufe)
        return aus, aufrufe

    # KDE, ohne --alles: LockOnStart über ALPE_KWRITECONFIG, KWin über ALPE_QDBUS, daemon-reload über ALPE_SYSTEMCTL
    aus, aufrufe = entfernen("--ja", XDG_CURRENT_DESKTOP="KDE")
    check(aus.returncode == 0 and aufrufe == ["kwriteconfig6 --file kscreenlockerrc --group Daemon --key LockOnStart --delete",
                                              "qdbus6 org.kde.KWin /KWin reconfigure",
                                              "systemctl --user daemon-reload"],
          "KDE: kwriteconfig6, qdbus6 und systemctl über die Variablen, in dieser Reihenfolge", [aus.returncode, aufrufe, aus.stdout])
    check(not os.path.exists(os.path.join(heim, ".local/share/alpe")) and os.path.isdir(os.path.join(heim, ".config/alpe")),
          "KDE: Dateien von Alpe im Temp-HOME weg, ~/.config/alpe bleibt (wie vorher)")

    # Hyprland: die Shell über ALPE_SYSTEMCTL anhalten
    aus, aufrufe = entfernen("--ja")
    check(aus.returncode == 0 and len(aufrufe) == 2 and aufrufe[0].startswith("systemctl --user stop ")
          and aufrufe[1] == "systemctl --user daemon-reload",
          "Hyprland: Shell anhalten und daemon-reload über ALPE_SYSTEMCTL", aufrufe)

    # --alles --check: Pakete über ALPE_PACMAN abfragen und nur zeigen, kein sudo
    aus, aufrufe = entfernen("--alles", "--check")
    check(aus.returncode == 0 and aufrufe == ["pacman -Q kitty", "pacman -Q fastfetch", "pacman -Rs --print kitty fastfetch"]
          and "kitty-1.0" in aus.stdout and "Probelauf – nichts verändert." in aus.stdout,
          "--alles --check: pacman über ALPE_PACMAN, Liste gezeigt, nichts entfernt, kein sudo", [aufrufe, aus.stdout])
    check("würde: %s --user daemon-reload" % basis["ALPE_SYSTEMCTL"] in aus.stdout,
          "--check nennt den Befehl mit dem Programm aus der Variablen")
    check(os.path.isfile(skript_kopie), "--alles --check: der eigene Baum bleibt")

    # Ohne pacman: rpm über ALPE_RPM, Hinweis auf dnf (Text wie vorher)
    aus, aufrufe = entfernen("--alles", "--check", ALPE_PACMAN=os.path.join(tmp, "gibt-es-nicht"))
    check(aus.returncode == 0 and aufrufe == ["rpm -q kitty", "rpm -q fastfetch"]
          and "zum Entfernen: sudo dnf remove kitty fastfetch" in aus.stdout,
          "ohne pacman: rpm über ALPE_RPM, Hinweis auf dnf", [aufrufe, aus.stdout])

    # sudo nur über ALPE_SUDO (am Text; der Aufruf liest von /dev/tty)
    zeilen = open(QUELLE, encoding="utf-8").read().splitlines()
    roh = [z for z in zeilen if re.search(r"\bsudo\b", z) and "$SUDO" not in z and "say " not in z
           and not z.lstrip().startswith("#") and "ALPE_SUDO" not in z]
    check('"$SUDO" "$PACMAN" -Rns' in "\n".join(zeilen) and not roh,
          "sudo nur über ALPE_SUDO (ausser in Meldungen)", roh)
    roh = [z for z in zeilen if re.search(r"(^|[\s;&|(])(systemctl|kwriteconfig6|qdbus6|pacman|rpm) ", z)
           and "say " not in z and not z.lstrip().startswith("#")]
    check(not roh, "systemctl, kwriteconfig6, qdbus6, pacman, rpm nur über die Variablen (ausser in Meldungen)", roh)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print("\n%s" % ("alle Prüfungen bestanden" if not failures else "%d FEHLER" % failures))
sys.exit(1 if failures else 0)
