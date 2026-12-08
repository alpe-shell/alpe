#!/usr/bin/env python3
"""Alpe: Merkmale von Alpe 1.0 und reines DMS (Plan 7.11, 0.8 Nr. 157 (6); Nachtlauf vom 09.12.2026, Teil 3, Stück D3.1).
Teil von tests/test_umzug_*.py (Gerüst und gemeinsame Helfer in tests/umzug_gemeinsam.py).

    bash tools/test.sh                      (gibt dem Test ein eigenes Temp-HOME und eine eigene Temp-Wurzel)
    env HOME="$(mktemp -d)" python3 tests/test_umzug_merkmale.py

Geprüft wird die eine Liste MERKMALE_10 in tools/umzug.py (über «--auskunft merkmale» und befund()) gegen ihre Kopie in
get.sh (Zeile «Merkmale von Alpe 1.0: …» im Probelauf) – je Testbaum: die zwei Bäume von 1.0, reines DMS (KDE und Hyprland),
je Merkmal ein Baum mit genau diesem Merkmal, Gegenfälle (Plugin mit fremder ID, Verweis auf ein anderes Ziel, leeres HOME).
befund() bekommt «spuren», «merkmale» und «art» («1.0», «dms», «»); «erkannt» behält in diesem Stück seine Bedeutung.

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
    import json  # noqa: E402
    import subprocess  # noqa: E402

    GET = os.path.join(REPO, "get.sh")

    # Paketwurzeln: Arch mit bzw. ohne das Paket von DMS (dux-shell), Fedora (Pakete fragt get.sh dort über rpm)
    def paketwurzel(name, os_release, pakete=()):
        w = os.path.join(g.tmp, name)
        baeume.datei(w, "etc/os-release", os_release)
        os.makedirs(os.path.join(w, "var/lib/pacman/local"), exist_ok=True)
        os.makedirs(os.path.join(w, "usr/bin"), exist_ok=True)
        for p in pakete:
            baeume.datei(w, "var/lib/pacman/local/%s-1.0-1/desc" % p, "%%NAME%%\n%s\n\n%%VERSION%%\n1.0-1\n" % p)
        return w
    ARCH = 'NAME="CachyOS Linux"\nPRETTY_NAME="CachyOS Linux"\nID=cachyos\nID_LIKE=arch\n'
    # alpe-namen-ausnahme: umzug-ende – Paket von DMS unter Arch (PAKETE_10)
    w_arch_dms = paketwurzel("wurzel-arch-dms", ARCH, ("dux-shell",))
    # alpe-namen-ausnahme: umzug-ende
    w_arch = paketwurzel("wurzel-arch-leer", ARCH)

    def auskunft(heim, desktop="Hyprland"):
        r = lauf(heim, desktop, "--auskunft", "merkmale")
        return r.returncode, [z for z in r.stdout.splitlines() if z.strip()]

    def befund(heim, w=None, desktop="Hyprland"):
        code = ("u.WURZEL = %r\n" % w if w else "") + \
            "b = u.befund()\nprint(json.dumps({k: b[k] for k in ('art', 'merkmale', 'spuren', 'erkannt')}))\n"
        r = werkzeug_umzug(heim, desktop, code)
        try:
            return json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            return {"fehler": (r.stdout + r.stderr)[-400:]}

    def getsh_merkmale(heim, w, desktop="Hyprland", cwd=None):
        """get.sh --check im Temp-HOME HEIM mit Paketwurzel W (Arbeitsordner CWD, sonst HEIM); die Merkmale aus der Zeile
        «Merkmale von Alpe 1.0: …» (None, wenn die Zeile fehlt) und der Rückgabewert."""
        baeume.heim_pruefen(heim, "Lauf von get.sh")
        zusatz = dict(g.attrappen)
        zusatz.update({"ALPE_GET_WURZEL": w, "ALPE_GET_NUR_TEMP": "1", "TMPDIR": baeume.TEMP,
                       "ALPE_TTY": os.path.join(g.tmp, "kein-terminal")})
        env = baeume.umgebung(heim, desktop, pfad_vorne=[g.fallen], extra=zusatz)
        p = subprocess.run(["bash", GET, "--check"], capture_output=True, text=True, timeout=120, env=env,
                           stdin=subprocess.DEVNULL, cwd=cwd or heim)
        zeile = [z.strip() for z in p.stdout.splitlines() if z.strip().startswith("Merkmale von Alpe 1.0: ")]
        if not zeile:
            return p.returncode, None, (p.stdout + p.stderr)[-600:]
        wert = zeile[0][len("Merkmale von Alpe 1.0: "):]
        return p.returncode, ([] if wert == "keine" else wert.split(", ")), ""

    vergleich = []                 # (Baum, Liste get.sh, Liste Umzug) für jeden Baum, in dem beide nicht übereinstimmen
    verglichen = []                # K1 der Prüfung zu D3.1: die Namen aller verglichenen Bäume

    def vergleiche(name, heim, w=w_arch_dms, desktop="Hyprland", ohne_spuren=False):
        """OHNE_SPUREN (Plan 0.8 Nr. 158 (7)): im Baum keine Spur von DMS – get.sh zeigt die Zeile dann nicht (None), und
        der Umzug nennt kein Merkmal; sonst muss die Zeile da sein und dieselben Merkmale nennen."""
        verglichen.append(name)
        rc_a, liste_u = auskunft(heim, desktop)
        rc_g, liste_g, rest = getsh_merkmale(heim, w, desktop)
        if ohne_spuren:
            if liste_g is not None or liste_u != [] or rc_g != 0 or rc_a != 1:
                vergleich.append((name, "ohne Spuren: keine Zeile erwartet", rc_g, liste_g, rc_a, liste_u, rest))
        elif liste_g is None or sorted(liste_g) != sorted(liste_u) or rc_g != 0 or rc_a != (0 if liste_u else 1):
            vergleich.append((name, rc_g, liste_g, rc_a, liste_u, rest))
        return liste_u

    # --- die zwei Bäume von 1.0 -------------------------------------------------------------------------------------
    for art_b, desktop in (("kde", "KDE"), ("hyprland", "Hyprland")):
        heim, _sich = baum(art_b)
        liste = vergleiche("1.0 %s" % art_b, heim, desktop=desktop)
        b = befund(heim, w_arch_dms, desktop)
        erwartet = {"~/" + baeume.MERKMALE[n] for n in ("dropin-name", "marke-kopfleiste", "marke-titelleisten",
                                                         "verweis-bin", "plugin-alpeMeteoSwiss", "repo-alpe",
                                                         "repo-dux-shell")}
        erwartet |= {"~/.config/dms/plugins/alpeRadar", "~/.config/dms/plugins/alpeSport",
                     "~/.config/dms/plugins/sport-kopie"}
        if art_b == "hyprland":
            erwartet |= {"~/" + baeume.MERKMALE["dropin-bootstrap"], "~/" + baeume.MERKMALE["hypr-alpe-conf"]}
        else:                                     # der KDE-Baum hat den eigenen Bau von tools/backend.sh (PC)
            erwartet |= {"~/" + baeume.MERKMALE["dropin-backend"]}
        check(set(liste) == erwartet and b.get("art") == "1.0" and b.get("erkannt") is True and b.get("spuren"),
              "D3.1 (%s): der Baum von 1.0 hat alle seine Merkmale (%d) und heisst «1.0»; erkannt bleibt wahr"
              % (art_b, len(erwartet)), "%s\n%s" % (sorted(set(liste) ^ erwartet), b))

    # --- reines DMS (Arch mit Paket dux-shell, KDE und Hyprland) --------------------------------------------------------
    for sitzung, desktop in (("kde", "KDE"), ("hyprland", "Hyprland")):
        heim = baeume.neues_heim("alpe-test-umzug-dms-%s-" % sitzung)
        g.heime.append(heim)
        baeume.baue_dms(heim, sitzung)
        liste = vergleiche("DMS %s" % sitzung, heim, desktop=desktop)
        b = befund(heim, w_arch_dms, desktop)
        check(liste == [] and b.get("art") == "dms" and b.get("merkmale") == [] and b.get("spuren")
              and b.get("erkannt") is False,
              "D3.1, D3.3 (reines DMS, %s): kein Merkmal von 1.0, «art» dms; «erkannt» heisst seit D3.3 «Alpe 1.0» und "
              "ist falsch" % sitzung, b)
        # D3.3: Probelauf und Umzug sagen «DMS erkannt» (Rückgabewert 1) und ändern nichts; «--nur-dateien» (aus
        # «alpe start») übernimmt nichts und endet mit 0 – Alpe startet mit Werkseinstellungen (rot auf dem Stand vom
        # 08.12.: dort zog der Umzug die Einstellungen von DMS um)
        vorher = baeume.stand(heim)
        laeufe = [lauf(heim, desktop, "--check"), lauf(heim, desktop), lauf(heim, desktop, "--nur-dateien")]
        diff = baeume.unterschiede(vorher, baeume.stand(heim))
        rcs = [r.returncode for r in laeufe]
        check(rcs == [1, 1, 0] and all("DMS erkannt, aber kein Merkmal von Alpe 1.0" in r.stdout for r in laeufe)
              and "Alpe startet mit Werkseinstellungen" in laeufe[2].stdout and diff == []
              and not os.path.exists(os.path.join(heim, ".config", "alpe", "umzug-1.1")),
              "D3.3 (reines DMS, %s): «alpe umzug --check» und «alpe umzug» Hinweis mit Rückgabewert 1, «--nur-dateien» "
              "übernimmt nichts (0) – nichts geändert, kein Protokoll" % sitzung,
              (rcs, diff, [(r.stdout + r.stderr)[-500:] for r in laeufe]))
        # K8 der Prüfung zu D3.3: Weg 2 («alpe umzug --offen», gefragt von doctor, einrichten, kde ein, get.sh) – ohne
        # Merkmal 1 und keine Ausgabe, mit einem Merkmal 0 und der Satz zu 1.0 (rot auf dem Stand vor D3.3: dort 0)
        of_ohne = lauf(heim, desktop, "--offen")
        baeume.merkmal_setzen(heim, "marke-kopfleiste")
        of_mit = lauf(heim, desktop, "--offen")
        check(of_ohne.returncode == 1 and of_ohne.stdout.strip() == "" and of_mit.returncode == 0
              and "Alpe 1.0 ist eingerichtet und noch nicht auf 1.1 umgezogen" in of_mit.stdout,
              "K8 (reines DMS, %s): «alpe umzug --offen» ohne Merkmal 1 und stumm, mit einem Merkmal 0 und der Satz zu 1.0"
              % sitzung, [(r.returncode, (r.stdout + r.stderr)[-300:]) for r in (of_ohne, of_mit)])

    # --- je Merkmal ein Baum mit reinem DMS und genau diesem Merkmal -----------------------------------------------------
    einzeln = []
    for name in sorted(baeume.MERKMALE):
        heim = baeume.neues_heim("alpe-test-umzug-merkmal-")
        g.heime.append(heim)
        baeume.baue_dms(heim, "hyprland")
        baeume.merkmal_setzen(heim, name)
        liste = vergleiche("ein Merkmal %s" % name, heim)
        b = befund(heim, w_arch_dms)
        if liste != ["~/" + baeume.MERKMALE[name]] or b.get("art") != "1.0":
            einzeln.append((name, liste, b))
    check(len(baeume.MERKMALE) == 12 and einzeln == [],
          "D3.1: je Merkmal ein Baum mit reinem DMS und genau diesem Merkmal – die Liste nennt genau es, «art» 1.0 "
          "(%d Merkmale: drei Drop-ins, zwei Marken, Verweis, drei Plugin-IDs, hypr/alpe.conf, ~/alpe, ~/dux-shell)"
          % len(baeume.MERKMALE), einzeln)

    # --- Gegenfälle ---------------------------------------------------------------------------------------------------
    heim = baeume.neues_heim("alpe-test-umzug-gegen-")
    g.heime.append(heim)
    baeume.baue_dms(heim, "hyprland")
    baeume._plugin(heim, ".config/dms/plugins/alpeRadar", "fremdesRadar", "import QtQuick\nItem {}\n")
    baeume.verweis(heim, ".local/bin/alpe", "/usr/bin/alpe")
    baeume.datei(heim, ".config/alpe/pakete", "kitty\n")            # schreibt auch 1.1 – kein Merkmal
    baeume.datei(heim, "alpe/README", "kein Repository (Testbaum)\n")  # ~/alpe ohne .git
    liste = vergleiche("Gegenfälle", heim)
    b = befund(heim, w_arch_dms)
    check(liste == [] and b.get("art") == "dms",
          "D3.1: kein Merkmal – Ordner alpeRadar mit fremder ID, ~/.local/bin/alpe auf ein anderes Ziel, "
          "~/.config/alpe/pakete, ~/alpe ohne .git", (liste, b))
    # D3.7 (Nachtrag zu Nr. 157, Merkmale 3 und 6, Weg (c)): ~/alpe nur im Aufbau des Repositorys von 1.0 (mit .git),
    # ~/dux-shell nur auf dem Zweig alpe, ~/.local/bin/alpe nur mit einem Ziel in einem Baum wie 1.0 – je Baum reines DMS
    # (Hyprland) und genau der Fall; in get.sh und im Umzug gleich (rot auf dem Stand vor D3.7: dort zählten die
    # Gegenfälle als Merkmal)
    def d37_baum(name, bauen):
        h_ = baeume.neues_heim("alpe-test-umzug-d37-")
        g.heime.append(h_)
        baeume.baue_dms(h_, "hyprland")
        bauen(h_)
        return vergleiche("D3.7 " + name, h_), befund(h_, w_arch_dms).get("art")

    def repo_11(h_):                                   # das Repository von 1.1 (etwa von get.sh --aus-quelle)
        baeume.datei(h_, "alpe/.git/HEAD", "ref: refs/heads/main\n")
        baeume.datei(h_, "alpe/shell/shell.qml", "// Alpe 1.1 (Testbaum)\n")
        baeume.datei(h_, "alpe/tools/alpe", "#!/usr/bin/env bash\necho 'alpe 1.1 (Testbaum)'\n", 0o755)
    d37 = []
    for name_d, bauen_d, erwartet_d in (
            ("~/alpe als Repository von 1.1, Verweis darauf",
             lambda h_: (repo_11(h_), baeume.verweis(h_, ".local/bin/alpe", os.path.join(h_, "alpe/tools/alpe"))), []),
            ("Verweis aus «get.sh --aus-quelle» (../share/alpe/tools/alpe)",
             lambda h_: (repo_11(h_), baeume.datei(h_, ".local/share/alpe/tools/alpe", "alpe (Testbaum)\n"),
                         baeume.verweis(h_, ".local/bin/alpe", "../share/alpe/tools/alpe")), []),
            ("~/alpe mit BASE und Patch, aber auch shell/shell.qml",
             lambda h_: (baeume.datei(h_, "alpe/.git/HEAD", "ref: refs/heads/main\n"), baeume._aufbau_10(h_, "alpe"),
                         baeume.datei(h_, "alpe/shell/shell.qml", "// gemischt (Testbaum)\n")), []),
            ("~/alpe im Aufbau von 1.0, ohne Patch",
             lambda h_: (baeume.datei(h_, "alpe/.git/HEAD", "ref: refs/heads/main\n"),
                         baeume.datei(h_, "alpe/BASE", "0\n")), []),
            ("~/dux-shell auf einem anderen Zweig",
             lambda h_: baeume.datei(h_, "dux-shell/.git/HEAD", "ref: refs/heads/master\n"), []),
            ("~/dux-shell ohne .git", lambda h_: baeume.datei(h_, "dux-shell/README", "x\n"), []),
            ("~/dux-shell als Worktree (.git als Datei gitdir:) auf dem Zweig alpe",
             lambda h_: (baeume.datei(h_, "dux-shell/.git", "gitdir: ../dux-git\n"),
                         baeume.datei(h_, "dux-git/HEAD", "ref: refs/heads/alpe\n")), ["~/dux-shell"]),
            ("~/alpe im Aufbau von 1.0 mit .git", lambda h_: (baeume.datei(h_, "alpe/.git/HEAD", "ref: refs/heads/x\n"),
                                                              baeume._aufbau_10(h_, "alpe")), ["~/alpe"]),
            # K31 der Prüfung zu D3.7: «gitdir:» auf einem anderen Zweig; ein toter Verweis, dessen Ordner fehlt (K30: get.sh
            # prüfte sonst den Arbeitsordner – der Vergleich läuft mit cwd im HOME; dort liegt kein Baum)
            ("~/dux-shell als Worktree (gitdir:) auf einem anderen Zweig",
             lambda h_: (baeume.datei(h_, "dux-shell/.git", "gitdir: ../dux-git\n"),
                         baeume.datei(h_, "dux-git/HEAD", "ref: refs/heads/main\n")), []),
            ("toter Verweis ~/.local/bin/alpe → ~/alpe/tools/alpe ohne ~/alpe",
             lambda h_: baeume.verweis(h_, ".local/bin/alpe", os.path.join(h_, "alpe/tools/alpe")), [])):
        liste_d, art_d = d37_baum(name_d, bauen_d)
        if liste_d != erwartet_d or art_d != ("1.0" if erwartet_d else "dms"):
            d37.append((name_d, liste_d, art_d))
    check(d37 == [], "D3.7: ~/alpe nur im Aufbau von 1.0 (BASE, shell/*.patch, kein shell/shell.qml, mit .git), ~/dux-shell "
                     "nur auf dem Zweig alpe (auch über «gitdir:»), ~/.local/bin/alpe nur mit einem Ziel in einem Baum wie "
                     "1.0 – das Repository von 1.1 und der Verweis von «get.sh --aus-quelle» zählen nicht («art» dms); "
                     "K31: «gitdir:» auf einem anderen Zweig und ein toter Verweis zählen nicht", d37)
    # K30 der Prüfung zu D3.7: toter Verweis, Ordner davor fehlt – get.sh im Arbeitsordner eines Baums wie 1.0 (rot auf dem
    # Stand vor K30: readlink -f gab nichts, baum_wie_10 prüfte «.»)
    h30 = baeume.neues_heim("alpe-test-umzug-k30-")
    g.heime.append(h30)
    baeume.baue_dms(h30, "hyprland")
    baeume.verweis(h30, ".local/bin/alpe", os.path.join(h30, "alpe/tools/alpe"))
    arbeit_10 = os.path.join(g.tmp, "arbeitsordner-wie-10")
    baeume.datei(arbeit_10, "BASE", "0\n")
    baeume.datei(arbeit_10, "shell/0001-x.patch", "x\n")
    rc_30, liste_30, rest_30 = getsh_merkmale(h30, w_arch_dms, cwd=arbeit_10)
    check(rc_30 == 0 and liste_30 == [], "K30: get.sh – ein toter Verweis ~/.local/bin/alpe zählt auch dann nicht, wenn der "
                                         "Arbeitsordner wie 1.0 aufgebaut ist", (rc_30, liste_30, rest_30))
    # K31 der Prüfung zu D3.7: «1.0 nach git pull» – «alpe update» von 1.0 zieht ~/alpe vor dem Umzug auf den Stand von 1.1;
    # dann fallen ~/alpe und der Verweis darauf weg, der Rechner bleibt über die übrigen Merkmale (Drop-ins, Marken,
    # ~/dux-shell auf dem Zweig alpe) «1.0», in get.sh und im Umzug gleich
    k31 = []
    for art_b, desktop in (("kde", "KDE"), ("hyprland", "Hyprland")):
        heim, _sich = baum(art_b)
        for rel in ("alpe/BASE", "alpe/shell/0001-Alpe-1.0-Zugerberg.patch"):
            os.remove(os.path.join(heim, rel))
        baeume.datei(heim, "alpe/shell/shell.qml", "// Alpe 1.1 nach git pull (Testbaum)\n")
        liste = vergleiche("1.0 nach git pull %s" % art_b, heim, desktop=desktop)
        b = befund(heim, w_arch_dms, desktop)
        if ("~/alpe" in liste or "~/.local/bin/alpe" in liste or "~/dux-shell" not in liste or len(liste) < 5
                or b.get("art") != "1.0"):
            k31.append((art_b, liste, b.get("art")))
    check(k31 == [], "K31: «1.0 nach git pull» (~/alpe im Aufbau von 1.1) – ~/alpe und der Verweis zählen nicht mehr, der "
                     "Rechner heisst über die übrigen Merkmale weiter «1.0» (KDE und Hyprland), get.sh und Umzug gleich", k31)
    heim = baeume.neues_heim("alpe-test-umzug-leer-")
    g.heime.append(heim)
    # Plan 0.8 Nr. 158 (7): ohne jede Spur von DMS keine Zeile «Merkmale von Alpe 1.0» (rot vor Nr. 158 (7): «keine»)
    vergleiche("leeres HOME", heim, w=w_arch, ohne_spuren=True)
    # Auflage K4 der Gruppenprüfung: Merkmale ohne Spur (Reste von 1.0) nennt die Zeile weiter – nur «keine» fällt weg
    heim_k4 = baeume.neues_heim("alpe-test-umzug-merkmal-ohne-spur-")
    g.heime.append(heim_k4)
    baeume.merkmal_setzen(heim_k4, "repo-dux-shell")
    liste_k4 = vergleiche("ein Merkmal ohne Spur", heim_k4, w=w_arch)
    check(liste_k4 == ["~/dux-shell"], "K4 (Nr. 158 (7)): ein Merkmal ohne Spur von DMS – get.sh nennt es in der Zeile",
          liste_k4)
    b_leer, b_paket = befund(heim, w_arch), befund(heim, w_arch_dms)
    check(b_leer.get("art") == "" and b_paket.get("art") == "dms" and b_paket.get("erkannt") is False,
          "D3.1: ohne Spuren «art» leer; nur das Paket von DMS: «dms», aber nicht «erkannt» (Pakete zählen dort nicht, "
          "Nr. 156 (2))", (b_leer, b_paket))
    heim = baeume.neues_heim("alpe-test-umzug-nur-merkmal-")
    g.heime.append(heim)
    baeume.merkmal_setzen(heim, "repo-dux-shell")
    b = befund(heim, w_arch_dms)
    check(b.get("art") == "" and b.get("merkmale") == ["~/dux-shell"],
          "D3.1: Merkmal und Paket ohne Spuren (Einstellungen, Unit, Drop-ins) – «art» leer (Plan 7.11, A3)", b)

    # --- K15 der Prüfung zu D3.5N: die eine Regel «gehört zu Alpe 1.0» (alpe umzug --auskunft zu-10) für «alpe entfernen» und
    # tools/kde-sitzung.sh – ja bei 1.0 und bei keinen Spuren mit Merkmal, nein bei DMS erkannt, keinen Spuren ohne Merkmal
    def zu10(heim):
        r = lauf(heim, "KDE", "--auskunft", "zu-10")
        return r.returncode, r.stdout.strip()
    zf = []
    heim_10, _s = baum("kde")
    zf.append(("Baum von 1.0", zu10(heim_10), (0, "ja")))
    heim_d = baeume.neues_heim("alpe-test-umzug-zu10-dms-")
    g.heime.append(heim_d)
    baeume.baue_dms(heim_d, "kde")
    zf.append(("reines DMS", zu10(heim_d), (1, "")))
    heim_r = baeume.neues_heim("alpe-test-umzug-zu10-rest-")
    g.heime.append(heim_r)
    baeume.datei(heim_r, ".local/state/dms/session.json", "{}\n")
    zf.append(("keine Spur, kein Merkmal", zu10(heim_r), (1, "")))
    baeume.merkmal_setzen(heim_r, "marke-titelleisten")
    zf.append(("keine Spur, Merkmal (Reste von 1.0)", zu10(heim_r), (0, "ja")))
    falsch_z = [f for f in zf if f[1] != f[2]]
    check(falsch_z == [], "K15: «alpe umzug --auskunft zu-10» – 1.0 ja, reines DMS nein, keine Spur ohne Merkmal nein, keine "
          "Spur mit Merkmal ja", zf)

    # --- D3.3, K4 der Prüfung zu D3.1: Fedora – die Pakete zählen an einer Datei unter der Wurzel, ohne rpm -------------
    FEDORA = 'NAME="Fedora Linux Asahi Remix"\nID=fedora-asahi-remix\nID_LIKE=fedora\n'
    w_fed = paketwurzel("wurzel-fedora-leer", FEDORA)
    heim_leer = baeume.neues_heim("alpe-test-umzug-fedora-leer-")
    g.heime.append(heim_leer)
    fedora = [("ohne Datei", befund(heim_leer, w_fed).get("art"), "")]
    # alpe-namen-ausnahme: umzug-ende – Dateien der Pakete von DMS unter Fedora (dms, dms-cli, dgop)
    for datei in ("usr/lib/systemd/user/dms.service", "usr/bin/dms", "usr/bin/dgop"):
        w = paketwurzel("wurzel-fedora-" + datei.replace("/", "-"), FEDORA)
        baeume.datei(w, datei, "Attrappe\n")
        fedora.append((datei, befund(heim_leer, w).get("art"), "dms"))
        b_f = befund(heim_leer, w)
        fedora.append((datei + " erkannt", b_f.get("erkannt"), False))
    # alpe-namen-ausnahme: umzug-ende
    heim_f = baeume.neues_heim("alpe-test-umzug-fedora-dms-")
    g.heime.append(heim_f)
    baeume.baue_dms(heim_f, "hyprland")
    fedora.append(("DMS-Baum, leere Wurzel", befund(heim_f, w_fed).get("art"), "dms"))
    baeume.merkmal_setzen(heim_f, "hypr-alpe-conf")
    fedora.append(("DMS-Baum mit Merkmal", befund(heim_f, w_fed).get("art"), "1.0"))
    falsch = [f for f in fedora if f[1] != f[2]]
    check(falsch == [] and len(fedora) == 9,
          "D3.3 (K4): unter Fedora zählt je Datei eines Pakets (die Unit, /usr/bin/dms, /usr/bin/dgop) unter der Wurzel als "
          "Paket – «art» dms, «erkannt» falsch; ohne Datei «art» leer; der Baum mit reinem DMS heisst «dms», mit einem "
          "Merkmal «1.0»", (falsch, fedora))

    # --- K2 der Prüfung zu D3.1: die Plugin-ID in beiden Fassungen gleich gelesen ---------------------------------------
    heim = baeume.neues_heim("alpe-test-umzug-plugin-id-")
    g.heime.append(heim)
    baeume.baue_dms(heim, "hyprland")
    # «"id":» und der Wert auf zwei Zeilen – zeilenweise gelesen kein Treffer, in beiden Fassungen
    baeume.datei(heim, ".config/dms/plugins/zweizeilig/plugin.json", '{\n    "id":\n        "alpeRadar"\n}\n')
    # ein NUL-Byte vor der ID – grep -a liest die Datei als Text wie Python
    baeume.datei(heim, ".config/dms/plugins/mit-nul/plugin.json", b'{"x": "\x00",\n    "id": "alpeSport"\n}\n')
    liste = vergleiche("Plugin-ID zweizeilig bzw. mit NUL-Byte", heim)
    check(liste == ["~/.config/dms/plugins/mit-nul"],
          "K2: ID auf der nächsten Zeile zählt nicht, eine plugin.json mit NUL-Byte schon – in get.sh und im Umzug gleich",
          liste)

    # --- K1 der Prüfung zu D3.1: die Bäume decken die Liste MERKMALE_10 des Werkzeugs ganz ab --------------------------
    r = werkzeug_code(heim, "print(json.dumps([list(u.MERKMALE_10), list(u.PLUGIN_IDS_10)]))\n")
    try:
        liste_w, ids_w = json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        liste_w, ids_w = [], []
    pfade_w = sorted((".config/" + rel if basis == "konf" else rel) for art, basis, rel in liste_w if art != "plugin")
    pfade_b = sorted(v for n, v in baeume.MERKMALE.items() if not n.startswith("plugin-"))
    ids_b = sorted(n[len("plugin-"):] for n in baeume.MERKMALE if n.startswith("plugin-"))
    check(liste_w != [] and pfade_w == pfade_b and sorted(ids_w) == ids_b
          and sum(1 for e in liste_w if e[0] == "plugin") == 1,
          "K1: je Eintrag von MERKMALE_10 und je ID von PLUGIN_IDS_10 in tools/umzug.py ein Ein-Merkmal-Baum (ein neuer "
          "Eintrag nur im Werkzeug fiele hier auf)", "%s\n%s\n%s %s" % (pfade_w, pfade_b, ids_w, ids_b))

    # --- K7 der Prüfung zu D3.2: die Kopie in get.sh (merkmale_10) nennt dieselben Pfade und IDs wie MERKMALE_10 --------
    # (statisch – ein Eintrag nur in get.sh fiele im Vergleich der Bäume nicht auf, weil kein Baum ihn hat)
    import re  # noqa: E402
    with open(GET, encoding="utf-8") as handle:
        get_text = handle.read()
    anfang = get_text.find("\nmerkmale_10() {")
    ende = get_text.find("\n}\n", anfang)
    rumpf = get_text[anfang:ende] if anfang >= 0 and ende > anfang else ""
    pfade_g = {("konf" if m.group(1) == "CONFIG" else "heim", m.group(2).rstrip("/"))
               for m in re.finditer(r'\$(CONFIG|HOME)"?/([A-Za-z0-9_./-]+)', rumpf)}
    pfade_g = {p for p in pfade_g if not any(p[0] == q[0] and p[1].startswith(q[1] + "/") for q in pfade_g)}
    ids_g = sorted(m for z in re.findall(r'case "\$id" in ([A-Za-z0-9|]+)\)', rumpf) for m in z.split("|"))
    pfade_u = {(basis, rel) for _art, basis, rel in liste_w}
    check(rumpf != "" and pfade_g == pfade_u and ids_g == sorted(ids_w),
          "K7: merkmale_10() in get.sh nennt genau die Pfade von MERKMALE_10 und die IDs von PLUGIN_IDS_10 (ein Eintrag "
          "nur in get.sh fiele hier auf)", "nur get.sh: %s\nnur Umzug: %s\nIDs get.sh %s, Umzug %s"
          % (sorted(pfade_g - pfade_u), sorted(pfade_u - pfade_g), ids_g, ids_w))

    # --- Vergleich get.sh gegen den Umzug ------------------------------------------------------------------------------
    # 10 Bäume D3.7 (2 aus K31), 2 «nach pull», dazu «ein Merkmal ohne Spur» (K4 zu Nr. 158 (7))
    erwartet_zahl = 2 + 2 + len(baeume.MERKMALE) + 1 + 10 + 2 + 1 + 1 + 1
    check(vergleich == [] and len(verglichen) == erwartet_zahl,
          "D3.1: die Kopie der Liste in get.sh (Probelauf) nennt in jedem verglichenen Baum dieselben Merkmale wie «alpe "
          "umzug --auskunft merkmale» – %d Bäume (zwei von 1.0, zwei mit reinem DMS, %d mit einem Merkmal, Gegenfälle, "
          "leer, Plugin-IDs)" % (len(verglichen), len(baeume.MERKMALE)), (vergleich, verglichen))
    g.keine_falle(__file__)
finally:
    g.aufraeumen()

g.schluss()
