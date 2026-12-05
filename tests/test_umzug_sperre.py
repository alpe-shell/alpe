#!/usr/bin/env python3
"""Alpe: Umzug 1.0 → 1.1 (F1; Plan 7, 7.9, 7.10, 0.8 Nr. 152) – Schritt 5, Sperrbildschirm (KDE) und Standbild (F1.5;
Plan 7.2 Schritt 5; 0.8 Nr. 106, 152 (9), (13)). Teil von tests/test_umzug_*.py (vorher eine Datei tests/test_umzug.py;
Gerüst und gemeinsame Helfer in tests/umzug_gemeinsam.py).

    bash tools/test.sh                      (gibt dem Test ein eigenes Temp-HOME und eine eigene Temp-Wurzel)
    env HOME="$(mktemp -d)" python3 tests/test_umzug_sperre.py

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
    # Teil 1 (Nachtlauf vom 07.12.2026): F1.5 vergleicht das Archiv mit einem unberührten KDE-Baum – vorher der Baum aus
    # dem Gerüst von tests/test_umzug.py (baeume_sicherungen); hier entsteht er mit baum("kde") neu
    baeume_sicherungen = {"kde": baum("kde")}

    # ==== F1.5: Schritt 5 – Sperrbildschirm (KDE), Standbild (Plan 7.2 Schritt 5; 0.8 Nr. 106, 152 (9), (13)) =========
    KOPIE = ".local/share/plasma/shells/org.alpe.desktop"
    U5 = ".config/alpe/umzug-1.1"
    # (attrappen_seit steht im Wortlaut in tests/umzug_gemeinsam.py)

    def sperre_plan(heim):
        return juengstes(heim)["schritte"].get("sperre", {}).get("plan") or {}

    def schritt5(heim):                                    # robust für Gegenproben gegen Stände ohne Schritt 5
        return juengstes(heim).get("schritte", {}).get("sperre", {})

    # KDE: Probelauf, dann Kopie ohne Marke ins Archiv (bytegleich) und weg, lockscreen.sh install, zweiter Lauf ohne Wirkung
    heim, sich = baum("kde")
    st0, st_sich, st_kopie = baeume.stand(heim), baeume.stand(heim, sich), baeume.stand(heim, [KOPIE])
    pr = lauf(heim, "KDE", "--check")
    gleich_probe = baeume.unterschiede(st0, baeume.stand(heim)) == []
    vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
    r = lauf(heim, "KDE")
    aufrufe = attrappen_seit(vorher_a)
    plan = sperre_plan(heim)
    with tarfile.open(os.path.join(heim, U5, "sicherung.tar.gz"), "r:gz") as tar:
        im_archiv = all(tar.extractfile(n).read() == open(os.path.join(baeume_sicherungen["kde"][0], n), "rb").read()
                        for n in (KOPIE + "/metadata.json", KOPIE + "/contents/lockscreen/LockScreen.qml"))
    st1 = baeume.stand(heim)
    r2 = lauf(heim, "KDE")
    check(pr.returncode == 0 and gleich_probe and "Nutzerkopie ~/%s ohne Marke" % KOPIE in pr.stdout
          and "lockscreen.sh install" in pr.stdout and r.returncode == 0 and plan.get("kopie") == "ohne_marke"
          and plan.get("kopie_status") == "entfernt" and not os.path.lexists(os.path.join(heim, KOPIE)) and im_archiv
          and plan.get("probe") == "bestanden" and "zuerst Probe des Sperrpakets aus dem Paket" in pr.stdout
          and plan.get("lockscreen", {}).get("rc") == 0 and "ist bereits eingeschaltet" in r.stdout
          and any(a.startswith("kscreenlocker_greet --testing --shell org.alpe.desktop") for a in aufrufe)
          and [a for a in aufrufe if a.startswith("kwriteconfig6")]
          == ["kwriteconfig6 --file kwinrc --group Effect-better-blur-dx --key WindowClasses io.github.alpe_shell.Alpe"]
          and not os.path.exists(os.path.join(heim, ".cache/alpe/lock-probe.log"))
          and plan.get("shellpackage_vorher") == "org.alpe.desktop" and plan.get("stil_vorher") == "alpe"
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [] and r2.returncode == 0
          and baeume.unterschiede(ohne_eigene(st1), ohne_eigene(baeume.stand(heim))) == [],
          "F1.5 (KDE): Probelauf nennt Probe, Kopie und lockscreen.sh, ändert nichts; die Probe mit dem Systempaket läuft "
          "auch bei ShellPackage org.alpe.desktop (Nutzer von 1.0), schreibt nichts (C1), ohne Spur in ~/.cache/alpe; die Kopie "
          "ohne Marke liegt bytegleich im Archiv und ist danach weg; ShellPackage und Stil von vorher im Protokoll; "
          "Sicherungen bytegleich; zweiter Lauf ohne Wirkung", pr.stdout + r.stdout + str(aufrufe) + str(plan))
    zr = lauf(heim, "KDE", "--zurueck")
    check(zr.returncode == 0 and baeume.unterschiede(st_kopie, baeume.stand(heim, [KOPIE])) != []
          and all(u.startswith("geändert (Inode): ") for u in baeume.unterschiede(st_kopie, baeume.stand(heim, [KOPIE])))
          and nach_rueckweg(st0, heim) == [],
          "F1.5 (KDE): Rückweg spielt die Kopie aus dem Archiv zurück (Inhalt, Rechte, Zeiten auch der Ordner gleich; neue "
          "Inodes); Baum wie vorher", zr.stdout + str(nach_rueckweg(st0, heim)))

    # Kopie mit Marke bleibt; Hyprland: kein lockscreen.sh
    heim, sich = baum("kde")
    baeume.datei(heim, KOPIE + "/alpe-sperrpaket", "")
    st_k = baeume.stand(heim, [KOPIE])
    r = lauf(heim, "KDE")
    check(r.returncode == 0 and sperre_plan(heim).get("kopie") == "mit_marke"
          and baeume.unterschiede(st_k, baeume.stand(heim, [KOPIE])) == [] and "mit Marke bleibt" in r.stdout,
          "F1.5: eine Kopie mit Marke alpe-sperrpaket bleibt bytegleich", r.stdout)
    heim, sich = baum("hyprland")
    vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
    r = lauf(heim, "Hyprland")
    plan = sperre_plan(heim)
    check(r.returncode == 0 and plan.get("system") == "hyprland" and plan.get("lockscreen") is None
          and plan.get("kopie") is None and attrappen_seit(vorher_a) == []
          and schritt5(heim).get("status") == "fertig",
          "F1.5 (Hyprland): kein Sperrpaket, kein lockscreen.sh, keine Attrappe; Schritt 5 fertig", r.stdout + str(plan))

    # Probe: ShellPackage noch nicht gesetzt (kreadconfig6 meldet nichts) → Probe über den Greeter, ShellPackage gesetzt;
    # Probe nicht bestanden → nichts gesetzt; Rückweg setzt ShellPackage und Stil wie vorher, wenn sie heute anders sind
    heim, sich = baum("kde")
    vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
    r = lauf(heim, "KDE", extra={"ATTRAPPE_KREADCONFIG6_AUSGABE": ""})
    aufrufe = attrappen_seit(vorher_a)
    check(r.returncode == 0 and "Probe bestanden" in r.stdout
          and any(a.startswith("kscreenlocker_greet --testing --shell org.alpe.desktop") for a in aufrufe)
          and "kwriteconfig6 --file plasmashellrc --group Shell --key ShellPackage org.alpe.desktop" in aufrufe,
          "F1.5: ShellPackage nicht gesetzt – Probe über den Greeter (Attrappe), bei Erfolg ShellPackage gesetzt",
          r.stdout + str(aufrufe))
    baeume.datei(heim, ".config/plasmashellrc", "[Shell]\nShellPackage=org.kde.plasma.desktop\n")
    baeume.datei(heim, ".config/kscreenlockerrc",
                 "[Greeter]\nShell=org.alpe.desktop\n\n[Greeter][LnF][General]\nStyle=hyprlock\nLayout=links\n")
    vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
    zr = lauf(heim, "KDE", "--zurueck")
    aufrufe = attrappen_seit(vorher_a)
    check(zr.returncode == 0
          and "kwriteconfig6 --file plasmashellrc --group Shell --key ShellPackage org.alpe.desktop" in aufrufe
          and "kwriteconfig6 --file kscreenlockerrc --group Greeter --group LnF --group General --key Style alpe" in aufrufe,
          "F1.5: Rückweg setzt ShellPackage und Stil wie vorher (aus dem Protokoll), weil sie heute anders sind",
          zr.stdout + str(aufrufe))
    for ausgabe in ("", "org.alpe.desktop"):
        heim, sich = baum("kde")
        st_k = baeume.stand(heim, [KOPIE])
        vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
        r = lauf(heim, "KDE", extra={"ATTRAPPE_KREADCONFIG6_AUSGABE": ausgabe,
                                     "ATTRAPPE_KSCREENLOCKER_GREET_AUSGABE": "falling back"})
        aufrufe = attrappen_seit(vorher_a)
        plan = sperre_plan(heim)
        check(r.returncode == 1 and "Probe des Sperrpakets aus dem Paket nicht bestanden" in r.stdout
              and "Ausweg" in r.stdout and schritt5(heim).get("status") == "fehler" and plan.get("probe_log")
              and not any("ShellPackage" in a and "kwriteconfig6" in a for a in aufrufe)
              and baeume.unterschiede(st_k, baeume.stand(heim, [KOPIE])) == []
              and not os.path.exists(os.path.join(heim, ".cache/alpe/lock-probe.log")),
              "F1.5, Nachbesserung 1: Probe nicht bestanden (ShellPackage %r) – Schritt 5 hält an, bevor etwas geändert ist: "
              "Kopie bytegleich, ShellPackage nicht geschrieben, Meldungen der Probe im Protokoll, Ausweg genannt"
              % (ausgabe or "leer"), r.stdout + str(aufrufe))

    # Rückweg: vorher kein ShellPackage → --delete; vorher ein fremdes Paket, das es nicht mehr gibt → nicht zurückgesetzt
    for vorher, erwartet in ((None, "kwriteconfig6 --file plasmashellrc --group Shell --key ShellPackage --delete"),
                             ("fremd.verschoben", None)):
        heim, sich = baum("kde")
        baeume.datei(heim, ".config/plasmashellrc", "[Shell]\n" + ("ShellPackage=%s\n" % vorher if vorher else ""))
        lauf(heim, "KDE")
        baeume.datei(heim, ".config/plasmashellrc", "[Shell]\nShellPackage=org.alpe.desktop\n")
        vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
        zr = lauf(heim, "KDE", "--zurueck")
        aufrufe = [a for a in attrappen_seit(vorher_a) if a.startswith("kwriteconfig6 --file plasmashellrc")]
        check(zr.returncode == 0 and (aufrufe == [erwartet] if erwartet else
                                      (aufrufe == [] and "ShellPackage nicht zurückgesetzt" in zr.stdout)),
              "F1.5, Nachbesserung 1: Rückweg mit ShellPackage vorher %r – %s" % (
                  vorher, "Schlüssel gelöscht (--delete)" if erwartet else "Paket nicht auffindbar, nicht zurückgesetzt, "
                                                                           "genannt"), zr.stdout + str(aufrufe))

    # lockscreen.sh scheitert (Sperrpaket fehlt) → Schritt 5 angehalten, danach fortgesetzt
    heim, sich = baum("kde")
    leer_daten = os.path.join(tmp, "daten-leer")
    os.makedirs(leer_daten, exist_ok=True)
    r = lauf(heim, "KDE", extra={"XDG_DATA_DIRS": leer_daten})
    s5 = schritt5(heim)
    kopie_blieb = os.path.lexists(os.path.join(heim, KOPIE))
    r2 = lauf(heim, "KDE")
    check(r.returncode == 1 and s5.get("status") == "fehler" and "nicht bestanden" in r.stdout and kopie_blieb
          and r2.returncode == 0 and schritt5(heim).get("status") == "fertig",
          "F1.5: Sperrpaket fehlt im Paket – Schritt 5 hält vor dem Entfernen der Kopie an (rc 1); der nächste Lauf setzt "
          "fort", r.stdout + r2.stdout)

    # Abbruch gleich nach «lockscreen begonnen»: der Rückweg setzt ShellPackage trotzdem zurück (Nachbesserung 1)
    for n in range(1, 400):
        heim, sich = baum("kde")
        ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            check(False, "F1.5: keine Abbruchstelle mit «lockscreen begonnen» gefunden")
            break
        if (sperre_plan(heim).get("lockscreen") or {}).get("status") == "begonnen":
            baeume.datei(heim, ".config/plasmashellrc", "[Shell]\nShellPackage=anders.paket\n")
            vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
            zr = lauf(heim, "KDE", "--zurueck")
            check(zr.returncode == 0 and "kwriteconfig6 --file plasmashellrc --group Shell --key ShellPackage "
                  "org.alpe.desktop" in attrappen_seit(vorher_a),
                  "F1.5, Nachbesserung 1: Abbruch nach «lockscreen begonnen» (Stelle %d) – der Rückweg setzt ShellPackage "
                  "wie vorher" % n, zr.stdout)
            break
        shutil.rmtree(heim, ignore_errors=True)

    # Die Kopie weicht vom Archiv ab (nach Schritt 2 geändert) → nicht entfernt, Schritt 5 angehalten
    heim, sich = baum("kde")
    lauf(heim, "KDE", extra={"ALPE_UMZUG_WURZEL": leer_wurzel})            # hält bei Schritt 3, Archiv mit der Kopie
    baeume.datei(heim, KOPIE + "/metadata.json", '{"geändert": true}\n')
    st_k = baeume.stand(heim, [KOPIE])
    r = lauf(heim, "KDE")
    check(r.returncode == 1 and "nicht vollständig und unverändert im Archiv" in r.stdout
          and baeume.unterschiede(st_k, baeume.stand(heim, [KOPIE])) == [],
          "F1.5: eine Kopie, die vom Archiv abweicht, wird nicht entfernt (Schritt 5 angehalten, Kopie bytegleich)", r.stdout)
    # C1: dasselbe mit ShellPackage vorher leer – die Archivprüfung kommt vor der Probe, nichts wird geschrieben
    heim, sich = baum("kde")
    baeume.datei(heim, ".config/plasmashellrc", "[Shell]\n")
    lauf(heim, "KDE", extra={"ALPE_UMZUG_WURZEL": leer_wurzel, "ATTRAPPE_KREADCONFIG6_AUSGABE": ""})
    baeume.datei(heim, KOPIE + "/metadata.json", '{"geändert": true}\n')
    st_k = baeume.stand(heim, [KOPIE, ".config/plasmashellrc"])
    vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
    r = lauf(heim, "KDE", extra={"ATTRAPPE_KREADCONFIG6_AUSGABE": ""})
    aufrufe = attrappen_seit(vorher_a)
    check(r.returncode == 1 and "nicht vollständig und unverändert im Archiv" in r.stdout
          and not any(a.startswith(("kwriteconfig6", "kscreenlocker_greet")) for a in aufrufe)
          and baeume.unterschiede(st_k, baeume.stand(heim, [KOPIE, ".config/plasmashellrc"])) == [],
          "C1 zu F1.5: ShellPackage vorher leer, Kopie weicht vom Archiv ab – angehalten vor der Probe, nichts geschrieben "
          "(kein kwriteconfig6, kein Greeter), Kopie und plasmashellrc bytegleich", r.stdout + str(aufrufe))
    # C2: Abbruch zwischen bestandener Probe und Entfernen der Kopie (vorher kein ShellPackage), danach steht es auf
    # org.alpe.desktop – der Rückweg löscht den Schlüssel wieder (Zweig «probe» im Rückweg)
    for n in range(1, 400):
        heim, sich = baum("kde")
        baeume.datei(heim, ".config/plasmashellrc", "[Shell]\n")
        ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n), "ATTRAPPE_KREADCONFIG6_AUSGABE": ""})
        p5 = sperre_plan(heim)
        if ab.returncode == 0:
            check(False, "C2 zu F1.5: keine Abbruchstelle zwischen Probe und Entfernen gefunden")
            break
        if p5.get("probe") == "bestanden" and p5.get("kopie_status") == "geplant" and p5.get("lockscreen") is None:
            baeume.datei(heim, ".config/plasmashellrc", "[Shell]\nShellPackage=org.alpe.desktop\n")
            vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
            zr = lauf(heim, "KDE", "--zurueck")
            check(zr.returncode == 0 and attrappen_seit(vorher_a) == [
                      "kwriteconfig6 --file plasmashellrc --group Shell --key ShellPackage --delete"]
                  and os.path.isdir(os.path.join(heim, KOPIE)),
                  "C2 zu F1.5: Abbruch zwischen Probe und Entfernen (Stelle %d) – der Rückweg setzt ShellPackage wie vorher "
                  "(--delete), die Kopie liegt noch da" % n, zr.stdout)
            break
        shutil.rmtree(heim, ignore_errors=True)
    # C3: kwriteconfig6 scheitert im Rückweg → genannt («NICHT zurückgesetzt»); lockscreen.sh mit Zeitüberschreitung bzw.
    # Startfehler → SchrittFehler statt Traceback
    heim, sich = baum("kde")
    lauf(heim, "KDE")
    baeume.datei(heim, ".config/plasmashellrc", "[Shell]\nShellPackage=anders.paket\n")
    zr = lauf(heim, "KDE", "--zurueck", extra={"ATTRAPPE_KWRITECONFIG6_RC": "1"})
    check(zr.returncode == 0 and "ShellPackage NICHT zurückgesetzt (kwriteconfig6 scheiterte)" in zr.stdout,
          "C3 zu F1.5: scheitert kwriteconfig6 im Rückweg, wird es genannt statt «wie vorher» gemeldet", zr.stdout)
    c3 = werkzeug_code(heim, "import subprocess\n"
                             "def zeit(*a, **k):\n    raise subprocess.TimeoutExpired('lockscreen.sh', 120)\n"
                             "def start(*a, **k):\n    raise FileNotFoundError(2, 'kein bash')\n"
                             "for f in (zeit, start):\n    u.subprocess.run = f\n"
                             "    try:\n        u._lockscreen(['install'])\n        print('KEIN FEHLER')\n"
                             "    except u.SchrittFehler as e:\n        print('SchrittFehler:', e)\n")
    check(c3.returncode == 0 and c3.stdout.count("SchrittFehler: lockscreen.sh install nicht durchgelaufen") == 2
          and "KEIN FEHLER" not in c3.stdout and "Traceback" not in c3.stderr,
          "C3 zu F1.5: Zeitüberschreitung und Startfehler von lockscreen.sh → SchrittFehler («nicht durchgelaufen»)",
          c3.stdout + c3.stderr)

    # Ordner-Verweis ~/.local/share/plasma/shells → Schritt 5 wartet, nichts entfernt
    heim, sich = baum("kde")
    os.rename(os.path.join(heim, ".local/share/plasma/shells"), os.path.join(heim, "dotfiles-shells"))
    baeume.verweis(heim, ".local/share/plasma/shells", os.path.join(heim, "dotfiles-shells"))
    st_z = baeume.stand(heim, ["dotfiles-shells"])
    r = lauf(heim, "KDE")
    check(r.returncode == 4 and schritt5(heim).get("wartet_auf") == "Verweis"
          and baeume.unterschiede(st_z, baeume.stand(heim, ["dotfiles-shells"])) == [],
          "F1.5: ~/.local/share/plasma/shells als Ordner-Verweis – Schritt 5 wartet, nichts entfernt", r.stdout)

    # Abbruch an jeder Stelle von Schritt 5 (KDE), dann fortgesetzt: keine Reste .org.alpe.desktop.*.weg, Sicherungen gleich
    stellen5 = 0
    for n in range(1, 400):
        heim, sich = baum("kde")
        st_sich = baeume.stand(heim, sich)
        ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        if not sperre_plan(heim):
            shutil.rmtree(heim, ignore_errors=True)
            continue
        stellen5 += 1
        fort = lauf(heim, "KDE")
        shells = os.path.join(heim, ".local/share/plasma/shells")
        check(ab.returncode == 99 and fort.returncode == 0 and not os.path.lexists(os.path.join(heim, KOPIE))
              and not [x for x in os.listdir(shells) if x.endswith(".weg")]
              and schritt5(heim).get("status") == "fertig"
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.5, Abbruch an Stelle %d in Schritt 5: fortgesetzt, Kopie weg, keine Reste, Sicherungen bytegleich" % n,
              ab.stdout[-300:] + fort.stdout[-300:])
        shutil.rmtree(heim, ignore_errors=True)
    else:
        check(False, "F1.5: Abbruchschleife endete nicht")
    check(stellen5 >= 4, "F1.5: Abbruchstellen in Schritt 5 erzwungen: %d" % stellen5)

    # Standbild (beide Systeme): Video des Designs ohne Bild → Bild aus dem Paket daneben; mit Bild oder eigenem Video:
    # nichts; Rückweg entfernt nur das kopierte, unveränderte Bild
    video_rel = ".local/share/alpe/design/bilder/jagged-peaks-wolkenzug.mp4"
    bild_rel = video_rel[:-4] + ".jpg"
    paket_bild = os.path.join(REPO, "design/kde/bilder/jagged-peaks-wolkenzug.jpg")
    for art, desktop in (("hyprland", "Hyprland"), ("kde", "KDE")):
        heim, sich = baum(art)
        os.makedirs(os.path.dirname(os.path.join(heim, video_rel)))
        shutil.copy2(os.path.join(REPO, "design/kde/bilder/jagged-peaks-wolkenzug.mp4"), os.path.join(heim, video_rel))
        st0 = baeume.stand(heim)
        pr = lauf(heim, desktop, "--check")
        r = lauf(heim, desktop)
        kopiert = os.path.isfile(os.path.join(heim, bild_rel)) and open(os.path.join(heim, bild_rel), "rb").read() \
            == open(paket_bild, "rb").read()
        zr = lauf(heim, desktop, "--zurueck")
        check(pr.returncode == 0 and "Standbild aus dem Paket" in pr.stdout and r.returncode == 0 and kopiert
              and zr.returncode == 0 and not os.path.lexists(os.path.join(heim, bild_rel)) and nach_rueckweg(st0, heim) == [],
              "F1.5 (%s): Video des Designs ohne Standbild – das Bild aus dem Paket kommt daneben (Probelauf nennt es); der "
              "Rückweg entfernt es, Baum wie vorher" % art, pr.stdout + r.stdout + zr.stdout + str(nach_rueckweg(st0, heim)))
    # Abbruch an jeder Stelle beim Kopieren des Standbilds (Hinweg) und beim Entfernen (Rückweg), Hyprland mit Video
    def video_baum():
        heim, sich = baum("hyprland")
        os.makedirs(os.path.dirname(os.path.join(heim, video_rel)))
        shutil.copy2(os.path.join(REPO, "design/kde/bilder/jagged-peaks-wolkenzug.mp4"), os.path.join(heim, video_rel))
        return heim, sich
    stellen_sb = 0
    for n in range(1, 400):
        heim, sich = video_baum()
        ab = lauf(heim, "Hyprland", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        if not sperre_plan(heim).get("standbilder"):
            shutil.rmtree(heim, ignore_errors=True)
            continue
        stellen_sb += 1
        fort = lauf(heim, "Hyprland")
        bilder = os.path.dirname(os.path.join(heim, bild_rel))
        check(ab.returncode == 99 and fort.returncode == 0 and os.path.isfile(os.path.join(heim, bild_rel))
              and open(os.path.join(heim, bild_rel), "rb").read() == open(paket_bild, "rb").read()
              and not [x for x in os.listdir(bilder) if x.endswith(".neu")],
              "F1.5, Standbild, Abbruch an Stelle %d: fortgesetzt, Bild vollständig, keine Temp-Reste" % n,
              ab.stdout[-300:] + fort.stdout[-300:])
        shutil.rmtree(heim, ignore_errors=True)
    check(stellen_sb >= 2, "F1.5: Abbruchstellen beim Kopieren des Standbilds erzwungen: %d" % stellen_sb)
    stellen_sbr = 0
    for n in range(1, 200):
        heim, sich = video_baum()
        st0 = baeume.stand(heim)
        lauf(heim, "Hyprland")
        ab = lauf(heim, "Hyprland", "--zurueck", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        stellen_sbr += 1
        fort = lauf(heim, "Hyprland", "--zurueck")
        rest = nach_rueckweg(st0, heim)
        check(ab.returncode == 99 and fort.returncode == 0 and rest == [] and not os.path.lexists(os.path.join(heim, bild_rel)),
              "F1.5, Standbild, Rückweg mit Abbruch an Stelle %d: fortgesetzt, Bild weg, Baum wie vorher" % n,
              ab.stdout[-300:] + fort.stdout[-300:] + str(rest))
        shutil.rmtree(heim, ignore_errors=True)
    check(stellen_sbr >= 2, "F1.5: Abbruchstellen im Rückweg mit Standbild erzwungen: %d" % stellen_sbr)

    heim, sich = baum("hyprland")
    os.makedirs(os.path.dirname(os.path.join(heim, video_rel)))
    shutil.copy2(os.path.join(REPO, "design/kde/bilder/jagged-peaks-wolkenzug.mp4"), os.path.join(heim, video_rel))
    baeume.datei(heim, bild_rel, "eigenes Standbild (Testbaum)\n")
    baeume.datei(heim, ".local/share/alpe/design/bilder/eigen/jagged-peaks-wolkenzug.mp4", "eigenes Video (Testbaum)\n")
    st_d = baeume.stand(heim, [".local/share/alpe/design"])
    r = lauf(heim, "Hyprland")
    check(r.returncode == 0 and sperre_plan(heim).get("standbilder") == []
          and baeume.unterschiede(st_d, baeume.stand(heim, [".local/share/alpe/design"])) == [],
          "F1.5: Standbild schon da bzw. eigenes Video gleichen Namens – nichts kopiert, nichts geändert; kein «alpe design "
          "apply»", r.stdout)
    g.keine_fremden_aufrufe(__file__)
    g.keine_falle(__file__)
finally:
    g.aufraeumen()

g.schluss()
