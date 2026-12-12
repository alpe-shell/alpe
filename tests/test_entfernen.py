#!/usr/bin/env python3
"""Alpe: tools/entfernen.sh (E4.15-0, E4.15a–c, E4.8a, E4.8a-2, E4.8a-3, E4.8c-2, N4; Plan 6.6, 0.8 Nr. 57, 150, 151).

    python3 tests/test_entfernen.py

Prüft eine Kopie von tools/entfernen.sh in einem Temp-Ordner (das Skript entfernt mit --alles auch seinen eigenen
Baum; die Kopie liegt darum allein unter <tmp>/baum/tools, ohne .git und bootstrap.sh), nie gegen das laufende
System: eigenes HOME und XDG_*, eigenes XDG_RUNTIME_DIR, ohne Session-Bus und Display. systemctl, kwriteconfig6,
qdbus6, pacman und rpm kommen über ALPE_SYSTEMCTL, ALPE_KWRITECONFIG, ALPE_QDBUS, ALPE_PACMAN und ALPE_RPM als
Attrappen, die jeden Aufruf in eine Liste schreiben (ALPE_SUDO liest das Skript seit E4.15b nicht mehr; die Attrappe
bleibt als Netz). Vorne im PATH liegen Fallen unter den echten Namen (dazu sudo, dnf, kreadconfig6, loginctl):
Erreicht ein Aufruf eine Falle, ist der Test rot. E4.15-0 änderte nur den Weg zu den Programmen. E4.15a (Plan 6.6):
alpe.service früh nur «disable», «stop» als letzter Aufruf; Rückgabewert 0. E4.15b (Nachtlauf vom 28.11.2026, 3.4):
Pakete werden nur gezeigt (pacman -Rs --print), nie entfernt – kein sudo, kein -Rns, auch nicht mit --alles --ja.

E4.15c (Nachtlauf vom 01.12.2026, 1.2): vollständige Hilfe bei unbekannter Option; Zustand der Unit aus LoadState und
ActiveState (eine maskierte, aber laufende Unit wird angehalten, ohne Antwort eine eigene Meldung, ein scheiterndes
«stop» wird gemeldet); hyprland-session.target und der leere .wants-Ordner von Alpe (Fassungen aus
core/internal/config/hyprland_session_target.go; die Ordner mitgelieferter Units über ALPE_SYSTEMD_PAKETORDNER im
Temp-Ordner, nie die des Rechners); Startzeilen der Shell von 1.0 nach dem Muster von bootstrap.sh (rekursiv, mit
Optionen, ohne Sicherungen und Kommentare); --alles lässt alle Sicherungen stehen und nennt sie, spielt
fastfetch/config.jsonc.vor-alpe vor dem Löschen zurück, nimmt ~/.config/hypr/alpe nur weg, wenn nichts es mehr
einbindet, und zeigt auch das Paket alpe-shell.

E4.8a (Plan 0.8 Nr. 57): Die Sicherungen von fastfetch.py (config.json*.vor-alpe) und install.sh
(~/.local/bin/alpe.vorher) werden zurückkopiert, nicht verschoben – sie bleiben bytegleich liegen; mit --check ändert
sich nichts. E4.8a-3 (Plan 0.8 Nr. 150 (6)): Ohne jede Sicherung von fastfetch.py (fastfetch hatte vor Alpe keine
Einstellung) wird programme/fastfetch übergangen und die config.jsonc von Alpe entfernt. Nr. 150 (1): Bleibt
~/.config/hypr/alpe mit --alles, nennt das Skript die älteste hyprland.lua unter ~/.config/hypr/.alpe-backups.
"""
import hashlib
import json
import os
import pty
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
            handle.write("#!/bin/bash\n" + rumpf)
        os.chmod(pfad, 0o755)

    # pacman: «-Q PAKET» = installiert, «-Rs --print …» nennt die Pakete; rpm: «-q PAKET» = installiert
    antwort_pacman = 'case "$1" in -Rs) shift 2; for p in "$@"; do echo "$p-1.0"; done ;; esac\n'
    # systemctl: «show -p LoadState -p ActiveState alpe.service» antwortet mit $ATTRAPPE_LOADSTATE (Vorgabe loaded) und
    # $ATTRAPPE_ACTIVESTATE (Vorgabe active), mit ATTRAPPE_LEER=1 gar nicht (Benutzerbus fehlt); «disable alpe.service»
    # nimmt wie das echte den Verweis in hyprland-session.target.wants weg
    antwort_systemctl = ('case "$*" in *"show -p LoadState -p ActiveState alpe.service"*) '
                         '[ -n "${ATTRAPPE_LEER-}" ] && exit 1; '
                         'echo "LoadState=${ATTRAPPE_LOADSTATE-loaded}"; echo "ActiveState=${ATTRAPPE_ACTIVESTATE-active}" ;; '
                         '*"disable alpe.service"*) rm -f "$XDG_CONFIG_HOME/systemd/user/hyprland-session.target.wants/alpe.service" ;; '
                         # alpe-namen-ausnahme: umzug-ende – Unit von 1.0 läuft nur mit ATTRAPPE_DMS_AKTIV=1 (E4.15a-2)
                         '*"is-active --quiet dms.service"*) [ -n "${ATTRAPPE_DMS_AKTIV-}" ] || exit 3 ;; '
                         # alpe-namen-ausnahme: umzug-ende
                         'esac\n')
    for name in ("systemctl", "kwriteconfig6", "qdbus6", "pacman", "rpm", "sudo"):
        skript(os.path.join(stubs, name), 'echo "%s $*" >> "%s"\n%sexit 0\n'
               % (name, liste, {"pacman": antwort_pacman, "systemctl": antwort_systemctl}.get(name, "")))
    abfrage = "systemctl --user show -p LoadState -p ActiveState alpe.service"
    # alpe-namen-ausnahme: umzug-ende
    abfrage_alt = "systemctl --user is-active --quiet dms.service"
    # alpe-namen-ausnahme: umzug-ende
    # E4.12a: systemd-run (kde-sitzung.sh plasma-jetzt) – Aufruf festhalten, dann den Befehl nach den Optionen ausführen
    skript(os.path.join(stubs, "systemd-run"),
           'echo "systemd-run $*" >> "%s"\nwhile [ $# -gt 0 ] && [ "${1#-}" != "$1" ]; do shift; done\nexec "$@"\n' % liste)
    for name in ("systemctl", "kwriteconfig6", "qdbus6", "pacman", "rpm", "sudo", "dnf", "kreadconfig6", "loginctl",
                 "systemd-run"):
        skript(os.path.join(fallen, name), 'echo "FALLE %s $*" >> "%s"\nexit 1\n' % (name, liste))

    basis = {k: v for k, v in os.environ.items()
             if k not in ("DBUS_SESSION_BUS_ADDRESS", "WAYLAND_DISPLAY", "DISPLAY", "ALPE_SHELL_DIR", "XDG_CURRENT_DESKTOP")
             and not k.startswith("ALPE_")}
    basis.update(HOME=heim, XDG_CONFIG_HOME=heim + "/.config", XDG_DATA_HOME=heim + "/.local/share",
                 XDG_STATE_HOME=heim + "/.local/state", XDG_CACHE_HOME=heim + "/.cache", XDG_RUNTIME_DIR=lauf,
                 PATH=fallen + ":" + os.environ.get("PATH", ""))
    for name, variable in (("systemctl", "ALPE_SYSTEMCTL"), ("kwriteconfig6", "ALPE_KWRITECONFIG"), ("qdbus6", "ALPE_QDBUS"),
                           ("pacman", "ALPE_PACMAN"), ("rpm", "ALPE_RPM"), ("sudo", "ALPE_SUDO"),
                           ("systemd-run", "ALPE_SYSTEMD_RUN")):
        basis[variable] = os.path.join(stubs, name)
    # Ordner mit mitgelieferten Units: im Temp-Ordner, leer (sonst hinge der Test an /usr/lib/systemd/user des Rechners)
    paket_leer = os.path.join(tmp, "paket-leer")
    os.makedirs(paket_leer)
    basis["ALPE_SYSTEMD_PAKETORDNER"] = paket_leer

    def entfernen(*args, **extra):
        if os.path.exists(liste):
            os.remove(liste)
        # eigene Sitzung ohne steuerndes Terminal: Rückfragen ohne --ja lesen /dev/tty und dürfen das Terminal des
        # Testlaufs nie erreichen
        aus = subprocess.run(["bash", skript_kopie, *args], capture_output=True, text=True, env=dict(basis, **extra),
                             timeout=60, stdin=subprocess.DEVNULL, start_new_session=True)
        aufrufe = open(liste, encoding="utf-8").read().splitlines() if os.path.exists(liste) else []
        check(not [a for a in aufrufe if a.startswith("FALLE ")],
              "entfernen.sh %s: kein Aufruf erreicht ein echtes Programm" % " ".join(args), aufrufe)
        return aus, aufrufe

    # E4.8a: Sicherungen von fastfetch.py und install.sh im Temp-HOME
    def schreiben(pfad, inhalt):
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        with open(pfad, "w", encoding="utf-8") as handle:
            handle.write(inhalt)

    # Auflage zu E4.8a-2: eine fehlende Datei meldet sich als None (der Vergleich wird rot), statt den Test abzubrechen
    def summe(pfad):
        if not os.path.isfile(pfad):
            return None
        return hashlib.sha256(open(pfad, "rb").read()).hexdigest()

    # alpe-namen-ausnahme: umzug-ende – Merkmal von 1.0 im Temp-HOME
    # Plan 7.11 (D3.5, N1; Regel für bestehende Tests): tools/umzug.py liegt im Baum und im Temp-HOME ein Merkmal von 1.0,
    # das entfernen.sh selbst nicht anfasst (~/dux-shell mit .git und Zweig alpe) – sonst wäre die Art nicht zu bestimmen
    # bzw. ohne Merkmal, und die Ordner und die Unit von 1.0 blieben unberührt (Fälle dazu am Ende)
    shutil.copy2(os.path.join(REPO, "tools", "umzug.py"), os.path.join(baum, "tools", "umzug.py"))
    schreiben(os.path.join(heim, "dux-shell/.git/HEAD"), "ref: refs/heads/alpe\n")
    # alpe-namen-ausnahme: umzug-ende
    basis.update(ALPE_UMZUG_NUR_TEMP="1", ALPE_UMZUG_WURZEL=os.path.join(tmp, "wurzel-umzug-leer"))
    os.makedirs(basis["ALPE_UMZUG_WURZEL"], exist_ok=True)

    ff = os.path.join(heim, ".config", "fastfetch")
    schreiben(os.path.join(ff, "config.jsonc"), '{"logo": "alpe"}\n')
    schreiben(os.path.join(ff, "config.jsonc.vor-alpe"), '{"logo": "eigenes"}\n')
    schreiben(os.path.join(ff, "config.jsonc.vor-alpe-20261101-120000"), '{"logo": "zweite"}\n')
    # E4.8a-2: fastfetch.py legt alpe-logo.txt an; nur solange es da ist, gilt fastfetch als von Alpe angepasst
    schreiben(os.path.join(ff, "alpe-logo.txt"), "logo\n")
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

    # E4.8a-2 (Plan 0.8 Nr. 149 (6)): alpe-logo.txt ist weg – ein zweiter Lauf spielt fastfetch nicht erneut zurück
    check(not os.path.exists(os.path.join(ff, "alpe-logo.txt")), "E4.8a-2: alpe-logo.txt nach dem ersten Lauf weg")
    schreiben(os.path.join(ff, "config.jsonc"), '{"logo": "später geändert"}\n')
    aus, aufrufe = entfernen("--ja", XDG_CURRENT_DESKTOP="KDE")
    check(open(os.path.join(ff, "config.jsonc")).read() == '{"logo": "später geändert"}\n'
          and "zurück: fastfetch" not in aus.stdout and {p: summe(p) for p in sicherungen} == summen_vorher,
          "E4.8a-2: zweiter Lauf ohne alpe-logo.txt lässt die spätere Änderung stehen, Sicherungen bytegleich", aus.stdout[-600:])

    # Hyprland: alpe.service aus (E4.15a, Plan 6.6); E4.15a-2: die Unit von 1.0 wird abgefragt, läuft hier aber nicht
    aus, aufrufe = entfernen("--ja")
    check(aus.returncode == 0 and aufrufe == [abfrage, "systemctl --user disable alpe.service", "systemctl --user daemon-reload",
                                              abfrage_alt, "systemctl --user stop alpe.service"],
          "Hyprland: alpe.service ausgeschaltet, daemon-reload, Unit von 1.0 abgefragt, angehalten als Letztes", aufrufe)

    # E4.15a-2 (Plan 0.8 Nr. 149 (5)): Läuft die Unit von 1.0, hält Hyprland sie am Schluss mit an – im selben Aufruf
    # wie alpe.service; unter KDE nicht (das macht kde-sitzung.sh); --check nennt es nur
    # alpe-namen-ausnahme: umzug-ende
    aus, aufrufe = entfernen("--ja", ATTRAPPE_DMS_AKTIV="1")
    check(aus.returncode == 0 and aufrufe[-2:] == [abfrage_alt, "systemctl --user stop alpe.service dms.service"]
          and "Alpe 1.0 läuft noch (dms.service)" in aus.stdout,
          "E4.15a-2: Hyprland, 1.0 läuft: beide Units in einem stop als Letztes, Meldung", [aufrufe, aus.stdout[-400:]])
    aus, aufrufe = entfernen("--ja", ATTRAPPE_DMS_AKTIV="1", ATTRAPPE_LOADSTATE="not-found", ATTRAPPE_ACTIVESTATE="inactive")
    check(aus.returncode == 0 and aufrufe[-1] == "systemctl --user stop dms.service"
          and "systemctl --user disable alpe.service" not in aufrufe,
          "E4.15a-2: Hyprland, nur 1.0 (ohne alpe.service): nur dms.service angehalten", aufrufe)
    aus, aufrufe = entfernen("--ja", ATTRAPPE_DMS_AKTIV="1", XDG_CURRENT_DESKTOP="KDE")
    check(abfrage_alt not in aufrufe and aufrufe[-1] == "systemctl --user stop alpe.service" and "Alpe 1.0" not in aus.stdout,
          "E4.15a-2: KDE: keine Abfrage und kein Anhalten der Unit von 1.0 in entfernen.sh", aufrufe)
    aus, aufrufe = entfernen("--check", ATTRAPPE_DMS_AKTIV="1")
    check(aus.stdout.rstrip().endswith("würde: %s --user stop alpe.service dms.service" % basis["ALPE_SYSTEMCTL"])
          and not [a for a in aufrufe if " stop " in a] and "Enter drücken" not in aus.stdout,
          "E4.15a-2: --check nennt das Anhalten beider Units nur, keine Rückfrage", aus.stdout[-400:])
    # alpe-namen-ausnahme: umzug-ende

    # E4.15a-2: Rückfrage «Enter drücken» nur ohne --ja und mit einem Terminal an stdin, und vor dem stop
    def mit_terminal(*args):
        if os.path.exists(liste):
            os.remove(liste)
        herr, knecht = pty.openpty()
        # zwei Antworten: ohne --ja liest erst «Weiter?» (über /dev/tty, hier das Pseudo-Terminal), dann «Enter drücken»
        os.write(herr, b"\n\n")
        try:
            aus = subprocess.run(["bash", skript_kopie, *args], capture_output=True, text=True, env=dict(basis),
                                 timeout=60, stdin=knecht, start_new_session=True)
        finally:
            os.close(knecht)
            os.close(herr)
        aufrufe = open(liste, encoding="utf-8").read().splitlines() if os.path.exists(liste) else []
        check(not [a for a in aufrufe if a.startswith("FALLE ")],
              "entfernen.sh %s mit Terminal: kein Aufruf erreicht ein echtes Programm" % " ".join(args), aufrufe)
        return aus, aufrufe

    aus, aufrufe = mit_terminal()
    check(aus.returncode == 0 and "Enter drücken, um Alpe anzuhalten" in aus.stdout
          and aus.stdout.index("Enter drücken") > aus.stdout.index("jetzt angehalten")
          and aufrufe[-1] == "systemctl --user stop alpe.service",
          "E4.15a-2: ohne --ja, Terminal an stdin: Rückfrage nach der Meldung, danach stop", [aufrufe, aus.stdout[-400:]])
    aus, aufrufe = mit_terminal("--ja")
    check(aus.returncode == 0 and "Enter drücken" not in aus.stdout and aufrufe[-1] == "systemctl --user stop alpe.service",
          "E4.15a-2: mit --ja keine Rückfrage, auch mit Terminal", aus.stdout[-400:])
    aus, aufrufe = entfernen()
    check(aus.returncode == 0 and "Enter drücken" not in aus.stdout and aufrufe[-1] == "systemctl --user stop alpe.service",
          "E4.15a-2: ohne --ja, aber ohne Terminal an stdin: keine Rückfrage", aus.stdout[-400:])

    # Scheitert «disable» (Unit da, jeder andere Aufruf rc 1), sagt das Skript es und endet trotzdem mit 0; E4.15c:
    # «stop» kommt trotzdem als Letztes, sein Scheitern wird gemeldet
    skript(os.path.join(tmp, "systemctl-scheitert"), 'echo "systemctl $*" >> "%s"\n%sexit 1\n'
           % (liste, 'case "$*" in *"show -p LoadState -p ActiveState"*) echo LoadState=loaded; echo ActiveState=active; exit 0 ;; esac\n'))
    aus, aufrufe = entfernen("--ja", ALPE_SYSTEMCTL=os.path.join(tmp, "systemctl-scheitert"))
    check(aus.returncode == 0 and "alpe.service nicht ausgeschaltet" in aus.stdout and "alpe.service ausgeschaltet (" not in aus.stdout,
          "disable scheitert: Meldung «nicht ausgeschaltet», Rückgabewert 0", [aus.returncode, aus.stdout[-400:]])
    check(aufrufe and aufrufe[-1] == "systemctl --user stop alpe.service"
          and aus.stdout.rstrip().endswith("von Hand: systemctl --user stop alpe.service"),
          "E4.15c: disable und stop scheitern: stop trotzdem als Letztes, Meldung «nicht angehalten» am Schluss",
          [aufrufe, aus.stdout[-400:]])

    # Ohne alpe.service (Einrichtung aus 1.0, LoadState not-found): Meldung, weder disable noch stop, Rückgabewert 0 –
    # unter Hyprland mit --ja, E4.15c auch unter KDE und ohne --ja (Rückfrage ohne Terminal: Vorgabe «ja»)
    for desktop, optionen in (("", ("--ja",)), ("KDE", ("--ja",)), ("", ())):
        aus, aufrufe = entfernen(*optionen, ATTRAPPE_LOADSTATE="not-found", ATTRAPPE_ACTIVESTATE="inactive",
                                 XDG_CURRENT_DESKTOP=desktop)
        check(aus.returncode == 0 and abfrage in aufrufe
              and not [a for a in aufrufe if a.startswith("systemctl")
                       and a not in (abfrage, abfrage_alt, "systemctl --user daemon-reload")]
              and "alpe.service gibt es hier nicht" in aus.stdout and "jetzt angehalten" not in aus.stdout
              and "alpe.service ausgeschaltet" not in aus.stdout and "nicht ausgeschaltet" not in aus.stdout,
              "ohne alpe.service (%s, %s): Meldung, kein disable, kein stop, rc 0" % (desktop or "Hyprland", " ".join(optionen) or "ohne --ja"),
              [aus.returncode, aufrufe, aus.stdout[-400:]])

    # E4.15c: maskiert, aber laufend – kein disable, angehalten am Schluss; ohne Antwort vom Bus – eigene Meldung, nichts
    aus, aufrufe = entfernen("--ja", ATTRAPPE_LOADSTATE="masked", ATTRAPPE_ACTIVESTATE="active")
    check(aus.returncode == 0 and "systemctl --user disable alpe.service" not in aufrufe
          and aufrufe[-1] == "systemctl --user stop alpe.service" and "«masked», läuft aber noch" in aus.stdout,
          "E4.15c: maskierte, laufende Unit: kein disable, stop als Letztes, Meldung", [aufrufe, aus.stdout[-400:]])
    aus, aufrufe = entfernen("--ja", ATTRAPPE_LEER="1")
    check(aus.returncode == 0 and aufrufe == [abfrage, "systemctl --user daemon-reload", abfrage_alt]
          and "Zustand von alpe.service nicht lesbar" in aus.stdout and "gibt es hier nicht" not in aus.stdout,
          "E4.15c: ohne Antwort von systemctl: eigene Meldung, kein disable, kein stop", [aufrufe, aus.stdout[-400:]])

    # E4.15c: Hilfe bei unbekannter Option – der ganze Kopf bis zur ersten Zeile ohne «#», Rückgabewert 2, nichts getan
    kopf = []
    for zeile in open(QUELLE, encoding="utf-8").read().splitlines()[1:]:
        if not zeile.startswith("#"):
            break
        kopf.append(re.sub(r"^# ?", "", zeile))
    aus, aufrufe = entfernen("--unbekannt")
    check(aus.returncode == 2 and aus.stdout.splitlines() == kopf and aufrufe == [] and len(kopf) > 10
          and "--alles" in aus.stdout and "--ja" in aus.stdout and "das Skript nennt sie." in aus.stdout
          and "Alpe keine Einstellung, geht die config.jsonc von Alpe." in kopf[-1],
          "E4.15c: unbekannte Option: ganzer Kopf (%d Zeilen) als Hilfe, rc 2, kein Aufruf" % len(kopf),
          [aus.returncode, aus.stdout[-600:], kopf[-2:]])
    # Auftrag vom 14.12.2026, Teil 1.4 (Offen notiert vom 13.12., Teil 5.2): --alles entfernt das Repository, aus dem das
    # Skript läuft (Z. «Alpe selbst»: ein Baum mit .git oder bootstrap.sh) – nicht ~/alpe an sich, und aus dem Paket nie.
    # Hilfe (Kopf) und «alpe help» sagen das so (vorher «und ~/alpe» ohne Bedingung)
    hilfe_text = " ".join(aus.stdout.split())
    # Kopf von tools/alpe bis zur ersten Zeile ohne «#» (wie tests/test_alpe_befehl.py; Textauflage 3 zu 1.4b)
    alpe_kopf = []
    for z in open(os.path.join(REPO, "tools", "alpe"), encoding="utf-8").read().splitlines()[1:]:
        if not z.startswith("#"):
            break
        alpe_kopf.append(re.sub(r"^# ?", "", z).strip())
    alpe_hilfe = " ".join(alpe_kopf)
    check("und das Repository, aus dem das Skript läuft (ein Klon mit .git oder bootstrap.sh, etwa ~/alpe von 1.0; nicht, "
          "solange der Start von 1.0 noch umgelenkt ist – dann bleibt es und wird genannt); aus einer Installation (Paket "
          "unter /usr/share/alpe, get.sh --aus-quelle unter ~/.local/share/alpe) nie – ein Klon ~/alpe bleibt dann liegen"
          in hilfe_text and "und ~/alpe; das Paket" not in hilfe_text
          and "--alles: auch die Einstellungen von Alpe und das Repository, aus dem es läuft – aus einer Installation nie, "
          "ein Klon ~/alpe bleibt dann" in alpe_hilfe and "auch Einstellungen und ~/alpe" not in alpe_hilfe,
          "Teil 1.4: Hilfe von «alpe entfernen» und «alpe help» nennen bei --alles das Repository, aus dem das Skript "
          "läuft, nicht ~/alpe ohne Bedingung", [hilfe_text[-700:], alpe_hilfe[-900:]])
    # dazu das Verhalten: aus einem Baum wie im Paket (ohne .git und bootstrap.sh) bleibt ein Klon ~/alpe liegen – in
    # einem eigenen Temp-HOME, damit --alles die übrigen Prüfungen in «heim» nicht berührt
    heim_14 = os.path.join(tmp, "heim-teil-1-4")
    os.makedirs(os.path.join(heim_14, "run"), mode=0o700)
    schreiben(os.path.join(heim_14, "alpe", ".git", "HEAD"), "ref: refs/heads/main\n")
    schreiben(os.path.join(heim_14, "alpe", "tools", "alpe"), "#!/bin/sh\n")
    aus, aufrufe = entfernen("--alles", "--ja", HOME=heim_14, XDG_CONFIG_HOME=heim_14 + "/.config",
                             XDG_DATA_HOME=heim_14 + "/.local/share", XDG_STATE_HOME=heim_14 + "/.local/state",
                             XDG_CACHE_HOME=heim_14 + "/.cache", XDG_RUNTIME_DIR=heim_14 + "/run")
    check(aus.returncode == 0 and os.path.isfile(os.path.join(heim_14, "alpe", ".git", "HEAD"))
          and "Alpe selbst" not in aus.stdout,
          "Teil 1.4: --alles aus einem Baum wie im Paket lässt einen Klon ~/alpe liegen", aus.stdout[-600:])

    # --alles --check: Pakete über ALPE_PACMAN abfragen und nur zeigen, kein sudo
    aus, aufrufe = entfernen("--alles", "--check")
    check(aus.returncode == 0 and aufrufe == [abfrage, "pacman -Q alpe-shell", "pacman -Q kitty", "pacman -Q fastfetch",
                                              "pacman -Rs --print alpe-shell kitty fastfetch", abfrage_alt]
          and "kitty-1.0" in aus.stdout and "alpe-shell-1.0" in aus.stdout and "Probelauf – nichts verändert." in aus.stdout,
          "--alles --check: pacman über ALPE_PACMAN, Liste mit alpe-shell (E4.15c) gezeigt, nichts entfernt, kein sudo",
          [aufrufe, aus.stdout])
    check("würde: %s --user daemon-reload" % basis["ALPE_SYSTEMCTL"] in aus.stdout,
          "--check nennt den Befehl mit dem Programm aus der Variablen")
    check(os.path.isfile(skript_kopie), "--alles --check: der eigene Baum bleibt")

    # Ohne pacman: rpm über ALPE_RPM, Hinweis auf dnf (Text wie vorher)
    aus, aufrufe = entfernen("--alles", "--check", ALPE_PACMAN=os.path.join(tmp, "gibt-es-nicht"))
    check(aus.returncode == 0 and aufrufe == [abfrage, "rpm -q alpe-shell", "rpm -q kitty", "rpm -q fastfetch", abfrage_alt]
          and "zum Entfernen: sudo dnf remove alpe-shell kitty fastfetch" in aus.stdout,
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
    # umzug.py: Plan 7.11 (D3.5) – die Art des Rechners (sonst «nicht zu bestimmen», und die Unit von 1.0 bliebe)
    for name in ("entfernen.sh", "kde-sitzung.sh", "lockscreen.sh", "titelleisten.py", "kuerzel.py", "umzug.py"):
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
    # E4.12a: früh nur «kde-sitzung.sh aus» (kein Anhalten, kein Start), am Schluss «plasma-jetzt» über systemd-run –
    # erst Alpe (und die Unit von 1.0) anhalten, dann plasmashell starten; kein direktes «stop alpe.service» mehr
    # alpe-namen-ausnahme: umzug-ende
    schluss = ["systemctl --user stop alpe.service dms.service", "systemctl --user start plasma-plasmashell.service"]
    # alpe-namen-ausnahme: umzug-ende
    erster_halt = min([i for i, a in enumerate(aufrufe)
                       if (" stop " in a or " start " in a) and not a.startswith("systemd-run ")] or [len(aufrufe)])
    check(aus.returncode == 0 and "kwriteconfig6 --file plasmashellrc --group Shell --key ShellPackage --delete" in aufrufe
          and "systemctl --user unmask plasma-plasmashell.service" in aufrufe
          and "systemctl --user disable alpe.service" in aufrufe and aufrufe[-2:] == schluss
          and erster_halt == len(aufrufe) - 2 and [a for a in aufrufe if a.startswith("systemd-run --user --no-block")]
          and "systemctl --user stop alpe.service" not in aufrufe,
          "KDE mit Unterskripten: lockscreen.sh use kde, kde-sitzung.sh aus früh, am Schluss über systemd-run erst Alpe "
          "anhalten, dann plasmashell starten (E4.12a)", [aus.returncode, aufrufe[-12:], aus.stdout[-800:]])
    check("Alpe wird jetzt angehalten, danach startet Plasma (ein Terminal" in aus.stdout,
          "E4.12a N1: unter KDE die Meldung zum Terminal vor dem Umschalten (wie unter Hyprland, Nr. 149 (5))", aus.stdout[-600:])
    # titelleisten.py «an» findet im Temp-HOME keine Regel und schreibt nichts; kuerzel.py fragt kglobalaccel ab
    check(any(a.startswith("busctl --user") for a in aufrufe),
          "KDE mit Unterskripten: kuerzel.py lief bis zu busctl (Attrappe über ALPE_BUSCTL)", aufrufe[:30])
    check(os.path.isfile(os.path.join(baum2, "tools", "entfernen.sh")), "KDE mit Unterskripten: der Temp-Baum bleibt (ohne --alles)")

    # E4.15b/E4.15c: Startzeilen der Shell von 1.0 nur nennen, wenn es sie gibt (Hyprland; seit Teil 1.4 vom 14.12.2026
    # auch im Probelauf); Muster wie
    # bootstrap.sh: rekursiv unter ~/.config/hypr, mit Optionen, auch Lua; ohne Sicherungen und Kommentare
    hypr = os.path.join(heim, ".config", "hypr")
    # alpe-namen-ausnahme: umzug-ende – Zeilen einer Einrichtung aus 1.0
    aus, aufrufe = entfernen("--ja")
    check("dms run" not in aus.stdout, "Hyprland ohne ~/.config/hypr: keine Meldung zu exec-once", aus.stdout[-400:])
    schreiben(os.path.join(hypr, "hyprland.conf"), "monitor = , preferred, auto, 1\nexec-once = waybar\n")
    aus, aufrufe = entfernen("--ja")
    check("dms run" not in aus.stdout, "E4.15c: hyprland.conf ohne die Zeile: keine Meldung", aus.stdout[-400:])
    schreiben(os.path.join(hypr, "hyprland.conf"), "monitor = , preferred, auto, 1\n  # exec-once = dms run\n")
    schreiben(os.path.join(hypr, "start.lua"), '-- hl.exec_cmd("dms run")\n')
    schreiben(os.path.join(hypr, "hyprland.conf.vor-alpe"), "exec-once = dms run\n")
    schreiben(os.path.join(hypr, ".alpe-backups", "2026-11-01_12-00-00", "hyprland.lua"), 'hl.exec_cmd("dms run")\n')
    aus, aufrufe = entfernen("--ja")
    check("dms run" not in aus.stdout,
          "E4.15c: nur auskommentierte Zeilen («#», «--») und Sicherungen: keine Meldung", aus.stdout[-400:])
    schreiben(os.path.join(hypr, "hyprland.conf"), "monitor = , preferred, auto, 1\nexec-once = dms run\n")
    schreiben(os.path.join(hypr, "conf.d", "autostart.conf"), "exec-once = dms --verbose run\n")
    schreiben(os.path.join(hypr, "start.lua"), 'hl.exec_cmd("dms run")\n')
    aus, aufrufe = entfernen("--ja")
    check("diese Zeilen mit «dms run» bleiben, das gehört zu DMS:" in aus.stdout
          and "~/.config/hypr/hyprland.conf:2:exec-once = dms run" in aus.stdout
          and "~/.config/hypr/conf.d/autostart.conf:1:exec-once = dms --verbose run" in aus.stdout
          and '~/.config/hypr/start.lua:1:hl.exec_cmd("dms run")' in aus.stdout
          and "vor-alpe" not in aus.stdout and ".alpe-backups" not in aus.stdout,
          "E4.15c: Zeilen aus 1.0 in hyprland.conf, eingebundener Datei (mit Option) und Lua genannt, Sicherungen nicht",
          aus.stdout[-700:])
    # F2.4: Zeilen, die get.sh mit der Marke «alpe-get:» auskommentiert hat, nennt es samt Rückweg (Sicherungen nicht)
    schreiben(os.path.join(hypr, "hyprland.conf"), "monitor = , preferred, auto, 1\n# alpe-get: exec-once = dms run\n")
    schreiben(os.path.join(hypr, "start.lua"), '-- alpe-get: hl.exec_cmd("dms run")\n')
    schreiben(os.path.join(hypr, "hyprland.conf.vor-alpe-get"), "# alpe-get: exec-once = dms run\n")
    aus, aufrufe = entfernen("--ja")
    check("diese Startzeilen hat get.sh auskommentiert (wieder einsetzen: curl -fsSL "
          "https://raw.githubusercontent.com/alpe-shell/alpe/main/get.sh | bash -s -- --zurueck-start):" in aus.stdout
          and "~/.config/hypr/hyprland.conf:2:# alpe-get: exec-once = dms run" in aus.stdout
          and '~/.config/hypr/start.lua:1:-- alpe-get: hl.exec_cmd("dms run")' in aus.stdout
          and "vor-alpe-get" not in aus.stdout,
          "F2.4: Startzeilen mit der Marke «alpe-get:» genannt, samt Rückweg; die Sicherung nicht", aus.stdout[-700:])
    # Auftrag vom 14.12.2026, Teil 1.4 (Befund 4 der Prüfung zu 5.2N vom 13.12.): der Probelauf nennt dieselben
    # Startzeilen samt Rückweg wie der Lauf (vorher nur der Lauf) und ändert dabei nichts unter ~/.config/hypr
    schreiben(os.path.join(hypr, "conf.d", "autostart.conf"), "exec-once = dms --verbose run\n")

    def hypr_block(text):
        zeilen_h = text.splitlines()
        aus_h = []
        for i, z in enumerate(zeilen_h):
            if z.strip().startswith("Hyprland: diese"):
                aus_h.append(z.strip())
                for w in zeilen_h[i + 1:]:
                    if not w.startswith("      "):
                        break
                    aus_h.append(w.strip())
        return aus_h
    def hypr_stand():
        return {os.path.join(r, p): (summe(os.path.join(r, p)), os.lstat(os.path.join(r, p)).st_ino,
                                     os.lstat(os.path.join(r, p)).st_mtime_ns)
                for r, _o, ds in os.walk(hypr) for p in ds}
    st_hypr = hypr_stand()
    aus_c, aufrufe_c = entfernen("--check")
    st_hypr_c = hypr_stand()
    aus, aufrufe = entfernen("--ja")
    block_c, block_j = hypr_block(aus_c.stdout), hypr_block(aus.stdout)
    check(aus_c.returncode == 0 and block_c == block_j and len(block_c) == 5
          and "~/.config/hypr/hyprland.conf:2:# alpe-get: exec-once = dms run" in block_c
          and "~/.config/hypr/conf.d/autostart.conf:1:exec-once = dms --verbose run" in block_c
          and st_hypr_c == st_hypr,
          "Teil 1.4: «alpe entfernen --check» nennt die Zeilen mit «dms run» und die von get.sh auskommentierten "
          "Startzeilen samt Rückweg wie der Lauf", [block_c, block_j, aus_c.stdout[-600:]])
    # alpe-namen-ausnahme: umzug-ende
    shutil.rmtree(hypr)

    # E4.15c: hyprland-session.target von Alpe (Fassungen aus dem Dienst) samt leerem .wants weg, sonst bleibt es
    go = open(os.path.join(REPO, "core", "internal", "config", "hyprland_session_target.go"), encoding="utf-8").read()
    fassungen = re.findall(r"`(\[Unit\]\n[^`]*)`", go)
    check(len(fassungen) == 3, "hyprland_session_target.go: drei Fassungen der Unit gefunden", fassungen)
    einheiten = os.path.join(heim, ".config", "systemd", "user")
    ziel = os.path.join(einheiten, "hyprland-session.target")

    def ziel_anlegen(inhalt, *wants):
        shutil.rmtree(einheiten, ignore_errors=True)
        os.makedirs(ziel + ".wants")
        schreiben(ziel, inhalt)
        for name in wants:
            os.symlink("/usr/lib/systemd/user/" + name, os.path.join(ziel + ".wants", name))

    for nummer, inhalt in enumerate(fassungen):
        ziel_anlegen(inhalt, "alpe.service")
        aus, aufrufe = entfernen("--ja")
        check(not os.path.lexists(ziel) and not os.path.lexists(ziel + ".wants")
              and "entfernt: ~/.config/systemd/user/hyprland-session.target" in aus.stdout,
              "E4.15c: hyprland-session.target (Fassung %d des Dienstes) und leeres .wants entfernt" % (nummer + 1),
              aus.stdout[-500:])
    ziel_anlegen(fassungen[0], "alpe.service")
    aus, aufrufe = entfernen("--check")
    check(os.path.isfile(ziel) and os.path.islink(os.path.join(ziel + ".wants", "alpe.service"))
          and "würde: rmdir %s.wants" % ziel in aus.stdout and "würde: rm -rf %s" % ziel in aus.stdout,
          "E4.15c: --check: Unit und .wants bleiben, beides als «würde» genannt", aus.stdout[-500:])
    shutil.rmtree(einheiten)
    ziel_anlegen(fassungen[0], "alpe.service", "andere.service")
    aus, aufrufe = entfernen("--ja")
    check(os.path.isfile(ziel) and os.path.islink(os.path.join(ziel + ".wants", "andere.service"))
          and "gewünscht von: andere.service" in aus.stdout,
          "E4.15c: eine andere Unit will das Ziel: Unit und .wants bleiben, Meldung", aus.stdout[-500:])
    shutil.rmtree(einheiten)
    ziel_anlegen("[Unit]\nDescription=Eigenes Ziel\n", "alpe.service")
    aus, aufrufe = entfernen("--ja")
    check(os.path.isfile(ziel) and not os.path.lexists(ziel + ".wants") and "nicht die Fassung von Alpe" in aus.stdout,
          "E4.15c: eigene Fassung des Ziels bleibt, das leere .wants geht", aus.stdout[-500:])
    # Nachbesserung 1: Startet eine eigene Hyprland-Datei das Ziel (eine hyprland.lua, wie sie der Dienst früher mit
    # «setup» schrieb – den Befehl gibt es seit C4 nicht mehr –, hier als
    # Verweis in einen Dotfiles-Ordner) und liefert Hyprland keines mit, bleibt es; liefert Hyprland eines mit, geht es
    dotfiles = os.path.join(tmp, "dotfiles", "hyprland.lua")
    schreiben(dotfiles, 'hl.exec_cmd("systemctl --user start hyprland-session.target")\n')
    os.makedirs(hypr)
    os.symlink(dotfiles, os.path.join(hypr, "hyprland.lua"))
    ziel_anlegen(fassungen[0], "alpe.service")
    aus, aufrufe = entfernen("--ja")
    check(os.path.isfile(ziel) and "gestartet von ~/.config/hypr/hyprland.lua, Hyprland liefert hier keines mit" in aus.stdout,
          "E4.15c N1: Ziel bleibt, solange hyprland.lua (Verweis) es startet und Hyprland keines mitliefert", aus.stdout[-500:])
    paket_voll = os.path.join(tmp, "paket-voll")
    schreiben(os.path.join(paket_voll, "hyprland-session.target"), fassungen[0])
    ziel_anlegen(fassungen[0], "alpe.service")
    aus, aufrufe = entfernen("--ja", ALPE_SYSTEMD_PAKETORDNER=paket_leer + ":" + paket_voll)
    check(not os.path.lexists(ziel) and "entfernt: ~/.config/systemd/user/hyprland-session.target" in aus.stdout,
          "E4.15c N1: liefert Hyprland das Ziel mit, geht die Kopie trotz Start in hyprland.lua", aus.stdout[-500:])
    schreiben(dotfiles, '-- hl.exec_cmd("systemctl --user start hyprland-session.target")\n')
    ziel_anlegen(fassungen[0], "alpe.service")
    aus, aufrufe = entfernen("--ja")
    check(not os.path.lexists(ziel), "E4.15c N1: nur auskommentierter Start: Ziel geht", aus.stdout[-500:])
    shutil.rmtree(einheiten)
    shutil.rmtree(hypr)

    # E4.8a-2: Hat die älteste Sicherung programme/fastfetch (Stand nach install.sh, schon von Alpe angepasst), geht
    # die eigene config.jsonc.vor-alpe vor; programme/kitty kommt zurück, ohne Sicherungen im Ordner anzufassen
    cfg = os.path.join(heim, ".config")
    alt_sich = os.path.join(cfg, "alpe", "design-sicherung", "20261001-000000")
    schreiben(os.path.join(alt_sich, "programme", "fastfetch", "config.jsonc"), '{"logo": "alpe"}\n')
    schreiben(os.path.join(alt_sich, "programme", "kitty", "kitty.conf"), "kitty aus der Sicherung\n")
    schreiben(os.path.join(alt_sich, "programme", "kitty", "kitty.conf.bak"), "bak aus der Sicherung\n")
    kitty = os.path.join(cfg, "kitty")
    schreiben(os.path.join(kitty, "kitty.conf"), "kitty von Alpe\n")
    schreiben(os.path.join(kitty, "kitty.conf.bak"), "eigene bak\n")
    schreiben(os.path.join(kitty, "alpe-theme.conf"), "von Alpe\n")
    schreiben(os.path.join(ff, "config.jsonc"), '{"logo": "alpe"}\n')
    schreiben(os.path.join(ff, "alpe-logo.txt"), "logo\n")
    vorrang_sicher = [os.path.join(ff, "config.jsonc.vor-alpe"), os.path.join(ff, "config.jsonc.vor-alpe-20261101-120000"),
                      os.path.join(kitty, "kitty.conf.bak")]
    summen_vorrang = {p: summe(p) for p in vorrang_sicher}
    aus, aufrufe = entfernen("--check")
    check(open(os.path.join(ff, "config.jsonc")).read() == '{"logo": "alpe"}\n'
          and open(os.path.join(kitty, "kitty.conf")).read() == "kitty von Alpe\n"
          and os.path.isfile(os.path.join(ff, "alpe-logo.txt")),
          "E4.8a-2: --check mit programme/kitty und programme/fastfetch ändert nichts", aus.stdout[-600:])
    aus, aufrufe = entfernen("--ja")
    check(open(os.path.join(ff, "config.jsonc")).read() == '{"logo": "eigenes"}\n'
          and "programme/fastfetch der Sicherung übergangen" in aus.stdout and "zurück: fastfetch/config.jsonc" in aus.stdout,
          "E4.8a-2: config.jsonc.vor-alpe geht programme/fastfetch der Sicherung vor", aus.stdout[-800:])
    check(open(os.path.join(kitty, "kitty.conf")).read() == "kitty aus der Sicherung\n"
          and not os.path.exists(os.path.join(kitty, "alpe-theme.conf")) and "zurück: kitty" in aus.stdout
          and {p: summe(p) for p in vorrang_sicher} == summen_vorrang,
          "E4.8a-2: programme/kitty zurück, übriger Inhalt weg, Sicherungen im Ordner bytegleich (nicht überschrieben)",
          [aus.stdout[-800:], [p for p in vorrang_sicher if summe(p) != summen_vorrang[p]]])
    # Ohne config.jsonc.vor-alpe, aber mit einer Sicherung mit Zeitstempel: fastfetch hatte vor Alpe eine Einstellung –
    # programme/fastfetch wie bisher (E4.8a-3 greift nur ohne jede Sicherung von fastfetch.py)
    os.remove(os.path.join(ff, "config.jsonc.vor-alpe"))
    schreiben(os.path.join(ff, "config.jsonc"), '{"logo": "später"}\n')
    schreiben(os.path.join(ff, "alpe-logo.txt"), "logo\n")
    aus, aufrufe = entfernen("--ja")
    check(open(os.path.join(ff, "config.jsonc")).read() == '{"logo": "alpe"}\n' and "zurück: fastfetch" in aus.stdout
          and summe(os.path.join(ff, "config.jsonc.vor-alpe-20261101-120000")) == summen_vorrang[vorrang_sicher[1]],
          "E4.8a-2: ohne config.jsonc.vor-alpe kommt programme/fastfetch zurück, die Sicherung mit Zeitstempel bleibt",
          aus.stdout[-600:])
    # E4.8a-3 (Plan 0.8 Nr. 150 (6)): keine Sicherung von fastfetch.py überhaupt, alpe-logo.txt da – fastfetch hatte vor
    # Alpe keine Einstellung: programme/fastfetch übergangen, config.jsonc von Alpe weg, der leere Ordner auch
    os.remove(os.path.join(ff, "config.jsonc.vor-alpe-20261101-120000"))
    schreiben(os.path.join(ff, "config.jsonc"), '{"logo": "alpe"}\n')
    schreiben(os.path.join(ff, "alpe-logo.txt"), "logo\n")
    aus, aufrufe = entfernen("--check")
    check(aus.returncode == 0 and os.path.isfile(os.path.join(ff, "config.jsonc")) and os.path.isfile(os.path.join(ff, "alpe-logo.txt"))
          and "programme/fastfetch der Sicherung übergangen – fastfetch hatte vor Alpe keine Einstellung" in aus.stdout,
          "E4.8a-3: --check ohne Sicherung von fastfetch.py ändert nichts und nennt das Übergehen", aus.stdout[-600:])
    aus, aufrufe = entfernen("--ja")
    check(aus.returncode == 0 and not os.path.exists(ff)
          and "programme/fastfetch der Sicherung übergangen – fastfetch hatte vor Alpe keine Einstellung" in aus.stdout
          and "die config.jsonc von Alpe geht" in aus.stdout and "zurück: fastfetch" not in aus.stdout
          and os.path.isfile(os.path.join(alt_sich, "programme", "fastfetch", "config.jsonc")),
          "E4.8a-3: ohne Sicherung von fastfetch.py: programme/fastfetch übergangen, config.jsonc und leerer Ordner weg, "
          "die design-sicherung bleibt", aus.stdout[-800:])
    # Liegt sonst etwas im Ordner (eigene Datei), bleibt er; nur config.jsonc und alpe-logo.txt gehen
    schreiben(os.path.join(ff, "config.jsonc"), '{"logo": "alpe"}\n')
    schreiben(os.path.join(ff, "alpe-logo.txt"), "logo\n")
    schreiben(os.path.join(ff, "eigenes-logo.txt"), "eigenes\n")
    aus, aufrufe = entfernen("--ja")
    check(aus.returncode == 0 and sorted(os.listdir(ff)) == ["eigenes-logo.txt"],
          "E4.8a-3: eine eigene Datei im Ordner bleibt, der Ordner auch", [aus.stdout[-600:], os.listdir(ff) if os.path.isdir(ff) else None])
    if os.path.exists(os.path.join(ff, "eigenes-logo.txt")):
        os.remove(os.path.join(ff, "eigenes-logo.txt"))
    shutil.rmtree(alt_sich)

    # E4.15b/E4.15c: --alles --ja ohne --check (zuletzt). Sicherungen bleiben überall und werden genannt (Plan 0.8
    # Nr. 57), fastfetch kommt aus config.jsonc.vor-alpe zurück, bevor der Ordner geleert wird; ~/.config/hypr/alpe
    # bleibt, solange hyprland.lua es einbindet. Die Merkliste vorher neu schreiben, falls ein früherer Lauf sie
    # verbraucht hat.
    cfg = os.path.join(heim, ".config")
    sicherungen_alles = [os.path.join(cfg, "alpe", "design-sicherung", "20261101-000000", "kwinrc"),
                         os.path.join(cfg, "alpe", "umzug-1.1", "sicherung.tar.gz"),
                         os.path.join(cfg, "alpe", "plugins.beiseite", "20261101-000000", "alpeSport", "plugin.json"),
                         os.path.join(cfg, "alpe", "settings.json.bak"),
                         os.path.join(heim, ".cache", "alpe", "layout.vorher.json"),
                         # E4.8c-2: Sicherungen des Sperr-Layouts unter ~/.local/state/alpe, auch mit Zeitstempel
                         os.path.join(heim, ".local", "state", "alpe", "layout.vorher.json"),
                         os.path.join(heim, ".local", "state", "alpe", "layout.vorher-20261120-101010.json"),
                         os.path.join(cfg, "fastfetch", "config.jsonc.vor-alpe"),
                         os.path.join(cfg, "hypr", ".alpe-backups", "2026-11-01_12-00-00", "hyprland.lua"),
                         os.path.join(cfg, "hypr", ".alpe-backups", "2026-10-15_09-00-00", "hyprland.lua"),
                         os.path.join(cfg, "hypr", ".alpe-backups", "2026-10-01_08-00-00", "alpe", "binds.lua")]
    for pfad in sicherungen_alles:
        schreiben(pfad, 'require("alpe.colors")\n' if pfad.endswith(".lua") else "sicherung %s\n" % os.path.basename(pfad))
    schreiben(os.path.join(cfg, "fastfetch", "config.jsonc.vor-alpe"), '{"logo": "eigenes"}\n')
    # die älteste hyprland.lua ist eine eigene (bindet alpe nicht ein), die jüngere schon eine Fassung von Alpe
    aelteste_pfad = os.path.join(cfg, "hypr", ".alpe-backups", "2026-10-15_09-00-00", "hyprland.lua")
    schreiben(aelteste_pfad, 'hl.exec_cmd("kitty")\n')
    summen_alles = {p: summe(p) for p in sicherungen_alles}
    weg_alles = [os.path.join(cfg, "alpe", "settings.json"), os.path.join(heim, ".local", "state", "alpe", "session.json"),
                 os.path.join(heim, ".cache", "alpe", "bilder", "berg.jpg"), os.path.join(cfg, "fastfetch", "alpe-logo.txt")]
    for pfad in weg_alles:
        schreiben(pfad, "von Alpe\n")
    schreiben(os.path.join(cfg, "fastfetch", "config.jsonc"), '{"logo": "alpe"}\n')
    schreiben(os.path.join(cfg, "hypr", "alpe", "colors.lua"), "-- von Alpe\n")
    # hyprland.lua als Verweis in einen Dotfiles-Ordner, require nicht am Zeilenanfang (Nachbesserung 1)
    dotfiles2 = os.path.join(tmp, "dotfiles2", "hyprland.lua")
    schreiben(dotfiles2, 'local farben = require("alpe.colors")\n')
    os.symlink(dotfiles2, os.path.join(cfg, "hypr", "hyprland.lua"))
    schreiben(os.path.join(cfg, "alpe", "pakete"), "kitty\nfastfetch\n")
    aus, aufrufe = entfernen("--alles", "--ja")
    check(aus.returncode == 0 and [a for a in aufrufe if a.startswith(("pacman", "sudo"))]
          == ["pacman -Q alpe-shell", "pacman -Q kitty", "pacman -Q fastfetch", "pacman -Rs --print alpe-shell kitty fastfetch"],
          "--alles --ja: Pakete samt alpe-shell nur abgefragt und gezeigt – kein sudo, kein pacman -Rns", [aus.returncode, aufrufe])
    check("Alpe entfernt keine Pakete. Zum Entfernen selbst: sudo pacman -Rns alpe-shell kitty fastfetch" in aus.stdout,
          "--alles --ja: nennt den Befehl zum Entfernen, ohne ihn auszuführen", aus.stdout[-600:])
    check(all(os.path.isfile(p) for p in sicherungen_alles) and {p: summe(p) for p in sicherungen_alles} == summen_alles,
          "E4.15c: --alles: alle Sicherungen liegen noch und sind bytegleich",
          [p for p in sicherungen_alles if not os.path.isfile(p)])
    zustand_alpe = os.path.join(heim, ".local", "state", "alpe")
    check(not [p for p in weg_alles if os.path.exists(p)] and not os.path.exists(os.path.join(cfg, "alpe", "pakete"))
          and sorted(os.listdir(zustand_alpe)) == ["layout.vorher-20261120-101010.json", "layout.vorher.json"],
          "E4.15c/E4.8c-2: --alles: übriger Inhalt von ~/.config/alpe, ~/.local/state/alpe, ~/.cache/alpe und "
          "alpe-logo.txt weg; in ~/.local/state/alpe bleiben nur die Sicherungen des Sperr-Layouts",
          [[p for p in weg_alles if os.path.exists(p)], os.listdir(zustand_alpe) if os.path.isdir(zustand_alpe) else None])
    check(open(os.path.join(cfg, "fastfetch", "config.jsonc")).read() == '{"logo": "eigenes"}\n'
          and "zurück: fastfetch/config.jsonc" in aus.stdout,
          "E4.15c: --alles ohne programme/fastfetch: config.jsonc aus der .vor-alpe zurück, Sicherung bleibt", aus.stdout[-800:])
    check("bleibt (Sicherung): ~/.config/alpe/design-sicherung" in aus.stdout
          and "bleibt (Sicherung): ~/.config/alpe/umzug-1.1" in aus.stdout
          and "bleibt (Sicherung): ~/.config/alpe/plugins.beiseite" in aus.stdout
          and "bleibt (Sicherung): ~/.cache/alpe/layout.vorher.json" in aus.stdout
          and "bleibt (Sicherung): ~/.local/state/alpe/layout.vorher-20261120-101010.json" in aus.stdout,
          "E4.15c: --alles nennt die Sicherungen, die bleiben (auch layout.vorher-<Zeitstempel>.json)", aus.stdout[-1500:])
    check(os.path.isfile(os.path.join(cfg, "hypr", "alpe", "colors.lua"))
          and "bleibt: ~/.config/hypr/alpe – eingebunden von ~/.config/hypr/hyprland.lua" in aus.stdout,
          "E4.15c: ~/.config/hypr/alpe bleibt, solange hyprland.lua (Verweis, require mitten in der Zeile) es einbindet "
          "(Sicherung zählt nicht)", aus.stdout[-800:])
    aelteste = "~/.config/hypr/.alpe-backups/2026-10-15_09-00-00/hyprland.lua"
    check("älteste Sicherung der hyprland.lua: " + aelteste in aus.stdout
          and "zurückspielen von Hand: cp %s ~/.config/hypr/hyprland.lua" % aelteste in aus.stdout
          and "bindet selbst" not in aus.stdout
          and open(dotfiles2, encoding="utf-8").read() == 'local farben = require("alpe.colors")\n',
          "Nr. 150 (1): bleibt ~/.config/hypr/alpe, nennt das Skript die älteste hyprland.lua unter .alpe-backups "
          "(ein älterer Ordner nur mit binds.lua zählt nicht) neutral und spielt sie nicht zurück", aus.stdout[-800:])
    # Auflage zu E4.8a-3: bindet die älteste Sicherung selbst alpe ein (schon eine Fassung von Alpe), sagt es das
    schreiben(aelteste_pfad, '  local f = require("alpe.colors")\n')
    summen_alles[aelteste_pfad] = summe(aelteste_pfad)
    aus, aufrufe = entfernen("--alles", "--ja")
    check(aus.returncode == 0 and "älteste Sicherung der hyprland.lua: " + aelteste in aus.stdout
          and "sie bindet selbst ~/.config/hypr/alpe ein" in aus.stdout,
          "Auflage zu E4.8a-3: bindet die älteste Sicherung selbst alpe ein, nennt das Skript das", aus.stdout[-800:])
    check(os.path.isfile(skript_kopie), "--alles --ja: der Temp-Baum (ohne .git und bootstrap.sh) bleibt")

    # F1.13b (Plan 0.8 Nr. 152 (10)): «--alles» nennt die älteste hyprland.lua vor Alpe aus dem Protokoll des Umzugs
    # (über «alpe umzug --auskunft hyprland-sicherung», nur lesend), spielt sie nicht zurück; ohne Protokoll nichts
    # alpe-namen-ausnahme: umzug-ende – Sicherung von 1.0 im Protokoll des Umzugs
    hl_rel = ".config/hypr/.dms-backups/2026-03-01_12-00-00/hyprland.lua"
    shutil.copy2(os.path.join(os.path.dirname(QUELLE), "umzug.py"), os.path.join(baum, "tools", "umzug.py"))
    aus_ohne, _a = entfernen("--alles", "--check")
    # umzug-1.1 liegt hier schon als Sicherung (sicherung.tar.gz, oben) – nur protokoll.json kommt dazu und geht wieder
    umzug_ordner = os.path.join(heim, ".config", "alpe", "umzug-1.1")
    proto = os.path.join(umzug_ordner, "protokoll.json")
    proto_vorher = open(proto, "rb").read() if os.path.isfile(proto) else None
    os.makedirs(umzug_ordner, exist_ok=True)
    with open(proto, "w", encoding="utf-8") as handle:
        json.dump({"status": "fertig", "schritte": {"hyprland": {"status": "fertig", "plan": {"aelteste": hl_rel}}}}, handle)
    hl_voll = os.path.join(heim, hl_rel)
    hl_neu = not os.path.isfile(hl_voll)
    if hl_neu:
        schreiben(hl_voll, "-- hyprland.lua vor Alpe (Testbaum)\n")
    hl_summe = summe(hl_voll)
    aus, _a = entfernen("--alles", "--check")
    check("älteste hyprland.lua vor Alpe" not in aus_ohne.stdout
          and "älteste hyprland.lua vor Alpe (Sicherung, laut Umzug): ~/%s – zurückspielen von Hand: cp ~/%s "
              "~/.config/hypr/hyprland.lua" % (hl_rel, hl_rel) in aus.stdout and summe(hl_voll) == hl_summe,
          "F1.13b: «alpe entfernen --alles» nennt die älteste hyprland.lua vor Alpe aus dem Protokoll des Umzugs (Nr. 152 "
          "(10)) und spielt sie nicht zurück; ohne Protokoll keine Zeile", aus.stdout[-600:])
    # CF3 zu F1.13b: Protokoll unlesbar – der Ordner der Sicherungen von 1.0 wird zum Nachsehen genannt; seit Plan 0.8
    # Nr. 157 (8) in der Haltmeldung zu Beginn (Rückgabewert 4, vor jeder Änderung)
    with open(proto, "w", encoding="utf-8") as handle:
        handle.write("{kaputt\n")
    aus_k, _a = entfernen("--alles", "--check")
    flach_k = " ".join(aus_k.stdout.split())
    check(aus_k.returncode == 4 and "alpe entfernen hält an – nichts geändert" in aus_k.stdout
          and "~/.config/hypr/.dms-backups/" in flach_k and "laut Umzug" not in aus_k.stdout,
          "CF3 zu F1.13b, Nr. 157 (8): «alpe entfernen --alles» mit unlesbarem Protokoll hält an (4) und nennt den Ordner "
          "der Sicherungen von 1.0", aus_k.stdout[-600:])
    if proto_vorher is None:
        os.remove(proto)
    else:
        with open(proto, "wb") as handle:
            handle.write(proto_vorher)
    os.remove(os.path.join(baum, "tools", "umzug.py"))
    if hl_neu:
        os.remove(hl_voll)
    # alpe-namen-ausnahme: umzug-ende

    # Zweiter Lauf: die Einbindung ist auskommentiert, keine Merkliste mehr – ~/.config/hypr/alpe geht, die Sicherung
    # darunter bleibt; gezeigt wird nur alpe-shell
    schreiben(dotfiles2, '-- local farben = require("alpe.colors")\n')
    aus, aufrufe = entfernen("--alles", "--ja")
    check(aus.returncode == 0 and not os.path.exists(os.path.join(cfg, "hypr", "alpe"))
          and os.path.isfile(os.path.join(cfg, "hypr", ".alpe-backups", "2026-11-01_12-00-00", "hyprland.lua")),
          "E4.15c: ~/.config/hypr/alpe weg, wenn nichts es mehr einbindet; .alpe-backups bleibt", aus.stdout[-800:])
    check([a for a in aufrufe if a.startswith("pacman")] == ["pacman -Q alpe-shell", "pacman -Rs --print alpe-shell"]
          and "gezeigt wird nur alpe-shell" in aus.stdout,
          "E4.15c: ohne Merkliste wird nur alpe-shell gezeigt", [aufrufe, aus.stdout[-600:]])
    check(all(os.path.isfile(p) for p in sicherungen_alles) and {p: summe(p) for p in sicherungen_alles} == summen_alles,
          "E4.15c: zweiter Lauf mit --alles: Sicherungen weiter bytegleich", [p for p in sicherungen_alles if not os.path.isfile(p)])

    # N4 (Plan 0.8 Nr. 151 (4)): entwicklung.conf mit der Kopfzeile von «alpe entwicklung ein» geht, dann daemon-reload;
    # ein fremder entwicklung.conf bleibt und wird genannt; --check entfernt nichts. Kopfzeile wie ENTW_KOPF in tools/alpe.
    kopf_alpe = re.search(r'^ENTW_KOPF="([^"]+)"$', open(os.path.join(os.path.dirname(QUELLE), "alpe"), encoding="utf-8").read(),
                          re.M)
    kopf_entf = re.search(r'^ENTW_KOPF="([^"]+)"$', open(QUELLE, encoding="utf-8").read(), re.M)
    check(kopf_alpe and kopf_entf and kopf_alpe.group(1) == kopf_entf.group(1),
          "N4: Kopfzeile in entfernen.sh gleich ENTW_KOPF in tools/alpe", [kopf_alpe, kopf_entf])
    entw = os.path.join(cfg, "systemd", "user", "alpe.service.d", "entwicklung.conf")
    eigener = (kopf_alpe.group(1) if kopf_alpe else "#") + "\n[Service]\nEnvironment=ALPE_SHELL_DIR=/srv/klon/shell " \
        "ALPE_DIENST=%s/.local/lib/alpe/alpe-dienst\n" % heim
    schreiben(entw, eigener)
    aus, aufrufe = entfernen("--check")
    check(aus.returncode == 0 and os.path.isfile(entw) and "entwicklung.conf" in aus.stdout,
          "N4: --check lässt entwicklung.conf liegen und nennt sie", aus.stdout[-800:])
    aus, aufrufe = entfernen("--ja")
    check(aus.returncode == 0 and not os.path.lexists(entw) and not os.path.exists(os.path.dirname(entw))
          and "entfernt: ~/.config/systemd/user/alpe.service.d/entwicklung.conf" in aus.stdout,
          "N4: entwicklung.conf mit der Kopfzeile von «alpe entwicklung ein» entfernt (leerer Ordner mit)", aus.stdout[-800:])
    check("systemctl --user daemon-reload" in aufrufe, "N4: danach daemon-reload", aufrufe)
    fremd = "# eigener Drop-in\n[Service]\nEnvironment=ALPE_SHELL_DIR=/srv/anders/shell\n"
    schreiben(entw, fremd)
    schreiben(os.path.join(os.path.dirname(entw), "kde.conf"), "[Service]\n")
    aus, aufrufe = entfernen("--ja")
    check(aus.returncode == 0 and os.path.isfile(entw) and open(entw, encoding="utf-8").read() == fremd
          and "bleibt: ~/.config/systemd/user/alpe.service.d/entwicklung.conf (stammt nicht von «alpe entwicklung ein»)" in aus.stdout,
          "N4: fremder entwicklung.conf bleibt unverändert und wird genannt", aus.stdout[-800:])
    os.remove(entw)
    os.remove(os.path.join(os.path.dirname(entw), "kde.conf"))
    os.rmdir(os.path.dirname(entw))

    # PA4 (F2.5): hält bootstrap.sh --undo an (4) oder lässt etwas stehen (1), entfernt entfernen.sh den Drop-in alpe.conf
    # nicht selbst, nennt den Stand und endet mit 1; mit 0 geht der Drop-in; mit --check wird «--undo --check» gerufen.
    # bootstrap.sh als Attrappe im Temp-Baum (danach wieder weg – der Baum bleibt sonst ohne bootstrap.sh)
    boot = os.path.join(baum, "bootstrap.sh")
    # alpe-namen-ausnahme: umzug-ende – der Drop-in von bootstrap.sh an der Unit von 1.0
    drop_a = os.path.join(heim, ".config/systemd/user/dms.service.d/alpe.conf")
    # alpe-namen-ausnahme: umzug-ende
    pa4 = []
    for rc_boot, soll_da, soll_rc in ((4, True, 1), (1, True, 1), (0, False, 0)):
        schreiben(drop_a, "# Alpe: die Shell aus ~/alpe/shell starten (Testbaum)\n[Service]\nExecStart=\n")
        # die Attrappe entfernt den Drop-in nur bei 0 selbst (wie bootstrap.sh); entfernen.sh entfernt ihn nie selbst
        weg = 'rm -f "%s"\n' % drop_a if rc_boot == 0 else ""
        skript(boot, 'echo "bootstrap $*" >> "%s"\necho "Attrappe von bootstrap.sh"\n%sexit %d\n' % (liste, weg, rc_boot))
        aus, aufrufe = entfernen("--ja")
        if not (os.path.exists(drop_a) == soll_da and aus.returncode == soll_rc and "bootstrap --undo" in aufrufe
                and "Attrappe von bootstrap.sh" in aus.stdout
                and (("bootstrap.sh --undo endete mit %d" % rc_boot) in aus.stdout) == soll_da):
            pa4.append((rc_boot, os.path.exists(drop_a), aus.returncode, aufrufe, aus.stdout[-600:]))
    schreiben(drop_a, "# Alpe (Testbaum)\n[Service]\n")
    skript(boot, 'echo "bootstrap $*" >> "%s"\nexit 0\n' % liste)
    vorher_a = summe(drop_a)
    aus, aufrufe = entfernen("--check")
    if not ("bootstrap --undo --check" in aufrufe and summe(drop_a) == vorher_a and aus.returncode == 0):
        pa4.append(("--check", aufrufe, aus.stdout[-400:]))
    check(pa4 == [], "PA4: bootstrap.sh --undo hält an bzw. lässt stehen – der Drop-in alpe.conf bleibt, der Stand wird "
                     "genannt, Rückgabewert 1; mit 0 geht er; --check ruft «--undo --check» und ändert nichts", pa4)
    # N1 der Prüfung zu b2dcadb: hält bootstrap.sh --undo an (4) oder lässt etwas stehen (1), bleibt mit --alles auch der
    # eigene Baum (der stehengebliebene Start von 1.0 zeigt hinein); Rückgabewert 1
    # NA5 der Prüfung zu 84392b7: je Rückgabewert eine eigene Kopie des Baums (auf einem alten Stand löschte der erste
    # Lauf den Baum, und der zweite brach ab), dazu die Gegenkontrolle mit 0: dann geht der Baum mit --alles
    n1 = []
    vorlage_n1 = os.path.join(tmp, "baum-vorlage-n1")
    shutil.copytree(baum, vorlage_n1, symlinks=True)
    skript_rel = os.path.relpath(skript_kopie, baum)
    for rc_boot in (4, 1, 0):
        baum_n = os.path.join(tmp, "baum-n1-%d" % rc_boot)
        shutil.copytree(vorlage_n1, baum_n, symlinks=True)
        skript_n, boot_n = os.path.join(baum_n, skript_rel), os.path.join(baum_n, "bootstrap.sh")
        schreiben(drop_a, "# Alpe (Testbaum)\n[Service]\n")
        weg = 'rm -f "%s"\n' % drop_a if rc_boot == 0 else ""
        skript(boot_n, 'echo "bootstrap $*" >> "%s"\n%sexit %d\n' % (liste, weg, rc_boot))
        if os.path.exists(liste):
            os.remove(liste)
        aus = subprocess.run(["bash", skript_n, "--alles", "--ja"], capture_output=True, text=True, env=basis, timeout=60,
                             stdin=subprocess.DEVNULL, start_new_session=True)
        if rc_boot == 0:
            ok_n1 = aus.returncode == 0 and not os.path.exists(baum_n) and not os.path.exists(drop_a)
        else:
            ok_n1 = (aus.returncode == 1 and os.path.isfile(skript_n) and os.path.isfile(boot_n) and os.path.exists(drop_a)
                     and "bleibt: " in aus.stdout and "der Start der Shell ist noch umgelenkt" in aus.stdout)
        if not ok_n1:
            n1.append((rc_boot, aus.returncode, os.path.isfile(skript_n), aus.stdout[-500:]))
        shutil.rmtree(baum_n, ignore_errors=True)
    shutil.rmtree(vorlage_n1, ignore_errors=True)
    schreiben(drop_a, "# Alpe (Testbaum)\n[Service]\n")
    check(n1 == [], "N1: hält bootstrap.sh --undo an (4) bzw. lässt etwas stehen (1), bleibt mit --alles der eigene Baum "
                    "samt bootstrap.sh und der Drop-in; genannt, Rückgabewert 1; mit 0 gehen Baum und Drop-in (Gegenkontrolle)",
          n1)
    # N5 k: mit dem echten bootstrap.sh (und tools/umzug.py) im Baum – ein offener Umzug (Status «wartet») hält an, der
    # Drop-in bleibt. Seit Plan 0.8 Nr. 156 (6), Frage 7 (b): «alpe entfernen» hält schon zu Beginn an (4), vor jeder
    # Änderung – der ganze Temp-HOME bleibt samt Zeiten, auch im Probelauf
    def heim_stand():
        aus_stand = {}
        for ort, ordner, dateien in os.walk(heim):
            for n in ordner + dateien:
                p = os.path.join(ort, n)
                st = os.lstat(p)
                aus_stand[os.path.relpath(p, heim)] = (st.st_mode, st.st_size, st.st_mtime_ns, st.st_ino)
        return aus_stand
    shutil.copy2(os.path.join(REPO, "bootstrap.sh"), boot)
    shutil.copy2(os.path.join(REPO, "tools", "umzug.py"), os.path.join(baum, "tools", "umzug.py"))
    schreiben(os.path.join(heim, ".config/alpe/umzug-1.1/protokoll.json"),
              json.dumps({"status": "wartet", "schritte": {}}) + "\n")
    wurzel_k = os.path.join(tmp, "wurzel-k")
    os.makedirs(wurzel_k)
    vorher_a = summe(drop_a)
    env_k = dict(ALPE_UMZUG_NUR_TEMP="1", ALPE_UMZUG_WURZEL=wurzel_k, ALPE_BOOTSTRAP_NUR_TEMP="1",
                 TMPDIR=os.path.realpath(tempfile.gettempdir()))
    for args_k in (("--ja", "--check"), ("--ja",), ("--alles", "--ja")):
        stand_vor = heim_stand()
        if "--alles" in args_k:
            # Befund 3 der Prüfung zu c4fc74f: «--alles» in einer eigenen Kopie des Baums – auf einem alten Stand ohne Halt
            # zu Beginn löschte es sonst den Baum, und die folgenden Prüfungen wären nur Folgefehler
            baum_k = os.path.join(tmp, "baum-n5k")
            shutil.copytree(baum, baum_k, symlinks=True)
            if os.path.exists(liste):
                os.remove(liste)
            aus = subprocess.run(["bash", os.path.join(baum_k, os.path.relpath(skript_kopie, baum)), *args_k],
                                 capture_output=True, text=True, env=dict(basis, **env_k), timeout=60,
                                 stdin=subprocess.DEVNULL, start_new_session=True)
            aufrufe = open(liste, encoding="utf-8").read().splitlines() if os.path.exists(liste) else []
            shutil.rmtree(baum_k, ignore_errors=True)
        else:
            aus, aufrufe = entfernen(*args_k, **env_k)
        check(aus.returncode == 4 and summe(drop_a) == vorher_a and heim_stand() == stand_vor
              and "alpe entfernen hält an – nichts geändert" in aus.stdout and "Start der Shell" not in aus.stdout
              and not [a for a in aufrufe if a.startswith(("systemctl", "kwriteconfig6", "bootstrap"))],
              "N5 k, Nr. 156 (6) Frage 7 (b): offener Umzug – «alpe entfernen %s» hält zu Beginn an (4), nichts geändert "
              "(Temp-HOME samt Zeiten gleich), kein Aufruf" % " ".join(args_k),
              aus.stdout[-600:] + str(aufrufe))
    # Plan 0.8 Nr. 157 (8): ist der Stand des Umzugs nicht lesbar, hält «alpe entfernen» ebenfalls vor jeder Änderung an
    # (4), im Probelauf wie ohne – die Meldung des Umzugs steht in der Ausgabe (K1 der Prüfung zu 439e86d), dazu der Ordner
    # des Umzugs samt Archiv, die Sicherungen von 1.0 (CF3) und der Ausweg; nichts geändert, kein Aufruf
    schreiben(os.path.join(heim, ".config/alpe/umzug-1.1/protokoll.json"), "{kaputt\n")
    unlesbar = []
    for args_u in (("--ja", "--check"), ("--ja",), ("--alles", "--ja")):
        st_u = heim_stand()
        aus_u, aufrufe_u = entfernen(*args_u, **env_k)
        flach_u = " ".join(aus_u.stdout.split())
        # Plan 0.8 Nr. 158 (8): die Meldung nennt die Datei und den Grund (alle Generationen geprüft)
        if not (aus_u.returncode == 4 and "Stand des Umzugs nicht lesbar (alle Generationen geprüft)" in aus_u.stdout
                and "~/.config/alpe/umzug-1.1/protokoll.json: kaputtes JSON (Zeile 1, Spalte 2" in aus_u.stdout
                and "alpe entfernen hält an – nichts geändert" in aus_u.stdout
                # alpe-namen-ausnahme: umzug-ende – Sicherungsordner von 1.0 in der Haltmeldung
                and "~/.config/alpe/umzug-1.1/ (protokoll.json und sicherung.tar.gz, weitere Generationen in den "
                    "Unterordnern mit Zeitstempel)" in flach_u and "~/.config/hypr/.dms-backups/" in flach_u
                # alpe-namen-ausnahme: umzug-ende
                and "Ausweg: «alpe umzug --auskunft unlesbar» und «alpe doctor» nennen, was nicht lesbar ist" in flach_u
                and "nichts darunter löschen oder verschieben" in flach_u
                # Befund 1 der Prüfung zu Teil 2: kein Ausweg, der den Ordner des Umzugs verschiebt (ausserhalb jeder
                # Schutzliste nähme «--alles» ihn samt Archiv weg) – Wahl des Auswegs beim Maintainer geparkt
                and " mv " not in flach_u and "beiseite" not in flach_u
                and "Probelauf – nichts" not in aus_u.stdout and heim_stand() == st_u
                and not [a for a in aufrufe_u if a.startswith(("systemctl", "kwriteconfig6", "bootstrap"))]):
            unlesbar.append((args_u, aus_u.returncode, aus_u.stdout[-700:], aufrufe_u))
    check(unlesbar == [],
          "Nr. 157 (8), unlesbarer Stand: «alpe entfernen» (--check, ohne, --alles) hält zu Beginn an (4), nennt den Ordner "
          "des Umzugs, die Sicherungen von 1.0 und den Ausweg; nichts geändert, kein Aufruf", unlesbar)
    # Plan 0.8 Nr. 158 (8): «alpe entfernen» prüft alle Generationen – eine ältere unlesbare bei lesbarer, zurückgenommener
    # jüngster hält ebenso an (rot vor Nr. 158 (8): «--auskunft laeuft» las nur die jüngste); nur im Probelauf geprüft
    schreiben(os.path.join(heim, ".config/alpe/umzug-1.1/20261201-120000/protokoll.json"),
              '{"status": "zurueckgenommen", "schritte": {}}\n')
    st_g = heim_stand()
    aus_g, aufrufe_g = entfernen("--ja", "--check", **env_k)
    check(aus_g.returncode == 4 and "~/.config/alpe/umzug-1.1/protokoll.json: kaputtes JSON" in aus_g.stdout
          and "20261201-120000/protokoll.json" not in aus_g.stdout and heim_stand() == st_g
          and "Probelauf – nichts" not in aus_g.stdout,
          "Nr. 158 (8): ältere Generation unlesbar, jüngste lesbar – «alpe entfernen --check» hält an (4) und nennt genau "
          "die unlesbare Datei samt Grund; nichts geändert", aus_g.stdout[-900:])
    # Auflage K-c (K9 der Gruppenprüfung): die Auskunft «unlesbar» ruft entfernen.sh mit -W ignore – Warnungen von Python
    # gehören nicht in die Liste «Datei und Grund» (statisch geprüft: eine Warnung lässt sich hier nicht verlässlich auslösen)
    zeilen_k9 = [z for z in open(QUELLE, encoding="utf-8").read().splitlines()
                 if "--auskunft unlesbar" in z and "python3" in z]
    check(zeilen_k9 and all(" -W ignore " in z for z in zeilen_k9),
          "K-c (K9): entfernen.sh ruft «umzug.py --auskunft unlesbar» mit python3 -W ignore", zeilen_k9)
    # robust für Gegenproben: auf einem alten Stand ohne Halt kann «--ja»/«--alles» den Ordner schon entfernt haben
    shutil.rmtree(os.path.join(heim, ".config/alpe/umzug-1.1"), ignore_errors=True)
    # robust für Gegenproben: auf einem alten Stand (N1) kann «--alles» den Baum schon gelöscht haben
    for weg_k in (os.path.join(baum, "tools", "umzug.py"), boot):
        if os.path.lexists(weg_k):
            os.remove(weg_k)
    # Frage 8 zur Prüfung von b2dcadb, Weg (c): ohne bootstrap.sh (Paket) bleibt der Drop-in und wird genannt; mit der
    # Ergänzung (b) aus Plan 0.8 Nr. 156 (6): Rückgabewert 1, der Schluss sagt, dass etwas liegen blieb (nicht «wie vor
    # Alpe»), und der Bau unter ~/.local/lib/alpe bleibt mit dem Drop-in (NA2)
    bau_8 = os.path.join(heim, ".local/lib/alpe/alpe")
    schreiben(bau_8, "#!/bin/sh\n# Bau von 1.0 (Testbaum)\n")
    aus, aufrufe = entfernen("--ja")
    # alpe-namen-ausnahme: umzug-ende – die Meldung nennt den Drop-in an der Unit von 1.0
    check(os.path.exists(drop_a) and summe(drop_a) == vorher_a
          and "bleibt: ~/.config/systemd/user/dms.service.d/alpe.conf (Umlenkung von Alpe 1.0)" in aus.stdout,
    # alpe-namen-ausnahme: umzug-ende
          "Frage 8 (c): ohne bootstrap.sh bleibt der Drop-in alpe.conf von 1.0 und wird genannt", aus.stdout[-400:])
    check(aus.returncode == 1 and "Nicht alles entfernt" in aus.stdout and "dann ist der Rechner wie vor Alpe" not in aus.stdout
          and os.path.isfile(bau_8) and "bleibt: ~/.local/lib/alpe" in aus.stdout,
          "Nr. 156 (6), Frage 8 (b) und NA2: Rückgabewert 1, der Schluss nennt, dass etwas liegen blieb; ~/.local/lib/alpe "
          "bleibt mit dem Drop-in", "rc %s\n%s" % (aus.returncode, aus.stdout[-500:]))
    # robust für Gegenproben: auf einem alten Stand entfernte entfernen.sh den Drop-in selbst
    if os.path.lexists(drop_a):
        os.remove(drop_a)
    shutil.rmtree(os.path.join(heim, ".local/lib/alpe"), ignore_errors=True)

    # K2 der Prüfung zu 64f0608 (F2.6, Frage B-4, Weg (a)): die Dateiliste von «get.sh --aus-quelle» bleibt samt
    # ~/.local/share/alpe, der Rückweg wird genannt
    liste_aq = os.path.join(heim, ".local/share/alpe/aus-quelle-dateien")
    schreiben(liste_aq, "%s\tbin/alpe-dienst\n" % ("0" * 64))
    aus, aufrufe = entfernen("--ja")
    check(os.path.isfile(liste_aq) and "danach: get.sh --aus-quelle --zurueck" in aus.stdout,
          "K2: die Dateiliste von get.sh --aus-quelle bleibt (samt ~/.local/share/alpe), der Rückweg wird genannt",
          aus.stdout[-400:])
    # F2.6-6 (offen notiert am 07.12.): auf einem alten Stand ist der Ordner womöglich schon weg – kein Traceback
    shutil.rmtree(os.path.join(heim, ".local/share/alpe"), ignore_errors=True)

    # alpe-namen-ausnahme: umzug-ende – Bäume mit reinem DMS (Plan 7.11, D3.5)
    # Plan 7.11 (D3.5): «alpe entfernen --alles» bei «DMS erkannt» – die Ordner von DMS bleiben byte- und inodegleich, kein
    # Anhalten oder Ausschalten von dms.service (nur die lesenden Abfragen is-active/is-enabled), unter KDE auch nicht über
    # kde-sitzung.sh aus und plasma-jetzt (rot auf dem Stand vor D3.5: dort leerte --alles die Ordner und hielt dms.service
    # an bzw. schaltete es unter KDE aus).
    # Gegenfall: derselbe Baum mit einem Merkmal von 1.0 (hypr/alpe.conf) – dann wie bisher. N1 der Prüfung zu D3.5: dazu
    # ohne Spuren (Ordner von DMS ohne settings.json, keine Unit – DMS schreibt settings.json erst beim ersten Speichern)
    # ohne Merkmal (bleibt) und mit Merkmal (Reste von 1.0: geleert), und die Art nicht zu bestimmen (umzug.py fehlt in der
    # Kopie: bleibt). Je Fall eine eigene Prüfung (Befund 4). Eigene Bäume und eine eigene Kopie des Skripts samt umzug.py
    # und kde-sitzung.sh (--alles entfernt den Baum nicht, prüft aber das Repository)
    sys.path.insert(0, os.path.join(REPO, "tests"))
    import umzug_baeume as baeume  # noqa: E402
    dms_ordner = [".config/dms", ".local/state/dms", ".cache/dms"]

    def ohne_spur(h, sitzung):
        """Ordner von DMS ohne settings.json und ohne Unit (DMS über exec-once, nie gespeichert)."""
        baeume._plugin(h, ".config/dms/plugins/wetterFremd", "wetterFremd", "import QtQuick\nItem {}\n")
        baeume.datei(h, ".config/dms/plugin_settings.json", "{}\n")
        baeume.datei(h, ".local/state/dms/session.json", '{"wallpaperPath": ""}\n')
        baeume.datei(h, ".cache/dms/notification_history.json", "[]\n")
    def nach_aus_quelle(h, sitzung):
        """D3.7: reines DMS und was «get.sh --aus-quelle» danach hinterlässt – ~/alpe als Repository von 1.1, die
        Installation unter ~/.local samt Dateiliste und dem Verweis ~/.local/bin/alpe → ../share/alpe/tools/alpe."""
        baeume.baue_dms(h, sitzung)
        baeume.datei(h, "alpe/.git/HEAD", "ref: refs/heads/main\n")
        baeume.datei(h, "alpe/shell/shell.qml", "// Alpe 1.1 (Testbaum)\n")
        baeume.datei(h, "alpe/tools/alpe", "#!/usr/bin/env bash\necho 'alpe 1.1 (Testbaum)'\n", 0o755)
        baeume.datei(h, ".local/share/alpe/tools/alpe", "alpe (Testbaum)\n")
        baeume.datei(h, ".local/share/alpe/aus-quelle-dateien", "%s\tshare/alpe/tools/alpe\n" % ("0" * 64))
        baeume.verweis(h, ".local/bin/alpe", "../share/alpe/tools/alpe")
    faelle_d35 = (("DMS erkannt nach «get.sh --aus-quelle» (D3.7)", "hyprland", "Hyprland", nach_aus_quelle, False, True,
                   "bleibt"),
                  ("DMS erkannt, KDE", "kde", "KDE", baeume.baue_dms, False, True, "bleibt"),
                  ("DMS erkannt, Hyprland", "hyprland", "Hyprland", baeume.baue_dms, False, True, "bleibt"),
                  ("1.0 (hypr/alpe.conf)", "hyprland", "Hyprland", baeume.baue_dms, True, True, "bleibt10"),
                  ("keine Spur, kein Merkmal", "hyprland", "Hyprland", ohne_spur, False, True, "bleibt"),
                  ("keine Spur, Merkmal (Reste von 1.0)", "hyprland", "Hyprland", ohne_spur, True, True, "bleibt10"),
                  ("Art nicht zu bestimmen (umzug.py fehlt)", "hyprland", "Hyprland", baeume.baue_dms, False, False,
                   "bleibt"))
    for name_d, sitzung, desktop, bauen, merkmal, mit_umzug, erwartet in faelle_d35:
        d35 = []
        h = baeume.neues_heim("alpe-test-entfernen-dms-")
        try:
            os.makedirs(os.path.join(h, "run"), mode=0o700, exist_ok=True)
            bauen(h, sitzung)
            if merkmal:
                baeume.merkmal_setzen(h, "hypr-alpe-conf")
            baum_d = os.path.join(tmp, "baum-dms-%d" % len(os.listdir(tmp)))
            os.makedirs(os.path.join(baum_d, "tools"))
            for n in ("entfernen.sh", "umzug.py", "kde-sitzung.sh"):
                if n != "umzug.py" or mit_umzug:
                    shutil.copy2(os.path.join(REPO, "tools", n), os.path.join(baum_d, "tools", n))
            wurzel_d = os.path.join(tmp, "wurzel-dms-leer")
            os.makedirs(wurzel_d, exist_ok=True)
            env_d = dict(basis, HOME=h, XDG_CONFIG_HOME=h + "/.config", XDG_DATA_HOME=h + "/.local/share",
                         XDG_STATE_HOME=h + "/.local/state", XDG_CACHE_HOME=h + "/.cache", XDG_RUNTIME_DIR=h + "/run",
                         XDG_CURRENT_DESKTOP=desktop, ATTRAPPE_DMS_AKTIV="1", ALPE_UMZUG_NUR_TEMP="1",
                         ALPE_UMZUG_WURZEL=wurzel_d, ALPE_KREADCONFIG=os.path.join(tmp, "kein-kreadconfig"))
            st_vor = baeume.stand(h, dms_ordner)
            if os.path.exists(liste):
                os.remove(liste)
            aus_d = subprocess.run(["bash", os.path.join(baum_d, "tools", "entfernen.sh"), "--alles", "--ja"],
                                   capture_output=True, text=True, env=env_d, timeout=120, stdin=subprocess.DEVNULL,
                                   start_new_session=True)
            auf_d = open(liste, encoding="utf-8").read().splitlines() if os.path.exists(liste) else []
            st_nach = baeume.stand(h, dms_ordner)
            # nur die lesenden Abfragen is-active/is-enabled sind erlaubt – kein stop, disable, mask, start
            dms_anfass = [a for a in auf_d if "dms.service" in a and " is-active " not in a and " is-enabled " not in a]
            fallen_d = [a for a in auf_d if a.startswith("FALLE ")]
            if erwartet == "bleibt10":
                # B-11 (Plan 0.8 Nr. 162 (1), geparkt B11-G1, sichere Seite): bei Alpe 1.0 bzw. dessen Resten leert
                # --alles die Ordner von DMS nicht mehr (D3.5 tat es), nennt sie; dms.service hält es wie bisher an
                ok_d = (baeume.unterschiede(st_vor, st_nach) == []
                        and "bleibt: ~/.config/dms (Ordner von DMS mit Einstellungen von Alpe 1.0" in aus_d.stdout
                        and "bleibt: ~/.local/state/dms (Ordner von DMS mit Einstellungen von Alpe 1.0" in aus_d.stdout
                        and any(a.endswith("stop alpe.service dms.service") or a.endswith("stop dms.service")
                                for a in auf_d) and "DMS erkannt" not in aus_d.stdout)
            else:
                ok_d = (baeume.unterschiede(st_vor, st_nach) == [] and not dms_anfass
                        and "bleibt: ~/.config/dms" in aus_d.stdout and "bleibt: ~/.local/state/dms" in aus_d.stdout
                        and "bleibt: ~/.cache/dms" in aus_d.stdout
                        and "DMS läuft (dms.service) – bleibt" in aus_d.stdout
                        and (sitzung != "kde" or any("stop alpe.service" in a for a in auf_d))
                        and (not mit_umzug or "nicht zu bestimmen" not in aus_d.stdout)
                        and (mit_umzug or "nicht zu bestimmen" in aus_d.stdout))
            if not ok_d or fallen_d:
                d35.append((aus_d.returncode, baeume.unterschiede(st_vor, st_nach)[:5], dms_anfass, fallen_d, auf_d[-8:],
                            aus_d.stdout[-1200:]))
        finally:
            shutil.rmtree(h, ignore_errors=True)
        check(d35 == [],
              "D3.5 (%s, dms.service läuft): «alpe entfernen --alles» – %s" % (
                  name_d, "Ordner von DMS byte- und inodegleich und genannt (B-11, B11-G1), dms.service mit angehalten"
                  if erwartet == "bleibt10" else
                  "Ordner von DMS byte- und inodegleich und genannt, dms.service weder angehalten noch ausgeschaltet (auch "
                  "nicht über kde-sitzung.sh), genannt"), d35)
    # alpe-namen-ausnahme: umzug-ende

    # D4.4 (Plan 7.12, P4): «alpe entfernen» nennt den Rückweg von «alpe einrichten» unter Hyprland im Probelauf und führt
    # ihn aus, vor dem Leeren von ~/.config/alpe. Eigene Temp-HOMEs: eingerichtet mit tools/hypr_einrichten.py des
    # Repositorys am Pseudo-Terminal (Antwort «j»), entfernt mit einer Kopie von entfernen.sh samt umzug.py und
    # hypr_einrichten.py
    BEISPIEL_H = ("-- Beispielkonfiguration von Hyprland (Testbaum)\nhl.config({ general = { gaps_in = 4 } })\n"
                  "hl.bind(\"SUPER + Q\", hl.dsp.exec_cmd(\"kitty\"))\n")
    baum_h = os.path.join(tmp, "baum-hypr")
    os.makedirs(os.path.join(baum_h, "tools"))
    for n in ("entfernen.sh", "umzug.py", "hypr_einrichten.py"):
        shutil.copy2(os.path.join(REPO, "tools", n), os.path.join(baum_h, "tools", n))
    wurzel_h = os.path.join(tmp, "wurzel-hypr-leer")
    os.makedirs(wurzel_h)

    def hypr_heim(name):
        h = baeume.neues_heim("alpe-test-entfernen-hypr-%s-" % name)
        os.makedirs(os.path.join(h, "run"), mode=0o700, exist_ok=True)
        baeume.datei(h, ".config/hypr/hyprland.lua", BEISPIEL_H)
        env_h = dict(basis, HOME=h, XDG_CONFIG_HOME=h + "/.config", XDG_DATA_HOME=h + "/.local/share",
                     XDG_STATE_HOME=h + "/.local/state", XDG_CACHE_HOME=h + "/.cache", XDG_RUNTIME_DIR=h + "/run",
                     XDG_CURRENT_DESKTOP="Hyprland", ALPE_UMZUG_NUR_TEMP="1", ALPE_UMZUG_WURZEL=wurzel_h,
                     ALPE_HYPR_NUR_TEMP="1", TMPDIR=os.path.realpath(tempfile.gettempdir()))
        herr, knecht = pty.openpty()
        p = subprocess.Popen([sys.executable, "-I", os.path.join(REPO, "tools", "hypr_einrichten.py")], stdin=knecht,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env_h, cwd=h)
        os.close(knecht)
        os.write(herr, b"j\n")
        aus_e = p.communicate(timeout=120)[0]
        os.close(herr)
        return h, env_h, p.returncode, aus_e

    def entfernen_h(env_h, *args):
        if os.path.exists(liste):
            os.remove(liste)
        aus_h = subprocess.run(["bash", os.path.join(baum_h, "tools", "entfernen.sh"), *args], capture_output=True,
                               text=True, env=env_h, timeout=120, stdin=subprocess.DEVNULL, start_new_session=True)
        auf_h = open(liste, encoding="utf-8").read().splitlines() if os.path.exists(liste) else []
        return aus_h, [a for a in auf_h if a.startswith("FALLE ")]

    def lies_h(h, rel):
        p = os.path.join(h, rel)
        return open(p, encoding="utf-8").read() if os.path.isfile(p) else None

    heime_h = []
    try:
        # Probelauf, auch mit --alles: nennt Zeilen und Dateien, ändert nichts; ~/.config/hypr/alpe gilt im Probelauf nicht
        # als «eingebunden» von den Zeilen, die der Rückweg entfernt
        h, env_h, rc_e, aus_e = hypr_heim("probe")
        heime_h.append(h)
        st_h = baeume.stand(h)
        probe_h = []
        for args_h in (("--check", "--ja"), ("--alles", "--check", "--ja")):
            aus_h, fallen_h = entfernen_h(env_h, *args_h)
            if not (rc_e == 0 and "Hyprland – Einrichtung durch «alpe einrichten»" in aus_h.stdout
                    and 'würde entfernen – Zeile: require("alpe.binds") -- alpe-einrichten' in aus_h.stdout
                    and "würde entfernen: ~/.config/hypr/alpe/binds.lua" in aus_h.stdout
                    and "eingebunden von" not in aus_h.stdout and "gestartet von" not in aus_h.stdout
                    and baeume.unterschiede(st_h, baeume.stand(h)) == [] and not fallen_h):
                probe_h.append((args_h, rc_e, fallen_h, aus_e[-300:], aus_h.stdout[-1500:]))
        check(probe_h == [],
              "D4.4: «alpe entfernen --check» (auch mit --alles) nennt den Rückweg von «alpe einrichten» – Zeilen und "
              "Dateien –, zählt dessen Zeilen und Dateien nicht als Einbindung und ändert nichts (ganzer Baum samt Zeiten)",
              probe_h)

        # Ausführung ohne --alles: hyprland.lua bytegleich, hypr/alpe weg, die Sicherung bleibt, ~/.config/alpe bleibt
        # mit dem Protokoll «zurückgenommen»
        aus_h, fallen_h = entfernen_h(env_h, "--ja")
        sich_h = [n for n in os.listdir(os.path.join(h, ".config/hypr")) if n.startswith("hyprland.lua.vor-alpe-einrichten-")]
        check(lies_h(h, ".config/hypr/hyprland.lua") == BEISPIEL_H and not os.path.lexists(os.path.join(h, ".config/hypr/alpe"))
              and len(sich_h) == 1 and lies_h(h, ".config/hypr/" + sich_h[0]) == BEISPIEL_H
              and '"status": "zurueckgenommen"' in (lies_h(h, ".config/alpe/hypr-einrichten.json") or "")
              and "entfernt: ~/.config/hypr/alpe/binds.lua" in aus_h.stdout and not fallen_h,
              "D4.4: «alpe entfernen» führt den Rückweg aus – hyprland.lua bytegleich wie vorher, hypr/alpe weg, die "
              "Sicherung bleibt, ~/.config/alpe mit dem Protokoll «zurückgenommen»", aus_h.stdout[-1500:])

        # eine seit dem Einrichten geänderte Datei bleibt (ohne --alles) und wird genannt
        h, env_h, rc_e, _e = hypr_heim("geaendert")
        heime_h.append(h)
        if os.path.isfile(os.path.join(h, ".config/hypr/alpe/binds-user.lua")):
            with open(os.path.join(h, ".config/hypr/alpe/binds-user.lua"), "a", encoding="utf-8") as handle:
                handle.write('hl.bind("SUPER + Z", hl.dsp.exec_cmd("foot"))\n')
        aus_h, fallen_h = entfernen_h(env_h, "--ja")
        da_h = sorted(os.listdir(os.path.join(h, ".config/hypr/alpe"))) if os.path.isdir(os.path.join(h, ".config/hypr/alpe")) else []
        check(rc_e == 0 and da_h == ["binds-user.lua"] and lies_h(h, ".config/hypr/hyprland.lua") == BEISPIEL_H
              and "bleibt (seit dem Anlegen geändert): ~/.config/hypr/alpe/binds-user.lua" in aus_h.stdout and not fallen_h,
              "D4.4: eine seit dem Einrichten geänderte Datei bleibt und wird genannt; die Zeilen sind weg",
              (da_h, aus_h.stdout[-1200:]))

        # --alles: erst der Rückweg, dann ~/.config/alpe geleert (samt Protokoll)
        h, env_h, rc_e, _e = hypr_heim("alles")
        heime_h.append(h)
        aus_h, fallen_h = entfernen_h(env_h, "--alles", "--ja")
        check(rc_e == 0 and lies_h(h, ".config/hypr/hyprland.lua") == BEISPIEL_H
              and not os.path.lexists(os.path.join(h, ".config/hypr/alpe"))
              and not os.path.lexists(os.path.join(h, ".config/alpe/hypr-einrichten.json"))
              and "entfernt: ~/.config/hypr/alpe/binds.lua" in aus_h.stdout and not fallen_h,
              "D4.4: «alpe entfernen --alles» – erst der Rückweg, danach ~/.config/alpe samt Protokoll geleert",
              aus_h.stdout[-1200:])

        # hält der Rückweg an (Protokoll nicht lesbar), bleibt ~/.config/alpe samt Protokoll, auch mit --alles
        h, env_h, rc_e, _e = hypr_heim("kaputt")
        heime_h.append(h)
        lua_kaputt = lies_h(h, ".config/hypr/hyprland.lua")
        teile_kaputt = sorted(os.listdir(os.path.join(h, ".config/hypr/alpe"))) if os.path.isdir(
            os.path.join(h, ".config/hypr/alpe")) else []
        baeume.datei(h, ".config/alpe/hypr-einrichten.json", "{kaputt\n")
        aus_h, fallen_h = entfernen_h(env_h, "--alles", "--ja")
        teile_nach = sorted(os.listdir(os.path.join(h, ".config/hypr/alpe"))) if os.path.isdir(
            os.path.join(h, ".config/hypr/alpe")) else []
        # T48 der Prüfung zu D4.4: dazu hyprland.lua unverändert und ~/.config/hypr/alpe noch da (die Zeilen mit Marke laden
        # es weiter – sonst hielte Hyprland an einem fehlenden Modul an)
        check(lies_h(h, ".config/alpe/hypr-einrichten.json") == "{kaputt\n"
              and "Rückweg angehalten (Rückgabewert 1)" in aus_h.stdout
              and "bleibt: ~/.config/alpe – Protokoll von «alpe einrichten»" in aus_h.stdout and not fallen_h
              and lua_kaputt is not None and "-- alpe-einrichten" in lua_kaputt
              and lies_h(h, ".config/hypr/hyprland.lua") == lua_kaputt and len(teile_kaputt) == 10
              and teile_nach == teile_kaputt and "bleibt: ~/.config/hypr/alpe – eingebunden von" in aus_h.stdout,
              "D4.4 (T48): hält der Rückweg an (Protokoll nicht lesbar), bleibt ~/.config/alpe samt Protokoll, auch mit "
              "--alles; hyprland.lua unverändert, ~/.config/hypr/alpe mit allen zehn Teilen noch da; genannt",
              (teile_nach, aus_h.stdout[-1200:]))

        # T49 der Prüfung zu D4.4: --alles --check mit einer geänderten Datei – die Zeile, dass sie mit --alles mitgeht
        h, env_h, rc_e, _e = hypr_heim("alles-geaendert")
        heime_h.append(h)
        if os.path.isfile(os.path.join(h, ".config/hypr/alpe/colors.lua")):
            with open(os.path.join(h, ".config/hypr/alpe/colors.lua"), "a", encoding="utf-8") as handle:
                handle.write("-- von der Shell geändert (Testbaum)\n")
        aus_h, fallen_h = entfernen_h(env_h, "--alles", "--check", "--ja")
        check(rc_e == 0 and "bleibt (seit dem Anlegen geändert): ~/.config/hypr/alpe/colors.lua" in aus_h.stdout
              and "mit --alles gehen auch die geänderten Teile unter ~/.config/hypr/alpe" in aus_h.stdout and not fallen_h,
              "D4.4 (T49): «--alles --check» mit einer geänderten Datei sagt, dass sie mit --alles mitgeht",
              aus_h.stdout[-1200:])
    finally:
        for h_weg in heime_h:
            shutil.rmtree(h_weg, ignore_errors=True)

    # alpe-namen-ausnahme: umzug-ende – B-11: Bäume mit DMS und mit Alpe 1.0
    # B-11 (Plan 0.8 Nr. 162 (1); Auftrag vom 14.12.2026, Teil 1.2/1.3, Punkt 2.2 vom 04.12.2026): «alpe entfernen»
    # schreibt und löscht nie in den Ordnern von DMS; die Einstellungen der Shell von vor dem Design kommen nur aus der
    # ältesten Sicherung mit Marke (design.py herkunft «1.1») nach ~/.config/alpe bzw. ~/.local/state/alpe zurück – mit
    # Sicherung der vorigen Fassung, Temp-Datei und mv, Abbruch mit Fortsetzen und Rückweg; aus einer unklaren Sicherung
    # kommt nichts zurück, genannt werden Datei und Handgriff. Eigene Temp-HOMEs und eine eigene Kopie des Skripts samt
    # umzug.py, kde-sitzung.sh und design.py (die Marke schreibt design.py selbst, herkunft_schreiben). Auf dem Stand vor
    # B-11 rot: Einstellungen von DMS überschrieben, cp-Fehler ohne DMS, Plugins unter ~/.config/dms/plugins gelöscht.
    baum_b = os.path.join(tmp, "baum-b11")
    os.makedirs(os.path.join(baum_b, "tools"))
    for n in ("entfernen.sh", "umzug.py", "kde-sitzung.sh", "design.py"):
        shutil.copy2(os.path.join(REPO, "tools", n), os.path.join(baum_b, "tools", n))
    # die Plugins, die Alpe mitliefert (nur die Namen zählen: entfernen.sh liest «$HERE/plugins/*/»)
    for n in os.listdir(os.path.join(REPO, "plugins")):
        if os.path.isdir(os.path.join(REPO, "plugins", n)):
            os.makedirs(os.path.join(baum_b, "plugins", n))
    baum_ohne_design = os.path.join(tmp, "baum-b11-ohne-design")
    os.makedirs(os.path.join(baum_ohne_design, "tools"))
    for n in ("entfernen.sh", "umzug.py", "kde-sitzung.sh"):
        shutil.copy2(os.path.join(REPO, "tools", n), os.path.join(baum_ohne_design, "tools", n))
    # Nachbesserung 1.2b, Befund 6: design.py stürzt ab bzw. endet mit 1 (Attrappe, vom Test im eigenen Temp-Ordner angelegt)
    baum_design_kaputt = os.path.join(tmp, "baum-b11-design-kaputt")
    os.makedirs(os.path.join(baum_design_kaputt, "tools"))
    for n in ("entfernen.sh", "umzug.py", "kde-sitzung.sh"):
        shutil.copy2(os.path.join(REPO, "tools", n), os.path.join(baum_design_kaputt, "tools", n))
    schreiben(os.path.join(baum_design_kaputt, "tools", "design.py"), "import sys\nsys.exit(1)\n")
    wurzel_b = os.path.join(tmp, "wurzel-b11-leer")
    os.makedirs(wurzel_b, exist_ok=True)
    heime_b = []
    # Nachbesserung 1.2b, Befund 2: ein echter Umzug von 1.0 mit tools/umzug.py im Temp-HOME, wie in der Messung 1.1 und
    # in tests/umzug_gemeinsam.py (lauf): Attrappen über ALPE_*, Fallen vorne im PATH, Paketwurzel mit alpe-shell
    attrappen_proto_b = os.path.join(tmp, "b11-attrappen.txt")
    attrappen_b = baeume.attrappen_anlegen(os.path.join(tmp, "b11-attrappen"), attrappen_proto_b)
    fallen_proto_b = os.path.join(tmp, "b11-fallen.txt")
    fallen_b = os.path.join(tmp, "b11-fallen")
    baeume.fallen_anlegen(fallen_b, fallen_proto_b)
    wurzel_paket_b = os.path.join(tmp, "wurzel-b11-paket")
    for p in ("usr/bin/alpe", "usr/lib/systemd/user/alpe.service", "usr/share/applications/alpe-open.desktop"):
        baeume.datei(wurzel_paket_b, p, "Attrappe des Pakets\n")
    baeume.datei(wurzel_paket_b, "usr/share/plasma/shells/org.alpe.desktop/metadata.json",
                 '{"KPlugin": {"Id": "org.alpe.desktop"}}\n')
    baeume.datei(wurzel_paket_b, "usr/share/plasma/shells/org.alpe.desktop/alpe-sperrpaket", "")

    def umziehen(h):
        """Umzug von 1.0 nach 1.1 im Temp-HOME H; gibt (Rückgabewert, Status der jüngsten Generation) zurück."""
        baeume.heim_pruefen(h)
        zusatz = dict(attrappen_b, ALPE_UMZUG_NUR_TEMP="1", ALPE_UMZUG_WURZEL=wurzel_paket_b,
                      XDG_DATA_DIRS=os.path.join(wurzel_paket_b, "usr", "share"),
                      ATTRAPPE_KREADCONFIG6_AUSGABE="org.alpe.desktop", ALPE_UMZUG_BOOT_ID="boot-umzug")
        r = subprocess.run([sys.executable, "-I", os.path.join(REPO, "tools", "umzug.py")], capture_output=True, text=True,
                           timeout=180, env=baeume.umgebung(h, "KDE", pfad_vorne=[fallen_b], extra=zusatz),
                           stdin=subprocess.DEVNULL, cwd=h)
        try:
            with open(os.path.join(h, ".config/alpe/umzug-1.1/protokoll.json"), encoding="utf-8") as handle:
                status = json.load(handle).get("status")
        except (OSError, ValueError):
            status = None
        return r.returncode, status, r.stdout[-600:] + r.stderr[-300:]
    VORHER_A = '{"fontFamily": "Vorher"}\n'
    JETZT_A = '{"fontFamily": "Inter Variable"}\n'

    def env_b(h, desktop):
        return dict(basis, HOME=h, XDG_CONFIG_HOME=h + "/.config", XDG_DATA_HOME=h + "/.local/share",
                    XDG_STATE_HOME=h + "/.local/state", XDG_CACHE_HOME=h + "/.cache", XDG_RUNTIME_DIR=h + "/run",
                    XDG_CURRENT_DESKTOP=desktop, ALPE_UMZUG_NUR_TEMP="1", ALPE_UMZUG_WURZEL=wurzel_b,
                    ALPE_KREADCONFIG=os.path.join(tmp, "kein-kreadconfig"))

    def lauf_b(h, desktop, *args, baum=None, **extra):
        if os.path.exists(liste):
            os.remove(liste)
        aus_b = subprocess.run(["bash", os.path.join(baum or baum_b, "tools", "entfernen.sh"), *args],
                               capture_output=True, text=True, env=dict(env_b(h, desktop), **extra), timeout=120,
                               stdin=subprocess.DEVNULL, start_new_session=True)
        auf_b = open(liste, encoding="utf-8").read().splitlines() if os.path.exists(liste) else []
        return aus_b, [a for a in auf_b if a.startswith("FALLE ")]

    def markiert(h, name, dateien):
        """Sicherung NAME mit DATEIEN {rel: Inhalt} und der Marke, geschrieben von design.py selbst."""
        ordner = os.path.join(h, ".config/alpe/design-sicherung", name)
        for rel, inhalt in dateien.items():
            baeume.datei(h, ".config/alpe/design-sicherung/%s/%s" % (name, rel), inhalt)
        code = ("import importlib.util, sys\nspec = importlib.util.spec_from_file_location('d', %r)\n"
                "m = importlib.util.module_from_spec(spec)\nspec.loader.exec_module(m)\n"
                "m.herkunft_schreiben(%r, [])\n" % (os.path.join(REPO, "tools", "design.py"), ordner))
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env_b(h, "KDE"), timeout=60)
        return r.returncode == 0 and os.path.isfile(os.path.join(ordner, "herkunft.json"))

    def zeilen_b(text):
        """Die Zeilen, die Probelauf und Lauf gleich nennen müssen."""
        return [z.strip() for z in text.splitlines()
                if z.strip().startswith(("zurück: ~", "unverändert:", "nicht zurückgespielt"))]

    def lies_b(h, rel):
        p = os.path.join(h, rel)
        return open(p, encoding="utf-8").read() if os.path.isfile(p) else None

    def sicherungen_b(h):
        return baeume.stand(h, [".config/alpe/design-sicherung"])

    dms_b = [".config/dms", ".local/state/dms", ".cache/dms"]
    try:
        # (1) DMS erkannt (KDE und Hyprland), ohne --alles, Sicherung mit Marke; dazu ein Plugin von DMS mit dem Namen
        # eines Plugins, das Alpe mitliefert
        for sitzung, desktop in (("kde", "KDE"), ("hyprland", "Hyprland")):
            h = baeume.neues_heim("alpe-test-entfernen-b11-dms-")
            heime_b.append(h)
            os.makedirs(os.path.join(h, "run"), mode=0o700, exist_ok=True)
            baeume.baue_dms(h, sitzung)
            baeume._plugin(h, ".config/dms/plugins/claudeCodeUsage", "claudeCodeUsage", "import QtQuick\nItem {}\n")
            baeume.datei(h, ".config/alpe/settings.json", JETZT_A)
            baeume.datei(h, ".config/alpe/plugin_settings.json", '{"alpeSport": {"enabled": true}}\n')
            baeume.datei(h, ".local/state/alpe/session.json", '{"wallpaperPath": "/design"}\n')
            ok_m = markiert(h, "20261205-100000", {"settings.json": VORHER_A, "plugin_settings.json": "{}\n",
                                                    "session.json": '{"wallpaperPath": ""}\n'})
            st0 = baeume.stand(h)
            dms0 = baeume.stand(h, dms_b)
            sich0 = sicherungen_b(h)
            aus_c, fallen_c = lauf_b(h, desktop, "--check")
            st1 = baeume.stand(h)
            check(ok_m and aus_c.returncode == 0 and baeume.unterschiede(st0, st1) == [] and not fallen_c,
                  "B-11 (DMS erkannt, %s): --check ändert im ganzen HOME nichts (sha256, Inode, Zeit)" % sitzung,
                  [ok_m, baeume.unterschiede(st0, st1)[:5], aus_c.stdout[-600:]])
            aus_j, fallen_j = lauf_b(h, desktop, "--ja")
            backups = [n for n in os.listdir(os.path.join(h, ".config/alpe"))
                       if n.startswith("settings.json.vor-entfernen-") and n.endswith(".alpe-backup")]
            check(aus_j.returncode == 0 and baeume.unterschiede(dms0, baeume.stand(h, dms_b)) == [] and not fallen_j
                  and "cp:" not in aus_j.stderr,
                  "B-11 (DMS erkannt, %s): ohne --alles – ~/.config/dms, ~/.local/state/dms, ~/.cache/dms gleich nach "
                  "sha256, Inode und Zeit (auch das gleichnamige Plugin von DMS bleibt)" % sitzung,
                  [baeume.unterschiede(dms0, baeume.stand(h, dms_b))[:6], aus_j.stderr[-300:], aus_j.stdout[-800:]])
            check(lies_b(h, ".config/alpe/settings.json") == VORHER_A
                  and lies_b(h, ".config/alpe/plugin_settings.json") == "{}\n"
                  and lies_b(h, ".local/state/alpe/session.json") == '{"wallpaperPath": ""}\n'
                  and len(backups) == 1 and lies_b(h, ".config/alpe/" + (backups or ["-"])[0]) == JETZT_A,
                  "B-11 (DMS erkannt, %s): die Einstellungen von vor dem Design aus der Sicherung mit Marke nach "
                  "~/.config/alpe und ~/.local/state/alpe; die vorige Fassung bleibt als *.vor-entfernen-<Zeit>.alpe-backup"
                  % sitzung, [backups, aus_j.stdout[-800:]])
            check(zeilen_b(aus_c.stdout) == zeilen_b(aus_j.stdout) and len(zeilen_b(aus_j.stdout)) == 3,
                  "B-11 (DMS erkannt, %s): der Probelauf nennt dieselben Zeilen «zurück:» wie der Lauf" % sitzung,
                  [zeilen_b(aus_c.stdout), zeilen_b(aus_j.stdout)])
            check(sicherungen_b(h) == sich0 and not [n for n in os.listdir(os.path.join(h, ".config/alpe"))
                                                     if n.startswith(".alpe-entfernen.")],
                  "B-11 (DMS erkannt, %s): Sicherungen gleich nach sha256, Inode und Zeit; keine Temp-Datei bleibt"
                  % sitzung)
            # Rückweg: die Sicherung der vorigen Fassung zurückkopieren – wie vor dem Lauf
            if backups:
                shutil.copy2(os.path.join(h, ".config/alpe", backups[0]), os.path.join(h, ".config/alpe/settings.json"))
            check(len(backups) == 1 and lies_b(h, ".config/alpe/settings.json") == JETZT_A and sicherungen_b(h) == sich0,
                  "B-11 (DMS erkannt, %s): Rückweg – die genannte Sicherung zurückkopiert ergibt die Datei von vorher; "
                  "Sicherungen gleich" % sitzung)
            # ein zweiter Lauf: gleich der Sicherung – nichts geschrieben, keine weitere Sicherung der vorigen Fassung
            baeume.datei(h, ".config/alpe/settings.json", VORHER_A)
            st2 = baeume.stand(h, [".config/alpe", ".local/state/alpe"])
            aus_2, _f2 = lauf_b(h, desktop, "--ja")
            check(aus_2.returncode == 0 and "unverändert: ~/.config/alpe/settings.json" in aus_2.stdout
                  and baeume.stand(h, [".config/alpe/settings.json"]) == {k: v for k, v in st2.items()
                                                                           if k == ".config/alpe/settings.json"},
                  "B-11 (DMS erkannt, %s): gleich der Sicherung – «unverändert», nichts geschrieben" % sitzung,
                  aus_2.stdout[-600:])

        # (2) frisches 1.1 ohne DMS (Hyprland): kein cp-Fehler, nichts unter ~/.config/dms; fehlt ~/.local/state/alpe,
        # wird session.json genannt statt geschrieben
        h = baeume.neues_heim("alpe-test-entfernen-b11-frisch-")
        heime_b.append(h)
        os.makedirs(os.path.join(h, "run"), mode=0o700, exist_ok=True)
        baeume.datei(h, ".config/alpe/settings.json", JETZT_A)
        ok_m = markiert(h, "20261205-100000", {"settings.json": VORHER_A, "session.json": '{"wallpaperPath": ""}\n'})
        aus_c, fallen_c = lauf_b(h, "Hyprland", "--check")
        aus_j, fallen_j = lauf_b(h, "Hyprland", "--ja")
        check(ok_m and aus_j.returncode == 0 and "cp:" not in aus_j.stderr and not os.path.exists(os.path.join(h, ".config/dms"))
              and not os.path.exists(os.path.join(h, ".local/state/dms")) and lies_b(h, ".config/alpe/settings.json") == VORHER_A
              and "nicht zurückgespielt: ~/.local/state/alpe/session.json – der Ordner fehlt; von Hand: mkdir -p "
              "~/.local/state/alpe und cp" in aus_j.stdout
              and not fallen_c and not fallen_j,
              "B-11 (frisches 1.1 ohne DMS): kein cp-Fehler, nichts unter den Ordnern von DMS, settings.json zurück, "
              "session.json ohne Ordner genannt (mit mkdir -p im Handgriff)", [aus_j.stderr[-400:], aus_j.stdout[-800:]])
        check(zeilen_b(aus_c.stdout) == zeilen_b(aus_j.stdout) and len(zeilen_b(aus_j.stdout)) == 2
              and any(z.startswith("zurück: ~/.config/alpe/settings.json (aus ~/.config/alpe/design-sicherung/20261205-100000")
                      for z in zeilen_b(aus_j.stdout)),
              "B-11 (frisches 1.1 ohne DMS): der Probelauf nennt dieselben zwei Zeilen wie der Lauf",
              [zeilen_b(aus_c.stdout), zeilen_b(aus_j.stdout)])

        # (2b) Ziel gab es vorher nicht (Nachbesserung 1.2b, Befund 1): keine Sicherung der vorigen Fassung, dieselbe Zeile
        # im Probelauf, Rückweg «entfernen» ergibt den Stand von vorher
        h = baeume.neues_heim("alpe-test-entfernen-b11-neu-")
        heime_b.append(h)
        os.makedirs(os.path.join(h, "run"), mode=0o700, exist_ok=True)
        baeume.datei(h, ".config/alpe/settings.json", VORHER_A)
        ok_m = markiert(h, "20261205-100000", {"settings.json": VORHER_A, "plugin_settings.json": "{}\n"})
        dateien0 = {k: v for k, v in baeume.stand(h, [".config/alpe"]).items() if v[0] == "datei"}
        aus_c, _fc = lauf_b(h, "Hyprland", "--check")
        aus_j, fallen_j = lauf_b(h, "Hyprland", "--ja")
        neu_backups = [n for n in os.listdir(os.path.join(h, ".config/alpe")) if n.endswith(".alpe-backup")]
        zeile_neu = ("zurück: ~/.config/alpe/plugin_settings.json (aus ~/.config/alpe/design-sicherung/20261205-100000/"
                     "plugin_settings.json; vorher gab es die Datei nicht – Rückweg: sie entfernen)")
        check(ok_m and aus_j.returncode == 0 and lies_b(h, ".config/alpe/plugin_settings.json") == "{}\n"
              and neu_backups == [] and zeile_neu in zeilen_b(aus_c.stdout) and zeile_neu in zeilen_b(aus_j.stdout)
              and zeilen_b(aus_c.stdout) == zeilen_b(aus_j.stdout) and not fallen_j,
              "B-11 (Ziel gab es vorher nicht): zurückgespielt ohne Sicherung der vorigen Fassung, gleiche Zeile im "
              "Probelauf", [neu_backups, zeilen_b(aus_c.stdout), zeilen_b(aus_j.stdout)])
        if os.path.isfile(os.path.join(h, ".config/alpe/plugin_settings.json")):
            os.remove(os.path.join(h, ".config/alpe/plugin_settings.json"))
        check({k: v for k, v in baeume.stand(h, [".config/alpe"]).items() if v[0] == "datei"} == dateien0,
              "B-11 (Ziel gab es vorher nicht): Rückweg «entfernen» – alle Dateien unter ~/.config/alpe wie vorher "
              "(sha256, Inode, Zeit)")

        # (2c) jüngere unklare Sicherung (Befund 3 (a)) und sperrende ältere ohne Einstellungen (Befund 3 (b), (c));
        # dazu ~/.local/state/alpe als Verweis mit einem fremden Rest .alpe-entfernen.* (Befund 8)
        h = baeume.neues_heim("alpe-test-entfernen-b11-jung-")
        heime_b.append(h)
        os.makedirs(os.path.join(h, "run"), mode=0o700, exist_ok=True)
        baeume.datei(h, ".config/alpe/settings.json", JETZT_A)
        ok_m = markiert(h, "20261205-100000", {"settings.json": VORHER_A})
        baeume.datei(h, ".config/alpe/design-sicherung/20261206-090000/settings.json", '{"fontFamily": "Später"}\n')
        anderswo = os.path.join(h, "anderswo-state")
        baeume.datei(h, "anderswo-state/.alpe-entfernen.fremd", "fremd\n")
        os.makedirs(os.path.join(h, ".local/state"), exist_ok=True)
        os.symlink(anderswo, os.path.join(h, ".local/state/alpe"))
        aus_j, fallen_j = lauf_b(h, "Hyprland", "--ja")
        check(ok_m and aus_j.returncode == 0 and lies_b(h, ".config/alpe/settings.json") == VORHER_A
              and "Sicherung ~/.config/alpe/design-sicherung/20261206-090000 – Herkunft unklar" in aus_j.stdout
              and "jünger als ~/.config/alpe/design-sicherung/20261205-100000, also nicht der Stand von vor dem Design"
              in aus_j.stdout and "20261206-090000/settings.json ~/.config/alpe/settings.json" not in aus_j.stdout
              and os.path.isfile(os.path.join(anderswo, ".alpe-entfernen.fremd")) and not fallen_j,
              "B-11 (jüngere unklare Sicherung): zurückgespielt aus der älteren mit Marke, die jüngere genannt ohne "
              "Handgriff; ein Rest hinter dem Verweis ~/.local/state/alpe bleibt", aus_j.stdout[-1000:])
        h = baeume.neues_heim("alpe-test-entfernen-b11-sperre-")
        heime_b.append(h)
        os.makedirs(os.path.join(h, "run"), mode=0o700, exist_ok=True)
        baeume.datei(h, ".config/alpe/settings.json", JETZT_A)
        os.makedirs(os.path.join(h, ".config/alpe/design-sicherung/20261201-080000"))     # angebrochen: leer
        ok_m = markiert(h, "20261205-100000", {"settings.json": VORHER_A})
        aus_j, fallen_j = lauf_b(h, "Hyprland", "--ja")
        check(ok_m and aus_j.returncode == 0 and lies_b(h, ".config/alpe/settings.json") == JETZT_A
              and "die ältere Sicherung ~/.config/alpe/design-sicherung/20261201-080000 ist unklar (angebrochen"
              in aus_j.stdout and "cp ~/.config/alpe/design-sicherung/20261205-100000/settings.json "
              "~/.config/alpe/settings.json (überschreibt die Datei dort)" in aus_j.stdout and not fallen_j,
              "B-11 (sperrende ältere Sicherung ohne Einstellungen): die sperrende mit Name und Grund genannt, für die "
              "gesperrte mit Marke der Handgriff je Datei", aus_j.stdout[-1000:])

        # (2d) FEHLER beim Zurückspielen (Befund 5): ~/.config/alpe nicht beschreibbar – Rückgabewert 1, Schlusszeile
        h = baeume.neues_heim("alpe-test-entfernen-b11-fehlerweg-")
        heime_b.append(h)
        os.makedirs(os.path.join(h, "run"), mode=0o700, exist_ok=True)
        baeume.datei(h, ".config/alpe/settings.json", JETZT_A)
        ok_m = markiert(h, "20261205-100000", {"settings.json": VORHER_A})
        os.chmod(os.path.join(h, ".config/alpe"), 0o555)
        try:
            aus_j, fallen_j = lauf_b(h, "Hyprland", "--ja")
        finally:
            os.chmod(os.path.join(h, ".config/alpe"), 0o755)
        check(ok_m and aus_j.returncode == 1 and "FEHLER: vorige Fassung von ~/.config/alpe/settings.json nicht gesichert"
              in aus_j.stdout and "Nicht alles zurückgespielt" in aus_j.stdout
              and "dann ist der Rechner wie vor Alpe" not in aus_j.stdout and lies_b(h, ".config/alpe/settings.json") == JETZT_A,
              "B-11 (FEHLER beim Zurückspielen): Rückgabewert 1, die Datei bleibt, die Schlusszeile sagt es",
              aus_j.stdout[-800:])

        # (3) Baum von 1.0 ohne Umzug und (3b) von 1.0 umgezogenes Konto (echter Umzug mit tools/umzug.py, Befund 2):
        # nichts unter den Ordnern von DMS, auch mit --alles; die unklare Sicherung von 1.0 je Datei mit Handgriff
        # genannt; nach ~/.config/alpe nichts, weil sie älter ist (B11-G2), für die gesperrte mit Marke der Handgriff; die
        # Plugins von 1.0 (nach ihrer ID) unter ~/.config/dms/plugins bleiben und werden genannt, ein fremdes nicht
        for umzug_b in (False, True):
            for args in (("--ja",), ("--alles", "--ja")):
                h = baeume.neues_heim("alpe-test-entfernen-b11-10-")
                heime_b.append(h)
                os.makedirs(os.path.join(h, "run"), mode=0o700, exist_ok=True)
                baeume.baue_kde(h)
                u_rc, u_status, u_aus = (0, "fertig", "") if not umzug_b else umziehen(h)
                if not umzug_b:
                    baeume.datei(h, ".config/alpe/settings.json", JETZT_A)
                ok_m = markiert(h, "20261210-120000", {"settings.json": VORHER_A})
                vor_a = lies_b(h, ".config/alpe/settings.json")
                dms0 = baeume.stand(h, dms_b)
                sich0 = sicherungen_b(h)
                aus_c, _fc = lauf_b(h, "KDE", *(a for a in args if a != "--ja"), "--check")
                aus_j, fallen_j = lauf_b(h, "KDE", *args)
                # Rückgabewert 0 in beiden Fällen: der Baum von 1.0 (tests/umzug_baeume.py) trägt keine Umlenkung
                # dms.service.d/alpe.conf, also kein «entfernen_halb» (Plan 0.8 Nr. 156 (6)); gemessen im Entwicklungslauf
                soll_rc = 0
                name_b = "von 1.0 umgezogen" if umzug_b else "Baum von 1.0 ohne Umzug"
                check(ok_m and u_rc == 0 and u_status == "fertig" and aus_j.returncode == soll_rc
                      and baeume.unterschiede(dms0, baeume.stand(h, dms_b)) == [] and sicherungen_b(h) == sich0
                      and not fallen_j,
                      "B-11 (%s, %s): Rückgabewert %d; die Ordner von DMS gleich nach sha256, Inode und Zeit (auch die "
                      "Plugins von 1.0), Sicherungen gleich" % (name_b, " ".join(args), soll_rc),
                      [u_rc, u_status, u_aus, aus_j.returncode, baeume.unterschiede(dms0, baeume.stand(h, dms_b))[:6],
                       aus_j.stdout[-900:]])
                if args == ("--ja",):
                    check("nicht zurückgespielt: Sicherung ~/.config/alpe/design-sicherung/20261020-081500 – Herkunft "
                          "unklar" in aus_j.stdout and "cp ~/.config/alpe/design-sicherung/20261020-081500/settings.json "
                          "~/.config/alpe/settings.json" in aus_j.stdout
                          and "nicht zurückgespielt aus ~/.config/alpe/design-sicherung/20261210-120000: die ältere "
                          "Sicherung ~/.config/alpe/design-sicherung/20261020-081500 ist unklar" in aus_j.stdout
                          and "cp ~/.config/alpe/design-sicherung/20261210-120000/settings.json ~/.config/alpe/settings.json"
                          in aus_j.stdout and lies_b(h, ".config/alpe/settings.json") == vor_a
                          and "bleibt: ~/.config/dms/plugins/alpeSport (Plugin von Alpe 1.0, alpeSport)" in aus_j.stdout
                          and "dms/plugins/claudeCodeUsage (Plugin von Alpe 1.0" not in aus_j.stdout,
                          "B-11 (%s): die Sicherung ohne Marke je Datei mit Handgriff, die gesperrte mit Marke mit "
                          "Handgriff, nichts zurückgespielt, nur die Plugins von 1.0 nach ID genannt" % name_b,
                          aus_j.stdout[-1800:])
                    check(zeilen_b(aus_c.stdout) == zeilen_b(aus_j.stdout)
                          and len([z for z in zeilen_b(aus_j.stdout) if z.startswith("nicht zurückgespielt")]) == 2,
                          "B-11 (%s): der Probelauf nennt dieselben zwei Zeilen «nicht zurückgespielt» wie der Lauf"
                          % name_b, [zeilen_b(aus_c.stdout), zeilen_b(aus_j.stdout)])
                else:
                    check("bleibt: ~/.config/dms (Ordner von DMS mit Einstellungen von Alpe 1.0" in aus_j.stdout,
                          "B-11 (%s, --alles): die Ordner von DMS genannt statt geleert (B11-G1)" % name_b,
                          aus_j.stdout[-1200:])

        # (4) Fehlerweg (Einwand 6): ohne design.py und mit einem design.py, das mit 1 endet, gilt jede Sicherung als
        # unklar – nichts zurück, genannt
        for baum_f, grund_f in ((baum_ohne_design, "tools/design.py oder python3 fehlt"),
                                (baum_design_kaputt, "design.py herkunft endete mit 1")):
            h = baeume.neues_heim("alpe-test-entfernen-b11-fehler-")
            heime_b.append(h)
            os.makedirs(os.path.join(h, "run"), mode=0o700, exist_ok=True)
            baeume.datei(h, ".config/alpe/settings.json", JETZT_A)
            ok_m = markiert(h, "20261205-100000", {"settings.json": VORHER_A})
            aus_j, fallen_j = lauf_b(h, "Hyprland", "--ja", baum=baum_f)
            check(ok_m and aus_j.returncode == 0 and lies_b(h, ".config/alpe/settings.json") == JETZT_A
                  and "Herkunft unklar (Herkunft nicht bestimmbar (%s))" % grund_f in aus_j.stdout and not fallen_j,
                  "B-11 (Fehlerweg: %s): jede Sicherung unklar – nichts zurückgespielt, genannt" % grund_f,
                  aus_j.stdout[-800:])

        # (5) Abbruch an jeder Stelle (Punkt 2.2): nach der Temp-Datei der Sicherung, nach der Sicherung vor dem Entfernen
        # der Temp-Datei (zweiter Name derselben Datei), vor dem mv der Datei; der nächste Lauf setzt fort – am Ende
        # dieselben Dateien wie ohne Abbruch, genau eine Sicherung der vorigen Fassung, kein Rest
        for stelle in ("sicherung:settings.json", "verweis:settings.json", "ziel:settings.json", "ziel:session.json"):
            h = baeume.neues_heim("alpe-test-entfernen-b11-abbruch-")
            heime_b.append(h)
            os.makedirs(os.path.join(h, "run"), mode=0o700, exist_ok=True)
            baeume.datei(h, ".config/alpe/settings.json", JETZT_A)
            baeume.datei(h, ".local/state/alpe/session.json", '{"wallpaperPath": "/design"}\n')
            ok_m = markiert(h, "20261205-100000", {"settings.json": VORHER_A, "session.json": '{"wallpaperPath": ""}\n'})
            sich0 = sicherungen_b(h)
            aus_a, _fa = lauf_b(h, "Hyprland", "--ja", ALPE_ENTFERNEN_ABBRUCH=stelle)
            aus_w, fallen_w = lauf_b(h, "Hyprland", "--ja")
            namen_a = os.listdir(os.path.join(h, ".config/alpe"))
            backups = [n for n in namen_a if n.startswith("settings.json.vor-entfernen-")]
            reste = [n for d in (".config/alpe", ".local/state/alpe") for n in os.listdir(os.path.join(h, d))
                     if n.startswith(".alpe-entfernen.")]
            check(ok_m and aus_a.returncode == 9 and aus_w.returncode == 0
                  and lies_b(h, ".config/alpe/settings.json") == VORHER_A
                  and lies_b(h, ".local/state/alpe/session.json") == '{"wallpaperPath": ""}\n'
                  and len(backups) == 1 and lies_b(h, ".config/alpe/" + (backups or ["-"])[0]) == JETZT_A
                  and reste == [] and sicherungen_b(h) == sich0 and not fallen_w,
                  "B-11 (Abbruch «%s»): der nächste Lauf setzt fort – Einstellungen zurück, genau eine Sicherung der "
                  "vorigen Fassung, keine Temp-Datei, Sicherungen gleich" % stelle,
                  [aus_a.returncode, aus_w.returncode, backups, reste, aus_w.stdout[-600:]])
    finally:
        for h_weg in heime_b:
            shutil.rmtree(h_weg, ignore_errors=True)
    # alpe-namen-ausnahme: umzug-ende

    # alpe-namen-ausnahme: umzug-ende – Wortlaut der Doku zu den Ordnern von DMS
    # Auftrag vom 14.12.2026, Teil 1.5: Kopf von entfernen.sh, README (Absatz «alpe entfernen») und CHANGELOG («DMS ohne
    # Alpe 1.0») beschreiben das Verhalten nach B-11 – nie in die Ordner von DMS, auch nicht mit --alles; die
    # Einstellungen der Shell nur aus einer Sicherung mit Marke nach ~/.config/alpe zurück
    def flach(pfad):
        try:
            return " ".join(open(pfad, encoding="utf-8").read().split())
        except OSError:
            return ""
    kopf_15 = " ".join(" ".join(kopf).split())
    readme_15 = flach(os.path.join(REPO, "README.md"))
    log_15 = flach(os.path.join(REPO, "CHANGELOG.md"))
    check("Paket, Einstellungen und Ordner von DMS bleiben (in die Ordner von DMS schreibt das Skript nie)" in kopf_15
          and "nur aus der ältesten Sicherung mit der Marke herkunft.json von «alpe design apply», wenn keine ältere "
          "Sicherung ohne Marke vorliegt – sonst nennt es auch für sie nur den Handgriff" in kopf_15
          and "ohne --alles nennt das Skript je Datei den Handgriff" in kopf_15
          and "Einstellungen von DMS (nur nach Alpe 1.0" not in kopf_15 and "DMS-Einstellungen bleiben" not in kopf_15
          and "Die Einstellungen von DMS fasst es nie an, auch nicht mit `--alles`" in readme_15
          and "nur aus der ältesten Sicherung, die `alpe design apply` mit einer Marke versehen hat (seit 1.1), und nur, "
          "wenn keine ältere Sicherung ohne Marke vorliegt" in readme_15
          and "nennt ohne `--alles` je Datei den Handgriff" in readme_15
          and "die Einstellungen von DMS nur, wenn sie zu Alpe 1.0 gehörten" not in readme_15
          and "auch `alpe entfernen` schreibt nie in die Ordner von DMS, mit `--alles` ebenso wenig" in log_15,
          "Teil 1.5: Kopf, README und CHANGELOG beschreiben «alpe entfernen» nach B-11", kopf_15[:600])
    # alpe-namen-ausnahme: umzug-ende

    # Nachbesserung 1.2b, Befund 7: die Plugins von 1.0 in entfernen.sh und PLUGIN_IDS_10 in tools/umzug.py sind dieselben
    m_e = re.search(r"^PLUGIN_IDS_10=\(([^)]*)\)", open(QUELLE, encoding="utf-8").read(), re.M)
    m_u = re.search(r"^PLUGIN_IDS_10 = \(([^)]*)\)", open(os.path.join(REPO, "tools", "umzug.py"), encoding="utf-8").read(),
                    re.M)
    ids_e = sorted(m_e.group(1).split()) if m_e else None
    ids_u = sorted(re.findall(r'"([^"]+)"', m_u.group(1))) if m_u else None
    check(ids_e is not None and ids_e == ids_u,
          "B-11: die Plugins von 1.0 in entfernen.sh gleich PLUGIN_IDS_10 in tools/umzug.py", [ids_e, ids_u])

    # Statisch: keine Paketentfernung im Skript (ausser im Text einer Meldung), kein sudo als Befehl
    zeilen = open(QUELLE, encoding="utf-8").read().splitlines()
    # «-Rns» nur in Zeilen mit pacman (Auflage zu E4.15c N1: «grep -RnsE» traf die Prüfung)
    roh = [z for z in zeilen if (re.search(r"\bsudo\b", z) or ("-Rns" in z and re.search(r"pacman|PACMAN", z))
                                 or "$SUDO" in z or "ALPE_SUDO" in z)
           and "say " not in z and not z.lstrip().startswith("#")]
    check(not roh, "keine Paketentfernung und kein sudo als Befehl (nur in Meldungen)", roh)
    roh = [z for z in zeilen if re.search(r"(^|[\s;&|(])(systemctl|kwriteconfig6|qdbus6|pacman|rpm) ", z)
           and "say " not in z and not z.lstrip().startswith("#")]
    check(not roh, "systemctl, kwriteconfig6, qdbus6, pacman, rpm nur über die Variablen (ausser in Meldungen)", roh)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print("\n%s" % ("alle Prüfungen bestanden" if not failures else "%d FEHLER" % failures))
sys.exit(1 if failures else 0)
