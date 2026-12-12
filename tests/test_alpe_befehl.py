#!/usr/bin/env python3
"""Alpe: Befehl «alpe» – Dienst, Neustart, Protokoll, Sperren (E4.1; Nachtlauf vom 27.11.2026, Teil 3).

    python3 tests/test_alpe_befehl.py

Prüft tools/alpe in einem Temp-Ordner, nie gegen das laufende System: eigenes HOME, eigenes XDG_RUNTIME_DIR, ohne
Session-Bus und Display. Fremde Programme kommen über Variablen (ALPE_SYSTEMCTL, ALPE_JOURNALCTL, ALPE_LOGINCTL,
ALPE_DIENST; Muster tests/data/kwinstub) als Attrappen, die jeden Aufruf in eine Liste schreiben. Vorne im PATH liegen
zusätzlich Fallen unter den echten Namen (systemctl, journalctl, loginctl, qdbus6, pacman, dnf, sudo, alpe-dienst und
der Dienst von 1.0): Erreicht ein Aufruf eine Falle, ist der Test rot.

Geprüft: «alpe restart» startet alpe.service neu, wenn die Unit nicht «inactive» ist (auch «failed»), bei «inactive»
die eigene Instanz über «alpe-dienst restart» (Plan 6.8), und bricht ab, wenn die Shell von 1.0 läuft und alpe.service
nicht «active» ist (E4.1b); «alpe log» liest das Journal von alpe.service; «alpe lock» unter KDE über logind;
übrige Befehle gehen an den Dienst – aus ALPE_DIENST, sonst neben dem eigenen Ort (<PREFIX>/bin, wenn das Werkzeug aus
<PREFIX>/share/alpe läuft), nie an den Dienst von 1.0. «alpe test» meldet im Paket (ohne tools/test.sh daneben) «nur im
Repository» mit Rückgabewert ungleich 0 (E4.4, Plan 0.8 Nr. 125 (2)), auch beim Aufruf über <PREFIX>/bin/alpe. «alpe
restore» entpackt nie über die Sicherungen unter ~/.config/alpe (design-sicherung/, umzug-1.1/), legt dort auch nichts
neu an und nennt die ausgelassenen Pfade (E4.8d, Plan 0.8 Nr. 57). «alpe start» (E4.3) holt den Pfad über
«alpe-dienst shell-path» und geht per exec in «alpe-dienst -c PFAD run ARGS» über (gleiche PID); mit Einstellungen von
1.0 und ohne ~/.config/alpe/settings.json erst «tools/umzug.py --nur-dateien», ohne Umzug oder bei Fehlschlag rc 78.
Seit E4.8d-2 lässt «alpe restore» auch plugins.beiseite/ und überall die Sicherungsnamen aus 7.4 Schritt 6 aus (mit
echtem tar). «alpe backup» (E4.16) nimmt die Orte von 1.1 mit und packt die Sicherungsordner unter ~/.config/alpe nicht
ein; seit N1 (Plan 0.8 Nr. 151 (3)) auch alpe.service.d/entwicklung.conf und layout.vorher*.json nicht, «alpe restore»
entpackt nie darüber und ruft danach daemon-reload. «alpe entwicklung ein|aus» (E4.9): make über ALPE_MAKE als Attrappe; Bau in einen neuen Ordner, Drop-in nur mit
Environment=, Nutzerkopie des Sperrpakets nur über make sperrpaket, kein Neustart.
"""
import hashlib
import io
import json
import os
import re
import tarfile
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALPE = os.path.join(REPO, "tools", "alpe")
failures = 0


def check(cond, msg, extra=None):
    global failures
    print(("ok    " if cond else "FEHLER ") + msg)
    if not cond and extra is not None:
        print("       " + str(extra)[-1500:])
    failures += 0 if cond else 1


