#!/usr/bin/env python3
"""Alpe: Umzug 1.0 → 1.1 (F1; Plan 7, 7.9, 7.10, 0.8 Nr. 152) – Schritt «Hyprland» (F1.8a, F1.8b; Plan 7.4; Nr. 2, 44,
57, 68, 75, 148 (5), 150 (8), 152 (10)). Teil von tests/test_umzug_*.py (vorher eine Datei tests/test_umzug.py; Gerüst
und gemeinsame Helfer in tests/umzug_gemeinsam.py).

    bash tools/test.sh                      (gibt dem Test ein eigenes Temp-HOME und eine eigene Temp-Wurzel)
    env HOME="$(mktemp -d)" python3 tests/test_umzug_hyprland.py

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

    # ==== F1.8a: Hyprland, Aufbau (Plan 7.4 Schritte 1–4; Nr. 2, 57, 148 (5), 150 (8), 152 (10); Auftrag 1.4) ==========
    def hypr_plan(heim):
        try:
            return juengstes(heim).get("schritte", {}).get("hyprland", {}).get("plan") or {}
        except (OSError, ValueError):
            return {}

    BL_ALT = ".config/hypr/dms/binds.lua"

    def bl_neu(heim):
        """binds.lua von 1.0 nach der Tabelle 7.4 (F1.8b): so steht sie als Kopie in hypr/alpe/."""
        return lies(heim, BL_ALT).replace("dms ipc call dankdash wallpaper", "alpe-dienst ipc call dash toggle wallpaper") \
            .replace("dms ipc", "alpe-dienst ipc")
    SPERRZEILE = 'hl.bind("SUPER + L", hl.dsp.exec_cmd("dms ipc call lock lock"))'
    # die Zeilen-Ebene: Verweise, Umlenkung, Start von 1.0; Kommentare bleiben
    tz = werkzeug_code(baum("kde")[0], "for z, l in %r:\n    print(json.dumps(u.hypr_zeile_neu(z, l), ensure_ascii=False))\n" % [
        ('require("dms.binds")', True), ("require 'dms.colors'", True), ('dofile(os.getenv("HOME") .. "/.config/hypr/dms/x.lua")', True),
        ("source = ~/.config/hypr/dms/binds.conf", False), ("source = ~/.config/hypr/alpe.conf", False),
        ("exec-once = dms run", False), ("exec-once = /usr/bin/dms run --session", False), ('\thl.exec_cmd("dms run")', True),
        ("# exec-once = dms run", False), ("-- require(\"dms.x\")", True), ("exec-once = waybar", False),
        ('require("dmsx.y")', True), ("source = ~/.config/hypr/dms-alt/a.conf", False)])
    tze = [json.loads(z) for z in tz.stdout.splitlines()] if tz.returncode == 0 else []
    check([e[0] for e in tze] == [
        'require("alpe.binds")', "require 'alpe.colors'", 'dofile(os.getenv("HOME") .. "/.config/hypr/alpe/x.lua")',
        "source = ~/.config/hypr/alpe/binds.conf", "# alpe-umzug 1.1: source = ~/.config/hypr/alpe.conf",
        "# alpe-umzug 1.1: exec-once = dms run", "# alpe-umzug 1.1: exec-once = /usr/bin/dms run --session",
        '\t-- alpe-umzug 1.1: hl.exec_cmd("dms run")', "# exec-once = dms run", "-- require(\"dms.x\")", "exec-once = waybar",
        'require("dmsx.y")', "source = ~/.config/hypr/dms-alt/a.conf"],
          "F1.8a: Zeilen – require/dofile/source auf hypr/alpe/, Umlenkung alpe.conf, «exec-once … dms run» und die "
          "Startzeile, die 1.0 ohne systemd in hl.on(\"hyprland.start\", …) schreibt (N1), auskommentiert (mit Einzug); "
          "Kommentare und fremde Namen bleiben", tz.stdout + tz.stderr)
    # N1/N4: ohne systemd-Start von 1.0 wird die Startzeile zu «alpe start»; N2: ein Verweis ohne Ziel in hypr/alpe/ bleibt
    tz2 = werkzeug_code(baum("kde")[0], "print(json.dumps([u.hypr_zeile_neu('\\thl.exec_cmd(\"/usr/bin/dms run\")', True, None, "
                        "False), u.hypr_zeile_neu('exec-once = dms run', False, None, False), "
                        "u.hypr_zeile_neu('require(\"dms.fehlt\")', True, lambda r: False), "
                        "u.hypr_zeile_neu('source = ~/.config/hypr/dms/da.conf', False, lambda r: r == 'da.conf')], "
                        "ensure_ascii=False))\n")
    tze2 = json.loads(tz2.stdout) if tz2.returncode == 0 else []
    check(len(tze2) == 4 and tze2[0][0] == '\thl.exec_cmd("alpe start")' and tze2[1][0] == "exec-once = alpe start"
          and "ohne systemd" in tze2[0][1] and tze2[2][0] == 'require("dms.fehlt")' and "fehlt in hypr/alpe/" in tze2[2][1]
          and tze2[3][0] == "source = ~/.config/hypr/alpe/da.conf",
          "F1.8a, N1/N2/N4: ohne systemd-Start → «alpe start»; Verweis nur umgeschrieben, wenn das Ziel in hypr/alpe/ "
          "da ist, sonst genannt", tz2.stdout + tz2.stderr)

    # Hinweg, Probelauf, Sicherungen, Rückweg (Hyprland-Baum; dazu source-Zeile der Umlenkung und ein exec-once)
    # der Startblock, den 1.0 ohne systemd in hyprland.lua schreibt (hyprland_lua.go, transformHyprlandLuaForNonSystemd),
    # gekürzt: von den fünf hl.env-Zeilen steht eine (für die Erkennung ohne Folge)
    # Teil 1 (Nachtlauf vom 07.12.2026): STARTBLOCK und hypr_baum stehen im Wortlaut in tests/umzug_gemeinsam.py

    heim, sich = hypr_baum()
    st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
    lua_vorher, conf_vorher = lies(heim, ".config/hypr/hyprland.lua"), lies(heim, ".config/hypr/hyprland.conf")
    pr = lauf(heim, "Hyprland", "--check")
    gleich_probe = baeume.unterschiede(st0, baeume.stand(heim)) == []
    r = lauf(heim, "Hyprland")
    hp = hypr_plan(heim)
    st1 = baeume.stand(heim)
    check(pr.returncode == 0 and gleich_probe and "~/.config/hypr/dms/binds.lua → ~/.config/hypr/alpe/binds.lua" in pr.stdout
          and "«require(\"dms.colors\")» → «require(\"alpe.colors\")»" in pr.stdout
          and "älteste hyprland.lua vor Alpe: ~/.config/hypr/.dms-backups/2026-09-01_08-00-00/hyprland.lua" in pr.stdout
          and "Umlenkung wird entfernt" in pr.stdout
          and "Hinweis: ~/.config/hypr/hyprland.lua: Start der Shell von 1.0 auskommentiert" in pr.stdout,
          "F1.8a: Probelauf nennt Kopien, umgeschriebene Verweise, die Umlenkung und die älteste hyprland.lua; ändert "
          "nichts (auch keine Zeiten)", pr.stdout[-1500:])
    check(r.returncode == 0 and juengstes(heim)["schritte"].get("hyprland", {}).get("status") == "fertig"
          and lies(heim, ".config/hypr/alpe/binds.lua") == bl_neu(heim)
          and lies(heim, ".config/hypr/alpe/profiles/buero.lua") == "-- Profil (Testbaum)\nrequire(\"alpe.outputs\")\n"
          and not os.path.lexists(os.path.join(heim, ".config/hypr/alpe/binds-user.lua.vor-umzug"))
          and 'require("alpe.binds")' in lies(heim, ".config/hypr/hyprland.lua") and "dms." not in lies(heim, ".config/hypr/hyprland.lua")
          and '\t-- alpe-umzug 1.1: hl.exec_cmd("dms run")\n' in lies(heim, ".config/hypr/hyprland.lua")
          and "Hinweis: ~/.config/hypr/hyprland.lua: Start der Shell von 1.0 auskommentiert" in r.stdout
          and lies(heim, ".config/hypr/hyprland.lua.vor-alpe-1.1") == lua_vorher
          and lies(heim, ".config/hypr/hyprland.conf") == "# alpe-umzug 1.1: source = ~/.config/hypr/alpe.conf\n"
              "source = ~/.config/hypr/alpe/extra.conf\n# alpe-umzug 1.1: exec-once = dms run\n"
          and not os.path.lexists(os.path.join(heim, ".config/hypr/alpe.conf"))
          and hp.get("aelteste") == ".config/hypr/.dms-backups/2026-09-01_08-00-00/hyprland.lua"
          and lies(heim, BL_ALT).splitlines()[0] == SPERRZEILE
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == []
          and umzug_unterschiede(st0, st1, heim) == [],
          "F1.8a: hypr/dms/ → hypr/alpe/ (auch Unterordner, ohne die *.vor-umzug darin), Verweise in hyprland.lua/.conf "
          "umgeschrieben mit *.vor-alpe-1.1, Umlenkung und exec-once auskommentiert, alpe.conf weg (im Archiv), älteste "
          "hyprland.lua im Protokoll; hypr/dms/ bleibt; .dms-backups und *.vor-alpe unverändert (Auftrag 1.4)",
          r.stdout[-1500:] + str(umzug_unterschiede(st0, st1, heim)) + str(baeume.unterschiede(st_sich, baeume.stand(heim, sich))))
    zweiter = lauf(heim, "Hyprland")
    check(zweiter.returncode == 0 and baeume.unterschiede(st1, baeume.stand(heim)) == [],
          "F1.8a: ein zweiter Lauf ändert nichts", zweiter.stdout[-600:] + str(baeume.unterschiede(st1, baeume.stand(heim))))
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(zr.returncode == 0 and nach_rueckweg(st0, heim) == [] and lies(heim, ".config/hypr/hyprland.lua") == lua_vorher
          and lies(heim, ".config/hypr/hyprland.conf") == conf_vorher and lies(heim, BL_ALT).splitlines()[0] == SPERRZEILE
          and not os.path.lexists(os.path.join(heim, ".config/hypr/alpe"))
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
          "F1.8a: Rückweg – Verweise zurück, Kopien und hypr/alpe/ weg, alpe.conf aus dem Archiv; die Zeile mit dem "
          "Sperrbefehl in binds.lua genau die alte; Sicherungen unverändert (Auftrag 1.4)",
          zr.stdout[-1200:] + str(nach_rueckweg(st0, heim)))
    shutil.rmtree(heim, ignore_errors=True)

    # Kollisionen (7.4 Schritt 2): hypr/alpe/ gibt es schon (Alpe 1.1 lief einmal vor dem Umzug)
    heim, sich = hypr_baum()
    baeume.datei(heim, ".config/hypr/alpe/colors.lua", "-- Farben von 1.1\n")                     # erzeugt: 1.1 gewinnt
    baeume.datei(heim, ".config/hypr/alpe/binds-user.lua", "-- eigene von 1.1\n")                 # von Hand: 1.0 gewinnt
    baeume.datei(heim, ".config/hypr/alpe/extra.conf", lies(heim, ".config/hypr/dms/extra.conf"))   # gleich
    baeume.datei(heim, ".config/hypr/alpe/layout.lua.vor-umzug", "-- Sicherung (Testbaum)\n")    # fremde Sicherung
    st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich + [".config/hypr/alpe/layout.lua.vor-umzug"])
    r = lauf(heim, "Hyprland")
    hp = hypr_plan(heim)
    faelle = {e["ziel"].rsplit("/", 1)[1]: e["fall"] for e in hp.get("kopien", []) if "/alpe/" in e["ziel"] and "/profiles/" not in e["ziel"]}
    check(r.returncode == 0 and faelle.get("colors.lua") == "bleibt" and faelle.get("binds-user.lua") == "ersetzen"
          and faelle.get("extra.conf") == "gleich" and faelle.get("layout.lua") == "neu"
          and lies(heim, ".config/hypr/alpe/colors.lua") == "-- Farben von 1.1\n"
          and lies(heim, ".config/hypr/alpe/binds-user.lua")
          == lies(heim, ".config/hypr/dms/binds-user.lua").replace("dms screenshot", "alpe-dienst screenshot")   # F1.8b
          and lies(heim, ".config/hypr/alpe/binds-user.lua.vor-umzug") == "-- eigene von 1.1\n"
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich + [".config/hypr/alpe/layout.lua.vor-umzug"])) == []
          and umzug_unterschiede(st0, baeume.stand(heim), heim) == [],
          "F1.8a: Kollisionen – erzeugte Datei von 1.1 bleibt, von Hand gepflegte aus 1.0 gewinnt (1.1 als *.vor-umzug "
          "daneben), gleiche bleibt; eine bestehende *.vor-umzug wird nie überschrieben", r.stdout[-1200:] + str(faelle)
          + str(umzug_unterschiede(st0, baeume.stand(heim), heim)))
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(zr.returncode == 0 and lies(heim, ".config/hypr/alpe/binds-user.lua") == "-- eigene von 1.1\n"
          and lies(heim, ".config/hypr/alpe/colors.lua") == "-- Farben von 1.1\n" and nach_rueckweg(st0, heim) == [],
          "F1.8a: Rückweg – die ersetzte Datei von 1.1 kommt aus ihrer *.vor-umzug zurück (die bleibt), die übrigen "
          "bleiben", zr.stdout[-800:] + str(nach_rueckweg(st0, heim)))
    shutil.rmtree(heim, ignore_errors=True)

    # Auftrag 1.4, Punkt 2.2: Abbruch an jeder Stelle des Schritts, dann fortgesetzt; danach Rückweg; Sicherungen jedes Mal
    # unverändert, keine Temp-Reste
    stellen8, stellen8r = 0, 0
    for n in range(1, 500):
        heim, sich = hypr_baum()
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        ab = lauf(heim, "Hyprland", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        hp = hypr_plan(heim)
        try:
            status = juengstes(heim)["schritte"].get("hyprland", {}).get("status")
        except (OSError, ValueError):
            status = None
        if not hp or status == "fertig":
            shutil.rmtree(heim, ignore_errors=True)
            continue
        stellen8 += 1
        sich_ab = baeume.unterschiede(st_sich, baeume.stand(heim, sich))
        if n % 2:
            fort = lauf(heim, "Hyprland")
            reste = [x for o in (".config/hypr", ".config/hypr/alpe") if os.path.isdir(os.path.join(heim, o))
                     for x in os.listdir(os.path.join(heim, o)) if x.endswith(".neu")]
            check(ab.returncode == 99 and fort.returncode == 0 and sich_ab == []
                  and lies(heim, ".config/hypr/alpe/binds.lua") == bl_neu(heim) and not reste
                  and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
                  "F1.8a: Abbruch an Stelle %d, dann fortgesetzt – fertig, keine Temp-Reste, Sicherungen unverändert" % n,
                  ab.stdout[-300:] + fort.stdout[-300:] + str(sich_ab) + str(reste))
        else:
            stellen8r += 1
            zr = lauf(heim, "Hyprland", "--zurueck")
            check(ab.returncode == 99 and zr.returncode == 0 and sich_ab == [] and nach_rueckweg(st0, heim) == []
                  and lies(heim, BL_ALT).splitlines()[0] == SPERRZEILE
                  and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
                  "F1.8a: Abbruch an Stelle %d, dann Rückweg – Baum wie vorher, Sperrzeile alt, Sicherungen unverändert" % n,
                  ab.stdout[-300:] + zr.stdout[-300:] + str(nach_rueckweg(st0, heim)))
        shutil.rmtree(heim, ignore_errors=True)
    check(stellen8 >= 20 and stellen8r >= 10, "F1.8a: Abbruchstellen im Schritt «Hyprland» erzwungen: %d (davon %d mit "
          "Rückweg)" % (stellen8, stellen8r))
    stellen8z = 0
    for n in range(1, 500):
        heim, sich = hypr_baum()
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        lauf(heim, "Hyprland")
        ab = lauf(heim, "Hyprland", "--zurueck", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        stellen8z += 1
        fort = lauf(heim, "Hyprland", "--zurueck")
        check(ab.returncode == 99 and fort.returncode == 0 and nach_rueckweg(st0, heim) == []
              and lies(heim, BL_ALT).splitlines()[0] == SPERRZEILE
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.8a/Hyprland, Rückweg mit Abbruch an Stelle %d: fortgesetzt, Baum wie vorher, Sicherungen unverändert" % n,
              ab.stdout[-300:] + fort.stdout[-300:] + str(nach_rueckweg(st0, heim)))
        shutil.rmtree(heim, ignore_errors=True)
    check(stellen8z >= 20, "F1.8a: Abbruchstellen im Rückweg unter Hyprland erzwungen: %d" % stellen8z)

    # KDE: der Schritt tut nichts
    heim, sich = baum("kde")
    st0 = baeume.stand(heim)
    r = lauf(heim, "KDE")
    check(r.returncode == 0 and hypr_plan(heim) == {"system": "kde"}
          and not os.path.lexists(os.path.join(heim, ".config/hypr/alpe")),
          "F1.8a: unter KDE tut der Schritt «Hyprland» nichts", r.stdout[-400:])
    shutil.rmtree(heim, ignore_errors=True)

    # N4: 1.0 startete ohne systemd (kein wants-Verweis auf dms.service) → die Startzeile wird «alpe start», sonst
    # startete nach dem Umzug keine Shell
    heim, sich = hypr_baum()
    for o in os.listdir(os.path.join(heim, ".config/systemd/user")):
        if o.endswith(".wants") and os.path.lexists(os.path.join(heim, ".config/systemd/user", o, "dms.service")):
            os.remove(os.path.join(heim, ".config/systemd/user", o, "dms.service"))
    st0 = baeume.stand(heim)
    r = lauf(heim, "Hyprland")
    check(r.returncode == 0 and '\thl.exec_cmd("alpe start")\n' in lies(heim, ".config/hypr/hyprland.lua")
          and "exec-once = alpe start" in lies(heim, ".config/hypr/hyprland.conf")
          and "Start der Shell von 1.0 → «alpe start» (1.0 startete ohne systemd)" in r.stdout
          and "alpe systemd enable" not in r.stdout
          and "die Shell startet über «alpe start» in der Hyprland-Konfiguration" in r.stdout,
          "F1.8a, N4 und M1: ohne systemd-Start von 1.0 wird die Startzeile «alpe start» (sonst keine Shell nach dem "
          "Umzug); «Dienste» rät dann nicht zusätzlich zu «alpe systemd enable» (sonst zwei Shells)", r.stdout[-1500:])
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(zr.returncode == 0 and nach_rueckweg(st0, heim) == [], "F1.8a, N4: Rückweg danach – Baum wie vorher",
          zr.stdout[-600:] + str(nach_rueckweg(st0, heim)))
    shutil.rmtree(heim, ignore_errors=True)

    # N2: hypr/dms ist ein Verweis bzw. fehlt – nichts kopiert, Verweise auf hypr/dms/ bleiben und werden genannt
    for fall in ("verweis", "fehlt"):
        heim, sich = hypr_baum()
        alt = os.path.join(heim, ".config/hypr/dms")
        if fall == "verweis":
            os.rename(alt, os.path.join(heim, "dotfiles-hypr-dms"))
            os.symlink(os.path.join(heim, "dotfiles-hypr-dms"), alt)
        else:
            shutil.rmtree(alt)
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, [s for s in sich if os.path.lexists(os.path.join(heim, s))])
        r = lauf(heim, "Hyprland")
        lua = lies(heim, ".config/hypr/hyprland.lua")
        check(r.returncode == 0 and 'require("dms.binds")' in lua and 'require("alpe.' not in lua
              and not os.path.lexists(os.path.join(heim, ".config/hypr/alpe"))
              and "fehlt in hypr/alpe/" in r.stdout and (fall == "fehlt" or "ist ein Verweis (auf" in r.stdout),
              "F1.8a, N2: hypr/dms %s – keine Einbindung ohne Ziel, genannt" % ("als Verweis" if fall == "verweis" else "fehlt"),
              r.stdout[-1200:])
        zr = lauf(heim, "Hyprland", "--zurueck")
        check(zr.returncode == 0 and nach_rueckweg(st0, heim) == [],
              "F1.8a, N2 (%s): Rückweg – Baum wie vorher" % fall, zr.stdout[-600:] + str(nach_rueckweg(st0, heim)))
        shutil.rmtree(heim, ignore_errors=True)

    # N3 / B3 (b): hyprland.conf ist ein Verweis – nicht umgeschrieben, genannt; alpe.conf bleibt, weil sie dort
    # eingebunden ist
    heim, sich = hypr_baum()
    conf = os.path.join(heim, ".config/hypr/hyprland.conf")
    os.rename(conf, os.path.join(heim, "dotfiles-hyprland.conf"))
    os.symlink(os.path.join(heim, "dotfiles-hyprland.conf"), conf)
    conf_vorher = lies(heim, "dotfiles-hyprland.conf")
    st0 = baeume.stand(heim)
    r = lauf(heim, "Hyprland")
    check(r.returncode == 0 and lies(heim, "dotfiles-hyprland.conf") == conf_vorher and os.path.islink(conf)
          and os.path.isfile(os.path.join(heim, ".config/hypr/alpe.conf"))
          and "hyprland.conf ist ein Verweis (auf" in r.stdout and "alpe.conf bleibt: eine Datei, die nicht umgeschrieben wird" in r.stdout
          and not os.path.lexists(conf + ".vor-alpe-1.1"),
          "F1.8a, N3: eine Konfigurationsdatei als Verweis wird nicht umgeschrieben, sondern genannt; die Umlenkung, die "
          "sie einbindet, bleibt (keine Einbindung ohne Ziel)", r.stdout[-1200:])
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(zr.returncode == 0 and nach_rueckweg(st0, heim) == [], "F1.8a, N3: Rückweg – Baum wie vorher",
          zr.stdout[-600:] + str(nach_rueckweg(st0, heim)))
    shutil.rmtree(heim, ignore_errors=True)

    # N5: Bytes – CRLF, kein UTF-8; «ersetzen» und Umschreiben behalten Zeilenenden; Rückweg stellt die Bytes her
    heim, sich = hypr_baum()
    crlf = b'hl.bind("SUPER + P", hl.dsp.exec_cmd("grim"))\r\nrequire("dms.binds")\r\n'
    baeume.datei(heim, ".config/hypr/dms/binds-user.lua", crlf)
    baeume.datei(heim, ".config/hypr/dms/bild.bin", b"\xff\xfe\x00dms\x80hypr/dms/\n")
    baeume.datei(heim, ".config/hypr/alpe/binds-user.lua", b"-- von 1.1\r\n\xe4\r\n")     # kein UTF-8, CRLF
    baeume.datei(heim, ".config/hypr/hyprland.conf", b"source = ~/.config/hypr/dms/extra.conf\r\nexec-once = waybar\r\n")
    st0 = baeume.stand(heim)
    r = lauf(heim, "Hyprland")

    def roh(rel_pfad):
        with open(os.path.join(heim, rel_pfad), "rb") as handle:
            return handle.read()
    check(r.returncode == 0 and roh(".config/hypr/alpe/binds-user.lua") == crlf.replace(b'"dms.binds"', b'"alpe.binds"')
          and roh(".config/hypr/alpe/binds-user.lua.vor-umzug") == b"-- von 1.1\r\n\xe4\r\n"
          and roh(".config/hypr/alpe/bild.bin") == b"\xff\xfe\x00dms\x80hypr/dms/\n"
          and roh(".config/hypr/hyprland.conf") == b"source = ~/.config/hypr/alpe/extra.conf\r\nexec-once = waybar\r\n",
          "F1.8a, N5: Kopien und Ersetzungen Byte für Byte (CRLF bleibt, Nicht-UTF-8 unverändert kopiert)", r.stdout[-800:])
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(zr.returncode == 0 and roh(".config/hypr/alpe/binds-user.lua") == b"-- von 1.1\r\n\xe4\r\n"
          and roh(".config/hypr/hyprland.conf") == b"source = ~/.config/hypr/dms/extra.conf\r\nexec-once = waybar\r\n"
          and nach_rueckweg(st0, heim) == [],
          "F1.8a, N5: Rückweg stellt die Bytes her (auch die ersetzte Datei von 1.1)", zr.stdout[-600:] + str(nach_rueckweg(st0, heim)))
    shutil.rmtree(heim, ignore_errors=True)

    # N6: ein Unterordner in hypr/dms/ als Verweis wird genannt, nicht kopiert; ein Zielordner in hypr/alpe/ als Verweis
    # hält seit 0.8 Nr. 161 (2) schon in Schritt 1 an (vorher wartete Schritt 7, Nr. 153 (5)), ohne etwas zu schreiben
    heim, sich = hypr_baum()
    os.makedirs(os.path.join(heim, "fremd"))          # ein Ordner (ein gebrochener Verweis zählt als Datei-Verweis)
    os.symlink(os.path.join(heim, "fremd"), os.path.join(heim, ".config/hypr/dms/themen"))
    r = lauf(heim, "Hyprland")
    check(r.returncode == 0 and "Ordner-Verweis ~/.config/hypr/dms/themen: nicht kopiert" in r.stdout
          and not os.path.lexists(os.path.join(heim, ".config/hypr/alpe/themen")),
          "F1.8a, N6: Ordner-Verweis in hypr/dms/ genannt, nicht kopiert", r.stdout[-800:])
    shutil.rmtree(heim, ignore_errors=True)
    # 3.2 (0.8 Nr. 161 (2)): jede Verweisart der Liste, an der Schritt 7 wartete, hält jetzt vorab in Schritt 1 – vor
    # Sperre, Protokoll und Archiv, Rückgabewert 4, nichts geschrieben (Baum und Sicherungen gleich); der Probelauf nennt den
    # Halt (0, nichts geändert); unter KDE kein Halt (Schritt 7 gilt dort nicht Hyprland).
    def vorab_halt(heim, sich, wie, verweis):
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        pr = lauf(heim, "Hyprland", "--check")
        check(pr.returncode == 0 and "hält an (Rückgabewert 4)" in pr.stdout and verweis in pr.stdout
              and baeume.unterschiede(st0, baeume.stand(heim)) == [],
              "Nr. 161 (2), %s: der Probelauf nennt den Halt in Schritt 1, ändert nichts" % wie, [pr.returncode, pr.stdout[-800:]])
        r = lauf(heim, "Hyprland")
        check(r.returncode == 4 and "Schritt 1 – Prüfen: angehalten, nichts geschrieben" in r.stdout and verweis in r.stdout
              and "Schritt 7 «Hyprland» müsste dort schreiben" in r.stdout
              and baeume.unterschiede(st0, baeume.stand(heim)) == [] and not juengstes(heim).get("schritte")
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "Nr. 161 (2), %s: Halt in Schritt 1 mit 4 – kein Protokoll, Baum und Sicherungen unverändert" % wie,
              [r.returncode, r.stdout[-800:], baeume.unterschiede(st0, baeume.stand(heim))])

    heim, sich = hypr_baum()
    os.makedirs(os.path.join(heim, "anderswo"))
    os.makedirs(os.path.join(heim, ".config/hypr/alpe"))
    os.symlink(os.path.join(heim, "anderswo"), os.path.join(heim, ".config/hypr/alpe/profiles"))
    vorab_halt(heim, sich, "Zielordner in hypr/alpe/ als Verweis (F1.8a, N6)", "~/.config/hypr/alpe/profiles")
    check(os.listdir(os.path.join(heim, "anderswo")) == [] and hypr_plan(heim) == {},
          "F1.8a, N6: ein Zielordner in hypr/alpe/ als Verweis – nichts hindurch geschrieben, kein Plan von Schritt 7")
    shutil.rmtree(heim, ignore_errors=True)
    heim, sich = hypr_baum()
    os.makedirs(os.path.join(heim, "anderswo-alpe"))
    os.symlink(os.path.join(heim, "anderswo-alpe"), os.path.join(heim, ".config/hypr/alpe"))
    vorab_halt(heim, sich, "hypr/alpe selbst als Verweis", "~/.config/hypr/alpe")
    check(os.listdir(os.path.join(heim, "anderswo-alpe")) == [], "Nr. 161 (2): durch hypr/alpe als Verweis nichts geschrieben")
    r = lauf(heim, "KDE", "--check")
    check(r.returncode == 0 and "hält an (Rückgabewert 4)" not in r.stdout,
          "Nr. 161 (2): unter KDE (frisch, Schritt 7 gilt nicht Hyprland) hält hypr/alpe als Verweis nichts an", r.stdout[-600:])
    shutil.rmtree(heim, ignore_errors=True)
    # Prüfung zu 3.2 vom 13.12.2026, Befund 1: seit Nr. 161 (2) liest der Halt die Dateien unter ~/.config/hypr vor der
    # Sperre – eine unlesbare Datei hält in Schritt 1 mit 1 an (kein Traceback), der Probelauf nennt es, nichts geschrieben,
    # Sicherungen gleich; nach dem Beheben läuft der Umzug durch. Als root greift «chmod 000» nicht – dann ausgelassen.
    if os.geteuid() == 0:
        print("übersprungen: Lesefehler unter ~/.config/hypr – als root greift chmod 000 nicht")
    else:
        heim, sich = hypr_baum()
        gesperrt = os.path.join(heim, ".config/hypr/dms/zu.conf")
        baeume.datei(heim, ".config/hypr/dms/zu.conf", "# unlesbar\n")
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        os.chmod(gesperrt, 0)
        try:
            pr = lauf(heim, "Hyprland", "--check")
            r = lauf(heim, "Hyprland")
        finally:
            os.chmod(gesperrt, 0o644)
        check(pr.returncode == 0 and "hält an (Rückgabewert 1): " in pr.stdout and "zu.conf" in pr.stdout
              and "Traceback" not in pr.stdout + pr.stderr
              and r.returncode == 1 and "Schritt 1 – Prüfen: angehalten, nichts geschrieben – " in r.stdout
              and "zu.conf" in r.stdout and "Ursache beheben" in r.stdout and "Traceback" not in r.stdout + r.stderr
              and baeume.unterschiede(st0, baeume.stand(heim)) == []
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "Prüfung zu 3.2, Befund 1: eine unlesbare Datei unter ~/.config/hypr – Probelauf nennt den Halt (0), der Lauf "
              "hält in Schritt 1 mit 1 ohne Traceback, nichts geschrieben, Sicherungen gleich",
              [pr.returncode, r.returncode, pr.stdout[-500:], r.stdout[-500:], r.stderr[-500:]])
        r2 = lauf(heim, "Hyprland")
        check(r2.returncode == 0 and juengstes(heim).get("status") == "fertig",
              "Prüfung zu 3.2, Befund 1: nach dem Beheben läuft der Umzug durch", [r2.returncode, r2.stdout[-500:]])
        shutil.rmtree(heim, ignore_errors=True)
        # Prüfung zu 3.2N, Befund 2 (Teil 3.3 vom 13.12.2026): ~/.config/hypr selbst ein Verweis, dahinter eine unlesbare
        # Datei – der Halt las dort nichts (4); auch die Probe von Schritt 7 sagt 4 und nennt den Lesefehler nur als Hinweis
        # «danach: …», nicht als eigenen Halt mit 1
        heim, sich = hypr_baum()
        baeume.datei(heim, ".config/hypr/dms/zu.conf", "# unlesbar\n")
        h, z = os.path.join(heim, ".config/hypr"), os.path.join(heim, "dotfiles-hypr")
        os.rename(h, z)
        os.symlink(z, h)
        gesperrt = os.path.join(z, "dms/zu.conf")
        os.chmod(gesperrt, 0)
        try:
            pr = lauf(heim, "Hyprland", "--check")
            r = lauf(heim, "Hyprland")
        finally:
            os.chmod(gesperrt, 0o644)
        check(pr.returncode == 0 and "hält schon in Schritt 1 an (Rückgabewert 4)" in pr.stdout and "danach: " in pr.stdout
              and "hält an (Rückgabewert 1)" not in pr.stdout and r.returncode == 4 and "Traceback" not in pr.stdout + r.stdout,
              "Prüfung zu 3.2N, Befund 2: ~/.config/hypr als Verweis mit einer unlesbaren Datei dahinter – Probelauf und Lauf "
              "sagen Halt mit 4, der Lesefehler nur als Hinweis «danach»", [pr.returncode, r.returncode, pr.stdout[-700:]])
        shutil.rmtree(heim, ignore_errors=True)
        # Prüfung zu 3.2N, Befund 3: ein Lesefehler bei einer angefangenen Generation hält ohne «Schritt 1»
        def angefangen_hypr(heim):
            """Erzwungener Abbruch an der ersten Stelle nach Schritt 1 unter Hyprland (Generation angefangen, Schritt 7
            nicht fertig). → Stelle oder None."""
            for n in range(1, 200):
                h2, _s2 = hypr_baum()
                ab = lauf(h2, "Hyprland", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
                pr2 = juengstes(h2)
                sys2 = (((pr2.get("schritte") or {}).get("pruefen") or {}).get("daten") or {}).get("system")
                shutil.rmtree(h2, ignore_errors=True)
                if ab.returncode == 0:
                    return None
                if sys2 == "hyprland" and pr2.get("status") not in ("fertig", "zurueckgenommen"):
                    lauf(heim, "Hyprland", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
                    return n
            return None
        heim, sich = hypr_baum()
        k_lese = angefangen_hypr(heim)
        baeume.datei(heim, ".config/hypr/dms/zu.conf", "# unlesbar\n")
        gesperrt = os.path.join(heim, ".config/hypr/dms/zu.conf")
        prot0 = juengstes(heim)
        os.chmod(gesperrt, 0)
        try:
            r = lauf(heim, "Hyprland")
        finally:
            os.chmod(gesperrt, 0o644)
        check(k_lese is not None and r.returncode == 1 and "Umzug angehalten, nichts geschrieben: " in r.stdout
              and "Schritt 1 – Prüfen" not in r.stdout and "Ursache beheben" in r.stdout and juengstes(heim) == prot0
              and "Traceback" not in r.stdout + r.stderr,
              "Prüfung zu 3.2N, Befund 3: Lesefehler bei einer angefangenen Generation (Abbruch an Stelle %s) – Halt mit 1 "
              "ohne «Schritt 1», Protokoll unverändert" % k_lese, [r.returncode, r.stdout[-600:]])
        shutil.rmtree(heim, ignore_errors=True)

    # Nachtlauf vom 12.12.2026, Teil 3.1 (0.8 Nr. 160 (7), ersetzt Nr. 153 (5) für diesen Fall): unter Hyprland ist
    # ~/.config/hypr ein Verweis, Schritt 7 müsste dort schreiben – der Umzug hält schon in Schritt 1 vor jeder Änderung an
    # (wie bei ~/.config/alpe als Verweis, Rückgabewert 4), der Probelauf nennt es; nach dem Auflösen des Verweises läuft
    # er ganz durch; unter KDE hält ein solcher Verweis nichts an. Punkt 2.2: ganzer Baum und alle Sicherungen unverändert
    # (sha256, Inode, Änderungszeit) nach Probelauf und Halt; kein Rückweg nötig, weil nichts geschrieben wird.
    heim, sich = hypr_baum()
    hypr, ziel = os.path.join(heim, ".config/hypr"), os.path.join(heim, "dotfiles-hypr")
    os.rename(hypr, ziel)
    os.symlink(ziel, hypr)
    st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
    p = lauf(heim, "Hyprland", "--check")
    st_p = baeume.stand(heim)
    r = lauf(heim, "Hyprland")
    st_r = baeume.stand(heim)
    check(p.returncode == 0 and "hält an (Rückgabewert 4): ~/.config/hypr ist ein Verweis" in p.stdout
          and "Schritt 7 «Hyprland» müsste dort schreiben" in p.stdout and baeume.unterschiede(st0, st_p) == [],
          "Nr. 160 (7): Probelauf nennt den Halt in Schritt 1 (~/.config/hypr als Verweis) und ändert nichts (ganzer Baum "
          "samt Zeiten)", [p.returncode, p.stdout[-1200:], baeume.unterschiede(st0, st_p)])
    check(r.returncode == 4 and "Schritt 1 – Prüfen: angehalten, nichts geschrieben – ~/.config/hypr ist ein Verweis"
          in r.stdout and "Schritt 2" not in r.stdout and baeume.unterschiede(st0, st_r) == []
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == []
          and not os.path.lexists(os.path.join(heim, ".config/alpe/umzug-1.1/sperre"))
          and not (juengstes(heim) or {}).get("schritte"),
          "Nr. 160 (7): ~/.config/hypr als Verweis unter Hyprland – Halt in Schritt 1 vor jeder Änderung (Rückgabewert 4, "
          "kein Schritt 2, keine Generation, ganzer Baum und alle Sicherungen unverändert)",
          [r.returncode, r.stdout[-1200:], baeume.unterschiede(st0, st_r)])
    os.unlink(hypr)                                   # Ausweg aus der Meldung: den Verweis auflösen
    os.rename(ziel, hypr)
    r2 = lauf(heim, "Hyprland")
    prot2 = juengstes(heim) or {}
    check(r2.returncode == 0 and prot2.get("status") == "fertig"
          and (prot2.get("schritte", {}).get("hyprland") or {}).get("status") == "fertig"
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
          "Nr. 160 (7): nach dem Auflösen des Verweises läuft der Umzug ganz durch (Schritt 7 fertig), Sicherungen "
          "unverändert", [r2.returncode, r2.stdout[-1200:], prot2.get("status")])
    os.rename(hypr, ziel)                             # nach dem fertigen Umzug wird ~/.config/hypr ein Verweis
    os.symlink(ziel, hypr)
    r3 = lauf(heim, "Hyprland", "--check")
    check(r3.returncode != 4 and "müsste dort schreiben" not in r3.stdout and "Rückgabewert 4" not in r3.stdout,
          "Nr. 160 (7): ist Schritt 7 schon fertig, hält ~/.config/hypr als Verweis nichts an (dort wird nicht mehr "
          "geschrieben); auch die Probe von Schritt 7 kündigt keinen Halt an (Prüfung zu 3.2, Befund 2)",
          [r3.returncode, r3.stdout[-800:]])
    shutil.rmtree(heim, ignore_errors=True)

    # 3.1K (Code-Auflagen K1–K3 der Prüfung zu 3.1): angefangene Generationen. (K3) Schritte 1–6 fertig, Schritt 7 noch
    # nicht begonnen (seit 0.8 Nr. 161 (2) über einen erzwungenen Abbruch vor Schritt 7; ein frischer Lauf mit einem
    # Zielordner-Verweis hält ja schon in Schritt 1), danach wird ~/.config/hypr ein Verweis: Halt mit 4 ohne
    # «Schritt 1», Protokoll, Baum und Sicherungen unverändert. (K1) Schritt 7 mit Plan für Hyprland, nicht fertig
    # (erzwungener Abbruch mitten im Schritt), dann ~/.config/hypr als Verweis: der Plan schriebe hindurch – Halt mit 4.
    # (K2) Eine unter KDE begonnene Generation, unter Hyprland fortgesetzt: Schritt 7 gilt dort KDE – kein Halt.
    def hypr_zum_verweis(heim):
        h, z = os.path.join(heim, ".config/hypr"), os.path.join(heim, "dotfiles-hypr")
        os.rename(h, z)
        os.symlink(z, h)

    def halt_angefangen(heim, sich, name, sitzung="Hyprland", verweis="~/.config/hypr"):
        # name trägt die Vorsilbe selbst («3.1K, …», «A1 zu 3.1K …», «Nr. 161 (2), …»; Auflage c der Prüfung zu 3.1)
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        prot0 = juengstes(heim)
        r = lauf(heim, sitzung)
        check(r.returncode == 4 and ("Umzug angehalten, nichts geschrieben: %s ist ein Verweis" % verweis) in r.stdout
              and "Schritt 7 «Hyprland» müsste dort schreiben" in r.stdout and "Schritt 1 – Prüfen" not in r.stdout
              and baeume.unterschiede(st0, baeume.stand(heim)) == [] and juengstes(heim) == prot0
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "%s: %s wird ein Verweis – Halt mit 4 ohne «Schritt 1», Protokoll, Baum und Sicherungen unverändert"
              % (name, verweis), [r.returncode, r.stdout[-1000:], baeume.unterschiede(st0, baeume.stand(heim))])

    def vor_schritt7(heim):
        """Erzwungener Abbruch an der ersten Stelle, an der Schritt 6 fertig und Schritt 7 noch nicht begonnen ist (das ist
        zugleich die letzte vor Schritt 7; 0.8 Nr. 161 (2): «Schritt 7 wartet ohne Plan» entsteht durch einen frischen Lauf
        nicht mehr). → Stelle oder None."""
        for n in range(1, 500):
            h2, _s2 = hypr_baum()
            ab = lauf(h2, "Hyprland", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
            schritte = juengstes(h2).get("schritte") or {}
            s6, s7 = (schritte.get("kuerzel") or {}).get("status"), schritte.get("hyprland")
            shutil.rmtree(h2, ignore_errors=True)
            if ab.returncode == 0 or s7:
                return None
            if s6 == "fertig":
                ab = lauf(heim, "Hyprland", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
                return n
        return None

    # (K3) Schritte 1–6 fertig, Schritt 7 noch nicht begonnen (Abbruch davor), dann ~/.config/hypr als Verweis: Halt mit 4.
    heim, sich = hypr_baum()
    k3 = vor_schritt7(heim)
    s7 = (juengstes(heim).get("schritte") or {}).get("hyprland")
    check(k3 is not None and not s7, "3.1K, K3 (Vorbereitung): Schritte 1–6 fertig, Schritt 7 nicht begonnen (Abbruch an "
          "Stelle %s)" % k3, [k3, s7])
    hypr_zum_verweis(heim)
    halt_angefangen(heim, sich, "3.1K, K3 (Schritt 7 nicht begonnen)")
    shutil.rmtree(heim, ignore_errors=True)
    # Nr. 161 (2): dieselbe angefangene Generation, aber der Verweis ist ein Zielordner in hypr/alpe/ – auch er hält jetzt
    # vorab mit 4 an (vorher wartete erst Schritt 7); die Probe von Schritt 7 sagt «hält vor jeder Änderung an», nicht
    # «in Schritt 1» (Prüfung zu 3.2, Befund 2)
    heim, sich = hypr_baum()
    k3b = vor_schritt7(heim)
    s7b = (juengstes(heim).get("schritte") or {}).get("hyprland")
    os.makedirs(os.path.join(heim, "anderswo"))
    os.makedirs(os.path.join(heim, ".config/hypr/alpe"), exist_ok=True)
    os.symlink(os.path.join(heim, "anderswo"), os.path.join(heim, ".config/hypr/alpe/profiles"))
    check(k3b is not None and not s7b, "Nr. 161 (2): angefangene Generation vor Schritt 7 (Abbruch an Stelle %s, Schritt 7 "
          "nicht begonnen)" % k3b, [k3b, s7b])
    prb = lauf(heim, "Hyprland", "--check")
    check(prb.returncode == 0 and "hält vor jeder Änderung an (Rückgabewert 4)" in prb.stdout
          and "hält schon in Schritt 1 an" not in prb.stdout,
          "Nr. 161 (2): bei einer angefangenen Generation sagt die Probe von Schritt 7 «hält vor jeder Änderung an»",
          prb.stdout[-800:])
    halt_angefangen(heim, sich, "Nr. 161 (2), angefangene Generation", verweis="~/.config/hypr/alpe/profiles")
    check(os.listdir(os.path.join(heim, "anderswo")) == [], "Nr. 161 (2): durch den Zielordner-Verweis wurde nichts geschrieben")
    os.unlink(os.path.join(heim, ".config/hypr/alpe/profiles"))
    r = lauf(heim, "Hyprland")
    s7 = (juengstes(heim).get("schritte") or {}).get("hyprland") or {}
    check(r.returncode == 0 and s7.get("status") == "fertig" and juengstes(heim).get("status") == "fertig",
          "Nr. 161 (2): nach dem Auflösen des Verweises setzt «alpe umzug» die Generation fort und wird fertig",
          [r.returncode, s7, r.stdout[-600:]])
    shutil.rmtree(heim, ignore_errors=True)
    k1 = None
    for n in range(1, 500):
        heim, sich = hypr_baum()
        ab = lauf(heim, "Hyprland", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        s7 = (juengstes(heim).get("schritte") or {}).get("hyprland") or {}
        if ab.returncode == 0:
            shutil.rmtree(heim, ignore_errors=True)
            break
        if (s7.get("plan") or {}).get("system") == "hyprland" and s7.get("status") != "fertig":
            k1 = n
            hypr_zum_verweis(heim)
            halt_angefangen(heim, sich, "3.1K, K1 (Plan für Hyprland, Abbruch an Stelle %d)" % n)
            shutil.rmtree(heim, ignore_errors=True)
            break
        shutil.rmtree(heim, ignore_errors=True)
    check(k1 is not None, "3.1K, K1: es gibt eine Abbruchstelle mit Plan von Schritt 7 (sonst prüfte der Fall nichts)", k1)
    k2 = None
    for n in range(1, 200):
        heim, sich = hypr_baum()
        ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        pr = juengstes(heim)
        sysk = (((pr.get("schritte") or {}).get("pruefen") or {}).get("daten") or {}).get("system")
        if ab.returncode == 0:
            shutil.rmtree(heim, ignore_errors=True)
            break
        if sysk == "kde" and pr.get("status") not in ("fertig", "zurueckgenommen"):
            k2 = n
            hypr_zum_verweis(heim)
            r = lauf(heim, "Hyprland", "--check")
            r2 = lauf(heim, "Hyprland")
            check("müsste dort schreiben" not in r.stdout + r2.stdout,
                  "3.1K, K2: eine unter KDE begonnene Generation (Abbruch an Stelle %d), unter Hyprland fortgesetzt – "
                  "Schritt 7 gilt KDE, ~/.config/hypr als Verweis hält nichts an" % n,
                  [r.returncode, r2.returncode, r2.stdout[-800:]])
            shutil.rmtree(heim, ignore_errors=True)
            break
        shutil.rmtree(heim, ignore_errors=True)
    check(k2 is not None, "3.1K, K2: es gibt eine Abbruchstelle nach Schritt 1 unter KDE", k2)
    # A1 zu 3.1K (Nachtlauf vom 13.12.2026, Teil 3.1): die Rückrichtung von K2 – eine unter Hyprland begonnene Generation,
    # unter KDE fortgesetzt. Das System nimmt der Halt aus Schritt 1 (Hyprland), nicht aus der Sitzung: ~/.config/hypr als
    # Verweis hält mit 4 an, ohne «Schritt 1», Protokoll, Baum und Sicherungen unverändert; der Probelauf unter KDE nennt
    # den Halt und ändert nichts (Punkt 2.2 vom 04.12.: Probelauf ohne jede Änderung, Sicherungen unverändert).
    a1 = None
    for n in range(1, 500):
        heim, sich = hypr_baum()
        ab = lauf(heim, "Hyprland", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        pr = juengstes(heim)
        schritte = pr.get("schritte") or {}
        sysh = ((schritte.get("pruefen") or {}).get("daten") or {}).get("system")
        s7 = schritte.get("hyprland") or {}
        if ab.returncode == 0:
            shutil.rmtree(heim, ignore_errors=True)
            break
        if (sysh == "hyprland" and pr.get("status") not in ("fertig", "zurueckgenommen") and s7.get("status") != "fertig"
                and (s7.get("plan") or {}).get("system", "hyprland") == "hyprland"):
            a1 = n
            hypr_zum_verweis(heim)
            st0, st_sich, prot0 = baeume.stand(heim), baeume.stand(heim, sich), juengstes(heim)
            rc_ = lauf(heim, "KDE", "--check")
            check(rc_.returncode == 0 and "müsste dort schreiben" in rc_.stdout
                  and baeume.unterschiede(st0, baeume.stand(heim)) == [] and juengstes(heim) == prot0
                  and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
                  "A1 zu 3.1K: unter KDE nennt der Probelauf den Halt der unter Hyprland begonnenen Generation (Abbruch an "
                  "Stelle %d), Rückgabewert 0, nichts geändert" % n, [rc_.returncode, rc_.stdout[-800:]])
            halt_angefangen(heim, sich, "A1 zu 3.1K (unter Hyprland begonnen, Abbruch an Stelle %d, unter KDE fortgesetzt)"
                            % n, sitzung="KDE")
            # Befund 1 der Prüfung zu 3.1 (Rest von H3): nach dem Auflösen setzt der Lauf unter KDE die Generation mit dem
            # System aus Schritt 1 fort – Schritt 7 «Hyprland» läuft, die Generation wird fertig
            h, z = os.path.join(heim, ".config/hypr"), os.path.join(heim, "dotfiles-hypr")
            os.unlink(h)
            os.rename(z, h)
            r = lauf(heim, "KDE")
            pr = juengstes(heim)
            s7 = (pr.get("schritte") or {}).get("hyprland") or {}
            check(r.returncode == 0 and pr.get("status") == "fertig" and s7.get("status") == "fertig"
                  and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
                  "A1 zu 3.1K: nach dem Auflösen setzt «alpe umzug» unter KDE die unter Hyprland begonnene Generation fort, "
                  "Schritt 7 «Hyprland» läuft, fertig; Sicherungen unverändert", [r.returncode, s7, r.stdout[-800:]])
            shutil.rmtree(heim, ignore_errors=True)
            break
        shutil.rmtree(heim, ignore_errors=True)
    check(a1 is not None, "A1 zu 3.1K: es gibt eine Abbruchstelle nach Schritt 1 unter Hyprland, vor dem Ende von Schritt 7", a1)

    heim, sich = baum("kde")
    baeume.datei(heim, "dotfiles-hypr/hyprland.conf", "exec-once = waybar\n")
    shutil.rmtree(os.path.join(heim, ".config/hypr"), ignore_errors=True)
    os.symlink(os.path.join(heim, "dotfiles-hypr"), os.path.join(heim, ".config/hypr"))
    r = lauf(heim, "KDE")
    check(r.returncode == 0 and "müsste dort schreiben" not in r.stdout,
          "Nr. 160 (7): unter KDE hält ~/.config/hypr als Verweis den Umzug nicht an", [r.returncode, r.stdout[-800:]])
    shutil.rmtree(heim, ignore_errors=True)

    # M1: alpe.service war schon eingeschaltet (kein dms.service) – die Startzeile von 1.0 wird auskommentiert
    heim, sich = hypr_baum()
    sd = os.path.join(heim, ".config/systemd/user")
    for o in os.listdir(sd):
        if o.endswith(".wants") and os.path.lexists(os.path.join(sd, o, "dms.service")):
            os.remove(os.path.join(sd, o, "dms.service"))
            os.symlink("/usr/lib/systemd/user/alpe.service", os.path.join(sd, o, "alpe.service"))
    r = lauf(heim, "Hyprland")
    check(r.returncode == 0 and '\t-- alpe-umzug 1.1: hl.exec_cmd("dms run")\n' in lies(heim, ".config/hypr/hyprland.lua")
          and "alpe start" not in lies(heim, ".config/hypr/hyprland.lua"),
          "F1.8a, M1: ist alpe.service schon eingeschaltet, wird die Startzeile von 1.0 auskommentiert (ein Startweg)",
          r.stdout[-800:])
    shutil.rmtree(heim, ignore_errors=True)

    # M2: ein Verweis auf den Ordner hypr/dms (ohne Schrägstrich) nur, wenn hypr/alpe danach da ist
    tm2 = werkzeug_code(baum("kde")[0], "print(json.dumps([u.hypr_zeile_neu(z, False, u._hypr_ziel_da(p))[0] for z, p in %r]))\n"
                        % [("source = ~/.config/hypr/dms", {"alpe_inhalt": [], "alpe_ordner": False}),
                           ("source = ~/.config/hypr/dms", {"alpe_inhalt": ["a.conf"], "alpe_ordner": True})])
    check(tm2.returncode == 0 and json.loads(tm2.stdout) == ["source = ~/.config/hypr/dms", "source = ~/.config/hypr/alpe"],
          "F1.8a, M2: «hypr/dms» ohne Schrägstrich nur umgeschrieben, wenn hypr/alpe danach da ist", tm2.stdout + tm2.stderr)

    # M3: eine Datei unter hypr/, die kein UTF-8 ist und alpe.conf einbindet, bzw. ein gebrochener Verweis – alpe.conf bleibt
    for fall in ("utf8", "gebrochen"):
        heim, sich = hypr_baum()
        if fall == "utf8":
            baeume.datei(heim, ".config/hypr/hyprland.conf", b"# \xe4\nsource = ~/.config/hypr/alpe.conf\n")
        else:
            os.remove(os.path.join(heim, ".config/hypr/hyprland.conf"))
            os.symlink(os.path.join(heim, "weg.conf"), os.path.join(heim, ".config/hypr/hyprland.conf"))
        r = lauf(heim, "Hyprland")
        check(r.returncode == 0 and os.path.isfile(os.path.join(heim, ".config/hypr/alpe.conf"))
              and "alpe.conf bleibt" in r.stdout
              and ("kein UTF-8" in r.stdout if fall == "utf8" else "gebrochener Verweis" in r.stdout),
              "F1.8a, M3: alpe.conf bleibt, wenn eine nicht umschreibbare Datei sie einbinden könnte (%s)" % fall,
              r.stdout[-800:])
        shutil.rmtree(heim, ignore_errors=True)

    # M4: Hinweise auch aus den Kopien (eine Startzeile in hypr/dms/extra.conf)
    heim, sich = hypr_baum()
    baeume.datei(heim, ".config/hypr/dms/extra.conf", "exec-once = dms run\n")
    pr = lauf(heim, "Hyprland", "--check")
    r = lauf(heim, "Hyprland")
    h = "Hinweis: ~/.config/hypr/dms/extra.conf: Start der Shell von 1.0 auskommentiert"
    check(pr.returncode == 0 and r.returncode == 0 and h in pr.stdout and h in r.stdout and r.stdout.count(h) == 1
          and lies(heim, ".config/hypr/alpe/extra.conf") == "# alpe-umzug 1.1: exec-once = dms run\n",
          "F1.8a, M4: Hinweise aus den Kopien im Probelauf und in der Ausgabe, ohne Doppelte", r.stdout[-800:])
    shutil.rmtree(heim, ignore_errors=True)

    # ==== F1.8b: Befehle, IPC-Ziele, Layer, Umgebung, eigene Regeln (Plan 7.4 Schritt 6, Tabelle; Nr. 44, 68, 75) ========
    tb8 = werkzeug_code(baum("kde")[0], "for z in %r:\n    print(json.dumps(u.hypr_befehle_neu(z), ensure_ascii=False))\n" % [
        'hl.bind("SUPER + L", hl.dsp.exec_cmd("dms ipc call lock lock"))', "bind = SUPER, W, exec, dms ipc call dankdash wallpaper",
        "on-timeout = dms ipc call lock lock", 'hl.layer_rule({ match = { namespace = "^dms:.*" }, no_anim = true })',
        "layerrule = noanim, dms:dankisland", "layerrule = noanim, dms-screenshot", "layer_rule = blur, dms-colorpicker",
        "env = ALPE_DANKBAR_LAYER,overlay", 'hl.env("ALPE_DANKISLAND_LAYER", "top")', "-- DMS-RULE: id=dms_rule_3, name=Rechner",
        "-- DMS-RULE: id=dms-window-opaque, name=Deckend", '-- ein Kommentar mit "dms ipc call lock lock"',
        "bind = SUPER, D, exec, xdg-open dms://settings", "exec = dms kill", "windowrule = float, class:dms-screenshot-tool"])
    erg8 = [json.loads(z) for z in tb8.stdout.splitlines()] if tb8.returncode == 0 else []
    check([e[0] for e in erg8] == [
        'hl.bind("SUPER + L", hl.dsp.exec_cmd("alpe-dienst ipc call lock lock"))',
        "bind = SUPER, W, exec, alpe-dienst ipc call dash toggle wallpaper", "on-timeout = alpe-dienst ipc call lock lock",
        'hl.layer_rule({ match = { namespace = "^alpe:.*" }, no_anim = true })', "layerrule = noanim, alpe:island",
        "layerrule = noanim, alpe:screenshot", "layer_rule = blur, alpe:eyedropper", "env = ALPE_BAR_LAYER,overlay",
        'hl.env("ALPE_ISLAND_LAYER", "top")', "-- ALPE-RULE: id=alpe_rule_3, name=Rechner",
        "-- ALPE-RULE: id=alpe-window-opaque, name=Deckend", '-- ein Kommentar mit "dms ipc call lock lock"',
        "bind = SUPER, D, exec, xdg-open dms://settings", "exec = dms kill", "windowrule = float, class:dms-screenshot-tool"]
          and erg8[12][1] and erg8[13][1],
          "F1.8b: Tabelle 7.4 – ipc und Unterbefehle, dankdash, Layer nur in layerrule/layer_rule, Ebenen-Variablen, "
          "Regelköpfe und IDs (Nr. 68); Kommentare, dms:// und «dms kill» bleiben (mit Hinweis), Fremdes bleibt",
          tb8.stdout + tb8.stderr)

    def hypr_baum_b():
        heim, sich = hypr_baum()
        baeume.datei(heim, ".config/hypr/hyprland.lua", lies(heim, ".config/hypr/hyprland.lua")
                     + 'hl.layer_rule({ match = { namespace = "^dms:.*" }, no_anim = true })\n')
        return heim, sich

    heim, sich = hypr_baum_b()
    st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
    idle_vorher, env_vorher = lies(heim, ".config/hypr/hypridle.conf"), lies(heim, ".config/environment.d/alpe-ebenen.conf")
    regeln_alt = lies(heim, ".config/hypr/dms/windowrules.lua")
    pr = lauf(heim, "Hyprland", "--check")
    gleich_probe = baeume.unterschiede(st0, baeume.stand(heim)) == []
    r = lauf(heim, "Hyprland")
    wr = lies(heim, ".config/hypr/alpe/windowrules.lua")
    check(pr.returncode == 0 and gleich_probe
          and 'in ~/.config/hypr/alpe/binds.lua: «hl.bind("SUPER + L", hl.dsp.exec_cmd("dms ipc call lock lock"))» → '
              '«hl.bind("SUPER + L", hl.dsp.exec_cmd("alpe-dienst ipc call lock lock"))»' in pr.stdout
          and "~/.config/environment.d/alpe-ebenen.conf: «ALPE_DANKBAR_LAYER=top» → «ALPE_BAR_LAYER=top»" in pr.stdout,
          "F1.8b: Probelauf nennt die umgeschriebenen Befehle in den Kopien und in den Dateien; ändert nichts", pr.stdout[-2000:])
    check(r.returncode == 0 and lies(heim, ".config/hypr/alpe/binds.lua") == bl_neu(heim)
          and lies(heim, ".config/hypr/alpe/binds-user.lua") == 'hl.bind("SUPER + P", hl.dsp.exec_cmd("alpe-dienst screenshot full"))\n'
          and lies(heim, ".config/hypr/hypridle.conf") == idle_vorher.replace("dms ipc", "alpe-dienst ipc")
          and lies(heim, ".config/hypr/hypridle.conf.vor-alpe-1.1") == idle_vorher
          and lies(heim, ".config/environment.d/alpe-ebenen.conf") == "ALPE_BAR_LAYER=top\n"
          and lies(heim, ".config/environment.d/alpe-ebenen.conf.vor-alpe-1.1") == env_vorher
          and '"^alpe:.*"' in lies(heim, ".config/hypr/hyprland.lua")
          and "-- ALPE-RULE: id=alpe_rule_1, name=Rechner" in wr and "id=alpe-floating-windows" in wr and "DMS-RULE" not in wr
          and lies(heim, ".config/hypr/dms/windowrules.lua") == regeln_alt
          and lies(heim, BL_ALT).splitlines()[0] == SPERRZEILE
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == []
          and umzug_unterschiede(st0, baeume.stand(heim), heim) == [],
          "F1.8b: Befehle und IPC-Ziele in den Kopien (B2 zu F1.8a, (a)) und in hypridle.conf (mit *.vor-alpe-1.1), "
          "Layer, environment.d, eigene Regeln ALPE-RULE; hypr/dms/ unverändert (Sperrzeile alt); Sicherungen gleich",
          r.stdout[-1500:] + str(umzug_unterschiede(st0, baeume.stand(heim), heim)))
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(zr.returncode == 0 and nach_rueckweg(st0, heim) == [] and lies(heim, ".config/hypr/hypridle.conf") == idle_vorher
          and lies(heim, ".config/environment.d/alpe-ebenen.conf") == env_vorher
          and lies(heim, BL_ALT).splitlines()[0] == SPERRZEILE and not os.path.lexists(os.path.join(heim, ".config/hypr/alpe"))
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
          "F1.8b: Rückweg – Befehle in hypridle.conf und environment.d zurück, Kopien weg; die Zeile mit dem Sperrbefehl in "
          "binds.lua (hypr/dms/) genau die alte, die umgeschriebene Kopie weg; Sicherungen unverändert (Auftrag 1.4)",
          zr.stdout[-1200:] + str(nach_rueckweg(st0, heim)))
    shutil.rmtree(heim, ignore_errors=True)

    # 7.7: eine nach dem Umzug angelegte Regel kommt im aktuellen Stand als DMS-RULE nach hypr/dms/ zurück; mit Abbrüchen
    stellen8b = 0
    for n in range(0, 300):
        heim, sich = hypr_baum_b()
        st_sich = baeume.stand(heim, sich)
        regeln_alt = lies(heim, ".config/hypr/dms/windowrules.lua")
        lauf(heim, "Hyprland")
        wr = lies(heim, ".config/hypr/alpe/windowrules.lua") + \
            '\n-- ALPE-RULE: id=alpe_rule_2, name=Neu\nhl.window_rule({ match = { class = "neu" }, float = true })\n'
        baeume.datei(heim, ".config/hypr/alpe/windowrules.lua", wr)
        ab = lauf(heim, "Hyprland", "--zurueck", extra={"ALPE_UMZUG_ABBRUCH": str(n)} if n else None)
        if n and ab.returncode == 0:
            break
        zr = lauf(heim, "Hyprland", "--zurueck") if n else ab
        dms_wr = lies(heim, ".config/hypr/dms/windowrules.lua")
        check(zr.returncode == 0 and "-- DMS-RULE: id=dms_rule_2, name=Neu" in dms_wr and "-- DMS-RULE: id=dms_rule_1, name=Rechner"
              in dms_wr and "ALPE-RULE" not in dms_wr and "id=dms-floating-windows" in dms_wr
              and lies(heim, ".config/hypr/dms/windowrules.lua.vor-alpe-1.1") == regeln_alt
              and lies(heim, ".config/hypr/alpe/windowrules.lua") == wr
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.8b, 7.7: Regeln im aktuellen Stand zurück nach hypr/dms/ (ALPE-RULE → DMS-RULE samt IDs, die Datei von 1.0 "
              "als *.vor-alpe-1.1), die geänderte Kopie bleibt%s" % (" – Abbruch an Stelle %d im Rückweg, fortgesetzt" % n if n else ""),
              (ab.stdout[-300:] if n else "") + zr.stdout[-600:])
        if n:
            stellen8b += 1
        shutil.rmtree(heim, ignore_errors=True)
    check(stellen8b >= 10, "F1.8b: Abbruchstellen im Rückweg mit Regeln erzwungen: %d" % stellen8b)

    # P1, P5 (Auflagen zu F1.8b): Ereignis dms:geometry; Pfad zu dms in einer Lua-Verkettung bleibt
    tp = werkzeug_code(baum("kde")[0], "print(json.dumps([u.hypr_befehle_neu(%r), u.hypr_befehle_neu(%r), "
                       "u.hypr_zeile_neu(%r, True, None, False), u.hypr_zeile_neu(%r, True, None, True)], ensure_ascii=False))\n" % (
                           'hl.bind("SUPER + SHIFT + left", hl.dsp.event("dms:geometry"))',
                           'hl.bind("SUPER + L", hl.dsp.exec_cmd(os.getenv("HOME") .. "/.local/bin/dms ipc call lock lock"))',
                           '\thl.exec_cmd(os.getenv("HOME") .. "/.local/bin/dms run")',
                           '\thl.exec_cmd(os.getenv("HOME") .. "/.local/bin/dms run")'))
    tpe = json.loads(tp.stdout) if tp.returncode == 0 else []
    check(len(tpe) == 4 and tpe[0][0] == 'hl.bind("SUPER + SHIFT + left", hl.dsp.event("alpe:geometry"))'
          and tpe[1][0] == 'hl.bind("SUPER + L", hl.dsp.exec_cmd(os.getenv("HOME") .. "/.local/bin/dms ipc call lock lock"))'
          and "Lua-Verkettung" in tpe[1][1][0]
          and tpe[2][0] == '\thl.exec_cmd(os.getenv("HOME") .. "/.local/bin/dms run")' and "Lua-Verkettung" in tpe[2][1]
          and tpe[3][0] == '\t-- alpe-umzug 1.1: hl.exec_cmd(os.getenv("HOME") .. "/.local/bin/dms run")',
          "F1.8b, P1/P5: hl.dsp.event(\"dms:geometry\") → alpe:geometry; ein Pfad zu dms in einer Lua-Verkettung bleibt (auch "
          "als Startzeile ohne systemd), wird genannt; mit systemd-Start auskommentiert", tp.stdout + tp.stderr)

    # P2: environment.d wird nach dem Hinweg ein Verweis – der Rückweg hält an, bevor er etwas ändert
    heim, sich = hypr_baum_b()
    lauf(heim, "Hyprland")
    envd = os.path.join(heim, ".config/environment.d")
    os.rename(envd, os.path.join(heim, "dotfiles-envd"))
    os.symlink(os.path.join(heim, "dotfiles-envd"), envd)
    vorher = baeume.stand(heim)
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(zr.returncode == 4 and "Rückweg angehalten, nichts geschrieben" in zr.stdout and "environment.d" in zr.stdout
          and baeume.unterschiede(vorher, baeume.stand(heim)) == []
          and lies(heim, "dotfiles-envd/alpe-ebenen.conf") == "ALPE_BAR_LAYER=top\n",
          "F1.8b, P2: ein Ordner-Verweis auf einem Weg des Rückwegs (environment.d) – der Rückweg hält an, ändert nichts",
          zr.stdout[-800:] + str(baeume.unterschiede(vorher, baeume.stand(heim))))
    shutil.rmtree(heim, ignore_errors=True)

    # P3: environment.d ist ein Verweis – gehalten wird nur, wenn dort etwas umzuschreiben ist; seit 0.8 Nr. 161 (2) vorab
    # in Schritt 1 (vorher wartete Schritt 7); der Probelauf nennt es
    for umzuschreiben in (False, True):
        heim, sich = hypr_baum_b()
        envd = os.path.join(heim, ".config/environment.d")
        if not umzuschreiben:
            baeume.datei(heim, ".config/environment.d/alpe-ebenen.conf", "FOO=1\n")
        os.rename(envd, os.path.join(heim, "dotfiles-envd"))
        os.symlink(os.path.join(heim, "dotfiles-envd"), envd)
        if umzuschreiben:
            vorab_halt(heim, sich, "environment.d als Verweis mit Umzuschreibendem (F1.8b, P3)", "~/.config/environment.d")
            check(lies(heim, "dotfiles-envd/alpe-ebenen.conf") == "ALPE_DANKBAR_LAYER=top\n",
                  "F1.8b, P3: environment.d als Verweis mit Umzuschreibendem – im Ziel nichts umgeschrieben")
        else:
            pr = lauf(heim, "Hyprland", "--check")
            r = lauf(heim, "Hyprland")
            try:
                hs = juengstes(heim)["schritte"].get("hyprland", {}).get("status")
            except (OSError, ValueError):
                hs = None
            check(r.returncode == 0 and hs == "fertig"
                  and "environment.d" not in pr.stdout.split("Hyprland", 1)[-1].split("Dienste")[0],
                  "F1.8b, P3: environment.d als Verweis ohne Umzuschreibendes – der Schritt läuft durch",
                  pr.stdout[-800:] + r.stdout[-600:])
        shutil.rmtree(heim, ignore_errors=True)

    # P6: der Hinweis «startet über alpe start» nur unter Hyprland und auch, wenn die Startzeile nur in einer Kopie steht
    heim, sich = baum("hyprland")
    baeume.datei(heim, ".config/hypr/dms/extra.conf", "exec-once = dms run\n")
    sd = os.path.join(heim, ".config/systemd/user")
    for o in os.listdir(sd):
        if o.endswith(".wants") and os.path.lexists(os.path.join(sd, o, "dms.service")):
            os.remove(os.path.join(sd, o, "dms.service"))
    r = lauf(heim, "Hyprland")
    check(r.returncode == 0 and lies(heim, ".config/hypr/alpe/extra.conf") == "exec-once = alpe start\n"
          and "die Shell startet über «alpe start» in der Hyprland-Konfiguration" in r.stdout
          and "alpe systemd enable" not in r.stdout,
          "F1.8b, P6: Startzeile nur in einer Kopie (hypr/alpe/extra.conf) – kein zweiter Startweg empfohlen", r.stdout[-800:])
    shutil.rmtree(heim, ignore_errors=True)
    heim, sich = baum("kde")
    baeume.datei(heim, ".config/hypr/hyprland.conf", "exec-once = dms run\n")
    sd = os.path.join(heim, ".config/systemd/user")
    for o in os.listdir(sd):
        if o.endswith(".wants") and os.path.lexists(os.path.join(sd, o, "dms.service")):
            os.remove(os.path.join(sd, o, "dms.service"))
    r = lauf(heim, "KDE")
    check(r.returncode == 0 and "startet über «alpe start»" not in r.stdout and "alpe kde ein" in r.stdout,
          "F1.8b, P6: unter KDE gilt der Hinweis zum Einschalten (alpe kde ein), auch mit einer Hyprland-Datei im HOME",
          r.stdout[-800:])
    shutil.rmtree(heim, ignore_errors=True)
    g.keine_fremden_aufrufe(__file__)
    g.keine_falle(__file__)
finally:
    g.aufraeumen()

g.schluss()
