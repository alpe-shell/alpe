#!/usr/bin/env python3
"""Alpe: Umzug 1.0 → 1.1 (F1; Plan 7, 7.9, 7.10, 0.8 Nr. 152).

    python3 tests/test_umzug.py

Nie gegen das laufende System: Jeder Baum entsteht in einem eigenen Temp-HOME (tests/umzug_baeume.py, erfundene
Werte), und jeder Lauf prüft als Erstes, dass sein HOME unter einem Temp-Ordner liegt und nicht das echte Home ist –
sonst bricht der ganze Test mit Rückgabewert 2 ab (Auftrag vom 04.12.2026). Fremde Programme nur als Attrappen über
ALPE_*-Variablen; vorne im PATH liegen Fallen unter den echten Namen (systemctl, busctl, kwriteconfig6, pacman, dnf,
sudo …): Erreicht ein Aufruf eine Falle, ist der Test rot.

F1.0 (Testgerüst): Beide Bäume entstehen ohne ein einziges fremdes Programm; sie enthalten, was Plan 7.9 und der
Auftrag (2.3) verlangen; für jeden Namen der Schutzliste (Plan 7.10) liegt in jedem Baum mindestens eine Sicherung; der
Vergleich der Stände erkennt jede Änderung an einer Sicherung (Inhalt, Änderungszeit, Inode, Rechte, weg, neu).
"""
import fnmatch
import json
import os
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import umzug_baeume as baeume  # noqa: E402

failures = 0


def check(cond, msg, extra=None):
    global failures
    print(("ok    " if cond else "FEHLER ") + msg)
    if not cond and extra is not None:
        print("       " + str(extra)[-1500:])
    failures += 0 if cond else 1


# Als Erstes: Die Wurzel aller Temp-HOMEs dieses Tests liegt unter dem Temp-Ordner, nicht im echten Home.
tmp = tempfile.mkdtemp(prefix="alpe-test-umzug-", dir=baeume.TEMP)
baeume.heim_pruefen(os.path.join(tmp, "x"), "Test des Umzugs")


def passt(rel, name):
    """Trifft ein Name der Schutzliste (Plan 7.10) auf den relativen Pfad einer Sicherung?"""
    if name.startswith("~/"):
        return rel == name[2:]
    if name.endswith("/"):
        return name[:-1] in rel.split("/")
    return any(fnmatch.fnmatchcase(teil, name) for teil in rel.split("/"))


