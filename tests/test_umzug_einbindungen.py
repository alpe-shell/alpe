#!/usr/bin/env python3
"""Alpe: Umzug 1.0 → 1.1 (F1; Plan 7, 7.9, 7.10, 0.8 Nr. 152) – Schritt «Einbindungen», Ausgabedateien (F1.9a; Plan 7.6;
Nr. 48, 50, 59), dazu die Auflagen Pa, Pb, Qa–Qc. Teil von tests/test_umzug_*.py (vorher eine Datei tests/test_umzug.py;
Gerüst und gemeinsame Helfer in tests/umzug_gemeinsam.py).

    bash tools/test.sh                      (gibt dem Test ein eigenes Temp-HOME und eine eigene Temp-Wurzel)
    env HOME="$(mktemp -d)" python3 tests/test_umzug_einbindungen.py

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

    # ==== F1.9a: Einbindungen der Ausgabedateien (Plan 7.6; Nr. 48, 50, 59) ===========================================
    te = werkzeug_code(baum("kde")[0], "for z, f, p in %r:\n    print(json.dumps(u.einbindung_zeile_neu(z, f, p)))\n" % [
        ('@import url("dank-colors.css");', r'@import', [["dank-colors.css", "alpe-colors.css"]]),
        ("/* dank-colors.css */", r'@import', [["dank-colors.css", "alpe-colors.css"]]),
        ("include dank-theme.conf", r'^\s*(?:glob)?include\s', [["dank-theme.conf", "alpe-theme.conf"]]),
        ("# include dank-theme.conf", r'^\s*(?:glob)?include\s', [["dank-theme.conf", "alpe-theme.conf"]]),
        ("include my-dank-theme.conf", r'^\s*(?:glob)?include\s', [["dank-theme.conf", "alpe-theme.conf"]]),
        ("theme = light:dankcolors,dark:dankcolors", r'^\s*theme\s*=', [["dankcolors", "alpecolors"]]),
        ("application/zip=dms-open.desktop;org.kde.ark.desktop;", None, [["dms-open.desktop", "alpe-open.desktop"]])])
    tee = [json.loads(z) for z in te.stdout.splitlines()] if te.returncode == 0 else []
    check(tee == ['@import url("alpe-colors.css");', "/* dank-colors.css */", "include alpe-theme.conf",
                  "# include dank-theme.conf", "include my-dank-theme.conf", "theme = light:alpecolors,dark:alpecolors",
                  "application/zip=alpe-open.desktop;org.kde.ark.desktop;"],
          "F1.9a: Zeilen – nur die alte Einbindung (ganzer Name, passende Zeile), Kommentare und fremde Namen bleiben",
          te.stdout + te.stderr)

    EIN = {".config/gtk-3.0/gtk.css": '@import url("alpe-colors.css");\n', ".config/gtk-4.0/gtk.css": '@import url("alpe-colors.css");\n',
           ".config/kitty/kitty.conf": "include alpe-theme.conf\ninclude alpe-tabs.conf\n",
           ".config/ghostty/config": "theme = alpecolors\n",
           ".config/alacritty/alacritty.toml": "[general]\nimport = [\"~/.config/alacritty/alpe-theme.toml\"]\n",
           ".config/mimeapps.list": "[Default Applications]\napplication/zip=alpe-open.desktop\n"}
    KOPIEN = {".config/gtk-3.0/alpe-colors.css": ".config/gtk-3.0/dank-colors.css",
              ".config/kitty/alpe-theme.conf": ".config/kitty/dank-theme.conf", ".config/kitty/alpe-tabs.conf": ".config/kitty/dank-tabs.conf",
              ".config/ghostty/themes/alpecolors": ".config/ghostty/themes/dankcolors",
              ".config/alacritty/alpe-theme.toml": ".config/alacritty/dank-theme.toml"}
    # (ein_plan steht im Wortlaut in tests/umzug_gemeinsam.py)

    for art, desktop in (("kde", "KDE"), ("hyprland", "Hyprland")):
        heim, sich = baum(art)
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        vorher = {p: lies(heim, p) for p in EIN}
        pr = lauf(heim, desktop, "--check")
        gleich_probe = baeume.unterschiede(st0, baeume.stand(heim)) == []
        r = lauf(heim, desktop)
        st1 = baeume.stand(heim)
        check(pr.returncode == 0 and gleich_probe
              and "kitty, ~/.config/kitty/kitty.conf: «include dank-theme.conf» → «include alpe-theme.conf»" in pr.stdout
              and "~/.config/kitty/alpe-theme.conf fehlt – als Kopie von ~/.config/kitty/dank-theme.conf angelegt" in pr.stdout
              and "~/.config/gtk-4.0/alpe-colors.css fehlt, ~/.config/gtk-4.0/dank-colors.css auch" in pr.stdout,
              "F1.9a (%s): Probelauf nennt Einbindungen, die Kopien und fehlende Ausgabedateien; ändert nichts" % art,
              pr.stdout[-2500:])
        check(r.returncode == 0 and all(lies(heim, p) == inhalt for p, inhalt in EIN.items())
              and all(lies(heim, p + ".vor-alpe-1.1") == vorher[p] for p in EIN)
              and all(lies(heim, n) == lies(heim, a) for n, a in KOPIEN.items())
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == []
              and umzug_unterschiede(st0, st1, heim) == [],
              "F1.9a (%s): Einbindungen auf alpe* (GTK, kitty, Ghostty, Alacritty, mimeapps.list) mit *.vor-alpe-1.1, fehlende "
              "Ausgabedateien als Kopie der alten; die alten bleiben; Sicherungen unverändert" % art,
              r.stdout[-1500:] + str(umzug_unterschiede(st0, st1, heim)))
        zr = lauf(heim, desktop, "--zurueck")
        check(zr.returncode == 0 and all(lies(heim, p) == vorher[p] for p in EIN)
              and not any(os.path.lexists(os.path.join(heim, n)) for n in KOPIEN) and nach_rueckweg(st0, heim) == []
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.9a (%s): Rückweg – Einbindungen wie vorher, Kopien weg, Sicherungen unverändert" % art,
              zr.stdout[-1200:] + str(nach_rueckweg(st0, heim)))
        shutil.rmtree(heim, ignore_errors=True)

    # Alpe 1.1 hat schon geschrieben bzw. schreibt die Kopie nach dem Umzug neu – sie bleibt im Rückweg
    heim, sich = baum("kde")
    baeume.datei(heim, ".config/kitty/alpe-theme.conf", "foreground #ffffff\n")
    r = lauf(heim, "KDE")
    ok_hin = r.returncode == 0 and lies(heim, ".config/kitty/alpe-theme.conf") == "foreground #ffffff\n" and \
        not [e for e in ein_plan(heim).get("neue", []) if e["ziel"] == ".config/kitty/alpe-theme.conf"]
    baeume.datei(heim, ".config/kitty/alpe-tabs.conf", "tab_bar_style fade\n")          # nach dem Umzug von 1.1 geschrieben
    zr = lauf(heim, "KDE", "--zurueck")
    check(ok_hin and zr.returncode == 0 and lies(heim, ".config/kitty/alpe-theme.conf") == "foreground #ffffff\n"
          and lies(heim, ".config/kitty/alpe-tabs.conf") == "tab_bar_style fade\n"
          and "~/.config/kitty/alpe-tabs.conf inzwischen von Alpe 1.1 geschrieben – bleibt" in zr.stdout,
          "F1.9a: eine vorhandene neue Ausgabedatei wird nicht kopiert; eine nach dem Umzug neu geschriebene Kopie bleibt im "
          "Rückweg (genannt)", r.stdout[-600:] + zr.stdout[-600:])
    shutil.rmtree(heim, ignore_errors=True)

    # gtk.css als Verweis auf die Farbdatei; kitty.conf als Verweis (nicht umgeschrieben, genannt); ohne alpe-open.desktop
    heim, sich = baum("kde")
    g4 = os.path.join(heim, ".config/gtk-4.0")
    baeume.datei(heim, ".config/gtk-4.0/dank-colors.css", "@define-color accent_color #3a7bd5;\n")
    os.remove(os.path.join(g4, "gtk.css"))
    os.symlink("dank-colors.css", os.path.join(g4, "gtk.css"))
    kc = os.path.join(heim, ".config/kitty/kitty.conf")
    os.rename(kc, os.path.join(heim, "dotfiles-kitty.conf"))
    os.symlink(os.path.join(heim, "dotfiles-kitty.conf"), kc)
    st0 = baeume.stand(heim)
    # ohne alpe-open.desktop (anderes XDG_DATA_DIRS nur hier, sonst fände Schritt 5 das Sperrpaket nicht): genannt, bleibt
    tm = werkzeug_code(heim, "os.environ['XDG_DATA_DIRS'] = %r\nprint(json.dumps(u.einbindungen_befund(), ensure_ascii=False))\n"
                       % os.path.join(heim, "leer-share"))
    bf = json.loads(tm.stdout.strip().splitlines()[-1]) if tm.returncode == 0 and tm.stdout.strip() else {}
    r = lauf(heim, "KDE")
    check(r.returncode == 0 and os.readlink(os.path.join(g4, "gtk.css")) == "alpe-colors.css"
          and lies(heim, ".config/gtk-4.0/alpe-colors.css") == "@define-color accent_color #3a7bd5;\n"
          and "kitty.conf ist ein Verweis (auf" in r.stdout and lies(heim, "dotfiles-kitty.conf") == "include dank-theme.conf\ninclude dank-tabs.conf\n"
          and any("alpe-open.desktop nicht gefunden – bleibt" in h for h in bf.get("hinweise", []))
          and not [d for d in bf.get("dateien", []) if d["datei"] == ".config/mimeapps.list"],
          "F1.9a: gtk.css als Verweis wird auf alpe-colors.css umgestellt; eine Konfiguration als Verweis wird genannt; ohne "
          "alpe-open.desktop bleibt mimeapps.list (genannt)", r.stdout[-1500:] + tm.stdout[-500:] + tm.stderr[-500:])
    link_vorher = os.readlink(os.path.join(g4, "gtk.css"))
    zr = lauf(heim, "KDE", "--zurueck")
    check(link_vorher == "alpe-colors.css" and zr.returncode == 0 and os.readlink(os.path.join(g4, "gtk.css")) == "dank-colors.css"
          and nach_rueckweg(st0, heim) == [],
          "F1.9a: Rückweg stellt den Verweis gtk.css zurück; Baum wie vorher", zr.stdout[-600:] + str(nach_rueckweg(st0, heim)))
    shutil.rmtree(heim, ignore_errors=True)

    # Punkt 2.2: Abbruch an jeder Stelle des Schritts, dann fortgesetzt bzw. zurückgenommen; Sicherungen jedes Mal gleich
    stellen9, stellen9r, n_theme = 0, 0, None
    for n in range(1, 800):
        heim, sich = baum("kde")
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        if "vor dem Anlegen von alpe-theme.conf" in ab.stdout:
            n_theme = n                                   # für Qa (unten)
        try:
            status = juengstes(heim)["schritte"].get("einbindungen", {}).get("status")
        except (OSError, ValueError):
            status = None
        if not ein_plan(heim) or status == "fertig":
            shutil.rmtree(heim, ignore_errors=True)
            continue
        stellen9 += 1
        if n % 2:
            fort = lauf(heim, "KDE")
            reste = [x for o in (".config/kitty", ".config/gtk-3.0", ".config") for x in os.listdir(os.path.join(heim, o))
                     if x.endswith(".neu")]
            check(ab.returncode == 99 and fort.returncode == 0 and all(lies(heim, p) == i for p, i in EIN.items()) and not reste
                  and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
                  "F1.9a: Abbruch an Stelle %d, dann fortgesetzt – fertig, keine Temp-Reste, Sicherungen unverändert" % n,
                  ab.stdout[-300:] + fort.stdout[-300:] + str(reste))
        else:
            stellen9r += 1
            zr = lauf(heim, "KDE", "--zurueck")
            check(ab.returncode == 99 and zr.returncode == 0 and nach_rueckweg(st0, heim) == []
                  and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
                  "F1.9a: Abbruch an Stelle %d, dann Rückweg – Baum wie vorher, Sicherungen unverändert" % n,
                  ab.stdout[-300:] + zr.stdout[-300:] + str(nach_rueckweg(st0, heim)))
        shutil.rmtree(heim, ignore_errors=True)
    check(stellen9 >= 20 and stellen9r >= 10, "F1.9a: Abbruchstellen im Schritt «Einbindungen» erzwungen: %d (davon %d mit "
          "Rückweg)" % (stellen9, stellen9r))
    stellen9z = 0
    for n in range(1, 800):
        heim, sich = baum("kde")
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        lauf(heim, "KDE")
        # Befund 3: nur ein Lauf mit umgestellten Einbindungen zählt (auf dem alten Stand gäbe es keine)
        ein_fertig = [d for d in ein_plan(heim).get("dateien", []) if d.get("status") == "fertig"]
        ab = lauf(heim, "KDE", "--zurueck", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        stellen9z += 1
        fort = lauf(heim, "KDE", "--zurueck")
        check(len(ein_fertig) >= 5 and ab.returncode == 99 and fort.returncode == 0 and nach_rueckweg(st0, heim) == []
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.9a/KDE, Rückweg mit Abbruch an Stelle %d: fortgesetzt, Baum wie vorher" % n,
              ab.stdout[-300:] + fort.stdout[-300:] + str(nach_rueckweg(st0, heim)))
        shutil.rmtree(heim, ignore_errors=True)
    check(stellen9z >= 20, "F1.9a: Abbruchstellen im Rückweg (KDE, mit Einbindungen) erzwungen: %d" % stellen9z)

    # Befund 1 (Nachbesserung 1): Alpe 1.1 macht den alten Namen zum Verweis auf den neuen (altnamen.go) – der Rückweg
    # lässt ihn nie ins Leere zeigen
    for fall in ("kopie", "von 1.1"):
        heim, sich = baum("kde")
        alt_inhalt = lies(heim, ".config/kitty/dank-theme.conf")
        lauf(heim, "KDE")
        alt, neu = os.path.join(heim, ".config/kitty/dank-theme.conf"), os.path.join(heim, ".config/kitty/alpe-theme.conf")
        if fall == "von 1.1":                                   # 1.1 schreibt dieselben Bytes neu (neuer Inode)
            baeume.datei(heim, ".config/kitty/alpe-theme.conf.tmp", alt_inhalt)
            os.replace(neu + ".tmp", neu)
        os.remove(alt)
        os.symlink("alpe-theme.conf", alt)                      # wie syncLegacyOutputs
        zr = lauf(heim, "KDE", "--zurueck")
        if fall == "kopie":
            ok = (zr.returncode == 0 and not os.path.islink(alt) and lies(heim, ".config/kitty/dank-theme.conf") == alt_inhalt
                  and not os.path.lexists(neu) and "war ein Verweis auf" in zr.stdout)
        else:
            ok = (zr.returncode == 0 and os.path.islink(alt) and os.path.isfile(neu)
                  and lies(heim, ".config/kitty/dank-theme.conf") == alt_inhalt and "inzwischen von Alpe 1.1 geschrieben" in zr.stdout)
        check(ok, "F1.9a, Befund 1 (%s): der alte Name als Verweis auf den neuen – %s" % (fall, (
            "vor dem Entfernen der Kopie wieder eine eigene Datei mit dem Inhalt" if fall == "kopie"
            else "die neue Datei bleibt (anderer Inode), der Verweis trägt")), zr.stdout[-800:])
        shutil.rmtree(heim, ignore_errors=True)

    # Befund 2: der Schritt steht nach «Dienste» – ein Ordner-Verweis bei kitty hält den Wechsel nicht auf
    heim, sich = baum("kde")
    kd = os.path.join(heim, ".config/kitty")
    os.rename(kd, os.path.join(heim, "dotfiles-kitty"))
    os.symlink(os.path.join(heim, "dotfiles-kitty"), kd)
    r = lauf(heim, "KDE")
    try:
        sch = juengstes(heim)["schritte"]
    except (OSError, ValueError):
        sch = {}
    check(sch.get("dienste", {}).get("status") == "fertig" and sch.get("einbindungen", {}).get("status") != "fertig"
          and "wartet" in r.stdout and lies(heim, "dotfiles-kitty/kitty.conf") == "include dank-theme.conf\ninclude dank-tabs.conf\n",
          "F1.9a, Befund 2: «Einbindungen» nach «Dienste» – ein Ordner-Verweis bei kitty lässt «Dienste» fertig werden, nur die "
          "Einbindungen warten", r.stdout[-800:])
    shutil.rmtree(heim, ignore_errors=True)

    # Befund 4, seit Nr. 154 (9) B2 (b): gtk.css als Verweis in einen fremden Ordner bleibt (genannt, keine Kopie dort);
    # ein Verweis in den anderen GTK-Ordner von 1.0 (gtk-3.0) wird weiter umgestellt, die Kopie entsteht neben dem
    # wirklichen Ziel. Befund 5: eine Konfiguration, die kein UTF-8 ist, wird genannt
    heim, sich = baum("kde")
    g4 = os.path.join(heim, ".config/gtk-4.0")
    baeume.datei(heim, ".config/gtk-themen/dank-colors.css", "@define-color accent_color #123456;\n")
    os.remove(os.path.join(g4, "gtk.css"))
    os.symlink("../gtk-themen/dank-colors.css", os.path.join(g4, "gtk.css"))
    baeume.datei(heim, ".config/foot/foot.ini", b"# \xe4\ninclude=~/.config/foot/dank-colors.ini\n")
    r = lauf(heim, "KDE")
    check(r.returncode == 0 and os.readlink(os.path.join(g4, "gtk.css")) == "../gtk-themen/dank-colors.css"
          and not os.path.lexists(os.path.join(heim, ".config/gtk-themen/alpe-colors.css"))
          and "Verweis auf ../gtk-themen/dank-colors.css in einem fremden Ordner – nicht umgestellt" in r.stdout
          and "foot.ini ist kein UTF-8 – nicht umgeschrieben" in r.stdout,
          "F1.9a, Befunde 4 und 5 (seit Nr. 154 (9)): GTK-Verweis in einen fremden Ordner bleibt und wird genannt, dort "
          "keine Kopie; Nicht-UTF-8 genannt", r.stdout[-1000:])
    shutil.rmtree(heim, ignore_errors=True)
    heim, sich = baum("kde")
    g4 = os.path.join(heim, ".config/gtk-4.0")
    os.remove(os.path.join(g4, "gtk.css"))
    os.symlink("../gtk-3.0/dank-colors.css", os.path.join(g4, "gtk.css"))
    r = lauf(heim, "KDE")
    check(r.returncode == 0 and os.readlink(os.path.join(g4, "gtk.css")) == "../gtk-3.0/alpe-colors.css"
          and lies(heim, ".config/gtk-3.0/alpe-colors.css") == lies(heim, ".config/gtk-3.0/dank-colors.css"),
          "F1.9a, Befund 4: GTK-Verweis in den anderen GTK-Ordner von 1.0 – umgestellt, die Kopie liegt neben dem "
          "wirklichen Ziel", r.stdout[-1000:])
    shutil.rmtree(heim, ignore_errors=True)
    heim, sich = baum("kde")
    os.remove(os.path.join(heim, ".config/gtk-3.0/gtk.css"))
    os.symlink("dank-colors.css", os.path.join(heim, ".config/gtk-3.0/gtk.css"))
    os.remove(os.path.join(heim, ".config/gtk-3.0/dank-colors.css"))
    r = lauf(heim, "KDE")
    check(r.returncode == 0 and os.readlink(os.path.join(heim, ".config/gtk-3.0/gtk.css")) == "dank-colors.css"
          and "Verweis auf dank-colors.css bleibt" in r.stdout,
          "F1.9a, Befund 4: fehlt das Ziel des GTK-Verweises (im eigenen GTK-Ordner), bleibt er (genannt) – nie ein Verweis "
          "ins Leere", r.stdout[-800:])
    shutil.rmtree(heim, ignore_errors=True)

    # Pa: eine nach P5 stehengebliebene Startzeile mit Pfad – «Dienste» nennt sie, statt «startet über alpe start»
    heim, sich = baum("hyprland")
    baeume.datei(heim, ".config/hypr/hyprland.lua", lies(heim, ".config/hypr/hyprland.lua")
                 + 'hl.on("hyprland.start", function()\n\thl.exec_cmd(os.getenv("HOME") .. "/.local/bin/dms run")\nend)\n')
    sd = os.path.join(heim, ".config/systemd/user")
    for o in os.listdir(sd):
        if o.endswith(".wants") and os.path.lexists(os.path.join(sd, o, "dms.service")):
            os.remove(os.path.join(sd, o, "dms.service"))
    r = lauf(heim, "Hyprland")
    check(r.returncode == 0 and "die Startzeile von 1.0 steht noch" in r.stdout
          and "die Shell startet über «alpe start»" not in r.stdout,
          "F1.8b, Pa: eine stehengebliebene Startzeile mit Pfad wird in «Dienste» genannt, nicht als Start von Alpe gezählt",
          r.stdout[-1000:])
    shutil.rmtree(heim, ignore_errors=True)

    # Pb: der Probelauf nennt denselben Halt wie der Lauf (Zielordner in hypr/alpe/ als Verweis); seit 0.8 Nr. 161 (2)
    # hält der Lauf schon in Schritt 1 an – der Probelauf sagt es in Schritt 1 und in Schritt 7, nicht mehr «wartet»
    heim, sich = hypr_baum()
    os.makedirs(os.path.join(heim, "anderswo"))
    os.makedirs(os.path.join(heim, ".config/hypr/alpe"))
    os.symlink(os.path.join(heim, "anderswo"), os.path.join(heim, ".config/hypr/alpe/profiles"))
    pr = lauf(heim, "Hyprland", "--check")
    check(pr.returncode == 0 and "hält an (Rückgabewert 4)" in pr.stdout and "hält schon in Schritt 1 an" in pr.stdout
          and "profiles" in pr.stdout and "wartet – " not in pr.stdout,
          "F1.8b, Pb: der Probelauf nennt den Halt an einem Zielordner in hypr/alpe/ wie der Lauf (Schritt 1)", pr.stdout[-800:])
    shutil.rmtree(heim, ignore_errors=True)

    # Qa: Abbruch vor dem Anlegen der Kopie, dann schreibt 1.1 die neue Datei selbst – das Fortsetzen übernimmt sie
    heim, sich = baum("kde")
    ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n_theme)}) if n_theme else None
    if ab is not None:
        baeume.datei(heim, ".config/kitty/alpe-theme.conf", "foreground #abcdef\n")
    fort = lauf(heim, "KDE") if ab is not None else None
    zr = lauf(heim, "KDE", "--zurueck") if ab is not None else None
    check(ab is not None and ab.returncode == 99 and fort.returncode == 0
          and "alpe-theme.conf inzwischen von Alpe 1.1 geschrieben – übernommen" in fort.stdout
          and zr.returncode == 0 and lies(heim, ".config/kitty/alpe-theme.conf") == "foreground #abcdef\n"
          and [e["status"] for e in ein_plan(heim).get("neue", []) if e["ziel"] == ".config/kitty/alpe-theme.conf"] == ["vorhanden"],
          "F1.9a, Qa: nach einem Abbruch vor dem Anlegen schreibt 1.1 die neue Datei – das Fortsetzen übernimmt sie (kein "
          "Abbruch mit «entstand zwischen Planen und Kopieren»), der Rückweg lässt sie liegen (Stelle %s)" % n_theme,
          (ab.stdout[-300:] + fort.stdout[-500:] + zr.stdout[-300:]) if ab is not None else "keine Stelle gefunden")
    shutil.rmtree(heim, ignore_errors=True)

    # Qb: die Abbruchstelle «vor dem Ersetzen des Verweises» im Rückweg (alter Name als Verweis auf die Kopie)
    qb = None
    for n in range(1, 300):
        heim, sich = baum("kde")
        alt_inhalt = lies(heim, ".config/kitty/dank-theme.conf")
        lauf(heim, "KDE")
        alt = os.path.join(heim, ".config/kitty/dank-theme.conf")
        os.remove(alt)
        os.symlink("alpe-theme.conf", alt)
        ab = lauf(heim, "KDE", "--zurueck", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            shutil.rmtree(heim, ignore_errors=True)
            break
        if "vor dem Ersetzen des Verweises .config/kitty/dank-theme.conf" not in ab.stdout:
            shutil.rmtree(heim, ignore_errors=True)
            continue
        fort = lauf(heim, "KDE", "--zurueck")
        qb = (n, ab.returncode == 99 and fort.returncode == 0 and not os.path.islink(alt)
              and lies(heim, ".config/kitty/dank-theme.conf") == alt_inhalt
              and not os.path.lexists(os.path.join(heim, ".config/kitty/alpe-theme.conf"))
              and not [x for x in os.listdir(os.path.join(heim, ".config/kitty")) if x.endswith(".neu")])
        shutil.rmtree(heim, ignore_errors=True)
        break
    check(qb is not None and qb[1], "F1.9a, Qb: Abbruch «vor dem Ersetzen des Verweises» im Rückweg (Stelle %s), dann "
          "fortgesetzt – der alte Name eine eigene Datei mit dem Inhalt, die Kopie weg, keine Temp-Reste" % (qb and qb[0]))

    # Qb: Rückweg im Fall Befund 4 (Kopie in einem anderen Ordner); Meldung «Verweis inzwischen anders»
    heim, sich = baum("kde")
    g4 = os.path.join(heim, ".config/gtk-4.0")
    baeume.datei(heim, ".config/gtk-themen/dank-colors.css", "@define-color accent_color #123456;\n")
    os.remove(os.path.join(g4, "gtk.css"))
    os.symlink("../gtk-themen/dank-colors.css", os.path.join(g4, "gtk.css"))
    st0 = baeume.stand(heim)
    lauf(heim, "KDE")
    zr = lauf(heim, "KDE", "--zurueck")
    check(zr.returncode == 0 and os.readlink(os.path.join(g4, "gtk.css")) == "../gtk-themen/dank-colors.css"
          and not os.path.lexists(os.path.join(heim, ".config/gtk-themen/alpe-colors.css")) and nach_rueckweg(st0, heim) == [],
          "F1.9a, Qb: Rückweg im Fall Befund 4 – Verweis zurück, die Kopie im anderen Ordner weg", zr.stdout[-600:]
          + str(nach_rueckweg(st0, heim)))
    shutil.rmtree(heim, ignore_errors=True)
    heim, sich = baum("kde")
    g4 = os.path.join(heim, ".config/gtk-4.0")
    baeume.datei(heim, ".config/gtk-4.0/dank-colors.css", "@define-color accent_color #3a7bd5;\n")
    os.remove(os.path.join(g4, "gtk.css"))
    os.symlink("dank-colors.css", os.path.join(g4, "gtk.css"))
    lauf(heim, "KDE")
    pfad = os.path.join(heim, ".config/alpe/umzug-1.1/protokoll.json")
    p = json.load(open(pfad, encoding="utf-8"))
    # wie nach einem Abbruch vor dem Umstellen: der Verweis noch geplant, der Schritt nicht fertig – dazwischen ändert der
    # Nutzer den Verweis
    p["status"] = "begonnen"
    p["schritte"]["einbindungen"]["status"] = "begonnen"
    for l in p["schritte"]["einbindungen"]["plan"]["links"]:
        l["status"] = "geplant"
    with open(pfad, "w", encoding="utf-8") as handle:
        json.dump(p, handle, ensure_ascii=False, indent=2)
    os.remove(os.path.join(g4, "gtk.css"))
    os.symlink("mein-thema.css", os.path.join(g4, "gtk.css"))
    r = lauf(heim, "KDE")
    check(r.returncode == 0 and "gtk.css: Verweis inzwischen anders – nicht umgestellt" in r.stdout
          and os.readlink(os.path.join(g4, "gtk.css")) == "mein-thema.css",
          "F1.9a, Qb: ein inzwischen anders gesetzter Verweis gtk.css wird nicht umgestellt und genannt", r.stdout[-800:])
    shutil.rmtree(heim, ignore_errors=True)

    # Qc: alpe.service schon eingeschaltet, hyprland.lua ein Verweis mit der Startzeile von 1.0 – «Dienste» nennt sie
    heim, sich = baum("hyprland")
    hl = os.path.join(heim, ".config/hypr/hyprland.lua")
    baeume.datei(heim, "dotfiles-hyprland.lua", lies(heim, ".config/hypr/hyprland.lua")
                 + 'hl.on("hyprland.start", function()\n\thl.exec_cmd("dms run")\nend)\n')
    os.remove(hl)
    os.symlink(os.path.join(heim, "dotfiles-hyprland.lua"), hl)
    sd = os.path.join(heim, ".config/systemd/user")
    for o in os.listdir(sd):
        if o.endswith(".wants") and os.path.lexists(os.path.join(sd, o, "dms.service")):
            os.remove(os.path.join(sd, o, "dms.service"))
            os.symlink("/usr/lib/systemd/user/alpe.service", os.path.join(sd, o, "alpe.service"))
    r = lauf(heim, "Hyprland")
    check(r.returncode == 0 and "alpe.service ist schon eingeschaltet" in r.stdout
          and "die Startzeile von 1.0 steht noch" in r.stdout
          and "~/.config/hypr/hyprland.lua: hl.exec_cmd(\"dms run\")" in r.stdout.split("steht noch", 1)[-1],      # R2
          "F1.8b, Qc: auch mit schon eingeschaltetem alpe.service nennt «Dienste» eine stehengebliebene Startzeile von 1.0 "
          "(hier in einer Datei, die ein Verweis ist)", r.stdout[-1000:])
    shutil.rmtree(heim, ignore_errors=True)
    g.keine_fremden_aufrufe(__file__)
    g.keine_falle(__file__)
finally:
    g.aufraeumen()

g.schluss()
