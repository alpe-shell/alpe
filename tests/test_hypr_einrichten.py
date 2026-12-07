#!/usr/bin/env python3
"""Alpe: Hyprland einrichten, Probelauf (Plan 7.12, Nachtlauf vom 09.12.2026, Teil 4, Stück D4.1).

    bash tools/test.sh
    env HOME="$(mktemp -d)" python3 tests/test_hypr_einrichten.py

Prüft tools/hypr_einrichten.py --check in Bäumen im Temp-HOME: frisches Hyprland (Beispieldatei), Terminal gefunden bzw. nicht,
nach einem Umzug von 1.0, Alpe 1.0 noch nicht umgezogen, die Shell der Vorlage mit eigener Einrichtung (Frage H5), Reparatur
der Shell (Zeilen unter ihrem Kopf, leere Teile), nur hyprland.conf, keine Konfiguration, Verweise (C1). Jeder Probelauf lässt den Baum samt Zeiten unverändert.
Nie gegen das laufende System: HOME des Tests unter dem Temp-Ordner, das Werkzeug mit ALPE_HYPR_NUR_TEMP; im PATH nur
Fallen und eigene Attrappen (kein echtes Terminal, kein hyprctl, kein systemctl).
"""
import os
import pwd
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WERKZEUG = os.path.join(REPO, "tools", "hypr_einrichten.py")
failures = 0


def check(cond, msg, extra=None):
    global failures
    if cond:
        print("ok    " + msg)
    else:
        failures += 1
        print("FEHLER " + msg)
        if extra is not None:
            print("       " + str(extra)[:3000])


temp = os.path.realpath(tempfile.gettempdir())
heim0 = os.path.realpath(os.environ.get("HOME", "") or "/")
try:
    echt = os.path.realpath(pwd.getpwuid(os.getuid()).pw_dir)
except KeyError:
    echt = ""
if not heim0.startswith(temp + os.sep) or (echt and (heim0 == echt or heim0.startswith(echt + os.sep))):
    print("ABBRUCH: HOME=%r liegt nicht unter einem Temp-Ordner – der Test läuft nur mit eigenem Temp-HOME" % heim0)
    sys.exit(2)

sys.path.insert(0, os.path.join(REPO, "tests"))
import umzug_baeume as baeume  # noqa: E402

