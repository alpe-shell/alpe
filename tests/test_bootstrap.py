#!/usr/bin/env python3
"""Alpe: bootstrap.sh als Übergang im Temp-HOME (F2.5, Plan 6.4; PA4).

    bash tools/test.sh                      (eigenes Temp-HOME samt XDG-Ordnern)

Nie gegen das laufende System: Als Erstes prüft der Test sein eigenes HOME (Abbruch mit 2, wenn es nicht unter einem
Temp-Ordner liegt oder das echte Home ist). bootstrap.sh und tools/umzug.py lesen unter einer Temp-Wurzel
(ALPE_UMZUG_WURZEL, mit ALPE_UMZUG_NUR_TEMP=1); systemctl nur als Attrappe über ALPE_SYSTEMCTL. Unter den echten Namen
liegen Fallen vorne im PATH – erreicht ein Aufruf eine Falle, ist der Test rot. Temp-Ordner mit dem Präfix
«alpe-test-bootstrap-».
"""
import fcntl
import json
import os
import pwd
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
        print("ABBRUCH: HOME=%r liegt nicht unter einem Temp-Ordner (%s) – der Test von bootstrap.sh läuft nur mit "
              "eigenem Temp-HOME (bash tools/test.sh gibt ihm eines)" % (os.environ.get("HOME", ""), temp))
        sys.exit(2)


_heim_ist_temp_oder_abbruch()
if os.environ.get("ALPE_BOOTSTRAP_SELBSTPROBE"):
    print("WÄCHTER LIESS DURCH: HOME=%r" % os.environ.get("HOME", ""))
    sys.exit(3)

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import umzug_baeume as baeume  # noqa: E402

BOOT = os.path.join(REPO, "bootstrap.sh")
PRAEFIX = "alpe-test-bootstrap-"
FALLEN_MEHR = ("curl", "wget", "alpe", "alpe-dienst", "qs", "quickshell", "dms")
failures = 0


def check(cond, msg, extra=None):
    global failures
    print(("ok    " if cond else "FEHLER ") + msg)
    if not cond and extra is not None:
        print("       " + str(extra)[-1500:])
    failures += 0 if cond else 1


def lies(pfad):
    with open(pfad, encoding="utf-8") as handle:
        return handle.read()


