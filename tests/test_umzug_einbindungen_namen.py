#!/usr/bin/env python3
"""Alpe: Umzug 1.0 → 1.1 (F1; Plan 7, 7.9, 7.10, 0.8 Nr. 152) – Schritt «Einbindungen», Einbindungen mit Namen,
matugen-Vorlagen, Autostart (F1.9b) und eigene matugen-Konfigurationen (F1.9c; Plan 7.6; Nr. 47, 48, 59, 154 (10),
155 (7), (8)). Teil von tests/test_umzug_*.py (vorher eine Datei tests/test_umzug.py; Gerüst und gemeinsame Helfer in
tests/umzug_gemeinsam.py).

    bash tools/test.sh                      (gibt dem Test ein eigenes Temp-HOME und eine eigene Temp-Wurzel)
    env HOME="$(mktemp -d)" python3 tests/test_umzug_einbindungen_namen.py

Nie gegen das laufende System: Als Erstes prüft der Test sein eigenes HOME (Abbruch mit 2, wenn es nicht unter einem
Temp-Ordner liegt oder das echte Home ist); fremde Programme nur als Attrappen über ALPE_*-Variablen, vorne im PATH
Fallen unter den echten Namen – erreicht ein Aufruf eine Falle, ist der Test rot.
"""
import os
import pwd
import shutil  # noqa: F401 – für den Fall, dass aufbau() vor dem Import der Helfer scheitert
import sys
import tempfile


def _heim_ist_temp_oder_abbruch():
    """Als Erstes (vor jedem Anlegen und jedem Import aus dem Repository): HOME des Testprozesses unter dem
    Temp-Ordner, weder das echte Home noch darin – sonst Rückgabewert 2."""
    temp = os.path.realpath(tempfile.gettempdir())
    heim = os.path.realpath(os.environ.get("HOME", "") or "/")
    try:
        echt = os.path.realpath(pwd.getpwuid(os.getuid()).pw_dir)
    except KeyError:
        echt = ""
    if (not heim.startswith(temp + os.sep)
            or (echt and (heim == echt or heim.startswith(echt + os.sep) or echt.startswith(heim + os.sep)))):
        print("ABBRUCH: HOME=%r liegt nicht unter einem Temp-Ordner (%s) – der Test des Umzugs läuft nur mit eigenem "
              "Temp-HOME (bash tools/test.sh gibt ihm eines)" % (os.environ.get("HOME", ""), temp))
        sys.exit(2)


_heim_ist_temp_oder_abbruch()
# Selbstprobe (in umzug_gemeinsam.aufbau): Der Test startet sich mit einem fremden HOME und erwartet den Abbruch oben.
# Lässt der Wächter trotzdem durch, endet die Probe hier – nie ein zweiter Durchlauf, nie eine Kette von Selbstaufrufen.
if os.environ.get("ALPE_UMZUG_SELBSTPROBE"):
    print("WÄCHTER LIESS DURCH: HOME=%r" % os.environ.get("HOME", ""))
    sys.exit(3)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import umzug_gemeinsam as g  # noqa: E402

