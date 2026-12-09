#!/usr/bin/env python3
"""Alpe: Hyprland einrichten – Anlegen samt Rückweg (Plan 7.12, Nachtlauf vom 09.12.2026, Teil 4, Stück D4.3).

    bash tools/test.sh
    env HOME="$(mktemp -d)" python3 tests/test_hypr_einrichten_anlegen.py

Prüft tools/hypr_einrichten.py ohne --check (Anlegen) und mit --zurueck im Temp-HOME, nach Punkt 2.2 vom 04.12.2026: nur am
Terminal nach Rückfrage (Pseudo-Terminal), ohne Terminal und mit «n» nichts geschrieben; die Dateien unter hypr/alpe/ mit dem
geplanten Inhalt, vorhandene nie überschrieben; die Zeilen mit Marke an ihrem Platz; hyprland.lua vorher gesichert (exklusiv);
Sicherungen vor/nach gleich (sha256, Inode, Zeit); keine Temp-Reste; Abbruch an jeder Stelle des Anlegens und des Rückwegs mit
Fortsetzen; der Rückweg stellt hyprland.lua bytegleich her, entfernt nur unveränderte eigene Dateien, die keine aktive Zeile
mehr lädt (auch keine Zeile, die die Shell ohne Marke angehängt hat, P3), und lässt die Sicherung liegen.
Nie gegen das laufende System: HOME des Tests unter dem Temp-Ordner, das Werkzeug mit ALPE_HYPR_NUR_TEMP; im PATH nur Fallen.
"""
import os
import pwd
import shutil
import stat
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WERKZEUG = os.path.join(REPO, "tools", "hypr_einrichten.py")
failures = 0


def check(cond, msg, extra=None):
    global failures
    if cond:
        print("ok    " + msg)
    else:
        failures += 1
        print("FEHLER " + msg)
        if extra is not None:
            print("       " + str(extra)[:3000])


temp = os.path.realpath(tempfile.gettempdir())
heim0 = os.path.realpath(os.environ.get("HOME", "") or "/")
try:
    echt = os.path.realpath(pwd.getpwuid(os.getuid()).pw_dir)
except KeyError:
    echt = ""
if not heim0.startswith(temp + os.sep) or (echt and (heim0 == echt or heim0.startswith(echt + os.sep))):
    print("ABBRUCH: HOME=%r liegt nicht unter einem Temp-Ordner – der Test läuft nur mit eigenem Temp-HOME" % heim0)
    sys.exit(2)

sys.path.insert(0, os.path.join(REPO, "tests"))
import umzug_baeume as baeume  # noqa: E402

