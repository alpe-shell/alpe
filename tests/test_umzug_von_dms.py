#!/usr/bin/env python3
"""Alpe: «alpe umzug --von-dms» – die Einstellungen eines Rechners mit DMS ohne Alpe 1.0 übernehmen (Plan 7.11, Stück D3.4;
0.8 Nr. 157 (6); Nachtlauf vom 09.12.2026, Teil 3). Teil von tests/test_umzug_*.py (Gerüst in tests/umzug_gemeinsam.py).

    bash tools/test.sh                      (gibt dem Test ein eigenes Temp-HOME und eine eigene Temp-Wurzel)
    env HOME="$(mktemp -d)" python3 tests/test_umzug_von_dms.py

Auf den Bäumen mit reinem DMS (KDE mit einer Paketwurzel unter Arch, Hyprland mit «dms setup» unter Fedora): ohne Schalter
Hinweis (D3.3); «--check --von-dms» zeigt und ändert nichts; der volle Umzug nur am Terminal nach Rückfrage (ohne Terminal
2, «n» 1); mit «j» Protokoll «quelle: dms», Pakete «von DMS» ohne Rat zum Entfernen; «aufraeumen» lässt die Quellen von DMS
liegen; Rückweg wie bei 1.0; danach wieder «DMS erkannt», auch für «--nur-dateien» (T3 (a) der Prüfung zu D3.3). Punkt 2.2
vom 04.12.2026: Sicherungen vor/nach (sha256, Inode, Zeit), Probelauf ohne Änderung, Abbruch an jeder Stelle mit Fortsetzen
bzw. Rückweg. Dazu T3 (b): eine eigene ~/.config/alpe/settings.json von Alpe bleibt (Kollision).

Nie gegen das laufende System: Als Erstes prüft der Test sein eigenes HOME (Abbruch mit 2); fremde Programme nur als
Attrappen über ALPE_*-Variablen, vorne im PATH Fallen unter den echten Namen.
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
if os.environ.get("ALPE_UMZUG_SELBSTPROBE"):
    print("WÄCHTER LIESS DURCH: HOME=%r" % os.environ.get("HOME", ""))
    sys.exit(3)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import umzug_gemeinsam as g  # noqa: E402

try:
    g.aufbau(__file__)
    from umzug_gemeinsam import *  # noqa: E402, F401, F403 – Gerüst und Helfer, nach aufbau()
    import hashlib  # noqa: E402

    # Paketwurzeln: die von alpe-shell (aus dem Gerüst) samt os-release und Paketen von DMS
    def paketwurzel(name, dateien):
        w = os.path.join(g.tmp, name)
        shutil.copytree(g.wurzel, w, symlinks=True)
        for p, inhalt in dateien.items():
            baeume.datei(w, p, inhalt)
        return w
    w_arch = paketwurzel("wurzel-dms-arch", {
        "etc/os-release": 'NAME="CachyOS Linux"\nID=cachyos\nID_LIKE="arch"\n',
        "var/lib/pacman/local/dux-shell-1.2.0-1/desc": "%NAME%\ndux-shell\n\n%VERSION%\n1.2.0-1\n"})
    w_fed = paketwurzel("wurzel-dms-fedora", {
        "etc/os-release": 'NAME="Fedora Linux Asahi Remix"\nID=fedora-asahi-remix\nID_LIKE="fedora"\n',
        "usr/bin/dms": "Attrappe\n", "usr/lib/systemd/user/dms.service": "[Service]\n", "usr/bin/dgop": "Attrappe\n"})
    FAELLE = (("kde", "KDE", w_arch, "dux-shell"), ("hyprland", "Hyprland", w_fed, "dms, dms-cli, dgop"))
    RAT = ("pacman -Rs", "pacman -Rns", "dnf remove")

    def ex(w):
        return {"ALPE_UMZUG_WURZEL": w, "XDG_DATA_DIRS": os.path.join(w, "usr", "share")}

    def dms_baum(sitzung, praefix="alpe-test-umzug-vondms-"):
        heim = baeume.neues_heim(praefix + sitzung + "-")
        g.heime.append(heim)
        return heim, baeume.baue_dms(heim, sitzung)

    def nach_rueckweg_dms(st0, heim):
        """nach_rueckweg() für einen Baum ohne ~/.config/alpe vor dem Umzug (reines DMS). Dazu erlaubt, wie die Liste
        «Nicht zurückgesetzt» des Rückwegs sie nennt: ~/.config/alpe als Ordner der bleibenden Sicherungen des Umzugs
        (umzug-1.1), die Marke lockstil-* des Sperrpakets unter ~/.local/state/alpe samt ihrem Ordner, und die
        Änderungszeiten der Ordner darüber ausserhalb von …/alpe (Nr. 153 (9)). Alles andere bleibt ein Fehler."""
        erlaubt = {"geändert (Änderungszeit): .config", "geändert (Änderungszeit): .cache",
                   "geändert (Änderungszeit): .local/state"}
        if os.path.isdir(os.path.join(heim, U)):
            erlaubt.add("neu: .config/alpe")
        state = os.path.join(heim, ".local/state/alpe")
        marken = [n for n in (os.listdir(state) if os.path.isdir(state) else []) if n.startswith("lockstil-")]
        if marken and sorted(os.listdir(state)) == sorted(marken):
            erlaubt |= {"neu: .local/state/alpe"} | {"neu: .local/state/alpe/" + n for n in marken}
        return [u for u in nach_rueckweg(st0, heim) if u not in erlaubt]

    def sha(heim, rel):
        p = os.path.join(heim, rel)
        return hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.isfile(p) else None

    DESKTOP_DMS = ".local/share/applications/dev.duxlabs.shell.desktop"
    for sitzung, desktop, w, paketnamen in FAELLE:
        heim, sich = dms_baum(sitzung)
        # K11 der Prüfung zu D3.4: die Desktop-Datei bringt DMS selbst mit («make install PREFIX=~/.local») – nach einem
        # Umzug von DMS nur genannt, nie entfernt (rot auf 6884c3e: dort entfernte Schritt 10 sie wie nach 1.0)
        baeume.datei(heim, DESKTOP_DMS, "[Desktop Entry]\nType=Application\nName=DMS (Testbaum)\nExec=dms run\n")
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        st_desktop = baeume.stand(heim, [DESKTOP_DMS])
        # --- Probelauf mit Schalter: zeigt, ändert nichts (ganzer Baum samt Änderungszeiten) ---------------------------
        pr = lauf(heim, desktop, "--check", "--von-dms", extra=ex(w))
        check(pr.returncode == 0 and baeume.unterschiede(st0, baeume.stand(heim)) == []
              and pr.stdout.startswith("DMS → Alpe 1.1 – Probelauf (ändert nichts)")
              and "Schritt 10 – Aufräumen: offen" in pr.stdout
              and "Pakete von DMS (%s): bleiben installiert" % paketnamen in pr.stdout
              and not any(r in pr.stdout for r in RAT) and "Alpe hat schon eigene Einstellungen" not in pr.stdout,
              "D3.4 (%s): «--check --von-dms» zeigt den Umzug von DMS mit «Pakete von DMS» ohne Rat zum Entfernen und "
              "ändert nichts (ganzer Baum, auch Änderungszeiten)" % sitzung, pr.stdout[-2500:])
        # --- ohne Terminal und mit «n»: nichts geändert ------------------------------------------------------------
        ot = lauf(heim, desktop, "--von-dms", extra=ex(w))
        rc_n, aus_n = lauf_pty(heim, "n", "--von-dms", extra=ex(w), desktop=desktop)
        check(ot.returncode == 2 and "nur an einem Terminal" in ot.stdout and rc_n == 1
              and "Die Einstellungen von DMS übernehmen?" in aus_n and "Nichts übernommen, nichts geändert." in aus_n
              and baeume.unterschiede(st0, baeume.stand(heim)) == [],
              "D3.4 (%s): «alpe umzug --von-dms» ohne Terminal 2, am Terminal mit «n» 1 – nichts geändert, kein Protokoll"
              % sitzung, (ot.returncode, ot.stdout[-400:], rc_n, aus_n[-600:]))
        # --- mit «j»: der volle Umzug ------------------------------------------------------------------------------
        rc_j, aus_j = lauf_pty(heim, "j", "--von-dms", extra=ex(w), desktop=desktop)
        p = juengstes(heim)
        check(rc_j == 0 and p.get("quelle") == "dms" and p.get("status") == "fertig"
              and sha(heim, ".config/alpe/settings.json") == sha(heim, ".config/dms/settings.json") is not None
              and "Pakete von DMS (%s): bleiben installiert" % paketnamen in aus_j and not any(r in aus_j for r in RAT)
              and "Zurück zu DMS: «alpe umzug --zurueck»" in aus_j and "Pakete von Alpe 1.0" not in aus_j
              # T12 der Prüfung zu D3.5: «1.0» nur noch dort, wo es «nicht zu Alpe 1.0» heisst
              and not [z for z in aus_j.splitlines() if "1.0" in z and "nicht zu Alpe 1.0" not in z]
              and baeume.stand(heim, sich) == st_sich and not alle_reste(heim) and not dateien_reste(heim),
              "D3.4 (%s): mit «j» der volle Umzug – Protokoll «quelle: dms», Einstellungen übernommen, Pakete von DMS ohne "
              "Rat, «Zurück zu DMS»; die Sicherungen unverändert (sha256, Inode, Zeit), keine Temp-Reste" % sitzung,
              (rc_j, p.get("quelle"), p.get("status"), aus_j[-2500:]))
        check(baeume.stand(heim, [DESKTOP_DMS]) == st_desktop
              and "~/%s – " % DESKTOP_DMS in pr.stdout and "bleibt (Umzug von DMS" in pr.stdout
              and "bleibt (Umzug von DMS" in aus_j and "entfernt (liegt im Archiv): ~/" + DESKTOP_DMS not in aus_j,
              "K11 (%s): Schritt 10 nennt nach einem Umzug von DMS dessen Desktop-Datei nur und lässt sie unverändert"
              % sitzung, (pr.stdout[-1500:], aus_j[-1500:]))
        of = lauf(heim, desktop, "--offen", extra=ex(w))
        check(of.returncode == 1 and of.stdout.strip() == "",
              "D3.4 (%s): nach dem fertigen Umzug von DMS steht kein Umzug an (--offen 1)" % sitzung, of.stdout)
        # --- «alpe umzug aufraeumen»: die Quellen von DMS bleiben -----------------------------------------------------
        st_vor_auf = baeume.stand(heim, [".config/dms", ".local/state/dms", ".cache/dms"]
                                  + ([".config/hypr/dms", ".config/hypr/hyprland.lua"] if sitzung == "hyprland" else []))
        ac = lauf(heim, desktop, "aufraeumen", "--check", extra=ex(w))
        rc_a, aus_a = lauf_pty(heim, "j", "aufraeumen", extra=ex(w), desktop=desktop)
        st_nach_auf = baeume.stand(heim, [".config/dms", ".local/state/dms", ".cache/dms"]
                                   + ([".config/hypr/dms", ".config/hypr/hyprland.lua"] if sitzung == "hyprland" else []))
        check(ac.returncode == 0 and "Umzug von DMS: die Ordner von DMS" in ac.stdout and rc_a == 0
              and baeume.unterschiede(st_vor_auf, st_nach_auf) == []
              # T16 der Prüfung zu D3.5N: auch «aufraeumen» rät nach einem Umzug von DMS nicht zum Entfernen der Pakete
              and "Pakete von DMS" in ac.stdout and not any(r in ac.stdout + aus_a for r in RAT)
              and "Pakete von 1.0" not in ac.stdout + aus_a,
              "D3.4 (%s): «alpe umzug aufraeumen» lässt nach einem Umzug von DMS dessen Ordner (und unter Hyprland "
              "hypr/dms/*.lua) unverändert und nennt sie" % sitzung,
              (ac.stdout[-1500:], rc_a, aus_a[-1500:], baeume.unterschiede(st_vor_auf, st_nach_auf)))
        # --- Rückweg wie bei 1.0 -----------------------------------------------------------------------------------
        zc = lauf(heim, desktop, "--zurueck", "--check", extra=ex(w))
        zr = lauf(heim, desktop, "--zurueck", extra=ex(w))
        # Teil 3.1 des Nachtlaufs vom 10.12.2026: nach einem Umzug von DMS sagen Probelauf, Umzug, «aufraeumen» und Rückweg
        # (samt Liste «Nicht zurückgesetzt» und den Hyprland-Zeilen) «DMS», nicht «1.0» – geprüft wird die ganze Ausgabe;
        # erlaubt ist «1.0» nur in «nicht zu Alpe 1.0» (rot vor 3.1)
        mit_10 = [(name_t, z) for name_t, text_t in (("--check --von-dms", pr.stdout), ("--von-dms", aus_j),
                                                     ("aufraeumen --check", ac.stdout), ("aufraeumen", aus_a),
                                                     ("--zurueck --check", zc.stdout), ("--zurueck", zr.stdout))
                  for z in text_t.splitlines() if "1.0" in z and "nicht zu Alpe 1.0" not in z]
        check(zc.returncode == 0 and mit_10 == [],
              "3.1 (%s): nach einem Umzug von DMS nennt keine Ausgabe (Probelauf, Umzug, aufraeumen, Rückweg samt Probelauf) "
              "«1.0» statt «DMS»" % sitzung, mit_10[:40])
        check(zr.returncode == 0 and nach_rueckweg_dms(st0, heim) == [] and baeume.stand(heim, sich) == st_sich,
              "D3.4 (%s): der Rückweg nach «--von-dms» und «aufraeumen» stellt den Baum wie vorher her (bis auf die "
              "eigenen Dateien des Umzugs), Sicherungen unverändert" % sitzung,
              (zr.stdout[-1500:], nach_rueckweg_dms(st0, heim)))
        # --- danach wieder «DMS erkannt»: kein Umzug ohne Schalter, --nur-dateien übernimmt nichts (T3 (a)) --------------
        st_z = baeume.stand(heim)
        ck = lauf(heim, desktop, "--check", extra=ex(w))
        nd = lauf(heim, desktop, "--nur-dateien", extra=ex(w))
        check(ck.returncode == 1 and "DMS erkannt" in ck.stdout and nd.returncode == 0
              and "Alpe startet mit Werkseinstellungen" in nd.stdout and "DMS erkannt" in nd.stdout
              and not os.path.lexists(os.path.join(heim, ".config/alpe/settings.json"))
              and baeume.unterschiede(st_z, baeume.stand(heim)) == [],
              "D3.4, T3 (a) (%s): nach dem Rückweg wieder «DMS erkannt» – «--check» ohne Schalter 1, «--nur-dateien» "
              "übernimmt nichts (sonst übernähme «alpe start» die Einstellungen von DMS ohne Rückfrage)" % sitzung,
              (ck.stdout[-600:], nd.stdout[-600:]))

    # --- Auflage K-d der Prüfung zu Teil 3: Hyprland mit DMS über eine Startzeile, ohne eingeschaltete Unit – auch die
    # Meldung des Schritts «Dienste» sagt «DMS», nicht «1.0» (Umzug und Rückweg samt Probeläufen)
    heim_d, _s_d = dms_baum("hyprland", "alpe-test-umzug-vondms-start-")
    os.remove(os.path.join(heim_d, ".config/systemd/user/hyprland-session.target.wants/dms.service"))
    baeume.datei(heim_d, ".config/hypr/hyprland.lua", open(os.path.join(heim_d, ".config/hypr/hyprland.lua"),
                                                           encoding="utf-8").read() + 'hl.exec_cmd("dms run")\n')
    pr_d = lauf(heim_d, "Hyprland", "--check", "--von-dms", extra=ex(w_fed))
    rc_d, aus_d = lauf_pty(heim_d, "j", "--von-dms", extra=ex(w_fed), desktop="Hyprland")
    zc_d = lauf(heim_d, "Hyprland", "--zurueck", "--check", extra=ex(w_fed))
    zr_d = lauf(heim_d, "Hyprland", "--zurueck", extra=ex(w_fed))
    mit_10_d = [(n_t, z) for n_t, t_t in (("--check --von-dms", pr_d.stdout), ("--von-dms", aus_d),
                                          ("--zurueck --check", zc_d.stdout), ("--zurueck", zr_d.stdout))
                for z in t_t.splitlines() if "1.0" in z and "nicht zu Alpe 1.0" not in z]
    check(rc_d == 0 and zr_d.returncode == 0 and mit_10_d == [] and "Keine Unit von DMS war eingeschaltet" in pr_d.stdout,
          "K-d: Hyprland mit DMS über eine Startzeile ohne eingeschaltete Unit – Probelauf, Umzug und Rückweg nennen «DMS», "
          "nirgends «1.0» (rot vor K-d: «Keine Unit von 1.0 war eingeschaltet»)",
          (rc_d, zr_d.returncode, mit_10_d[:10], pr_d.stdout[-800:]))

    # --- Auflage K-g der Prüfung zu adf9c6c: nur die eigenen Wendungen werden zu «DMS» – ein Pfad bzw. eine Zeile des
    # Nutzers mit «1.0» in einem Hinweis des Schritts «Hyprland» bleibt unverändert (rot vor K-g: «…scale DMS»)
    # direkt am Werkzeug (g.werkzeug, im Gerüst geladen): ein solcher Hinweis entsteht in den Testbäumen nur auf Umwegen
    nutzer_g = ("Pfad zu «dms» in einer Lua-Verkettung – Befehl bleibt, von Hand anpassen: "
                'hl.exec_cmd(os.getenv("HOME") .. "/.local/bin/dms ipc call scale 1.0")')
    eigen_g = "Start der Shell von 1.0 → «alpe start» (1.0 startete ohne systemd)"
    qt = getattr(g.werkzeug, "_quelle_text", None)
    ergebnis_g = (qt(nutzer_g, {"quelle": "dms"}), qt(eigen_g, {"quelle": "dms"}), qt(eigen_g, {})) if qt else None
    check(ergebnis_g == (nutzer_g, "Start der Shell von DMS → «alpe start» (DMS startete ohne systemd)", eigen_g),
          "K-g: nach einem Umzug von DMS werden nur die eigenen Wendungen der Hinweise zu «DMS» – eine Zeile des Nutzers mit "
          "«1.0» bleibt unverändert; ohne «quelle: dms» bleibt alles", ergebnis_g)
    # Nachtlauf vom 11.12.2026, Teil 5 (H-c): dasselbe über die Ausgabe – ein Baum mit reinem DMS unter Hyprland, in
    # hypr/dms/binds-user.lua eine Bindung mit einem Pfad zu «dms» in einer Lua-Verkettung und «1.0» darin; der Probelauf von
    # --von-dms nennt sie als Hinweis und zeigt die Zeile unverändert (kein «scale DMS»)
    heim_h, _s_h = dms_baum("hyprland", "alpe-test-umzug-vondms-hc-")
    zeile_h = 'hl.bind("SUPER + F12", hl.dsp.exec_cmd(os.getenv("HOME") .. "/.local/bin/dms ipc call scale 1.0"))'
    baeume.datei(heim_h, ".config/hypr/dms/binds-user.lua", (lies(heim_h, ".config/hypr/dms/binds-user.lua") or "") + zeile_h + "\n")
    pr_h = lauf(heim_h, "Hyprland", "--check", "--von-dms", extra=ex(w_fed))
    hinweise_h = [z for z in pr_h.stdout.splitlines() if "Lua-Verkettung" in z]
    check(pr_h.returncode == 0 and hinweise_h and all(zeile_h in z for z in hinweise_h)
          and not any("scale DMS" in z for z in pr_h.stdout.splitlines()),
          "H-c: Probelauf von --von-dms – der Hinweis zur Lua-Verkettung zeigt die Zeile des Nutzers samt «1.0» unverändert "
          "(kein «scale DMS»)", (pr_h.returncode, hinweise_h, pr_h.stdout[-800:]))

    # --- Nachtlauf vom 11.12.2026, Teil 5: «1.0»-Texte in Zweigen, die die übrigen Bäume nicht erreichen – nach einem Umzug
    # von DMS heisst die Quelle «DMS»: (a) Hyprland, eine eigene Fassung unter hypr/alpe/ wird ersetzt («die Fassung von DMS
    # gewinnt»); (b) Hyprland, eine nach dem Umzug geänderte Fensterregel kommt im Rückweg zurück («Regeln … zurück für DMS»);
    # (c) KDE, ein eigenes Befehlskürzel mit «dms ipc» kommt im Rückweg zurück («Befehle zurück auf DMS»). Dazu: in keiner
    # Ausgabe dieser Läufe eine Zeile mit «1.0» (Zeilen des Nutzers enthalten hier keines)
    heim_t, _s_t = dms_baum("hyprland", "alpe-test-umzug-vondms-texte-h-")
    baeume.datei(heim_t, ".config/hypr/alpe/binds-user.lua", "-- eigene Fassung (Testbaum)\n")
    baeume.datei(heim_t, ".config/hypr/dms/windowrules.lua",
                 "-- DMS-RULE: id=dms_rule_1, name=Rechner\nhl.window_rule({ match = { class = \"rechner\" }, float = true })\n")
    rc_th, aus_th = lauf_pty(heim_t, "j", "--von-dms", extra=ex(w_fed), desktop="Hyprland")
    baeume.datei(heim_t, ".config/hypr/alpe/windowrules.lua",
                 (lies(heim_t, ".config/hypr/alpe/windowrules.lua") or "")
                 + "\n-- ALPE-RULE: id=alpe_rule_2, name=Notizen\nhl.window_rule({ match = { class = \"notizen\" }, float = true })\n")
    zr_th = lauf(heim_t, "Hyprland", "--zurueck", extra=ex(w_fed))
    check(rc_th == 0 and "binds-user.lua: die Fassung von DMS gewinnt" in aus_th and "Fassung von 1.0" not in aus_th,
          "«1.0»-Texte (a): Umzug von DMS unter Hyprland, eigene Fassung unter hypr/alpe/ – «die Fassung von DMS gewinnt»",
          (rc_th, aus_th[-800:]))
    check(zr_th.returncode == 0 and "Regeln im aktuellen Stand zurück für DMS" in zr_th.stdout
          and "zurück für 1.0" not in zr_th.stdout,
          "«1.0»-Texte (b): Rückweg nach einem Umzug von DMS, geänderte Fensterregel – «Regeln im aktuellen Stand zurück für "
          "DMS»", (zr_th.returncode, zr_th.stdout[-800:]))
    heim_tk, _s_tk = dms_baum("kde", "alpe-test-umzug-vondms-texte-k-")
    baeume.datei(heim_tk, ".local/share/applications/net.local.dms-probe.desktop",
                 "[Desktop Entry]\nType=Application\nName=Starter\nExec=dms ipc call spotlight toggle\nNoDisplay=true\n")
    rc_tk, aus_tk = lauf_pty(heim_tk, "j", "--von-dms", extra=ex(w_arch), desktop="KDE")
    zr_tk = lauf(heim_tk, "KDE", "--zurueck", extra=ex(w_arch))
    check(rc_tk == 0 and zr_tk.returncode == 0 and "net.local.dms-probe.desktop: Befehle zurück auf DMS" in zr_tk.stdout
          and "zurück auf 1.0" not in zr_tk.stdout,
          "«1.0»-Texte (c): Rückweg nach einem Umzug von DMS unter KDE, eigenes Befehlskürzel – «Befehle zurück auf DMS»",
          (rc_tk, zr_tk.returncode, zr_tk.stdout[-800:]))
    mit_10_t = [(n_t, z) for n_t, t_t in (("Hyprland --von-dms", aus_th), ("Hyprland --zurueck", zr_th.stdout),
                                          ("KDE --von-dms", aus_tk), ("KDE --zurueck", zr_tk.stdout))
                for z in t_t.splitlines() if "1.0" in z and "nicht zu Alpe 1.0" not in z]
    check(mit_10_t == [], "«1.0»-Texte: in keiner Ausgabe dieser vier Läufe eine Zeile mit «1.0»", mit_10_t[:10])

    # --- T3 (b): Alpe hat schon eigene Einstellungen – sie bleiben, Kollision im Protokoll ------------------------------
    heim, _s = dms_baum("kde", "alpe-test-umzug-vondms-eigen-")
    baeume.datei(heim, ".config/alpe/settings.json", '{"currentThemeName": "alpe"}\n')
    vorher_eigen = sha(heim, ".config/alpe/settings.json")
    pr = lauf(heim, "KDE", "--check", "--von-dms", extra=ex(w_arch))
    rc_j, aus_j = lauf_pty(heim, "j", "--von-dms", extra=ex(w_arch), desktop="KDE")
    koll = [k.get("ziel") for k in juengstes(heim).get("schritte", {}).get("dateien", {}).get("kollisionen", [])]
    check(pr.returncode == 0 and "Alpe hat schon eigene Einstellungen" in pr.stdout and rc_j == 0
          and "Alpe hat schon eigene Einstellungen" in aus_j and sha(heim, ".config/alpe/settings.json") == vorher_eigen
          and ".config/alpe/settings.json" in koll,
          "D3.4, T3 (b): eine eigene ~/.config/alpe/settings.json bleibt beim Umzug von DMS (im Probelauf und vor der "
          "Rückfrage genannt, im Protokoll als Kollision)", (pr.stdout[-800:], aus_j[-800:], koll))

    # --- Plan 0.8 Nr. 158 (4) (bis dahin T13 der Prüfung zu D3.5, Option (a)): eigene Drop-ins an dms.service bleiben beim
    # Umzug von DMS stehen – byte-, inode- und zeitgleich nach Probelauf, Umzug und Rückweg; übernommen wird nur
    # QT_QPA_PLATFORMTHEME=kde nach alpe.service.d/kde.conf (wie bei 1.0), jede andere Zeile genannt (rot vor Nr. 158 (4):
    # dort ins Archiv und entfernt)
    DROPIN_DMS = ".config/systemd/user/dms.service.d"
    KDE_CONF = ".config/systemd/user/alpe.service.d/kde.conf"

    def dropin_baum(praefix):
        h, s = dms_baum("kde", praefix)
        baeume.datei(h, DROPIN_DMS + "/override.conf", "[Service]\nEnvironment=QT_SCALE_FACTOR=1.25\n")
        baeume.datei(h, DROPIN_DMS + "/qt.conf", "[Service]\nEnvironment=QT_QPA_PLATFORMTHEME=kde\n")
        return h, s
    heim_o, sich_o = dropin_baum("alpe-test-umzug-vondms-dropin-")
    st0_o, st_d, st_s = baeume.stand(heim_o), baeume.stand(heim_o, [DROPIN_DMS]), baeume.stand(heim_o, sich_o)
    po = lauf(heim_o, "KDE", "--check", "--von-dms", extra=ex(w_arch))
    probe_ok = (po.returncode == 0 and baeume.unterschiede(st0_o, baeume.stand(heim_o)) == []
                and "Drop-in ~/%s/override.conf: bleibt stehen" % DROPIN_DMS in po.stdout
                and "nicht übernommen (nur genannt): Environment=QT_SCALE_FACTOR=1.25" in po.stdout
                and "übernommen in kde.conf: Environment=QT_QPA_PLATFORMTHEME=kde" in po.stdout
                and "ins Archiv, dann entfernt" not in po.stdout)
    rc_o, aus_o = lauf_pty(heim_o, "j", "--von-dms", extra=ex(w_arch), desktop="KDE")
    plan_o = juengstes(heim_o).get("schritte", {}).get("dienste", {}).get("plan", {})
    kde_conf = os.path.join(heim_o, KDE_CONF)
    hin_ok = (rc_o == 0 and baeume.unterschiede(st_d, baeume.stand(heim_o, [DROPIN_DMS])) == []
              and os.path.isfile(kde_conf) and "QT_QPA_PLATFORMTHEME=kde" in open(kde_conf, encoding="utf-8").read()
              and "QT_SCALE_FACTOR" not in open(kde_conf, encoding="utf-8").read()
              and "nicht übernommen (nur genannt): Environment=QT_SCALE_FACTOR=1.25" in aus_o
              and len(plan_o.get("dropins", [])) == 2 and all(d.get("bleibt") for d in plan_o.get("dropins", []))
              and "bleibt stehen (gehört zu DMS)" in aus_o)
    zo = lauf(heim_o, "KDE", "--zurueck", extra=ex(w_arch))
    rueck_ok = (zo.returncode == 0 and baeume.unterschiede(st_d, baeume.stand(heim_o, [DROPIN_DMS])) == []
                and not os.path.lexists(kde_conf) and baeume.stand(heim_o, sich_o) == st_s)
    check(probe_ok and hin_ok and rueck_ok,
          "Nr. 158 (4): eigene Drop-ins an dms.service bleiben beim Umzug von DMS stehen (Probelauf: genannt, ganzer Baum "
          "unverändert; Umzug: byte-, inode- und zeitgleich, nur QT_QPA_PLATFORMTHEME=kde in kde.conf übernommen, die "
          "übrige Zeile genannt; Rückweg: Drop-ins unverändert, kde.conf weg; Sicherungen unverändert)",
          (probe_ok, hin_ok, rueck_ok, po.stdout[-1200:], aus_o[-800:], zo.stdout[-600:], plan_o.get("dropins")))

    # --- K12 der Prüfung zu D3.4: nur Pakete von DMS, keine Einstellungen – «art» dms, der Probelauf mit Schalter zeigt einen
    # Umzug von DMS ohne Dateien und ändert nichts; ohne Schalter Hinweis wie bei Spuren (Verhalten festgehalten, Plan 7.11)
    heim_p = baeume.neues_heim("alpe-test-umzug-vondms-paket-")
    g.heime.append(heim_p)
    st_p = baeume.stand(heim_p)
    pp = lauf(heim_p, "KDE", "--check", "--von-dms", extra=ex(w_arch))
    po = lauf(heim_p, "KDE", "--check", extra=ex(w_arch))
    check(pp.returncode == 0 and pp.stdout.startswith("DMS → Alpe 1.1 – Probelauf") and "0 Dateien aus" in pp.stdout
          and "Pakete von DMS (dux-shell): bleiben installiert" in pp.stdout and po.returncode == 1
          and "DMS erkannt" in po.stdout and baeume.unterschiede(st_p, baeume.stand(heim_p)) == [],
          "K12: nur das Paket von DMS (keine Einstellungen) – «--check --von-dms» zeigt einen Umzug ohne Dateien (0), "
          "ohne Schalter «DMS erkannt» (1); nichts geändert", (pp.stdout[-1500:], po.stdout[-400:]))

    # --- «--von-dms» ohne «DMS erkannt» und in falscher Verbindung -----------------------------------------------------
    heim10, _s10 = baum("kde")
    st10 = baeume.stand(heim10)
    v10 = lauf(heim10, "KDE", "--check", "--von-dms")
    rc10, aus10 = lauf_pty(heim10, "j", "--von-dms")
    leer = baeume.neues_heim("alpe-test-umzug-vondms-leer-")
    g.heime.append(leer)
    vl = lauf(leer, "KDE", "--von-dms")
    vz = lauf(heim10, "KDE", "--zurueck", "--von-dms")
    check(v10.returncode == 1 and "Alpe 1.0 erkannt" in v10.stdout and rc10 == 1 and "Alpe 1.0 erkannt" in aus10
          and baeume.unterschiede(st10, baeume.stand(heim10)) == [] and vl.returncode == 0
          and "Keine Einstellungen von DMS" in vl.stdout and vz.returncode == 2 and "--von-dms lässt sich nur" in vz.stdout,
          "D3.4: «--von-dms» auf einem Baum von 1.0 1 (nichts geändert), ohne Spuren 0, mit --zurueck 2",
          (v10.stdout[-400:], aus10[-400:], vl.stdout[-300:], vz.stdout[-300:]))

    # --- Punkt 2.2: Abbruch an jeder Stelle des Umzugs von DMS (Hyprland mit «dms setup»): fortgesetzt bzw. zurück ------
    stellen = 0
    fehler = []
    for n in range(1, 600):
        heim, sich = dms_baum("hyprland", "alpe-test-umzug-vondms-ab-")
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        rc_ab, aus_ab = lauf_pty(heim, "j", "--von-dms", extra=dict(ex(w_fed), ALPE_UMZUG_ABBRUCH=str(n)),
                                 desktop="Hyprland")
        if rc_ab == 0:
            break
        stellen += 1
        heim2, sich2 = dms_baum("hyprland", "alpe-test-umzug-vondms-ab-")
        st02, st_sich2 = baeume.stand(heim2), baeume.stand(heim2, sich2)
        rc_ab2, _a2 = lauf_pty(heim2, "j", "--von-dms", extra=dict(ex(w_fed), ALPE_UMZUG_ABBRUCH=str(n)),
                               desktop="Hyprland")
        rc_f, aus_f = lauf_pty(heim, "j", "--von-dms", extra=ex(w_fed), desktop="Hyprland")
        p = juengstes(heim)
        zr = lauf(heim2, "Hyprland", "--zurueck", extra=ex(w_fed))
        # ein Abbruch vor dem ersten Umbenennen von protokoll.json hinterlässt keinen Umzug: nichts zurückzunehmen (1);
        # liegen bleibt dann nur die eigene Temp-Datei des Protokolls unter umzug-1.1/ (der nächste Umzug entfernt sie mit
        # reste_entfernen – im Zweig «fortgesetzt» oben geprüft)
        kein = zr.returncode == 1 and "Kein Umzug zum Zurücknehmen" in zr.stdout
        reste2 = alle_reste(heim2)
        zr_ok = zr.returncode == 0 or kein
        reste2_ok = not reste2 or (kein and all(r.startswith(U + "/protokoll.json.") for r in reste2))
        if not (rc_ab == 99 and rc_ab2 == 99 and rc_f == 0 and p.get("quelle") == "dms" and p.get("status") == "fertig"
                and not alle_reste(heim) and not dateien_reste(heim) and baeume.stand(heim, sich) == st_sich
                and zr_ok and nach_rueckweg_dms(st02, heim2) == [] and baeume.stand(heim2, sich2) == st_sich2
                and reste2_ok and not dateien_reste(heim2)):
            fehler.append((n, rc_ab, rc_ab2, rc_f, p.get("quelle"), p.get("status"), zr.returncode,
                           nach_rueckweg_dms(st02, heim2)[:5], aus_ab[-300:], aus_f[-300:], zr.stdout[-300:]))
        shutil.rmtree(heim, ignore_errors=True)
        shutil.rmtree(heim2, ignore_errors=True)
    check(stellen >= 20 and fehler == [],
          "D3.4, Punkt 2.2: Abbruch an jeder der %d Stellen des Umzugs von DMS (Hyprland) – fortgesetzt fertig mit «quelle: "
          "dms», bzw. zurückgenommen wie vorher; keine Temp-Reste, Sicherungen unverändert" % stellen, fehler[:3])

    # --- Nr. 158 (4), Punkt 2.2: Abbruch an jeder Stelle des Umzugs von DMS unter KDE mit Drop-ins an dms.service –
    # fortgesetzt bzw. zurückgenommen; die Drop-ins bleiben in jedem Fall byte-, inode- und zeitgleich
    stellen_k = 0
    fehler_k = []
    for n in range(1, 600):
        heim, sich = dropin_baum("alpe-test-umzug-vondms-abk-")
        st_s, st_d = baeume.stand(heim, sich), baeume.stand(heim, [DROPIN_DMS])
        rc_ab, aus_ab = lauf_pty(heim, "j", "--von-dms", extra=dict(ex(w_arch), ALPE_UMZUG_ABBRUCH=str(n)), desktop="KDE")
        if rc_ab == 0:
            break
        stellen_k += 1
        heim2, sich2 = dropin_baum("alpe-test-umzug-vondms-abk-")
        st02, st_s2, st_d2 = baeume.stand(heim2), baeume.stand(heim2, sich2), baeume.stand(heim2, [DROPIN_DMS])
        rc_ab2, _a2 = lauf_pty(heim2, "j", "--von-dms", extra=dict(ex(w_arch), ALPE_UMZUG_ABBRUCH=str(n)), desktop="KDE")
        rc_f, aus_f = lauf_pty(heim, "j", "--von-dms", extra=ex(w_arch), desktop="KDE")
        p = juengstes(heim)
        zr = lauf(heim2, "KDE", "--zurueck", extra=ex(w_arch))
        kein = zr.returncode == 1 and "Kein Umzug zum Zurücknehmen" in zr.stdout
        reste2 = alle_reste(heim2)
        if not (rc_ab == 99 and rc_ab2 == 99 and rc_f == 0 and p.get("status") == "fertig" and p.get("quelle") == "dms"
                and not dateien_reste(heim) and not dateien_reste(heim2)
                and baeume.unterschiede(st_d, baeume.stand(heim, [DROPIN_DMS])) == []
                and baeume.unterschiede(st_d2, baeume.stand(heim2, [DROPIN_DMS])) == []
                and baeume.stand(heim, sich) == st_s and baeume.stand(heim2, sich2) == st_s2
                and not alle_reste(heim) and (zr.returncode == 0 or kein)
                and nach_rueckweg_dms(st02, heim2) == []
                and (not reste2 or (kein and all(r.startswith(U + "/protokoll.json.") for r in reste2)))):
            fehler_k.append((n, rc_ab, rc_ab2, rc_f, p.get("status"), zr.returncode,
                             baeume.unterschiede(st_d, baeume.stand(heim, [DROPIN_DMS]))[:3],
                             nach_rueckweg_dms(st02, heim2)[:5], aus_ab[-300:], zr.stdout[-300:]))
        shutil.rmtree(heim, ignore_errors=True)
        shutil.rmtree(heim2, ignore_errors=True)
    check(stellen_k >= 20 and fehler_k == [],
          "Nr. 158 (4), Punkt 2.2: Abbruch an jeder der %d Stellen des Umzugs von DMS unter KDE mit Drop-ins – fortgesetzt "
          "fertig bzw. zurückgenommen wie vorher; die Drop-ins byte-, inode- und zeitgleich, Sicherungen unverändert"
          % stellen_k, fehler_k[:3])
    g.keine_falle(__file__)
finally:
    g.aufraeumen()

g.schluss()
