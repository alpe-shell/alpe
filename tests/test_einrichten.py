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
start»); --check schreibt nichts; unter Hyprland Plugins eingeschaltet; unter KDE Sperrbildschirm (ohne Paket
übersprungen), Titelleisten einmal, keine Kopie ins Home; entwicklung.conf bleibt unberührt; vollständige Hilfe.
Seit N2 (Plan 0.8 Nr. 151 (1)) schaltet einrichten die Sitzung nie um: kein enable, kein mask, kein «kde-sitzung.sh
ein», kein «alpe systemd enable» – es zeigt den Zustand und nennt den Befehl; die Kürzel setzt es unter KDE einmal
(Marke kuerzel-eingerichtet nach Erfolg).
"""
import json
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
            handle.write("#!/bin/bash\n" + rumpf)
        os.chmod(pfad, 0o755)

    antwort_systemctl = ('case "$*" in\n'
                         '*"is-enabled plasma-plasmashell.service"*) echo "${ATTRAPPE_PLASMA:-enabled}" ;;\n'
                         '*"is-active --quiet alpe.service"*) exit "${ATTRAPPE_AKTIV:-3}" ;;\n'
                         '*"is-enabled --quiet alpe.service"*) exit "${ATTRAPPE_AN:-1}" ;;\n'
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
                 ALPE_DIENST=os.path.join(stubs, "alpe-dienst"), ALPE_GREETER=os.path.join(tmp, "kein-greeter"),
                 # Plan 7.11 (D3.3): einrichten.sh fragt tools/umzug.py nach der Art – leere Paketwurzel, Werkzeug nur im
                 # Temp-HOME
                 ALPE_UMZUG_WURZEL=os.path.join(tmp, "wurzel-leer"), ALPE_UMZUG_NUR_TEMP="1")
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
    # alpe-namen-ausnahme: umzug-ende – Merkmal von 1.0 im Temp-HOME
    # Plan 7.11 (D3.3): dazu ein Merkmal von 1.0, das einrichten.sh selbst nicht liest (~/dux-shell, A4 der Prüfung zur
    # Aufteilung); ohne Merkmal hiesse es «DMS erkannt» (Bäume mit reinem DMS weiter unten). K10 der Prüfung zu D3.3: über
    # merkmal_setzen (mit .git, Zweig alpe), damit es auch nach einer engeren Regel für dieses Merkmal eines bleibt
    sys.path.insert(0, os.path.join(REPO, "tests"))
    import umzug_baeume as baeume  # noqa: E402
    baeume.merkmal_setzen(heim, "repo-dux-shell")
    vorher = dateien(heim)
    aus, aufrufe = einrichten()
    check(aus.returncode == 1 and "zuerst «alpe umzug»" in aus.stdout and aufrufe == [] and dateien(heim) == vorher,
          "E4.13: mit Einstellungen von 1.0 und ohne ~/.config/alpe/settings.json Abbruch vor allem anderen (kein enable)",
          [aus.stdout, aufrufe])
    os.remove(alt)
    shutil.rmtree(os.path.join(heim, "dux-shell"))
    # alpe-namen-ausnahme: umzug-ende

    # F1.12 (Plan 7.1, 0.8 Nr. 152 (2)): ein Umzug, der nicht abgeschlossen ist (hier: wartet auf das Paket), wird genannt,
    # aber nicht aufgerufen – kein Protokoll geändert, kein Archiv angelegt
    umzug_ordner = os.path.join(konf, "alpe", "umzug-1.1")
    os.makedirs(umzug_ordner)
    protokoll_text = json.dumps({"format": 1, "status": "laeuft", "schritte": {
        "pruefen": {"status": "fertig"}, "sichern": {"status": "fertig"},
        "paket": {"status": "wartet", "wartet_auf": "Paket"}}}) + "\n"
    open(os.path.join(umzug_ordner, "protokoll.json"), "w").write(protokoll_text)
    aus, aufrufe = einrichten("--check")
    check(aus.returncode == 0 and "HINWEIS: Der Umzug von Alpe 1.0 auf 1.1 ist nicht abgeschlossen (Schritt 3 – Paket: "
          "wartet auf Paket) – «alpe umzug» (alpe einrichten ruft ihn nicht auf)." in aus.stdout
          and sorted(os.listdir(umzug_ordner)) == ["protokoll.json"]
          and open(os.path.join(umzug_ordner, "protokoll.json")).read() == protokoll_text,
          "F1.12: ein Umzug, der nicht abgeschlossen ist – «alpe einrichten» nennt «alpe umzug», ruft ihn aber nicht auf",
          [aus.stdout, aufrufe])
    shutil.rmtree(os.path.join(konf, "alpe"))

    # N2 (Plan 0.8 Nr. 151 (1)): kein Aufruf, der die Sitzung umschaltet
    def schaltet(aufrufe):
        return [a for a in aufrufe if re.search(r" (enable|mask|disable|unmask|daemon-reload)( |$)", a)
                or a.startswith("alpe-dienst systemd")]

    # --check: nichts geschrieben, kein enable
    aus, aufrufe = einrichten("--check")
    check(aus.returncode == 0 and dateien(heim) == [] and not schaltet(aufrufe)
          and "Einschalten (nicht von «alpe einrichten»): alpe systemd enable" in aus.stdout,
          "N2: --check unter Hyprland schreibt nichts, schaltet nichts ein und nennt «alpe systemd enable»",
          [aus.stdout, aufrufe, dateien(heim)])

    # Hyprland: Plugins eingeschaltet, alpe.service nicht eingeschaltet, nur genannt; keine Kopie ins Home
    entwicklung = os.path.join(konf, "systemd", "user", "alpe.service.d", "entwicklung.conf")
    os.makedirs(os.path.dirname(entwicklung))
    open(entwicklung, "w").write("# entwicklung\n")
    aus, aufrufe = einrichten()
    neu = [f for f in dateien(heim) if f != os.path.relpath(entwicklung, heim)]
    check(aus.returncode == 0 and not schaltet(aufrufe) and os.path.isfile(os.path.join(konf, "alpe", "plugin_settings.json"))
          # ~/.config/alpe, dazu die Kopfleiste von Proton VPN (kopfleiste.py schreibt gtk-3.0/gtk-4.0)
          and all(f.startswith((".config/alpe/", ".config/gtk-3.0/", ".config/gtk-4.0/")) for f in neu)
          and not [a for a in aufrufe if " start " in a or " restart" in a],
          "N2: Hyprland: Plugins eingeschaltet, kein «alpe systemd enable», nur ~/.config/alpe (und die Kopfleiste von "
          "Proton VPN) beschrieben, nichts gestartet",
          [aus.stdout[-800:], aufrufe, neu])
    check("startet nicht mit der Sitzung" in aus.stdout and "alpe systemd enable" in aus.stdout
          and "Alpe startet erst nach dem Umschalten" in aus.stdout,
          "N2: Hyprland: Zustand «nicht eingeschaltet» und der Befehl werden genannt", aus.stdout[-600:])
    aus_an, aufrufe_an = einrichten(ATTRAPPE_AN="0")
    check(aus_an.returncode == 0 and "alpe.service startet mit der Sitzung." in aus_an.stdout and not schaltet(aufrufe_an)
          and "Wirksam ab der nächsten Anmeldung." in aus_an.stdout,
          "N2: Hyprland: eingeschaltete Unit wird als solche gezeigt, nichts geschaltet", [aus_an.stdout[-600:], aufrufe_an])
    check(open(entwicklung).read() == "# entwicklung\n", "E4.13: entwicklung.conf bleibt unberührt")
    # Plan 7.11 (D3.2): die Marke von 1.1 heisst kopfleiste-eingerichtet-1.1 – die von 1.0 (ein Merkmal von 1.0) entsteht nie
    check(os.path.isfile(os.path.join(konf, "alpe", "kopfleiste-eingerichtet-1.1")) and "== Proton VPN" in aus.stdout
          and not os.path.exists(os.path.join(konf, "alpe", "kopfleiste-eingerichtet")),
          "E4.13, D3.2: Proton VPN einmal eingerichtet (Marke kopfleiste-eingerichtet-1.1, nicht die von 1.0)",
          aus.stdout[-600:])
    aus, aufrufe = einrichten()
    check(aus.returncode == 0 and "== Proton VPN" not in aus.stdout, "E4.13: zweiter Lauf: Proton VPN nicht noch einmal", aus.stdout)

    # KDE: Sperrbildschirm ohne Paket übersprungen, Titelleisten einmal, kein «alpe kde ein» (N2), Kürzel als Hinweis
    open(os.path.join(konf, "alpe", "settings.json"), "w").write("{}\n")
    aus, aufrufe = einrichten(XDG_CURRENT_DESKTOP="KDE")
    kde_conf = os.path.join(konf, "systemd", "user", "alpe.service.d", "kde.conf")
    check(aus.returncode == 0 and "Sperrbildschirm übersprungen" in aus.stdout
          and "alpe kuerzel vorgaben" in aus.stdout and not os.path.exists(os.path.join(heim, ".local", "share", "plasma"))
          and os.path.isfile(os.path.join(konf, "alpe", "titelleisten-eingerichtet-1.1"))
          and not os.path.exists(os.path.join(konf, "alpe", "titelleisten-eingerichtet-2"))
          and not [a for a in aufrufe if " start " in a or " restart" in a],
          "E4.13: KDE: Sperrbildschirm ohne Paket übersprungen, Titelleisten einmal, nichts gestartet, keine "
          "Kopie des Sperrpakets ins Home", [aus.stdout[-1200:], aufrufe])
    # N2: kein mask, kein enable, kein «kde-sitzung.sh ein» (der legte kde.conf an und riefe daemon-reload), nur Zustand
    check(not schaltet(aufrufe) and not os.path.exists(kde_conf)
          and "Plasma stellt die Oberfläche" in aus.stdout and "alpe kde ein" in aus.stdout,
          "N2: KDE: kein mask, kein enable, kein «kde-sitzung.sh ein» (keine kde.conf); Zustand und «alpe kde ein» genannt",
          [aus.stdout[-1200:], aufrufe])
    # N2: Kürzel einmal – erster Lauf mit laufender Shell setzt sie und legt die Marke an, der zweite nicht mehr
    marke_k = os.path.join(konf, "alpe", "kuerzel-eingerichtet")
    # kglobalaccel nicht erreichbar (busctl-Attrappe ohne Antwort): Kürzel nicht gesetzt, keine Marke
    aus, aufrufe = einrichten(XDG_CURRENT_DESKTOP="KDE", ATTRAPPE_AKTIV="0")
    check(aus.returncode == 0 and not os.path.exists(marke_k) and "Kürzel nicht gesetzt" in aus.stdout and not schaltet(aufrufe),
          "N2: KDE, kglobalaccel nicht erreichbar: keine Marke, Hinweis auf den nächsten Lauf", [aus.stdout[-900:], aufrufe])
    # busctl-Attrappe mit kglobalaccel (Komponente kwin, beide Aktionen ohne Taste); setForeignShortcutKeys protokolliert
    kga = os.path.join(stubs, "busctl-kga")
    skript(kga, 'echo "busctl $*" >> "%s"\n' % liste
           + 'case "$*" in\n'
           '*allMainComponents*) echo \'{"data":[[["kwin","KWin"]]]}\' ;;\n'
           '*getComponent*) echo \'{"data":["/component/kwin"]}\' ;;\n'
           '*allShortcutInfos*) echo \'{"data":[[["Window Close","Fenster schliessen","kwin","KWin","","",[],[]],'
           '["alpe-processlist","Prozesse","kwin","KWin","","",[],[]]]]}\' ;;\n'
           '*setForeignShortcutKeys*) exit "${ATTRAPPE_KGA_RC:-0}" ;;\n'
           'esac\nexit 0\n')
    # N2, Nachbesserung 1: lehnt kglobalaccel setForeignShortcutKeys ab, entsteht keine Marke
    aus, aufrufe = einrichten(XDG_CURRENT_DESKTOP="KDE", ATTRAPPE_AKTIV="0", ALPE_BUSCTL=kga, ATTRAPPE_KGA_RC="1")
    check(aus.returncode == 0 and not os.path.exists(marke_k) and [a for a in aufrufe if "setForeignShortcutKeys" in a]
          and "kglobalaccel lehnt" in aus.stdout and "Kürzel nicht gesetzt" in aus.stdout,
          "N2 N1: kglobalaccel lehnt setForeignShortcutKeys ab: keine Marke, Hinweis", [aus.stdout[-900:], aufrufe])
    aus, aufrufe = einrichten(XDG_CURRENT_DESKTOP="KDE", ATTRAPPE_AKTIV="0", ALPE_BUSCTL=kga)
    gesetzt = [a for a in aufrufe if "setForeignShortcutKeys" in a]
    check(aus.returncode == 0 and os.path.isfile(marke_k) and len(gesetzt) == 2 and not schaltet(aufrufe),
          "N2: KDE mit laufender Shell: Meta+Q und Meta+M gesetzt, Marke kuerzel-eingerichtet nach Erfolg",
          [aus.stdout[-900:], aufrufe])
    zeit_k = os.stat(marke_k).st_mtime_ns if os.path.isfile(marke_k) else None
    aus, aufrufe = einrichten(XDG_CURRENT_DESKTOP="KDE", ATTRAPPE_AKTIV="0", ALPE_BUSCTL=kga)
    check(aus.returncode == 0 and "schon eingerichtet (neu setzen: alpe kuerzel vorgaben)" in aus.stdout
          and zeit_k is not None and os.stat(marke_k).st_mtime_ns == zeit_k
          and not [a for a in aufrufe if "setForeignShortcutKeys" in a],
          "N2: zweiter KDE-Lauf mit laufender Shell: Kürzel nicht noch einmal (Marke unverändert, kein setForeignShortcutKeys)",
          [aus.stdout[-900:], aufrufe])
    # Auflage zu E4.13: zweiter KDE-Lauf – Titelleisten nicht noch einmal (Marke bleibt unverändert); --check unter KDE
    # schreibt nichts
    marke_t = os.path.join(konf, "alpe", "titelleisten-eingerichtet-1.1")
    zeit_t = os.stat(marke_t).st_mtime_ns if os.path.exists(marke_t) else None
    aus, aufrufe = einrichten(XDG_CURRENT_DESKTOP="KDE")
    # robust für Gegenproben: auf einem Stand mit den alten Markennamen fehlt die Marke – FEHLER statt Abbruch
    check(aus.returncode == 0 and zeit_t is not None and os.path.exists(marke_t) and os.stat(marke_t).st_mtime_ns == zeit_t
          and "== Titelleisten" in aus.stdout,
          "E4.13: zweiter KDE-Lauf: Titelleisten nicht noch einmal ausgeschaltet (Marke unverändert)", aus.stdout[-600:])
    vorher_kde = {f: os.stat(os.path.join(heim, f)).st_mtime_ns for f in dateien(heim)}
    aus, aufrufe = einrichten("--check", XDG_CURRENT_DESKTOP="KDE")
    nachher_kde = {f: os.stat(os.path.join(heim, f)).st_mtime_ns for f in dateien(heim)}
    check(aus.returncode == 0 and nachher_kde == vorher_kde
          and not schaltet(aufrufe) and not [a for a in aufrufe if a.startswith("kwriteconfig")],
          "E4.13: --check unter KDE schreibt nichts und schaltet nichts ein",
          [aus.stdout[-600:], aufrufe, sorted(set(nachher_kde.items()) ^ set(vorher_kde.items()))])
    # N2, Nachbesserung 1: KDE schon umgeschaltet (plasmashell maskiert, alpe.service eingeschaltet) – so gezeigt, nichts
    # geschaltet, «Wirksam ab der nächsten Anmeldung»
    aus, aufrufe = einrichten(XDG_CURRENT_DESKTOP="KDE", ATTRAPPE_PLASMA="masked", ATTRAPPE_AN="0")
    check(aus.returncode == 0 and "Alpe stellt die Oberfläche" in aus.stdout and "Wirksam ab der nächsten Anmeldung." in aus.stdout
          and "Umschalten (nicht von" not in aus.stdout and not schaltet(aufrufe),
          "N2 N1: KDE schon umgeschaltet: Zustand gezeigt, kein Hinweis zum Umschalten, nichts geschaltet",
          [aus.stdout[-700:], aufrufe])
    # ohne systemd-Start von Plasma: einrichten nennt den Hinweis aus «kde-sitzung.sh status» und endet mit 0 (N2: es
    # schaltet ohnehin nicht um)
    skript(os.path.join(stubs, "kreadconfig-false"), 'echo "kreadconfig6 $*" >> "%s"\necho false\n' % liste)
    aus, aufrufe = einrichten(XDG_CURRENT_DESKTOP="KDE", ALPE_KREADCONFIG=os.path.join(stubs, "kreadconfig-false"))
    check(aus.returncode == 0 and "systemdBoot=false" in aus.stdout and not schaltet(aufrufe),
          "N2: KDE mit systemdBoot=false: Hinweis genannt, nichts geschaltet, rc 0", [aus.stdout[-600:], aufrufe])
    # Statisch (N2): das Skript ruft weder «kde-sitzung.sh ein» noch «alpe systemd enable» auf
    text_n2 = "\n".join(z for z in open(SKRIPT, encoding="utf-8").read().splitlines()
                        if not z.lstrip().startswith("#") and "say " not in z)
    check(not re.search(r'kde-sitzung\.sh"? +ein|tools/alpe"? +systemd|\b(enable|mask)\b', text_n2),
          "N2: statisch kein Aufruf von «kde-sitzung.sh ein», «alpe systemd …», enable oder mask",
          re.findall(r".*(?:kde-sitzung|systemd enable|mask).*", text_n2))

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

    # Plan 7.11 (D3.2): nach einem Umzug von 1.0 liegen dessen Marken – sie gelten als «schon eingerichtet»: kein zweites
    # «titelleisten aus», kein zweites Proton VPN, keine neue Marke
    for f in ("kopfleiste-eingerichtet-1.1", "titelleisten-eingerichtet-1.1"):
        if os.path.exists(os.path.join(konf, "alpe", f)):
            os.remove(os.path.join(konf, "alpe", f))
    for f in ("kopfleiste-eingerichtet", "titelleisten-eingerichtet-2"):
        open(os.path.join(konf, "alpe", f), "w").close()
    # «titelleisten aus» schriebe eine Regel nach kwinrulesrc – nach dem Lauf muss die Datei gleich sein (KWin-Format schon
    # migriert, die Läufe oben)
    regeln = os.path.join(konf, "kwinrulesrc")
    regeln_vorher = open(regeln, encoding="utf-8").read() if os.path.exists(regeln) else None
    aus_alt, _a = einrichten(XDG_CURRENT_DESKTOP="KDE")
    regeln_nachher = open(regeln, encoding="utf-8").read() if os.path.exists(regeln) else None
    check(aus_alt.returncode == 0 and "== Proton VPN" not in aus_alt.stdout and "== Titelleisten" in aus_alt.stdout
          and not os.path.exists(os.path.join(konf, "alpe", "kopfleiste-eingerichtet-1.1"))
          and not os.path.exists(os.path.join(konf, "alpe", "titelleisten-eingerichtet-1.1"))
          and regeln_nachher == regeln_vorher,
          "D3.2: die Marken von 1.0 gelten als «schon eingerichtet» – kein zweites Proton VPN, kein zweites «titelleisten "
          "aus», keine neue Marke", aus_alt.stdout[-900:])

    # alpe-namen-ausnahme: umzug-ende – Baum mit reinem DMS (Plan 7.11)
    # Plan 7.11 (D3.2, A1 der Prüfung zur Aufteilung): auf einem Rechner mit reinem DMS (KDE und Hyprland, protonvpn-app da)
    # legt «alpe einrichten» kein Merkmal von 1.0 an – mit ~/.config/alpe/settings.json (D3.2) und ohne (D3.3: «DMS
    # erkannt» hält nicht an; rot auf dem Stand vom 08.12.). K6 der Prüfung zu D3.2: die Schritte sind gelaufen (Marken
    # von 1.1 da: kopfleiste in beiden Sitzungen, titelleisten unter KDE), «--auskunft art» sagt «dms»
    sys.path.insert(0, os.path.join(REPO, "tests"))
    import umzug_baeume as baeume  # noqa: E402
    dms_faelle = []
    for sitzung, desktop in (("kde", "KDE"), ("hyprland", "Hyprland")):
        for mit_alpe in (True, False):
            h = os.path.join(tmp, "heim-dms-%s-%s" % (sitzung, "mit" if mit_alpe else "ohne"))
            for d in (".config", ".local/share", ".local/state", ".cache", "run"):
                os.makedirs(os.path.join(h, d), exist_ok=True)
            baeume.baue_dms(h, sitzung)
            if mit_alpe:
                baeume.datei(h, ".config/alpe/settings.json", "{}\n")
            umg = dict(HOME=h, XDG_CONFIG_HOME=h + "/.config", XDG_DATA_HOME=h + "/.local/share",
                       XDG_STATE_HOME=h + "/.local/state", XDG_CACHE_HOME=h + "/.cache", XDG_RUNTIME_DIR=h + "/run",
                       XDG_CURRENT_DESKTOP=desktop)
            aus_d, _a = einrichten(**umg)

            def auskunft(was):
                return subprocess.run([sys.executable, "-I", os.path.join(REPO, "tools", "umzug.py"), "--auskunft", was],
                                      capture_output=True, text=True, timeout=60, env=dict(basis, **umg),
                                      stdin=subprocess.DEVNULL)
            merk, art = auskunft("merkmale"), auskunft("art")
            alte = [f for f in ("kopfleiste-eingerichtet", "titelleisten-eingerichtet-2")
                    if os.path.exists(os.path.join(h, ".config/alpe", f))]
            neue = ["kopfleiste-eingerichtet-1.1"] + (["titelleisten-eingerichtet-1.1"] if sitzung == "kde" else [])
            fehlen = [f for f in neue if not os.path.exists(os.path.join(h, ".config/alpe", f))]
            if (aus_d.returncode != 0 or alte or fehlen or merk.returncode != 1 or merk.stdout.strip()
                    or art.stdout.strip() != "dms" or "zuerst «alpe umzug»" in aus_d.stdout):
                dms_faelle.append((sitzung, mit_alpe, aus_d.returncode, alte, fehlen, merk.returncode, merk.stdout,
                                   art.stdout, aus_d.stdout[-400:]))
    check(dms_faelle == [],
          "D3.2, D3.3: «alpe einrichten» auf reinem DMS (KDE und Hyprland, Proton VPN da, mit und ohne "
          "~/.config/alpe/settings.json) läuft durch, legt die Marken von 1.1 und keine von 1.0 an – «--auskunft "
          "merkmale» bleibt leer, «--auskunft art» sagt «dms»", dms_faelle)
    # alpe-namen-ausnahme: umzug-ende

    # D4.5 (Plan 7.12): unter Hyprland ruft «alpe einrichten» tools/hypr_einrichten.py – am Terminal fragt das Werkzeug
    # selbst («j»: angelegt, 0; «n»: 3), ohne Terminal nur der Probelauf (T46; es gäbe etwas anzulegen: 1, nichts
    # geschrieben), ohne Konfiguration von Hyprland 4; --check zeigt nur
    import pty  # noqa: E402
    BEISPIEL_E = ("-- Beispielkonfiguration von Hyprland (Testbaum)\nhl.config({ general = { gaps_in = 4 } })\n"
                  "hl.bind(\"SUPER + Q\", hl.dsp.exec_cmd(\"kitty\"))\n")

    def hypr_heim_e(name, mit_lua=True):
        h = os.path.join(tmp, "heim-hypr-%s" % name)
        for d in (".config", ".local/share", ".local/state", ".cache", "run"):
            os.makedirs(os.path.join(h, d), exist_ok=True)
        if mit_lua:
            baeume.datei(h, ".config/hypr/hyprland.lua", BEISPIEL_E)
        umg = dict(HOME=h, XDG_CONFIG_HOME=h + "/.config", XDG_DATA_HOME=h + "/.local/share",
                   XDG_STATE_HOME=h + "/.local/state", XDG_CACHE_HOME=h + "/.cache", XDG_RUNTIME_DIR=h + "/run",
                   XDG_CURRENT_DESKTOP="Hyprland", ALPE_HYPR_NUR_TEMP="1", TMPDIR=os.path.realpath(tempfile.gettempdir()))
        return h, umg

    def einrichten_tty(antwort, *args, **extra):
        if os.path.exists(liste):
            os.remove(liste)
        herr, knecht = pty.openpty()
        p = subprocess.Popen(["bash", SKRIPT, *args], stdin=knecht, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             text=True, env=dict(basis, **extra), start_new_session=True)
        os.close(knecht)
        os.write(herr, (antwort + "\n").encode())
        aus_t = p.communicate(timeout=120)[0]
        os.close(herr)
        aufrufe_t = open(liste, encoding="utf-8").read().splitlines() if os.path.exists(liste) else []
        check(not [a for a in aufrufe_t if a.startswith("FALLE ")],
              "einrichten.sh %s (Terminal): kein Aufruf erreicht ein echtes Programm" % " ".join(args), aufrufe_t)
        return p.returncode, aus_t

    def hypr_teil(h):
        return baeume.stand(h, [".config/hypr", ".config/alpe/hypr-einrichten.json"])

    # --check und ohne Terminal: nur gezeigt, nichts unter ~/.config/hypr geschrieben
    h, umg = hypr_heim_e("ohne-terminal")
    st_e = hypr_teil(h)
    aus_c, _a = einrichten("--check", **umg)
    aus_o, _a = einrichten(**umg)
    check(aus_c.returncode == 0 and "== Hyprland (~/.config/hypr/alpe)" in aus_c.stdout
          and "Hyprland einrichten – Probelauf (ändert nichts)" in aus_c.stdout
          and aus_o.returncode == 5 and "kein Terminal – nichts geschrieben; an einem Terminal fragt" in aus_o.stdout
          and "Hyprland: nicht eingerichtet – Grund und nächster Schritt oben" in aus_o.stdout
          and "startet niemand" not in aus_o.stdout and baeume.unterschiede(st_e, hypr_teil(h)) == [],
          "D4.5 (T46, K26, T51): unter Hyprland zeigen «alpe einrichten --check» (0) und «alpe einrichten» ohne Terminal "
          "(5) nur den Probelauf – nichts unter ~/.config/hypr geschrieben, kein Protokoll",
          (aus_c.stdout[-600:], aus_o.stdout[-600:]))
    # Plan 0.8 Nr. 158 (2) (H12 (b)): mit --hypr-zeigen («alpe update») auch am Terminal keine Frage – nur gezeigt, der
    # Befehl genannt, Rückgabewert 5, nichts geschrieben (rot vor Nr. 158 (2): die Option gab es nicht, Hilfe und 2)
    rc_z, aus_z = einrichten_tty("j", "--hypr-zeigen", **umg)
    check(rc_z == 5 and "Hyprland so für Alpe einrichten?" not in aus_z
          and "nur gezeigt, nichts geschrieben – einrichten (fragt vorher): alpe einrichten" in aus_z
          and baeume.unterschiede(st_e, hypr_teil(h)) == [],
          "Nr. 158 (2): «alpe einrichten --hypr-zeigen» am Terminal – keine Frage, nur der Probelauf und der Befehl, "
          "Rückgabewert 5, nichts unter ~/.config/hypr geschrieben", (rc_z, aus_z[-700:]))
    # am Terminal: «n» – 3, nichts geschrieben; «j» – angelegt, 0
    rc_n, aus_n = einrichten_tty("n", **umg)
    unveraendert_n = baeume.unterschiede(st_e, hypr_teil(h)) == []
    rc_j, aus_j = einrichten_tty("j", **umg)
    check(rc_n == 3 and "Hyprland so für Alpe einrichten?" in aus_n and "nicht eingerichtet (abgelehnt)" in aus_n
          and unveraendert_n and rc_j == 0 and os.path.isfile(os.path.join(h, ".config/hypr/alpe/binds.lua"))
          and 'require("alpe.binds") -- alpe-einrichten' in open(os.path.join(h, ".config/hypr/hyprland.lua")).read()
          and '"status": "fertig"' in open(os.path.join(h, ".config/alpe/hypr-einrichten.json")).read(),
          "D4.5: am Terminal fragt das Werkzeug – «n»: Rückgabewert 3, nichts geschrieben; «j»: ~/.config/hypr/alpe "
          "angelegt und eingebunden, Rückgabewert 0", (rc_n, rc_j, aus_n[-500:], aus_j[-800:]))
    aus_2, _a = einrichten(**umg)
    check(aus_2.returncode == 0 and "kein Terminal – nichts geschrieben" not in aus_2.stdout,
          "D4.5: danach ohne Terminal – nichts mehr anzulegen, Rückgabewert 0", aus_2.stdout[-500:])
    # T46: ein angefangener Lauf wird ohne Terminal nicht fortgesetzt
    h, umg = hypr_heim_e("angefangen")
    rc_ab, _ab = einrichten_tty("j", ALPE_HYPR_ABBRUCH="3", **umg)
    st_ab = hypr_teil(h)
    aus_ab, _a = einrichten(**umg)
    check(rc_ab != 0 and aus_ab.returncode == 5 and baeume.unterschiede(st_ab, hypr_teil(h)) == []
          and '"status": "laeuft"' in open(os.path.join(h, ".config/alpe/hypr-einrichten.json")).read(),
          "D4.5 (T46): ein angefangener Lauf – «alpe einrichten» ohne Terminal setzt ihn nicht fort (5, nichts geändert)",
          aus_ab.stdout[-600:])
    # K26: angehalten am Terminal (hier: nur hyprland.conf, H1) – Rückgabewert 5, nicht 1; die 1 bleibt den Fehlern vorne
    h, umg = hypr_heim_e("nur-conf", mit_lua=False)
    baeume.datei(h, ".config/hypr/hyprland.conf", "monitor = , preferred, auto, 1\n")
    rc_hc, aus_hc = einrichten_tty("j", **umg)
    check(rc_hc == 5 and "es gibt nur ~/.config/hypr/hyprland.conf" in aus_hc
          and "Hyprland: nicht eingerichtet – Grund und nächster Schritt oben" in aus_hc,
          "D4.5 (K26, T51): am Terminal angehalten (nur hyprland.conf) – Rückgabewert 5, Verweis auf den Grund oben",
          aus_hc[-600:])
    # K28 der Prüfung zu D4.5N: endet das Werkzeug mit einem anderen Wert als 0/3/4/5 (hier über die Abbruchstelle des
    # Testhakens mit 99 – unabhängig davon, wo das Werkzeug abstürzen könnte; Vorschlag der Prüfung zu b67fc63), bleibt das
    # ein Fehler: «alpe einrichten» endet mit 1, nicht mit 5
    h, umg = hypr_heim_e("absturz")
    rc_x, aus_x = einrichten_tty("j", ALPE_HYPR_ABBRUCH="1", **umg)
    check(rc_x == 1 and "ABBRUCH (erzwungen)" in aus_x and "Hyprland: FEHLER beim Einrichten" in aus_x
          and "nicht eingerichtet – Grund und nächster Schritt oben" not in aus_x,
          "D4.5 (K28): endet das Werkzeug mit einem Fehlerwert (99), endet «alpe einrichten» mit 1, nicht mit 5", aus_x[-700:])
    # K29 der Prüfung zu b67fc63: ohne Terminal – stürzt die Auskunft ab (Protokoll [1]: AttributeError, abgefangen, 6) oder
    # ist das Protokoll nicht lesbar (6), endet «alpe einrichten» mit 1 und «FEHLER beim Einrichten», nicht mit 0
    k29 = []
    for inhalt_k in ("[1]\n", "{kaputt\n"):
        h, umg = hypr_heim_e("auskunft-%d" % len(k29) + ("-a" if inhalt_k.startswith("[") else "-b"))
        baeume.datei(h, ".config/alpe/hypr-einrichten.json", inhalt_k)
        st_k = hypr_teil(h)
        aus_k, _a = einrichten(**umg)
        # T60 der Prüfung zu D4.6: dazu der Grund aus der Ausgabe der Auskunft
        grund_k = "Fehler – AttributeError" if inhalt_k.startswith("[") else "nicht lesbar"
        if not (aus_k.returncode == 1 and "Hyprland: FEHLER beim Einrichten" in aus_k.stdout
                and "«hypr_einrichten.py --auskunft offen» endete mit 6" in aus_k.stdout and grund_k in aus_k.stdout
                and baeume.unterschiede(st_k, hypr_teil(h)) == []):
            k29.append((inhalt_k, aus_k.returncode, aus_k.stdout[-600:]))
    check(k29 == [], "K29: ohne Terminal endet «alpe einrichten» bei einem Fehler der Auskunft (Protokoll [1] bzw. nicht "
                     "lesbar) mit 1 und nennt ihn; nichts geschrieben", k29)
    # keine Konfiguration von Hyprland: Rückgabewert 4, Hinweis
    h, umg = hypr_heim_e("leer", mit_lua=False)
    aus_l, _a = einrichten(**umg)
    rc_lt, aus_lt = einrichten_tty("j", **umg)
    check(aus_l.returncode == 4 and rc_lt == 4 and "Hyprland einmal starten, dann: alpe einrichten" in aus_l.stdout
          and not os.path.exists(os.path.join(h, ".config/hypr")),
          "D4.5: ohne Konfiguration von Hyprland – Rückgabewert 4 (auch am Terminal), Hinweis «Hyprland einmal starten», "
          "nichts angelegt", (aus_l.stdout[-500:], aus_lt[-400:]))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print("\n%s" % ("alle Prüfungen bestanden" if not failures else "%d FEHLER" % failures))
sys.exit(1 if failures else 0)
