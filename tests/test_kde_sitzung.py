#!/usr/bin/env python3
"""Alpe: tools/kde-sitzung.sh – Plasmas Oberfläche durch Alpe ersetzen und zurück (E4.12a; Plan 6.2, 6.6).

    python3 tests/test_kde_sitzung.py

Prüft das Skript in einem Temp-Ordner, nie gegen das laufende System: eigenes HOME und XDG_*, eigenes
XDG_RUNTIME_DIR, ohne Session-Bus und Display. systemctl, kreadconfig6 und systemd-run kommen über ALPE_SYSTEMCTL,
ALPE_KREADCONFIG und ALPE_SYSTEMD_RUN als Attrappen, die jeden Aufruf in eine Liste schreiben; die Attrappe von
systemd-run führt den übergebenen Befehl aus (so zeigt die Liste, was die kurzlebige Unit täte). Vorne im PATH liegen
Fallen unter den echten Namen: Erreicht ein Aufruf eine Falle, ist der Test rot.

Geprüft: alpe.service statt der Unit von 1.0; «ein» schaltet die Unit von 1.0 ab (Plan 6.2) und bricht ab, solange die
Einstellungen von 1.0 nicht übernommen sind (Haken wie «alpe start», E4.3); «aus --jetzt» und «plasma-jetzt» halten
Alpe (und die Unit von 1.0) an und starten erst danach plasmashell, in einer Unit über systemd-run (ein Terminal aus dem
Starter von Alpe endet mit alpe.service); ohne systemd-run dieselbe Reihenfolge direkt; vollständige Hilfe.
E4.12c (Plan 2.2, 0.8 Nr. 150 (7)): «ein» legt alpe.service.d/kde.conf mit QT_QPA_PLATFORMTHEME=kde an (vor enable,
mit daemon-reload), «aus» entfernt ihn; eine kde.conf mit anderem Inhalt bleibt unberührt.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKRIPT = os.path.join(REPO, "tools", "kde-sitzung.sh")
failures = 0


def check(cond, msg, extra=None):
    global failures
    print(("ok    " if cond else "FEHLER ") + msg)
    if not cond and extra is not None:
        print("       " + str(extra)[-1500:])
    failures += 0 if cond else 1


tmp = tempfile.mkdtemp(prefix="alpe-test-kde-sitzung-")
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

    # alpe-namen-ausnahme: umzug-ende – Unit von 1.0 in der Attrappe
    skript(os.path.join(stubs, "systemctl"),
           'echo "systemctl $*" >> "%s"\n'
           'case "$*" in\n'
           '*"is-enabled plasma-plasmashell.service"*) echo "${ATTRAPPE_PLASMA:-enabled}" ;;\n'
           '*"is-enabled --quiet alpe.service"*) exit "${ATTRAPPE_ALPE_AN:-1}" ;;\n'
           '*"is-enabled --quiet dms.service"*) exit "${ATTRAPPE_ALT_AN:-1}" ;;\n'
           '*"cat alpe.service"*) [ -n "${ATTRAPPE_KEINE_UNIT-}" ] && exit 1 ;;\n'
           'esac\nexit 0\n' % liste)
    # alpe-namen-ausnahme: umzug-ende
    skript(os.path.join(stubs, "kreadconfig6"), 'echo "kreadconfig6 $*" >> "%s"\necho "${ATTRAPPE_SYSTEMDBOOT-}"\n' % liste)
    # systemd-run: Aufruf festhalten, dann den Befehl nach den Optionen ausführen
    skript(os.path.join(stubs, "systemd-run"),
           'echo "systemd-run $*" >> "%s"\n'
           'while [ $# -gt 0 ] && [ "${1#-}" != "$1" ]; do shift; done\nexec "$@"\n' % liste)
    for name in ("systemctl", "kreadconfig6", "kwriteconfig6", "systemd-run", "plasmashell", "busctl", "qdbus6", "loginctl"):
        skript(os.path.join(fallen, name), 'echo "FALLE %s $*" >> "%s"\nexit 1\n' % (name, liste))

    basis = {k: v for k, v in os.environ.items()
             if k not in ("DBUS_SESSION_BUS_ADDRESS", "WAYLAND_DISPLAY", "DISPLAY", "ALPE_SHELL_DIR", "XDG_CURRENT_DESKTOP")
             and not k.startswith("ALPE_")}
    basis.update(HOME=heim, XDG_CONFIG_HOME=heim + "/.config", XDG_DATA_HOME=heim + "/.local/share",
                 XDG_STATE_HOME=heim + "/.local/state", XDG_CACHE_HOME=heim + "/.cache", XDG_RUNTIME_DIR=lauf,
                 PATH=fallen + ":" + os.environ.get("PATH", ""),
                 ALPE_SYSTEMCTL=os.path.join(stubs, "systemctl"), ALPE_KREADCONFIG=os.path.join(stubs, "kreadconfig6"),
                 ALPE_SYSTEMD_RUN=os.path.join(stubs, "systemd-run"),
                 # Plan 7.11 (D3.3): kde-sitzung.sh fragt tools/umzug.py nach der Art – leere Paketwurzel, Werkzeug nur im
                 # Temp-HOME
                 ALPE_UMZUG_WURZEL=os.path.join(tmp, "wurzel-leer"), ALPE_UMZUG_NUR_TEMP="1")
    sc = "systemctl --user "
    dropin = os.path.join(heim, ".config", "systemd", "user", "alpe.service.d", "kde.conf")

    def lies(pfad):
        # fehlt die Datei: None (die Prüfung wird rot), kein Abbruch des Tests
        return open(pfad, encoding="utf-8").read() if os.path.isfile(pfad) else None

    def sitzung(*args, **extra):
        if os.path.exists(liste):
            os.remove(liste)
        aus = subprocess.run(["bash", SKRIPT, *args], capture_output=True, text=True, env=dict(basis, **extra), timeout=60,
                             stdin=subprocess.DEVNULL, start_new_session=True)
        aufrufe = open(liste, encoding="utf-8").read().splitlines() if os.path.exists(liste) else []
        check(not [a for a in aufrufe if a.startswith("FALLE ")],
              "kde-sitzung.sh %s: kein Aufruf erreicht ein echtes Programm" % " ".join(args), aufrufe)
        return aus, [a.replace(basis["ALPE_SYSTEMCTL"], "systemctl") for a in aufrufe]

    # alpe-namen-ausnahme: umzug-ende – Merkmal von 1.0 im Temp-HOME
    # Plan 7.11 (D3.5, N2; Regel für bestehende Tests): ein Merkmal von 1.0, das kde-sitzung.sh selbst nicht liest
    # (~/dux-shell mit .git, Zweig alpe) – sonst gehörte dms.service nicht zu Alpe 1.0 und hiesse «DMS» (Fälle dazu unten)
    sys.path.insert(0, os.path.join(REPO, "tests"))
    import umzug_baeume as baeume  # noqa: E402
    baeume.merkmal_setzen(heim, "repo-dux-shell")
    # alpe-namen-ausnahme: umzug-ende
    # status
    aus, aufrufe = sitzung("status", ATTRAPPE_PLASMA="masked", ATTRAPPE_ALPE_AN="0", ATTRAPPE_ALT_AN="0")
    check(aus.returncode == 0 and "Alpe stellt die Oberfläche (plasmashell abgeschaltet, alpe.service an)" in aus.stdout
          and "Unit von Alpe 1.0" in aus.stdout and "kreadconfig6 --file startkderc --group General --key systemdBoot" in aufrufe,
          "status: alpe.service an, Hinweis auf die Unit von 1.0, kreadconfig6 über ALPE_KREADCONFIG", [aus.stdout, aufrufe])

    # ein: ohne alpe.service, ohne systemd-Start von Plasma, ohne übernommene Einstellungen von 1.0 – Abbruch, nichts maskiert
    aus, aufrufe = sitzung("ein", ATTRAPPE_KEINE_UNIT="1")
    check(aus.returncode == 1 and "alpe.service fehlt" in aus.stdout and not [a for a in aufrufe if " mask " in a],
          "ein ohne alpe.service: Abbruch, nichts maskiert", [aus.stdout, aufrufe])
    aus, aufrufe = sitzung("ein", ATTRAPPE_SYSTEMDBOOT="false")
    check(aus.returncode == 1 and "systemdBoot=false" in aus.stdout and not [a for a in aufrufe if " mask " in a],
          "ein mit systemdBoot=false: Abbruch, nichts maskiert", [aus.stdout, aufrufe])
    # alpe-namen-ausnahme: umzug-ende – Einstellungen von 1.0 im Temp-HOME
    alt = os.path.join(heim, ".config", "dms", "settings.json")
    # alpe-namen-ausnahme: umzug-ende
    os.makedirs(os.path.dirname(alt))
    open(alt, "w").write("{}\n")
    os.makedirs(os.path.join(heim, ".config", "alpe"))
    open(os.path.join(heim, ".config", "alpe", "aus"), "w").write("\n")
    # alpe-namen-ausnahme: umzug-ende – Merkmal von 1.0 im Temp-HOME, Baum mit reinem DMS
    # Plan 7.11 (D3.3): dazu ein Merkmal von Alpe 1.0, das kde-sitzung.sh selbst nicht liest (~/dux-shell, A4 der Prüfung
    # zur Aufteilung) – ohne Merkmal hiesse es «DMS erkannt» (Fall darunter, eigener Baum). K10 der Prüfung zu D3.3: über
    # merkmal_setzen (mit .git, Zweig alpe), damit es auch nach einer engeren Regel für dieses Merkmal eines bleibt – seit
    # D3.5 schon vor «status» gesetzt (oben)
    aus, aufrufe = sitzung("ein", "--jetzt")
    check(aus.returncode == 1 and "zuerst «alpe umzug»" in aus.stdout
          and not [a for a in aufrufe if re.search(r" (mask|enable|disable|stop|start) ", a)],
          "ein mit Einstellungen von 1.0 und ohne ~/.config/alpe/settings.json: Abbruch, nichts umgeschaltet", [aus.stdout, aufrufe])
    check(not os.path.exists(os.path.dirname(dropin)), "E4.12c: ein mit Abbruch legt keinen Drop-in an")
    # Plan 7.11 (D3.3): Einstellungen von DMS ohne Merkmal von 1.0 («DMS erkannt», eigener Baum) – kein Abbruch, «ein»
    # schaltet um wie ohne DMS (rot auf dem Stand vom 08.12.: dort Abbruch «zuerst alpe umzug»)
    h_dms = os.path.join(tmp, "heim-dms")
    for d in (".config/dms", ".local/share", ".local/state", ".cache", "run"):
        os.makedirs(os.path.join(h_dms, d))
    open(os.path.join(h_dms, ".config", "dms", "settings.json"), "w").write("{}\n")
    umg_dms = dict(HOME=h_dms, XDG_CONFIG_HOME=h_dms + "/.config", XDG_DATA_HOME=h_dms + "/.local/share",
                   XDG_STATE_HOME=h_dms + "/.local/state", XDG_CACHE_HOME=h_dms + "/.cache", XDG_RUNTIME_DIR=h_dms + "/run")
    aus_d, aufrufe_d = sitzung("ein", **umg_dms)
    check(aus_d.returncode == 0 and "zuerst «alpe umzug»" not in aus_d.stdout and sc + "enable alpe.service" in aufrufe_d,
          "D3.3: ein mit Einstellungen von DMS ohne Merkmal von 1.0 – kein Abbruch, alpe.service eingeschaltet",
          [aus_d.stdout, aufrufe_d])
    # N2 der Prüfung zu D3.5: «alpe kde aus» direkt (ohne ALPE_DMS_LASSEN) bei «DMS erkannt» – dms.service eingeschaltet:
    # nicht ausgeschaltet, nur genannt; «plasma-jetzt» hält nur alpe.service an; «status» nennt die Unit «DMS»; «ein»
    # schaltet sie bis zum Entscheid (geparkte Frage B, Option (a)) aus und nennt den Befehl zum Wiedereinschalten
    # (rot auf 1cdee44 für «aus» und «plasma-jetzt»)
    aus_a, auf_a = sitzung("aus", ATTRAPPE_ALT_AN="0", **umg_dms)
    # K14 der Prüfung zu D3.5N: ein «0» in der Umgebung übergeht die Bestimmung nicht (nur «1» wirkt als Vorgabe)
    aus_0, auf_0 = sitzung("aus", ATTRAPPE_ALT_AN="0", ALPE_DMS_LASSEN="0", **umg_dms)
    check(sc + "disable dms.service" not in auf_0 and "dms.service bleibt eingeschaltet" in aus_0.stdout,
          "K14: «alpe kde aus» bei DMS erkannt mit ALPE_DMS_LASSEN=0 in der Umgebung – dms.service bleibt eingeschaltet",
          [aus_0.stdout[-400:], auf_0])
    aus_p, auf_p = sitzung("plasma-jetzt", ATTRAPPE_PLASMA="enabled", **umg_dms)
    aus_s, _auf_s = sitzung("status", ATTRAPPE_ALT_AN="0", **umg_dms)
    aus_e, auf_e = sitzung("ein", ATTRAPPE_ALT_AN="0", **umg_dms)
    check(aus_a.returncode == 0 and sc + "disable dms.service" not in auf_a and sc + "disable alpe.service" in auf_a
          and "dms.service bleibt eingeschaltet (gehört zu DMS" in aus_a.stdout
          and not [a for a in auf_p if "stop" in a and "dms.service" in a]
          and any("stop alpe.service" in a for a in auf_p)
          and "dms.service (DMS) ist eingeschaltet" in aus_s.stdout and "Unit von Alpe 1.0" not in aus_s.stdout
          and sc + "disable dms.service" in auf_e
          and "«alpe kde aus» und «alpe entfernen» schalten es wieder ein" in aus_e.stdout,
          "N2 zu D3.5: «alpe kde aus» direkt bei DMS erkannt schaltet dms.service nicht aus (genannt), plasma-jetzt hält es "
          "nicht an, status nennt «DMS», ein schaltet es aus und sagt, dass «alpe kde aus» es wieder einschaltet "
          "(0.8 Nr. 158 (3))",
          [aus_a.stdout[-600:], auf_a, auf_p, aus_s.stdout[-400:], aus_e.stdout[-400:]])
    # alpe-namen-ausnahme: umzug-ende
    open(os.path.join(heim, ".config", "alpe", "settings.json"), "w").write("{}\n")

    # ein: plasmashell maskiert, Unit von 1.0 aus (nur wenn an), alpe.service an
    # alpe-namen-ausnahme: umzug-ende
    aus, aufrufe = sitzung("ein", ATTRAPPE_ALT_AN="0")
    check(aus.returncode == 0 and sc + "mask plasma-plasmashell.service" in aufrufe and sc + "disable dms.service" in aufrufe
          and sc + "enable alpe.service" in aufrufe and not [a for a in aufrufe if " start " in a or " stop " in a],
          "ein: plasmashell maskiert, Unit von 1.0 ausgeschaltet (Plan 6.2), alpe.service eingeschaltet", aufrufe)
    # F1.12 (Plan 7.1, 0.8 Nr. 152 (2)): Alpe 1.0 noch eingerichtet (Einstellungen von 1.0 da, kein Umzug) – «ein» nennt
    # «alpe umzug», ruft ihn aber nicht auf (kein Protokoll, kein Archiv)
    check("HINWEIS: Alpe 1.0 ist eingerichtet und noch nicht auf 1.1 umgezogen – «alpe umzug» (alpe kde ein ruft ihn "
          "nicht auf)." in aus.stdout and not os.path.exists(os.path.join(heim, ".config", "alpe", "umzug-1.1")),
          "F1.12: ein nennt einen Umzug, der ansteht, und ruft ihn nicht auf", aus.stdout)
    dropin_text = lies(dropin) or ""
    check("[Service]\nEnvironment=QT_QPA_PLATFORMTHEME=kde\n" in dropin_text and "Drop-in angelegt" in aus.stdout
          and sc + "daemon-reload" in aufrufe and sc + "enable alpe.service" in aufrufe
          and aufrufe.index(sc + "daemon-reload") < aufrufe.index(sc + "enable alpe.service"),
          "E4.12c: ein legt alpe.service.d/kde.conf mit QT_QPA_PLATFORMTHEME=kde an, daemon-reload vor enable",
          [dropin_text, aufrufe])
    aus, aufrufe = sitzung("ein")
    check(aus.returncode == 0 and sc + "disable dms.service" not in aufrufe and sc + "enable alpe.service" in aufrufe,
          "ein ohne eingeschaltete Unit von 1.0: kein disable dafür", aufrufe)
    check(dropin_text and lies(dropin) == dropin_text and sc + "daemon-reload" not in aufrufe
          and "Drop-in" not in aus.stdout,
          "E4.12c: ein mit vorhandenem eigenem Drop-in: unverändert, kein daemon-reload", [aus.stdout, aufrufe])
    # alpe-namen-ausnahme: umzug-ende
    aus, aufrufe = sitzung("ein", "--jetzt")
    check(aus.returncode == 0 and aufrufe[-2:] == [sc + "stop plasma-plasmashell.service", sc + "start alpe.service"],
          "ein --jetzt: plasmashell anhalten, dann alpe.service starten", aufrufe)

    # aus: zurück ab der nächsten Anmeldung, nichts angehalten
    aus, aufrufe = sitzung("aus")
    check(aus.returncode == 0 and sc + "unmask plasma-plasmashell.service" in aufrufe and sc + "disable alpe.service" in aufrufe
          and not [a for a in aufrufe if " stop " in a or " start " in a or a.startswith("systemd-run")],
          "aus: plasmashell zugelassen, alpe.service aus, nichts angehalten oder gestartet", aufrufe)
    check(not os.path.lexists(dropin) and not os.path.exists(os.path.dirname(dropin)) and "Drop-in entfernt" in aus.stdout
          and sc + "daemon-reload" in aufrufe,
          "E4.12c: aus entfernt kde.conf (und den leeren Ordner alpe.service.d), daemon-reload", [aus.stdout, aufrufe])
    # Eine kde.conf mit anderem Inhalt (etwa von Hand oder aus dem Umzug mit weiteren Zeilen) bleibt bei ein und aus
    fremd = "[Service]\nEnvironment=QT_QPA_PLATFORMTHEME=kde QT_STYLE_OVERRIDE=Breeze\n"
    os.makedirs(os.path.dirname(dropin), exist_ok=True)
    open(dropin, "w", encoding="utf-8").write(fremd)
    aus, aufrufe = sitzung("ein")
    check(aus.returncode == 0 and lies(dropin) == fremd and "eigenem Inhalt" in aus.stdout,
          "E4.12c: ein lässt eine kde.conf mit anderem Inhalt stehen und nennt sie", aus.stdout)
    aus, aufrufe = sitzung("aus")
    check(aus.returncode == 0 and lies(dropin) == fremd and "eigenem Inhalt" in aus.stdout
          and sc + "daemon-reload" not in aufrufe,
          "E4.12c: aus lässt eine kde.conf mit anderem Inhalt stehen und nennt sie", [aus.stdout, aufrufe])
    shutil.rmtree(os.path.dirname(dropin))
    # Nachbesserung 1: «aus» schaltet wie vor E4.12a auch die Unit von 1.0 ab, wenn sie an ist (Plan 6.2)
    # alpe-namen-ausnahme: umzug-ende
    aus, aufrufe = sitzung("aus", ATTRAPPE_ALT_AN="0")
    check(aus.returncode == 0 and sc + "disable dms.service" in aufrufe and sc + "disable alpe.service" in aufrufe,
          "aus mit eingeschalteter Unit von 1.0: auch sie ausgeschaltet", aufrufe)
    aus, aufrufe = sitzung("aus")
    check(sc + "disable dms.service" not in aufrufe, "aus ohne eingeschaltete Unit von 1.0: kein disable dafür", aufrufe)
    # alpe-namen-ausnahme: umzug-ende
    # plasma-jetzt bei maskiertem plasmashell: Abbruch, nichts angehalten (sonst bliebe keine Oberfläche)
    aus, aufrufe = sitzung("plasma-jetzt", ATTRAPPE_PLASMA="masked")
    check(aus.returncode == 1 and "zuerst: bash" in aus.stdout
          and not [a for a in aufrufe if a.startswith("systemd-run") or " stop " in a or " start " in a],
          "plasma-jetzt bei maskiertem plasmashell: Abbruch mit Meldung, nichts angehalten", [aus.stdout, aufrufe])

    # aus --jetzt, plasma-jetzt: über systemd-run; erst Alpe (und 1.0) anhalten, dann plasmashell starten
    # alpe-namen-ausnahme: umzug-ende
    halt = sc + "stop alpe.service dms.service"
    # alpe-namen-ausnahme: umzug-ende
    for args in (("aus", "--jetzt"), ("plasma-jetzt",)):
        aus, aufrufe = sitzung(*args)
        lauf_aufruf = [a for a in aufrufe if a.startswith("systemd-run ")]
        check(aus.returncode == 0 and len(lauf_aufruf) == 1
              and re.match(r"systemd-run --user --no-block --collect --quiet --unit=alpe-zu-plasma-\d+ /bin/sh -c ", lauf_aufruf[0])
              and aufrufe[-2:] == [halt, sc + "start plasma-plasmashell.service"],
              "%s: in einer Unit über systemd-run erst Alpe anhalten, dann plasmashell starten" % " ".join(args), aufrufe)
        check("schliesst sich dabei" in aus.stdout, "%s: Meldung zum Terminal aus dem Starter" % " ".join(args), aus.stdout)
    aus, aufrufe = sitzung("plasma-jetzt")
    check(not [a for a in aufrufe if "unmask" in a or "disable" in a], "plasma-jetzt: nur umschalten, nichts zurückgesetzt", aufrufe)
    aus, aufrufe = sitzung("aus", "--jetzt", ALPE_SYSTEMD_RUN=os.path.join(tmp, "gibt-es-nicht"))
    check(aus.returncode == 0 and aufrufe[-2:] == [halt, sc + "start plasma-plasmashell.service"]
          and not [a for a in aufrufe if a.startswith("systemd-run")],
          "aus --jetzt ohne systemd-run: dieselbe Reihenfolge direkt", aufrufe)

    # Hilfe: der ganze Kopf bis zur ersten Zeile ohne «#»
    kopf = []
    for zeile in open(SKRIPT, encoding="utf-8").read().splitlines()[1:]:
        if not zeile.startswith("#"):
            break
        kopf.append(re.sub(r"^# ?", "", zeile))
    aus, aufrufe = sitzung("unbekannt")
    check(aus.returncode == 2 and aus.stdout.splitlines() == kopf and "plasma-jetzt" in aus.stdout and aufrufe == [],
          "unbekannter Befehl: ganzer Kopf als Hilfe, rc 2, kein Aufruf", [aus.stdout, kopf[-2:]])

    # Statisch: fremde Programme nur über die Variablen
    zeilen = open(SKRIPT, encoding="utf-8").read().splitlines()
    roh = [z for z in zeilen if re.search(r"(^|[\s;&|(])(systemctl|kreadconfig6|systemd-run) ", z)
           and "say " not in z and not z.lstrip().startswith("#")]
    check(not roh, "systemctl, kreadconfig6, systemd-run nur über die Variablen (ausser in Meldungen)", roh)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print("\n%s" % ("alle Prüfungen bestanden" if not failures else "%d FEHLER" % failures))
sys.exit(1 if failures else 0)
