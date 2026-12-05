#!/usr/bin/env python3
"""Alpe: Umzug 1.0 → 1.1 (F1; Plan 7, 7.9, 7.10, 0.8 Nr. 152) – Schritt 6, Kürzel, Teil im Umzug (F1.6; Plan 7.2
Schritt 6; Nr. 44, 152 (4), 153 (1), (3), 154 (7)). Teil von tests/test_umzug_*.py (vorher eine Datei
tests/test_umzug.py; Gerüst und gemeinsame Helfer in tests/umzug_gemeinsam.py).

    bash tools/test.sh                      (gibt dem Test ein eigenes Temp-HOME und eine eigene Temp-Wurzel)
    env HOME="$(mktemp -d)" python3 tests/test_umzug_kuerzel.py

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

    # ==== F1.6, Teil im Umzug: Kürzel (Plan 7.2 Schritt 6; Nr. 44, 152 (4), 153 (1), (3)) ================================
    # (NL steht im Wortlaut in tests/umzug_gemeinsam.py)

    def kuerzel_plan(heim):
        return juengstes(heim).get("schritte", {}).get("kuerzel", {}).get("plan") or {}

    # Tabelle 7.4: das gemeinsame Umschreiben (auch für F1.8)
    tb = werkzeug_code(baum("kde")[0], "for z in %r:\n    print(json.dumps(u.befehl_neu(z), ensure_ascii=False))\n" % [
        "Exec=dms screenshot full", 'bind = SUPER, L, exec, dms ipc call lock lock', "exec-once = dms run",
        "dms restart", "dms dank16 --json", "dms ipc call dankdash wallpaper", "dms ipc call settings dankbar_widgets",
        "source = /usr/share/dms/x.conf", "dms kill", "xdg-open dms://x", "Exec=kitty -e dms-tool",
        "Exec=/usr/bin/dms ipc call lock lock", "bind = SUPER, P, exec, ~/.local/bin/dms screenshot",
        "Exec=dms open dms://settings"])
    erg = [json.loads(z) for z in tb.stdout.splitlines()] if tb.returncode == 0 else []
    check([e[0] for e in erg] == [
        "Exec=alpe-dienst screenshot full", "bind = SUPER, L, exec, alpe-dienst ipc call lock lock", "exec-once = alpe start",
        "alpe restart", "alpe-dienst palette16 --json", "alpe-dienst ipc call dash toggle wallpaper",
        "alpe-dienst ipc call settings bar_widgets", "source = /usr/share/dms/x.conf", "dms kill",
        "xdg-open dms://x", "Exec=kitty -e dms-tool", "Exec=alpe-dienst ipc call lock lock",
        "bind = SUPER, P, exec, alpe-dienst screenshot", "Exec=dms open dms://settings"]
          and erg[8][1] and erg[9][1] and erg[13][1] and not erg[0][1],
          "F1.6: Befehle nach Tabelle 7.4 umgeschrieben (ipc, Unterbefehle, run/restart, dank16, dankdash, Seiten-IDs, auch "
          "mit Pfad /usr/bin/dms, ~/.local/bin/dms); Pfade und Namen mit «dms» bleiben; «dms kill» bleibt mit Hinweis, eine "
          "Zeile mit «dms://» bleibt ganz (auch «dms open» darin)", tb.stdout + tb.stderr)
    # Nachbesserung 1: KConfig-Maskierung – lesen (Datei → Zeichenkette → Liste) und schreiben (Liste → kwriteconfig6 →
    # Datei) ergeben wieder genau die Zeile der Datei, auch mit TAB, «\,» und Backslash
    def printable(s):                                      # stringToPrintable, wie kwriteconfig6 es anwendet
        return s.replace("\\", "\\\\").replace("\t", "\\t").replace("\n", "\\n")
    roh = [z.split("=", 1)[1] for z in lies(baum("kde")[0], ".config/kglobalshortcutsrc").splitlines()
           if z.startswith("dms-") and "=" in z]
    rt = werkzeug_code(baum("kde")[0], "for v in %r:\n    t = u.kconfig_liste_lesen(u.kconfig_entmaskieren(v))\n"
                                       "    print(json.dumps([t, u.kconfig_liste_schreiben(t)], ensure_ascii=False))\n" % roh)
    paare = [json.loads(z) for z in rt.stdout.splitlines()] if rt.returncode == 0 else []
    check(len(paare) == len(roh) >= 10 and all(printable(p[1]) == r for p, r in zip(paare, roh))
          and ["Meta+,", "Meta+,", "Alpe: Einstellungen"] in [p[0] for p in paare]
          and ["Meta+\\", "none", "Alpe: Notizblock"] in [p[0] for p in paare]
          and ["Meta+D\tMeta+Shift+D", "Meta+Shift+D", "Alpe: Dashboard"] in [p[0] for p in paare],
          "F1.6, Nachbesserung 1: KConfig-Werte richtig gelesen (Meta+, / Meta+\\ / zwei Tasten mit TAB) und so geschrieben, "
          "dass kwriteconfig6 genau die Zeile der Datei ergibt", rt.stdout + rt.stderr)
    # K-b: «\,» und «\;» behält printableToString samt Backslash (von Hand bearbeitete Dateien)
    kb = werkzeug_code(baum("kde")[0], "print(json.dumps([u.kconfig_entmaskieren(v) for v in %r]))\n"
                                       % ["a\\,b", "a\\;b", "\\sx\\s", "a\\\\b\\tc"])
    check(kb.returncode == 0 and json.loads(kb.stdout) == ["a\\,b", "a\\;b", " x ", "a\\b\tc"],
          "F1.6, K-b: «\\,» und «\\;» behalten den Backslash wie in KConfig; «\\s», «\\\\», «\\t» aufgelöst",
          kb.stdout + kb.stderr)

    heim, sich = baum("kde")
    st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
    nl_vorher = lies(heim, NL)
    pr = lauf(heim, "KDE", "--check")
    gleich_probe = baeume.unterschiede(st0, baeume.stand(heim)) == []
    vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
    r = lauf(heim, "KDE")
    aufrufe = attrappen_seit(vorher_a)
    kp = kuerzel_plan(heim)
    bus = [a for a in aufrufe if a.startswith("busctl")]
    erwartet_bus = (["busctl --user call org.kde.KWin /Scripting org.kde.kwin.Scripting unloadScript s dms-bridge"]
                    + ["busctl --user call org.kde.kglobalaccel /kglobalaccel org.kde.KGlobalAccel unregister ss kwin %s" % k
                       for k in sorted(["dms-launcher", "dms-clipboard", "dms-processlist", "dms-settings",
                                        "dms-notifications", "dms-control-center", "dms-dash", "dms-powermenu",
                                        "dms-notepad"])])
    check(pr.returncode == 0 and gleich_probe and "dms-dash: Tasten «Meta+D und Meta+Shift+D» gemerkt" in pr.stdout
          and "unbekannte Aktion dms-unbekannt" in pr.stdout and "«Exec=dms screenshot full» → «Exec=alpe-dienst screenshot "
          "full»" in pr.stdout and "WindowClasses: dev.duxlabs.shell → io.github.alpe_shell.Alpe" in pr.stdout,
          "F1.6 (KDE): Probelauf nennt gemerkte Tasten (auch eigene), die unbekannte Aktion, das umgeschriebene "
          "Befehlskürzel und WindowClasses; ändert nichts", pr.stdout)
    check(r.returncode == 0 and bus == erwartet_bus and kp.get("unbekannt") == ["dms-unbekannt"]
          and kp["tasten"]["dms-dash"]["tasten"] == ["Meta+D", "Meta+Shift+D"] and kp["tasten"]["dms-dash"]["ziel"] == "alpe-dash"
          and kp["tasten"]["dms-settings"]["tasten"] == ["Meta+,"] and kp["tasten"]["dms-notepad"]["tasten"] == ["Meta+\\"]
          and kp["tasten"]["dms-notepad"]["vorgabe"] == []
          and sorted(kp["abgemeldet"]) == sorted(kp["tasten"]) and len(kp["tasten"]) == 9
          and "Exec=alpe-dienst screenshot full" in lies(heim, NL) and lies(heim, NL + ".vor-alpe-1.1") == nl_vorher
          and "kwriteconfig6 --file kwinrc --group Effect-better-blur-dx --key WindowClasses io.github.alpe_shell.Alpe"
          in aufrufe and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == []
          and juengstes(heim)["schritte"]["kuerzel"]["status"] == "fertig",
          "F1.6 (KDE): Tasten der 9 Aktionen von 1.0 im Protokoll (eigene Tasten wie bei dms-dash), erst die Brücke entladen, "
          "dann genau diese 9 abgemeldet (nicht dms-unbekannt, nicht alpe-*), Befehlskürzel umgeschrieben mit *.vor-alpe-1.1, "
          "WindowClasses auf die neue App-ID; Sicherungen bytegleich", r.stdout + str(bus) + str(kp)[:600])
    vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
    zr = lauf(heim, "KDE", "--zurueck")
    aufrufe = attrappen_seit(vorher_a)
    check(zr.returncode == 0 and lies(heim, NL) == nl_vorher
          and "kwriteconfig6 --file kglobalshortcutsrc --group kwin --key dms-dash Meta+D\tMeta+Shift+D,Meta+Shift+D,"
              "Alpe: Dashboard" in aufrufe
          and "kwriteconfig6 --file kglobalshortcutsrc --group kwin --key dms-settings Meta+\\,,Meta+\\,,Alpe: "
              "Einstellungen" in aufrufe
          and "kwriteconfig6 --file kglobalshortcutsrc --group kwin --key dms-notepad Meta+\\\\,none,Alpe: Notizblock"
              in aufrufe
          and "jetzt den Rechner neu starten" in zr.stdout
          and len([a for a in aufrufe if a.startswith("kwriteconfig6 --file kglobalshortcutsrc")]) == 9
          and nach_rueckweg(st0, heim) == [],
          "F1.6 (KDE): Rückweg – Befehle zurück auf 1.0, die gemerkten Tasten der 9 Aktionen zurück in kglobalshortcutsrc; "
          "Baum wie vorher (bis auf Inode und Zeit der zurückgeschriebenen Datei und die bleibende *.vor-alpe-1.1)",
          zr.stdout + str(aufrufe) + str(nach_rueckweg(st0, heim)))
    check("Die Shell von 1.1" not in zr.stdout and "die Shell von 1.1 gesetzt hatte" not in zr.stdout,
          "Nr. 154 (7), B3: ohne Vorher-Vermerk der Shell hat sie nichts gesetzt – der Rückweg nennt nichts", zr.stdout[-600:])

    # Nr. 154 (7), B3: Der Rückweg setzt die alpe-*-Einträge, deren Stand die Shell vor dem Setzen vermerkt hat, über
    # kwriteconfig6 zurück (gab es den Eintrag nicht: --delete) – im aktuellen Stand (Frage 2 zu 0.1 geparkt, (b)): nur,
    # solange der Eintrag noch die von der Shell gesetzten Tasten trägt; ein danach geänderter bleibt und wird genannt.
    # Mit Abschluss-Vermerk genau die vermerkten Tasten, ohne (Fehler, Abbruch) ein Teil der gemerkten von 1.0.
    def shell_hat_gesetzt(heim, mit_vermerk):
        lauf(heim, "KDE")
        pfad = os.path.join(heim, ".config/alpe/umzug-1.1/protokoll.json")
        p = json.load(open(pfad, encoding="utf-8"))
        k = p["schritte"]["kuerzel"]
        k["shell_vorher"] = {"alpe-dash": {"roh": "Meta+Q,Meta+Q,Dashboard"}, "alpe-notepad": {"roh": None},
                             "alpe-settings": {"roh": "Meta+I,Meta+I,Einstellungen"},
                             "alpe-launcher": {"roh": "Meta+Space,Meta+Space,Starter"}}
        if mit_vermerk:
            k["shell"] = {"zeit": "2026-12-03T03:00:00", "abgemeldet": [], "genannt": [],
                          "gesetzt": {"alpe-dash": ["Meta+D", "Meta+Shift+D"], "alpe-notepad": [], "alpe-settings": ["Meta+,"]}}
        with open(pfad, "w", encoding="utf-8") as handle:             # wie die Vermerke der Shell (alpe-kwin.py)
            json.dump(p, handle, ensure_ascii=False, indent=2)
        with open(os.path.join(heim, ".config/kglobalshortcutsrc"), "a", encoding="utf-8") as handle:
            handle.write("\n[kwin]\nalpe-dash=Meta+D\\tMeta+Shift+D,Meta+Q,Dashboard\nalpe-notepad=none,none,Notizblock\n"
                         "alpe-settings=Meta+Y,Meta+I,Einstellungen\nalpe-launcher=Meta+Space,Meta+Space,Starter\n")
    for mit_vermerk in (True, False):
        heim, sich = baum("kde")
        shell_hat_gesetzt(heim, mit_vermerk)
        vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
        zr = lauf(heim, "KDE", "--zurueck")
        auf = [a for a in attrappen_seit(vorher_a) if " --key alpe-" in a]
        erwartet = ["kwriteconfig6 --file kglobalshortcutsrc --group kwin --key alpe-dash Meta+Q,Meta+Q,Dashboard"]
        if mit_vermerk:
            erwartet.append("kwriteconfig6 --file kglobalshortcutsrc --group kwin --key alpe-notepad --delete")
        check(zr.returncode == 0 and auf == erwartet
              and "Tasten, die die Shell von 1.1 gesetzt hatte, wieder wie vor dem Setzen (kglobalshortcutsrc): alpe-dash"
              in zr.stdout and "jetzt den Rechner neu starten" in zr.stdout
              and "Nach dem Setzen durch die Shell von 1.1 geändert, bleibt: " in zr.stdout
              and "alpe-settings (Meta+Y)" in zr.stdout
              and (mit_vermerk or "alpe-notepad (keine Taste)" in zr.stdout)
              and "alpe-launcher" not in zr.stdout,
              "Nr. 154 (7), B3 (%s Abschluss-Vermerk der Shell): Rückweg setzt die von der Shell gesetzten alpe-*-Einträge "
              "über kwriteconfig6 auf den vermerkten Stand (fehlte er: --delete), lässt einen danach geänderten (genannt) und "
              "einen unveränderten" % ("mit" if mit_vermerk else "ohne"), zr.stdout[-1200:] + str(auf))
        shutil.rmtree(heim, ignore_errors=True)
    # L2 nach einem Rückweg im Schritt «Kürzel» vor dem Entladen der Brücke: kein Hinweis (die Shell setzte nichts)
    heim, sich = baum("kde")
    zr = lauf(heim, "KDE", "--zurueck")
    check("Die Shell von 1.1" not in zr.stdout, "F1.6b, L2: ohne Umzug kein Hinweis auf Tasten der Shell", zr.stdout[-400:])
    shutil.rmtree(heim, ignore_errors=True)
    shutil.rmtree(heim, ignore_errors=True)

    # Abmelden scheitert (läuft KWin nicht?) → Schritt angehalten, fortsetzbar; Hyprland: nichts unter KDE-Namen
    heim, sich = baum("kde")
    r = lauf(heim, "KDE", extra={"ATTRAPPE_BUSCTL_RC_UNREGISTER": "1"})
    r2 = lauf(heim, "KDE")
    check(r.returncode == 1 and "liess sich nicht abmelden" in r.stdout and r2.returncode == 0
          and juengstes(heim)["schritte"]["kuerzel"]["status"] == "fertig" and len(kuerzel_plan(heim)["abgemeldet"]) == 9,
          "F1.6: scheitert das Abmelden, hält der Schritt an (rc 1); der nächste Lauf setzt fort", r.stdout + r2.stdout)
    heim, sich = baum("hyprland")
    vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
    r = lauf(heim, "Hyprland")
    check(r.returncode == 0 and kuerzel_plan(heim) == {"system": "hyprland"}
          and not [a for a in attrappen_seit(vorher_a) if a.startswith("busctl")],
          "F1.6 (Hyprland): Schritt «Kürzel» ohne Wirkung (Hyprland-Kürzel kommen mit F1.8), kein busctl", r.stdout)
    # eine schon vorhandene *.vor-alpe-1.1 bleibt bytegleich (keine zweite Sicherung)
    heim, sich = baum("kde")
    baeume.datei(heim, NL + ".vor-alpe-1.1", "ältere Sicherung (Testbaum)\n")
    st_v = baeume.stand(heim, [NL + ".vor-alpe-1.1"])
    r = lauf(heim, "KDE")
    check(r.returncode == 0 and baeume.unterschiede(st_v, baeume.stand(heim, [NL + ".vor-alpe-1.1"])) == []
          and (kuerzel_plan(heim).get("befehle") or [{"sicherung": "?"}])[0].get("sicherung") is None
          and "alpe-dienst" in (lies(heim, NL) or ""),
          "F1.6: eine schon vorhandene *.vor-alpe-1.1 bleibt bytegleich, umgeschrieben wird trotzdem", r.stdout)
    # Nachbesserung 1, Befund 8: eine Fensterregel in kwinrulesrc mit der App-ID von 1.0 → neue App-ID; Rückweg zurück
    heim, sich = baum("kde")
    regel = lies(heim, ".config/kwinrulesrc") + "\n[a1b2c3d4-0000-4000-8000-00000000beef]\nDescription=Alpe-Fenster\n" \
        "wmclass=dev.duxlabs.shell\nwmclassmatch=1\n"
    baeume.datei(heim, ".config/kwinrulesrc", regel)
    regel_hin = ("kwriteconfig6 --file kwinrulesrc --group a1b2c3d4-0000-4000-8000-00000000beef --key wmclass "
                 "io.github.alpe_shell.Alpe")
    regel_rueck = ("kwriteconfig6 --file kwinrulesrc --group a1b2c3d4-0000-4000-8000-00000000beef --key wmclass "
                   "dev.duxlabs.shell")
    st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
    pr = lauf(heim, "KDE", "--check")
    gleich_probe = baeume.unterschiede(st0, baeume.stand(heim)) == []
    vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
    r = lauf(heim, "KDE")
    hin = [a for a in attrappen_seit(vorher_a) if "kwinrulesrc" in a]
    sich_hin = baeume.unterschiede(st_sich, baeume.stand(heim, sich))
    baeume.datei(heim, ".config/kwinrulesrc", regel.replace("wmclass=dev.duxlabs.shell", "wmclass=io.github.alpe_shell.Alpe"))
    vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
    zr = lauf(heim, "KDE", "--zurueck")
    rueck = [a for a in attrappen_seit(vorher_a) if "kwinrulesrc" in a]
    check(pr.returncode == 0 and gleich_probe
          and "kwinrulesrc [a1b2c3d4-0000-4000-8000-00000000beef] wmclass: dev.duxlabs.shell → io.github.alpe_shell.Alpe"
          in pr.stdout
          and r.returncode == 0 and hin == [regel_hin] and rueck == [regel_rueck] and sich_hin == []
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
          "F1.6, Nachbesserung 1 und K-c: Fensterregel mit wmclass dev.duxlabs.shell → io.github.alpe_shell.Alpe; Probelauf "
          "nennt sie und ändert nichts; Rückweg zurück; Sicherungen nach Hin- und Rückweg unverändert",
          pr.stdout + r.stdout + str(hin) + str(rueck) + str(sich_hin))
    shutil.rmtree(heim, ignore_errors=True)
    # K-c: Gegenfall – wmclass inzwischen von Hand geändert → der Rückweg lässt die Regel
    heim, sich = baum("kde")
    baeume.datei(heim, ".config/kwinrulesrc", regel)
    lauf(heim, "KDE")
    baeume.datei(heim, ".config/kwinrulesrc", regel.replace("wmclass=dev.duxlabs.shell", "wmclass=meine.app"))
    vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
    zr = lauf(heim, "KDE", "--zurueck")
    rueck = [a for a in attrappen_seit(vorher_a) if "kwinrulesrc" in a]
    check(zr.returncode == 0 and rueck == [] and "wmclass=meine.app" in lies(heim, ".config/kwinrulesrc"),
          "F1.6, K-c: Rückweg lässt eine Regel, deren wmclass inzwischen von Hand geändert ist", zr.stdout + str(rueck))
    shutil.rmtree(heim, ignore_errors=True)
    # K-c: Abbruch zwischen Umstellen und Vermerk der Regel → fortgesetzt, Regel umgestellt, Rückweg zurück
    regel_stellen = 0
    for n in range(1, 400):
        heim, sich = baum("kde")
        baeume.datei(heim, ".config/kwinrulesrc", regel)
        vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
        ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        if "der Regel" not in ab.stdout:
            shutil.rmtree(heim, ignore_errors=True)
            continue
        regel_stellen += 1
        fort = lauf(heim, "KDE")
        hin = [a for a in attrappen_seit(vorher_a) if "kwinrulesrc" in a]
        regeln = kuerzel_plan(heim).get("regeln", [])
        baeume.datei(heim, ".config/kwinrulesrc",
                     regel.replace("wmclass=dev.duxlabs.shell", "wmclass=io.github.alpe_shell.Alpe"))
        vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
        zr = lauf(heim, "KDE", "--zurueck")
        rueck = [a for a in attrappen_seit(vorher_a) if "kwinrulesrc" in a]
        check(ab.returncode == 99 and fort.returncode == 0 and set(hin) == {regel_hin} and len(hin) <= 2
              and [x["status"] for x in regeln] == ["fertig"] and zr.returncode == 0 and rueck == [regel_rueck],
              "F1.6, K-c: Abbruch an Stelle %d bei der Regel in kwinrulesrc: fortgesetzt (höchstens einmal doppelt "
              "gesetzt, derselbe Wert), Rückweg zurück" % n, ab.stdout[-300:] + fort.stdout[-300:] + str(hin) + str(rueck))
        shutil.rmtree(heim, ignore_errors=True)
    check(regel_stellen >= 1, "F1.6, K-c: Abbruchstellen bei der Regel in kwinrulesrc erzwungen: %d" % regel_stellen)

    # Nachbesserung 1, Befund 4: Rückweg nach einem Abbruch im Schritt «Kürzel» und Abbruch im Rückweg selbst (KDE)
    stellen6r = 0
    for n in range(1, 400):
        heim, sich = baum("kde")
        st0 = baeume.stand(heim)
        ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        if not kuerzel_plan(heim) or juengstes(heim)["schritte"].get("kuerzel", {}).get("status") == "fertig":
            shutil.rmtree(heim, ignore_errors=True)
            continue
        stellen6r += 1
        bruecke = kuerzel_plan(heim).get("bruecke", "geplant")
        vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
        zr = lauf(heim, "KDE", "--zurueck")
        tasten_rueck = [a for a in attrappen_seit(vorher_a) if a.startswith("kwriteconfig6 --file kglobalshortcutsrc")]
        rest = nach_rueckweg(st0, heim)
        apps = os.path.join(heim, ".local/share/applications")
        # K-a: ist die Brücke nicht mehr «geplant», schreibt der Rückweg die Tasten aller neun gemerkten Aktionen zurück
        # (auch einer, die abgemeldet, aber noch nicht vermerkt ist) und sagt «neu starten»; sonst keine
        k_a = (len(tasten_rueck) == 9 and "jetzt den Rechner neu starten" in zr.stdout) if bruecke != "geplant" \
            else (tasten_rueck == [] and "neu starten" not in zr.stdout)
        check(ab.returncode == 99 and zr.returncode == 0 and rest == [] and lies(heim, NL) == nl_vorher
              and not [x for x in os.listdir(apps) if x.endswith(".neu")] and k_a,
              "F1.6, Abbruch an Stelle %d im Schritt «Kürzel», dann Rückweg: Befehle wie vorher, keine Temp-Reste, Baum wie "
              "vorher (eine neue *.vor-alpe-1.1 steht im Protokoll); Tasten zurück, sobald die Brücke nicht mehr «geplant» "
              "ist (K-a)" % n, ab.stdout[-300:] + zr.stdout[-300:] + str(rest) + bruecke + str(tasten_rueck))
        shutil.rmtree(heim, ignore_errors=True)
    check(stellen6r >= 10, "F1.6: Rückweg nach Abbrüchen im Schritt «Kürzel» erzwungen: %d" % stellen6r)
    stellen6z = 0
    for n in range(1, 400):
        heim, sich = baum("kde")
        st0 = baeume.stand(heim)
        lauf(heim, "KDE")
        ab = lauf(heim, "KDE", "--zurueck", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        stellen6z += 1
        fort = lauf(heim, "KDE", "--zurueck")
        rest = nach_rueckweg(st0, heim)
        check(ab.returncode == 99 and fort.returncode == 0 and rest == [] and lies(heim, NL) == nl_vorher,
              "F1.6/KDE, Rückweg mit Abbruch an Stelle %d: fortgesetzt, Baum wie vorher" % n,
              ab.stdout[-300:] + fort.stdout[-300:] + str(rest))
        shutil.rmtree(heim, ignore_errors=True)
    check(stellen6z >= 10, "F1.6: Abbruchstellen im Rückweg unter KDE erzwungen: %d" % stellen6z)

    # Abbruch an jeder Stelle des Schritts «Kürzel»: fortgesetzt, jede Aktion genau einmal abgemeldet, keine Temp-Reste
    stellen6 = 0
    for n in range(1, 400):
        heim, sich = baum("kde")
        vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
        ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        if not kuerzel_plan(heim) or juengstes(heim)["schritte"].get("kuerzel", {}).get("status") == "fertig":
            # nur Stellen im Schritt «Kürzel» (die danach liegen im Schritt «Dienste»; Textauflage zu F1.6a-n1)
            shutil.rmtree(heim, ignore_errors=True)
            continue
        stellen6 += 1
        fort = lauf(heim, "KDE")
        unreg = [a for a in attrappen_seit(vorher_a) if " unregister " in a]
        apps = os.path.join(heim, ".local/share/applications")
        # Abmelden ist wiederholbar: bricht der Lauf zwischen dem Abmelden und dem Vermerk ab, meldet der nächste die eine
        # Aktion nochmals ab – höchstens eine doppelt
        check(ab.returncode == 99 and fort.returncode == 0 and len(set(unreg)) == 9 and len(unreg) <= 10
              and not [x for x in os.listdir(apps) if x.endswith(".neu")] and "alpe-dienst" in lies(heim, NL),
              "F1.6, Abbruch an Stelle %d im Schritt «Kürzel»: fortgesetzt, alle 9 Aktionen abgemeldet (höchstens eine "
              "doppelt), keine Temp-Reste" % n, ab.stdout[-300:] + fort.stdout[-300:] + str(unreg))
        shutil.rmtree(heim, ignore_errors=True)
    else:
        check(False, "F1.6: Abbruchschleife endete nicht")
    check(stellen6 >= 10, "F1.6: Abbruchstellen im Schritt «Kürzel» erzwungen: %d" % stellen6)
    g.keine_fremden_aufrufe(__file__)
    g.keine_falle(__file__)
finally:
    g.aufraeumen()

g.schluss()
