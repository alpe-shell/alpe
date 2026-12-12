#!/usr/bin/env python3
"""Alpe: get.sh im Temp-HOME (F2, Plan 6.4, Aufteilung von F2; Stück F2.0: Testgerüst und Anbindung).

    bash tools/test.sh                      (eigenes Temp-HOME samt XDG-Ordnern)
    h="$(mktemp -d)"; env HOME="$h" XDG_CONFIG_HOME="$h/.config" XDG_DATA_HOME="$h/.local/share" \
        XDG_STATE_HOME="$h/.local/state" XDG_CACHE_HOME="$h/.cache" XDG_RUNTIME_DIR="$h/run" python3 tests/test_get.py

Nie gegen das laufende System: Als Erstes prüft der Test sein eigenes HOME (Abbruch mit 2, wenn es nicht unter einem
Temp-Ordner liegt oder das echte Home ist). get.sh liest unter einer Temp-Wurzel (ALPE_GET_WURZEL, mit dem Testhaken
ALPE_GET_NUR_TEMP=1), ruft Paketverwaltung, sudo, git und curl nur als Attrappen über ALPE_*-Variablen auf; unter den
echten Namen liegen Fallen vorne im PATH – erreicht ein Aufruf eine Falle, ist der Test rot. Temp-Ordner mit dem Präfix
«alpe-test-get-» (die Selbstprobe zählt nur diese).
"""
import os
import pwd
import shutil
import subprocess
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
        print("ABBRUCH: HOME=%r liegt nicht unter einem Temp-Ordner (%s) – der Test von get.sh läuft nur mit eigenem "
              "Temp-HOME (bash tools/test.sh gibt ihm eines)" % (os.environ.get("HOME", ""), temp))
        sys.exit(2)


_heim_ist_temp_oder_abbruch()
if os.environ.get("ALPE_GET_SELBSTPROBE"):
    print("WÄCHTER LIESS DURCH: HOME=%r" % os.environ.get("HOME", ""))
    sys.exit(3)

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import umzug_baeume as baeume  # noqa: E402

GET = os.path.join(REPO, "get.sh")
PRAEFIX = "alpe-test-get-"
# Fallen zusätzlich zu denen des Umzugs (Plan 6.4, Nachtrag PA2)
FALLEN_GET = ("curl", "wget", "alpe", "alpe-dienst", "qs", "quickshell", "dms")
failures = 0


def check(cond, msg, extra=None):
    global failures
    print(("ok    " if cond else "FEHLER ") + msg)
    if not cond and extra is not None:
        print("       " + str(extra)[-1500:])
    failures += 0 if cond else 1


