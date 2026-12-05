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
            handle.write('#!/bin/sh\necho "FALLE: %s $*" >>"%s"\necho "FALLE: %s $*" >&2\nexit 97\n'
                         % (name, fallen_protokoll, name))
        os.chmod(pfad, 0o755)
    vorher = sorted(n for n in os.listdir(baeume.TEMP) if n.startswith(PRAEFIX))
    for fremd in (baeume.echtes_home(), "/var/empty"):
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
            handle.write('#!/bin/sh\necho "%s $*" >>"%s"\nexit "${ATTRAPPE_%s_RC:-0}"\n'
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
        os.write(master, tty.encode() + b"\n")
        p = subprocess.run(["bash", GET] + list(args), capture_output=True, text=True, timeout=120, env=env,
                           stdin=subprocess.DEVNULL, cwd=heim)
        os.close(master)
        os.close(slave)
        return p.returncode, p.stdout + p.stderr

    # --- F2.0: Probelauf im frischen HOME (ohne ~/alpe) unter Arch/KDE und Fedora/Hyprland ------------------------
    for art, desktop, w in (("arch", "KDE", w_arch), ("fedora", "Hyprland", w_fedora)):
        heim = baeume.neues_heim(PRAEFIX + "heim-")
        heime.append(heim)
        st0, stw = baeume.stand(heim), baeume.stand(w)
        a0 = stand_attrappen()
        rc, aus = lauf(heim, desktop, w, "--check")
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
    check(rc == 1 and "Jetzt installieren? [J/n]" in aus and "wird gebraucht" in aus and aufrufe(a0) == []
          and baeume.unterschiede(st0, baeume.stand(heim)) == [] and not os.path.exists(fallen_protokoll),
          "F2.0: am (Pseudo-)Terminal über ALPE_TTY – Antwort «n» auf die erste Frage, nichts aufgerufen, nichts "
          "geändert, Rückgabewert 1", aus[-800:])

    # --- Prüfung zu F2.0, K4: ein HOME ausserhalb des Temp-Ordners (/var/empty) – Abbruch mit 2, nichts aufgerufen --
    a0 = stand_attrappen()
    env_fremd = baeume.umgebung(heim, "KDE", pfad_vorne=[fallen], extra=dict(
        attrappen, ALPE_GET_WURZEL=w_arch, ALPE_GET_NUR_TEMP="1", TMPDIR=baeume.TEMP,
        ALPE_TTY=os.path.join(tmp, "kein-terminal")))
    env_fremd.update({"HOME": "/var/empty", "XDG_CONFIG_HOME": "/var/empty/.config"})
    p = subprocess.run(["bash", GET, "--check"], capture_output=True, text=True, timeout=60, env=env_fremd,
                       stdin=subprocess.DEVNULL, cwd=tmp)
    check(p.returncode == 2 and p.stdout.startswith("ABBRUCH: /var/empty") and aufrufe(a0) == []
          and not os.path.exists(fallen_protokoll),
          "K4 zu F2.0: mit ALPE_GET_NUR_TEMP und HOME=/var/empty bricht get.sh mit 2 ab, ruft nichts", p.stdout + p.stderr)

    # --- K3: eine Wurzel mit Werkzeugen – erkannt als vorhanden (Dateien unter usr/bin, h5py als Ordner, Pakete in der
    # Datenbank, auch über %PROVIDES% wie «pacman -Q» (K1), os-release nur unter usr/lib) -------------------------------
    w_voll = os.path.join(tmp, "wurzel-arch-voll")
    baeume.datei(w_voll, "usr/lib/os-release", 'NAME="CachyOS Linux"\nPRETTY_NAME="CachyOS Linux (usr/lib)"\nID=cachyos\n'
                                               'ID_LIKE=arch\n')
    for prog in ("git", "python3", "curl", "dms", "qs", "paru", "ffmpeg", "kitty", "fastfetch"):
        baeume.datei(w_voll, "usr/bin/" + prog, "#!/bin/sh\nexit 0\n", 0o755)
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
    check(rc == 0 and "CachyOS Linux (usr/lib)" in aus and "git, python3, curl vorhanden" in aus and "DMS vorhanden" in aus
          and "KWin-Effekte vorhanden" in aus and "empfohlen:" not in aus and "Zum Design gehören:" not in aus
          and aufrufe(a0) == [] and not os.path.exists(fallen_protokoll),
          "K3/K1 zu F2.0: Wurzel mit Werkzeugen – os-release aus usr/lib, Programme, h5py und die KWin-Effekte (einer nur "
          "über %PROVIDES%) als vorhanden erkannt, keine Paketzeile, kein Aufruf", aus[-1500:])
    # nur yay, ein Paket mit ähnlichem Namen ohne %PROVIDES% zählt nicht
    w_yay = os.path.join(tmp, "wurzel-arch-yay")
    shutil.copytree(w_voll, w_yay, symlinks=True)
    os.remove(os.path.join(w_yay, "usr/bin/paru"))
    baeume.datei(w_yay, "usr/bin/yay", "#!/bin/sh\nexit 0\n", 0o755)
    shutil.rmtree(os.path.join(w_yay, "var/lib/pacman/local"))
    baeume.datei(w_yay, "var/lib/pacman/local/kwin-effect-rounded-corners-extra-1-1/desc",
                 "%NAME%\nkwin-effect-rounded-corners-extra\n\n%VERSION%\n1-1\n")
    rc, aus = lauf(heim, "KDE", w_yay, "--check")
    check(rc == 0 and "wird mit yay gebaut" in aus
          and "würde: %s -S --needed kwin-effects-better-blur-dx kwin-effect-rounded-corners" % attrappen["ALPE_YAY"] in aus,
          "K3/K1 zu F2.0: nur yay – die Effekte über $ALPE_YAY; ein Paket mit ähnlichem Namen ohne %PROVIDES% zählt nicht",
          aus[-1200:])

    # --- K2: ohne --check und ohne Terminal – genau diese Aufrufe über die Attrappen (die Vorgaben der Fragen gelten,
    # wie bisher; F2.1 ändert das), keine Falle, geändert nur das Temp-HOME --------------------------------------------
    sudo, pacman, dnf, rpm, git = (attrappen[v] for v in ("ALPE_SUDO", "ALPE_PACMAN", "ALPE_DNF", "ALPE_RPM", "ALPE_GIT"))
    for art, desktop, w, extra, soll in (
            ("arch", "KDE", w_arch, {}, [
                "sudo %s -S --needed git python3 curl" % pacman,
                "sudo %s -S --needed dux-shell matugen qt6-multimedia wtype" % pacman,
                "sudo %s -S --needed python-h5py ffmpeg" % pacman,
                "sudo %s -S --needed kitty fastfetch" % pacman,
                "git clone --quiet --depth 1 https://github.com/alpe-shell/alpe.git {heim}/alpe"]),
            ("fedora", "Hyprland", w_fedora, {"ATTRAPPE_RPM_RC": "1"}, [
                "rpm -q git", "rpm -q python3", "rpm -q curl",
                "sudo %s install -y git python3 curl" % dnf,
                "rpm -q git", "rpm -q python3", "rpm -q curl"])):
        heim = baeume.neues_heim(PRAEFIX + "heim-")
        heime.append(heim)
        a0 = stand_attrappen()
        rc, aus = lauf(heim, desktop, w, extra=extra)
        ist = aufrufe(a0)
        soll = [s.replace("{heim}", heim) for s in soll]
        check(ist[:len(soll)] == soll and (art == "fedora" or ist == soll)
              and not os.path.exists(fallen_protokoll),
              "K2 zu F2.0 (%s, %s): ohne --check und ohne Terminal genau diese Aufrufe über die Attrappen (%s), keine "
              "Falle" % (art, desktop, "Pakete, git clone" if art == "arch" else "rpm -q, sudo dnf install; der "
                                                                                     "DMS-Installer braucht ein Terminal"),
              "rc %s\n%s\n%s" % (rc, "\n".join(ist), aus[-800:]))

    check(not os.path.exists(fallen_protokoll), "test_get.py: keine Falle",
          open(fallen_protokoll, encoding="utf-8").read() if os.path.exists(fallen_protokoll) else "")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
    for h in heime:
        shutil.rmtree(h, ignore_errors=True)

print()
print("%d FEHLER" % failures if failures else "alle Prüfungen bestanden")
sys.exit(1 if failures else 0)