tmp = tempfile.mkdtemp(prefix="alpe-test-befehl-")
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
        # bash statt /bin/sh: die Attrappen protokollieren mit «echo … $*»; das echo von dash (/bin/sh unter Ubuntu, CI)
        # wandelt «\n» in den Argumenten um (Nachtlauf vom 08.12.2026, Teil 5: «--qf %{from_repo}\n» kam zerteilt an)
        with open(pfad, "w", encoding="utf-8") as handle:
            handle.write("#!/bin/bash\n" + rumpf)
        os.chmod(pfad, 0o755)

    # Attrappen: Aufruf protokollieren. systemctl: «show -p ActiveState --value alpe.service» gibt $ATTRAPPE_ZUSTAND aus
    # (Vorgabe inactive), «is-active» auf den Dienst von 1.0 antwortet nach $ATTRAPPE_ALT, jedes andere «is-active» nach
    # $ATTRAPPE_AKTIV (0 = aktiv, Vorgabe 3)
    # alpe-namen-ausnahme: umzug-ende – Unit von 1.0 in der Attrappe
    antwort_systemctl = ('case "$*" in\n'
                         '*"show -p ActiveState --value alpe.service"*) echo "${ATTRAPPE_ZUSTAND-inactive}" ;;\n'
                         '*"is-active --quiet dms.service"*) exit "${ATTRAPPE_ALT:-3}" ;;\n'
                         '*is-active*) exit "${ATTRAPPE_AKTIV:-3}" ;;\n'
                         # F1.12: «is-enabled» auf die Unit von 1.0 nach $ATTRAPPE_ALT_AN (Vorgabe 1 = aus)
                         '*"is-enabled --quiet dms.service"*) exit "${ATTRAPPE_ALT_AN:-1}" ;;\n'
                         '*is-enabled*) exit "${ATTRAPPE_AN:-0}" ;;\n'
                         'esac\n')
    # pacman: «-Q dux-shell» nach ATTRAPPE_DUX (0 = installiert, Vorgabe 1); pgrep nach ATTRAPPE_PGREP (Vorgabe 1).
    # Nr. 157 (2): wie pacman antwortet «-Q NAME» mit «<Name> <Fassung>» – des liefernden Pakets, wenn ATTRAPPE_DUX_NAME
    # bzw. ATTRAPPE_GOP_NAME gesetzt ist (etwa dux-shell-git, das dux-shell liefert), sonst mit NAME selbst
    antwort_pacman = ('case "$*" in *"-Q dux-shell"*) [ "${ATTRAPPE_DUX:-1}" = 0 ] && printf "%s 1.0-1\\n" '
                      '"${ATTRAPPE_DUX_NAME:-dux-shell}"; exit "${ATTRAPPE_DUX:-1}" ;; '
                      '*"-Q dux-gop"*) [ "${ATTRAPPE_GOP:-1}" = 0 ] && printf "%s 1.0-1\\n" "${ATTRAPPE_GOP_NAME:-dux-gop}"; '
                      'exit "${ATTRAPPE_GOP:-1}" ;; '
                      # E4.14b: Symbolthemen da (Vorgabe) und Herkunft (-Qm: kora fremd, breeze aus dem Repository)
                      '*"-Q kora-icon-theme"*) exit "${ATTRAPPE_KORA:-0}" ;; *"-Q breeze-icons"*) exit "${ATTRAPPE_BREEZE:-0}" ;; '
                      '*"-Qm kora-icon-theme"*) exit "${ATTRAPPE_KORA_FREMD:-0}" ;; *"-Qm breeze-icons"*) exit 1 ;; '
                      'esac\n')
    # dnf: «repoquery --installed --qf %{from_repo}» gibt ATTRAPPE_HERKUNFT aus
    antwort_dnf = 'echo "${ATTRAPPE_HERKUNFT-}"\n'
    # rpm: «-q PAKET» ist installiert, wenn PAKET in ATTRAPPE_RPM_ALT steht (Leerzeichen-Liste)
    antwort_rpm = 'case " ${ATTRAPPE_RPM_ALT-} " in *" $2 "*) exit 0 ;; esac\nexit 1\n'
    antwort_pgrep = 'exit "${ATTRAPPE_PGREP:-1}"\n'
    # alpe-namen-ausnahme: umzug-ende
    # Teil 5 vom 08.12.2026: git als Attrappe (ALPE_GIT) und als Falle – «alpe doctor» fragt das Repository über ALPE_GIT
    for name in ("systemctl", "journalctl", "loginctl", "alpe-dienst", "pacman", "pgrep", "rpm", "dnf", "git"):
        skript(os.path.join(stubs, name),
               'echo "%s $*" >> "%s"\n' % (name, liste)
               + {"systemctl": antwort_systemctl, "pacman": antwort_pacman, "pgrep": antwort_pgrep, "rpm": antwort_rpm,
                  "dnf": antwort_dnf}.get(name, "")
               + "exit 0\n")
    # alpe-namen-ausnahme: umzug-ende – Falle unter dem Namen des Dienstes von 1.0
    # paru und yay (Prüfung zu 3.4 vom 13.12.2026, N2): «alpe update» nimmt seit Nr. 161 (15) auch yay – ohne ALPE_PARU bzw.
    # ALPE_YAY erreichte ein Aufruf sonst das echte Programm des Rechners
    for name in ("systemctl", "journalctl", "loginctl", "qdbus6", "pacman", "dnf", "sudo", "alpe-dienst", "dms", "pgrep", "rpm",
                 "git", "paru", "yay"):
        skript(os.path.join(fallen, name), 'echo "FALLE %s $*" >> "%s"\nexit 1\n' % (name, liste))
    # alpe-namen-ausnahme: umzug-ende

    basis = {k: v for k, v in os.environ.items() if k not in ("DBUS_SESSION_BUS_ADDRESS", "WAYLAND_DISPLAY", "DISPLAY",
                                                              "ALPE_SHELL_DIR", "ALPE_DIENST", "XDG_CURRENT_DESKTOP")}
    basis.update(HOME=heim, XDG_CONFIG_HOME=heim + "/.config", XDG_DATA_HOME=heim + "/.local/share",
                 XDG_STATE_HOME=heim + "/.local/state", XDG_CACHE_HOME=heim + "/.cache", XDG_RUNTIME_DIR=lauf,
                 PATH=fallen + ":" + os.environ.get("PATH", ""),
                 ALPE_SYSTEMCTL=os.path.join(stubs, "systemctl"), ALPE_JOURNALCTL=os.path.join(stubs, "journalctl"),
                 ALPE_LOGINCTL=os.path.join(stubs, "loginctl"), ALPE_PACMAN=os.path.join(stubs, "pacman"),
                 ALPE_PGREP=os.path.join(stubs, "pgrep"), ALPE_RPM=os.path.join(tmp, "kein-rpm"),
                 ALPE_GIT=os.path.join(stubs, "git"),
                 # F1.1: «alpe start» ruft das echte tools/umzug.py – es bricht ab, wenn HOME nicht unter dem Temp-Ordner liegt
                 ALPE_UMZUG_NUR_TEMP="1",
                 # Plan 7.11 (D3.3): tools/umzug.py liest unter der Paketwurzel die Pakete der Vorlage (für «art») – hier
                 # eine leere Wurzel, sonst hinge das Ergebnis vom Paketstand des Rechners ab
                 ALPE_UMZUG_WURZEL=os.path.join(tmp, "wurzel-leer"))

    def alpe(*args, skript_pfad=ALPE, eingabe="", **extra):
        if os.path.exists(liste):
            os.remove(liste)
        aus = subprocess.run(["bash", skript_pfad, *args], capture_output=True, text=True, env=dict(basis, **extra), timeout=60,
                             input=eingabe)
        aufrufe = open(liste, encoding="utf-8").read().splitlines() if os.path.exists(liste) else []
        check(not [a for a in aufrufe if a.startswith("FALLE ")],
              "alpe %s: kein Aufruf erreicht ein echtes Programm" % " ".join(args), aufrufe)
        return aus, aufrufe

    dienst = os.path.join(stubs, "alpe-dienst")

    # E4.1b (Entscheid vom 28.11.2026): Zustand der Unit, dann die Shell von 1.0, dann Neustart oder eigene Instanz
    zeige = "systemctl --user show -p ActiveState --value alpe.service"
    neu = "systemctl --user restart alpe.service"
    # alpe-namen-ausnahme: umzug-ende – Abfrage der Unit von 1.0
    alt = "systemctl --user is-active --quiet dms.service"
    # alpe-namen-ausnahme: umzug-ende

    aus, aufrufe = alpe("restart", ATTRAPPE_ZUSTAND="active", ALPE_DIENST=dienst)
    check(aus.returncode == 0 and aufrufe == [zeige, neu],
          "restart bei aktiver Unit: genau «systemctl --user restart alpe.service», kein Aufruf des Dienstes", aufrufe)

    for zustand in ("failed", "activating", "deactivating", "reloading"):
        aus, aufrufe = alpe("restart", ATTRAPPE_ZUSTAND=zustand, ALPE_DIENST=dienst)
        check(aus.returncode == 0 and aufrufe == [zeige, alt, neu],
              "restart bei Unit «%s»: die Unit wird neu gestartet, nicht die eigene Instanz" % zustand, aufrufe)

    aus, aufrufe = alpe("restart", ATTRAPPE_ZUSTAND="inactive", ALPE_DIENST=dienst)
    check(aus.returncode == 0 and aufrufe == [zeige, alt, "alpe-dienst restart"],
          "restart bei Unit «inactive»: die eigene Instanz über «alpe-dienst restart» (Plan 6.8)", aufrufe)

    for zustand in ("inactive", "failed", "activating"):
        aus, aufrufe = alpe("restart", ATTRAPPE_ZUSTAND=zustand, ATTRAPPE_ALT="0", ALPE_DIENST=dienst)
        check(aus.returncode != 0 and "Alpe 1.0 läuft noch, zuerst alpe umzug" in aus.stdout and aufrufe == [zeige, alt],
              "restart bei Unit «%s» und laufender Shell von 1.0: Abbruch mit Meldung, kein Neustart" % zustand,
              aufrufe + [aus.returncode, aus.stdout])

    aus, aufrufe = alpe("restart", ATTRAPPE_ZUSTAND="active", ATTRAPPE_ALT="0", ALPE_DIENST=dienst)
    check(aus.returncode == 0 and aufrufe == [zeige, neu],
          "restart bei aktiver Unit, auch wenn die Unit von 1.0 aktiv gemeldet wird: Neustart von alpe.service", aufrufe)

    aus, aufrufe = alpe("restart", ATTRAPPE_ZUSTAND="", ALPE_DIENST=dienst)
    check(aus.returncode == 0 and aufrufe == [zeige, alt, "alpe-dienst restart"],
          "restart ohne Antwort von systemctl (leerer Zustand): wie «inactive», eigene Instanz", aufrufe)

    aus, aufrufe = alpe("restart", ATTRAPPE_ZUSTAND="inactive", ALPE_DIENST=os.path.join(tmp, "gibt-es-nicht"))
    check(aus.returncode != 0 and "kein Hintergrunddienst gefunden" in aus.stdout and aufrufe == [zeige, alt],
          "restart ohne Unit und ohne Dienst: Meldung, rc ≠ 0, kein Rückfall auf einen anderen Dienst", aufrufe + [aus.stdout])

    aus, aufrufe = alpe("log", ALPE_DIENST=dienst)
    check(aufrufe == ["journalctl --user -u alpe.service -n 200 -f"], "log: Journal von alpe.service", aufrufe)

    aus, aufrufe = alpe("lock", XDG_CURRENT_DESKTOP="KDE", ALPE_DIENST=dienst)
    check(aufrufe == ["loginctl lock-session"], "lock unter KDE: über logind (ALPE_LOGINCTL)", aufrufe)

    aus, aufrufe = alpe("ipc", "call", "lock", "lock", ALPE_DIENST=dienst)
    check(aufrufe == ["alpe-dienst ipc call lock lock"], "übrige Befehle gehen an den Dienst aus ALPE_DIENST", aufrufe)

    # Ohne ALPE_DIENST: tools/alpe in <PREFIX>/share/alpe/tools, der Dienst in <PREFIX>/bin (Paket, Weg ohne Paket)
    prefix = os.path.join(tmp, "prefix")
    os.makedirs(os.path.join(prefix, "share", "alpe", "tools"))
    os.makedirs(os.path.join(prefix, "bin"))
    kopie = os.path.join(prefix, "share", "alpe", "tools", "alpe")
    shutil.copy2(ALPE, kopie)
    skript(os.path.join(prefix, "bin", "alpe-dienst"), 'echo "prefix-dienst $*" >> "%s"\nexit 0\n' % liste)
    aus, aufrufe = alpe("ipc", "call", "x", skript_pfad=kopie)
    check(aufrufe == ["prefix-dienst ipc call x"], "ohne ALPE_DIENST: der Dienst neben dem eigenen Ort (<PREFIX>/bin)", aufrufe)

    # E4.4 (Plan 0.8 Nr. 125 (2)): «alpe test» im Paket – kein tools/test.sh neben dem Befehl
    aus, aufrufe = alpe("test", skript_pfad=kopie, ALPE_DIENST=dienst)
    check(aus.returncode != 0 and "nur im Repository" in aus.stdout and aufrufe == [],
          "test im Paket (ohne tools/test.sh): «nur im Repository», rc ≠ 0, kein Aufruf", [aus.returncode, aus.stdout, aus.stderr, aufrufe])
    # Wie im Paket über den Verweis <PREFIX>/bin/alpe -> ../share/alpe/tools/alpe (Plan 6.1)
    verweis = os.path.join(prefix, "bin", "alpe")
    os.symlink("../share/alpe/tools/alpe", verweis)
    aus, aufrufe = alpe("test", skript_pfad=verweis, ALPE_DIENST=dienst)
    check(aus.returncode != 0 and "nur im Repository" in aus.stdout and aufrufe == [],
          "test über <PREFIX>/bin/alpe im Paket: «nur im Repository», rc ≠ 0, kein Aufruf", [aus.returncode, aus.stdout, aus.stderr, aufrufe])
    # Im Repository: tools/test.sh neben dem Befehl läuft, mit ALPE_SHELL_DIR auf die Oberfläche daneben
    klon = os.path.join(tmp, "klon")
    os.makedirs(os.path.join(klon, "tools"))
    shutil.copy2(ALPE, os.path.join(klon, "tools", "alpe"))
    skript(os.path.join(klon, "tools", "test.sh"), 'echo "test.sh $ALPE_SHELL_DIR $*" >> "%s"\nexit 7\n' % liste)
    aus, aufrufe = alpe("test", skript_pfad=os.path.join(klon, "tools", "alpe"), ALPE_DIENST=dienst)
    check(aus.returncode == 7 and aufrufe == ["test.sh %s/shell " % klon] and "nur im Repository" not in aus.stdout,
          "test im Repository: tools/test.sh daneben läuft (Rückgabewert durchgereicht)", [aus.returncode, aus.stdout, aufrufe])

    # Ohne ALPE_DIENST und ohne Dienst neben sich: aus dem PATH – nie der Dienst von 1.0
    text = open(ALPE, encoding="utf-8").read()
    # alpe-namen-ausnahme: umzug-ende – Namen von 1.0, die nicht mehr vorkommen dürfen
    check("/usr/bin/dms" not in text and "dms.service" not in text.split("doctor_dienst()", 1)[0]
          and "restart dms.service" not in text and "-u dms.service" not in text,
          "tools/alpe: kein Dienst von 1.0 in backend() und log, kein Neustart der Unit von 1.0 (restart fragt sie nur ab)")
    # alpe-namen-ausnahme: umzug-ende

    # E4.3 (Plan 6.6, 0.8 Nr. 100, 125 (1)): «alpe start» – Pfad über «alpe-dienst shell-path», dann exec in
    # «alpe-dienst -c PFAD run ARGS» (gleiche PID); Haken für die Einstellungen von 1.0 mit Rückgabewert 78
    start_dienst = os.path.join(stubs, "alpe-dienst-start")
    skript(start_dienst,
           'if [ "$1" = shell-path ]; then echo "alpe-dienst shell-path" >> "%s"; '
           '[ -n "${ATTRAPPE_KEINE_OBERFLAECHE-}" ] && exit 1; echo /srv/alpe/shell; exit 0; fi\n'
           'echo "alpe-dienst pid=$$ $*" >> "%s"\nexit 0\n' % (liste, liste))

    def start(*args, skript_pfad=ALPE, eingabe=None, **extra):
        if os.path.exists(liste):
            os.remove(liste)
        prozess = subprocess.Popen(["bash", skript_pfad, "start", *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   stdin=subprocess.DEVNULL if eingabe is None else subprocess.PIPE, text=True,
                                   env=dict(basis, **dict({"ALPE_DIENST": start_dienst}, **extra)))
        stdout, stderr = prozess.communicate(input=eingabe, timeout=60)
        aufrufe = open(liste, encoding="utf-8").read().splitlines() if os.path.exists(liste) else []
        check(not [a for a in aufrufe if a.startswith("FALLE ")],
              "alpe start %s: kein Aufruf erreicht ein echtes Programm" % " ".join(args), aufrufe)
        return prozess.pid, prozess.returncode, stdout, aufrufe

    pid, rc, stdout, aufrufe = start("--session")
    check(rc == 0 and aufrufe == ["alpe-dienst shell-path", "alpe-dienst pid=%d -c /srv/alpe/shell run --session" % pid],
          "start: Pfad über shell-path, dann exec in «alpe-dienst -c PFAD run --session» mit derselben PID",
          [rc, aufrufe, pid, stdout])
    pid, rc, stdout, aufrufe = start("--session", ATTRAPPE_KEINE_OBERFLAECHE="1")
    check(rc == 1 and aufrufe == ["alpe-dienst shell-path"] and "keine Oberfläche gefunden" in stdout,
          "start ohne Oberfläche: Meldung, rc 1, kein run", [rc, aufrufe, stdout])
    pid, rc, stdout, aufrufe = start(ALPE_DIENST=os.path.join(tmp, "gibt-es-nicht"))
    check(rc == 1 and aufrufe == [] and "kein Hintergrunddienst gefunden" in stdout, "start ohne Dienst: Meldung, rc 1",
          [rc, aufrufe, stdout])

    konf_start = os.path.join(heim, ".config")
    # alpe-namen-ausnahme: umzug-ende – Einstellungen von 1.0 im Temp-HOME
    alt_settings = os.path.join(konf_start, "dms", "settings.json")
    # alpe-namen-ausnahme: umzug-ende
    os.makedirs(os.path.dirname(alt_settings), exist_ok=True)
    with open(alt_settings, "w", encoding="utf-8") as handle:
        handle.write("{}\n")
    # Fall Nr. 100: ~/.config/alpe gibt es schon (aus, plugins/, hyprlock.conf), aber ohne settings.json
    os.makedirs(os.path.join(konf_start, "alpe", "plugins"), exist_ok=True)
    for name in ("aus", "hyprlock.conf"):
        with open(os.path.join(konf_start, "alpe", name), "w", encoding="utf-8") as handle:
            handle.write("\n")
    neue_settings = os.path.join(konf_start, "alpe", "settings.json")
    gerettet = None
    if os.path.exists(neue_settings):
        gerettet = open(neue_settings, encoding="utf-8").read()
        os.remove(neue_settings)
    # alpe-namen-ausnahme: umzug-ende – «DMS erkannt» (Plan 7.11)
    # Plan 7.11 (D3.3): ohne Merkmal von Alpe 1.0 hiessen die Einstellungen «DMS erkannt» – «alpe start» übernimmt nichts
    # und startet mit Werkseinstellungen (rot auf dem Stand vom 08.12.: dort übernahm es die Einstellungen von DMS)
    pid, rc, stdout, aufrufe = start("--session")
    check(rc == 0 and aufrufe == ["alpe-dienst shell-path", "alpe-dienst pid=%d -c /srv/alpe/shell run --session" % pid]
          and not os.path.exists(neue_settings) and "DMS erkannt" in stdout
          and "alpe start: Alpe startet mit Werkseinstellungen (DMS erkannt, nichts übernommen)" in stdout
          and not os.path.exists(os.path.join(konf_start, "alpe", "umzug-1.1")),
          "D3.3: start mit Einstellungen von DMS ohne Merkmal von 1.0 – nichts übernommen, kein Umzug, Start mit "
          "Werkseinstellungen", [rc, aufrufe, stdout])
    # alpe-namen-ausnahme: umzug-ende
    # Für die folgenden Fälle (Einstellungen von 1.0): ein Merkmal von 1.0, das «alpe start», doctor und update hier nicht
    # lesen (A4 der Prüfung zur Aufteilung: neutral; alpe einrichten ist in diesem Test eine Attrappe)
    with open(os.path.join(konf_start, "alpe", "titelleisten-eingerichtet-2"), "w", encoding="utf-8") as handle:
        handle.write("")
    # Ohne tools/umzug.py (eigener Baum nur mit tools/alpe): Abbruch mit Hinweis auf «alpe umzug»
    baum_ohne = os.path.join(tmp, "baum-ohne-umzug")
    os.makedirs(os.path.join(baum_ohne, "tools"))
    shutil.copy2(ALPE, os.path.join(baum_ohne, "tools", "alpe"))
    pid, rc, stdout, aufrufe = start("--session", skript_pfad=os.path.join(baum_ohne, "tools", "alpe"))
    check(rc == 78 and aufrufe == [] and "zuerst «alpe umzug»" in stdout,
          "start mit Einstellungen von 1.0, ~/.config/alpe ohne settings.json (Nr. 100), ohne tools/umzug.py: Abbruch "
          "mit rc 78, kein run", [rc, aufrufe, stdout])
    # Mit dem echten tools/umzug.py des Repositorys (seit F1.3a): «--nur-dateien» übernimmt settings.json, dann der Start
    pid, rc, stdout, aufrufe = start("--session")
    check(rc == 0 and aufrufe == ["alpe-dienst shell-path", "alpe-dienst pid=%d -c /srv/alpe/shell run --session" % pid]
          and os.path.isfile(neue_settings) and open(neue_settings, encoding="utf-8").read() == "{}\n"
          and "Einstellungen übernommen" in stdout,
          "start mit Einstellungen von 1.0 und dem echten tools/umzug.py: erst --nur-dateien (settings.json übernommen), "
          "dann exec in run", [rc, aufrufe, stdout])
    # aufräumen für die folgenden Fälle: die Kopie und der Umzugsordner im Temp-HOME dieses Tests
    os.remove(neue_settings)
    shutil.rmtree(os.path.join(konf_start, "alpe", "umzug-1.1"), ignore_errors=True)
    # Mit dem Umzug (tools/umzug.py im eigenen Baum): erst «--nur-dateien», dann der Start; scheitert er: rc 78
    baum_start = os.path.join(tmp, "baum-start")
    os.makedirs(os.path.join(baum_start, "tools"))
    shutil.copy2(ALPE, os.path.join(baum_start, "tools", "alpe"))
    umzug = os.path.join(baum_start, "tools", "umzug.py")
    # Attrappe: hält den Aufruf und ob stdin leer ist fest, legt mit ATTRAPPE_UMZUG_ANLEGEN die settings.json an, schläft
    # mit ATTRAPPE_UMZUG_SCHLAF Sekunden, endet mit ATTRAPPE_UMZUG_RC
    with open(umzug, "w", encoding="utf-8") as handle:
        handle.write("import os, sys, time\nleer = 'stdin-leer' if sys.stdin.read() == '' else 'stdin-belegt'\n"
                     "open(%r, 'a').write('umzug ' + ' '.join(sys.argv[1:]) + ' ' + leer + '\\n')\n"
                     "time.sleep(float(os.environ.get('ATTRAPPE_UMZUG_SCHLAF', '0')))\n"
                     "if os.environ.get('ATTRAPPE_UMZUG_TEXT'):\n"
                     "    print(os.environ['ATTRAPPE_UMZUG_TEXT'])\n"
                     "if os.environ.get('ATTRAPPE_UMZUG_ANLEGEN'):\n"
                     "    open(%r, 'w').write('{}\\n')\n"
                     "sys.exit(int(os.environ.get('ATTRAPPE_UMZUG_RC', '0')))\n" % (liste, neue_settings))
    # stdin von «alpe start» ist hier belegt – der Umzug bekommt trotzdem ein leeres (Auflage zu F1.3a)
    pid, rc, stdout, aufrufe = start("--session", skript_pfad=os.path.join(baum_start, "tools", "alpe"),
                                     eingabe="j\nj\n", ATTRAPPE_UMZUG_ANLEGEN="1")
    check(rc == 0 and aufrufe == ["umzug --nur-dateien stdin-leer", "alpe-dienst shell-path",
                                  "alpe-dienst pid=%d -c /srv/alpe/shell run --session" % pid],
          "start mit tools/umzug.py: erst «umzug --nur-dateien» (stdin leer, auch wenn das von «alpe start» belegt ist), "
          "dann exec in run", [rc, aufrufe, stdout])
    os.remove(neue_settings)
    pid, rc, stdout, aufrufe = start("--session", skript_pfad=os.path.join(baum_start, "tools", "alpe"), ATTRAPPE_UMZUG_RC="1")
    check(rc == 78 and aufrufe == ["umzug --nur-dateien stdin-leer"] and "Umzug der Einstellungen von 1.0 gescheitert" in stdout,
          "start, Umzug scheitert: rc 78, kein run", [rc, aufrufe, stdout])
    # F1.3a (Plan 7.10): Nachprüfung – rc 0, aber settings.json fehlt danach → 78; Zeitgrenze überschritten → 78
    pid, rc, stdout, aufrufe = start("--session", skript_pfad=os.path.join(baum_start, "tools", "alpe"))
    check(rc == 78 and aufrufe == ["umzug --nur-dateien stdin-leer"] and "fehlt nach dem Umzug" in stdout,
          "start: Umzug endet mit 0, settings.json fehlt trotzdem → rc 78, kein run", [rc, aufrufe, stdout])
    pid, rc, stdout, aufrufe = start("--session", skript_pfad=os.path.join(baum_start, "tools", "alpe"),
                                     ATTRAPPE_UMZUG_SCHLAF="5", ATTRAPPE_UMZUG_ANLEGEN="1", ALPE_UMZUG_ZEITGRENZE="1")
    check(rc == 78 and "länger als 1 s" in stdout and not os.path.exists(neue_settings)
          and not any("alpe-dienst" in a for a in aufrufe),
          "start: Umzug über der Zeitgrenze (ALPE_UMZUG_ZEITGRENZE) → abgebrochen, eigene Meldung, rc 78, kein run",
          [rc, aufrufe, stdout])
    # eine Zeitgrenze ausserhalb von 1 bis 45 s gilt nicht – es bleibt bei 30 s (Plan 0.8 Nr. 153 (10)); der Lauf geht durch
    pid, rc, stdout, aufrufe = start("--session", skript_pfad=os.path.join(baum_start, "tools", "alpe"),
                                     ATTRAPPE_UMZUG_ANLEGEN="1", ALPE_UMZUG_ZEITGRENZE="300")
    check(rc == 0 and aufrufe[:1] == ["umzug --nur-dateien stdin-leer"],
          "start: ALPE_UMZUG_ZEITGRENZE=300 wird verworfen, der Start geht durch", [rc, aufrufe, stdout])
    if os.path.exists(neue_settings):
        os.remove(neue_settings)
    # Die wirksame Grenze, trennend über eine Attrappe für timeout (ALPE_TIMEOUT, C-d zu F1.3b): sie hält die Argumente
    # fest und endet mit ATTRAPPE_TIMEOUT_RC, ohne den Umzug zu starten
    attrappe_timeout = os.path.join(stubs, "timeout")
    skript(attrappe_timeout, 'echo "timeout $1 $2 $3" >> "%s"\nexit "${ATTRAPPE_TIMEOUT_RC:-0}"\n' % liste)
    for wert, erwartet in ((None, "30"), ("300", "30"), ("abc", "30"), ("0", "30"), ("46", "30"), ("45", "45"),
                           ("1", "1"), ("", "30")):
        zusatz = {"ALPE_TIMEOUT": attrappe_timeout}
        if wert is not None:
            zusatz["ALPE_UMZUG_ZEITGRENZE"] = wert
        pid, rc, stdout, aufrufe = start("--session", skript_pfad=os.path.join(baum_start, "tools", "alpe"), **zusatz)
        check(aufrufe[:1] == ["timeout -k 5 %s" % erwartet] and rc == 78,
              "start: ALPE_UMZUG_ZEITGRENZE=%r → timeout -k 5 %s (Vorgabe 30 s, zulässig 1 bis 45 s; Nr. 153 (10))"
              % (wert, erwartet), [rc, aufrufe, stdout])
    for code in ("124", "137"):
        pid, rc, stdout, aufrufe = start("--session", skript_pfad=os.path.join(baum_start, "tools", "alpe"),
                                         ALPE_TIMEOUT=attrappe_timeout, ATTRAPPE_TIMEOUT_RC=code)
        check(rc == 78 and "länger als 30 s" in stdout and not any("alpe-dienst" in a for a in aufrufe),
              "start: timeout endet mit %s (%s) → eigene Meldung «länger als 30 s», rc 78, kein run"
              % (code, "TERM" if code == "124" else "KILL nach 5 s"), [rc, aufrufe, stdout])
    # Nr. 153 (8): «Umzug schon erfolgt» (rc 0, settings.json fehlt) → Alpe startet mit Werkseinstellungen. Der Text
    # kommt aus tools/umzug.py (SCHON_ERFOLGT); tools/alpe muss genau ihn erkennen (K2 zu 0.2)
    m_schon = re.search(r'^SCHON_ERFOLGT = "([^"]+)"$', open(os.path.join(os.path.dirname(ALPE), "umzug.py"),
                                                          encoding="utf-8").read(), re.M)
    schon_erfolgt = m_schon.group(1) if m_schon else "?"
    check(m_schon is not None and ('*"%s"*' % schon_erfolgt) in text,
          "start: tools/alpe erkennt genau den Text SCHON_ERFOLGT aus tools/umzug.py (%r)" % schon_erfolgt)
    pid, rc, stdout, aufrufe = start("--session", skript_pfad=os.path.join(baum_start, "tools", "alpe"),
                                     ATTRAPPE_UMZUG_TEXT="alpe umzug --nur-dateien: %s (Testfall)" % schon_erfolgt)
    check(rc == 0 and aufrufe == ["umzug --nur-dateien stdin-leer", "alpe-dienst shell-path",
                                  "alpe-dienst pid=%d -c /srv/alpe/shell run --session" % pid]
          and "Umzug schon erfolgt" in stdout and "startet mit Werkseinstellungen (Umzug schon erfolgt)" in stdout
          and not os.path.exists(neue_settings),
          "start: Umzug meldet «Umzug schon erfolgt» (rc 0, settings.json fehlt) → Start mit Werkseinstellungen "
          "(Nr. 153 (8)); die Meldung des Umzugs steht in der Ausgabe", [rc, aufrufe, stdout])
    pid, rc, stdout, aufrufe = start("--session", skript_pfad=os.path.join(baum_start, "tools", "alpe"),
                                     ATTRAPPE_UMZUG_TEXT="anderer Text")
    check(rc == 78 and "fehlt nach dem Umzug" in stdout,
          "start: rc 0 ohne settings.json und ohne die Meldung «Umzug schon erfolgt» → weiter rc 78", [rc, aufrufe, stdout])
    # Mit settings.json von 1.1 startet es trotz der Datei von 1.0
    with open(neue_settings, "w", encoding="utf-8") as handle:
        handle.write(gerettet if gerettet is not None else "{}\n")
    pid, rc, stdout, aufrufe = start("--session")
    check(rc == 0 and aufrufe[-1] == "alpe-dienst pid=%d -c /srv/alpe/shell run --session" % pid,
          "start mit ~/.config/alpe/settings.json: kein Haken, exec in run", [rc, aufrufe])
    os.remove(alt_settings)

    # E4.14a (Plan 6.6, 0.8 Nr. 125 (3)): «alpe doctor dienst» – Unit, Dienst = Oberfläche, Alpe 1.0, Entwicklungsmodus,
    # Nutzerkopie des Sperrpakets
    oberflaeche = os.path.join(tmp, "oberflaeche")
    os.makedirs(os.path.join(oberflaeche, "Common"))
    with open(os.path.join(oberflaeche, "Common", "Brand.qml"), "w", encoding="utf-8") as handle:
        handle.write('    readonly property string version: "1.1"\n')
    doc_dienst = os.path.join(stubs, "alpe-dienst-doctor")
    skript(doc_dienst, 'echo "alpe-dienst $*" >> "%s"\ncase "$1" in version) echo "alpe-dienst ${ATTRAPPE_VERSION:-1.1}" ;; '
           'shell-path) echo "%s" ;; esac\nexit 0\n' % (liste, oberflaeche))

    def doctor(**extra):
        return alpe("doctor", "dienst", **dict({"ALPE_DIENST": doc_dienst}, **extra))

    aus, aufrufe = doctor(ATTRAPPE_ZUSTAND="active")
    check(aus.returncode == 0 and "alpe.service läuft" in aus.stdout and "Dienst und Oberfläche passen: alpe-dienst 1.1" in aus.stdout
          and "Alpe 1.0" not in aus.stdout and "alpe-dienst shell-path" in aufrufe,
          "doctor dienst: Unit läuft, Dienst = Oberfläche (Pfad über shell-path), kein Hinweis auf 1.0", [aus.stdout, aufrufe])
    aus, aufrufe = doctor(ATTRAPPE_ZUSTAND="active", ATTRAPPE_VERSION="1.0.9")
    check("Dienst: alpe-dienst 1.0.9, Oberfläche: 1.1" in aus.stdout, "doctor dienst: verschiedene Stände genannt", aus.stdout)
    # F2.6 (Plan 6.4): die Kopie der Unit von «get.sh --aus-quelle» bzw. eine eigene ~/.config/systemd/user/alpe.service
    # verdeckt die Unit des Pakets – doctor nennt sie
    unit_kopie = os.path.join(heim, ".config", "systemd", "user", "alpe.service")
    os.makedirs(os.path.dirname(unit_kopie), exist_ok=True)
    meldungen_f26 = []
    for kopf in ("# Angelegt von get.sh --aus-quelle (Alpe), entfernt von get.sh --aus-quelle --zurueck\n", "[Unit]\n"):
        with open(unit_kopie, "w", encoding="utf-8") as handle:
            handle.write(kopf + "Description=Alpe (Testbaum)\n")
        aus, aufrufe = doctor(ATTRAPPE_ZUSTAND="active")
        meldungen_f26.append(aus.stdout)
    os.remove(unit_kopie)
    check("ist die Kopie von get.sh --aus-quelle – sie verdeckt die Unit eines Pakets" in meldungen_f26[0]
          and "verdeckt die Unit des Pakets (eigene Datei)" in meldungen_f26[1],
          "F2.6: doctor dienst nennt die Kopie der Unit von get.sh --aus-quelle bzw. eine eigene alpe.service unter "
          "~/.config/systemd/user", meldungen_f26)
    # alpe-namen-ausnahme: umzug-ende – Pakete von 1.0 (Plan 7.2 Schritt 9)
    aus, aufrufe = doctor(ATTRAPPE_ZUSTAND="active", ATTRAPPE_ALT="0", ATTRAPPE_DUX="0", ATTRAPPE_GOP="0")
    check("Alpe 1.0 läuft noch" in aus.stdout and "Pakete von Alpe 1.0 noch installiert: dux-shell dux-gop" in aus.stdout
          and "zuerst zeigen: pacman -Rs --print dux-shell dux-gop" in aus.stdout
          and [a for a in aufrufe if a.startswith("pacman")] == ["pacman -Q dux-shell", "pacman -Q dux-gop"],
          "doctor dienst: laufende Unit und Pakete von 1.0 (Arch) genannt, pacman nur abgefragt", [aus.stdout, aufrufe])
    # Nr. 157 (2): beide Namen liefert ein Paket dux-shell-git (pacman -Q antwortet mit dessen Namen) – der Befehl nennt
    # dux-shell-git, einmal
    aus, aufrufe = doctor(ATTRAPPE_ZUSTAND="active", ATTRAPPE_ALT="0", ATTRAPPE_DUX="0", ATTRAPPE_GOP="0",
                          ATTRAPPE_DUX_NAME="dux-shell-git", ATTRAPPE_GOP_NAME="dux-shell-git")
    check("Pakete von Alpe 1.0 noch installiert: dux-shell-git –" in aus.stdout
          and "zuerst zeigen: pacman -Rs --print dux-shell-git, dann selbst: sudo pacman -Rns dux-shell-git" in aus.stdout,
          "Nr. 157 (2): doctor nennt im Befehl das liefernde Paket (pacman -Q), je Name einmal", aus.stdout)
    aus, aufrufe = doctor(ATTRAPPE_ZUSTAND="active", ALPE_PACMAN=os.path.join(tmp, "kein-pacman"),
                          ALPE_RPM=os.path.join(stubs, "rpm"), ATTRAPPE_RPM_ALT="dms dgop")
    check("Pakete von Alpe 1.0 noch installiert: dms dgop" in aus.stdout and "dnf remove --assumeno dms dgop" in aus.stdout
          and [a for a in aufrufe if a.startswith("rpm")] == ["rpm -q dms", "rpm -q dms-cli", "rpm -q dgop"],
          "doctor dienst: Pakete von 1.0 unter Fedora (rpm) nach 7.2 Schritt 9 – dms, dms-cli, dgop, kein dms-shell "
          "(Plan 0.8 Nr. 153)", [aus.stdout, aufrufe])
    # F1.12 (Plan 7.1, 0.8 Nr. 152 (2)): eine nur eingeschaltete Unit von 1.0 (unter Hyprland gewollt von
    # hyprland-session.target) und ein Umzug, der ansteht (Einstellungen von 1.0 da, kein Umzug) – genannt, nicht aufgerufen
    aus, aufrufe = doctor(ATTRAPPE_ZUSTAND="active", ATTRAPPE_ALT_AN="0", XDG_CURRENT_DESKTOP="Hyprland")
    check("Die Unit von Alpe 1.0 (dms.service) ist noch eingeschaltet – «alpe umzug» schaltet auf alpe.service um"
          in aus.stdout and "systemctl --user is-enabled --quiet dms.service" in aufrufe,
          "F1.12: doctor dienst nennt eine eingeschaltete Unit von 1.0 (Hyprland)", [aus.stdout, aufrufe])
    alt_einst = os.path.join(heim, ".config", "dms", "settings.json")
    os.makedirs(os.path.dirname(alt_einst), exist_ok=True)
    with open(alt_einst, "w", encoding="utf-8") as handle:
        handle.write("{}\n")
    aus, aufrufe = doctor(ATTRAPPE_ZUSTAND="active")
    check("Alpe 1.0 ist eingerichtet und noch nicht auf 1.1 umgezogen – alpe umzug" in aus.stdout
          and not os.path.exists(os.path.join(heim, ".config", "alpe", "umzug-1.1")),
          "F1.12: doctor dienst nennt einen Umzug, der ansteht, und ruft ihn nicht auf (kein Protokoll angelegt)",
          aus.stdout)
    # Plan 7.11 (D3.3): ohne das Merkmal von 1.0 ist es DMS – doctor nennt «DMS erkannt», keinen Umzug und als laufende
    # Shell «DMS läuft», nicht «Alpe 1.0 läuft noch»
    marke_10 = os.path.join(heim, ".config", "alpe", "titelleisten-eingerichtet-2")
    marke_da = os.path.exists(marke_10)
    if marke_da:
        os.remove(marke_10)
    aus, aufrufe = doctor(ATTRAPPE_ZUSTAND="active", ATTRAPPE_ALT="0")
    check("DMS erkannt (kein Alpe 1.0) – Alpe läuft daneben" in aus.stdout and "alpe umzug" not in aus.stdout
          and "DMS läuft (dms.service) – nicht beide Shells zugleich" in aus.stdout
          and "Alpe 1.0 läuft noch" not in aus.stdout,
          "D3.3: doctor bei Einstellungen von DMS ohne Merkmal von 1.0 – «DMS erkannt», kein Umzug, «DMS läuft»",
          aus.stdout)
    # Plan 0.8 Nr. 158 (6): auch eine nur eingeschaltete Unit (nicht laufend) wird gewarnt, unter Hyprland mit den
    # Startzeilen von DMS wie in get.sh – nicht die auskommentierten und nicht die in Sicherungen (rot vor Nr. 158 (6))
    hypr_d = os.path.join(heim, ".config", "hypr")
    os.makedirs(os.path.join(hypr_d, ".dms-backups", "2026-08-15"), exist_ok=True)
    with open(os.path.join(hypr_d, "autostart.conf"), "w", encoding="utf-8") as handle:
        handle.write("exec-once = dms run\n# exec-once = dms run --alt\n")
    # K8 der Gruppenprüfung: eine Datei hinter einem Verweis unter ~/.config/hypr zählt mit (wie in get.sh)
    hypr_fremd = os.path.join(tmp, "dotfiles-hypr")
    os.makedirs(hypr_fremd, exist_ok=True)
    with open(os.path.join(hypr_fremd, "start.conf"), "w", encoding="utf-8") as handle:
        handle.write("\n" * 9 + "exec-once = dms run\n")
    if not os.path.lexists(os.path.join(hypr_d, "verweis.conf")):
        os.symlink(os.path.join(hypr_fremd, "start.conf"), os.path.join(hypr_d, "verweis.conf"))
    with open(os.path.join(hypr_d, ".dms-backups", "2026-08-15", "autostart.conf"), "w", encoding="utf-8") as handle:
        handle.write("exec-once = dms run\n")
    aus, aufrufe = doctor(ATTRAPPE_ZUSTAND="active", ATTRAPPE_ALT_AN="0", XDG_CURRENT_DESKTOP="Hyprland")
    zeilen_158 = [z for z in aus.stdout.splitlines() if "Startzeile von DMS" in z]
    check("dms.service ist eingeschaltet (startet beim nächsten Anmelden)" in aus.stdout
          and "systemctl --user disable dms.service" in aus.stdout
          and len(zeilen_158) == 2 and "~/.config/hypr/autostart.conf: 1: exec-once = dms run" in zeilen_158[0]
          and "~/.config/hypr/verweis.conf: 10: exec-once = dms run" in zeilen_158[1],
          "Nr. 158 (6), K8: doctor bei DMS erkannt – nur eingeschaltetes dms.service gewarnt, unter Hyprland genau die aktiven "
          "Startzeilen von DMS genannt (auch hinter einem Verweis; nicht die auskommentierte, nicht die Sicherung)",
          aus.stdout[-1200:])
    # Plan 0.8 Nr. 161 (4) (Q4 (b)): «alpe start» bzw. «alpe-dienst … run» heissen «Startzeile von Alpe» – mit
    # eingeschaltetem alpe.service eine Warnung «startet Alpe ein zweites Mal», sonst nur ein Hinweis; die Zeilen von DMS
    # bleiben, wie sie sind (rot vor Nr. 161 (4): alle als «Startzeile von DMS»)
    with open(os.path.join(hypr_d, "start.lua"), "w", encoding="utf-8") as handle:
        handle.write('hl.exec_cmd("alpe start")\n')
    with open(os.path.join(hypr_d, "dienst.conf"), "w", encoding="utf-8") as handle:
        handle.write("exec-once = alpe-dienst -c /usr/share/alpe/shell run\n")
    q4 = []
    for an, soll in (("0", "– startet Alpe ein zweites Mal (alpe.service ist eingeschaltet"),
                     ("1", "– Alpe startet über diese Zeile (wie nach «alpe umzug --von-dms»)")):
        aus, aufrufe = doctor(ATTRAPPE_ZUSTAND="active", ATTRAPPE_ALT_AN="0", ATTRAPPE_AN=an, XDG_CURRENT_DESKTOP="Hyprland")
        z_dms = [z for z in aus.stdout.splitlines() if "Startzeile von DMS" in z]
        z_alpe = [z for z in aus.stdout.splitlines() if "Startzeile von Alpe" in z]
        if not (len(z_dms) == 2 and len(z_alpe) == 2 and all(soll in z for z in z_alpe)
                and any('start.lua: 1: hl.exec_cmd("alpe start")' in z for z in z_alpe)
                and any("dienst.conf: 1: exec-once = alpe-dienst -c /usr/share/alpe/shell run" in z for z in z_alpe)
                and all(("\033[33m!" in z) == (an == "0") for z in z_alpe)):
            q4.append((an, aus.stdout[-1500:]))
    os.remove(os.path.join(hypr_d, "start.lua"))
    os.remove(os.path.join(hypr_d, "dienst.conf"))
    check(q4 == [], "Nr. 161 (4): doctor nennt «alpe start»/«alpe-dienst … run» als «Startzeile von Alpe» – Warnung «ein "
          "zweites Mal» mit eingeschaltetem alpe.service, sonst Hinweis «Alpe startet über diese Zeile»; DMS-Zeilen wie "
          "bisher", q4)
    aus, aufrufe = doctor(ATTRAPPE_ZUSTAND="active", XDG_CURRENT_DESKTOP="KDE")
    check("Startzeile von DMS" not in aus.stdout and "dms.service ist eingeschaltet" not in aus.stdout,
          "Nr. 158 (6): Gegenfall – unter KDE und mit ausgeschalteter Unit keine solche Warnung", aus.stdout[-800:])
    # Plan 0.8 Nr. 160 (10), Mac B3: unter KDE kein Rat «systemctl --user disable dms.service» (wie get.sh, Nr. 159 (6)) –
    # weder bei laufender noch bei nur eingeschalteter Unit; dafür der Satz zu «alpe kde ein» (rot vor Nr. 160)
    b3 = []
    # K-a1 der Prüfung zu Gruppe 2: auch «KWin» gilt wie in get.sh als KDE
    for name, extra in (("eingeschaltet", {"ATTRAPPE_ALT_AN": "0", "XDG_CURRENT_DESKTOP": "KDE"}),
                        ("läuft", {"ATTRAPPE_ALT": "0", "XDG_CURRENT_DESKTOP": "KDE"}),
                        ("eingeschaltet, Sitzung KWin", {"ATTRAPPE_ALT_AN": "0", "XDG_CURRENT_DESKTOP": "KWin"})):
        aus, aufrufe = doctor(ATTRAPPE_ZUSTAND="active", **extra)
        # Nachtlauf vom 13.12.2026, Teil 4: der Satz nennt «eingeschaltet war» nur einmal (rot vor Teil 4: zweimal)
        satz = [z for z in aus.stdout.splitlines() if "unter KDE schaltet «alpe kde ein» es aus" in z]
        if not ("DMS erkannt (kein Alpe 1.0)" in aus.stdout and "systemctl --user disable dms.service" not in aus.stdout
                and len(satz) == 1 and satz[0].count("eingeschaltet war") == 1
                and "schalten es dann wieder ein (nach [Install] der Unit) – nicht von Hand ausschalten" in satz[0]):
            b3.append((name, aus.stdout[-800:]))
    check(b3 == [], "Nr. 160 (10), Mac B3: doctor bei «DMS erkannt» unter KDE – kein Rat zum Ausschalten von Hand, der Satz "
          "zu «alpe kde ein» (Unit eingeschaltet bzw. laufend), «eingeschaltet war» nur einmal (Teil 4)", b3)
    # Plan 0.8 Nr. 161 (6) (Q11 (b)): liegt ~/.config/alpe/kde-vorher schon und ist dms.service wieder eingeschaltet, ein
    # eigener Satz – «alpe kde ein» ist schon gelaufen, nochmals schaltet es aus, der Zustand bleibt; kein Rat mit
    # systemctl, nicht der allgemeine Satz (rot vor Nr. 161 (6))
    kv = os.path.join(heim, ".config", "alpe", "kde-vorher")
    os.makedirs(os.path.dirname(kv), exist_ok=True)
    with open(kv, "w", encoding="utf-8") as handle:
        handle.write("dms.service=an\nplasmashell=zugelassen\nzu10=nein\n")
    q11 = []
    for name, extra in (("eingeschaltet", {"ATTRAPPE_ALT_AN": "0", "XDG_CURRENT_DESKTOP": "KDE"}),
                        ("läuft", {"ATTRAPPE_ALT": "0", "XDG_CURRENT_DESKTOP": "KDE"})):
        aus, aufrufe = doctor(ATTRAPPE_ZUSTAND="active", **extra)
        if not ("«alpe kde ein» ist schon gelaufen (~/.config/alpe/kde-vorher); nochmals «alpe kde ein» schaltet es aus, "
                "der festgehaltene Zustand bleibt" in aus.stdout and "systemctl --user disable dms.service" not in aus.stdout
                and "unter KDE schaltet «alpe kde ein» es aus" not in aus.stdout):
            q11.append((name, aus.stdout[-800:]))
    os.remove(kv)
    check(q11 == [], "Nr. 161 (6): doctor unter KDE mit vorhandenem kde-vorher und wieder eingeschaltetem bzw. laufendem "
          "dms.service – eigener Satz «alpe kde ein ist schon gelaufen …», kein systemctl-Rat", q11)
    shutil.rmtree(hypr_d)
    # K9 der Prüfung zu D3.3: dieselben Spuren mit installierten Paketen – Arch (pacman -Q) und Fedora (rpm -q): «Pakete
    # von DMS installiert» als ok-Zeile, kein Rat zum Entfernen (rot auf dem Stand vor D3.3: dort «Pakete von Alpe 1.0»)
    k9 = []
    for umg, namen, rat in (({"ATTRAPPE_DUX": "0", "ATTRAPPE_GOP": "0"}, "dux-shell dux-gop", "pacman -R"),
                            ({"ALPE_PACMAN": os.path.join(tmp, "kein-pacman"), "ALPE_RPM": os.path.join(stubs, "rpm"),
                              "ATTRAPPE_RPM_ALT": "dms dgop"}, "dms dgop", "dnf remove")):
        aus, aufrufe = doctor(ATTRAPPE_ZUSTAND="active", **umg)
        if ("Pakete von DMS installiert: %s (Alpe läuft daneben)" % namen not in aus.stdout or rat in aus.stdout
                or "Pakete von Alpe 1.0" in aus.stdout):
            k9.append((namen, aus.stdout[-800:]))
    check(k9 == [], "K9: doctor bei «DMS erkannt» mit Paketen von DMS (Arch und Fedora) – ok-Zeile «Pakete von DMS "
          "installiert», kein Rat zum Entfernen", k9)
    if marke_da:
        open(marke_10, "w").close()
    os.remove(alt_einst)
    # F1.13b (Plan-Zeile F1.13): nach einem fertigen Umzug erinnert doctor an «alpe umzug aufraeumen», bis es gelaufen ist;
    # nur lesend (der Ordner des Umzugs bleibt, wie er ist)
    umzug_ordner = os.path.join(heim, ".config", "alpe", "umzug-1.1")
    os.makedirs(umzug_ordner)
    # ein abgeschlossener Umzug: Marke «fertig» und alle zehn Schritte fertig (sonst nennt die Auskunft den unfertigen
    # Umzug bzw. den begonnenen Rückweg, CF2 zu F1.13b)
    with open(os.path.join(umzug_ordner, "fertig"), "w", encoding="utf-8") as handle:
        handle.write("2026-12-05T10:00:00\n")
    alle_fertig = {s: {"status": "fertig"} for s in ("pruefen", "sichern", "paket", "dateien", "sperre", "kuerzel",
                                                    "hyprland", "dienste", "einbindungen", "aufraeumen")}
    for ab, soll in (({}, True), ({"status": "fertig"}, False)):
        with open(os.path.join(umzug_ordner, "protokoll.json"), "w", encoding="utf-8") as handle:
            json.dump({"status": "fertig", "boot_id": "anderer-start", "schritte": alle_fertig, "aufraeumen_befehl": ab},
                      handle)
        vorher = sorted(os.listdir(umzug_ordner))
        aus, aufrufe = doctor(ATTRAPPE_ZUSTAND="active")
        check((("Der Umzug auf 1.1 ist fertig; der Bau und die umgezogenen Dateien von 1.0 liegen noch – jetzt: «alpe umzug "
                "aufraeumen --check», dann «alpe umzug aufraeumen»" in aus.stdout) == soll)
              and "noch nicht auf 1.1 umgezogen" not in aus.stdout and sorted(os.listdir(umzug_ordner)) == vorher,
              "F1.13b: doctor erinnert nach einem fertigen Umzug an «alpe umzug aufraeumen» – %s"
              % ("solange es nicht gelaufen ist" if soll else "nicht mehr, wenn es gelaufen ist"), aus.stdout)
    # CF2 zu F1.13b: ein angehaltener Rückweg (ein Schritt schon zurückgenommen, Status noch «fertig») – doctor nennt den
    # Rückweg, nicht «aufraeumen»
    halt = dict(alle_fertig, einbindungen={"status": "zurueckgenommen"}, aufraeumen={"status": "zurueckgenommen"})
    with open(os.path.join(umzug_ordner, "protokoll.json"), "w", encoding="utf-8") as handle:
        json.dump({"status": "fertig", "boot_id": "anderer-start", "schritte": halt}, handle)
    os.remove(os.path.join(umzug_ordner, "fertig"))
    aus, aufrufe = doctor(ATTRAPPE_ZUSTAND="active")
    check("Umzug auf 1.1: Rückweg begonnen – zuerst «alpe umzug --zurueck» zu Ende" in aus.stdout
          and "aufraeumen --check" not in aus.stdout,
          "CF2 zu F1.13b: nach einem angehaltenen Rückweg empfiehlt doctor nicht «aufraeumen», sondern den Rückweg",
          aus.stdout)
    # CG1 zu J: «aufraeumen» war fertig, sein Rückweg hielt an (Marke fertig schon weg, aufraeumen_befehl noch «fertig»)
    # – doctor nennt den unfertigen Rückweg, statt zu schweigen
    with open(os.path.join(umzug_ordner, "protokoll.json"), "w", encoding="utf-8") as handle:
        json.dump({"status": "fertig", "boot_id": "anderer-start", "schritte": alle_fertig,
                   "aufraeumen_befehl": {"status": "fertig"}}, handle)
    aus, aufrufe = doctor(ATTRAPPE_ZUSTAND="active")
    check("Umzug auf 1.1: Umzug nicht abgeschlossen oder Rückweg begonnen (die Marke fertig fehlt)" in aus.stdout
          and "aufraeumen --check" not in aus.stdout and "nicht lesbar" not in aus.stdout,
          "CG1 zu J: nach einem angehaltenen Rückweg von «aufraeumen» (Marke weg, aufraeumen_befehl «fertig») nennt doctor "
          "den unfertigen Rückweg", aus.stdout)
    # CF3 zu F1.13b: ein unlesbares Protokoll nennt doctor einmal, statt still zu bleiben
    with open(os.path.join(umzug_ordner, "protokoll.json"), "w", encoding="utf-8") as handle:
        handle.write("{kaputt\n")
    aus, aufrufe = doctor(ATTRAPPE_ZUSTAND="active")
    check(aus.stdout.count("Stand des Umzugs nicht lesbar (alpe umzug --offen: 3, --auskunft: 3)") == 1
          and "aufraeumen --check" not in aus.stdout,
          "CF3 zu F1.13b: doctor nennt einen unlesbaren Stand des Umzugs einmal", aus.stdout)
    # Plan 0.8 Nr. 158 (8): dazu die Datei und den Grund (rot vor Nr. 158 (8): nur Rückgabewerte und Ordner)
    check("nicht lesbar: ~/.config/alpe/umzug-1.1/protokoll.json: kaputtes JSON (Zeile 1, Spalte 2" in aus.stdout,
          "Nr. 158 (8): doctor nennt die Datei, die nicht lesbar ist, und den Grund (kaputtes JSON mit Zeile und Spalte)",
          aus.stdout[-1000:])
    shutil.rmtree(umzug_ordner)
    # Befund 3 zu CG1: fehlt tools/umzug.py, sagt doctor «nicht prüfbar» (nicht «nicht lesbar»); stürzt es beim Import ab
    # (Rückgabewert 1 mit Traceback), nennt doctor den unlesbaren Stand statt zu schweigen
    baum_umzug = os.path.join(tmp, "baum-umzug-befund3")
    os.makedirs(os.path.join(baum_umzug, "tools"))
    shutil.copy2(ALPE, os.path.join(baum_umzug, "tools", "alpe"))
    aus_fehlt, _a = alpe("doctor", "dienst", skript_pfad=os.path.join(baum_umzug, "tools", "alpe"),
                         ALPE_DIENST=doc_dienst, ATTRAPPE_ZUSTAND="active")
    with open(os.path.join(baum_umzug, "tools", "umzug.py"), "w", encoding="utf-8") as handle:
        handle.write("# Absturz beim Import (Testfall): ein Modul, das es nicht gibt\nimport gibt_es_nicht_xyz\n")
    aus_ab, _a = alpe("doctor", "dienst", skript_pfad=os.path.join(baum_umzug, "tools", "alpe"),
                      ALPE_DIENST=doc_dienst, ATTRAPPE_ZUSTAND="active")
    check("Stand des Umzugs nicht prüfbar: %s/tools/umzug.py fehlt" % baum_umzug in aus_fehlt.stdout
          and "nicht lesbar" not in aus_fehlt.stdout
          and aus_ab.stdout.count("Stand des Umzugs nicht lesbar (alpe umzug --offen: abgestuerzt, --auskunft: abgestuerzt)") == 1,
          "Befund 3 zu CG1: doctor unterscheidet ein fehlendes tools/umzug.py («nicht prüfbar») von einem Absturz beim Import "
          "(«nicht lesbar», Rückgabewert 1 mit Ausgabe)", aus_fehlt.stdout + "\n---\n" + aus_ab.stdout)
    shutil.rmtree(baum_umzug)
    # alpe-namen-ausnahme: umzug-ende
    # «alpe doctor sport» (Auftrag vom 05.12.2026, 0.2): Nutzerkopie zuerst, sonst das Plugin des Pakets (hier eines
    # eigenen Baums mit einer Attrappe für «sport selftest»); erst wenn beides fehlt: «Sport-Plugin fehlt»
    baum_sport = os.path.join(tmp, "baum-sport")
    os.makedirs(os.path.join(baum_sport, "tools"))
    shutil.copy2(ALPE, os.path.join(baum_sport, "tools", "alpe"))
    alpe_sport = os.path.join(baum_sport, "tools", "alpe")
    aus, aufrufe = alpe("doctor", "sport", skript_pfad=alpe_sport)
    check("Sport-Plugin fehlt" in aus.stdout, "doctor sport: weder Nutzerkopie noch Plugin des Pakets → «Sport-Plugin "
          "fehlt»", aus.stdout)
    os.makedirs(os.path.join(baum_sport, "plugins", "alpeSport"))
    skript(os.path.join(baum_sport, "plugins", "alpeSport", "sport"), 'echo "Paket: $*"\nexit 0\n')
    aus, aufrufe = alpe("doctor", "sport", skript_pfad=alpe_sport)
    check("Sport-Plugin fehlt" not in aus.stdout and "Sport: alle Quellen erreichbar (%s)"
          % os.path.join(baum_sport, "plugins", "alpeSport", "sport") in aus.stdout and "Paket: selftest --text" in aus.stdout,
          "doctor sport: Nutzerkopie beiseitegelegt, das Paket liefert das Plugin → keine Warnung «Sport-Plugin fehlt», "
          "der Selbsttest des Pakets läuft", aus.stdout)
    nutzer_sport = os.path.join(heim, ".config", "alpe", "plugins", "alpeSport")
    os.makedirs(nutzer_sport, exist_ok=True)
    skript(os.path.join(nutzer_sport, "sport"), 'echo "Nutzerkopie: $*"\nexit 1\n')
    aus, aufrufe = alpe("doctor", "sport", skript_pfad=alpe_sport)
    check("Sport: nicht alle Quellen erreichbar (%s)" % os.path.join(nutzer_sport, "sport") in aus.stdout
          and "Nutzerkopie: selftest --text" in aus.stdout,
          "doctor sport: eine Nutzerkopie geht vor (sie gälte), ihr Ergebnis wird gemeldet", aus.stdout)
    shutil.rmtree(nutzer_sport)

    # Muster für «Shell läuft ausserhalb der Unit» trifft die Befehlszeile von «alpe start» (Nachbesserung 1)
    muster = re.search(r"\"\$PGREP\" -u \"\$USER\" -f '([^']+)'", text).group(1)
    check(re.search(muster, "/usr/bin/alpe-dienst -c /usr/share/alpe/shell run --session")
          and re.search(muster, "/usr/bin/alpe-dienst run") and not re.search(muster, "/usr/bin/alpe-dienst shell-path"),
          "doctor dienst: pgrep-Muster trifft «alpe-dienst -c PFAD run» und «alpe-dienst run», nicht andere Befehle", muster)
    aus, aufrufe = doctor(ATTRAPPE_ZUSTAND="inactive", ATTRAPPE_PGREP="0")
    check("Shell läuft (nicht als Dienst; alpe.service: inactive)" in aus.stdout, "doctor dienst: Shell ausserhalb der Unit", aus.stdout)
    aus, aufrufe = doctor(ATTRAPPE_ZUSTAND="failed", ATTRAPPE_AN="1")
    check("Shell läuft nicht (alpe.service: failed)" in aus.stdout and "nicht eingeschaltet" in aus.stdout,
          "doctor dienst: Shell läuft nicht, Unit nicht eingeschaltet", aus.stdout)
    dropin = os.path.join(heim, ".config", "systemd", "user", "alpe.service.d", "entwicklung.conf")
    os.makedirs(os.path.dirname(dropin))
    with open(dropin, "w", encoding="utf-8") as handle:
        handle.write("[Service]\nEnvironment=ALPE_SHELL_DIR=/srv/klon/shell ALPE_DIENST=/srv/bau/alpe-dienst\n")
    sperr_kopie = os.path.join(heim, ".local", "share", "plasma", "shells", "org.alpe.desktop")
    os.makedirs(sperr_kopie)
    aus, aufrufe = doctor(ATTRAPPE_ZUSTAND="active")
    # seit N3 (Befund zu N4): fehlt die Oberfläche aus dem Drop-in, kein ✓ «Entwicklungsmodus» neben dem ✗ darunter
    check("Entwicklungsmodus: Oberfläche aus /srv/klon/shell" not in aus.stdout
          and "Nutzerkopie des Sperrpakets ohne Marke unter ~/.local/share/plasma/shells/org.alpe.desktop" in aus.stdout,
          "doctor dienst: Drop-in mit fehlender Oberfläche ohne ✓ «Entwicklungsmodus», Nutzerkopie ohne Marke (aus 1.0)",
          aus.stdout)
    with open(os.path.join(sperr_kopie, "alpe-sperrpaket"), "w", encoding="utf-8") as handle:
        handle.write("Alpe 1.1\n")
    aus, aufrufe = doctor(ATTRAPPE_ZUSTAND="active")
    check("Nutzerkopie des Sperrpakets unter ~/.local/share/plasma/shells/org.alpe.desktop (Weg ohne Paket" in aus.stdout,
          "doctor dienst: Nutzerkopie mit Marke genannt", aus.stdout)
    # N4 (Plan 0.8 Nr. 151 (4)): Drop-in, dessen ALPE_DIENST oder ALPE_SHELL_DIR nicht existiert (hier /srv/…, im Temp-HOME
    # nie vorhanden) – beide gemeldet; mit vorhandenen Pfaden keine Meldung
    check("Drop-in ~/.config/systemd/user/alpe.service.d/entwicklung.conf: ALPE_DIENST=/srv/bau/alpe-dienst fehlt" in aus.stdout
          and "Drop-in ~/.config/systemd/user/alpe.service.d/entwicklung.conf: ALPE_SHELL_DIR=/srv/klon/shell fehlt" in aus.stdout,
          "N4: doctor dienst meldet einen Drop-in, dessen ALPE_DIENST und ALPE_SHELL_DIR nicht existieren", aus.stdout)
    da_bau = os.path.join(tmp, "n4-bau", "alpe-dienst")
    os.makedirs(os.path.dirname(da_bau))
    skript(da_bau, "exit 0\n")
    open(os.path.join(oberflaeche, "shell.qml"), "w").close()
    with open(dropin, "w", encoding="utf-8") as handle:
        handle.write("[Service]\nEnvironment=ALPE_SHELL_DIR=%s ALPE_DIENST=%s\n" % (oberflaeche, da_bau))
    aus, aufrufe = doctor(ATTRAPPE_ZUSTAND="active")
    check("Drop-in" not in aus.stdout and "Entwicklungsmodus: Oberfläche aus %s" % oberflaeche in aus.stdout,
          "N4: doctor dienst: vorhandene Pfade im Drop-in ohne Meldung", aus.stdout)
    # ein anderer Drop-in (nicht entwicklung.conf) mit leerem ALPE_DIENST wird ebenso gemeldet
    with open(os.path.join(os.path.dirname(dropin), "eigen.conf"), "w", encoding="utf-8") as handle:
        handle.write("[Service]\nEnvironment=ALPE_DIENST=/srv/weg/alpe-dienst\n")
    aus, aufrufe = doctor(ATTRAPPE_ZUSTAND="active")
    check("eigen.conf: ALPE_DIENST=/srv/weg/alpe-dienst fehlt" in aus.stdout,
          "N4: doctor dienst prüft jeden Drop-in von alpe.service", aus.stdout)
    # Befund zu N4 (mit N3): Hinweis je Drop-in – fremder: anpassen oder entfernen; eigener entwicklung.conf (Kopfzeile von
    # «alpe entwicklung ein»): «alpe entwicklung ein PFAD oder alpe entwicklung aus»
    with open(dropin, "w", encoding="utf-8") as handle:
        handle.write("# Angelegt von «alpe entwicklung ein», entfernt von «alpe entwicklung aus» (Alpe, Plan 6.5)\n"
                     "[Service]\nEnvironment=ALPE_SHELL_DIR=/srv/klon/shell ALPE_DIENST=%s\n" % da_bau)
    aus, aufrufe = doctor(ATTRAPPE_ZUSTAND="active")
    check("eigen.conf: ALPE_DIENST=/srv/weg/alpe-dienst fehlt – Drop-in anpassen oder entfernen" in aus.stdout
          and "entwicklung.conf: ALPE_SHELL_DIR=/srv/klon/shell fehlt – alpe entwicklung ein PFAD oder alpe entwicklung aus"
          in aus.stdout,
          "N3/N4: doctor dienst: Hinweis je Drop-in (fremder: anpassen oder entfernen; eigener: alpe entwicklung)", aus.stdout)
    shutil.rmtree(os.path.join(heim, ".local", "share", "plasma"))
    shutil.rmtree(os.path.join(heim, ".config", "systemd"))
    # Rümpfe von doctor und den Funktionen, die es aufruft (Auflage der Prüfung zu E4.14a N1: auch cmd_ram)
    funktionen = ("cmd_doctor", "doctor_dienst", "doctor_pakete", "cmd_ram", "cmd_device")
    # Auflage zu E4.14b: eine umbenannte oder fehlende Funktion fällt nicht still aus der Prüfung, sie ist ein FEHLER
    fehlend = [f for f in funktionen if "\n" + f + "() {" not in text]
    check(not fehlend, "doctor: alle geprüften Funktionen gibt es (sonst fiele ihr Rumpf still aus der Prüfung)", fehlend)
    rumpf = "".join(text.split(f + "()", 1)[1].split("\n}\n", 1)[0] for f in funktionen if f + "()" in text)
    # alpe-namen-ausnahme: umzug-ende – Desktop-Datei von 1.0, die nicht mehr vorkommen darf
    check("dev.duxlabs.shell.desktop" not in rumpf and "backend.sh" not in rumpf and "install.sh" not in rumpf,
          "doctor: keine Prüfung auf die Desktop-Datei von 1.0, keine Verweise auf backend.sh oder install.sh")
    # alpe-namen-ausnahme: umzug-ende
    # Teil 5 vom 08.12.2026 (CI: Falle «git -C … status» im echten Klon): doctor fragt das Repository über ALPE_GIT, im Klon
    # (.git als Ordner) wie in einem Worktree (.git als Datei); kein git-Aufruf ohne "$GIT" in tools/alpe
    git_ohne = [z.strip() for z in text.splitlines()
                if re.search(r'(^\s*|[;&|]\s*|\$\(\s*|`\s*)git\s', z) and not z.lstrip().startswith("#")]
    check('[ -e "$ALPE_DIR/.git" ]' in rumpf and '"$GIT" -C "$ALPE_DIR" status --porcelain --untracked-files=no' in rumpf
          and not git_ohne,
          "doctor: Repository über ALPE_GIT, im Klon wie im Worktree (-e .git); tools/alpe ruft git nie ohne \"$GIT\"",
          git_ohne)
    # Nachtlauf Mac vom 11.12.2026, Teil 0 (Falle «systemctl is-enabled --quiet alpe-ladegrenze.service» in
    # tests/test_umzug_aufraeumen_rueckweg.py, nur auf einem MacBook mit gesetzter Ladegrenze): kein systemctl-Aufruf ohne
    # "$SYSTEMCTL" in tools/alpe – Texte, die den Befehl nur nennen (say, warn, ok), zählen nicht
    systemctl_ohne = [z.strip() for z in text.splitlines()
                      if re.search(r'(^\s*|[;&|]\s*|\$\(\s*|`\s*|\b(if|then|else|elif|do|while|until)\s+|!\s+)systemctl\s', z)
                      and not z.lstrip().startswith("#")]
    check(not systemctl_ohne, "tools/alpe ruft systemctl nie ohne \"$SYSTEMCTL\" (auch cmd_device, Ladegrenze)",
          systemctl_ohne)

    # E4.14b (Plan 0.8 Nr. 91, 99, 105): «alpe doctor pakete» – kora und breeze da und woher, nur abgefragt
    aus, aufrufe = alpe("doctor", "pakete", ALPE_DIENST=doc_dienst)
    check(aus.returncode == 0 and "kora-icon-theme (nicht aus einem Repository: AUR oder von Hand)" in aus.stdout
          and "breeze-icons (aus einem Repository)" in aus.stdout and "fehlt" not in aus.stdout
          and all(a.startswith(("pacman -Q ", "pacman -Qm ")) for a in aufrufe),
          "doctor pakete (Arch): kora aus dem AUR, breeze aus dem Repository, pacman nur abgefragt", [aus.stdout, aufrufe])
    aus, aufrufe = alpe("doctor", "pakete", ALPE_DIENST=doc_dienst, ATTRAPPE_KORA="1")
    check("kora-icon-theme fehlt – das Design zeigt dann andere Symbole (installieren: paru -S kora-icon-theme oder yay -S "
          "kora-icon-theme)" in aus.stdout,
          "doctor pakete (Arch): fehlendes kora mit Hinweis, auch yay (0.8 Nr. 162 (6), B-6)", aus.stdout)
    # B-6: der Hinweis zu den Effekten nennt yay wie get.sh (der Zweig hängt am echten alpe-kwin.py, darum am Text geprüft)
    fx_hinweis = [z for z in text.splitlines() if "nachinstallieren: paru -S kwin-effects-better-blur-dx" in z]
    check(len(fx_hinweis) == 1 and "kwin-effect-rounded-corners (oder yay), danach ab- und anmelden" in fx_hinweis[0],
          "doctor: Hinweis zu den Effekten nennt «(oder yay)» (B-6)", fx_hinweis)
    fedora = dict(ALPE_DIENST=doc_dienst, ALPE_PACMAN=os.path.join(tmp, "kein-pacman"), ALPE_RPM=os.path.join(stubs, "rpm"),
                  ALPE_DNF=os.path.join(stubs, "dnf"))
    aus, aufrufe = alpe("doctor", "pakete", ATTRAPPE_RPM_ALT="kora-icon-theme breeze-icon-theme",
                        ATTRAPPE_HERKUNFT="copr:copr.fedorainfracloud.org:alpe-shell:alpe", **fedora)
    check("kora-icon-theme (aus copr:copr.fedorainfracloud.org:alpe-shell:alpe)" in aus.stdout and "fremd" not in aus.stdout
          and "dnf repoquery --installed --qf %{from_repo}\\n kora-icon-theme" in aufrufe,
          "doctor pakete (Fedora): Herkunft über dnf5 %{from_repo}, eigenes COPR", [aus.stdout, aufrufe])
    aus, aufrufe = alpe("doctor", "pakete", ATTRAPPE_RPM_ALT="kora-icon-theme",
                        ATTRAPPE_HERKUNFT="copr:copr.fedorainfracloud.org:jemand:ricing", **fedora)
    check("kora-icon-theme aus einem fremden COPR (copr:copr.fedorainfracloud.org:jemand:ricing)" in aus.stdout
          and "breeze-icon-theme fehlt" in aus.stdout and not [a for a in aufrufe if " install" in a or " remove" in a],
          "doctor pakete (Fedora): kora aus fremdem COPR genannt (Nr. 99), fehlendes breeze, nichts installiert", [aus.stdout, aufrufe])
    # Auflage zu E4.14b: genau das eigene COPR – ein ähnlich benanntes (…:alpe-shell:alpe-test) gilt als fremd
    aus, aufrufe = alpe("doctor", "pakete", ATTRAPPE_RPM_ALT="kora-icon-theme breeze-icon-theme",
                        ATTRAPPE_HERKUNFT="copr:copr.fedorainfracloud.org:alpe-shell:alpe-test", **fedora)
    check("kora-icon-theme aus einem fremden COPR (copr:copr.fedorainfracloud.org:alpe-shell:alpe-test)" in aus.stdout,
          "doctor pakete (Fedora): …:alpe-shell:alpe-test ist nicht das eigene COPR", aus.stdout)
    check("doctor_pakete" in text.split("cmd_doctor()", 1)[1].split("\n}\n", 1)[0], "doctor ruft den Teil «Pakete» auf")

    # Hilfe (Auflage der Prüfung zu E4.3): jede Zeile des Kopfs, auch «alpe entfernen» und «alpe help»
    kopf_alpe = []
    for zeile in text.splitlines()[1:]:
        if not zeile.startswith("#"):
            break
        kopf_alpe.append(zeile[2:] if zeile.startswith("# ") else zeile[1:])
    aus, aufrufe = alpe("help", ALPE_DIENST=os.path.join(tmp, "gibt-es-nicht"))
    check(aus.returncode == 0 and aus.stdout.splitlines()[:len(kopf_alpe)] == kopf_alpe
          and any("alpe entfernen" in z for z in kopf_alpe) and any("alpe help" in z for z in kopf_alpe),
          "help: der ganze Kopf, mit «alpe entfernen» und «alpe help» (%d Zeilen)" % len(kopf_alpe), aus.stdout[-500:])

    # E4.8d (Plan 0.8 Nr. 57): «alpe restore» entpackt nie über die Sicherungen unter ~/.config/alpe
    konf = os.path.join(heim, ".config")
    heute = {
        "alpe/settings.json": "heute\n",
        "alpe/design-sicherung/20260101-000000/settings.json": "sicherung von heute\n",
        "alpe/umzug-1.1/protokoll.json": "protokoll von heute\n",
    }
    for name, inhalt in heute.items():
        os.makedirs(os.path.dirname(os.path.join(konf, name)), exist_ok=True)
        with open(os.path.join(konf, name), "w", encoding="utf-8") as handle:
            handle.write(inhalt)

    def summen():
        werte = {}
        for ordner in ("alpe/design-sicherung", "alpe/umzug-1.1"):
            for basis_ordner, _dirs, namen in os.walk(os.path.join(konf, ordner)):
                for n in namen:
                    p = os.path.join(basis_ordner, n)
                    werte[p] = hashlib.sha256(open(p, "rb").read()).hexdigest()
        return werte

    vorher_summen = summen()
    archiv = os.path.join(tmp, "sicherung.tar.gz")
    with tarfile.open(archiv, "w:gz") as tar:
        for name, inhalt in (
                (".config/alpe/settings.json", "aus dem archiv\n"),
                (".config/kwinrulesrc", "[General]\ncount=0\n"),
                (".config/alpe/design-sicherung/20260101-000000/settings.json", "sicherung aus dem archiv\n"),
                (".config/alpe/design-sicherung/20250101-000000/neu.json", "neu aus dem archiv\n"),
                ("./.config/alpe/umzug-1.1/protokoll.json", "protokoll aus dem archiv\n"),
                ("./.config/alpe/umzug-1.1/fertig", "")):
            daten = inhalt.encode("utf-8")
            info = tarfile.TarInfo(name)
            info.size = len(daten)
            tar.addfile(info, io.BytesIO(daten))

    aus, aufrufe = alpe("restore", archiv, eingabe="n\n", ALPE_DIENST=dienst)
    check(aus.returncode == 0 and "abgebrochen" in aus.stdout
          and open(os.path.join(konf, "alpe/settings.json")).read() == "heute\n" and summen() == vorher_summen,
          "restore, Antwort «n»: nichts entpackt", [aus.returncode, aus.stdout])
    check("Bleibt unberührt" in aus.stdout and "~/.config/alpe/design-sicherung/20260101-000000/settings.json" in aus.stdout
          and "~/.config/alpe/umzug-1.1/protokoll.json" in aus.stdout
          and aus.stdout.index("~/.config/alpe/settings.json") < aus.stdout.index("Bleibt unberührt"),
          "restore nennt die ausgelassenen Sicherungen getrennt vom Inhalt, der zurückkommt", aus.stdout)

    aus, aufrufe = alpe("restore", archiv, eingabe="j\n", ALPE_DIENST=dienst)
    check(aus.returncode == 0 and "zurückgespielt" in aus.stdout, "restore, Antwort «j»: zurückgespielt", [aus.returncode, aus.stdout, aus.stderr])
    check(open(os.path.join(konf, "alpe/settings.json")).read() == "aus dem archiv\n"
          and open(os.path.join(konf, "kwinrulesrc")).read() == "[General]\ncount=0\n",
          "restore: Einstellungen aus dem Archiv zurück")
    check(summen() == vorher_summen, "restore: Sicherungen unter ~/.config/alpe bytegleich, nichts darin neu angelegt",
          sorted(set(summen()) ^ set(vorher_summen)))
    check(not os.path.exists(os.path.join(konf, "alpe/design-sicherung/20250101-000000"))
          and not os.path.exists(os.path.join(konf, "alpe/umzug-1.1/fertig")),
          "restore: keine neuen Ordner oder Marken in den Sicherungen (auch nicht mit «./» im Namen)")
    check(any(n.startswith("alpe-sicherung-vor-restore-") for n in os.listdir(heim)), "restore: jetziger Stand vorher gesichert")

    # E4.8d-2 (Plan 0.8 Nr. 149 (3)): auch plugins.beiseite/ und überall die Namensmuster aus 7.4 Schritt 6 – vorhandene
    # Sicherungen bleiben bytegleich, fehlende entstehen nicht; übriger Inhalt kommt zurück
    # alpe-namen-ausnahme: umzug-ende – Sicherungsnamen von 1.0 in den Testdaten (die Marke gilt nur der Namensprüfung;
    # der Schutz dieser Namen bleibt auch nach Umzug-Ende)
    vorhanden = {
        "alpe/plugins.beiseite/20260101-000000/alpeSport/plugin.json": "beiseite von heute\n",
        "hypr/.alpe-backups/2026-01-01_00-00-00/hyprland.lua": "-- von heute\n",
        "fastfetch/config.jsonc.vor-alpe": "vor alpe von heute\n",
        "kitty/kitty.conf.bak": "bak von heute\n",
        # K7 der Prüfung zu bd1cec4: die Sicherung von «bootstrap.sh --undo» im Ordner, den backup einpackt
        "systemd/user/dms.service.d/alpe.conf.vor-undo": "vor-undo von heute\n",
    }
    neu_verboten = ["alpe/plugins.beiseite/20250101-000000/neu.json", "hypr/.dms-backups/x/binds.lua",
                    "hypr/hyprlock.conf.vor-alpe-1.1", "fastfetch/config.jsonc.vor-alpe-20250101-000000",
                    "kitty/kitty.conf.vor-umzug", "gtk-3.0/settings.ini.dms-backup", "gtk-3.0/settings.ini.alpe-backup",
                    "alt.bak/drin.txt", "kitty/kitty.conf.vor-undo"]
    # alpe-namen-ausnahme: umzug-ende
    for name, inhalt in vorhanden.items():
        os.makedirs(os.path.dirname(os.path.join(konf, name)), exist_ok=True)
        with open(os.path.join(konf, name), "w", encoding="utf-8") as handle:
            handle.write(inhalt)
    archiv2 = os.path.join(tmp, "sicherung-2.tar.gz")
    with tarfile.open(archiv2, "w:gz") as tar:
        for name in list(vorhanden) + neu_verboten + ["kitty/kitty.conf"]:
            daten = ("aus dem archiv: %s\n" % name).encode("utf-8")
            info = tarfile.TarInfo(".config/" + name)
            info.size = len(daten)
            tar.addfile(info, io.BytesIO(daten))
    aus, aufrufe = alpe("restore", archiv2, eingabe="j\n", ALPE_DIENST=dienst)
    geaendert = [n for n, inhalt in vorhanden.items()
                 if not os.path.isfile(os.path.join(konf, n)) or open(os.path.join(konf, n), encoding="utf-8").read() != inhalt]
    entstanden = [n for n in neu_verboten if os.path.lexists(os.path.join(konf, n))]
    check(aus.returncode == 0 and not geaendert and not entstanden
          and open(os.path.join(konf, "kitty/kitty.conf"), encoding="utf-8").read() == "aus dem archiv: kitty/kitty.conf\n",
          "E4.8d-2: restore lässt plugins.beiseite/ und die Namensmuster aus 7.4 Schritt 6 aus (bytegleich, nichts neu), "
          "der übrige Inhalt kommt zurück", [aus.stdout[-800:], geaendert, entstanden])
    gezeigt = aus.stdout.split("Bleibt unberührt", 1)
    check(len(gezeigt) == 2 and all("~/.config/" + n in gezeigt[1] for n in list(vorhanden) + neu_verboten)
          and "~/.config/kitty/kitty.conf\n" in gezeigt[0] + "\n",
          "E4.8d-2: restore nennt alle ausgelassenen Einträge unter «Bleibt unberührt»", aus.stdout[-1500:])

    # E4.16 (Plan 6.6; Auftrag vom 02.12.2026, 1.3): alpe backup – Orte von 1.1 dazu, die von 1.0 bleiben; die
    # Sicherungsordner unter ~/.config/alpe kommen nicht ins Archiv und werden genannt
    zustand = os.path.join(heim, ".local", "state")
    # alpe-namen-ausnahme: umzug-ende – Orte von 1.0, die backup bis Umzug-Ende mitnimmt
    for pfad, inhalt in ((os.path.join(konf, "hypr", "alpe", "colors.lua"), "-- von Alpe\n"),
                         (os.path.join(konf, "systemd", "user", "alpe.service.d", "kde.conf"), "[Service]\n"),
                         (os.path.join(zustand, "alpe", "session.json"), "{}\n"),
                         (os.path.join(konf, "dms", "settings.json"), "{}\n"),
                         (os.path.join(konf, "alpe", "design-sicherung", "20260101-000000", "kwinrc"), "sicherung\n")):
        # alpe-namen-ausnahme: umzug-ende
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        with open(pfad, "w", encoding="utf-8") as handle:
            handle.write(inhalt)
    archiv3 = os.path.join(tmp, "backup-e416.tar.gz")
    aus, aufrufe = alpe("backup", archiv3, ALPE_DIENST=dienst)
    namen = []
    if os.path.isfile(archiv3):
        with tarfile.open(archiv3) as tar:
            namen = tar.getnames()
    # alpe-namen-ausnahme: umzug-ende – Orte von 1.0 im Archiv
    erwartet = [".config/alpe/settings.json", ".config/hypr/alpe/colors.lua", ".config/systemd/user/alpe.service.d/kde.conf",
                ".local/state/alpe/session.json", ".config/dms/settings.json"]
    # alpe-namen-ausnahme: umzug-ende
    sicherung_im_archiv = [n for n in namen if re.match(r"\.config/alpe/(design-sicherung|umzug-1\.1|plugins\.beiseite)(/|$)", n)]
    check(aus.returncode == 0 and all(n in namen for n in erwartet) and not sicherung_im_archiv,
          "E4.16: backup nimmt die Orte von 1.1 und von 1.0 mit, die Sicherungsordner unter ~/.config/alpe nicht",
          [aus.stdout[-600:], [n for n in erwartet if n not in namen], sicherung_im_archiv])
    check("nicht eingepackt" in aus.stdout and all("~/.config/alpe/" + d in aus.stdout
                                                    for d in ("design-sicherung", "umzug-1.1", "plugins.beiseite")),
          "E4.16: backup nennt die Sicherungsordner, die es nicht einpackt", aus.stdout[-600:])
    check(os.path.isfile(os.path.join(konf, "alpe", "design-sicherung", "20260101-000000", "kwinrc")),
          "E4.16: die Sicherungsordner bleiben, wo sie sind")
    # (umzug-1.1/ und plugins.beiseite/ stammen aus den Restore-Fällen davor im selben Temp-HOME)

    # N1 (Plan 0.8 Nr. 151 (3)): backup packt entwicklung.conf und layout.vorher*.json nicht ein (nennt den Drop-in),
    # restore entpackt nie darüber, legt sie nicht neu an und ruft nach dem Entpacken daemon-reload
    dropin_d = os.path.join(konf, "systemd", "user", "alpe.service.d")
    entw_conf = os.path.join(dropin_d, "entwicklung.conf")
    zustand_alpe = os.path.join(zustand, "alpe")
    for pfad, inhalt in ((entw_conf, "# entwicklung von heute\n"), (os.path.join(dropin_d, "kde.conf"), "[Service]\n# heute\n"),
                         (os.path.join(zustand_alpe, "layout.vorher.json"), "{\"heute\": 1}\n")):
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        with open(pfad, "w", encoding="utf-8") as handle:
            handle.write(inhalt)
    archiv4 = os.path.join(tmp, "backup-n1.tar.gz")
    aus, aufrufe = alpe("backup", archiv4, ALPE_DIENST=dienst)
    namen = []
    if os.path.isfile(archiv4):
        with tarfile.open(archiv4) as tar:
            namen = tar.getnames()
    check(aus.returncode == 0 and ".config/systemd/user/alpe.service.d/kde.conf" in namen
          and not [n for n in namen if n.endswith("entwicklung.conf") or "layout.vorher" in n],
          "N1: backup packt den übrigen Drop-in-Ordner ein, entwicklung.conf und layout.vorher*.json nicht",
          [aus.stdout[-600:], namen])
    check("nicht eingepackt (Entwicklungsmodus" in aus.stdout
          and "~/.config/systemd/user/alpe.service.d/entwicklung.conf" in aus.stdout,
          "N1: backup nennt den Drop-in des Entwicklungsmodus, den es nicht einpackt", aus.stdout[-600:])
    check(open(entw_conf, encoding="utf-8").read() == "# entwicklung von heute\n", "N1: backup lässt entwicklung.conf, wo sie ist")

    # Archiv von vor N1 (mit entwicklung.conf) und mit Sicherungen des Sperr-Layouts
    archiv5 = os.path.join(tmp, "sicherung-n1.tar.gz")
    with tarfile.open(archiv5, "w:gz") as tar:
        for name, inhalt in ((".config/systemd/user/alpe.service.d/entwicklung.conf", "# entwicklung aus dem archiv\n"),
                             (".config/systemd/user/alpe.service.d/kde.conf", "[Service]\n# aus dem archiv\n"),
                             ("./.local/state/alpe/layout.vorher.json", "{\"archiv\": 1}\n"),
                             (".local/state/alpe/layout.vorher-20260101-000000.json", "{\"archiv\": 2}\n"),
                             (".local/state/alpe/session.json", "{\"archiv\": 3}\n")):
            daten = inhalt.encode("utf-8")
            info = tarfile.TarInfo(name)
            info.size = len(daten)
            tar.addfile(info, io.BytesIO(daten))
    aus, aufrufe = alpe("restore", archiv5, eingabe="n\n", ALPE_DIENST=dienst)
    check(aus.returncode == 0 and "systemctl --user daemon-reload" not in aufrufe
          and open(os.path.join(dropin_d, "kde.conf"), encoding="utf-8").read() == "[Service]\n# heute\n",
          "N1: restore, Antwort «n»: nichts entpackt, kein daemon-reload", [aus.stdout[-600:], aufrufe])
    aus, aufrufe = alpe("restore", archiv5, eingabe="j\n", ALPE_DIENST=dienst)
    check(aus.returncode == 0 and "zurückgespielt" in aus.stdout
          and open(os.path.join(dropin_d, "kde.conf"), encoding="utf-8").read() == "[Service]\n# aus dem archiv\n"
          and open(os.path.join(zustand_alpe, "session.json"), encoding="utf-8").read() == "{\"archiv\": 3}\n",
          "N1: restore spielt den übrigen Drop-in und session.json zurück", [aus.stdout[-800:], aus.stderr[-400:]])
    check(open(entw_conf, encoding="utf-8").read() == "# entwicklung von heute\n"
          and open(os.path.join(zustand_alpe, "layout.vorher.json"), encoding="utf-8").read() == "{\"heute\": 1}\n"
          and not os.path.lexists(os.path.join(zustand_alpe, "layout.vorher-20260101-000000.json")),
          "N1: restore entpackt nie über entwicklung.conf und layout.vorher*.json und legt keine neue an",
          sorted(os.listdir(zustand_alpe)))
    gezeigt = aus.stdout.split("Bleibt unberührt", 1)
    check(len(gezeigt) == 2 and all(n in gezeigt[1] for n in ("~/.config/systemd/user/alpe.service.d/entwicklung.conf",
                                                              "~/.local/state/alpe/layout.vorher.json",
                                                              "~/.local/state/alpe/layout.vorher-20260101-000000.json")),
          "N1: restore nennt entwicklung.conf und die Layout-Sicherungen unter «Bleibt unberührt»", aus.stdout[-1000:])
    reload_nach = [i for i, a in enumerate(aufrufe) if a == "systemctl --user daemon-reload"]
    check(len(reload_nach) == 1 and not [a for a in aufrufe if " restart" in a or " start " in a or " stop " in a],
          "N1: restore ruft nach dem Entpacken genau einmal daemon-reload, startet nichts", aufrufe)
    # ohne entwicklung.conf auf dem Rechner entsteht auch keine aus dem Archiv
    os.remove(entw_conf)
    aus, aufrufe = alpe("restore", archiv5, eingabe="j\n", ALPE_DIENST=dienst)
    check(aus.returncode == 0 and not os.path.lexists(entw_conf),
          "N1: restore legt entwicklung.conf auch dann nicht an, wenn es keine gibt", [aus.stdout[-600:], os.listdir(dropin_d)])
    # Stand wie nach E4.16 für die Fälle danach
    for pfad, inhalt in ((os.path.join(dropin_d, "kde.conf"), "[Service]\n"), (os.path.join(zustand_alpe, "session.json"), "{}\n")):
        with open(pfad, "w", encoding="utf-8") as handle:
            handle.write(inhalt)
    for pfad in (entw_conf, os.path.join(zustand_alpe, "layout.vorher.json")):
        if os.path.lexists(pfad):
            os.remove(pfad)

    # E4.9 (Plan 6.5, 6.7; Aufteilung vom 27.11.2026, Zeile E4.9; Auftrag vom 02.12.2026, 1.3): alpe entwicklung ein|aus.
    # make als Attrappe über ALPE_MAKE (hält den Aufruf fest; «dienst» legt BUILD/alpe-dienst an, «sperrpaket»
    # BUILD/plasma/org.alpe.desktop mit Marke; ATTRAPPE_MAKE_FEHLER lässt den Bau scheitern); systemctl wie oben.
    skript(os.path.join(stubs, "make"),
           'echo "make $*" >> "%s"\n'
           'b=""; z=""; for a; do case "$a" in BUILD=*) b="${a#BUILD=}" ;; dienst|sperrpaket) z="$a" ;; esac; done\n'
           '[ -n "${ATTRAPPE_MAKE_FEHLER-}" ] && [ "$z" = dienst ] && exit 2\n'
           'case "$z" in\n'
           'dienst) mkdir -p "$b" && printf "#!/bin/sh\\necho %%s\\n" "${ATTRAPPE_BAU:-neu}" > "$b/alpe-dienst" && chmod +x "$b/alpe-dienst" ;;\n'
           'sperrpaket) mkdir -p "$b/plasma/org.alpe.desktop" && echo Alpe > "$b/plasma/org.alpe.desktop/alpe-sperrpaket"'
           ' && echo "{}" > "$b/plasma/org.alpe.desktop/metadata.json" ;;\n'
           'esac\nexit 0\n' % liste)
    skript(os.path.join(fallen, "make"), 'echo "FALLE make $*" >> "%s"\nexit 1\n' % liste)
    entw = dict(ALPE_MAKE=os.path.join(stubs, "make"), ALPE_DIENST=dienst)
    repo = os.path.join(tmp, "repo")
    for name in ("core/go.mod", "shell/shell.qml", "Makefile"):
        os.makedirs(os.path.dirname(os.path.join(repo, name)), exist_ok=True)
        open(os.path.join(repo, name), "w").write("\n")
    dropin_e = os.path.join(konf, "systemd", "user", "alpe.service.d", "entwicklung.conf")
    bau_e = os.path.join(heim, ".local", "lib", "alpe", "alpe-dienst")
    sperr_e = os.path.join(heim, ".local", "share", "plasma", "shells", "org.alpe.desktop")

    def lies(pfad):
        return open(pfad, encoding="utf-8").read() if os.path.isfile(pfad) else None

    aus, aufrufe = alpe("entwicklung", "ein", os.path.join(tmp, "kein-repo"), **entw)
    check(aus.returncode == 1 and "Kein Alpe-Repository" in aus.stdout and not os.path.exists(dropin_e) and aufrufe == [],
          "E4.9: entwicklung ein ohne Repository: Abbruch, nichts gebaut, kein Drop-in", [aus.stdout, aufrufe])
    leer_repo = os.path.join(tmp, "repo mit leer")
    shutil.copytree(repo, leer_repo)
    aus, aufrufe = alpe("entwicklung", "ein", leer_repo, **entw)
    check(aus.returncode == 1 and "Leerzeichen oder Sonderzeichen" in aus.stdout and not os.path.exists(dropin_e) and aufrufe == [],
          "E4.9: Pfad mit Leerzeichen: Abbruch vor dem Bau (der Drop-in nimmt nur Pfade ohne Leer- und Sonderzeichen)",
          [aus.stdout, aufrufe])
    aus, aufrufe = alpe("entwicklung", "ein", repo, **entw)
    soll = ("# Angelegt von «alpe entwicklung ein», entfernt von «alpe entwicklung aus» (Alpe, Plan 6.5)\n[Service]\n"
            "Environment=ALPE_SHELL_DIR=%s/shell ALPE_DIENST=%s\nEnvironment=ALPE_DISABLE_HOT_RELOAD=0\n"
            % (os.path.realpath(repo), bau_e))
    make_aufrufe = [a for a in aufrufe if a.startswith("make ")]
    check(aus.returncode == 0 and lies(dropin_e) == soll and os.access(bau_e, os.X_OK) and lies(bau_e) == "#!/bin/sh\necho neu\n"
          and len(make_aufrufe) == 1
          and re.fullmatch(r"make -C %s --no-print-directory dienst BUILD=%s/bau\.\w{6}"
                           % (re.escape(os.path.realpath(repo)), re.escape(os.path.dirname(bau_e))), make_aufrufe[0])
          and "systemctl --user daemon-reload" in aufrufe and not [a for a in aufrufe if " restart" in a or " start " in a]
          and sorted(os.listdir(os.path.dirname(bau_e))) == ["alpe-dienst"],
          "E4.9: entwicklung ein: Bau über make dienst in einen neuen Ordner, dann umgeschaltet; Drop-in nur mit "
          "Environment=ALPE_SHELL_DIR/ALPE_DIENST; daemon-reload, kein Neustart; kein Bauordner übrig",
          [aus.stdout, lies(dropin_e), aufrufe])
    check(not os.path.exists(sperr_e), "E4.9: ohne KDE keine Nutzerkopie des Sperrpakets")
    # N3 (Plan 0.8 Nr. 151 (2)): die Unit setzt ALPE_DISABLE_HOT_RELOAD=1, entwicklung.conf hebt es wieder auf. Wie systemd:
    # Environment= der Unit, dann der Drop-ins in ihrer Reihenfolge, die letzte Zuweisung gilt; shell.qml schaltet Hot
    # Reload nur bei «1» oder «true» ab.
    def wirksam(*texte):
        werte = {}
        for t in texte:
            for zeile in (t or "").splitlines():
                if zeile.startswith("Environment="):
                    for paar in zeile[len("Environment="):].split():
                        k, _, v = paar.partition("=")
                        werte[k] = v
        return werte
    unit_text = open(os.path.join(REPO, "packaging", "systemd", "alpe.service"), encoding="utf-8").read()
    shell_qml = open(os.path.join(REPO, "shell", "shell.qml"), encoding="utf-8").read()
    abschalten = re.search(r'disableHotReload: Quickshell\.env\("ALPE_DISABLE_HOT_RELOAD"\) === "1" \|\| '
                           r'Quickshell\.env\("ALPE_DISABLE_HOT_RELOAD"\) === "true"', shell_qml)
    check(wirksam(unit_text).get("ALPE_DISABLE_HOT_RELOAD") == "1"
          and wirksam(unit_text, lies(dropin_e)).get("ALPE_DISABLE_HOT_RELOAD") == "0" and abschalten,
          "N3: alpe.service schaltet Hot Reload ab, entwicklung.conf hebt den Wert wieder auf (0 = Hot Reload an)",
          [wirksam(unit_text), wirksam(unit_text, lies(dropin_e)), bool(abschalten)])
    # doctor liest den Drop-in so, wie E4.14a ihn erwartet
    dir_doctor = re.search(r'ALPE_SHELL_DIR=([^ "]*)', lies(dropin_e) or "")
    check(dir_doctor is not None and dir_doctor.group(1) == os.path.realpath(repo) + "/shell",
          "E4.9: der Drop-in passt zum Leser in doctor_dienst (ALPE_SHELL_DIR=[^ \"]*)", lies(dropin_e))
    # Bau scheitert: Dienst und Drop-in bleiben, wie sie sind
    vorher_bau = lies(bau_e)
    aus, aufrufe = alpe("entwicklung", "ein", repo, ATTRAPPE_MAKE_FEHLER="1", ATTRAPPE_BAU="anders", **entw)
    check(aus.returncode == 1 and "Bau fehlgeschlagen" in aus.stdout and lies(bau_e) == vorher_bau and lies(dropin_e) == soll
          and "systemctl --user daemon-reload" not in aufrufe and sorted(os.listdir(os.path.dirname(bau_e))) == ["alpe-dienst"],
          "E4.9: scheitert der Bau, bleibt der bisherige Stand (Dienst, Drop-in), kein Bauordner übrig", [aus.stdout, aufrufe])
    # KDE: Nutzerkopie des Sperrpakets nur über make sperrpaket; eine Kopie ohne Marke (1.0) bleibt
    os.makedirs(sperr_e)
    open(os.path.join(sperr_e, "metadata.json"), "w").write('{"alt": 1}\n')
    aus, aufrufe = alpe("entwicklung", "ein", repo, XDG_CURRENT_DESKTOP="KDE", **entw)
    check(aus.returncode == 0 and "ohne Marke" in aus.stdout and lies(os.path.join(sperr_e, "metadata.json")) == '{"alt": 1}\n'
          and not [a for a in aufrufe if " sperrpaket " in a],
          "E4.9: KDE, Nutzerkopie ohne Marke: nicht ersetzt, kein make sperrpaket", [aus.stdout, aufrufe])
    shutil.rmtree(sperr_e)
    aus, aufrufe = alpe("entwicklung", "ein", repo, XDG_CURRENT_DESKTOP="KDE", **entw)
    check(aus.returncode == 0 and os.path.isfile(os.path.join(sperr_e, "alpe-sperrpaket"))
          and os.path.isfile(os.path.join(sperr_e, "alpe-entwicklung")) and any(" sperrpaket BUILD=" in a for a in aufrufe)
          and sorted(os.listdir(os.path.dirname(bau_e))) == ["alpe-dienst"],
          "E4.9: KDE: Nutzerkopie über make sperrpaket (Marke) und als die von alpe entwicklung gekennzeichnet",
          [aus.stdout, aufrufe])
    # fremder Drop-in gleichen Namens: Abbruch, nichts geändert
    with open(dropin_e, "w", encoding="utf-8") as handle:
        handle.write("[Service]\nEnvironment=FREMD=1\n")
    aus, aufrufe = alpe("entwicklung", "ein", repo, **entw)
    check(aus.returncode == 1 and lies(dropin_e) == "[Service]\nEnvironment=FREMD=1\n" and aufrufe == [],
          "E4.9: fremder entwicklung.conf: Abbruch, nichts geändert", [aus.stdout, aufrufe])
    aus, aufrufe = alpe("entwicklung", "aus", **entw)
    check(lies(dropin_e) == "[Service]\nEnvironment=FREMD=1\n" and "bleibt" in aus.stdout,
          "E4.9: entwicklung aus lässt einen fremden Drop-in stehen", aus.stdout)
    with open(dropin_e, "w", encoding="utf-8") as handle:
        handle.write(soll)
    aus, aufrufe = alpe("entwicklung", "aus", **entw)
    check(aus.returncode == 0 and not os.path.lexists(dropin_e) and not os.path.lexists(bau_e) and not os.path.exists(sperr_e)
          and "systemctl --user daemon-reload" in aufrufe and not [a for a in aufrufe if " restart" in a or " stop " in a],
          "E4.9: entwicklung aus: Drop-in, Bau und die eigene Nutzerkopie weg, daemon-reload, kein Neustart",
          [aus.stdout, aufrufe])
    # eine Nutzerkopie mit Marke, aber ohne alpe-entwicklung (Weg ohne Paket) bleibt bei ein und aus
    os.makedirs(sperr_e)
    open(os.path.join(sperr_e, "alpe-sperrpaket"), "w").write("Alpe\n")
    aus, aufrufe = alpe("entwicklung", "ein", repo, XDG_CURRENT_DESKTOP="KDE", **entw)
    check(aus.returncode == 0 and sorted(os.listdir(sperr_e)) == ["alpe-sperrpaket"] and "Weg ohne Paket" in aus.stdout,
          "E4.9: Nutzerkopie vom Weg ohne Paket: nicht ersetzt", aus.stdout)
    aus, aufrufe = alpe("entwicklung", "aus", **entw)
    check(sorted(os.listdir(sperr_e)) == ["alpe-sperrpaket"], "E4.9: entwicklung aus lässt die Nutzerkopie vom Weg ohne Paket")
    shutil.rmtree(sperr_e)

    # E4.10 (Plan 6.6, Nr. 101; Nachführung vom 28.11.2026 Z. 486): alpe update. git, paru und sudo über ALPE_GIT,
    # ALPE_PARU, ALPE_SUDO als Attrappen (halten den Aufruf fest, führen nichts aus); /proc/self/cgroup über ALPE_PROC_CGROUP.
    for name, rumpf in (("git", '[ -n "${ATTRAPPE_GIT_FEHLER-}" ] && exit 1\n'), ("paru", '[ -n "${ATTRAPPE_PARU_FEHLER-}" ] && exit 1\n'),
                        ("sudo", "")):
        skript(os.path.join(stubs, name), 'echo "%s $*" >> "%s"\n%sexit 0\n' % (name, liste, rumpf))
    skript(os.path.join(fallen, "paru"), 'echo "FALLE paru $*" >> "%s"\nexit 1\n' % liste)
    cg_e = os.path.join(tmp, "cgroup-update")
    open(cg_e, "w").write("0::/user.slice/user-1000.slice/user@1000.service/app.slice/app-kitty.scope\n")
    upd = dict(entw, ALPE_GIT=os.path.join(stubs, "git"), ALPE_PARU=os.path.join(stubs, "paru"),
               ALPE_SUDO=os.path.join(stubs, "sudo"), ALPE_PROC_CGROUP=cg_e)
    aus, aufrufe = alpe("update", "alt.tar.gz", **upd)
    check(aus.returncode == 2 and aufrufe == [], "E4.10: update mit Archiv: Aufruf abgelehnt (der Archiv-Weg entfällt)", aus.stdout)
    aus, aufrufe = alpe("update", **upd)
    check(aus.returncode == 1 and "ist ein Repository, aber nicht im Entwicklungsmodus" in aus.stdout and aufrufe == [],
          "E4.10/E4.17: update im Repository ohne Entwicklungsmodus: Abbruch mit Hinweis, nichts aufgerufen", [aus.stdout, aufrufe])
    # Entwicklungsmodus
    aus, aufrufe = alpe("entwicklung", "ein", repo, **entw)
    rr = os.path.realpath(repo)
    aus, aufrufe = alpe("update", ATTRAPPE_AKTIV="0", **upd)
    reihe = [a.split(" BUILD=")[0] for a in aufrufe if a.startswith(("systemctl", "git", "make"))]
    check(aus.returncode == 0 and reihe == ["systemctl --user is-active --quiet alpe.service", "systemctl --user stop alpe.service",
                                           "git -C %s pull --ff-only" % rr, "make -C %s --no-print-directory dienst" % rr,
                                           "systemctl --user daemon-reload", "systemctl --user start alpe.service"],
          "E4.10: Entwicklungsmodus: anhalten, git pull im Repository aus dem Drop-in, Neubau über entwicklung ein, wieder "
          "starten", [aus.stdout[-600:], aufrufe])
    aus, aufrufe = alpe("update", ATTRAPPE_AKTIV="0", ATTRAPPE_GIT_FEHLER="1", **upd)
    check(aus.returncode == 1 and "git pull fehlgeschlagen" in aus.stdout and not [a for a in aufrufe if a.startswith("make")]
          and aufrufe[-1] == "systemctl --user start alpe.service",
          "E4.10: git pull scheitert: nichts gebaut, Alpe wieder gestartet, Rückgabewert 1", [aus.stdout, aufrufe])
    aus, aufrufe = alpe("update", **upd)
    check(aus.returncode == 0 and not [a for a in aufrufe if " stop " in a or " start " in a]
          and any(a.startswith("git -C") for a in aufrufe),
          "E4.10: Entwicklungsmodus, Alpe läuft nicht: kein stop, kein start", aufrufe)
    open(cg_e, "w").write("0::/user.slice/user-1000.slice/user@1000.service/app.slice/alpe.service\n")
    aus, aufrufe = alpe("update", ATTRAPPE_AKTIV="0", **upd)
    check(aus.returncode == 1 and "läuft in alpe.service" in aus.stdout and not [a for a in aufrufe if " stop " in a or a.startswith("git")],
          "E4.10: aus einem Terminal in alpe.service: Abbruch, nichts angehalten", [aus.stdout, aufrufe])
    open(cg_e, "w").write("0::/user.slice/user-1000.slice/user@1000.service/app.slice/app-kitty.scope\n")
    aus, aufrufe = alpe("entwicklung", "aus", **entw)
    # Paket (Werkzeug unter <PREFIX>/share/alpe): Arch über paru, Fedora über sudo dnf, danach alpe einrichten
    paket_tools = os.path.join(tmp, "paket-update", "usr", "share", "alpe", "tools")
    os.makedirs(paket_tools)
    shutil.copy(ALPE, os.path.join(paket_tools, "alpe"))
    skript(os.path.join(paket_tools, "einrichten.sh"), 'echo "einrichten $*" >> "%s"\nexit "${ATTRAPPE_EINRICHTEN:-0}"\n' % liste)
    paket_alpe = os.path.join(paket_tools, "alpe")
    aus, aufrufe = alpe("update", skript_pfad=paket_alpe, **upd)
    # Plan 0.8 Nr. 158 (2) (H12 (b)): «alpe einrichten» mit --hypr-zeigen – den Schritt Hyprland nur zeigen, nicht fragen
    check(aus.returncode == 0 and aufrufe == ["paru -S alpe-shell", "einrichten --hypr-zeigen"] and "alpe restart" in aus.stdout,
          "E4.10, Nr. 158 (2): Paket (Arch): paru -S alpe-shell, danach alpe einrichten --hypr-zeigen, kein Neustart",
          [aus.stdout, aufrufe])
    letzte = aus.stdout.rstrip().splitlines()[-1] if aus.stdout.strip() else ""
    check(letzte == "Die laufende Shell lädt die neue Fassung nicht von selbst – danach: alpe restart",
          "N3: update im Paketweg nennt zuletzt «alpe restart» (Hot Reload in alpe.service aus)", aus.stdout[-400:])
    aus, aufrufe = alpe("update", skript_pfad=paket_alpe, ATTRAPPE_PARU_FEHLER="1", **upd)
    check(aus.returncode == 1 and aufrufe == ["paru -S alpe-shell"], "E4.10: paru scheitert: kein einrichten, Rückgabewert 1", aufrufe)
    # Nachtlauf vom 13.12.2026, Teil 3.4 (0.8 Nr. 161 (15)): wie get.sh – ohne paru mit yay; ohne beide der Weg von Hand,
    # Rückgabewert 1, nichts aufgerufen
    skript(os.path.join(stubs, "yay"), 'echo "yay $*" >> "%s"\nexit 0\n' % liste)
    ohne_paru = dict(upd, ALPE_PARU=os.path.join(stubs, "fehlt-paru"), ALPE_YAY=os.path.join(stubs, "yay"))
    aus, aufrufe = alpe("update", skript_pfad=paket_alpe, **ohne_paru)
    check(aus.returncode == 0 and aufrufe == ["yay -S alpe-shell", "einrichten --hypr-zeigen"] and "== yay -S alpe-shell" in aus.stdout,
          "Teil 3.4, Nr. 161 (15): ohne paru aktualisiert alpe update mit yay, danach alpe einrichten", [aus.stdout[-400:], aufrufe])
    ohne_beide = dict(upd, ALPE_PARU=os.path.join(stubs, "fehlt-paru"), ALPE_YAY=os.path.join(stubs, "fehlt-yay"))
    aus, aufrufe = alpe("update", skript_pfad=paket_alpe, **ohne_beide)
    check(aus.returncode == 1 and aufrufe == [] and "weder paru noch yay" in aus.stdout and "makepkg" in aus.stdout,
          "Teil 3.4: ohne paru und yay nennt alpe update den Weg von Hand, Rückgabewert 1, nichts aufgerufen",
          [aus.stdout[-400:], aufrufe])
    aus, aufrufe = alpe("update", skript_pfad=paket_alpe, ATTRAPPE_EINRICHTEN="1", **upd)
    check(aus.returncode == 1 and "meldete einen Fehler" in aus.stdout,
          "E4.10: einrichten endet mit 1 (etwa Nutzer von 1.0): update meldet das", aus.stdout)
    # K26 der Prüfung zu D4.5: 3–5 von «alpe einrichten» (Hyprland nicht eingerichtet) sind ein Hinweis, kein Fehler;
    # 2 bleibt ein Fehler
    k26 = []
    for rc_e, erwartet_rc in (("3", 0), ("4", 0), ("5", 0), ("2", 1)):
        aus, aufrufe = alpe("update", skript_pfad=paket_alpe, ATTRAPPE_EINRICHTEN=rc_e, **upd)
        hinweis = "Hinweis: Hyprland ist noch nicht für Alpe eingerichtet" in aus.stdout
        if not (aus.returncode == erwartet_rc and hinweis == (erwartet_rc == 0)
                and ("meldete einen Fehler" in aus.stdout) == (erwartet_rc == 1)
                and (erwartet_rc == 1 or "danach: alpe restart" in aus.stdout)):
            k26.append((rc_e, aus.returncode, aus.stdout[-500:]))
    check(k26 == [], "K26 (D4.5): «alpe update» – einrichten endet mit 3, 4 oder 5: Hinweis, Rückgabewert 0, «alpe restart» "
                     "genannt; mit 2: Fehler (1)", k26)
    fed = dict(upd, ALPE_PACMAN=os.path.join(tmp, "kein-pacman"), ALPE_DNF=os.path.join(stubs, "dnf"))
    aus, aufrufe = alpe("update", skript_pfad=paket_alpe, **fed)
    check(aus.returncode == 0 and aufrufe == ["sudo %s upgrade alpe-shell" % os.path.join(stubs, "dnf"),
                                              "einrichten --hypr-zeigen"],
          "E4.10, Nr. 158 (2): Paket (Fedora): sudo dnf upgrade alpe-shell, danach alpe einrichten --hypr-zeigen",
          [aus.stdout, aufrufe])
    # Weg ohne Paket (unter ~, von get.sh --aus-quelle): Abbruch mit den Handgriffen; «alpe update» dafür kommt nach 1.1
    ohne_tools = os.path.join(heim, ".local", "share", "alpe", "tools")
    os.makedirs(ohne_tools)
    shutil.copy(ALPE, os.path.join(ohne_tools, "alpe"))
    aus, aufrufe = alpe("update", skript_pfad=os.path.join(ohne_tools, "alpe"), **upd)
    check(aus.returncode == 1 and "Weg ohne Paket" in aus.stdout and aufrufe == [],
          "E4.10: Weg ohne Paket: Abbruch mit Meldung, nichts aufgerufen", [aus.stdout, aufrufe])
    # Plan 0.8 Nr. 157 (3): die Meldung nennt den Zeitpunkt «nach Alpe 1.1» und den Weg über get.sh --aus-quelle, nicht
    # mehr «F2» (F2 ist umgesetzt); auch kein Kommentar in tools/alpe und tools/backend.sh nennt «mit/bis F2»
    flach = " ".join(aus.stdout.split())
    # C1 der Prüfung zu Teil 2: das Repository, das get.sh baut (~/alpe bzw. $ALPE_HOME), und daemon-reload vor dem Start
    check("nach Alpe 1.1" in flach and "bash get.sh --aus-quelle" in flach and "systemctl --user stop alpe.service" in flach
          and "(~/alpe bzw. $ALPE_HOME)" in flach
          and flach.find("systemctl --user daemon-reload") > flach.find("bash get.sh --aus-quelle") > 0
          and flach.find("systemctl --user start alpe.service") > flach.find("systemctl --user daemon-reload")
          and "F2" not in aus.stdout,
          "Nr. 157 (3): Weg ohne Paket – Meldung «nach Alpe 1.1», Handgriffe über get.sh --aus-quelle, ohne «F2»", aus.stdout)
    f2_stellen = []
    for datei in ("tools/alpe", "tools/backend.sh"):
        try:
            with open(os.path.join(REPO, datei), encoding="utf-8") as handle:
                f2_stellen += ["%s:%d" % (datei, n) for n, z in enumerate(handle, 1) if re.search(r"\b(mit|bis) F2\b", z)]
        except OSError as fehler:
            f2_stellen.append("%s: %s" % (datei, fehler))
    check(f2_stellen == [], "Nr. 157 (3): kein «mit F2»/«bis F2» mehr in tools/alpe und tools/backend.sh", f2_stellen)
    shutil.rmtree(os.path.join(heim, ".local", "share", "alpe"))
    # Auflage zu E4.10: ein Repository unter ~ ohne Entwicklungsmodus ist kein «Weg ohne Paket»
    heim_repo = os.path.join(heim, "alpe-repo")
    shutil.copytree(repo, heim_repo)
    os.makedirs(os.path.join(heim_repo, "tools"))
    shutil.copy(ALPE, os.path.join(heim_repo, "tools", "alpe"))
    aus, aufrufe = alpe("update", skript_pfad=os.path.join(heim_repo, "tools", "alpe"), **upd)
    check(aus.returncode == 1 and "ist ein Repository, aber nicht im Entwicklungsmodus" in aus.stdout
          and "Weg ohne Paket" not in aus.stdout and aufrufe == [],
          "E4.10/E4.17: Repository unter ~ ohne Entwicklungsmodus: eigene Meldung, nichts aufgerufen", [aus.stdout, aufrufe])
    shutil.rmtree(heim_repo)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print("\n%s" % ("alle Prüfungen bestanden" if not failures else "%d FEHLER" % failures))
sys.exit(1 if failures else 0)