tmp = tempfile.mkdtemp(prefix=PRAEFIX, dir=baeume.TEMP)
heime = []
try:
    # --- Selbstprobe: mit fremdem HOME bricht der Test als Erstes ab und legt nichts an ------------------------------
    fallen = os.path.join(tmp, "fallen")
    fallen_protokoll = os.path.join(tmp, "fallen.txt")
    baeume.fallen_anlegen(fallen, fallen_protokoll)
    for name in FALLEN_GET:
        pfad = os.path.join(fallen, name)
        with open(pfad, "w", encoding="utf-8") as handle:
            handle.write('#!/bin/bash\necho "FALLE: %s $*" >>"%s"\necho "FALLE: %s $*" >&2\nexit 97\n'
                         % (name, fallen_protokoll, name))
        os.chmod(pfad, 0o755)
    vorher = sorted(n for n in os.listdir(baeume.TEMP) if n.startswith(PRAEFIX))
    # Nachtlauf vom 13.12.2026, Teil 4 (Muster b6d6538): statt /var/empty (fehlt etwa auf ubuntu-latest) ein HOME
    # ausserhalb des Temp-Ordners, das es überall gibt («/»), und eines, das es nirgends gibt
    fehlt = "/alpe-test-get-heim-fehlt-%d" % os.getpid()
    while os.path.lexists(fehlt):
        fehlt += "-x"
    for fremd in (baeume.echtes_home(), "/", fehlt):
        selbst = subprocess.run([sys.executable, "-I", os.path.abspath(__file__)], capture_output=True, text=True,
                                timeout=30, env={"HOME": fremd, "PATH": fallen + os.pathsep + "/usr/bin:/bin",
                                                 "LANG": "C.UTF-8", "ALPE_GET_SELBSTPROBE": "1", "TMPDIR": baeume.TEMP})
        check(selbst.returncode == 2 and selbst.stdout.startswith("ABBRUCH") and "ok    " not in selbst.stdout
              and sorted(n for n in os.listdir(baeume.TEMP) if n.startswith(PRAEFIX)) == vorher
              and not os.path.exists(fallen_protokoll),
              "Test mit HOME=%s: bricht als Erstes ab (Rückgabewert 2), legt nichts an, ruft nichts" % fremd,
              selbst.stdout + selbst.stderr)
    falle = subprocess.run(["curl", "--version"], capture_output=True, text=True, timeout=10,
                           env={"PATH": fallen + os.pathsep + "/usr/bin:/bin"})
    check(falle.returncode == 97 and "FALLE: curl --version" in open(fallen_protokoll, encoding="utf-8").read(),
          "Fallen: auch curl unter dem echten Namen wird festgehalten und endet mit 97")
    os.remove(fallen_protokoll)

    # --- Attrappen: die des Umzugs und neu yay, makepkg, curl ------------------------------------------------------
    attrappen_protokoll = os.path.join(tmp, "attrappen.txt")
    attrappen = baeume.attrappen_anlegen(os.path.join(tmp, "attrappen"), attrappen_protokoll)
    for name, variable in (("yay", "ALPE_YAY"), ("makepkg", "ALPE_MAKEPKG"), ("curl", "ALPE_CURL")):
        pfad = os.path.join(tmp, "attrappen", "attrappe-" + name)
        with open(pfad, "w", encoding="utf-8") as handle:
            handle.write('#!/bin/bash\necho "%s $*" >>"%s"\nexit "${ATTRAPPE_%s_RC:-0}"\n'
                         % (name, attrappen_protokoll, name.upper()))
        os.chmod(pfad, 0o755)
        attrappen[variable] = pfad

    def aufrufe(seit):
        text = open(attrappen_protokoll, encoding="utf-8").read() if os.path.exists(attrappen_protokoll) else ""
        return text[len(seit):].splitlines()

    def stand_attrappen():
        return open(attrappen_protokoll, encoding="utf-8").read() if os.path.exists(attrappen_protokoll) else ""

    # --- Wurzeln: Arch (CachyOS) und Fedora (Asahi), ohne Alpe und ohne Werkzeuge --------------------------------
    def wurzel(name, os_release):
        w = os.path.join(tmp, name)
        baeume.datei(w, "etc/os-release", os_release)
        os.makedirs(os.path.join(w, "var/lib/pacman/local"), exist_ok=True)
        os.makedirs(os.path.join(w, "usr/bin"), exist_ok=True)
        return w
    w_arch = wurzel("wurzel-arch", 'NAME="CachyOS Linux"\nPRETTY_NAME="CachyOS Linux"\nID=cachyos\nID_LIKE=arch\n')
    w_fedora = wurzel("wurzel-fedora", 'NAME="Fedora Linux Asahi Remix"\nPRETTY_NAME="Fedora Linux Asahi Remix"\n'
                                       'ID=fedora-asahi-remix\nID_LIKE=fedora\n')

    def lauf(heim, desktop, w, *args, tty=None, extra=None):
        """get.sh im Temp-HOME HEIM mit Wurzel W; ohne TTY ohne Terminal (ALPE_TTY zeigt auf einen fehlenden Pfad),
        sonst (pfad, antwort): ALPE_TTY ist das Gerät eines Pseudo-Terminals, die Antwort steht dort bereit."""
        baeume.heim_pruefen(heim, "Lauf von get.sh")
        zusatz = dict(attrappen)
        zusatz.update({"ALPE_GET_WURZEL": w, "ALPE_GET_NUR_TEMP": "1", "TMPDIR": baeume.TEMP,
                       "ALPE_TTY": os.path.join(tmp, "kein-terminal")})
        zusatz.update(extra or {})
        env = baeume.umgebung(heim, desktop, pfad_vorne=[fallen], extra=zusatz)
        if tty is None:
            p = subprocess.run(["bash", GET] + list(args), capture_output=True, text=True, timeout=120, env=env,
                               stdin=subprocess.DEVNULL, cwd=heim)
            return p.returncode, p.stdout + p.stderr
        master, slave = os.openpty()
        env["ALPE_TTY"] = os.ttyname(slave)
        # die vorgegebenen Antworten, dann «n» für jede weitere Frage (seit F2.4 fragt Schritt 4 am Terminal)
        os.write(master, tty.encode() + b"\n" + b"n\n" * 12)
        try:
            p = subprocess.run(["bash", GET] + list(args), capture_output=True, text=True, timeout=60, env=env,
                               stdin=subprocess.DEVNULL, cwd=heim)
            rc, aus = p.returncode, p.stdout + p.stderr
        except subprocess.TimeoutExpired as fehler:
            # K2 der Prüfung zu F2.1: wartet get.sh auf mehr Eingabe, als der Test bereitstellt, ist das ein FEHLER der
            # einzelnen Prüfung (Rückgabewert 124), kein Abbruch des ganzen Tests
            teile = [fehler.stdout, fehler.stderr]
            aus = "".join(t.decode("utf-8", "replace") if isinstance(t, bytes) else (t or "") for t in teile)
            rc = 124
        os.close(master)
        os.close(slave)
        return rc, aus

    # --- F2.0: Probelauf im frischen HOME (ohne ~/alpe) unter Arch/KDE und Fedora/Hyprland ------------------------
    for art, desktop, w in (("arch", "KDE", w_arch), ("fedora", "Hyprland", w_fedora)):
        heim = baeume.neues_heim(PRAEFIX + "heim-")
        heime.append(heim)
        st0, stw = baeume.stand(heim), baeume.stand(w)
        a0 = stand_attrappen()
        # Fedora: rpm -q meldet «nicht installiert» (sonst gälte alles als vorhanden und nichts wäre zu zeigen)
        rc, aus = lauf(heim, desktop, w, "--check", extra={"ATTRAPPE_RPM_RC": "1"})
        neu = aufrufe(a0)
        erlaubt = [] if art == "arch" else [a for a in neu if a.startswith("rpm -q ")]
        check(rc == 0 and "Das war ein Probelauf, verändert wurde nichts." in aus
              and ("CachyOS" if art == "arch" else "Fedora Linux Asahi Remix") in aus
              and "würde: " in aus and neu == erlaubt
              and baeume.unterschiede(st0, baeume.stand(heim)) == [] and baeume.unterschiede(stw, baeume.stand(w)) == []
              and not os.path.exists(fallen_protokoll),
              "F2.0 (%s, %s): get.sh --check im frischen HOME liest unter der Wurzel, ruft nur Attrappen (%s), keine "
              "Falle; HOME und Wurzel samt Zeiten unverändert" % (art, desktop, "keine" if art == "arch" else "rpm -q"),
              aus[-1500:] + str(neu) + (open(fallen_protokoll, encoding="utf-8").read()
                                        if os.path.exists(fallen_protokoll) else ""))

    # ALPE_GET_NUR_TEMP: eine Wurzel ausserhalb des Temp-Ordners – Abbruch mit 2 vor allem anderen
    heim = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(heim)
    a0 = stand_attrappen()
    rc, aus = lauf(heim, "KDE", "/", "--check")
    check(rc == 2 and aus.startswith("ABBRUCH:") and aufrufe(a0) == [] and not os.path.exists(fallen_protokoll),
          "F2.0 (PA2): mit ALPE_GET_NUR_TEMP bricht get.sh bei einer Wurzel ausserhalb des Temp-Ordners mit 2 ab, ruft "
          "nichts", aus[-400:])

    # Am Pseudo-Terminal (ALPE_TTY): die erste Frage kommt vom Terminal; Antwort «n» – nichts installiert, Abbruch
    st0 = baeume.stand(heim)
    a0 = stand_attrappen()
    rc, aus = lauf(heim, "KDE", w_arch, tty="n")
    check(rc == 1 and "Paket alpe-shell jetzt installieren (sudo fragt nach dem Passwort)? [j/N]" in aus
          and "Das Paket alpe-shell fehlt noch" in aus and aufrufe(a0) == []
          and baeume.unterschiede(st0, baeume.stand(heim)) == [] and not os.path.exists(fallen_protokoll),
          "F2.0: am (Pseudo-)Terminal über ALPE_TTY – Antwort «n» auf die erste Frage, nichts aufgerufen, nichts "
          "geändert, Rückgabewert 1", aus[-800:])

    # --- Prüfung zu F2.0, K4: ein HOME ausserhalb des Temp-Ordners – Abbruch mit 2, nichts aufgerufen -----------------
    # Nachtlauf vom 13.12.2026, Teil 4 (Muster b6d6538): statt /var/empty «/» (gibt es überall) und ein Pfad, den es
    # nirgends gibt (oben als fehlt angelegt); Arbeitsordner der eigene Temp-Ordner
    for fremd in ("/", fehlt):
        a0 = stand_attrappen()
        env_fremd = baeume.umgebung(heim, "KDE", pfad_vorne=[fallen], extra=dict(
            attrappen, ALPE_GET_WURZEL=w_arch, ALPE_GET_NUR_TEMP="1", TMPDIR=baeume.TEMP,
            ALPE_TTY=os.path.join(tmp, "kein-terminal")))
        env_fremd.update({"HOME": fremd, "XDG_CONFIG_HOME": os.path.join(fremd, ".config")})
        p = subprocess.run(["bash", GET, "--check"], capture_output=True, text=True, timeout=60, env=env_fremd,
                           stdin=subprocess.DEVNULL, cwd=tmp)
        check(p.returncode == 2 and p.stdout.startswith("ABBRUCH: %s liegt nicht unter" % fremd) and aufrufe(a0) == []
              and not os.path.exists(fallen_protokoll),
              "K4 zu F2.0: mit ALPE_GET_NUR_TEMP und HOME=%s bricht get.sh mit 2 ab, ruft nichts" % fremd,
              p.stdout + p.stderr)

    # --- K3: eine Wurzel mit Werkzeugen – erkannt als vorhanden (Dateien unter usr/bin, h5py als Ordner, Pakete in der
    # Datenbank, auch über %PROVIDES% wie «pacman -Q» (K1), os-release nur unter usr/lib) -------------------------------
    def alpe_attrappe(w, rc_vorgabe=1):
        """Attrappe <Wurzel>/usr/bin/alpe: hält «alpe ARGS WURZEL=…» fest; Ausgabe ATTRAPPE_ALPE_AUSGABE, Rückgabewert
        ATTRAPPE_ALPE_RC (Vorgabe RC_VORGABE: 1 = «alpe umzug --offen»: nichts steht an)."""
        # «umzug --offen» mit ATTRAPPE_ALPE_RC (Vorgabe RC_VORGABE), jeder andere Befehl mit ATTRAPPE_ALPE_RC_SONST (0)
        # ATTRAPPE_EINRICHTEN_ERST_MERK: der erste «alpe einrichten» scheitert (1) und legt diese Datei an, jeder
        # weitere geht durch (N1 der Prüfung zu 7556f88)
        # D4.5: mit ATTRAPPE_STDIN_MERK hält sie fest, ob ihre Eingabe ein Terminal ist («ARG1 tty» bzw. «ARG1 kein-tty»)
        baeume.datei(w, "usr/bin/alpe", '#!/bin/bash\necho "alpe $* WURZEL=$ALPE_UMZUG_WURZEL" >>"%s"\n'
                                         'if [ -n "${ATTRAPPE_STDIN_MERK-}" ]; then\n'
                                         '    if [ -t 0 ]; then echo "$1 tty"; else echo "$1 kein-tty"; fi '
                                         '>>"$ATTRAPPE_STDIN_MERK"\nfi\n'
                                         '[ -n "${ATTRAPPE_ALPE_AUSGABE-}" ] && echo "$ATTRAPPE_ALPE_AUSGABE"\n'
                                         '[ "$1 $2" = "umzug --offen" ] && exit "${ATTRAPPE_ALPE_RC:-%d}"\n'
                                         'if [ "$1" = einrichten ] && [ -n "${ATTRAPPE_EINRICHTEN_ERST_MERK-}" ] '
                                         '&& [ ! -e "$ATTRAPPE_EINRICHTEN_ERST_MERK" ]; then\n'
                                         '    : >"$ATTRAPPE_EINRICHTEN_ERST_MERK"; exit 1\nfi\n'
                                         'exit "${ATTRAPPE_ALPE_RC_SONST:-0}"\n' % (attrappen_protokoll, rc_vorgabe), 0o755)

    w_voll = os.path.join(tmp, "wurzel-arch-voll")
    alpe_attrappe(w_voll)
    baeume.datei(w_voll, "usr/lib/os-release", 'NAME="CachyOS Linux"\nPRETTY_NAME="CachyOS Linux (usr/lib)"\nID=cachyos\n'
                                               'ID_LIKE=arch\n')
    for prog in ("git", "python3", "curl", "dms", "qs", "paru", "ffmpeg", "kitty", "fastfetch"):
        baeume.datei(w_voll, "usr/bin/" + prog, "#!/bin/sh\nexit 0\n", 0o755)
    baeume.datei(w_voll, "var/lib/pacman/local/alpe-shell-1.1-1/desc", "%NAME%\nalpe-shell\n\n%VERSION%\n1.1-1\n")
    os.makedirs(os.path.join(w_voll, "usr/lib/python3.12/site-packages/h5py"))
    baeume.datei(w_voll, "var/lib/pacman/local/kwin-effects-better-blur-dx-1.0-1/desc",
                 "%NAME%\nkwin-effects-better-blur-dx\n\n%VERSION%\n1.0-1\n")
    baeume.datei(w_voll, "var/lib/pacman/local/kwin-effect-rounded-corners-git-0.11.0-1/desc",
                 "%NAME%\nkwin-effect-rounded-corners-git\n\n%PROVIDES%\nkwin-effect-rounded-corners=0.11.0\n\n"
                 "%CONFLICTS%\nkwin-effect-rounded-corners\n")
    heim = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(heim)
    a0 = stand_attrappen()
    rc, aus = lauf(heim, "KDE", w_voll, "--check")
    check(rc == 0 and "CachyOS Linux (usr/lib)" in aus and "alpe-shell installiert" in aus
          and "KWin-Effekte vorhanden" in aus and "empfohlen:" not in aus and "Zum Design gehören:" not in aus
          and aufrufe(a0) == ["alpe umzug --offen WURZEL=%s" % w_voll] and not os.path.exists(fallen_protokoll),
          "K3/K1 zu F2.0: Wurzel mit Werkzeugen – os-release aus usr/lib, Programme, h5py und die KWin-Effekte (einer nur "
          "über %PROVIDES%) als vorhanden erkannt, keine Paketzeile, kein Aufruf ausser «alpe umzug --offen» (F2.2)",
          aus[-1500:])
    # nur yay, ein Paket mit ähnlichem Namen ohne %PROVIDES% zählt nicht
    w_yay = os.path.join(tmp, "wurzel-arch-yay")
    shutil.copytree(w_voll, w_yay, symlinks=True)
    os.remove(os.path.join(w_yay, "usr/bin/paru"))
    baeume.datei(w_yay, "usr/bin/yay", "#!/bin/sh\nexit 0\n", 0o755)
    shutil.rmtree(os.path.join(w_yay, "var/lib/pacman/local"))
    baeume.datei(w_yay, "var/lib/pacman/local/kwin-effect-rounded-corners-extra-1-1/desc",
                 "%NAME%\nkwin-effect-rounded-corners-extra\n\n%VERSION%\n1-1\n")
    rc, aus = lauf(heim, "KDE", w_yay, "--check")
    check(rc == 0 and "wird mit yay gebaut" in aus and "   yay -S --needed alpe-shell" in aus
          and "würde: %s -S --needed kwin-effects-better-blur-dx kwin-effect-rounded-corners" % attrappen["ALPE_YAY"] in aus,
          "K3/K1 zu F2.0: nur yay – die Effekte über $ALPE_YAY; ein Paket mit ähnlichem Namen ohne %PROVIDES% zählt nicht",
          aus[-1200:])

    # --- K2 (seit F2.1): ohne --check und ohne Terminal – kein Paketbefehl, auch nicht mit --ja; nur Lesendes
    # (Fedora: rpm -q), Rückgabewert 1, geändert nur das Temp-HOME (nichts), keine Falle ------------------------------
    for art, desktop, w, extra, soll in (
            ("arch", "KDE", w_arch, {}, []),
            # seit F2.2 fragt get.sh vor dem Paket nach den Paketen von 1.0 (rpm -q dms, dms-cli, dgop)
            ("fedora", "Hyprland", w_fedora, {"ATTRAPPE_RPM_RC": "1"},
             # dazu einmal «alpe-shell schon da?» für den Halt bei Resten von 1.0 (Frage B zu F2.2, Weg (c)); seit B5
             # (Nachtlauf vom 09.12.2026) «kora als Paket da?» wie unter Arch
             ["rpm -q dms", "rpm -q dms-cli", "rpm -q dgop", "rpm -q alpe-shell", "rpm -q alpe-shell",
              "rpm -q kora-icon-theme"])):
        for zusatz_arg in ((), ("--ja",)):
            heim = baeume.neues_heim(PRAEFIX + "heim-")
            heime.append(heim)
            st0 = baeume.stand(heim)
            a0 = stand_attrappen()
            rc, aus = lauf(heim, desktop, w, *zusatz_arg, extra=extra)
            ist = aufrufe(a0)
            check(rc == 1 and ist == soll and "kein Terminal: nichts installiert" in aus
                  and "Das Paket alpe-shell fehlt noch" in aus and baeume.unterschiede(st0, baeume.stand(heim)) == []
                  and not os.path.exists(fallen_protokoll),
                  "K2 zu F2.0, F2.1 (%s, %s%s): ohne Terminal kein Paketbefehl, nur %s; Rückgabewert 1, nichts geändert"
                  % (art, desktop, ", --ja" if zusatz_arg else "", "Lesendes" if art == "arch" else "rpm -q"),
                  "rc %s\n%s\n%s" % (rc, "\n".join(ist), aus[-800:]))

    # --- F2.1: die Befehle für das Paket – gleich denen von «alpe umzug --paket» (Fedora und die Zeile mit paru; PA1) --
    def paket_befehle(w):
        """«alpe umzug --paket» (tools/umzug.py) mit derselben Wurzel; HOME im Temp-Ordner."""
        h = baeume.neues_heim(PRAEFIX + "heim-")
        heime.append(h)
        env = baeume.umgebung(h, "KDE", pfad_vorne=[fallen], extra={"ALPE_UMZUG_WURZEL": w, "ALPE_UMZUG_NUR_TEMP": "1"})
        p = subprocess.run([sys.executable, "-I", os.path.join(REPO, "tools", "umzug.py"), "--paket"],
                           capture_output=True, text=True, timeout=60, env=env, stdin=subprocess.DEVNULL, cwd=h)
        return p.returncode, [z.strip() for z in p.stdout.splitlines() if z.strip()]

    w_paru = os.path.join(tmp, "wurzel-arch-paru")
    shutil.copytree(w_arch, w_paru, symlinks=True)
    baeume.datei(w_paru, "usr/bin/paru", "#!/bin/sh\nexit 0\n", 0o755)
    baeume.datei(w_paru, "usr/share/icons/kora/index.theme", "[Icon Theme]\nName=kora\n")
    # seit F2.2 fragt get.sh nach dem Paket «alpe umzug --offen» des Pakets – die Attrappe sagt «nichts steht an» (1)
    alpe_attrappe(w_paru)
    alpe_attrappe(w_fedora)
    for art, desktop, w in (("arch", "KDE", w_paru), ("fedora", "Hyprland", w_fedora)):
        heim = baeume.neues_heim(PRAEFIX + "heim-")
        heim_fuer = heim
        heime.append(heim)
        st0, stw = baeume.stand(heim), baeume.stand(w)
        a0 = stand_attrappen()
        rc, aus = lauf(heim_fuer, desktop, w, "--check", extra={"ATTRAPPE_RPM_RC": "1"})
        neu = aufrufe(a0)
        rc_p, befehle = paket_befehle(w)
        gezeigt = [z.strip().replace(" --needed", "") for z in aus.splitlines()
                   if z.strip().startswith(("paru -S", "sudo dnf copr", "sudo dnf install"))]
        check(rc == 0 and rc_p == 1 and befehle and gezeigt == befehle
              # N2 der Prüfung zu 7556f88: unter Arch zählt nur das Paket kora-icon-theme, nicht ein abgelegtes Thema
              and "kora kommt mit dem Paket" in aus and "kora vorhanden" not in aus
              and "Paket alpe-shell jetzt installieren (sudo fragt nach dem Passwort)? [j/N] (Probelauf" in aus
              and all(a.startswith("rpm -q ") for a in neu) and (art == "fedora" or neu == [])
              and baeume.unterschiede(st0, baeume.stand(heim)) == [] and baeume.unterschiede(stw, baeume.stand(w)) == [],
              "F2.1 (%s): Probelauf zeigt die Befehle für alpe-shell – gleich denen von «alpe umzug --paket»%s – und ob "
              "kora da ist; nur Lesendes, HOME und Wurzel samt Zeiten unverändert"
              % (art, " (bis auf --needed)" if art == "arch" else ""),
              "%s\n--paket: %s\ngezeigt: %s\nAufrufe: %s" % (aus[-1000:], befehle, gezeigt, neu))

    # Am Terminal «j» mit paru: genau «paru -S --needed alpe-shell», danach die übrigen Fragen («n»), Schluss mit dem
    # Hinweis auf «alpe einrichten» (Rückgabewert 0); scheitert paru: Rückgabewert 1, nichts weiter
    heim = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(heim)
    a0 = stand_attrappen()
    rc, aus = lauf(heim, "KDE", w_paru, tty="j\nn\nn\nn")
    ist = aufrufe(a0)
    check(rc == 0 and ist == ["paru -S --needed alpe-shell", "alpe umzug --offen WURZEL=%s" % w_paru]
          and "Noch nicht getan (später von Hand):" in aus             # Schritt 4 mit «n» beantwortet (T2 zu F2.4)
          and not os.path.exists(fallen_protokoll),
          "F2.1: am Terminal «j» – genau «paru -S --needed alpe-shell» über die Attrappe, dann der Hinweis auf «alpe "
          "einrichten»", "rc %s\n%s\n%s" % (rc, ist, aus[-1000:]))
    a0 = stand_attrappen()
    rc, aus = lauf(heim, "KDE", w_paru, tty="j", extra={"ATTRAPPE_PARU_RC": "1"})
    check(rc == 1 and aufrufe(a0) == ["paru -S --needed alpe-shell"] and "Paket nicht installiert – nichts weiter getan" in aus
          and "Empfohlene Pakete" not in aus,
          "F2.1: scheitert paru, endet get.sh mit 1 und tut nichts weiter", "rc %s\n%s" % (rc, aus[-600:]))

    # Ohne AUR-Helfer: kora aus dem AUR (git clone in einen Temp-Ordner, makepkg -si --asdeps), dann das PKGBUILD (curl),
    # makepkg -si – in dieser Folge; der Temp-Ordner ist danach weg
    klon = os.path.join(tmp, "attrappen", "attrappe-git-klon")
    with open(klon, "w", encoding="utf-8") as handle:
        handle.write('#!/bin/bash\necho "git $*" >>"%s"\n[ "${ATTRAPPE_GITKLON_RC:-0}" = 0 ] || exit "$ATTRAPPE_GITKLON_RC"\n'
                     'mkdir -p "${@: -1}"\n' % attrappen_protokoll)
    os.chmod(klon, 0o755)
    w_ohne = os.path.join(tmp, "wurzel-arch-ohne-helfer")
    shutil.copytree(w_arch, w_ohne, symlinks=True)
    for prog in ("git", "curl", "makepkg"):
        baeume.datei(w_ohne, "usr/bin/" + prog, "#!/bin/sh\nexit 0\n", 0o755)
    alpe_attrappe(w_ohne)
    # Auftrag vom 08.12.2026, Teil 3: der Probelauf ohne AUR-Helfer und ohne kora nennt kora über makepkg und nicht
    # zugleich «kora kommt mit dem Paket»; mit paru, aber ohne kora, kommt kora mit dem Paket (keine makepkg-Zeile)
    w_paru_ohne_kora = os.path.join(tmp, "wurzel-arch-paru-ohne-kora")
    shutil.copytree(w_paru, w_paru_ohne_kora, symlinks=True)
    os.remove(os.path.join(w_paru_ohne_kora, "usr/share/icons/kora/index.theme"))
    _rc_k1, aus_k1 = lauf(heim, "KDE", w_ohne, "--check", extra={"ALPE_PKGBUILD_URL": "https://example.invalid/PKGBUILD"})
    _rc_k2, aus_k2 = lauf(heim, "KDE", w_paru_ohne_kora, "--check")
    # N2 der Prüfung zu 7556f88: ein von Hand abgelegtes Thema ohne Paket – der Weg baut kora trotzdem, der Probelauf
    # sagt das und nicht «kora vorhanden»; mit Paket: keine makepkg-Zeile für kora, «vorhanden»
    w_ohne_thema = os.path.join(tmp, "wurzel-arch-ohne-helfer-thema")
    shutil.copytree(w_ohne, w_ohne_thema, symlinks=True)
    baeume.datei(w_ohne_thema, "usr/share/icons/kora/index.theme", "[Icon Theme]\nName=kora\n")
    w_ohne_paket = os.path.join(tmp, "wurzel-arch-ohne-helfer-kora-paket")
    shutil.copytree(w_ohne, w_ohne_paket, symlinks=True)
    baeume.datei(w_ohne_paket, "var/lib/pacman/local/kora-icon-theme-1.0-1/desc", "%NAME%\nkora-icon-theme\n")
    _rc_k3, aus_k3 = lauf(heim, "KDE", w_ohne_thema, "--check", extra={"ALPE_PKGBUILD_URL": "https://example.invalid/PKGBUILD"})
    _rc_k4, aus_k4 = lauf(heim, "KDE", w_ohne_paket, "--check", extra={"ALPE_PKGBUILD_URL": "https://example.invalid/PKGBUILD"})
    check("git clone https://aur.archlinux.org/kora-icon-theme.git" in aus_k1
          and "kora fehlt – kommt zuerst über makepkg" in aus_k1 and "kora kommt mit dem Paket" not in aus_k1
          and "kora kommt mit dem Paket" in aus_k2 and "kora-icon-theme.git" not in aus_k2
          and "kora-icon-theme.git" in aus_k3 and "kora vorhanden" not in aus_k3 and "kora fehlt – kommt zuerst über makepkg" in aus_k3
          and "kora-icon-theme.git" not in aus_k4 and "kora vorhanden (Paket kora-icon-theme)" in aus_k4,
          "Teil 3 (08.12.), N2: der Probelauf unter Arch widerspricht sich bei kora nicht – ohne AUR-Helfer über makepkg "
          "(auch mit einem von Hand abgelegten Thema), mit paru als Abhängigkeit des Pakets, mit dem Paket «vorhanden»",
          "%s\n---\n%s\n---\n%s\n---\n%s" % (aus_k1[-700:], aus_k2[-500:], aus_k3[-500:], aus_k4[-500:]))
    a0 = stand_attrappen()
    rc, aus = lauf(heim, "KDE", w_ohne, tty="j\nn\nn\nn", extra={"ALPE_GIT": klon,
                                                                 "ALPE_PKGBUILD_URL": "https://example.invalid/PKGBUILD"})
    ist = aufrufe(a0)
    import re
    muster = [r"git clone --quiet --depth 1 https://aur\.archlinux\.org/kora-icon-theme\.git (\S+)/kora",
              r"makepkg -si --asdeps", r"curl -fsSL https://example\.invalid/PKGBUILD -o (\S+)/alpe-shell/PKGBUILD",
              r"makepkg -si"]
    treffer = [re.fullmatch(m, z) for m, z in zip(muster, ist)]
    temp_weg = all(t is not None for t in treffer) and not os.path.exists(treffer[0].group(1))
    check(rc == 0 and len(ist) == 5 and ist[4] == "alpe umzug --offen WURZEL=%s" % w_ohne
          and all(t is not None for t in treffer) and temp_weg
          and "sha256sums=('SKIP')" in aus and not os.path.exists(fallen_protokoll),
          "F2.1: ohne AUR-Helfer – kora mit «makepkg -si --asdeps» vor dem PKGBUILD (über ALPE_PKGBUILD_URL), dann "
          "«makepkg -si»; der Temp-Ordner ist danach weg; der Hinweis auf die fehlende Prüfsumme steht vor der Frage",
          "rc %s\n%s\n%s" % (rc, "\n".join(ist), aus[-1000:]))

    # K1 der Prüfung zu F2.1: scheitert im Weg ohne AUR-Helfer ein Befehl, folgt nichts mehr (Rückgabewert 1) und der
    # Temp-Ordner ist weg – git clone von kora, makepkg von kora, curl des PKGBUILD
    for stelle, extra_f, anzahl in (("git clone (kora)", {"ATTRAPPE_GITKLON_RC": "1"}, 1),
                                    ("makepkg (kora)", {"ATTRAPPE_MAKEPKG_RC": "1"}, 2),
                                    ("curl (PKGBUILD)", {"ATTRAPPE_CURL_RC": "1"}, 3)):
        a0 = stand_attrappen()
        rc, aus = lauf(heim, "KDE", w_ohne, tty="j", extra=dict(extra_f, ALPE_GIT=klon,
                                                                ALPE_PKGBUILD_URL="https://example.invalid/PKGBUILD"))
        ist = aufrufe(a0)
        m = re.fullmatch(muster[0], ist[0]) if ist else None
        check(rc == 1 and len(ist) == anzahl and all(re.fullmatch(mu, z) for mu, z in zip(muster, ist))
              and m is not None and not os.path.exists(m.group(1))
              and "Paket nicht installiert – nichts weiter getan" in aus and "Empfohlene Pakete" not in aus,
              "K1 zu F2.1: ohne AUR-Helfer scheitert %s – danach kein weiterer Befehl, Rückgabewert 1, Temp-Ordner weg"
              % stelle, "rc %s\n%s\n%s" % (rc, "\n".join(ist), aus[-600:]))

    # Fedora am Terminal: «j» – genau «sudo dnf copr enable alpe-shell/alpe», dann «sudo dnf install alpe-shell»;
    # scheitert copr enable, folgt kein install (Rückgabewert 1)
    sudo, dnf = attrappen["ALPE_SUDO"], attrappen["ALPE_DNF"]
    heim = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(heim)
    a0 = stand_attrappen()
    rc, aus = lauf(heim, "Hyprland", w_fedora, tty="j\nn\nn", extra={"ATTRAPPE_RPM_RC": "1"})
    ist = [a for a in aufrufe(a0) if not a.startswith("rpm -q ")]
    check(rc == 0 and ist == ["sudo %s copr enable alpe-shell/alpe" % dnf, "sudo %s install alpe-shell" % dnf,
                              "alpe umzug --offen WURZEL=%s" % w_fedora,
                              "alpe einrichten WURZEL="]          # F2.4: unter Hyprland ohne Rückfrage
          and "Noch nicht getan (später von Hand):" in aus and not os.path.exists(fallen_protokoll),
          "K1 zu F2.1 (Fedora): am Terminal «j» – genau copr enable, dann install über sudo und dnf (Attrappen)",
          "rc %s\n%s\n%s" % (rc, ist, aus[-800:]))
    a0 = stand_attrappen()
    rc, aus = lauf(heim, "Hyprland", w_fedora, tty="j", extra={"ATTRAPPE_RPM_RC": "1", "ATTRAPPE_SUDO_RC_COPR": "1"})
    ist = [a for a in aufrufe(a0) if not a.startswith("rpm -q ")]
    check(rc == 1 and ist == ["sudo %s copr enable alpe-shell/alpe" % dnf] and "Paket nicht installiert" in aus,
          "K1 zu F2.1 (Fedora): scheitert copr enable, folgt kein install; Rückgabewert 1", "rc %s\n%s" % (rc, ist))

    # --ja am Terminal: die Frage nach dem Paket kommt trotzdem; «n» – nichts aufgerufen, Rückgabewert 1
    a0 = stand_attrappen()
    rc, aus = lauf(heim, "KDE", w_paru, "--ja", tty="n")
    check(rc == 1 and "Paket alpe-shell jetzt installieren (sudo fragt nach dem Passwort)? [j/N]" in aus
          and aufrufe(a0) == [] and "Das Paket alpe-shell fehlt noch" in aus,
          "K1 zu F2.1: mit --ja am Terminal fragt get.sh trotzdem nach dem Paket; «n» – nichts aufgerufen, Rückgabewert 1",
          "rc %s\n%s" % (rc, aus[-600:]))

    # ==== F2.2: Alpe 1.0 oder XDG ausserhalb von HOME – Halt vor dem Paket (Plan 6.4, PA3, B7 Weg (b)) ===============
    # Liste der Pakete von 1.0 gleich PAKETE_10 in tools/umzug.py
    import ast
    umzug_text = open(os.path.join(REPO, "tools", "umzug.py"), encoding="utf-8").read()
    m10 = re.search(r"^PAKETE_10 = (\{.*\})$", umzug_text, re.M)       # K6: fehlt sie, FEHLER statt Abbruch
    pakete_10 = ast.literal_eval(m10.group(1)) if m10 else {}
    get_text = open(GET, encoding="utf-8").read()
    in_get = {}
    for f in ("arch", "fedora"):           # fehlt die Liste, ist das ein FEHLER dieser Prüfung, kein Abbruch des Tests
        m = re.search(r"^    %s\) pakete_10=\(([^)]*)\) ;;$" % f, get_text, re.M)
        in_get[f] = tuple(m.group(1).split()) if m else None
    check(pakete_10 and in_get == {k: tuple(v) for k, v in pakete_10.items()},
          "F2.2: die Pakete von 1.0 in get.sh gleichen PAKETE_10 in tools/umzug.py", str(in_get) + str(pakete_10))

    def halt_fall(name, desktop, w, vorbereiten, extra=None, erwartet=""):
        h = baeume.neues_heim(PRAEFIX + "heim-")
        heime.append(h)
        vorbereitet = vorbereiten(h)
        # Plan 7.11 (D3.6, Regel für bestehende Tests): ein Merkmal von 1.0, nach dem get.sh nicht anhält (~/dux-shell, nur
        # in der Zeile «Merkmale von Alpe 1.0» genannt) – sonst hiesse eine einzelne Spur «DMS erkannt» (Fälle dazu bei D3.6)
        baeume.merkmal_setzen(h, "repo-dux-shell")
        zusatz = dict(vorbereitet) if isinstance(vorbereitet, dict) else {}
        zusatz.update(extra or {})
        ergebnisse = []
        for args, tty in ((("--check",), None), ((), None), ((), "j")):
            st_h = baeume.stand(h)
            a_ = stand_attrappen()
            rc_, aus_ = lauf(h, desktop, w, *args, tty=tty, extra=zusatz)
            neu_ = [a for a in aufrufe(a_) if not a.startswith("rpm -q ")]     # nur Lesendes (Fedora)
            ergebnisse.append((rc_, aus_, neu_, baeume.unterschiede(st_h, baeume.stand(h))))
        (rc_c, aus_c, n_c, u_c), (rc_o, aus_o, n_o, u_o), (rc_j, aus_j, n_j, u_j) = ergebnisse
        check(rc_c == 0 and "Probelauf: get.sh hielte hier an" in aus_c and rc_o == 1 and rc_j == 1
              and all(erwartet in a for a in (aus_c, aus_o, aus_j))
              and not any("Paket alpe-shell jetzt installieren" in a for a in (aus_c, aus_o, aus_j))
              and n_c == n_o == n_j == [] and u_c == u_o == u_j == [] and not os.path.exists(fallen_protokoll),
              "F2.2 (%s): Halt vor dem Paket – Probelauf nennt ihn (0), ohne Terminal und am Terminal mit «j» Rückgabewert "
              "1, keine Frage nach dem Paket, kein Paketbefehl, nichts geändert" % name,
              "%s\n---\n%s\n---\n%s\n%s" % (aus_c[-500:], aus_o[-300:], aus_j[-300:], (n_c, n_o, n_j, u_c, u_o, u_j)))

    halt_fall("Einstellungen von 1.0", "KDE", w_paru,
              lambda h: baeume.datei(h, ".config/dms/settings.json", "{}\n"),
              erwartet="Alpe 1.0 ist eingerichtet (~/.config/dms/settings.json)")
    w_dux = os.path.join(tmp, "wurzel-arch-dux")
    shutil.copytree(w_paru, w_dux, symlinks=True)
    baeume.datei(w_dux, "var/lib/pacman/local/dux-shell-git-1.0-1/desc",
                 "%NAME%\ndux-shell-git\n\n%PROVIDES%\ndux-shell=1.0\n")
    halt_fall("Paket von 1.0 über %PROVIDES%", "KDE", w_dux, lambda h: None, erwartet="Paket dux-shell")
    halt_fall("Paket dms unter Fedora", "Hyprland", w_fedora, lambda h: None,
              extra={"ATTRAPPE_RPM_RC": "1", "ATTRAPPE_RPM_RC_DMS": "0"}, erwartet="Paket dms")
    halt_fall("dms.service eingeschaltet", "KDE", w_paru,
              lambda h: baeume.verweis(h, ".config/systemd/user/graphical-session.target.wants/dms.service",
                                       "/usr/lib/systemd/user/dms.service"),
              erwartet="dms.service eingeschaltet")
    aussen = tempfile.mkdtemp(prefix=PRAEFIX + "aussen-", dir=baeume.TEMP)
    heime.append(aussen)
    halt_fall("XDG_STATE_HOME ausserhalb von HOME", "KDE", w_paru, lambda h: {"XDG_STATE_HOME": aussen},
              erwartet="XDG_STATE_HOME=%s ausserhalb von HOME" % aussen)

    # Nach dem Paket: «alpe umzug --offen» des Pakets (fester Pfad unter der Wurzel, Attrappe): 0 – Halt mit dem Hinweis
    # auf «alpe umzug»; 1 – weiter; 3 – Halt «nicht lesbar»; die Wurzel geht als ALPE_UMZUG_WURZEL mit
    w_alpe = os.path.join(tmp, "wurzel-arch-alpe")
    shutil.copytree(w_voll, w_alpe, symlinks=True)
    with open(os.path.join(w_alpe, "usr/bin/alpe"), "w", encoding="utf-8") as handle:
        handle.write('#!/bin/bash\necho "alpe $* WURZEL=$ALPE_UMZUG_WURZEL" >>"%s"\n'
                     '[ -n "${ATTRAPPE_ALPE_AUSGABE-}" ] && echo "$ATTRAPPE_ALPE_AUSGABE"\nexit "${ATTRAPPE_ALPE_RC:-0}"\n'
                     % attrappen_protokoll)
    os.chmod(os.path.join(w_alpe, "usr/bin/alpe"), 0o755)
    for rc_soll_offen, rc_soll, text in ((0, 1, "Alpe 1.0 ist eingerichtet und noch nicht auf 1.1 umgezogen – weiter mit: "
                                                "alpe umzug"),
                                         # 1: weiter – seit F2.4 zeigt Schritt 4 ohne Terminal nur (Rückgabewert 1)
                                         (1, 1, "kein Terminal – nicht ausgeführt: %s einrichten" % os.path.join(
                                             w_alpe, "usr/bin/alpe")),
                                         (3, 1, "Stand des Umzugs nicht lesbar («alpe umzug --offen» endete mit 3)")):
        h = baeume.neues_heim(PRAEFIX + "heim-")
        heime.append(h)
        a0 = stand_attrappen()
        rc, aus = lauf(h, "KDE", w_alpe, extra={"ATTRAPPE_ALPE_RC": str(rc_soll_offen),
                                                "ATTRAPPE_ALPE_AUSGABE": "Alpe 1.0 ist eingerichtet und noch nicht auf "
                                                                         "1.1 umgezogen" if rc_soll_offen == 0 else ""})
        check(rc == rc_soll and text in aus and aufrufe(a0) == ["alpe umzug --offen WURZEL=%s" % w_alpe]
              and not os.path.exists(fallen_protokoll),
              "F2.2: nach dem Paket «alpe umzug --offen» %d – %s" % (
                  rc_soll_offen, {0: "Halt mit dem Hinweis auf «alpe umzug» (1)", 1: "weiter (0)",
                                  3: "Halt, nichts eingerichtet (1)"}[rc_soll_offen]),
              "rc %s\n%s\n%s" % (rc, aufrufe(a0), aus[-600:]))

    # ---- Prüfung zu F2.2, K1: Absturz des Werkzeugs (1 mit Traceback) und fehlendes alpe nach dem Paket – Halt -------
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    rc, aus = lauf(h, "KDE", w_alpe, extra={"ATTRAPPE_ALPE_RC": "1",
                                            "ATTRAPPE_ALPE_AUSGABE": "Traceback (most recent call last):"})
    check(rc == 1 and "endete mit 1 (abgestürzt)" in aus and "alpe-shell ist installiert, nichts eingerichtet." in aus
          and "Weiter mit: alpe einrichten" not in aus,
          "K1 zu F2.2: stürzt «alpe umzug --offen» ab (1 mit Traceback), hält get.sh an statt weiterzumachen",
          "rc %s\n%s" % (rc, aus[-600:]))
    w_ohne_alpe = os.path.join(tmp, "wurzel-arch-ohne-alpe")
    shutil.copytree(w_voll, w_ohne_alpe, symlinks=True)
    os.remove(os.path.join(w_ohne_alpe, "usr/bin/alpe"))
    rc, aus = lauf(h, "KDE", w_ohne_alpe)
    check(rc == 1 and "Der Befehl alpe aus dem Paket fehlt" in aus and "Weiter mit: alpe einrichten" not in aus,
          "K1 zu F2.2: Paket installiert, aber kein <Wurzel>/usr/bin/alpe – Halt, nichts eingerichtet",
          "rc %s\n%s" % (rc, aus[-600:]))

    # ---- K3: Halt nach einem in diesem Lauf installierten Paket – eigene Meldung; im Probelauf mit installiertem Paket
    # «hielte an» und 0
    for rc_offen, text in ((0, "– weiter mit: alpe umzug"), (3, "endete mit 3")):
        h = baeume.neues_heim(PRAEFIX + "heim-")
        heime.append(h)
        a0 = stand_attrappen()
        rc, aus = lauf(h, "KDE", w_paru, tty="j", extra={"ATTRAPPE_ALPE_RC": str(rc_offen)})
        check(rc == 1 and text in aus and "alpe-shell ist installiert (in diesem Lauf), nichts eingerichtet." in aus
              and aufrufe(a0) == ["paru -S --needed alpe-shell", "alpe umzug --offen WURZEL=%s" % w_paru],
              "K3 zu F2.2: «j», Paket installiert, dann «--offen» %d – Halt mit «alpe-shell ist installiert (in diesem "
              "Lauf)»" % rc_offen, "rc %s\n%s\n%s" % (rc, aufrufe(a0), aus[-600:]))
    rc, aus = lauf(h, "KDE", w_alpe, "--check", extra={"ATTRAPPE_ALPE_RC": "0"})
    check(rc == 0 and "Probelauf: get.sh hielte hier an – nichts eingerichtet." in aus,
          "K3 zu F2.2: Probelauf mit installiertem Paket und «--offen» 0 – «hielte an», Rückgabewert 0", aus[-600:])

    # ---- K2: Abgleich mit dem Umzug im selben HOME – get.sh hält vor dem Paket genau dann, wenn «alpe umzug --offen» 0
    # liefert (Bäume von 1.0 aus tests/umzug_baeume.py und je ein Baum mit nur einem Merkmal); XDG gegen «--auskunft xdg»
    def umzug_rc(h, w, *args, extra=None):
        env = baeume.umgebung(h, "KDE", pfad_vorne=[fallen], extra=dict({"ALPE_UMZUG_WURZEL": w,
                                                                          "ALPE_UMZUG_NUR_TEMP": "1"}, **(extra or {})))
        p = subprocess.run([sys.executable, "-I", os.path.join(REPO, "tools", "umzug.py")] + list(args),
                           capture_output=True, text=True, timeout=120, env=env, stdin=subprocess.DEVNULL, cwd=h)
        return p.returncode

    def nur(rel, ziel=None, merkmal=True):
        def bauen(h):
            if ziel is None:
                baeume.datei(h, rel, "{}\n" if rel.endswith(".json") else "[Service]\n")
            else:
                baeume.verweis(h, rel, ziel)
            # Plan 7.11 (D3.3, Regel für bestehende Tests): dazu ein Merkmal von 1.0, nach dem get.sh hier nicht anhält
            # (~/dux-shell) – ohne Merkmal heisst die Spur «DMS erkannt» (seit D3.6 die Fälle «ohne Merkmal» unten)
            if merkmal:
                baeume.merkmal_setzen(h, "repo-dux-shell")
        return bauen
    faelle = [("Baum KDE (1.0)", lambda h: baeume.baue_kde(h, mit_umzug_ordner=False)),
              ("Baum Hyprland (1.0)", lambda h: baeume.baue_hyprland(h, mit_umzug_ordner=False)),
              ("nur Einstellungen", nur(".config/dms/settings.json")),
              ("nur Verweis in default.target.wants (verwaist)",
               nur(".config/systemd/user/default.target.wants/dms.service", "/nirgends/dms.service")),
              ("nur Drop-in", nur(".config/systemd/user/dms.service.d/eigen.conf")),
              # KA3 der Prüfung zum Nachtrag F2.2: *.wants ohne Target, settings.json als Ordner
              ("nur Verweis in x.service.wants (ohne Target)",
               nur(".config/systemd/user/x.service.wants/dms.service", "/nirgends/dms.service")),
              ("settings.json als Ordner", lambda h: os.makedirs(os.path.join(h, ".config/dms/settings.json"))),
              ("nichts von 1.0", lambda h: None),
              # T1 der Prüfung zu D3.3 (Plan 7.11, D3.6): dieselben Spuren ohne Merkmal – «DMS erkannt», beide ohne Halt
              # als 1.0 (rot auf dem Stand vor D3.6: dort hielt get.sh an, während «--offen» 1 sagt)
              ("nur Einstellungen, ohne Merkmal", nur(".config/dms/settings.json", merkmal=False)),
              ("nur Verweis in default.target.wants, ohne Merkmal",
               nur(".config/systemd/user/default.target.wants/dms.service", "/nirgends/dms.service", merkmal=False)),
              ("nur Drop-in, ohne Merkmal", nur(".config/systemd/user/dms.service.d/eigen.conf", merkmal=False))]
    abweichend = []
    for name, bauen in faelle:
        h = baeume.neues_heim(PRAEFIX + "heim-")
        heime.append(h)
        bauen(h)
        rc_u = umzug_rc(h, w_paru, "--offen")
        rc_g, aus_g = lauf(h, "KDE", w_paru, "--check")
        haelt = "Probelauf: get.sh hielte hier an" in aus_g
        ohne = name.endswith("ohne Merkmal")
        if haelt != (rc_u == 0) or rc_g != 0 or (ohne and ("DMS erkannt" not in aus_g or rc_u != 1)):
            abweichend.append((name, rc_u, rc_g, haelt))
    check(abweichend == [], "K2 zu F2.2, T1 zu D3.3: get.sh hält vor dem Paket genau dann, wenn «alpe umzug --offen» 0 "
                            "liefert (Bäume von 1.0, je eine Spur mit und ohne Merkmal, keine Spur); ohne Merkmal beide "
                            "«DMS erkannt»", abweichend)

    # Plan 7.11 (D3.6): get.sh auf den Bäumen mit reinem DMS (Weg 1 der Erhebung 4.1; rot auf dem Stand vor D3.6: dort Halt
    # «Alpe 1.0 ist eingerichtet»). Probelauf: Absatz «DMS erkannt», unter Hyprland mit dem Befehl zum Ausschalten (ohne --now;
    # seit Nr. 159 (6) nicht mehr unter KDE), unter KDE der
    # Satz zu «alpe kde ein», unter Hyprland die Startzeile von DMS; kein Halt, kein Rat zum Entfernen der Pakete, weiter bis
    # «4. Einrichten»; nichts geändert. Ohne Terminal: Rückgabewert 1, nichts geändert; am Terminal «n»: 1, «j»: weiter zum
    # Paket. Mit installiertem alpe-shell: nur ein Hinweis, keine Frage.
    d36 = []
    for sitzung, desktop in (("kde", "KDE"), ("hyprland", "Hyprland")):
        h = baeume.neues_heim(PRAEFIX + "heim-dms-")
        heime.append(h)
        baeume.baue_dms(h, sitzung)
        if sitzung == "hyprland":
            baeume.datei(h, ".config/hypr/autostart.conf", "exec-once = dms run\n")
        st = baeume.stand(h)
        rc_c, aus_c = lauf(h, desktop, w_paru, "--check")
        rc_o, aus_o = lauf(h, desktop, w_paru)
        rc_n, aus_n = lauf(h, desktop, w_paru, tty="n")
        st_n = baeume.stand(h)
        rc_j, aus_j = lauf(h, desktop, w_paru, tty="j")
        # nach dem Paket fragt get.sh «alpe umzug --offen» des Pakets (hier eine Attrappe) – auf diesem Baum sagt das echte
        # Werkzeug 1 (K8 in tests/test_umzug_merkmale.py), die Attrappe darum ebenso
        rc_a, aus_a = lauf(h, desktop, w_alpe, "--check", extra={"ATTRAPPE_ALPE_RC": "1"})
        fehler_d = []
        # D3.7 (Nachtrag zu Nr. 157, Weg (c)): die Sperre K16 von --aus-quelle neben DMS ist aufgehoben – der Probelauf
        # zeigt den Absatz «DMS erkannt» und die Frage, hält nicht an und ändert nichts (der ganze Weg samt «alpe entfernen
        # --alles» unten bei F2.6 bzw. in tests/test_entfernen.py)
        st_q = baeume.stand(h)
        a_q = stand_attrappen()
        rc_qc, aus_qc = lauf(h, desktop, w_paru, "--aus-quelle", "--check")
        if not (rc_qc == 0 and "gesperrt" not in aus_qc and "DMS erkannt, aber kein Merkmal von Alpe 1.0" in aus_qc
                and "fragte hier «Alpe neben DMS installieren?»" in aus_qc and "hielte hier an" not in aus_qc
                and aufrufe(a_q) == [] and baeume.unterschiede(st_q, baeume.stand(h)) == []):
            fehler_d.append(("--aus-quelle", rc_qc, aufrufe(a_q), aus_qc[-800:]))
        flach_c = " ".join(aus_c.split())
        if not (rc_c == 0 and "DMS erkannt, aber kein Merkmal von Alpe 1.0" in aus_c and "hielte hier an" not in aus_c
                and "Alpe 1.0 ist eingerichtet" not in aus_c
                and "pacman -R" not in aus_c and "2. Paket alpe-shell" in aus_c
                and "4. Einrichten" in aus_c and "fragte hier «Alpe neben DMS installieren?»" in aus_c):
            fehler_d.append(("Probelauf", rc_c, aus_c[-1500:]))
        # Plan 0.8 Nr. 159 (6): der Rat «systemctl --user disable dms.service» (mit dem Satz zu --now) nur unter Hyprland;
        # unter KDE fehlt er – dort schaltet Schritt 4 dms.service aus und hält fest, ob es eingeschaltet war (Nr. 159 (5); rot vor Nr. 159:
        # der Rat stand unter beiden Sitzungen)
        rat = "systemctl --user disable dms.service" in aus_c
        if sitzung == "hyprland" and not (rat and "--now" in aus_c):
            fehler_d.append(("Rat zum Ausschalten unter Hyprland fehlt (Nr. 159 (6))", aus_c[-800:]))
        if sitzung == "kde" and (rat or "mit --now endete" in aus_c):
            fehler_d.append(("Rat zum Ausschalten unter KDE (Nr. 159 (6))", aus_c[-800:]))
        if sitzung == "kde" and "Unter KDE schaltet Schritt 4 («alpe kde ein») dms.service aus" not in flach_c:
            fehler_d.append(("KDE-Satz", aus_c[-800:]))
        # Plan 0.8 Nr. 158 (3), eingeschränkt durch Nr. 159 (5): wie dms.service zurückkommt – nicht mehr «wieder
        # einschalten: systemctl --user enable dms.service» von Hand
        # Plan 0.8 Nr. 159 (5): festgehalten ist nur ja oder nein – der Satz sagt «nach [Install] der Unit» und verspricht
        # nicht mehr, den «Zustand vorher» festzuhalten (rot vor Nr. 159: «hält den Zustand vorher fest», ohne [Install])
        # 0.8 Nr. 162 (6), B-7 (b): «eingeschaltet war» nur einmal im Satz (rot vor B-7: zweimal)
        kde_satz = flach_c.split("Unter KDE schaltet Schritt 4", 1)[-1].split("wenn es das vorher war.", 1)[0]
        if sitzung == "kde" and ("«alpe kde aus» und «alpe entfernen» schalten es dann wieder ein (nach [Install] der Unit) "
                                 "und lassen plasmashell maskiert, wenn es das vorher war." not in flach_c
                                 or kde_satz.count("eingeschaltet war") != 1
                                 or "hält fest, ob es eingeschaltet war" not in flach_c
                                 or "hält den Zustand vorher fest" in flach_c
                                 or "wieder einschalten: systemctl --user enable dms.service" in flach_c):
            fehler_d.append(("KDE-Satz Nr. 158 (3), Nr. 159 (5)", aus_c[-800:]))
        if sitzung == "hyprland" and "autostart.conf: 1: exec-once = dms run" not in aus_c:
            fehler_d.append(("Startzeile", aus_c[-800:]))
        # Nr. 161 (4), K1 der Prüfung zu Teil 4, Gruppe 1: nur eine Zeile von DMS – Überschrift «von DMS», in beiden Zweigen
        # («DMS erkannt» und «Hinweis» mit installiertem alpe-shell)
        if sitzung == "hyprland" and not ("Startzeilen von DMS unter ~/.config/hypr" in aus_c
                                          and "Startzeilen von DMS unter ~/.config/hypr" in aus_a):
            fehler_d.append(("Überschrift «von DMS» (Nr. 161 (4))", aus_c[-800:], aus_a[-800:]))
        if not (rc_o == 1 and "Kein Terminal – get.sh fragt hier, ob Alpe neben DMS" in aus_o and "2. Paket" not in aus_o):
            fehler_d.append(("ohne Terminal", rc_o, aus_o[-600:]))
        if not (rc_n == 1 and "Alpe neben DMS installieren?" in aus_n and "2. Paket" not in aus_n
                and baeume.unterschiede(st, st_n) == []):
            fehler_d.append(("n", rc_n, aus_n[-600:], baeume.unterschiede(st, st_n)[:5]))
        if not ("Alpe neben DMS installieren?" in aus_j and "2. Paket alpe-shell" in aus_j):
            fehler_d.append(("j", rc_j, aus_j[-800:]))
        if not (rc_a == 0 and "Hinweis" in aus_a and "DMS erkannt, aber kein Merkmal" in aus_a
                and "Alpe neben DMS installieren?" not in aus_a and "hielte hier an" not in aus_a
                and "pacman -R" not in aus_a and "alpe doctor" not in aus_a):
            fehler_d.append(("alpe-shell installiert", rc_a, aus_a[-1200:]))
        if fehler_d:
            d36.append((sitzung, fehler_d))
    check(d36 == [], "D3.6: get.sh bei «DMS erkannt» (KDE und Hyprland) – Absatz statt Halt, Befehl zum Ausschalten ohne "
          "--now, KDE: Satz zu «alpe kde ein», Hyprland: Startzeile genannt; ohne Terminal 1, «n» 1 (nichts geändert), «j» "
          "weiter zum Paket; mit alpe-shell nur Hinweis, kein Rat zum Entfernen; --aus-quelle nicht mehr gesperrt (D3.7)", d36)

    # Plan 0.8 Nr. 160 (6), Nachtlauf vom 12.12.2026, Teil 3.2: «alpe doctor» nennt unter Hyprland bei «DMS erkannt» genau
    # die Startzeilen, die «get.sh --check» nennt – dieselbe Regel (tools/hypr-startzeilen.sh). Baum mit einem Ordner-Verweis
    # eine Ebene tief, einem Ordner-Verweis darin (dem folgt get.sh nicht), einem Verweis zurück nach hypr (dieselben
    # Dateien unter zweitem Weg), einer Startzeile «alpe start», einer auskommentierten Zeile und Sicherungen (*.vor-*,
    # .dms-backups). Rot vor Nr. 160 (6): doctor folgte mit grep -R jedem Verweis, nannte Dateien doppelt und nur «dms run».
    h = baeume.neues_heim(PRAEFIX + "heim-startzeilen-")
    heime.append(h)
    baeume.baue_dms(h, "hyprland")
    baeume.datei(h, ".config/hypr/autostart.conf", "exec-once = dms run\n# exec-once = dms run --alt\n")
    baeume.datei(h, ".config/hypr/start.lua", 'hl.exec_cmd("alpe start")\n')
    baeume.datei(h, ".config/hypr/autostart.conf.vor-alpe-get", "exec-once = dms run\n")
    baeume.datei(h, ".config/hypr/.dms-backups/2026-08-15/autostart.conf", "exec-once = dms run\n")
    baeume.datei(h, "dotfiles/extra/start.conf", "\n\nexec-once = dms run\n")
    baeume.datei(h, "dotfiles/tief/tief.conf", "exec-once = dms run\n")
    os.symlink(os.path.join(h, "dotfiles/tief"), os.path.join(h, "dotfiles/extra/tief"))
    os.symlink(os.path.join(h, "dotfiles/extra"), os.path.join(h, ".config/hypr/extra"))
    os.symlink(os.path.join(h, ".config/hypr"), os.path.join(h, ".config/hypr/zurueck"))
    rc_s, aus_s = lauf(h, "Hyprland", w_paru, "--check")
    zeilen_get, drin = [], False
    for z in aus_s.splitlines():
        if "zurück: get.sh --zurueck-start):" in z:
            drin = True
            continue
        if drin:
            if z.startswith("      ~/"):
                zeilen_get.append(z.strip())
            else:
                drin = False
    leer = os.path.join(tmp, "attrappen", "attrappe-leer")
    if not os.path.exists(leer):
        with open(leer, "w", encoding="utf-8") as handle:
            handle.write("#!/bin/bash\nexit 1\n")
        os.chmod(leer, 0o755)
    zusatz = dict(attrappen)
    zusatz.update({"ALPE_UMZUG_NUR_TEMP": "1", "ALPE_UMZUG_WURZEL": w_paru, "TMPDIR": baeume.TEMP,
                   "ALPE_DIENST": leer, "ALPE_PGREP": leer, "ALPE_JOURNALCTL": leer})
    env_d = baeume.umgebung(h, "Hyprland", pfad_vorne=[fallen], extra=zusatz)
    doc = subprocess.run(["bash", os.path.join(REPO, "tools", "alpe"), "doctor", "dienst"], capture_output=True, text=True,
                         timeout=120, env=env_d, stdin=subprocess.DEVNULL, cwd=h)
    # Nr. 161 (4) (Q4 (b)): doctor nennt «alpe start» als «Startzeile von Alpe» – verglichen werden beide Arten
    zeilen_doc = [re.split(r"Startzeile von (?:DMS|Alpe): ", z, maxsplit=1)[1].rsplit(" – ", 1)[0]
                  for z in doc.stdout.splitlines() if re.search(r"Startzeile von (?:DMS|Alpe): ", z)]
    check("Startzeilen von DMS und Alpe unter ~/.config/hypr" in aus_s
          and any('Startzeile von Alpe: ~/.config/hypr/start.lua: 1: hl.exec_cmd("alpe start")' in z
                  for z in doc.stdout.splitlines()),
          "Nr. 161 (4): get.sh nennt in der Überschrift, wen die Zeilen starten («von DMS und Alpe»), doctor die Zeile «alpe "
          "start» als «Startzeile von Alpe»", [aus_s[-900:], doc.stdout[-900:]])
    # K1 der Prüfung zu Teil 4, Gruppe 1: nur eine Zeile «alpe start» – Überschrift «von Alpe», im Zweig «DMS erkannt» und im
    # Zweig «Hinweis» (alpe-shell installiert, Attrappe «alpe umzug --offen» mit 1)
    h_a = baeume.neues_heim(PRAEFIX + "heim-startzeilen-alpe-")
    heime.append(h_a)
    baeume.baue_dms(h_a, "hyprland")
    baeume.datei(h_a, ".config/hypr/start.lua", 'hl.exec_cmd("alpe start")\n')
    rc_e, aus_e = lauf(h_a, "Hyprland", w_paru, "--check")
    rc_h, aus_h = lauf(h_a, "Hyprland", w_alpe, "--check", extra={"ATTRAPPE_ALPE_RC": "1"})
    check(rc_e == 0 and rc_h == 0 and "Startzeilen von Alpe unter ~/.config/hypr" in aus_e
          and "Startzeilen von Alpe unter ~/.config/hypr" in aus_h and "Hinweis" in aus_h
          and "Startzeilen von DMS" not in aus_e + aus_h,
          "K1 zu Teil 4 (Nr. 161 (4)): nur «alpe start» – Überschrift «Startzeilen von Alpe» in den Zweigen «DMS erkannt» und "
          "«Hinweis»", [rc_e, rc_h, aus_e[-700:], aus_h[-700:]])
    # K2 der Prüfung zu Teil 4, Gruppe 1: das Muster «dms … run» in tools/alpe (doctor) und get.sh (Überschrift) ist genau
    # der DMS-Zweig von START_RE aus tools/hypr-startzeilen.sh, mit denselben Rändern
    import re as re_k2  # noqa: E402
    start_re = re_k2.search(r"^START_RE='(.*)'$", open(os.path.join(REPO, "tools", "hypr-startzeilen.sh"),
                                                       encoding="utf-8").read(), re_k2.M).group(1)
    vorn = start_re[:start_re.index(")") + 1]
    hinten = start_re[start_re.rindex("(["):]
    soll_dms = vorn + start_re[len(vorn) + 1:-len(hinten) - 1].split("|")[0] + hinten
    ist_dms = [m for pfad in (os.path.join(REPO, "tools", "alpe"), GET)
               for m in re_k2.findall(r"dms_re='([^']*)'", open(pfad, encoding="utf-8").read())]
    check(len(ist_dms) == 2 and set(ist_dms) == {soll_dms} and soll_dms.startswith("(^|") and "dms(" in soll_dms,
          "K2 zu Teil 4: dms_re in tools/alpe und get.sh ist der DMS-Zweig von START_RE", [soll_dms, ist_dms])
    check(rc_s == 0 and "DMS erkannt (kein Alpe 1.0)" in doc.stdout and zeilen_get and zeilen_doc == zeilen_get
          and any("start.lua: 1: " in z for z in zeilen_get) and not any("tief" in z or "zurueck" in z for z in zeilen_doc)
          and len(set(zeilen_doc)) == len(zeilen_doc),
          "Nr. 160 (6): «alpe doctor» nennt unter Hyprland bei «DMS erkannt» genau die Startzeilen von «get.sh --check» "
          "(gleiche Reihenfolge; Ordner-Verweis eine Ebene, kein tieferer, Verweis zurück nach hypr nur einmal, auch «alpe "
          "start», keine Sicherung, keine auskommentierte Zeile)", [rc_s, zeilen_get, zeilen_doc, doc.stdout[-600:]])
    # K1 der Prüfung zu 3.2: nicht nur gleich, sondern genau die erwarteten Zeilen (direkte Pfade zuerst, dann der Weg durch
    # den Ordner-Verweis; Zeilennummer 3 in extra/start.conf)
    erwartet_z = ["~/.config/hypr/autostart.conf: 1: exec-once = dms run",
                  '~/.config/hypr/start.lua: 1: hl.exec_cmd("alpe start")',
                  "~/.config/hypr/extra/start.conf: 3: exec-once = dms run"]
    check(zeilen_get == erwartet_z, "K1 zu 3.2: «get.sh --check» nennt genau die erwarteten Startzeilen in dieser "
          "Reihenfolge", [zeilen_get, erwartet_z])
    # K2 der Prüfung zu 3.2: fehlt tools/hypr-startzeilen.sh neben tools/alpe, warnt doctor statt abzubrechen (Kopie von
    # tools/alpe und tools/umzug.py in einem eigenen Baum des Tests, ohne den Helfer)
    ohne = os.path.join(tmp, "baum-ohne-helfer")
    os.makedirs(os.path.join(ohne, "tools"), exist_ok=True)
    for name_t in ("alpe", "umzug.py"):
        shutil.copy2(os.path.join(REPO, "tools", name_t), os.path.join(ohne, "tools", name_t))
    doc2 = subprocess.run(["bash", os.path.join(ohne, "tools", "alpe"), "doctor", "dienst"], capture_output=True,
                          text=True, timeout=120, env=env_d, stdin=subprocess.DEVNULL, cwd=h)
    check("DMS erkannt (kein Alpe 1.0)" in doc2.stdout and "Startzeilen unter ~/.config/hypr nicht geprüft" in doc2.stdout
          and "Startzeile von DMS: " not in doc2.stdout and "Startzeile von Alpe: " not in doc2.stdout,   # K3 zu Teil 4
          "K2 zu 3.2: ohne tools/hypr-startzeilen.sh warnt doctor «nicht geprüft» und nennt keine Zeilen", doc2.stdout[-600:])

    abweichend = []
    for name, wert in (("aussen", aussen), ("innen", "{h}/.eigen"), ("relativ", "rel/x"), ("HOME/../x", "{h}/../x")):
        for var in ("XDG_CONFIG_HOME", "XDG_STATE_HOME", "XDG_CACHE_HOME", "XDG_DATA_HOME"):
            h = baeume.neues_heim(PRAEFIX + "heim-")
            heime.append(h)
            x = {var: wert.replace("{h}", h)}
            rc_u = umzug_rc(h, w_paru, "--auskunft", "xdg", extra=x)
            rc_g, aus_g = lauf(h, "KDE", w_paru, "--check", extra=x)
            haelt = "ausserhalb von HOME" in aus_g and "Probelauf: get.sh hielte hier an" in aus_g
            if haelt != (rc_u == 0):
                abweichend.append((name, var, rc_u, rc_g, haelt))
    check(abweichend == [], "K2 zu F2.2: XDG-Halt von get.sh gleich «alpe umzug --auskunft xdg» (vier Variablen; "
                            "aussen, innen, relativ, HOME/../x)", abweichend)
    # Plan 0.8 Nr. 160 (8): «Basisordner in einer Sicherung» (A1/A1b im Umzug) auch in der Kopie von get.sh – get.sh hält
    # vor dem Paket genau dann, wenn «alpe umzug --auskunft xdg» 0 liefert; dazu je ein Fall ohne Sicherung (rot vor Nr.
    # 160 (8): get.sh hielt bei keinem der Fälle mit Sicherung an)
    abweichend, gehalten = [], []

    def basis_fall(name):
        h = baeume.neues_heim(PRAEFIX + "heim-sich-")
        heime.append(h)
        x = {}
        if name == "config-verweis-sicherung":
            os.rename(os.path.join(h, ".config"), os.path.join(h, ".config.vor-phase-a"))
            os.symlink(os.path.join(h, ".config.vor-phase-a"), os.path.join(h, ".config"))
        elif name == "config-verweis-eigen":
            os.rename(os.path.join(h, ".config"), os.path.join(h, "dotfiles-config"))
            os.symlink(os.path.join(h, "dotfiles-config"), os.path.join(h, ".config"))
        elif name == "data-in-dms-backups":
            os.makedirs(os.path.join(h, ".dms-backups", "daten"))
            x["XDG_DATA_HOME"] = os.path.join(h, ".dms-backups", "daten")
        elif name == "state-bak":
            os.makedirs(os.path.join(h, ".local", "state.bak"))
            x["XDG_STATE_HOME"] = os.path.join(h, ".local", "state.bak")
        elif name == "local-verweis-aussen-vor-alpe":
            aussen_s = os.path.join(h + "-aussen", "lokal.vor-alpe")
            os.makedirs(aussen_s)
            heime.append(h + "-aussen")
            shutil.rmtree(os.path.join(h, ".local"), ignore_errors=True)
            os.symlink(aussen_s, os.path.join(h, ".local"))
        elif name == "cache-eigen":
            os.makedirs(os.path.join(h, ".cache-eigen"))
            x["XDG_CACHE_HOME"] = os.path.join(h, ".cache-eigen")
        # 3.8K (K8-1 der Prüfung zu Entscheid 8): je Musterart ein Fall – fester Pfad, Ordnername, Muster mit Stern in der
        # Mitte, Endung; Gegenfall Gross/klein (*.BAK zählt nicht, wie fnmatchcase); K8-3: XDG-Ordner = HOME selbst unter
        # einem Ordner *.bak (der Umzug hält nicht – «.»); K8-5: ~/.cache als Verweis auf sich selbst (kein Absturz)
        elif name == "state-fester-pfad":
            os.makedirs(os.path.join(h, ".local", "bin", "alpe.vorher", "s"))
            x["XDG_STATE_HOME"] = os.path.join(h, ".local", "bin", "alpe.vorher", "s")
        elif name == "cache-umzug-ordner":
            os.makedirs(os.path.join(h, ".config", "alpe", "umzug-1.1", "c"))
            x["XDG_CACHE_HOME"] = os.path.join(h, ".config", "alpe", "umzug-1.1", "c")
        elif name == "cache-layout-vorher":
            os.makedirs(os.path.join(h, "layout.vorher-7.json"))
            x["XDG_CACHE_HOME"] = os.path.join(h, "layout.vorher-7.json")
        elif name == "data-vor-undo":
            os.makedirs(os.path.join(h, "daten.vor-undo"))
            x["XDG_DATA_HOME"] = os.path.join(h, "daten.vor-undo")
        elif name == "cache-gross-BAK":
            os.makedirs(os.path.join(h, "cache.BAK"))
            x["XDG_CACHE_HOME"] = os.path.join(h, "cache.BAK")
        elif name == "config-gleich-home-unter-bak":
            h2 = os.path.join(h, "konto.bak")
            os.makedirs(os.path.join(h2, ".config"))
            heime.append(h2)
            return h2, {"XDG_CONFIG_HOME": h2}
        elif name == "cache-schleife":
            shutil.rmtree(os.path.join(h, ".cache"), ignore_errors=True)
            os.symlink(".cache", os.path.join(h, ".cache"))
        # KK-1 zu 3.8K (Nr. 161 (5), Teil 3.5 vom 13.12.2026): ein Pfadteil mit Zeilenumbruch unter *.bak (Python hält,
        # «read» las nur bis zum Umbruch); ein Ordner «*», während im Arbeitsordner (HOME) ein Eintrag *.bak liegt –
        # Globbing fände ihn und hielte zu Unrecht
        elif name == "cache-umbruch-bak":
            os.makedirs(os.path.join(h, "c\nx.bak"))
            x["XDG_CACHE_HOME"] = os.path.join(h, "c\nx.bak")
        elif name == "cache-stern":
            os.makedirs(os.path.join(h, "*", "c"))
            os.makedirs(os.path.join(h, "konto.bak"))
            x["XDG_CACHE_HOME"] = os.path.join(h, "*", "c")
        # Prüfung zu 3.5, N3: ein Verweis, dessen Name auf einen Zeilenumbruch endet, zeigt auf einen Ordner *.bak – «$(…)»
        # schnitt den Umbruch ab, get.sh prüfte «~/c» (gibt es nicht) und hielt nicht; Python hält
        elif name == "cache-verweis-umbruch":
            os.makedirs(os.path.join(h, "c.bak"))
            os.symlink(os.path.join(h, "c.bak"), os.path.join(h, "c\n"))
            x["XDG_CACHE_HOME"] = os.path.join(h, "c\n")
        return h, x

    basis_faelle = ("config-verweis-sicherung", "data-in-dms-backups", "state-bak", "local-verweis-aussen-vor-alpe",
                    "config-verweis-eigen", "cache-eigen", "state-fester-pfad", "cache-umzug-ordner", "cache-layout-vorher",
                    "data-vor-undo", "cache-gross-BAK", "config-gleich-home-unter-bak", "cache-schleife",
                    "cache-umbruch-bak", "cache-stern", "cache-verweis-umbruch")
    for name in basis_faelle:
        h, x = basis_fall(name)
        rc_u = umzug_rc(h, w_paru, "--auskunft", "xdg", extra=x)
        st = baeume.stand(h)
        rc_g, aus_g = lauf(h, "KDE", w_paru, "--check", extra=x)
        haelt = "liegt in einer Sicherung" in aus_g and "Probelauf: get.sh hielte hier an" in aus_g
        if haelt != (rc_u == 0) or rc_g != 0 or baeume.unterschiede(st, baeume.stand(h)):
            abweichend.append((name, rc_u, rc_g, haelt, aus_g[-500:]))
        if haelt:
            gehalten.append(name)
    check(abweichend == [] and sorted(gehalten) == sorted(["config-verweis-sicherung", "data-in-dms-backups", "state-bak",
                                                           "local-verweis-aussen-vor-alpe", "state-fester-pfad",
                                                           "cache-umzug-ordner", "cache-layout-vorher", "data-vor-undo",
                                                           "cache-umbruch-bak", "cache-verweis-umbruch"]),
          "Nr. 160 (8): get.sh hält bei einem Basisordner in einer Sicherung vor dem Paket an, genau wie «alpe umzug "
          "--auskunft xdg» (Verweis auf *.vor-phase-a, XDG in .dms-backups, *.bak, Verweis nach aussen in *.vor-alpe; "
          "KK-1: Pfadteil mit Umbruch unter *.bak, Ordner «*»; Gegenfälle Verweis/XDG auf eigene Ordner); Probelauf "
          "ändert nichts", [abweichend, gehalten])
    # Nr. 161 (5) (Q5 (b), Teil 3.5 vom 13.12.2026): beide Rückwege halten genau dann vor jeder Änderung an (Rückgabewert 1,
    # Baum samt Zeiten gleich, auch die Sicherung ausserhalb von HOME), wenn «alpe umzug --auskunft xdg» 0 liefert; sonst
    # tun sie ihre Arbeit. Je Fall liegt etwas bereit, das sie ändern würden: eine Startzeile mit der Marke und eine
    # Temp-Datei *.alpe-get.neu unter $CONFIG/hypr (--zurueck-start), eine Datei mit Eintrag in der Dateiliste unter
    # ~/.local (--aus-quelle --zurueck). Rot vor Nr. 161 (5): die Rückwege prüften nicht und schrieben in die Sicherung.
    # «Genau dann» gilt für diese Fälle, alle ohne XDG-Variable ausserhalb von HOME: bei einer solchen liefert «--auskunft
    # xdg» auch 0, die Rückwege halten dort aber nicht – wie der Rückweg des Umzugs, der nur basis_in_sicherung prüft
    # (Prüfung zu 3.5, Auflage 2).
    import hashlib  # noqa: E402
    liste_aq_rueck = os.path.join(".local", "share", "alpe", "aus-quelle-dateien")

    def lies_datei(pfad):
        try:
            return open(pfad, encoding="utf-8").read()
        except OSError:
            return ""
    abweichend_r, gehalten_r = [], []
    for name in basis_faelle:
        h, x = basis_fall(name)
        konf_basis = x.get("XDG_CONFIG_HOME", os.path.join(h, ".config"))
        os.makedirs(os.path.join(konf_basis, "hypr"), exist_ok=True)
        with open(os.path.join(konf_basis, "hypr", "hyprland.conf"), "w", encoding="utf-8") as f:
            f.write("# Testbaum\n# alpe-get: exec-once = dms run\n")
        with open(os.path.join(konf_basis, "hypr", "rest.alpe-get.neu"), "w", encoding="utf-8") as f:
            f.write("Rest eines abgebrochenen Laufs\n")
        os.makedirs(os.path.join(h, ".local", "bin"), exist_ok=True)
        os.makedirs(os.path.join(h, ".local", "share", "alpe"), exist_ok=True)
        with open(os.path.join(h, ".local", "bin", "aq-probe"), "w", encoding="utf-8") as f:
            f.write("probe\n")
        with open(os.path.join(h, liste_aq_rueck), "w", encoding="utf-8") as f:
            f.write("%s\tbin/aq-probe\n" % hashlib.sha256(b"probe\n").hexdigest())
        rc_u = umzug_rc(h, w_paru, "--auskunft", "xdg", extra=x)
        orte = [h] + ([h + "-aussen"] if os.path.isdir(h + "-aussen") else [])
        # Prüfung zu 3.5, N1/N4: zuerst beide Probeläufe – nie eine Änderung (Punkt 2.2, auch die Zeiten); im Haltfall
        # rc 1 und der Satz des Probelaufs, sonst rc 0
        st0 = [baeume.stand(o) for o in orte]
        rc_sc, aus_sc = lauf(h, "Hyprland", w_paru, "--zurueck-start", "--check", extra=x)
        rc_qc, aus_qc = lauf(h, "KDE", w_paru, "--aus-quelle", "--zurueck", "--check", extra=x)
        nach_c = [baeume.unterschiede(s, baeume.stand(o)) for s, o in zip(st0, orte)]
        probe_halt = [rc_sc == 1 and "Probelauf: der Rückweg hielte hier an, nichts geändert." in aus_sc,
                      rc_qc == 1 and "Probelauf: der Rückweg hielte hier an, nichts geändert." in aus_qc]
        if nach_c != [[]] * len(orte) or probe_halt != [rc_u == 0] * 2 or (rc_u != 0 and (rc_sc, rc_qc) != (0, 0)):
            abweichend_r.append((name, "Probelauf", rc_u, rc_sc, rc_qc, nach_c, aus_sc[-300:], aus_qc[-300:]))
        st = [baeume.stand(o) for o in orte]
        rc_s, aus_s = lauf(h, "Hyprland", w_paru, "--zurueck-start", extra=x)
        nach_s = [baeume.unterschiede(s, baeume.stand(o)) for s, o in zip(st, orte)]
        st2 = [baeume.stand(o) for o in orte]
        rc_q, aus_q = lauf(h, "KDE", w_paru, "--aus-quelle", "--zurueck", extra=x)
        nach_q = [baeume.unterschiede(s, baeume.stand(o)) for s, o in zip(st2, orte)]
        haelt_s = rc_s == 1 and "Rückweg angehalten, nichts geändert." in aus_s and "liegt in einer Sicherung" in aus_s
        haelt_q = rc_q == 1 and "Rückweg angehalten, nichts geändert." in aus_q and "liegt in einer Sicherung" in aus_q
        konf_nach = lies_datei(os.path.join(konf_basis, "hypr", "hyprland.conf"))
        gearbeitet_s = (rc_s == 0 and "\nexec-once = dms run\n" in konf_nach
                        and not os.path.exists(os.path.join(konf_basis, "hypr", "rest.alpe-get.neu")))
        gearbeitet_q = rc_q == 0 and not os.path.exists(os.path.join(h, ".local", "bin", "aq-probe"))
        soll = rc_u == 0
        if soll:
            gut = haelt_s and haelt_q and nach_s == [[]] * len(orte) and nach_q == [[]] * len(orte)
        else:
            gut = gearbeitet_s and gearbeitet_q and not haelt_s and not haelt_q
        if not gut:
            abweichend_r.append((name, rc_u, rc_s, rc_q, nach_s, nach_q, aus_s[-300:], aus_q[-300:]))
        if haelt_s and haelt_q:
            gehalten_r.append(name)
    check(abweichend_r == [] and sorted(gehalten_r) == sorted(gehalten),
          "Nr. 161 (5): --zurueck-start und --aus-quelle --zurueck halten bei einem Basisordner in einer Sicherung vor jeder "
          "Änderung an (rc 1, nichts geändert), genau wie «alpe umzug --auskunft xdg» und der Halt vor dem Paket; sonst "
          "setzen sie die Startzeile ein bzw. entfernen die Datei aus der Liste; je zuvor ein Probelauf ohne Änderung (rc 1 "
          "mit eigenem Satz beim Halt)", [abweichend_r, gehalten_r, gehalten])
    # Prüfung zu 3.5, N2: der Halt kommt vor dem Halt «noch eingerichtet» (rc 4) – ~/.config in einer Sicherung, darin
    # alpe.service eingeschaltet, dazu die Dateiliste: rc 1 mit dem Satz zur Sicherung, kein «noch eingerichtet», nichts
    # geändert
    h, x = basis_fall("config-verweis-sicherung")
    os.makedirs(os.path.join(h, ".config", "systemd", "user", "default.target.wants"), exist_ok=True)
    os.symlink("/usr/lib/systemd/user/alpe.service",
               os.path.join(h, ".config", "systemd", "user", "default.target.wants", "alpe.service"))
    os.makedirs(os.path.join(h, ".local", "bin"), exist_ok=True)
    os.makedirs(os.path.join(h, ".local", "share", "alpe"), exist_ok=True)
    with open(os.path.join(h, ".local", "bin", "aq-probe"), "w", encoding="utf-8") as f:
        f.write("probe\n")
    with open(os.path.join(h, liste_aq_rueck), "w", encoding="utf-8") as f:
        f.write("%s\tbin/aq-probe\n" % hashlib.sha256(b"probe\n").hexdigest())
    st = baeume.stand(h)
    rc_e, aus_e = lauf(h, "KDE", w_paru, "--aus-quelle", "--zurueck", extra=x)
    check(rc_e == 1 and "liegt in einer Sicherung" in aus_e and "noch eingerichtet" not in aus_e
          and baeume.unterschiede(st, baeume.stand(h)) == [],
          "Prüfung zu 3.5, N2: --aus-quelle --zurueck hält bei einem Basisordner in einer Sicherung vor dem Halt «noch "
          "eingerichtet» an (rc 1, nicht 4), nichts geändert", [rc_e, aus_e[-500:], baeume.unterschiede(st, baeume.stand(h))])
    # 3.8K, K8-1: die Muster von in_sicherung() in get.sh sind genau SCHUTZ_NAMEN aus tools/umzug.py (feste Pfade
    # «~/x» als «/x/*», Ordnernamen «x/» als «x») – kommt dort ein Name dazu, ist dieser Test rot
    import ast  # noqa: E402
    baum_u = ast.parse(open(os.path.join(REPO, "tools", "umzug.py"), encoding="utf-8").read())
    schutz = next((ast.literal_eval(k.value) for k in baum_u.body if isinstance(k, ast.Assign)
                   and any(getattr(t, "id", "") == "SCHUTZ_NAMEN" for t in k.targets)), ())
    soll = {"/%s/*" % n[2:] if n.startswith("~/") else n.rstrip("/") for n in schutz}
    get_text = open(GET, encoding="utf-8").read()
    rumpf = get_text.split("in_sicherung() {", 1)[-1].split("\n}\n", 1)[0]
    ist = {m for zeile in rumpf.splitlines() if ") return 0 ;;" in zeile
           for m in zeile.strip().split(")", 1)[0].split("|")}
    check(len(soll) >= 17 and ist == soll, "3.8K, K8-1: die Muster in get.sh (in_sicherung) sind genau SCHUTZ_NAMEN aus "
          "tools/umzug.py", [sorted(soll - ist), sorted(ist - soll)])
    # 3.8K, K8-2: liegt ~/.config in einer Sicherung, schreibt get.sh auch die Merkliste nicht nach (kein Schreiben in die
    # Sicherung, auch nicht das Entfernen von pakete.offen aus einem früheren Lauf); ohne --check, ohne Terminal
    h, x = basis_fall("config-verweis-sicherung")
    baeume.datei(h, ".config.vor-phase-a/alpe/pakete.offen", "kora-icon-theme\n")
    st = baeume.stand(h)
    rc_n, aus_n = lauf(h, "KDE", w_paru, extra=x)
    check(rc_n == 1 and "liegt in einer Sicherung" in aus_n and baeume.unterschiede(st, baeume.stand(h)) == [],
          "3.8K, K8-2: Basisordner in einer Sicherung – get.sh hält an und trägt die Merkliste nicht nach (nichts in der "
          "Sicherung geändert, pakete.offen bleibt)", [rc_n, aus_n[-500:], baeume.unterschiede(st, baeume.stand(h))])

    # ==== F2.3: empfohlene Pakete, Merkliste (Plan 6.4) ===============================================================
    def lies_text(pfad):
        try:
            return open(pfad, encoding="utf-8").read()
        except OSError:
            return None

    # Attrappen, die «installieren»: legen für jedes Paket nach --needed einen Eintrag in der Paketdatenbank der Wurzel an
    def installierend(name):
        pfad = os.path.join(tmp, "attrappen", "attrappe-%s-installiert" % name)
        with open(pfad, "w", encoding="utf-8") as handle:
            handle.write('#!/bin/bash\necho "%s $*" >>"%s"\nnach=0\nfor a in "$@"; do\n'
                         '    if [ "$nach" = 1 ]; then d="$ALPE_GET_WURZEL/var/lib/pacman/local/$a-1-1"; mkdir -p "$d"\n'
                         '        printf "%%%%NAME%%%%\\n%%s\\n" "$a" >"$d/desc"; fi\n'
                         '    [ "$a" = --needed ] && nach=1\ndone\nexit 0\n' % (name, attrappen_protokoll))
        os.chmod(pfad, 0o755)
        return pfad
    sudo_inst, paru_inst = installierend("sudo"), installierend("paru")
    w_opt = os.path.join(tmp, "wurzel-arch-optional")
    shutil.copytree(w_paru, w_opt, symlinks=True)
    baeume.datei(w_opt, "var/lib/pacman/local/alpe-shell-1.1-1/desc", "%NAME%\nalpe-shell\n")
    merk = ".config/alpe/pakete"
    neu_soll = ["python-h5py", "ffmpeg", "kitty", "fastfetch", "kwin-effects-better-blur-dx", "kwin-effect-rounded-corners"]

    # «j» bei allen drei Fragen: genau die neuen Pakete in der Merkliste, die alte Liste bleibt als Anfang
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    baeume.datei(h, merk, "alt-paket\n")
    w_j = os.path.join(tmp, "wurzel-arch-optional-j")
    shutil.copytree(w_opt, w_j, symlinks=True)
    a0 = stand_attrappen()
    rc, aus = lauf(h, "KDE", w_j, tty="j\nj\nj", extra={"ALPE_SUDO": sudo_inst, "ALPE_PARU": paru_inst})
    pacman = attrappen["ALPE_PACMAN"]
    check(rc == 0 and open(os.path.join(h, merk), encoding="utf-8").read() == "alt-paket\n" + "".join(p + "\n" for p in neu_soll)
          and not os.path.exists(os.path.join(h, merk + ".offen"))
          and aufrufe(a0) == ["alpe umzug --offen WURZEL=%s" % w_j, "sudo %s -S --needed python-h5py ffmpeg" % pacman,
                              "sudo %s -S --needed kitty fastfetch" % pacman,
                              "paru -S --needed kwin-effects-better-blur-dx kwin-effect-rounded-corners"],
          "F2.3: «j» – die neu installierten Pakete (auch die KWin-Effekte über paru) stehen danach in der Merkliste, die "
          "alte Liste bleibt als Anfang; kein Vermerk «offen» bleibt", "rc %s\n%s\n%s" % (
              rc, aufrufe(a0), (lies_text(os.path.join(h, merk)) if os.path.exists(os.path.join(h, merk)) else "")))

    # «n» – nichts installiert, Merkliste unverändert, Rückgabewert 0 (eine Entscheidung, kein Fehler)
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    st0 = baeume.stand(h)
    a0 = stand_attrappen()
    rc, aus = lauf(h, "KDE", w_opt, tty="n\nn\nn", extra={"ALPE_SUDO": sudo_inst, "ALPE_PARU": paru_inst})
    check(rc == 0 and aufrufe(a0) == ["alpe umzug --offen WURZEL=%s" % w_opt]
          and baeume.unterschiede(st0, baeume.stand(h)) == [],
          "F2.3: «n» bei den empfohlenen Paketen – nichts installiert, keine Merkliste, Rückgabewert 0", aus[-600:])
    # ohne Terminal (auch mit --ja) – nichts installiert, Rückgabewert 1
    for zusatz_arg in ((), ("--ja",)):
        a0 = stand_attrappen()
        rc, aus = lauf(h, "KDE", w_opt, *zusatz_arg, extra={"ALPE_SUDO": sudo_inst, "ALPE_PARU": paru_inst})
        check(rc == 1 and "Ohne Terminal nicht alles getan" in aus and aufrufe(a0) == ["alpe umzug --offen WURZEL=%s" % w_opt]
              and baeume.unterschiede(st0, baeume.stand(h)) == []
              # KB1: die Befehle stehen in der Ausgabe
              and "kein Terminal – nicht ausgeführt: %s %s -S --needed python-h5py ffmpeg" % (sudo_inst, attrappen["ALPE_PACMAN"]) in aus
              and "kein Terminal – nicht ausgeführt: %s %s -S --needed kitty fastfetch" % (sudo_inst, attrappen["ALPE_PACMAN"]) in aus
              and ("kein Terminal – nicht ausgeführt: %s -S --needed kwin-effects-better-blur-dx kwin-effect-rounded-corners"
                   % paru_inst) in aus,
              "F2.3: ohne Terminal%s fehlen empfohlene Pakete – nichts installiert, die Befehle gezeigt (KB1), Rückgabewert 1"
              % (" und mit --ja" if zusatz_arg else ""), aus[-900:])

    # Abbruch zwischen Paket und Eintrag: ein Vermerk «offen» aus einem früheren Lauf wird nachgetragen – nur, was jetzt
    # installiert ist, nie doppelt; der Probelauf schreibt nichts
    w_nach = os.path.join(tmp, "wurzel-arch-nachtragen")
    shutil.copytree(w_voll, w_nach, symlinks=True)
    baeume.datei(w_nach, "var/lib/pacman/local/ffmpeg-1-1/desc", "%NAME%\nffmpeg\n")
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    baeume.datei(h, merk + ".offen", "ffmpeg\nffmpeg\nnie-installiert\n")
    st_c = baeume.stand(h)
    rc_c, _aus = lauf(h, "KDE", w_nach, "--check")
    unveraendert_c = baeume.unterschiede(st_c, baeume.stand(h)) == []
    rc1, aus1 = lauf(h, "KDE", w_nach, tty="n")            # seit F2.4: Schritt 4 fragt am Terminal («n»)
    nach1 = lies_text(os.path.join(h, merk))
    baeume.datei(h, merk + ".offen", "ffmpeg\n")
    rc2, aus2 = lauf(h, "KDE", w_nach, tty="n")
    check(rc_c == 0 and unveraendert_c and rc1 == 0 and rc2 == 0 and nach1 == "ffmpeg\n"
          and lies_text(os.path.join(h, merk)) == "ffmpeg\n" and not os.path.exists(os.path.join(h, merk + ".offen")),
          "F2.3: ein abgebrochener Lauf wird nachgetragen – nur installierte Pakete, nie doppelt; der Probelauf schreibt "
          "nichts", "%s\n%s\n%s" % (nach1, aus1[-400:], aus2[-300:]))

    # ---- KA1 der Prüfung zum Nachtrag F2.2, Nr. 156 (2): Weg (c) – 1.1 installiert, von 1.0 liegt noch, was befund() als
    # erkannt zählt – Halt mit «alpe doctor» und dem Befehl zum Entfernen der Pakete von 1.0; kein Paketbefehl, kein «alpe
    # umzug --offen». Liegen nur Pakete von 1.0: kein Halt, ein Hinweis mit dem Befehl, get.sh läuft weiter
    w_c = os.path.join(tmp, "wurzel-arch-weg-c")
    shutil.copytree(w_opt, w_c, symlinks=True)
    baeume.datei(w_c, "var/lib/pacman/local/dux-shell-1.0-1/desc", "%NAME%\ndux-shell\n")
    halt_fall("Weg (c) Arch", "KDE", w_c, lambda h: baeume.datei(h, ".config/dms/settings.json", "{}\n"),
              erwartet="Alpe 1.1 (alpe-shell) ist installiert; von Alpe 1.0 liegt noch: ~/.config/dms/settings.json, "
                       "Paket dux-shell")
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    baeume.datei(h, ".config/dms/settings.json", "{}\n")
    baeume.merkmal_setzen(h, "repo-dux-shell")             # D3.6: Regel für bestehende Tests (wie halt_fall)
    a0 = stand_attrappen()
    rc, aus = lauf(h, "KDE", w_c)
    check(rc == 1 and "alpe doctor" in aus and "pacman -Rs --print dux-shell, dann: sudo pacman -Rns dux-shell" in aus
          and aufrufe(a0) == [],
          "KA1: Weg (c) unter Arch nennt «alpe doctor» und den Befehl zum Entfernen (zuerst anzeigen)", aus[-600:])
    halt_fall("Weg (c) Fedora", "Hyprland", w_fedora,
              lambda h: baeume.verweis(h, ".config/systemd/user/graphical-session.target.wants/dms.service",
                                       "/usr/lib/systemd/user/dms.service"),
              extra={"ATTRAPPE_RPM_RC": "1", "ATTRAPPE_RPM_RC_DMS": "0", "ATTRAPPE_RPM_RC_ALPE_SHELL": "0"},
              erwartet="Alpe 1.1 (alpe-shell) ist installiert; von Alpe 1.0 liegt noch: Paket dms, dms.service eingeschaltet")
    # Nr. 156 (2): nur Pakete von 1.0 – Hinweis mit dem Befehl, kein Halt; weiter mit «alpe umzug --offen» des Pakets
    nur_pakete = []
    for name, desktop, w, extra in (("Arch", "KDE", w_c, {}),
                                    ("Fedora", "Hyprland", w_fedora,
                                     {"ATTRAPPE_RPM_RC": "1", "ATTRAPPE_RPM_RC_DMS": "0",
                                      "ATTRAPPE_RPM_RC_ALPE_SHELL": "0"})):
        h = baeume.neues_heim(PRAEFIX + "heim-")
        heime.append(h)
        # D3.6 (Regel für bestehende Tests): nur Pakete und kein Merkmal hiesse «DMS erkannt» – mit einem Merkmal Reste von 1.0
        baeume.merkmal_setzen(h, "repo-dux-shell")
        a0 = stand_attrappen()
        rc_c, aus_c = lauf(h, desktop, w, "--check", extra=extra)
        rc, aus = lauf(h, desktop, w, extra=extra)
        befehl = ("pacman -Rs --print dux-shell, dann: sudo pacman -Rns dux-shell" if name == "Arch"
                  else "sudo dnf remove dms")
        ok = (rc_c == 0 and "von Alpe 1.0 liegen nur noch Pakete" in aus_c and befehl in aus_c
              and "Probelauf: get.sh hielte hier an" not in aus_c
              and "von Alpe 1.0 liegen nur noch Pakete" in aus and befehl in aus and "Nichts installiert, nichts eingerichtet" not in aus
              and "alpe umzug --offen WURZEL=%s" % w in aufrufe(a0))
        if not ok:
            nur_pakete.append((name, rc_c, rc, aufrufe(a0), aus_c[-500:], aus[-500:]))
    check(nur_pakete == [], "Nr. 156 (2): 1.1 installiert, von 1.0 nur Pakete – Hinweis mit dem Befehl (Arch zuerst anzeigen), "
                            "kein Halt; get.sh fragt weiter «alpe umzug --offen»", nur_pakete)
    # Nr. 157 (2): ein Paket von 1.0 nur über %PROVIDES% erkannt (dux-shell-git liefert dux-shell, dgop-bin liefert
    # dux-gop) – der Befehl nennt die liefernden Namen; im Halt steht, welches Paket was liefert
    w_prov = os.path.join(tmp, "wurzel-arch-weg-c-provides")
    shutil.copytree(w_opt, w_prov, symlinks=True)
    baeume.datei(w_prov, "var/lib/pacman/local/dux-shell-git-1.0-1/desc",
                 "%NAME%\ndux-shell-git\n\n%PROVIDES%\ndux-shell=1.0\n\n%DEPENDS%\ndux-gop\n")
    baeume.datei(w_prov, "var/lib/pacman/local/dgop-bin-1-1/desc", "%NAME%\ndgop-bin\n\n%PROVIDES%\ndux-gop\n")
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    baeume.merkmal_setzen(h, "repo-dux-shell")             # D3.6: Regel für bestehende Tests
    rc_p1, aus_p1 = lauf(h, "KDE", w_prov, "--check")
    baeume.datei(h, ".config/dms/settings.json", "{}\n")
    rc_p2, aus_p2 = lauf(h, "KDE", w_prov, "--check")
    check(rc_p1 == 0 and "pacman -Rs --print dux-shell-git dgop-bin, dann: sudo pacman -Rns dux-shell-git dgop-bin" in aus_p1
          and "--print dux-shell," not in aus_p1
          and rc_p2 == 0 and "Paket dux-shell-git (liefert dux-shell), Paket dgop-bin (liefert dux-gop)" in aus_p2
          and "pacman -Rs --print dux-shell-git dgop-bin" in aus_p2,
          "Nr. 157 (2): über %PROVIDES% erkannte Pakete von 1.0 – Hinweis und Halt nennen die Namen der liefernden Pakete "
          "(dux-shell-git, dgop-bin), wie der Umzug", "%s\n---\n%s" % (aus_p1[-600:], aus_p2[-600:]))
    # B5 der Prüfung zu Teil 3 vom 08.12.: unter Fedora zählt für «kora vorhanden» nur das Paket kora-icon-theme, ein
    # abgelegtes Thema nicht (wie N2 unter Arch)
    w_fk = os.path.join(tmp, "wurzel-fedora-kora-thema")
    shutil.copytree(w_fedora, w_fk, symlinks=True)
    baeume.datei(w_fk, "usr/share/icons/kora/index.theme", "[Icon Theme]\nName=kora\n")
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    rc_k1, aus_k1 = lauf(h, "Hyprland", w_fk, "--check", extra={"ATTRAPPE_RPM_RC": "1"})
    rc_k2, aus_k2 = lauf(h, "Hyprland", w_fk, "--check",
                         extra={"ATTRAPPE_RPM_RC": "1", "ATTRAPPE_RPM_RC_KORA_ICON_THEME": "0"})
    check(rc_k1 == 0 and "kora kommt mit dem Paket" in aus_k1 and "kora vorhanden" not in aus_k1
          and rc_k2 == 0 and "kora vorhanden (Paket kora-icon-theme)" in aus_k2,
          "B5: unter Fedora zählt nur das Paket kora-icon-theme (abgelegtes Thema: «kommt mit dem Paket»)",
          "%s\n---\n%s" % (aus_k1[-500:], aus_k2[-500:]))

    # ---- Nr. 156 (1), B7 Weg (b): Alpe 1.0 ohne 1.1 – mit ~/alpe als Repository «alpe update» dort; sonst der Paketbefehl
    # des Systems und danach «alpe umzug --check»
    halt_fall("1.0 mit ~/alpe als Repository", "KDE", w_paru,
              lambda h: (baeume.datei(h, ".config/dms/settings.json", "{}\n"),
                         baeume.datei(h, "alpe/.git/HEAD", "ref: refs/heads/main\n"),
                         # D3.7: ~/alpe zählt nur im Aufbau des Repositorys von 1.0
                         baeume._aufbau_10(h, "alpe")) and None,
              erwartet="Der Weg auf 1.1 ist der Umzug: «alpe update» in ~/alpe")
    halt_fall("1.0 ohne Repository (Arch)", "KDE", w_paru,
              lambda h: baeume.datei(h, ".config/dms/settings.json", "{}\n"),
              erwartet="Ohne Repository von 1.0 unter ~/alpe: zuerst das Paket alpe-shell installieren:")
    # N2 der Prüfung zu 7556f88: der Paketbefehl im Halt wie der Weg in Schritt 2 – mit paru ein Befehl, ohne AUR-Helfer
    # zuerst kora aus dem AUR
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    baeume.datei(h, ".config/dms/settings.json", "{}\n")
    baeume.merkmal_setzen(h, "repo-dux-shell")             # D3.6: Regel für bestehende Tests
    _rc, aus_p = lauf(h, "KDE", w_paru)
    _rc, aus_o = lauf(h, "KDE", w_ohne, extra={"ALPE_PKGBUILD_URL": "https://example.invalid/PKGBUILD"})
    check("      paru -S --needed alpe-shell\n" in aus_p and "makepkg" not in aus_p
          and "ohne AUR-Helfer: zuerst kora-icon-theme aus dem AUR (git clone https://aur.archlinux.org/kora-icon-theme.git, "
              "darin makepkg -si --asdeps), dann das PKGBUILD von https://example.invalid/PKGBUILD, darin makepkg -si" in aus_o,
          "Nr. 156 (1), N2: der Halt bei 1.0 nennt unter Arch den Paketbefehl wie Schritt 2 – mit paru einen Befehl, ohne "
          "AUR-Helfer zuerst kora aus dem AUR", "%s\n---\n%s" % (aus_p[-500:], aus_o[-600:]))
    halt_fall("1.0 ohne Repository (Fedora)", "Hyprland", w_fedora, lambda h: None,
              extra={"ATTRAPPE_RPM_RC": "1", "ATTRAPPE_RPM_RC_DMS": "0"},
              erwartet="sudo dnf copr enable alpe-shell/alpe, dann: sudo dnf install alpe-shell")
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    baeume.datei(h, ".config/dms/settings.json", "{}\n")
    baeume.merkmal_setzen(h, "repo-dux-shell")             # D3.6: Regel für bestehende Tests
    _rc, aus = lauf(h, "KDE", w_paru)
    check("Ohne Repository von 1.0 unter ~/alpe: zuerst das Paket alpe-shell installieren:" in aus
          and "danach zeigt «alpe umzug --check», was der Umzug täte" in aus and "alpe update" not in aus,
          "Nr. 156 (1): ohne Repository von 1.0 nennt der Halt nach dem Paketbefehl «alpe umzug --check», nicht «alpe "
          "update»", aus[-600:])

    # ---- KB2: Abbruch nach kora (Weg ohne AUR-Helfer), der nächste Lauf antwortet «n» beim Paket – kora steht danach in
    # der Merkliste (nachgetragen zu Beginn des Laufs, vor jedem Halt)
    mk_inst = os.path.join(tmp, "attrappen", "attrappe-makepkg-installiert")
    with open(mk_inst, "w", encoding="utf-8") as handle:
        handle.write('#!/bin/bash\necho "makepkg $*" >>"%s"\ncase " $* " in *" --asdeps "*)\n'
                     '    d="$ALPE_GET_WURZEL/var/lib/pacman/local/kora-icon-theme-1-1"; mkdir -p "$d"\n'
                     '    printf "%%%%NAME%%%%\\nkora-icon-theme\\n" >"$d/desc" ;;\nesac\nexit 0\n' % attrappen_protokoll)
    os.chmod(mk_inst, 0o755)
    w_k = os.path.join(tmp, "wurzel-arch-kora")
    shutil.copytree(w_ohne, w_k, symlinks=True)
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    extra_k = {"ALPE_GIT": klon, "ALPE_MAKEPKG": mk_inst, "ALPE_PKGBUILD_URL": "https://example.invalid/PKGBUILD"}
    rc1, aus1 = lauf(h, "KDE", w_k, tty="j", extra=dict(extra_k, ALPE_GET_ABBRUCH="2"))
    offen1 = lies_text(os.path.join(h, merk + ".offen"))
    rc2, aus2 = lauf(h, "KDE", w_k, tty="n", extra=extra_k)
    check(rc1 == 99 and "ABBRUCH (erzwungen) an Stelle 2: nach dem Paketbefehl (kora)" in aus1 and offen1 == "kora-icon-theme\n"
          and rc2 == 1 and lies_text(os.path.join(h, merk)) == "kora-icon-theme\n"
          and not os.path.exists(os.path.join(h, merk + ".offen")),
          "KB2 zu F2.3: Abbruch nach kora – der nächste Lauf (Antwort «n» beim Paket) trägt kora zu Beginn in die Merkliste "
          "nach", "%s\n---\n%s\n%s" % (aus1[-400:], aus2[-400:], (offen1, lies_text(os.path.join(h, merk)))))
    # Prüfung zu Teil 2 vom 09.12.2026 (Befund 2): ein Abbruch im Weg ohne AUR-Helfer lässt den Temp-Ordner mit kora nicht
    # liegen – TMPDIR ist dafür der eigene Temp-Ordner des Tests (HOME und Wurzel liegen darunter, ALPE_GET_NUR_TEMP)
    w_kt = os.path.join(tmp, "wurzel-arch-kora-temp")
    shutil.copytree(w_ohne, w_kt, symlinks=True)
    h_kt = tempfile.mkdtemp(prefix="heim-", dir=tmp)
    for sub in (".config", ".local/share", ".local/state", ".cache", "run"):
        os.makedirs(os.path.join(h_kt, sub), exist_ok=True)
    os.chmod(os.path.join(h_kt, "run"), 0o700)
    tmp_vor = {n for n in os.listdir(tmp) if n.startswith("tmp.")}
    rc_kt, aus_kt = lauf(h_kt, "KDE", w_kt, tty="j", extra=dict(extra_k, ALPE_GET_ABBRUCH="2", TMPDIR=tmp))
    tmp_neu_kt = sorted({n for n in os.listdir(tmp) if n.startswith("tmp.")} - tmp_vor)
    check(rc_kt == 99 and "ABBRUCH (erzwungen) an Stelle 2: nach dem Paketbefehl (kora)" in aus_kt and tmp_neu_kt == [],
          "Abbruch nach kora (Weg ohne AUR-Helfer): kein Temp-Ordner tmp.* bleibt unter TMPDIR", "%s\n%s" % (tmp_neu_kt,
                                                                                                        aus_kt[-400:]))

    # ---- KB3: Abbruch an jeder Stelle der Merkliste (nach dem Vermerk, nach dem Paketbefehl, zwischen pakete.neu und
    # Umbenennen, zwischen Umbenennen und Entfernen von pakete.offen) – der nächste Lauf trägt nach, nie doppelt, keine Reste
    ergebnis_kb3 = []
    for stelle in (1, 2, 3, 4):
        w_s = os.path.join(tmp, "wurzel-arch-abbruch-%d" % stelle)
        shutil.copytree(w_opt, w_s, symlinks=True)
        for prog in ("kitty", "fastfetch"):
            baeume.datei(w_s, "usr/bin/" + prog, "#!/bin/sh\nexit 0\n", 0o755)
        for pk in ("kwin-effects-better-blur-dx", "kwin-effect-rounded-corners"):
            baeume.datei(w_s, "var/lib/pacman/local/%s-1-1/desc" % pk, "%%NAME%%\n%s\n" % pk)
        h = baeume.neues_heim(PRAEFIX + "heim-")
        heime.append(h)
        baeume.datei(h, merk, "alt-paket")                 # ohne Zeilenende am Schluss (KB6)
        rc1, aus1 = lauf(h, "KDE", w_s, tty="j", extra={"ALPE_SUDO": sudo_inst, "ALPE_GET_ABBRUCH": str(stelle)})
        rc2, aus2 = lauf(h, "KDE", w_s, tty="n", extra={"ALPE_SUDO": sudo_inst})
        liste = lies_text(os.path.join(h, merk))
        reste = [n for n in os.listdir(os.path.join(h, ".config/alpe")) if n != "pakete"]
        # Stelle 1: nichts installiert – die alte Liste bleibt, wie sie war (ohne Zeilenende); sonst kommt es dazu
        soll = "alt-paket" if stelle == 1 else "alt-paket\npython-h5py\nffmpeg\n"
        if not (rc1 == 99 and ("an Stelle %d" % stelle) in aus1 and rc2 == 0 and liste == soll and reste == []):
            ergebnis_kb3.append((stelle, rc1, rc2, liste, reste, aus1[-200:]))
    check(ergebnis_kb3 == [], "KB3 zu F2.3: Abbruch an jeder der vier Stellen der Merkliste – der nächste Lauf trägt nach, nie "
                              "doppelt, keine Reste; eine alte Liste ohne Zeilenende bleibt als Anfang (KB6)", ergebnis_kb3)

    # ---- KB5: --ja am Terminal fragt bei den empfohlenen Paketen trotzdem; Enter heisst «nein»; ein Teil schon
    # installiert bzw. ein scheiternder Befehl; kora über makepkg in der Merkliste; Fedora
    for name, args, tty in (("--ja, «n»", ("--ja",), "n\nn\nn"), ("Enter", (), "\n\n\n")):
        h = baeume.neues_heim(PRAEFIX + "heim-")
        heime.append(h)
        a0 = stand_attrappen()
        rc, aus = lauf(h, "KDE", w_opt, *args, tty=tty, extra={"ALPE_SUDO": sudo_inst, "ALPE_PARU": paru_inst})
        check(rc == 0 and aus.count("Mit installieren? [j/N]") == 3 and aufrufe(a0) == ["alpe umzug --offen WURZEL=%s" % w_opt]
              and not os.path.exists(os.path.join(h, merk)),
              "KB5 zu F2.3: %s am Terminal – die Fragen kommen, nichts installiert, keine Merkliste" % name, aus[-600:])
    w_t = os.path.join(tmp, "wurzel-arch-teil")
    shutil.copytree(w_opt, w_t, symlinks=True)
    baeume.datei(w_t, "var/lib/pacman/local/ffmpeg-1-1/desc", "%NAME%\nffmpeg\n")      # schon installiert (Datenbank)
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    a0 = stand_attrappen()
    rc, aus = lauf(h, "KDE", w_t, tty="j\nn\nn", extra={"ALPE_SUDO": sudo_inst})
    check(rc == 0 and "sudo %s -S --needed python-h5py" % attrappen["ALPE_PACMAN"] in aufrufe(a0)
          and lies_text(os.path.join(h, merk)) == "python-h5py\n",
          "KB5 zu F2.3: ein empfohlenes Paket ist schon installiert – nur das neue im Befehl und in der Merkliste",
          "%s\n%s" % (aufrufe(a0), lies_text(os.path.join(h, merk))))
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    rc, aus = lauf(h, "KDE", w_opt, tty="j\nn\nn", extra={"ATTRAPPE_SUDO_RC": "1"})
    check(rc == 0 and "ohne – einzelne Funktionen fehlen dann" in aus and not os.path.exists(os.path.join(h, merk))
          and not os.path.exists(os.path.join(h, merk + ".offen")),
          "KB5 zu F2.3: scheitert der Paketbefehl, kommt nichts in die Merkliste und kein Vermerk bleibt", aus[-500:])
    w_k2 = os.path.join(tmp, "wurzel-arch-kora-voll")
    shutil.copytree(w_ohne, w_k2, symlinks=True)
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    rc, aus = lauf(h, "KDE", w_k2, tty="j\nn\nn\nn", extra=extra_k)
    check(rc == 0 and lies_text(os.path.join(h, merk)) == "kora-icon-theme\n",
          "KB5 zu F2.3: kora vom Weg ohne AUR-Helfer steht danach in der Merkliste", "%s\n%s" % (
              aus[-500:], lies_text(os.path.join(h, merk))))
    # Fedora: Attrappen sudo/rpm mit einer Liste installierter Pakete unter der Wurzel
    rpm_db = os.path.join(tmp, "attrappen", "attrappe-rpm-db")
    with open(rpm_db, "w", encoding="utf-8") as handle:
        handle.write('#!/bin/bash\necho "rpm $*" >>"%s"\n[ "$1" = -q ] && grep -Fqx -- "$2" "$ALPE_GET_WURZEL/rpm-db" 2>/dev/null\n'
                     % attrappen_protokoll)
    os.chmod(rpm_db, 0o755)
    sudo_dnf = os.path.join(tmp, "attrappen", "attrappe-sudo-dnf")
    with open(sudo_dnf, "w", encoding="utf-8") as handle:
        handle.write('#!/bin/bash\necho "sudo $*" >>"%s"\nnach=0\nfor a in "$@"; do\n'
                     '    [ "$nach" = 1 ] && echo "$a" >>"$ALPE_GET_WURZEL/rpm-db"\n    [ "$a" = install ] && nach=1\ndone\nexit 0\n'
                     % attrappen_protokoll)
    os.chmod(sudo_dnf, 0o755)
    w_f = os.path.join(tmp, "wurzel-fedora-optional")
    shutil.copytree(w_fedora, w_f, symlinks=True)
    baeume.datei(w_f, "rpm-db", "alpe-shell\n")
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    a0 = stand_attrappen()
    rc, aus = lauf(h, "Hyprland", w_f, tty="j\nj", extra={"ALPE_RPM": rpm_db, "ALPE_SUDO": sudo_dnf})
    befehle_f = [a for a in aufrufe(a0) if a.startswith("sudo ")]
    check(rc == 0 and lies_text(os.path.join(h, merk)) == "python3-h5py\nffmpeg-free\nslurp\nkitty\nfastfetch\n"
          and befehle_f == ["sudo %s install python3-h5py ffmpeg-free slurp" % attrappen["ALPE_DNF"],
                            "sudo %s install kitty fastfetch" % attrappen["ALPE_DNF"]],
          "KB5 zu F2.3 (Fedora), Nr. 156 (4): «j» – dnf install der empfohlenen Pakete ohne -y (dnf fragt selbst), danach "
          "genau diese in der Merkliste",
          "%s\n%s\n%s" % (befehle_f, lies_text(os.path.join(h, merk)), aus[-500:]))

    # ==== F2.4: Einrichten, Umschalten, Design; Startzeilen unter Hyprland mit Marke, Sicherung und Rückweg =========
    w4 = os.path.join(tmp, "wurzel-arch-einrichten")
    shutil.copytree(w_voll, w4, symlinks=True)
    baeume.datei(w4, "usr/bin/alpe-dienst", '#!/bin/bash\necho "alpe-dienst $*" >>"%s"\nexit 0\n' % attrappen_protokoll, 0o755)
    alpe4 = os.path.join(w4, "usr/bin/alpe")

    # D4.5 (Plan 7.12, P7, T33): unter Hyprland ruft Schritt 4 «alpe einrichten» am Terminal mit dem Terminal als Eingabe
    # (es fragt selbst; «--ja» gibt get.sh nicht weiter). Rückgabewert 3 (abgelehnt) und 4 (keine Konfiguration) sind
    # offen, kein Fehler; 1 ist ein Fehler. Die Antworten «n» gelten den Fragen von get.sh (einschalten, Design)
    # Plan 0.8 Nr. 158 (1) (H11 (b)): «Jetzt einschalten?» nur nach 0; sonst keine Frage, kein alpe-dienst, die Startzeilen
    # bleiben, und der Schluss nennt «zuerst alpe einrichten, dann alpe-dienst systemd enable» (rot vor Nr. 158 (1): dort
    # wurde gefragt, mit dem Hinweis K27)
    d45 = []
    folge = "zuerst /usr/bin/alpe einrichten, dann /usr/bin/alpe-dienst systemd enable"
    for args_d, rc_einr, erwartet_rc, im_schluss, warnung in (
            ((), "0", 0, None, False),
            (("--ja",), "0", 0, None, False),
            ((), "3", 0, "   " + folge, False),
            ((), "4", 0, "   Hyprland einmal starten (es legt ~/.config/hypr/hyprland.lua an), dann: " + folge, False),
            ((), "5", 0, "   " + folge, False),
            ((), "1", 1, "   " + folge, True)):
        h = baeume.neues_heim(PRAEFIX + "heim-")
        heime.append(h)
        merk_d = os.path.join(tmp, "stdin-merk-%d" % len(d45) + "-" + rc_einr + "-" + str(len(args_d)))
        a0 = stand_attrappen()
        rc, aus = lauf(h, "Hyprland", w4, *args_d, tty="n\nn",
                       extra={"ATTRAPPE_STDIN_MERK": merk_d, "ATTRAPPE_ALPE_RC_SONST": rc_einr})
        stdin_d = lies_text(merk_d) or ""
        schluss_d = aus.split("Noch nicht getan (später von Hand):")[-1] if "Noch nicht getan" in aus else ""
        ok_d = (rc == erwartet_rc and "alpe einrichten WURZEL=" in aufrufe(a0)
                and stdin_d.splitlines()[:2] == ["umzug kein-tty", "einrichten tty"]
                and (im_schluss is None or im_schluss.strip() in [z.strip() for z in schluss_d.splitlines()])
                and (im_schluss is not None or "/usr/bin/alpe einrichten" not in schluss_d)
                and (("«alpe einrichten» ging nicht ganz durch" in aus) == warnung))
        schluss_zeilen = [z.strip() for z in schluss_d.splitlines()]
        if rc_einr == "0":
            ok_d = ok_d and "Jetzt einschalten?" in aus and "Nicht eingeschaltet" not in aus
        else:
            # Nr. 158 (1): keine Frage, kein Aufruf von alpe-dienst, keine eigene Zeile «alpe einrichten» im Schluss
            ok_d = (ok_d and "Jetzt einschalten?" not in aus and "Nicht eingeschaltet" in aus
                    and not [a for a in aufrufe(a0) if a.startswith("alpe-dienst")]
                    and "/usr/bin/alpe einrichten" not in schluss_zeilen)
            if rc_einr == "1":
                # T54 der Prüfung zu D4.5N: nach einem Fehler der Verweis auf die Ausgabe oben
                ok_d = ok_d and "Nicht eingeschaltet – die Ausgabe von «alpe einrichten» oben prüfen." in aus
            else:
                ok_d = ok_d and "Alpe startet unter Hyprland erst, wenn «alpe einrichten» durch ist" in aus
        if not ok_d:
            d45.append((args_d, rc_einr, rc, stdin_d, aufrufe(a0), aus[-900:]))
    check(d45 == [],
          "D4.5 (P7, T33), Nr. 158 (1): Hyprland – «alpe einrichten» läuft am Terminal mit dem Terminal als Eingabe (auch mit "
          "--ja, das get.sh nicht weitergibt); «Jetzt einschalten?» nur nach 0; nach 3, 4, 5 und 1 keine Frage, kein "
          "alpe-dienst, im Schluss «zuerst alpe einrichten, dann alpe-dienst systemd enable» (Rückgabewert 0, nach 1 ein "
          "Fehler: 1)", d45)
    # Hinweis 7 der Prüfung zu Teil 0: DMS mit «dms setup» (require("dms.…") in hyprland.lua, «DMS erkannt») – «alpe
    # einrichten» endet mit 0, legt aber nichts an; get.sh fragt nicht und nennt «alpe umzug --von-dms»
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    baeume.baue_dms(h, "hyprland")
    a0 = stand_attrappen()
    rc, aus = lauf(h, "Hyprland", w4, tty="n\nn", extra={"ATTRAPPE_ALPE_RC_SONST": "0"})
    schluss_d = aus.split("Noch nicht getan (später von Hand):")[-1] if "Noch nicht getan" in aus else ""
    check(rc == 0 and "Jetzt einschalten?" not in aus and "mit «dms setup» eingerichtet" in aus
          and "zuerst /usr/bin/alpe umzug --von-dms (übernimmt die Einrichtung von DMS), dann /usr/bin/alpe-dienst systemd "
              "enable" in schluss_d
          and not [a for a in aufrufe(a0) if a.startswith("alpe-dienst")],
          "Nr. 158 (1), Hinweis 7: DMS mit «dms setup» unter Hyprland – keine Frage «Jetzt einschalten?», der Schluss nennt "
          "«alpe umzug --von-dms», dann «alpe-dienst systemd enable»", [rc, aufrufe(a0), aus[-1200:]])
    # Auflage K3 der Gruppenprüfung: auch der Probelauf zeigt im Fall «dms setup» kein Einschalten
    rc_c, aus_c = lauf(h, "Hyprland", w4, "--check")
    check(rc_c == 0 and "Probelauf: get.sh schaltete deshalb nicht ein" in aus_c and "systemd enable" not in
          aus_c.split("4. Einrichten")[-1].split("Fertig")[0].replace("zurück: alpe-dienst systemd disable", ""),
          "K3 (Nr. 158 (1)): Probelauf bei «dms setup» – kein «würde: … alpe-dienst systemd enable», Hinweis statt dessen",
          aus_c[-1200:])
    # Auflage K-a der Prüfung zu Teil 3: auch ohne Terminal nennt der Schluss bei «dms setup» «alpe umzug --von-dms»
    rc_o, aus_o = lauf(h, "Hyprland", w4)
    schluss_do = aus_o.split("Noch nicht getan (später von Hand):")[-1] if "Noch nicht getan" in aus_o else ""
    check(rc_o == 1 and "zuerst /usr/bin/alpe umzug --von-dms" in schluss_do and "zuerst /usr/bin/alpe einrichten" not in
          schluss_do, "K-a: «dms setup» unter Hyprland ohne Terminal – der Schluss nennt «alpe umzug --von-dms», nicht "
          "«zuerst alpe einrichten» (Rückgabewert 1)", aus_o[-1200:])
    # Auflage K1 der Gruppenprüfung: unter Hyprland ohne Terminal kein Einschalten, und der Schluss nennt die Folge
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    a0 = stand_attrappen()
    rc, aus = lauf(h, "Hyprland", w4)
    schluss_o = aus.split("Noch nicht getan (später von Hand):")[-1] if "Noch nicht getan" in aus else ""
    check(rc == 1 and "ohne Terminal lief «alpe einrichten» nicht" in aus and folge in schluss_o
          and "nicht ausgeführt: /usr/bin/alpe-dienst systemd enable" not in aus
          and not [a for a in aufrufe(a0) if a.startswith("alpe-dienst")],
          "K1 (Nr. 158 (1) «sonst»): Hyprland ohne Terminal – nicht eingeschaltet, der Schluss nennt «zuerst alpe einrichten, "
          "dann alpe-dienst systemd enable», Rückgabewert 1", aus[-1200:])
    # Plan 0.8 Nr. 159 (4): mit eigenen Startzeilen der Shell unter ~/.config/hypr behält der Schluss den Wortlaut der Folge
    # und hängt den Hinweis an, danach get.sh nochmals laufen zu lassen (rot vor Nr. 159: nur die Folge); die Startzeile
    # bleibt dabei unverändert. Ohne Startzeilen (oben, D4.5) steht die Folge allein in der Zeile.
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    baeume.datei(h, ".config/hypr/autostart.conf", "exec-once = dms run\n")
    vorher_s = lies_text(os.path.join(h, ".config/hypr/autostart.conf"))
    nochmals = ("; danach get.sh nochmals laufen lassen – es kommentiert die Startzeilen deiner bisherigen Shell unter "
                "~/.config/hypr aus (sonst starten beim nächsten Anmelden zwei Shells)")
    e4 = []
    for rc_einr, vor in (("3", ""), ("4", "Hyprland einmal starten (es legt ~/.config/hypr/hyprland.lua an), dann: ")):
        rc, aus = lauf(h, "Hyprland", w4, tty="n\nn", extra={"ATTRAPPE_ALPE_RC_SONST": rc_einr})
        schluss_s = aus.split("Noch nicht getan (später von Hand):")[-1] if "Noch nicht getan" in aus else ""
        if not (rc == 0 and (vor + folge + nochmals) in [z.strip() for z in schluss_s.splitlines()]
                and lies_text(os.path.join(h, ".config/hypr/autostart.conf")) == vorher_s):
            e4.append((rc_einr, rc, schluss_s[-700:]))
    check(e4 == [], "Nr. 159 (4): Hyprland mit eigener Startzeile, «alpe einrichten» nicht durch (3, 4) – der Schluss nennt "
                    "die Folge im bisherigen Wortlaut und den Hinweis, get.sh danach nochmals laufen zu lassen; die "
                    "Startzeile bleibt", e4)
    # Testlücken zu Nr. 159 (4) (Mac-Lauf vom 11.12., Nachtlauf vom 12.12.2026, Teil 3): (a) ohne Terminal mit eigener
    # Startzeile nennt der Schluss die Folge samt Hinweis (Rückgabewert 1); (b) bei «dms setup» mit Startzeile kein Hinweis –
    # dort übernimmt «alpe umzug --von-dms» die Startzeilen von DMS
    rc_o4, aus_o4 = lauf(h, "Hyprland", w4)
    schluss_o4 = aus_o4.split("Noch nicht getan (später von Hand):")[-1] if "Noch nicht getan" in aus_o4 else ""
    check(rc_o4 == 1 and (folge + nochmals) in [z.strip() for z in schluss_o4.splitlines()]
          and lies_text(os.path.join(h, ".config/hypr/autostart.conf")) == vorher_s,
          "Nr. 159 (4), Lücke 1: ohne Terminal mit eigener Startzeile – der Schluss nennt die Folge und den Hinweis "
          "«danach get.sh nochmals» (Rückgabewert 1), die Startzeile bleibt", [rc_o4, schluss_o4[-700:]])
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    baeume.baue_dms(h, "hyprland")
    baeume.datei(h, ".config/hypr/autostart.conf", "exec-once = dms run\n")
    rc_d4, aus_d4 = lauf(h, "Hyprland", w4, tty="n\nn", extra={"ATTRAPPE_ALPE_RC_SONST": "0"})
    schluss_d4 = aus_d4.split("Noch nicht getan (später von Hand):")[-1] if "Noch nicht getan" in aus_d4 else ""
    check(rc_d4 == 0 and "zuerst /usr/bin/alpe umzug --von-dms" in schluss_d4 and "danach get.sh nochmals" not in aus_d4,
          "Nr. 159 (4), Lücke 2: «dms setup» mit eigener Startzeile – der Schluss nennt «alpe umzug --von-dms», kein Hinweis "
          "«danach get.sh nochmals»", [rc_d4, schluss_d4[-700:]])
    # Auflage K2 der Gruppenprüfung: die Regel «dms setup» in get.sh (DMS_SETUP_RE) ist dieselbe wie requires() in
    # tools/hypr_einrichten.py – Vergleich an Beispielzeilen (die Datei legt der Test selbst an)
    import importlib.util  # noqa: E402
    spec = importlib.util.spec_from_file_location("hypr_einrichten_k2", os.path.join(REPO, "tools", "hypr_einrichten.py"))
    he = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(he)
    m_re = re.search(r'^DMS_SETUP_RE="(.*)"$', open(GET, encoding="utf-8").read(), re.M)
    zeilen_k2 = ['require("dms.binds")', '  require("dms/colors")', 'local x = require("dms.layout")', 'require("dms")',
                 'require( "dms.x" )', 'require ("dms.x")', 'require "dms.x"', '-- require("dms.binds")',
                 '  -- require("dms.binds")', 'require("dmsx.binds")', 'require("alpe.binds")', "require('dms.binds')"]
    k2 = []
    for z in zeilen_k2:
        erwartet_k2 = any(mod == "dms" or mod.startswith("dms.") for _nr, mod, _z in he.requires(z))
        datei_k2 = os.path.join(tmp, "k2-hyprland.lua")
        with open(datei_k2, "w", encoding="utf-8") as handle:
            handle.write(z + "\n")
        # die Zeile DMS_SETUP_RE=… aus get.sh wörtlich von bash auswerten lassen (wie get.sh selbst)
        r = subprocess.run(["bash", "-c", 'eval "$(grep -E "^DMS_SETUP_RE=" "$1")"; [ -n "${DMS_SETUP_RE:-}" ] || exit 2; '
                            'grep -vE "^[[:space:]]*--" "$2" | grep -qE "$DMS_SETUP_RE"', "k2", GET, datei_k2])
        if (r.returncode == 0) != erwartet_k2:
            k2.append((z, erwartet_k2, r.returncode))
    check(m_re is not None and k2 == [] and sum(1 for z in zeilen_k2 if any(
              m == "dms" or m.startswith("dms.") for _n, m, _z in he.requires(z))) >= 5,
          "K2: «dms setup» – DMS_SETUP_RE in get.sh entscheidet an %d Beispielzeilen wie requires() in "
          "tools/hypr_einrichten.py" % len(zeilen_k2), k2)

    # KDE, «j» bei allen drei Fragen: einrichten, kde ein --jetzt, design apply – in dieser Folge über /usr/bin/alpe
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    a0 = stand_attrappen()
    rc, aus = lauf(h, "KDE", w4, tty="j\nj\nj")
    check(rc == 0 and aufrufe(a0) == ["alpe umzug --offen WURZEL=%s" % w4, "alpe einrichten WURZEL=",
                                      "alpe kde ein --jetzt WURZEL=", "alpe einrichten WURZEL=",
                                      "alpe design apply --ja --variante kde WURZEL="]
          and "Einmal ab- und wieder anmelden" in aus and "Tastenkürzel: nach dem Anmelden" not in aus
          and not os.path.exists(fallen_protokoll),
          "F2.4 (KDE), Nr. 156 (5) B-1 (a): «j» – alpe einrichten, alpe kde ein --jetzt, danach nochmals alpe einrichten "
          "(Tastenkürzel), alpe design apply über den festen Pfad, dann der Schluss ohne den Hinweis auf die Tastenkürzel",
          "rc %s\n%s\n%s" % (rc, aufrufe(a0), aus[-600:]))
    # N1 der Prüfung zu 7556f88: «n» beim Einrichten, das Umschalten gelingt – kein «alpe einrichten» ohne Rückfrage; der
    # Schluss nennt es als offen samt den Tastenkürzeln, Rückgabewert 0 («n» ist kein Fehler)
    a0 = stand_attrappen()
    rc, aus = lauf(h, "KDE", w4, "--ohne-design", tty="n\nj")
    schluss = aus.split("Noch nicht getan (später von Hand):", 1)[-1]
    check(rc == 0 and aufrufe(a0) == ["alpe umzug --offen WURZEL=%s" % w4, "alpe kde ein --jetzt WURZEL="]
          # B5 (Nachtlauf vom 09.12.2026): nach «n» lief es nie – «ausführen», nicht mehr «nochmals ausführen»
          and "/usr/bin/alpe einrichten" in schluss and "Tastenkürzel: nach dem Umschalten «alpe einrichten» ausführen" in aus
          and "nochmals ausführen" not in aus and "Alpe läuft – «alpe einrichten» nochmals" not in aus,
          "N1 (Nr. 156 (5)): «n» beim Einrichten, Umschalten gelingt – kein «alpe einrichten» ohne Rückfrage; der Schluss "
          "nennt es als offen, Rückgabewert 0", "rc %s\n%s\n%s" % (rc, aufrufe(a0), aus[-600:]))
    # N1 (optional): der erste «alpe einrichten» scheitert, der erneute nach dem Umschalten geht durch – nicht mehr offen,
    # Rückgabewert 0
    merk_e = os.path.join(tmp, "einrichten-erst-gescheitert")
    a0 = stand_attrappen()
    rc, aus = lauf(h, "KDE", w4, "--ohne-design", tty="j\nj", extra={"ATTRAPPE_EINRICHTEN_ERST_MERK": merk_e})
    check(rc == 0 and os.path.exists(merk_e)
          and aufrufe(a0) == ["alpe umzug --offen WURZEL=%s" % w4, "alpe einrichten WURZEL=", "alpe kde ein --jetzt WURZEL=",
                              "alpe einrichten WURZEL="]
          and "Noch nicht getan" not in aus and "dann läuft Alpe vollständig" in aus,
          "N1: scheitert das erste «alpe einrichten» und geht das erneute nach dem Umschalten durch, ist nichts mehr offen "
          "(Rückgabewert 0)", "rc %s\n%s\n%s" % (rc, aufrufe(a0), aus[-600:]))
    # B-1 (a): scheitert das Umschalten, kein zweites «alpe einrichten»; der Schluss nennt beide als offen, Rückgabewert 1
    a0 = stand_attrappen()
    rc, aus = lauf(h, "KDE", w4, "--ohne-design", tty="n\nj", extra={"ATTRAPPE_ALPE_RC_SONST": "1"})
    schluss = aus.split("Noch nicht getan (später von Hand):", 1)[-1]
    check(rc == 1 and aufrufe(a0) == ["alpe umzug --offen WURZEL=%s" % w4, "alpe kde ein --jetzt WURZEL="]
          and "Noch nicht getan (später von Hand):" in aus and "/usr/bin/alpe einrichten" in schluss
          and "/usr/bin/alpe kde ein --jetzt" in schluss,
          "Nr. 156 (5), B-1 (a): scheitert «alpe kde ein --jetzt», ruft get.sh «alpe einrichten» nicht nochmals; der "
          "Schluss nennt Einrichten und Umschalten als offen, Rückgabewert 1", "rc %s\n%s\n%s" % (rc, aufrufe(a0), aus[-600:]))
    # ohne Terminal: nur gezeigt, Rückgabewert 1; --ohne-design: kein Design
    a0 = stand_attrappen()
    rc, aus = lauf(h, "KDE", w4)
    check(rc == 1 and aufrufe(a0) == ["alpe umzug --offen WURZEL=%s" % w4]
          and all("kein Terminal – nicht ausgeführt: %s %s" % (alpe4, b) in aus
                  for b in ("einrichten", "kde ein --jetzt", "design apply --ja --variante kde")),
          "F2.4 (KDE): ohne Terminal werden Einrichten, Umschalten und Design nur gezeigt, Rückgabewert 1", aus[-800:])
    a0 = stand_attrappen()
    rc, aus = lauf(h, "KDE", w4, "--ohne-design", tty="j\nj")
    check(rc == 0 and "alpe design apply --ja --variante kde WURZEL=" not in aufrufe(a0) and "übersprungen (--ohne-design)" in aus,
          "F2.4: --ohne-design – kein Design", "%s\n%s" % (aufrufe(a0), aus[-400:]))

    # Hyprland: Startzeilen in hyprland.conf und Lua, eine Kommentarzeile und eine Sicherung bleiben
    konf_h = "monitor = , preferred, auto, 1\nexec-once = dms run\n# exec-once = dms run (Kommentar)\nbind = SUPER, Q, exec, kitty\n"
    lua_h = '-- Autostart (Testbaum)\nhl.exec_cmd("dms run")\nhl.exec_cmd("alpe start")\n'

    def hypr_heim():
        h_ = baeume.neues_heim(PRAEFIX + "heim-")
        heime.append(h_)
        baeume.datei(h_, ".config/hypr/hyprland.conf", konf_h)
        baeume.datei(h_, ".config/hypr/autostart.lua", lua_h)
        baeume.datei(h_, ".config/hypr/hyprland.conf.vor-alpe", "exec-once = dms run\n")
        return h_
    konf_aus = konf_h.replace("\nexec-once = dms run\n", "\n# alpe-get: exec-once = dms run\n")
    lua_aus = '-- Autostart (Testbaum)\n-- alpe-get: hl.exec_cmd("dms run")\n-- alpe-get: hl.exec_cmd("alpe start")\n'

    def hypr_lies(h_):
        return tuple(lies_text(os.path.join(h_, ".config/hypr", n)) for n in (
            "hyprland.conf", "autostart.lua", "hyprland.conf.vor-alpe", "hyprland.conf.vor-alpe-get", "autostart.lua.vor-alpe-get"))

    def reste(h_):
        return [n for n in os.listdir(os.path.join(h_, ".config/hypr")) if n.endswith(".alpe-get.neu")]
    h = hypr_heim()
    st0 = baeume.stand(h)
    rc_c, aus_c = lauf(h, "Hyprland", w4, "--check")
    unveraendert = baeume.unterschiede(st0, baeume.stand(h)) == []
    a0 = stand_attrappen()
    rc, aus = lauf(h, "Hyprland", w4, tty="j")
    nach = hypr_lies(h)
    check(rc_c == 0 and unveraendert and "würde in ~/.config/hypr/hyprland.conf auskommentieren:" in aus_c
          and rc == 0 and aufrufe(a0) == ["alpe umzug --offen WURZEL=%s" % w4, "alpe einrichten WURZEL=",
                                          "alpe-dienst systemd enable"]
          and nach == (konf_aus, lua_aus, "exec-once = dms run\n", konf_h, lua_h) and reste(h) == [],
          "F2.4 (Hyprland): Probelauf zeigt die Startzeilen und ändert nichts; «j» – alpe-dienst systemd enable, die "
          "Startzeilen (conf und Lua, auch «alpe start») mit Marke auskommentiert, Kommentar und Sicherung .vor-alpe "
          "unberührt, Sicherungen .vor-alpe-get gleich dem Stand vorher", "rc %s\n%s\n%s\n%s" % (
              rc, aufrufe(a0), nach, aus[-800:]))
    rc_z, aus_z = lauf(h, "Hyprland", w4, "--zurueck-start")
    nach_z = hypr_lies(h)
    rc_2, aus_2 = lauf(h, "Hyprland", w4, tty="j")
    check(rc_z == 0 and nach_z[:2] == (konf_h, lua_h) and nach_z[3:] == (konf_h, lua_h)
          and rc_2 == 0 and hypr_lies(h) == (konf_aus, lua_aus, "exec-once = dms run\n", konf_h, lua_h),
          "F2.4: --zurueck-start setzt genau die Zeilen mit der Marke wieder ein; ein zweiter Lauf kommentiert erneut aus, "
          "die vorhandene Sicherung bleibt", "%s\n%s\n%s" % (nach_z, aus_z[-400:], aus_2[-400:]))
    # Datei zwischen Lesen und Schreiben geändert: nichts geschrieben (Rückgabewert 0, Warnung), die fremde Zeile bleibt
    h = hypr_heim()
    rc, aus = lauf(h, "Hyprland", w4, tty="j", extra={"ALPE_GET_STOEREN": "# fremd"})
    check("wurde seit dem Lesen geändert – nichts geschrieben" in aus and lies_text(os.path.join(h, ".config/hypr/hyprland.conf"))
          == konf_h + "# fremd\n" and reste(h) == [],
          "F2.4: ändert sich die Datei zwischen Lesen und Umbenennen, schreibt get.sh nichts (die fremde Änderung bleibt)",
          aus[-500:])
    # erzwungene Abbrüche an jeder Stelle der Startzeilen: fortgesetzt bzw. zurückgenommen – keine Reste, kein doppeltes
    # Auskommentieren
    fehler4 = []
    # je Datei drei Stellen (C2: Sicherung als Temp-Datei vor dem Verknüpfen; Sicherung da; Temp-Datei geschrieben)
    for stelle in (1, 2, 3, 4, 5, 6):
        for weiter in ("fortsetzen", "zurueck"):
            h = hypr_heim()
            rc1, aus1 = lauf(h, "Hyprland", w4, tty="j", extra={"ALPE_GET_ABBRUCH": str(stelle)})
            if weiter == "fortsetzen":
                rc2, aus2 = lauf(h, "Hyprland", w4, tty="j")
                ok = rc2 == 0 and hypr_lies(h)[:2] == (konf_aus, lua_aus)
            else:
                rc2, aus2 = lauf(h, "Hyprland", w4, "--zurueck-start")
                ok = rc2 == 0 and hypr_lies(h)[:2] == (konf_h, lua_h)
            if not (rc1 == 99 and ok and reste(h) == [] and hypr_lies(h)[2] == "exec-once = dms run\n"):
                fehler4.append((stelle, weiter, rc1, rc2, hypr_lies(h)[:2], reste(h), aus2[-400:]))
    check(fehler4 == [], "F2.4: Abbruch an jeder Stelle (Sicherung, Temp-Datei; beide Dateien) – fortgesetzt bzw. "
                         "zurückgenommen, keine Reste, nichts doppelt", fehler4)

    # ---- Nachtrag F2.4, Auflagen der Prüfung ------------------------------------------------------------------------
    # (2) Startzeilen bleiben unberührt bei «n», scheiterndem enable, ohne Terminal (dazu Rückgabewert 1)
    unberuehrt = []
    for name, tty, extra in (("n", "n", {}), ("enable scheitert", "j", {"ALPE_DIENST_RC": "1"}), ("ohne Terminal", None, {})):
        h = hypr_heim()
        if extra:
            baeume.datei(w4, "usr/bin/alpe-dienst", '#!/bin/bash\necho "alpe-dienst $*" >>"%s"\nexit 1\n' % attrappen_protokoll,
                         0o755)
        rc, aus = lauf(h, "Hyprland", w4, tty=tty)
        if extra:
            baeume.datei(w4, "usr/bin/alpe-dienst", '#!/bin/bash\necho "alpe-dienst $*" >>"%s"\nexit 0\n' % attrappen_protokoll,
                         0o755)
        soll_rc = 0 if name == "n" else 1           # Frage B (Weg b): ein gescheiterter Befehl endet mit 1
        if not (hypr_lies(h)[:2] == (konf_h, lua_h) and hypr_lies(h)[3] is None and rc == soll_rc):
            unberuehrt.append((name, rc, hypr_lies(h)[:4], aus[-300:]))
    check(unberuehrt == [], "Nachtrag F2.4 (2): Startzeilen bleiben bei «n», scheiterndem «alpe-dienst systemd enable» und "
                            "ohne Terminal (Rückgabewert 1) unberührt, keine Sicherung", unberuehrt)
    # (1) gescheitertes Auskommentieren (fremde Änderung) – Rückgabewert 1, Schlusstext nennt die zwei Shells
    h = hypr_heim()
    rc, aus = lauf(h, "Hyprland", w4, tty="j", extra={"ALPE_GET_STOEREN": "# fremd"})
    check(rc == 1 and "laufen bis dahin zwei" in aus,
          "Nachtrag F2.4 (1): gelingt das Auskommentieren nicht, endet get.sh mit 1 und nennt die zwei Shells", aus[-500:])
    # (3) Hin- und Rückweg bytegleich – Datei ohne Zeilenende am Schluss bzw. mit Leerzeilen am Schluss
    bytegleich = []
    for name, inhalt in (("ohne Zeilenende", "monitor = , preferred, auto, 1\nexec-once = dms run"),
                         ("Leerzeilen am Schluss", "exec-once = dms run\nbind = SUPER, Q, exec, kitty\n\n\n")):
        h = baeume.neues_heim(PRAEFIX + "heim-")
        heime.append(h)
        baeume.datei(h, ".config/hypr/hyprland.conf", inhalt)
        r1, a1 = lauf(h, "Hyprland", w4, tty="j")
        zwischen = lies_text(os.path.join(h, ".config/hypr/hyprland.conf"))
        r2, a2 = lauf(h, "Hyprland", w4, "--zurueck-start")
        if not (r1 == 0 and "# alpe-get: exec-once = dms run" in zwischen and r2 == 0
                and lies_text(os.path.join(h, ".config/hypr/hyprland.conf")) == inhalt):
            bytegleich.append((name, r1, r2, zwischen, lies_text(os.path.join(h, ".config/hypr/hyprland.conf"))))
    check(bytegleich == [], "Nachtrag F2.4 (3): Hin- und Rückweg stellen die Datei bytegleich her (ohne Zeilenende, "
                            "Leerzeilen am Schluss)", bytegleich)
    # (4) eine vorhandene, abweichende Sicherung .vor-alpe-get bleibt bytegleich (Inhalt, Inode, Zeit)
    h = hypr_heim()
    baeume.datei(h, ".config/hypr/hyprland.conf.vor-alpe-get", "# ältere Sicherung (Testbaum)\n")
    st_s = baeume.stand(h, [".config/hypr/hyprland.conf.vor-alpe-get"])
    rc, aus = lauf(h, "Hyprland", w4, tty="j")
    check(rc == 0 and baeume.unterschiede(st_s, baeume.stand(h, [".config/hypr/hyprland.conf.vor-alpe-get"])) == []
          and hypr_lies(h)[0] == konf_aus,
          "Nachtrag F2.4 (4): eine vorhandene, abweichende Sicherung .vor-alpe-get bleibt bytegleich (Inhalt, Inode, Zeit)",
          aus[-400:])
    # (5) Verweis und schreibgeschützte Datei – nur genannt, nicht ersetzt, Rückgabewert 1
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    baeume.datei(h, "dotfiles/hyprland.conf", konf_h)
    baeume.verweis(h, ".config/hypr/hyprland.conf", os.path.join(h, "dotfiles/hyprland.conf"))
    baeume.datei(h, ".config/hypr/start.conf", "exec-once = alpe start\n", 0o444)
    rc, aus = lauf(h, "Hyprland", w4, tty="j")
    check(rc == 1 and os.path.islink(os.path.join(h, ".config/hypr/hyprland.conf"))
          and lies_text(os.path.join(h, "dotfiles/hyprland.conf")) == konf_h
          and lies_text(os.path.join(h, ".config/hypr/start.conf")) == "exec-once = alpe start\n"
          and aus.count("ist ein Verweis (auch über einen Ordner), ein Hardlink oder schreibgeschützt – bitte von Hand "
                        "umstellen") == 2,
          "Nachtrag F2.4 (5): ein Verweis bleibt Verweis (Ziel unverändert), eine schreibgeschützte Datei unverändert – "
          "nur genannt, Rückgabewert 1", aus[-600:])
    # (6) Lua nur vollständige Anweisungen; (8) «alpe-dienst run» wird erkannt
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    lua_mehr = ('hl.on("hyprland.start", function()\n\thl.exec_cmd("alpe-dienst run")\nend)\n'
                'hl.on("x", function() hl.exec_cmd("dms run") end)\nhl.exec_cmd(\n  "dms run"\n)\n')
    baeume.datei(h, ".config/hypr/hyprland.lua", lua_mehr)
    rc, aus = lauf(h, "Hyprland", w4, tty="j")
    nach_lua = lies_text(os.path.join(h, ".config/hypr/hyprland.lua"))
    check(rc == 1 and '\t-- alpe-get: hl.exec_cmd("alpe-dienst run")' not in nach_lua
          and '-- alpe-get: \thl.exec_cmd("alpe-dienst run")' in nach_lua
          and 'hl.on("x", function() hl.exec_cmd("dms run") end)' in nach_lua and '\n  "dms run"\n' in nach_lua
          and "keine einzelne Anweisung – bitte von Hand auskommentieren" in aus,
          "Nachtrag F2.4 (6, 8): in Lua nur hl.exec_cmd(\"…\") allein in der Zeile (auch «alpe-dienst run») auskommentiert; "
          "Aufrufe mitten in einer Zeile oder über mehrere Zeilen nur genannt, Rückgabewert 1", nach_lua + aus[-500:])
    # (9) KDE «n» (Rückgabewert 0) und scheiternder Befehl (1, Frage B Weg b) – der Schluss nennt die offenen Befehle
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    rc_n, aus_n = lauf(h, "KDE", w4, tty="n\nn\nn")
    rc_f, aus_f = lauf(h, "KDE", w4, tty="j\nj\nj", extra={"ATTRAPPE_ALPE_RC_SONST": "1"})
    check(rc_n == 0 and "Noch nicht getan (später von Hand):" in aus_n and "/usr/bin/alpe kde ein --jetzt" in aus_n
          and rc_f == 1 and "ging nicht ganz durch" in aus_f and "Noch nicht getan" in aus_f
          and "dann läuft Alpe vollständig" not in aus_n + aus_f,
          "Nachtrag F2.4 (9, T2): KDE «n» bzw. scheiternde Befehle – der Schluss nennt die offenen Befehle, nicht «läuft "
          "vollständig»", aus_n[-400:] + aus_f[-400:])
    # (9) --zurueck-start --check ändert nichts; Abbruch während --zurueck-start, dann fortgesetzt
    h = hypr_heim()
    lauf(h, "Hyprland", w4, tty="j")
    st_z = baeume.stand(h)
    rc_c, aus_c = lauf(h, "Hyprland", w4, "--zurueck-start", "--check")
    unv = baeume.unterschiede(st_z, baeume.stand(h)) == []
    rc_a, _a = lauf(h, "Hyprland", w4, "--zurueck-start", extra={"ALPE_GET_ABBRUCH": "2"})
    rc_w, _w = lauf(h, "Hyprland", w4, "--zurueck-start")
    check(rc_c == 0 and unv and "würde in ~/.config/hypr/" in aus_c and rc_a == 99 and rc_w == 0
          and hypr_lies(h)[:2] == (konf_h, lua_h) and reste(h) == [],
          "Nachtrag F2.4 (9): --zurueck-start --check ändert nichts; Abbruch im Rückweg, dann fortgesetzt – Dateien wie "
          "vorher, keine Reste", aus_c[-400:])
    # K-a zu b817c98: unlesbare Merkliste – nicht überschrieben; scheitert der Vermerk – kein Paketbefehl
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    baeume.datei(h, merk, "alt-paket\n", 0o000)
    baeume.datei(h, merk + ".offen", "python-h5py\n")
    w_ka = os.path.join(tmp, "wurzel-arch-ka")
    shutil.copytree(w_opt, w_ka, symlinks=True)
    baeume.datei(w_ka, "var/lib/pacman/local/python-h5py-1-1/desc", "%NAME%\npython-h5py\n")
    rc, aus = lauf(h, "KDE", w_ka, tty="n")
    os.chmod(os.path.join(h, merk), 0o644)
    check("nicht lesbar – nichts nachgetragen" in aus and lies_text(os.path.join(h, merk)) == "alt-paket\n"
          and os.path.exists(os.path.join(h, merk + ".offen")),
          "K-a: eine unlesbare Merkliste wird nicht überschrieben, der Vermerk bleibt", aus[-400:])
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    os.makedirs(os.path.join(h, ".config/alpe"))
    os.chmod(os.path.join(h, ".config/alpe"), 0o555)            # Vermerk lässt sich nicht schreiben
    a0 = stand_attrappen()
    rc, aus = lauf(h, "KDE", w_opt, tty="j\nn\nn", extra={"ALPE_SUDO": sudo_inst})
    os.chmod(os.path.join(h, ".config/alpe"), 0o755)
    check("Vermerk für die Merkliste nicht geschrieben – nichts installiert" in aus
          and not any(a.startswith("sudo ") for a in aufrufe(a0)),
          "K-a: scheitert der Vermerk pakete.offen, folgt kein Paketbefehl", "%s\n%s" % (aufrufe(a0), aus[-400:]))

    # ---- Auflagen der Prüfung zu 435f883 (C1–C4) ---------------------------------------------------------------------
    def lies_bytes(pfad):
        try:
            with open(pfad, "rb") as handle:
                return handle.read()
        except OSError:
            return None
    # C1: ein Ordner-Verweis unter ~/.config/hypr – das Ziel bleibt unverändert, die Datei wird genannt, Rückgabewert 1
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    baeume.datei(h, "dotfiles/hypr-teile/start.conf", "exec-once = dms run\n")
    baeume.datei(h, ".config/hypr/hyprland.conf", "source = ~/.config/hypr/teile/start.conf\n")
    baeume.verweis(h, ".config/hypr/teile", os.path.join(h, "dotfiles/hypr-teile"))
    rc, aus = lauf(h, "Hyprland", w4, tty="j")
    check(rc == 1 and lies_bytes(os.path.join(h, "dotfiles/hypr-teile/start.conf")) == b"exec-once = dms run\n"
          and sorted(os.listdir(os.path.join(h, "dotfiles/hypr-teile"))) == ["start.conf"]
          and "teile/start.conf ist ein Verweis (auch über einen Ordner)" in aus,
          "C1: eine Startzeile hinter einem Ordner-Verweis – nur genannt, Ziel samt Ordner unverändert (keine Sicherung, "
          "keine Temp-Datei dort), Rückgabewert 1", aus[-700:])
    # C2: Abbruch zwischen der Temp-Datei der Sicherung und dem Verknüpfen – keine halbe Sicherung, Original unverändert;
    # der nächste Lauf räumt die Temp-Datei weg und legt die Sicherung vollständig an
    h = hypr_heim()
    rc1, _a = lauf(h, "Hyprland", w4, tty="j", extra={"ALPE_GET_ABBRUCH": "1"})
    # die Dateien kommen sortiert: autostart.lua zuerst
    halb = (hypr_lies(h)[:2] == (konf_h, lua_h) and hypr_lies(h)[3] is None and hypr_lies(h)[4] is None
            and reste(h) == ["autostart.lua.vor-alpe-get.alpe-get.neu"])
    rc2, aus2 = lauf(h, "Hyprland", w4, tty="j")
    check(rc1 == 99 and halb and rc2 == 0 and hypr_lies(h)[:5] == (konf_aus, lua_aus, "exec-once = dms run\n", konf_h, lua_h)
          and reste(h) == [],
          "C2: Abbruch vor dem Verknüpfen der Sicherung – keine .vor-alpe-get, Original unverändert; danach vollständig",
          aus2[-500:])
    # C4: die neue Sicherung hat Rechte und Änderungszeit des Originals
    h = hypr_heim()
    os.chmod(os.path.join(h, ".config/hypr/hyprland.conf"), 0o640)
    st_o = os.stat(os.path.join(h, ".config/hypr/hyprland.conf"))
    lauf(h, "Hyprland", w4, tty="j")
    # fehlt die Sicherung, ist die Prüfung rot statt eines Abbruchs des ganzen Tests (Mutation zu K1)
    pfad_s = os.path.join(h, ".config/hypr/hyprland.conf.vor-alpe-get")
    st_s = os.stat(pfad_s) if os.path.exists(pfad_s) else None
    check(st_s is not None and (st_s.st_mode & 0o7777) == 0o640 and st_s.st_mtime_ns == st_o.st_mtime_ns,
          "C4: die neue Sicherung .vor-alpe-get hat Rechte und Änderungszeit des Originals",
          (oct(st_s.st_mode), st_s.st_mtime_ns, st_o.st_mtime_ns) if st_s else "keine Sicherung")
    # C4: Hardlink nur genannt; conf-Zeile ohne exec(-once) = nur genannt; «alpe-dienst -c PFAD run» erkannt
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    baeume.datei(h, ".config/hypr/hart.conf", "exec-once = dms run\n")
    os.link(os.path.join(h, ".config/hypr/hart.conf"), os.path.join(h, "hart-zweit.conf"))
    baeume.datei(h, ".config/hypr/hyprland.conf",
                 "execr-once = dms run\nexec-once = alpe-dienst -c /usr/share/alpe/shell run\n")
    rc, aus = lauf(h, "Hyprland", w4, tty="j")
    check(rc == 1 and lies_bytes(os.path.join(h, ".config/hypr/hart.conf")) == b"exec-once = dms run\n"
          and os.stat(os.path.join(h, ".config/hypr/hart.conf")).st_nlink == 2
          and lies_bytes(os.path.join(h, ".config/hypr/hyprland.conf"))
          == b"execr-once = dms run\n# alpe-get: exec-once = alpe-dienst -c /usr/share/alpe/shell run\n"
          and "hart.conf ist ein Verweis (auch über einen Ordner), ein Hardlink" in aus
          and "keine einzelne Anweisung" in aus and "execr-once = dms run" in aus,
          "C4: ein Hardlink bleibt (nur genannt); «execr-once = dms run» nur genannt; «alpe-dienst -c PFAD run» "
          "auskommentiert; Rückgabewert 1", aus[-700:])
    # C4: Hin- und Rückweg als Bytevergleich, auch mit CRLF
    crlf = []
    for inhalt in (b"monitor = , preferred, auto, 1\r\nexec-once = dms run\r\n", b"exec-once = dms run\r\n\r\n",
                   b"exec-once = dms run"):
        h = baeume.neues_heim(PRAEFIX + "heim-")
        heime.append(h)
        os.makedirs(os.path.join(h, ".config/hypr"), exist_ok=True)
        with open(os.path.join(h, ".config/hypr/hyprland.conf"), "wb") as handle:
            handle.write(inhalt)
        r1, _a1 = lauf(h, "Hyprland", w4, tty="j")
        zwischen = lies_bytes(os.path.join(h, ".config/hypr/hyprland.conf"))
        r2, _a2 = lauf(h, "Hyprland", w4, "--zurueck-start")
        if not (r1 == 0 and b"# alpe-get: exec-once = dms run" in zwischen and r2 == 0
                and lies_bytes(os.path.join(h, ".config/hypr/hyprland.conf")) == inhalt):
            crlf.append((inhalt, r1, r2, zwischen, lies_bytes(os.path.join(h, ".config/hypr/hyprland.conf"))))
    check(crlf == [], "C4: Hin- und Rückweg bytegleich (rb), auch mit CRLF und ohne Zeilenende", crlf)
    # C4, Nr. 156 (5) B-1 (a): ist alles getan, ruft get.sh «alpe einrichten» nach dem Umschalten selbst – der Schluss
    # nennt die Tastenkürzel nicht mehr; ist das Umschalten offen, nennt er sie bei den offenen Befehlen
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    rc, aus = lauf(h, "KDE", w4, tty="j\nj\nj")
    rc_n, aus_n = lauf(h, "KDE", w4, "--ohne-design", tty="j\nn")
    check(rc == 0 and "dann läuft Alpe vollständig" in aus and "«alpe einrichten» nochmals ausführen" not in aus
          and "Alpe läuft – «alpe einrichten» nochmals" in aus
          and rc_n == 0 and "Tastenkürzel: nach dem Umschalten «alpe einrichten» nochmals ausführen" in aus_n,
          "C4, Nr. 156 (5) B-1 (a): unter KDE ruft get.sh «alpe einrichten» nach dem Umschalten nochmals; nur wenn das "
          "Umschalten offen bleibt, nennt der Schluss die Tastenkürzel", "%s\n---\n%s" % (aus[-500:], aus_n[-500:]))
    # B5 der Prüfung zu Teil 3 vom 08.12.: «n» schon beim Einrichten – es lief nie, der Schluss sagt «ausführen», nicht
    # «nochmals ausführen»
    rc_nn, aus_nn = lauf(h, "KDE", w4, "--ohne-design", tty="n\nn")
    check(rc_nn == 0 and "Tastenkürzel: nach dem Umschalten «alpe einrichten» ausführen" in aus_nn
          and "nochmals ausführen" not in aus_nn,
          "B5: nach «n» beim Einrichten nennt der Schluss «alpe einrichten» ohne «nochmals»", aus_nn[-500:])
    # C3: unbekannte Sitzung – nach «Trotzdem weiter?» «j»: nichts eingerichtet, kein Design, der Schluss nennt die Befehle
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    a0 = stand_attrappen()
    rc, aus = lauf(h, "GNOME", w4, tty="j")
    check(rc == 0 and aufrufe(a0) == ["alpe umzug --offen WURZEL=%s" % w4] and "Noch nicht getan" in aus
          and "/usr/bin/alpe einrichten" in aus and "--variante kde  bzw.  --variante hyprland" in aus
          and "dann läuft Alpe vollständig" not in aus,
          "C3 (7): unbekannte Sitzung – nur gezeigt (kein einrichten, kein Design, kein --variante), der Schluss nennt "
          "die offenen Befehle", "%s\n%s" % (aufrufe(a0), aus[-700:]))

    # ---- Auflagen der Prüfung zu 282d4db (K1–K5) ---------------------------------------------------------------------
    # K1: ~/.config/hypr als Verweis auf ~/dotfiles/hypr (stow) – im Ziel auskommentiert, Sicherung dort mit Rechten und
    # Zeit des Originals, keine Reste, Hinweis auf das Verweisziel, Rückweg bytegleich; ein Ordner-Verweis darunter zurück
    # nach hypr stellt nichts doppelt um
    def stow_heim():
        h_ = baeume.neues_heim(PRAEFIX + "heim-")
        heime.append(h_)
        baeume.datei(h_, "dotfiles/hypr/hyprland.conf", konf_h)
        os.chmod(os.path.join(h_, "dotfiles/hypr/hyprland.conf"), 0o640)
        os.symlink(os.path.join(h_, "dotfiles/hypr"), os.path.join(h_, ".config/hypr"))
        os.symlink(os.path.join(h_, "dotfiles/hypr"), os.path.join(h_, "dotfiles/hypr/zurueck"))
        return h_
    h = stow_heim()
    ziel = os.path.join(h, "dotfiles/hypr/hyprland.conf")
    st_o = os.stat(ziel)
    rc, aus = lauf(h, "Hyprland", w4, tty="j")
    st_s = os.stat(ziel + ".vor-alpe-get") if os.path.exists(ziel + ".vor-alpe-get") else None
    zwischen = lies_bytes(ziel)
    rc_z, aus_z = lauf(h, "Hyprland", w4, "--zurueck-start")
    check(rc == 0 and zwischen == konf_aus.encode() and os.path.islink(os.path.join(h, ".config/hypr"))
          and st_s is not None and (st_s.st_mode & 0o7777) == 0o640 and st_s.st_mtime_ns == st_o.st_mtime_ns
          and lies_bytes(ziel + ".vor-alpe-get") == konf_h.encode()
          and not [n for n in os.listdir(os.path.join(h, "dotfiles/hypr")) if n.endswith(".alpe-get.neu")]
          and "die Datei liegt im Verweisziel ~/dotfiles/hypr/hyprland.conf" in aus and aus.count("auskommentiert (Sicherung") == 1
          and "/zurueck/hyprland.conf" not in aus                 # C-L1: über den Verweis zurück nicht doppelt gezeigt
          and rc_z == 0 and lies_bytes(ziel) == konf_h.encode(),
          "K1: ~/.config/hypr als Verweis – im Ziel auskommentiert (Hinweis), Sicherung dort mit Rechten und Zeit, keine "
          "Reste, der Ordner-Verweis zurück nach hypr stellt nichts doppelt um, Rückweg bytegleich", aus[-700:] + aus_z[-300:])
    h = stow_heim()
    ziel = os.path.join(h, "dotfiles/hypr/hyprland.conf")
    rc1, _a = lauf(h, "Hyprland", w4, tty="j", extra={"ALPE_GET_ABBRUCH": "3"})
    rc2, aus2 = lauf(h, "Hyprland", w4, tty="j")
    check(rc1 == 99 and rc2 == 0 and lies_bytes(ziel) == konf_aus.encode()
          and lies_bytes(ziel + ".vor-alpe-get") == konf_h.encode()
          and not [n for n in os.listdir(os.path.join(h, "dotfiles/hypr")) if n.endswith(".alpe-get.neu")],
          "K1: hypr als Verweis – Abbruch vor dem Umbenennen, dann fortgesetzt: vollständig, keine Reste", aus2[-500:])
    # C-L1 zu 1d8961a: ein Ordner-Verweis in einen Sicherungsordner – dort wird nie geschrieben (nur genannt)
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    baeume.datei(h, ".config/hypr/.dms-backups/2026-01-01/start.conf", "exec-once = dms run\n")
    baeume.verweis(h, ".config/hypr/teil", os.path.join(h, ".config/hypr/.dms-backups/2026-01-01"))
    rc, aus = lauf(h, "Hyprland", w4, tty="j")
    check(rc == 1 and lies_bytes(os.path.join(h, ".config/hypr/.dms-backups/2026-01-01/start.conf")) == b"exec-once = dms run\n"
          and sorted(os.listdir(os.path.join(h, ".config/hypr/.dms-backups/2026-01-01"))) == ["start.conf"]
          and "teil/start.conf ist ein Verweis" in aus,
          "C-L1: über einen Ordner-Verweis in .dms-backups wird nichts geschrieben (nur genannt), Rückgabewert 1", aus[-500:])
    # C-L1 (Punkt «nach Ermessen» der Prüfung zu 84392b7, Teil 2.1 vom 08.12.2026): ein Datei-Verweis, der vor seinem
    # Ziel sortiert (a-verweis.conf → z-start.conf), verdrängt das Ziel nicht – die Datei selbst wird umgestellt, der Verweis
    # nicht doppelt genannt
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    baeume.datei(h, ".config/hypr/z-start.conf", "exec-once = dms run\n")
    baeume.verweis(h, ".config/hypr/a-verweis.conf", os.path.join(h, ".config/hypr/z-start.conf"))
    rc, aus = lauf(h, "Hyprland", w4, tty="j")
    z_neu = lies_bytes(os.path.join(h, ".config/hypr/z-start.conf")) or b""
    check(rc == 0 and z_neu.startswith(b"# alpe-get: exec-once = dms run")
          and os.path.islink(os.path.join(h, ".config/hypr/a-verweis.conf"))
          and lies_bytes(os.path.join(h, ".config/hypr/z-start.conf.vor-alpe-get")) == b"exec-once = dms run\n"
          and "a-verweis.conf ist ein Verweis" not in aus,
          "C-L1: ein Datei-Verweis, der vor seinem Ziel sortiert, verdrängt es nicht – das Ziel wird umgestellt (mit "
          "Sicherung), der Verweis bleibt und wird nicht als eigener Fall genannt", "rc %s\n%s" % (rc, aus[-600:]))
    # K1: hypr ohne .conf/.lua, nur mit .dms-backups – Rückgabewert 0, keine Meldung zu Startzeilen
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    baeume.datei(h, ".config/hypr/.dms-backups/2026-01-01/hyprland.lua", 'hl.exec_cmd("dms run")\n')
    rc, aus = lauf(h, "Hyprland", w4, tty="j")
    check(rc == 0 and "Diese Zeilen starten die Shell" not in aus and "bitte von Hand umstellen" not in aus
          and "zurück: curl" not in aus
          and lies_bytes(os.path.join(h, ".config/hypr/.dms-backups/2026-01-01/hyprland.lua")) == b'hl.exec_cmd("dms run")\n',
          "K1: hypr ohne .conf/.lua (nur .dms-backups) – Rückgabewert 0, keine Meldung zu Startzeilen, Sicherung unberührt",
          aus[-500:])
    # K2: «zurück: …» nur, wenn etwas geschrieben wurde
    h = hypr_heim()
    rc_n, aus_n = lauf(h, "Hyprland", w4, tty="j")
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    baeume.datei(h, ".config/hypr/start.conf", "exec-once = alpe start\n", 0o444)
    rc_r, aus_r = lauf(h, "Hyprland", w4, tty="j")
    check("zurück: curl -fsSL" in aus_n and rc_r == 1 and "zurück: curl" not in aus_r,
          "K2: «zurück: …» steht nach dem Auskommentieren, nicht, wenn nichts geschrieben wurde", aus_r[-500:])
    # K3: ein Datei-Verweis im Ziel eines Ordner-Verweises wird genannt (nicht geschrieben)
    h = baeume.neues_heim(PRAEFIX + "heim-")
    heime.append(h)
    baeume.datei(h, "dotfiles/echt.conf", "exec-once = dms run\n")
    baeume.verweis(h, "dotfiles/teile/start.conf", os.path.join(h, "dotfiles/echt.conf"))
    baeume.datei(h, ".config/hypr/hyprland.conf", "monitor = , preferred, auto, 1\n")
    baeume.verweis(h, ".config/hypr/teile", os.path.join(h, "dotfiles/teile"))
    rc, aus = lauf(h, "Hyprland", w4, tty="j")
    check(rc == 1 and "teile/start.conf ist ein Verweis" in aus
          and lies_bytes(os.path.join(h, "dotfiles/echt.conf")) == b"exec-once = dms run\n"
          and os.path.islink(os.path.join(h, "dotfiles/teile/start.conf")),
          "K3: ein Datei-Verweis im Ziel eines Ordner-Verweises wird gefunden und nur genannt, Rückgabewert 1", aus[-500:])
    # K4: eine Datei «*.alpe-get.neu» in einem Sicherungsordner bleibt beim Aufräumen bytegleich
    h = hypr_heim()
    baeume.datei(h, ".config/hypr/.dms-backups/x.alpe-get.neu", "fremd (Testbaum)\n")
    baeume.datei(h, ".config/hypr/rest.alpe-get.neu", "Rest eines Abbruchs (Testbaum)\n")
    st_k4 = baeume.stand(h, [".config/hypr/.dms-backups"])
    rc, aus = lauf(h, "Hyprland", w4, tty="j")
    check(rc == 0 and baeume.unterschiede(st_k4, baeume.stand(h, [".config/hypr/.dms-backups"])) == []
          and not os.path.exists(os.path.join(h, ".config/hypr/rest.alpe-get.neu")),
          "K4: das Aufräumen nimmt eigene Reste weg, lässt «*.alpe-get.neu» in .dms-backups bytegleich", aus[-400:])
    # K5: gestörte Datei (zwei Shells) und «n» beim Design – der Schluss nennt auch die offenen Befehle
    h = hypr_heim()
    rc, aus = lauf(h, "Hyprland", w4, tty="j\nn", extra={"ALPE_GET_STOEREN": "# fremd"})
    check(rc == 1 and "laufen bis dahin zwei" in aus and "Noch nicht getan" in aus and "design apply" in aus.split("Fertig")[-1],
          "K5: im Zweig «zwei Shells» nennt der Schluss auch die offenen Befehle («n» beim Design)", aus[-700:])

    # ---- F2.6 --aus-quelle (Plan 6.4, Nachtrag PA5) -----------------------------------------------------------------
    # make nur als Attrappe (ALPE_MAKE): jeder Aufruf ins Protokoll; «install» legt unter DESTDIR/PREFIX einen kleinen Baum
    # an (Dienst, Werkzeug, Verweis bin/alpe, Unit, Sperrpaket) – nie ein echtes make
    attrappe_make = os.path.join(tmp, "attrappen", "attrappe-make")
    with open(attrappe_make, "w", encoding="utf-8") as handle:
        handle.write('#!/bin/bash\necho "make $*" >>"%s"\n'
                     'd=""; p=""; inst=0\n'
                     'for a in "$@"; do case "$a" in DESTDIR=*) d="${a#DESTDIR=}";; PREFIX=*) p="${a#PREFIX=}";; '
                     'install) inst=1;; esac; done\n'
                     '[ -n "${ATTRAPPE_MAKE_RC:-}" ] && exit "$ATTRAPPE_MAKE_RC"\n'
                     # Rückgabewert je Ziel: build, install ohne DESTDIR (das echte)
                     'case "$*" in *" build"*) [ -n "${ATTRAPPE_MAKE_RC_BUILD:-}" ] && exit "$ATTRAPPE_MAKE_RC_BUILD" ;; esac\n'
                     '[ "$inst" = 1 ] && [ -z "$d" ] && [ -n "${ATTRAPPE_MAKE_RC_INSTALL:-}" ] && exit "$ATTRAPPE_MAKE_RC_INSTALL"\n'
                     # K6 (F2.6-6): make install in den Temp-Ordner legt nichts an
                     '[ "$inst" = 1 ] && [ -n "$d" ] && [ -n "${ATTRAPPE_MAKE_LEER:-}" ] && exit 0\n'
                     # F2.6-1: ein halbes make install – nur das Werkzeug des Satzes, dann Fehler
                     'if [ "$inst" = 1 ] && [ -z "$d" ] && [ -n "${ATTRAPPE_MAKE_HALB:-}" ]; then\n'
                     '  mkdir -p "$p/share/alpe/tools"; printf "alpe (Attrappe %%s)\\n" "${ATTRAPPE_MAKE_SATZ:-1}" '
                     '> "$p/share/alpe/tools/alpe"; exit 2\nfi\n'
                     'if [ "$inst" = 1 ]; then\n'
                     '  r="$d$p"; satz="${ATTRAPPE_MAKE_SATZ:-1}"\n'
                     '  mkdir -p "$r/bin" "$r/share/alpe/tools" "$r/lib/systemd/user"\n'
                     '  printf "#!/bin/sh\\n" > "$r/bin/alpe-dienst"; chmod 755 "$r/bin/alpe-dienst"\n'
                     '  printf "alpe (Attrappe %%s)\\n" "$satz" > "$r/share/alpe/tools/alpe"\n'
                     '  ln -sfn ../share/alpe/tools/alpe "$r/bin/alpe"\n'
                     '  if [ -z "${ATTRAPPE_MAKE_OHNE_UNIT:-}" ]; then\n'
                     '    printf "[Unit]\\nDescription=Alpe (Attrappe %%s)\\n[Service]\\nExecStart=%%s/bin/alpe-dienst run\\n" '
                     '"$satz" "$p" > "$r/lib/systemd/user/alpe.service"\n'
                     '  fi\n'
                     # Satz 1: mit Sperrpaket; Satz 2: ohne Sperrpaket, dafür eine neue Datei (zweiter Lauf, K3)
                     '  if [ "$satz" = 1 ]; then mkdir -p "$r/share/plasma/shells/org.alpe.desktop"; '
                     'printf "sperre (Attrappe)\\n" > "$r/share/plasma/shells/org.alpe.desktop/metadata.json"\n'
                     '  else printf "neu (Attrappe)\\n" > "$r/share/alpe/neu.qml"; fi\n'
                     'fi\nexit 0\n' % attrappen_protokoll)
    os.chmod(attrappe_make, 0o755)
    MAKE_X = {"ALPE_MAKE": attrappe_make}
    w_aq = wurzel("wurzel-arch-aus-quelle", 'NAME="CachyOS Linux"\nPRETTY_NAME="CachyOS Linux"\nID=cachyos\nID_LIKE=arch\n')
    for p in ("go", "make", "git", "quickshell", "breeze-icons", "kora-icon-theme"):
        baeume.datei(w_aq, "var/lib/pacman/local/%s-1-1/desc" % p, "%%NAME%%\n%s\n" % p)

    def aq_heim(mit_repo=True):
        h_ = baeume.neues_heim(PRAEFIX + "heim-")
        heime.append(h_)
        if mit_repo:
            baeume.datei(h_, "alpe/.git/HEAD", "ref: refs/heads/main\n")
        return h_

    def aq_dateien(h_):
        return sorted(os.path.relpath(os.path.join(w_, n), h_) for w_, _o, ds in os.walk(os.path.join(h_, ".local"))
                      for n in ds) + sorted(os.path.relpath(os.path.join(w_, n), h_)
                                            for w_, os_, _d in os.walk(os.path.join(h_, ".local")) for n in os_
                                            if os.path.islink(os.path.join(w_, n)))
    liste_aq = ".local/share/alpe/aus-quelle-dateien"
    unit_aq = ".config/systemd/user/alpe.service"
    kopf_aq = "# Angelegt von get.sh --aus-quelle (Alpe), entfernt von get.sh --aus-quelle --zurueck"
    # Probelauf: nichts aufgerufen, nichts geändert
    h = aq_heim()
    st = baeume.stand(h)
    a0 = stand_attrappen()
    rc, aus = lauf(h, "KDE", w_aq, "--aus-quelle", "--check", extra=MAKE_X)
    check(rc == 0 and aufrufe(a0) == [] and baeume.unterschiede(st, baeume.stand(h)) == []
          and "würde: make -C ~/alpe build" in aus and "Das war ein Probelauf" in aus,
          "F2.6: --aus-quelle --check zeigt Bau, Dateiliste, Installation und Unit-Kopie, ruft nichts, ändert nichts", aus[-600:])
    # «j»: build, Dateiliste über DESTDIR, install nach ~/.local, Kopie der Unit mit Kopfzeile
    h = aq_heim()
    a0 = stand_attrappen()
    rc, aus = lauf(h, "KDE", w_aq, "--aus-quelle", tty="j", extra=MAKE_X)
    ist = aufrufe(a0)
    liste = lies_text(os.path.join(h, liste_aq)) or ""
    unit = lies_text(os.path.join(h, unit_aq)) or ""
    check(rc == 0 and len(ist) == 3 and ist[0] == "make -C %s/alpe build" % h
          and ist[1].startswith("make -C %s/alpe install DESTDIR=" % h) and ist[1].endswith(" PREFIX=%s/.local" % h)
          and ist[2] == "make -C %s/alpe install PREFIX=%s/.local" % (h, h)
          and len(liste.splitlines()) == 6 and "verweis:../share/alpe/tools/alpe\tbin/alpe" in liste
          and liste.splitlines()[-1].endswith("\t@unit") and "~/.local/bin steht nicht im PATH" in aus
          and unit.startswith(kopf_aq + "\n[Unit]\n") and os.path.islink(os.path.join(h, ".local/bin/alpe"))
          and "Rückweg: zuerst ~/.local/bin/alpe kde aus" in aus and "get.sh --aus-quelle --zurueck (entfernt genau" in aus
          and not os.path.exists(os.path.join(h, unit_aq + ".alpe-get.neu")),
          "F2.6: «j» – make build, Dateiliste über make install DESTDIR (5 Dateien und @unit, Verweis als Ziel), make install "
          "PREFIX=~/.local, Kopie der Unit mit Kopfzeile, Rückweg genannt", "%s\n%s\n%s" % (ist, liste, aus[-600:]))
    # Rückweg: --check ändert nichts; dann genau die Dateien der Liste, die Unit-Kopie und zuletzt die Liste
    st = baeume.stand(h)
    rc_c, aus_c = lauf(h, "KDE", w_aq, "--aus-quelle", "--zurueck", "--check", extra=MAKE_X)
    unv = baeume.unterschiede(st, baeume.stand(h)) == []
    rc, aus = lauf(h, "KDE", w_aq, "--aus-quelle", "--zurueck", extra=MAKE_X)
    rest = [r for r in aq_dateien(h)]
    check(rc_c == 0 and unv and "würde entfernen: ~/.local/bin/alpe" in aus_c and rc == 0 and rest == []
          and not os.path.lexists(os.path.join(h, unit_aq)) and os.path.isdir(os.path.join(h, "alpe")),
          "F2.6: --aus-quelle --zurueck --check ändert nichts; --zurueck entfernt genau die Dateien der Liste, die "
          "Unit-Kopie und die Liste; ~/alpe bleibt", "%s\n%s" % (rest, aus[-500:]))
    # Rückweg mit einer geänderten Datei: sie und die Liste bleiben, Rückgabewert 1; ein zweiter Lauf setzt fort
    h = aq_heim()
    lauf(h, "KDE", w_aq, "--aus-quelle", tty="j", extra=MAKE_X)
    # robust (Prüfung zu 64f0608): fehlt die Datei (alter Stand), ist die Prüfung rot statt eines Abbruchs
    geaendert_pfad = os.path.join(h, ".local/share/alpe/tools/alpe")
    if os.path.isfile(geaendert_pfad):
        with open(geaendert_pfad, "a", encoding="utf-8") as handle:
            handle.write("# geändert (Testbaum)\n")
    rc, aus = lauf(h, "KDE", w_aq, "--aus-quelle", "--zurueck", extra=MAKE_X)
    check(rc == 1 and os.path.isfile(geaendert_pfad) and os.path.isfile(os.path.join(h, liste_aq))
          and not os.path.lexists(os.path.join(h, ".local/bin/alpe-dienst")) and not os.path.lexists(os.path.join(h, unit_aq))
          and "bleibt (seit der Installation geändert): ~/.local/share/alpe/tools/alpe" in aus,
          "F2.6: eine seit der Installation geänderte Datei bleibt (genannt), die Liste bleibt, Rückgabewert 1", aus[-500:])
    # Abbruch vor dem Verknüpfen der Unit-Kopie bzw. im Rückweg – fortgesetzt vollständig, keine Reste
    # seit 2.2 (08.12.2026) ist die Unit-Kopie Stelle 3 (davor: vorige Liste festgehalten, Liste vor make install)
    h = aq_heim()
    rc1, _a = lauf(h, "KDE", w_aq, "--aus-quelle", tty="j", extra=dict(MAKE_X, ALPE_GET_ABBRUCH="3"))
    zwischen = (not os.path.lexists(os.path.join(h, unit_aq)) and os.path.isfile(os.path.join(h, unit_aq + ".alpe-get.neu")))
    rc2, aus2 = lauf(h, "KDE", w_aq, "--aus-quelle", tty="j", extra=MAKE_X)
    ok_hin = (rc1 == 99 and zwischen and rc2 == 0 and (lies_text(os.path.join(h, unit_aq)) or "").startswith(kopf_aq)
              and not os.path.exists(os.path.join(h, unit_aq + ".alpe-get.neu")))
    rc3, _b = lauf(h, "KDE", w_aq, "--aus-quelle", "--zurueck", extra=dict(MAKE_X, ALPE_GET_ABBRUCH="2"))
    zwischen2 = os.path.isfile(os.path.join(h, liste_aq))
    rc4, aus4 = lauf(h, "KDE", w_aq, "--aus-quelle", "--zurueck", extra=MAKE_X)
    check(ok_hin and rc3 == 99 and zwischen2 and rc4 == 0 and aq_dateien(h) == [] and not os.path.lexists(os.path.join(h, unit_aq)),
          "F2.6: Abbruch vor dem Verknüpfen der Unit-Kopie bzw. im Rückweg – fortgesetzt vollständig, keine Reste",
          aus2[-300:] + aus4[-300:])
    # D3.7 (Nachtrag zu Nr. 157, Merkmale 3 und 6, Weg (c)): --aus-quelle neben DMS – am Terminal «j» zu «Alpe neben DMS
    # installieren?» und zum Bau; danach heisst der Rechner weiter «DMS erkannt» (umzug.py --auskunft art «dms», keine
    # Merkmale), obwohl ~/alpe (Repository von 1.1) und ~/.local/bin/alpe liegen. Rot auf dem Stand vor D3.7 (Sperre K16:
    # nichts gebaut; ohne die Sperre zählten ~/alpe und der Verweis als Merkmale)
    h = aq_heim()
    baeume.datei(h, "alpe/shell/shell.qml", "// Alpe 1.1 (Testbaum)\n")        # das Repository von 1.1
    baeume.baue_dms(h, "kde")
    rc_37, aus_37 = lauf(h, "KDE", w_aq, "--aus-quelle", tty="j\nj", extra=MAKE_X)
    env_37 = baeume.umgebung(h, "KDE", pfad_vorne=[fallen], extra={"ALPE_UMZUG_WURZEL": w_aq, "ALPE_UMZUG_NUR_TEMP": "1"})
    art_37 = subprocess.run([sys.executable, "-I", os.path.join(REPO, "tools", "umzug.py"), "--auskunft", "art"],
                            capture_output=True, text=True, timeout=120, env=env_37, stdin=subprocess.DEVNULL, cwd=h)
    merk_37 = subprocess.run([sys.executable, "-I", os.path.join(REPO, "tools", "umzug.py"), "--auskunft", "merkmale"],
                             capture_output=True, text=True, timeout=120, env=env_37, stdin=subprocess.DEVNULL, cwd=h)
    check(rc_37 == 0 and "Alpe neben DMS installieren?" in aus_37 and "gesperrt" not in aus_37
          and os.path.islink(os.path.join(h, ".local/bin/alpe")) and os.path.isfile(os.path.join(h, liste_aq))
          and art_37.stdout.strip() == "dms" and merk_37.returncode == 1 and merk_37.stdout.strip() == "",
          "D3.7: «get.sh --aus-quelle» neben DMS baut nach den Rückfragen (Sperre K16 aufgehoben); danach heisst der "
          "Rechner weiter «DMS erkannt» – ~/alpe (1.1) und ~/.local/bin/alpe sind keine Merkmale von 1.0",
          (rc_37, art_37.stdout, merk_37.returncode, merk_37.stdout, aus_37[-900:]))
    # Halte: fremde Unit-Kopie, Paket installiert, ohne Terminal – nichts gebaut
    halte_aq = []
    h = aq_heim()
    baeume.datei(h, unit_aq, "[Unit]\nDescription=eigene (Testbaum)\n")
    a0 = stand_attrappen()
    rc, aus = lauf(h, "KDE", w_aq, "--aus-quelle", tty="j", extra=MAKE_X)
    if not (rc == 1 and aufrufe(a0) == [] and lies_text(os.path.join(h, unit_aq)) == "[Unit]\nDescription=eigene (Testbaum)\n"):
        halte_aq.append(("fremde Unit", rc, aus[-300:]))
    h = aq_heim()
    a0 = stand_attrappen()
    rc, aus = lauf(h, "KDE", w4, "--aus-quelle", tty="j", extra=MAKE_X)
    if not (rc == 1 and not [a for a in aufrufe(a0) if a.startswith("make")] and "alpe entwicklung ein" in aus):
        halte_aq.append(("Paket da", rc, aus[-300:]))
    h = aq_heim()
    a0 = stand_attrappen()
    rc, aus = lauf(h, "KDE", w_aq, "--aus-quelle", extra=MAKE_X)
    if not (rc == 1 and aufrufe(a0) == [] and "nichts gebaut" in aus):
        halte_aq.append(("ohne Terminal", rc, aus[-300:]))
    check(halte_aq == [], "F2.6: fremde Unit-Kopie, Paket alpe-shell installiert, ohne Terminal – Halt, nichts gebaut", halte_aq)
    # ohne ~/alpe: Klonen nach Rückfrage über die Attrappe git
    h = aq_heim(mit_repo=False)
    a0 = stand_attrappen()
    rc, aus = lauf(h, "KDE", w_aq, "--aus-quelle", tty="j\nn", extra=MAKE_X)
    ist = aufrufe(a0)
    check(ist[:1] == ["git clone --quiet https://github.com/alpe-shell/alpe.git %s/alpe" % h] and rc == 1
          and not [a for a in ist if a.startswith("make")],
          "F2.6: ohne ~/alpe – Klonen nach «j» über die Attrappe git; «n» beim Bauen – nichts gebaut, Rückgabewert 1",
          "%s\n%s" % (ist, aus[-400:]))

    # ---- Auflagen der Prüfung zu 64f0608 (K1–K6) ---------------------------------------------------------------------
    def aq_fertig(h_):
        h_x = aq_heim() if h_ is None else h_
        lauf(h_x, "KDE", w_aq, "--aus-quelle", tty="j", extra=MAKE_X)
        return h_x
    # K1: Rückweg bei eingerichtetem Alpe (Maske, eingeschaltete Unit, Sperre) – Halt mit 4, nichts entfernt
    k1 = []
    for name, anlegen in (
            ("Maske", lambda h_: baeume.verweis(h_, ".config/systemd/user/plasma-plasmashell.service", "/dev/null")),
            ("eingeschaltet", lambda h_: baeume.verweis(h_, ".config/systemd/user/hyprland-session.target.wants/alpe.service",
                                                        os.path.join(h_, unit_aq))),
            ("Sperre", lambda h_: baeume.datei(h_, ".config/plasmashellrc", "[Theme]\nShellPackage=org.alpe.desktop\n"))):
        h = aq_fertig(None)
        anlegen(h)
        st = baeume.stand(h)
        rc, aus = lauf(h, "KDE", w_aq, "--aus-quelle", "--zurueck", extra=MAKE_X)
        # F2.6-6: der Halt nennt den passenden Befehl (F2.6-5: für die Sperre gezielt lockscreen.sh use kde)
        befehl = {"Maske": "zurück: ~/.local/bin/alpe kde aus",
                  "eingeschaltet": "zurück: ~/.local/bin/alpe-dienst systemd disable",
                  "Sperre": "zurück: bash ~/.local/share/alpe/tools/lockscreen.sh use kde"}[name]
        if not (rc == 4 and baeume.unterschiede(st, baeume.stand(h)) == [] and "der Rückweg hält an, nichts entfernt" in aus
                and befehl in aus):
            k1.append((name, rc, aus[-300:]))
    # F2.6-5: ohne Liste und ohne eigene Unit-Kopie (etwa Alpe aus dem Paket) kein irreführender Halt – nichts zu entfernen
    h = aq_heim()
    baeume.verweis(h, ".config/systemd/user/plasma-plasmashell.service", "/dev/null")
    st = baeume.stand(h)
    rc, aus = lauf(h, "KDE", w_aq, "--aus-quelle", "--zurueck", extra=MAKE_X)
    if not (rc == 0 and "hält an" not in aus and "keine Dateiliste" in aus and baeume.unterschiede(st, baeume.stand(h)) == []):
        k1.append(("ohne Liste", rc, aus[-300:]))
    check(k1 == [], "K1: Rückweg bei eingerichtetem Alpe (Maske von plasmashell, eingeschaltete Unit, Sperre) – Halt mit 4, "
                    "nichts entfernt, der jeweilige Befehl genannt; ohne Liste und eigene Unit kein Halt (F2.6-5)", k1)
    # K5: Abbruch an jeder Stelle, in beide Richtungen, dann fortgesetzt – vollständig, keine Reste; eine Sicherung der
    # Schutzliste im Baum bleibt bytegleich
    k5_ab = []
    # erster Lauf: drei Stellen (vorige Liste festgehalten – hier gibt es keine –, Liste vor make install, Unit-Kopie)
    for stelle in (1, 2, 3):
        h = aq_heim()
        baeume.datei(h, ".local/bin/alpe.vorher", "#!/bin/sh\necho vorher (Testbaum)\n", 0o755)
        st_s = baeume.stand(h, [".local/bin/alpe.vorher"])
        r1, _a = lauf(h, "KDE", w_aq, "--aus-quelle", tty="j", extra=dict(MAKE_X, ALPE_GET_ABBRUCH=str(stelle)))
        r2, a2 = lauf(h, "KDE", w_aq, "--aus-quelle", tty="j", extra=MAKE_X)
        ok = (r1 == 99 and r2 == 0 and (lies_text(os.path.join(h, unit_aq)) or "").startswith(kopf_aq)
              and not os.path.exists(os.path.join(h, unit_aq + ".alpe-get.neu"))
              and baeume.unterschiede(st_s, baeume.stand(h, [".local/bin/alpe.vorher"])) == [])
        if not ok:
            k5_ab.append(("hin", stelle, r1, r2, a2[-300:]))
    for stelle in range(1, 7):
        h = aq_fertig(None)
        baeume.datei(h, ".local/bin/alpe.vorher", "#!/bin/sh\necho vorher (Testbaum)\n", 0o755)
        st_s = baeume.stand(h, [".local/bin/alpe.vorher"])
        r1, _a = lauf(h, "KDE", w_aq, "--aus-quelle", "--zurueck", extra=dict(MAKE_X, ALPE_GET_ABBRUCH=str(stelle)))
        r2, a2 = lauf(h, "KDE", w_aq, "--aus-quelle", "--zurueck", extra=MAKE_X)
        rest = [r for r in aq_dateien(h) if r != ".local/bin/alpe.vorher"]
        if not (r1 == 99 and r2 == 0 and rest == [] and not os.path.lexists(os.path.join(h, unit_aq))
                and baeume.unterschiede(st_s, baeume.stand(h, [".local/bin/alpe.vorher"])) == []):
            k5_ab.append(("zurück", stelle, r1, r2, rest, a2[-300:]))
    check(k5_ab == [], "K5: Abbruch an jeder Stelle (Liste vor make install, Unit-Kopie; im Rückweg jede Datei und die "
                       "Unit-Kopie) – fortgesetzt vollständig, keine Reste, eine Sicherung der Schutzliste bytegleich", k5_ab)

    # ---- Teil 2.2 des Nachtlaufs vom 08.12.2026: F2.6-1 bis F2.6-6, Entscheide Plan 0.8 Nr. 156 (7) --------------------
    vorher_aq = liste_aq + ".vorher"

    def aq_satz(h_, satz, extra2, tmpdir=None):
        x = dict(MAKE_X, ATTRAPPE_MAKE_SATZ=str(satz), **extra2)
        if tmpdir:
            x["TMPDIR"] = tmpdir
        return lauf(h_, "KDE", w_aq, "--aus-quelle", tty="j", extra=x)

    def aq_zweiter(h_, extra2, tmpdir=None):
        return aq_satz(h_, 2, extra2, tmpdir)

    def tmp_neu():
        """Befund 3 der Prüfung zu 10d33a8: TMPDIR ist für diese Läufe der eigene Temp-Ordner des Tests (er enthält die
        Paketwurzel; mit ALPE_GET_NUR_TEMP müssen Wurzel und HOME unter TMPDIR liegen) – dort legt kein fremder Prozess
        «tmp.*» an, die Prüfung «kein Temp-Ordner bleibt» ist also nicht mehr von gleichzeitigen Läufen abhängig."""
        return {n for n in os.listdir(tmp) if n.startswith("tmp.")}

    def aq_fertig_in_tmp():
        """Wie aq_fertig, aber das HOME liegt im eigenen Temp-Ordner des Tests (dort liegt auch die Wurzel) – so lässt sich
        TMPDIR auf diesen Ordner setzen."""
        h_ = tempfile.mkdtemp(prefix="heim-", dir=tmp)
        for sub in (".config", ".local/share", ".local/state", ".cache", "run"):
            os.makedirs(os.path.join(h_, sub), exist_ok=True)
        os.chmod(os.path.join(h_, "run"), 0o700)
        baeume.datei(h_, "alpe/.git/HEAD", "ref: refs/heads/main\n")
        lauf(h_, "KDE", w_aq, "--aus-quelle", tty="j", extra=MAKE_X)
        return h_

    def reste_aq(h_):
        return sorted(os.path.relpath(os.path.join(w_, n), h_) for w_, _o, ds in os.walk(h_) for n in ds
                      if n.endswith(".alpe-get.neu"))

    def mit_sicherung(h_):
        baeume.datei(h_, ".local/bin/alpe.vorher", "#!/bin/sh\necho vorher (Testbaum)\n", 0o755)
        return baeume.stand(h_, [".local/bin/alpe.vorher"])

    # F2.6-1: ein zweiter Lauf (anderer Satz) bricht an jeder Stelle ab bzw. make install scheitert ganz oder halb – danach
    # lässt er sich fortsetzen (vollständig, ohne vorige Liste) und zurücknehmen (nichts bleibt); F2.6-4: kein Temp-Ordner
    # (eigenes TMPDIR, danach leer); Punkt 2.2 (Befund 2 der Prüfung zu 10d33a8): die Sicherung der Schutzliste
    # (~/.local/bin/alpe.vorher) bleibt bytegleich, --zurueck --check lässt den Baum samt Zeiten unverändert, ein Abbruch im
    # Rückweg an jeder Stelle (auch zwischen vorige Liste und Liste) setzt fort; Befund 6: keine Temp-Datei der Unit bleibt
    f261 = []
    faelle = ([("Abbruch an Stelle %d" % s, {"ALPE_GET_ABBRUCH": str(s)}, 99) for s in (1, 2, 3)]
              + [("make install scheitert", {"ATTRAPPE_MAKE_RC_INSTALL": "2"}, 1),
                 ("halbes make install", {"ATTRAPPE_MAKE_HALB": "1"}, 1)])
    for name, extra2, rc_soll in faelle:
        for weiter in ("fortsetzen", "zurück", "zurück mit Abbruch"):
            h = aq_fertig_in_tmp()
            st_s = mit_sicherung(h)
            t_vor = tmp_neu()
            r2, a2 = aq_zweiter(h, extra2, tmpdir=tmp)
            t_rest = sorted(tmp_neu() - t_vor)
            if weiter == "fortsetzen":
                r3, a3 = aq_zweiter(h, {})
                unit3 = lies_text(os.path.join(h, unit_aq)) or ""
                ok = (r2 == rc_soll and t_rest == [] and r3 == 0
                      and os.path.isfile(os.path.join(h, ".local/share/alpe/neu.qml")) and "Attrappe 2" in unit3
                      and not os.path.lexists(os.path.join(h, vorher_aq)) and reste_aq(h) == [])
                r4, a4 = lauf(h, "KDE", w_aq, "--aus-quelle", "--zurueck", extra=MAKE_X)
                ok = ok and r4 == 0 and [r for r in aq_dateien(h) if r != ".local/bin/alpe.vorher"] == [] \
                    and not os.path.lexists(os.path.join(h, unit_aq))
                detail = (r2, t_rest, r3, r4, a3[-300:], a4[-300:])
            elif weiter == "zurück":
                st_c = baeume.stand(h)
                rc_c, a_c = lauf(h, "KDE", w_aq, "--aus-quelle", "--zurueck", "--check", extra=MAKE_X)
                unv = baeume.unterschiede(st_c, baeume.stand(h)) == []
                r3, a3 = lauf(h, "KDE", w_aq, "--aus-quelle", "--zurueck", extra=MAKE_X)
                ok = (r2 == rc_soll and t_rest == [] and rc_c == 0 and unv and r3 == 0
                      and [r for r in aq_dateien(h) if r != ".local/bin/alpe.vorher"] == []
                      and not os.path.lexists(os.path.join(h, unit_aq)))
                detail = (r2, t_rest, rc_c, unv, r3, aq_dateien(h), a3[-300:])
            else:
                # A1 der Prüfung zu 891c4d6: jeder Zustand des Rückwegs einmal – zuerst Abbruch an Stelle 1 (nichts
                # entfernt), danach wiederholt an Stelle 2: jeder Lauf entfernt genau eine Datei und hält vor der nächsten
                # (der Rückweg überspringt schon entfernte Pfade), zuletzt hält er zwischen vorige Liste und Liste
                mit_vorher = os.path.lexists(os.path.join(h, vorher_aq))
                ab, zwischen = [], False
                for stelle in [1] + [2] * 40:
                    rx, ax = lauf(h, "KDE", w_aq, "--aus-quelle", "--zurueck",
                                  extra=dict(MAKE_X, ALPE_GET_ABBRUCH=str(stelle)))
                    ab.append(rx)
                    zwischen = zwischen or "Rückweg: vorige Liste entfernt, vor der Liste" in ax
                    if rx != 99:
                        break
                ok = (r2 == rc_soll and t_rest == [] and ab and ab[-1] == 0 and ab[0] == 99 and len(ab) >= 4
                      and mit_vorher and zwischen
                      and [r for r in aq_dateien(h) if r != ".local/bin/alpe.vorher"] == []
                      and not os.path.lexists(os.path.join(h, unit_aq)))
                detail = (r2, t_rest, ab, mit_vorher, zwischen, aq_dateien(h))
            ok = ok and baeume.unterschiede(st_s, baeume.stand(h, [".local/bin/alpe.vorher"])) == []
            if not ok:
                f261.append((name, weiter) + detail)
    check(f261 == [], "F2.6-1, F2.6-4: zweiter Lauf, abgebrochen an jeder Stelle (vorige Liste festgehalten, Liste vor make "
                      "install, Unit-Kopie) bzw. mit scheiterndem oder halbem make install – kein Temp-Ordner bleibt (eigenes "
                      "TMPDIR); fortgesetzt vollständig (keine vorige Liste, keine Temp-Datei); --zurueck --check ändert nichts; "
                      "zurückgenommen bleibt nichts, auch mit Abbruch an jeder Stelle des Rückwegs; Sicherung bytegleich", f261)

    # Befund 6 der Prüfung zu 10d33a8: Abbruch an Stelle 3 (Temp-Datei der neuen Unit liegt), danach ein Lauf mit der
    # Quelle von vorher (Unit unverändert) – die Temp-Datei der Unit bleibt nicht liegen
    h = aq_fertig(None)
    r2, _a2 = aq_satz(h, 2, {"ALPE_GET_ABBRUCH": "3"})
    zwischen6 = os.path.isfile(os.path.join(h, unit_aq + ".alpe-get.neu"))
    r3, a3 = aq_satz(h, 1, {})
    check(r2 == 99 and zwischen6 and r3 == 0 and "Kopie der Unit unverändert" in a3
          and not os.path.lexists(os.path.join(h, unit_aq + ".alpe-get.neu")),
          "Befund 6 (2.2): nach einem Abbruch vor dem Verknüpfen der Unit und einem Lauf mit unveränderter Unit bleibt keine "
          "Temp-Datei der Unit liegen", a3[-300:])

    # Befund 1 der Prüfung zu 10d33a8: zwei Abbrüche hintereinander – Lauf 2 (Satz 2) bricht in oder nach make install ab,
    # Lauf 3 (Satz 3, geänderte Quelle) an Stelle 2 (Liste geschrieben, vor make install); danach fortgesetzt (Satz 3)
    # vollständig bzw. zurückgenommen ohne Reste
    kette = []
    for name, extra2 in (("halbes make install", {"ATTRAPPE_MAKE_HALB": "1"}),
                         ("Abbruch an Stelle 3", {"ALPE_GET_ABBRUCH": "3"}),
                         ("make install scheitert", {"ATTRAPPE_MAKE_RC_INSTALL": "2"})):
        for weiter in ("fortsetzen", "zurück"):
            h = aq_fertig(None)
            r2, _a2 = aq_satz(h, 2, extra2)
            r3, _a3 = aq_satz(h, 3, {"ALPE_GET_ABBRUCH": "2"})
            if weiter == "fortsetzen":
                r4, a4 = aq_satz(h, 3, {})
                satz3 = "Attrappe 3" in (lies_text(os.path.join(h, ".local/share/alpe/tools/alpe")) or "")
                ohne_vorher = not os.path.lexists(os.path.join(h, vorher_aq))
                r5, a5 = lauf(h, "KDE", w_aq, "--aus-quelle", "--zurueck", extra=MAKE_X)
                ok = r3 == 99 and r4 == 0 and satz3 and ohne_vorher and r5 == 0 and aq_dateien(h) == []
                detail = (r2, r3, r4, r5, a4[-300:], a5[-300:])
            else:
                r4, a4 = lauf(h, "KDE", w_aq, "--aus-quelle", "--zurueck", extra=MAKE_X)
                ok = r3 == 99 and r4 == 0 and aq_dateien(h) == [] and not os.path.lexists(os.path.join(h, unit_aq))
                detail = (r2, r3, r4, aq_dateien(h), a4[-300:])
            if not ok:
                kette.append((name, weiter) + detail)
    check(kette == [], "F2.6-1 (Befund 1 der Prüfung zu 10d33a8): zwei abgebrochene Läufe hintereinander (erst in bzw. nach "
                       "make install, dann vor make install mit geänderter Quelle) – fortgesetzt vollständig, zurückgenommen "
                       "bleibt nichts", kette)

    # F2.6-2: liefert der Bau keine Unit, behält eine unveränderte eigene Kopie ihren Eintrag – der Rückweg entfernt sie
    h = aq_fertig(None)
    r2, a2 = aq_zweiter(h, {"ATTRAPPE_MAKE_OHNE_UNIT": "1"})
    liste2 = lies_text(os.path.join(h, liste_aq)) or ""
    r3, a3 = lauf(h, "KDE", w_aq, "--aus-quelle", "--zurueck", extra=MAKE_X)
    check(r2 == 1 and "keine Unit unter" in a2 and liste2.rstrip("\n").endswith("\t@unit") and r3 == 0
          and not os.path.lexists(os.path.join(h, unit_aq)) and "ohne Eintrag in der Liste" not in a3,
          "F2.6-2: Bau ohne Unit (Rückgabewert 1, genannt) – die unveränderte eigene Kopie behält ihren Eintrag, der Rückweg "
          "entfernt sie", "%s\n%s\n%s" % (liste2[-200:], a2[-300:], a3[-300:]))

    # F2.6-3: scheitert ein Teil beim Schreiben der Liste (Testhaken), bleibt die vorhandene Liste unverändert, Meldung, 1
    h = aq_fertig(None)
    liste_vor = lies_text(os.path.join(h, liste_aq))
    r2, a2 = aq_zweiter(h, {"ALPE_GET_LISTE_SCHEITERT": "1"})
    check(r2 == 1 and "Dateiliste nicht geschrieben – nichts installiert" in a2
          and lies_text(os.path.join(h, liste_aq)) == liste_vor
          and not os.path.lexists(os.path.join(h, liste_aq + ".alpe-get.neu"))
          and not os.path.isfile(os.path.join(h, ".local/share/alpe/neu.qml")),
          "F2.6-3: ein scheiternder Teil beim Schreiben der Liste – Meldung, Rückgabewert 1, die Liste bleibt unverändert, "
          "keine Temp-Datei, nichts installiert", a2[-400:])

    # F2.6-6 (K6-Fehlerwege): make install in den Temp-Ordner legt nichts an – Meldung, 1, keine Liste, nichts installiert
    h = aq_heim()
    r2, a2 = lauf(h, "KDE", w_aq, "--aus-quelle", tty="j", extra=dict(MAKE_X, ATTRAPPE_MAKE_LEER="1"))
    check(r2 == 1 and "make install legte nichts an – nichts installiert" in a2
          and not os.path.lexists(os.path.join(h, liste_aq)) and aq_dateien(h) == [],
          "F2.6-6 (K6): make install legt in den Temp-Ordner nichts an – Meldung statt stummem Abbruch, Rückgabewert 1, keine "
          "Liste", a2[-400:])

    # Nr. 156 (7), B-5 (b): der Schluss nennt die Laufzeit-Abhängigkeiten aus dem PKGBUILD des Checkouts; F2.6-5: unter KDE
    # nennt der Rückweg die Sperre; B-7 (c): der Rückweg nennt, dass ein noch laufendes Alpe bis zum Abmelden läuft
    h = aq_heim()
    with open(os.path.join(REPO, "packaging/arch/PKGBUILD"), encoding="utf-8") as handle:
        baeume.datei(h, "alpe/packaging/arch/PKGBUILD", handle.read())
    r1, a1 = lauf(h, "KDE", w_aq, "--aus-quelle", tty="j", extra=MAKE_X)
    r2, a2 = lauf(h, "KDE", w_aq, "--aus-quelle", "--zurueck", extra=MAKE_X)
    check(r1 == 0 and "quickshell>=0.3.2 qt6-base" in a1 and "matugen>=4.1" in a1 and "sound-theme-freedesktop" in a1
          and "lockscreen.sh use kde" in a1 and r2 == 0 and "läuft es bis zum Abmelden weiter" in a2,
          "Nr. 156 (7): Schluss mit den Laufzeit-Abhängigkeiten aus dem PKGBUILD (B-5) und dem Rückweg der Sperre (F2.6-5); "
          "der Rückweg nennt ein bis zum Abmelden laufendes Alpe (B-7)", a1[-700:] + a2[-300:])
    # K5: Abhängigkeiten unter Arch – «j» installiert die Pakete für den Bau (kora nur genannt), «n» und ohne Terminal nichts
    h = aq_heim()
    a0 = stand_attrappen()
    rc_j, aus_j = lauf(h, "KDE", w_arch, "--aus-quelle", tty="j", extra=MAKE_X)
    ist_j = aufrufe(a0)
    a0 = stand_attrappen()
    rc_n, aus_n = lauf(h, "KDE", w_arch, "--aus-quelle", tty="n", extra=MAKE_X)
    ist_n = aufrufe(a0)
    a0 = stand_attrappen()
    rc_o, aus_o = lauf(h, "KDE", w_arch, "--aus-quelle", extra=MAKE_X)
    ist_o = aufrufe(a0)
    check(rc_j == 1 and any("pacman -S --needed go make git quickshell breeze-icons" in a for a in ist_j)
          and not [a for a in ist_j if a.startswith("make")] and "paru -S kora-icon-theme (oder yay)" in aus_j
          and rc_n == 1 and ist_n == [] and rc_o == 1 and ist_o == [] and "nichts gebaut" in aus_o,
          "K5: Abhängigkeiten unter Arch – «j» installiert die Pakete für den Bau über sudo/pacman (kora aus dem AUR nur "
          "genannt, darum nichts gebaut); «n» und ohne Terminal: nichts aufgerufen, Rückgabewert 1",
          "%s\n%s" % (ist_j, aus_j[-400:]))
    # Befund 5 der Prüfung zu 10d33a8 (Nr. 156 (7), B-5 (b)): unter Fedora nennt der Schluss die Requires der Spec des
    # Checkouts (rpm meldet alle Pakete für den Bau als installiert)
    h = aq_heim()
    with open(os.path.join(REPO, "packaging/fedora/alpe-shell.spec"), encoding="utf-8") as handle:
        spec_text = handle.read()
    baeume.datei(h, "alpe/packaging/fedora/alpe-shell.spec", spec_text)
    # A2 der Prüfung zu 891c4d6: die Erwartung kommt aus den Requires-Zeilen der Spec selbst (nicht fest im Test)
    spec_requires = [z.split(":", 1)[1].strip() for z in spec_text.splitlines() if z.startswith("Requires:")]
    # rpm: alles installiert ausser alpe-shell und den Paketen von 1.0 (Rückgabewert je Wort der Befehlszeile)
    rpm_x = dict(MAKE_X, ATTRAPPE_RPM_RC="0", ATTRAPPE_RPM_RC_ALPE_SHELL="1", ATTRAPPE_RPM_RC_DMS="1",
                 ATTRAPPE_RPM_RC_DMS_CLI="1", ATTRAPPE_RPM_RC_DGOP="1")
    rc_f, aus_f = lauf(h, "KDE", w_fedora, "--aus-quelle", tty="j", extra=rpm_x)
    check(rc_f == 0 and len(spec_requires) >= 2 and ", ".join(spec_requires) in aus_f,
          "Nr. 156 (7), B-5 (Fedora): der Schluss nennt die Requires der Spec des Checkouts", aus_f[-600:])
    # K5: Abhängigkeiten unter Fedora – «j»: copr enable, dann dnf install; «n» beim Bauen – nichts gebaut
    h = aq_heim()
    a0 = stand_attrappen()
    rc, aus = lauf(h, "KDE", w_fedora, "--aus-quelle", tty="j\nn", extra=dict(MAKE_X, ATTRAPPE_RPM_RC="1"))
    ist = [a for a in aufrufe(a0) if not a.startswith("rpm")]
    check(rc == 1 and len(ist) == 2 and ist[0].endswith("attrappe-dnf copr enable alpe-shell/alpe")
          and ist[1].endswith("attrappe-dnf install golang make git quickshell breeze-icon-theme kora-icon-theme")
          and not [a for a in ist if a.startswith("make")],
          "K5: Abhängigkeiten unter Fedora – «j»: copr enable, dann dnf install; «n» beim Bauen: nichts gebaut", ist)
    # K5: make scheitert; kein Git-Repository; Halt bei fremder Unit in einer Wurzel mit fehlenden Abhängigkeiten
    fehl = []
    h = aq_heim()
    rc, aus = lauf(h, "KDE", w_aq, "--aus-quelle", tty="j", extra=dict(MAKE_X, ATTRAPPE_MAKE_RC_BUILD="2"))
    if not (rc == 1 and "make build scheiterte" in aus and not os.path.exists(os.path.join(h, liste_aq))):
        fehl.append(("build", rc, aus[-300:]))
    h = aq_heim()
    rc, aus = lauf(h, "KDE", w_aq, "--aus-quelle", tty="j", extra=dict(MAKE_X, ATTRAPPE_MAKE_RC_INSTALL="2"))
    if not (rc == 1 and "make install scheiterte – Rückweg" in aus and os.path.isfile(os.path.join(h, liste_aq))
            and not os.path.lexists(os.path.join(h, unit_aq))):
        fehl.append(("install", rc, aus[-300:]))
    h = aq_heim(mit_repo=False)
    baeume.datei(h, "alpe/README", "kein Repository (Testbaum)\n")
    rc, aus = lauf(h, "KDE", w_aq, "--aus-quelle", tty="j", extra=MAKE_X)
    if not (rc == 1 and "ist aber kein Git-Repository" in aus):
        fehl.append(("kein Repository", rc, aus[-300:]))
    h = aq_heim()
    baeume.datei(h, unit_aq, "[Unit]\nDescription=eigene (Testbaum)\n")
    a0 = stand_attrappen()
    rc, aus = lauf(h, "KDE", w_arch, "--aus-quelle", tty="j", extra=MAKE_X)
    if not (rc == 1 and aufrufe(a0) == []):
        fehl.append(("fremde Unit vor den Abhängigkeiten", rc, aufrufe(a0), aus[-300:]))
    check(fehl == [], "K5: make build bzw. make install scheitert (Rückgabewert 1, Liste nur im zweiten Fall), kein "
                      "Git-Repository (Halt), fremde Unit hält vor jedem Paketbefehl an", fehl)
    # K5: Rückweg mit fremder Unit und geändertem Verweis – beide bleiben, genannt, Rückgabewert 1
    h = aq_fertig(None)
    # F2.6-6: robust für Gegenproben – fehlt eine Datei auf einem alten Stand, ist die Prüfung rot statt eines Abbruchs
    for weg_x in (os.path.join(h, unit_aq), os.path.join(h, ".local/bin/alpe")):
        if os.path.lexists(weg_x):
            os.remove(weg_x)
    baeume.datei(h, unit_aq, "[Unit]\nDescription=fremd (Testbaum)\n")
    os.makedirs(os.path.join(h, ".local/bin"), exist_ok=True)
    os.symlink("/usr/bin/true", os.path.join(h, ".local/bin/alpe"))
    rc, aus = lauf(h, "KDE", w_aq, "--aus-quelle", "--zurueck", extra=MAKE_X)
    check(rc == 1 and os.path.islink(os.path.join(h, ".local/bin/alpe"))
          and lies_text(os.path.join(h, unit_aq)) == "[Unit]\nDescription=fremd (Testbaum)\n"
          and "bleibt: ~/.config/systemd/user/alpe.service (nicht von get.sh --aus-quelle)" in aus
          and "bleibt (seit der Installation geändert): ~/.local/bin/alpe" in aus and os.path.isfile(os.path.join(h, liste_aq)),
          "K5: Rückweg mit fremder Unit und geändertem Verweis – beide bleiben (genannt), die Liste bleibt, Rückgabewert 1",
          aus[-500:])
    # K3: zweiter Lauf mit anderer Dateimenge – Einträge des ersten bleiben in der Liste; der Rückweg entfernt alles
    h = aq_fertig(None)
    rc2, aus2 = lauf(h, "KDE", w_aq, "--aus-quelle", tty="j", extra=dict(MAKE_X, ATTRAPPE_MAKE_SATZ="2"))
    liste2 = lies_text(os.path.join(h, liste_aq)) or ""
    unit2 = lies_text(os.path.join(h, unit_aq)) or ""
    rc3, aus3 = lauf(h, "KDE", w_aq, "--aus-quelle", "--zurueck", extra=MAKE_X)
    check(rc2 == 0 and "share/plasma/shells/org.alpe.desktop/metadata.json" in liste2 and "share/alpe/neu.qml" in liste2
          and "Alpe (Attrappe 2)" in unit2 and "Kopie der Unit erneuert" in aus2
          and rc3 == 0 and aq_dateien(h) == [] and not os.path.lexists(os.path.join(h, unit_aq)),
          "K3, B-3: ein zweiter Lauf mit anderer Dateimenge behält die Einträge des ersten (Liste vereinigt), erneuert die "
          "unveränderte Unit-Kopie; der Rückweg entfernt alles", liste2 + aus2[-300:] + aus3[-300:])
    # B-3: eine geänderte eigene Unit-Kopie bleibt beim zweiten Lauf und beim Rückweg
    h = aq_fertig(None)
    with open(os.path.join(h, unit_aq), "a", encoding="utf-8") as handle:
        handle.write("Environment=EIGEN=1\n")
    rc2, aus2 = lauf(h, "KDE", w_aq, "--aus-quelle", tty="j", extra=dict(MAKE_X, ATTRAPPE_MAKE_SATZ="2"))
    rc3, aus3 = lauf(h, "KDE", w_aq, "--aus-quelle", "--zurueck", extra=MAKE_X)
    check(rc2 == 0 and "seit der Installation geändert – bleibt" in aus2 and rc3 == 1
          and "Environment=EIGEN=1" in (lies_text(os.path.join(h, unit_aq)) or "")
          and "bleibt (seit der Installation geändert): ~/.config/systemd/user/alpe.service" in aus3,
          "B-3: eine seit der Installation geänderte Unit-Kopie bleibt beim zweiten Lauf und beim Rückweg (genannt)",
          aus2[-300:] + aus3[-300:])
    # K4: eine fremde Datei bzw. ein Sperrpaket ohne Marke an einem Pfad der Liste – Halt vor make install
    k4 = []
    for rel in (".local/bin/alpe-dienst", ".local/share/plasma/shells/org.alpe.desktop/metadata.json"):
        h = aq_heim()
        baeume.datei(h, rel, "fremd (Testbaum)\n")
        a0 = stand_attrappen()
        rc, aus = lauf(h, "KDE", w_aq, "--aus-quelle", tty="j", extra=MAKE_X)
        if not (rc == 1 and lies_text(os.path.join(h, rel)) == "fremd (Testbaum)\n"
                and not [a for a in aufrufe(a0) if a.endswith("install PREFIX=%s/.local" % h)]
                and not os.path.exists(os.path.join(h, liste_aq)) and "nichts installiert" in aus):
            k4.append((rel, rc, aus[-300:]))
    check(k4 == [], "K4: eine fremde Datei bzw. ein Sperrpaket ohne Marke unter ~/.local – Halt vor make install, keine "
                    "Liste, die Datei bleibt", k4)
    # K6: ohne Unit im Bau – Rückgabewert 1
    h = aq_heim()
    rc, aus = lauf(h, "KDE", w_aq, "--aus-quelle", tty="j", extra=dict(MAKE_X, ATTRAPPE_MAKE_OHNE_UNIT="1"))
    check(rc == 1 and "keine Unit unter" in aus and not os.path.lexists(os.path.join(h, unit_aq)),
          "K6: legt make install keine Unit an, endet --aus-quelle mit 1", aus[-300:])

    check(not os.path.exists(fallen_protokoll), "test_get.py: keine Falle",
          open(fallen_protokoll, encoding="utf-8").read() if os.path.exists(fallen_protokoll) else "")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
    for h in heime:
        shutil.rmtree(h, ignore_errors=True)

print()
print("%d FEHLER" % failures if failures else "alle Prüfungen bestanden")
sys.exit(1 if failures else 0)
