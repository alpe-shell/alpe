#!/usr/bin/env python3
"""Alpe: tools/einrichten.sh – «alpe einrichten» (E4.13; Plan 6.1 «Per Benutzer», Auftrag vom 02.12.2026, 1.3).

    python3 tests/test_einrichten.py

Prüft das Skript im Repository (es ruft die Werkzeuge neben sich auf) gegen ein Temp-HOME, nie gegen das laufende
System: eigenes HOME und XDG_*, eigenes XDG_RUNTIME_DIR, ohne Session-Bus und Display. systemctl, kreadconfig6,
kwriteconfig6, busctl, systemd-run und der Dienst kommen über ALPE_SYSTEMCTL, ALPE_KREADCONFIG, ALPE_KWRITECONFIG,
ALPE_BUSCTL, ALPE_SYSTEMD_RUN und ALPE_DIENST als Attrappen, die jeden Aufruf in eine Liste schreiben. Vorne im PATH
liegen Fallen unter den echten Namen (dazu protonvpn-app, damit der Schritt «Proton VPN» auf jedem Rechner gleich
läuft; aufgerufen wird es nie): Erreicht ein Aufruf eine Falle, ist der Test rot.

Geprüft: mit Einstellungen von 1.0 und ohne ~/.config/alpe/settings.json Abbruch vor allem anderen (Haken wie «alpe
start»); --check schreibt nichts; unter Hyprland Plugins eingeschaltet und alpe.service über «alpe-dienst systemd
enable»; unter KDE Sperrbildschirm (ohne Paket übersprungen), Titelleisten einmal, «alpe kde ein», keine Kopie ins
Home; entwicklung.conf bleibt unberührt; vollständige Hilfe.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKRIPT = os.path.join(REPO, "tools", "einrichten.sh")
STUB = os.path.join(REPO, "tests", "data", "kwinstub")
failures = 0


def check(cond, msg, extra=None):
    global failures
    print(("ok    " if cond else "FEHLER ") + msg)
    if not cond and extra is not None:
        print("       " + str(extra)[-1500:])
    failures += 0 if cond else 1


def dateien(wurzel):
    return sorted(os.path.relpath(os.path.join(d, f), wurzel) for d, _, fs in os.walk(wurzel) for f in fs)


tmp = tempfile.mkdtemp(prefix="alpe-test-einrichten-")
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

    antwort_systemctl = ('case "$*" in\n'
                         '*"is-enabled plasma-plasmashell.service"*) echo enabled ;;\n'
                         '*"is-active --quiet alpe.service"*) exit "${ATTRAPPE_AKTIV:-3}" ;;\n'
                         '*is-enabled*) exit 1 ;;\n'
                         'esac\n')
    for name, rumpf in (("systemctl", antwort_systemctl), ("kreadconfig6", ""), ("kwriteconfig6", ""),
                        ("alpe-dienst", ""), ("systemd-run", "")):
        skript(os.path.join(stubs, name), 'echo "%s $*" >> "%s"\n%sexit 0\n' % (name, liste, rumpf))
    for name in ("systemctl", "systemd-run", "journalctl", "loginctl", "busctl", "qdbus6", "kwriteconfig6", "kreadconfig6",
                 "pacman", "paru", "dnf", "rpm", "sudo", "pkexec", "hyprctl", "plasmashell", "protonvpn-app",
                 "alpe-dienst", "kscreenlocker_greet"):
        skript(os.path.join(fallen, name), 'echo "FALLE %s $*" >> "%s"\nexit 1\n' % (name, liste))

    basis = {k: v for k, v in os.environ.items()
             if k not in ("DBUS_SESSION_BUS_ADDRESS", "WAYLAND_DISPLAY", "DISPLAY", "ALPE_SHELL_DIR", "XDG_CURRENT_DESKTOP")
             and not k.startswith("ALPE_")}
    basis.update(HOME=heim, XDG_CONFIG_HOME=heim + "/.config", XDG_DATA_HOME=heim + "/.local/share",
                 XDG_STATE_HOME=heim + "/.local/state", XDG_CACHE_HOME=heim + "/.cache", XDG_RUNTIME_DIR=lauf,
                 XDG_DATA_DIRS=os.path.join(tmp, "sys"), PATH=fallen + ":" + os.environ.get("PATH", ""),
                 ALPE_SYSTEMCTL=os.path.join(stubs, "systemctl"), ALPE_KREADCONFIG=os.path.join(stubs, "kreadconfig6"),
                 ALPE_KWRITECONFIG=os.path.join(STUB, "kwriteconfig6"), ALPE_BUSCTL=os.path.join(STUB, "busctl"),
                 ALPE_KWIN_VERSION="6.8.3", ALPE_SYSTEMD_RUN=os.path.join(stubs, "systemd-run"),
                 ALPE_DIENST=os.path.join(stubs, "alpe-dienst"), ALPE_GREETER=os.path.join(tmp, "kein-greeter"))
    konf = os.path.join(heim, ".config")

    def einrichten(*args, **extra):
        if os.path.exists(liste):
            os.remove(liste)
        aus = subprocess.run(["bash", SKRIPT, *args], capture_output=True, text=True, env=dict(basis, **extra), timeout=120,
                             stdin=subprocess.DEVNULL, start_new_session=True)
        aufrufe = open(liste, encoding="utf-8").read().splitlines() if os.path.exists(liste) else []
        check(not [a for a in aufrufe if a.startswith("FALLE ")],
              "einrichten.sh %s: kein Aufruf erreicht ein echtes Programm" % " ".join(args), aufrufe)
        return aus, [a.replace(basis["ALPE_SYSTEMCTL"], "systemctl") for a in aufrufe]

    # Haken (Auflage 1.3): Einstellungen von 1.0 ohne ~/.config/alpe/settings.json – Abbruch vor allem anderen
    # alpe-namen-ausnahme: umzug-ende – Einstellungen von 1.0 im Temp-HOME
    alt = os.path.join(konf, "dms", "settings.json")
    # alpe-namen-ausnahme: umzug-ende
    os.makedirs(os.path.dirname(alt))
    open(alt, "w").write("{}\n")
    vorher = dateien(heim)
    aus, aufrufe = einrichten()
    check(aus.returncode == 1 and "zuerst «alpe umzug»" in aus.stdout and aufrufe == [] and dateien(heim) == vorher,
          "E4.13: mit Einstellungen von 1.0 und ohne ~/.config/alpe/settings.json Abbruch vor allem anderen (kein enable)",
          [aus.stdout, aufrufe])
    os.remove(alt)

    # --check: nichts geschrieben, kein enable
    aus, aufrufe = einrichten("--check")
    check(aus.returncode == 0 and dateien(heim) == [] and not [a for a in aufrufe if " enable" in a or " mask " in a]
          and "würde: alpe-dienst systemd enable" in aus.stdout,
          "E4.13: --check unter Hyprland schreibt nichts und schaltet nichts ein", [aus.stdout, aufrufe, dateien(heim)])

    # Hyprland: Plugins eingeschaltet, alpe.service über «alpe-dienst systemd enable», keine Kopie ins Home
    entwicklung = os.path.join(konf, "systemd", "user", "alpe.service.d", "entwicklung.conf")
    os.makedirs(os.path.dirname(entwicklung))
    open(entwicklung, "w").write("# entwicklung\n")
    aus, aufrufe = einrichten()
    neu = [f for f in dateien(heim) if f != os.path.relpath(entwicklung, heim)]
    check(aus.returncode == 0 and "alpe-dienst systemd enable" in aufrufe and os.path.isfile(os.path.join(konf, "alpe", "plugin_settings.json"))
          # ~/.config/alpe, dazu die Kopfleiste von Proton VPN (kopfleiste.py schreibt gtk-3.0/gtk-4.0)
          and all(f.startswith((".config/alpe/", ".config/gtk-3.0/", ".config/gtk-4.0/")) for f in neu)
          and not [a for a in aufrufe if " start " in a or " restart" in a],
          "E4.13: Hyprland: Plugins eingeschaltet, alpe-dienst systemd enable, nur ~/.config/alpe (und die Kopfleiste von "
          "Proton VPN) beschrieben, nichts gestartet",
          [aus.stdout[-800:], aufrufe, neu])
    check(open(entwicklung).read() == "# entwicklung\n", "E4.13: entwicklung.conf bleibt unberührt")
    check(os.path.isfile(os.path.join(konf, "alpe", "kopfleiste-eingerichtet")) and "== Proton VPN" in aus.stdout,
          "E4.13: Proton VPN einmal eingerichtet (Marke)", aus.stdout[-600:])
    aus, aufrufe = einrichten()
    check(aus.returncode == 0 and "== Proton VPN" not in aus.stdout, "E4.13: zweiter Lauf: Proton VPN nicht noch einmal", aus.stdout)

    # KDE: Sperrbildschirm ohne Paket übersprungen, Titelleisten einmal, «alpe kde ein» (mask, enable), Kürzel als Hinweis
    open(os.path.join(konf, "alpe", "settings.json"), "w").write("{}\n")
    aus, aufrufe = einrichten(XDG_CURRENT_DESKTOP="KDE")
    check(aus.returncode == 0 and "Sperrbildschirm übersprungen" in aus.stdout
          and "systemctl --user mask plasma-plasmashell.service" in aufrufe and "systemctl --user enable alpe.service" in aufrufe
          and "alpe kuerzel vorgaben" in aus.stdout and not os.path.exists(os.path.join(heim, ".local", "share", "plasma"))
          and os.path.isfile(os.path.join(konf, "alpe", "titelleisten-eingerichtet-2"))
          and not [a for a in aufrufe if " start " in a or " restart" in a],
          "E4.13: KDE: Sperrbildschirm ohne Paket übersprungen, Titelleisten einmal, alpe kde ein, nichts gestartet, keine "
          "Kopie des Sperrpakets ins Home", [aus.stdout[-1200:], aufrufe])
    # Auflage zu E4.13: zweiter KDE-Lauf – Titelleisten nicht noch einmal (Marke bleibt unverändert); --check unter KDE
    # schreibt nichts
    marke_t = os.path.join(konf, "alpe", "titelleisten-eingerichtet-2")
    zeit_t = os.stat(marke_t).st_mtime_ns
    aus, aufrufe = einrichten(XDG_CURRENT_DESKTOP="KDE")
    check(aus.returncode == 0 and os.stat(marke_t).st_mtime_ns == zeit_t and "== Titelleisten" in aus.stdout,
          "E4.13: zweiter KDE-Lauf: Titelleisten nicht noch einmal ausgeschaltet (Marke unverändert)", aus.stdout[-600:])
    vorher_kde = {f: os.stat(os.path.join(heim, f)).st_mtime_ns for f in dateien(heim)}
    aus, aufrufe = einrichten("--check", XDG_CURRENT_DESKTOP="KDE")
    nachher_kde = {f: os.stat(os.path.join(heim, f)).st_mtime_ns for f in dateien(heim)}
    check(aus.returncode == 0 and nachher_kde == vorher_kde
          and not [a for a in aufrufe if " mask " in a or " enable " in a or a.startswith("kwriteconfig")],
          "E4.13: --check unter KDE schreibt nichts und schaltet nichts ein",
          [aus.stdout[-600:], aufrufe, sorted(set(nachher_kde.items()) ^ set(vorher_kde.items()))])
    # ohne systemd-Start von Plasma bricht «kde ein» ab – einrichten meldet es und endet mit 1
    skript(os.path.join(stubs, "kreadconfig-false"), 'echo "kreadconfig6 $*" >> "%s"\necho false\n' % liste)
    aus, aufrufe = einrichten(XDG_CURRENT_DESKTOP="KDE", ALPE_KREADCONFIG=os.path.join(stubs, "kreadconfig-false"))
    check(aus.returncode == 1 and "alpe.service nicht eingeschaltet" in aus.stdout
          and "systemctl --user enable alpe.service" not in aufrufe,
          "E4.13: scheitert «alpe kde ein» (systemdBoot=false), meldet einrichten das und endet mit 1", [aus.stdout[-600:], aufrufe])

    # Hilfe: der ganze Kopf bis zur ersten Zeile ohne «#»
    kopf = []
    for zeile in open(SKRIPT, encoding="utf-8").read().splitlines()[1:]:
        if not zeile.startswith("#"):
            break
        kopf.append(re.sub(r"^# ?", "", zeile))
    aus, aufrufe = einrichten("--unbekannt")
    check(aus.returncode == 2 and aus.stdout.splitlines() == kopf and aufrufe == [], "E4.13: unbekannte Option: ganzer Kopf, rc 2",
          [aus.stdout, kopf[-2:]])
    # Statisch: fremde Programme nur über die Variablen
    zeilen = open(SKRIPT, encoding="utf-8").read().splitlines()
    roh = [z for z in zeilen if re.search(r"(^|[\s;&|(])(systemctl|kwriteconfig6|kreadconfig6|busctl|qdbus6) ", z)
           and "say " not in z and not z.lstrip().startswith("#")]
    check(not roh, "E4.13: systemctl und KDE-Werkzeuge nur über Variablen bzw. die Unterskripte", roh)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print("\n%s" % ("alle Prüfungen bestanden" if not failures else "%d FEHLER" % failures))
sys.exit(1 if failures else 0)
