#!/usr/bin/env python3
"""Alpe: Umzug 1.0 → 1.1 (F1; Plan 7, 7.9, 7.10, 0.8 Nr. 152) – Schritt 4, WirePlumber (F1.4; Plan 7.2 Schritt 4, 7.7;
0.8 Nr. 73, 154 (2)). Teil von tests/test_umzug_*.py (vorher eine Datei tests/test_umzug.py; Gerüst und gemeinsame
Helfer in tests/umzug_gemeinsam.py).

    bash tools/test.sh                      (gibt dem Test ein eigenes Temp-HOME und eine eigene Temp-Wurzel)
    env HOME="$(mktemp -d)" python3 tests/test_umzug_wireplumber.py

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

    # ==== F1.4: WirePlumber (Plan 7.2 Schritt 4, 7.7; 0.8 Nr. 73) ====================================================
    # Teil 1 (Nachtlauf vom 07.12.2026): WA, WN, INHALT_NEU, das robuste lies, wp_baum, wp_da und leer_wurzel stehen im
    # Wortlaut in tests/umzug_gemeinsam.py (Modulebene bzw. aufbau())

    probe_text = {"nur_alt": "51-dms-audio-aliases.conf → 51-alpe-audio-aliases.conf", "nur_neu": "schon unter dem neuen Namen",
                  "beide": "liegen beide da", "keine": None}
    for fall in ("nur_alt", "nur_neu", "beide", "keine"):
        heim, sich = wp_baum(fall)
        alt_inhalt = lies(heim, WA) if os.path.exists(os.path.join(heim, WA)) else None
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        pr = lauf(heim, "KDE", "--check")
        gleich_probe = baeume.unterschiede(st0, baeume.stand(heim)) == []
        r = lauf(heim, "KDE")
        d4 = juengstes(heim)["schritte"].get("dateien", {})
        wp = d4.get("wireplumber") or {}
        nachher = wp_da(heim)
        st1 = baeume.stand(heim)
        r2 = lauf(heim, "KDE")
        zweiter = [u for u in baeume.unterschiede(ohne_eigene(st1), ohne_eigene(baeume.stand(heim)))]
        erwartet = {"nur_alt": [WN], "nur_neu": [WN], "beide": [WN], "keine": []}[fall]
        inhalt_ok = {"nur_alt": lambda: lies(heim, WN) == alt_inhalt, "nur_neu": lambda: True,
                     "beide": lambda: lies(heim, WN) == INHALT_NEU, "keine": lambda: True}[fall]()
        check(pr.returncode == 0 and gleich_probe and (probe_text[fall] in pr.stdout if probe_text[fall]
                                                       else "WirePlumber" not in pr.stdout)
              and r.returncode == 0 and wp.get("fall") == fall and wp.get("status") == "fertig" and nachher == erwartet
              and inhalt_ok and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == []
              and r2.returncode == 0 and zweiter == [],
              "F1.4, Fall «%s»: Probelauf nennt es und ändert nichts; danach höchstens eine Datei (%s), Inhalt unverändert; "
              "Sicherungen bytegleich; ein zweiter Lauf ändert nichts" % (fall, nachher), pr.stdout + r.stdout + str(zweiter))
        if fall == "beide":
            with tarfile.open(os.path.join(heim, U, "sicherung.tar.gz"), "r:gz") as tar:
                im_archiv = tar.extractfile(WA).read().decode() == alt_inhalt
            check(im_archiv and wp.get("sicherung") == "archiv",
                  "F1.4, Fall «beide»: die alte Datei liegt mit gleichem Inhalt im Archiv, bevor sie entfernt wird", wp)
        zr = lauf(heim, "KDE", "--zurueck")
        rest = nach_rueckweg(st0, heim)
        zurueck_ok = {"nur_alt": lambda: wp_da(heim) == [WA] and lies(heim, WA) == alt_inhalt,
                      "nur_neu": lambda: wp_da(heim) == [WN],
                      "beide": lambda: wp_da(heim) == [WA] and lies(heim, WA) == alt_inhalt
                      and lies(heim, WN + ".vor-umzug") == INHALT_NEU,
                      "keine": lambda: wp_da(heim) == []}[fall]()
        was = {"nur_alt": "Rückweg benennt die Datei zurück auf den alten Namen",
               "nur_neu": "Rückweg lässt die schon vorher neue Datei stehen",
               "beide": "Rückweg holt die alte aus der Sicherung, sichert die neue als *.vor-umzug und entfernt sie",
               "keine": "Rückweg lässt den Ordner ohne Datei"}[fall]
        check(zr.returncode == 0 and zurueck_ok and rest == []
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.4, Fall «%s»: %s; höchstens eine Datei, Baum wie vorher, Sicherungen bytegleich" % (fall, was),
              zr.stdout + str(rest) + str(wp_da(heim)))

    # Rückweg im aktuellen Stand: Gerätenamen, die 1.1 nach dem Umzug vergeben hat, bleiben (Plan 7.7)
    heim, sich = wp_baum("nur_alt", "hyprland")
    lauf(heim, "Hyprland")
    baeume.datei(heim, WN, "-- Gerätename von 1.1 nach dem Umzug (Testbaum)\n")
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(zr.returncode == 0 and wp_da(heim) == [WA] and "nach dem Umzug" in lies(heim, WA),
          "F1.4: Rückweg benennt im aktuellen Stand zurück – nach dem Umzug vergebene Gerätenamen bleiben", zr.stdout)

    # A2 zu F1.4: Fall «keine», nach dem Umzug legt 1.1 die neue Datei an – der Rückweg benennt sie auf den alten Namen
    heim, sich = wp_baum("keine")
    lauf(heim, "KDE")
    baeume.datei(heim, WN, "-- Gerätename von 1.1 (Testbaum)\n")
    zr = lauf(heim, "KDE", "--zurueck")
    check(zr.returncode == 0 and wp_da(heim) == [WA] and "von 1.1" in lies(heim, WA),
          "A2: Fall «keine», nach dem Umzug von 1.1 angelegt – der Rückweg benennt sie auf den alten Namen (Plan 7.7)",
          zr.stdout)
    # Wahl (3): Fall «nur_alt», 1.0 schrieb die alte nach dem Umzug neu – der Rückweg benennt nichts um, nennt beide
    heim, sich = wp_baum("nur_alt")
    lauf(heim, "KDE")
    baeume.datei(heim, WA, "-- von 1.0 nach dem Umzug neu geschrieben (Testbaum)\n")
    vorher_beide = {n: lies(heim, n) for n in (WA, WN)}
    zr = lauf(heim, "KDE", "--zurueck")
    check(zr.returncode == 0 and "liegen beide da" in zr.stdout and wp_da(heim) == [WA, WN]
          and {n: lies(heim, n) for n in (WA, WN)} == vorher_beide,
          "Wahl (3) zu F1.4: liegen beim Rückweg beide da, benennt er nichts um, nennt beide, ändert keine (rc 0)", zr.stdout)
    # A3: Fall «beide», die alte Datei ist ein Verweis – gleich im Archiv, also über das Archiv; der Rückweg legt den
    # Verweis als Verweis zurück
    heim, sich = baum("hyprland")
    baeume.datei(heim, "dotfiles-wp/51-dms-audio-aliases.conf", "-- Dotfiles (Testbaum)\n")
    os.remove(os.path.join(heim, WA))
    baeume.verweis(heim, WA, os.path.join(heim, "dotfiles-wp/51-dms-audio-aliases.conf"))
    baeume.datei(heim, WN, INHALT_NEU)
    st0 = baeume.stand(heim)
    lauf(heim, "Hyprland")
    wp = juengstes(heim)["schritte"]["dateien"].get("wireplumber") or {}
    weg = wp_da(heim) == [WN]
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(weg and wp.get("sicherung") == "archiv" and zr.returncode == 0 and os.path.islink(os.path.join(heim, WA))
          and os.readlink(os.path.join(heim, WA)) == os.path.join(heim, "dotfiles-wp/51-dms-audio-aliases.conf")
          and nach_rueckweg(st0, heim) == [],
          "A3: alte Datei als Verweis im Fall «beide» – über das Archiv (gleicher linkname), der Rückweg legt den Verweis "
          "als Verweis zurück; Baum wie vorher", zr.stdout + str(wp) + str(nach_rueckweg(st0, heim)))

    # A1: Fall «beide», die alte weicht vom Archiv ab (nach Schritt 2 geändert) → vorher *.vor-umzug daneben; Abbruch an
    # jeder Stelle; eine schon vorhandene, abweichende *.vor-umzug hält den Schritt an; Rückweg über *.vor-umzug
    # (leer_wurzel legt aufbau() an)

    def wp_abweichend(art="kde"):
        heim, sich = wp_baum("beide", art)
        lauf(heim, "KDE", extra={"ALPE_UMZUG_WURZEL": leer_wurzel})       # hält bei Schritt 3, Archiv mit der alten
        baeume.datei(heim, WA, "-- nach dem Sichern geändert (Testbaum)\n")
        return heim, sich
    heim, sich = wp_abweichend()
    st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
    r = lauf(heim, "KDE")
    wp = juengstes(heim)["schritte"]["dateien"].get("wireplumber") or {}
    vor = WA + ".vor-umzug"
    zr = lauf(heim, "KDE", "--zurueck")
    rest = [u for u in nach_rueckweg(st0, heim) if u not in ("neu: " + vor, "geändert (Inode): " + WA)]
    check(r.returncode == 0 and wp.get("sicherung") == vor and zr.returncode == 0 and wp_da(heim) == [WA]
          and lies(heim, WA) == "-- nach dem Sichern geändert (Testbaum)\n" and lies(heim, vor) == lies(heim, WA)
          and rest == [] and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
          "A1: alte Datei weicht vom Archiv ab – vorher als *.vor-umzug gesichert, dann entfernt; der Rückweg holt sie "
          "aus der *.vor-umzug zurück; Sicherungen bytegleich", r.stdout + zr.stdout + str(rest))
    heim, sich = wp_abweichend("hyprland")
    baeume.datei(heim, WA + ".vor-umzug", "-- eine ältere, andere Sicherung (Testbaum)\n")
    st_v = baeume.stand(heim, [WA + ".vor-umzug"])
    r = lauf(heim, "KDE")
    check(r.returncode == 1 and "nichts entfernt" in r.stdout and wp_da(heim) == [WA, WN]
          and juengstes(heim)["schritte"]["dateien"].get("status") == "fehler"
          and baeume.unterschiede(st_v, baeume.stand(heim, [WA + ".vor-umzug"])) == [],
          "A1: eine schon vorhandene, abweichende *.vor-umzug hält Schritt 4 an (rc 1, nichts entfernt, sie bleibt "
          "bytegleich)", r.stdout)
    stellen_v = 0
    for n in range(1, 400):
        heim, sich = wp_abweichend()
        st_sich = baeume.stand(heim, sich)
        ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        if (juengstes(heim)["schritte"].get("dateien", {}).get("wireplumber") or {}).get("status") != "geplant":
            shutil.rmtree(heim, ignore_errors=True)
            continue
        stellen_v += 1
        fort = lauf(heim, "KDE")
        check(ab.returncode == 99 and fort.returncode == 0 and wp_da(heim) == [WN]
              and lies(heim, WA + ".vor-umzug") == "-- nach dem Sichern geändert (Testbaum)\n"
              and not [x for x in os.listdir(os.path.join(heim, WP)) if x.endswith(".neu")]
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "A1: Weg über *.vor-umzug, Abbruch an Stelle %d: fortgesetzt, Sicherung vollständig, keine Temp-Reste" % n,
              ab.stdout[-300:] + fort.stdout[-300:])
        shutil.rmtree(heim, ignore_errors=True)
    else:
        check(False, "A1: Abbruchschleife endete nicht")
    check(stellen_v >= 3, "A1: Abbruchstellen auf dem Weg über *.vor-umzug erzwungen: %d" % stellen_v)

    # Abbruch an jeder Stelle im Fall «beide» (Hinweg), dann fortgesetzt: nie ein halber Stand, Sicherungen bytegleich
    stellen_wp = 0
    for n in range(1, 400):
        heim, sich = wp_baum("beide")
        st_sich = baeume.stand(heim, sich)
        ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        if "51-dms-audio-aliases.conf" not in ab.stdout and "WirePlumber" not in ab.stdout \
                and juengstes(heim)["schritte"].get("dateien", {}).get("wireplumber") is None:
            shutil.rmtree(heim, ignore_errors=True)
            continue
        stellen_wp += 1
        zwischen = wp_da(heim)
        fort = lauf(heim, "KDE")
        check(ab.returncode == 99 and zwischen in ([WA, WN], [WN]) and fort.returncode == 0 and wp_da(heim) == [WN]
              and lies(heim, WN) == INHALT_NEU and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.4, Fall «beide», Abbruch an Stelle %d: Zwischenstand %s, der nächste Lauf setzt fort, danach nur die neue; "
              "Sicherungen bytegleich" % (n, zwischen), ab.stdout[-300:] + fort.stdout[-300:])
        shutil.rmtree(heim, ignore_errors=True)
    else:
        check(False, "F1.4: Abbruchschleife «beide» endete nicht")
    check(stellen_wp >= 3, "F1.4: Abbruchstellen im WirePlumber-Teil (Fall «beide») erzwungen: %d" % stellen_wp)

    # Abbruch an jeder Stelle des Rückwegs im Fall «beide»: der nächste Rückweg setzt fort, Baum wie vorher
    stellen_zr = 0
    for n in range(1, 200):
        heim, sich = wp_baum("beide", "hyprland")
        st0 = baeume.stand(heim)
        lauf(heim, "Hyprland")
        ab = lauf(heim, "Hyprland", "--zurueck", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        stellen_zr += 1
        fort = lauf(heim, "Hyprland", "--zurueck")
        rest = nach_rueckweg(st0, heim)
        check(ab.returncode == 99 and fort.returncode == 0 and rest == [] and wp_da(heim) == [WA],
              "F1.4, Fall «beide», Rückweg mit Abbruch an Stelle %d: fortgesetzt, Baum wie vorher, nur die alte Datei" % n,
              ab.stdout[-300:] + fort.stdout[-300:] + str(rest))
        shutil.rmtree(heim, ignore_errors=True)
    else:
        check(False, "F1.4: Abbruchschleife im Rückweg endete nicht")
    check(stellen_zr >= 3, "F1.4: Abbruchstellen im Rückweg (Fall «beide») erzwungen: %d" % stellen_zr)

    # Nr. 154 (2), erweitert Nr. 152 (8): --nur-dateien benennt im Fall «nur alt» ebenfalls um und vermerkt es; der
    # Rückweg nach --nur-dateien benennt zurück; Sicherungen bytegleich
    heim, sich = wp_baum("nur_alt")
    st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
    alt_inhalt = lies(heim, WA)
    nd = lauf(heim, "KDE", "--nur-dateien")
    d4 = juengstes(heim)["schritte"].get("dateien", {})
    wp = d4.get("wireplumber") or {}
    nach_nd = wp_da(heim)
    zr = lauf(heim, "KDE", "--zurueck")
    check(nd.returncode == 0 and nach_nd == [WN] and d4.get("status") == "nur_dateien" and wp.get("nur_dateien") is True
          and wp.get("fall") == "nur_alt" and wp.get("status") == "fertig" and zr.returncode == 0
          and wp_da(heim) == [WA] and lies(heim, WA) == alt_inhalt and nach_rueckweg(st0, heim) == []
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
          "Nr. 154 (2): --nur-dateien benennt im Fall «nur alt» um und vermerkt es («nur_dateien» im Plan); der Rückweg "
          "nach --nur-dateien benennt zurück, Baum wie vorher, Sicherungen bytegleich",
          nd.stdout + zr.stdout + str(wp) + str(nach_nd) + str(nach_rueckweg(st0, heim)))
    # … in den Fällen «beide» und «nur neu» lässt --nur-dateien WirePlumber, wie es ist (kein Plan)
    for fall in ("beide", "nur_neu"):
        heim, sich = wp_baum(fall)
        vorher = {n: lies(heim, n) for n in (WA, WN)}
        nd = lauf(heim, "KDE", "--nur-dateien")
        check(nd.returncode == 0 and {n: lies(heim, n) for n in (WA, WN)} == vorher
              and "wireplumber" not in juengstes(heim)["schritte"]["dateien"],
              "Nr. 154 (2): --nur-dateien im Fall «%s» lässt WirePlumber unverändert (kein Plan)" % fall, nd.stdout)
    # … schreibt 1.0 (nach einem Neustart wieder aktiv) den alten Namen danach neu, macht der volle Umzug daraus den Fall
    # «beide»: danach liegt nur die neue; der Rückweg holt die alte (Stand von 1.0) und sichert die neue als *.vor-umzug
    heim, sich = wp_baum("nur_alt")
    st_sich = baeume.stand(heim, sich)
    lauf(heim, "KDE", "--nur-dateien")
    baeume.datei(heim, WA, "-- von 1.0 nach --nur-dateien neu geschrieben (Testbaum)\n")
    pr = lauf(heim, "KDE", "--check")
    r = lauf(heim, "KDE")
    wp = juengstes(heim)["schritte"]["dateien"].get("wireplumber") or {}
    nach_r = wp_da(heim)
    zr = lauf(heim, "KDE", "--zurueck")
    check("liegen beide da" in pr.stdout and r.returncode == 0 and nach_r == [WN] and wp.get("fall") == "beide"
          and wp.get("nach_nur_dateien") is True and wp.get("status") == "fertig" and zr.returncode == 0
          and wp_da(heim) == [WA] and lies(heim, WA) == "-- von 1.0 nach --nur-dateien neu geschrieben (Testbaum)\n"
          and os.path.isfile(os.path.join(heim, WN + ".vor-umzug"))
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
          "Nr. 154 (2): alte Datei nach --nur-dateien von 1.0 neu geschrieben – der volle Umzug führt den Fall «beide» "
          "(nie beide im Ordner), der Rückweg holt die alte und sichert die neue als *.vor-umzug",
          pr.stdout[-600:] + r.stdout[-600:] + zr.stdout[-600:] + str(wp))
    # … Abbruch an jeder Stelle von --nur-dateien im Fall «nur alt»: der nächste Aufruf (oder der volle Umzug) setzt fort,
    # nie beide Dateien
    stellen_nd = 0
    for n in range(1, 200):
        heim, sich = wp_baum("nur_alt")
        st_sich = baeume.stand(heim, sich)
        ab = lauf(heim, "KDE", "--nur-dateien", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode != 99:
            break
        if (juengstes(heim)["schritte"].get("dateien", {}).get("wireplumber") or {}).get("status") != "geplant":
            shutil.rmtree(heim, ignore_errors=True)
            continue
        stellen_nd += 1
        zwischen = wp_da(heim)
        fort = lauf(heim, "KDE")
        check(zwischen in ([WA], [WA, WN], [WN]) and fort.returncode == 0 and wp_da(heim) == [WN]
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "Nr. 154 (2): --nur-dateien mit Abbruch an Stelle %d (Zwischenstand %s): der volle Umzug setzt fort, danach "
              "nur die neue; Sicherungen bytegleich" % (n, zwischen), ab.stdout[-300:] + fort.stdout[-300:])
        shutil.rmtree(heim, ignore_errors=True)
    else:
        check(False, "Nr. 154 (2): Abbruchschleife von --nur-dateien endete nicht")
    check(stellen_nd >= 2, "Nr. 154 (2): Abbruchstellen im WirePlumber-Teil von --nur-dateien erzwungen: %d" % stellen_nd)
    heim, sich = wp_baum("nur_alt", "hyprland")
    os.rename(os.path.join(heim, WP), os.path.join(heim, "dotfiles-wp"))
    baeume.verweis(heim, WP, os.path.join(heim, "dotfiles-wp"))
    st_ziel = baeume.stand(heim, ["dotfiles-wp"])
    r = lauf(heim, "Hyprland")
    check(r.returncode == 4 and "wireplumber.conf.d ist ein Verweis" in r.stdout
          and baeume.unterschiede(st_ziel, baeume.stand(heim, ["dotfiles-wp"])) == [],
          "F1.4: wireplumber.conf.d als Ordner-Verweis – Schritt 4 wartet, nichts umbenannt (Nr. 153 (5))", r.stdout)

    # Die Shell schreibt und liest nur noch den neuen Namen (AudioService.qml); die Ausnahme der Namensliste ist weg
    audio = open(os.path.join(REPO, "shell/Services/AudioService.qml"), encoding="utf-8").read()
    ausnahmen = open(os.path.join(REPO, "tools/namen-ausnahmen.txt"), encoding="utf-8").read()
    check("51-dms-audio-aliases" not in audio and audio.count("/wireplumber/wireplumber.conf.d/51-alpe-audio-aliases.conf") == 1
          and "51-dms-audio-aliases" not in ausnahmen,
          "F1.4: AudioService.qml nur mit 51-alpe-audio-aliases.conf, Eintrag der Ausnahmeliste (Frist F1) entfernt")
    g.keine_fremden_aufrufe(__file__)
    g.keine_falle(__file__)
finally:
    g.aufraeumen()

g.schluss()