try:
    # --- Wächter: HOME unter einem Temp-Ordner -------------------------------------------------------------------
    echt = baeume.echtes_home()
    check(baeume.heim_ist_temp(os.path.join(tmp, "heim")) and not baeume.heim_ist_temp(baeume.TEMP)
          and not baeume.heim_ist_temp("") and not baeume.heim_ist_temp("/") and not baeume.heim_ist_temp(echt)
          and not baeume.heim_ist_temp(os.path.join(echt, "unter")),
          "Wächter: nur ein Ordner unter %s gilt als Temp-HOME, nie das echte Home oder etwas darin" % baeume.TEMP)
    probe = subprocess.run([sys.executable, "-I", "-c",
                            "import sys; sys.path.insert(0, %r); import umzug_baeume as b; b.heim_pruefen(%r); "
                            "print('weiter')" % (HIER, echt)], capture_output=True, text=True, timeout=30)
    check(probe.returncode == 2 and "ABBRUCH" in probe.stdout and "weiter" not in probe.stdout,
          "Wächter: mit dem echten Home bricht der Lauf sofort ab (Rückgabewert 2), bevor etwas geschieht",
          probe.stdout + probe.stderr)

    # --- Aufbau ohne fremde Programme ----------------------------------------------------------------------------
    fallen = os.path.join(tmp, "fallen")
    fallen_protokoll = os.path.join(tmp, "fallen.txt")
    baeume.fallen_anlegen(fallen, fallen_protokoll)
    falle = subprocess.run(["systemctl", "--version"], capture_output=True, text=True, timeout=30,
                           env={"PATH": fallen + os.pathsep + "/usr/bin:/bin"})
    check(falle.returncode == 97 and "FALLE: systemctl --version" in open(fallen_protokoll, encoding="utf-8").read(),
          "Fallen: ein Aufruf unter dem echten Namen wird festgehalten und endet mit 97")
    os.remove(fallen_protokoll)

    baeume_sicherungen = {}
    for art, desktop in (("kde", "KDE"), ("hyprland", "Hyprland")):
        heim = baeume.neues_heim("alpe-test-umzug-%s-" % art)
        env = baeume.umgebung(heim, desktop, pfad_vorne=[fallen])
        aufbau = subprocess.run([sys.executable, "-I", "-c",
                                 "import json, sys; sys.path.insert(0, %r); import umzug_baeume as b; "
                                 "print(json.dumps(b.baue_%s(%r)))" % (HIER, art, heim)],
                                capture_output=True, text=True, timeout=60, env=env)
        check(aufbau.returncode == 0, "%s: Baum entsteht im Temp-HOME" % art, aufbau.stderr)
        check(not os.path.exists(fallen_protokoll), "%s: Aufbau ohne ein fremdes Programm (keine Falle)" % art,
              open(fallen_protokoll, encoding="utf-8").read() if os.path.exists(fallen_protokoll) else "")
        baeume_sicherungen[art] = (heim, json.loads(aufbau.stdout or "[]"))

    kde, kde_sich = baeume_sicherungen["kde"]
    hyp, hyp_sich = baeume_sicherungen["hyprland"]

    def lies(heim, rel):
        with open(os.path.join(heim, rel), encoding="utf-8") as handle:
            return handle.read()

    # --- Inhalt nach Plan 7.9 und Auftrag 2.3 --------------------------------------------------------------------
    for art, heim in (("kde", kde), ("hyprland", hyp)):
        check(os.path.isfile(os.path.join(heim, ".config/dms/settings.json"))
              and not os.path.exists(os.path.join(heim, ".config/alpe/settings.json"))
              and all(os.path.exists(os.path.join(heim, ".config/alpe", n)) for n in ("aus", "hyprlock.conf", "plugins")),
              "%s: ~/.config/dms/settings.json da, ~/.config/alpe mit aus, plugins/, hyprlock.conf, ohne settings.json "
              "(0.8 Nr. 100)" % art)
        check(os.path.isdir(os.path.join(heim, "dux-shell")) and os.path.isdir(os.path.join(heim, "alpe")),
              "%s: ~/dux-shell und ~/alpe (Repository von 1.0) da" % art)
        check(os.path.islink(os.path.join(heim, ".local/bin/alpe"))
              and os.readlink(os.path.join(heim, ".local/bin/alpe")) == os.path.join(heim, "alpe/tools/alpe"),
              "%s: ~/.local/bin/alpe ist ein Verweis ins Repository von 1.0" % art)
        check(os.path.islink(os.path.join(heim, ".local/state/DankMaterialShell")),
              "%s: Verweis DankMaterialShell → dms unter ~/.local/state" % art)
        for pid in ("alpeMeteoSwiss", "alpeRadar", "alpeSport", "claudeCodeUsage", "wetterFremd", ".repos"):
            check(os.path.isdir(os.path.join(heim, ".config/dms/plugins", pid)),
                  "%s: ~/.config/dms/plugins/%s" % (art, pid))
    wants_kde = ".config/systemd/user/graphical-session.target.wants/dms.service"
    wants_hyp = ".config/systemd/user/hyprland-session.target.wants/dms.service"
    check(os.path.islink(os.path.join(kde, wants_kde)) and not os.path.lexists(os.path.join(kde, wants_hyp)),
          "kde: dms.service gewollt von graphical-session.target")
    check(os.path.islink(os.path.join(hyp, wants_hyp)) and not os.path.lexists(os.path.join(hyp, wants_kde)),
          "hyprland: dms.service gewollt von hyprland-session.target")
    kwin = lies(kde, ".config/systemd/user/dms.service.d/kwin.conf")
    check(kwin.count("Environment=") == 2 and "QT_QPA_PLATFORMTHEME=kde" in kwin and "_QT6=" in kwin,
          "kde: fremder Drop-in an der Unit von 1.0 mit zwei Variablen (QT_QPA_PLATFORMTHEME und eine mit _QT6)")
    sperr = os.path.join(kde, ".local/share/plasma/shells/org.alpe.desktop")
    check(os.path.isdir(sperr) and not os.path.exists(os.path.join(sperr, "alpe-sperrpaket")),
          "kde: Nutzerkopie des Sperrpakets ohne Marke alpe-sperrpaket")
    kuerzel = lies(kde, ".config/kglobalshortcutsrc")
    check("\ndms-" in kuerzel and "\nalpe-" in kuerzel and "Meta+Space" in kuerzel,
          "kde: Kürzel von 1.0 (dms-*) neben schon vorhandenen von 1.1 (alpe-*)")
    check(os.path.islink(os.path.join(kde, ".config/systemd/user/plasma-plasmashell.service")),
          "kde: plasma-plasmashell.service maskiert (Verweis)")
    check("dms ipc call lock lock" in lies(hyp, ".config/hypr/dms/binds.lua"),
          "hyprland: binds.lua mit dem Sperrbefehl von 1.0 (dms ipc call lock lock)")
    check(any(n.startswith("hyprland.lua") for n in os.listdir(os.path.join(hyp, ".config/hypr/.dms-backups"))),
          "hyprland: ~/.config/hypr/.dms-backups mit einer hyprland.lua")
    check(os.path.isfile(os.path.join(hyp, ".config/hypr/hyprlock.conf.vor-alpe")),
          "hyprland: hyprlock.conf.vor-alpe")
    check('require("dms.binds")' in lies(hyp, ".config/hypr/hyprland.lua"),
          "hyprland: hyprland.lua bindet hypr/dms/*.lua mit require ein (Lua)")
    check("ExecStart=" in lies(hyp, ".config/systemd/user/dms.service.d/alpe.conf")
          and os.path.join(hyp, "dux-shell/quickshell") in lies(hyp, ".config/systemd/user/dms.service.d/alpe.conf"),
          "hyprland: Start aus ~/dux-shell/quickshell über den Drop-in von bootstrap.sh")

    # --- Sicherungen: jeder Name der Schutzliste kommt vor --------------------------------------------------------
    for art, heim, liste in (("kde", kde, kde_sich), ("hyprland", hyp, hyp_sich)):
        check(liste and all(os.path.lexists(os.path.join(heim, rel)) for rel in liste),
              "%s: alle %d genannten Sicherungen liegen im Baum" % (art, len(liste)))
        fehlend = [n for n in baeume.SCHUTZ_NAMEN if not any(passt(rel, n) for rel in liste)]
        check(not fehlend, "%s: für jeden der %d Namen der Schutzliste mindestens eine Sicherung"
              % (art, len(baeume.SCHUTZ_NAMEN)), fehlend)
        fremd = [rel for rel in liste if not any(passt(rel, n) for n in baeume.SCHUTZ_NAMEN)]
        check(not fremd, "%s: jede Sicherung trägt einen Namen der Schutzliste" % art, fremd)

    # --- Vergleich der Stände erkennt jede Änderung an einer Sicherung -------------------------------------------
    vorher = baeume.stand(kde, kde_sich)
    check(baeume.unterschiede(vorher, baeume.stand(kde, kde_sich)) == [],
          "Vergleich: unveränderter Baum → keine Unterschiede")
    check(all(eintrag[3] == baeume.ALT_NS for rel, eintrag in vorher.items() if eintrag[0] != "fehlt"),
          "Vergleich: alle Sicherungen tragen die feste alte Änderungszeit (eine spätere Änderung fällt auf)")

    def probe_aenderung(name, tun, erwartet, rel):
        """Nach TUN muss der Vergleich genau bei REL die Meldung ERWARTET zeigen (der Ordner darüber ändert dabei
        womöglich seine Änderungszeit mit – auch das ist eine Änderung an einer Sicherung)."""
        global vorher
        tun()
        diff = baeume.unterschiede(vorher, baeume.stand(kde, kde_sich))
        check(any(d.startswith(erwartet) and d.endswith(": " + rel) for d in diff), "Vergleich erkennt: %s" % name, diff)
        vorher = baeume.stand(kde, kde_sich)

    bak_rel = ".config/dms/settings.json.bak"
    bak = os.path.join(kde, bak_rel)

    def anhaengen():
        with open(bak, "a", encoding="utf-8") as handle:
            handle.write(" ")
    probe_aenderung("geänderten Inhalt", anhaengen, "geändert (Inhalt, Änderungszeit)", bak_rel)
    probe_aenderung("blosses touch (Änderungszeit)", lambda: os.utime(bak, ns=(baeume.ALT_NS, baeume.ALT_NS + 1)),
                    "geändert (Änderungszeit)", bak_rel)

    def ersetzen():
        kopie = bak + ".kopie"
        shutil.copy2(bak, kopie)
        os.replace(kopie, bak)
    probe_aenderung("Ersetzen durch eine gleiche Datei (neuer Inode)", ersetzen, "geändert (Inode)", bak_rel)
    probe_aenderung("geänderte Rechte", lambda: os.chmod(bak, 0o600), "geändert (Rechte)", bak_rel)

    def neu_anlegen():
        with open(os.path.join(kde, ".config/alpe/design-sicherung/neu.json"), "w", encoding="utf-8"):
            pass
    probe_aenderung("neue Datei in einem Sicherungsordner", neu_anlegen, "neu",
                    ".config/alpe/design-sicherung/neu.json")
    probe_aenderung("gelöschte Sicherung", lambda: os.remove(os.path.join(kde, ".local/bin/alpe.vorher")), "weg",
                    ".local/bin/alpe.vorher")
    zeile_rel = ".config/hypr/.dms-backups/hyprland.lua.20261001-100000"
    zeile = os.path.join(kde, zeile_rel)
    probe_aenderung("Verweis statt Datei", lambda: (os.remove(zeile), os.symlink("/dev/null", zeile)), "geändert (Art",
                    zeile_rel)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
    for art in ("kde", "hyprland"):
        try:
            shutil.rmtree(baeume_sicherungen[art][0], ignore_errors=True)
        except (NameError, KeyError):
            pass

print()
print("%d FEHLER" % failures if failures else "alle Prüfungen bestanden")
sys.exit(1 if failures else 0)