tmp = tempfile.mkdtemp(prefix="alpe-test-hypr-einrichten-", dir=baeume.TEMP)
try:
    fallen = os.path.join(tmp, "fallen")
    protokoll_fallen = os.path.join(tmp, "fallen.txt")
    os.makedirs(fallen)
    for n in ("systemctl", "hyprctl", "Hyprland", "loginctl", "sudo", "pacman", "dnf", "kitty", "ghostty", "alacritty"):
        p = os.path.join(fallen, n)
        with open(p, "w", encoding="utf-8") as handle:
            handle.write('#!/bin/bash\necho "FALLE %s $*" >> "%s"\nexit 97\n' % (n, protokoll_fallen))
        os.chmod(p, 0o755)
    # eigene «kitty» für die Erkennung des Terminals (nur über PATH gesucht, nie aufgerufen) – liegt NACH den Fallen nicht
    # im PATH, sondern in einem eigenen Ordner, der nur im Fall «Terminal gefunden» vorne steht
    mit_kitty = os.path.join(tmp, "mit-kitty")
    os.makedirs(mit_kitty)
    with open(os.path.join(mit_kitty, "kitty"), "w", encoding="utf-8") as handle:
        handle.write('#!/bin/bash\necho "FALLE kitty $*" >> "%s"\nexit 97\n' % protokoll_fallen)
    os.chmod(os.path.join(mit_kitty, "kitty"), 0o755)
    wurzel = os.path.join(tmp, "wurzel-leer")
    os.makedirs(wurzel)
    ohne_terminal_pfad = os.path.join(tmp, "nur-fallen-ohne-terminal")
    os.makedirs(ohne_terminal_pfad)
    for n in ("systemctl", "hyprctl", "Hyprland", "loginctl", "sudo", "pacman", "dnf"):
        os.symlink(os.path.join(fallen, n), os.path.join(ohne_terminal_pfad, n))

    def heim_neu(name):
        h = baeume.neues_heim("alpe-test-hypr-%s-" % name)
        return h

    def lauf(h, *args, pfad=None, extra=None):
        env = {"HOME": h, "XDG_CONFIG_HOME": os.path.join(h, ".config"), "XDG_STATE_HOME": os.path.join(h, ".local/state"),
               "XDG_CACHE_HOME": os.path.join(h, ".cache"), "XDG_DATA_HOME": os.path.join(h, ".local/share"),
               "PATH": pfad or ohne_terminal_pfad, "LANG": "C.UTF-8", "ALPE_HYPR_NUR_TEMP": "1",
               "ALPE_UMZUG_NUR_TEMP": "1", "ALPE_UMZUG_WURZEL": wurzel, "TMPDIR": baeume.TEMP}
        env.update(extra or {})
        return subprocess.run([sys.executable, "-I", WERKZEUG] + list(args), capture_output=True, text=True, timeout=120,
                              env=env, stdin=subprocess.DEVNULL, cwd=h)

    BEISPIEL = ("-- Beispielkonfiguration von Hyprland (Testbaum)\n"
                "hl.config({ general = { gaps_in = 4 } })\n"
                "hl.bind(\"SUPER + Q\", hl.dsp.exec_cmd(\"kitty\"))\n"
                "hl.bind(\"SUPER + M\", hl.dsp.exit())\n")

    def probe(name, h, erwartet, nicht=(), **kw):
        st = baeume.stand(h)
        r = lauf(h, "--check", **kw)
        geaendert = baeume.unterschiede(st, baeume.stand(h))
        fehlend = [e for e in erwartet if e not in r.stdout]
        da = [n for n in nicht if n in r.stdout]
        check(r.returncode == 0 and not fehlend and not da and geaendert == [],
              "D4.1 (%s): Probelauf nennt %s; ändert nichts (ganzer Baum samt Zeiten)" % (name, "; ".join(erwartet)[:160]),
              (r.returncode, fehlend, da, geaendert[:5], (r.stdout + r.stderr)[-1500:]))
        return r

    # --- frisches Hyprland: Beispieldatei, kitty gefunden ------------------------------------------------------------
    h = heim_neu("frisch")
    baeume.datei(h, ".config/hypr/hyprland.lua", BEISPIEL)
    r = probe("frisch, kitty", h, [
        "Terminal für die Tasten: kitty",
        "start.lua: würde angelegt", "regeln.lua: würde angelegt", "binds.lua: würde angelegt",
        "binds-user.lua: würde angelegt", "colors.lua: würde angelegt", "windowrules.lua: würde angelegt",
        'require("alpe.start") -- alpe-einrichten – am Dateianfang',
        'require("alpe.binds") -- alpe-einrichten – vor Zeile 3 (erste Bindung des Nutzers)',
        'require("alpe.colors") -- alpe-einrichten – am Ende',
        "vorher gesichert als ~/.config/hypr/hyprland.lua.vor-alpe-einrichten-"],
        pfad=mit_kitty + os.pathsep + ohne_terminal_pfad)
    # --- ohne Terminal -----------------------------------------------------------------------------------------------
    probe("frisch, kein Terminal", h, ["keines gefunden (kitty, ghostty, alacritty)"], nicht=("Terminal für die Tasten: kitty",))
    # --- $TERMINAL gesetzt, aber nicht im PATH: zählt nicht (P2) ------------------------------------------------------
    probe("frisch, $TERMINAL nicht im PATH", h, ["keines gefunden"], extra={"TERMINAL": "foot"})
    # --- T29: die erste Bindung steckt in einer Datei des Nutzers, die hyprland.lua lädt --------------------------------
    h = heim_neu("eigene-tasten")
    baeume.datei(h, ".config/hypr/hyprland.lua", "hl.config({})\nrequire(\"meine.tasten\")\nhl.bind(\"SUPER + Q\", hl.dsp.exit())\n")
    baeume.datei(h, ".config/hypr/meine/tasten.lua", "hl.bind(\"SUPER + T\", hl.dsp.exec_cmd(\"foot\"))\n")
    probe("Bindungen in einer geladenen Datei (T29)", h,
          ['require("alpe.binds") -- alpe-einrichten – vor Zeile 2 (erste Bindung des Nutzers)'])
    # --- Reparatur der Shell (T27): Zeilen unter ihrem Kopf, leere Teile – kein «nach Umzug», nichts doppelt -------------
    h = heim_neu("reparatur")
    baeume.datei(h, ".config/hypr/hyprland.lua", BEISPIEL + "\n-- Alpe: eingebundene Dateien\nrequire(\"alpe.binds\")\n"
                                                         "require(\"alpe.binds-user\")\n")
    baeume.datei(h, ".config/hypr/alpe/binds.lua", "")
    baeume.datei(h, ".config/hypr/alpe/binds-user.lua", "")
    probe("Reparatur der Shell (T27, H7)", h, [
        "binds.lua: liegt leer da", "Frage H7", "start.lua: würde angelegt", 'require("alpe.colors") -- alpe-einrichten'],
        nicht=("nach einem Umzug", 'require("alpe.binds") -- alpe-einrichten', 'require("alpe.binds-user") -- alpe-einrichten'))
    # --- vorhandene Datei unter hypr/alpe bleibt ------------------------------------------------------------------------
    h = heim_neu("vorhanden")
    baeume.datei(h, ".config/hypr/hyprland.lua", BEISPIEL)
    baeume.datei(h, ".config/hypr/alpe/colors.lua", "-- eigene Farben\n")
    probe("vorhandene Datei unter hypr/alpe", h, ["colors.lua: gibt es schon – bleibt, wird nie überschrieben"])
    # --- nach einem Umzug von 1.0 (Protokoll) ---------------------------------------------------------------------------
    h = heim_neu("nach-umzug")
    baeume.datei(h, ".config/hypr/hyprland.lua", BEISPIEL + "require(\"alpe.binds\")\n")
    baeume.datei(h, ".config/alpe/umzug-1.1/protokoll.json", '{"status": "fertig", "schritte": {}}\n')
    probe("nach Umzug von 1.0", h, ["nichts zu tun – nach einem Umzug von Alpe 1.0"], nicht=("würde angelegt",))
    # alpe-namen-ausnahme: umzug-ende – Bäume von 1.0 und DMS
    # --- Alpe 1.0, noch nicht umgezogen (P5), auch mit ~/.config/alpe/settings.json -------------------------------------
    h = heim_neu("10-vor-umzug")
    baeume.datei(h, ".config/hypr/hyprland.lua", BEISPIEL + "require(\"dms.binds\")\n")
    baeume.datei(h, ".config/dms/settings.json", "{}\n")
    baeume.datei(h, ".config/alpe/settings.json", "{}\n")
    baeume.merkmal_setzen(h, "hypr-alpe-conf")
    probe("Alpe 1.0 nicht umgezogen (P5)", h, ["Alpe 1.0 ist eingerichtet und noch nicht umgezogen", "«alpe umzug»"],
          nicht=("würde angelegt",))
    # --- DMS mit «dms setup» (H5) ---------------------------------------------------------------------------------------
    h = heim_neu("dms-setup")
    baeume.baue_dms(h, "hyprland")
    probe("DMS mit dms setup (H5)", h, ["DMS ist mit «dms setup» eingerichtet", "alpe umzug --von-dms"], nicht=("würde angelegt",))
    # alpe-namen-ausnahme: umzug-ende
    # --- nur hyprland.conf (H1), keine Konfiguration ------------------------------------------------------------------
    h = heim_neu("nur-conf")
    baeume.datei(h, ".config/hypr/hyprland.conf", "monitor = , preferred, auto, 1\n")
    probe("nur hyprland.conf (H1)", h, ["es gibt nur ~/.config/hypr/hyprland.conf", "Frage H1"], nicht=("würde angelegt",))
    h = heim_neu("leer")
    probe("keine Konfiguration", h, ["keine Konfiguration von Hyprland"], nicht=("würde angelegt",))
    # --- Verweise (C1) ------------------------------------------------------------------------------------------------
    h = heim_neu("verweis-alpe")
    baeume.datei(h, ".config/hypr/hyprland.lua", BEISPIEL)
    os.makedirs(os.path.join(h, "dotfiles", "alpe"))
    os.symlink(os.path.join(h, "dotfiles", "alpe"), os.path.join(h, ".config/hypr/alpe"))
    probe("hypr/alpe als Verweis (C1)", h, ["~/.config/hypr/alpe ist ein Verweis", "C1"], nicht=("würde angelegt",))
    h = heim_neu("verweis-lua")
    baeume.datei(h, "dotfiles/hyprland.lua", BEISPIEL)
    os.makedirs(os.path.join(h, ".config/hypr"))
    os.symlink(os.path.join(h, "dotfiles/hyprland.lua"), os.path.join(h, ".config/hypr/hyprland.lua"))
    probe("hyprland.lua als Verweis (C1)", h, ["~/.config/hypr/hyprland.lua ist ein Verweis"], nicht=("würde angelegt",))
    # --- Aufruf und Wächter -------------------------------------------------------------------------------------------
    h = heim_neu("aufruf")
    r = lauf(h)
    check(r.returncode == 2 and "Aufruf:" in r.stdout, "D4.1: ohne --check nur der Aufruf (Rückgabewert 2; Anlegen ab D4.3)",
          r.stdout)
    r = lauf("/var/empty", "--check")
    check(r.returncode == 2 and "ABBRUCH" in r.stdout, "Wächter: HOME ausserhalb des Temp-Ordners – Abbruch (2)", r.stdout)
    check(not os.path.exists(protokoll_fallen), "keine Falle aufgerufen (kein Terminal, hyprctl, systemctl …)",
          open(protokoll_fallen).read() if os.path.exists(protokoll_fallen) else "")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
    for n in os.listdir(baeume.TEMP):
        if n.startswith("alpe-test-hypr-"):
            shutil.rmtree(os.path.join(baeume.TEMP, n), ignore_errors=True)

print("\n%s" % ("alle Prüfungen bestanden" if not failures else "%d FEHLER" % failures))
sys.exit(1 if failures else 0)