os.umask(0o022)                                          # K24: Rechte neuer Dateien damit 0644 (auch im Werkzeug, vererbt)
NEU = 0o644
heime = []
tmp = tempfile.mkdtemp(prefix="alpe-test-hypr-anlegen-", dir=baeume.TEMP)
try:
    fallen = os.path.join(tmp, "fallen")
    protokoll_fallen = os.path.join(tmp, "fallen.txt")
    os.makedirs(fallen)
    for n in ("systemctl", "hyprctl", "Hyprland", "loginctl", "sudo", "pacman", "dnf"):
        p = os.path.join(fallen, n)
        with open(p, "w", encoding="utf-8") as handle:
            handle.write('#!/bin/bash\necho "FALLE %s $*" >> "%s"\nexit 97\n' % (n, protokoll_fallen))
        os.chmod(p, 0o755)
    wurzel = os.path.join(tmp, "wurzel-leer")
    os.makedirs(wurzel)

    BEISPIEL = ("-- Beispielkonfiguration von Hyprland (Testbaum)\n"
                "hl.config({ general = { gaps_in = 4 } })\n"
                "hl.bind(\"SUPER + Q\", hl.dsp.exec_cmd(\"kitty\"))\n"
                "hl.bind(\"SUPER + M\", hl.dsp.exit())\n")
    SICH = [".config/hypr/.alpe-backups/2026-01-01_00-00-00/hyprland.lua", ".config/hypr/hyprland.lua.vor-alpe"]
    DATEIEN = ("start", "regeln", "binds", "binds-user", "colors", "layout", "outputs", "cursor", "input", "windowrules")

    def baum(name):
        h = baeume.neues_heim("alpe-test-hypr-anlegen-%s-" % name)
        heime.append(h)
        baeume.datei(h, ".config/hypr/hyprland.lua", BEISPIEL, 0o640)    # K24: andere Rechte als eine neue Datei
        baeume.datei(h, SICH[0], "-- Sicherung von Alpe (Testbaum)\n")
        baeume.datei(h, SICH[1], "-- hyprland vor Alpe (Testbaum)\n")
        return h

    def rechte(h, rel):
        return stat.S_IMODE(os.lstat(os.path.join(h, rel)).st_mode)

    def wie_vorher(vorher, nachher, auch=()):
        """K23/K24 der Prüfung zu D4.3: Unterschiede des ganzen Baums nach Anlegen und Rückweg, ausser den erlaubten – neu
        das Protokoll (samt ~/.config/alpe) und die Sicherung des Laufs, die Änderungszeit der zwei Ordner, in denen etwas
        entstand oder verschwand, und Inode/Zeit von hyprland.lua (Nr. 157 (9)); Inhalt und Rechte überall gleich."""
        aus = []
        for rel in sorted(set(vorher) | set(nachher)):
            a, b = vorher.get(rel), nachher.get(rel)
            if a == b:
                continue
            if a is None and (rel in (".config/alpe", ".config/alpe/hypr-einrichten.json")
                              or rel.startswith(".config/hypr/hyprland.lua.vor-alpe-einrichten-")):
                continue
            if a and b and rel in (".config", ".config/hypr", ".config/hypr/hyprland.lua") + tuple(auch) and (
                    a[0], a[1], a[4]) == (b[0], b[1], b[4]):
                continue
            aus.append((rel, a, b))
        return aus

    def umgebung(h, extra=None):
        env = {"HOME": h, "XDG_CONFIG_HOME": os.path.join(h, ".config"), "XDG_STATE_HOME": os.path.join(h, ".local/state"),
               "XDG_CACHE_HOME": os.path.join(h, ".cache"), "XDG_DATA_HOME": os.path.join(h, ".local/share"),
               "PATH": fallen, "LANG": "C.UTF-8", "ALPE_HYPR_NUR_TEMP": "1", "ALPE_UMZUG_NUR_TEMP": "1",
               "ALPE_UMZUG_WURZEL": wurzel, "TMPDIR": baeume.TEMP,
               # D4.6: Paketwurzel für die Beispieldatei von Hyprland – leer, ausser ein Fall setzt eine eigene
               "ALPE_HYPR_WURZEL": wurzel}
        env.update(extra or {})
        return env

    def lauf(h, *args, extra=None):
        return subprocess.run([sys.executable, "-I", WERKZEUG] + list(args), capture_output=True, text=True, timeout=120,
                              env=umgebung(h, extra), stdin=subprocess.DEVNULL, cwd=h)

    def lauf_pty(h, antwort, *args, extra=None):
        master, slave = os.openpty()
        p = subprocess.Popen([sys.executable, "-I", WERKZEUG] + list(args), stdin=slave, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, text=True, env=umgebung(h, extra), cwd=h)
        os.close(slave)
        os.write(master, (antwort + "\n").encode())
        out, err = p.communicate(timeout=120)
        os.close(master)
        return p.returncode, out + err

    def lies_b(h, rel):
        p = os.path.join(h, rel)
        return open(p, "rb").read() if os.path.isfile(p) else None

    def reste(h):
        aus = []
        for ort, _o, ds in os.walk(os.path.join(h, ".config")):
            aus += [os.path.relpath(os.path.join(ort, n), h) for n in ds if n.endswith(".neu")]
        return aus

    def sicherungen_des_laufs(h):
        o = os.path.join(h, ".config/hypr")
        return sorted(n for n in os.listdir(o) if n.startswith("hyprland.lua.vor-alpe-einrichten-")) if os.path.isdir(o) else []

    # --- ohne Terminal, mit «n»: nichts geschrieben ---------------------------------------------------------------------
    h = baum("frage")
    st0 = baeume.stand(h)
    r = lauf(h)
    rc_n, aus_n = lauf_pty(h, "n")
    a_offen = lauf(h, "--auskunft", "offen")
    check(r.returncode == 5 and "kein Terminal – nichts geschrieben" in r.stdout and rc_n == 3
          and "Hyprland so für Alpe einrichten?" in aus_n and "Nichts geschrieben." in aus_n
          and a_offen.returncode == 0 and baeume.unterschiede(st0, baeume.stand(h)) == [],
          "D4.3, D4.5, K28: ohne Terminal 5, am Terminal mit «n» 3 – nichts geschrieben (ganzer Baum samt Zeiten); "
          "«--auskunft offen» 0 (es gäbe etwas anzulegen)", (r.stdout[-600:], aus_n[-600:], a_offen.returncode))
    # D4.5: keine Konfiguration von Hyprland – Rückgabewert 4 (Anlegen und Auskunft), nichts geschrieben
    h = baeume.neues_heim("alpe-test-hypr-anlegen-leer-")
    heime.append(h)
    os.makedirs(os.path.join(h, ".config"), exist_ok=True)
    st_l = baeume.stand(h)
    rc_l, aus_l = lauf_pty(h, "j")
    a_l = lauf(h, "--auskunft", "offen")
    check(rc_l == 4 and a_l.returncode == 4 and "Hyprland einmal" in aus_l
          and baeume.unterschiede(st_l, baeume.stand(h)) == [],
          "D4.5: ohne Konfiguration von Hyprland – Anlegen und «--auskunft offen» enden mit 4, nichts geschrieben",
          (rc_l, a_l.returncode, aus_l[-400:]))

    # --- mit «j»: angelegt ---------------------------------------------------------------------------------------------
    h = baum("anlegen")
    geplant = {n: lauf(h, "--inhalt", n).stdout for n in DATEIEN}
    st_sich = baeume.stand(h, SICH)
    st_anfang = baeume.stand(h)
    rc_j, aus_j = lauf_pty(h, "j")
    falsche_rechte = [(rel, oct(rechte(h, rel))) for rel, soll in
                      [(".config/hypr/hyprland.lua", 0o640)] + [(".config/hypr/alpe/%s.lua" % n, NEU) for n in DATEIEN]
                      + [(".config/hypr/" + s, 0o640) for s in sicherungen_des_laufs(h)]
                      if not os.path.isfile(os.path.join(h, rel)) or rechte(h, rel) != soll]
    check(rc_j == 0 and falsche_rechte == [],
          "D4.3 (K24): hyprland.lua behält ihre Rechte (0640), die Sicherung bekommt sie, neue Teile 0644 (umask 022)",
          falsche_rechte)
    neu_lua = (lies_b(h, ".config/hypr/hyprland.lua") or b"").decode()
    erwartet_lua = ('require("alpe.start") -- alpe-einrichten\nrequire("alpe.regeln") -- alpe-einrichten\n'
                    "-- Beispielkonfiguration von Hyprland (Testbaum)\nhl.config({ general = { gaps_in = 4 } })\n"
                    'require("alpe.binds") -- alpe-einrichten\nrequire("alpe.binds-user") -- alpe-einrichten\n'
                    'hl.bind("SUPER + Q", hl.dsp.exec_cmd("kitty"))\nhl.bind("SUPER + M", hl.dsp.exit())\n'
                    + "".join('require("alpe.%s") -- alpe-einrichten\n' % m
                              for m in ("colors", "outputs", "layout", "cursor", "input", "windowrules")))
    sich_lauf = sicherungen_des_laufs(h)
    inhalt_gleich = [n for n in DATEIEN if (lies_b(h, ".config/hypr/alpe/%s.lua" % n) or b"").decode() != geplant[n]]
    check(rc_j == 0 and not inhalt_gleich and neu_lua == erwartet_lua and len(sich_lauf) == 1
          and lies_b(h, ".config/hypr/" + sich_lauf[0]) == BEISPIEL.encode()
          and baeume.stand(h, SICH) == st_sich and not reste(h) and '"status": "fertig"' in (
              (lies_b(h, ".config/alpe/hypr-einrichten.json") or b"").decode()),
          "D4.3: mit «j» angelegt – zehn Dateien mit dem geplanten Inhalt, die Zeilen mit Marke an ihrem Platz (P6), "
          "hyprland.lua vorher gesichert (exklusiv, bytegleich), die übrigen Sicherungen unverändert (sha256, Inode, Zeit), "
          "keine Temp-Reste, Protokoll «fertig»", (rc_j, inhalt_gleich, sich_lauf, neu_lua[:900], aus_j[-1500:]))
    referenz = {n: lies_b(h, ".config/hypr/alpe/%s.lua" % n) for n in DATEIEN}
    st1 = baeume.stand(h)
    rc_2, aus_2 = lauf_pty(h, "j")
    a_2 = lauf(h, "--auskunft", "offen")
    check(rc_2 == 0 and "schon eingerichtet" in aus_2 and a_2.returncode == 7
          and baeume.unterschiede(st1, baeume.stand(h)) == [],
          "D4.3, K29: ein zweiter Aufruf – «schon eingerichtet», nichts geändert; «--auskunft offen» 7 (nichts zu tun)",
          aus_2[-500:])
    # K29 der Prüfung zu b67fc63: ein Protokoll, das kein Objekt ist ([1]) – die Auskunft endet mit 6 (Fehler), nicht mit 1
    # oder 7; das Anlegen mit 1 (Absturz bzw. Fehler), beides ohne zu schreiben; ein nicht lesbares Protokoll: Anlegen 1
    h_k = baum("protokoll-kaputt")                     # eigener Name: h braucht der Rückweg unten noch
    baeume.datei(h_k, ".config/alpe/hypr-einrichten.json", "[1]\n")
    a_k = lauf(h_k, "--auskunft", "offen")
    baeume.datei(h_k, ".config/alpe/hypr-einrichten.json", "{kaputt\n")
    st_k2 = baeume.stand(h_k)
    rc_k, aus_k = lauf_pty(h_k, "j")
    a_k2 = lauf(h_k, "--auskunft", "offen")
    check(a_k.returncode == 6 and "Fehler – AttributeError" in a_k.stdout and rc_k == 1 and "FEHLER – Protokoll" in aus_k
          and a_k2.returncode == 6 and baeume.unterschiede(st_k2, baeume.stand(h_k)) == [],
          "K29: Protokoll [1] – «--auskunft offen» 6 (Fehler, abgefangen); Protokoll nicht lesbar – Anlegen 1 (Fehler, "
          "Frage 1), Auskunft 6; nichts geschrieben", (a_k.returncode, a_k.stdout[-300:], rc_k, aus_k[-300:]))
    # --- Rückweg: Probelauf, dann zurück --------------------------------------------------------------------------------
    rz = lauf(h, "--zurueck", "--check")
    check(rz.returncode == 0 and "würde entfernen – Zeile: require(\"alpe.binds\") -- alpe-einrichten" in rz.stdout
          and "würde entfernen: ~/.config/hypr/alpe/binds.lua" in rz.stdout
          and baeume.unterschiede(st1, baeume.stand(h)) == [],
          "D4.3: «--zurueck --check» nennt Zeilen und Dateien und ändert nichts", rz.stdout[-1200:])
    z = lauf(h, "--zurueck")
    rest = wie_vorher(st_anfang, baeume.stand(h))
    check(z.returncode == 0 and lies_b(h, ".config/hypr/hyprland.lua") == BEISPIEL.encode()
          and not os.path.lexists(os.path.join(h, ".config/hypr/alpe"))
          and lies_b(h, ".config/hypr/" + sich_lauf[0]) == BEISPIEL.encode() and baeume.stand(h, SICH) == st_sich
          and not reste(h) and '"status": "zurueckgenommen"' in (lies_b(h, ".config/alpe/hypr-einrichten.json") or b"").decode()
          and rest == [],
          "D4.3: der Rückweg stellt hyprland.lua bytegleich her, entfernt die Dateien und den neuen Ordner hypr/alpe, lässt "
          "die Sicherung liegen; Protokoll «zurückgenommen»; der ganze Baum wie vorher samt Rechten (K24)",
          (rest[:5], z.stdout[-1500:]))

    # --- P3: eine Zeile der Shell ohne Marke lädt colors – die Datei bleibt; eine geänderte Datei bleibt ------------------
    h = baum("p3")
    rc_a, _a = lauf_pty(h, "j")
    with open(os.path.join(h, ".config/hypr/hyprland.lua"), "a", encoding="utf-8") as handle:
        handle.write("\n-- Alpe: eingebundene Dateien\nrequire(\"alpe.colors\")\n")
    # robust für Gegenproben: auf einem Stand ohne Anlegen fehlt die Datei – dann wird die Prüfung rot, kein Abbruch
    if os.path.isfile(os.path.join(h, ".config/hypr/alpe/binds-user.lua")):
        with open(os.path.join(h, ".config/hypr/alpe/binds-user.lua"), "a", encoding="utf-8") as handle:
            handle.write("hl.bind(\"SUPER + Z\", hl.dsp.exec_cmd(\"foot\"))\n")
    # T44 der Prüfung zu D4.3: eine Zeile mit Marke, vom Nutzer in eine eigene Datei übernommen, lädt dort weiter
    baeume.datei(h, ".config/hypr/eigen.lua", 'require("alpe.input") -- alpe-einrichten\n')
    z = lauf(h, "--zurueck")
    da = sorted(n for n in os.listdir(os.path.join(h, ".config/hypr/alpe"))) if os.path.isdir(os.path.join(h, ".config/hypr/alpe")) else []
    lua_nach = (lies_b(h, ".config/hypr/hyprland.lua") or b"").decode()
    check(rc_a == 0 and z.returncode == 0 and da == ["binds-user.lua", "colors.lua", "input.lua"]
          and "bleibt (noch geladen von ~/.config/hypr/hyprland.lua): ~/.config/hypr/alpe/colors.lua" in z.stdout
          and "bleibt (noch geladen von ~/.config/hypr/eigen.lua): ~/.config/hypr/alpe/input.lua" in z.stdout
          and "bleibt (seit dem Anlegen geändert): ~/.config/hypr/alpe/binds-user.lua" in z.stdout
          and "-- alpe-einrichten" not in lua_nach and 'require("alpe.colors")' in lua_nach
          and lies_b(h, ".config/hypr/eigen.lua") == b'require("alpe.input") -- alpe-einrichten\n',
          "D4.3 (P3, T44): der Rückweg lässt eine Datei, die eine Zeile der Shell ohne Marke lädt, eine, die eine Zeile mit "
          "Marke in einer eigenen Datei lädt, und eine seither geänderte Datei stehen und nennt alle drei; die Zeilen mit "
          "Marke in hyprland.lua sind weg, die der Shell und die eigene Datei bleiben", (da, z.stdout[-1200:]))

    # --- K25: CRLF und ohne letzten Zeilenumbruch; danach geändert (Rückweg Zeile für Zeile) -----------------------------
    CRLF = b'-- Testbaum mit CRLF\r\nhl.bind("SUPER + Q", hl.dsp.exec_cmd("kitty"))\r\n-- ohne letzten Umbruch'
    h = baum("crlf")
    with open(os.path.join(h, ".config/hypr/hyprland.lua"), "wb") as handle:    # Bytes, die Edit nicht schreibt (Nr. 157 (1))
        handle.write(CRLF)
    st_crlf = baeume.stand(h)
    rc_c, aus_c = lauf_pty(h, "j")
    mitte = lies_b(h, ".config/hypr/hyprland.lua") or b""
    zeilen_ok = (b'require("alpe.start") -- alpe-einrichten\r\n' in mitte and b"\n" not in mitte.replace(b"\r\n", b"")
                 and mitte.startswith(b'require("alpe.start") -- alpe-einrichten\r\nrequire("alpe.regeln") -- '
                                      b'alpe-einrichten\r\n-- Testbaum mit CRLF\r\n'))
    z = lauf(h, "--zurueck")
    rest = wie_vorher(st_crlf, baeume.stand(h))
    check(rc_c == 0 and zeilen_ok and z.returncode == 0 and lies_b(h, ".config/hypr/hyprland.lua") == CRLF and rest == [],
          "D4.3 (K25): hyprland.lua mit CRLF und ohne letzten Umbruch – eigene Zeilen mit CRLF eingefügt, die des Nutzers "
          "unverändert; der Rückweg stellt sie bytegleich her, ganzer Baum wie vorher", (mitte[:400], rest[:3], aus_c[-600:]))
    h = baum("crlf-geaendert")
    with open(os.path.join(h, ".config/hypr/hyprland.lua"), "wb") as handle:
        handle.write(CRLF)
    rc_c, _c = lauf_pty(h, "j")
    with open(os.path.join(h, ".config/hypr/hyprland.lua"), "ab") as handle:
        handle.write(b"-- vom Nutzer danach\r\n")
    z = lauf(h, "--zurueck")
    check(rc_c == 0 and z.returncode == 0
          and lies_b(h, ".config/hypr/hyprland.lua") == CRLF + b"\r\n-- vom Nutzer danach\r\n"
          and rechte(h, ".config/hypr/hyprland.lua") == 0o640,
          "D4.3 (K25): nach einer Änderung des Nutzers entfernt der Rückweg nur die eigenen Zeilen – die übrigen samt CRLF "
          "bleiben (die letzte Zeile behält das beim Einfügen ergänzte Ende), Rechte 0640",
          (lies_b(h, ".config/hypr/hyprland.lua") or b"")[-200:])
    # T47 der Prüfung zu D4.3N: ein Seitenvorschub (\x0c) in einem Kommentar trennt keine Zeile
    FF = b'-- Notiz\x0chl.bind("SUPER + Q", hl.dsp.exit())\nhl.bind("SUPER + M", hl.dsp.exit())\n'
    h = baum("seitenvorschub")
    with open(os.path.join(h, ".config/hypr/hyprland.lua"), "wb") as handle:
        handle.write(FF)
    rc_ff, aus_ff = lauf_pty(h, "j")
    neu_ff = lies_b(h, ".config/hypr/hyprland.lua") or b""
    check(rc_ff == 0 and b'-- Notiz\x0chl.bind("SUPER + Q", hl.dsp.exit())\nrequire("alpe.binds") -- alpe-einrichten\n' in neu_ff,
          "D4.3 (T47): eine Zeile mit Seitenvorschub im Kommentar bleibt ganz; binds kommt vor die erste echte Bindung",
          (neu_ff[:500], aus_ff[-400:]))
    # T50 der Prüfung zu D4.4: der Probelauf zählt die Zeilen wie das Anlegen (str.splitlines() hätte «vor Zeile 3» gesagt)
    h = baum("seitenvorschub-nummer")
    with open(os.path.join(h, ".config/hypr/hyprland.lua"), "wb") as handle:
        handle.write(b'-- Notiz\x0cweiter\nhl.bind("SUPER + M", hl.dsp.exit())\n')
    r_ff = lauf(h, "--check")
    check('require("alpe.binds") -- alpe-einrichten – vor Zeile 2 (erste Bindung des Nutzers)' in r_ff.stdout,
          "D4.5 (T50): der Probelauf nennt bei einem Seitenvorschub die Zeilennummer wie das Anlegen (vor Zeile 2)",
          r_ff.stdout[-800:])
    h = baum("utf8")
    with open(os.path.join(h, ".config/hypr/hyprland.lua"), "wb") as handle:
        handle.write(b"-- ung\xfcltig in Latin-1 (Testbaum)\nhl.bind(\"SUPER + Q\", hl.dsp.exit())\n")
    st_u = baeume.stand(h)
    r = lauf(h, "--check")
    rc_u, aus_u = lauf_pty(h, "j")
    check(rc_u == 5 and "kein gültiges UTF-8" in r.stdout and "kein gültiges UTF-8" in aus_u
          and baeume.unterschiede(st_u, baeume.stand(h)) == [],
          "D4.3 (K25): eine hyprland.lua, die kein gültiges UTF-8 ist – Probelauf und Anlegen halten an, nichts geschrieben",
          (r.stdout[-400:], aus_u[-400:]))

    # --- vorhandene Datei unter hypr/alpe: nie überschrieben, im Rückweg nicht entfernt ----------------------------------
    h = baum("vorhanden")
    baeume.datei(h, ".config/hypr/alpe/colors.lua", "-- eigene Farben (Testbaum)\n")
    st_c = baeume.stand(h, [".config/hypr/alpe/colors.lua"])
    rc_v, _v = lauf_pty(h, "j")
    z = lauf(h, "--zurueck")
    check(rc_v == 0 and z.returncode == 0 and baeume.stand(h, [".config/hypr/alpe/colors.lua"]) == st_c
          and sorted(os.listdir(os.path.join(h, ".config/hypr/alpe"))) == ["colors.lua"],
          "D4.3: eine vorhandene Datei unter hypr/alpe wird nie überschrieben und im Rückweg nicht entfernt (sha256, Inode, "
          "Zeit gleich); der Ordner bleibt", z.stdout[-800:])

    # --- hyprland.lua zwischen Planen und Schreiben geändert: angehalten, nichts eingefügt --------------------------------
    h = baum("geaendert")
    rc_ab, _ab = lauf_pty(h, "j", extra={"ALPE_HYPR_ABBRUCH": "1"})
    with open(os.path.join(h, ".config/hypr/hyprland.lua"), "a", encoding="utf-8") as handle:
        handle.write("-- später geändert\n")
    rc_f, aus_f = lauf_pty(h, "j")
    check(rc_ab == 99 and rc_f == 5 and "hat sich seit dem Planen geändert" in aus_f
          and "-- alpe-einrichten" not in (lies_b(h, ".config/hypr/hyprland.lua") or b"").decode(),
          "D4.3: wurde hyprland.lua nach dem Planen geändert, hält das Fortsetzen an und fügt keine Zeile ein", aus_f[-800:])

    # --- T45 der Prüfung zu D4.3: nach einem Abbruch ist ein Umzug da – das Fortsetzen hält an ---------------------------
    h = baum("umzug-dazwischen")
    rc_ab, _ab = lauf_pty(h, "j", extra={"ALPE_HYPR_ABBRUCH": "3"})
    baeume.datei(h, ".config/alpe/umzug-1.1/protokoll.json", '{"status": "laeuft", "schritte": {}}\n')
    st_t = baeume.stand(h)
    rc_f, aus_f = lauf_pty(h, "j")
    check(rc_ab == 99 and rc_f == 5 and "seit dem Beginn dieses Laufs ist ein Umzug da" in aus_f
          and baeume.unterschiede(st_t, baeume.stand(h)) == [],
          "D4.3 (T45): ist nach einem Abbruch ein Umzug da, hält das Fortsetzen an und schreibt nichts", aus_f[-600:])

    # --- T46 der Prüfung zu D4.3 (D4.5): ein angefangener Lauf setzt ohne Terminal nicht fort ---------------------------
    h = baum("ohne-terminal-fortsetzen")
    rc_ab, _ab = lauf_pty(h, "j", extra={"ALPE_HYPR_ABBRUCH": "3"})
    st_o = baeume.stand(h)
    r_o = lauf(h)
    a_o = lauf(h, "--auskunft", "offen")
    check(rc_ab == 99 and r_o.returncode == 5 and "wird nur an einem Terminal fortgesetzt" in r_o.stdout
          and a_o.returncode == 0 and baeume.unterschiede(st_o, baeume.stand(h)) == [],
          "D4.5 (T46): ohne Terminal setzt ein angefangener Lauf nicht fort (5, nichts geschrieben); «--auskunft offen» 0",
          (r_o.stdout[-400:], a_o.returncode))

    # --- Punkt 2.2: Abbruch an jeder Stelle des Anlegens, dann fortgesetzt ------------------------------------------------
    stellen, fehler = 0, []
    for n in range(1, 200):
        h = baum("ab-anlegen")
        rc_ab, aus_ab = lauf_pty(h, "j", extra={"ALPE_HYPR_ABBRUCH": str(n)})
        if rc_ab == 0:
            break
        if rc_ab != 99:                                   # weder fertig noch erzwungener Abbruch: Fehler, Schleife endet
            fehler.append((n, rc_ab, aus_ab[-300:]))
            break
        stellen += 1
        rc_f, aus_f = lauf_pty(h, "j")
        gleich = all(lies_b(h, ".config/hypr/alpe/%s.lua" % d) == referenz[d] for d in DATEIEN)
        if not (rc_ab == 99 and rc_f == 0 and gleich and lies_b(h, ".config/hypr/hyprland.lua") == erwartet_lua.encode()
                and len(sicherungen_des_laufs(h)) == 1 and not reste(h)):
            fehler.append((n, rc_ab, rc_f, gleich, reste(h), aus_ab[-300:], aus_f[-400:]))
        shutil.rmtree(h, ignore_errors=True)
    check(stellen >= 20 and fehler == [],
          "D4.3, Punkt 2.2: Abbruch an jeder der %d Stellen des Anlegens – fortgesetzt gleich wie ohne Abbruch (Dateien, "
          "hyprland.lua, eine Sicherung), keine Temp-Reste" % stellen, fehler[:3])

    # --- Punkt 2.2: Abbruch an jeder Stelle des Rückwegs, dann fortgesetzt ----------------------------------------------
    stellen_z, fehler_z = 0, []
    for n in range(1, 200):
        h = baum("ab-zurueck")
        st_v = baeume.stand(h)
        rc_a, _a = lauf_pty(h, "j")
        rc_ab = lauf(h, "--zurueck", extra={"ALPE_HYPR_ABBRUCH": str(n)}).returncode
        if rc_ab == 0:
            break
        if rc_ab != 99:
            fehler_z.append((n, rc_a, rc_ab))
            break
        stellen_z += 1
        rc_f = lauf(h, "--zurueck").returncode
        rest = wie_vorher(st_v, baeume.stand(h))
        if not (rc_a == 0 and rc_ab == 99 and rc_f == 0 and lies_b(h, ".config/hypr/hyprland.lua") == BEISPIEL.encode()
                and not os.path.lexists(os.path.join(h, ".config/hypr/alpe")) and not reste(h) and rest == []):
            fehler_z.append((n, rc_a, rc_ab, rc_f, reste(h), rest[:3]))
        shutil.rmtree(h, ignore_errors=True)
    check(stellen_z >= 8 and fehler_z == [],
          "D4.3, Punkt 2.2: Abbruch an jeder der %d Stellen des Rückwegs – fortgesetzt wie ohne Abbruch (hyprland.lua "
          "bytegleich, hypr/alpe weg, ganzer Baum wie vorher samt Rechten), keine Temp-Reste" % stellen_z, fehler_z[:3])

    # --- K23 der Prüfung zu D4.3: Abbruch an jeder Stelle des Anlegens, dann der Rückweg -----------------------------------
    stellen_k, fehler_k = 0, []
    for n in range(1, 200):
        h = baum("ab-anlegen-zurueck")
        st_v = baeume.stand(h)
        rc_ab, aus_ab = lauf_pty(h, "j", extra={"ALPE_HYPR_ABBRUCH": str(n)})
        if rc_ab == 0:
            break
        if rc_ab != 99:
            fehler_k.append((n, rc_ab, aus_ab[-300:]))
            break
        stellen_k += 1
        z = lauf(h, "--zurueck")
        rest = wie_vorher(st_v, baeume.stand(h))
        if not (z.returncode == 0 and lies_b(h, ".config/hypr/hyprland.lua") == BEISPIEL.encode()
                and not os.path.lexists(os.path.join(h, ".config/hypr/alpe")) and not reste(h) and rest == []):
            fehler_k.append((n, z.returncode, reste(h), rest[:3], z.stdout[-500:]))
        shutil.rmtree(h, ignore_errors=True)
    check(stellen_k >= 20 and fehler_k == [],
          "D4.3 (K23), Punkt 2.2: Abbruch an jeder der %d Stellen des Anlegens, dann der Rückweg – der ganze Baum wie vorher "
          "samt Rechten (nur Protokoll und Sicherung neu), hypr/alpe weg, keine Temp-Reste" % stellen_k, fehler_k[:3])
    # === D4.6 (Fortsetzung des Nachtlaufs, Entscheide 2 und 3): Beispieldatei von Hyprland (H4 (b)), leere Teile (H7 (b)) ==
    # Die Beispieldatei liegt in einer eigenen Paketwurzel (ALPE_HYPR_WURZEL) unter usr/share/hypr/hyprland.lua – dort, wo
    # das Paket hyprland sie ablegt (pacman -Ql hyprland). Nachgebildet im Aufbau der echten Datei (mainMod, Verkettung,
    # «local x = hl.bind», Schleife, Medientaste), nicht kopiert.
    BEISPIEL_PAKET = ('-- Beispielkonfiguration von Hyprland (Testbaum, nachgebildet)\n'
                      'local terminal = "kitty"\n'
                      'local mainMod = "SUPER"\n'
                      'hl.bind(mainMod .. " + Q", hl.dsp.exec_cmd(terminal))\n'
                      'local closeWindowBind = hl.bind(mainMod .. " + C", hl.dsp.window.close())\n'
                      '-- closeWindowBind:set_enabled(false)\n'
                      'hl.bind(mainMod .. " + M", hl.dsp.exit())\n'
                      'for i = 1, 10 do\n'
                      '    local key = i % 10\n'
                      '    hl.bind(mainMod .. " + " .. key, hl.dsp.focus({ workspace = i }))\n'
                      'end\n'
                      'hl.bind("XF86AudioMute", hl.dsp.exec_cmd("wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle"), '
                      '{ locked = true })\n')
    BINDUNGS_NR = (4, 5, 7, 10, 12)                      # die Zeilen mit hl.bind (1-basiert)
    paketwurzel = os.path.join(tmp, "paketwurzel-hyprland")
    baeume.datei(paketwurzel, "usr/share/hypr/hyprland.lua", BEISPIEL_PAKET)
    PAKET = {"ALPE_HYPR_WURZEL": paketwurzel}

    def baum_beispiel(name, inhalt_lua=BEISPIEL_PAKET):
        h_ = baeume.neues_heim("alpe-test-hypr-anlegen-%s-" % name)
        heime.append(h_)
        baeume.datei(h_, ".config/hypr/hyprland.lua", inhalt_lua, 0o640)
        baeume.datei(h_, SICH[0], "-- Sicherung von Alpe (Testbaum)\n")
        return h_

    # Probelauf: jede Zeile genannt, keine Taste als belegt; ändert nichts
    h = baum_beispiel("beispiel-probe")
    st_b = baeume.stand(h)
    r_b = lauf(h, "--check", extra=PAKET)
    zeilen_b = BEISPIEL_PAKET.splitlines()
    genannt = ["  würde auskommentieren – Zeile %d: %s" % (nr, zeilen_b[nr - 1].strip()) for nr in BINDUNGS_NR]
    binds_b = lauf(h, "--inhalt", "binds", extra=PAKET).stdout
    check(r_b.returncode == 0 and "Beispieldatei von Hyprland unverändert (byteweise gleich %s/usr/share/hypr/hyprland.lua)"
          % paketwurzel in r_b.stdout and all(g_ in r_b.stdout.splitlines() for g_ in genannt)
          and r_b.stdout.count("würde auskommentieren – Zeile") == len(BINDUNGS_NR)
          and "Tasten von Alpe, die deine Konfiguration schon belegt: keine" in r_b.stdout
          and "belegt in" not in binds_b and binds_b.strip() != ""
          and baeume.unterschiede(st_b, baeume.stand(h)) == [],
          "D4.6 (H4 (b)): hyprland.lua byteweise gleich der Beispieldatei des Pakets – der Probelauf nennt jede ihrer 5 "
          "Bindungszeilen (auch in der Schleife und «local x = hl.bind»), keine Taste gilt als belegt; nichts geändert",
          r_b.stdout[-1500:])
    # ein Byte anders: die Tasten des Nutzers gewinnen wie bisher
    h = baum_beispiel("beispiel-abweichend", BEISPIEL_PAKET + "-- eigene Zeile\n")
    r_a = lauf(h, "--check", extra=PAKET)
    binds_a = lauf(h, "--inhalt", "binds", extra=PAKET).stdout
    check(r_a.returncode == 0 and "Beispieldatei von Hyprland unverändert" not in r_a.stdout
          and "würde auskommentieren" not in r_a.stdout and "belegt in" in binds_a,
          "D4.6: weicht hyprland.lua von der Beispieldatei ab, gilt weiter «die Tasten des Nutzers gewinnen» (D4.2)",
          r_a.stdout[-800:])
    # Anlegen: Bindungen mit Marke aus, Tasten von Alpe aktiv; Rückweg bytegleich, ganzer Baum wie vorher
    h = baum_beispiel("beispiel-anlegen")
    st_b = baeume.stand(h)
    rc_b, aus_b = lauf_pty(h, "j", extra=PAKET)
    lua_b = (lies_b(h, ".config/hypr/hyprland.lua") or b"").decode()
    aus_zeilen = [z for z in lua_b.splitlines() if z.lstrip().startswith("-- alpe-einrichten-aus: ")]
    erwartet_aus = [zeilen_b[nr - 1][:len(zeilen_b[nr - 1]) - len(zeilen_b[nr - 1].lstrip())] + "-- alpe-einrichten-aus: "
                    + zeilen_b[nr - 1].lstrip() for nr in BINDUNGS_NR]
    binds_ist = (lies_b(h, ".config/hypr/alpe/binds.lua") or b"").decode()
    referenz_b = lua_b
    rz_b = lauf(h, "--zurueck", "--check", extra=PAKET)
    z_b = lauf(h, "--zurueck", extra=PAKET)
    rest_b = wie_vorher(st_b, baeume.stand(h))
    check(rc_b == 0 and aus_zeilen == erwartet_aus and "belegt in" not in binds_ist and binds_ist.strip() != ""
          and 'require("alpe.binds") -- alpe-einrichten' in lua_b and rechte(h, ".config/hypr/hyprland.lua") == 0o640
          and rz_b.stdout.count("würde wieder einsetzen – Zeile der Beispieldatei") == len(BINDUNGS_NR)
          and z_b.returncode == 0 and lies_b(h, ".config/hypr/hyprland.lua") == BEISPIEL_PAKET.encode() and rest_b == [],
          "D4.6 (H4 (b)): «j» – die 5 Bindungen der Beispieldatei mit Marke auskommentiert (Einrückung bleibt), die Tasten "
          "von Alpe aktiv (nichts «belegt in»), Rechte bleiben; der Rückweg nennt jede Zeile und stellt hyprland.lua "
          "bytegleich her, ganzer Baum wie vorher", (aus_zeilen, rest_b[:3], aus_b[-800:], z_b.stdout[-600:]))
    # nach einer Änderung des Nutzers: der Rückweg Zeile für Zeile setzt die Bindungen wieder ein
    h = baum_beispiel("beispiel-geaendert")
    rc_g, _g = lauf_pty(h, "j", extra=PAKET)
    with open(os.path.join(h, ".config/hypr/hyprland.lua"), "a", encoding="utf-8") as handle:
        handle.write("-- vom Nutzer danach\n")
    # K33 der Prüfung zu D4.6: vor dem Rückweg stehen die 5 Marken in der Datei; der Rückweg läuft Zeile für Zeile (nicht
    # aus der Sicherung)
    marken_vorher = (lies_b(h, ".config/hypr/hyprland.lua") or b"").decode().count("-- alpe-einrichten-aus: ")
    z_g = lauf(h, "--zurueck", extra=PAKET)
    check(rc_g == 0 and z_g.returncode == 0 and marken_vorher == len(BINDUNGS_NR)
          and "aus der Sicherung" not in z_g.stdout
          and lies_b(h, ".config/hypr/hyprland.lua") == (BEISPIEL_PAKET + "-- vom Nutzer danach\n").encode(),
          "D4.6: nach einer Änderung des Nutzers setzt der Rückweg die Bindungen der Beispieldatei Zeile für Zeile wieder ein "
          "(mit Einrückung) und entfernt die eigenen Zeilen; die Zeile des Nutzers bleibt",
          (lies_b(h, ".config/hypr/hyprland.lua") or b"")[-600:])
    # Punkt 2.2: Abbruch an jeder Stelle des Anlegens – fortgesetzt gleich wie ohne Abbruch bzw. danach der Rückweg
    stellen_b, fehler_b = 0, []
    for n in range(1, 200):
        h = baum_beispiel("beispiel-abbruch")
        st_v = baeume.stand(h)
        rc_ab, aus_ab = lauf_pty(h, "j", extra=dict(PAKET, ALPE_HYPR_ABBRUCH=str(n)))
        if rc_ab == 0:
            break
        if rc_ab != 99:
            fehler_b.append((n, rc_ab, aus_ab[-300:]))
            break
        stellen_b += 1
        h2 = baum_beispiel("beispiel-abbruch-zurueck")
        st_v2 = baeume.stand(h2)
        rc_ab2 = lauf_pty(h2, "j", extra=dict(PAKET, ALPE_HYPR_ABBRUCH=str(n)))[0]
        rc_f, aus_f = lauf_pty(h, "j", extra=PAKET)
        z2 = lauf(h2, "--zurueck", extra=PAKET)
        rest2 = wie_vorher(st_v2, baeume.stand(h2))
        if not (rc_f == 0 and (lies_b(h, ".config/hypr/hyprland.lua") or b"").decode() == referenz_b
                and rc_ab2 == 99 and z2.returncode == 0 and lies_b(h2, ".config/hypr/hyprland.lua") == BEISPIEL_PAKET.encode()
                and rest2 == [] and not reste(h) and not reste(h2) and st_v is not None):
            fehler_b.append((n, rc_f, rest2[:3], aus_f[-300:]))
        shutil.rmtree(h, ignore_errors=True)
        shutil.rmtree(h2, ignore_errors=True)
    check(stellen_b >= 20 and fehler_b == [],
          "D4.6, Punkt 2.2: Beispieldatei – Abbruch an jeder der %d Stellen des Anlegens: fortgesetzt gleich wie ohne Abbruch; "
          "bzw. danach der Rückweg – ganzer Baum wie vorher" % stellen_b, fehler_b[:3])

    # H7 (b): leere Teile (Reparatur der Shell) werden gefüllt, ihre Rechte bleiben; der Rückweg leert sie wieder
    def baum_leer(name):
        h_ = baum(name)
        baeume.datei(h_, ".config/hypr/alpe/colors.lua", "", 0o640)
        baeume.datei(h_, ".config/hypr/alpe/binds.lua", "")
        return h_
    h = baum_leer("leer")
    st_l = baeume.stand(h)
    r_l = lauf(h, "--check")
    geplant_l = {n: lauf(h, "--inhalt", n).stdout for n in ("colors", "binds")}
    rc_l, aus_l = lauf_pty(h, "j")
    gefuellt = all((lies_b(h, ".config/hypr/alpe/%s.lua" % n) or b"").decode() == geplant_l[n] != "" for n in geplant_l)
    rechte_ok = rechte(h, ".config/hypr/alpe/colors.lua") == 0o640
    z_l = lauf(h, "--zurueck")
    auch_l = (".config/hypr/alpe", ".config/hypr/alpe/colors.lua", ".config/hypr/alpe/binds.lua")
    rest_l = wie_vorher(st_l, baeume.stand(h), auch=auch_l)
    check("colors.lua: liegt leer da" in r_l.stdout and "würde gefüllt" in r_l.stdout and rc_l == 0 and gefuellt
          and rechte_ok and "gefüllt (war leer): ~/.config/hypr/alpe/colors.lua" in aus_l
          and "geleert (war vorher leer): ~/.config/hypr/alpe/colors.lua" in z_l.stdout
          and lies_b(h, ".config/hypr/alpe/colors.lua") == b"" and rechte(h, ".config/hypr/alpe/colors.lua") == 0o640
          and lies_b(h, ".config/hypr/hyprland.lua") == BEISPIEL.encode() and rest_l == [],
          "D4.6 (H7 (b)): leere Teile werden mit dem geplanten Inhalt gefüllt (Rechte bleiben), der Rückweg leert sie "
          "wieder; der übrige Baum wie vorher (Inhalt und Rechte)", (r_l.stdout[-600:], rest_l[:3], z_l.stdout[-600:]))
    # Punkt 2.2: Abbruch an jeder Stelle des Anlegens mit leeren Teilen, danach der Rückweg
    stellen_l, fehler_l = 0, []
    for n in range(1, 200):
        h = baum_leer("leer-abbruch")
        st_v = baeume.stand(h)
        rc_ab, aus_ab = lauf_pty(h, "j", extra={"ALPE_HYPR_ABBRUCH": str(n)})
        if rc_ab == 0:
            break
        if rc_ab != 99:
            fehler_l.append((n, rc_ab, aus_ab[-300:]))
            break
        stellen_l += 1
        z = lauf(h, "--zurueck")
        rest = wie_vorher(st_v, baeume.stand(h), auch=auch_l)
        if not (z.returncode == 0 and rest == [] and not reste(h)):
            fehler_l.append((n, z.returncode, rest[:3], z.stdout[-300:]))
        shutil.rmtree(h, ignore_errors=True)
    check(stellen_l >= 20 and fehler_l == [],
          "D4.6 (H7 (b)), Punkt 2.2: Abbruch an jeder der %d Stellen des Anlegens mit leeren Teilen, danach der Rückweg – "
          "die leeren Teile wieder leer, ganzer Baum wie vorher" % stellen_l, fehler_l[:3])
    # --- K32 der Prüfung zu D4.6: eine Beispieldatei, deren Bindungen nicht sicher einzeln auskommentiert werden können ----
    k32 = []
    for name_k, beispiel_k, grund_k in (
            ("mehrzeilig", BEISPIEL_PAKET + 'hl.bind(mainMod .. " + X", function()\n    hl.dsp.exec_cmd("foot")\nend)\n',
             "schliesst ihren Aufruf nicht in derselben Zeile"),
            ("variable", BEISPIEL_PAKET.replace("-- closeWindowBind:set_enabled(false)", "closeWindowBind:set_enabled(false)"),
             "benutzt «closeWindowBind»"),
            # Teil 3.3 des Nachtlaufs vom 10.12.2026: die drei Grenzen von K32 jetzt im Code abgefangen (rot vor 3.3)
            ("zuweisung ohne local", BEISPIEL_PAKET + 'zuMachen = hl.bind(mainMod .. " + Y", hl.dsp.window.close())\n'
             'zuMachen:set_enabled(false)\n', "benutzt «zuMachen»"),
            ("feld", BEISPIEL_PAKET + 'tasten = {}\ntasten.zu = hl.bind(mainMod .. " + Y", hl.dsp.window.close())\n'
             'tasten.zu:set_enabled(false)\n', "benutzt «tasten.zu»"),
            ("blockkommentar", BEISPIEL_PAKET + 'hl.bind(mainMod .. " + Y", hl.dsp.window.close()) --[[\nalt\n]]\n',
             "öffnet einen Blockkommentar"),
            ("methode in der nächsten zeile", BEISPIEL_PAKET + 'hl.bind(mainMod .. " + Y", hl.dsp.window.close())\n'
             '    :set_enabled(false)\n', "setzt die Bindung aus Zeile")):
        wurzel_k = os.path.join(tmp, "paketwurzel-k32-" + name_k)
        baeume.datei(wurzel_k, "usr/share/hypr/hyprland.lua", beispiel_k)
        h = baum_beispiel("k32-" + name_k, beispiel_k)
        r_k = lauf(h, "--check", extra={"ALPE_HYPR_WURZEL": wurzel_k})
        binds_k = lauf(h, "--inhalt", "binds", extra={"ALPE_HYPR_WURZEL": wurzel_k}).stdout
        rc_k, _ak = lauf_pty(h, "j", extra={"ALPE_HYPR_WURZEL": wurzel_k})
        lua_k = (lies_b(h, ".config/hypr/hyprland.lua") or b"").decode()
        if not ("ihre Bindungen werden aber nicht auskommentiert" in r_k.stdout and grund_k in r_k.stdout
                and "würde auskommentieren" not in r_k.stdout and "belegt in" in binds_k and rc_k == 0
                and "-- alpe-einrichten-aus: " not in lua_k and 'require("alpe.binds") -- alpe-einrichten' in lua_k):
            k32.append((name_k, rc_k, r_k.stdout[-700:]))
    check(k32 == [], "K32, 3.3: gleicht hyprland.lua einer Beispieldatei mit mehrzeiliger Bindung, benutzter Variable aus "
                     "«local x = hl.bind» bzw. «x = hl.bind»/«t.x = hl.bind», Blockkommentar in der Bindungszeile oder "
                     "Methodenaufruf in der nächsten Zeile, wird nichts auskommentiert – der Probelauf nennt den Grund, die "
                     "Tasten des Nutzers gewinnen (wie (a))", k32)

    # --- K33 der Prüfung zu D4.6: Punkt 2.2 für die neuen Wege ------------------------------------------------------------
    # (a) leere Teile: Abbruch an jeder Stelle des Anlegens, fortgesetzt – die Teile mit dem geplanten Inhalt (auch nach
    # einem Abbruch zwischen Füllen und Protokoll), danach der Rückweg – ganzer Baum wie vorher
    stellen_lf, fehler_lf = 0, []
    for n in range(1, 200):
        h = baum_leer("leer-fortsetzen")
        st_v = baeume.stand(h)
        rc_ab, aus_ab = lauf_pty(h, "j", extra={"ALPE_HYPR_ABBRUCH": str(n)})
        if rc_ab == 0:
            break
        if rc_ab != 99:
            fehler_lf.append((n, rc_ab, aus_ab[-300:]))
            break
        stellen_lf += 1
        rc_f, aus_f = lauf_pty(h, "j")
        gefuellt_f = all((lies_b(h, ".config/hypr/alpe/%s.lua" % nm) or b"").decode() == geplant_l[nm] for nm in geplant_l)
        z = lauf(h, "--zurueck")
        rest = wie_vorher(st_v, baeume.stand(h), auch=auch_l)
        if not (rc_f == 0 and gefuellt_f and z.returncode == 0 and rest == [] and not reste(h)):
            fehler_lf.append((n, rc_f, gefuellt_f, rest[:3], aus_f[-300:]))
        shutil.rmtree(h, ignore_errors=True)
    check(stellen_lf >= 20 and fehler_lf == [],
          "K33: leere Teile – Abbruch an jeder der %d Stellen des Anlegens, fortgesetzt: die Teile mit dem geplanten Inhalt; "
          "danach der Rückweg – ganzer Baum wie vorher" % stellen_lf, fehler_lf[:3])
    # (b) Abbruch an jeder Stelle des Rückwegs – Beispieldatei bzw. leere Teile; fortgesetzt wie ohne Abbruch
    for art_r, bauen_r, extra_r, auch_r in (("Beispieldatei", lambda: baum_beispiel("rueck-beispiel"), PAKET, ()),
                                            ("leere Teile", lambda: baum_leer("rueck-leer"), {}, auch_l)):
        stellen_r, fehler_r = 0, []
        for n in range(1, 200):
            h = bauen_r()
            st_v = baeume.stand(h)
            rc_a, _a = lauf_pty(h, "j", extra=extra_r)
            rc_ab = lauf(h, "--zurueck", extra=dict(extra_r, ALPE_HYPR_ABBRUCH=str(n))).returncode
            if rc_ab == 0:
                break
            if rc_ab != 99:
                fehler_r.append((n, rc_a, rc_ab))
                break
            stellen_r += 1
            z = lauf(h, "--zurueck", extra=extra_r)
            rest = wie_vorher(st_v, baeume.stand(h), auch=auch_r)
            if not (rc_a == 0 and z.returncode == 0 and rest == [] and not reste(h)
                    and "seit dem Anlegen geändert" not in z.stdout):
                fehler_r.append((n, z.returncode, rest[:3], z.stdout[-400:]))
            shutil.rmtree(h, ignore_errors=True)
        check(stellen_r >= 8 and fehler_r == [],
              "K33 (%s): Abbruch an jeder der %d Stellen des Rückwegs, fortgesetzt – ganzer Baum wie vorher, keine Meldung "
              "«geändert» (T62)" % (art_r, stellen_r), fehler_r[:3])

    # --- Nachtlauf vom 11.12.2026, Teil 3 (A2): Orte in einer Sicherung --------------------------------------------------
    # ~/.config als Verweis in eine Sicherung, ~/.config/alpe (Ort des Protokolls) als Verweis in .alpe-backups/,
    # XDG_CONFIG_HOME auf eine Sicherung: Probelauf nennt den Halt (0), «--auskunft offen» 2, anlegen am Terminal mit «j» 5 –
    # vorher entstanden hypr/alpe, die Zeilen, die Sicherung von hyprland.lua bzw. das Protokoll in der Sicherung. Nach einem
    # Anlegen, wenn ~/.config danach in eine Sicherung zeigt, hält der Rückweg an (1). Der ganze Baum bleibt gleich (Inhalt,
    # Inode, Zeit, Rechte). Gegenstück: ~/.config als Verweis auf einen eigenen Ordner wird weiter eingerichtet.
    SICH_A2 = ".alpe-backups/2026-02-02_00-00-00"
    fehler_a2 = []
    for fall in ("config-verweis", "alpe-verweis", "xdg-config", "rueckweg"):
        h = baum("a2-" + fall)
        extra_a2 = None
        if fall == "rueckweg":
            rc_v, aus_v = lauf_pty(h, "j")
            if rc_v != 0:
                fehler_a2.append((fall, "Anlegen vorher", rc_v, aus_v[-300:]))
        if fall in ("config-verweis", "rueckweg"):
            os.makedirs(os.path.join(h, SICH_A2))
            os.rename(os.path.join(h, ".config"), os.path.join(h, SICH_A2, "config"))
            baeume.verweis(h, ".config", os.path.join(SICH_A2, "config"))
            satz = "~/.config/hypr liegt in einer Sicherung (~/%s/config/hypr)" % SICH_A2
        elif fall == "alpe-verweis":
            os.makedirs(os.path.join(h, ".alpe-backups/2026-01-01_00-00-00/alpe"))
            baeume.verweis(h, ".config/alpe", os.path.join(h, ".alpe-backups/2026-01-01_00-00-00/alpe"))
            satz = "~/.config/alpe liegt in einer Sicherung (~/.alpe-backups/2026-01-01_00-00-00/alpe)"
        else:
            os.rename(os.path.join(h, ".config"), os.path.join(h, ".konf.vor-phase-a"))
            extra_a2 = {"XDG_CONFIG_HOME": os.path.join(h, ".konf.vor-phase-a")}
            satz = "~/.konf.vor-phase-a/hypr liegt in einer Sicherung (~/.konf.vor-phase-a/hypr)"
        st0 = baeume.stand(h)
        if fall == "rueckweg":
            z_c = lauf(h, "--zurueck", "--check", extra=extra_a2)
            z = lauf(h, "--zurueck", extra=extra_a2)
            if not (z_c.returncode == 1 and z.returncode == 1 and satz in z_c.stdout and satz in z.stdout
                    and "nichts geändert" in z.stdout):
                fehler_a2.append((fall, z_c.returncode, z.returncode, z_c.stdout[-300:], z.stdout[-300:]))
        else:
            pr = lauf(h, "--check", extra=extra_a2)
            a_o = lauf(h, "--auskunft", "offen", extra=extra_a2)
            rc_j, aus_j = lauf_pty(h, "j", extra=extra_a2)
            if not (pr.returncode == 0 and "hielte an – " + satz in pr.stdout and a_o.returncode == 2
                    and rc_j == 5 and satz in aus_j and "Traceback" not in pr.stdout + aus_j):
                fehler_a2.append((fall, pr.returncode, a_o.returncode, rc_j, pr.stdout[-300:], aus_j[-300:]))
        unterschied = baeume.unterschiede(st0, baeume.stand(h))
        if unterschied:
            fehler_a2.append((fall, "Baum geändert", unterschied[:8]))
        shutil.rmtree(h, ignore_errors=True)
    check(fehler_a2 == [],
          "A2: hypr, hypr/alpe, hyprland.lua oder der Ort des Protokolls in einer Sicherung (~/.config als Verweis, "
          "~/.config/alpe als Verweis, XDG_CONFIG_HOME) – Probelauf nennt den Halt, «--auskunft offen» 2, anlegen mit «j» 5; "
          "der Rückweg hält an (1); ganzer Baum samt Sicherungen unverändert", fehler_a2[:4])
    h = baum("a2-gegenstueck")
    os.rename(os.path.join(h, ".config"), os.path.join(h, "dotfiles-config"))
    baeume.verweis(h, ".config", "dotfiles-config")
    rc_g, aus_g = lauf_pty(h, "j")
    check(rc_g == 0 and "liegt in einer Sicherung" not in aus_g
          and os.path.isfile(os.path.join(h, "dotfiles-config/hypr/alpe/binds.lua")),
          "A2: ~/.config als Verweis auf einen eigenen Ordner (keine Sicherung) – wird eingerichtet (0)", aus_g[-600:])

    # --- Nachtlauf vom 11.12.2026, Teil 3 (A3): relatives XDG_CONFIG_HOME ----------------------------------------------------
    # Ein relatives XDG_CONFIG_HOME gilt nicht (XDG Base Directory): das Werkzeug richtet ~/.config/hypr ein, nicht den Ordner
    # gleichen Namens im Arbeitsordner (die Läufe haben cwd = HOME; dort liegt ein Lockordner konf-relativ/hypr mit einer
    # eigenen hyprland.lua, der unverändert bleiben muss – vorher richtete das Werkzeug ihn ein)
    h = baum("a3-relativ")
    baeume.datei(h, "konf-relativ/hypr/hyprland.lua", BEISPIEL)
    st_lock = baeume.stand(h, ["konf-relativ"])
    pr3 = lauf(h, "--check", extra={"XDG_CONFIG_HOME": "konf-relativ"})
    rc3, aus3 = lauf_pty(h, "j", extra={"XDG_CONFIG_HOME": "konf-relativ"})
    angelegt3 = (os.path.isfile(os.path.join(h, ".config/hypr/alpe/binds.lua"))
                 and os.path.isfile(os.path.join(h, ".config/alpe/hypr-einrichten.json")))
    z3 = lauf(h, "--zurueck", extra={"XDG_CONFIG_HOME": "konf-relativ"})
    check(pr3.returncode == 0 and "~/.config/hypr/hyprland.lua" in pr3.stdout and rc3 == 0 and angelegt3
          and z3.returncode == 0
          and not os.path.lexists(os.path.join(h, ".config/hypr/alpe"))
          and baeume.unterschiede(st_lock, baeume.stand(h, ["konf-relativ"])) == [],
          "A3: XDG_CONFIG_HOME relativ («konf-relativ») – übergangen: Probelauf, Anlegen (0) und Rückweg (0) unter "
          "~/.config/hypr; der Ordner gleichen Namens im Arbeitsordner bleibt unverändert",
          (pr3.returncode, rc3, z3.returncode, pr3.stdout[-400:], aus3[-400:],
           baeume.unterschiede(st_lock, baeume.stand(h, ["konf-relativ"]))[:6]))

    # --- Auflage C2 der Prüfung zu A2: das Laden von tools/umzug.py (Schutzliste) schreibt keinen Bytecode ----------------
    # Ohne -I und mit PYTHONPYCACHEPREFIX schriebe Python den Bytecode eines geladenen Moduls unter dieses Präfix; mit
    # sys.dont_write_bytecode während des Ladens entsteht dort keine umzug*.pyc (sonst läge im Paket aus der Quelle
    # tools/__pycache__ neben dem Werkzeug)
    h = baum("c2-bytecode")
    praefix = os.path.join(tmp, "pyc-praefix")
    os.makedirs(praefix)
    env_c2 = umgebung(h, {"PYTHONPYCACHEPREFIX": praefix})
    p_c2 = subprocess.run([sys.executable, WERKZEUG, "--check"], capture_output=True, text=True, timeout=120, env=env_c2,
                          stdin=subprocess.DEVNULL, cwd=h)
    pyc_c2 = [os.path.join(o, n) for o, _d, ns in os.walk(praefix) for n in ns if n.startswith("umzug")]
    check(p_c2.returncode == 0 and "Probelauf" in p_c2.stdout and pyc_c2 == [],
          "C2: «hypr_einrichten.py --check» lädt die Schutzliste aus tools/umzug.py, ohne Bytecode zu schreiben (unter "
          "PYTHONPYCACHEPREFIX keine umzug*.pyc)", (p_c2.returncode, pyc_c2, p_c2.stdout[-400:] + p_c2.stderr[-400:]))
    check(not os.path.exists(protokoll_fallen), "keine Falle aufgerufen",
          open(protokoll_fallen).read() if os.path.exists(protokoll_fallen) else "")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
    for h_weg in heime:
        shutil.rmtree(h_weg, ignore_errors=True)

print("\n%s" % ("alle Prüfungen bestanden" if not failures else "%d FEHLER" % failures))
sys.exit(1 if failures else 0)
