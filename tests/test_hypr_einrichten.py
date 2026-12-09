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

    heime = []                      # T36 der Prüfung zu D4.1: aufräumen nur, was dieser Lauf angelegt hat (kein Muster)

    def heim_neu(name):
        h = baeume.neues_heim("alpe-test-hypr-%s-" % name)
        heime.append(h)
        return h

    def lauf(h, *args, pfad=None, extra=None, cwd=None):
        env = {"HOME": h, "XDG_CONFIG_HOME": os.path.join(h, ".config"), "XDG_STATE_HOME": os.path.join(h, ".local/state"),
               "XDG_CACHE_HOME": os.path.join(h, ".cache"), "XDG_DATA_HOME": os.path.join(h, ".local/share"),
               "PATH": pfad or ohne_terminal_pfad, "LANG": "C.UTF-8", "ALPE_HYPR_NUR_TEMP": "1",
               "ALPE_UMZUG_NUR_TEMP": "1", "ALPE_UMZUG_WURZEL": wurzel, "TMPDIR": baeume.TEMP}
        env.update(extra or {})
        return subprocess.run([sys.executable, "-I", WERKZEUG] + list(args), capture_output=True, text=True, timeout=120,
                              env=env, stdin=subprocess.DEVNULL, cwd=cwd or h)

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
    # D4.6 (H7 (b), Entscheid 3 der Fortsetzung): leere Teile werden gefüllt, der Rückweg leert sie wieder
    probe("Reparatur der Shell (T27, H7 (b))", h, [
        "binds.lua: liegt leer da", "würde gefüllt", "der Rückweg leert ihn wieder", "start.lua: würde angelegt",
        'require("alpe.colors") -- alpe-einrichten'],
        nicht=("nach einem Umzug", 'require("alpe.binds") -- alpe-einrichten', 'require("alpe.binds-user") -- alpe-einrichten'))
    # --- D4.2: belegte Tasten (4.3, H3) – im Probelauf genannt, im geplanten binds.lua auskommentiert mit Marke ----------
    def geplant(h, name, pfad=None):
        r = lauf(h, "--inhalt", name, pfad=pfad)
        return r.returncode, r.stdout
    h = heim_neu("tasten")
    baeume.datei(h, ".config/hypr/hyprland.lua", BEISPIEL + "hl.bind(\"super + n\", hl.dsp.exec_cmd(\"foot\"))\n"
                                                           "require(\"meine.tasten\")\n")
    baeume.datei(h, ".config/hypr/meine/tasten.lua", "hl.bind(\"SUPER + T\", hl.dsp.exec_cmd(\"foot\"))\n")
    r = probe("belegte Tasten (D4.2)", h, [
        "Tasten von Alpe, die deine Konfiguration schon belegt",
        "SUPER + Q – belegt in ~/.config/hypr/hyprland.lua:3", "SUPER + M – belegt in ~/.config/hypr/hyprland.lua:4",
        "SUPER + N – belegt in ~/.config/hypr/hyprland.lua:5", "SUPER + T – belegt in ~/.config/hypr/meine/tasten.lua:1"])
    # Teil 3.3 des Nachtlaufs vom 10.12.2026: die belegten Tasten nach Zeilennummer sortiert – hier stehen sie beim Nutzer
    # umgekehrt zur Reihenfolge der Vorlage (N, M, Q); erwartet :3, :4, :5 (rot vor 3.3: Q, M, N in der Reihenfolge der
    # Vorlage, also :5, :4, :3)
    h_s = heim_neu("tasten-sortiert")
    baeume.datei(h_s, ".config/hypr/hyprland.lua", BEISPIEL.split("\n")[0] + "\n\n"
                 "hl.bind(\"SUPER + N\", hl.dsp.exec_cmd(\"foot\"))\nhl.bind(\"SUPER + M\", hl.dsp.exec_cmd(\"foot\"))\n"
                 "hl.bind(\"SUPER + Q\", hl.dsp.exec_cmd(\"foot\"))\n")
    r_s = lauf(h_s, "--check")
    zeilen_s = [z.strip() for z in r_s.stdout.splitlines() if "– belegt in ~/.config/hypr/hyprland.lua:" in z]
    nummern_s = [int(z.rsplit(":", 1)[1]) for z in zeilen_s]
    check(r_s.returncode == 0 and len(nummern_s) == 3 and nummern_s == sorted(nummern_s),
          "3.3: der Probelauf nennt die belegten Tasten nach Zeilennummer sortiert", zeilen_s)
    rc_b, binds = geplant(h, "binds", pfad=mit_kitty + os.pathsep + ohne_terminal_pfad)
    aktiv = [z for z in binds.splitlines() if z.startswith("hl.bind(")]
    check(rc_b == 0 and '-- alpe-einrichten: belegt in ~/.config/hypr/hyprland.lua:4 – hl.bind("SUPER + M"' in binds
          and '-- alpe-einrichten: belegt in ~/.config/hypr/meine/tasten.lua:1 – hl.bind("SUPER + T"' in binds
          and not any(z.startswith(('hl.bind("SUPER + Q"', 'hl.bind("SUPER + M"', 'hl.bind("SUPER + N"', 'hl.bind("SUPER + T"'))
                      for z in aktiv)
          and len(aktiv) > 100,
          "D4.2: im geplanten binds.lua stehen die belegten Tasten (auch klein geschrieben, auch aus einer geladenen Datei) "
          "auskommentiert mit Marke und Fundstelle; die übrigen bleiben aktiv", binds[:1500])
    # K20–K22 der Prüfung zu D4.2: ein Baum im Aufbau der Beispieldatei von Hyprland (example/hyprland.lua; nachgebildet,
    # nicht kopiert) – Modifikator über einen Namen, Verkettung, Zuweisung des Ergebnisses, Schleife, Medientaste als Text,
    # dazu MOD4 als anderer Name für SUPER, einfache Anführungszeichen und [[…]] (rot auf a8b3932: dort nur Text in "…")
    h = heim_neu("beispiel-hyprland")
    baeume.datei(h, ".config/hypr/hyprland.lua", "\n".join([
        '-- nachgebildet nach dem Aufbau der Beispieldatei von Hyprland (Testbaum)',
        'local terminal = "kitty"',
        'local mainMod = "SUPER"',
        'hl.bind(mainMod .. " + Q", hl.dsp.exec_cmd(terminal))',
        'local closeWindowBind = hl.bind(mainMod .. " + C", hl.dsp.window.close())',
        'hl.bind(mainMod .. " + M", hl.dsp.exec_cmd("command -v hyprshutdown"))',
        'hl.bind(mainMod .. " + V", hl.dsp.window.float({ action = "toggle" }))',
        'hl.bind(mainMod .. " + R", hl.dsp.exec_cmd("menu"))',
        'hl.bind(mainMod .. " + J", hl.dsp.layout("togglesplit"))',
        'hl.bind(mainMod .. " + left", hl.dsp.focus({ direction = "l" }))',
        'hl.bind(mainMod .. " + right", hl.dsp.focus({ direction = "r" }))',
        'hl.bind(mainMod .. " + up", hl.dsp.focus({ direction = "u" }))',
        'hl.bind(mainMod .. " + down", hl.dsp.focus({ direction = "d" }))',
        'for i = 1, 10 do',
        '    local key = i % 10',
        '    hl.bind(mainMod .. " + " .. key, hl.dsp.focus({ workspace = i }))',
        'end',
        'hl.bind(mainMod .. " + mouse_down", hl.dsp.focus({ workspace = "e+1" }))',
        'hl.bind(mainMod .. " + mouse:272", hl.dsp.window.drag(), { mouse = true })',
        'hl.bind("XF86AudioRaiseVolume", hl.dsp.exec_cmd("wpctl set-volume"), { locked = true, repeating = true })',
        "hl.bind('MOD4 + N', hl.dsp.exec_cmd('foot'))",
        'hl.bind([[SUPER + comma]], hl.dsp.exec_cmd("foot"))',
        ""]))
    erwartet_k20 = ["SUPER + Q", "SUPER + M", "SUPER + V", "SUPER + R", "SUPER + J", "SUPER + left", "SUPER + right",
                    "SUPER + up", "SUPER + down", "SUPER + mouse_down", "SUPER + mouse:272", "XF86AudioRaiseVolume",
                    "SUPER + N", "SUPER + comma"]
    r = probe("Beispieldatei von Hyprland (K20–K22)", h,
              ["%s – belegt in ~/.config/hypr/hyprland.lua:" % k for k in erwartet_k20]
              + ["nicht geprüft: ~/.config/hypr/hyprland.lua:16 – hl.bind(mainMod .. \" + \" .. key",
                 'require("alpe.binds") -- alpe-einrichten – vor Zeile 4 (erste Bindung des Nutzers)'])
    rc_b, binds = geplant(h, "binds")
    noch_aktiv = [k for k in erwartet_k20 if any(z.startswith('hl.bind("%s"' % k) for z in binds.splitlines())]
    check(rc_b == 0 and not noch_aktiv,
          "K20–K22: im geplanten binds.lua stehen alle Tasten, die die Beispieldatei belegt (über Namen und Verkettung, "
          "MOD4, '…', [[…]]), auskommentiert", noch_aktiv)
    h = heim_neu("tasten-keine")
    baeume.datei(h, ".config/hypr/hyprland.lua", "hl.config({})\n")
    probe("keine belegten Tasten (D4.2)", h, ["Tasten von Alpe, die deine Konfiguration schon belegt: keine"])
    rc_k, binds_k = geplant(h, "binds", pfad=mit_kitty + os.pathsep + ohne_terminal_pfad)
    rc_o, binds_o = geplant(h, "binds")
    check(rc_k == 0 and "belegt in" not in binds_k and binds_k.count('hl.dsp.exec_cmd("kitty")') == 2
          and "{{TERMINAL_COMMAND}}" not in binds_k
          and rc_o == 0 and len([z for z in binds_o.splitlines() if z.startswith("-- alpe-einrichten: kein Terminal gefunden")]) == 2
          and "{{TERMINAL_COMMAND}}\"))" not in "\n".join(z for z in binds_o.splitlines() if z.startswith("hl.bind(")),
          "K19: geplantes binds.lua – mit kitty der Platzhalter ersetzt (zwei Zeilen), ohne Terminal genau zwei Zeilen "
          "auskommentiert mit Marke", (binds_k[:600], binds_o[:600]))
    rc_r, regeln = geplant(h, "regeln")
    rc_s, start = geplant(h, "start")
    check(rc_r == 0 and 'hl.layer_rule({ match = { namespace = "^(quickshell)$" }, no_anim = true })' in regeln
          and 'hl.layer_rule({ match = { namespace = "^alpe:.*" }, no_anim = true })' in regeln
          and "hl.window_rule(" in regeln and "require(" not in regeln
          and rc_s == 0 and "systemctl --user start hyprland-session.target" in start and "ALPE_STARTUP_BEGIN" in start,
          "K19: geplantes regeln.lua mit beiden Ebenenregeln und den Fensterregeln, ohne require; start.lua mit dem Start "
          "von hyprland-session.target", (regeln[:800], start[:500]))
    # alpe-namen-ausnahme: umzug-ende – Zeilen von «dms setup» ohne Spuren (K18)
    h = heim_neu("dms-zeilen-ohne-spur")
    baeume.datei(h, ".config/hypr/hyprland.lua", BEISPIEL + "require(\"dms.binds\")\n")
    probe("Zeilen von dms setup ohne Spuren (K18)", h, ["Zeilen von «dms setup» in hyprland.lua gefunden", "Frage H5"],
          nicht=("würde angelegt", "Alpe 1.0 ist eingerichtet"))
    # alpe-namen-ausnahme: umzug-ende
    # --- vorhandene Datei unter hypr/alpe bleibt ------------------------------------------------------------------------
    h = heim_neu("vorhanden")
    baeume.datei(h, ".config/hypr/hyprland.lua", BEISPIEL)
    baeume.datei(h, ".config/hypr/alpe/colors.lua", "-- eigene Farben\n")
    probe("vorhandene Datei unter hypr/alpe", h, ["colors.lua: gibt es schon – bleibt, wird nie überschrieben"])
    # --- nach einem Umzug von 1.0 (Protokoll) ---------------------------------------------------------------------------
    h = heim_neu("nach-umzug")
    baeume.datei(h, ".config/hypr/hyprland.lua", BEISPIEL + "require(\"alpe.binds\")\n")
    baeume.datei(h, ".config/alpe/umzug-1.1/protokoll.json", '{"status": "fertig", "schritte": {}}\n')
    probe("nach Umzug von 1.0", h, ["nichts zu tun – nach dem Umzug von Alpe 1.0"], nicht=("würde angelegt",))
    # K17/K18 der Prüfung zu D4.1: der Stand kommt aus «umzug.py --auskunft umgezogen» (jüngste Generation, wie im Umzug)
    baeume.datei(h, ".config/alpe/umzug-1.1/protokoll.json", '{"status": "laeuft", "schritte": {}}\n')
    probe("Umzug läuft (K18, T39, T43)", h, ["Der Umzug von Alpe 1.0 auf 1.1 ist nicht abgeschlossen (Schritt 1 – Prüfen",
                                              "«alpe umzug»"],
          nicht=("würde angelegt", "nach dem Umzug"))
    # alpe-namen-ausnahme: umzug-ende – Umzug von DMS
    baeume.datei(h, ".config/alpe/umzug-1.1/protokoll.json", '{"status": "fertig", "quelle": "dms", "schritte": {}}\n')
    probe("nach Umzug von DMS (K18)", h, ["nichts zu tun – nach dem Umzug von DMS"], nicht=("würde angelegt",))
    # alpe-namen-ausnahme: umzug-ende
    # jüngste Generation zurückgenommen, ältere fertig; dazu ein Aufbau-Ordner mit Protokoll (zählt im Umzug nicht) – kein
    # «nach Umzug» (rot auf 4af8339: dort zählte jeder Ordner mit protokoll.json)
    h = heim_neu("zurueckgenommen")
    baeume.datei(h, ".config/hypr/hyprland.lua", BEISPIEL)
    baeume.datei(h, ".config/alpe/umzug-1.1/protokoll.json", '{"status": "fertig", "schritte": {}}\n')
    baeume.datei(h, ".config/alpe/umzug-1.1/20261207-100000/protokoll.json", '{"status": "zurueckgenommen", "schritte": {}}\n')
    baeume.datei(h, ".config/alpe/umzug-1.1/zz-fremd/protokoll.json", '{"status": "fertig", "schritte": {}}\n')
    probe("jüngste Generation zurückgenommen (K17)", h, ["start.lua: würde angelegt"], nicht=("nach dem Umzug", "nichts zu tun"))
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
    r = lauf(h, "--unbekannt")
    check(r.returncode == 2 and "Aufruf:" in r.stdout, "D4.1, D4.3: eine unbekannte Angabe – nur der Aufruf (Rückgabewert 2)",
          r.stdout)
    # Teil 3.3 des Nachtlaufs vom 10.12.2026: die Temp-Sperre hat den eigenen Rückgabewert 8 (vorher 2 wie «angehalten»).
    # Nachtlauf vom 12.12.2026, Teil 2 (CI zu f930468): Vorher lief der Aufruf mit HOME=/var/empty und cwd=HOME – auf
    # ubuntu-latest gibt es /var/empty nicht, subprocess brach mit FileNotFoundError ab. Jetzt unabhängig vom Rechner: ein
    # HOME ausserhalb des Temp-Ordners, das es überall gibt («/»), und eines, das es nirgends gibt; Arbeitsordner der
    # eigene Temp-Ordner.
    fehlt = "/alpe-test-hypr-heim-fehlt-%d" % os.getpid()
    while os.path.lexists(fehlt):
        fehlt += "-x"
    for fremd, art in (("/", "vorhanden"), (fehlt, "fehlt")):
        r = lauf(fremd, "--check", cwd=tmp)
        check(r.returncode == 8 and "ABBRUCH" in r.stdout, "Wächter, 3.3: HOME ausserhalb des Temp-Ordners (%s) – Abbruch "
              "mit dem eigenen Rückgabewert 8" % art, (fremd, r.returncode, r.stdout, r.stderr[-400:]))
    check(not os.path.exists(protokoll_fallen), "keine Falle aufgerufen (kein Terminal, hyprctl, systemctl …)",
          open(protokoll_fallen).read() if os.path.exists(protokoll_fallen) else "")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
    for h_weg in heime if "heime" in dir() else []:
        shutil.rmtree(h_weg, ignore_errors=True)

print("\n%s" % ("alle Prüfungen bestanden" if not failures else "%d FEHLER" % failures))
sys.exit(1 if failures else 0)
