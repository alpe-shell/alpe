#!/usr/bin/env python3
"""Alpe: tools/entfernen.sh – fremde Programme über Variablen (E4.15-0; Nachtlauf vom 27.11.2026, 3.1).

    python3 tests/test_entfernen.py

Prüft eine Kopie von tools/entfernen.sh in einem Temp-Ordner (das Skript entfernt mit --alles auch seinen eigenen
Baum; die Kopie liegt darum allein unter <tmp>/baum/tools, ohne .git und bootstrap.sh), nie gegen das laufende
System: eigenes HOME und XDG_*, eigenes XDG_RUNTIME_DIR, ohne Session-Bus und Display. systemctl, kwriteconfig6,
qdbus6, pacman, rpm und sudo kommen über ALPE_SYSTEMCTL, ALPE_KWRITECONFIG, ALPE_QDBUS, ALPE_PACMAN, ALPE_RPM und
ALPE_SUDO als Attrappen, die jeden Aufruf in eine Liste schreiben. Vorne im PATH liegen Fallen unter den echten Namen
(dazu dnf, kreadconfig6, loginctl): Erreicht ein Aufruf eine Falle, ist der Test rot. E4.15-0 änderte nur den Weg zu
den Programmen. E4.15a (Plan 6.6): alpe.service früh nur «disable», «stop» als letzter Aufruf, beides nur, wenn
LoadState «loaded» ist; Rückgabewert 0. E4.15b (Nachtlauf vom 28.11.2026, 3.4): Pakete werden nur gezeigt (pacman -Rs
--print), nie entfernt – kein sudo, kein -Rns, auch nicht mit --alles --ja; die exec-once-Zeile aus 1.0 nennt das
Skript nur, wenn es sie gibt. Der Lauf mit --alles --ja kommt zuletzt und legt nicht fest, was mit ~/.config/alpe
geschieht (E4.15c).

E4.8a (Plan 0.8 Nr. 57): Die Sicherungen von fastfetch.py (config.json*.vor-alpe) und install.sh
(~/.local/bin/alpe.vorher) werden zurückkopiert, nicht verschoben – sie bleiben bytegleich liegen; mit --check ändert
sich nichts.
"""
import hashlib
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
    # systemctl: «show -p LoadState --value alpe.service» gibt $ATTRAPPE_LOADSTATE aus (Vorgabe loaded)
    antwort_systemctl = ('case "$*" in *"show -p LoadState --value alpe.service"*) '
                         'echo "${ATTRAPPE_LOADSTATE-loaded}" ;; esac\n')
    for name in ("systemctl", "kwriteconfig6", "qdbus6", "pacman", "rpm", "sudo"):
        skript(os.path.join(stubs, name), 'echo "%s $*" >> "%s"\n%sexit 0\n'
               % (name, liste, {"pacman": antwort_pacman, "systemctl": antwort_systemctl}.get(name, "")))
    abfrage = "systemctl --user show -p LoadState --value alpe.service"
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

    # E4.8a: Sicherungen von fastfetch.py und install.sh im Temp-HOME
    def schreiben(pfad, inhalt):
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        with open(pfad, "w", encoding="utf-8") as handle:
            handle.write(inhalt)

    def summe(pfad):
        return hashlib.sha256(open(pfad, "rb").read()).hexdigest()

    ff = os.path.join(heim, ".config", "fastfetch")
    schreiben(os.path.join(ff, "config.jsonc"), '{"logo": "alpe"}\n')
    schreiben(os.path.join(ff, "config.jsonc.vor-alpe"), '{"logo": "eigenes"}\n')
    schreiben(os.path.join(ff, "config.jsonc.vor-alpe-20261101-120000"), '{"logo": "zweite"}\n')
    bin_ordner = os.path.join(heim, ".local", "bin")
    schreiben(os.path.join(bin_ordner, "alpe.vorher"), "#!/bin/sh\necho eigenes alpe\n")
    os.chmod(os.path.join(bin_ordner, "alpe.vorher"), 0o755)
    os.symlink(skript_kopie, os.path.join(bin_ordner, "alpe"))
    sicherungen = [os.path.join(ff, "config.jsonc.vor-alpe"), os.path.join(ff, "config.jsonc.vor-alpe-20261101-120000"),
                   os.path.join(bin_ordner, "alpe.vorher")]
    summen_vorher = {p: summe(p) for p in sicherungen}

    # --check: nichts verändert, auch keine Sicherung
    aus, aufrufe = entfernen("--check", XDG_CURRENT_DESKTOP="KDE")
    check(aus.returncode == 0 and os.path.islink(os.path.join(bin_ordner, "alpe"))
          and open(os.path.join(ff, "config.jsonc")).read() == '{"logo": "alpe"}\n'
          and {p: summe(p) for p in sicherungen} == summen_vorher,
          "--check: fastfetch und ~/.local/bin/alpe unverändert, Sicherungen bytegleich", aus.stdout)

    # KDE, ohne --alles: LockOnStart über ALPE_KWRITECONFIG, KWin über ALPE_QDBUS, daemon-reload über ALPE_SYSTEMCTL
    aus, aufrufe = entfernen("--ja", XDG_CURRENT_DESKTOP="KDE")
    check(all(os.path.isfile(p) for p in sicherungen) and {p: summe(p) for p in sicherungen} == summen_vorher,
          "E4.8a: alle Sicherungen liegen noch und sind bytegleich (zurückkopiert statt verschoben)",
          [p for p in sicherungen if not os.path.isfile(p)])
    check(open(os.path.join(ff, "config.jsonc")).read() == '{"logo": "eigenes"}\n' and "zurück: fastfetch/config.jsonc" in aus.stdout,
          "E4.8a: fastfetch aus config.jsonc.vor-alpe zurück", aus.stdout)
    alpe_jetzt = os.path.join(bin_ordner, "alpe")
    check(not os.path.islink(alpe_jetzt) and open(alpe_jetzt).read() == "#!/bin/sh\necho eigenes alpe\n"
          and os.access(alpe_jetzt, os.X_OK) and "alpe.vorher bleibt liegen" in aus.stdout,
          "E4.8a: ~/.local/bin/alpe aus alpe.vorher zurück (ausführbar), Verweis weg, Meldung", aus.stdout)
    # E4.15a: «disable» früh, «stop» als allerletzter Aufruf (Programme aus dem Starter liegen in der Kontrollgruppe
    # von alpe.service, auch das Terminal mit diesem Skript)
    check(aus.returncode == 0 and aufrufe == [abfrage, "systemctl --user disable alpe.service",
                                              "kwriteconfig6 --file kscreenlockerrc --group Daemon --key LockOnStart --delete",
                                              "qdbus6 org.kde.KWin /KWin reconfigure",
                                              "systemctl --user daemon-reload",
                                              "systemctl --user stop alpe.service"],
          "KDE: alpe.service ausgeschaltet, kwriteconfig6, qdbus6 und systemctl über die Variablen, angehalten erst am Schluss",
          [aus.returncode, aufrufe, aus.stdout])
    check("alpe.service ausgeschaltet" in aus.stdout and aus.stdout.rstrip().endswith("schliesst sich dabei)."),
          "KDE: Meldungen «ausgeschaltet» und, als letzte Zeile, das Anhalten", aus.stdout[-400:])
    check(not os.path.exists(os.path.join(heim, ".local/share/alpe")) and os.path.isdir(os.path.join(heim, ".config/alpe")),
          "KDE: Dateien von Alpe im Temp-HOME weg, ~/.config/alpe bleibt (wie vorher)")

    # Hyprland: alpe.service aus (E4.15a, Plan 6.6), keine Unit von 1.0 angehalten
    aus, aufrufe = entfernen("--ja")
    check(aus.returncode == 0 and aufrufe == [abfrage, "systemctl --user disable alpe.service", "systemctl --user daemon-reload",
                                              "systemctl --user stop alpe.service"],
          "Hyprland: alpe.service ausgeschaltet, daemon-reload, angehalten als Letztes, sonst kein Aufruf von systemctl", aufrufe)

    # Scheitert «disable» (Unit da, jeder andere Aufruf rc 1), sagt das Skript es und endet trotzdem mit 0
    skript(os.path.join(tmp, "systemctl-scheitert"), 'echo "systemctl $*" >> "%s"\n%sexit 1\n'
           % (liste, 'case "$*" in *"show -p LoadState"*) echo loaded; exit 0 ;; esac\n'))
    aus, aufrufe = entfernen("--ja", ALPE_SYSTEMCTL=os.path.join(tmp, "systemctl-scheitert"))
    check(aus.returncode == 0 and "alpe.service nicht ausgeschaltet" in aus.stdout and "alpe.service ausgeschaltet (" not in aus.stdout,
          "disable scheitert: Meldung «nicht ausgeschaltet», Rückgabewert 0", [aus.returncode, aus.stdout[-400:]])

    # Ohne alpe.service (Einrichtung aus 1.0, LoadState not-found): Meldung, weder disable noch stop, Rückgabewert 0
    aus, aufrufe = entfernen("--ja", ATTRAPPE_LOADSTATE="not-found")
    check(aus.returncode == 0 and aufrufe == [abfrage, "systemctl --user daemon-reload"]
          and "alpe.service gibt es hier nicht" in aus.stdout and "jetzt angehalten" not in aus.stdout
          and "alpe.service ausgeschaltet" not in aus.stdout and "nicht ausgeschaltet" not in aus.stdout,
          "ohne alpe.service: Meldung, kein disable, kein stop, rc 0", [aus.returncode, aufrufe, aus.stdout[-400:]])

    # --alles --check: Pakete über ALPE_PACMAN abfragen und nur zeigen, kein sudo
    aus, aufrufe = entfernen("--alles", "--check")
    check(aus.returncode == 0 and aufrufe == [abfrage, "pacman -Q kitty", "pacman -Q fastfetch", "pacman -Rs --print kitty fastfetch"]
          and "kitty-1.0" in aus.stdout and "Probelauf – nichts verändert." in aus.stdout,
          "--alles --check: pacman über ALPE_PACMAN, Liste gezeigt, nichts entfernt, kein sudo", [aufrufe, aus.stdout])
    check("würde: %s --user daemon-reload" % basis["ALPE_SYSTEMCTL"] in aus.stdout,
          "--check nennt den Befehl mit dem Programm aus der Variablen")
    check(os.path.isfile(skript_kopie), "--alles --check: der eigene Baum bleibt")

    # Ohne pacman: rpm über ALPE_RPM, Hinweis auf dnf (Text wie vorher)
    aus, aufrufe = entfernen("--alles", "--check", ALPE_PACMAN=os.path.join(tmp, "gibt-es-nicht"))
    check(aus.returncode == 0 and aufrufe == [abfrage, "rpm -q kitty", "rpm -q fastfetch"]
          and "zum Entfernen: sudo dnf remove kitty fastfetch" in aus.stdout,
          "ohne pacman: rpm über ALPE_RPM, Hinweis auf dnf", [aufrufe, aus.stdout])

    check("würde: %s --user disable alpe.service" % basis["ALPE_SYSTEMCTL"] in aus.stdout
          and aus.stdout.rstrip().endswith("würde: %s --user stop alpe.service" % basis["ALPE_SYSTEMCTL"])
          and "alpe.service ausgeschaltet" not in aus.stdout and "jetzt angehalten" not in aus.stdout,
          "--check: disable und (als Letztes) stop nur als «würde» genannt, keine Meldungen", aus.stdout[-400:])

    # KDE mit den Unterskripten im Temp-Baum (kde-sitzung.sh, lockscreen.sh, titelleisten.py, kuerzel.py samt
    # shell/scripts/alpe-kwin.py): Sie erben die Variablen; kein Aufruf erreicht ein echtes Programm. busctl kommt über
    # ALPE_BUSCTL, kreadconfig6 über ALPE_KREADCONFIG, kwin_wayland nie (ALPE_KWIN_VERSION).
    baum2 = os.path.join(tmp, "baum2")
    os.makedirs(os.path.join(baum2, "tools"))
    os.makedirs(os.path.join(baum2, "shell", "scripts"))
    for name in ("entfernen.sh", "kde-sitzung.sh", "lockscreen.sh", "titelleisten.py", "kuerzel.py"):
        shutil.copy2(os.path.join(REPO, "tools", name), os.path.join(baum2, "tools", name))
    shutil.copy2(os.path.join(REPO, "shell", "scripts", "alpe-kwin.py"), os.path.join(baum2, "shell", "scripts", "alpe-kwin.py"))
    for name in ("busctl", "kreadconfig6"):
        skript(os.path.join(stubs, name), 'echo "%s $*" >> "%s"\nexit 0\n' % (name, liste))
    for name in ("busctl", "kwin_wayland", "kwin_x11", "gdbus", "dbus-send", "kscreenlocker_greet", "plasmashell"):
        skript(os.path.join(fallen, name), 'echo "FALLE %s $*" >> "%s"\nexit 1\n' % (name, liste))
    if os.path.exists(liste):
        os.remove(liste)
    aus = subprocess.run(["bash", os.path.join(baum2, "tools", "entfernen.sh"), "--ja"], capture_output=True, text=True,
                         timeout=120, stdin=subprocess.DEVNULL,
                         env=dict(basis, XDG_CURRENT_DESKTOP="KDE", ALPE_BUSCTL=os.path.join(stubs, "busctl"),
                                  ALPE_KREADCONFIG=os.path.join(stubs, "kreadconfig6"), ALPE_KWIN_VERSION="6.8.0",
                                  ALPE_GREETER=os.path.join(tmp, "kein-greeter")))
    aufrufe = open(liste, encoding="utf-8").read().splitlines() if os.path.exists(liste) else []
    check(not [a for a in aufrufe if a.startswith("FALLE ")],
          "KDE mit Unterskripten: kein Aufruf erreicht ein echtes Programm", [a for a in aufrufe if a.startswith("FALLE ")])
    check(aus.returncode == 0 and "kwriteconfig6 --file plasmashellrc --group Shell --key ShellPackage --delete" in aufrufe
          and "systemctl --user unmask plasma-plasmashell.service" in aufrufe
          and "systemctl --user disable alpe.service" in aufrufe and aufrufe[-1] == "systemctl --user stop alpe.service",
          "KDE mit Unterskripten: lockscreen.sh use kde, kde-sitzung.sh aus und alpe.service aus über die Attrappen",
          [aus.returncode, aufrufe[:20], aus.stdout[-800:]])
    # titelleisten.py «an» findet im Temp-HOME keine Regel und schreibt nichts; kuerzel.py fragt kglobalaccel ab
    check(any(a.startswith("busctl --user") for a in aufrufe),
          "KDE mit Unterskripten: kuerzel.py lief bis zu busctl (Attrappe über ALPE_BUSCTL)", aufrufe[:30])
    check(os.path.isfile(os.path.join(baum2, "tools", "entfernen.sh")), "KDE mit Unterskripten: der Temp-Baum bleibt (ohne --alles)")

    # E4.15b: die Zeile zu exec-once nur, wenn es sie in der eigenen hyprland.conf gibt (Hyprland, ohne --check)
    aus, aufrufe = entfernen("--ja")
    check("exec-once" not in aus.stdout, "Hyprland ohne hyprland.conf: keine Meldung zu exec-once", aus.stdout[-400:])
    # alpe-namen-ausnahme: umzug-ende – Zeile einer Einrichtung aus 1.0
    schreiben(os.path.join(heim, ".config", "hypr", "hyprland.conf"), "exec-once = dms run\n")
    aus, aufrufe = entfernen("--ja")
    check("die Zeile «exec-once = dms run» in der eigenen hyprland.conf bleibt" in aus.stdout,
          "Hyprland mit der Zeile aus 1.0: Meldung, dass sie bleibt", aus.stdout[-400:])
    # alpe-namen-ausnahme: umzug-ende

    # E4.15b: --alles --ja ohne --check (zuletzt; was mit ~/.config/alpe geschieht, legt der Test nicht fest – E4.15c).
    # Die Merkliste vorher neu schreiben, falls ein früherer Lauf sie verbraucht hat.
    schreiben(os.path.join(heim, ".config/alpe/pakete"), "kitty\nfastfetch\n")
    aus, aufrufe = entfernen("--alles", "--ja")
    check(aus.returncode == 0 and [a for a in aufrufe if a.startswith(("pacman", "sudo"))]
          == ["pacman -Q kitty", "pacman -Q fastfetch", "pacman -Rs --print kitty fastfetch"],
          "--alles --ja: Pakete nur abgefragt und gezeigt – kein sudo, kein pacman -Rns", [aus.returncode, aufrufe])
    check("Alpe entfernt keine Pakete. Zum Entfernen selbst: sudo pacman -Rns kitty fastfetch" in aus.stdout,
          "--alles --ja: nennt den Befehl zum Entfernen, ohne ihn auszuführen", aus.stdout[-600:])
    check(os.path.isfile(skript_kopie), "--alles --ja: der Temp-Baum (ohne .git und bootstrap.sh) bleibt")

    # Statisch: keine Paketentfernung im Skript (ausser im Text einer Meldung), kein sudo als Befehl
    zeilen = open(QUELLE, encoding="utf-8").read().splitlines()
    roh = [z for z in zeilen if (re.search(r"\bsudo\b", z) or "-Rns" in z or "$SUDO" in z or "ALPE_SUDO" in z)
           and "say " not in z and not z.lstrip().startswith("#")]
    check(not roh, "keine Paketentfernung und kein sudo als Befehl (nur in Meldungen)", roh)
    roh = [z for z in zeilen if re.search(r"(^|[\s;&|(])(systemctl|kwriteconfig6|qdbus6|pacman|rpm) ", z)
           and "say " not in z and not z.lstrip().startswith("#")]
    check(not roh, "systemctl, kwriteconfig6, qdbus6, pacman, rpm nur über die Variablen (ausser in Meldungen)", roh)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print("\n%s" % ("alle Prüfungen bestanden" if not failures else "%d FEHLER" % failures))
sys.exit(1 if failures else 0)
