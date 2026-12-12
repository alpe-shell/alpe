#!/usr/bin/env python3
"""Alpe: Umzug 1.0 → 1.1 (F1; Plan 7, 7.9, 7.10, 0.8 Nr. 152) – Schritt 10 «Aufräumen» und «alpe umzug aufraeumen»
(F1.10a, F1.10b, Auflagen CB1–CB6), ganzer Rückweg (F1.11), Übergang über install.sh und «alpe update» (F1.12), Ausgabe
und Abschluss (F1.13a), «--auskunft» (F1.13b). Teil von tests/test_umzug_*.py (vorher eine Datei tests/test_umzug.py;
Gerüst und gemeinsame Helfer in tests/umzug_gemeinsam.py).

    bash tools/test.sh                      (gibt dem Test ein eigenes Temp-HOME und eine eigene Temp-Wurzel)
    env HOME="$(mktemp -d)" python3 tests/test_umzug_aufraeumen_rueckweg.py

Nie gegen das laufende System: Als Erstes prüft der Test sein eigenes HOME (Abbruch mit 2, wenn es nicht unter einem
Temp-Ordner liegt oder das echte Home ist); fremde Programme, Paketverwaltung, sudo und git nur als Attrappen über
ALPE_*-Variablen, vorne im PATH Fallen unter den echten Namen – erreicht ein Aufruf eine Falle, ist der Test rot.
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
# hier «gem», nicht «g» wie in den übrigen Teilen: F1.11 bindet im Wortlaut «g» als Schleifenvariable («for g, z in …»)
import umzug_gemeinsam as gem  # noqa: E402

try:
    gem.aufbau(__file__)
    from umzug_gemeinsam import *  # noqa: E402, F401, F403 – Gerüst und Helfer, nach aufbau()

    # ==== F1.10a: Schritt 10 «Aufräumen» (Plan 7.2 Schritt 9, 7.10 F1.10; Nr. 152 (5); Auftrag 1.2, Punkt 2.2) ========
    # seit F1.10b (Option (c) aus 7.2 Schritt 9, bis zum Entscheid): Schritt 10 entfernt AUF, den Bau BAU erst
    # «alpe umzug aufraeumen» nach dem Neustart
    AUF = (".local/bin/alpe", ".local/share/applications/dev.duxlabs.shell.desktop")
    BAU = (".local/bin/dms", ".local/lib/alpe/alpe", ".local/lib/alpe/alpe.prev")

    def paketwurzel(name, dateien):
        """Kopie der Paketwurzel mit os-release und Dateien der Paketverwaltung (nur gelesen, nie gefragt)."""
        w = os.path.join(tmp, name)
        shutil.copytree(wurzel, w, symlinks=True)
        for p, inhalt in dateien.items():
            baeume.datei(w, p, inhalt)
        return w

    w10_arch = paketwurzel("wurzel-10-arch", {
        "etc/os-release": 'NAME="CachyOS Linux"\nID=cachyos\nID_LIKE="arch"\n',
        "var/lib/pacman/local/dux-shell-1.0.4-1/desc": "%NAME%\ndux-shell\n\n%VERSION%\n1.0.4-1\n",
        # ein anderes Paket, dessen Name mit «dux-shell-» beginnt, zählt nicht; dux-gop ist nicht installiert
        "var/lib/pacman/local/dux-shell-extras-2.0-1/desc": "%NAME%\ndux-shell-extras\n",
        "etc/pacman.conf": "[options]\n#IgnorePkg = dux-gop\nIgnorePkg = dux-shell linux\n"})
    w10_fedora = paketwurzel("wurzel-10-fedora", {
        "etc/os-release": 'NAME="Fedora Linux Asahi Remix"\nID=fedora-asahi-remix\nID_LIKE="fedora"\n',
        "etc/yum.repos.d/_copr:copr.fedorainfracloud.org:alpe-shell:alpe.repo":
            "[copr:copr.fedorainfracloud.org:alpe-shell:alpe]\nenabled=1\n",
        "etc/yum.repos.d/_copr:copr.fedorainfracloud.org:beispiel:quickshell.repo":
            "[copr:copr.fedorainfracloud.org:beispiel:quickshell]\nname=Beispiel (Testbaum)\nenabled=1\n",
        "etc/yum.repos.d/_copr:copr.fedorainfracloud.org:beispiel:aus.repo":
            "[copr:copr.fedorainfracloud.org:beispiel:aus]\nenabled=0\n",
        "etc/yum.repos.d/fedora.repo": "[fedora]\nenabled=1\n"})
    PAKET_ZEILEN = {"kde": ["        pacman -Rs --print dux-shell\n", "        sudo pacman -Rns dux-shell\n",
                            "/etc/pacman.conf nimmt Pakete von 1.0 von Updates aus («IgnorePkg = dux-shell linux»)",
                            "nach dem Neustart, wenn Alpe 1.1 läuft und «alpe doctor» ohne Fehler"],
                    "hyprland": ["        dnf remove --assumeno dms dms-cli dgop\n", "        sudo dnf remove dms dms-cli dgop\n",
                                 "fremdes COPR beispiel/quickshell ist eingeschaltet",
                                 "dnf repoquery --repo=copr:copr.fedorainfracloud.org:beispiel:quickshell quickshell"]}
    PAKET_NIE = {"kde": ["dux-gop\n", "dux-shell-extras", "#IgnorePkg"],
                 "hyprland": ["COPR alpe-shell/alpe", "beispiel/aus", "COPR fedora"]}

    def ohne_inode(eintrag):
        return eintrag[:2] + eintrag[3:]

    for art, desktop, w in (("kde", "KDE", w10_arch), ("hyprland", "Hyprland", w10_fedora)):
        heim, sich = baum(art)
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        vorher = baeume.stand(heim, list(AUF + BAU))
        pr = lauf(heim, desktop, "--check", extra={"ALPE_UMZUG_WURZEL": w})
        gleich_probe = baeume.unterschiede(st0, baeume.stand(heim)) == []
        r = lauf(heim, desktop, extra={"ALPE_UMZUG_WURZEL": w})
        ap = juengstes(heim).get("schritte", {}).get("aufraeumen", {})
        check(pr.returncode == 0 and gleich_probe and "Schritt 10 – Aufräumen: offen" in pr.stdout
              and all("~/" + a in pr.stdout for a in AUF) and "~/.local/bin/alpe.vorher: Sicherung – bleibt" in pr.stdout
              and all("~/%s – " % b in pr.stdout for b in BAU)
              and pr.stdout.count("bleibt bis «alpe umzug aufraeumen» (nach dem Neustart)") == len(BAU)
              and "~/.local/bin/dms.vor-alpe: Sicherung – bleibt" in pr.stdout
              and all(z in pr.stdout for z in PAKET_ZEILEN[art]) and not any(z in pr.stdout for z in PAKET_NIE[art]),
              "F1.10a (%s): Probelauf nennt die zwei Einträge unter ~/.local, den Bau (bleibt bis «aufraeumen», Option (c)), "
              "die Sicherungen und die Pakete von 1.0 (nur die installierten, IgnorePkg bzw. fremde COPRs); ändert nichts "
              "(ganzer Baum, auch mtime)" % art, pr.stdout[-2500:])
        check(r.returncode == 0 and "Schritt 10 – Aufräumen: fertig" in r.stdout
              and not any(os.path.lexists(os.path.join(heim, a)) for a in AUF)
              and all(os.path.lexists(os.path.join(heim, b)) for b in BAU)
              and all(os.path.isfile(os.path.join(heim, ".local/bin", n)) for n in ("alpe.vorher", "dms.vor-alpe"))
              and ap.get("status") == "fertig" and sorted(ap.get("daten", {}).get("entfernt", [])) == sorted(AUF)
              and ap.get("plan", {}).get("lib_ordner") is None
              and all(z in r.stdout for z in PAKET_ZEILEN[art]) and not any(z in r.stdout for z in PAKET_NIE[art])
              and "Weitere Schritte folgen" not in r.stdout and "«alpe umzug aufraeumen --check»" in r.stdout
              and umzug_unterschiede(st0, baeume.stand(heim), heim) == []
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.10a (%s): Schritt 10 entfernt die zwei Einträge (nur unverändert gegenüber dem Archiv), der Bau von 1.0 "
              "bleibt (F1.10b, Option (c)); alpe.vorher und dms.vor-alpe bleiben; Pakete nur gezeigt; der Schluss nennt "
              "«aufraeumen»; sonst nichts geändert, Sicherungen gleich" % art,
              r.stdout[-2000:] + str(umzug_unterschiede(st0, baeume.stand(heim), heim)))
        pr2 = lauf(heim, desktop, "--check", extra={"ALPE_UMZUG_WURZEL": w})
        check(pr2.returncode == 0 and "Schritt 10 – Aufräumen: fertig" in pr2.stdout
              and "unter ~/.local nichts von 1.0 zu entfernen" in pr2.stdout,
              "F1.10a (%s): Probelauf nach dem Umzug – Schritt 10 fertig, nichts mehr zu entfernen" % art, pr2.stdout[-800:])

        # ==== F1.10b: «alpe umzug aufraeumen [--check]» (Auftrag 1.2, Punkt 2.2) ====================================
        st1, archiv_vorher = baeume.stand(heim), baeume.stand(heim, [U + "/sicherung.tar.gz"])
        ac = lauf(heim, desktop, "aufraeumen", "--check", extra={"ALPE_UMZUG_WURZEL": w})
        gleich_ac = baeume.unterschiede(st1, baeume.stand(heim)) == []
        an = lauf(heim, desktop, "aufraeumen", extra={"ALPE_UMZUG_WURZEL": w})
        rc_n, aus_n = lauf_pty(heim, "n", "aufraeumen", extra={"ALPE_UMZUG_WURZEL": w}, desktop=desktop)
        gleich_n = baeume.unterschiede(st1, baeume.stand(heim)) == []
        weg_soll = list(BAU) + [".config/dms/settings.json", ".config/dms/plugin_settings.json",
                                ".local/state/dms/session.json", ".local/state/dms/plugins/wetterFremd/zustand.json",
                                ".cache/dms/clipboard/verlauf.db", ".cache/dms/notification_history.json",
                                ".config/dms/plugins/sport-kopie/plugin.json"]
        if art == "hyprland":
            weg_soll += [".config/hypr/dms/binds.lua", ".config/hypr/dms/binds-user.lua"]
        bleibt_soll = [".config/dms/plugins/wetterFremd/plugin.json", ".config/dms/plugins/notizFremd/plugin.json",
                       ".config/dms/plugins/.repos/beispiel-repo/README", ".config/dms/themen", ".cache/dms/lyrics/beispiel.lrc",
                       ".local/state/DankMaterialShell", ".config/alpe/settings.json", ".local/state/alpe/session.json"]
        check(ac.returncode == 0 and gleich_ac and all("    ~/%s\n" % p in ac.stdout for p in weg_soll)
              and "~/.config/dms/settings.json.bak – Sicherung – bleibt" in ac.stdout
              and "~/.config/dms/plugins/wetterFremd/ – fremdes Plugin (nicht mitgeliefert) – bleibt" in ac.stdout
              and "    ~/.local/state/dms/\n" in ac.stdout and "    ~/.local/lib/alpe/\n" in ac.stdout
              and "~/.local/state/DankMaterialShell → dms – zeigt nach dem Aufräumen ins Leere – bleibt" in ac.stdout
              and "Nr. 153" not in ac.stdout and "Plan 7" not in ac.stdout
              and all(z in ac.stdout for z in PAKET_ZEILEN[art])
              and an.returncode == 2 and "nur an einem Terminal" in an.stdout
              and rc_n == 0 and "Nichts entfernt." in aus_n and gleich_n,
              "F1.10b (%s): «aufraeumen --check» zeigt die volle Liste (Bau, umgezogene Quellen, Kopien mitgelieferter "
              "Plugins%s, leere Ordner; was bleibt, auch der verwaiste Verweis DankMaterialShell (CB6); Pakete; keine "
              "Plan-Verweise) und ändert nichts (ganzer Baum, auch mtime); ohne Terminal "
              "Rückgabewert 2, Antwort «n» – nichts geändert" % (art, ", hypr/dms" if art == "hyprland" else ""),
              ac.stdout[-3000:] + an.stdout + aus_n[-500:])
        rc_j, aus_j = lauf_pty(heim, "j", "aufraeumen", extra={"ALPE_UMZUG_WURZEL": w}, desktop=desktop)
        bp = juengstes(heim).get("aufraeumen_befehl") or {}
        liste_j = aus_j.split("Diese Einträge entfernen?")[0].split("\n", 1)[-1]
        geplant = [e["pfad"] for e in (bp.get("plan") or {}).get("weg", [])]
        check(rc_j == 0 and "Aufgeräumt:" in aus_j and liste_j == ac.stdout.split("\n", 1)[-1]
              and bp.get("status") == "fertig" and all(p in geplant for p in weg_soll)
              and not any(os.path.lexists(os.path.join(heim, p)) for p in weg_soll)
              and not os.path.lexists(os.path.join(heim, ".local/state/dms"))
              and not os.path.lexists(os.path.join(heim, ".local/lib/alpe"))
              and all(os.path.lexists(os.path.join(heim, p)) for p in bleibt_soll)
              and os.path.isdir(os.path.join(heim, ".config/dms")) and os.path.isdir(os.path.join(heim, ".cache/dms"))
              and not any(werkzeug.ist_geschuetzt(p) for p in geplant)
              and baeume.unterschiede(archiv_vorher, baeume.stand(heim, [U + "/sicherung.tar.gz"])) == []
              and umzug_unterschiede(st0, baeume.stand(heim), heim) == []
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.10b (%s): Antwort «j» nach derselben Liste – entfernt Bau, Quellen und Plugin-Kopien (nur unverändert "
              "im Archiv), ~/.local/state/dms und ~/.local/lib/alpe leer entfernt; fremde Plugins, .repos, Ordner-Verweise, "
              "Zwischenspeicher und ~/.config/dms bleiben; nichts aus der Schutzliste, Archiv unverändert, sonst nichts "
              "geändert, Sicherungen gleich" % art,
              aus_j[-2500:] + str(umzug_unterschiede(st0, baeume.stand(heim), heim)))
        ac2 = lauf(heim, desktop, "aufraeumen", "--check", extra={"ALPE_UMZUG_WURZEL": w})
        check(ac2.returncode == 0 and "schon aufgeräumt" in ac2.stdout,
              "F1.10b (%s): danach «aufraeumen --check» – schon aufgeräumt" % art, ac2.stdout)
        zr = lauf(heim, desktop, "--zurueck", extra={"ALPE_UMZUG_WURZEL": w})
        nachher = baeume.stand(heim, list(AUF + BAU))
        check(zr.returncode == 0 and all(ohne_inode(nachher[a]) == ohne_inode(vorher[a]) for a in AUF + BAU)
              and "«alpe umzug aufraeumen»: zurückgenommen" in zr.stdout
              and "aus dem Archiv zurück: ~/.local/bin/alpe, ~/.local/share/applications/dev.duxlabs.shell.desktop"
              in zr.stdout and not os.path.lexists(os.path.join(heim, U, "fertig"))
              and nach_rueckweg(st0, heim) == [] and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.10a/b (%s): Rückweg nimmt zuerst «aufraeumen» zurück, dann Schritt 10 – alles namentlich aus dem Archiv "
              "(Inhalt bzw. Ziel, Rechte, Zeit gleich), die Marke fertig ist weg; Baum wie vorher, Sicherungen gleich" % art,
              zr.stdout[-2500:] + str(nach_rueckweg(st0, heim)))
        r2 = lauf(heim, desktop, extra={"ALPE_UMZUG_WURZEL": w})
        gens = gen_ordner(heim)
        check(r2.returncode == 0 and len(gens) == 1 and os.path.isfile(os.path.join(heim, U, gens[0], "fertig"))
              and not os.path.lexists(os.path.join(heim, U, "fertig"))
              and protokoll(heim)["status"] == "zurueckgenommen"
              and protokoll(heim, gens[0])["schritte"]["aufraeumen"]["status"] == "fertig"
              and not any(os.path.lexists(os.path.join(heim, a)) for a in AUF),
              "F1.10a (%s): ein zweiter Hinweg nach dem Rückweg ist eine zweite Generation mit eigener Marke fertig; die "
              "erste bleibt «zurückgenommen» ohne Marke" % art, r2.stdout[-800:] + str(gens))
        shutil.rmtree(heim, ignore_errors=True)
    check(all(not werkzeug.ist_geschuetzt(a) for a in AUF + BAU)
          and all(werkzeug.ist_geschuetzt(s) for s in (".local/bin/alpe.vorher", ".local/bin/dms.vor-alpe")),
          "F1.10a/b: die fünf Einträge stehen nicht in der Schutzliste, alpe.vorher und dms.vor-alpe schon")

    # alpe-dienst (eigener Bau von 1.1) bleibt samt Ordner; ein seit dem Sichern geänderter Eintrag bleibt und wird
    # genannt; ~/.local/bin/alpe als Datei und ~/.local/bin/dms mit fremdem Ziel bleiben
    heim, sich = baum("kde")
    baeume.datei(heim, ".local/lib/alpe/alpe-dienst", b"\x7fELF-Testbaum-Dienst-1.1", 0o755)
    os.remove(os.path.join(heim, ".local/bin/alpe"))
    baeume.datei(heim, ".local/bin/alpe", "#!/bin/sh\n# eigenes Skript (Testbaum)\n", 0o755)
    os.remove(os.path.join(heim, ".local/bin/dms"))
    baeume.verweis(heim, ".local/bin/dms", "/usr/bin/dms")
    st0 = baeume.stand(heim)
    bleiben = baeume.stand(heim, [".local/bin/alpe", ".local/bin/dms", ".local/lib/alpe/alpe-dienst"])
    r = lauf(heim, "KDE")
    rc_j, aus_j = lauf_pty(heim, "j", "aufraeumen")
    check(r.returncode == 0 and rc_j == 0 and baeume.unterschiede(bleiben, baeume.stand(heim, list(bleiben))) == []
          and not os.path.lexists(os.path.join(heim, ".local/lib/alpe/alpe"))
          and not os.path.lexists(os.path.join(heim, ".local/lib/alpe/alpe.prev"))
          and "~/.local/bin/alpe ist kein Verweis (nicht von 1.0 angelegt) – bleibt" in r.stdout
          and "~/.local/bin/dms zeigt nicht auf den eigenen Bau von 1.0 – bleibt" in r.stdout + aus_j
          and "~/.local/lib/alpe/alpe-dienst: eigener Bau von 1.1 («alpe entwicklung») – bleibt" in aus_j
          and "~/.local/lib/alpe/alpe-dienst – nicht umgezogen – bleibt" in aus_j
          and juengstes(heim)["schritte"]["aufraeumen"]["plan"]["lib_ordner"] is None
          and umzug_unterschiede(st0, baeume.stand(heim), heim) == [],
          "F1.10a/b: alpe-dienst samt ~/.local/lib/alpe bleibt; ~/.local/bin/alpe als Datei und ~/.local/bin/dms mit "
          "fremdem Ziel bleiben und werden genannt; nur der Bau von 1.0 geht (mit «aufraeumen»)", r.stdout[-1500:] + aus_j)
    zr = lauf(heim, "KDE", "--zurueck")
    check(zr.returncode == 0 and nach_rueckweg(st0, heim) == [],
          "F1.10a/b: Rückweg mit alpe-dienst – Baum wie vorher", zr.stdout[-800:] + str(nach_rueckweg(st0, heim)))
    shutil.rmtree(heim, ignore_errors=True)

    def erste_stelle(art, desktop, schritt):
        """Kleinste Abbruchstelle, nach der SCHRITT im Protokoll steht (Bisektion; ein Lauf bis zum Ende zählt mit)."""
        lo, hi = 1, 1500
        while lo < hi:
            mitte = (lo + hi) // 2
            h, _s = baum(art)
            ab = lauf(h, desktop, extra={"ALPE_UMZUG_ABBRUCH": str(mitte)})
            drin = ab.returncode == 0 or schritt in juengstes(h).get("schritte", {})
            shutil.rmtree(h, ignore_errors=True)
            lo, hi = (lo, mitte) if drin else (mitte + 1, hi)
        return lo

    n10 = {art: erste_stelle(art, desktop, "aufraeumen") for art, desktop in (("kde", "KDE"), ("hyprland", "Hyprland"))}
    # seit dem Sichern geändert: Abbruch beim Beginn von Schritt 10, dann der Desktop-Eintrag geändert – bleibt, wird
    # genannt; ebenso in «aufraeumen» (F1.10b) ein geändertes alpe.prev – bleibt samt ~/.local/lib/alpe
    heim, sich = baum("kde")
    ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n10["kde"])})
    baeume.datei(heim, AUF[1], "[Desktop Entry]\nName=geändert nach dem Sichern (Testbaum)\n")
    r = lauf(heim, "KDE")
    ap = juengstes(heim)["schritte"]["aufraeumen"]
    check(ab.returncode == 99 and r.returncode == 0 and "~/%s seit dem Sichern geändert – bleibt" % AUF[1] in r.stdout
          and lies(heim, AUF[1]) is not None
          and [e["status"] for e in ap["plan"]["weg"] if e["pfad"] == AUF[1]] == ["bleibt"]
          and AUF[1] in ap["daten"]["bleibt"] and not os.path.lexists(os.path.join(heim, AUF[0])),
          "F1.10a: ein seit dem Sichern geänderter Eintrag (Desktop-Eintrag) bleibt und wird genannt",
          ab.stdout[-300:] + r.stdout[-1200:])
    baeume.datei(heim, ".local/lib/alpe/alpe.prev", b"\x7fELF-nach-dem-Sichern-geaendert", 0o755)
    rc_j, aus_j = lauf_pty(heim, "j", "aufraeumen")
    bw = (juengstes(heim).get("aufraeumen_befehl") or {}).get("plan") or {"weg": []}
    check(rc_j == 0 and "~/.local/lib/alpe/alpe.prev seit dem Sichern geändert – bleibt" in aus_j
          and "~/.local/lib/alpe/ bleibt (nicht leer)" in aus_j
          and [e["status"] for e in bw["weg"] if e["pfad"] == ".local/lib/alpe/alpe.prev"] == ["bleibt"]
          and not os.path.lexists(os.path.join(heim, ".local/lib/alpe/alpe"))
          and os.path.isdir(os.path.join(heim, ".local/lib/alpe")),
          "F1.10b: ein seit dem Sichern geänderter Eintrag (alpe.prev) bleibt samt Ordner und wird genannt", aus_j[-1500:])
    zr = lauf(heim, "KDE", "--zurueck")
    check(zr.returncode == 0
          and open(os.path.join(heim, ".local/lib/alpe/alpe.prev"), "rb").read() == b"\x7fELF-nach-dem-Sichern-geaendert"
          and "geändert nach dem Sichern" in lies(heim, AUF[1])
          and os.path.isfile(os.path.join(heim, ".local/lib/alpe/alpe")) and os.path.islink(os.path.join(heim, AUF[0])),
          "F1.10a/b: Rückweg – die geänderten Einträge bleiben, wie sie sind; die entfernten kommen zurück", zr.stdout[-800:])
    shutil.rmtree(heim, ignore_errors=True)
    # nach dem Umzug neu angelegt: der Rückweg lässt die neue Fassung stehen und nennt sie
    heim, sich = baum("hyprland")
    lauf(heim, "Hyprland")
    baeume.verweis(heim, ".local/bin/alpe", "/usr/bin/alpe")
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(zr.returncode == 0 and os.readlink(os.path.join(heim, ".local/bin/alpe")) == "/usr/bin/alpe"
          and "~/.local/bin/alpe seit dem Umzug neu angelegt – bleibt" in zr.stdout
          and os.path.islink(os.path.join(heim, ".local/bin/dms")),
          "F1.10a: Rückweg – ein nach dem Umzug neu angelegtes ~/.local/bin/alpe bleibt und wird genannt; die übrigen "
          "kommen zurück", zr.stdout[-800:])
    shutil.rmtree(heim, ignore_errors=True)
    # Ordner-Verweis: ~/.local/bin zeigt in einen Dotfiles-Baum – Schritt 10 wartet (rc 4), entfernt nichts dort
    heim, sich = baum("kde")
    os.rename(os.path.join(heim, ".local/bin"), os.path.join(heim, "dotfiles-bin"))
    baeume.verweis(heim, ".local/bin", "../dotfiles-bin")
    st_bin = baeume.stand(heim, ["dotfiles-bin"])
    r = lauf(heim, "KDE")
    zr = lauf(heim, "KDE", "--zurueck")
    check(r.returncode == 4 and "Schritt 10 – Aufräumen: wartet" in r.stdout and "~/.local/bin" in r.stdout
          and juengstes(heim)["schritte"]["aufraeumen"]["status"] == "zurueckgenommen"
          and baeume.unterschiede(st_bin, baeume.stand(heim, ["dotfiles-bin"])) == [] and zr.returncode == 0,
          "F1.10a: ~/.local/bin als Verweis – Schritt 10 wartet (Rückgabewert 4) und entfernt dort nichts; der Rückweg "
          "geht", r.stdout[-800:] + zr.stdout[-400:])
    shutil.rmtree(heim, ignore_errors=True)

    # CA1 zu F1.10a: ~/.local/bin wird nach dem Umzug ein Verweis in einen Dotfiles-Baum – der Probelauf des Rückwegs
    # zeigt den Halt, der Rückweg endet mit 4 und schreibt nichts, auch nicht im Ziel des Verweises
    heim, sich = baum("kde")
    lauf(heim, "KDE")
    os.rename(os.path.join(heim, ".local/bin"), os.path.join(heim, "dotfiles-bin"))
    baeume.verweis(heim, ".local/bin", "../dotfiles-bin")
    st_ganz = baeume.stand(heim)
    zc = lauf(heim, "KDE", "--zurueck", "--check")
    zr = lauf(heim, "KDE", "--zurueck")
    check(zc.returncode == 0 and "hielte an" in zc.stdout and "~/.local/bin ist ein Verweis" in zc.stdout
          and zr.returncode == 4 and "Rückweg angehalten, nichts geschrieben" in zr.stdout
          and "~/.local/bin ist ein Verweis" in zr.stdout and juengstes(heim).get("status") != "zurueckgenommen"
          and baeume.unterschiede(st_ganz, baeume.stand(heim)) == [],
          "CA1 zu F1.10a: ~/.local/bin nach dem Umzug ein Ordner-Verweis – der Probelauf des Rückwegs zeigt den Halt, der "
          "Rückweg endet mit 4 und ändert nichts (auch nicht in dotfiles-bin)", zc.stdout[-600:] + zr.stdout[-600:])
    shutil.rmtree(heim, ignore_errors=True)
    # … und beim Fortsetzen: Abbruch nach dem ersten Entfernen in Schritt 10 (Plan im Protokoll), dann wird ~/.local/bin
    # ein Verweis – der fortgesetzte Lauf wartet (rc 4) und entfernt im Ziel nichts; ohne Verweis setzt er fort
    gefunden = None
    for n in range(n10["kde"], n10["kde"] + 40):
        heim, sich = baum("kde")
        ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        plan10 = (juengstes(heim)["schritte"].get("aufraeumen") or {}).get("plan")
        if (ab.returncode == 99 and plan10 and not os.path.lexists(os.path.join(heim, ".local/bin/alpe"))
                and os.path.lexists(os.path.join(heim, ".local/bin/dms"))):
            gefunden = n
            break
        shutil.rmtree(heim, ignore_errors=True)
    if gefunden is not None:
        os.rename(os.path.join(heim, ".local/bin"), os.path.join(heim, "dotfiles-bin"))
        baeume.verweis(heim, ".local/bin", "../dotfiles-bin")
        st_bin = baeume.stand(heim, ["dotfiles-bin"])
        r = lauf(heim, "KDE")
        a10 = juengstes(heim)["schritte"]["aufraeumen"]
        unberuehrt = baeume.unterschiede(st_bin, baeume.stand(heim, ["dotfiles-bin"])) == []
        os.remove(os.path.join(heim, ".local/bin"))
        os.rename(os.path.join(heim, "dotfiles-bin"), os.path.join(heim, ".local/bin"))
        r2 = lauf(heim, "KDE")
        shutil.rmtree(heim, ignore_errors=True)
    check(gefunden is not None and r.returncode == 4 and "Schritt 10 – Aufräumen: wartet" in r.stdout
          and "~/.local/bin ist ein Verweis" in r.stdout and a10.get("status") == "wartet"
          and a10.get("wartet_auf") == "Verweis" and unberuehrt
          and r2.returncode == 0 and "Schritt 10 – Aufräumen: fertig" in r2.stdout,
          "CA1 zu F1.10a: fortgesetzter Schritt 10 (Abbruch an Stelle %s, Plan im Protokoll) mit ~/.local/bin als Verweis "
          "wartet (Rückgabewert 4) und entfernt in dotfiles-bin nichts; ohne den Verweis setzt er fort" % gefunden,
          (r.stdout[-800:] + r2.stdout[-400:]) if gefunden is not None else "keine passende Abbruchstelle")

    # Punkt 2.2: Abbruch an jeder Stelle von Schritt 10 und der Marke – dann fortgesetzt bzw. zurückgenommen
    stellen10 = 0
    for art, desktop in (("kde", "KDE"), ("hyprland", "Hyprland")):
        for n in range(n10[art], n10[art] + 200):
            heim, sich = baum(art)
            st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
            ab = lauf(heim, desktop, extra={"ALPE_UMZUG_ABBRUCH": str(n)})
            if ab.returncode == 0:
                shutil.rmtree(heim, ignore_errors=True)
                break
            stellen10 += 1
            if n % 2:
                fort = lauf(heim, desktop)
                ok = (fort.returncode == 0 and not any(os.path.lexists(os.path.join(heim, a)) for a in AUF)
                      and os.path.isfile(os.path.join(heim, U, "fertig"))
                      and umzug_unterschiede(st0, baeume.stand(heim), heim) == [])
            else:
                fort = lauf(heim, desktop, "--zurueck")
                ok = (fort.returncode == 0 and nach_rueckweg(st0, heim) == []
                      and not os.path.lexists(os.path.join(heim, U, "fertig")))
            reste = alle_reste(heim) + [x for o in (".local/bin", ".local/lib", ".local/lib/alpe",
                                                    ".local/share/applications")
                                        if os.path.isdir(os.path.join(heim, o))
                                        for x in os.listdir(os.path.join(heim, o)) if x.endswith(".neu")]
            check(ab.returncode == 99 and ok and not reste
                  and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
                  "F1.10a (%s): Abbruch an Stelle %d, dann %s – keine Temp-Reste, Sicherungen unverändert"
                  % (art, n, "fortgesetzt" if n % 2 else "Rückweg"), ab.stdout[-300:] + fort.stdout[-500:] + str(reste))
            shutil.rmtree(heim, ignore_errors=True)
    # … und an jeder Stelle des Rückwegs von Schritt 10 (samt der Marke), dann fortgesetzt
    for n in range(1, 100):
        heim, sich = baum("kde")
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        lauf(heim, "KDE")
        ab = lauf(heim, "KDE", "--zurueck", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0 or juengstes(heim)["schritte"]["aufraeumen"]["status"] == "zurueckgenommen":
            shutil.rmtree(heim, ignore_errors=True)
            break
        stellen10 += 1
        fort = lauf(heim, "KDE", "--zurueck")
        reste = [x for o in (".local/bin", ".local/lib/alpe", ".local/share/applications")
                 if os.path.isdir(os.path.join(heim, o)) for x in os.listdir(os.path.join(heim, o)) if x.endswith(".neu")]
        check(ab.returncode == 99 and fort.returncode == 0 and nach_rueckweg(st0, heim) == [] and not reste
              and not os.path.lexists(os.path.join(heim, U, "fertig"))
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.10a: Rückweg an Stelle %d abgebrochen, dann fortgesetzt – Baum wie vorher, keine Temp-Reste" % n,
              ab.stdout[-300:] + fort.stdout[-500:] + str(nach_rueckweg(st0, heim)) + str(reste))
        shutil.rmtree(heim, ignore_errors=True)
    check(stellen10 >= 30, "F1.10a: Abbruchstellen in Schritt 10, an der Marke und im Rückweg erzwungen: %d" % stellen10)

    # ==== F1.10b: Restverweise auf hypr/dms/, Zeilen mit der Marke, Ordner-Verweise, Abbrüche (Auftrag 1.2, Punkt 2.2) ===
    KONF_H, HYPR_MARKE_T = ".config/hypr/hyprland.conf", "# alpe-umzug 1.1: "
    KONF_H_10 = ("# Hyprland (Testbaum)\nsource = ~/.config/hypr/alpe.conf\nsource = ~/dotfiles-hypr/extra.conf\n"
                 "bind = SUPER, K, exec, ~/.local/bin/dms kill\n")

    def baum_10b():
        """Hyprland-Baum mit hyprland.conf: bindet die Umlenkung alpe.conf ein (der Umzug kommentiert die Zeile mit der
        Marke aus), eine Datei ausserhalb von hypr/ mit Pfad, ruft «dms kill» mit Pfad auf (bleibt nach Tabelle 7.4,
        F1.6); dazu die Sicherung
        hypr/dms/windowrules.lua.vor-alpe-1.1 eines früheren Rückwegs (7.7)."""
        h, s = baum("hyprland")
        baeume.datei(h, KONF_H, KONF_H_10)
        baeume.datei(h, "dotfiles-hypr/extra.conf", "# eigene Ergänzungen (Testbaum)\n")
        baeume.datei(h, ".config/hypr/dms/windowrules.lua.vor-alpe-1.1", "-- Regeln vor dem Rückweg (Testbaum)\n")
        return h, s + [".config/hypr/dms/windowrules.lua.vor-alpe-1.1"]

    # Restverweise: ein Modul unter hypr/ (ausserhalb von dms/) und eine eingebundene Datei ausserhalb von hypr/ – hält an
    heim, sich = baum_10b()
    r = lauf(heim, "Hyprland")
    marke_da = "# alpe-umzug 1.1: source = ~/.config/hypr/alpe.conf" in (lies(heim, KONF_H) or "")
    baeume.datei(heim, ".config/hypr/eigen/extra.lua", '-- eigenes Modul (Testbaum)\nrequire("dms.binds")\n')
    baeume.datei(heim, "dotfiles-hypr/extra.conf", "source = ~/.config/hypr/dms/alt.conf\n# hypr/dms/ im Kommentar zählt nicht\n")
    baeume.datei(heim, ".config/hypr/eigen/zwei.lua", '-- CB5: Modul ohne Untermodul (Testbaum)\nrequire "dms"\n')
    st1 = baeume.stand(heim)
    ac = lauf(heim, "Hyprland", "aufraeumen", "--check")
    rc_j, aus_j = lauf_pty(heim, "j", "aufraeumen", desktop="Hyprland")
    check(r.returncode == 0 and marke_da and ac.returncode == 0
          and "Hielte an, nichts geschrieben (Rückgabewert 4)" in ac.stdout
          and 'noch auf hypr/dms/ angewiesen – ~/.config/hypr/eigen/extra.lua: require("dms.binds")' in ac.stdout
          and 'noch auf hypr/dms/ angewiesen – ~/.config/hypr/eigen/zwei.lua: require "dms"' in ac.stdout
          and "noch auf hypr/dms/ angewiesen – ~/dotfiles-hypr/extra.conf: source = ~/.config/hypr/dms/alt.conf" in ac.stdout
          and "im Kommentar" not in ac.stdout
          and rc_j == 4 and "Angehalten, nichts geschrieben" in aus_j and "Diese Einträge entfernen?" not in aus_j
          and "aufraeumen_befehl" not in juengstes(heim) and baeume.unterschiede(st1, baeume.stand(heim)) == [],
          "F1.10b: Restverweise auf hypr/dms/ (require in hypr/eigen/, auch require \"dms\" ohne Untermodul (CB5), source "
          "in einer eingebundenen Datei ausserhalb von "
          "hypr/; Kommentare zählen nicht) – «--check» nennt den Halt, «aufraeumen» endet mit 4 vor der Rückfrage und "
          "ändert nichts", ac.stdout[-2000:] + aus_j[-800:])
    shutil.rmtree(heim, ignore_errors=True)

    # ohne Restverweise: hypr/dms/ bis auf die Sicherungen leer, die Zeile mit der Marke entfernt, Aufrufe von dms genannt;
    # der Rückweg setzt die Zeile wieder ein und stellt alles her
    heim, sich = baum_10b()
    st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
    lauf(heim, "Hyprland")
    ac = lauf(heim, "Hyprland", "aufraeumen", "--check")
    rc_j, aus_j = lauf_pty(heim, "j", "aufraeumen", desktop="Hyprland")
    hdms = os.path.join(heim, ".config/hypr/dms")
    check(ac.returncode == 0 and "    ~/%s: # alpe-umzug 1.1: source = ~/.config/hypr/alpe.conf\n" % KONF_H in ac.stdout
          and "~/.config/hypr/dms/windowrules.lua.vor-alpe-1.1 – Sicherung – bleibt" in ac.stdout
          and "    ~/%s: bind = SUPER, K, exec, ~/.local/bin/dms kill\n" % KONF_H in ac.stdout
          and "Hielte an" not in ac.stdout
          and rc_j == 0 and lies(heim, KONF_H) == KONF_H_10.replace("source = ~/.config/hypr/alpe.conf\n", "")
          and sorted(os.listdir(hdms)) == ["binds-user.lua.vor-umzug", "windowrules.lua.vor-alpe-1.1"]
          and os.path.isdir(os.path.join(heim, ".config/hypr/alpe"))
          and umzug_unterschiede(st0, baeume.stand(heim), heim) == []
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
          "F1.10b: hypr/dms/ – die kopierten Quellen gehen, die Sicherungen (*.vor-umzug, windowrules.lua.vor-alpe-1.1) "
          "bleiben samt Ordner; die Zeile mit der Marke geht, die übrigen bleiben; Aufrufe von dms mit Pfad genannt",
          ac.stdout[-2500:] + aus_j[-800:] + str(umzug_unterschiede(st0, baeume.stand(heim), heim)))
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(zr.returncode == 0 and "~/%s: Zeilen mit der Marke wieder eingesetzt" % KONF_H in zr.stdout
          and lies(heim, KONF_H) == KONF_H_10 and nach_rueckweg(st0, heim) == []
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
          "F1.10b: Rückweg – die Zeile mit der Marke wieder eingesetzt, dann der Schritt «Hyprland»: hyprland.conf wie "
          "vor dem Umzug; Baum wie vorher, Sicherungen gleich", zr.stdout[-2000:] + str(nach_rueckweg(st0, heim)))
    shutil.rmtree(heim, ignore_errors=True)

    # Ordner-Verweise (Nr. 153 (5)): ~/.local/state/dms als Verweis – «aufraeumen» hält an (4) und schreibt nichts; nach dem
    # Aufräumen ~/.local/lib als Verweis – der Rückweg hält an (4) und schreibt nichts
    heim, sich = baum("kde")
    lauf(heim, "KDE")
    os.rename(os.path.join(heim, ".local/state/dms"), os.path.join(heim, "dotfiles-state"))
    baeume.verweis(heim, ".local/state/dms", "../../dotfiles-state")
    st1 = baeume.stand(heim)
    ac = lauf(heim, "KDE", "aufraeumen", "--check")
    rc_v, aus_v = lauf_pty(heim, "j", "aufraeumen")
    ok_v = (ac.returncode == 0 and "Hielte an" in ac.stdout and "~/.local/state/dms ist ein Verweis" in ac.stdout
            and rc_v == 4 and "~/.local/state/dms ist ein Verweis" in aus_v
            and baeume.unterschiede(st1, baeume.stand(heim)) == [])
    os.remove(os.path.join(heim, ".local/state/dms"))
    os.rename(os.path.join(heim, "dotfiles-state"), os.path.join(heim, ".local/state/dms"))
    rc_j, aus_j = lauf_pty(heim, "j", "aufraeumen")
    os.rename(os.path.join(heim, ".local/lib"), os.path.join(heim, "dotfiles-lib"))
    baeume.verweis(heim, ".local/lib", "../dotfiles-lib")
    st2 = baeume.stand(heim)
    zc, zr = lauf(heim, "KDE", "--zurueck", "--check"), lauf(heim, "KDE", "--zurueck")
    check(ok_v and rc_j == 0 and zc.returncode == 0 and "hielte an" in zc.stdout and "~/.local/lib ist ein Verweis" in zc.stdout
          and zr.returncode == 4 and "Rückweg angehalten, nichts geschrieben" in zr.stdout
          and baeume.unterschiede(st2, baeume.stand(heim)) == []
          and (juengstes(heim).get("aufraeumen_befehl") or {}).get("status") == "fertig",
          "F1.10b: Ordner-Verweis auf dem Weg von «aufraeumen» – hält an (Rückgabewert 4), ändert nichts; ohne ihn läuft "
          "es; ~/.local/lib als Verweis nach dem Aufräumen – der Rückweg hält an (4) und schreibt nichts",
          ac.stdout[-800:] + aus_v[-500:] + zc.stdout[-500:] + zr.stdout[-500:])
    shutil.rmtree(heim, ignore_errors=True)

    # ==== Auflagen CB1–CB6 zu F1.10b (Prüfung vom 06.12.2026) ===========================================================
    # CB1: ~/.config/alpe nach dem Umzug als Verweis – «aufraeumen» hält an (4), bevor Sperre oder Protokoll entstehen
    heim, sich = baum("kde")
    lauf(heim, "KDE")
    os.rename(os.path.join(heim, ".config/alpe"), os.path.join(heim, "dotfiles-alpe"))
    baeume.verweis(heim, ".config/alpe", "../dotfiles-alpe")
    st1 = baeume.stand(heim)
    ac = lauf(heim, "KDE", "aufraeumen", "--check")
    rc_v, aus_v = lauf_pty(heim, "j", "aufraeumen")
    check(ac.returncode == 0 and "Hielte an, nichts geschrieben (Rückgabewert 4)" in ac.stdout
          and "~/.config/alpe ist ein Verweis" in ac.stdout and rc_v == 4 and "~/.config/alpe ist ein Verweis" in aus_v
          and "Diese Einträge entfernen?" not in aus_v and baeume.unterschiede(st1, baeume.stand(heim)) == [],
          "CB1 zu F1.10b: ~/.config/alpe als Verweis – «--check» nennt den Halt, «aufraeumen» endet mit 4 vor der Rückfrage; "
          "keine Sperre, kein Protokoll, nichts geändert (auch nicht hinter dem Verweis)", ac.stdout[-800:] + aus_v[-600:])
    shutil.rmtree(heim, ignore_errors=True)

    # CB2: nach einem begonnenen Rückweg lehnt «aufraeumen» ab (1) – Marke fertig weg (Abbruch an Stelle 1), bzw. nach
    # einem fertigen Aufräumen ist «aufraeumen» schon zurückgenommen, der Rückweg aber nicht zu Ende
    heim, sich = baum("kde")
    st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
    lauf(heim, "KDE")
    z1 = lauf(heim, "KDE", "--zurueck", extra={"ALPE_UMZUG_ABBRUCH": "1"})
    st1 = baeume.stand(heim)
    a1, (rc_a1, aus_a1) = lauf(heim, "KDE", "aufraeumen", "--check"), lauf_pty(heim, "j", "aufraeumen")
    ok1 = (z1.returncode == 99 and not os.path.lexists(os.path.join(heim, U, "fertig")) and a1.returncode == 1
           and "Rückweg begonnen" in a1.stdout and rc_a1 == 1 and "Rückweg begonnen" in aus_a1
           and baeume.unterschiede(st1, baeume.stand(heim)) == [])
    nochmal = lauf(heim, "KDE")                   # der Umzug holt die Marke nach – dann läuft «aufraeumen»
    rc_j, aus_j = lauf_pty(heim, "j", "aufraeumen")
    ok2 = nochmal.returncode == 0 and os.path.isfile(os.path.join(heim, U, "fertig")) and rc_j == 0 and "Aufgeräumt:" in aus_j
    # der Rückweg hält an Schritt 10 an (Rückgabewert 1, wie in der Prüfung beschrieben) – «aufraeumen» ist dann schon
    # zurückgenommen, der Status der Generation noch «fertig»
    zl = werkzeug_umzug(heim, "KDE", "def halt(ctx):\n    raise u.SchrittFehler('Testhalt')\n"
                                     "u.SCHRITTE = tuple(s if s[0] != 'aufraeumen' else s[:4] + (halt,) for s in u.SCHRITTE)\n"
                                     "print('rc', u.zuruecknehmen(False))\n")
    p = juengstes(heim)
    st2 = baeume.stand(heim)
    a2, (rc_a2, aus_a2) = lauf(heim, "KDE", "aufraeumen", "--check"), lauf_pty(heim, "j", "aufraeumen")
    ok3 = ("rc 1" in zl.stdout and "Testhalt" in zl.stdout
           and p.get("status") == "fertig" and p["aufraeumen_befehl"]["status"] == "zurueckgenommen"
           and a2.returncode == 1 and "Rückweg begonnen – zuerst «alpe umzug --zurueck» zu Ende" in a2.stdout
           and rc_a2 == 1 and "Rückweg begonnen" in aus_a2 and "Aufgeräumt" not in aus_a2
           and "Nichts mehr zu entfernen" not in aus_a2 and baeume.unterschiede(st2, baeume.stand(heim)) == [])
    zr = lauf(heim, "KDE", "--zurueck")
    check(ok1 and ok2 and ok3 and zr.returncode == 0 and nach_rueckweg(st0, heim) == []
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
          "CB2 zu F1.10b: Rückweg begonnen (Marke fertig weg; bzw. «aufraeumen» schon zurückgenommen, Rückweg nicht zu "
          "Ende) – «aufraeumen» und «--check» enden mit 1, nichts geändert, kein «Aufgeräumt»; nach einem neuen «alpe "
          "umzug» mit Marke läuft es; der fortgesetzte Rückweg stellt alles her",
          a1.stdout[-300:] + aus_a1[-300:] + zl.stdout[-400:] + zl.stderr[-400:] + a2.stdout[-300:] + aus_a2[-400:]
          + zr.stdout[-400:]
          + str((ok1, ok2, ok3)) + str(nach_rueckweg(st0, heim)))
    shutil.rmtree(heim, ignore_errors=True)

    # K2 des Prüfers zu 0.2 (CG1 am echten Ablauf): Umzug, «aufraeumen» mit «j», dann der Rückweg an Stelle 1 abgebrochen
    # (Marke fertig weg, «aufraeumen» noch «fertig») – «--auskunft aufraeumen» nennt den Rückweg, nicht «aufraeumen»;
    # der fortgesetzte Rückweg stellt alles her
    heim, sich = baum("kde")
    st0 = baeume.stand(heim)
    lauf(heim, "KDE")
    rc_k2, aus_k2 = lauf_pty(heim, "j", "aufraeumen")
    zk2 = lauf(heim, "KDE", "--zurueck", extra={"ALPE_UMZUG_ABBRUCH": "1"})
    pk2 = juengstes(heim)
    ak2 = lauf(heim, "KDE", "--auskunft", "aufraeumen")
    zk2b = lauf(heim, "KDE", "--zurueck")
    check(rc_k2 == 0 and "Aufgeräumt:" in aus_k2 and zk2.returncode == 99
          and not os.path.lexists(os.path.join(heim, U, "fertig"))
          and (pk2.get("aufraeumen_befehl") or {}).get("status") == "fertig"
          and ak2.returncode == 0 and ak2.stdout.startswith("Umzug auf 1.1: ") and "Rückweg begonnen" in ak2.stdout
          and "alpe umzug --zurueck" in ak2.stdout
          and "aufraeumen --check" not in ak2.stdout
          and zk2b.returncode == 0 and nach_rueckweg(st0, heim) == [],
          "K2 zu 0.2 (CG1 am echten Ablauf): Rückweg nach «aufraeumen» an Stelle 1 abgebrochen – «--auskunft aufraeumen» "
          "nennt den begonnenen Rückweg; fortgesetzt ist der Baum wie vorher",
          aus_k2[-300:] + zk2.stdout[-300:] + str((pk2.get("aufraeumen_befehl") or {}).get("status")) + ak2.stdout
          + zk2b.stdout[-400:] + str(nach_rueckweg(st0, heim)))
    shutil.rmtree(heim, ignore_errors=True)

    # CB3 und F1 zu F1.10b: die Liste vergleicht schon heute mit dem Archiv – ein seit dem Sichern geänderter Eintrag steht
    # unter «Bleibt» mit Grund (auch vor der Rückfrage gleich); Kollisionen aus Schritt 4 bleiben mit Grund
    heim, sich = baum("kde")
    baeume.datei(heim, ".config/alpe/plugin_settings.json", "{}\n")      # Kollision in Schritt 4
    lauf(heim, "KDE")
    with open(os.path.join(heim, ".local/state/dms/session.json"), "a", encoding="utf-8") as handle:
        handle.write("\n")                        # 1.0 schreibt bis zum Neustart weiter (B3 der Prüfung)
    ac = lauf(heim, "KDE", "aufraeumen", "--check")
    rc_j, aus_j = lauf_pty(heim, "j", "aufraeumen")
    teil = ac.stdout.split("Bleibt:")
    check(ac.returncode == 0 and len(teil) == 2 and "~/.local/state/dms/session.json" not in teil[0]
          and "~/.local/state/dms/session.json – seit dem Sichern geändert – bleibt" in teil[1]
          and "    ~/.local/state/dms/\n" not in teil[0]
          and "~/.config/dms/plugin_settings.json – nicht umgezogen (Kollision: ~/.config/alpe/plugin_settings.json gab "
              "es schon, die Datei von 1.1 blieb) – bleibt" in teil[1]
          and rc_j == 0 and aus_j.split("Diese Einträge entfernen?")[0].split("\n", 1)[-1] == ac.stdout.split("\n", 1)[-1]
          and os.path.isfile(os.path.join(heim, ".local/state/dms/session.json"))
          and os.path.isfile(os.path.join(heim, ".config/dms/plugin_settings.json")),
          "CB3 zu F1.10b: ein seit dem Sichern geänderter Eintrag steht schon in der Liste unter «Bleibt» (nicht unter «Wird "
          "entfernt», sein Ordner nicht unter den leeren); Kollision aus Schritt 4 mit Grund; dieselbe Liste vor der "
          "Rückfrage; beide bleiben", ac.stdout[-3000:] + aus_j[-400:])
    shutil.rmtree(heim, ignore_errors=True)

    # F1 zu F1.10b: eine Quelle in hypr/dms/ im Fall «bleibt» (die Fassung von 1.1 lag schon in hypr/alpe/) bleibt mit Grund
    heim, sich = baum("hyprland")
    baeume.datei(heim, ".config/hypr/alpe/colors.lua", "-- Farben von 1.1 (Testbaum)\n")
    lauf(heim, "Hyprland")
    ac = lauf(heim, "Hyprland", "aufraeumen", "--check")
    rc_j, aus_j = lauf_pty(heim, "j", "aufraeumen", desktop="Hyprland")
    check(ac.returncode == 0 and "~/.config/hypr/dms/colors.lua – nicht umgezogen (die Fassung von 1.1 lag schon in "
                                 "hypr/alpe/) – bleibt" in ac.stdout
          and rc_j == 0 and os.path.isfile(os.path.join(heim, ".config/hypr/dms/colors.lua")),
          "F1 zu F1.10b: hypr/dms/colors.lua im Fall «bleibt» – genannt mit Grund, bleibt", ac.stdout[-2500:] + aus_j[-400:])
    shutil.rmtree(heim, ignore_errors=True)

    # CB4: «Aufräumen angehalten» – Dateisystem (~/.local/bin schreibgeschützt), Schutzliste und Git-Baum (Einträge in einem
    # fremd geänderten Protokoll); jeweils fortsetzbar, danach fertig
    heim, sich = baum("kde")
    st_sich = baeume.stand(heim, sich)
    lauf(heim, "KDE")
    lb = os.path.join(heim, ".local/bin")
    os.chmod(lb, 0o555)
    try:
        rc_o, aus_o = lauf_pty(heim, "j", "aufraeumen")
    finally:
        os.chmod(lb, 0o755)
    ab_o = (juengstes(heim).get("aufraeumen_befehl") or {}).get("status")
    pfad_p = os.path.join(heim, U, "protokoll.json")

    def einschieben(pfad):
        with open(pfad_p, encoding="utf-8") as handle:
            pr = json.load(handle)
        pr["aufraeumen_befehl"]["plan"]["weg"].insert(0, {"pfad": pfad, "gruppe": "dateien", "status": "geplant"})
        with open(pfad_p, "w", encoding="utf-8") as handle:
            json.dump(pr, handle)
    einschieben(".config/dms/settings.json.bak")
    rc_s, aus_s = lauf_pty(heim, "j", "aufraeumen")
    with open(pfad_p, encoding="utf-8") as handle:
        pr = json.load(handle)
    pr["aufraeumen_befehl"]["plan"]["weg"].pop(0)
    with open(pfad_p, "w", encoding="utf-8") as handle:
        json.dump(pr, handle)
    einschieben("dux-shell/quickshell/shell.qml")
    rc_g, aus_g = lauf_pty(heim, "j", "aufraeumen")
    with open(pfad_p, encoding="utf-8") as handle:
        pr = json.load(handle)
    pr["aufraeumen_befehl"]["plan"]["weg"].pop(0)
    with open(pfad_p, "w", encoding="utf-8") as handle:
        json.dump(pr, handle)
    rc_f, aus_f = lauf_pty(heim, "j", "aufraeumen")
    check(rc_o == 1 and "Aufräumen angehalten – " in aus_o and "~/.local/bin/dms" in aus_o and ab_o == "laeuft"
          and rc_s == 1 and "Aufräumen angehalten – Schutzliste: ~/.config/dms/settings.json.bak wird nicht entfernt" in aus_s
          and rc_g == 1 and "Aufräumen angehalten – ~/dux-shell/quickshell/shell.qml liegt in einem Git-Arbeitsbaum von "
                            "Alpe 1.0" in aus_g
          and os.path.isfile(os.path.join(heim, "dux-shell/quickshell/shell.qml"))
          and rc_f == 0 and "Aufgeräumt:" in aus_f and juengstes(heim)["aufraeumen_befehl"]["status"] == "fertig"
          and not os.path.lexists(os.path.join(heim, ".local/bin/dms"))
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
          "CB4 zu F1.10b: «Aufräumen angehalten» (Rückgabewert 1, fortsetzbar) – ~/.local/bin schreibgeschützt, ein Eintrag "
          "der Schutzliste, ein Eintrag im Git-Baum von 1.0; nichts davon entfernt, Sicherungen gleich; danach fertig",
          aus_o[-500:] + aus_s[-400:] + aus_g[-400:] + aus_f[-400:])
    shutil.rmtree(heim, ignore_errors=True)

    # CB4: _ersetze_bytes liefert False (die Datei mit der Marke ändert sich zwischen Lesen und Ersetzen) – angehalten,
    # die Zeilen bleiben «geplant»; ungestört setzt «aufraeumen» fort, die fremde Änderung bleibt
    heim, sich = baum_10b()
    lauf(heim, "Hyprland")
    te = werkzeug_umzug(heim, "Hyprland", "ZIEL = '/%s'\n" % KONF_H + stoeren +
                        "import io, sys\nclass T(io.StringIO):\n    def isatty(self):\n        return True\n"
                        "sys.stdin = T('j\\n')\nos.environ['ALPE_UMZUG_BOOT_ID'] = 'boot-nach-neustart'\n"
                        "u._ersetze_bytes = immer\nrc = u.aufraeumen_befehl(False)\n"
                        "_o, p = u.aktuelle_generation()\nab = p['aufraeumen_befehl']\n"
                        "print(json.dumps([rc, zaehler[0], [m['status'] for m in ab['plan']['marken']], ab['status']]))\n")
    re_ = json.loads(te.stdout.strip().splitlines()[-1]) if te.returncode == 0 and te.stdout.strip() else []
    rc_f, aus_f = lauf_pty(heim, "j", "aufraeumen", desktop="Hyprland")
    check(len(re_) == 4 and re_[0] == 1 and re_[1] == 1 and re_[2] == ["geplant"] and re_[3] == "laeuft"
          and "Aufräumen angehalten – ~/%s wurde während des Aufräumens geändert" % KONF_H in te.stdout
          and rc_f == 0 and HYPR_MARKE_T not in (lies(heim, KONF_H) or "") and "# fremd 1\n" in (lies(heim, KONF_H) or ""),
          "CB4 zu F1.10b: ändert sich die Datei mit der Marke zwischen Lesen und Ersetzen, hält «aufraeumen» an (1, Zeilen "
          "«geplant», nichts ersetzt); danach setzt es fort, die fremde Änderung bleibt", te.stdout[-800:] + te.stderr[-800:]
          + aus_f[-400:])
    shutil.rmtree(heim, ignore_errors=True)

    # CB4: Rückweg nach dem Aufräumen – die Datei mit der Marke seither geändert: die Zeilen kommen nicht zurück, die
    # Änderung bleibt; eine entfernte Quelle seither neu angelegt: bleibt und wird genannt
    heim, sich = baum_10b()
    lauf(heim, "Hyprland")
    rc_j, aus_j = lauf_pty(heim, "j", "aufraeumen", desktop="Hyprland")
    with open(os.path.join(heim, KONF_H), "a", encoding="utf-8") as handle:
        handle.write("# eigene Zeile nach dem Aufräumen\n")
    baeume.datei(heim, ".config/dms/settings.json", '{"neu": "nach dem Aufräumen"}\n')
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(rc_j == 0 and "~/%s seit dem Aufräumen geändert – die Zeilen mit der Marke kommen nicht zurück: # alpe-umzug "
                        "1.1: source = ~/.config/hypr/alpe.conf" % KONF_H in zr.stdout
          and "# eigene Zeile nach dem Aufräumen\n" in (lies(heim, KONF_H) or "")
          and "~/.config/dms/settings.json seit dem Aufräumen neu angelegt – bleibt" in zr.stdout
          and lies(heim, ".config/dms/settings.json") == '{"neu": "nach dem Aufräumen"}\n',
          "CB4 zu F1.10b: Rückweg von «aufraeumen» – Datei mit der Marke seither geändert (Zeilen kommen nicht zurück, die "
          "Änderung bleibt); entfernte Quelle seither neu angelegt (bleibt, genannt)", zr.stdout[-2500:])
    shutil.rmtree(heim, ignore_errors=True)

    # Punkt 2.2: Abbruch an jeder Stelle von «aufraeumen» (Hyprland-Baum mit der Marke) – dann fortgesetzt bzw. Rückweg
    stellen10b = 0
    for n in range(1, 300):
        heim, sich = baum_10b()
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        lauf(heim, "Hyprland")
        rc_a, aus_a = lauf_pty(heim, "j", "aufraeumen", extra={"ALPE_UMZUG_ABBRUCH": str(n)}, desktop="Hyprland")
        if rc_a != 99:
            check(rc_a == 0, "F1.10b: «aufraeumen» endet nach %d erzwungenen Abbrüchen ohne Abbruch (Rückgabewert 0)"
                  % stellen10b, aus_a[-800:])
            shutil.rmtree(heim, ignore_errors=True)
            break
        stellen10b += 1
        if n % 2:
            rc_f, aus_f = lauf_pty(heim, "j", "aufraeumen", desktop="Hyprland")
            bp = juengstes(heim).get("aufraeumen_befehl") or {}
            ok = (rc_f == 0 and bp.get("status") == "fertig" and HYPR_MARKE_T not in (lies(heim, KONF_H) or "")
                  and all(e["status"] == "fertig" for e in bp["plan"]["weg"])
                  and not any(os.path.lexists(os.path.join(heim, e["pfad"])) for e in bp["plan"]["weg"])
                  and umzug_unterschiede(st0, baeume.stand(heim), heim) == [])
        else:
            fort = lauf(heim, "Hyprland", "--zurueck")
            aus_f = fort.stdout
            ok = fort.returncode == 0 and nach_rueckweg(st0, heim) == [] and lies(heim, KONF_H) == KONF_H_10
        reste = alle_reste(heim) + [x for o in (".config/hypr", ".config/dms", ".local/state", ".local/lib")
                                    if os.path.isdir(os.path.join(heim, o))
                                    for x in os.listdir(os.path.join(heim, o)) if x.endswith(".neu")]
        check(rc_a == 99 and ok and not reste and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.10b: «aufraeumen» an Stelle %d abgebrochen, dann %s – keine Temp-Reste, Sicherungen unverändert"
              % (n, "fortgesetzt" if n % 2 else "Rückweg"), aus_a[-300:] + aus_f[-600:] + str(reste))
        shutil.rmtree(heim, ignore_errors=True)
    # … und an jeder Stelle des Rückwegs von «aufraeumen», dann fortgesetzt
    for n in range(1, 300):
        heim, sich = baum_10b()
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        lauf(heim, "Hyprland")
        rc_a, aus_a = lauf_pty(heim, "j", "aufraeumen", desktop="Hyprland")
        if rc_a != 0:
            check(False, "F1.10b: «aufraeumen» vor dem Rückweg-Abbruch an Stelle %d – Rückgabewert %d" % (n, rc_a),
                  aus_a[-800:])
            shutil.rmtree(heim, ignore_errors=True)
            break
        ab = lauf(heim, "Hyprland", "--zurueck", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0 or (juengstes(heim).get("aufraeumen_befehl") or {}).get("status") == "zurueckgenommen":
            shutil.rmtree(heim, ignore_errors=True)
            break
        stellen10b += 1
        fort = lauf(heim, "Hyprland", "--zurueck")
        reste = alle_reste(heim)
        check(ab.returncode == 99 and fort.returncode == 0 and nach_rueckweg(st0, heim) == [] and not reste
              and lies(heim, KONF_H) == KONF_H_10 and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.10b: Rückweg von «aufraeumen» an Stelle %d abgebrochen, dann fortgesetzt – Baum wie vorher" % n,
              ab.stdout[-300:] + fort.stdout[-600:] + str(nach_rueckweg(st0, heim)) + str(reste))
        shutil.rmtree(heim, ignore_errors=True)
    check(stellen10b >= 40, "F1.10b: Abbruchstellen in «aufraeumen» und seinem Rückweg erzwungen: %d" % stellen10b)

    # ==== F1.11: ganzer Rückweg (Auftrag 1.3; Plan 7.2 «Rückweg», 7.5, 7.7, 7.10; Nr. 57, 58, 152 (12), 153 (9)) ==========
    import shlex
    import tarfile

    # Gleiche Liste wie «alpe restore» (Plan 7.10 F1.11): jeder Eintrag von RESTORE_SKIP und RESTORE_SKIP_NAMEN in
    # tools/alpe gilt auch der Schutzliste des Umzugs als Sicherung, samt allem darunter – aus_archiv und die Rückwege der
    # Schritte prüfen sie. Ausnahmen mit Grund:
    RESTORE_AUSNAHMEN = {
        ".config/systemd/user/alpe.service.d/entwicklung.conf":
            "Drop-in des Entwicklungsmodus von 1.1, keine Sicherung: restore lässt ihn aus, damit ein altes Archiv den "
            "Entwicklungsmodus nicht einschaltet; der Umzug liest und schreibt ihn nie (Schritt «Dienste» kennt nur die "
            "Drop-ins von dms.service und kde.conf)",
        # Plan 0.8 Nr. 158 (3)
        ".config/alpe/kde-vorher":
            "Zustand vor «alpe kde ein» (tools/kde-sitzung.sh), keine Sicherung: restore lässt ihn aus, damit ein altes "
            "Archiv keinen alten Stand bringt; der Umzug ändert, verschiebt und entfernt ihn nie (er nimmt aus "
            "~/.config/alpe nur, was er selbst anlegt, und löscht dort keine fremde Datei)",
    }
    alpe_text = open(os.path.join(REPO, "tools", "alpe"), encoding="utf-8").read()

    def bash_wert(name):
        m = re.search(r"^%s=(\S+)$" % name, alpe_text, re.M)
        return shlex.split(m.group(1))[0] if m else None

    def bash_liste(name):
        m = re.search(r"^%s=\((.*?)\)" % name, alpe_text, re.M | re.S)
        werte = shlex.split(m.group(1)) if m else []
        return [bash_wert(w[1:]) if w.startswith("$") else w for w in werte]
    skip_pfade, skip_namen = bash_liste("RESTORE_SKIP"), bash_liste("RESTORE_SKIP_NAMEN")
    ungeschuetzt = [p for p in skip_pfade if not (werkzeug.ist_geschuetzt(p) and werkzeug.ist_geschuetzt(p + "/innen/datei"))]
    beispiele = [".config/irgendwo/" + n.replace("*", "beispiel") for n in skip_namen]
    ungeschuetzt += [b for b in beispiele if not (werkzeug.ist_geschuetzt(b) and werkzeug.ist_geschuetzt(b + "/innen"))]
    check(len(skip_pfade) >= 4 and len(skip_namen) >= 9 and None not in skip_pfade + skip_namen
          and sorted(ungeschuetzt) == sorted(RESTORE_AUSNAHMEN),
          "F1.11: jeder Eintrag der Liste von «alpe restore» (%d Pfade, %d Namen aus tools/alpe) ist auch für den Umzug eine "
          "Sicherung, ausser %s (Grund im Test)" % (len(skip_pfade), len(skip_namen), ", ".join(sorted(RESTORE_AUSNAHMEN))),
          str(skip_pfade) + str(skip_namen) + " ungeschützt: " + str(ungeschuetzt))

    # Erlaubte Abweichungen des Stands nach Hin- und Rückweg vom Stand davor (Zeilen von baeume.unterschiede). Jede Regel:
    # (Grund, Muster, Bedingung(Treffer, Stand davor, Stand danach, Namen im Archiv, z)); z["hin"] ist der Stand nach dem
    # Hinweg, z["vor_rueckweg"] der direkt vor dem Rückweg (nach «aufraeumen», sonst gleich z["hin"]). Alles andere ist
    # ein Fehler.
    ALPE_BAEUME = (".config/alpe", ".local/state/alpe", ".cache/alpe", ".local/share/alpe")

    def in_alpe_baum(p):
        return any(p == w or p.startswith(w + "/") for w in ALPE_BAEUME)

    def beruehrt(p, st0, st_z):
        """CC1 zu F1.11: P hat der Weg bis zum Stand ST_Z entfernt oder ersetzt (fehlt dort oder hat einen anderen Inode als
        vorher). Nur dann darf der Rückweg P mit neuem Inode aus dem Archiv zurückspielen; ein Eintrag, den der Weg nicht
        berührt hat, bleibt mit seinem Inode liegen, auch wenn er im Archiv steht."""
        return p not in st_z or st_z[p][0] == "fehlt" or (p in st0 and st_z[p][2] != st0[p][2])
    ERLAUBT_RUECKWEG = (
        ("umzug-1.1/: Protokoll, Archiv und Generationen des Umzugs bleiben als Sicherung (Plan 7.7; Nr. 57, 152 (12)); "
         "die Notiz des Nutzers darin bleibt unberührt",
         r"neu: \.config/alpe/umzug-1\.1(/(?!notiz-des-nutzers\.txt$).+)?|geändert \(Änderungszeit\): \.config/alpe/umzug-1\.1",
         lambda m, st0, st1, ar, z: True),
        ("~/.config/alpe ändert seine Zeit, wenn der Umzug umzug-1.1/ darin neu anlegt (der Ordner bleibt, Plan 7.7)",
         r"geändert \(Änderungszeit\): \.config/alpe",
         lambda m, st0, st1, ar, z: ".config/alpe/umzug-1.1" not in st0),
        ("*.vor-alpe-1.1: die Fassung vor dem Umschreiben einer Datei, die es vorher gab, bleibt (Plan 7.7)",
         r"neu: (.+)\.vor-alpe-1\.1",
         lambda m, st0, st1, ar, z: m.group(1) in st0 and st0[m.group(1)][0] != "fehlt"),
        ("plugins.beiseite/<Zeit>/: die neue Sicherung der eigenen Plugin-Kopien bleibt, die Kopien kommen zurück (Plan 7.7, "
         "F1.3b); der Ordner ändert dafür seine Zeit; der Unterordner von 1.0 bleibt unberührt",
         r"neu: \.config/alpe/plugins\.beiseite/(?!20261021-091500(/|$))[^/]+(/.+)?|"
         r"geändert \(Änderungszeit\): \.config/alpe/plugins\.beiseite",
         lambda m, st0, st1, ar, z: True),
        ("layout.vorher.json: die Layout-Sicherung, die Schritt 4 einmal kopiert, bleibt (Nr. 149 (4), Plan 7.7)",
         r"neu: \.local/state/alpe/layout\.vorher\.json",
         lambda m, st0, st1, ar, z: True),
        ("eigene Plugin-Kopien aus der neuen plugins.beiseite/<Zeit>/ zurückkopiert: neuer Inode, Inhalt, Rechte und Zeit "
         "wie vorher (Plan 7.7, F1.3b)",
         r"geändert \(Inode\): \.config/alpe/plugins/(.+)",
         lambda m, st0, st1, ar, z: any(k.startswith(".config/alpe/plugins.beiseite/") and k.endswith("/" + m.group(1))
                                        and k not in st0 for k in st1)),
        # namentlich aus dem Archiv zurückgespielt – neuer Inode, Inhalt bzw. Ziel, Rechte und Zeit wie vorher (Plan 7.7);
        # je Schritt genau seine Einträge, und nur solche, die der Hinweg entfernt oder ersetzt hat (CC1), damit ein
        # Rückweg, der das Archiv als Ganzes entpackt, auffällt (Auftrag 1.3)
        ("Schritt 10 «Aufräumen»: ~/.local/bin/alpe und dev.duxlabs.shell.desktop aus dem Archiv zurück (neuer Inode)",
         r"geändert \(Inode\): (\.local/bin/alpe|\.local/share/applications/dev\.duxlabs\.shell\.desktop)",
         lambda m, st0, st1, ar, z: m.group(1) in ar and beruehrt(m.group(1), st0, z["hin"])),
        ("Schritt «Dienste»: Drop-ins von dms.service und der wants-Verweis aus dem Archiv zurück (neue Inodes, Plan 7.7)",
         r"geändert \(Inode\): (\.config/systemd/user/dms\.service\.d(/[^/]+)?|"
         r"\.config/systemd/user/[^/]+\.target\.wants/dms\.service)",
         lambda m, st0, st1, ar, z: m.group(1) in ar and beruehrt(m.group(1), st0, z["hin"])),
        ("Schritt 5 «Sperre» (KDE): die Nutzerkopie org.alpe.desktop aus dem Archiv zurück (neue Inodes, Plan 7.7)",
         r"geändert \(Inode\): (\.local/share/plasma/shells/org\.alpe\.desktop(/.+)?)",
         lambda m, st0, st1, ar, z: m.group(1) in ar and beruehrt(m.group(1), st0, z["hin"])),
        ("Schritt «Hyprland»: hypr/alpe.conf aus dem Archiv zurück (neuer Inode, Plan 7.7)",
         r"geändert \(Inode\): (\.config/hypr/alpe\.conf)",
         lambda m, st0, st1, ar, z: m.group(1) in ar and beruehrt(m.group(1), st0, z["hin"])),
        ("im Rückweg zurückgeschrieben (Inhalt und Rechte wie vorher, neuer Inode, neue Zeit); die Fassung des Umzugs davor "
         "liegt als *.vor-alpe-1.1 daneben (Plan 7.7)",
         # «Inode» darf gegenüber dem Stand vor dem Umzug fehlen (Teil 5 vom 08.12.2026): ext4 mit Journal vergibt eine
         # frei gewordene Nummer sofort wieder (fs/ext4/ialloc.c, check_recently_deleted nur ohne Journal) – die Nummer der
         # beim Hinweg ersetzten Datei kann an die im Rückweg geschriebene gehen. «Neue Datei» bleibt geprüft: dann muss die
         # Nummer sich gegenüber dem Stand vor dem Rückweg geändert haben (die alte und die neue Datei bestehen beim
         # Umbenennen zugleich, die Nummer vor dem Rückweg kann nicht zurückkommen). Inhalt und Rechte vergleicht stand().
         # Plan 0.8 Nr. 157 (9): «Nummer gegenüber dem Stand vor dem Rückweg neu» gilt immer, auch wenn «Inode» in der
         # Zeile steht – so fällt auch ein Rückweg auf, der eine beim Hinweg ersetzte Datei an Ort und Stelle beschreibt.
         # Eine wiederverwendete Nummer kennzeichnet nummern_wiederverwendet() (st1[p][2] ist dann ein Tupel, also neu).
         r"geändert \((Inode, )?Änderungszeit\): (.+)",
         lambda m, st0, st1, ar, z: (m.group(2) + ".vor-alpe-1.1" in st1 and m.group(2) + ".vor-alpe-1.1" not in st0
                                     and (m.group(2) not in z["vor_rueckweg"]
                                          or z["vor_rueckweg"][m.group(2)][2] != st1[m.group(2)][2]))),
        ("Ordnerzeiten ausserhalb der Bäume …/alpe bleiben auf dem Stand des Rückwegs (Nr. 153 (9))",
         r"geändert \(Änderungszeit\): (.+)",
         lambda m, st0, st1, ar, z: st0[m.group(1)][0] == "ordner" and not in_alpe_baum(m.group(1))),
    )

    def archiv_namen(heim, gen=""):
        with tarfile.open(os.path.join(heim, ".config/alpe/umzug-1.1", gen, "sicherung.tar.gz"), "r:gz") as tar:
            return {m.name.rstrip("/") for m in tar.getmembers()}

    def nummern_wiederverwendet(st0, st1, z):
        """Teil 1.3 vom 09.12.2026: ST1 mit «neuer Inode» für Einträge, deren Nummer am Ende wieder die von ST0 ist, obwohl
        der Eintrag vor dem Rückweg (z["vor_rueckweg"]) fehlte oder eine andere Nummer trug, und die Datei von ST0 vor dem
        Rückweg nirgends im Baum weiterlebte (gleiche Nummer, Art, Inhalt und Zeit – dann wäre sie nur umbenannt worden).
        Dann hat der Rückweg eine neue Datei angelegt, und das Dateisystem gab ihr die frei gewordene Nummer zurück (ext4
        mit Journal, Teil 5 vom 08.12.2026). Ohne diese Kennzeichnung fehlte die Zeile «geändert (Inode)» je nach
        Dateisystem: eine Regel für genau einen Pfad (etwa hypr/alpe.conf) würde dort nicht getroffen und «keine tote
        Regel» sporadisch rot. Nichts wird damit erlaubt: die Zeile entsteht wie auf einem Dateisystem ohne Wiederverwendung
        oder strenger (ein Eintrag, den der Hinweg umbenennt und dabei ändert, zählt als neu) und läuft durch dieselben
        Regeln samt Bedingungen."""
        vr = z["vor_rueckweg"]
        lebend = {}
        for v in vr.values():
            if v[0] != "fehlt":
                lebend.setdefault(v[2], []).append(v)
        aus = dict(st1)
        for p, b in st1.items():
            a = st0.get(p)
            if a is None or a[0] == "fehlt" or b[0] == "fehlt" or a[2] != b[2]:
                continue
            c = vr.get(p)
            if c is not None and c[0] != "fehlt" and c[2] == b[2]:
                continue
            if any(v[0] == a[0] and v[1] == a[1] and v[3] == a[3] for v in lebend.get(b[2], [])):
                continue
            aus[p] = b[:2] + (("wiederverwendet", b[2]),) + b[3:]
        return aus

    def abweichungen(st0, st1, ar, regeln, z):
        """(nicht erlaubte Zeilen, {Grund: Zahl der Treffer}); Z wie bei ERLAUBT_RUECKWEG. Eine wiederverwendete
        Inode-Nummer zählt als neuer Inode (nummern_wiederverwendet)."""
        offen, treffer = [], {}
        st1 = nummern_wiederverwendet(st0, st1, z)
        for u in baeume.unterschiede(st0, st1):
            for grund, muster, bedingung in regeln:
                m = re.fullmatch(muster, u)
                if m and bedingung(m, st0, st1, ar, z):
                    treffer[grund] = treffer.get(grund, 0) + 1
                    break
            else:
                offen.append(u)
        return offen, treffer

    def rueckweg_folge(text):
        """Die Nummern der Zeilen «Schritt N – …: zurückgenommen» in der Reihenfolge der Ausgabe."""
        return [int(n) for n in re.findall(r"^Schritt (\d+) – .*: zurückgenommen$", text, re.M)]

    def inhalt(st):
        """Art, Inhalt und Rechte ohne die Sicherungen des Umzugs (umzug-1.1/, plugins.beiseite/<Zeit>/ ausser dem von 1.0)."""
        return {k: (v[0], v[1], v[4]) for k, v in st.items()
                if not (k == ".config/alpe/umzug-1.1" or k.startswith(".config/alpe/umzug-1.1/")
                        or (k.startswith(".config/alpe/plugins.beiseite/")
                            and not k.startswith(".config/alpe/plugins.beiseite/20261021-091500")))}
    def rueckweg_liste_im_lauf(heim, desktop, art):
        """Nachtlauf vom 08.12.2026, 1.3 (Befund vom Mac): die erwartete Liste entsteht in derselben Umgebung wie der
        Lauf (HOME und XDG-Ordner des Temp-HOME, werkzeug_umzug), nicht im Testprozess – dessen XDG-Ordner können
        ausserhalb seines HOME liegen, und die Liste nennt Pfade unter XDG_CONFIG_HOME, XDG_STATE_HOME und XDG_DATA_HOME.
        Robust für Gegenproben gegen Stände ohne die Liste."""
        r = werkzeug_umzug(heim, desktop, "f = getattr(u, 'rueckweg_liste', None)\n"
                                          "print(json.dumps(f(%r) if f else ['(rueckweg_liste fehlt)']))\n" % art)
        try:
            return json.loads(r.stdout)
        except ValueError:
            return ["(rueckweg_liste nicht lesbar: %s)" % (r.stdout + r.stderr)[-300:]]

    listen = {}
    alle_regeln_getroffen = {}
    for art, desktop in (("kde", "KDE"), ("hyprland", "Hyprland")):
        for mit_umzug_ordner in (False, True):
            heim, sich = baum(art, mit_umzug_ordner=mit_umzug_ordner)
            liste = rueckweg_liste_im_lauf(heim, desktop, art)
            listen.setdefault(art, liste)
            st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
            hin = lauf(heim, desktop)
            st1 = baeume.stand(heim)
            ar = archiv_namen(heim)
            aufrufe_vorher = open(attrappen_protokoll, encoding="utf-8").read()
            zc = lauf(heim, desktop, "--zurueck", "--check")
            zr = lauf(heim, desktop, "--zurueck")
            aufrufe = open(attrappen_protokoll, encoding="utf-8").read()[len(aufrufe_vorher):].splitlines()
            st2 = baeume.stand(heim)
            offen, treffer = abweichungen(st0, st2, ar, ERLAUBT_RUECKWEG, {"hin": st1, "vor_rueckweg": st1})
            for g, z in treffer.items():
                alle_regeln_getroffen[g] = alle_regeln_getroffen.get(g, 0) + z
            folge = rueckweg_folge(zr.stdout)
            check(hin.returncode == 0 and zc.returncode == 0 and zr.returncode == 0 and offen == []
                  and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == []
                  and folge == list(range(len(werkzeug.SCHRITTE), 0, -1))
                  and zr.stdout.rstrip("\n").endswith("\n".join(liste)) and zc.stdout.rstrip("\n").endswith("\n".join(liste))
                  and not any(a.startswith("systemctl") for a in aufrufe),
                  "F1.11 (%s, %s umzug-1.1/): ganzer Hin- und Rückweg – Stand danach wie davor bis auf die erlaubten "
                  "Abweichungen mit Grund; Sicherungen bytegleich; Protokoll rückwärts (Schritt %d bis 1); --zurueck und "
                  "--check enden mit der Liste, was zurückgesetzt wird und was nicht; keine Unit umgeschaltet"
                  % (art, "mit" if mit_umzug_ordner else "ohne", len(werkzeug.SCHRITTE)),
                  # CC2 zu F1.11: die auslösenden Zeilen zuletzt, check() zeigt nur das Ende
                  "%s\nFolge: %s\nAufrufe: %s\nnicht erlaubt: %s" % (zr.stdout[-500:], folge, aufrufe[-5:], offen))
            # Danach ein zweiter Hinweg als zweite Generation: die erste bleibt unverändert, der Stand gleicht dem nach dem
            # ersten Hinweg (Inhalt, Art, Rechte; ohne die Sicherungen des Umzugs)
            st_gen1 = baeume.stand(heim, [".config/alpe/umzug-1.1/protokoll.json", ".config/alpe/umzug-1.1/sicherung.tar.gz"])
            zweit = lauf(heim, desktop)
            gens = gen_ordner(heim)
            st3 = baeume.stand(heim)
            ungleich = baeume.unterschiede({k: v + (0, 0) for k, v in inhalt(st1).items()},
                                           {k: v + (0, 0) for k, v in inhalt(st3).items()})
            check(zweit.returncode == 0 and len(gens) == 1 and protokoll(heim, gens[0])["status"] == "fertig"
                  and protokoll(heim)["status"] == "zurueckgenommen"
                  and baeume.unterschiede(st_gen1, baeume.stand(heim, [".config/alpe/umzug-1.1/protokoll.json",
                                                                       ".config/alpe/umzug-1.1/sicherung.tar.gz"])) == []
                  and ungleich == [] and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
                  "F1.11 (%s, %s umzug-1.1/): zweiter Hinweg nach dem Rückweg ist eine zweite Generation, die erste bleibt "
                  "unverändert; Inhalt wie nach dem ersten Hinweg; Sicherungen bytegleich"
                  % (art, "mit" if mit_umzug_ordner else "ohne"),
                  zweit.stdout[-500:] + "\nGenerationen: %s\nungleich: %s" % (gens, ungleich))
            shutil.rmtree(heim, ignore_errors=True)
    # die Listen je System aus dem ersten Lauf (in der Umgebung des Laufs entstanden) – für die Prüfungen unten
    liste_kde = listen.get("kde", ["(keine Liste)"])
    liste_hypr = listen.get("hyprland", ["(keine Liste)"])
    check(sorted(alle_regeln_getroffen) == sorted(g for g, _m, _b in ERLAUBT_RUECKWEG),
          "F1.11: jede erlaubte Abweichung kommt in den Läufen vor (keine tote Regel)",
          sorted(set(g for g, _m, _b in ERLAUBT_RUECKWEG) - set(alle_regeln_getroffen)))
    check("Nicht zurückgesetzt:" in liste_kde and not any("Plan" in z or "Nr." in z for z in liste_kde + liste_hypr)
          and any("DMS-RULE" in z for z in liste_hypr) and not any("DMS-RULE" in z for z in liste_kde)
          and any("kglobalaccel" in z for z in liste_kde) and not any("kglobalaccel" in z for z in liste_hypr),
          "F1.11: die Liste nennt je System das Zutreffende, ohne Verweise auf den Plan", liste_kde + liste_hypr)

    # Ganzer Weg mit «aufraeumen»: Hinweg, Neustart, «alpe umzug aufraeumen» (j), dann der Rückweg – dieselben Regeln und
    # dazu genau die Einträge, die «aufraeumen» entfernt oder ersetzt hat (CC1: fehlen nach «aufraeumen» oder haben dort
    # einen anderen Inode, und stehen im Archiv; nur in diesem Lauf erlaubt). Ein Eintrag im Archiv, den «aufraeumen»
    # liegen liess (etwa ein fremdes Plugin unter ~/.config/dms/plugins), behält seinen Inode.
    AUFRAEUMEN_ORTE = r"(\.(config|cache|local/state)/dms(/.+)?|\.local/lib/alpe(/.+)?|\.local/bin/dms|\.config/hypr/dms/[^/]+)"
    ERLAUBT_AUFRAEUMEN = (
        ("«aufraeumen»: Quellen von 1.0, der Bau und hypr/dms/ aus dem Archiv zurück (neue Inodes, Plan 7.7, F1.10b)",
         r"geändert \(Inode\): " + AUFRAEUMEN_ORTE,
         lambda m, st0, st1, ar, z: m.group(1) in ar and beruehrt(m.group(1), st0, z["vor_rueckweg"])),
    )
    for art, desktop in (("kde", "KDE"), ("hyprland", "Hyprland")):
        heim, sich = baum(art, mit_umzug_ordner=False)
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        hin = lauf(heim, desktop)
        st_hin = baeume.stand(heim)
        ar = archiv_namen(heim)
        au = lauf_pty(heim, "j", "aufraeumen", desktop=desktop)
        st_au = baeume.stand(heim)
        # CC1: Archivmitglieder unter denselben Orten, die «aufraeumen» liegen liess – es muss sie geben (sonst prüft die
        # Bedingung nichts), und sie behalten nach dem Rückweg ihren Inode
        liegen = sorted(p for p in ar if p in st_au and st_au[p][0] == "datei" and p in st0 and st_au[p][2] == st0[p][2]
                        and re.fullmatch(AUFRAEUMEN_ORTE, p))
        zr = lauf(heim, desktop, "--zurueck")
        st_end = baeume.stand(heim)
        offen, treffer = abweichungen(st0, st_end, ar, ERLAUBT_RUECKWEG + ERLAUBT_AUFRAEUMEN,
                                      {"hin": st_hin, "vor_rueckweg": st_au})
        neu_angelegt = [p for p in liegen if p not in st_end or st_end[p][2] != st0[p][2]]
        check(hin.returncode == 0 and au[0] == 0 and "Aufgeräumt" in au[1] and zr.returncode == 0
              and "«alpe umzug aufraeumen»: zurückgenommen" in zr.stdout and offen == []
              and treffer.get(ERLAUBT_AUFRAEUMEN[0][0], 0) >= 20
              and ".config/dms/plugins/wetterFremd/plugin.json" in liegen and neu_angelegt == []
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == []
              and rueckweg_folge(zr.stdout) == list(range(len(werkzeug.SCHRITTE), 0, -1)),
              "F1.11 (%s): ganzer Weg mit «aufraeumen» – der Rückweg nimmt es zuerst zurück, danach die Schritte rückwärts; "
              "Stand wie davor bis auf die erlaubten Abweichungen; was «aufraeumen» liegen liess (%d Archivmitglieder, "
              "darunter das fremde Plugin wetterFremd), behält seinen Inode; Sicherungen bytegleich" % (art, len(liegen)),
              "%s\n%s\nliegen gelassen: %d, neu angelegt: %s\nnicht erlaubt: %s"
              % (au[1][-300:], zr.stdout[-300:], len(liegen), neu_angelegt, offen))
        shutil.rmtree(heim, ignore_errors=True)

    # Was nach dem Umzug geändert wurde, bleibt (Auftrag 1.3, Plan 7.7): Einstellungen in ~/.config/alpe, ein neues Plugin,
    # unter Hyprland eine geänderte und eine neue Fensterregel (zurück als DMS-RULE mit den IDs von 1.0) und eine geänderte
    # Kopie in hypr/alpe/. Jede Abweichung über ERLAUBT_RUECKWEG hinaus steht mit Grund in NACH_DEM_UMZUG.
    for art, desktop in (("kde", "KDE"), ("hyprland", "Hyprland")):
        heim, sich = baum(art, mit_umzug_ordner=False)
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        hin = lauf(heim, desktop)
        st_hin = baeume.stand(heim)
        ar = archiv_namen(heim)
        with open(os.path.join(heim, ".config/alpe/settings.json"), "a", encoding="utf-8") as handle:
            handle.write("\n")
        einstellungen = lies(heim, ".config/alpe/settings.json")
        baeume.datei(heim, ".config/alpe/plugins/nachUmzug/plugin.json", '{"id": "nachUmzug"}\n')
        NACH_DEM_UMZUG = [
            ("Einstellungen nach dem Umzug in ~/.config/alpe geändert – bleiben (Plan 7.7)",
             r"neu: \.config/alpe/settings\.json"),
            ("Plugin nach dem Umzug installiert – bleibt, sein Ordner ändert die Zeit von plugins/ (Plan 7.7)",
             r"neu: \.config/alpe/plugins/nachUmzug(/plugin\.json)?|geändert \(Änderungszeit\): \.config/alpe/plugins"),
        ]
        if art == "hyprland":
            wr = lies(heim, ".config/hypr/alpe/windowrules.lua")
            wr = wr.replace('match = { class = "rechner" }, float = true', 'match = { class = "rechner" }, float = false') + \
                '\n-- ALPE-RULE: id=alpe_rule_2, name=Neu\nhl.window_rule({ match = { class = "neu" }, float = true })\n'
            baeume.datei(heim, ".config/hypr/alpe/windowrules.lua", wr)
            kopie = lies(heim, ".config/hypr/alpe/layout.lua") + "-- nach dem Umzug geändert (Test)\n"
            baeume.datei(heim, ".config/hypr/alpe/layout.lua", kopie)
            NACH_DEM_UMZUG += [
                ("Regeln nach dem Umzug geändert und angelegt – im aktuellen Stand zurück nach hypr/dms/ (Inhalt anders als "
                 "vorher, Nr. 58)",
                 # «Inode» darf fehlen, wenn die Nummer gegenüber dem Stand vor dem Rückweg neu ist (wiederverwendete
                 # Nummer wie oben, Teil 5 vom 08.12.2026); die Bedingung gilt immer (Plan 0.8 Nr. 157 (9))
                 r"geändert \(Inhalt, (Inode, )?Änderungszeit\): (\.config/hypr/dms/windowrules\.lua)",
                 lambda m, st0, st1, ar, z: (m.group(2) not in z["vor_rueckweg"]
                                             or z["vor_rueckweg"][m.group(2)][2] != st1[m.group(2)][2])),
                ("geänderte Kopien in hypr/alpe/ (Regeln, layout.lua) bleiben samt ihrem Ordner (Plan 7.7)",
                 r"neu: \.config/hypr/alpe(/windowrules\.lua|/layout\.lua)?"),
            ]
        st_vor = baeume.stand(heim)
        zr = lauf(heim, desktop, "--zurueck")
        # Einträge mit eigener Bedingung haben ein drittes Element, die übrigen gelten mit dem Muster allein
        regeln = ERLAUBT_RUECKWEG + tuple((e[0], e[1], e[2] if len(e) > 2 else (lambda *_a: True)) for e in NACH_DEM_UMZUG)
        offen, treffer = abweichungen(st0, baeume.stand(heim), ar, regeln, {"hin": st_hin, "vor_rueckweg": st_vor})
        ok_regeln = True
        if art == "hyprland":
            dms_wr = lies(heim, ".config/hypr/dms/windowrules.lua")
            ok_regeln = ("-- DMS-RULE: id=dms_rule_1, name=Rechner" in dms_wr and 'class = "rechner" }, float = false' in dms_wr
                         and "-- DMS-RULE: id=dms_rule_2, name=Neu" in dms_wr and "id=dms-floating-windows" in dms_wr
                         and "ALPE-RULE" not in dms_wr and "alpe_rule" not in dms_wr
                         and lies(heim, ".config/hypr/alpe/windowrules.lua") == wr
                         and lies(heim, ".config/hypr/alpe/layout.lua") == kopie)
        check(hin.returncode == 0 and zr.returncode == 0 and offen == []
              and all(e[0] in treffer for e in NACH_DEM_UMZUG)
              and lies(heim, ".config/alpe/settings.json") == einstellungen
              and os.path.isfile(os.path.join(heim, ".config/alpe/plugins/nachUmzug/plugin.json")) and ok_regeln
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.11 (%s): was nach dem Umzug geändert wurde, bleibt (Einstellungen, neues Plugin%s); jede weitere "
              "Abweichung mit Grund; Sicherungen bytegleich"
              % (art, ", Regeln als DMS-RULE mit den IDs von 1.0, geänderte Kopien in hypr/alpe/" if art == "hyprland" else ""),
              "%s\nTreffer: %s\nnicht erlaubt: %s" % (zr.stdout[-500:], sorted(treffer), offen))
        shutil.rmtree(heim, ignore_errors=True)

    # Vorher hier die Prüfung «F1.1–F1.10: kein fremdes Programm aufgerufen» über alle Läufe der Datei; jetzt je Teil
    # (umzug_gemeinsam.keine_fremden_aufrufe, die Folge der systemctl-Aufrufe von --jetzt in tests/test_umzug_dienste.py),
    # hier an derselben Stelle über die Läufe dieses Teils bis F1.11
    gem.keine_fremden_aufrufe(__file__)

    # ==== F1.12: Übergang install.sh, Auslöser (Auftrag 1.4; Plan 7.1, 7.10; Nr. 152 (2), (5), (11), (14)) ===========
    # Eigene Attrappen mit eigenem Protokoll (die Prüfung darüber bleibt bei F1.1–F1.10). Paketverwaltung, sudo und git
    # nur als Attrappen; unter den echten Namen liegen die Fallen vorne im PATH (kein Netz, kein Paket, kein sudo).
    attr12_protokoll = os.path.join(tmp, "attrappen-f112.txt")
    attr12 = baeume.attrappen_anlegen(os.path.join(tmp, "attrappen-f112"), attr12_protokoll)

    def wurzel_mit(name, os_release):
        """Eine neue Paketwurzel ohne das Paket, nur mit os-release (Arch oder Fedora); der Name ist neu (F1.2b benutzt
        «wurzel-arch» und «wurzel-fedora» und legt dort später das Paket hinein)."""
        w = os.path.join(tmp, name)
        os.makedirs(w)                                  # scheitert, wenn es den Ordner schon gibt
        baeume.datei(w, "etc/os-release", os_release)
        return w
    w_arch = wurzel_mit("wurzel-f112-arch", 'NAME="CachyOS Linux"\nID=cachyos\nID_LIKE=arch\n')
    w_fedora = wurzel_mit("wurzel-f112-fedora", 'NAME="Fedora Linux Asahi Remix"\nID=fedora-asahi-remix\nID_LIKE=fedora\n')
    # paru, das «installiert»: hält den Aufruf fest und legt die Dateien des Pakets in die Wurzel des Laufs (eine Kopie
    # der Paketwurzel des Tests), wie ein echtes «paru -S alpe-shell»
    paru_inst = os.path.join(tmp, "attrappen-f112", "attrappe-paru-installiert")
    with open(paru_inst, "w", encoding="utf-8") as handle:
        handle.write('#!/bin/bash\necho "paru $*" >>"%s"\ncp -R "%s/usr" "$ALPE_UMZUG_WURZEL/"\n' % (attr12_protokoll, wurzel))
    os.chmod(paru_inst, 0o755)

    def aufrufe12(seit):
        """Aufrufe von Paketverwaltung, sudo und git im Protokoll der F1.12-Attrappen seit dem Stand SEIT."""
        text = open(attr12_protokoll, encoding="utf-8").read() if os.path.exists(attr12_protokoll) else ""
        return [a for a in text[len(seit):].splitlines() if a.split(" ", 1)[0] in ("paru", "sudo", "dnf", "pacman", "rpm", "git")]

    def stand12():
        return open(attr12_protokoll, encoding="utf-8").read() if os.path.exists(attr12_protokoll) else ""

    def lauf12(heim, befehl, w, antwort=None, extra=None, desktop="KDE"):
        """BEFEHL (install.sh, tools/alpe, umzug.py) im Temp-HOME HEIM mit Paketwurzel W; ohne ANTWORT ohne Terminal, sonst
        an einem Pseudo-Terminal mit dieser Antwort. Prüft als Erstes, dass HEIM unter dem Temp-Ordner liegt."""
        baeume.heim_pruefen(heim)
        zusatz = dict(attr12)
        zusatz.update({"ALPE_UMZUG_NUR_TEMP": "1", "ALPE_UMZUG_WURZEL": w,
                       "XDG_DATA_DIRS": os.path.join(w, "usr", "share"),
                       "ATTRAPPE_KREADCONFIG6_AUSGABE": "org.alpe.desktop", "ALPE_UMZUG_BOOT_ID": "boot-umzug"})
        zusatz.update(extra or {})
        env = baeume.umgebung(heim, desktop, pfad_vorne=[fallen], extra=zusatz)
        if antwort is None:
            p = subprocess.run(befehl, capture_output=True, text=True, timeout=300, env=env, stdin=subprocess.DEVNULL,
                               cwd=heim)
            return p.returncode, p.stdout + p.stderr
        master, slave = os.openpty()
        p = subprocess.Popen(befehl, stdin=slave, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env,
                             cwd=heim)
        os.close(slave)
        os.write(master, antwort.encode() + b"\n")
        out, err = p.communicate(timeout=300)
        os.close(master)
        return p.returncode, out + err

    INSTALL = ["bash", os.path.join(REPO, "install.sh")]
    ALPE_BEFEHL = ["bash", os.path.join(REPO, "tools", "alpe")]
    UMZUG12 = [sys.executable, "-I", UMZUG]

    # --offen und --paket: nur lesend (der ganze Baum samt Zeiten unverändert), Rückgabewerte nach Plan 7.1
    leer = baeume.neues_heim("alpe-test-umzug-f112-leer-")
    heime.append(leer)
    heim, sich = baum("kde")
    st_leer, st_heim, st_sich12 = baeume.stand(leer), baeume.stand(heim), baeume.stand(heim, sich)
    o_leer = lauf12(leer, UMZUG12 + ["--offen"], wurzel)
    o_heim = lauf12(heim, UMZUG12 + ["--offen"], wurzel)
    p_da = lauf12(heim, UMZUG12 + ["--paket"], wurzel)
    p_arch = lauf12(heim, UMZUG12 + ["--paket"], w_arch)
    p_fedora = lauf12(heim, UMZUG12 + ["--paket"], w_fedora)
    p_zwei = lauf12(heim, UMZUG12 + ["--offen", "--paket"], wurzel)
    p_check = lauf12(heim, UMZUG12 + ["--offen", "--check"], wurzel)
    check(o_leer == (1, "") and o_heim == (0, "Alpe 1.0 ist eingerichtet und noch nicht auf 1.1 umgezogen\n")
          and p_da == (0, "") and p_arch == (1, "paru -S alpe-shell\n")
          and p_fedora == (1, "sudo dnf copr enable alpe-shell/alpe\nsudo dnf install alpe-shell\n")
          and p_zwei[0] == 2 and p_check[0] == 2
          and baeume.unterschiede(st_leer, baeume.stand(leer)) == [] and baeume.unterschiede(st_heim, baeume.stand(heim)) == [],
          "F1.12: «alpe umzug --offen» (0 und der Grund, wenn ein Umzug ansteht; sonst 1 ohne Ausgabe) und «--paket» (0, "
          "wenn alpe-shell da ist; sonst 1 und die Befehle je System) – nur lesend, Baum samt Zeiten unverändert; mit "
          "etwas anderem verbunden 2", str((o_leer, o_heim, p_da, p_arch, p_fedora, p_zwei, p_check)))

    # install.sh ohne Alpe 1.0: nur der Hinweis, nichts geändert, nichts aufgerufen (auch kein lockscreen.sh, kein
    # ~/.local/bin/alpe – Nr. 149 (9), 151 (7))
    a12 = stand12()
    r_leer = lauf12(leer, INSTALL, w_arch)
    r_check = lauf12(leer, INSTALL + ["--check"], w_arch)
    r_falsch = lauf12(leer, INSTALL + ["--alles"], w_arch)
    check(r_leer[0] == 0 and "install.sh ist seit Alpe 1.1 ersetzt" in r_leer[1] and "    paru -S alpe-shell" in r_leer[1]
          and "alpe einrichten" in r_leer[1] and "Nichts geändert." in r_leer[1] and r_check[0] == 0
          and r_falsch[0] == 2 and baeume.unterschiede(st_leer, baeume.stand(leer)) == [] and aufrufe12(a12) == []
          and stand12() == a12,
          "F1.12: install.sh ohne Alpe 1.0 – nur der Hinweis (Paket mit dem Befehl des Systems, dann «alpe einrichten»), "
          "auch mit --check; ein anderes Argument 2; Baum unverändert, kein Programm aufgerufen", r_leer[1] + r_falsch[1])

    # install.sh --check mit Alpe 1.0: der Probelauf des Umzugs, nichts geändert
    r = lauf12(heim, INSTALL + ["--check"], w_arch)
    check(r[0] == 0 and "Alpe 1.0 ist eingerichtet" in r[1] and "Probelauf (ändert nichts)" in r[1]
          and "paru -S alpe-shell" in r[1] and baeume.unterschiede(st_heim, baeume.stand(heim)) == []
          and aufrufe12(a12) == [],
          "F1.12: install.sh --check mit Alpe 1.0 – Probelauf des Umzugs (zeigt den Paketbefehl), Baum unverändert",
          r[1][-800:])

    # Der Weg von 1.0: «alpe update» von 1.0 = git pull, dann «bash install.sh» (Plan 7.1). Ohne Paket und ohne Terminal:
    # der Befehl wird gezeigt, nichts installiert, der Umzug hält bei Schritt 3 an («wartet auf Paket», 4); an einem
    # Terminal mit «n» ebenso; mit «j» installiert paru (Attrappe), dann läuft der Umzug zu Ende.
    w_lauf = os.path.join(tmp, "wurzel-lauf-arch")
    shutil.copytree(w_arch, w_lauf)
    a12 = stand12()
    r1 = lauf12(heim, INSTALL, w_lauf)
    p1 = juengstes(heim)
    r2 = lauf12(heim, INSTALL, w_lauf, antwort="n")
    a_n = aufrufe12(a12)
    r3 = lauf12(heim, INSTALL, w_lauf, antwort="j", extra={"ALPE_PARU": paru_inst})
    p3 = juengstes(heim)
    o3 = lauf12(heim, UMZUG12 + ["--offen"], w_lauf)
    check(r1[0] == 4 and "Kein Terminal – nichts installiert" in r1[1] and "paru -S alpe-shell" in r1[1]
          and "wartet auf Paket" in r1[1] and p1.get("schritte", {}).get("paket", {}).get("status") == "wartet"
          and r2[0] == 4 and "[j/N]" in r2[1] and "Nicht installiert" in r2[1] and a_n == []
          and r3[0] == 0 and "Der Umzug von Alpe 1.0 auf 1.1 ist nicht abgeschlossen (Schritt 3 – Paket: wartet auf Paket)" in r3[1]
          and r3[1].count("Der Umzug von Alpe 1.0 auf 1.1 ist nicht abgeschlossen") == 1      # T7 zu F1.12: einmal
          and aufrufe12(a12) == ["paru -S alpe-shell"] and "Umzug fertig" in r3[1] and p3.get("status") == "fertig"
          and o3[0] == 1 and baeume.unterschiede(st_sich12, baeume.stand(heim, sich)) == [],
          "F1.12: Weg von 1.0 (git pull, dann install.sh) unter KDE/Arch – ohne Terminal und mit «n» nur der Befehl, "
          "Halt bei Schritt 3 (4); mit «j» paru -S alpe-shell (Attrappe), dann der Umzug zu Ende (fertig); danach steht kein "
          "Umzug mehr an; Sicherungen (auch ~/.local/bin/alpe.vorher) unverändert",
          "%s\n---\n%s\n---\n%s\nAufrufe: %s" % (r1[1][-500:], r2[1][-300:], r3[1][-600:], aufrufe12(a12)))
    shutil.rmtree(heim, ignore_errors=True)
    # Nachtlauf vom 13.12.2026, Teil 3.4 (0.8 Nr. 161 (15)): ohne paru installiert der Übergang mit yay (dieselben
    # Argumente), wie get.sh; der Umzug läuft danach zu Ende
    yay_inst = os.path.join(tmp, "attrappen-f112", "attrappe-yay-installiert")
    with open(yay_inst, "w", encoding="utf-8") as handle:
        handle.write('#!/bin/bash\necho "yay $*" >>"%s"\ncp -R "%s/usr" "$ALPE_UMZUG_WURZEL/"\n' % (attr12_protokoll, wurzel))
    os.chmod(yay_inst, 0o755)
    heim, sich = baum("kde")
    w_yay = os.path.join(tmp, "wurzel-lauf-arch-yay")
    shutil.copytree(w_arch, w_yay)
    st_sich_y = baeume.stand(heim, sich)
    vor_yay = open(attr12_protokoll, encoding="utf-8").read() if os.path.exists(attr12_protokoll) else ""
    r_y = lauf12(heim, INSTALL, w_yay, antwort="j",
                 extra={"ALPE_PARU": os.path.join(tmp, "fehlt-paru"), "ALPE_YAY": yay_inst})
    neu_yay = (open(attr12_protokoll, encoding="utf-8").read() if os.path.exists(attr12_protokoll) else "")[len(vor_yay):]
    check(r_y[0] == 0 and "== yay -S alpe-shell" in r_y[1] and "yay -S alpe-shell" in neu_yay.splitlines()
          and "   yay -S alpe-shell" in r_y[1] and "   paru -S alpe-shell" not in r_y[1]       # Prüfung zu 3.4, Befund 4
          and not any(z.startswith("paru ") for z in neu_yay.splitlines()) and juengstes(heim).get("status") == "fertig"
          and baeume.unterschiede(st_sich_y, baeume.stand(heim, sich)) == [],
          "Teil 3.4, Nr. 161 (15): ohne paru zeigt der Übergang (install.sh → alpe update) yay an und installiert das Paket "
          "damit, der Umzug wird fertig, Sicherungen unverändert", r_y[1][-600:] + "\nAufrufe: " + neu_yay)
    shutil.rmtree(heim, ignore_errors=True)
    # Prüfung zu 3.4, N3: ohne paru und ohne yay – der Übergang nennt den Weg von Hand, Rückgabewert 1, kein Paketbefehl,
    # kein Umzug angefangen, Baum samt Zeiten unverändert
    heim, sich = baum("kde")
    w_ohne = os.path.join(tmp, "wurzel-lauf-arch-ohne")
    shutil.copytree(w_arch, w_ohne)
    st_o = baeume.stand(heim)
    vor_o = open(attr12_protokoll, encoding="utf-8").read() if os.path.exists(attr12_protokoll) else ""
    r_o = lauf12(heim, INSTALL, w_ohne, antwort="j",
                 extra={"ALPE_PARU": os.path.join(tmp, "fehlt-paru"), "ALPE_YAY": os.path.join(tmp, "fehlt-yay")})
    neu_o = (open(attr12_protokoll, encoding="utf-8").read() if os.path.exists(attr12_protokoll) else "")[len(vor_o):]
    check(r_o[0] == 1 and "weder paru noch yay gefunden" in r_o[1] and "Paket nicht installiert" in r_o[1]
          and not [z for z in neu_o.splitlines() if z.split(" ", 1)[0] in ("paru", "yay", "sudo", "pacman")]
          and not juengstes(heim).get("schritte") and baeume.unterschiede(st_o, baeume.stand(heim)) == [],
          "Prüfung zu 3.4, N3: Übergang ohne paru und yay – Weg von Hand, rc 1, kein Paketbefehl, kein Umzug, Baum gleich",
          [r_o[0], r_o[1][-600:], neu_o])
    shutil.rmtree(heim, ignore_errors=True)

    # «alpe update» von 1.1 im Repository von 1.0 (Nr. 152 (11)): git pull (Attrappe), dann install.sh des neuen Stands,
    # dann das Paket nach Rückfrage – unter Fedora «sudo dnf copr enable …» und «sudo dnf install …» über die Attrappen
    # (die nichts installieren: der Umzug hält danach bei Schritt 3 an) –, dann der Umzug
    heim, sich = baum("hyprland")
    st_sich12 = baeume.stand(heim, sich)
    w_lauf = os.path.join(tmp, "wurzel-lauf-fedora")
    shutil.copytree(w_fedora, w_lauf)
    a12 = stand12()
    r = lauf12(heim, ALPE_BEFEHL + ["update"], w_lauf, antwort="j", desktop="Hyprland")
    dnf = attr12["ALPE_DNF"]
    check(r[0] == 4 and aufrufe12(a12) == ["git -C %s pull --ff-only" % REPO,
                                           "sudo %s copr enable alpe-shell/alpe" % dnf, "sudo %s install alpe-shell" % dnf]
          and "== git pull in %s" % REPO in r[1] and "== sudo dnf install alpe-shell" in r[1] and "wartet auf Paket" in r[1]
          and r[1].count("Alpe 1.0 ist eingerichtet und noch nicht auf 1.1 umgezogen") == 1      # T7 zu F1.12: einmal
          and juengstes(heim).get("schritte", {}).get("paket", {}).get("status") == "wartet"
          and baeume.unterschiede(st_sich12, baeume.stand(heim, sich)) == [],
          "F1.12: «alpe update» im Repository von 1.0 (Hyprland/Fedora, «j») – git pull über ALPE_GIT, dann install.sh, "
          "dann sudo dnf copr enable und sudo dnf install über ALPE_SUDO/ALPE_DNF (Attrappen), dann der Umzug (ohne Paket "
          "Halt bei Schritt 3); Sicherungen unverändert", r[1][-800:] + str(aufrufe12(a12)))
    # mit dem Paket in der Wurzel: keine Frage, kein Paketbefehl, der Umzug läuft zu Ende. Die Wurzel liest der Umzug
    # nur: bis hier liegt darin nur os-release.
    check(sorted(os.path.relpath(os.path.join(d, n), w_lauf) for d, ds, fs in os.walk(w_lauf) for n in ds + fs)
          == ["etc", "etc/os-release"], "F1.12: die Paketwurzel wird nur gelesen (danach nur etc/os-release darin)")
    shutil.copytree(os.path.join(wurzel, "usr"), os.path.join(w_lauf, "usr"), dirs_exist_ok=True)
    a12 = stand12()
    r = lauf12(heim, ALPE_BEFEHL + ["update"], w_lauf, desktop="Hyprland")
    check(r[0] == 0 and aufrufe12(a12) == ["git -C %s pull --ff-only" % REPO] and "[j/N]" not in r[1]
          and "Umzug fertig" in r[1] and juengstes(heim).get("status") == "fertig"
          and baeume.unterschiede(st_sich12, baeume.stand(heim, sich)) == [],
          "F1.12: «alpe update» im Repository von 1.0 mit installiertem Paket – nur git pull, keine Frage, dann der Umzug zu "
          "Ende", r[1][-600:] + str(aufrufe12(a12)))
    # danach steht kein Umzug mehr an: «alpe update» im Repository nennt wie bisher den Entwicklungsmodus
    a12 = stand12()
    r = lauf12(heim, ALPE_BEFEHL + ["update"], w_lauf, desktop="Hyprland")
    r_ohne = lauf12(heim, ALPE_BEFEHL + ["update", "--ohne-pull"], w_lauf, desktop="Hyprland")
    check(r[0] == 1 and "nicht im Entwicklungsmodus" in r[1] and r_ohne[0] == 2 and "--ohne-pull" in r_ohne[1]
          and aufrufe12(a12) == [],
          "F1.12: nach dem Umzug – «alpe update» im Repository wie bisher (1, Entwicklungsmodus), «--ohne-pull» 2; kein "
          "git pull, kein Paketbefehl", r[1][-300:] + r_ohne[1][-300:])
    shutil.rmtree(heim, ignore_errors=True)

    # Fehler unterwegs: git pull scheitert → nichts weiter; paru scheitert → nichts weiter (kein Umzug angefangen)
    heim, sich = baum("kde")
    st_heim = baeume.stand(heim)
    w_lauf = os.path.join(tmp, "wurzel-lauf-arch-2")
    shutil.copytree(w_arch, w_lauf)
    a12 = stand12()
    r_git = lauf12(heim, ALPE_BEFEHL + ["update"], w_lauf, antwort="j", extra={"ATTRAPPE_GIT_RC": "1"})
    a_git = aufrufe12(a12)
    a12 = stand12()
    r_paru = lauf12(heim, INSTALL, w_lauf, antwort="j", extra={"ATTRAPPE_PARU_RC": "1"})
    check(r_git[0] == 1 and "git pull fehlgeschlagen – nichts weiter getan" in r_git[1]
          and a_git == ["git -C %s pull --ff-only" % REPO]
          and r_paru[0] == 1 and "Paket nicht installiert – nichts weiter getan" in r_paru[1]
          and aufrufe12(a12) == ["paru -S alpe-shell"]
          and baeume.unterschiede(st_heim, baeume.stand(heim)) == [],
          "F1.12: git pull scheitert bzw. paru scheitert – Rückgabewert 1, nichts weiter getan, der Baum unverändert (kein "
          "Umzug angefangen)", r_git[1][-300:] + r_paru[1][-300:])
    shutil.rmtree(heim, ignore_errors=True)

    # CD1 zu F1.12: bootstrap.sh von 1.0 ruft install.sh mit ALPE_NO_RESTART=1 und stellt danach den Start auf den
    # Shell-Code im Repository um (Drop-in alpe.conf, Hyprland-Zeile, Neustart von dms.service). Steht ein Umzug an, endet
    # install.sh dort mit 1 und nur dem Hinweis – bootstrap.sh bricht («set -e») ab, bevor es etwas schreibt. Das Paket liegt
    # in der Wurzel (sonst hielte schon ein Umzug bei Schritt 3). qs nur als Attrappe (bootstrap.sh fragt es mit «command
    # -v» ab). Der eigene Bau von 1.0 (~/.local/bin/dms → ~/.local/lib/alpe/alpe) meldet wie der echte seine Fassung – im
    # Testbaum liegt dort sonst kein lauffähiges Programm, und bootstrap.sh bräche schon an «dms version» ab
    # («set -euo pipefail»), bevor es install.sh erreicht.
    # Ordner der Attrappe qs (nicht «werkzeug» – so heisst das geladene tools/umzug.py; F1.13a)
    qs_ordner = os.path.join(tmp, "werkzeug-f112")
    os.makedirs(qs_ordner)
    with open(os.path.join(qs_ordner, "qs"), "w", encoding="utf-8") as handle:
        handle.write('#!/bin/bash\necho "qs $*" >>"%s"\nexit 1\n' % attr12_protokoll)
    os.chmod(os.path.join(qs_ordner, "qs"), 0o755)
    heim, sich = baum("kde")
    baeume.datei(heim, ".local/lib/alpe/alpe", "#!/bin/sh\necho 'alpe v1.0 (Attrappe des eigenen Baus)'\n", 0o755)
    st_heim = baeume.stand(heim)
    a12 = stand12()
    r_boot = lauf12(heim, ["bash", os.path.join(REPO, "bootstrap.sh")], wurzel,
                    extra={"PATH": os.pathsep.join([fallen, qs_ordner, "/usr/bin", "/bin"])})
    check(r_boot[0] == 1 and "bootstrap.sh richtet Alpe 1.1 nicht ein" in r_boot[1] and "== Start der Shell" not in r_boot[1]
          and "nichts geändert" in r_boot[1] and stand12() == a12
          and baeume.unterschiede(st_heim, baeume.stand(heim)) == []
          and not os.path.lexists(os.path.join(heim, ".config/alpe/umzug-1.1/protokoll.json")),
          "F1.12 (CD1): bootstrap.sh von 1.0 mit anstehendem Umzug – install.sh endet mit 1 und dem Hinweis, bootstrap.sh "
          "bricht vor «Start der Shell» ab: kein Umzug, kein Drop-in, kein Programm aufgerufen (auch kein systemctl), Baum "
          "samt Zeiten unverändert", r_boot[1][-900:] + "\nAufrufe: " + stand12()[len(a12):])
    shutil.rmtree(heim, ignore_errors=True)
    # Nr. 155 (2): mit ALPE_NO_RESTART endet install.sh immer mit 1 und dem Hinweis – auch ohne anstehenden Umzug (ohne
    # Einrichtung von 1.0) und nach einem fertigen Umzug; kein Programm aufgerufen, nichts geändert
    leer2 = baeume.neues_heim("alpe-test-umzug-f112-leer2-")
    heime.append(leer2)
    heim, sich = baum("kde")
    lauf(heim, "KDE")
    st_l, st_h = baeume.stand(leer2), baeume.stand(heim)
    a12 = stand12()
    b_leer = lauf12(leer2, INSTALL, wurzel, extra={"ALPE_NO_RESTART": "1"})
    b_fertig = lauf12(heim, INSTALL, wurzel, extra={"ALPE_NO_RESTART": "1"})
    check(all(b[0] == 1 and "bootstrap.sh richtet Alpe 1.1 nicht ein" in b[1] and "alpe entwicklung ein" in b[1]
              and "bootstrap.sh bricht hier ab – nichts geändert." in b[1] and "Zuerst umziehen" not in b[1]
              for b in (b_leer, b_fertig))
          and stand12() == a12 and baeume.unterschiede(st_l, baeume.stand(leer2)) == []
          and baeume.unterschiede(st_h, baeume.stand(heim)) == [],
          "Nr. 155 (2): install.sh mit ALPE_NO_RESTART ohne anstehenden Umzug (leeres HOME, Umzug fertig) – immer 1 und der "
          "Hinweis, kein Programm aufgerufen, beide Bäume samt Zeiten unverändert", b_leer[1][-400:] + "\n---\n" + b_fertig[1][-400:])
    shutil.rmtree(heim, ignore_errors=True)

    # CD2 zu F1.12: ein unlesbarer Stand (kaputtes Protokoll) – «--offen» endet mit 3 und nennt den Grund; install.sh endet
    # mit 1 («nichts geändert»); «alpe update» im Repository warnt, löst keinen Umzug aus, ruft weder git noch einen
    # Paketbefehl auf und nimmt den bisherigen Weg (1, Entwicklungsmodus)
    heim, sich = baum("kde")
    baeume.datei(heim, ".config/alpe/umzug-1.1/protokoll.json", "{kaputt\n")
    st_heim = baeume.stand(heim)
    a12 = stand12()
    o_kaputt = lauf12(heim, UMZUG12 + ["--offen"], w_arch)
    i_kaputt = lauf12(heim, INSTALL, w_arch, antwort="j")
    u_kaputt = lauf12(heim, ALPE_BEFEHL + ["update"], w_arch, antwort="j")
    # Plan 0.8 Nr. 158 (8): die Meldung nennt die Datei und den Grund (vorher nur den Namen der Ausnahme)
    check(o_kaputt[0] == 3 and o_kaputt[1].startswith("alpe umzug --offen: Stand nicht lesbar – "
                                                      "~/.config/alpe/umzug-1.1/protokoll.json: kaputtes JSON (Zeile 1, "
                                                      "Spalte 2")
          and i_kaputt[0] == 1 and "endete mit 3 – nichts geändert" in i_kaputt[1] and "[j/N]" not in i_kaputt[1]
          and u_kaputt[0] == 1 and "Stand des Umzugs nicht lesbar («alpe umzug --offen» endete mit 3" in u_kaputt[1]
          and "kein Umzug ausgelöst" in u_kaputt[1] and "nicht im Entwicklungsmodus" in u_kaputt[1]
          and "[j/N]" not in u_kaputt[1] and stand12() == a12
          and baeume.unterschiede(st_heim, baeume.stand(heim)) == [],
          "F1.12 (CD2): unlesbares Protokoll – «alpe umzug --offen» 3 mit Grund, install.sh 1 («nichts geändert»), «alpe "
          "update» warnt und nimmt den bisherigen Weg (1); kein git, kein Paketbefehl, keine Rückfrage, Baum samt Zeiten "
          "unverändert", "%s\n---\n%s\n---\n%s\nAufrufe: %s" % (o_kaputt, i_kaputt[1][-400:], u_kaputt[1][-500:],
                                                            stand12()[len(a12):]))
    # Plan 0.8 Nr. 158 (8): «--offen» nennt Datei und Grund auch bei falschem Aufbau und fehlenden Rechten; «--auskunft
    # unlesbar» prüft alle Generationen (eine ältere unlesbare bei lesbarer jüngster: genannt), nur lesend
    n158 = []
    for name_n, inhalt_n, rechte_n, erwartet_n in (
            ("falscher Aufbau", "[1, 2]\n", None, "falscher Aufbau (kein Objekt, sondern list)"),
            ("Schritt kein Objekt", '{"status": "laeuft", "schritte": {"pruefen": 3}}\n', None,
             "falscher Aufbau (Schritt «pruefen» ist kein Objekt)"),
            ("keine Rechte", '{"status": "fertig", "schritte": {}}\n', 0o000, "keine Rechte (Lesen verweigert)"),
            # K7 der Gruppenprüfung: ungültige Bytes legt der Test selbst an (Nr. 157 (1))
            ("kein UTF-8", b"\xff\xfe{\n", None, "kaputtes JSON (kein UTF-8)")):
        heim_n, _s = baum("kde")
        pfad_n = os.path.join(heim_n, ".config/alpe/umzug-1.1/protokoll.json")
        baeume.datei(heim_n, ".config/alpe/umzug-1.1/protokoll.json", inhalt_n)
        st_n = baeume.stand(heim_n)                    # vor dem Entzug der Rechte (stand() liest jede Datei)
        if rechte_n is not None:
            os.chmod(pfad_n, rechte_n)
        o_n = lauf12(heim_n, UMZUG12 + ["--offen"], w_arch)
        a_n = lauf12(heim_n, UMZUG12 + ["--auskunft", "unlesbar"], w_arch)
        os.chmod(pfad_n, 0o644)
        zeile = "~/.config/alpe/umzug-1.1/protokoll.json: " + erwartet_n
        if not (o_n[0] == 3 and zeile in o_n[1] and a_n[0] == 0 and a_n[1].strip() == zeile
                and baeume.unterschiede(st_n, baeume.stand(heim_n)) == []):
            n158.append((name_n, o_n, a_n))
    # ältere Generation unlesbar, jüngste lesbar und fertig
    heim_n, _s = baum("kde")
    baeume.datei(heim_n, ".config/alpe/umzug-1.1/protokoll.json", "{kaputt\n")
    baeume.datei(heim_n, ".config/alpe/umzug-1.1/20261201-120000/protokoll.json",
                 '{"status": "zurueckgenommen", "schritte": {}}\n')
    a_n = lauf12(heim_n, UMZUG12 + ["--auskunft", "unlesbar"], w_arch)
    if not (a_n[0] == 0 and "~/.config/alpe/umzug-1.1/protokoll.json: kaputtes JSON" in a_n[1]
            and "20261201-120000" not in a_n[1]):
        n158.append(("ältere Generation", a_n))
    # K5 der Gruppenprüfung: Rechte an Ordnern – (a) der Ordner der jüngsten Generation ohne Rechte: «--offen» und
    # «--auskunft laeuft» enden mit 3 und nennen ihn (sonst gälte die vorige als jüngste); (b) umzug-1.1 mit r, ohne x:
    # «--offen» und «--auskunft unlesbar» nennen ihn
    heim_n, _s = baum("kde")
    baeume.datei(heim_n, ".config/alpe/umzug-1.1/protokoll.json", '{"status": "fertig", "schritte": {}}\n')
    baeume.datei(heim_n, ".config/alpe/umzug-1.1/20261201-120000/protokoll.json", '{"status": "laeuft", "schritte": {}}\n')
    gen_n = os.path.join(heim_n, ".config/alpe/umzug-1.1/20261201-120000")
    os.chmod(gen_n, 0o000)
    o_a = lauf12(heim_n, UMZUG12 + ["--offen"], w_arch)
    l_a = lauf12(heim_n, UMZUG12 + ["--auskunft", "laeuft"], w_arch)
    os.chmod(gen_n, 0o755)
    if not (o_a[0] == 3 and "20261201-120000: keine Rechte (Ordner einer Generation nicht lesbar)" in o_a[1]
            and l_a[0] == 3 and "20261201-120000: keine Rechte" in l_a[1]):
        n158.append(("Ordner der jüngsten Generation ohne Rechte", o_a, l_a))
    ordner_n = os.path.join(heim_n, ".config/alpe/umzug-1.1")
    os.chmod(ordner_n, 0o600)
    o_b = lauf12(heim_n, UMZUG12 + ["--offen"], w_arch)
    u_b = lauf12(heim_n, UMZUG12 + ["--auskunft", "unlesbar"], w_arch)
    os.chmod(ordner_n, 0o700)
    if not (o_b[0] == 3 and "umzug-1.1: keine Rechte (Ordner des Umzugs nicht lesbar)" in o_b[1]
            and u_b[0] == 0 and "umzug-1.1: keine Rechte" in u_b[1]):
        n158.append(("umzug-1.1 ohne x", o_b, u_b))
    # Teil 3.2 des Nachtlaufs vom 10.12.2026 (T10 der Prüfung zu D3.4): «--zurueck» ohne Protokoll räumt die eigenen
    # Temp-Reste unter umzug-1.1/ auf (Datei des Protokolls, Generation im Aufbau), nie fremde Dateien und nie den Ordner;
    # der Probelauf nennt sie und ändert nichts – für einen Baum von 1.0 und einen mit reinem DMS (rot vor 3.2)
    r32 = []
    for art_32 in ("1.0", "dms"):
        if art_32 == "1.0":
            heim_r, _s = baum("kde", mit_umzug_ordner=False)
        else:
            heim_r = baeume.neues_heim("alpe-test-umzug-r32-dms-")
            heime.append(heim_r)
            baeume.baue_dms(heim_r, "kde")
        baeume.datei(heim_r, ".config/alpe/umzug-1.1/protokoll.json.4242.neu", "{\n")
        baeume.datei(heim_r, ".config/alpe/umzug-1.1/.generation-20261201-120000.4242.neu/protokoll.json.4243.neu", "{\n")
        baeume.datei(heim_r, ".config/alpe/umzug-1.1/notiz.txt", "fremd\n")
        st_r = baeume.stand(heim_r)
        zc = lauf12(heim_r, UMZUG12 + ["--zurueck", "--check"], w_arch)
        gleich_c = baeume.unterschiede(st_r, baeume.stand(heim_r)) == []
        zr = lauf12(heim_r, UMZUG12 + ["--zurueck"], w_arch)
        u = os.path.join(heim_r, ".config/alpe/umzug-1.1")
        if not (zc[0] == 1 and "würde eigene Temp-Reste" in zc[1] and "protokoll.json.4242.neu" in zc[1]
                and ".generation-20261201-120000.4242.neu/" in zc[1] and gleich_c
                and zr[0] == 1 and "Kein Umzug zum Zurücknehmen" in zr[1] and "Eigene Temp-Reste" in zr[1]
                and sorted(n for n in os.listdir(u) if n != "sperre") == ["notiz.txt"]):
            r32.append((art_32, zc, gleich_c, zr, sorted(os.listdir(u)) if os.path.isdir(u) else None))
    check(r32 == [],
          "3.2: «alpe umzug --zurueck» ohne Protokoll (1.0 und DMS) – der Probelauf nennt die eigenen Temp-Reste und ändert "
          "nichts; der Rückweg entfernt unter der Sperre nur sie (fremde Datei und Ordner bleiben), Rückgabewert 1", r32)
    # Auflage K-b der Prüfung zu Teil 3: ohne Reste legt «--zurueck» keine Sperre an; ohne Rechte am Ordner nennt es ihn (3)
    # statt abzustürzen
    heim_r, _s = baum("kde", mit_umzug_ordner=False)
    baeume.datei(heim_r, ".config/alpe/umzug-1.1/notiz.txt", "fremd\n")
    u = os.path.join(heim_r, ".config/alpe/umzug-1.1")
    z0 = lauf12(heim_r, UMZUG12 + ["--zurueck"], w_arch)
    ohne_sperre = sorted(os.listdir(u)) == ["notiz.txt"]
    os.chmod(u, 0o600)
    z1 = lauf12(heim_r, UMZUG12 + ["--zurueck"], w_arch)
    os.chmod(u, 0o700)
    check(z0[0] == 1 and ohne_sperre and z1[0] == 3 and "keine Rechte (Ordner des Umzugs nicht lesbar)" in z1[1]
          and "Traceback" not in z1[1],
          "K-b: «--zurueck» ohne Protokoll und ohne Reste legt keine Sperre an (1); ohne Rechte am Ordner nennt es ihn (3), "
          "kein Absturz", (z0, ohne_sperre, z1))
    # Auflage K-f der Prüfung zu adf9c6c: auch ohne Leserecht (0o000) und bei schreibgeschütztem Ordner mit «sperre» und
    # einem eigenen Rest (0o500) endet «--zurueck» mit 3 und nennt den Grund, kein Absturz
    # Nachtlauf vom 11.12.2026, Teil 5 (H-a): je Fall die eigene Meldung; bei 0o500 bleiben Rest, sperre und die fremde
    # Datei unverändert (Inhalt, Inode, Zeit, Rechte); die Rechte gehen auch nach einem Absturz des Tests zurück (finally)
    for rechte_f, mit_rest, meldung_f in ((0o000, False, "keine Rechte"), (0o500, True, "nicht entfernt")):
        heim_f, _s = baum("kde", mit_umzug_ordner=False)
        baeume.datei(heim_f, ".config/alpe/umzug-1.1/notiz.txt", "fremd\n")
        if mit_rest:
            baeume.datei(heim_f, ".config/alpe/umzug-1.1/sperre", "")
            baeume.datei(heim_f, ".config/alpe/umzug-1.1/protokoll.json.4242.neu", "{\n")
        u_f = os.path.join(heim_f, ".config/alpe/umzug-1.1")
        st_f = baeume.stand(heim_f, [".config/alpe/umzug-1.1"])
        os.chmod(u_f, rechte_f)
        try:
            z_f = lauf12(heim_f, UMZUG12 + ["--zurueck"], w_arch)
            st_f2 = baeume.stand(heim_f, [".config/alpe/umzug-1.1"]) if mit_rest else None
        finally:
            os.chmod(u_f, 0o700)
        # der Ordner selbst: nur seine Rechte (vom Test gesetzt) – ein neuer oder entfernter Eintrag zeigt sich ohnehin
        st_f = {k: v for k, v in st_f.items() if k != ".config/alpe/umzug-1.1"}
        unveraendert = st_f2 is None or {k: v for k, v in st_f2.items() if k != ".config/alpe/umzug-1.1"} == st_f
        check(z_f[0] == 3 and "Traceback" not in z_f[1] and meldung_f in z_f[1] and unveraendert,
              "K-f (H-a): «--zurueck» bei umzug-1.1 %s – Rückgabewert 3 mit «%s», kein Absturz%s"
              % ("ohne Rechte (0o000)" if not mit_rest else "schreibgeschützt (0o500) mit sperre und eigenem Rest", meldung_f,
                 "; Rest, sperre und notiz.txt unverändert" if mit_rest else ""),
              (z_f, baeume.unterschiede(st_f, {k: v for k, v in (st_f2 or {}).items()
                                               if k != ".config/alpe/umzug-1.1"}) if mit_rest else None))
    # Nachtlauf vom 11.12.2026, Teil 5 (H-b): umzug-1.1 schreibgeschützt (0o500, «sperre» schon da), darin eigene Reste – eine
    # Generation im Aufbau mit eigener Datei (0o700) bzw. protokoll.json.<pid>.neu. Vorher entfernte reste_entfernen die
    # Dateien und scheiterte erst an rmdir (--zurueck ohne Protokoll: 3, aber schon geändert) oder stürzte ab (Umzug, Rückweg
    # mit Protokoll, aufraeumen: Traceback). Jetzt erkennt es das fehlende Schreibrecht vor dem ersten Entfernen: Umzug,
    # Rückweg (mit und ohne Protokoll) und aufraeumen enden mit 3 und nennen Ordner und Grund, --nur-dateien endet wie bei
    # jedem Fehler mit 1; unter umzug-1.1 bleibt alles gleich (Inhalt, Inode, Zeit, Rechte)
    for fall_b in ("zurueck-ohne-protokoll", "umzug", "nur-dateien", "zurueck-mit-protokoll", "aufraeumen"):
        hb = []
        heim_b, _s = baum("kde", mit_umzug_ordner=False)
        u_b = os.path.join(heim_b, ".config/alpe/umzug-1.1")
        # nach einem fertigen Umzug: Paketwurzel mit den Dateien von alpe-shell (sonst wartet Schritt 3 auf das Paket)
        w_b = wurzel if fall_b in ("zurueck-mit-protokoll", "aufraeumen") else w_arch
        if fall_b in ("zurueck-mit-protokoll", "aufraeumen"):
            vor_b = lauf12(heim_b, UMZUG12, w_b)
            if vor_b[0] != 0:
                check(False, "H-b (%s): der Umzug vorher endete mit 0" % fall_b, vor_b[1][-400:])
                continue
            baeume.datei(heim_b, ".config/alpe/umzug-1.1/protokoll.json.4242.neu", "{\n")
        else:
            baeume.datei(heim_b, ".config/alpe/umzug-1.1/sperre", "")
        baeume.datei(heim_b, ".config/alpe/umzug-1.1/.generation-20261201-120000.4242.neu/protokoll.json.4243.neu", "{\n")
        st_b = {k: v for k, v in baeume.stand(heim_b, [".config/alpe/umzug-1.1"]).items() if k != ".config/alpe/umzug-1.1"}
        befehl_b = {"zurueck-ohne-protokoll": ["--zurueck"], "zurueck-mit-protokoll": ["--zurueck"], "umzug": [],
                    "nur-dateien": ["--nur-dateien"], "aufraeumen": ["aufraeumen"]}[fall_b]
        os.chmod(u_b, 0o500)
        try:
            if fall_b == "aufraeumen":
                r_b = lauf12(heim_b, UMZUG12 + befehl_b, w_b, antwort="j",
                             extra={"ALPE_UMZUG_BOOT_ID": "boot-nach-neustart"})
            else:
                r_b = lauf12(heim_b, UMZUG12 + befehl_b, w_b)
            st_b2 = {k: v for k, v in baeume.stand(heim_b, [".config/alpe/umzug-1.1"]).items()
                     if k != ".config/alpe/umzug-1.1"}
        finally:
            os.chmod(u_b, 0o700)
        soll_b = 1 if fall_b == "nur-dateien" else 3
        if not (r_b[0] == soll_b and "Traceback" not in r_b[1] and "keine Schreibrechte" in r_b[1] and st_b2 == st_b):
            hb.append((r_b[0], baeume.unterschiede(st_b, st_b2)[:6], r_b[1][-500:]))
        check(hb == [],
              "H-b (%s): umzug-1.1 schreibgeschützt mit eigenen Resten – Rückgabewert %d mit «keine Schreibrechte», kein "
              "Absturz; unter umzug-1.1 nichts entfernt" % (fall_b, soll_b), hb)
    # Hinweis (1) der Prüfung zu H-b (Nachtlauf vom 12.12.2026, Teil 3): eine Generation im Aufbau ohne Leserecht (0o000) –
    # vorher stürzte reste_entfernen bei os.listdir ab (Umzug, Rückweg mit Protokoll, aufraeumen: Traceback); jetzt 3 mit
    # «nicht lesbar», nichts entfernt
    for fall_l in ("umzug", "zurueck-mit-protokoll", "aufraeumen"):
        hl = []
        heim_l, _s = baum("kde", mit_umzug_ordner=False)
        w_l = wurzel if fall_l != "umzug" else w_arch
        if fall_l != "umzug":
            vor_l = lauf12(heim_l, UMZUG12, w_l)
            if vor_l[0] != 0:
                check(False, "H-b (1) (%s): der Umzug vorher endete mit 0" % fall_l, vor_l[1][-400:])
                continue
        else:
            baeume.datei(heim_l, ".config/alpe/umzug-1.1/sperre", "")
        gen_l = os.path.join(heim_l, ".config/alpe/umzug-1.1/.generation-20261201-120000.4242.neu")
        baeume.datei(heim_l, os.path.relpath(os.path.join(gen_l, "protokoll.json.4243.neu"), heim_l), "{\n")
        st_l = {k: v for k, v in baeume.stand(heim_l, [".config/alpe/umzug-1.1"]).items() if k != ".config/alpe/umzug-1.1"}
        befehl_l = {"zurueck-mit-protokoll": ["--zurueck"], "umzug": [], "aufraeumen": ["aufraeumen"]}[fall_l]
        rechte_l = os.stat(gen_l).st_mode & 0o7777
        os.chmod(gen_l, 0o000)
        try:
            if fall_l == "aufraeumen":
                r_l = lauf12(heim_l, UMZUG12 + befehl_l, w_l, antwort="j",
                             extra={"ALPE_UMZUG_BOOT_ID": "boot-nach-neustart"})
            else:
                r_l = lauf12(heim_l, UMZUG12 + befehl_l, w_l)
        finally:
            os.chmod(gen_l, rechte_l)
        st_l2 = {k: v for k, v in baeume.stand(heim_l, [".config/alpe/umzug-1.1"]).items() if k != ".config/alpe/umzug-1.1"}
        if not (r_l[0] == 3 and "Traceback" not in r_l[1] and "nicht lesbar" in r_l[1] and st_l2 == st_l):
            hl.append((r_l[0], baeume.unterschiede(st_l, st_l2)[:6], r_l[1][-500:]))
        check(hl == [], "H-b (1) (%s): eine Generation im Aufbau ohne Leserecht – Rückgabewert 3 mit «nicht lesbar», kein "
              "Absturz; unter umzug-1.1 nichts entfernt" % fall_l, hl)
    # Auflage K-c (K6 der Gruppenprüfung): tief verschachteltes JSON – «--offen» 3 mit «zu tief verschachtelt», die Auskunft
    # nennt es ebenso (die Datei legt der Test selbst an)
    heim_t, _s = baum("kde", mit_umzug_ordner=False)
    baeume.datei(heim_t, ".config/alpe/umzug-1.1/protokoll.json", "[" * 200000 + "\n")
    o_t = lauf12(heim_t, UMZUG12 + ["--offen"], w_arch)
    a_t = lauf12(heim_t, UMZUG12 + ["--auskunft", "unlesbar"], w_arch)
    check(o_t[0] == 3 and "zu tief verschachtelt" in o_t[1] and a_t[0] == 0 and "zu tief verschachtelt" in a_t[1]
          and "Traceback" not in o_t[1] + a_t[1],
          "K-c (K6): tief verschachteltes JSON – «--offen» 3 und «--auskunft unlesbar» nennen «zu tief verschachtelt», kein "
          "Absturz", (o_t[0], o_t[1][-300:], a_t[0], a_t[1][-300:]))
    check(n158 == [],
          "Nr. 158 (8): «--offen» nennt bei falschem Aufbau und fehlenden Rechten Datei und Grund (3); «--auskunft "
          "unlesbar» nennt sie auch, für jede Generation (eine ältere unlesbare bei lesbarer jüngster); nichts geändert",
          n158)
    shutil.rmtree(heim, ignore_errors=True)

    # K1 des Prüfers zu 0.2 (Nr. 155 (7)): ein XDG-Ordner ausserhalb von HOME – «--auskunft xdg» nennt ihn; der Übergang
    # (install.sh → alpe update) hält vor der Rückfrage zum Paket an (rc 1, kein Paketbefehl, nichts geändert); doctor
    # empfiehlt dann nicht «alpe umzug», sondern nennt den Halt
    heim, sich = baum("kde")
    aussen = heim + "-aussen"
    heime.append(aussen)
    shutil.copytree(os.path.join(heim, ".local/state"), aussen, symlinks=True)
    xdg1 = {"XDG_STATE_HOME": aussen}
    st_h, st_a = baeume.stand(heim), baeume.stand(aussen)
    a12 = stand12()
    x_ohne = lauf12(heim, UMZUG12 + ["--auskunft", "xdg"], w_arch)
    x_mit = lauf12(heim, UMZUG12 + ["--auskunft", "xdg"], w_arch, extra=xdg1)
    i_xdg = lauf12(heim, INSTALL, w_arch, antwort="j", extra=xdg1)
    a_xdg = aufrufe12(a12)                        # vor doctor (das fragt Pakete lesend über «pacman -Q» ab)
    d_xdg = lauf12(heim, ALPE_BEFEHL + ["doctor"], w_arch, extra=xdg1)
    d_umzug = [z for z in d_xdg[1].splitlines() if "umgezogen" in z or "ausserhalb von HOME" in z]
    check(x_ohne == (1, "") and x_mit[0] == 0 and x_mit[1].startswith("XDG_STATE_HOME=%s ausserhalb von HOME" % aussen)
          and i_xdg[0] == 1 and "– aber: XDG_STATE_HOME=" in i_xdg[1] and "Nichts geändert (kein Paket, kein Umzug)." in i_xdg[1]
          and "[j/N]" not in i_xdg[1] and a_xdg == []
          and any("– aber: XDG_STATE_HOME=" in z for z in d_umzug)
          and not any(z.rstrip().endswith("– alpe umzug") for z in d_umzug)
          and baeume.unterschiede(st_h, baeume.stand(heim)) == [] and baeume.unterschiede(st_a, baeume.stand(aussen)) == [],
          "K1 zu 0.2: XDG_STATE_HOME ausserhalb von HOME – «--auskunft xdg» 0 mit dem Ordner (sonst 1 ohne Ausgabe); der "
          "Übergang hält vor der Paket-Rückfrage an (rc 1, kein Paketbefehl); doctor nennt den Halt statt «alpe umzug»; "
          "beide Bäume samt Zeiten unverändert",
          str(x_ohne) + str(x_mit) + "\n---\n" + i_xdg[1][-600:] + "\n---\n" + str(d_umzug) + str(a_xdg))
    shutil.rmtree(heim, ignore_errors=True)
    shutil.rmtree(aussen, ignore_errors=True)
    # Nachtlauf vom 11.12.2026, Teil 3 (A1b): ein Basisordner, der aufgelöst in einer Sicherung liegt (~/.local/state als
    # Verweis auf ~/.local/state.bak) – «--auskunft xdg» nennt ihn wie einen XDG-Ordner ausserhalb von HOME; der Übergang hält
    # vor der Paket-Rückfrage an (rc 1, kein Paketbefehl), doctor nennt den Halt statt «alpe umzug»; nichts geändert
    heim, sich = baum("kde")
    os.rename(os.path.join(heim, ".local/state"), os.path.join(heim, ".local/state.bak"))
    baeume.verweis(heim, ".local/state", "state.bak")
    satz_b = "~/.local/state liegt in einer Sicherung (~/.local/state.bak)"
    st_h = baeume.stand(heim)
    a12 = stand12()
    x_b = lauf12(heim, UMZUG12 + ["--auskunft", "xdg"], w_arch)
    i_b = lauf12(heim, INSTALL, w_arch, antwort="j")
    a_b = aufrufe12(a12)
    d_b = lauf12(heim, ALPE_BEFEHL + ["doctor"], w_arch)
    d_umzug_b = [z for z in d_b[1].splitlines() if "umgezogen" in z or "in einer Sicherung" in z]
    check(x_b[0] == 0 and x_b[1].startswith(satz_b) and "hält in Schritt 1 an" in x_b[1]
          and i_b[0] == 1 and "– aber: " + satz_b in i_b[1] and "Nichts geändert (kein Paket, kein Umzug)." in i_b[1]
          and "[j/N]" not in i_b[1] and a_b == []
          and any("– aber: " + satz_b in z for z in d_umzug_b)
          and not any(z.rstrip().endswith("– alpe umzug") for z in d_umzug_b)
          and baeume.unterschiede(st_h, baeume.stand(heim)) == [],
          "A1b: ~/.local/state in einer Sicherung – «--auskunft xdg» 0 mit dem Satz; der Übergang hält vor der "
          "Paket-Rückfrage an (rc 1, kein Paketbefehl); doctor nennt den Halt statt «alpe umzug»; Baum samt Zeiten "
          "unverändert", str(x_b) + "\n---\n" + i_b[1][-600:] + "\n---\n" + str(d_umzug_b) + str(a_b))
    shutil.rmtree(heim, ignore_errors=True)

    # Nachtlauf vom 13.12.2026, Teil 3.3 (0.8 Nr. 161 (3), Q3 (b)): eigene Auskunft «verweise» für die Verweis-Halte. Hielte
    # der Umzug an einem Verweis vor jeder Änderung an (~/.config/alpe/umzug-1.1 als Verweis; unter Hyprland
    # ~/.config/hypr oder ein anderer Verweis, an dem Schritt 7 schreiben müsste), nennt sie ihn (0, sonst 1 ohne Ausgabe);
    # der Übergang (install.sh → alpe update) hält vor der Paket-Rückfrage an (Rückgabewert 4, kein Paketbefehl, nichts
    # geändert); doctor nennt den Halt statt «alpe umzug». Das System nimmt die Auskunft aus Schritt 1 einer laufenden
    # Generation, sonst aus der Sitzung (Rückrichtung wie A1 zu 3.1K).
    def uebergang_haelt(heim, desktop, satz, name):
        st_h = baeume.stand(heim)
        a33 = stand12()
        x = lauf12(heim, UMZUG12 + ["--auskunft", "verweise"], w_arch, desktop=desktop)
        i = lauf12(heim, INSTALL, w_arch, antwort="j", desktop=desktop)
        a = aufrufe12(a33)
        d = lauf12(heim, ALPE_BEFEHL + ["doctor"], w_arch, desktop=desktop)
        d_umzug = [z for z in d[1].splitlines() if "umgezogen" in z or "Verweis" in z]
        check(x[0] == 0 and satz in x[1] and i[0] == 4 and ("– aber: " in i[1] and satz in i[1])
              and "Nichts geändert (kein Paket, kein Umzug)." in i[1] and "[j/N]" not in i[1] and a == []
              # Prüfung zu 3.3, Befund 1, und zu 3.4, N1: eine eindeutige Anweisung – über «alpe update», nicht «alpe umzug»
              and "Danach nicht «alpe umzug», sondern nochmals: alpe update" in i[1]
              and "dann nochmals «alpe umzug»" not in i[1]
              and any("– aber: " in z and satz in z for z in d_umzug)
              and not any(z.rstrip().endswith("– alpe umzug") for z in d_umzug)
              and "Traceback" not in x[1] + i[1] + d[1] and baeume.unterschiede(st_h, baeume.stand(heim)) == [],
              "3.3, %s: «--auskunft verweise» 0 mit dem Verweis; der Übergang hält vor der Paket-Rückfrage an (rc 4, kein "
              "Paketbefehl); doctor nennt den Halt statt «alpe umzug»; Baum samt Zeiten unverändert" % name,
              str(x) + "\n---\n" + i[1][-700:] + "\n---\n" + str(d_umzug) + str(a))

    def zum_verweis(heim, rel_pfad, ziel_name):
        p = os.path.join(heim, rel_pfad)
        os.rename(p, os.path.join(heim, ziel_name))
        os.symlink(os.path.join(heim, ziel_name), p)

    heim, sich = baum("hyprland")
    x0 = lauf12(heim, UMZUG12 + ["--auskunft", "verweise"], w_arch, desktop="Hyprland")
    check(x0 == (1, ""), "3.3: ohne Verweis gibt «--auskunft verweise» 1 ohne Ausgabe", x0)
    zum_verweis(heim, ".config/hypr", "dotfiles-hypr")
    uebergang_haelt(heim, "Hyprland", "~/.config/hypr ist ein Verweis", "~/.config/hypr als Verweis unter Hyprland")
    x_kde = lauf12(heim, UMZUG12 + ["--auskunft", "verweise"], w_arch, desktop="KDE")
    check(x_kde == (1, ""), "3.3: dieselbe Lage unter KDE (frisch) – kein Halt, «--auskunft verweise» 1", x_kde)
    shutil.rmtree(heim, ignore_errors=True)
    heim, sich = baum("hyprland")
    baeume.datei(heim, ".config/hypr/dms/profiles/eins.conf", "# Profil\n")    # Unterordner → Zielordner hypr/alpe/profiles
    os.makedirs(os.path.join(heim, "anderswo"))
    os.makedirs(os.path.join(heim, ".config/hypr/alpe"), exist_ok=True)
    os.symlink(os.path.join(heim, "anderswo"), os.path.join(heim, ".config/hypr/alpe/profiles"))
    uebergang_haelt(heim, "Hyprland", "~/.config/hypr/alpe/profiles ist ein Verweis",
                    "Zielordner in hypr/alpe/ als Verweis unter Hyprland")
    shutil.rmtree(heim, ignore_errors=True)
    heim, sich = baum("kde")
    umzug_ordner = os.path.join(heim, ".config/alpe/umzug-1.1")
    if os.path.isdir(umzug_ordner):
        zum_verweis(heim, ".config/alpe/umzug-1.1", "dotfiles-umzug")
    else:
        os.makedirs(os.path.join(heim, ".config/alpe"), exist_ok=True)
        os.makedirs(os.path.join(heim, "dotfiles-umzug"))
        os.symlink(os.path.join(heim, "dotfiles-umzug"), umzug_ordner)
    uebergang_haelt(heim, "KDE", "~/.config/alpe/umzug-1.1 ist ein Verweis", "umzug-1.1 als Verweis unter KDE")
    shutil.rmtree(heim, ignore_errors=True)
    # Rückrichtung (Prüfung zu 3.1, Befund 3): eine unter Hyprland begonnene Generation, unter KDE abgefragt – das System
    # aus Schritt 1 gilt, die Auskunft nennt den Halt; umgekehrt (unter KDE begonnen, unter Hyprland abgefragt) kein Halt
    for begonnen, abgefragt, halt in (("Hyprland", "KDE", True), ("KDE", "Hyprland", False)):
        stelle = None
        for n in range(1, 60):
            heim, sich = baum("hyprland")
            ab = lauf12(heim, UMZUG12, w_arch, extra={"ALPE_UMZUG_ABBRUCH": str(n)}, desktop=begonnen)
            pr = juengstes(heim)
            sysk = (((pr.get("schritte") or {}).get("pruefen") or {}).get("daten") or {}).get("system")
            if ab[0] == 0:
                shutil.rmtree(heim, ignore_errors=True)
                break
            if sysk == begonnen.lower() and pr.get("status") not in ("fertig", "zurueckgenommen"):
                stelle = n
                zum_verweis(heim, ".config/hypr", "dotfiles-hypr")
                x = lauf12(heim, UMZUG12 + ["--auskunft", "verweise"], w_arch, desktop=abgefragt)
                check((x[0] == 0 and "~/.config/hypr ist ein Verweis" in x[1]) if halt else x == (1, ""),
                      "3.3, Rückrichtung: Generation unter %s begonnen (Abbruch an Stelle %d), unter %s abgefragt – %s"
                      % (begonnen, n, abgefragt, "die Auskunft nennt den Halt (System aus Schritt 1)" if halt
                         else "kein Halt (Schritt 7 gilt dort nicht Hyprland)"), x)
                # Offen notiert vom 13.12.2026 (Prüfung zu 3.1, Befund 2), Nachtlauf vom 14.12.2026, Teil 2: der
                # Probelauf nennt unter «Schritt 1 – Prüfen» das System aus Schritt 1, die Sitzung dahinter (rot vorher:
                # «System:» aus der Sitzung)
                namen = {"Hyprland": "Hyprland", "KDE": "KDE Plasma mit KWin"}
                pl = lauf12(heim, UMZUG12 + ["--check"], w_arch, desktop=abgefragt)
                soll = "System: %s (in Schritt 1 festgehalten; diese Sitzung: %s)" % (namen[begonnen], namen[abgefragt])
                check(soll in pl[1] and "System: %s\n" % namen[abgefragt] not in pl[1],
                      "Rückrichtung: Probelauf unter %s nennt das System aus Schritt 1 (%s), die Sitzung dahinter"
                      % (abgefragt, begonnen), pl[1][-900:])
                shutil.rmtree(heim, ignore_errors=True)
                break
            shutil.rmtree(heim, ignore_errors=True)
        check(stelle is not None, "3.3, Rückrichtung: es gibt eine Abbruchstelle nach Schritt 1 unter %s" % begonnen, stelle)
    # Ein Lesefehler unter ~/.config/hypr (der Halt liest dort vor der Sperre) – die Auskunft nennt ihn, nicht «Stand nicht
    # lesbar»; der Übergang hält ebenso vor dem Paket. Als root greift «chmod 000» nicht – dann ausgelassen.
    if os.geteuid() == 0:
        print("übersprungen: Lesefehler in «--auskunft verweise» – als root greift chmod 000 nicht")
    else:
        heim, sich = baum("hyprland")
        baeume.datei(heim, ".config/hypr/dms/zu.conf", "# unlesbar\n")
        gesperrt = os.path.join(heim, ".config/hypr/dms/zu.conf")
        os.chmod(gesperrt, 0)
        try:
            x = lauf12(heim, UMZUG12 + ["--auskunft", "verweise"], w_arch, desktop="Hyprland")
            i = lauf12(heim, INSTALL, w_arch, antwort="j", desktop="Hyprland")
        finally:
            os.chmod(gesperrt, 0o644)
        check(x[0] == 0 and "zu.conf" in x[1] and "Ursache beheben" in x[1] and "Stand nicht lesbar" not in x[1]
              and i[0] == 4 and "Nichts geändert (kein Paket, kein Umzug)." in i[1] and "Traceback" not in x[1] + i[1],
              "3.3: ein Lesefehler unter ~/.config/hypr – «--auskunft verweise» nennt ihn (nicht «Stand nicht lesbar»), "
              "der Übergang hält vor dem Paket (rc 4)", str(x) + "\n---\n" + i[1][-500:])
        shutil.rmtree(heim, ignore_errors=True)
    check(not os.path.exists(fallen_protokoll),
          "F1.12: keine Falle – Paketverwaltung, sudo und git nur über die Attrappen (kein Netz)",
          open(fallen_protokoll, encoding="utf-8").read() if os.path.exists(fallen_protokoll) else "")

    # ==== F1.13a: Ausgabe und Abschluss (Auftrag 1.5 a–e; CC3 zu F1.11; T7 zu F1.12) ==================================
    SCHRITTZEILE = re.compile(r"^Schritt (\d+) – ([^:]+): ")
    for art, desktop in (("kde", "KDE"), ("hyprland", "Hyprland")):
        heim, sich = baum(art)
        # e): ein zweiter Ordner mit derselben fremden ID unter ~/.config/dms/plugins
        baeume.datei(heim, ".config/dms/plugins/wetter-zwei/plugin.json", '{"id": "wetterFremd"}\n')
        baeume.datei(heim, ".config/dms/plugins/wetter-zwei/Haupt.qml", "import QtQuick\nimport qs.DCommon\nItem {}\n")
        pr = lauf(heim, desktop, "--check")
        r = lauf(heim, desktop)
        z = r.stdout.splitlines()
        schritte = [i for i, zeile in enumerate(z) if SCHRITTZEILE.match(zeile)]
        ende = next((i for i, zeile in enumerate(z) if zeile.startswith("Umzug fertig")), len(z))
        # a): nach der ersten Schrittzeile bis «Umzug fertig» ist jede andere Zeile eingerückt (Meldung eines Schritts),
        # und die Meldungen von «Dienste» stehen zwischen seiner Schrittzeile und der nächsten
        lose = [zeile for i, zeile in enumerate(z[:ende]) if schritte and i > schritte[0] and i not in schritte
                and zeile and not zeile[0].isspace()]
        i_d = next((i for i in schritte if SCHRITTZEILE.match(z[i]).group(2) == "Dienste"), None)
        i_drop = next((i for i, zeile in enumerate(z) if zeile.strip().startswith("Drop-in ~/")), None)
        naechste = min([i for i in schritte if i_d is not None and i > i_d] + [ende])
        check(r.returncode == 0 and len(schritte) == len(werkzeug.SCHRITTE) and lose == []
              and i_d is not None and i_drop is not None and i_d < i_drop < naechste,
              "F1.13 a) (%s): die Meldungen eines Schritts stehen eingerückt unter seiner Schrittzeile (etwa «Drop-in … "
              "entfernt» unter «Dienste»)" % art,
              "lose Zeilen: %s\nDienste %s, Drop-in %s, nächste %s" % (lose[:5], i_d, i_drop, naechste))
        # b): der Lauf endet mit «Nächste Handgriffe», nummeriert
        try:
            hg = z[z.index("Nächste Handgriffe:") + 1:]
        except ValueError:
            hg = []
        fremd = "halbFremd, knopfFremd, listeFremd, wetterFremd"
        check(len(hg) == 5 and [h[:5] for h in hg] == ["  1. ", "  2. ", "  3. ", "  4. ", "  5. "]
              and hg[0].startswith("  1. Den Rechner neu starten") and "«alpe umzug --jetzt»" in hg[0]
              and (("Tastenkürzel von Alpe 1.0 nicht" in hg[0]) == (art == "kde"))
              and hg[1].startswith("  2. Fremde Plugins anpassen, sonst laden sie unter 1.1 nicht: %s." % fremd)
              and "Anleitung zum Anpassen fremder Plugins" in hg[1]
              and "«alpe umzug aufraeumen --check»" in hg[2] and "(nach dem Neustart)" in hg[2]
              # Durchsicht des Maintainers (Nr. 155): eigener Punkt für die Pakete von 1.0 (System hier unbekannt: beide)
              and hg[3].startswith("  4. Nach «aufraeumen» die Pakete von Alpe 1.0")
              and "«pacman -Rs --print dux-shell dux-gop»" in hg[3] and "«dnf remove --assumeno dms dms-cli dgop»" in hg[3]
              and hg[4].startswith("  5. Zurück zu Alpe 1.0: «alpe umzug --zurueck»")
              and "Weitere Schritte folgen" not in r.stdout,
              "F1.13 b) (%s): «Nächste Handgriffe» am Ende – 1. Neustart oder --jetzt%s, 2. fremde Plugins mit der "
              "Anleitung, 3. wann «aufraeumen» dran ist, 4. Pakete von 1.0 mit Befehl, 5. der Rückweg" % (
                  art, " (mit dem Satz zu den Tasten von 1.0)" if art == "kde" else " (ohne Satz zu Tasten)"),
              "\n".join(z[-8:]))
        # Durchsicht des Maintainers (Nr. 155): der Punkt für die Pakete von 1.0 nach dem System – Arch nur mit
        # installierten Paketen (keines: kein Punkt), Fedora dms, dms-cli, dgop; nur gezeigt
        if art == "kde":
            w_p = os.path.join(tmp, "wurzel-pakete-punkt")
            baeume.datei(w_p, "arch/etc/os-release", "ID=cachyos\n")
            baeume.datei(w_p, "arch/var/lib/pacman/local/dux-shell-1.0-1/desc", "%NAME%\ndux-shell\n\n%VERSION%\n1.0-1\n")
            baeume.datei(w_p, "arch-leer/etc/os-release", "ID=arch\n")
            os.makedirs(os.path.join(w_p, "arch-leer/var/lib/pacman/local"), exist_ok=True)
            baeume.datei(w_p, "fedora/etc/os-release", 'ID=fedora-asahi-remix\nID_LIKE="fedora"\n')
            tp = werkzeug_code(heim, "aus = []\nfor w in %r:\n    u.WURZEL = w\n    aus.append(u.pakete_10_punkt())\n"
                                     "print(json.dumps(aus))\n" % [os.path.join(w_p, n) for n in ("arch", "arch-leer", "fedora")])
            pp = json.loads(tp.stdout.strip().splitlines()[-1]) if tp.returncode == 0 and tp.stdout.strip() else [None] * 3
            check(pp[0] == ("Nach «aufraeumen» die Pakete von Alpe 1.0 entfernen (der Umzug tut es nicht) – zuerst "
                            "anzeigen: «pacman -Rs --print dux-shell», dann: «sudo pacman -Rns dux-shell».")
                  and pp[1] is None
                  and pp[2] == ("Nach «aufraeumen» die Pakete von Alpe 1.0 entfernen (der Umzug tut es nicht) – zuerst "
                                "anzeigen: «dnf remove --assumeno dms dms-cli dgop», dann: «sudo dnf remove dms dms-cli dgop»."),
                  "Nr. 155 (Durchsicht): «Nächste Handgriffe» nennt die Pakete von 1.0 mit dem Befehl des Systems – Arch "
                  "nur installierte (keines: kein Punkt), Fedora dms, dms-cli, dgop", str(pp) + tp.stderr[-400:])
            # Nr. 156 (3): _pacman_installiert() wie installed_pkg() in get.sh – auch über %PROVIDES% (NAME, NAME=Fassung);
            # ein Paket, das nur einen ähnlichen Namen liefert, zählt nicht
            baeume.datei(w_p, "arch-provides/etc/os-release", "ID=cachyos\n")
            baeume.datei(w_p, "arch-provides/var/lib/pacman/local/dux-shell-git-1.0-1/desc",
                         "%NAME%\ndux-shell-git\n\n%PROVIDES%\ndux-shell=1.0\n\n%DEPENDS%\ndux-gop\n")
            baeume.datei(w_p, "arch-provides/var/lib/pacman/local/dgop-bin-1-1/desc",
                         "%NAME%\ndgop-bin\n\n%PROVIDES%\ndux-gop\ndux-gop-extras=2\n")
            baeume.datei(w_p, "arch-aehnlich/etc/os-release", "ID=cachyos\n")
            baeume.datei(w_p, "arch-aehnlich/var/lib/pacman/local/x-1-1/desc",
                         "%NAME%\nx\n\n%PROVIDES%\ndux-shellx\ndux-shell-extras=1\n\n%REPLACES%\ndux-gop\n")
            tq = werkzeug_code(heim, "aus = []\nfor w in %r:\n    u.WURZEL = w\n"
                                     "    aus.append([u._pacman_installiert(p) for p in ('dux-shell', 'dux-gop')])\n"
                                     "print(json.dumps(aus))\n" % [os.path.join(w_p, n) for n in ("arch-provides", "arch-aehnlich")])
            pq = json.loads(tq.stdout.strip().splitlines()[-1]) if tq.returncode == 0 and tq.stdout.strip() else None
            check(pq == [[True, True], [False, False]],
                  "Nr. 156 (3): der Umzug erkennt ein Paket von 1.0 auch über %PROVIDES% (dux-shell=1.0, dux-gop) wie "
                  "get.sh; ähnliche Namen, %DEPENDS% und %REPLACES% zählen nicht", str(pq) + tq.stderr[-400:])
            # Nr. 157 (2): die Befehle nennen die liefernden Pakete (dux-shell-git, dgop-bin), wie get.sh
            tn = werkzeug_code(heim, "u.WURZEL = %r\nprint(json.dumps([u.pakete_10_punkt(), u.pakete_10_hinweise()]))\n"
                                     % os.path.join(w_p, "arch-provides"))
            pn = json.loads(tn.stdout.strip().splitlines()[-1]) if tn.returncode == 0 and tn.stdout.strip() else [None, []]
            check(pn[0] == ("Nach «aufraeumen» die Pakete von Alpe 1.0 entfernen (der Umzug tut es nicht) – zuerst "
                            "anzeigen: «pacman -Rs --print dux-shell-git dgop-bin», dann: «sudo pacman -Rns dux-shell-git "
                            "dgop-bin».")
                  and "    pacman -Rs --print dux-shell-git dgop-bin" in pn[1]
                  and "    sudo pacman -Rns dux-shell-git dgop-bin" in pn[1],
                  "Nr. 157 (2): über %PROVIDES% erkannte Pakete von 1.0 – «Nächste Handgriffe» und Hinweise nennen die "
                  "liefernden Pakete (dux-shell-git, dgop-bin), wie get.sh", str(pn) + tn.stderr[-400:])
        # e): jede Plugin-ID höchstens einmal je Liste, zwei Ordner derselben ID in einer Zeile
        liegen = [zeile for zeile in pr.stdout.splitlines() if "bleiben liegen (IDs im Protokoll" in zeile]
        check(len(liegen) == 1 and liegen[0].endswith("alpeMeteoSwiss, alpeRadar, alpeSport (Ordner alpeSport, sport-kopie), "
                                                       "claudeCodeUsage")
              and pr.stdout.count("Plugin wetterFremd (") == 1 and r.stdout.count("Plugin wetterFremd (") == 1
              and "wetterFremd (~/.config/dms/plugins/wetter-zwei, ~/.config/dms/plugins/wetterFremd, eingeschaltet)"
              in pr.stdout,
              "F1.13 e) (%s): Plugin-Listen nennen jede ID einmal; zwei Ordner mit derselben ID stehen in derselben "
              "Zeile" % art, "\n".join(liegen) + "\n" + "\n".join(x for x in pr.stdout.splitlines() if "wetter" in x))
        if art == "kde":
            i_ls = next((i for i, zeile in enumerate(z) if zeile.startswith("    Ausgabe von «lockscreen.sh install»")), None)
            check(i_ls is not None and i_ls + 1 < len(z) and z[i_ls + 1].startswith("        "),
                  "F1.13 e): die Ausgabe von lockscreen.sh steht eingerückt unter einer eigenen Zeile",
                  "\n".join(z[max(0, (i_ls or 0) - 2):(i_ls or 0) + 6]))
        shutil.rmtree(heim, ignore_errors=True)

    # a): ein erzwungener Abbruch mitten in einem Schritt gibt dessen Zeile und die gesammelten Meldungen noch aus
    heim, sich = baum("kde")
    gefunden = None
    ABGEBROCHEN = re.compile(r"^Schritt \d+ – [^:]+: abgebrochen$")
    for stelle in range(1, 40):
        ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(stelle)})
        zeilen = ab.stdout.splitlines()
        i_ab = next((i for i, zeile in enumerate(zeilen) if zeile.startswith("ABBRUCH (erzwungen)")), None)
        i_kopf = next((i for i, zeile in enumerate(zeilen) if ABGEBROCHEN.match(zeile)), None)
        if ab.returncode == 99 and i_ab is not None and i_kopf is not None:
            gefunden = (stelle, zeilen, i_kopf, i_ab)
            break
    check(gefunden is not None and gefunden[2] < gefunden[3] and gefunden[3] == len(gefunden[1]) - 1,
          "F1.13 a): ein erzwungener Abbruch mitten in einem Schritt gibt die Schrittzeile («… abgebrochen») und die bis "
          "dahin gesammelten Meldungen aus, zuletzt die Zeile ABBRUCH",
          "\n".join(gefunden[1][-8:]) if gefunden else "kein Abbruch in einem Schritt gefunden")
    shutil.rmtree(heim, ignore_errors=True)

    # d): Hinweis auf eine fehlende Farbdatei nur, wenn die Einbindung sie nennt – kitty.conf nennt nur dank-theme.conf,
    # beide Farbdateien fehlen: nur alpe-theme.conf wird genannt, alpe-tabs.conf nicht
    heim, sich = baum("hyprland")
    baeume.datei(heim, ".config/kitty/kitty.conf", "include dank-theme.conf\n")
    for n in ("dank-theme.conf", "dank-tabs.conf"):
        os.remove(os.path.join(heim, ".config/kitty", n))
    pr = lauf(heim, "Hyprland", "--check")
    check(pr.returncode == 0 and "~/.config/kitty/alpe-theme.conf fehlt, ~/.config/kitty/dank-theme.conf auch" in pr.stdout
          and "alpe-tabs.conf fehlt" not in pr.stdout
          and "~/.config/gtk-4.0/alpe-colors.css fehlt, ~/.config/gtk-4.0/dank-colors.css auch" in pr.stdout,
          "F1.13 d): Hinweis auf eine fehlende Farbdatei nur, wenn eine Einbindung sie nennt (kitty: dank-theme.conf ja, "
          "dank-tabs.conf nein; GTK 4 weiter genannt)", "\n".join(x for x in pr.stdout.splitlines() if "fehlt" in x))
    shutil.rmtree(heim, ignore_errors=True)

    # CC3 zu F1.11: die Liste nach 7.7 – je Gruppe eine Prüfung
    def block(liste, kopf):
        """Die Zeilen unter der Überschrift KOPF bis zur nächsten Überschrift (Zeile ohne Einrückung)."""
        try:
            i = liste.index(kopf)
        except ValueError:
            return None
        rest = liste[i + 1:]
        return rest[:next((j for j, x in enumerate(rest) if not x.startswith(" ")), len(rest))]
    UMGESCHRIEBEN = "Zurückgeschrieben, was der Umzug umgeschrieben hat (laut Protokoll):"
    NEUSTART = "Wirkt erst nach dem nächsten Neustart des Rechners:"
    NICHT = "Nicht zurückgesetzt:"
    bk, bh = block(liste_kde, UMGESCHRIEBEN), block(liste_hypr, UMGESCHRIEBEN)
    gemeinsam = ("Einbindungen von GTK, Terminals", "mimeapps.list", "Autostart:", "Verknüpfungen der Dienste:",
                 "zur Seite gelegte Plugin-Kopien:")
    check(bk is not None and bh is not None
          and all(any(g in x for x in bk) and any(g in x for x in bh) for g in gemeinsam)
          and any("net.local." in x for x in bk) and not any("net.local." in x for x in bh)
          and any("Hyprland-Zeilen" in x for x in bh) and not any("Hyprland-Zeilen" in x for x in bk),
          "CC3: Block «Zurückgeschrieben, was der Umzug umgeschrieben hat» – Hyprland-Zeilen (nur Hyprland), Kürzel "
          "net.local.* (nur KDE), Einbindungen, mimeapps.list, Autostart, Verknüpfungen der Dienste, Plugin-Kopien",
          str(bk) + "\n" + str(bh))
    nk, nh = block(liste_kde, NEUSTART), block(liste_hypr, NEUSTART)
    check(nk is not None and nh is not None and any(x.startswith("  Dienste:") for x in nk)
          and any(x.startswith("  Dienste:") for x in nh) and any(x.startswith("  Kürzel:") for x in nk)
          and not any(x.startswith("  Kürzel:") for x in nh)
          and liste_kde.index(NEUSTART) < liste_kde.index(NICHT) and liste_hypr.index(NEUSTART) < liste_hypr.index(NICHT),
          "CC3: Kürzel (nur KDE) und Dienste im eigenen Block «Wirkt erst nach dem nächsten Neustart», vor «Nicht "
          "zurückgesetzt»", str(nk) + "\n" + str(nh))
    zk, zh = block(liste_kde, NICHT), block(liste_hypr, NICHT)
    check(zk is not None and zh is not None
          and any("kde.conf" in x and "Verweis auf alpe.service" in x for x in zk)
          and any("Verweis auf alpe.service" in x for x in zh) and not any("kde.conf" in x for x in liste_hypr)
          and not any(x.startswith("  Kürzel:") or "schaltet keine Unit um" in x for x in zk + zh),
          "CC3, CE3: unter «Nicht zurückgesetzt» eine seit dem Umzug geänderte kde.conf (nur KDE) und ein schon vorher "
          "vorhandener Verweis auf alpe.service (7.7 «Dienste»); Kürzel und Dienste nicht mehr dort", str(zk) + str(zh))
    check(any("Aktionen alpe-*" in x and "solange der Eintrag noch diese Tasten trägt" in x for x in bk)
          and any("andere Tasten der Aktionen alpe-*" in x for x in zk)
          and not any("alpe-*" in x for x in nk) and not any("alpe-*" in x for x in liste_hypr),
          "CE3 zu F1.13a: die von der Shell gesetzten Tasten (Nr. 154 (7) B3, Weg (b)) unter «Zurückgeschrieben», andere "
          "seither vergebene Tasten unter «Nicht zurückgesetzt» – nur unter KDE", str(bk) + str(nk) + str(zk))

    # T7 zu F1.12, Nr. 155 (1): nach einem Rückweg nennt «--offen» den Umzug «umgezogen und zurückgenommen», nicht «noch
    # nicht umgezogen»; der Übergang zieht nicht ohne Frage erneut um – ohne Terminal nur der Hinweis (rc 1, nichts
    # geändert, keine Rückfrage), am Terminal mit «n» ebenso, erst mit «j» der Umzug als zweite Generation
    heim, sich = baum("kde")
    hin, zr = lauf(heim, "KDE"), lauf(heim, "KDE", "--zurueck")
    o_z = lauf12(heim, UMZUG12 + ["--offen"], wurzel)
    a_z = lauf12(heim, UMZUG12 + ["--auskunft", "zurueckgenommen"], wurzel)
    check(hin.returncode == 0 and zr.returncode == 0
          and o_z == (0, "Alpe 1.0 ist eingerichtet; auf 1.1 umgezogen und zurückgenommen\n")
          and a_z[0] == 0 and "zurückgenommen" in a_z[1],
          "F1.13 (T7 zu F1.12), Nr. 155 (1): nach einem Rückweg nennt «alpe umzug --offen» den Umzug «umgezogen und "
          "zurückgenommen»; «--auskunft zurueckgenommen» 0", str(o_z) + str(a_z))
    st_z = baeume.stand(heim)
    a12 = stand12()
    i_ohne = lauf12(heim, INSTALL, wurzel)
    i_nein = lauf12(heim, INSTALL, wurzel, antwort="n")
    st_z2 = baeume.stand(heim)
    i_ja = lauf12(heim, INSTALL, wurzel, antwort="j")
    gens_z = sorted(n for n in os.listdir(os.path.join(heim, U)) if os.path.isfile(os.path.join(heim, U, n, "protokoll.json")))
    check(i_ohne[0] == 1 and "umgezogen und zurückgenommen" in i_ohne[1] and "Kein Terminal – nicht erneut umgezogen" in i_ohne[1]
          and "[j/N]" not in i_ohne[1]
          and i_nein[0] == 1 and "Erneut auf Alpe 1.1 umziehen" in i_nein[1] and "Nicht umgezogen – nichts geändert" in i_nein[1]
          and baeume.unterschiede(st_z, st_z2) == [] and aufrufe12(a12) == []
          and i_ja[0] == 0 and "Umzug fertig" in i_ja[1] and len(gens_z) == 1
          and juengstes(heim).get("status") == "fertig",
          "Nr. 155 (1): nach einem Rückweg zieht install.sh (über alpe update) ohne Terminal nicht um (rc 1, Hinweis, keine "
          "Rückfrage), am Terminal mit «n» auch nicht (Baum samt Zeiten unverändert, kein Paketbefehl), mit «j» als zweite "
          "Generation", i_ohne[1][-500:] + "\n---\n" + i_nein[1][-500:] + "\n---\n" + i_ja[1][-500:] + str(gens_z))
    shutil.rmtree(heim, ignore_errors=True)

    def lose_zeilen(text, ende=("Umzug fertig", "Rückweg fertig")):
        """CE2 zu F1.13a: Zeilen ohne Einrückung zwischen der ersten Schrittzeile und dem Schluss, die keine Schrittzeile
        sind (eine Meldung über oder neben ihrer Schrittzeile)."""
        zeilen = text.splitlines()
        erste = next((i for i, x in enumerate(zeilen) if SCHRITTZEILE.match(x)), None)
        schluss = next((i for i, x in enumerate(zeilen) if x.startswith(ende)), len(zeilen))
        if erste is None:
            return ["(keine Schrittzeile)"]
        return [x for x in zeilen[erste:schluss] if x and not x[0].isspace() and not SCHRITTZEILE.match(x)
                and not x.startswith("«alpe umzug aufraeumen»:")]

    # CE2: a) auch im Rückweg – die Meldungen von «Dienste» stehen unter «Schritt 8 – Dienste: zurückgenommen»
    z_zr = zr.stdout.splitlines()
    i_d = next((i for i, x in enumerate(z_zr) if re.match(r"^Schritt \d+ – Dienste: zurückgenommen$", x)), None)
    i_k = next((i for i, x in enumerate(z_zr) if "kde.conf entfernt (vom Umzug angelegt)" in x), None)
    check(i_d is not None and i_k is not None and i_d < i_k and z_zr[i_k].startswith("    ")
          and not SCHRITTZEILE.match(z_zr[i_d + 1]) and lose_zeilen(zr.stdout) == [],
          "CE2 zu F1.13a: im Rückweg stehen die Meldungen eines Schritts eingerückt unter seiner Zeile «… zurückgenommen»",
          "\n".join(z_zr[:20]) + "\nlose: %s" % lose_zeilen(zr.stdout)[:5])
    shutil.rmtree(heim, ignore_errors=True)

    # CE2: angehaltener Rückweg – die Meldungen des angehaltenen Schritts stehen unter «… Rückweg angehalten – …»
    # CF1 zu I: _ersetze_bytes wirft erst beim zweiten Aufruf – der angehaltene Schritt hat vorher schon eine Meldung
    # gesammelt («… Einbindung wie vor dem Umzug»), die unter seiner Zeile «Rückweg angehalten» stehen muss
    heim, sich = baum("hyprland")
    lauf(heim, "Hyprland")
    tk = werkzeug_umzug(heim, "Hyprland", "zaehler = [0]\nalt = u._ersetze_bytes\n"
                        "def zweiter(*a, **k):\n    zaehler[0] += 1\n    if zaehler[0] >= 2:\n"
                        "        raise RuntimeError('Testfall: CE2')\n    return alt(*a, **k)\n"
                        "u._ersetze_bytes = zweiter\nrc = u.zuruecknehmen(False)\nprint(json.dumps([rc]))\n")
    z_tk = tk.stdout.splitlines()
    i_h = next((i for i, x in enumerate(z_tk) if re.match(r"^Schritt \d+ – [^:]+: Rückweg angehalten – ", x)), None)
    unter_h = [x for x in z_tk[i_h + 1:-1]] if i_h is not None else []
    check(i_h is not None and len(unter_h) >= 1 and all(x.startswith("    ") for x in unter_h)
          and any("wie vor dem Umzug" in x for x in unter_h)
          and lose_zeilen("\n".join(z_tk[:-1])) == [],                   # ohne die JSON-Zeile des Testaufrufs
          "CE2/CF1: angehaltener Rückweg – die schon gesammelte Meldung des Schritts steht eingerückt unter der Zeile "
          "«Rückweg angehalten»", "\n".join(z_tk[-10:]) + tk.stderr[-300:])
    # CF2 zu F1.13b: nach einem angehaltenen Rückweg (Status bleibt «fertig») empfiehlt die Auskunft nicht «aufraeumen»
    a_halt = lauf12(heim, UMZUG12 + ["--auskunft", "aufraeumen"], wurzel, desktop="Hyprland")
    check(a_halt[0] == 0 and a_halt[1].startswith("Umzug auf 1.1: Rückweg begonnen – zuerst «alpe umzug --zurueck» zu Ende")
          and "aufraeumen --check" not in a_halt[1],
          "CF2 zu F1.13b: nach einem angehaltenen Rückweg nennt «--auskunft aufraeumen» den Rückweg, nicht «aufraeumen»",
          str(a_halt))
    shutil.rmtree(heim, ignore_errors=True)

    # CF1 zu I: Haltewege des Hinwegs je für sich – der Schritt «Paket» gibt zuerst eine Meldung aus und wartet bzw. scheitert
    # dann; die Meldung steht unter der Schrittzeile
    stoer = ("def gestoert(ctx):\n    print('    Meldung vor dem Halt (Testfall)')\n    raise %s\n"
             "u.SCHRITTE = tuple((s[0], s[1], s[2], gestoert, s[4]) if s[0] == 'paket' else s for s in u.SCHRITTE)\n"
             "rc = u.umziehen()\nprint(json.dumps([rc]))\n")
    for art_halt, ausnahme, rc_soll, kopf in (
            ("wartet", "u.SchrittWartet('wartet – Testfall CF1', 'Paket')", 4, "Schritt 3 – Paket: wartet – Testfall CF1"),
            ("Fehler", "u.SchrittFehler('Testfall CF1')", 1, "Schritt 3 – Paket: Testfall CF1")):
        heim, sich = baum("kde")
        th = werkzeug_umzug(heim, "KDE", stoer % ausnahme)
        z_th = th.stdout.splitlines()
        i_k = z_th.index(kopf) if kopf in z_th else None
        check(i_k is not None and z_th[i_k + 1] == "    Meldung vor dem Halt (Testfall)" and z_th[-1] == "[%d]" % rc_soll
              and lose_zeilen("\n".join(z_th[:-1])) == [],
              "CE2/CF1: Halteweg «%s» im Hinweg – die vorher gesammelte Meldung des Schritts steht eingerückt unter der "
              "Schrittzeile" % art_halt, "\n".join(z_th[-6:]) + th.stderr[-300:])
        shutil.rmtree(heim, ignore_errors=True)

    # Halteweg «Fehler» am echten Fall (Probe des Sperrpakets, Schritt 5); CE1: hält der Lauf nach Schritt 4 an, steht die
    # Anleitung trotzdem einmal am Ende (keine Handgriffe)
    heim, sich = baum("kde")
    r_f = lauf(heim, "KDE", extra={"ATTRAPPE_KREADCONFIG6_AUSGABE": "", "ATTRAPPE_KSCREENLOCKER_GREET_AUSGABE": "falling back"})
    z_f = r_f.stdout.splitlines()
    i_5 = next((i for i, x in enumerate(z_f) if re.match(r"^Schritt 5 – [^:]+: Probe des Sperrpakets", x)), None)
    i_probe = next((i for i, x in enumerate(z_f) if x.startswith("    Ausgabe von Probe «lockscreen.sh use alpe»")), None)
    check(r_f.returncode == 1 and i_5 is not None and i_probe is not None and i_5 < i_probe
          and lose_zeilen(r_f.stdout)[:-1] == [],
          "CE2 zu F1.13a: Halteweg «Fehler» in Schritt 5 (Probe nicht bestanden) – die Ausgabe der Probe steht eingerückt "
          "unter der Schrittzeile", "\n".join(z_f[-12:]))
    check(r_f.stdout.count("Anleitung zum Anpassen fremder Plugins: ") == 1
          and z_f[-1].startswith("Anleitung zum Anpassen fremder Plugins: ") and "Nächste Handgriffe" not in r_f.stdout
          and "(Anleitung unten)" in r_f.stdout,
          "CE1 zu F1.13a: hält der Lauf nach Schritt 4 an (hier Schritt 5), steht die Anleitung einmal am Ende – keine "
          "Handgriffe", "\n".join(z_f[-4:]))
    shutil.rmtree(heim, ignore_errors=True)
    # ==== F1.13b: «alpe umzug --auskunft» für doctor und «alpe entfernen --alles» (nur lesend) ==========================
    heim, sich = baum("hyprland")
    st_vor = baeume.stand(heim)
    a_vor = [lauf12(heim, UMZUG12 + ["--auskunft", w], wurzel, desktop="Hyprland") for w in ("aufraeumen",
                                                                                             "hyprland-sicherung")]
    st_nach = baeume.stand(heim)
    hin = lauf(heim, "Hyprland")
    st_hin = baeume.stand(heim)
    a_hin = [lauf12(heim, UMZUG12 + ["--auskunft", w], wurzel, desktop="Hyprland") for w in ("aufraeumen",
                                                                                             "hyprland-sicherung")]
    a_neustart = lauf12(heim, UMZUG12 + ["--auskunft", "aufraeumen"], wurzel, desktop="Hyprland",
                        extra={"ALPE_UMZUG_BOOT_ID": "boot-nach-neustart"})
    lesend = baeume.unterschiede(st_hin, baeume.stand(heim)) == []     # vor dem Eingriff des Tests ins Protokoll
    p = protokoll(heim)
    aelteste = (p.get("schritte", {}).get("hyprland", {}).get("plan") or {}).get("aelteste")
    p["aufraeumen_befehl"] = {"status": "fertig"}
    with open(os.path.join(heim, ".config/alpe/umzug-1.1/protokoll.json"), "w", encoding="utf-8") as handle:
        json.dump(p, handle)
    a_auf = lauf12(heim, UMZUG12 + ["--auskunft", "aufraeumen"], wurzel, desktop="Hyprland")
    a_zwei = lauf12(heim, UMZUG12 + ["--auskunft", "aufraeumen", "--check"], wurzel, desktop="Hyprland")
    with open(os.path.join(heim, ".config/alpe/umzug-1.1/protokoll.json"), "w", encoding="utf-8") as handle:
        handle.write("{kaputt\n")
    a_kaputt = lauf12(heim, UMZUG12 + ["--auskunft", "hyprland-sicherung"], wurzel, desktop="Hyprland")
    check(a_vor == [(1, ""), (1, "")] and baeume.unterschiede(st_vor, st_nach) == [] and hin.returncode == 0
          and aelteste and a_hin[0][0] == 0 and "nach dem Neustart des Rechners: «alpe umzug aufraeumen --check», dann "
          "«alpe umzug aufraeumen»" in a_hin[0][1] and a_hin[1] == (0, "~/%s\n" % aelteste)
          and a_neustart[0] == 0 and "liegen noch – jetzt: «alpe umzug aufraeumen --check»" in a_neustart[1]
          and lesend
          and a_auf == (1, "") and a_zwei[0] == 2 and a_kaputt[0] == 3 and "Stand nicht lesbar" in a_kaputt[1],
          "F1.13b: «alpe umzug --auskunft» – vor dem Umzug nichts (1); danach «aufraeumen» (im selben Start «nach dem "
          "Neustart», danach «jetzt») und der Pfad der ältesten hyprland.lua aus dem Protokoll; nach «aufraeumen» nichts; "
          "verbunden 2, unlesbar 3; nur lesend (Baum samt Zeiten unverändert)",
          str((a_vor, a_hin, a_neustart, a_auf, a_zwei, a_kaputt, aelteste)))
    shutil.rmtree(heim, ignore_errors=True)
    check(not os.path.exists(fallen_protokoll), "F1.13a: keine Falle",
          open(fallen_protokoll, encoding="utf-8").read() if os.path.exists(fallen_protokoll) else "")
    gem.keine_falle(__file__)
finally:
    gem.aufraeumen()

gem.schluss()