tmp = tempfile.mkdtemp(prefix=PRAEFIX, dir=baeume.TEMP)
heime = []
try:
    # --- Selbstprobe -------------------------------------------------------------------------------------------------
    fallen = os.path.join(tmp, "fallen")
    fallen_protokoll = os.path.join(tmp, "fallen.txt")
    baeume.fallen_anlegen(fallen, fallen_protokoll)
    for name in FALLEN_MEHR:
        pfad = os.path.join(fallen, name)
        with open(pfad, "w", encoding="utf-8") as handle:
            handle.write('#!/bin/bash\necho "FALLE: %s $*" >>"%s"\necho "FALLE: %s $*" >&2\nexit 97\n'
                         % (name, fallen_protokoll, name))
        os.chmod(pfad, 0o755)
    vorher = sorted(n for n in os.listdir(baeume.TEMP) if n.startswith(PRAEFIX))
    # Nachtlauf vom 13.12.2026, Teil 4 (Muster b6d6538): statt /var/empty (fehlt etwa auf ubuntu-latest) ein HOME
    # ausserhalb des Temp-Ordners, das es überall gibt («/»), und eines, das es nirgends gibt
    fehlt = "/alpe-test-bootstrap-heim-fehlt-%d" % os.getpid()
    while os.path.lexists(fehlt):
        fehlt += "-x"
    for fremd in (baeume.echtes_home(), "/", fehlt):
        selbst = subprocess.run([sys.executable, "-I", os.path.abspath(__file__)], capture_output=True, text=True,
                                timeout=30, env={"HOME": fremd, "PATH": fallen + os.pathsep + "/usr/bin:/bin",
                                                 "LANG": "C.UTF-8", "ALPE_BOOTSTRAP_SELBSTPROBE": "1",
                                                 "TMPDIR": baeume.TEMP})
        check(selbst.returncode == 2 and selbst.stdout.startswith("ABBRUCH") and "ok    " not in selbst.stdout
              and sorted(n for n in os.listdir(baeume.TEMP) if n.startswith(PRAEFIX)) == vorher
              and not os.path.exists(fallen_protokoll),
              "Test mit HOME=%s: bricht als Erstes ab (Rückgabewert 2), legt nichts an, ruft nichts" % fremd,
              selbst.stdout + selbst.stderr)

    attrappen_protokoll = os.path.join(tmp, "attrappen.txt")
    attrappen = baeume.attrappen_anlegen(os.path.join(tmp, "attrappen"), attrappen_protokoll)

    def stand_attrappen():
        return lies(attrappen_protokoll) if os.path.exists(attrappen_protokoll) else ""

    # Wurzeln: ohne Paket (Welt von 1.0) und mit den Dateien des Pakets alpe-shell (Welt von 1.1)
    w_ohne = os.path.join(tmp, "wurzel-ohne")
    baeume.datei(w_ohne, "etc/os-release", "NAME=\"CachyOS Linux\"\nID=cachyos\nID_LIKE=arch\n")
    w_paket = os.path.join(tmp, "wurzel-paket")
    baeume.datei(w_paket, "etc/os-release", "NAME=\"CachyOS Linux\"\nID=cachyos\nID_LIKE=arch\n")
    baeume.datei(w_paket, "usr/bin/alpe", "#!/bin/sh\nexit 0\n", 0o755)
    baeume.datei(w_paket, "usr/lib/systemd/user/alpe.service", "[Unit]\nDescription=Alpe (Testbaum)\n")

    def lauf(heim, w, *args, desktop="Hyprland", extra=None):
        baeume.heim_pruefen(heim, "Lauf von bootstrap.sh")
        zusatz = dict(attrappen)
        zusatz.update({"ALPE_UMZUG_NUR_TEMP": "1", "ALPE_UMZUG_WURZEL": w, "TMPDIR": baeume.TEMP,
                       "ALPE_BOOTSTRAP_NUR_TEMP": "1",
                       "XDG_DATA_DIRS": os.path.join(w, "usr", "share"),
                       "ATTRAPPE_KREADCONFIG6_AUSGABE": "org.alpe.desktop"})
        zusatz.update(extra or {})
        env = baeume.umgebung(heim, desktop, pfad_vorne=[fallen], extra=zusatz)
        p = subprocess.run(["bash", BOOT] + list(args), capture_output=True, text=True, timeout=120, env=env,
                           stdin=subprocess.DEVNULL, cwd=heim)
        return p.returncode, p.stdout + p.stderr

    def heim_neu():
        heim = baeume.neues_heim(PRAEFIX + "heim-")
        heime.append(heim)
        return heim

    def keine_falle():
        return not os.path.exists(fallen_protokoll)

    # --- ohne Option, entfallene Optionen ----------------------------------------------------------------------------
    h = heim_neu()
    baeume.baue_hyprland(h)
    st = baeume.stand(h)
    a0 = stand_attrappen()
    rc, aus = lauf(h, w_ohne)
    rc_b, aus_b = lauf(h, w_ohne, "--build-backend")
    rc_f, aus_f = lauf(h, w_ohne, "--force")
    check(rc == 1 and "bootstrap.sh richtet Alpe 1.1 nicht ein" in aus and "nichts geändert" in aus
          and rc_b == 1 and "--build-backend gibt es nicht mehr" in aus_b and rc_f == 1 and "--force gibt es nicht mehr" in aus_f
          and baeume.unterschiede(st, baeume.stand(h)) == [] and stand_attrappen() == a0 and keine_falle(),
          "F2.5: ohne Option bzw. mit --build-backend/--force nur der Hinweis, Rückgabewert 1, nichts geändert, nichts "
          "aufgerufen", aus + aus_b + aus_f)

    # --- --check: mit und ohne anstehenden Umzug ---------------------------------------------------------------------
    rc, aus = lauf(h, w_ohne, "--check")
    check(rc == 0 and "noch nicht auf 1.1 umgezogen" in aus and "Probelauf des Umzugs" in aus
          and "Alpe 1.0 → 1.1 – Probelauf" in aus and baeume.unterschiede(st, baeume.stand(h)) == [] and keine_falle(),
          "F2.5: --check bei anstehendem Umzug (1.0 eingerichtet) zeigt den Probelauf des Umzugs, Rückgabewert 0, nichts "
          "geändert", aus[-1200:])
    leer = heim_neu()
    st_l = baeume.stand(leer)
    rc, aus = lauf(leer, w_paket, "--check")
    check(rc == 0 and "bootstrap.sh richtet Alpe 1.1 nicht ein" in aus and "Probelauf des Umzugs" not in aus
          and baeume.unterschiede(st_l, baeume.stand(leer)) == [] and keine_falle(),
          "F2.5: --check ohne anstehenden Umzug – der Hinweis, Rückgabewert 0, nichts geändert", aus)

    # --- --undo in der Welt von 1.0 (kein Paket, keine Generation) ---------------------------------------------------
    drop = os.path.join(h, ".config/systemd/user/dms.service.d/alpe.conf")
    hypr_alpe = os.path.join(h, ".config/hypr/alpe.conf")
    a0 = stand_attrappen()
    rc, aus = lauf(h, w_ohne, "--undo", "--check")
    check(rc == 0 and "würde: rm -f %s" % drop in aus and "würde: rm -f %s" % hypr_alpe in aus
          and "tools/backend.sh use system" in aus and baeume.unterschiede(st, baeume.stand(h)) == []
          and stand_attrappen() == a0 and keine_falle(),
          "F2.5: --undo --check in der Welt von 1.0 zeigt Drop-in, hypr/alpe.conf und den eigenen Dienst, ändert nichts, "
          "ruft nichts", aus)
    rc, aus = lauf(h, w_ohne, "--undo")
    neu = stand_attrappen()[len(a0):].splitlines()
    check(rc == 0 and not os.path.lexists(drop) and not os.path.lexists(hypr_alpe)
          and "systemctl --user daemon-reload" in neu and keine_falle()
          and os.path.isfile(os.path.join(h, ".config/hypr/hyprland.conf.vor-alpe")),
          "F2.5: --undo in der Welt von 1.0 wie bisher – Drop-in und hypr/alpe.conf weg, daemon-reload über die Attrappe, "
          "eigener Dienst über tools/backend.sh, hyprland.conf.vor-alpe bleibt", "%s\n%s" % (neu, aus))

    # --- --undo in der Welt von 1.1 (Paket da) -----------------------------------------------------------------------
    def welt11():
        heim = heim_neu()
        baeume.baue_hyprland(heim)
        baeume.datei(heim, ".config/hypr/alpe.conf",
                     "# Alpe: die Shell aus %s/alpe/shell starten. Zurueck: bash %s/alpe/bootstrap.sh --undo\n"
                     "env = DMS_SHELL_DIR,%s/alpe/shell\n" % (heim, heim, heim))
        baeume.datei(heim, ".config/hypr/hyprland.conf",
                     "source = %s/.config/hypr/alpe.conf\nexec-once = dms run\nmonitor = , preferred, auto, 1" % heim)
        return heim
    h = welt11()
    conf = os.path.join(h, ".config/hypr/hyprland.conf")
    conf_vorher = lies(conf)
    drop = os.path.join(h, ".config/systemd/user/dms.service.d/alpe.conf")
    hypr_alpe = os.path.join(h, ".config/hypr/alpe.conf")
    drop_vorher, alpe_vorher = lies(drop), lies(hypr_alpe)
    st = baeume.stand(h)
    a0 = stand_attrappen()
    rc, aus = lauf(h, w_paket, "--undo", "--check")
    check(rc == 0 and "würde entfernen: ~/.config/systemd/user/dms.service.d/alpe.conf" in aus
          and "würde aus ~/.config/hypr/hyprland.conf entfernen: source = " in aus
          and baeume.unterschiede(st, baeume.stand(h)) == [] and stand_attrappen() == a0 and keine_falle(),
          "F2.5 (PA4): --undo --check in der Welt von 1.1 zeigt nur die eigenen Dateien, ändert nichts", aus)
    st_lokal = baeume.stand(h, [".local"])
    rc, aus = lauf(h, w_paket, "--undo")
    check(rc == 0 and not os.path.lexists(drop) and not os.path.lexists(hypr_alpe)
          and lies(drop + ".vor-undo") == drop_vorher and lies(hypr_alpe + ".vor-undo") == alpe_vorher
          and lies(conf) == "exec-once = dms run\nmonitor = , preferred, auto, 1" and lies(conf + ".vor-undo") == conf_vorher
          and lies(os.path.join(h, ".config/hypr/hyprland.conf.vor-alpe")) ==
          "# hyprland.conf vor bootstrap.sh (Testbaum)\nexec-once = dms run\n"
          and "Danach: systemctl --user daemon-reload" in aus and stand_attrappen() == a0
          and baeume.unterschiede(st_lokal, baeume.stand(h, [".local"])) == [] and keine_falle(),
          "F2.5 (PA4): --undo in der Welt von 1.1 – nur die eigenen Dateien gehen (je mit .vor-undo), source-Zeile über "
          "Temp-Datei (Rest bytegleich, ohne Zeilenende am Schluss), kein systemctl, kein backend.sh (~/.local "
          "unverändert), daemon-reload genannt", aus)
    rc2, aus2 = lauf(h, w_paket, "--undo")
    check(rc2 == 0 and "nichts zu tun" in aus2, "F2.5 (PA4): ein zweites --undo – nichts zu tun, Rückgabewert 0", aus2)

    # Welt von 1.1 über eine Generation des Umzugs (ohne Paket); ein fremder Drop-in und eine abweichende Sicherung bleiben
    h = welt11()
    baeume.datei(h, ".config/alpe/umzug-1.1/protokoll.json", json.dumps({"status": "fertig", "schritte": {}}) + "\n")
    drop = os.path.join(h, ".config/systemd/user/dms.service.d/alpe.conf")
    baeume.datei(h, ".config/systemd/user/dms.service.d/alpe.conf", "[Service]\nEnvironment=FREMD=1\n")
    baeume.datei(h, ".config/hypr/alpe.conf.vor-undo", "# ältere Sicherung (Testbaum)\n")
    st_s = baeume.stand(h, [".config/hypr/alpe.conf.vor-undo", ".config/systemd/user/dms.service.d/alpe.conf",
                            ".config/hypr/alpe.conf", ".config/hypr/hyprland.conf"])
    a0 = stand_attrappen()
    rc, aus = lauf(h, w_ohne, "--undo")
    check(rc == 1 and "bleibt: ~/.config/systemd/user/dms.service.d/alpe.conf" in aus
          and "alpe.conf.vor-undo gibt es schon (anderer Inhalt; angelegt " in aus
          and baeume.unterschiede(st_s, baeume.stand(h, [".config/hypr/alpe.conf.vor-undo",
                                                         ".config/systemd/user/dms.service.d/alpe.conf",
                                                         ".config/hypr/alpe.conf", ".config/hypr/hyprland.conf"])) == []
          and stand_attrappen() == a0 and keine_falle(),
          "F2.5 (PA4): Welt von 1.1 über eine Generation – ein fremder Drop-in bleibt, eine abweichende Sicherung bleibt "
          "(alpe.conf und die source-Zeile bleiben, N3), Rückgabewert 1, kein systemctl", aus)

    # --- --undo hält an, solange ein Umzug offen ist ------------------------------------------------------------------
    halte = []
    # N5 i: die Werte, die der Umzug schreibt (begonnen, wartet, fehler, nur_dateien), dazu ein unlesbarer Stand
    for name, protokoll in [(s, {"status": s, "schritte": {}}) for s in ("begonnen", "wartet", "fehler", "nur_dateien")] \
            + [("unlesbar", None)]:
        h = welt11()
        inhalt = json.dumps(protokoll) + "\n" if protokoll else "{kaputt\n"
        baeume.datei(h, ".config/alpe/umzug-1.1/protokoll.json", inhalt)
        st = baeume.stand(h)
        a0 = stand_attrappen()
        rc, aus = lauf(h, w_paket, "--undo")
        if not (rc == 4 and "bootstrap.sh --undo hält an – nichts geändert" in aus
                and baeume.unterschiede(st, baeume.stand(h)) == [] and stand_attrappen() == a0 and keine_falle()):
            halte.append((name, rc, aus))
    h = welt11()
    baeume.datei(h, ".config/alpe/umzug-1.1/protokoll.json", json.dumps({"status": "fertig", "schritte": {}}) + "\n")
    os.chmod(os.path.join(h, ".config/alpe/umzug-1.1"), 0o700)
    fd = os.open(os.path.join(h, ".config/alpe/umzug-1.1/sperre"), os.O_RDWR | os.O_CREAT, 0o600)
    fcntl.flock(fd, fcntl.LOCK_EX)
    try:
        st = baeume.stand(h)
        rc, aus = lauf(h, w_paket, "--undo")
    finally:
        os.close(fd)
    if not (rc == 4 and "Ein Umzug läuft gerade" in aus and baeume.unterschiede(st, baeume.stand(h)) == []):
        halte.append(("Sperre", rc, aus))
    check(halte == [], "F2.5: --undo hält an (Rückgabewert 4, nichts geändert, nichts aufgerufen), solange ein Umzug "
                       "läuft, die Sperre gehalten ist oder der Stand nicht lesbar ist", halte)

    # --- Verweis: hyprland.conf als Verweis wird nicht ersetzt, hypr/alpe.conf bleibt -------------------------------
    h = welt11()
    ziel = os.path.join(h, "dotfiles/hyprland.conf")
    baeume.datei(h, "dotfiles/hyprland.conf", lies(os.path.join(h, ".config/hypr/hyprland.conf")))
    os.remove(os.path.join(h, ".config/hypr/hyprland.conf"))
    baeume.verweis(h, ".config/hypr/hyprland.conf", ziel)
    ziel_vorher = lies(ziel)
    rc, aus = lauf(h, w_paket, "--undo")
    check(rc == 1 and os.path.islink(os.path.join(h, ".config/hypr/hyprland.conf")) and lies(ziel) == ziel_vorher
          and os.path.isfile(os.path.join(h, ".config/hypr/alpe.conf")) and "bitte von Hand entfernen" in aus
          and keine_falle(),
          "F2.5 (PA4): hyprland.conf als Verweis – nicht ersetzt, hypr/alpe.conf bleibt (der Verweis darauf steht), "
          "Rückgabewert 1", aus)

    # --- Auflagen der Prüfung zu b2dcadb (N2–N5) ----------------------------------------------------------------------
    def rel(h_, r):
        return os.path.join(h_, r)

    def lies_b(pfad):
        try:
            with open(pfad, "rb") as handle:
                return handle.read()
        except OSError:
            return None

    def reste(h_):
        return [os.path.join(w_, n) for w_, _o, ds in os.walk(h_) for n in ds if n.endswith(".alpe-undo.neu")]
    SICH = [".config/hypr/hyprland.conf.vor-alpe", ".config/hypr/.dms-backups", ".config/hypr/.alpe-backups",
            ".config/gtk-4.0/gtk.css.vor-undo", ".local/bin/dms.vor-alpe"]
    DROP = ".config/systemd/user/dms.service.d/alpe.conf"
    REST = b"exec-once = dms run\nmonitor = , preferred, auto, 1"

    # N5 j, h: Welt von 1.1 – vorhandene Sicherungen bytegleich (sha256, Inode, Zeit), die neuen .vor-undo mit Rechten und
    # Zeit des Originals, der Rückweg genannt
    h = welt11()
    os.chmod(rel(h, ".config/hypr/hyprland.conf"), 0o640)
    vorher_b = {r: (lies_b(rel(h, r)), os.stat(rel(h, r))) for r in (".config/hypr/hyprland.conf", ".config/hypr/alpe.conf", DROP)}
    st_sich = baeume.stand(h, SICH)
    rc, aus = lauf(h, w_paket, "--undo")
    neue_ok = all(lies_b(rel(h, r + ".vor-undo")) == b and (os.stat(rel(h, r + ".vor-undo")).st_mode & 0o7777)
                  == (st.st_mode & 0o7777) and os.stat(rel(h, r + ".vor-undo")).st_mtime_ns == st.st_mtime_ns
                  for r, (b, st) in vorher_b.items() if os.path.exists(rel(h, r + ".vor-undo")))
    check(rc == 0 and neue_ok and all(os.path.exists(rel(h, r + ".vor-undo")) for r in vorher_b)
          and baeume.unterschiede(st_sich, baeume.stand(h, SICH)) == [] and reste(h) == []
          and "Rückweg: die Sicherungen zurückkopieren" in aus,
          "N5 j, h: Welt von 1.1 – vorhandene Sicherungen bytegleich (Inhalt, Inode, Zeit), neue .vor-undo mit Inhalt, "
          "Rechten und Zeit des Originals, keine Reste, der Rückweg genannt", aus[-600:])

    # N2: Abbruch an jeder der acht Stellen, dann fortgesetzt – Endstand vollständig, keine Reste (seit 2.1 vom 08.12.2026,
    # Befund 1 der Prüfung zu c4fc74f: Temp-Datei von hyprland.conf, vor dem Verknüpfen der Sicherung, Sicherung verknüpft
    # vor dem Umbenennen, nach dem Umbenennen, dann Sicherung und Entfernen von alpe.conf und Drop-in)
    fehler_n2 = []
    for stelle in range(1, 9):
        h = welt11()
        alt = {r: lies_b(rel(h, r)) for r in (".config/hypr/hyprland.conf", ".config/hypr/alpe.conf", DROP)}
        r1, a1 = lauf(h, w_paket, "--undo", extra={"ALPE_BOOTSTRAP_ABBRUCH": str(stelle)})
        r2, a2 = lauf(h, w_paket, "--undo")
        ende = (lies_b(rel(h, ".config/hypr/hyprland.conf")) == REST and not os.path.lexists(rel(h, ".config/hypr/alpe.conf"))
                and not os.path.lexists(rel(h, DROP)) and all(lies_b(rel(h, r + ".vor-undo")) == b for r, b in alt.items())
                and reste(h) == [])
        if not (r1 == 99 and "ABBRUCH (erzwungen) an Stelle %d" % stelle in a1 and r2 == 0 and ende):
            fehler_n2.append((stelle, r1, r2, reste(h), a1[-200:], a2[-300:]))
    h = welt11()
    r9, _a9 = lauf(h, w_paket, "--undo", extra={"ALPE_BOOTSTRAP_ABBRUCH": "9"})
    check(fehler_n2 == [] and r9 == 0,
          "N2: Abbruch an jeder Stelle (Temp-Datei von hyprland.conf vor mv, vor dem Verknüpfen der Sicherung, Sicherung "
          "verknüpft vor mv, nach mv, Sicherung und Entfernen von alpe.conf und Drop-in) – fortgesetzt vollständig, keine "
          "Reste; es gibt genau acht Stellen", fehler_n2)
    # N2: eine fremde Änderung zwischen Lesen und Umbenennen – nichts geschrieben, alpe.conf bleibt, keine Temp-Datei
    h = welt11()
    rc, aus = lauf(h, w_paket, "--undo", extra={"ALPE_BOOTSTRAP_STOEREN": "# fremd"})
    conf_n = lies_b(rel(h, ".config/hypr/hyprland.conf")) or b""
    check(rc == 1 and b"# fremd" in conf_n and b"/.config/hypr/alpe.conf\n" in conf_n
          and os.path.isfile(rel(h, ".config/hypr/alpe.conf")) and reste(h) == []
          and "wurde seit dem Lesen geändert – nichts geschrieben" in aus,
          "N2: geändert zwischen Lesen und Umbenennen – die fremde Änderung bleibt, Zeile und alpe.conf bleiben, keine "
          "Temp-Datei, Rückgabewert 1", aus[-500:])
    # N2: eine Temp-Datei eines abgebrochenen Laufs wird auch weggeräumt, wenn die source-Zeile schon fehlt; --check nennt sie
    h = welt11()
    baeume.datei(h, ".config/hypr/hyprland.conf", "exec-once = dms run\n")
    baeume.datei(h, ".config/hypr/hyprland.conf.alpe-undo.neu", "Rest (Testbaum)\n")
    rc_c, aus_c = lauf(h, w_paket, "--undo", "--check")
    da_c = os.path.exists(rel(h, ".config/hypr/hyprland.conf.alpe-undo.neu"))
    rc, aus = lauf(h, w_paket, "--undo")
    check(da_c and "würde entfernen (Rest eines abgebrochenen Laufs)" in aus_c and rc == 0 and reste(h) == [],
          "N2: eine Temp-Datei eines abgebrochenen Laufs – --check nennt sie, --undo räumt sie weg (auch ohne source-Zeile)",
          aus_c[-400:] + aus[-300:])

    # N3: alpe.conf vom Nutzer erweitert – Zeile und Datei bleiben, genannt; der eigene Drop-in geht trotzdem
    h = welt11()
    with open(rel(h, ".config/hypr/alpe.conf"), "a", encoding="utf-8") as handle:
        handle.write("bind = SUPER, X, exec, kitty\n")
    st3 = baeume.stand(h, [".config/hypr/hyprland.conf", ".config/hypr/alpe.conf"])
    rc, aus = lauf(h, w_paket, "--undo")
    check(rc == 1 and baeume.unterschiede(st3, baeume.stand(h, [".config/hypr/hyprland.conf", ".config/hypr/alpe.conf"])) == []
          and not os.path.exists(rel(h, ".config/hypr/hyprland.conf.vor-undo"))
          and "bleibt: ~/.config/hypr/alpe.conf" in aus and not os.path.lexists(rel(h, DROP)),
          "N3: eine vom Nutzer erweiterte alpe.conf – sie und die Zeile, die sie einbindet, bleiben (genannt), keine "
          "Sicherung von hyprland.conf, der eigene Drop-in geht, Rückgabewert 1", aus[-500:])

    # N4: Welt von 1.0 mit hyprland.conf samt source-Zeile – Zeile über Temp-Datei weg (Rest bytegleich, ohne .vor-undo),
    # dann alpe.conf; tools/backend.sh use system stellt ~/.local/bin/dms von vor backend.sh wieder her
    h = heim_neu()
    baeume.baue_hyprland(h)
    baeume.datei(h, ".config/hypr/hyprland.conf",
                 "source = %s/.config/hypr/alpe.conf\nexec-once = dms run\nmonitor = , preferred, auto, 1" % h)
    st4 = baeume.stand(h, [".config/hypr/hyprland.conf.vor-alpe", ".config/hypr/.dms-backups"])
    rc, aus = lauf(h, w_ohne, "--undo")
    dms = rel(h, ".local/bin/dms")
    check(rc == 0 and lies_b(rel(h, ".config/hypr/hyprland.conf")) == REST
          and not os.path.lexists(rel(h, ".config/hypr/alpe.conf"))
          and not os.path.exists(rel(h, ".config/hypr/hyprland.conf.vor-undo")) and reste(h) == []
          and baeume.unterschiede(st4, baeume.stand(h, [".config/hypr/hyprland.conf.vor-alpe", ".config/hypr/.dms-backups"])) == []
          and not (os.path.islink(dms) and os.readlink(dms) == rel(h, ".local/lib/alpe/alpe"))
          and lies_b(dms) == b"#!/bin/sh\necho 'dms vor backend.sh (Testbaum)'\n"
          and "Rückweg: keiner" in aus and keine_falle(),
          "N4: Welt von 1.0 – source-Zeile über Temp-Datei (Rest bytegleich), dann alpe.conf; backend.sh use system stellt "
          "~/.local/bin/dms von vor backend.sh wieder her; Rückweg genannt", aus[-700:])

    # N5 c: anders eingebunden (eingerückt, CRLF, in einer anderen Datei) – Zeile und Datei bleiben, genannt
    fremd_n5 = []
    for name, conf, extra_datei in (
            ("eingerückt", b"  source = %s/.config/hypr/alpe.conf\nexec-once = dms run\n", None),
            ("CRLF", b"source = %s/.config/hypr/alpe.conf\r\nexec-once = dms run\r\n", None),
            ("andere Datei", b"source = %s/.config/hypr/alpe.conf\nexec-once = dms run\n",
             ".config/hypr/teile.conf")):
        h = welt11()
        with open(rel(h, ".config/hypr/hyprland.conf"), "wb") as handle:
            handle.write(conf.replace(b"%s", h.encode()))
        if extra_datei:
            baeume.datei(h, extra_datei, "source = ~/.config/hypr/alpe.conf\n")
        st5 = baeume.stand(h, [".config/hypr/hyprland.conf", ".config/hypr/alpe.conf"])
        rc, aus = lauf(h, w_paket, "--undo")
        if not (rc == 1 and baeume.unterschiede(st5, baeume.stand(h, [".config/hypr/hyprland.conf",
                                                                       ".config/hypr/alpe.conf"])) == []
                and "anders eingebunden" in aus):
            fremd_n5.append((name, rc, aus[-400:]))
    check(fremd_n5 == [], "N5 c: alpe.conf anders eingebunden (eingerückt, CRLF, in einer anderen Datei) – Zeile und "
                          "Datei bleiben, genannt, Rückgabewert 1", fremd_n5)
    # N5 d: die source-Zeile steht, alpe.conf fehlt – die Zeile geht
    h = welt11()
    os.remove(rel(h, ".config/hypr/alpe.conf"))
    rc, aus = lauf(h, w_paket, "--undo")
    check(rc == 0 and lies_b(rel(h, ".config/hypr/hyprland.conf")) == REST,
          "N5 d: steht die source-Zeile ohne alpe.conf, geht die Zeile (Rest bytegleich)", aus[-400:])
    # N5 l: ~/.config/hypr als Verweis (Dotfiles) – das Verweisziel wird genannt
    h = heim_neu()
    baeume.datei(h, "dotfiles/hypr/alpe.conf", "env = DMS_SHELL_DIR,%s/alpe/shell\n" % h)
    baeume.datei(h, "dotfiles/hypr/hyprland.conf", "source = %s/.config/hypr/alpe.conf\nexec-once = dms run\n" % h)
    os.symlink(rel(h, "dotfiles/hypr"), rel(h, ".config/hypr"))
    rc, aus = lauf(h, w_paket, "--undo")
    check(rc == 0 and "(liegt im Verweisziel ~/dotfiles/hypr)" in aus
          and not os.path.exists(rel(h, "dotfiles/hypr/alpe.conf")) and os.path.isfile(rel(h, "dotfiles/hypr/alpe.conf.vor-undo")),
          "N5 l: ~/.config/hypr als Verweis – geschrieben im Ziel, das Verweisziel genannt", aus[-500:])
    # N5 e: --check bei unlesbarem Stand – Rückgabewert 1
    h = welt11()
    baeume.datei(h, ".config/alpe/umzug-1.1/protokoll.json", "{kaputt\n")
    rc, aus = lauf(h, w_paket, "--check")
    check(rc == 1 and "Stand des Umzugs nicht lesbar" in aus,
          "N5 e: --check bei unlesbarem Stand des Umzugs – Rückgabewert 1", aus[-400:])

    # --- Teil 2.1 des Nachtlaufs vom 08.12.2026: NA1–NA5 der Prüfung zu 84392b7, Plan 0.8 Nr. 156 (6) --------------------
    MAIN, ALPE_C = ".config/hypr/hyprland.conf", ".config/hypr/alpe.conf"

    # NA1: nach einer Störung bleibt keine .vor-undo zurück, ein zweiter Lauf setzt fort (Sicherung mit dem neuen Inhalt)
    h = welt11()
    r1, a1 = lauf(h, w_paket, "--undo", extra={"ALPE_BOOTSTRAP_STOEREN": "# fremd"})
    ohne_alt = not os.path.lexists(rel(h, MAIN + ".vor-undo"))
    r2, a2 = lauf(h, w_paket, "--undo")
    conf2 = lies_b(rel(h, MAIN)) or b""
    check(r1 == 1 and ohne_alt and r2 == 0 and b"# fremd" in conf2 and b"/hypr/alpe.conf" not in conf2
          and b"# fremd" in (lies_b(rel(h, MAIN + ".vor-undo")) or b"") and not os.path.lexists(rel(h, ALPE_C))
          and reste(h) == [],
          "NA1: nach einer Störung keine .vor-undo von hyprland.conf; der zweite Lauf setzt fort (Sicherung mit der fremden "
          "Zeile, source-Zeile und alpe.conf weg, keine Reste)", a1[-300:] + a2[-400:])
    # NA1: Abbruch vor dem Umbenennen (Stelle 1), danach vom Nutzer bearbeitet – der nächste Lauf setzt fort
    h = welt11()
    ra, aa = lauf(h, w_paket, "--undo", extra={"ALPE_BOOTSTRAP_ABBRUCH": "1"})
    with open(rel(h, MAIN), "a", encoding="utf-8") as handle:
        handle.write("\n# später bearbeitet\n")
    rb, ab = lauf(h, w_paket, "--undo")
    check(ra == 99 and "Temp-Datei von hyprland.conf geschrieben" in aa and rb == 0
          and b"# sp\xc3\xa4ter bearbeitet" in (lies_b(rel(h, MAIN + ".vor-undo")) or b"")
          and b"/hypr/alpe.conf" not in (lies_b(rel(h, MAIN)) or b"") and reste(h) == [],
          "NA1: Abbruch vor dem Umbenennen, danach bearbeitet – der nächste Lauf setzt fort, die Sicherung hat den "
          "bearbeiteten Stand", aa[-200:] + ab[-400:])
    # NA1 (Befund 1 der Prüfung zu c4fc74f): Abbruch nach dem Verknüpfen der Sicherung, vor dem Umbenennen (Stelle 3) –
    # unverändert fortgesetzt: vollständig; danach bearbeitet: der benannte Halt (Restfall, die Sicherung bleibt)
    h = welt11()
    r3, a3 = lauf(h, w_paket, "--undo", extra={"ALPE_BOOTSTRAP_ABBRUCH": "3"})
    sich3 = lies_b(rel(h, MAIN + ".vor-undo"))
    r3b, a3b = lauf(h, w_paket, "--undo")
    ok3 = (r3 == 99 and "Sicherung von hyprland.conf verknüpft, vor dem Umbenennen" in a3 and sich3 is not None
           and b"/hypr/alpe.conf" in sich3 and r3b == 0 and b"/hypr/alpe.conf" not in (lies_b(rel(h, MAIN)) or b"")
           and lies_b(rel(h, MAIN + ".vor-undo")) == sich3 and reste(h) == [])
    h = welt11()
    r3c, a3c = lauf(h, w_paket, "--undo", extra={"ALPE_BOOTSTRAP_ABBRUCH": "3"})
    with open(rel(h, MAIN), "a", encoding="utf-8") as handle:
        handle.write("\n# später bearbeitet\n")
    st_3c = baeume.stand(h, [MAIN, MAIN + ".vor-undo", ALPE_C])
    r3d, a3d = lauf(h, w_paket, "--undo")
    ok3 = (ok3 and r3c == 99 and r3d == 1 and "hyprland.conf.vor-undo gibt es schon (anderer Inhalt; angelegt " in a3d
           and baeume.unterschiede(st_3c, baeume.stand(h, [MAIN, MAIN + ".vor-undo", ALPE_C])) == [])
    check(ok3, "NA1: Abbruch nach dem Verknüpfen der Sicherung (vor mv) – unverändert fortgesetzt: vollständig, Sicherung "
               "bleibt gleich; danach bearbeitet: Halt mit Herkunft, nichts geändert (Restfall)",
          a3[-200:] + a3b[-300:] + a3d[-300:])
    # NA1: eine vorhandene, abweichende .vor-undo – die Meldung nennt Anlage- und Stand-Zeit (Befund 2 der Prüfung zu
    # c4fc74f: «angelegt» ist die ctime, «Stand vom» die übernommene Änderungszeit; die Herkunft nur als «womöglich»)
    h = welt11()
    baeume.datei(h, MAIN + ".vor-undo", "alter Stand (Testbaum)\n")
    st_h = baeume.stand(h, [MAIN, ALPE_C])
    rc, aus = lauf(h, w_paket, "--undo")
    check(rc == 1 and "(anderer Inhalt; angelegt " in aus and ", Stand vom " in aus
          and "womöglich von einem früheren «bootstrap.sh --undo»" in aus
          and baeume.unterschiede(st_h, baeume.stand(h, [MAIN, ALPE_C])) == [] and reste(h) == [],
          "NA1: vorhandene, abweichende .vor-undo – Halt mit Anlage- und Stand-Zeit, Zeile und alpe.conf bleiben", aus[-400:])

    # NA5: ein Verweis als .vor-undo – Halt, nichts geändert, der Verweis bleibt
    h = welt11()
    os.symlink(rel(h, ".config/hypr/irgendwo.conf"), rel(h, MAIN + ".vor-undo"))
    st_v = baeume.stand(h, [MAIN, ALPE_C, MAIN + ".vor-undo"])
    rc, aus = lauf(h, w_paket, "--undo")
    check(rc == 1 and baeume.unterschiede(st_v, baeume.stand(h, [MAIN, ALPE_C, MAIN + ".vor-undo"])) == []
          and os.path.islink(rel(h, MAIN + ".vor-undo")) and reste(h) == [],
          "NA5: ein Verweis als hyprland.conf.vor-undo – Halt (1), nichts geändert, der Verweis bleibt", aus[-400:])

    # NA3: eine *.conf als Datei-Verweis (stow je Datei), die alpe.conf einbindet – erkannt, Zeile und Datei bleiben
    h = welt11()
    baeume.datei(h, "dotfiles/teile.conf", "source = ~/.config/hypr/alpe.conf\n")
    os.symlink(rel(h, "dotfiles/teile.conf"), rel(h, ".config/hypr/teile.conf"))
    st_3 = baeume.stand(h, [MAIN, ALPE_C])
    rc, aus = lauf(h, w_paket, "--undo")
    check(rc == 1 and "anders eingebunden" in aus and "teile.conf" in aus
          and baeume.unterschiede(st_3, baeume.stand(h, [MAIN, ALPE_C])) == [],
          "NA3: Einbindung in einer *.conf als Datei-Verweis – erkannt, Zeile und alpe.conf bleiben, Rückgabewert 1",
          aus[-400:])

    # Punkt «nach Ermessen»: eine source-Zeile auf eine andere …/hypr/alpe.conf gilt nicht als eigene
    h = welt11()
    baeume.datei(h, MAIN, "source = /srv/fremd/hypr/alpe.conf\nexec-once = dms run\n")
    st_q = baeume.stand(h, [MAIN, ALPE_C])
    rc, aus = lauf(h, w_paket, "--undo")
    check(rc == 1 and "anders eingebunden" in aus and baeume.unterschiede(st_q, baeume.stand(h, [MAIN, ALPE_C])) == [],
          "Nach Ermessen: «source = …» auf eine andere hypr/alpe.conf ist nicht die eigene Zeile – bleibt, genannt",
          aus[-400:])

    # NA4: --check nennt den Halt an einer vorhandenen, abweichenden .vor-undo des Drop-ins; der echte Lauf hält dort an
    h = welt11()
    baeume.datei(h, DROP + ".vor-undo", "fremder Stand (Testbaum)\n")
    st_d = baeume.stand(h, [DROP, DROP + ".vor-undo"])
    rc_c, aus_c = lauf(h, w_paket, "--undo", "--check")
    rc, aus = lauf(h, w_paket, "--undo")
    check(rc_c == 1 and "hielte an: ~/.config/systemd/user/dms.service.d/alpe.conf.vor-undo" in aus_c
          and rc == 1 and baeume.unterschiede(st_d, baeume.stand(h, [DROP, DROP + ".vor-undo"])) == [],
          "NA4: --undo --check nennt den Halt an einer abweichenden .vor-undo des Drop-ins (1); der echte Lauf hält dort "
          "an, Drop-in und Sicherung bleiben", aus_c[-400:] + aus[-300:])
    # NA4: scheitert rm (Ordner schreibgeschützt, im Temp-HOME), steht nicht «entfernt», Rückgabewert 1 – Welt von 1.0
    h = heim_neu()
    baeume.baue_hyprland(h)
    baeume.datei(h, MAIN, "exec-once = dms run\n")
    os.chmod(rel(h, ".config/hypr"), 0o555)
    os.chmod(rel(h, ".config/systemd/user/dms.service.d"), 0o555)
    try:
        a0 = stand_attrappen()
        rc, aus = lauf(h, w_ohne, "--undo")
        neu4 = stand_attrappen()[len(a0):].splitlines()
    finally:
        os.chmod(rel(h, ".config/hypr"), 0o755)
        os.chmod(rel(h, ".config/systemd/user/dms.service.d"), 0o755)
    check(rc == 1 and os.path.isfile(rel(h, ALPE_C)) and os.path.isfile(rel(h, DROP))
          and "nicht entfernt: ~/.config/hypr/alpe.conf" in aus and "entfernt: ~/.config/hypr/alpe.conf" not in aus.replace("nicht entfernt", "")
          and "nicht entfernt: ~/.config/systemd/user/dms.service.d/alpe.conf" in aus
          and "systemctl --user daemon-reload" not in neu4,
          "NA4: Welt von 1.0, rm scheitert – «nicht entfernt» statt «entfernt», kein daemon-reload, Rückgabewert 1",
          "%s\n%s" % (neu4, aus[-500:]))

    # Nr. 156 (6), Welt von 1.0 und hypr/alpe.conf (b): eine erweiterte, eine verlinkte alpe.conf und eine fremde
    # Einbindung bleiben samt Zeile, genannt; der Drop-in von 1.0 geht trotzdem
    welt10 = []
    for name in ("erweitert", "Verweis", "fremde Einbindung"):
        h = heim_neu()
        baeume.baue_hyprland(h)
        baeume.datei(h, MAIN, "source = %s/.config/hypr/alpe.conf\nexec-once = dms run\n" % h)
        if name == "erweitert":
            with open(rel(h, ALPE_C), "a", encoding="utf-8") as handle:
                handle.write("bind = SUPER, X, exec, kitty\n")
        elif name == "Verweis":
            inhalt = lies(rel(h, ALPE_C))
            baeume.datei(h, "dotfiles/alpe.conf", inhalt)
            os.remove(rel(h, ALPE_C))
            os.symlink(rel(h, "dotfiles/alpe.conf"), rel(h, ALPE_C))
        else:
            baeume.datei(h, ".config/hypr/teile.conf", "source = ~/.config/hypr/alpe.conf\n")
        st_w = baeume.stand(h, [MAIN, ALPE_C])
        rc, aus = lauf(h, w_ohne, "--undo")
        if not (rc == 1 and baeume.unterschiede(st_w, baeume.stand(h, [MAIN, ALPE_C])) == []
                and ("bleibt: ~/.config/hypr/alpe.conf" in aus or "anders eingebunden" in aus)
                and not os.path.lexists(rel(h, DROP))):
            welt10.append((name, rc, aus[-400:]))
    check(welt10 == [], "Nr. 156 (6): Welt von 1.0 – erweiterte bzw. verlinkte alpe.conf und eine fremde Einbindung "
                        "bleiben samt Zeile (genannt, Rückgabewert 1), der Drop-in von 1.0 geht", welt10)

    # K2 der Prüfung zu 439e86d: ein HOME mit Zeichen, die in ERE bzw. für den sed-Trenner etwas bedeuten ([ ] { } + ( ) %)
    # – die eigene Zeile wird erkannt und entfernt, grep warnt nicht («stray \»), eine fremde Einbindung bleibt erkannt
    sonder = []
    for fremd_s in (False, True):
        h = baeume.neues_heim(PRAEFIX + "heim-s[o]n{d}e+r(x)%-")
        heime.append(h)
        baeume.baue_hyprland(h)
        baeume.datei(h, ALPE_C, "# Alpe: die Shell aus %s/alpe/shell starten. Zurueck: bash %s/alpe/bootstrap.sh --undo\n"
                                "env = DMS_SHELL_DIR,%s/alpe/shell\n" % (h, h, h))
        baeume.datei(h, MAIN, "source = %s/.config/hypr/alpe.conf\nexec-once = dms run\n" % h)
        if fremd_s:
            baeume.datei(h, ".config/hypr/teile.conf", "source = ~/.config/hypr/alpe.conf\n")
        rc, aus = lauf(h, w_paket, "--undo")
        conf_s = lies_b(rel(h, MAIN)) or b""
        if fremd_s:
            ok_s = rc == 1 and "anders eingebunden" in aus and b"/hypr/alpe.conf" in conf_s
        else:
            ok_s = rc == 0 and conf_s == b"exec-once = dms run\n" and not os.path.lexists(rel(h, ALPE_C))
        if not (ok_s and "stray" not in aus and "warning" not in aus):
            sonder.append((fremd_s, rc, conf_s[:120], aus[-400:]))
    check(sonder == [], "K2: HOME mit [ ] { } + ( ) % im Pfad – die eigene source-Zeile geht (Rest bytegleich), keine "
                        "Warnung von grep; eine fremde Einbindung bleibt erkannt", sonder)

    # --- tools/umzug.py: die neuen Auskünfte ------------------------------------------------------------------------
    leer = heim_neu()
    env = baeume.umgebung(leer, "Hyprland", pfad_vorne=[fallen],
                          extra={"ALPE_UMZUG_NUR_TEMP": "1", "ALPE_UMZUG_WURZEL": w_ohne, "TMPDIR": baeume.TEMP})
    r_l = subprocess.run([sys.executable, "-I", os.path.join(REPO, "tools/umzug.py"), "--auskunft", "laeuft"],
                         capture_output=True, text=True, timeout=60, env=env)
    r_g = subprocess.run([sys.executable, "-I", os.path.join(REPO, "tools/umzug.py"), "--auskunft", "generation"],
                         capture_output=True, text=True, timeout=60, env=env)
    check(r_l.returncode == 1 and r_g.returncode == 1 and r_l.stdout == r_g.stdout == ""
          and not os.path.lexists(os.path.join(leer, ".config/alpe")),
          "umzug.py --auskunft laeuft/generation ohne Umzug: 1, keine Ausgabe, legt nichts an", r_l.stdout + r_g.stdout)
finally:
    # nur die eigenen Ordner dieses Laufs (nie nach Präfix – ein zweiter Lauf daneben behält seine)
    import shutil
    for pfad in [tmp] + heime:
        if os.path.isdir(pfad):
            for wurzel, ordner, _d in os.walk(pfad):
                for o in ordner:
                    try:
                        os.chmod(os.path.join(wurzel, o), 0o755)
                    except OSError:
                        pass
            shutil.rmtree(pfad, ignore_errors=True)

print()
print("%d FEHLER" % failures if failures else "alle Prüfungen bestanden")
sys.exit(1 if failures else 0)
