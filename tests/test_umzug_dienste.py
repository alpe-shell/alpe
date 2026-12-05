#!/usr/bin/env python3
"""Alpe: Umzug 1.0 → 1.1 (F1; Plan 7, 7.9, 7.10, 0.8 Nr. 152) – Schritt «Dienste» (F1.7; Plan 7.2 Schritt 7; Nr. 152 (3),
(6), (7), 153 (2), (8), (9)). Teil von tests/test_umzug_*.py (vorher eine Datei tests/test_umzug.py; Gerüst und
gemeinsame Helfer in tests/umzug_gemeinsam.py).

    bash tools/test.sh                      (gibt dem Test ein eigenes Temp-HOME und eine eigene Temp-Wurzel)
    env HOME="$(mktemp -d)" python3 tests/test_umzug_dienste.py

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

    # ==== F1.7: Dienste (Plan 7.2 Schritt 7; Nr. 152 (3), (6), (7), 153 (2); Auftrag 1.2) ================================
    SD = ".config/systemd/user"
    kde_inhalt = subprocess.run(["bash", "-c", 'eval "$(grep -A2 "^DROPIN_INHALT=" "$1")"; printf "%s\\n" "$DROPIN_INHALT"',
                                 "x", os.path.join(REPO, "tools/kde-sitzung.sh")], capture_output=True, text=True,
                                timeout=30, env={"PATH": "/usr/bin:/bin"}).stdout

    def dienste_plan(heim):
        return juengstes(heim).get("schritte", {}).get("dienste", {}).get("plan") or {}

    heim, sich = baum("kde")
    st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
    dropins_vorher = {n: lies(heim, SD + "/dms.service.d/" + n) for n in ("thema.conf", "zz-alpe-name.conf",
                                                                         "zz-alpe-backend.conf")}
    pr = lauf(heim, "KDE", "--check")
    gleich_probe = baeume.unterschiede(st0, baeume.stand(heim)) == []
    vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
    r = lauf(heim, "KDE")
    aufrufe = attrappen_seit(vorher_a)
    wants_neu = os.path.join(heim, SD, "graphical-session.target.wants/alpe.service")
    check(pr.returncode == 0 and gleich_probe and "graphical-session.target.wants/dms.service" in pr.stdout
          and "nicht übernommen (nur genannt): Environment=QT_QPA_PLATFORMTHEME_QT6=kde" in pr.stdout
          # F1.13 c): zz-alpe-name.conf (install.sh) und zz-alpe-backend.conf (backend.sh) von 1.0 – je eine Zeile;
          # Durchsicht des Maintainers (Nr. 155): ohne ExecStart «Eintrag von 1.0 (install.sh)», mit «Startbefehl»
          and pr.stdout.count("    Startbefehl von 1.0, entfällt – 1.1 startet aus dem Paket") == 1
          and pr.stdout.count("    Eintrag von 1.0 (install.sh), entfällt") == 1
          and "MALLOC_ARENA_MAX" not in pr.stdout and "eigener Bau aus 1.0" not in pr.stdout
          and "kde.conf wird angelegt" in pr.stdout
          and "plasma-plasmashell.service: maskiert" in pr.stdout
          and "ohne --jetzt kein «systemctl start», «stop» oder «daemon-reload»" in pr.stdout
          and "Wirksam ab dem nächsten Neustart des Rechners" in pr.stdout
          and "übernommen in kde.conf: Environment=QT_QPA_PLATFORMTHEME=kde" in pr.stdout,
          "F1.7 (KDE): Probelauf nennt Verweise, Drop-ins samt nicht übernommener Zeilen und eigenem Bau, kde.conf, die "
          "Maske und was ohne --jetzt gemeldet wird; ändert nichts", pr.stdout)
    check(r.returncode == 0 and os.path.islink(wants_neu) and os.readlink(wants_neu) == "/usr/lib/systemd/user/alpe.service"
          and not os.path.lexists(os.path.join(heim, SD, "graphical-session.target.wants/dms.service"))
          and not os.path.lexists(os.path.join(heim, SD, "dms.service.d"))
          and kde_inhalt.startswith("# Angelegt von «alpe kde ein»") and lies(heim, SD + "/alpe.service.d/kde.conf") == kde_inhalt
          and not any(a.startswith("systemctl") for a in aufrufe) and "Wirksam ab dem nächsten Neustart" in r.stdout
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == []
          and os.path.islink(os.path.join(heim, SD, "plasma-plasmashell.service")),
          "F1.7 (KDE): dms.service → alpe.service in graphical-session.target.wants, Drop-ins von 1.0 weg (im Archiv), "
          "kde.conf genau mit DROPIN_INHALT aus kde-sitzung.sh; kein systemctl (kein start, stop, daemon-reload); Maske "
          "bleibt; Sicherungen bytegleich", r.stdout + str(aufrufe))
    zr = lauf(heim, "KDE", "--zurueck")
    check(zr.returncode == 0 and not os.path.lexists(wants_neu)
          and os.path.islink(os.path.join(heim, SD, "graphical-session.target.wants/dms.service"))
          and {n: lies(heim, SD + "/dms.service.d/" + n) for n in dropins_vorher} == dropins_vorher
          and not os.path.lexists(os.path.join(heim, SD, "alpe.service.d")) and nach_rueckweg(st0, heim) == [],
          "F1.7 (KDE): Rückweg – alpe.service-Verweis weg, dms.service und die Drop-ins aus dem Archiv zurück, die vom "
          "Umzug angelegte kde.conf weg; Baum wie vorher", zr.stdout + str(nach_rueckweg(st0, heim)))

    # Hyprland: hyprland-session.target, Drop-in von bootstrap.sh mit eigenem Bau (nur genannt), keine kde.conf
    heim, sich = baum("hyprland")
    r = lauf(heim, "Hyprland")
    wants_h = os.path.join(heim, SD, "hyprland-session.target.wants/alpe.service")
    check(r.returncode == 0 and os.path.islink(wants_h)
          # zz-alpe-name.conf (install.sh, in beiden Bäumen; ohne ExecStart) und alpe.conf (bootstrap.sh) – je eine Zeile
          and r.stdout.count("Startbefehl von 1.0, entfällt – 1.1 startet aus dem Paket") == 1
          and r.stdout.count("Eintrag von 1.0 (install.sh), entfällt") == 1
          and "eigener Bau aus 1.0" not in r.stdout
          and not os.path.lexists(os.path.join(heim, SD, "alpe.service.d"))
          and dienste_plan(heim).get("kde_conf") is None,
          "F1.7 (Hyprland): hyprland-session.target.wants/alpe.service; der Drop-in von bootstrap.sh (Start aus "
          "~/dux-shell/quickshell) heisst «Startbefehl von 1.0, entfällt» (F1.13 c), keine kde.conf", r.stdout)
    # F1.13 c): eine Zeile, die von der Form der Werkzeuge von 1.0 abweicht (hier ein zusätzlicher Schalter), bleibt einzeln
    # als eigener Bau genannt, mit dem Hinweis auf «alpe entwicklung ein»; dann keine Zeile «Startbefehl von 1.0»
    heim, sich = baum("hyprland")
    abw = "ExecStart=/usr/bin/dms -c %s run --session --verbose" % os.path.join(heim, "dux-shell/quickshell")
    baeume.datei(heim, SD + "/dms.service.d/alpe.conf", "[Service]\nExecStart=\n%s\n" % abw)
    pr = lauf(heim, "Hyprland", "--check")
    i_conf = pr.stdout.find("Drop-in ~/%s/dms.service.d/alpe.conf" % SD)
    unter_conf = pr.stdout[i_conf:].split("\n    Drop-in ", 1)[0] if i_conf >= 0 else ""
    check(pr.returncode == 0 and "eigener Bau aus 1.0 (nur genannt; wer weiter entwickelt: «alpe entwicklung ein»): "
          + abw in unter_conf and "Startbefehl von 1.0" not in unter_conf
          and pr.stdout.count("Startbefehl von 1.0, entfällt – 1.1 startet aus dem Paket") == 0
          and pr.stdout.count("Eintrag von 1.0 (install.sh), entfällt") == 1,
          "F1.13 c): eine abweichende Startzeile im Drop-in heisst «eigener Bau» mit dem Hinweis auf «alpe entwicklung "
          "ein»; dort keine Zeile «Startbefehl von 1.0»; zz-alpe-name.conf heisst «Eintrag von 1.0 (install.sh)» (Nr. 155)",
          pr.stdout[-1500:])

    # Eine vorhandene kde.conf bleibt (genannt) und auch nach dem Rückweg; eine nach dem Umzug geänderte ebenso
    heim, sich = baum("kde")
    baeume.datei(heim, SD + "/alpe.service.d/kde.conf", "[Service]\nEnvironment=QT_QPA_PLATFORMTHEME=kde\n# eigene\n")
    st_k = baeume.stand(heim, [SD + "/alpe.service.d"])
    r = lauf(heim, "KDE")
    zr = lauf(heim, "KDE", "--zurueck")
    check(r.returncode == 0 and "liegt schon da – bleibt" in r.stdout and dienste_plan(heim).get("kde_conf") == "vorhanden"
          and zr.returncode == 0 and baeume.unterschiede(st_k, baeume.stand(heim, [SD + "/alpe.service.d"])) == [],
          "F1.7: eine vorhandene kde.conf bleibt unverändert und wird genannt, auch nach dem Rückweg (Nr. 153 (2))",
          r.stdout + zr.stdout)
    heim, sich = baum("kde")
    lauf(heim, "KDE")
    baeume.datei(heim, SD + "/alpe.service.d/kde.conf", kde_inhalt + "# danach geändert\n")
    zr = lauf(heim, "KDE", "--zurueck")
    check(zr.returncode == 0 and "seit dem Umzug geändert – bleibt" in zr.stdout
          and "# danach geändert" in lies(heim, SD + "/alpe.service.d/kde.conf"),
          "F1.7: eine nach dem Umzug geänderte kde.conf entfernt der Rückweg nicht", zr.stdout)

    # Drop-in nach dem Sichern geändert → nicht entfernt, angehalten; Ordner-Verweis auf einen .wants-Ordner → wartet
    heim, sich = baum("kde")
    lauf(heim, "KDE", extra={"ALPE_UMZUG_WURZEL": leer_wurzel})
    baeume.datei(heim, SD + "/dms.service.d/thema.conf", "[Service]\nEnvironment=GEAENDERT=1\n")
    r = lauf(heim, "KDE")
    check(r.returncode == 1 and "nicht unverändert im Archiv" in r.stdout
          and os.path.isfile(os.path.join(heim, SD, "dms.service.d/thema.conf")),
          "F1.7: ein nach dem Sichern geänderter Drop-in wird nicht entfernt (angehalten)", r.stdout)
    heim, sich = baum("kde")
    os.rename(os.path.join(heim, SD, "graphical-session.target.wants"), os.path.join(heim, "dotfiles-wants"))
    baeume.verweis(heim, SD + "/graphical-session.target.wants", os.path.join(heim, "dotfiles-wants"))
    st_z = baeume.stand(heim, ["dotfiles-wants", SD + "/dms.service.d"])
    r = lauf(heim, "KDE")
    check(r.returncode == 4 and juengstes(heim)["schritte"].get("dienste", {}).get("wartet_auf") == "Verweis"
          and baeume.unterschiede(st_z, baeume.stand(heim, ["dotfiles-wants", SD + "/dms.service.d"])) == [],
          "F1.7: .wants-Ordner als Verweis – Schritt «Dienste» wartet, nichts geändert", r.stdout)

    # --jetzt: nur an einem Terminal (Pseudo-Terminal) und nach Rückfrage – «n»: kein systemctl; «j»: daemon-reload, dann
    # start alpe.service über die Attrappe (dms.service hält systemd über Conflicts= an)
    # (lauf_pty steht im Wortlaut in tests/umzug_gemeinsam.py)
    # Nachbesserung 1: kein eigenes «stop dms.service» (Conflicts= hält es an) – nur daemon-reload, dann start
    for antwort, erwartet, rc_soll in (("n", [], 0),
                                       ("j", ["systemctl --user daemon-reload", "systemctl --user start alpe.service"], 0)):
        heim, sich = baum("kde")
        vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
        rc, aus = lauf_pty(heim, antwort, "--jetzt")
        aufrufe = [a for a in attrappen_seit(vorher_a) if a.startswith("systemctl")]
        check(rc == rc_soll and "Jetzt umschalten?" in aus and aufrufe == erwartet
              and juengstes(heim)["schritte"]["dienste"]["status"] == "fertig"
              # F1.13 b): «Nächste Handgriffe» erst nach der Rückfrage, einmal; nach «j» ohne Neustart
              and aus.count("Nächste Handgriffe:") == 1 and aus.index("Jetzt umschalten?") < aus.index("Nächste Handgriffe:")
              and ("  1. Alpe 1.1 läuft schon (umgeschaltet mit «--jetzt»)" in aus if erwartet
                   else "  1. Den Rechner neu starten" in aus),
              "F1.7: --jetzt am (Pseudo-)Terminal, Antwort «%s» – %s" % (
                  antwort, "nichts umgeschaltet" if not erwartet else "daemon-reload, dann nur start alpe.service (kein "
                                                                       "eigenes stop dms.service)"),
              aus[-600:] + str(aufrufe))
        # B3 zu F1.10b (bis zum Entscheid (b)): im selben Start lehnt «aufraeumen» ab, ausser nach «--jetzt» mit «j»
        gleich = {"ALPE_UMZUG_BOOT_ID": "boot-umzug"}
        st_j = baeume.stand(heim)
        ac = lauf(heim, "KDE", "aufraeumen", "--check", extra=gleich)
        rc_a, aus_a = lauf_pty(heim, "n", "aufraeumen", extra=gleich)
        p = juengstes(heim)
        if erwartet:
            ok = (ac.returncode == 0 and "lehnte jetzt ab" not in ac.stdout and p.get("umgeschaltet")
                  and rc_a == 0 and "Diese Einträge entfernen?" in aus_a and "Nichts entfernt." in aus_a)
        else:
            ok = (ac.returncode == 0 and "Wird entfernt" in ac.stdout
                  and "«alpe umzug aufraeumen» lehnte jetzt ab (Rückgabewert 1): der Rechner wurde seit dem Umzug nicht "
                  "neu gestartet" in ac.stdout and not p.get("umgeschaltet")
                  and rc_a == 1 and "nicht neu gestartet" in aus_a and "Diese Einträge entfernen?" not in aus_a)
        check(ok and p.get("boot_id") == "boot-umzug" and baeume.unterschiede(st_j, baeume.stand(heim)) == [],
              "B3 zu F1.10b (bis zum Entscheid (b)): «aufraeumen» im Start des Umzugs – %s; nichts geändert" % (
                  "nach «--jetzt» mit «j» bereit (vermerkt «umgeschaltet»)" if erwartet else
                  "ohne Umschalten: --check zeigt die Liste und nennt die Ablehnung, «aufraeumen» endet mit 1 vor der "
                  "Rückfrage"), ac.stdout[-600:] + aus_a[-400:] + str(p.get("boot_id")) + str(p.get("umgeschaltet")))
    # daemon-reload scheitert → nichts weiter (kein start), Rückgabewert 1
    heim, sich = baum("kde")
    lauf(heim, "KDE")
    vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
    rc, aus = lauf_pty(heim, "j", "--jetzt", extra={"ATTRAPPE_SYSTEMCTL_RC": "1"})
    aufrufe = [a for a in attrappen_seit(vorher_a) if a.startswith("systemctl")]
    check(rc == 1 and aufrufe == ["systemctl --user daemon-reload"] and "scheiterte" in aus,
          "F1.7, Nachbesserung 1: scheitert daemon-reload, startet --jetzt nichts (Rückgabewert 1)", aus[-400:] + str(aufrufe))
    # D1 zu F1.7: daemon-reload gelingt, start scheitert → Rückgabewert 1, Meldung nennt den möglichen Stand und den Ausweg
    heim, sich = baum("kde")
    lauf(heim, "KDE")
    vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
    rc, aus = lauf_pty(heim, "j", "--jetzt", extra={"ATTRAPPE_SYSTEMCTL_RC_START": "1"})
    aufrufe = [a for a in attrappen_seit(vorher_a) if a.startswith("systemctl")]
    check(rc == 1 and aufrufe == ["systemctl --user daemon-reload", "systemctl --user start alpe.service"]
          and "womöglich schon angehalten" in aus and "systemctl --user status alpe.service" in aus
          and "zurück zu Alpe 1.0: alpe umzug --zurueck" in aus and "ohne die Drop-ins von 1.0" in aus,
          "D1 zu F1.7: scheitert «start alpe.service», nennt --jetzt den möglichen Stand (dms.service womöglich angehalten, "
          "Start läuft womöglich weiter) und den Ausweg; Rückgabewert 1", aus[-700:] + str(aufrufe))
    # D2 zu F1.7: ohne Verweis von 1.0, aber mit schon eingeschaltetem alpe.service (KDE) – kein «selbst einschalten»
    heim, sich = baum("kde")
    os.remove(os.path.join(heim, SD, "graphical-session.target.wants/dms.service"))
    baeume.verweis(heim, SD + "/graphical-session.target.wants/alpe.service", "/usr/lib/systemd/user/alpe.service")
    r = lauf(heim, "KDE")
    check(r.returncode == 0 and "alpe.service ist schon eingeschaltet (graphical-session.target)" in r.stdout
          and "selbst einschalten" not in r.stdout,
          "D2 zu F1.7: KDE ohne Verweis von 1.0, alpe.service schon eingeschaltet – so genannt, kein Rat zum Einschalten",
          r.stdout)
    # --jetzt mit --check, --zurueck oder --nur-dateien: Rückgabewert 2, nichts geändert (auch am Terminal)
    heim, sich = baum("kde")
    st0 = baeume.stand(heim)
    rcs = [lauf_pty(heim, "j", "--jetzt", weiter)[0] for weiter in ("--check", "--zurueck", "--nur-dateien")]
    check(rcs == [2, 2, 2] and baeume.unterschiede(st0, baeume.stand(heim)) == [],
          "F1.7, Nachbesserung 1: --jetzt mit --check, --zurueck oder --nur-dateien – Rückgabewert 2, nichts geändert", rcs)

    # Nachbesserung 1: ein schon vorhandener alpe.service-Verweis bleibt nach dem Rückweg; QT_QPA_PLATFORMTHEME=kde unter
    # Hyprland wird genannt; ohne Verweis von 1.0 der Hinweis auf «alpe kde ein» / «alpe systemd enable»
    heim, sich = baum("kde")
    baeume.verweis(heim, SD + "/graphical-session.target.wants/alpe.service", "/usr/lib/systemd/user/alpe.service")
    lauf(heim, "KDE")
    zr = lauf(heim, "KDE", "--zurueck")
    check(zr.returncode == 0 and os.path.islink(os.path.join(heim, SD, "graphical-session.target.wants/alpe.service"))
          and "war schon vor dem Umzug da – bleibt" in zr.stdout,
          "F1.7, Nachbesserung 1: ein schon vorhandener alpe.service-Verweis bleibt nach dem Rückweg", zr.stdout)
    heim, sich = baum("hyprland")
    baeume.datei(heim, SD + "/dms.service.d/thema.conf", "[Service]\nEnvironment=QT_QPA_PLATFORMTHEME=kde\n")
    pr = lauf(heim, "Hyprland", "--check")
    check("nicht übernommen (nur genannt): Environment=QT_QPA_PLATFORMTHEME=kde" in pr.stdout,
          "F1.7, Nachbesserung 1: unter Hyprland wird auch QT_QPA_PLATFORMTHEME=kde als nicht übernommen genannt", pr.stdout)
    heim, sich = baum("hyprland")
    os.remove(os.path.join(heim, SD, "hyprland-session.target.wants/dms.service"))
    r = lauf(heim, "Hyprland")
    check(r.returncode == 0 and "Keine Unit von 1.0 war eingeschaltet" in r.stdout and "alpe systemd enable" in r.stdout
          and "Wirksam ab dem nächsten Neustart" not in r.stdout,
          "F1.7, Nachbesserung 1: ohne Verweis von 1.0 kein «wirksam ab …», sondern der Hinweis zum Einschalten", r.stdout)

    # Abbruch an jeder Stelle des Schritts «Dienste» unter KDE: fortgesetzt bzw. gleich zurückgenommen – keine Temp-Reste,
    # Baum wie vorher nach dem Rückweg (Prüfer zu F1.7, Befund 2)
    def reste_dienste(heim):
        aus = []
        for o in (SD, SD + "/alpe.service.d", SD + "/graphical-session.target.wants"):
            p = os.path.join(heim, o)
            aus += [x for x in (os.listdir(p) if os.path.isdir(p) else []) if x.endswith(".neu")]
        return aus
    stellen7 = 0
    for n in range(1, 400):
        heim, sich = baum("kde")
        st0 = baeume.stand(heim)
        ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        if not dienste_plan(heim):
            shutil.rmtree(heim, ignore_errors=True)
            continue
        stellen7 += 1
        heim2, _s2 = baum("kde")                                # zweiter Baum, an derselben Stelle abgebrochen,
        st02 = baeume.stand(heim2)                              # dann gleich zurückgenommen
        ab2 = lauf(heim2, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        fort = lauf(heim, "KDE")
        zr = lauf(heim2, "KDE", "--zurueck")
        check(ab.returncode == 99 and ab2.returncode == 99 and fort.returncode == 0 and not reste_dienste(heim)
              and lies(heim, SD + "/alpe.service.d/kde.conf") == kde_inhalt
              and zr.returncode == 0 and not reste_dienste(heim2) and nach_rueckweg(st02, heim2) == [],
              "F1.7, Abbruch an Stelle %d im Schritt «Dienste»: fortgesetzt (kde.conf richtig) bzw. zurückgenommen, "
              "keine Temp-Reste, Baum nach dem Rückweg wie vorher" % n,
              ab.stdout[-300:] + fort.stdout[-300:] + zr.stdout[-300:] + str(reste_dienste(heim2))
              + str(nach_rueckweg(st02, heim2)))
        shutil.rmtree(heim, ignore_errors=True)
        shutil.rmtree(heim2, ignore_errors=True)
    check(stellen7 >= 6, "F1.7: Abbruchstellen im Schritt «Dienste» (KDE) erzwungen: %d" % stellen7)

    # Nr. 153 (8): Schritt 4 fertig bzw. «nur Dateien», settings.json danach gelöscht → --nur-dateien rc 0, kopiert
    # nichts, meldet «Umzug schon erfolgt – Alpe startet mit Werkseinstellungen»
    neu_settings = ".config/alpe/settings.json"
    for art, vorweg in (("kde", ()), ("hyprland", ("--nur-dateien",))):
        heim, sich = baum(art)
        desktop = "KDE" if art == "kde" else "Hyprland"
        erst = lauf(heim, desktop, *vorweg)
        status = juengstes(heim)["schritte"].get("dateien", {}).get("status")
        if os.path.exists(os.path.join(heim, neu_settings)):
            os.remove(os.path.join(heim, neu_settings))
        st1 = baeume.stand(heim)
        nd = lauf(heim, desktop, "--nur-dateien")
        check(erst.returncode == 0 and status == ("fertig" if not vorweg else "nur_dateien") and nd.returncode == 0
              and "Umzug schon erfolgt – Alpe startet mit Werkseinstellungen" in nd.stdout
              and not os.path.lexists(os.path.join(heim, neu_settings)) and baeume.unterschiede(st1, baeume.stand(heim)) == [],
              "Nr. 153 (8): Schritt 4 «%s», settings.json danach gelöscht – --nur-dateien endet mit 0, kopiert und "
              "schreibt nichts, meldet «Umzug schon erfolgt»" % status, nd.stdout)

    # Nr. 153 (9): Ordnerzeiten nur in den Bäumen …/alpe, und nur, wenn seit dem Ende von Schritt 4 unverändert
    heim, sich = baum("hyprland")
    shutil.rmtree(os.path.join(heim, ".local/state/alpe"))         # Schritt 4 legt ~/.local/state/alpe neu an
    st0 = baeume.stand(heim)
    lauf(heim, "Hyprland")
    zr = lauf(heim, "Hyprland", "--zurueck")
    rest = nach_rueckweg(st0, heim)
    check(zr.returncode == 0 and sorted(rest) == ["geändert (Änderungszeit): .local/state", "neu: .local/state/alpe"],
          "Nr. 153 (9): ausserhalb der Bäume …/alpe (~/.local/state) wird die Ordnerzeit nicht zurückgesetzt; "
          "~/.local/state/alpe bleibt mit der Layout-Sicherung (7.7)", rest)
    heim, sich = baum("kde")
    st0 = baeume.stand(heim)
    lauf(heim, "KDE")
    baeume.datei(heim, ".config/alpe/von-1.1.json", "{}\n")         # 1.1 schreibt nach dem Umzug in ~/.config/alpe
    os.utime(os.path.join(heim, ".config/alpe"), ns=(baeume.ALT_NS + 5, baeume.ALT_NS + 5))
    zr = lauf(heim, "KDE", "--zurueck")
    rest = nach_rueckweg(st0, heim)
    check(zr.returncode == 0 and "Ordnerzeit bleibt (seit dem Umzug geändert): ~/.config/alpe" in zr.stdout
          and "Ordnerzeit bleibt (seit dem Umzug geändert): ~/.config/alpe/plugins" not in zr.stdout
          and sorted(rest) == ["geändert (Änderungszeit): .config/alpe", "neu: .config/alpe/von-1.1.json"],
          "Nr. 153 (9): eine Ordnerzeit in …/alpe, die sich seit dem Ende von Schritt 4 geändert hat, bleibt (genannt)",
          zr.stdout + str(rest))
    # F1.7: systemctl nur in den drei Läufen mit --jetzt und der Antwort «j» (gelingt; daemon-reload scheitert; start
    # scheitert) – genau diese fünf Aufrufe in dieser Folge (vorher am Ende von F1.11 in tests/test_umzug.py)
    jetzt = ["systemctl --user daemon-reload", "systemctl --user start alpe.service", "systemctl --user daemon-reload",
             "systemctl --user daemon-reload", "systemctl --user start alpe.service"]
    g.keine_fremden_aufrufe(__file__, jetzt)
    g.keine_falle(__file__)
finally:
    g.aufraeumen()

g.schluss()