try:
    g.aufbau(__file__)
    from umzug_gemeinsam import *  # noqa: E402, F401, F403 – Gerüst und Helfer, nach aufbau()

    # ==== F1.9b: Einbindungen mit Namen, matugen-Vorlagen, Autostart (Plan 7.6; Nr. 47, 48, 59) ======================
    tb9 = werkzeug_code(baum("kde")[0], "aus = []\nfor e in u.EINBINDUNGEN:\n    for z in %r:\n"
                        "        n = u.einbindung_zeile_neu(z, e[2], e[3], (e[5] if len(e) > 5 else {}).get('kommentare', False))\n"
                        "        if n != z: aus.append([e[0], z, n])\nprint(json.dumps(aus, ensure_ascii=False))\n" % [
                            "ColorScheme=DankMatugenDark", "color_scheme_path=/home/x/.local/share/color-schemes/DankMatugen.colors",
                            '{"theme": {"light": "Dynamic Base16 DankShell", "dark": "DankShell Dunkel"}}',
                            "(load-theme 'dank-emacs t)", "Theme=dms", "DarkTheme=dms", "akzent = {{dank16.color4}}",
                            "# {{ dank16term.color1 }}", "After=dms.service graphical-session.target",
                            "Description=startet nach dms.service", "; (load-theme 'dank-emacs t)"])
    erg9 = json.loads(tb9.stdout.strip().splitlines()[-1]) if tb9.returncode == 0 and tb9.stdout.strip() else []
    erwartet9 = {("KDE-Farbschema", "ColorScheme=AlpeMatugenDark"),
                 ("qt5ct", "color_scheme_path=/home/x/.local/share/color-schemes/AlpeMatugen.colors"),
                 ("Zed", '{"theme": {"light": "Dynamic Base16 Alpe", "dark": "Alpe Dunkel"}}'),
                 ("Emacs", "(load-theme 'alpe-emacs t)"), ("fcitx5", "Theme=alpe"), ("fcitx5", "DarkTheme=alpe"),
                 ("matugen", "akzent = {{palette16.color4}}"), ("matugen", "# {{ palette16term.color1 }}"),
                 ("Autostart", "After=alpe.service graphical-session.target")}
    check({(p, n) for p, z, n in erg9} >= erwartet9 and not [x for x in erg9 if "Description=" in x[1] or x[1].startswith(";")]
          and not [x for x in erg9 if x[0] == "matugen" and "palette16term.color1" in x[2] and "dank16" in x[2]],
          "F1.9b: Zeilen – KDE-Farbschema, qt5ct/qt6ct, Zed, Emacs, fcitx5, matugen-Vorlagen (auch Kommentarzeilen; "
          "dank16term vor dank16), Autostart-Abhängigkeiten; Description und Kommentare (ausser matugen) bleiben",
          tb9.stdout + tb9.stderr)

    def baum_9b():
        heim, sich = baum("kde")
        baeume.datei(heim, ".local/share/color-schemes/DankMatugen.colors",
                     "[General]\nColorScheme=DankMatugen\nName=Dank Shell (matugen)\n")
        baeume.datei(heim, ".config/qt5ct/qt5ct.conf",
                     "[Appearance]\ncolor_scheme_path=%s/.local/share/color-schemes/DankMatugen.colors\n" % heim)
        baeume.datei(heim, ".config/fcitx5/conf/classicui.conf", "Theme=dms\nDarkTheme=dms\n")
        baeume.datei(heim, ".local/share/fcitx5/themes/dms/panel.svg", "<svg/>\n")
        return heim, sich

    heim, sich = baum_9b()
    st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
    vorher9 = {p: lies(heim, p) for p in (".config/kdeglobals", ".config/qt5ct/qt5ct.conf", ".config/zed/settings.json",
                                           ".config/emacs/init.el", ".config/fcitx5/conf/classicui.conf",
                                           ".config/matugen/templates/eigene.conf",
                                           ".config/systemd/user/app-beispielnotiz@autostart.service.d/alpe-autostart.conf")}
    pr = lauf(heim, "KDE", "--check")
    gleich_probe = baeume.unterschiede(st0, baeume.stand(heim)) == []
    r = lauf(heim, "KDE")
    st1 = baeume.stand(heim)
    check(pr.returncode == 0 and gleich_probe and "KDE-Farbschema, ~/.config/kdeglobals: «ColorScheme=DankMatugen» → "
          "«ColorScheme=AlpeMatugen»" in pr.stdout and "matugen, ~/.config/matugen/templates/eigene.conf" in pr.stdout,
          "F1.9b: Probelauf nennt die Einbindungen mit Namen und die matugen-Vorlage; ändert nichts", pr.stdout[-2500:])
    # Plan 0.8 Nr. 156 (9), Weg (b): eine eigene Hinweiszeile, dass eine noch laufende 1.0 nur dank16 kennt – nur, wenn
    # «Einbindungen» dank16 → palette16 umschreibt
    HINWEIS16 = "Hinweis: bis zum Neustart kennt eine noch laufende Alpe 1.0 nur «dank16»"
    heim16, _sich16 = baum("kde")
    baeume.datei(heim16, ".config/matugen/templates/eigene.conf", "akzent = {{palette16.color4}}\n")
    # Prüfung zu 2b2b588 (optional): eine kopierte matugen-Konfiguration ohne dank16 löst den Hinweis nicht aus, eine mit
    # dank16 schon (auch ohne umgeschriebene Vorlage)
    baeume.datei(heim16, ".config/matugen/dms/configs/ohne.toml", "[config]\n# ohne Vorlagen-Namen (Testbaum)\n")
    heim17, _sich17 = baum("kde")
    baeume.datei(heim17, ".config/matugen/templates/eigene.conf", "akzent = {{palette16.color4}}\n")
    baeume.datei(heim17, ".config/matugen/dms/configs/mit.toml", "# Beispiel: {{dank16.color1}}\n")
    pr17 = lauf(heim17, "KDE", "--check")
    check(pr17.returncode == 0 and pr17.stdout.count(HINWEIS16) == 1 and "configs/mit.toml" in pr17.stdout,
          "Hinweis zu palette16 auch, wenn nur eine kopierte matugen-Konfiguration dank16 umschreibt", pr17.stdout[-1500:])
    pr16 = lauf(heim16, "KDE", "--check")
    check(pr.stdout.count(HINWEIS16) == 1 and pr16.returncode == 0 and HINWEIS16 not in pr16.stdout
          and "Schritt" in pr16.stdout and "configs/ohne.toml" in pr16.stdout,
          "Nr. 156 (9): «Einbindungen» nennt in einer eigenen Hinweiszeile, dass eine laufende 1.0 nur «dank16» kennt – "
          "nur, wenn es dank16 → palette16 umschreibt", "%s\n---\n%s" % (pr.stdout[-1500:], pr16.stdout[-1500:]))
    check(r.returncode == 0 and "ColorScheme=AlpeMatugen\n" in lies(heim, ".config/kdeglobals")
          and lies(heim, ".local/share/color-schemes/AlpeMatugen.colors") == "[General]\nColorScheme=AlpeMatugen\nName=Alpe (matugen)\n"
          and "AlpeMatugen.colors" in lies(heim, ".config/qt5ct/qt5ct.conf")
          and "Dynamic Base16 Alpe" in lies(heim, ".config/zed/settings.json")
          and lies(heim, ".config/zed/themes/alpe-zed-theme.json") == '{"name": "Dynamic Base16 Alpe"}\n'
          and lies(heim, ".config/emacs/init.el") == "(load-theme 'alpe-emacs t)\n"
          and lies(heim, ".config/emacs/themes/alpe-emacs-theme.el") == "(deftheme alpe-emacs)\n"
          and lies(heim, ".config/fcitx5/conf/classicui.conf") == "Theme=alpe\nDarkTheme=alpe\n"
          and lies(heim, ".local/share/fcitx5/themes/alpe/theme.conf") == "[Metadata]\nName=Alpe\n"
          and lies(heim, ".local/share/fcitx5/themes/alpe/panel.svg") == "<svg/>\n"
          and lies(heim, ".config/matugen/templates/eigene.conf") == "akzent = {{palette16.color4}}\n"
          and lies(heim, ".config/matugen/templates/eigene.conf.vor-alpe-1.1") == "akzent = {{dank16.color4}}\n"
          and lies(heim, ".config/systemd/user/app-beispielnotiz@autostart.service.d/alpe-autostart.conf") == "[Unit]\nAfter=alpe.service\n"
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [] and umzug_unterschiede(st0, st1, heim) == [],
          "F1.9b: KDE-Farbschema, qt5ct, Zed, Emacs, fcitx5 auf alpe* – die Kopien mit dem Namen im Inhalt wie altnamen.go "
          "(fcitx5 samt neuem Ordner), matugen-Vorlage dank16 → palette16, Autostart After=alpe.service; Sicherungen gleich",
          r.stdout[-1500:] + str(umzug_unterschiede(st0, st1, heim)))
    zr = lauf(heim, "KDE", "--zurueck")
    check(zr.returncode == 0 and all(lies(heim, p) == i for p, i in vorher9.items())
          and not os.path.lexists(os.path.join(heim, ".local/share/fcitx5/themes/alpe"))
          and not os.path.lexists(os.path.join(heim, ".local/share/color-schemes/AlpeMatugen.colors"))
          and nach_rueckweg(st0, heim) == [] and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
          "F1.9b: Rückweg – Einbindungen, Vorlage und Autostart wie vorher, Kopien und der neue fcitx5-Ordner weg",
          zr.stdout[-1200:] + str(nach_rueckweg(st0, heim)))
    shutil.rmtree(heim, ignore_errors=True)

    # R1: nach dem Umzug wechselt 1.1 auf hell (plasma-apply-colorscheme AlpeMatugenLight) und Zed auf «Alpe Light» – der
    # Rückweg stellt die Namen von 1.0 her (7.7: «auch wenn nach dem Umzug geändert»)
    heim, sich = baum_9b()
    lauf(heim, "KDE")
    baeume.datei(heim, ".config/kdeglobals", lies(heim, ".config/kdeglobals").replace("ColorScheme=AlpeMatugen\n",
                                                                                         "ColorScheme=AlpeMatugenLight\n"))
    baeume.datei(heim, ".config/zed/settings.json", '{"theme": {"light": "Alpe Light", "dark": "Alpe Dark Transparent"}}\n')
    zr = lauf(heim, "KDE", "--zurueck")
    check(zr.returncode == 0 and "ColorScheme=DankMatugenLight\n" in lies(heim, ".config/kdeglobals")
          and lies(heim, ".config/zed/settings.json") == '{"theme": {"light": "DankShell Light", "dark": "DankShell Dark Transparent"}}\n',
          "F1.9b, R1: Rückweg der Einträge mit Namen im aktuellen Stand – nach einem Wechsel hell/dunkel durch 1.1 "
          "DankMatugenLight, Zed-Themen von 1.0", zr.stdout[-800:] + lies(heim, ".config/kdeglobals"))
    shutil.rmtree(heim, ignore_errors=True)

    # R3: schreibt ein anderes Programm kdeglobals zwischen Lesen und Ersetzen, wird neu gelesen (kein falsches «fertig»)
    tr3 = werkzeug_code(baum("kde")[0], "import os\nzaehler = [0]\nalt = u._ersetze_bytes\n"
                        "def gestoert(p, a, n):\n    if p.endswith('/kdeglobals'):\n        zaehler[0] += 1\n"
                        "        if zaehler[0] == 1:\n            open(p, 'ab').write(b'# fremd\\n')\n    return alt(p, a, n)\n"
                        "u._ersetze_bytes = gestoert\n"
                        "ctx = {'protokoll': {'schritte': {}}, 'ordner': os.path.join(u.HOME, '.config/alpe/umzug-1.1')}\n"
                        "u.einbindungen_aus(ctx)\n"
                        "print(json.dumps([zaehler[0], open(os.path.join(u.HOME, '.config/kdeglobals')).read()]))\n")
    r3 = json.loads(tr3.stdout.strip().splitlines()[-1]) if tr3.returncode == 0 and tr3.stdout.strip() else []
    check(len(r3) == 2 and r3[0] == 2 and "ColorScheme=AlpeMatugen\n" in r3[1] and "# fremd\n" in r3[1],
          "F1.9b, R3: wird kdeglobals zwischen Lesen und Ersetzen geändert, liest der Schritt neu und ersetzt dann (die "
          "fremde Änderung bleibt)", tr3.stdout[-600:] + tr3.stderr[-600:])

    # Offen notiert vom 05.12. (Auflage 3 der Prüfung zu R): wird kdeglobals bei jedem Versuch geändert, hält der Schritt
    # nach drei Versuchen an (SchrittFehler, die Datei bleibt «geplant», nichts ersetzt); ungestört setzt er danach fort
    # (stoeren steht im Wortlaut in tests/umzug_gemeinsam.py)
    tr3b = werkzeug_code(baum("kde")[0], "ZIEL = '/kdeglobals'\n" + stoeren +
                         "u._ersetze_bytes = immer\n"
                         "ctx = {'protokoll': {'schritte': {}}, 'ordner': os.path.join(u.HOME, '.config/alpe/umzug-1.1')}\n"
                         "try:\n    u.einbindungen_aus(ctx)\n    print('KEIN HALT')\nexcept u.SchrittFehler as f:\n"
                         "    print('HALT', f)\n"
                         "st = [d['status'] for d in ctx['protokoll']['schritte']['einbindungen']['plan']['dateien'] "
                         "if d['datei'] == '.config/kdeglobals']\n"
                         "vorher = open(os.path.join(u.HOME, '.config/kdeglobals')).read()\n"
                         "u._ersetze_bytes = alt\nu.einbindungen_aus(ctx)\n"
                         "st2 = [d['status'] for d in ctx['protokoll']['schritte']['einbindungen']['plan']['dateien'] "
                         "if d['datei'] == '.config/kdeglobals']\n"
                         "print(json.dumps([zaehler[0], st, 'ColorScheme=DankMatugen' in vorher, st2, "
                         "open(os.path.join(u.HOME, '.config/kdeglobals')).read()]))\n")
    r3b = json.loads(tr3b.stdout.strip().splitlines()[-1]) if tr3b.returncode == 0 and tr3b.stdout.strip() else []
    check(len(r3b) == 5 and "HALT ~/.config/kdeglobals wurde während des Umschreibens mehrfach geändert" in tr3b.stdout
          and r3b[0] == 3 and r3b[1] == ["geplant"] and r3b[2] and r3b[3] == ["fertig"]
          and "ColorScheme=AlpeMatugen\n" in r3b[4] and "# fremd 3\n" in r3b[4],
          "Offen notiert vom 05.12.: Einbindungen – nach drei gestörten Versuchen hält der Schritt an (SchrittFehler, Datei "
          "bleibt «geplant», nichts ersetzt); ungestört setzt er danach fort", tr3b.stdout[-800:] + tr3b.stderr[-800:])

    # … der Rückweg wertet den Rückgabewert von _ersetze_bytes aus: «wie vor dem Umzug» nur, wenn ersetzt; einmal gestört
    # → neu gelesen und ersetzt; immer gestört → angehalten (rc 1, Schritt nicht «zurückgenommen»), ein weiteres
    # «--zurueck» setzt fort
    heim, sich = baum_9b()
    lauf(heim, "KDE")
    tz = werkzeug_umzug(heim, "KDE", "ZIEL = '/kdeglobals'\n" + stoeren +
                        "u._ersetze_bytes = immer\nrc = u.zuruecknehmen(False)\n"
                        "_o, p = u.aktuelle_generation()\n"
                        "print(json.dumps([rc, zaehler[0], p['schritte']['einbindungen']['status'], p.get('status'), "
                        "open(os.path.join(u.HOME, '.config/kdeglobals')).read()]))\n")
    rz = json.loads(tz.stdout.strip().splitlines()[-1]) if tz.returncode == 0 and tz.stdout.strip() else []
    zr = lauf(heim, "KDE", "--zurueck")
    check(len(rz) == 5 and rz[0] == 1 and rz[1] == 3 and rz[2] != "zurueckgenommen" and rz[3] != "zurueckgenommen"
          and "ColorScheme=AlpeMatugen\n" in rz[4] and "Rückweg angehalten" in tz.stdout
          and "KDE-Farbschema, ~/.config/kdeglobals: Einbindung wie vor dem Umzug" not in tz.stdout
          and zr.returncode == 0 and "KDE-Farbschema, ~/.config/kdeglobals: Einbindung wie vor dem Umzug" in zr.stdout
          and "ColorScheme=DankMatugen\n" in lies(heim, ".config/kdeglobals"),
          "Offen notiert vom 05.12.: Rückweg der Einbindungen – immer gestört: angehalten (rc 1), keine Meldung «wie vor "
          "dem Umzug», Schritt nicht zurückgenommen; ein weiteres --zurueck setzt fort",
          tz.stdout[-1000:] + tz.stderr[-800:] + zr.stdout[-600:])
    heim, sich = baum_9b()
    lauf(heim, "KDE")
    tz = werkzeug_umzug(heim, "KDE", "ZIEL = '/kdeglobals'\nimport os\nalt = u._ersetze_bytes\nzaehler = [0]\n"
                        "def einmal(p, a, n):\n    if p.endswith(ZIEL):\n        zaehler[0] += 1\n"
                        "        if zaehler[0] == 1:\n            open(p, 'ab').write(b'# fremd\\n')\n    return alt(p, a, n)\n"
                        "u._ersetze_bytes = einmal\nrc = u.zuruecknehmen(False)\n"
                        "print(json.dumps([rc, zaehler[0], open(os.path.join(u.HOME, '.config/kdeglobals')).read()]))\n")
    rz = json.loads(tz.stdout.strip().splitlines()[-1]) if tz.returncode == 0 and tz.stdout.strip() else []
    check(len(rz) == 3 and rz[0] == 0 and rz[1] == 2 and "ColorScheme=DankMatugen\n" in rz[2] and "# fremd\n" in rz[2]
          and "KDE-Farbschema, ~/.config/kdeglobals: Einbindung wie vor dem Umzug" in tz.stdout,
          "Offen notiert vom 05.12.: Rückweg der Einbindungen – einmal gestört: neu gelesen, dann ersetzt und erst dann "
          "«wie vor dem Umzug» (die fremde Zeile bleibt)", tz.stdout[-1000:] + tz.stderr[-800:])

    # … dasselbe im Schritt Hyprland (Hin- und Rückweg): hyprland.lua bei jedem Versuch geändert → der Hinweg hält an
    # (rc 1, Status «fehler», nichts ersetzt) und setzt ungestört fort; der Rückweg hält an und setzt danach fort
    heim, sich = baum("hyprland")
    th = werkzeug_umzug(heim, "Hyprland", "ZIEL = '/.config/hypr/hyprland.lua'\n" + stoeren +
                        "u._ersetze_bytes = immer\nrc = u.umziehen()\n_o, p = u.aktuelle_generation()\n"
                        "print(json.dumps([rc, zaehler[0], p['schritte']['hyprland']['status'], "
                        "p['schritte']['hyprland'].get('meldung', '')]))\n")
    rh = json.loads(th.stdout.strip().splitlines()[-1]) if th.returncode == 0 and th.stdout.strip() else []
    r = lauf(heim, "Hyprland")
    check(len(rh) == 4 and rh[0] == 1 and rh[1] == 3 and rh[2] == "fehler" and "mehrfach geändert" in rh[3]
          and r.returncode == 0 and juengstes(heim)["schritte"]["hyprland"]["status"] == "fertig"
          and "# fremd 3\n" in lies(heim, ".config/hypr/hyprland.lua"),
          "Offen notiert vom 05.12.: Hyprland, Hinweg – nach drei gestörten Versuchen angehalten (Status «fehler»), "
          "ungestört fortgesetzt", th.stdout[-1000:] + th.stderr[-800:] + r.stdout[-400:])
    vorher_h = lies(heim, ".config/hypr/hyprland.lua")
    th = werkzeug_umzug(heim, "Hyprland", "ZIEL = '/.config/hypr/hyprland.lua'\n" + stoeren +
                        "u._ersetze_bytes = immer\nrc = u.zuruecknehmen(False)\n_o, p = u.aktuelle_generation()\n"
                        "print(json.dumps([rc, p['schritte']['hyprland']['status']]))\n")
    rh = json.loads(th.stdout.strip().splitlines()[-1]) if th.returncode == 0 and th.stdout.strip() else []
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(len(rh) == 2 and rh[0] == 1 and rh[1] != "zurueckgenommen" and "Rückweg angehalten" in th.stdout
          and "~/.config/hypr/hyprland.lua: Zeilen wie vor dem Umzug" not in th.stdout
          and zr.returncode == 0 and "~/.config/hypr/hyprland.lua: Zeilen wie vor dem Umzug" in zr.stdout
          and lies(heim, ".config/hypr/hyprland.lua") != vorher_h,
          "Offen notiert vom 05.12.: Hyprland, Rückweg – immer gestört: angehalten (rc 1), keine Meldung «wie vor dem "
          "Umzug»; ein weiteres --zurueck setzt fort", th.stdout[-1000:] + th.stderr[-800:] + zr.stdout[-600:])

    # Nr. 154 (9), B2 (b): gtk.css als Verweis in einen fremden Ordner – nicht umgestellt, nur genannt, keine Kopie dort
    heim, sich = baum("kde")
    baeume.datei(heim, "dotfiles-gtk/dank-colors.css", "@define-color accent_color #112233;\n")
    os.remove(os.path.join(heim, ".config/gtk-4.0/gtk.css"))
    baeume.verweis(heim, ".config/gtk-4.0/gtk.css", "../../dotfiles-gtk/dank-colors.css")
    st_d = baeume.stand(heim, ["dotfiles-gtk"])
    pr = lauf(heim, "KDE", "--check")
    r = lauf(heim, "KDE")
    check(pr.returncode == 0 and r.returncode == 0 and "in einem fremden Ordner – nicht umgestellt" in pr.stdout
          and "in einem fremden Ordner – nicht umgestellt" in r.stdout
          and os.readlink(os.path.join(heim, ".config/gtk-4.0/gtk.css")) == "../../dotfiles-gtk/dank-colors.css"
          and baeume.unterschiede(st_d, baeume.stand(heim, ["dotfiles-gtk"])) == []
          and lies(heim, ".config/gtk-3.0/gtk.css") == '@import url("alpe-colors.css");\n',
          "Nr. 154 (9): gtk.css als Verweis in einen fremden Ordner bleibt, wie er ist (genannt im Probelauf und im Lauf), "
          "im fremden Ordner entsteht nichts; gtk-3.0 wird weiter umgestellt", pr.stdout[-1500:] + r.stdout[-1500:])

    # Nr. 154 (10), B4 (b): nie in einen Git-Arbeitsbaum von 1.0 – eine matugen-Vorlage in ~/dux-shell (die eigene
    # config.toml zeigt dorthin) wird nur genannt, nicht umgeschrieben, keine *.vor-alpe-1.1 dort; Schritt 1 nennt die
    # Bäume; die Schreibwege selbst halten vor einem solchen Baum an
    heim, sich = baum("kde")
    baeume.datei(heim, "dux-shell/quickshell/matugen/vorlage.conf", "farbe = {{dank16.color2}}\n")
    baeume.datei(heim, ".config/matugen/config.toml", lies(heim, ".config/matugen/config.toml")
                 + "\n[templates.aus10]\ninput_path = \"~/dux-shell/quickshell/matugen/vorlage.conf\"\n"
                   "output_path = \"~/.cache/aus10.conf\"\n")
    st_g = baeume.stand(heim, ["dux-shell", "alpe"])
    pr = lauf(heim, "KDE", "--check")
    r = lauf(heim, "KDE")
    zr = lauf(heim, "KDE", "--zurueck")
    check(pr.returncode == 0 and r.returncode == 0 and zr.returncode == 0
          and "Git-Arbeitsbaum von 1.0: ~/alpe" in pr.stdout
          and "~/dux-shell/quickshell/matugen/vorlage.conf liegt in einem Git-Arbeitsbaum von 1.0 – nicht umgeschrieben" in pr.stdout
          and "liegt in einem Git-Arbeitsbaum von 1.0" in r.stdout
          and baeume.unterschiede(st_g, baeume.stand(heim, ["dux-shell", "alpe"])) == [],
          "Nr. 154 (10): eine matugen-Vorlage in ~/dux-shell wird nur genannt (Probelauf und Lauf), ~/dux-shell und ~/alpe "
          "bleiben nach Hin- und Rückweg gleich (sha256, Inode, Zeit); Schritt 1 nennt die Bäume",
          pr.stdout[-2000:] + r.stdout[-1200:])
    tg = werkzeug_code(heim, "z = os.path.join(u.HOME, 'dux-shell/quickshell/matugen/vorlage.conf')\nfor f in ("
                             "lambda: u.sicherung_anlegen(z, z + '.vor-alpe-1.1'), lambda: u._eigene_reste(z), "
                             "lambda: u._exklusiv(z, z + '.kopie', 'x'), lambda: u._ersetze_bytes(z, b'', b'x')):\n"
                             "    try:\n        f()\n        print('GESCHRIEBEN')\n    except RuntimeError as e:\n"
                             "        print('HALT', e)\nprint(json.dumps(u.git_baeume_10()))\n")
    check(tg.returncode == 0 and tg.stdout.count("liegt in einem Git-Arbeitsbaum von Alpe 1.0 – der Umzug schreibt dort "
                                                  "nicht") == 4 and tg.stdout.count("HALT ") == 4
          and "GESCHRIEBEN" not in tg.stdout
          and json.loads(tg.stdout.strip().splitlines()[-1]) == sorted([os.path.realpath(os.path.join(heim, "alpe")),
                                                                         os.path.realpath(os.path.join(heim, "dux-shell"))])
          and baeume.unterschiede(st_g, baeume.stand(heim, ["dux-shell", "alpe"])) == [],
          "Nr. 154 (10): sicherung_anlegen, _eigene_reste, _exklusiv und _ersetze_bytes halten vor ~/dux-shell an "
          "(RuntimeError, nichts geschrieben); git_baeume_10 nennt ~/alpe und ~/dux-shell, nicht HOME",
          tg.stdout[-800:] + tg.stderr[-800:])

    # K1 zu 0.2: ein Shell-Baum von 1.0 an einem anderen Ort, den nur ein Drop-in (KDE) bzw. nur hypr/alpe.conf
    # (Hyprland) nennt – beide entfernt der Umzug vor «Einbindungen». Schritt 1 hält den Baum im Protokoll fest; eine
    # matugen-Vorlage darin bleibt über den ganzen Lauf und den Rückweg unberührt (nur genannt)
    for art, desktop in (("kde", "KDE"), ("hyprland", "Hyprland")):
        heim, sich = baum(art)
        baeume.datei(heim, "shell-eigen/.git/HEAD", "ref: refs/heads/alpe\n")
        baeume.datei(heim, "shell-eigen/quickshell/vorlage.conf", "farbe = {{dank16.color3}}\n")
        if art == "kde":
            baeume.datei(heim, ".config/systemd/user/dms.service.d/eigen.conf",
                         "[Service]\nExecStart=\nExecStart=/usr/bin/qs -c %s/shell-eigen/quickshell\n" % heim)
        else:
            baeume.datei(heim, ".config/hypr/alpe.conf", "env = DMS_SHELL_DIR,%s/shell-eigen/quickshell\n" % heim)
        baeume.datei(heim, ".config/matugen/config.toml", lies(heim, ".config/matugen/config.toml")
                     + "\n[templates.eigen]\ninput_path = \"~/shell-eigen/quickshell/vorlage.conf\"\n"
                       "output_path = \"~/.cache/eigen.conf\"\n")
        st_e = baeume.stand(heim, ["shell-eigen"])
        r = lauf(heim, desktop)
        gb = (juengstes(heim)["schritte"].get("pruefen", {}).get("daten") or {}).get("git_baeume") or []
        quelle_weg = not os.path.exists(os.path.join(heim, ".config/systemd/user/dms.service.d/eigen.conf"
                                                     if art == "kde" else ".config/hypr/alpe.conf"))
        zr = lauf(heim, desktop, "--zurueck")
        check(r.returncode == 0 and zr.returncode == 0 and os.path.realpath(os.path.join(heim, "shell-eigen")) in gb
              and quelle_weg and "shell-eigen/quickshell/vorlage.conf liegt in einem Git-Arbeitsbaum von 1.0" in r.stdout
              and baeume.unterschiede(st_e, baeume.stand(heim, ["shell-eigen"])) == [],
              "K1 zu 0.2 (%s): Schritt 1 hält einen Baum von 1.0, den nur %s nennt, im Protokoll fest; obwohl der Umzug "
              "die Quelle vor «Einbindungen» entfernt, bleibt die Vorlage darin über Hin- und Rückweg unberührt"
              % (art, "ein Drop-in" if art == "kde" else "hypr/alpe.conf"), r.stdout[-1500:] + str(gb))
        shutil.rmtree(heim, ignore_errors=True)

    # C1 zu F1.9c: der Weg über das Protokoll – «Einbindungen» wartet (Ordner-Verweis bei kitty), «Dienste» hat den Drop-in
    # schon entfernt; ein neuer Prozess setzt fort und kennt den Baum nur noch aus Schritt 1. Danach eine zweite
    # Generation, nachdem der zurückgespielte Drop-in entfernt ist: der Baum aus dem Protokoll von Generation 1 gilt weiter
    heim, sich = baum("kde")
    baeume.datei(heim, "shell-eigen/.git/HEAD", "ref: refs/heads/alpe\n")
    baeume.datei(heim, "shell-eigen/quickshell/vorlage.conf", "farbe = {{dank16.color3}}\n")
    baeume.datei(heim, ".config/systemd/user/dms.service.d/eigen.conf",
                 "[Service]\nExecStart=\nExecStart=/usr/bin/qs -c %s/shell-eigen/quickshell\n" % heim)
    baeume.datei(heim, ".config/matugen/config.toml", lies(heim, ".config/matugen/config.toml")
                 + "\n[templates.eigen]\ninput_path = \"~/shell-eigen/quickshell/vorlage.conf\"\n"
                   "output_path = \"~/.cache/eigen.conf\"\n")
    os.rename(os.path.join(heim, ".config/kitty"), os.path.join(heim, "dotfiles-kitty"))
    baeume.verweis(heim, ".config/kitty", "../dotfiles-kitty")
    st_e = baeume.stand(heim, ["shell-eigen"])
    r1 = lauf(heim, "KDE")
    sch = juengstes(heim)["schritte"]
    dropin_weg = not os.path.exists(os.path.join(heim, ".config/systemd/user/dms.service.d/eigen.conf"))
    os.remove(os.path.join(heim, ".config/kitty"))
    os.rename(os.path.join(heim, "dotfiles-kitty"), os.path.join(heim, ".config/kitty"))
    r2 = lauf(heim, "KDE")
    check(r1.returncode == 4 and sch.get("dienste", {}).get("status") == "fertig"
          and sch.get("einbindungen", {}).get("status") == "wartet" and dropin_weg and r2.returncode == 0
          and "shell-eigen/quickshell/vorlage.conf liegt in einem Git-Arbeitsbaum von 1.0" in r2.stdout
          and baeume.unterschiede(st_e, baeume.stand(heim, ["shell-eigen"])) == [],
          "C1 zu F1.9c: «Einbindungen» in einem neuen Prozess fortgesetzt, nachdem «Dienste» den Drop-in entfernt hat – "
          "der Baum aus Schritt 1 (Protokoll) bleibt geschützt, die Vorlage wird nur genannt",
          r1.stdout[-600:] + r2.stdout[-1200:])
    zr = lauf(heim, "KDE", "--zurueck")
    if os.path.exists(os.path.join(heim, ".config/systemd/user/dms.service.d/eigen.conf")):
        os.remove(os.path.join(heim, ".config/systemd/user/dms.service.d/eigen.conf"))
    r3 = lauf(heim, "KDE")
    gens = sorted(n for n in os.listdir(os.path.join(heim, U)) if os.path.isfile(os.path.join(heim, U, n, "protokoll.json")))
    check(zr.returncode == 0 and r3.returncode == 0 and len(gens) == 1
          and "shell-eigen/quickshell/vorlage.conf liegt in einem Git-Arbeitsbaum von 1.0" in r3.stdout
          and baeume.unterschiede(st_e, baeume.stand(heim, ["shell-eigen"])) == [],
          "C1 zu F1.9c: zweite Generation ohne den Drop-in – der Baum aus dem Protokoll von Generation 1 gilt weiter",
          r3.stdout[-1200:] + str(gens))
    # CA2 zu C: unlesbare Protokolle anderer Generationen (kaputtes JSON, Liste statt Objekt, git_baeume keine Liste)
    # liegen in der Reihenfolge vor der einzigen Generation, die den Baum noch kennt – sie lassen diese gelten
    zr2 = lauf(heim, "KDE", "--zurueck")
    p1 = protokoll(heim)
    del p1["schritte"]["pruefen"]["daten"]["git_baeume"]
    baeume.datei(heim, U + "/protokoll.json", json.dumps(p1, ensure_ascii=False, indent=2) + "\n", 0o600)
    for name, inhalt in (("19990101-000000", "{kaputt\n"), ("19990101-000001", "[]\n"),
                         ("19990101-000002", '{"schritte": {"pruefen": {"daten": {"git_baeume": 5}}}}\n')):
        baeume.datei(heim, "%s/%s/protokoll.json" % (U, name), inhalt, 0o600)
    r4 = lauf(heim, "KDE")
    check(zr2.returncode == 0 and r4.returncode == 0
          and "shell-eigen/quickshell/vorlage.conf liegt in einem Git-Arbeitsbaum von 1.0" in r4.stdout
          and baeume.unterschiede(st_e, baeume.stand(heim, ["shell-eigen"])) == [],
          "CA2 zu C: drei unlesbare Protokolle (kaputtes JSON, Liste, git_baeume keine Liste) vor der Generation, die den "
          "Baum kennt – sie gilt weiter, die Vorlage bleibt unberührt", zr2.stdout[-400:] + r4.stdout[-1200:])
    shutil.rmtree(heim, ignore_errors=True)

    # K2 zu 0.2: Befehlskürzel – ändert ein anderes Programm die .desktop-Datei bei jedem Versuch, hält der Schritt
    # «Kürzel» nach drei Versuchen an (rc 1, Status «fehler», nichts ersetzt) und setzt ungestört fort; der Rückweg hält
    # ebenso an (rc 1, keine Meldung «zurück auf 1.0») und setzt beim nächsten --zurueck fort
    stoeren_text = ("import os\nalt = u._ersetze_atomar\nzaehler = [0]\n"
                    "def immer(p, a, n):\n    if p.endswith(ZIEL):\n        zaehler[0] += 1\n"
                    "        open(p, 'a').write('# fremd %d\\n' % zaehler[0])\n    return alt(p, a, n)\n"
                    "u._ersetze_atomar = immer\n")
    heim, sich = baum("kde")
    nl_vorher = lies(heim, NL)
    tk = werkzeug_umzug(heim, "KDE", "ZIEL = %r\n" % ("/" + os.path.basename(NL)) + stoeren_text +
                        "rc = u.umziehen()\n_o, p = u.aktuelle_generation()\n"
                        "print(json.dumps([rc, zaehler[0], p['schritte']['kuerzel']['status']]))\n")
    rk = json.loads(tk.stdout.strip().splitlines()[-1]) if tk.returncode == 0 and tk.stdout.strip() else []
    vorher_k = lies(heim, NL)
    r = lauf(heim, "KDE")
    check(len(rk) == 3 and rk == [1, 3, "fehler"] and "mehrfach geändert" in tk.stdout and "dms" in vorher_k
          and r.returncode == 0 and "alpe-dienst" in lies(heim, NL) and "# fremd 3\n" in lies(heim, NL),
          "K2 zu 0.2: Befehlskürzel – nach drei gestörten Versuchen angehalten (rc 1, «fehler»), ungestört fortgesetzt",
          tk.stdout[-800:] + tk.stderr[-800:] + r.stdout[-400:])
    tk = werkzeug_umzug(heim, "KDE", "ZIEL = %r\n" % ("/" + os.path.basename(NL)) + stoeren_text +
                        "rc = u.zuruecknehmen(False)\n_o, p = u.aktuelle_generation()\n"
                        "print(json.dumps([rc, p['schritte']['kuerzel']['status']]))\n")
    rk = json.loads(tk.stdout.strip().splitlines()[-1]) if tk.returncode == 0 and tk.stdout.strip() else []
    zr = lauf(heim, "KDE", "--zurueck")
    check(len(rk) == 2 and rk[0] == 1 and rk[1] != "zurueckgenommen" and "Rückweg angehalten" in tk.stdout
          and "Befehle zurück auf 1.0" not in tk.stdout and zr.returncode == 0 and "Befehle zurück auf 1.0" in zr.stdout
          and lies(heim, NL).startswith(nl_vorher),
          "K2 zu 0.2: Befehlskürzel im Rückweg – immer gestört: angehalten (rc 1), keine Meldung; das nächste --zurueck "
          "setzt fort", tk.stdout[-800:] + tk.stderr[-800:] + zr.stdout[-400:])
    shutil.rmtree(heim, ignore_errors=True)

    # K3 zu 0.2: ein RuntimeError im Rückweg (Schutzliste, Git-Baum von 1.0) endet wie im Hinweg – rc 1, Schritt bleibt,
    # kein Traceback; ein weiteres --zurueck setzt fort
    heim, sich = baum("hyprland")
    lauf(heim, "Hyprland")
    tk = werkzeug_umzug(heim, "Hyprland", "def nein(*a, **k):\n    raise RuntimeError('Testfall: Schutzliste')\n"
                        "u._ersetze_bytes = nein\nrc = u.zuruecknehmen(False)\n_o, p = u.aktuelle_generation()\n"
                        "print(json.dumps([rc, p.get('status')]))\n")
    rk = json.loads(tk.stdout.strip().splitlines()[-1]) if tk.returncode == 0 and tk.stdout.strip() else []
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(len(rk) == 2 and rk[0] == 1 and rk[1] != "zurueckgenommen" and "Traceback" not in tk.stderr
          and "Rückweg angehalten – Testfall: Schutzliste – Ursache beheben" in tk.stdout and zr.returncode == 0,
          "K3 zu 0.2: RuntimeError im Rückweg → rc 1, angehalten, fortsetzbar (wie im Hinweg)",
          tk.stdout[-800:] + tk.stderr[-800:] + zr.stdout[-300:])
    shutil.rmtree(heim, ignore_errors=True)

    # K5 zu 0.2: (a) ein Ordner-Verweis unterhalb eines Basisordners, der selbst ein Verweis ist, hält weiter an;
    # (b) XDG_CONFIG_HOME an einem anderen Ort in HOME (als Verweis) ist der Basisordner – genannt, hält nichts an
    heim, sich = wp_baum("nur_alt")
    os.rename(os.path.join(heim, ".config"), os.path.join(heim, "dotfiles-config"))
    baeume.verweis(heim, ".config", "dotfiles-config")
    os.rename(os.path.join(heim, "dotfiles-config/wireplumber"), os.path.join(heim, "dotfiles-wp-ordner"))
    baeume.verweis(heim, "dotfiles-config/wireplumber", "../dotfiles-wp-ordner")
    r = lauf(heim, "KDE")
    check(r.returncode == 4 and "~/.config/wireplumber ist ein Verweis" in r.stdout and wp_da(heim) == [WA],
          "K5 zu 0.2 (a): ~/.config ist ein Verweis (Basisordner), ~/.config/wireplumber darunter auch – Schritt 4 wartet, "
          "nichts umbenannt", r.stdout[-800:])
    shutil.rmtree(heim, ignore_errors=True)
    heim, sich = baum("hyprland")
    os.rename(os.path.join(heim, ".config"), os.path.join(heim, "dotfiles-konf"))
    baeume.verweis(heim, ".konf", "dotfiles-konf")
    xdg = {"XDG_CONFIG_HOME": os.path.join(heim, ".konf")}
    pr = lauf(heim, "Hyprland", "--check", extra=xdg)
    r = lauf(heim, "Hyprland", extra=xdg)
    check(pr.returncode == 0 and "Basisordner als Verweis: ~/.konf" in pr.stdout and "hält an" not in pr.stdout
          and r.returncode == 0 and os.path.isfile(os.path.join(heim, "dotfiles-konf/alpe/settings.json")),
          "K5 zu 0.2 (b): XDG_CONFIG_HOME=~/.konf (ein Verweis) ist der Basisordner – Schritt 1 nennt ihn, der Umzug läuft "
          "durch und schreibt durch ihn", pr.stdout[-1200:] + r.stdout[-600:])
    shutil.rmtree(heim, ignore_errors=True)

    # Nr. 155 (7): ein XDG-Ordner ausserhalb von HOME (hier XDG_STATE_HOME neben dem Temp-HOME) – der Probelauf nennt den
    # Halt, der volle Umzug hält in Schritt 1 an (rc 1) und ändert nichts, auch kein Protokoll; «--nur-dateien» bleibt
    for name7 in ("XDG_STATE_HOME", "XDG_CONFIG_HOME"):
        heim, sich = baum("kde")
        aussen = heim + "-aussen"
        shutil.copytree(os.path.join(heim, ".local/state" if name7 == "XDG_STATE_HOME" else ".config"), aussen,
                        symlinks=True)
        xdg = {name7: aussen}
        st0 = baeume.stand(heim)
        st0a = baeume.stand(aussen)
        pr = lauf(heim, "KDE", "--check", extra=xdg)
        r = lauf(heim, "KDE", extra=xdg)
        st1 = baeume.stand(heim)
        st1a = baeume.stand(aussen)
        # vor «--nur-dateien» (das legt zu Recht ein Protokoll an): der volle Umzug hat keines geschrieben
        ohne_protokoll = not os.path.lexists(os.path.join(aussen if name7 == "XDG_CONFIG_HOME" else os.path.join(heim, ".config"),
                                                         "alpe", "umzug-1.1", "protokoll.json"))
        nd = lauf(heim, "KDE", "--nur-dateien", extra=xdg)
        check(pr.returncode == 0 and ("hält an (Rückgabewert 1): %s=%s ausserhalb von HOME" % (name7, aussen)) in pr.stdout
              and r.returncode == 1 and "Schritt 1 – Prüfen: angehalten – %s=%s ausserhalb von HOME" % (name7, aussen) in r.stdout
              and "von Hand umziehen" in r.stdout and st1 == st0 and st1a == st0a and ohne_protokoll
              and nd.returncode == 0 and "Einstellungen übernommen" in nd.stdout,
              "Nr. 155 (7): %s ausserhalb von HOME – Probelauf nennt den Halt, der volle Umzug hält in Schritt 1 an (rc 1) "
              "und ändert nichts (HOME und der äussere Ordner gleich, kein Protokoll); --nur-dateien hält nicht an" % name7,
              pr.stdout[-1000:] + r.stdout[-600:] + nd.stdout[-400:] + str(r.returncode))
        shutil.rmtree(heim, ignore_errors=True)
        shutil.rmtree(aussen, ignore_errors=True)

    # Nachtlauf vom 11.12.2026, Teil 3 (A1): ein Basisordner, der aufgelöst in einer Sicherung liegt (~/.config als Verweis
    # in eine Sicherung, XDG_CONFIG_HOME auf eine Sicherung, ~/.local/state als Verweis auf «*.bak»). Vorher entstanden
    # Protokoll, Archiv und Sperre in der Sicherung (Schritte 1–3), erst Schritt 4 hielt an. Jetzt hält jeder Weg, der
    # schreiben würde, vor der ersten Änderung an (Rückgabewert 1), der Probelauf nennt es; der ganze Baum samt Sicherungen
    # bleibt gleich (Inhalt, Inode, Zeit, Rechte – Punkt 2.2)
    SICH_A1 = ".dms-backups/2026-01-01_00-00-00"
    for fall_a1 in ("config-verweis", "xdg-config", "state-verweis", "rueckweg", "config-aussen"):
        heim, sich = baum("kde")
        extra_a1 = None
        # Auflage C1 der Prüfung zu A1: die Sicherung liegt ausserhalb von HOME (Ordner neben dem Temp-HOME, im Temp-Ordner)
        aussen_a1 = heim + "-aussen" if fall_a1 == "config-aussen" else None
        if fall_a1 == "rueckweg":                            # erst ein ganzer Umzug, dann ~/.config in die Sicherung
            vor_a1 = lauf(heim, "KDE")
            if vor_a1.returncode != 0:
                check(False, "A1 (rueckweg): der Umzug vorher endete mit 0", vor_a1.stdout[-600:])
        if fall_a1 in ("config-verweis", "rueckweg"):
            os.makedirs(os.path.join(heim, SICH_A1), exist_ok=True)
            os.rename(os.path.join(heim, ".config"), os.path.join(heim, SICH_A1, "config"))
            baeume.verweis(heim, ".config", os.path.join(SICH_A1, "config"))
            erwartet_a1 = "~/.config liegt in einer Sicherung (~/%s/config)" % SICH_A1
        elif fall_a1 == "xdg-config":
            os.rename(os.path.join(heim, ".config"), os.path.join(heim, ".konf.vor-phase-a"))
            extra_a1 = {"XDG_CONFIG_HOME": os.path.join(heim, ".konf.vor-phase-a")}
            erwartet_a1 = "~/.konf.vor-phase-a liegt in einer Sicherung (~/.konf.vor-phase-a)"
        elif fall_a1 == "config-aussen":
            heime.append(aussen_a1)
            ziel_a1 = os.path.join(aussen_a1, ".alpe-backups", "2026-01-01_00-00-00", "config")
            os.makedirs(os.path.dirname(ziel_a1))
            os.rename(os.path.join(heim, ".config"), ziel_a1)
            baeume.verweis(heim, ".config", ziel_a1)
            erwartet_a1 = "~/.config liegt in einer Sicherung (%s)" % os.path.realpath(ziel_a1)
        else:
            os.rename(os.path.join(heim, ".local/state"), os.path.join(heim, ".local/state.bak"))
            baeume.verweis(heim, ".local/state", "state.bak")
            erwartet_a1 = "~/.local/state liegt in einer Sicherung (~/.local/state.bak)"
        st0 = baeume.stand(heim)
        st0_aussen = baeume.stand(aussen_a1) if aussen_a1 else {}
        # nach einem fertigen Umzug: Rückweg (auch --check), aufraeumen --check und ein erneuter Umzug; davor zusätzlich
        # Probelauf und --nur-dateien (nach dem Umzug ist settings.json da, --nur-dateien hätte dann nichts zu tun)
        laeufe_a1 = ([(), ("--zurueck", "--check"), ("--zurueck",), ("aufraeumen", "--check")] if fall_a1 == "rueckweg"
                     else [("--check",), (), ("--nur-dateien",), ("--zurueck", "--check"), ("--zurueck",),
                           ("aufraeumen", "--check")])
        ergebnis_a1 = [(a, lauf(heim, "KDE", *a, extra=extra_a1)) for a in laeufe_a1]
        st1 = baeume.stand(heim)
        st1_aussen = baeume.stand(aussen_a1) if aussen_a1 else {}
        falsch_a1 = []
        if st1_aussen != st0_aussen:
            falsch_a1.append("Sicherung ausserhalb von HOME geändert: %s" % baeume.unterschiede(st0_aussen, st1_aussen)[:8])
        for a, r in ergebnis_a1:
            soll = 0 if a == ("--check",) else 1
            if r.returncode != soll or erwartet_a1 not in r.stdout or "Traceback" in r.stdout + r.stderr:
                falsch_a1.append("%s: rc %d – %s" % (" ".join(a) or "Umzug", r.returncode, r.stdout[-300:] + r.stderr[-200:]))
        aus_a1 = dict((a, r.stdout) for a, r in ergebnis_a1)
        check(not falsch_a1 and ("hält an (Rückgabewert 1): " + erwartet_a1 in aus_a1.get(("--check",), "")
                                 or fall_a1 == "rueckweg")
              and "Schritt 1 – Prüfen: angehalten – " + erwartet_a1 in aus_a1.get((), "")
              and baeume.unterschiede(st0, st1) == [],
              "A1 (%s): Basisordner in einer Sicherung – %s halten vor der ersten Änderung an (1); ganzer Baum samt "
              "Sicherungen unverändert" % (fall_a1, "Umzug, Rückweg (auch --check) und aufraeumen --check"
                                           if fall_a1 == "rueckweg" else "Probelauf nennt den Halt (0), Umzug, "
                                           "--nur-dateien, --zurueck (auch --check) und aufraeumen --check"),
              "\n".join(falsch_a1) + "\n" + "\n".join(baeume.unterschiede(st0, st1)[:20]))
        shutil.rmtree(heim, ignore_errors=True)
        if aussen_a1:
            shutil.rmtree(aussen_a1, ignore_errors=True)
    # Gegenstück: ~/.config als Verweis auf einen Ordner, der keine Sicherung ist, hält nichts an (K5 zu 0.2 (b) bleibt)
    heim, sich = baum("kde")
    os.rename(os.path.join(heim, ".config"), os.path.join(heim, "dotfiles-config"))
    baeume.verweis(heim, ".config", "dotfiles-config")
    r = lauf(heim, "KDE")
    check(r.returncode == 0 and "liegt in einer Sicherung" not in r.stdout,
          "A1: ~/.config als Verweis auf einen eigenen Ordner (keine Sicherung) – der Umzug läuft durch", r.stdout[-600:])
    shutil.rmtree(heim, ignore_errors=True)

    # R4 und Nachtrag: ~/.emacs.el wird umgestellt; jede Datei, die der Schritt umschreiben kann (einbindung_pfade),
    # liegt unverändert im Archiv – auch ~/.emacs.el, eine Unit unter systemd/user und eine matugen-Vorlage ausserhalb
    # von ~/.config/matugen (archiv_quellen nimmt dieselbe Auswahl wie der Schritt)
    heim, sich = baum_9b()
    baeume.datei(heim, ".emacs.el", "(load-theme 'dank-emacs t)\n")
    baeume.datei(heim, ".config/systemd/user/beispiel-nach.service", "[Unit]\nAfter=dms.service\n")
    baeume.datei(heim, "vorlagen/fremd.conf", "farbe = {{dank16.color1}}\n")
    baeume.datei(heim, ".config/matugen/config.toml", lies(heim, ".config/matugen/config.toml")
                 + "\n[templates.fremd]\ninput_path = \"~/vorlagen/fremd.conf\"\noutput_path = \"~/.cache/fremd.conf\"\n")
    neu4 = {".emacs.el": ("(load-theme 'dank-emacs t)\n", "(load-theme 'alpe-emacs t)\n"),
            ".config/systemd/user/beispiel-nach.service": ("[Unit]\nAfter=dms.service\n", "[Unit]\nAfter=alpe.service\n"),
            "vorlagen/fremd.conf": ("farbe = {{dank16.color1}}\n", "farbe = {{palette16.color1}}\n")}
    ta = werkzeug_code(heim, "print(json.dumps([sorted(u.rel(p) for e in u.EINBINDUNGEN for p in u.einbindung_pfade(e)),"
                             " [u.rel(p) for p in u.archiv_eintraege()]]))\n")
    ra = json.loads(ta.stdout.strip().splitlines()[-1]) if ta.returncode == 0 and ta.stdout.strip() else [[], []]
    st0 = baeume.stand(heim)
    r = lauf(heim, "KDE")
    try:
        with tarfile.open(os.path.join(heim, U, "sicherung.tar.gz"), "r:gz") as tar:
            im_tar = {m.name: tar.extractfile(m).read().decode() for m in tar.getmembers() if m.isfile()}
    except (OSError, tarfile.TarError):
        im_tar = {}
    fehlen4 = [p for p in ra[0] if p not in ra[1]]
    check(all(n in ra[0] for n in neu4) and not fehlen4 and r.returncode == 0
          and all(lies(heim, n) == v[1] and im_tar.get(n) == v[0] for n, v in neu4.items()),
          "F1.9b, R4: ~/.emacs.el wird umgestellt; jede Datei, die der Schritt umschreiben kann, liegt unverändert im "
          "Archiv (auch ~/.emacs.el, eine Unit unter systemd/user, eine matugen-Vorlage ausserhalb von ~/.config/matugen)",
          str(fehlen4) + ta.stderr[-400:] + r.stdout[-800:] + str({n: lies(heim, n) for n in neu4}))
    zr = lauf(heim, "KDE", "--zurueck")
    check(zr.returncode == 0 and all(lies(heim, n) == v[0] for n, v in neu4.items()) and nach_rueckweg(st0, heim) == [],
          "F1.9b, R4: Rückweg – ~/.emacs.el, die Unit und die Vorlage ausserhalb von ~/.config/matugen wie vorher",
          zr.stdout[-800:] + str(nach_rueckweg(st0, heim)))
    shutil.rmtree(heim, ignore_errors=True)

    # Abbruch an jeder Stelle (Baum mit allen Einbindungen), dann fortgesetzt bzw. zurückgenommen
    stellen9b = 0
    for n in range(1, 900):
        heim, sich = baum_9b()
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        try:
            status = juengstes(heim)["schritte"].get("einbindungen", {}).get("status")
        except (OSError, ValueError):
            status = None
        if not ein_plan(heim) or status == "fertig":
            shutil.rmtree(heim, ignore_errors=True)
            continue
        stellen9b += 1
        if n % 2:
            fort = lauf(heim, "KDE")
            ok = fort.returncode == 0 and lies(heim, ".local/share/fcitx5/themes/alpe/theme.conf") == "[Metadata]\nName=Alpe\n" \
                and "Theme=alpe" in lies(heim, ".config/fcitx5/conf/classicui.conf")
        else:
            fort = lauf(heim, "KDE", "--zurueck")
            ok = fort.returncode == 0 and nach_rueckweg(st0, heim) == [] \
                and not os.path.lexists(os.path.join(heim, ".local/share/fcitx5/themes/alpe"))
        check(ab.returncode == 99 and ok and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.9b: Abbruch an Stelle %d, dann %s – Sicherungen unverändert" % (n, "fortgesetzt" if n % 2 else "Rückweg"),
              ab.stdout[-300:] + fort.stdout[-400:])
        shutil.rmtree(heim, ignore_errors=True)
    check(stellen9b >= 30, "F1.9b: Abbruchstellen im Schritt «Einbindungen» (alle Einbindungen) erzwungen: %d" % stellen9b)

    # ==== F1.9c: eigene matugen-Konfigurationen unter matugen/dms/configs (0.8 Nr. 154 (10), B3 (a); Plan 7.6) ==========
    KA, KN = ".config/matugen/dms/configs", ".config/matugen/alpe/configs"
    KONF_EIGEN = ("[templates.eigen2]\ninput_path = \"~/vorlagen-dms/eigen2.conf\"\noutput_path = \"~/.cache/eigen2.conf\"\n"
                  "# Beispiel: {{dank16.color1}}\n")
    VORLAGE2 = "x = {{dank16term.color2}}\ny = {{ dank16.color5 }}\n"

    def baum_9c(art="kde", mit_vorhandener=False):
        heim, sich = baum(art)
        baeume.datei(heim, KA + "/eigen.toml", KONF_EIGEN)
        baeume.datei(heim, KA + "/notiz.txt", "keine Konfiguration (Testbaum)\n")
        baeume.datei(heim, "vorlagen-dms/eigen2.conf", VORLAGE2)
        if mit_vorhandener:
            baeume.datei(heim, KA + "/zwei.toml", "# von 1.0\n")
            baeume.datei(heim, KN + "/zwei.toml", "# schon von 1.1 (Testbaum)\n")
        return heim, sich

    for art, desktop in (("kde", "KDE"), ("hyprland", "Hyprland")):
        heim, sich = baum_9c(art, mit_vorhandener=True)
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        st_ka = baeume.stand(heim, [KA])
        pr = lauf(heim, desktop, "--check")
        gleich_probe = baeume.unterschiede(st0, baeume.stand(heim)) == []
        r = lauf(heim, desktop)
        with tarfile.open(os.path.join(heim, U, "sicherung.tar.gz"), "r:gz") as tar:
            im_archiv = {KA + "/eigen.toml", "vorlagen-dms/eigen2.conf"} <= set(tar.getnames())
        nach = {p: lies(heim, p) for p in (KN + "/eigen.toml", KN + "/zwei.toml", "vorlagen-dms/eigen2.conf",
                                           "vorlagen-dms/eigen2.conf.vor-alpe-1.1")}
        check(pr.returncode == 0 and gleich_probe
              and "matugen, ~/%s/eigen.toml: eigene Konfiguration von 1.0 als Kopie von ~/%s/eigen.toml angelegt" % (KN, KA)
              in pr.stdout and "matugen, ~/vorlagen-dms/eigen2.conf: «x = {{dank16term.color2}}» → «x = "
              "{{palette16term.color2}}»" in pr.stdout and "~/%s/zwei.toml gibt es schon – bleibt" % KN in pr.stdout
              and "notiz.txt" not in pr.stdout,
              "F1.9c (%s): Probelauf nennt die Kopie der eigenen Konfiguration, die umgeschriebene Vorlage und die schon "
              "vorhandene Datei von 1.1; ändert nichts" % art, pr.stdout[-2500:])
        check(r.returncode == 0 and im_archiv
              and nach[KN + "/eigen.toml"] == KONF_EIGEN.replace("{{dank16.", "{{palette16.")
              and nach[KN + "/zwei.toml"] == "# schon von 1.1 (Testbaum)\n"
              and nach["vorlagen-dms/eigen2.conf"] == "x = {{palette16term.color2}}\ny = {{ palette16.color5 }}\n"
              and nach["vorlagen-dms/eigen2.conf.vor-alpe-1.1"] == VORLAGE2
              and baeume.unterschiede(st_ka, baeume.stand(heim, [KA])) == []
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.9c (%s): Kopie nach matugen/alpe/configs mit palette16 (auch im Kommentar), die vorhandene Datei von "
              "1.1 bleibt, die genannte Vorlage umgeschrieben (*.vor-alpe-1.1), matugen/dms/configs unverändert, Quelle und "
              "Vorlage im Archiv; Sicherungen gleich" % art, r.stdout[-1500:] + str(nach))
        zr = lauf(heim, desktop, "--zurueck")
        check(zr.returncode == 0 and not os.path.lexists(os.path.join(heim, KN, "eigen.toml"))
              and lies(heim, KN + "/zwei.toml") == "# schon von 1.1 (Testbaum)\n"
              and lies(heim, "vorlagen-dms/eigen2.conf") == VORLAGE2 and nach_rueckweg(st0, heim) == []
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.9c (%s): Rückweg – Kopie weg, die Datei von 1.1 bleibt, Vorlage wieder mit dank16; Baum wie vorher" % art,
              zr.stdout[-800:] + str(nach_rueckweg(st0, heim)))
        shutil.rmtree(heim, ignore_errors=True)
    # ohne matugen/alpe/configs: der Umzug legt die Ordner an, der Rückweg entfernt sie wieder; eine nach dem Umzug
    # geänderte Kopie bleibt (genannt nicht nötig – sie gehört 1.1)
    heim, sich = baum_9c()
    st0 = baeume.stand(heim)
    lauf(heim, "KDE")
    da = os.path.isdir(os.path.join(heim, KN))
    zr = lauf(heim, "KDE", "--zurueck")
    check(da and zr.returncode == 0 and not os.path.lexists(os.path.join(heim, ".config/matugen/alpe"))
          and nach_rueckweg(st0, heim) == [],
          "F1.9c: matugen/alpe/configs neu angelegt und nach dem Rückweg wieder weg; Baum wie vorher",
          zr.stdout[-600:] + str(nach_rueckweg(st0, heim)))
    heim, sich = baum_9c()
    lauf(heim, "KDE")
    baeume.datei(heim, KN + "/eigen.toml", "# nach dem Umzug in 1.1 geändert\n")
    zr = lauf(heim, "KDE", "--zurueck")
    check(zr.returncode == 0 and lies(heim, KN + "/eigen.toml") == "# nach dem Umzug in 1.1 geändert\n"
          and lies(heim, "vorlagen-dms/eigen2.conf") == VORLAGE2
          and "~/%s/eigen.toml nach dem Umzug geändert – bleibt" % KN in zr.stdout and "von Alpe 1.1 geschrieben" not in zr.stdout,
          "F1.9c: eine nach dem Umzug geänderte Kopie bleibt im Rückweg und wird so genannt (C4); die Vorlage kommt "
          "trotzdem zurück", zr.stdout[-600:])
    # C2 zu F1.9c: matugen liegt unter XDG_CONFIG_HOME – mit XDG_CONFIG_HOME=~/.konf kommen config.toml, die
    # Konfigurationen unter dms/configs und ihre Vorlagen von dort; die Kopie entsteht unter ~/.konf/matugen/alpe/configs
    heim, sich = baum("hyprland")
    os.rename(os.path.join(heim, ".config"), os.path.join(heim, "dotfiles-konf"))
    baeume.verweis(heim, ".konf", "dotfiles-konf")
    baeume.datei(heim, "dotfiles-konf/matugen/dms/configs/eigen.toml", KONF_EIGEN)
    baeume.datei(heim, "vorlagen-dms/eigen2.conf", VORLAGE2)
    xdg = {"XDG_CONFIG_HOME": os.path.join(heim, ".konf")}
    st0 = baeume.stand(heim)
    pr = lauf(heim, "Hyprland", "--check", extra=xdg)
    r = lauf(heim, "Hyprland", extra=xdg)
    kopie = lies(heim, "dotfiles-konf/matugen/alpe/configs/eigen.toml")
    vorlage_neu = lies(heim, "vorlagen-dms/eigen2.conf")
    eigene_neu = lies(heim, "dotfiles-konf/matugen/templates/eigene.conf")
    zr = lauf(heim, "Hyprland", "--zurueck", extra=xdg)
    check(pr.returncode == 0 and "matugen, ~/.konf/matugen/alpe/configs/eigen.toml: eigene Konfiguration" in pr.stdout
          and r.returncode == 0 and kopie == KONF_EIGEN.replace("{{dank16.", "{{palette16.")
          and "palette16term" in (vorlage_neu or "") and eigene_neu is not None
          and zr.returncode == 0 and not os.path.lexists(os.path.join(heim, "dotfiles-konf/matugen/alpe"))
          and lies(heim, "vorlagen-dms/eigen2.conf") == VORLAGE2,
          "C2 zu F1.9c: XDG_CONFIG_HOME=~/.konf – config.toml, dms/configs und ihre Vorlagen von dort, die Kopie unter "
          "~/.konf/matugen/alpe/configs; der Rückweg nimmt alles zurück", pr.stdout[-1500:] + r.stdout[-800:])
    shutil.rmtree(heim, ignore_errors=True)
    # Nr. 155 (8): alle «.config/»-Muster von EINBINDUNGEN relativ zu XDG_CONFIG_HOME (hier ~/.konf, ein echter Ordner):
    # kitty, GTK und Ghostty unter ~/.konf werden umgestellt, die neuen Ausgabedateien entstehen dort; eine gleichnamige
    # Datei unter ~/.config (nicht gelesen) bleibt; ~/.emacs.el (festes HOME) wird weiter umgestellt; der Rückweg nimmt
    # alles zurück
    heim, sich = baum("hyprland")
    os.rename(os.path.join(heim, ".config"), os.path.join(heim, ".konf"))
    baeume.datei(heim, ".config/kitty/kitty.conf", "include dank-theme.conf\n")
    baeume.datei(heim, ".emacs.el", "(load-theme 'dank-emacs t)\n")
    xdg = {"XDG_CONFIG_HOME": os.path.join(heim, ".konf")}
    vorher8 = {n: lies(heim, n) for n in (".konf/kitty/kitty.conf", ".konf/gtk-3.0/gtk.css", ".konf/ghostty/config",
                                          ".emacs.el", ".config/kitty/kitty.conf")}
    pr = lauf(heim, "Hyprland", "--check", extra=xdg)
    r = lauf(heim, "Hyprland", extra=xdg)
    nach8 = {n: lies(heim, n) for n in vorher8}
    neu8 = [n for n in (".konf/kitty/alpe-theme.conf", ".konf/kitty/alpe-tabs.conf", ".konf/ghostty/themes/alpecolors")
            if os.path.isfile(os.path.join(heim, n))]
    zr = lauf(heim, "Hyprland", "--zurueck", extra=xdg)
    zurueck8 = {n: lies(heim, n) for n in vorher8}
    check(pr.returncode == 0 and "kitty, ~/.konf/kitty/kitty.conf" in pr.stdout and r.returncode == 0
          and "alpe-theme.conf" in (nach8[".konf/kitty/kitty.conf"] or "") and "dank-theme.conf" not in nach8[".konf/kitty/kitty.conf"]
          and "alpe-colors.css" in (nach8[".konf/gtk-3.0/gtk.css"] or "")
          and "alpecolors" in (nach8[".konf/ghostty/config"] or "") and len(neu8) == 3
          and nach8[".emacs.el"] == "(load-theme 'alpe-emacs t)\n"
          and nach8[".config/kitty/kitty.conf"] == vorher8[".config/kitty/kitty.conf"]
          and zr.returncode == 0 and zurueck8 == vorher8
          # K4 des Prüfers zu 0.2: auch die neuen Ausgabedateien unter ~/.konf sind nach dem Rückweg weg
          and not any(os.path.lexists(os.path.join(heim, n)) for n in neu8),
          "Nr. 155 (8): XDG_CONFIG_HOME=~/.konf – kitty, GTK und Ghostty dort umgestellt, neue Ausgabedateien dort, "
          "~/.config/kitty/kitty.conf bleibt, ~/.emacs.el (festes HOME) umgestellt, der Rückweg nimmt alles zurück (auch "
          "die neuen Ausgabedateien)",
          pr.stdout[-1500:] + r.stdout[-800:] + zr.stdout[-600:] + str(nach8) + str(neu8) + str(zurueck8))
    shutil.rmtree(heim, ignore_errors=True)
    # Nr. 154 (10): eine Konfiguration unter dms/configs, die eine Vorlage in ~/dux-shell nennt – die Kopie entsteht, die
    # Vorlage im Baum von 1.0 wird nur genannt
    heim, sich = baum_9c()
    baeume.datei(heim, "dux-shell/quickshell/matugen/aus-dms.conf", "farbe = {{dank16.color6}}\n")
    baeume.datei(heim, KA + "/aus10.toml", "[templates.aus10]\ninput_path = \"~/dux-shell/quickshell/matugen/aus-dms.conf\"\n")
    st_g = baeume.stand(heim, ["dux-shell"])
    r = lauf(heim, "KDE")
    check(r.returncode == 0 and os.path.isfile(os.path.join(heim, KN, "aus10.toml"))
          and "~/dux-shell/quickshell/matugen/aus-dms.conf liegt in einem Git-Arbeitsbaum von 1.0" in r.stdout
          and baeume.unterschiede(st_g, baeume.stand(heim, ["dux-shell"])) == [],
          "F1.9c, Nr. 154 (10): Vorlage einer Konfiguration aus dms/configs in ~/dux-shell – nur genannt, der Baum bleibt",
          r.stdout[-1200:])

    # Punkt 2.2: Abbruch an jeder Stelle des Schritts mit den Konfigurationen, dann fortgesetzt bzw. zurückgenommen
    stellen9c = 0
    for n in range(1, 900):
        heim, sich = baum_9c()
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        try:
            status = juengstes(heim)["schritte"].get("einbindungen", {}).get("status")
        except (OSError, ValueError):
            status = None
        if not ein_plan(heim) or status == "fertig":
            shutil.rmtree(heim, ignore_errors=True)
            continue
        stellen9c += 1
        if n % 2:
            fort = lauf(heim, "KDE")
            ok = fort.returncode == 0 and lies(heim, KN + "/eigen.toml") == KONF_EIGEN.replace("{{dank16.", "{{palette16.") \
                and "palette16term" in lies(heim, "vorlagen-dms/eigen2.conf")
        else:
            fort = lauf(heim, "KDE", "--zurueck")
            ok = fort.returncode == 0 and nach_rueckweg(st0, heim) == [] \
                and not os.path.lexists(os.path.join(heim, ".config/matugen/alpe"))
        reste = [x for o in (KN, "vorlagen-dms") if os.path.isdir(os.path.join(heim, o))
                 for x in os.listdir(os.path.join(heim, o)) if x.endswith(".neu")]
        check(ab.returncode == 99 and ok and not reste and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.9c: Abbruch an Stelle %d, dann %s – keine Temp-Reste, Sicherungen unverändert"
              % (n, "fortgesetzt" if n % 2 else "Rückweg"), ab.stdout[-300:] + fort.stdout[-400:] + str(reste))
        shutil.rmtree(heim, ignore_errors=True)
    check(stellen9c >= 25, "F1.9c: Abbruchstellen im Schritt «Einbindungen» (mit Konfigurationen) erzwungen: %d" % stellen9c)
    g.keine_fremden_aufrufe(__file__)
    g.keine_falle(__file__)
finally:
    g.aufraeumen()

g.schluss()
