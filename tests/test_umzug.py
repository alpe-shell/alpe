#!/usr/bin/env python3
"""Alpe: Umzug 1.0 → 1.1 (F1; Plan 7, 7.9, 7.10, 0.8 Nr. 152).

    bash tools/test.sh                      (gibt dem Test ein eigenes Temp-HOME)
    env HOME="$(mktemp -d)" python3 tests/test_umzug.py

Nie gegen das laufende System. Als Erstes, bevor irgendetwas angelegt wird, prüft der Test sein eigenes HOME: Liegt es
nicht unter einem Temp-Ordner oder ist es das echte Home (bzw. liegt darin), bricht er mit Rückgabewert 2 ab (Auftrag
vom 04.12.2026); tools/test.sh gibt ihm darum ein eigenes Temp-HOME. Jeder Baum entsteht zudem in einem eigenen
Temp-HOME (tests/umzug_baeume.py, erfundene Werte), das beim Anlegen und Weitergeben erneut geprüft wird. Fremde
Programme nur als Attrappen über ALPE_*-Variablen; vorne im PATH liegen Fallen unter den echten Namen (systemctl,
busctl, kwriteconfig6, pacman, dnf, sudo …): Erreicht ein Aufruf eine Falle, ist der Test rot.

F1.0 (Testgerüst): Beide Bäume entstehen ohne ein einziges fremdes Programm; sie enthalten, was Plan 7.9 und der
Auftrag (2.3) verlangen; für jeden Namen der Schutzliste (Plan 7.10) liegt in jedem Baum mindestens eine Sicherung; der
Vergleich der Stände erkennt jede Änderung an einer Sicherung (Inhalt, Änderungszeit, Inode, Rechte, weg, neu); die
Attrappen halten jeden Aufruf fest. Probelauf, Abbruch und Rückweg (Auftrag 2.2) gibt es erst mit dem ersten Schritt.
"""
import os
import pwd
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
# Selbstprobe (unten): Der Test startet sich mit einem fremden HOME und erwartet den Abbruch oben. Lässt der Wächter
# trotzdem durch, endet die Probe hier – nie ein zweiter Durchlauf, nie eine Kette von Selbstaufrufen.
if os.environ.get("ALPE_UMZUG_SELBSTPROBE"):
    print("WÄCHTER LIESS DURCH: HOME=%r" % os.environ.get("HOME", ""))
    sys.exit(3)

import fnmatch  # noqa: E402
import json  # noqa: E402
import re  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
# Nr. 154 (3): die Adresse der Anleitung zeigt auf den Tag dieser Fassung (Common/Brand.qml)
BRAND_FASSUNG = re.search(r'property string version:\s*"([^"]+)"',
                          open(os.path.join(REPO, "shell", "Common", "Brand.qml"), encoding="utf-8").read()).group(1)
sys.path.insert(0, HIER)
import umzug_baeume as baeume  # noqa: E402

failures = 0


def check(cond, msg, extra=None):
    global failures
    print(("ok    " if cond else "FEHLER ") + msg)
    if not cond and extra is not None:
        print("       " + str(extra)[-1500:])
    failures += 0 if cond else 1


# Wurzel aller Temp-HOMEs dieses Tests (unter dem Temp-Ordner; neues_heim() prüft jedes einzelne); weitere Bäume in
# «heime», abgeräumt in «finally», auch nach einem Absturz
tmp = tempfile.mkdtemp(prefix="alpe-test-umzug-", dir=baeume.TEMP)
heime = []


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
    # Fallen unter den echten Namen – vor jedem Kindprozess angelegt, auch für die Selbstprobe (Auftrag 2.2)
    fallen = os.path.join(tmp, "fallen")
    fallen_protokoll = os.path.join(tmp, "fallen.txt")
    baeume.fallen_anlegen(fallen, fallen_protokoll)
    # Der Test selbst mit dem echten Home (bzw. einem HOME ausserhalb des Temp-Ordners): Abbruch als Erstes, nichts angelegt
    vorher_temp = sorted(n for n in os.listdir(baeume.TEMP) if n.startswith("alpe-test-umzug-"))
    for fremd in (echt, "/var/empty"):
        selbst = subprocess.run([sys.executable, "-I", os.path.abspath(__file__)], capture_output=True, text=True,
                                timeout=30, env={"HOME": fremd, "PATH": fallen + os.pathsep + "/usr/bin:/bin",
                                                 "LANG": "C.UTF-8", "ALPE_UMZUG_SELBSTPROBE": "1"})
        check(selbst.returncode == 2 and selbst.stdout.startswith("ABBRUCH") and "ok    " not in selbst.stdout
              and sorted(n for n in os.listdir(baeume.TEMP) if n.startswith("alpe-test-umzug-")) == vorher_temp
              and not os.path.exists(fallen_protokoll),
              "Test mit HOME=%s: bricht als Erstes ab (Rückgabewert 2), legt nichts an, ruft nichts" % fremd,
              selbst.stdout + selbst.stderr)

    # --- Attrappen -----------------------------------------------------------------------------------------------
    attrappen_protokoll = os.path.join(tmp, "attrappen.txt")
    attrappen = baeume.attrappen_anlegen(os.path.join(tmp, "attrappen"), attrappen_protokoll)
    a1 = subprocess.run([attrappen["ALPE_SYSTEMCTL"], "--user", "is-enabled", "dms.service"], capture_output=True,
                        text=True, timeout=30, env={"PATH": "/usr/bin:/bin"})
    a2 = subprocess.run([attrappen["ALPE_BUSCTL"], "--user", "call"], capture_output=True, text=True, timeout=30,
                        env={"PATH": "/usr/bin:/bin", "ATTRAPPE_BUSCTL_RC": "3", "ATTRAPPE_BUSCTL_AUSGABE": "a\\nb"})
    check(sorted(attrappen) == sorted(baeume.ATTRAPPEN.values())
          and all(os.path.basename(p).startswith("attrappe-") for p in attrappen.values())
          and a1.returncode == 0 and a2.returncode == 3 and a2.stdout == "a\nb\n"
          and open(attrappen_protokoll, encoding="utf-8").read()
          == "systemctl --user is-enabled dms.service\nbusctl --user call\n",
          "Attrappen über ALPE_*: Aufruf im Protokoll, Ausgabe und Rückgabewert einstellbar, nie unter dem echten Namen",
          (a1.stdout, a2.stdout, a2.returncode))

    # --- Aufbau ohne fremde Programme ----------------------------------------------------------------------------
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
    thema = lies(kde, ".config/systemd/user/dms.service.d/thema.conf")
    check(thema.count("Environment=") == 2 and "QT_QPA_PLATFORMTHEME=kde" in thema and "_QT6=" in thema,
          "kde: fremder Drop-in an der Unit von 1.0 mit zwei Variablen (QT_QPA_PLATFORMTHEME und eine mit _QT6)")
    name_conf = lies(kde, ".config/systemd/user/dms.service.d/zz-alpe-name.conf")
    check("Description=Alpe (Shell)" in name_conf and "MALLOC_ARENA_MAX=2 ALPE_SHELL_ARENA=1" in name_conf
          and " -c " + os.path.join(kde, "dux-shell/quickshell") + " run"
          in lies(kde, ".config/systemd/user/dms.service.d/zz-alpe-backend.conf"),
          "kde: Drop-ins von install.sh und backend.sh mit dem Inhalt von 1.0 (Name, Arenen; eigener Bau mit -c)")
    regeln = lies(kde, ".config/kwinrulesrc")
    check("Order=" in regeln and "decorationpolicy=none" in regeln and "rules=" not in regeln
          and "noborder" not in regeln, "kde: kwinrulesrc im Format von KWin 6.8 (Order, decorationpolicy)")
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
    dms_backups = os.path.join(hyp, ".config/hypr/.dms-backups")
    zeiten = sorted(os.listdir(dms_backups))
    check(zeiten and all(len(z) == 19 and z[4] == "-" and z[10] == "_" for z in zeiten)
          and os.path.isfile(os.path.join(dms_backups, zeiten[0], "hyprland.lua"))
          and "vor Alpe" in lies(hyp, ".config/hypr/.dms-backups/%s/hyprland.lua" % zeiten[0])
          and any(os.path.isfile(os.path.join(dms_backups, z, "dms/binds.lua")) for z in zeiten),
          "hyprland: .dms-backups im Aufbau von 1.0 (<Zeit>/hyprland.lua, <Zeit>/dms/binds.lua), die älteste "
          "hyprland.lua ist die von vor Alpe")
    check(os.path.isfile(os.path.join(hyp, ".config/hypr/alpe.conf"))
          and os.path.isfile(os.path.join(hyp, ".config/hypr/hyprland.conf.vor-alpe")),
          "hyprland: hypr/alpe.conf und hyprland.conf.vor-alpe (bootstrap.sh ohne systemd-Start)")
    for art, heim in (("kde", kde), ("hyprland", hyp)):
        check(os.path.isfile(os.path.join(heim, ".config/systemd/user/app-beispielnotiz@autostart.service.d/alpe-autostart.conf"))
              and "{{dank16." in lies(heim, ".config/matugen/templates/eigene.conf")
              and all(os.path.isdir(os.path.join(heim, d)) for d in (".local/state/dms/pam", ".local/state/dms/wellbeing",
                                                                       ".cache/dms/lyrics")),
              "%s: Autostart-Drop-in (After=dms.service), matugen-Vorlage mit dank16, pam/, wellbeing/, lyrics/" % art)
    # Nr. 153 (3): die Kennungen, die dms-bridge.js von 1.0 wirklich anmeldet; kein dms-cmd-* (KWin-Skripte) und kein
    # dms-lock; dazu der eigene Fall «unbekannte Aktion»
    kennungen_10 = ("dms-launcher", "dms-clipboard", "dms-processlist", "dms-settings", "dms-notifications",
                    "dms-control-center", "dms-dash", "dms-powermenu", "dms-notepad", "alpe-grip-begin", "alpe-grip-end")
    check(all("\n%s=" % k in kuerzel for k in kennungen_10) and "dms-cmd-" not in kuerzel and "dms-lock" not in kuerzel
          and "\ndms-unbekannt=" in kuerzel and "[net.local.dms-screenshot.desktop]" in kuerzel,
          "kde: Kürzel mit den Kennungen von 1.0 (dms-bridge.js), Fall «unbekannte Aktion», Befehlskürzel net.local.* mit "
          "dms-Befehl; kein dms-cmd-*, kein dms-lock (Nr. 153 (3))")
    check(os.path.isfile(os.path.join(hyp, ".config/hypr/hyprlock.conf.vor-alpe")),
          "hyprland: hyprlock.conf.vor-alpe")
    check('require("dms.binds")' in lies(hyp, ".config/hypr/hyprland.lua"),
          "hyprland: hyprland.lua bindet hypr/dms/*.lua mit require ein (Lua)")
    check("ExecStart=" in lies(hyp, ".config/systemd/user/dms.service.d/alpe.conf")
          and os.path.join(hyp, "dux-shell/quickshell") in lies(hyp, ".config/systemd/user/dms.service.d/alpe.conf"),
          "hyprland: Start aus ~/dux-shell/quickshell über den Drop-in von bootstrap.sh")

    # Baum für den ersten Umzug: ohne ~/.config/alpe/umzug-1.1
    erst = baeume.neues_heim("alpe-test-umzug-erst-")
    try:
        erst_sich = baeume.baue_kde(erst, mit_umzug_ordner=False)
        check(not os.path.lexists(os.path.join(erst, ".config/alpe/umzug-1.1"))
              and not any(s.startswith(".config/alpe/umzug-1.1") for s in erst_sich)
              and os.path.isdir(os.path.join(erst, ".config/alpe/plugins.beiseite")),
              "kde ohne umzug-1.1 (erster Umzug): Ordner fehlt, die übrigen Sicherungen bleiben")
    finally:
        shutil.rmtree(erst, ignore_errors=True)

    # Stand des ganzen Baums (für den Probelauf ab F1.1): zweimal gelesen gleich, erfasst Dateien, Ordner, Verweise
    ganz = baeume.stand(kde)
    check(baeume.unterschiede(ganz, baeume.stand(kde)) == [] and len(ganz) > 100
          and ganz[".local/bin/alpe"][0] == "verweis" and ganz[".config/dms"][0] == "ordner"
          and ganz[".config/dms/settings.json"][0] == "datei",
          "Stand des ganzen Baums: zweimal gleich, %d Einträge (Dateien, Ordner, Verweise)" % len(ganz))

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
    zeile_rel = ".config/hypr/.dms-backups/2026-10-01_10-00-00/hyprland.lua"
    zeile = os.path.join(kde, zeile_rel)
    probe_aenderung("Verweis statt Datei", lambda: (os.remove(zeile), os.symlink("/dev/null", zeile)), "geändert (Art",
                    zeile_rel)

    # ==== F1.1: Grundgerüst tools/umzug.py (Schritt 1 «Prüfen», Protokoll, Sperre, Fortsetzen, Generationen) ======
    import fcntl
    import importlib.util

    UMZUG = os.path.join(REPO, "tools", "umzug.py")
    spec = importlib.util.spec_from_file_location("umzug_werkzeug", UMZUG)
    werkzeug = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(werkzeug)
    attrappen_vorher = open(attrappen_protokoll, encoding="utf-8").read()
    wurzel = os.path.join(tmp, "wurzel")                       # Dateien des Pakets alpe-shell (Plan 7.2 Schritt 3)
    for p in ("usr/bin/alpe", "usr/lib/systemd/user/alpe.service", "usr/share/applications/alpe-open.desktop"):
        baeume.datei(wurzel, p, "Attrappe des Pakets\n")                # alpe-open.desktop: Plan 6.1, F1.9a
    # F1.5: das Sperrpaket des Pakets (mit Marke, wie «make sperrpaket» es baut)
    baeume.datei(wurzel, "usr/share/plasma/shells/org.alpe.desktop/metadata.json", '{"KPlugin": {"Id": "org.alpe.desktop"}}\n')
    baeume.datei(wurzel, "usr/share/plasma/shells/org.alpe.desktop/alpe-sperrpaket", "")

    def baum(art, mit_umzug_ordner=True):
        heim = baeume.neues_heim("alpe-test-umzug-f11-%s-" % art)
        heime.append(heim)
        sich = (baeume.baue_kde if art == "kde" else baeume.baue_hyprland)(heim, mit_umzug_ordner=mit_umzug_ordner)
        return heim, sich

    def boot_fuer(args):
        """B3 zu F1.10b (bis zum Entscheid (b)): «aufraeumen» läuft im Test nach einem gedachten Neustart, alles andere im
        Start des Umzugs – ein Test, der denselben Start braucht, setzt ALPE_UMZUG_BOOT_ID über EXTRA."""
        return {"ALPE_UMZUG_BOOT_ID": "boot-nach-neustart" if args[:1] == ("aufraeumen",) else "boot-umzug"}

    def lauf(heim, desktop, *args, extra=None, ueber_alpe=False, umask=None):
        """Ein Lauf des Umzugs – prüft als Erstes, dass HEIM unter dem Temp-Ordner liegt (sonst Abbruch, rc 2)."""
        baeume.heim_pruefen(heim)
        zusatz = dict(attrappen)
        # F1.5: lockscreen.sh sucht das Sperrpaket in XDG_DATA_DIRS – nur in der Paketwurzel des Tests; kreadconfig6
        # meldet wie plasmashellrc des Baums «org.alpe.desktop» (dann ohne Probe; die Probe prüft F1.5 eigens)
        zusatz.update({"ALPE_UMZUG_NUR_TEMP": "1", "ALPE_UMZUG_WURZEL": wurzel,
                       "XDG_DATA_DIRS": os.path.join(wurzel, "usr", "share"),
                       "ATTRAPPE_KREADCONFIG6_AUSGABE": "org.alpe.desktop"})
        zusatz.update(boot_fuer(args))
        zusatz.update(extra or {})
        env = baeume.umgebung(heim, desktop, pfad_vorne=[fallen], extra=zusatz)
        befehl = (["bash", os.path.join(REPO, "tools", "alpe"), "umzug"] if ueber_alpe else [sys.executable, "-I", UMZUG])
        return subprocess.run(befehl + list(args), capture_output=True, text=True, timeout=120, env=env,
                              stdin=subprocess.DEVNULL, cwd=heim,
                              preexec_fn=(lambda: os.umask(umask)) if umask is not None else None)

    def ohne_eigene(st):
        """Stand ohne die eigenen Dateien des Umzugs unter umzug-1.1/ (Ausnahme der Schutzliste, Plan 7.10)."""
        aus = {}
        for k, v in st.items():
            if k == ".config/alpe/umzug-1.1" or (k.startswith(".config/alpe/umzug-1.1/")
                                                 and k != ".config/alpe/umzug-1.1/notiz-des-nutzers.txt"):
                continue
            aus[k] = v
        return aus

    def protokoll(heim, gen=""):
        with open(os.path.join(heim, ".config/alpe/umzug-1.1", gen, "protokoll.json"), encoding="utf-8") as handle:
            return json.load(handle)

    def juengstes(heim):
        """Protokoll der jüngsten Generation, {} wenn es keines gibt (robust für Gegenproben gegen alte Stände)."""
        basis = os.path.join(heim, ".config/alpe/umzug-1.1")
        try:
            gens = sorted(n for n in os.listdir(basis) if os.path.isfile(os.path.join(basis, n, "protokoll.json")))
            return protokoll(heim, gens[-1] if gens else "")
        except (OSError, ValueError):
            return {"schritte": {}}

    def umzug_unterschiede(st0, st1, heim):
        """Unterschiede zweier Stände ausser den eigenen Dateien des Umzugs und den Dateien, die Schritt 4 laut Protokoll
        angelegt hat (samt den Ordnern, in die sie kamen) – alles andere ist ein Fehler."""
        try:
            d = juengstes(heim).get("schritte", {}).get("dateien", {})
        except (OSError, ValueError):
            d = {}
        neu = {e["ziel"] for e in d.get("dateien", []) if e.get("status") == "neu"} | set(d.get("ordner_neu", []))
        # geänderte Zeit nur an den vermerkten Zielordnern und den neu angelegten (G4 zu F1.3a), dazu ~/.config/alpe,
        # wenn der Umzug umzug-1.1/ darin neu angelegt hat
        ordner = set(d.get("ordnerzeiten", {})) | set(d.get("ordner_neu", []))
        if ".config/alpe/umzug-1.1" not in st0:
            ordner.add(".config/alpe")
        # F1.3b: eigene Plugin-Kopien von ~/.config/alpe/plugins nach plugins.beiseite/<Zeit>/ (laut Protokoll)
        plan = d.get("plugins_beiseite") or {}
        weg_erlaubt = tuple(".config/alpe/plugins/%s" % i for i in plan.get("ordner", plan.get("ids", [])))
        neu_erlaubt = (".config/alpe/plugins.beiseite/%s" % plan["zeit"],) if plan.get("zeit") else ()
        if weg_erlaubt:
            ordner |= {".config/alpe/plugins", ".config/alpe/plugins.beiseite"}
        # F1.6: Schritt «Kürzel» laut Protokoll – umgeschriebene Befehlskürzel (Inhalt, Inode, Zeit) samt neuer
        # *.vor-alpe-1.1 daneben und der Zeit ihres Ordners
        kp = juengstes(heim).get("schritte", {}).get("kuerzel", {}).get("plan") or {}
        geaendert_ok = set()
        for b in kp.get("befehle", []):
            if b.get("status") == "fertig" and b.get("ersetzungen"):
                geaendert_ok.add(b["datei"])
                ordner.add(os.path.dirname(b["datei"]))
                if b.get("sicherung"):
                    neu.add(b["sicherung"])
        # F1.7: Schritt «Dienste» laut Protokoll – alte wants-Verweise und Drop-ins weg, neue Verweise und kde.conf da,
        # Zeiten der betroffenen Ordner
        dp = juengstes(heim).get("schritte", {}).get("dienste", {}).get("plan") or {}
        for w in dp.get("wants", []):
            if w.get("status") == "fertig":
                weg_erlaubt += (w["alt"],)
                neu.add(w["neu"])                         # genau dieser Verweis, nichts darunter oder daneben
                ordner.add(os.path.dirname(w["alt"]))
        for dd in dp.get("dropins", []):
            if dd.get("status") == "fertig":
                weg_erlaubt += (dd["datei"],)
                ordner.add(os.path.dirname(dd["datei"]))
        if dp.get("dropin_ordner_entfernt"):
            weg_erlaubt += (dp["dropin_ordner"],)
            ordner.add(".config/systemd/user")
        if dp.get("kde_conf") == "angelegt":
            # eng (Prüfer zu F1.7, Befund 2): genau kde.conf und der neu angelegte Ordner – kein Temp-Rest daneben
            neu.add(".config/systemd/user/alpe.service.d/kde.conf")
            if dp.get("kde_ordner_neu"):
                neu.add(".config/systemd/user/alpe.service.d")
            ordner |= {".config/systemd/user", ".config/systemd/user/alpe.service.d"}
        # F1.5: Schritt 5 laut Protokoll – die Nutzerkopie ohne Marke weg (samt der Zeit von plasma/shells), Standbilder neu
        sp = juengstes(heim).get("schritte", {}).get("sperre", {}).get("plan") or {}
        if sp.get("kopie") == "ohne_marke" and sp.get("kopie_status") == "entfernt":
            weg_erlaubt += (".local/share/plasma/shells/org.alpe.desktop",)
            ordner.add(".local/share/plasma/shells")
        for s in sp.get("standbilder", []):
            if s.get("status") == "neu":
                neu_erlaubt += (s["ziel"],)
                ordner.add(os.path.dirname(s["ziel"]))
        # F1.8a: Schritt «Hyprland» laut Protokoll – Kopien in hypr/alpe/ samt neu angelegten Ordnern, ersetzte Dateien
        # (Inhalt, Inode, Zeit) mit ihrer *.vor-umzug, umgeschriebene Dateien mit *.vor-alpe-1.1, hypr/alpe.conf weg, die
        # Zeiten der betroffenen Ordner
        hp = juengstes(heim).get("schritte", {}).get("hyprland", {}).get("plan") or {}
        for e in hp.get("kopien", []):
            if e.get("status") == "fertig" and e["fall"] == "neu":
                neu.add(e["ziel"])
                ordner.add(os.path.dirname(e["ziel"]))
            elif e.get("status") == "fertig" and e["fall"] == "ersetzen":
                geaendert_ok.add(e["ziel"])
                neu.add(e["ziel"] + ".vor-umzug")
                ordner.add(os.path.dirname(e["ziel"]))
        for o in hp.get("ordner_neu", []):
            neu.add(o)
            ordner.add(os.path.dirname(o))
        for u in hp.get("umschreiben", []):
            if u.get("status") == "fertig":
                geaendert_ok.add(u["datei"])
                ordner.add(os.path.dirname(u["datei"]))
                if u.get("sicherung"):
                    neu.add(u["sicherung"])
        if hp.get("alpe_conf_status") == "entfernt":
            weg_erlaubt += (".config/hypr/alpe.conf",)
            ordner.add(".config/hypr")
        # F1.9a: Schritt «Einbindungen» laut Protokoll – umgeschriebene Dateien mit *.vor-alpe-1.1, neue Ausgabedateien als
        # Kopie, umgestellte GTK-Verweise, die Zeiten ihrer Ordner
        ep = juengstes(heim).get("schritte", {}).get("einbindungen", {}).get("plan") or {}
        for dd in ep.get("dateien", []):
            if dd.get("status") == "fertig":
                geaendert_ok.add(dd["datei"])
                ordner.add(os.path.dirname(dd["datei"]))
                if dd.get("sicherung"):
                    neu.add(dd["sicherung"])
        for e in ep.get("neue", []):
            if e.get("status") == "fertig":
                neu.add(e["ziel"])
                ordner.add(os.path.dirname(e["ziel"]))
                for o in e.get("ordner_neu", []):         # F1.9b: etwa fcitx5/themes/alpe/
                    neu.add(o)
                    ordner.add(os.path.dirname(o))
        for l in ep.get("links", []):
            if l.get("status") == "fertig":
                geaendert_ok.add(l["datei"])
                ordner.add(os.path.dirname(l["datei"]))
        # F1.10: Schritt «Aufräumen» laut Protokoll – die entfernten Einträge unter ~/.local (samt dem leer entfernten
        # ~/.local/lib/alpe), die Zeiten ihrer Ordner
        ap = juengstes(heim).get("schritte", {}).get("aufraeumen", {}).get("plan") or {}
        for e in ap.get("weg", []):
            if e.get("status") == "fertig":
                weg_erlaubt += (e["pfad"],)
                ordner.add(os.path.dirname(e["pfad"]))
        if ap.get("lib_ordner") == "entfernen" and not os.path.lexists(os.path.join(heim, ".local/lib/alpe")):
            weg_erlaubt += (".local/lib/alpe",)
            ordner.add(".local/lib")
        # F1.10b: «alpe umzug aufraeumen» laut Protokoll – entfernte Einträge und leere Ordner, die Zeiten ihrer Ordner,
        # Dateien ohne die Zeilen mit der Marke (Inhalt, Inode, Zeit)
        bp = (juengstes(heim).get("aufraeumen_befehl") or {}).get("plan") or {}
        for e in bp.get("weg", []) + bp.get("ordner", []):
            if e.get("status") == "fertig":
                weg_erlaubt += (e["pfad"],)
                ordner.add(os.path.dirname(e["pfad"]))
        for m in bp.get("marken", []):
            if m.get("status") == "fertig":
                geaendert_ok.add(m["datei"])
                ordner.add(os.path.dirname(m["datei"]))
        # F1.4: WirePlumber laut Protokoll – die alte Datei weg (umbenannt bzw. entfernt), die neue da, Zeit des Ordners
        wp = d.get("wireplumber") or {}
        if wp.get("fall") in ("nur_alt", "beide") and wp.get("status") == "fertig":
            weg_erlaubt += (WP + "/51-dms-audio-aliases.conf",)
            ordner.add(WP)
            if wp["fall"] == "nur_alt":
                neu_erlaubt += (WP + "/51-alpe-audio-aliases.conf",)

        def unter(pfad, wurzeln):
            return any(pfad == w or pfad.startswith(w + "/") for w in wurzeln)
        return [u for u in baeume.unterschiede(ohne_eigene(st0), ohne_eigene(st1))
                if not (u.startswith("neu: ") and (u[5:] in neu or unter(u[5:], neu_erlaubt)))
                and not (u.startswith("weg: ") and unter(u[5:], weg_erlaubt))
                and not (u.startswith("geändert (Änderungszeit): ") and u.split(": ", 1)[1] in ordner)
                and not (u.startswith("geändert (") and u.split(": ", 1)[1] in geaendert_ok)]

    LAYOUT_NEU = ".local/state/alpe/layout.vorher.json"
    WP = ".config/wireplumber/wireplumber.conf.d"

    def nach_rueckweg(st0, heim):
        """Nach dem Rückweg: wie vorher bis auf die eigenen Dateien des Umzugs und die Sicherung des Sperr-Layouts, die
        Schritt 4 einmal anlegt und die liegen bleibt (Nr. 149 (4), Plan 7.7)."""
        # F1.3b, gebunden an das Protokoll (C-d): nur der Unterordner plugins.beiseite/<Zeit>/ aus dem Protokoll bleibt
        # (Sicherung des Umzugs, 7.7) samt der Zeit von plugins.beiseite; nur die laut Protokoll zurückkopierten
        # Plugin-Ordner haben neue Inodes (gleicher Inhalt, gleiche Rechte und Zeiten). Die Zeit von
        # ~/.config/alpe/plugins setzt der Rückweg zurück (Nr. 153 (9)).
        d4 = juengstes(heim).get("schritte", {}).get("dateien", {})
        plan = d4.get("plugins_beiseite") or {}
        zeit = plan.get("zeit")
        neue_b = (".config/alpe/plugins.beiseite/%s" % zeit,) if zeit else ()
        kopiert = tuple(".config/alpe/plugins/%s" % o for o in plan.get("ordner", plan.get("ids", [])))
        # F1.4, gebunden an das Protokoll: die Zeit von wireplumber.conf.d (ausserhalb von …/alpe, Nr. 153 (9)); im Fall
        # «beide» die alte aus der Sicherung zurück (neuer Inode), die neue weg und als *.vor-umzug gesichert (Plan 7.7)
        wp = d4.get("wireplumber") or {}
        erlaubt = set()
        if wp.get("fall") in ("nur_alt", "beide"):
            erlaubt.add("geändert (Änderungszeit): " + WP)
        if wp.get("fall") == "beide" and wp.get("sicherung"):
            erlaubt |= {"geändert (Inode): %s/51-dms-audio-aliases.conf" % WP, "weg: %s/51-alpe-audio-aliases.conf" % WP,
                        "neu: %s/51-alpe-audio-aliases.conf.vor-umzug" % WP}
        # F1.5, gebunden an das Protokoll: die Nutzerkopie kommt aus dem Archiv zurück (neue Inodes, Inhalt, Rechte und
        # Zeiten gleich), die Zeit von plasma/shells bleibt verändert (ausserhalb von …/alpe, Nr. 153 (9))
        # F1.6, gebunden an das Protokoll: zurückgeschriebene Befehlskürzel (gleicher Inhalt, neuer Inode, neue Zeit), ihre
        # *.vor-alpe-1.1 bleiben (7.7), die Zeit ihres Ordners
        kp = juengstes(heim).get("schritte", {}).get("kuerzel", {}).get("plan") or {}
        for b in kp.get("befehle", []):
            if b.get("ersetzungen"):
                erlaubt |= {"geändert (Änderungszeit, Inode): " + b["datei"], "geändert (Inode, Änderungszeit): " + b["datei"],
                            "geändert (Inode): " + b["datei"], "geändert (Änderungszeit): " + b["datei"],
                            "geändert (Änderungszeit): " + os.path.dirname(b["datei"])}
                if b.get("sicherung"):
                    erlaubt.add("neu: " + b["sicherung"])
        # F1.7, gebunden an das Protokoll: zurückgespielte Verweise und Drop-ins aus dem Archiv (neue Inodes), die Zeiten
        # von systemd/user und der .wants-Ordner (ausserhalb von …/alpe)
        dp = juengstes(heim).get("schritte", {}).get("dienste", {}).get("plan") or {}
        if dp:
            for w in dp.get("wants", []):
                erlaubt |= {"geändert (Inode): " + w["alt"], "geändert (Änderungszeit): " + os.path.dirname(w["alt"])}
            for dd in dp.get("dropins", []):
                erlaubt.add("geändert (Inode): " + dd["datei"])
            if dp.get("dropin_ordner_entfernt"):
                erlaubt.add("geändert (Inode): " + dp["dropin_ordner"])
            if dp.get("dropins") and not dp.get("dropin_ordner_entfernt"):
                erlaubt.add("geändert (Änderungszeit): " + dp["dropin_ordner"])
            if dp.get("dropin_ordner_entfernt") or dp.get("kde_ordner_neu"):
                erlaubt.add("geändert (Änderungszeit): .config/systemd/user")
        # F1.8a, gebunden an das Protokoll: zurückgeschriebene Dateien (gleicher Inhalt, neuer Inode, neue Zeit) und ihre
        # bleibenden *.vor-alpe-1.1 bzw. *.vor-umzug (7.7), hypr/alpe.conf aus dem Archiv (neuer Inode), die Zeiten der
        # Ordner unter hypr/ (ausserhalb von …/alpe, Nr. 153 (9))
        hp = juengstes(heim).get("schritte", {}).get("hyprland", {}).get("plan") or {}

        def alle_geaendert(p):
            return {"geändert (%s): %s" % (a, p) for a in ("Änderungszeit, Inode", "Inode, Änderungszeit", "Inode",
                                                            "Änderungszeit")}
        if hp.get("system") == "hyprland":
            for u in hp.get("umschreiben", []):
                if u.get("status") in ("fertig", "geplant"):
                    erlaubt |= alle_geaendert(u["datei"]) | {"geändert (Änderungszeit): " + os.path.dirname(u["datei"])}
                    if u.get("sicherung"):
                        erlaubt.add("neu: " + u["sicherung"])
            for e in hp.get("kopien", []):
                if e["fall"] == "ersetzen":
                    erlaubt |= alle_geaendert(e["ziel"]) | {"neu: " + e["ziel"] + ".vor-umzug"}
                erlaubt.add("geändert (Änderungszeit): " + os.path.dirname(e["ziel"]))
                if "regeln_sicherung" in e:               # F1.8b, 7.7: Regeln im aktuellen Stand zurück nach hypr/dms/
                    erlaubt |= alle_geaendert(e["quelle"]) | {"geändert (Änderungszeit): " + os.path.dirname(e["quelle"])}
                    if e["regeln_sicherung"]:
                        erlaubt.add("neu: " + e["regeln_sicherung"])
            for o in hp.get("ordner_neu", []):
                erlaubt.add("geändert (Änderungszeit): " + os.path.dirname(o))
            if hp.get("alpe_conf_status") == "entfernt":
                erlaubt.add("geändert (Inode): .config/hypr/alpe.conf")
            if hp.get("kopien") or hp.get("umschreiben") or hp.get("alpe_conf"):
                erlaubt.add("geändert (Änderungszeit): .config/hypr")
        # F1.9a, gebunden an das Protokoll: zurückgeschriebene Dateien (neuer Inode, neue Zeit), ihre *.vor-alpe-1.1 bleiben,
        # entfernte Kopien und zurückgestellte Verweise ändern die Zeiten ihrer Ordner
        ep = juengstes(heim).get("schritte", {}).get("einbindungen", {}).get("plan") or {}
        for dd in ep.get("dateien", []):
            erlaubt |= {"geändert (%s): %s" % (a, dd["datei"]) for a in ("Änderungszeit, Inode", "Inode, Änderungszeit",
                                                                          "Inode", "Änderungszeit")}
            # eine Datei direkt in HOME (~/.emacs.el, ~/.wezterm.lua): ihr Ordner heisst im Stand «.»
            erlaubt.add("geändert (Änderungszeit): " + (os.path.dirname(dd["datei"]) or "."))
            if dd.get("sicherung"):
                erlaubt.add("neu: " + dd["sicherung"])
        for e in ep.get("neue", []):
            erlaubt.add("geändert (Änderungszeit): " + os.path.dirname(e["ziel"]))
            erlaubt |= {"geändert (Änderungszeit): " + os.path.dirname(o) for o in e.get("ordner_neu", [])}
        for l in ep.get("links", []):
            erlaubt |= {"geändert (%s): %s" % (a, l["datei"]) for a in ("Änderungszeit, Inode", "Inode, Änderungszeit",
                                                                         "Inode", "Änderungszeit")}
            erlaubt.add("geändert (Änderungszeit): " + os.path.dirname(l["datei"]))
        # F1.10, gebunden an das Protokoll: aus dem Archiv zurückgespielte Einträge unter ~/.local (neue Inodes; Inhalt
        # bzw. Ziel, Rechte und Zeiten aus dem Archiv), die Zeiten ihrer Ordner (ausserhalb von …/alpe, Nr. 153 (9))
        ap = juengstes(heim).get("schritte", {}).get("aufraeumen", {}).get("plan") or {}
        for e in ap.get("weg", []):
            if e.get("status") in ("fertig", "geplant"):
                erlaubt |= {"geändert (Inode): " + e["pfad"], "geändert (Änderungszeit): " + os.path.dirname(e["pfad"])}
        if ap.get("lib_ordner") == "entfernen":
            erlaubt |= {"geändert (Inode): .local/lib/alpe", "geändert (Änderungszeit): .local/lib"}
        # F1.10b, gebunden an das Protokoll: was «aufraeumen» entfernt hatte, kommt namentlich aus dem Archiv zurück (neue
        # Inodes; Inhalt bzw. Ziel, Rechte und Zeiten aus dem Archiv), die Zeiten der Ordner darüber (ausserhalb von
        # …/alpe, Nr. 153 (9)); Dateien mit wieder eingesetzten Zeilen der Marke (neuer Inode, neue Zeit)
        bp = (juengstes(heim).get("aufraeumen_befehl") or {}).get("plan") or {}
        for e in bp.get("weg", []) + bp.get("ordner", []):
            if e.get("status") in ("fertig", "geplant"):
                erlaubt |= {"geändert (Inode): " + e["pfad"], "geändert (Änderungszeit): " + os.path.dirname(e["pfad"])}
        for m in bp.get("marken", []):
            if m.get("zeilen"):
                erlaubt |= alle_geaendert(m["datei"]) | {"geändert (Änderungszeit): " + os.path.dirname(m["datei"])}
        sp = juengstes(heim).get("schritte", {}).get("sperre", {}).get("plan") or {}
        kopie_zurueck = ()
        if sp.get("kopie") == "ohne_marke" and sp.get("kopie_status") == "zurueckgenommen":
            erlaubt.add("geändert (Änderungszeit): .local/share/plasma/shells")
            kopie_zurueck = (".local/share/plasma/shells/org.alpe.desktop",)

        def unter(pfad, wurzeln):
            return any(pfad == w or pfad.startswith(w + "/") for w in wurzeln)
        return [u for u in baeume.unterschiede(ohne_eigene(st0), ohne_eigene(baeume.stand(heim)))
                if u != "neu: " + LAYOUT_NEU and u not in erlaubt
                and not (u.startswith("neu: ") and unter(u[5:], neue_b))
                and not (zeit and u == "geändert (Änderungszeit): .config/alpe/plugins.beiseite")
                and not (u.startswith("geändert (Inode): ") and unter(u.split(": ", 1)[1], kopiert + kopie_zurueck))]

    # Schutzliste: eine Stelle im Werkzeug, gleich der Erwartung aus Plan 7.10
    check(tuple(werkzeug.SCHUTZ_NAMEN) == tuple(baeume.SCHUTZ_NAMEN),
          "Schutzliste im Werkzeug gleich der Liste aus Plan 7.10 (%d Namen)" % len(werkzeug.SCHUTZ_NAMEN),
          sorted(set(werkzeug.SCHUTZ_NAMEN) ^ set(baeume.SCHUTZ_NAMEN)))
    alle_sich = sorted(set(kde_sich) | set(hyp_sich))
    check(all(werkzeug.ist_geschuetzt(s) and werkzeug.ist_geschuetzt(s + "/innen/datei") for s in alle_sich),
          "Schutzliste: jede Sicherung beider Bäume und alles darunter gilt als geschützt (%d)" % len(alle_sich),
          [s for s in alle_sich if not werkzeug.ist_geschuetzt(s)])
    frei_von_schutz = (".config/dms/settings.json", ".config/alpe/aus", ".local/bin/alpe", ".config/hypr/dms/binds.lua",
                       ".config/hypr/hyprlock.conf", ".config/kitty/kitty.conf", ".local/state/dms/session.json")
    check(not any(werkzeug.ist_geschuetzt(s) for s in frei_von_schutz),
          "Schutzliste: gewöhnliche Dateien von 1.0 sind nicht geschützt",
          [s for s in frei_von_schutz if werkzeug.ist_geschuetzt(s)])

    # Ohne Einrichtung von 1.0: nichts zu tun, nichts geschrieben
    leer = baeume.neues_heim("alpe-test-umzug-f11-leer-")
    heime.append(leer)
    st0 = baeume.stand(leer)
    r1, r2 = lauf(leer, "KDE", "--check"), lauf(leer, "KDE")
    check(r1.returncode == 0 and r2.returncode == 0 and "Keine Einrichtung von Alpe 1.0" in r1.stdout + r2.stdout
          and baeume.unterschiede(st0, baeume.stand(leer)) == [],
          "ohne 1.0: Probelauf und Umzug melden «nichts umzuziehen», Rückgabewert 0, nichts geschrieben", r1.stdout + r2.stdout)

    # Probelauf und Schritt 1 auf beiden Bäumen; der Probelauf lässt den ganzen Baum unverändert (auch mtime)
    for art, desktop, name in (("kde", "KDE", "KDE Plasma mit KWin"), ("hyprland", "Hyprland", "Hyprland")):
        heim, sich = baum(art)
        st0 = baeume.stand(heim)
        pr = lauf(heim, desktop, "--check")
        check(pr.returncode == 0 and "System: %s" % name in pr.stdout and "Schritt 1 – Prüfen: offen" in pr.stdout
              and "Drop-ins an der Unit von 1.0" in pr.stdout and "Paket alpe-shell: installiert" in pr.stdout
              and baeume.unterschiede(st0, baeume.stand(heim)) == [],
              "%s: Probelauf zeigt System, Funde, Paket, Schritte und ändert nichts (ganzer Baum, auch mtime)" % art,
              pr.stdout + pr.stderr + str(baeume.unterschiede(st0, baeume.stand(heim))))
        ohne_desktop = lauf(heim, "", "--check")
        check("System: %s" % name in ohne_desktop.stdout,
              "%s: ohne XDG_CURRENT_DESKTOP erkennt der Umzug das System am wants-Verweis von dms.service" % art)
        ru = lauf(heim, desktop)
        st1 = baeume.stand(heim)
        p = protokoll(heim) if ru.returncode == 0 else {}
        check(ru.returncode == 0 and "Schritt 1 – Prüfen: fertig" in ru.stdout
              and p.get("schritte", {}).get("pruefen", {}).get("status") == "fertig"
              and p["schritte"]["pruefen"]["daten"]["system"] == art and p.get("status") == "fertig"
              and "Umzug fertig (Marke ~/.config/alpe/umzug-1.1/fertig)." in ru.stdout,
              "%s: Schritt 1 läuft, Protokoll ~/.config/alpe/umzug-1.1/protokoll.json mit «fertig»; nach dem letzten "
              "Schritt Status und Marke «fertig» (F1.10)" % art,
              ru.stdout + ru.stderr)
        check(umzug_unterschiede(st0, st1, heim) == [],
              "%s: nach dem Umzug ist der Baum unverändert bis auf die eigenen Dateien unter umzug-1.1/ und die Kopien "
              "von Schritt 4 (Sicherungen samt notiz-des-nutzers.txt bytegleich, gleicher Inode, gleiche mtime)" % art,
              umzug_unterschiede(st0, st1, heim))
        check(sorted(os.listdir(os.path.join(heim, ".config/alpe/umzug-1.1")))
              == ["fertig", "notiz-des-nutzers.txt", "protokoll.json", "sicherung.tar.gz", "sperre"]
              and oct(os.stat(os.path.join(heim, ".config/alpe/umzug-1.1/fertig")).st_mode & 0o777) == "0o600",
              "%s: unter umzug-1.1/ nur eigene Dateien (protokoll.json, sicherung.tar.gz, sperre, die Marke fertig mit "
              "0600) neben dem Bestehenden, "
              "keine Temp-Reste" % art,
              os.listdir(os.path.join(heim, ".config/alpe/umzug-1.1")))
        pr2 = lauf(heim, desktop, "--check")
        nochmal = lauf(heim, desktop)
        check(pr2.returncode == 0 and "Schritt 1 – Prüfen: fertig" in pr2.stdout and nochmal.returncode == 0
              and "schon erledigt" in nochmal.stdout and baeume.unterschiede(st1, baeume.stand(heim)) == [],
              "%s: Probelauf und zweiter Lauf nach dem Umzug ändern nichts (fertiger Schritt läuft nicht noch einmal)" % art,
              nochmal.stdout + str(baeume.unterschiede(st1, baeume.stand(heim))))

    # Probelauf beim ersten Umzug (kein umzug-1.1/): legt auch den Ordner nicht an
    for art, desktop in (("kde", "KDE"), ("hyprland", "Hyprland")):
        heim, sich = baum(art, mit_umzug_ordner=False)
        st0 = baeume.stand(heim)
        pr = lauf(heim, desktop, "--check")
        check(pr.returncode == 0 and not os.path.lexists(os.path.join(heim, ".config/alpe/umzug-1.1"))
              and baeume.unterschiede(st0, baeume.stand(heim)) == [],
              "%s, erster Umzug: Probelauf ändert nichts, legt umzug-1.1/ nicht an" % art,
              baeume.unterschiede(st0, baeume.stand(heim)))

    # Platz zu knapp: Schritt 1 hält an (Status im Protokoll), der nächste Aufruf setzt fort
    heim, sich = baum("kde")
    knapp = lauf(heim, "KDE", extra={"ALPE_UMZUG_FREI": "1000"})
    check(knapp.returncode == 1 and "zu wenig Platz" in knapp.stdout
          and protokoll(heim)["schritte"]["pruefen"]["status"] == "fehler",
          "zu wenig Platz: Rückgabewert 1, Schritt 1 im Protokoll «angehalten»", knapp.stdout)
    weiter = lauf(heim, "KDE")
    check(weiter.returncode == 0 and protokoll(heim)["schritte"]["pruefen"]["status"] == "fertig"
          and "meldung" not in protokoll(heim)["schritte"]["pruefen"],
          "danach setzt «alpe umzug» fort und Schritt 1 wird fertig", weiter.stdout)

    # Sperre: genau eine (umzug-1.1/sperre); hält ein anderer Lauf sie, bricht der zweite ab, der Probelauf meldet es
    sperre = os.open(os.path.join(heim, ".config/alpe/umzug-1.1/sperre"), os.O_RDWR)
    fcntl.flock(sperre, fcntl.LOCK_EX)
    try:
        st1 = baeume.stand(heim)
        gesperrt = lauf(heim, "KDE")
        pr = lauf(heim, "KDE", "--check")
        zr = lauf(heim, "KDE", "--zurueck")
        check(gesperrt.returncode == 75 and "anderer Umzug läuft" in gesperrt.stdout and zr.returncode == 75
              and pr.returncode == 0 and "Ein Umzug läuft gerade" in pr.stdout
              and baeume.unterschiede(st1, baeume.stand(heim)) == [],
              "Sperre gehalten: Umzug und Rückweg brechen mit 75 ab, der Probelauf meldet den Lauf; nichts geändert",
              gesperrt.stdout + pr.stdout + zr.stdout)
    finally:
        os.close(sperre)

    U = ".config/alpe/umzug-1.1"

    def gen_ordner(heim):
        return sorted(n for n in os.listdir(os.path.join(heim, U))
                      if os.path.isfile(os.path.join(heim, U, n, "protokoll.json")))

    def alle_reste(heim):
        """Temp-Dateien (*.neu) und Generationen im Aufbau unter umzug-1.1/ (rekursiv)."""
        aus = []
        for ort, ordner, dateien in os.walk(os.path.join(heim, U)):
            aus += [os.path.relpath(os.path.join(ort, n), heim) for n in ordner + dateien if n.endswith(".neu")]
        return aus

    def dateien_reste(heim):
        """Eigene Temp-Dateien (<Name>.<pid>.neu) von Schritt 4 in den Zielordnern."""
        aus = []
        for wurzel in (".config/alpe", ".local/state/alpe", ".cache/alpe"):
            for ort, ordner, dateien in os.walk(os.path.join(heim, wurzel)):
                ordner[:] = [o for o in ordner if o != "umzug-1.1"]
                aus += [os.path.relpath(os.path.join(ort, n), heim) for n in dateien
                        if n.endswith(".neu") and n.rsplit(".", 2)[-2].isdigit()]
        return aus

    def atomar_belegt(heim, ab):
        """Nach einem Abbruch «vor dem Umbenennen von protokoll.json»: die neue Fassung liegt nur als *.neu vor, das
        Protokoll daneben (falls schon da) ist eine vollständige, ältere Fassung – nie ein halb geschriebenes."""
        if "vor dem Umbenennen von protokoll.json" not in ab.stdout:
            return True
        for ort, _ordner, dateien in os.walk(os.path.join(heim, U)):
            for n in dateien:
                if n.startswith("protokoll.json.") and n.endswith(".neu"):
                    neu = open(os.path.join(ort, n), encoding="utf-8").read()
                    alt_pfad = os.path.join(ort, "protokoll.json")
                    if not os.path.exists(alt_pfad):
                        return bool(json.loads(neu))
                    alt = open(alt_pfad, encoding="utf-8").read()
                    return bool(json.loads(alt)) and alt != neu
        return False

    # Abbruch an jeder Stelle des Hinwegs (erster Umzug, mit und ohne umzug-1.1/): der nächste Aufruf setzt fort, ohne
    # Temp-Reste, Sicherungen unverändert; vor dem Umbenennen liegt die neue Fassung nur als Temp-Datei vor
    stellen = 0
    # P4 zu F1.8b: über alle Schritte am Hyprland-Baum (auch «Hyprland» und «Dienste»), mit Vergleich der Sicherungen
    for n in range(1, 800):
        heim, sich = baum("hyprland", mit_umzug_ordner=(n % 2 == 0))
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        ab = lauf(heim, "Hyprland", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        stellen += 1
        atomar = atomar_belegt(heim, ab)
        archiv = os.path.join(heim, U, "sicherung.tar.gz")
        ganz_oder_nicht = not os.path.exists(archiv) or werkzeug.archiv_lesbar(archiv) is not None
        fort = lauf(heim, "Hyprland")
        reste = alle_reste(heim) + dateien_reste(heim)
        p_fort = protokoll(heim)["schritte"]
        check(ab.returncode == 99 and atomar and ganz_oder_nicht and fort.returncode == 0
              and all(p_fort.get(s, {}).get("status") == "fertig" for s in ("pruefen", "sichern", "paket", "dateien"))
              and werkzeug.archiv_lesbar(archiv) == p_fort["sichern"]["daten"]["eintraege"]
              and not reste and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == []
              and umzug_unterschiede(st0, baeume.stand(heim), heim) == [],
              "Hinweg, Abbruch an Stelle %d (%s): atomar, der nächste Aufruf setzt fort und endet wie ohne Abbruch, keine "
              "Temp-Reste, Sicherungen unverändert" % (n, ab.stdout.strip().splitlines()[-1] if ab.stdout.strip() else "?"),
              ab.stdout + fort.stdout + str(reste) + str(umzug_unterschiede(st0, baeume.stand(heim), heim)))
    else:
        check(False, "Hinweg: die Abbruchschleife endete ohne einen Lauf ohne Abbruch (Bereich zu klein)")
    check(stellen >= 100, "Abbruchstellen im Hinweg (alle Schritte, Hyprland-Baum) erzwungen: %d" % stellen)

    # Testhaken nur im Testbetrieb: ohne ALPE_UMZUG_NUR_TEMP wirken ALPE_UMZUG_ABBRUCH und ALPE_UMZUG_FREI nicht
    heim, sich = baum("kde")
    ohne = lauf(heim, "KDE", extra={"ALPE_UMZUG_NUR_TEMP": "", "ALPE_UMZUG_ABBRUCH": "1", "ALPE_UMZUG_FREI": "1000"})
    check(ohne.returncode == 0 and "ABBRUCH" not in ohne.stdout and "zu wenig Platz" not in ohne.stdout,
          "Testhaken ABBRUCH und FREI ohne ALPE_UMZUG_NUR_TEMP wirkungslos (ein echter Umzug läuft durch)", ohne.stdout)

    # Rückweg und Generationen (Nr. 152 (12)) auf beiden Bäumen: Rückweg nimmt Schritt 1 zurück, ein neuer Umzug legt
    # eine zweite Generation an, die erste bleibt unverändert; die Sperre bleibt die eine unter umzug-1.1/
    for art, desktop in (("kde", "KDE"), ("hyprland", "Hyprland")):
        heim, sich = baum(art)
        st0 = baeume.stand(heim)
        lauf(heim, desktop)
        st1 = baeume.stand(heim)
        zc = lauf(heim, desktop, "--zurueck", "--check")
        check(zc.returncode == 0 and "würde zurückgenommen" in zc.stdout
              and baeume.unterschiede(st1, baeume.stand(heim)) == [],
              "%s: Rückweg mit --check zeigt nur, ändert nichts" % art, zc.stdout)
        zr = lauf(heim, desktop, "--zurueck")
        p1 = protokoll(heim)
        check(zr.returncode == 0 and p1["status"] == "zurueckgenommen"
              and p1["schritte"]["pruefen"]["status"] == "zurueckgenommen" and nach_rueckweg(st0, heim) == [],
              "%s: Rückweg nimmt die Schritte zurück, Baum wie vorher bis auf die eigenen Dateien des Umzugs und die "
              "Layout-Sicherung (Plan 7.7)" % art, zr.stdout + str(nach_rueckweg(st0, heim)))
        st_zurueck = baeume.stand(heim)
        noch = lauf(heim, desktop, "--zurueck")
        check(noch.returncode == 0 and "schon zurückgenommen" in noch.stdout
              and baeume.unterschiede(st_zurueck, baeume.stand(heim)) == [],
              "%s: zweiter Rückweg ohne neuen Umzug: «schon zurückgenommen», Rückgabewert 0, nichts geändert" % art,
              noch.stdout)
        erste = baeume.stand(heim, [U + "/protokoll.json"])
        zweit = lauf(heim, desktop)
        gens = gen_ordner(heim)
        check(zweit.returncode == 0 and "Neue Generation" in zweit.stdout and len(gens) == 1
              and protokoll(heim, gens[0] if gens else "")["schritte"]["pruefen"]["status"] == "fertig"
              and baeume.unterschiede(erste, baeume.stand(heim, [U + "/protokoll.json"])) == []
              and not any(os.path.exists(os.path.join(heim, U, g, "sperre")) for g in gens) and not alle_reste(heim),
              "%s: neuer Umzug nach dem Rückweg: zweite Generation umzug-1.1/<Zeitstempel>/, die erste unverändert, "
              "eine Sperre" % art, zweit.stdout + str(gens))
        zr2 = lauf(heim, desktop, "--zurueck")
        dritt = lauf(heim, desktop)
        gens2 = gen_ordner(heim)
        check(zr2.returncode == 0 and gens and protokoll(heim, gens[0])["status"] == "zurueckgenommen"
              and dritt.returncode == 0 and len(gens2) == 2
              and baeume.unterschiede(erste, baeume.stand(heim, [U + "/protokoll.json"])) == [],
              "%s: zweiter Rückweg nimmt die jüngste Generation zurück, ein dritter Umzug legt eine dritte an" % art, gens2)

    # Abbruch an jeder Stelle des Rückwegs: der nächste «--zurueck» setzt fort; danach geht ein neuer Umzug
    stellen = 0
    for n in range(1, 150):
        heim, sich = baum("kde")
        st0 = baeume.stand(heim)
        lauf(heim, "KDE")
        ab = lauf(heim, "KDE", "--zurueck", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        stellen += 1
        atomar = atomar_belegt(heim, ab)
        fort = lauf(heim, "KDE", "--zurueck")
        check(ab.returncode == 99 and atomar and fort.returncode == 0 and protokoll(heim)["status"] == "zurueckgenommen"
              and not alle_reste(heim) and not dateien_reste(heim) and nach_rueckweg(st0, heim) == [],
              "Rückweg, Abbruch an Stelle %d (%s): atomar, der nächste Rückweg setzt fort, keine Temp-Reste, Baum wie "
              "vorher" % (n, ab.stdout.strip().splitlines()[-1] if ab.stdout.strip() else "?"), ab.stdout + fort.stdout)
    else:
        check(False, "Rückweg: die Abbruchschleife endete ohne einen Lauf ohne Abbruch (Bereich zu klein)")
    check(stellen >= 4, "Abbruchstellen im Rückweg erzwungen: %d" % stellen)

    # Abbruch an jeder Stelle beim Anlegen einer weiteren Generation (bis «nach dem Umbenennen der neuen Generation»;
    # die Stellen danach sind die des Hinwegs oben): nie ein halber Generationsordner, der nächste Aufruf legt genau eine
    # weitere an, die erste bleibt unverändert
    stellen = 0
    for n in range(1, 150):
        heim, sich = baum("hyprland")
        lauf(heim, "Hyprland")
        lauf(heim, "Hyprland", "--zurueck")
        erste = baeume.stand(heim, [U + "/protokoll.json"])
        ab = lauf(heim, "Hyprland", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        stellen += 1
        halb = [g for g in os.listdir(os.path.join(heim, U)) if g[:1].isdigit() and not os.path.isfile(
            os.path.join(heim, U, g, "protokoll.json"))]
        fort = lauf(heim, "Hyprland")
        gens = gen_ordner(heim)
        check(ab.returncode == 99 and not halb and fort.returncode == 0 and len(gens) == 1
              and protokoll(heim, gens[0])["schritte"]["pruefen"]["status"] == "fertig" and not alle_reste(heim)
              and baeume.unterschiede(erste, baeume.stand(heim, [U + "/protokoll.json"])) == [],
              "neue Generation, Abbruch an Stelle %d (%s): kein halber Ordner, genau eine neue Generation, keine "
              "Reste, die erste unverändert" % (n, ab.stdout.strip().splitlines()[-1] if ab.stdout.strip() else "?"),
              ab.stdout + fort.stdout + str(halb) + str(gens))
        if "nach dem Umbenennen der neuen Generation" in ab.stdout:
            break
    else:
        check(False, "neue Generation: die Abbruchschleife erreichte das Umbenennen der Generation nicht")
    check(stellen >= 4, "Abbruchstellen beim Anlegen einer weiteren Generation erzwungen: %d" % stellen)

    # Ganzer erster Umzug ohne umzug-1.1/: der Baum bleibt gleich bis auf die eigenen Dateien und den neuen Ordner
    for art, desktop in (("kde", "KDE"), ("hyprland", "Hyprland")):
        heim, sich = baum(art, mit_umzug_ordner=False)
        st0 = baeume.stand(heim)
        r = lauf(heim, desktop)
        diff = umzug_unterschiede(st0, baeume.stand(heim), heim)
        check(r.returncode == 0 and diff == [],
              "%s, erster Umzug: nur umzug-1.1/ und die Kopien von Schritt 4 neu (dazu die mtime der Ordner, in die sie "
              "kamen), sonst nichts" % art, diff)

    leer_st = baeume.stand(leer)
    leer_zr = lauf(leer, "KDE", "--zurueck")
    check(leer_zr.returncode == 1 and "Kein Umzug zum Zurücknehmen" in leer_zr.stdout
          and baeume.unterschiede(leer_st, baeume.stand(leer)) == [],
          "Rückweg ohne Umzug: Rückgabewert 1, nichts geändert", leer_zr.stdout)

    # Ausnahmen der Schutzliste (Plan 7.10): der einzige Weg in eine Sicherung; schreibe_atomar verweigert Sicherungen
    heim, sich = baum("kde")
    st_sich = baeume.stand(heim, sich)
    code = ("import importlib.util, json, os, sys\n"
            "s = importlib.util.spec_from_file_location('u', %r); u = importlib.util.module_from_spec(s); "
            "s.loader.exec_module(u)\n"
            "aus = {}\n"
            "try:\n    u.schreibe_atomar(os.path.join(u.HOME, '.config/dms/settings.json.bak'), b'x')\n"
            "    aus['bak'] = 'geschrieben'\nexcept RuntimeError as e:\n    aus['bak'] = 'verweigert'\n"
            "try:\n    u.schreibe_atomar(os.path.join(u.HOME, '.config/alpe/plugins.beiseite/x.json'), b'x')\n"
            "    aus['beiseite_datei'] = 'geschrieben'\nexcept RuntimeError:\n    aus['beiseite_datei'] = 'verweigert'\n"
            "aus['neu'] = u.neuer_ordner_beiseite('20261129-200000')\n"
            "try:\n    u.neuer_ordner_beiseite('20261021-091500'); aus['bestehend'] = 'benutzt'\n"
            "except FileExistsError:\n    aus['bestehend'] = 'verweigert'\n"
            "k = os.path.join(u.HOME, '.config/kitty/kitty.conf')\n"
            "aus['vor_alpe_11'] = u.sicherung_anlegen(k, k + '.vor-alpe-1.1')\n"
            "aus['vor_alpe_11_nochmal'] = u.sicherung_anlegen(k, k + '.vor-alpe-1.1')\n"
            "aus['vor_umzug_da'] = u.sicherung_anlegen(k, k + '.vor-umzug')\n"
            "try:\n    u.sicherung_anlegen(k, k + '.bak'); aus['bak_anlegen'] = 'angelegt'\n"
            "except RuntimeError:\n    aus['bak_anlegen'] = 'verweigert'\n"
            "d = os.path.join(u.HOME, '.config/hypr/.dms-backups/2026-10-01_10-00-00/hyprland.lua')\n"
            "try:\n    u.sicherung_anlegen(d, d + '.vor-umzug'); aus['in_sicherung'] = 'angelegt'\n"
            "except RuntimeError:\n    aus['in_sicherung'] = 'verweigert'\n"
            "print(json.dumps(aus))\n" % UMZUG)
    env = baeume.umgebung(heim, "KDE", pfad_vorne=[fallen], extra={"ALPE_UMZUG_NUR_TEMP": "1"})
    aus_r = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, timeout=60, env=env,
                           stdin=subprocess.DEVNULL)
    try:
        aus = json.loads(aus_r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        aus = {}
    kitty = os.path.join(heim, ".config/kitty/kitty.conf")
    check(aus.get("bak") == "verweigert" and aus.get("beiseite_datei") == "verweigert"
          and aus.get("bak_anlegen") == "verweigert" and aus.get("in_sicherung") == "verweigert",
          "schreibe_atomar verweigert eine Sicherung (settings.json.bak) und Dateien direkt unter plugins.beiseite/; "
          "sicherung_anlegen nur für *.vor-alpe-1.1/*.vor-umzug und nie in einem geschützten Ordner (.dms-backups/)",
          aus_r.stdout + aus_r.stderr)
    check(aus.get("neu") == os.path.join(heim, ".config/alpe/plugins.beiseite/20261129-200000")
          and os.path.isdir(aus.get("neu", "")) and aus.get("bestehend") == "verweigert",
          "neuer_ordner_beiseite legt nur einen neuen Unterordner an, einen bestehenden nie", aus_r.stdout)
    check(aus.get("vor_alpe_11") is True and aus.get("vor_alpe_11_nochmal") is False and aus.get("vor_umzug_da") is False
          and open(kitty + ".vor-alpe-1.1", "rb").read() == open(kitty, "rb").read()
          and not [n for n in os.listdir(os.path.dirname(kitty)) if n.endswith(".neu")],
          "sicherung_anlegen: *.vor-alpe-1.1 nur, wenn es sie nicht gibt (zweiter Aufruf und bestehende *.vor-umzug: "
          "nichts), ohne Temp-Reste", aus_r.stdout)
    nachher = baeume.stand(heim, sich)
    beiseite = ".config/alpe/plugins.beiseite"
    diff = [d for d in baeume.unterschiede(st_sich, nachher)
            if d not in ("geändert (Änderungszeit): " + beiseite, "neu: " + beiseite + "/20261129-200000")]
    check(diff == [], "dabei alle Sicherungen unverändert (plugins.beiseite/ nur um den neuen Unterordner reicher)", diff)

    # Noch nicht verfügbare Teile, Wächter im Werkzeug, Aufruf über «alpe umzug», Makefile
    heim, sich = baum("kde")
    st0 = baeume.stand(heim)
    af, afc, afz = (lauf(heim, "KDE", "aufraeumen"), lauf(heim, "KDE", "aufraeumen", "--check"),
                    lauf(heim, "KDE", "aufraeumen", "--zurueck"))
    jt = lauf(heim, "KDE", "--jetzt")
    check(af.returncode == 1 and afc.returncode == 1 and "kein fertiger Umzug" in af.stdout + afc.stdout
          and afz.returncode == 2 and jt.returncode == 2 and "nur an einem Terminal" in jt.stdout
          and not os.path.lexists(os.path.join(heim, U, "protokoll.json"))
          and baeume.unterschiede(st0, baeume.stand(heim)) == [],
          "aufraeumen (F1.10b) ohne fertigen Umzug: Rückgabewert 1, auch mit --check; mit --zurueck: 2; --jetzt ohne "
          "Terminal: Rückgabewert 2 (F1.7); nichts geändert", af.stdout + afc.stdout + afz.stdout + jt.stdout)
    nur_temp = subprocess.run([sys.executable, "-I", UMZUG, "--check"], capture_output=True, text=True, timeout=30,
                              stdin=subprocess.DEVNULL, env={"HOME": "/var/empty", "ALPE_UMZUG_NUR_TEMP": "1",
                                                             "PATH": fallen + os.pathsep + "/usr/bin:/bin"})
    check(nur_temp.returncode == 2 and "ABBRUCH" in nur_temp.stdout,
          "Werkzeug mit ALPE_UMZUG_NUR_TEMP und HOME ausserhalb des Temp-Ordners: Abbruch (Rückgabewert 2)", nur_temp.stdout)
    ueber = lauf(heim, "KDE", "--check", ueber_alpe=True)
    check(ueber.returncode == 0 and ueber.stdout == lauf(heim, "KDE", "--check").stdout,
          "«alpe umzug --check» ruft tools/umzug.py auf", ueber.stdout + ueber.stderr)
    with open(os.path.join(REPO, "Makefile"), encoding="utf-8") as handle:
        make = handle.read()
    check("umzug.py" in make.split("TOOLS :=", 1)[1].split("\n\n", 1)[0],
          "Makefile: tools/umzug.py in TOOLS (kommt ins Paket, Nr. 150 (8))")
    with open(os.path.join(REPO, "tools", "alpe"), encoding="utf-8") as handle:
        check("#   alpe umzug" in handle.read(), "tools/alpe: «alpe umzug» in der Hilfe")

    # ==== F1.2: Schritt 2 «Sichern» (Plan 7.2 Schritt 2, 7.10) =====================================================
    import hashlib
    import tarfile
    import time

    def mitglieder(archiv):
        with tarfile.open(archiv, "r:gz") as tar:
            return {m.name: m for m in tar.getmembers()}

    gemeinsam_im_archiv = [
        ".config/dms/settings.json", ".config/dms/plugin_settings.json", ".config/dms/plugins/wetterFremd/plugin.json",
        ".config/dms/plugins/.repos/beispiel-repo/README", ".local/state/dms/session.json",
        ".local/state/DankMaterialShell", ".cache/dms/clipboard/verlauf.db", ".cache/dms/notification_history.json",
        ".config/alpe/aus", ".config/alpe/hyprlock.conf", ".config/alpe/plugins/notizFremd/plugin.json",
        ".config/systemd/user/dms.service.d/zz-alpe-name.conf",
        ".config/systemd/user/app-beispielnotiz@autostart.service.d/alpe-autostart.conf",
        ".config/kitty/kitty.conf", ".config/kitty/dank-theme.conf", ".config/mimeapps.list", ".config/gtk-3.0/gtk.css",
        ".config/gtk-3.0/dank-colors.css", ".config/gtk-4.0/gtk.css", ".config/matugen/templates/eigene.conf",
        ".config/wireplumber/wireplumber.conf.d/51-dms-audio-aliases.conf",
        ".local/share/color-schemes/DankMatugen.colors", ".local/share/applications/dev.duxlabs.shell.desktop",
        ".local/bin/alpe", ".local/bin/dms", ".local/lib/alpe/alpe", ".local/lib/alpe/alpe.prev",
        # C1 (Prüfer zu F1.2): alle Ausgabedateien unter den alten Namen (altnamen.go) samt Einbindungen (7.6)
        ".config/alacritty/alacritty.toml", ".config/alacritty/dank-theme.toml", ".config/ghostty/config",
        ".config/ghostty/themes/dankcolors", ".config/zed/settings.json", ".config/zed/themes/dank-zed-theme.json",
        ".config/emacs/init.el", ".config/emacs/themes/dank-emacs-theme.el", ".local/share/fcitx5/themes/dms/theme.conf",
        ".cache/wal/dank-pywalfox.json"]
    nur_im_archiv = {
        "kde": [".config/systemd/user/graphical-session.target.wants/dms.service",
                ".config/systemd/user/dms.service.d/thema.conf", ".config/systemd/user/dms.service.d/zz-alpe-backend.conf",
                ".config/kglobalshortcutsrc", ".config/kwinrc", ".config/kwinrulesrc", ".config/kscreenlockerrc",
                ".config/plasmashellrc", ".config/kdeglobals", ".local/share/plasma/shells/org.alpe.desktop/metadata.json",
                ".local/share/applications/net.local.dms-screenshot.desktop"],
        "hyprland": [".config/systemd/user/hyprland-session.target.wants/dms.service",
                     ".config/systemd/user/dms.service.d/alpe.conf", ".config/hypr/hyprland.lua",
                     ".config/hypr/dms/binds.lua", ".config/hypr/dms/windowrules.lua", ".config/hypr/hypridle.conf",
                     ".config/hypr/hyprlock.conf", ".config/hypr/alpe.conf", ".config/environment.d/alpe-ebenen.conf"]}
    for art, desktop in (("kde", "KDE"), ("hyprland", "Hyprland")):
        heim, sich = baum(art)
        bild = ".config/hypr/bilder/berg.png"
        baeume.datei(heim, bild, b"\x89PNG\r\n\x1a\nBild im hypr-Ordner (Testbaum)")
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        pr = lauf(heim, desktop, "--check")
        check(pr.returncode == 0 and "Schritt 2 – Sichern: offen" in pr.stdout and "Sicherungen kommen nicht hinein" in pr.stdout
              and baeume.unterschiede(st0, baeume.stand(heim)) == [],
              "%s: Probelauf nennt Schritt 2 mit Zahl der Einträge und ändert nichts" % art, pr.stdout)
        r = lauf(heim, desktop)
        archiv = os.path.join(heim, U, "sicherung.tar.gz")
        m = mitglieder(archiv) if os.path.isfile(archiv) else {}
        fehlen = [n for n in gemeinsam_im_archiv + nur_im_archiv[art] if n not in m]
        check(r.returncode == 0 and "Schritt 2 – Sichern: fertig" in r.stdout and not fehlen,
              "%s: Archiv umzug-1.1/sicherung.tar.gz mit der Liste aus Plan 7.2 Schritt 2 und 7.10 (%d Einträge)"
              % (art, len(m)), r.stdout + str(fehlen))
        geschuetzt = [n for n in m if any(passt(n, s) for s in baeume.SCHUTZ_NAMEN)]
        check(not geschuetzt and bild not in m and not any(n.startswith(".config/alpe/umzug-1.1") for n in m),
              "%s: keine Sicherung im Archiv (Schutzliste samt umzug-1.1/, design-sicherung/, plugins.beiseite/, *.bak …), "
              "keine Bilder aus hypr/" % art, geschuetzt)
        verweise = [n for n in (".local/bin/alpe", ".local/state/DankMaterialShell", nur_im_archiv[art][0]) if n in m]
        check(len(verweise) == 3 and all(m[n].issym() for n in verweise)
              and m[".local/bin/alpe"].linkname == os.path.join(heim, "alpe/tools/alpe"),
              "%s: Verweise als Verweise im Archiv (~/.local/bin/alpe, DankMaterialShell, wants)" % art)
        # verglichen mit dem Stand vor dem Umzug (seit F1.4 trägt die WirePlumber-Datei den neuen Namen, seit F1.10a
        # entfernt Schritt 10 den Bau unter ~/.local/lib/alpe)
        with tarfile.open(archiv, "r:gz") as tar:
            gleich = all(n in m and hashlib.sha256(tar.extractfile(m[n]).read()).hexdigest() == st0[n][1]
                         and m[n].mtime == baeume.ALT_NS // 10**9 and m[n].mode == st0[n][4] & 0o7777
                         for n in (".config/dms/settings.json", ".local/lib/alpe/alpe",
                                   ".config/wireplumber/wireplumber.conf.d/51-dms-audio-aliases.conf"))
        p = protokoll(heim)["schritte"]["sichern"]
        check(gleich and p["status"] == "fertig" and p["daten"]["eintraege"] == len(m)
              and p["daten"]["sha256"] == baeume._eintrag(archiv)[1] and p["daten"]["archiv"] == "sicherung.tar.gz",
              "%s: Inhalt, Rechte und Änderungszeit im Archiv wie im Baum; Protokoll mit Zahl und sha256" % art, p)
        check(baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == []
              and umzug_unterschiede(st0, baeume.stand(heim), heim) == [],
              "%s: Schritt 2 ändert nichts ausser den eigenen Dateien; Sicherungen bytegleich, Inode, mtime" % art)
        st_archiv = baeume.stand(heim, [U + "/sicherung.tar.gz"])
        nochmal = lauf(heim, desktop)
        check(nochmal.returncode == 0 and baeume.unterschiede(st_archiv, baeume.stand(heim, [U + "/sicherung.tar.gz"])) == [],
              "%s: zweiter Lauf legt kein zweites Archiv an und ändert das erste nicht" % art, nochmal.stdout)
        # Schritt «begonnen», Archiv aber schon vollständig (Abbruch direkt nach dem Umbenennen): bleibt, wie es ist
        pfad = os.path.join(heim, U, "protokoll.json")
        p_alle = protokoll(heim)
        p_alle["schritte"]["sichern"]["status"] = "begonnen"
        with open(pfad, "w", encoding="utf-8") as handle:
            json.dump(p_alle, handle)
        wieder = lauf(heim, desktop)
        check(wieder.returncode == 0 and "liegt schon vor" in wieder.stdout
              and protokoll(heim)["schritte"]["sichern"]["status"] == "fertig"
              and baeume.unterschiede(st_archiv, baeume.stand(heim, [U + "/sicherung.tar.gz"])) == [],
              "%s: Schritt «begonnen» mit vollständigem Archiv: das Archiv bleibt, der Schritt wird fertig" % art,
              wieder.stdout)
        zr = lauf(heim, desktop, "--zurueck")
        check(zr.returncode == 0 and baeume.unterschiede(st_archiv, baeume.stand(heim, [U + "/sicherung.tar.gz"])) == []
              and nach_rueckweg(st0, heim) == [],
              "%s: Rückweg von Schritt 2: das Archiv bleibt liegen (Plan 7.7), der Baum wie vorher" % art, zr.stdout)

    # aus_archiv: spielt Einträge zurück (Datei, Verweis) mit Rechten und mtime, nie über eine Sicherung
    heim, sich = baum("kde")
    zurueck_namen = [".config/dms/settings.json", ".config/kitty/kitty.conf", ".local/bin/alpe"]
    vorher_z = baeume.stand(heim, zurueck_namen)          # vor dem Umzug: seit F1.9a schreibt er kitty.conf um
    lauf(heim, "KDE")
    archiv = os.path.join(heim, U, "sicherung.tar.gz")
    for n in zurueck_namen:
        if os.path.lexists(os.path.join(heim, n)):         # ~/.local/bin/alpe entfernt seit F1.10a schon Schritt 10
            os.remove(os.path.join(heim, n))
    code = ("import importlib.util, json, sys\n"
            "s = importlib.util.spec_from_file_location('u', %r); u = importlib.util.module_from_spec(s); "
            "s.loader.exec_module(u)\n"
            "print(json.dumps(u.aus_archiv(%r, %r)))\n"
            % (UMZUG, archiv, zurueck_namen + [".config/dms/settings.json.bak", ".config/alpe/umzug-1.1/sperre"]))
    env = baeume.umgebung(heim, "KDE", pfad_vorne=[fallen], extra={"ALPE_UMZUG_NUR_TEMP": "1"})
    ar = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, timeout=60, env=env,
                        stdin=subprocess.DEVNULL)
    try:
        zur, ueb = json.loads(ar.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        zur, ueb = [], []
    nachher_z = baeume.stand(heim, zurueck_namen)
    gleich_ausser_inode = all(vorher_z[n][0] == nachher_z[n][0] and vorher_z[n][1] == nachher_z[n][1]
                              and vorher_z[n][3] == nachher_z[n][3] and vorher_z[n][4] == nachher_z[n][4]
                              for n in zurueck_namen)
    check(zur == zurueck_namen and sorted(ueb) == [".config/alpe/umzug-1.1/sperre", ".config/dms/settings.json.bak"]
          and gleich_ausser_inode,
          "aus_archiv: Datei und Verweis zurück (Inhalt, Ziel, Rechte, mtime wie vorher), Sicherungen nie", ar.stdout + ar.stderr)

    # Neulesen unter der Sperre (Befund 2 zu F1.1): ein Rückweg, der auf die Sperre wartet, liest das Protokoll danach neu
    heim, sich = baum("hyprland")
    lauf(heim, "Hyprland")
    sperre = os.open(os.path.join(heim, U, "sperre"), os.O_RDWR)
    fcntl.flock(sperre, fcntl.LOCK_EX)
    zusatz = dict(attrappen)
    zusatz.update({"ALPE_UMZUG_NUR_TEMP": "1", "ALPE_UMZUG_WURZEL": wurzel})
    env = baeume.umgebung(heim, "Hyprland", pfad_vorne=[fallen], extra=zusatz)
    wartend = subprocess.Popen([sys.executable, "-I", UMZUG, "--zurueck"], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               text=True, env=env, stdin=subprocess.DEVNULL)
    try:
        # deterministisch (C4 zu F1.2): erst weiter, wenn das Kind meldet, dass es auf die Sperre wartet – es hat das
        # Protokoll also schon einmal gelesen; die Änderung kommt danach und muss trotzdem erhalten bleiben
        erste_zeile = wartend.stdout.readline()
        p_alle = protokoll(heim)
        p_alle["marke_des_tests"] = "unter der Sperre geschrieben"
        with open(os.path.join(heim, U, "protokoll.json"), "w", encoding="utf-8") as handle:
            json.dump(p_alle, handle)
    finally:
        os.close(sperre)
    aus_w, fehler_w = wartend.communicate(timeout=60)
    check("warte" in erste_zeile and wartend.returncode == 0
          and protokoll(heim).get("marke_des_tests") == "unter der Sperre geschrieben"
          and protokoll(heim)["status"] == "zurueckgenommen",
          "Rückweg wartet auf die Sperre und liest das Protokoll danach neu (die Änderung bleibt erhalten)",
          erste_zeile + aus_w + fehler_w)

    # ==== F1.2b: Schritt 3 «Paket» (Plan 7.2 Schritt 3, 0.8 Nr. 152 (11)) ==========================================
    def wurzel_ohne_paket(name, os_release):
        w = os.path.join(tmp, name)
        baeume.datei(w, "etc/os-release", os_release)
        return w

    w_arch = wurzel_ohne_paket("wurzel-arch", 'NAME="CachyOS Linux"\nID=cachyos\nID_LIKE="arch"\n')
    w_fedora = wurzel_ohne_paket("wurzel-fedora", 'NAME="Fedora Linux Asahi Remix"\nID=fedora\n')
    for art, desktop, w, befehle in (("kde", "KDE", w_arch, ["paru -S alpe-shell"]),
                                    ("hyprland", "Hyprland", w_fedora,
                                     ["sudo dnf copr enable alpe-shell/alpe", "sudo dnf install alpe-shell"])):
        heim, sich = baum(art)
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        pr = lauf(heim, desktop, "--check", extra={"ALPE_UMZUG_WURZEL": w})
        check(pr.returncode == 0 and "Schritt 3 – Paket: offen" in pr.stdout and all(b in pr.stdout for b in befehle)
              and baeume.unterschiede(st0, baeume.stand(heim)) == [],
              "%s ohne Paket: Probelauf nennt den Befehl (%s), ändert nichts" % (art, "; ".join(befehle)), pr.stdout)
        r = lauf(heim, desktop, extra={"ALPE_UMZUG_WURZEL": w})
        p = protokoll(heim)["schritte"]
        check(r.returncode == 4 and "wartet auf Paket" in r.stdout and all(b in r.stdout for b in befehle)
              and p["paket"]["status"] == "wartet" and p["pruefen"]["status"] == "fertig"
              and p["sichern"]["status"] == "fertig",
              "%s ohne Paket: Schritt 3 zeigt den Befehl und hält an (Rückgabewert 4, Status «wartet»), Schritte 1–2 fertig"
              % art, r.stdout)
        st_archiv = baeume.stand(heim, [U + "/sicherung.tar.gz"])
        nochmal = lauf(heim, desktop, extra={"ALPE_UMZUG_WURZEL": w})
        pr2 = lauf(heim, desktop, "--check", extra={"ALPE_UMZUG_WURZEL": w})
        check(nochmal.returncode == 4 and "schon erledigt" in nochmal.stdout and "Schritt 3 – Paket: wartet auf Paket" in pr2.stdout
              and baeume.unterschiede(st_archiv, baeume.stand(heim, [U + "/sicherung.tar.gz"])) == [],
              "%s: weiter ohne Paket – wieder angehalten, Schritte 1–2 laufen nicht noch einmal, Probelauf zeigt «wartet»" % art,
              nochmal.stdout + pr2.stdout)
        for d in werkzeug.PAKET_DATEIEN:                       # das Paket ist jetzt «installiert»
            baeume.datei(w, d, "Attrappe des Pakets\n")
        weiter = lauf(heim, desktop, extra={"ALPE_UMZUG_WURZEL": w})
        p = protokoll(heim)["schritte"]["paket"]
        check(weiter.returncode == 0 and "Schritt 3 – Paket: fertig" in weiter.stdout and p["status"] == "fertig"
              and "meldung" not in p and p["daten"]["paket"] is True,
              "%s: nach dem Installieren setzt «alpe umzug» bei Schritt 3 fort und wird fertig" % art, weiter.stdout)
        check(baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == []
              and umzug_unterschiede(st0, baeume.stand(heim), heim) == [],
              "%s: Schritt 3 ändert nichts am Baum (nur das Protokoll), Sicherungen unverändert" % art)
        for d in werkzeug.PAKET_DATEIEN:
            os.remove(os.path.join(w, d))
    # Abbruch an jeder Stelle des Wegs «wartet auf Paket»: der nächste Aufruf wartet wieder, ohne Reste
    stellen = 0
    for n in range(1, 150):
        heim, sich = baum("kde")
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_WURZEL": w_arch, "ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 4:
            break
        stellen += 1
        atomar = atomar_belegt(heim, ab)
        archiv = os.path.join(heim, U, "sicherung.tar.gz")
        ganz_oder_nicht = not os.path.exists(archiv) or werkzeug.archiv_lesbar(archiv) is not None
        fort = lauf(heim, "KDE", extra={"ALPE_UMZUG_WURZEL": w_arch})
        check(ab.returncode == 99 and atomar and ganz_oder_nicht and fort.returncode == 4
              and protokoll(heim)["schritte"]["paket"]["status"] == "wartet" and not alle_reste(heim)
              and "dateien" not in protokoll(heim)["schritte"]
              and werkzeug.archiv_lesbar(archiv) == protokoll(heim)["schritte"]["sichern"]["daten"]["eintraege"]
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == []
              and umzug_unterschiede(st0, baeume.stand(heim), heim) == [],
              "«wartet», Abbruch an Stelle %d (%s): der nächste Aufruf hält wieder bei Schritt 3, Archiv ganz, Sicherungen "
              "unverändert, Schritt 4 läuft nicht, keine Reste"
              % (n, ab.stdout.strip().splitlines()[-1] if ab.stdout.strip() else "?"), ab.stdout + fort.stdout)
    else:
        check(False, "«wartet»: die Abbruchschleife endete ohne einen Lauf ohne Abbruch (Bereich zu klein)")
    check(stellen >= 4, "Abbruchstellen im Weg «wartet auf Paket» erzwungen: %d" % stellen)

    # os-release nach os-release(5): /etc/os-release, sonst /usr/lib/os-release; ID oder ID_LIKE; "…" und '…'
    faelle = (("asahi", {"etc/os-release": 'ID=fedora-asahi-remix\nID_LIKE="fedora"\n'}, "dnf"),
              ("asahi-ohne-like", {"etc/os-release": "ID=fedora-asahi-remix\n"}, "dnf"),
              ("fedora", {"etc/os-release": "ID=fedora\n"}, "dnf"),
              ("fedora-einfach", {"etc/os-release": "ID='fedora'\n"}, "dnf"),
              ("cachyos-ohne-like", {"etc/os-release": "ID=cachyos\n"}, "paru"),
              ("nur-usr-lib", {"usr/lib/os-release": "ID=arch\n"}, "paru"),
              ("keine", {}, "allgemein"))
    ergebnisse = {}
    for name, dateien, _erwartet in faelle:
        w = os.path.join(tmp, "wurzel-os-" + name)
        os.makedirs(w, exist_ok=True)
        for d, inhalt in dateien.items():
            baeume.datei(w, d, inhalt)
        heim_os = baeume.neues_heim("alpe-test-umzug-os-")
        heime.append(heim_os)
        env = baeume.umgebung(heim_os, "KDE", pfad_vorne=[fallen],
                              extra={"ALPE_UMZUG_NUR_TEMP": "1", "ALPE_UMZUG_WURZEL": w})
        r = subprocess.run([sys.executable, "-I", "-c",
                            "import importlib.util, json; s = importlib.util.spec_from_file_location('u', %r); "
                            "u = importlib.util.module_from_spec(s); s.loader.exec_module(u); "
                            "print(json.dumps(u.paket_befehle()))" % UMZUG],
                           capture_output=True, text=True, timeout=60, env=env, stdin=subprocess.DEVNULL)
        try:
            befehle = json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            befehle = []
        ergebnisse[name] = ("dnf" if befehle[-1:] == ["sudo dnf install alpe-shell"] else
                            "paru" if befehle == ["paru -S alpe-shell"] else
                            "allgemein" if len(befehle) == 1 and "über die Paketverwaltung" in befehle[0] else "?")
    check(all(ergebnisse[n] == e for n, _d, e in faelle),
          "os-release: Fedora Asahi Remix (ID_LIKE=fedora), fedora, '…', CachyOS ohne ID_LIKE, nur /usr/lib/os-release, "
          "keine Datei → richtiger Befehl bzw. allgemeiner Text", ergebnisse)

    # Rückweg aus «wartet auf Paket»
    heim, sich = baum("kde")
    st0 = baeume.stand(heim)
    lauf(heim, "KDE", extra={"ALPE_UMZUG_WURZEL": w_arch})
    zr = lauf(heim, "KDE", "--zurueck", extra={"ALPE_UMZUG_WURZEL": w_arch})
    check(zr.returncode == 0 and "Schritt 3 – Paket: zurückgenommen" in zr.stdout and protokoll(heim)["status"] == "zurueckgenommen"
          and baeume.unterschiede(ohne_eigene(st0), ohne_eigene(baeume.stand(heim))) == [],
          "Rückweg aus «wartet auf Paket»: alle Schritte zurückgenommen, Baum wie vorher", zr.stdout)

    # ==== F1.3a: Schritt 4 «Dateien» und «--nur-dateien» (Plan 7.2 Schritt 4, «Sicherheitsnetz»; Nr. 152 (8)) =======
    def gleich_kopiert(heim, q, z):
        a, b = os.path.join(heim, q), os.path.join(heim, z)
        return (os.path.isfile(b) and open(a, "rb").read() == open(b, "rb").read()
                and os.stat(a).st_mtime_ns == os.stat(b).st_mtime_ns
                and os.stat(a).st_mode & 0o7777 == os.stat(b).st_mode & 0o7777)

    kopiert = [(".config/dms/settings.json", ".config/alpe/settings.json"),
               (".config/dms/plugins.lock.json", ".config/alpe/plugins.lock.json"),
               (".config/dms/firefox.css", ".config/alpe/firefox.css"),
               (".local/state/dms/session.json", ".local/state/alpe/session.json"),
               (".local/state/dms/wellbeing/tage.json", ".local/state/alpe/wellbeing/tage.json"),
               (".local/state/dms/plugins/wetterFremd/zustand.json", ".local/state/alpe/plugins/wetterFremd/zustand.json"),
               (".cache/dms/clipboard/verlauf.db", ".cache/alpe/clipboard/verlauf.db"),
               (".cache/dms/notification_history.json", ".cache/alpe/notification_history.json"),
               (".cache/alpe/layout.vorher.json", LAYOUT_NEU)]
    for art, desktop in (("kde", "KDE"), ("hyprland", "Hyprland")):
        heim, sich = baum(art)
        # eine Datei von 1.1 gibt es schon (Kollision): sie bleibt, die von 1.0 bleibt in ~/.config/dms und im Archiv
        baeume.datei(heim, ".config/alpe/plugin_settings.json", '{"eigene": "Fassung von 1.1"}\n')
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        st_alt = baeume.stand(heim, [".config/dms", ".local/state/dms", ".cache/dms", ".cache/alpe/layout.vorher.json"])
        pr = lauf(heim, desktop, "--check")
        check(pr.returncode == 0 and "Schritt 4 – Dateien: offen" in pr.stdout and "gibt es dort schon" in pr.stdout
              and baeume.unterschiede(st0, baeume.stand(heim)) == [],
              "%s: Probelauf nennt Schritt 4 mit Zahl und Kollision und ändert nichts" % art, pr.stdout)
        r = lauf(heim, desktop)
        p = protokoll(heim)["schritte"].get("dateien", {})
        check(r.returncode == 0 and "Schritt 4 – Dateien: fertig" in r.stdout and p.get("status") == "fertig"
              and all(gleich_kopiert(heim, q, z) for q, z in kopiert),
              "%s: Schritt 4 kopiert ~/.config/dms, ~/.local/state/dms, Zwischenablage, Mitteilungen und einmal die "
              "Layout-Sicherung (Inhalt, Rechte, mtime wie die Quelle)" % art,
              r.stdout + str([z for q, z in kopiert if not gleich_kopiert(heim, q, z)]))
        check(open(os.path.join(heim, ".config/alpe/plugin_settings.json")).read() == '{"eigene": "Fassung von 1.1"}\n'
              and p.get("kollisionen") == [{"ziel": ".config/alpe/plugin_settings.json", "quelle": ".config/dms/plugin_settings.json"}]
              and "Kollision" in r.stdout,
              "%s: Kollision – die Datei von 1.1 bleibt, Eintrag im Protokoll, Meldung" % art, p.get("kollisionen"))
        check(not os.path.lexists(os.path.join(heim, ".config/alpe/settings.json.bak"))
              and not os.path.lexists(os.path.join(heim, ".config/alpe/plugins/wetterFremd"))
              and not os.path.lexists(os.path.join(heim, ".config/alpe/plugins/alpeRadar")),
              "%s: keine Datei mit Sicherungsnamen (settings.json.bak) kopiert, plugins/ nicht (F1.3b)" % art)
        check(baeume.unterschiede(st_alt, baeume.stand(heim, [".config/dms", ".local/state/dms", ".cache/dms",
                                                              ".cache/alpe/layout.vorher.json"])) == []
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == []
              and umzug_unterschiede(st0, baeume.stand(heim), heim) == [] and not dateien_reste(heim),
              "%s: Quellen von 1.0 und alle Sicherungen unverändert; sonst nur die Kopien laut Protokoll" % art,
              umzug_unterschiede(st0, baeume.stand(heim), heim))
        st1 = baeume.stand(heim)
        nochmal = lauf(heim, desktop)
        check(nochmal.returncode == 0 and baeume.unterschiede(st1, baeume.stand(heim)) == [],
              "%s: zweiter Lauf ändert nichts" % art, nochmal.stdout)
        # Rückweg: die Kopien weg (eine nach dem Umzug geänderte bleibt), die Layout-Sicherung bleibt, Ordner wie vorher
        geaendert = os.path.join(heim, ".config/alpe/firefox.css")
        with open(geaendert, "a", encoding="utf-8") as handle:
            handle.write("/* nach dem Umzug geändert */\n")
        zr = lauf(heim, desktop, "--zurueck")
        rest = [u for u in nach_rueckweg(st0, heim) if not u.endswith(": .config/alpe/firefox.css")]
        check(zr.returncode == 0 and "nach dem Umzug geändert, bleibt" in zr.stdout and os.path.isfile(geaendert)
              and os.path.isfile(os.path.join(heim, LAYOUT_NEU)) and rest == [],
              "%s: Rückweg entfernt die unveränderten Kopien und neuen Ordner, setzt die Ordnerzeiten zurück; eine "
              "geänderte Kopie und die Layout-Sicherung bleiben" % art, zr.stdout + str(rest))

    # «--nur-dateien» (aus «alpe start», ohne Terminal): nur settings.json, plugin_settings.json, session.json
    for art, desktop in (("kde", "KDE"), ("hyprland", "Hyprland")):
        heim, sich = baum(art, mit_umzug_ordner=(art == "kde"))
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        beginn = time.monotonic()
        nd = lauf(heim, desktop, "--nur-dateien")
        dauer = time.monotonic() - beginn
        p = juengstes(heim)["schritte"]
        neu = sorted(e["ziel"] for e in p.get("dateien", {}).get("dateien", []))
        check(nd.returncode == 0 and dauer < 10 and p.get("dateien", {}).get("status") == "nur_dateien"
              and neu == [".config/alpe/plugin_settings.json", ".config/alpe/settings.json", ".local/state/alpe/session.json"]
              and "sichern" not in p and "pruefen" not in p
              and all(gleich_kopiert(heim, q, z) for q, z in kopiert[:1] + kopiert[3:4]),
              "%s: --nur-dateien kopiert nur settings.json, plugin_settings.json, session.json (Status «nur Dateien», "
              "%.1f s, ohne Terminal)" % (art, dauer), nd.stdout + str(neu))
        check(baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == []
              and umzug_unterschiede(st0, baeume.stand(heim), heim) == [],
              "%s: --nur-dateien ändert sonst nichts, Sicherungen unverändert" % art, umzug_unterschiede(st0, baeume.stand(heim), heim))
        st1 = baeume.stand(heim)
        nd2 = lauf(heim, desktop, "--nur-dateien")
        check(nd2.returncode == 0 and "schon da" in nd2.stdout and baeume.unterschiede(st1, baeume.stand(heim)) == [],
              "%s: zweites --nur-dateien: settings.json ist da – nichts zu tun, nichts geändert" % art, nd2.stdout)
        voll = lauf(heim, desktop)
        p = juengstes(heim)["schritte"].get("dateien", {})
        check(voll.returncode == 0 and p.get("status") == "fertig" and p.get("kollisionen") == []
              and all(gleich_kopiert(heim, q, z) for q, z in kopiert),
              "%s: der volle Umzug holt danach den Rest nach (die drei Dateien sind keine Kollision)" % art, voll.stdout)
    leer_nd = lauf(leer, "KDE", "--nur-dateien")
    check(leer_nd.returncode == 0 and "keine Einstellungen von Alpe 1.0" in leer_nd.stdout,
          "--nur-dateien ohne 1.0: Rückgabewert 0, nichts zu tun", leer_nd.stdout)

    # --nur-dateien und die Sperre: wartet, solange ein Umzug sie hält; danach mit settings.json rc 0, ohne rc 1
    heim, sich = baum("hyprland")
    os.makedirs(os.path.join(heim, U), exist_ok=True)
    sperre = os.open(os.path.join(heim, U, "sperre"), os.O_RDWR | os.O_CREAT)
    fcntl.flock(sperre, fcntl.LOCK_EX)
    zusatz = dict(attrappen)
    zusatz.update({"ALPE_UMZUG_NUR_TEMP": "1", "ALPE_UMZUG_WURZEL": wurzel})
    env = baeume.umgebung(heim, "Hyprland", pfad_vorne=[fallen], extra=zusatz)
    try:
        lang = subprocess.run([sys.executable, "-I", UMZUG, "--nur-dateien"], capture_output=True, text=True, timeout=60,
                              env=env, stdin=subprocess.DEVNULL)
        wartend = subprocess.Popen([sys.executable, "-I", UMZUG, "--nur-dateien"], stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, text=True, env=env, stdin=subprocess.DEVNULL)
        zeile = wartend.stdout.readline()
    finally:
        os.close(sperre)
    aus_w, fehler_w = wartend.communicate(timeout=60)
    check(lang.returncode == 1 and "länger als 5 s" in lang.stdout
          and "warte" in zeile and wartend.returncode == 0 and os.path.isfile(os.path.join(heim, ".config/alpe/settings.json")),
          "--nur-dateien: hält ein Umzug die Sperre länger als 5 s, Rückgabewert 1 ohne settings.json; sonst wartet es "
          "und übernimmt danach (Rückgabewert 0)", lang.stdout + zeile + aus_w + fehler_w)

    # Abbruch an jeder Stelle von --nur-dateien: der nächste Aufruf setzt fort, ohne Reste
    stellen = 0
    for n in range(1, 150):
        heim, sich = baum("kde")
        ab = lauf(heim, "KDE", "--nur-dateien", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        stellen += 1
        fort = lauf(heim, "KDE", "--nur-dateien")
        check(ab.returncode == 99 and fort.returncode == 0 and not dateien_reste(heim) and not alle_reste(heim)
              and gleich_kopiert(heim, *kopiert[0])
              and juengstes(heim)["schritte"].get("dateien", {}).get("status") == "nur_dateien",
              "--nur-dateien, Abbruch an Stelle %d (%s): der nächste Aufruf übernimmt, keine Reste"
              % (n, ab.stdout.strip().splitlines()[-1] if ab.stdout.strip() else "?"), ab.stdout + fort.stdout)
    else:
        check(False, "--nur-dateien: die Abbruchschleife endete ohne einen Lauf ohne Abbruch")
    check(stellen >= 3, "Abbruchstellen in --nur-dateien erzwungen: %d" % stellen)

    # C3 (Prüfer zu F1.2): eine unlesbare Datei hält Schritt 2 an, ohne halbes Archiv; behoben läuft es weiter
    heim, sich = baum("kde")
    unlesbar = os.path.join(heim, ".config/kitty/dank-tabs.conf")
    os.chmod(unlesbar, 0)
    try:
        r = lauf(heim, "KDE")
    finally:
        os.chmod(unlesbar, 0o644)
    reste = alle_reste(heim)
    check(r.returncode == 1 and "Archiv nicht angelegt" in r.stdout and not reste
          and not os.path.exists(os.path.join(heim, U, "sicherung.tar.gz"))
          and protokoll(heim)["schritte"]["sichern"]["status"] == "fehler",
          "C3: unlesbare Datei → Schritt 2 angehalten (Rückgabewert 1, Meldung), keine Temp-Datei, kein Archiv", r.stdout + str(reste))
    weiter = lauf(heim, "KDE")
    check(weiter.returncode == 0 and protokoll(heim)["schritte"]["sichern"]["status"] == "fertig",
          "C3: danach setzt «alpe umzug» fort", weiter.stdout)

    # C2 (Prüfer zu F1.2): aus_archiv spielt nie über eine Sicherung zurück – auch nicht über einen Verweis in eine
    # Sicherung – und räumt eigene Temp-Reste ab
    heim, sich = baum("kde")
    eigenes = os.path.join(tmp, "eigenes-archiv.tar.gz")
    quelle_inhalt = os.path.join(tmp, "inhalt.txt")
    with open(quelle_inhalt, "w", encoding="utf-8") as handle:
        handle.write("aus dem Archiv\n")
    with tarfile.open(eigenes, "w:gz") as tar:
        for name in (".config/dms/settings.json.bak", ".config/verweis-in-sicherung/neu.txt", ".config/kitty/kitty.conf"):
            tar.add(quelle_inhalt, arcname=name)
    os.symlink(os.path.join(heim, ".config/alpe/design-sicherung"), os.path.join(heim, ".config/verweis-in-sicherung"))
    rest_alt = os.path.join(heim, ".config/kitty/kitty.conf.4242.neu")
    with open(rest_alt, "w", encoding="utf-8") as handle:
        handle.write("Rest eines Abbruchs\n")
    st_sich = baeume.stand(heim, sich)
    code = ("import importlib.util, json\ns = importlib.util.spec_from_file_location('u', %r); "
            "u = importlib.util.module_from_spec(s); s.loader.exec_module(u)\n"
            "print(json.dumps(u.aus_archiv(%r, [%r, %r, %r])))\n"
            % (UMZUG, eigenes, ".config/dms/settings.json.bak", ".config/verweis-in-sicherung/neu.txt",
               ".config/kitty/kitty.conf"))
    env = baeume.umgebung(heim, "KDE", pfad_vorne=[fallen], extra={"ALPE_UMZUG_NUR_TEMP": "1"})
    ar = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, timeout=60, env=env,
                        stdin=subprocess.DEVNULL)
    try:
        zur, ueb = json.loads(ar.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        zur, ueb = [], []
    check(zur == [".config/kitty/kitty.conf"]
          and sorted(ueb) == [".config/dms/settings.json.bak", ".config/verweis-in-sicherung/neu.txt"]
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [] and not os.path.exists(rest_alt)
          and open(os.path.join(heim, ".config/kitty/kitty.conf")).read() == "aus dem Archiv\n",
          "C2: aus_archiv überspringt einen geschützten Namen und einen Verweis in eine Sicherung (Sicherungen bytegleich), "
          "räumt den eigenen Temp-Rest ab und spielt das Übrige zurück", ar.stdout + ar.stderr)

    # Alle alten Ausgabenamen aus core/internal/matugen/altnamen.go kommen ins Archiv, sobald es sie gibt (C1, Befund 3)
    with open(os.path.join(REPO, "core/internal/matugen/altnamen.go"), encoding="utf-8") as handle:
        alt_go = handle.read()
    import re
    basen = {"baseConfig": [".config"], "baseData": [".local/share"], "baseCache": [".cache"],
             "baseEmacs": [".emacs.d", ".config/emacs"]}
    alte = [(b, o) for b, o in re.findall(r'\{base: (base\w+), old: "([^"]+)"', alt_go)]
    heim = baeume.neues_heim("alpe-test-umzug-altnamen-")
    heime.append(heim)
    baeume.baue_kde(heim)
    erwartet_alt = []
    for b, o in alte:
        for basis in basen.get(b, []):
            pfad = basis + "/" + o
            if not os.path.lexists(os.path.join(heim, pfad)):
                baeume.datei(heim, pfad, "alte Ausgabedatei (Testbaum)\n")
            erwartet_alt.append(pfad)
    code = ("import importlib.util, json\ns = importlib.util.spec_from_file_location('u', %r); "
            "u = importlib.util.module_from_spec(s); s.loader.exec_module(u)\n"
            "print(json.dumps([u.rel(p) for p in u.archiv_eintraege()]))\n" % UMZUG)
    env = baeume.umgebung(heim, "KDE", pfad_vorne=[fallen], extra={"ALPE_UMZUG_NUR_TEMP": "1"})
    ae = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, timeout=60, env=env,
                        stdin=subprocess.DEVNULL)
    try:
        im_archiv = set(json.loads(ae.stdout.strip().splitlines()[-1]))
    except (ValueError, IndexError):
        im_archiv = set()
    fehlen = [p for p in erwartet_alt if p not in im_archiv]
    check(len(alte) >= 20 and set(b for b, _o in alte) <= set(basen) and not fehlen,
          "C1: alle %d alten Ausgabenamen aus altnamen.go (an jedem Ort ihrer Basis) kommen ins Archiv" % len(alte), fehlen)

    # ==== F1.3a, Nachbesserung 1 ====================================================================================
    # M1: --nur-dateien mit --check oder --zurueck → Rückgabewert 2, nichts geändert
    heim, sich = baum("kde")
    st0 = baeume.stand(heim)
    k1, k2 = lauf(heim, "KDE", "--check", "--nur-dateien"), lauf(heim, "KDE", "--zurueck", "--nur-dateien")
    check(k1.returncode == 2 and k2.returncode == 2 and baeume.unterschiede(st0, baeume.stand(heim)) == [],
          "M1: --nur-dateien mit --check bzw. --zurueck: Rückgabewert 2, nichts geändert", k1.stdout + k2.stdout)
    # Verweise: Datei-Verweis als Verweis kopiert, Ordner-Verweis nur genannt; Rückweg nimmt den Verweis zurück
    r = lauf(heim, "KDE")
    ziel_v = os.path.join(heim, ".config/alpe/thema-verweis.css")
    check(r.returncode == 0 and os.path.islink(ziel_v) and os.readlink(ziel_v) == "/usr/share/beispiel-themen/hell.css"
          and not os.path.lexists(os.path.join(heim, ".config/alpe/themen"))
          and "Verweis auf einen Ordner, nicht kopiert: ~/.config/dms/themen" in r.stdout,
          "G2/G5: Datei-Verweis als Verweis kopiert, Ordner-Verweis nicht kopiert und genannt", r.stdout)
    zr = lauf(heim, "KDE", "--zurueck")
    check(zr.returncode == 0 and not os.path.lexists(ziel_v) and nach_rueckweg(st0, heim) == [],
          "G2: Rückweg nimmt auch den kopierten Verweis zurück", zr.stdout + str(nach_rueckweg(st0, heim)))

    # M2: Schritt 4 fertig, settings.json danach gelöscht → --nur-dateien übernimmt nichts; seit Nr. 153 (8) rc 0 mit
    # der Meldung «Umzug schon erfolgt» (vorher rc 1, F5 geparkt)
    heim, sich = baum("hyprland")
    lauf(heim, "Hyprland")
    os.remove(os.path.join(heim, ".config/alpe/settings.json"))
    st1 = baeume.stand(heim)
    nd = lauf(heim, "Hyprland", "--nur-dateien")
    check(nd.returncode == 0 and "Umzug schon erfolgt – Alpe startet mit Werkseinstellungen" in nd.stdout
          and "übernommen (" not in nd.stdout
          and not os.path.exists(os.path.join(heim, ".config/alpe/settings.json"))
          and baeume.unterschiede(st1, baeume.stand(heim)) == [],
          "M2: Schritt 4 fertig, settings.json gelöscht: --nur-dateien übernimmt nichts, meldet «Umzug schon erfolgt», "
          "Rückgabewert 0 (Nr. 153 (8))", nd.stdout)

    # M3: ein angefangener voller Schritt 4 – --nur-dateien kopiert nur die drei Dateien, der Status bleibt «begonnen»
    for n in range(1, 150):
        heim, sich = baum("kde")
        ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if "vor dem Anlegen von .changelog-1.0" in ab.stdout or ab.returncode == 0:
            break
    nd = lauf(heim, "KDE", "--nur-dateien")
    p = juengstes(heim)["schritte"].get("dateien", {})
    neu = sorted(e["ziel"] for e in p.get("dateien", []) if e.get("status") == "neu")
    check(ab.returncode == 99 and nd.returncode == 0 and p.get("status") == "begonnen"
          and neu == [".config/alpe/plugin_settings.json", ".config/alpe/settings.json", ".local/state/alpe/session.json"]
          and not os.path.exists(os.path.join(heim, ".config/alpe/firefox.css")),
          "M3: --nur-dateien setzt einen angefangenen vollen Schritt 4 nur für die drei Dateien fort, Status bleibt "
          "«begonnen»", ab.stdout + nd.stdout + str(neu))
    voll = lauf(heim, "KDE")
    check(voll.returncode == 0 and juengstes(heim)["schritte"]["dateien"]["status"] == "fertig"
          and gleich_kopiert(heim, ".config/dms/firefox.css", ".config/alpe/firefox.css"),
          "M3: der volle Umzug setzt danach fort und wird fertig", voll.stdout)

    # M5: eine Sicherung in der Zwischenablage wird nicht kopiert; ein Dateisystemfehler hält Schritt 4 an, ohne Traceback
    heim, sich = baum("kde")
    baeume.datei(heim, ".cache/dms/clipboard/verlauf.db.bak", b"alte Sicherung der Zwischenablage")
    st_bak = baeume.stand(heim, [".cache/dms/clipboard/verlauf.db.bak"])
    state_alpe = os.path.join(heim, ".local/state/alpe")
    os.chmod(state_alpe, 0o555)
    try:
        r1 = lauf(heim, "KDE")
    finally:
        os.chmod(state_alpe, 0o755)
    r2 = lauf(heim, "KDE")
    check(r1.returncode == 1 and "Traceback" not in r1.stderr and "Ursache beheben" in r1.stdout
          and r2.returncode == 0 and juengstes(heim)["schritte"]["dateien"]["status"] == "fertig"
          and not os.path.lexists(os.path.join(heim, ".cache/alpe/clipboard/verlauf.db.bak"))
          and baeume.unterschiede(st_bak, baeume.stand(heim, [".cache/dms/clipboard/verlauf.db.bak"])) == [],
          "M5: keine Rechte im Zielordner → Schritt 4 angehalten (Rückgabewert 1, Meldung, kein Traceback), danach "
          "fortgesetzt; die Sicherung verlauf.db.bak in der Zwischenablage nicht kopiert", r1.stdout + r1.stderr + r2.stdout)

    # Rückweg nach einem reinen --nur-dateien, auch mit Abbruch; danach eine neue Generation über --nur-dateien
    stellen = 0
    for n in range(1, 150):
        heim, sich = baum("hyprland")
        st0 = baeume.stand(heim)
        lauf(heim, "Hyprland", "--nur-dateien")
        ab = lauf(heim, "Hyprland", "--zurueck", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        stellen += 1
        fort = lauf(heim, "Hyprland", "--zurueck")
        check(ab.returncode == 99 and fort.returncode == 0 and nach_rueckweg(st0, heim) == [] and not dateien_reste(heim),
              "Rückweg nach --nur-dateien, Abbruch an Stelle %d: der nächste Rückweg setzt fort, Baum wie vorher" % n,
              ab.stdout + fort.stdout + str(nach_rueckweg(st0, heim)))
    else:
        check(False, "Rückweg nach --nur-dateien: die Abbruchschleife endete nicht")
    check(stellen >= 2 and nach_rueckweg(st0, heim) == [],
          "Rückweg nach --nur-dateien: %d Abbruchstellen, ohne Abbruch Baum wie vorher" % stellen)
    erste = baeume.stand(heim, [U + "/protokoll.json"])
    nd = lauf(heim, "Hyprland", "--nur-dateien")
    gens = gen_ordner(heim)
    check(nd.returncode == 0 and len(gens) == 1 and juengstes(heim)["schritte"]["dateien"]["status"] == "nur_dateien"
          and baeume.unterschiede(erste, baeume.stand(heim, [U + "/protokoll.json"])) == [],
          "--nur-dateien nach einem Rückweg legt eine neue Generation an, die erste bleibt unverändert", nd.stdout + str(gens))

    # G1: aus_archiv folgt bei einem Ordner-Eintrag keinem Verweis (Rechte einer Sicherung bleiben)
    heim, sich = baum("kde")
    eigenes = os.path.join(tmp, "eigenes-archiv-2.tar.gz")
    with tarfile.open(eigenes, "w:gz") as tar:
        info = tarfile.TarInfo(".config/verweis-ordner")
        info.type, info.mode = tarfile.DIRTYPE, 0o700
        tar.addfile(info)
    os.symlink(os.path.join(heim, ".config/alpe/design-sicherung"), os.path.join(heim, ".config/verweis-ordner"))
    st_sich = baeume.stand(heim, sich)
    code = ("import importlib.util, json\ns = importlib.util.spec_from_file_location('u', %r); "
            "u = importlib.util.module_from_spec(s); s.loader.exec_module(u)\n"
            "print(json.dumps(u.aus_archiv(%r, ['.config/verweis-ordner'])))\n" % (UMZUG, eigenes))
    env = baeume.umgebung(heim, "KDE", pfad_vorne=[fallen], extra={"ALPE_UMZUG_NUR_TEMP": "1"})
    ar = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, timeout=60, env=env,
                        stdin=subprocess.DEVNULL)
    check(ar.stdout.strip().endswith('[[], [".config/verweis-ordner"]]')
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
          "G1: Ordner-Eintrag über einem Verweis in eine Sicherung übersprungen, Rechte der Sicherung unverändert",
          ar.stdout + ar.stderr)

    # G2: aus_archiv – Abbruch an jeder Stelle, danach geht es; eine beim Packen verschwundene Datei wird genannt
    stellen = 0
    for n in range(1, 50):
        heim, sich = baum("kde")
        lauf(heim, "KDE")
        archiv = os.path.join(heim, U, "sicherung.tar.gz")
        namen = [".config/dms/firefox.css", ".config/kitty/kitty.conf"]
        for nm in namen:
            os.remove(os.path.join(heim, nm))
        code = ("import importlib.util, json\ns = importlib.util.spec_from_file_location('u', %r); "
                "u = importlib.util.module_from_spec(s); s.loader.exec_module(u)\n"
                "print(json.dumps(u.aus_archiv(%r, %r)))\n" % (UMZUG, archiv, namen))
        env_a = baeume.umgebung(heim, "KDE", pfad_vorne=[fallen], extra={"ALPE_UMZUG_NUR_TEMP": "1", "ALPE_UMZUG_ABBRUCH": str(n)})
        ab = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, timeout=60, env=env_a,
                            stdin=subprocess.DEVNULL)
        if ab.returncode == 0:
            break
        stellen += 1
        env_b = baeume.umgebung(heim, "KDE", pfad_vorne=[fallen], extra={"ALPE_UMZUG_NUR_TEMP": "1"})
        fort = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, timeout=60, env=env_b,
                              stdin=subprocess.DEVNULL)
        reste = [x for nm in namen for x in os.listdir(os.path.dirname(os.path.join(heim, nm))) if x.endswith(".neu")]
        check(ab.returncode == 99 and fort.returncode == 0 and all(os.path.isfile(os.path.join(heim, nm)) for nm in namen)
              and not reste, "G2: aus_archiv, Abbruch an Stelle %d: der nächste Aufruf spielt zurück, keine Temp-Reste" % n,
              ab.stdout + fort.stdout + fort.stderr + str(reste))
    else:
        check(False, "G2: aus_archiv – Abbruchschleife endete nicht")
    check(stellen >= 4, "G2: Abbruchstellen in aus_archiv erzwungen: %d" % stellen)
    heim, sich = baum("kde")
    code = ("import importlib.util, json, os\ns = importlib.util.spec_from_file_location('u', %r); "
            "u = importlib.util.module_from_spec(s); s.loader.exec_module(u)\n"
            "echt = u.archiv_eintraege\nu.archiv_eintraege = lambda: echt() + [os.path.join(u.HOME, '.config/dms/weg.json')]\n"
            "os.makedirs(u.UMZUG, exist_ok=True)\nprint(json.dumps(u.archiv_packen(os.path.join(u.UMZUG, 'probe.tar.gz'))))\n"
            % UMZUG)
    env = baeume.umgebung(heim, "KDE", pfad_vorne=[fallen], extra={"ALPE_UMZUG_NUR_TEMP": "1"})
    vp = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, timeout=60, env=env,
                        stdin=subprocess.DEVNULL)
    try:
        n_ein, weg = json.loads(vp.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        n_ein, weg = 0, []
    check(weg == [".config/dms/weg.json"] and n_ein > 50, "C3/G2: eine beim Packen verschwundene Datei wird übersprungen "
          "und genannt, das Archiv entsteht trotzdem", vp.stdout + vp.stderr)

    # G6: Probelauf nach einem Abbruch in Schritt 4 zählt die schon kopierten Dateien nicht als Kollision
    for n in range(1, 150):
        heim, sich = baum("hyprland")
        ab = lauf(heim, "Hyprland", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if "vor dem Anlegen von settings.json" in ab.stdout or ab.returncode == 0:
            break
    pr = lauf(heim, "Hyprland", "--check")
    check(ab.returncode == 99 and pr.returncode == 0 and "gibt es dort schon" not in pr.stdout,
          "G6: Probelauf nach einem Abbruch in Schritt 4 meldet keine Kollision für die schon kopierten Dateien", pr.stdout)

    # ==== F1.3b: Plugins (Plan 7.2 Schritt 4, Nr. 32, 69; N3 zu F1.1) ================================================
    PB = ".config/alpe/plugins.beiseite"
    for art, desktop in (("kde", "KDE"), ("hyprland", "Hyprland")):
        heim, sich = baum(art)
        st0 = baeume.stand(heim)
        st_dms = baeume.stand(heim, [".config/dms/plugins"])
        kopien = ("alpeSport", "radar-alt")                    # zwei Nutzerkopien, eine unter fremdem Ordnernamen
        st_kopie = {n: baeume.stand(heim, [".config/alpe/plugins/" + n]) for n in kopien}
        fremde = [".config/alpe/plugins/" + n for n in ("notizFremd", "halbFremd", "listeFremd", "knopfFremd")]
        st_fremd = baeume.stand(heim, fremde)
        st_alt_b = baeume.stand(heim, [PB + "/20261021-091500"])
        pr = lauf(heim, desktop, "--check")
        # F1.13 e): je ID einmal, sortiert nach ID; ein abweichender Ordnername steht dabei
        check(pr.returncode == 0 and "plugins.beiseite/<Zeit>/: alpeRadar (Ordner radar-alt), alpeSport" in pr.stdout
              and "wetterFremd" in pr.stdout and "halbFremd" in pr.stdout
              and "~/.config/dms/plugins bleiben liegen" in pr.stdout and "alpeSport" in pr.stdout,
              "%s: Probelauf nennt die eigenen Plugin-Kopien (auch unter fremdem Ordnernamen, an der ID erkannt – C-a), "
              "die liegenbleibenden unter ~/.config/dms/plugins und die Plugins, die unter 1.1 nicht laden" % art, pr.stdout)
        r = lauf(heim, desktop)
        d4 = juengstes(heim)["schritte"].get("dateien", {})
        plan = d4.get("plugins_beiseite", {})

        def gleich_ohne_inode(vorher, nachher, inode_gleich):
            a = [vorher[k] for k in sorted(vorher)]
            b = [nachher[k] for k in sorted(nachher)]
            return len(a) == len(b) and all(x[:2] + x[3:] == y[:2] + y[3:] and (x[2] == y[2]) == inode_gleich
                                            for x, y in zip(a, b))
        verschoben = {n: baeume.stand(heim, [PB + "/%s/%s" % (plan.get("zeit", "?"), n)]) for n in kopien}
        check(r.returncode == 0 and plan.get("status") == "beiseite" and plan.get("ids") == ["alpeSport", "alpeRadar"]
              and plan.get("ordner") == list(kopien)
              and not any(os.path.lexists(os.path.join(heim, ".config/alpe/plugins", n)) for n in kopien)
              and all(gleich_ohne_inode(st_kopie[n], verschoben[n], True) for n in kopien),
              "%s: beide Nutzerkopien mitgelieferter Plugins (alpeSport, radar-alt mit ID alpeRadar) gehen nach "
              "plugins.beiseite/<Zeit>/ (verschoben: gleicher Inhalt, gleiche Inodes und Zeiten)" % art, r.stdout + str(plan))
        check(d4.get("plugins_dms_liegen") == [{"id": "alpeMeteoSwiss", "ordner": "alpeMeteoSwiss"},
                                              {"id": "alpeRadar", "ordner": "alpeRadar"},
                                              {"id": "alpeSport", "ordner": "alpeSport"},
                                              {"id": "claudeCodeUsage", "ordner": "claudeCodeUsage"},
                                              {"id": "alpeSport", "ordner": "sport-kopie"}],
              "%s: Nr. 153 (7) – die Kopien mitgelieferter Plugins unter ~/.config/dms/plugins bleiben, ihre IDs und "
              "Ordner stehen im Protokoll (auch sport-kopie, an der ID erkannt)" % art, d4.get("plugins_dms_liegen"))
        check(baeume.unterschiede(st_dms, baeume.stand(heim, [".config/dms/plugins"])) == []
              and baeume.unterschiede(st_fremd, baeume.stand(heim, fremde)) == []
              and baeume.unterschiede(st_alt_b, baeume.stand(heim, [PB + "/20261021-091500"])) == []
              and not any(os.path.lexists(os.path.join(heim, ".config/alpe/plugins", n))
                          for n in ("alpeRadar", "alpeMeteoSwiss", "claudeCodeUsage", "wetterFremd", "sport-kopie")),
              "%s: ~/.config/dms/plugins unberührt, fremde und angepasste Plugins bleiben, der bestehende Unterordner "
              "von plugins.beiseite bytegleich, nichts aus ~/.config/dms/plugins kopiert" % art)
        meld = d4.get("plugin_meldungen", [])
        check(any(m.startswith("wetterFremd") and "eingeschaltet" in m and "nicht ohne Anpassung" in m for m in meld)
              and any(m.startswith("halbFremd") and "alte Namen" in m for m in meld)
              and any(m.startswith("listeFremd") and "alte Namen" in m for m in meld)
              and any(m.startswith("knopfFremd") and "alte Namen" in m for m in meld)
              and not any(m.startswith(("notizFremd", "alpe", "claude", "sport-kopie")) for m in meld)
              and not any("plugins-anpassen.md" in m for m in meld)
              and r.stdout.count("Anleitung zum Anpassen fremder Plugins: ") == 1
              and "Anleitung zum Anpassen fremder Plugins: %s (im Repository) – im Netz: "
                  "https://github.com/alpe-shell/alpe/blob/v%s/docs/plugins-anpassen.md" % (
                      os.path.join(REPO, "docs", "plugins-anpassen.md"), BRAND_FASSUNG) in r.stdout
              and "Plugin wetterFremd" in r.stdout,
              "%s: Meldungen – fremdes Plugin ohne Fassung für 1.1 (eingeschaltet), angepasste Fassungen mit alten "
              "Namen (qs.DCommon; «requires» mit \"dms\" in der Array-Form; D*-Typ ohne Import – C-b); die Anleitung "
              "einmal je Lauf mit dem lokalen Pfad und der Adresse auf den Tag der Fassung (Nr. 154 (3)); keine "
              "Meldung für sauber angepasste (auch mit DropArea) und für mitgelieferte" % art, r.stdout[-2000:])
        st_neu_b = baeume.stand(heim, [PB + "/" + plan.get("zeit", "?")])
        zr = lauf(heim, desktop, "--zurueck")
        zurueck = {n: baeume.stand(heim, [".config/alpe/plugins/" + n]) for n in kopien}
        check(zr.returncode == 0 and all(gleich_ohne_inode(st_kopie[n], zurueck[n], False) for n in kopien)
              and baeume.unterschiede(st_neu_b, baeume.stand(heim, [PB + "/" + plan.get("zeit", "?")])) == []
              and nach_rueckweg(st0, heim) == [],
              "%s: Rückweg kopiert beide Plugins zurück (Inhalt, Rechte, Zeiten; neue Inodes), plugins.beiseite/<Zeit>/ "
              "bleibt bytegleich, die Zeit von ~/.config/alpe/plugins ist wieder die alte; sonst wie vorher" % art,
              zr.stdout + str(nach_rueckweg(st0, heim)))

    # --nur-dateien legt die eigene Plugin-Kopie ebenfalls beiseite (Nr. 152 (8): «und die Plugins»)
    heim, sich = baum("kde")
    nd = lauf(heim, "KDE", "--nur-dateien")
    plan = juengstes(heim)["schritte"].get("dateien", {}).get("plugins_beiseite", {})
    check(nd.returncode == 0 and plan.get("status") == "beiseite"
          and not os.path.lexists(os.path.join(heim, ".config/alpe/plugins/alpeSport")),
          "--nur-dateien legt die Nutzerkopie des mitgelieferten Plugins beiseite", nd.stdout + str(plan))

    # Abbruch beim Beiseitelegen, dann Rückweg: das Plugin kommt aus dem Aufbau-Ordner zurück, der Aufbau-Ordner geht
    for n in range(1, 150):
        heim, sich = baum("hyprland")
        st0 = baeume.stand(heim)
        ab = lauf(heim, "Hyprland", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if "nach dem Beiseitelegen von alpeSport" in ab.stdout or ab.returncode == 0:
            break
    aufbau = [x for x in os.listdir(os.path.join(heim, PB)) if x.endswith(".neu")]
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(ab.returncode == 99 and len(aufbau) == 1 and zr.returncode == 0
          and os.path.isdir(os.path.join(heim, ".config/alpe/plugins/alpeSport"))
          and not [x for x in os.listdir(os.path.join(heim, PB)) if x.endswith(".neu")]
          and nach_rueckweg(st0, heim) == [],
          "Abbruch mitten im Beiseitelegen, dann Rückweg: Plugin zurück, Aufbau-Ordner weg, Baum wie vorher",
          ab.stdout + zr.stdout + str(aufbau) + str(nach_rueckweg(st0, heim)))

    # ==== 0.2 des Nachtlaufs vom 05.12.2026: Auflagen C-c, C-f zu F1.3b, Entscheide Nr. 153 (5), (6), (8), (9) ======
    def werkzeug_code(heim, code):
        """Ein Stück Python mit dem Werkzeug als Modul «u» im Temp-HOME HEIM (Fallen vorne im PATH)."""
        baeume.heim_pruefen(heim)
        voll = ("import importlib.util, json, os\ns = importlib.util.spec_from_file_location('u', %r); "
                "u = importlib.util.module_from_spec(s); s.loader.exec_module(u)\n" % UMZUG) + code
        env = baeume.umgebung(heim, "KDE", pfad_vorne=[fallen], extra={"ALPE_UMZUG_NUR_TEMP": "1"})
        return subprocess.run([sys.executable, "-I", "-c", voll], capture_output=True, text=True, timeout=60, env=env,
                              stdin=subprocess.DEVNULL)

    def werkzeug_umzug(heim, desktop, code):
        """Wie werkzeug_code, aber mit der Umgebung eines Laufs (lauf(): Attrappen, Paketwurzel, Desktop) – für Abläufe
        wie u.umziehen() oder u.zuruecknehmen() mit einer gezielt gestörten Funktion."""
        baeume.heim_pruefen(heim)
        voll = ("import importlib.util, json, os\ns = importlib.util.spec_from_file_location('u', %r); "
                "u = importlib.util.module_from_spec(s); s.loader.exec_module(u)\n" % UMZUG) + code
        zusatz = dict(attrappen)
        zusatz.update({"ALPE_UMZUG_NUR_TEMP": "1", "ALPE_UMZUG_WURZEL": wurzel,
                       "XDG_DATA_DIRS": os.path.join(wurzel, "usr", "share"),
                       "ATTRAPPE_KREADCONFIG6_AUSGABE": "org.alpe.desktop"})
        env = baeume.umgebung(heim, desktop, pfad_vorne=[fallen], extra=zusatz)
        return subprocess.run([sys.executable, "-I", "-c", voll], capture_output=True, text=True, timeout=120, env=env,
                              stdin=subprocess.DEVNULL, cwd=heim)

    # C-c: der Aufbau-Ordner unter plugins.beiseite/ nur über beiseite_aufbau, exklusiv
    heim, sich = baum("kde")
    st_b = baeume.stand(heim, [PB + "/20261021-091500"])
    cc = werkzeug_code(heim, "a = u.beiseite_aufbau('.20261130-120000.42.neu', False)\nprint('angelegt', a)\n"
                             "try:\n    u.beiseite_aufbau('.20261130-120000.42.neu', False)\n    print('ZWEITES MAL')\n"
                             "except FileExistsError:\n    print('exklusiv')\n"
                             "print('fortsetzen', u.beiseite_aufbau('.20261130-120000.42.neu', True) == a)\n"
                             "for falsch in ('20261021-091500', '../x.1.neu', '.x.neu'):\n"
                             "    try:\n        u.beiseite_aufbau(falsch, True)\n        print('NICHT ABGELEHNT', falsch)\n"
                             "    except ValueError:\n        pass\n")
    check(cc.returncode == 0 and "exklusiv" in cc.stdout and "fortsetzen True" in cc.stdout
          and "ZWEITES" not in cc.stdout and "NICHT ABGELEHNT" not in cc.stdout
          and baeume.unterschiede(st_b, baeume.stand(heim, [PB + "/20261021-091500"])) == [],
          "C-c: beiseite_aufbau legt den Aufbau-Ordner exklusiv an (ein zweites Mal: FileExistsError), nimmt einen "
          "vorhandenen nur zum Fortsetzen, lehnt fremde Namen ab; der bestehende Unterordner bleibt bytegleich",
          cc.stdout + cc.stderr)

    # C-f: Rückweg, wenn ~/.config/alpe/plugins inzwischen fehlt, und wenn ein Plugin dort inzwischen wieder liegt
    heim, sich = baum("kde")
    lauf(heim, "KDE")
    shutil.rmtree(os.path.join(heim, ".config/alpe/plugins"))
    zr = lauf(heim, "KDE", "--zurueck")
    check(zr.returncode == 0 and os.path.isfile(os.path.join(heim, ".config/alpe/plugins/alpeSport/plugin.json"))
          and os.path.isfile(os.path.join(heim, ".config/alpe/plugins/radar-alt/plugin.json"))
          # Durchsicht des Maintainers (Nr. 155): der Rückweg nennt ein Plugin wie der Hinweg mit ID und Ordner
          and re.search(r"Plugin alpeRadar: Kopie ~/\.config/alpe/plugins\.beiseite/[^ ]+/radar-alt zurückkopiert nach "
                        r"~/\.config/alpe/plugins/radar-alt", zr.stdout) is not None,
          "C-f: Rückweg ohne ~/.config/alpe/plugins legt den Ordner an und kopiert beide Plugins zurück; die Meldung nennt "
          "ID und Ordner wie der Hinweg (alpeRadar, radar-alt)", zr.stdout + zr.stderr)
    heim, sich = baum("hyprland")
    lauf(heim, "Hyprland")
    baeume.datei(heim, ".config/alpe/plugins/alpeSport/plugin.json", '{"id": "alpeSport", "von": "1.1"}\n')
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(zr.returncode == 0 and "Plugin alpeSport: Kopie ~/.config/alpe/plugins.beiseite/" in zr.stdout
          and "/alpeSport nicht zurückkopiert – ~/.config/alpe/plugins/alpeSport gibt es inzwischen (bleibt)" in zr.stdout
          and '"von": "1.1"' in open(os.path.join(heim, ".config/alpe/plugins/alpeSport/plugin.json"), encoding="utf-8").read()
          and os.path.isdir(os.path.join(heim, ".config/alpe/plugins/radar-alt")),
          "C-f: Rückweg nennt ein übersprungenes Plugin (es gibt es inzwischen), lässt es stehen, kopiert das andere zurück",
          zr.stdout)

    # Nr. 153 (6): Rechte – Archiv, Protokoll und Sperre 0600, eigene Ordner 0700, auch mit Umask 000
    heim, sich = baum("kde", mit_umzug_ordner=False)
    r = lauf(heim, "KDE", umask=0)
    lauf(heim, "KDE", "--zurueck", umask=0)
    r2 = lauf(heim, "KDE", umask=0)
    gens = gen_ordner(heim)

    def modus(rel_pfad):
        try:
            return oct(os.stat(os.path.join(heim, rel_pfad)).st_mode & 0o777)
        except OSError:
            return None
    rechte = {p: modus(p) for p in (U, U + "/protokoll.json", U + "/sicherung.tar.gz", U + "/sperre")}
    if gens:
        rechte.update({p: modus(p) for p in (U + "/" + gens[-1], U + "/%s/protokoll.json" % gens[-1],
                                             U + "/%s/sicherung.tar.gz" % gens[-1])})
    check(r.returncode == 0 and r2.returncode == 0 and len(gens) == 1 and rechte[U] == "0o700"
          and all(v == ("0o700" if not k.endswith((".json", ".gz", "sperre")) else "0o600") for k, v in rechte.items()),
          "Nr. 153 (6): mit Umask 000 – umzug-1.1 und die zweite Generation 0700, Protokolle, Archive und Sperre 0600",
          rechte)

    # Nr. 153 (5), Dateien: Verweis auf eine Datei → Inhalt des Ziels zusätzlich unter eigenem Präfix ins Archiv, ausser
    # das Ziel liegt in einer Sicherung
    heim, sich = baum("kde")
    baeume.datei(heim, "dotfiles/farben.json", '{"akzent": "blau"}\n')
    baeume.verweis(heim, ".config/dms/verweis-farben.json", "../../dotfiles/farben.json")
    baeume.verweis(heim, ".config/dms/verweis-sicherung.json", "settings.json.bak")
    st_sich = baeume.stand(heim, sich)
    r = lauf(heim, "KDE")
    with tarfile.open(os.path.join(heim, U, "sicherung.tar.gz"), "r:gz") as tar:
        namen = {m.name: m for m in tar.getmembers()}
        farbe = (tar.extractfile(namen[".alpe-umzug-verweisziele/.config/dms/verweis-farben.json"]).read()
                 if ".alpe-umzug-verweisziele/.config/dms/verweis-farben.json" in namen else b"")
    check(r.returncode == 0 and namen.get(".config/dms/verweis-farben.json") is not None
          and namen[".config/dms/verweis-farben.json"].issym() and farbe == b'{"akzent": "blau"}\n'
          and ".alpe-umzug-verweisziele/.config/dms/verweis-sicherung.json" not in namen
          and not any(n.startswith(".alpe-umzug-verweisziele/") and "thema-verweis" in n for n in namen)
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
          "Nr. 153 (5): Verweis auf eine Datei – im Archiv der Verweis und der Inhalt des Ziels unter "
          ".alpe-umzug-verweisziele/; kein Inhalt für ein Ziel in einer Sicherung oder ein fehlendes Ziel",
          sorted(n for n in namen if n.startswith(".alpe-umzug")))

    # Nr. 153 (5), Ordner: ~/.local/state/alpe ist ein Verweis → Schritt 1 nennt ihn, Schritt 4 hält mit «wartet»,
    # nichts wird hindurch geschrieben; nach dem Auflösen setzt «alpe umzug» fort
    heim, sich = baum("hyprland")
    os.rename(os.path.join(heim, ".local/state/alpe"), os.path.join(heim, "dotfiles-zustand"))
    baeume.verweis(heim, ".local/state/alpe", "../../dotfiles-zustand")
    st_ziel = baeume.stand(heim, ["dotfiles-zustand"])
    pr = lauf(heim, "Hyprland", "--check")
    r = lauf(heim, "Hyprland")
    d4 = juengstes(heim)["schritte"].get("dateien", {})
    pr2 = lauf(heim, "Hyprland", "--check")
    check(pr.returncode == 0 and "Ordner als Verweis: ~/.local/state/alpe" in pr.stdout and "hält an" in pr.stdout
          and r.returncode == 4 and d4.get("status") == "wartet" and d4.get("wartet_auf") == "Verweis"
          and "~/.local/state/alpe ist ein Verweis" in r.stdout and "Verweis auflösen" in r.stdout
          and not d4.get("dateien") and baeume.unterschiede(st_ziel, baeume.stand(heim, ["dotfiles-zustand"])) == []
          and "wartet auf das Auflösen eines Ordner-Verweises" in pr2.stdout,
          "Nr. 153 (5): Ordner-Verweis auf dem Weg von Schritt 4 – Schritt 1 nennt ihn, Schritt 4 hält mit «wartet» "
          "(Ordner und Ausweg in der Meldung), nichts hindurch geschrieben, Probelauf zeigt den Status",
          pr.stdout + r.stdout + pr2.stdout)
    nd = lauf(heim, "Hyprland", "--nur-dateien")
    check(nd.returncode == 1 and "ist ein Verweis" in nd.stdout
          and baeume.unterschiede(st_ziel, baeume.stand(heim, ["dotfiles-zustand"])) == [],
          "Nr. 153 (5): --nur-dateien hält ebenso an (rc 1), nichts hindurch geschrieben", nd.stdout)
    os.remove(os.path.join(heim, ".local/state/alpe"))
    os.rename(os.path.join(heim, "dotfiles-zustand"), os.path.join(heim, ".local/state/alpe"))
    r = lauf(heim, "Hyprland")
    check(r.returncode == 0 and juengstes(heim)["schritte"]["dateien"]["status"] == "fertig"
          and os.path.isfile(os.path.join(heim, ".local/state/alpe/session.json")),
          "Nr. 153 (5): nach dem Auflösen des Verweises setzt «alpe umzug» fort, Schritt 4 fertig", r.stdout)

    # Nr. 153 (5): umzug-1.1 selbst hinter einem Ordner-Verweis (~/.config/alpe) → nichts geschrieben, rc 4
    heim, sich = baum("kde")
    os.rename(os.path.join(heim, ".config/alpe"), os.path.join(heim, "dotfiles-alpe"))
    baeume.verweis(heim, ".config/alpe", "../dotfiles-alpe")
    st_ganz = baeume.stand(heim)
    pr = lauf(heim, "KDE", "--check")
    r = lauf(heim, "KDE")
    nd = lauf(heim, "KDE", "--nur-dateien")
    check(pr.returncode == 0 and "hielte sofort an" in pr.stdout
          and r.returncode == 4 and "nichts geschrieben" in r.stdout and "~/.config/alpe ist ein Verweis" in r.stdout
          and nd.returncode == 1 and "Verweis auflösen" in nd.stdout and baeume.unterschiede(st_ganz, baeume.stand(heim)) == [],
          "Nr. 153 (5): liegt umzug-1.1 hinter einem Ordner-Verweis, zeigt der Probelauf den Halt, und weder der Umzug "
          "(rc 4) noch --nur-dateien (rc 1, Ordner und Ausweg in der Meldung) schreiben etwas – der ganze Baum bleibt "
          "gleich (sha256, Inode, mtime, auch im Ziel des Verweises)", pr.stdout + r.stdout + nd.stdout)
    # Nr. 154 (1): Basisordner (~/.config, ~/.local/state …) als Verweis zählen nicht – Schritt 1 nennt sie, nichts hält
    # an; Hin- und Rückweg laufen durch (bis zum Entscheid hielt ~/.config als Verweis den ganzen Umzug an)
    for basis, art in ((".config", "kde"), (".local/state", "hyprland")):
        heim, sich = baum(art)
        ziel = "dotfiles-" + basis.replace("/", "-").lstrip(".")
        os.rename(os.path.join(heim, basis), os.path.join(heim, ziel))
        baeume.verweis(heim, basis, os.path.join("../" * basis.count("/"), ziel))
        desktop = "KDE" if art == "kde" else "Hyprland"
        pr = lauf(heim, desktop, "--check")
        r = lauf(heim, desktop)
        zr = lauf(heim, desktop, "--zurueck")
        check(pr.returncode == 0 and "Basisordner als Verweis: ~/%s" % basis in pr.stdout and "hält an" not in pr.stdout
              and "hielte sofort an" not in pr.stdout and r.returncode == 0 and zr.returncode == 0
              and all(s.get("status") == "zurueckgenommen" for s in juengstes(heim)["schritte"].values())
              and os.path.islink(os.path.join(heim, basis)),
              "Nr. 154 (1): ~/%s als Verweis ist ein Basisordner – Schritt 1 nennt ihn, nichts hält an, Hin- und Rückweg "
              "laufen durch (rc 0), der Verweis bleibt" % basis, pr.stdout[-1500:] + r.stdout[-800:] + zr.stdout[-800:])

    # Prüfer zu 0.1, Frage 2: Halt nur, wenn wirklich geschrieben werden müsste – nach einem Umzug ist ~/.config/alpe
    # ein Verweis geworden: mit settings.json startet Alpe; ohne (Fall Nr. 153 (8)) ebenfalls; der Rückweg hält an
    heim, sich = baum("hyprland")
    lauf(heim, "Hyprland")
    os.rename(os.path.join(heim, ".config/alpe"), os.path.join(heim, "dotfiles-alpe"))
    baeume.verweis(heim, ".config/alpe", "../dotfiles-alpe")
    st_ganz = baeume.stand(heim)
    nd1 = lauf(heim, "Hyprland", "--nur-dateien")
    zr = lauf(heim, "Hyprland", "--zurueck")
    zc = lauf(heim, "Hyprland", "--zurueck", "--check")
    gleich1 = baeume.unterschiede(st_ganz, baeume.stand(heim)) == []
    if os.path.exists(os.path.join(heim, "dotfiles-alpe/settings.json")):      # robust für Gegenproben
        os.remove(os.path.join(heim, "dotfiles-alpe/settings.json"))
    st_ganz = baeume.stand(heim)
    nd2 = lauf(heim, "Hyprland", "--nur-dateien")
    check(nd1.returncode == 0 and zr.returncode == 4 and "Rückweg angehalten, nichts geschrieben" in zr.stdout
          and zc.returncode == 0 and "hielte an" in zc.stdout and gleich1
          and nd2.returncode == 0 and "Umzug schon erfolgt" in nd2.stdout
          and baeume.unterschiede(st_ganz, baeume.stand(heim)) == [],
          "Prüfer zu 0.1, Frage 2: ~/.config/alpe nach dem Umzug ein Verweis – --nur-dateien mit settings.json rc 0, "
          "ohne (Nr. 153 (8)) rc 0 «Umzug schon erfolgt»; der Rückweg hält an (rc 4), der Probelauf zeigt es; nichts "
          "geschrieben", nd1.stdout + zr.stdout + zc.stdout + nd2.stdout)

    # K1 zu 0.2: auch der Rückweg schreibt nie durch einen Ordner-Verweis – ~/.local/state/alpe bzw.
    # ~/.config/alpe/plugins ist nach dem Umzug ein Verweis geworden: Probelauf zeigt den Halt, Rückweg rc 4, nichts geändert
    for verweis_rel in (".local/state/alpe", ".config/alpe/plugins"):
        heim, sich = baum("kde")
        lauf(heim, "KDE")
        ziel_rel = "dotfiles-k1"
        os.rename(os.path.join(heim, verweis_rel), os.path.join(heim, ziel_rel))
        baeume.verweis(heim, verweis_rel, os.path.join(heim, ziel_rel))
        st_ganz = baeume.stand(heim)
        zc = lauf(heim, "KDE", "--zurueck", "--check")
        zr = lauf(heim, "KDE", "--zurueck")
        check(zc.returncode == 0 and "hielte an" in zc.stdout and "~/%s ist ein Verweis" % verweis_rel in zc.stdout
              and zr.returncode == 4 and "Rückweg angehalten, nichts geschrieben" in zr.stdout
              and juengstes(heim).get("status") != "zurueckgenommen"
              and baeume.unterschiede(st_ganz, baeume.stand(heim)) == [],
              "K1: ~/%s nach dem Umzug ein Ordner-Verweis – der Probelauf des Rückwegs zeigt den Halt, der Rückweg endet mit "
              "4 und ändert nichts (auch nicht im Ziel des Verweises)" % verweis_rel, zc.stdout + zr.stdout)
    # Befund 4 zu 0.2: ein Ordner-Verweis ohne Ziel zählt ebenso (Status «wartet», nicht «fehler»)
    heim, sich = baum("hyprland")
    shutil.rmtree(os.path.join(heim, ".local/state/alpe"))
    baeume.verweis(heim, ".local/state/alpe", "../gibt-es-nicht")
    r = lauf(heim, "Hyprland")
    d4 = juengstes(heim)["schritte"].get("dateien", {})
    check(r.returncode == 4 and d4.get("status") == "wartet" and d4.get("wartet_auf") == "Verweis"
          and os.path.islink(os.path.join(heim, ".local/state/alpe")) and not os.path.exists(os.path.join(heim, "gibt-es-nicht")),
          "Befund 4 zu 0.2: ~/.local/state/alpe als Verweis ohne Ziel – Schritt 4 wartet, nichts angelegt", r.stdout)

    # K3 zu 0.2: beim ersten Lauf (Plan nicht aus dem Protokoll) legt plugins_beiseite den Aufbau-Ordner exklusiv an –
    # liegt einer mit demselben Namen schon da, wird er nicht benutzt (FileExistsError), nichts verschoben
    heim, sich = baum("kde")
    aufbau_rel = PB + "/.20261130-120000.4242.neu"
    os.makedirs(os.path.join(heim, aufbau_rel))
    k3 = werkzeug_code(heim, "u.time.strftime = lambda f: '20261130-120000'\nos.getpid = lambda: 4242\n"
                             "u.eigener_ordner(u.UMZUG)\n"
                             "try:\n    u.plugins_beiseite({'protokoll': {'schritte': {}}, 'ordner': u.UMZUG}, {})\n"
                             "    print('BENUTZT')\nexcept FileExistsError:\n    print('exklusiv')\n")
    check(k3.returncode == 0 and "exklusiv" in k3.stdout and "BENUTZT" not in k3.stdout
          and os.listdir(os.path.join(heim, aufbau_rel)) == []
          and os.path.isdir(os.path.join(heim, ".config/alpe/plugins/alpeSport")),
          "K3: erster Lauf mit schon vorhandenem Aufbau-Ordner – exklusiv abgelehnt, nichts hineingelegt", k3.stdout + k3.stderr)

    # ==== F1.4: WirePlumber (Plan 7.2 Schritt 4, 7.7; 0.8 Nr. 73) ====================================================
    WA, WN = WP + "/51-dms-audio-aliases.conf", WP + "/51-alpe-audio-aliases.conf"
    INHALT_NEU = "-- von 1.1 vor dem Umzug (Testbaum)\n"
    _lies_streng = lies

    def lies(heim, rel):                     # noqa: F811 – robust für Gegenproben: fehlt die Datei, None statt Absturz
        return _lies_streng(heim, rel) if os.path.exists(os.path.join(heim, rel)) else None

    def wp_baum(fall, art="kde"):
        heim, sich = baum(art)
        if fall == "nur_neu":
            os.rename(os.path.join(heim, WA), os.path.join(heim, WN))
        elif fall == "beide":
            baeume.datei(heim, WN, INHALT_NEU)
        elif fall == "keine":
            os.remove(os.path.join(heim, WA))
        return heim, sich

    def wp_da(heim):
        return [n for n in (WA, WN) if os.path.lexists(os.path.join(heim, n))]

    probe_text = {"nur_alt": "51-dms-audio-aliases.conf → 51-alpe-audio-aliases.conf", "nur_neu": "schon unter dem neuen Namen",
                  "beide": "liegen beide da", "keine": None}
    for fall in ("nur_alt", "nur_neu", "beide", "keine"):
        heim, sich = wp_baum(fall)
        alt_inhalt = lies(heim, WA) if os.path.exists(os.path.join(heim, WA)) else None
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        pr = lauf(heim, "KDE", "--check")
        gleich_probe = baeume.unterschiede(st0, baeume.stand(heim)) == []
        r = lauf(heim, "KDE")
        d4 = juengstes(heim)["schritte"].get("dateien", {})
        wp = d4.get("wireplumber") or {}
        nachher = wp_da(heim)
        st1 = baeume.stand(heim)
        r2 = lauf(heim, "KDE")
        zweiter = [u for u in baeume.unterschiede(ohne_eigene(st1), ohne_eigene(baeume.stand(heim)))]
        erwartet = {"nur_alt": [WN], "nur_neu": [WN], "beide": [WN], "keine": []}[fall]
        inhalt_ok = {"nur_alt": lambda: lies(heim, WN) == alt_inhalt, "nur_neu": lambda: True,
                     "beide": lambda: lies(heim, WN) == INHALT_NEU, "keine": lambda: True}[fall]()
        check(pr.returncode == 0 and gleich_probe and (probe_text[fall] in pr.stdout if probe_text[fall]
                                                       else "WirePlumber" not in pr.stdout)
              and r.returncode == 0 and wp.get("fall") == fall and wp.get("status") == "fertig" and nachher == erwartet
              and inhalt_ok and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == []
              and r2.returncode == 0 and zweiter == [],
              "F1.4, Fall «%s»: Probelauf nennt es und ändert nichts; danach höchstens eine Datei (%s), Inhalt unverändert; "
              "Sicherungen bytegleich; ein zweiter Lauf ändert nichts" % (fall, nachher), pr.stdout + r.stdout + str(zweiter))
        if fall == "beide":
            with tarfile.open(os.path.join(heim, U, "sicherung.tar.gz"), "r:gz") as tar:
                im_archiv = tar.extractfile(WA).read().decode() == alt_inhalt
            check(im_archiv and wp.get("sicherung") == "archiv",
                  "F1.4, Fall «beide»: die alte Datei liegt mit gleichem Inhalt im Archiv, bevor sie entfernt wird", wp)
        zr = lauf(heim, "KDE", "--zurueck")
        rest = nach_rueckweg(st0, heim)
        zurueck_ok = {"nur_alt": lambda: wp_da(heim) == [WA] and lies(heim, WA) == alt_inhalt,
                      "nur_neu": lambda: wp_da(heim) == [WN],
                      "beide": lambda: wp_da(heim) == [WA] and lies(heim, WA) == alt_inhalt
                      and lies(heim, WN + ".vor-umzug") == INHALT_NEU,
                      "keine": lambda: wp_da(heim) == []}[fall]()
        was = {"nur_alt": "Rückweg benennt die Datei zurück auf den alten Namen",
               "nur_neu": "Rückweg lässt die schon vorher neue Datei stehen",
               "beide": "Rückweg holt die alte aus der Sicherung, sichert die neue als *.vor-umzug und entfernt sie",
               "keine": "Rückweg lässt den Ordner ohne Datei"}[fall]
        check(zr.returncode == 0 and zurueck_ok and rest == []
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.4, Fall «%s»: %s; höchstens eine Datei, Baum wie vorher, Sicherungen bytegleich" % (fall, was),
              zr.stdout + str(rest) + str(wp_da(heim)))

    # Rückweg im aktuellen Stand: Gerätenamen, die 1.1 nach dem Umzug vergeben hat, bleiben (Plan 7.7)
    heim, sich = wp_baum("nur_alt", "hyprland")
    lauf(heim, "Hyprland")
    baeume.datei(heim, WN, "-- Gerätename von 1.1 nach dem Umzug (Testbaum)\n")
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(zr.returncode == 0 and wp_da(heim) == [WA] and "nach dem Umzug" in lies(heim, WA),
          "F1.4: Rückweg benennt im aktuellen Stand zurück – nach dem Umzug vergebene Gerätenamen bleiben", zr.stdout)

    # A2 zu F1.4: Fall «keine», nach dem Umzug legt 1.1 die neue Datei an – der Rückweg benennt sie auf den alten Namen
    heim, sich = wp_baum("keine")
    lauf(heim, "KDE")
    baeume.datei(heim, WN, "-- Gerätename von 1.1 (Testbaum)\n")
    zr = lauf(heim, "KDE", "--zurueck")
    check(zr.returncode == 0 and wp_da(heim) == [WA] and "von 1.1" in lies(heim, WA),
          "A2: Fall «keine», nach dem Umzug von 1.1 angelegt – der Rückweg benennt sie auf den alten Namen (Plan 7.7)",
          zr.stdout)
    # Wahl (3): Fall «nur_alt», 1.0 schrieb die alte nach dem Umzug neu – der Rückweg benennt nichts um, nennt beide
    heim, sich = wp_baum("nur_alt")
    lauf(heim, "KDE")
    baeume.datei(heim, WA, "-- von 1.0 nach dem Umzug neu geschrieben (Testbaum)\n")
    vorher_beide = {n: lies(heim, n) for n in (WA, WN)}
    zr = lauf(heim, "KDE", "--zurueck")
    check(zr.returncode == 0 and "liegen beide da" in zr.stdout and wp_da(heim) == [WA, WN]
          and {n: lies(heim, n) for n in (WA, WN)} == vorher_beide,
          "Wahl (3) zu F1.4: liegen beim Rückweg beide da, benennt er nichts um, nennt beide, ändert keine (rc 0)", zr.stdout)
    # A3: Fall «beide», die alte Datei ist ein Verweis – gleich im Archiv, also über das Archiv; der Rückweg legt den
    # Verweis als Verweis zurück
    heim, sich = baum("hyprland")
    baeume.datei(heim, "dotfiles-wp/51-dms-audio-aliases.conf", "-- Dotfiles (Testbaum)\n")
    os.remove(os.path.join(heim, WA))
    baeume.verweis(heim, WA, os.path.join(heim, "dotfiles-wp/51-dms-audio-aliases.conf"))
    baeume.datei(heim, WN, INHALT_NEU)
    st0 = baeume.stand(heim)
    lauf(heim, "Hyprland")
    wp = juengstes(heim)["schritte"]["dateien"].get("wireplumber") or {}
    weg = wp_da(heim) == [WN]
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(weg and wp.get("sicherung") == "archiv" and zr.returncode == 0 and os.path.islink(os.path.join(heim, WA))
          and os.readlink(os.path.join(heim, WA)) == os.path.join(heim, "dotfiles-wp/51-dms-audio-aliases.conf")
          and nach_rueckweg(st0, heim) == [],
          "A3: alte Datei als Verweis im Fall «beide» – über das Archiv (gleicher linkname), der Rückweg legt den Verweis "
          "als Verweis zurück; Baum wie vorher", zr.stdout + str(wp) + str(nach_rueckweg(st0, heim)))

    # A1: Fall «beide», die alte weicht vom Archiv ab (nach Schritt 2 geändert) → vorher *.vor-umzug daneben; Abbruch an
    # jeder Stelle; eine schon vorhandene, abweichende *.vor-umzug hält den Schritt an; Rückweg über *.vor-umzug
    leer_wurzel = os.path.join(tmp, "wurzel-leer")
    os.makedirs(leer_wurzel, exist_ok=True)

    def wp_abweichend(art="kde"):
        heim, sich = wp_baum("beide", art)
        lauf(heim, "KDE", extra={"ALPE_UMZUG_WURZEL": leer_wurzel})       # hält bei Schritt 3, Archiv mit der alten
        baeume.datei(heim, WA, "-- nach dem Sichern geändert (Testbaum)\n")
        return heim, sich
    heim, sich = wp_abweichend()
    st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
    r = lauf(heim, "KDE")
    wp = juengstes(heim)["schritte"]["dateien"].get("wireplumber") or {}
    vor = WA + ".vor-umzug"
    zr = lauf(heim, "KDE", "--zurueck")
    rest = [u for u in nach_rueckweg(st0, heim) if u not in ("neu: " + vor, "geändert (Inode): " + WA)]
    check(r.returncode == 0 and wp.get("sicherung") == vor and zr.returncode == 0 and wp_da(heim) == [WA]
          and lies(heim, WA) == "-- nach dem Sichern geändert (Testbaum)\n" and lies(heim, vor) == lies(heim, WA)
          and rest == [] and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
          "A1: alte Datei weicht vom Archiv ab – vorher als *.vor-umzug gesichert, dann entfernt; der Rückweg holt sie "
          "aus der *.vor-umzug zurück; Sicherungen bytegleich", r.stdout + zr.stdout + str(rest))
    heim, sich = wp_abweichend("hyprland")
    baeume.datei(heim, WA + ".vor-umzug", "-- eine ältere, andere Sicherung (Testbaum)\n")
    st_v = baeume.stand(heim, [WA + ".vor-umzug"])
    r = lauf(heim, "KDE")
    check(r.returncode == 1 and "nichts entfernt" in r.stdout and wp_da(heim) == [WA, WN]
          and juengstes(heim)["schritte"]["dateien"].get("status") == "fehler"
          and baeume.unterschiede(st_v, baeume.stand(heim, [WA + ".vor-umzug"])) == [],
          "A1: eine schon vorhandene, abweichende *.vor-umzug hält Schritt 4 an (rc 1, nichts entfernt, sie bleibt "
          "bytegleich)", r.stdout)
    stellen_v = 0
    for n in range(1, 400):
        heim, sich = wp_abweichend()
        st_sich = baeume.stand(heim, sich)
        ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        if (juengstes(heim)["schritte"].get("dateien", {}).get("wireplumber") or {}).get("status") != "geplant":
            shutil.rmtree(heim, ignore_errors=True)
            continue
        stellen_v += 1
        fort = lauf(heim, "KDE")
        check(ab.returncode == 99 and fort.returncode == 0 and wp_da(heim) == [WN]
              and lies(heim, WA + ".vor-umzug") == "-- nach dem Sichern geändert (Testbaum)\n"
              and not [x for x in os.listdir(os.path.join(heim, WP)) if x.endswith(".neu")]
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "A1: Weg über *.vor-umzug, Abbruch an Stelle %d: fortgesetzt, Sicherung vollständig, keine Temp-Reste" % n,
              ab.stdout[-300:] + fort.stdout[-300:])
        shutil.rmtree(heim, ignore_errors=True)
    else:
        check(False, "A1: Abbruchschleife endete nicht")
    check(stellen_v >= 3, "A1: Abbruchstellen auf dem Weg über *.vor-umzug erzwungen: %d" % stellen_v)

    # Abbruch an jeder Stelle im Fall «beide» (Hinweg), dann fortgesetzt: nie ein halber Stand, Sicherungen bytegleich
    stellen_wp = 0
    for n in range(1, 400):
        heim, sich = wp_baum("beide")
        st_sich = baeume.stand(heim, sich)
        ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        if "51-dms-audio-aliases.conf" not in ab.stdout and "WirePlumber" not in ab.stdout \
                and juengstes(heim)["schritte"].get("dateien", {}).get("wireplumber") is None:
            shutil.rmtree(heim, ignore_errors=True)
            continue
        stellen_wp += 1
        zwischen = wp_da(heim)
        fort = lauf(heim, "KDE")
        check(ab.returncode == 99 and zwischen in ([WA, WN], [WN]) and fort.returncode == 0 and wp_da(heim) == [WN]
              and lies(heim, WN) == INHALT_NEU and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.4, Fall «beide», Abbruch an Stelle %d: Zwischenstand %s, der nächste Lauf setzt fort, danach nur die neue; "
              "Sicherungen bytegleich" % (n, zwischen), ab.stdout[-300:] + fort.stdout[-300:])
        shutil.rmtree(heim, ignore_errors=True)
    else:
        check(False, "F1.4: Abbruchschleife «beide» endete nicht")
    check(stellen_wp >= 3, "F1.4: Abbruchstellen im WirePlumber-Teil (Fall «beide») erzwungen: %d" % stellen_wp)

    # Abbruch an jeder Stelle des Rückwegs im Fall «beide»: der nächste Rückweg setzt fort, Baum wie vorher
    stellen_zr = 0
    for n in range(1, 200):
        heim, sich = wp_baum("beide", "hyprland")
        st0 = baeume.stand(heim)
        lauf(heim, "Hyprland")
        ab = lauf(heim, "Hyprland", "--zurueck", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        stellen_zr += 1
        fort = lauf(heim, "Hyprland", "--zurueck")
        rest = nach_rueckweg(st0, heim)
        check(ab.returncode == 99 and fort.returncode == 0 and rest == [] and wp_da(heim) == [WA],
              "F1.4, Fall «beide», Rückweg mit Abbruch an Stelle %d: fortgesetzt, Baum wie vorher, nur die alte Datei" % n,
              ab.stdout[-300:] + fort.stdout[-300:] + str(rest))
        shutil.rmtree(heim, ignore_errors=True)
    else:
        check(False, "F1.4: Abbruchschleife im Rückweg endete nicht")
    check(stellen_zr >= 3, "F1.4: Abbruchstellen im Rückweg (Fall «beide») erzwungen: %d" % stellen_zr)

    # Nr. 154 (2), erweitert Nr. 152 (8): --nur-dateien benennt im Fall «nur alt» ebenfalls um und vermerkt es; der
    # Rückweg nach --nur-dateien benennt zurück; Sicherungen bytegleich
    heim, sich = wp_baum("nur_alt")
    st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
    alt_inhalt = lies(heim, WA)
    nd = lauf(heim, "KDE", "--nur-dateien")
    d4 = juengstes(heim)["schritte"].get("dateien", {})
    wp = d4.get("wireplumber") or {}
    nach_nd = wp_da(heim)
    zr = lauf(heim, "KDE", "--zurueck")
    check(nd.returncode == 0 and nach_nd == [WN] and d4.get("status") == "nur_dateien" and wp.get("nur_dateien") is True
          and wp.get("fall") == "nur_alt" and wp.get("status") == "fertig" and zr.returncode == 0
          and wp_da(heim) == [WA] and lies(heim, WA) == alt_inhalt and nach_rueckweg(st0, heim) == []
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
          "Nr. 154 (2): --nur-dateien benennt im Fall «nur alt» um und vermerkt es («nur_dateien» im Plan); der Rückweg "
          "nach --nur-dateien benennt zurück, Baum wie vorher, Sicherungen bytegleich",
          nd.stdout + zr.stdout + str(wp) + str(nach_nd) + str(nach_rueckweg(st0, heim)))
    # … in den Fällen «beide» und «nur neu» lässt --nur-dateien WirePlumber, wie es ist (kein Plan)
    for fall in ("beide", "nur_neu"):
        heim, sich = wp_baum(fall)
        vorher = {n: lies(heim, n) for n in (WA, WN)}
        nd = lauf(heim, "KDE", "--nur-dateien")
        check(nd.returncode == 0 and {n: lies(heim, n) for n in (WA, WN)} == vorher
              and "wireplumber" not in juengstes(heim)["schritte"]["dateien"],
              "Nr. 154 (2): --nur-dateien im Fall «%s» lässt WirePlumber unverändert (kein Plan)" % fall, nd.stdout)
    # … schreibt 1.0 (nach einem Neustart wieder aktiv) den alten Namen danach neu, macht der volle Umzug daraus den Fall
    # «beide»: danach liegt nur die neue; der Rückweg holt die alte (Stand von 1.0) und sichert die neue als *.vor-umzug
    heim, sich = wp_baum("nur_alt")
    st_sich = baeume.stand(heim, sich)
    lauf(heim, "KDE", "--nur-dateien")
    baeume.datei(heim, WA, "-- von 1.0 nach --nur-dateien neu geschrieben (Testbaum)\n")
    pr = lauf(heim, "KDE", "--check")
    r = lauf(heim, "KDE")
    wp = juengstes(heim)["schritte"]["dateien"].get("wireplumber") or {}
    nach_r = wp_da(heim)
    zr = lauf(heim, "KDE", "--zurueck")
    check("liegen beide da" in pr.stdout and r.returncode == 0 and nach_r == [WN] and wp.get("fall") == "beide"
          and wp.get("nach_nur_dateien") is True and wp.get("status") == "fertig" and zr.returncode == 0
          and wp_da(heim) == [WA] and lies(heim, WA) == "-- von 1.0 nach --nur-dateien neu geschrieben (Testbaum)\n"
          and os.path.isfile(os.path.join(heim, WN + ".vor-umzug"))
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
          "Nr. 154 (2): alte Datei nach --nur-dateien von 1.0 neu geschrieben – der volle Umzug führt den Fall «beide» "
          "(nie beide im Ordner), der Rückweg holt die alte und sichert die neue als *.vor-umzug",
          pr.stdout[-600:] + r.stdout[-600:] + zr.stdout[-600:] + str(wp))
    # … Abbruch an jeder Stelle von --nur-dateien im Fall «nur alt»: der nächste Aufruf (oder der volle Umzug) setzt fort,
    # nie beide Dateien
    stellen_nd = 0
    for n in range(1, 200):
        heim, sich = wp_baum("nur_alt")
        st_sich = baeume.stand(heim, sich)
        ab = lauf(heim, "KDE", "--nur-dateien", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode != 99:
            break
        if (juengstes(heim)["schritte"].get("dateien", {}).get("wireplumber") or {}).get("status") != "geplant":
            shutil.rmtree(heim, ignore_errors=True)
            continue
        stellen_nd += 1
        zwischen = wp_da(heim)
        fort = lauf(heim, "KDE")
        check(zwischen in ([WA], [WA, WN], [WN]) and fort.returncode == 0 and wp_da(heim) == [WN]
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "Nr. 154 (2): --nur-dateien mit Abbruch an Stelle %d (Zwischenstand %s): der volle Umzug setzt fort, danach "
              "nur die neue; Sicherungen bytegleich" % (n, zwischen), ab.stdout[-300:] + fort.stdout[-300:])
        shutil.rmtree(heim, ignore_errors=True)
    else:
        check(False, "Nr. 154 (2): Abbruchschleife von --nur-dateien endete nicht")
    check(stellen_nd >= 2, "Nr. 154 (2): Abbruchstellen im WirePlumber-Teil von --nur-dateien erzwungen: %d" % stellen_nd)
    heim, sich = wp_baum("nur_alt", "hyprland")
    os.rename(os.path.join(heim, WP), os.path.join(heim, "dotfiles-wp"))
    baeume.verweis(heim, WP, os.path.join(heim, "dotfiles-wp"))
    st_ziel = baeume.stand(heim, ["dotfiles-wp"])
    r = lauf(heim, "Hyprland")
    check(r.returncode == 4 and "wireplumber.conf.d ist ein Verweis" in r.stdout
          and baeume.unterschiede(st_ziel, baeume.stand(heim, ["dotfiles-wp"])) == [],
          "F1.4: wireplumber.conf.d als Ordner-Verweis – Schritt 4 wartet, nichts umbenannt (Nr. 153 (5))", r.stdout)

    # Die Shell schreibt und liest nur noch den neuen Namen (AudioService.qml); die Ausnahme der Namensliste ist weg
    audio = open(os.path.join(REPO, "shell/Services/AudioService.qml"), encoding="utf-8").read()
    ausnahmen = open(os.path.join(REPO, "tools/namen-ausnahmen.txt"), encoding="utf-8").read()
    check("51-dms-audio-aliases" not in audio and audio.count("/wireplumber/wireplumber.conf.d/51-alpe-audio-aliases.conf") == 1
          and "51-dms-audio-aliases" not in ausnahmen,
          "F1.4: AudioService.qml nur mit 51-alpe-audio-aliases.conf, Eintrag der Ausnahmeliste (Frist F1) entfernt")

    # ==== F1.5: Schritt 5 – Sperrbildschirm (KDE), Standbild (Plan 7.2 Schritt 5; 0.8 Nr. 106, 152 (9), (13)) =========
    KOPIE = ".local/share/plasma/shells/org.alpe.desktop"
    U5 = ".config/alpe/umzug-1.1"

    def attrappen_seit(stand_text):
        return open(attrappen_protokoll, encoding="utf-8").read()[len(stand_text):].splitlines()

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

    # ==== F1.6, Teil im Umzug: Kürzel (Plan 7.2 Schritt 6; Nr. 44, 152 (4), 153 (1), (3)) ================================
    NL = ".local/share/applications/net.local.dms-screenshot.desktop"

    def kuerzel_plan(heim):
        return juengstes(heim).get("schritte", {}).get("kuerzel", {}).get("plan") or {}

    # Tabelle 7.4: das gemeinsame Umschreiben (auch für F1.8)
    tb = werkzeug_code(baum("kde")[0], "for z in %r:\n    print(json.dumps(u.befehl_neu(z), ensure_ascii=False))\n" % [
        "Exec=dms screenshot full", 'bind = SUPER, L, exec, dms ipc call lock lock', "exec-once = dms run",
        "dms restart", "dms dank16 --json", "dms ipc call dankdash wallpaper", "dms ipc call settings dankbar_widgets",
        "source = /usr/share/dms/x.conf", "dms kill", "xdg-open dms://x", "Exec=kitty -e dms-tool",
        "Exec=/usr/bin/dms ipc call lock lock", "bind = SUPER, P, exec, ~/.local/bin/dms screenshot",
        "Exec=dms open dms://settings"])
    erg = [json.loads(z) for z in tb.stdout.splitlines()] if tb.returncode == 0 else []
    check([e[0] for e in erg] == [
        "Exec=alpe-dienst screenshot full", "bind = SUPER, L, exec, alpe-dienst ipc call lock lock", "exec-once = alpe start",
        "alpe restart", "alpe-dienst palette16 --json", "alpe-dienst ipc call dash toggle wallpaper",
        "alpe-dienst ipc call settings bar_widgets", "source = /usr/share/dms/x.conf", "dms kill",
        "xdg-open dms://x", "Exec=kitty -e dms-tool", "Exec=alpe-dienst ipc call lock lock",
        "bind = SUPER, P, exec, alpe-dienst screenshot", "Exec=dms open dms://settings"]
          and erg[8][1] and erg[9][1] and erg[13][1] and not erg[0][1],
          "F1.6: Befehle nach Tabelle 7.4 umgeschrieben (ipc, Unterbefehle, run/restart, dank16, dankdash, Seiten-IDs, auch "
          "mit Pfad /usr/bin/dms, ~/.local/bin/dms); Pfade und Namen mit «dms» bleiben; «dms kill» bleibt mit Hinweis, eine "
          "Zeile mit «dms://» bleibt ganz (auch «dms open» darin)", tb.stdout + tb.stderr)
    # Nachbesserung 1: KConfig-Maskierung – lesen (Datei → Zeichenkette → Liste) und schreiben (Liste → kwriteconfig6 →
    # Datei) ergeben wieder genau die Zeile der Datei, auch mit TAB, «\,» und Backslash
    def printable(s):                                      # stringToPrintable, wie kwriteconfig6 es anwendet
        return s.replace("\\", "\\\\").replace("\t", "\\t").replace("\n", "\\n")
    roh = [z.split("=", 1)[1] for z in lies(baum("kde")[0], ".config/kglobalshortcutsrc").splitlines()
           if z.startswith("dms-") and "=" in z]
    rt = werkzeug_code(baum("kde")[0], "for v in %r:\n    t = u.kconfig_liste_lesen(u.kconfig_entmaskieren(v))\n"
                                       "    print(json.dumps([t, u.kconfig_liste_schreiben(t)], ensure_ascii=False))\n" % roh)
    paare = [json.loads(z) for z in rt.stdout.splitlines()] if rt.returncode == 0 else []
    check(len(paare) == len(roh) >= 10 and all(printable(p[1]) == r for p, r in zip(paare, roh))
          and ["Meta+,", "Meta+,", "Alpe: Einstellungen"] in [p[0] for p in paare]
          and ["Meta+\\", "none", "Alpe: Notizblock"] in [p[0] for p in paare]
          and ["Meta+D\tMeta+Shift+D", "Meta+Shift+D", "Alpe: Dashboard"] in [p[0] for p in paare],
          "F1.6, Nachbesserung 1: KConfig-Werte richtig gelesen (Meta+, / Meta+\\ / zwei Tasten mit TAB) und so geschrieben, "
          "dass kwriteconfig6 genau die Zeile der Datei ergibt", rt.stdout + rt.stderr)
    # K-b: «\,» und «\;» behält printableToString samt Backslash (von Hand bearbeitete Dateien)
    kb = werkzeug_code(baum("kde")[0], "print(json.dumps([u.kconfig_entmaskieren(v) for v in %r]))\n"
                                       % ["a\\,b", "a\\;b", "\\sx\\s", "a\\\\b\\tc"])
    check(kb.returncode == 0 and json.loads(kb.stdout) == ["a\\,b", "a\\;b", " x ", "a\\b\tc"],
          "F1.6, K-b: «\\,» und «\\;» behalten den Backslash wie in KConfig; «\\s», «\\\\», «\\t» aufgelöst",
          kb.stdout + kb.stderr)

    heim, sich = baum("kde")
    st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
    nl_vorher = lies(heim, NL)
    pr = lauf(heim, "KDE", "--check")
    gleich_probe = baeume.unterschiede(st0, baeume.stand(heim)) == []
    vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
    r = lauf(heim, "KDE")
    aufrufe = attrappen_seit(vorher_a)
    kp = kuerzel_plan(heim)
    bus = [a for a in aufrufe if a.startswith("busctl")]
    erwartet_bus = (["busctl --user call org.kde.KWin /Scripting org.kde.kwin.Scripting unloadScript s dms-bridge"]
                    + ["busctl --user call org.kde.kglobalaccel /kglobalaccel org.kde.KGlobalAccel unregister ss kwin %s" % k
                       for k in sorted(["dms-launcher", "dms-clipboard", "dms-processlist", "dms-settings",
                                        "dms-notifications", "dms-control-center", "dms-dash", "dms-powermenu",
                                        "dms-notepad"])])
    check(pr.returncode == 0 and gleich_probe and "dms-dash: Tasten «Meta+D und Meta+Shift+D» gemerkt" in pr.stdout
          and "unbekannte Aktion dms-unbekannt" in pr.stdout and "«Exec=dms screenshot full» → «Exec=alpe-dienst screenshot "
          "full»" in pr.stdout and "WindowClasses: dev.duxlabs.shell → io.github.alpe_shell.Alpe" in pr.stdout,
          "F1.6 (KDE): Probelauf nennt gemerkte Tasten (auch eigene), die unbekannte Aktion, das umgeschriebene "
          "Befehlskürzel und WindowClasses; ändert nichts", pr.stdout)
    check(r.returncode == 0 and bus == erwartet_bus and kp.get("unbekannt") == ["dms-unbekannt"]
          and kp["tasten"]["dms-dash"]["tasten"] == ["Meta+D", "Meta+Shift+D"] and kp["tasten"]["dms-dash"]["ziel"] == "alpe-dash"
          and kp["tasten"]["dms-settings"]["tasten"] == ["Meta+,"] and kp["tasten"]["dms-notepad"]["tasten"] == ["Meta+\\"]
          and kp["tasten"]["dms-notepad"]["vorgabe"] == []
          and sorted(kp["abgemeldet"]) == sorted(kp["tasten"]) and len(kp["tasten"]) == 9
          and "Exec=alpe-dienst screenshot full" in lies(heim, NL) and lies(heim, NL + ".vor-alpe-1.1") == nl_vorher
          and "kwriteconfig6 --file kwinrc --group Effect-better-blur-dx --key WindowClasses io.github.alpe_shell.Alpe"
          in aufrufe and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == []
          and juengstes(heim)["schritte"]["kuerzel"]["status"] == "fertig",
          "F1.6 (KDE): Tasten der 9 Aktionen von 1.0 im Protokoll (eigene Tasten wie bei dms-dash), erst die Brücke entladen, "
          "dann genau diese 9 abgemeldet (nicht dms-unbekannt, nicht alpe-*), Befehlskürzel umgeschrieben mit *.vor-alpe-1.1, "
          "WindowClasses auf die neue App-ID; Sicherungen bytegleich", r.stdout + str(bus) + str(kp)[:600])
    vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
    zr = lauf(heim, "KDE", "--zurueck")
    aufrufe = attrappen_seit(vorher_a)
    check(zr.returncode == 0 and lies(heim, NL) == nl_vorher
          and "kwriteconfig6 --file kglobalshortcutsrc --group kwin --key dms-dash Meta+D\tMeta+Shift+D,Meta+Shift+D,"
              "Alpe: Dashboard" in aufrufe
          and "kwriteconfig6 --file kglobalshortcutsrc --group kwin --key dms-settings Meta+\\,,Meta+\\,,Alpe: "
              "Einstellungen" in aufrufe
          and "kwriteconfig6 --file kglobalshortcutsrc --group kwin --key dms-notepad Meta+\\\\,none,Alpe: Notizblock"
              in aufrufe
          and "jetzt den Rechner neu starten" in zr.stdout
          and len([a for a in aufrufe if a.startswith("kwriteconfig6 --file kglobalshortcutsrc")]) == 9
          and nach_rueckweg(st0, heim) == [],
          "F1.6 (KDE): Rückweg – Befehle zurück auf 1.0, die gemerkten Tasten der 9 Aktionen zurück in kglobalshortcutsrc; "
          "Baum wie vorher (bis auf Inode und Zeit der zurückgeschriebenen Datei und die bleibende *.vor-alpe-1.1)",
          zr.stdout + str(aufrufe) + str(nach_rueckweg(st0, heim)))
    check("Die Shell von 1.1" not in zr.stdout and "die Shell von 1.1 gesetzt hatte" not in zr.stdout,
          "Nr. 154 (7), B3: ohne Vorher-Vermerk der Shell hat sie nichts gesetzt – der Rückweg nennt nichts", zr.stdout[-600:])

    # Nr. 154 (7), B3: Der Rückweg setzt die alpe-*-Einträge, deren Stand die Shell vor dem Setzen vermerkt hat, über
    # kwriteconfig6 zurück (gab es den Eintrag nicht: --delete) – im aktuellen Stand (Frage 2 zu 0.1 geparkt, (b)): nur,
    # solange der Eintrag noch die von der Shell gesetzten Tasten trägt; ein danach geänderter bleibt und wird genannt.
    # Mit Abschluss-Vermerk genau die vermerkten Tasten, ohne (Fehler, Abbruch) ein Teil der gemerkten von 1.0.
    def shell_hat_gesetzt(heim, mit_vermerk):
        lauf(heim, "KDE")
        pfad = os.path.join(heim, ".config/alpe/umzug-1.1/protokoll.json")
        p = json.load(open(pfad, encoding="utf-8"))
        k = p["schritte"]["kuerzel"]
        k["shell_vorher"] = {"alpe-dash": {"roh": "Meta+Q,Meta+Q,Dashboard"}, "alpe-notepad": {"roh": None},
                             "alpe-settings": {"roh": "Meta+I,Meta+I,Einstellungen"},
                             "alpe-launcher": {"roh": "Meta+Space,Meta+Space,Starter"}}
        if mit_vermerk:
            k["shell"] = {"zeit": "2026-12-03T03:00:00", "abgemeldet": [], "genannt": [],
                          "gesetzt": {"alpe-dash": ["Meta+D", "Meta+Shift+D"], "alpe-notepad": [], "alpe-settings": ["Meta+,"]}}
        with open(pfad, "w", encoding="utf-8") as handle:             # wie die Vermerke der Shell (alpe-kwin.py)
            json.dump(p, handle, ensure_ascii=False, indent=2)
        with open(os.path.join(heim, ".config/kglobalshortcutsrc"), "a", encoding="utf-8") as handle:
            handle.write("\n[kwin]\nalpe-dash=Meta+D\\tMeta+Shift+D,Meta+Q,Dashboard\nalpe-notepad=none,none,Notizblock\n"
                         "alpe-settings=Meta+Y,Meta+I,Einstellungen\nalpe-launcher=Meta+Space,Meta+Space,Starter\n")
    for mit_vermerk in (True, False):
        heim, sich = baum("kde")
        shell_hat_gesetzt(heim, mit_vermerk)
        vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
        zr = lauf(heim, "KDE", "--zurueck")
        auf = [a for a in attrappen_seit(vorher_a) if " --key alpe-" in a]
        erwartet = ["kwriteconfig6 --file kglobalshortcutsrc --group kwin --key alpe-dash Meta+Q,Meta+Q,Dashboard"]
        if mit_vermerk:
            erwartet.append("kwriteconfig6 --file kglobalshortcutsrc --group kwin --key alpe-notepad --delete")
        check(zr.returncode == 0 and auf == erwartet
              and "Tasten, die die Shell von 1.1 gesetzt hatte, wieder wie vor dem Setzen (kglobalshortcutsrc): alpe-dash"
              in zr.stdout and "jetzt den Rechner neu starten" in zr.stdout
              and "Nach dem Setzen durch die Shell von 1.1 geändert, bleibt: " in zr.stdout
              and "alpe-settings (Meta+Y)" in zr.stdout
              and (mit_vermerk or "alpe-notepad (keine Taste)" in zr.stdout)
              and "alpe-launcher" not in zr.stdout,
              "Nr. 154 (7), B3 (%s Abschluss-Vermerk der Shell): Rückweg setzt die von der Shell gesetzten alpe-*-Einträge "
              "über kwriteconfig6 auf den vermerkten Stand (fehlte er: --delete), lässt einen danach geänderten (genannt) und "
              "einen unveränderten" % ("mit" if mit_vermerk else "ohne"), zr.stdout[-1200:] + str(auf))
        shutil.rmtree(heim, ignore_errors=True)
    # L2 nach einem Rückweg im Schritt «Kürzel» vor dem Entladen der Brücke: kein Hinweis (die Shell setzte nichts)
    heim, sich = baum("kde")
    zr = lauf(heim, "KDE", "--zurueck")
    check("Die Shell von 1.1" not in zr.stdout, "F1.6b, L2: ohne Umzug kein Hinweis auf Tasten der Shell", zr.stdout[-400:])
    shutil.rmtree(heim, ignore_errors=True)
    shutil.rmtree(heim, ignore_errors=True)

    # Abmelden scheitert (läuft KWin nicht?) → Schritt angehalten, fortsetzbar; Hyprland: nichts unter KDE-Namen
    heim, sich = baum("kde")
    r = lauf(heim, "KDE", extra={"ATTRAPPE_BUSCTL_RC_UNREGISTER": "1"})
    r2 = lauf(heim, "KDE")
    check(r.returncode == 1 and "liess sich nicht abmelden" in r.stdout and r2.returncode == 0
          and juengstes(heim)["schritte"]["kuerzel"]["status"] == "fertig" and len(kuerzel_plan(heim)["abgemeldet"]) == 9,
          "F1.6: scheitert das Abmelden, hält der Schritt an (rc 1); der nächste Lauf setzt fort", r.stdout + r2.stdout)
    heim, sich = baum("hyprland")
    vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
    r = lauf(heim, "Hyprland")
    check(r.returncode == 0 and kuerzel_plan(heim) == {"system": "hyprland"}
          and not [a for a in attrappen_seit(vorher_a) if a.startswith("busctl")],
          "F1.6 (Hyprland): Schritt «Kürzel» ohne Wirkung (Hyprland-Kürzel kommen mit F1.8), kein busctl", r.stdout)
    # eine schon vorhandene *.vor-alpe-1.1 bleibt bytegleich (keine zweite Sicherung)
    heim, sich = baum("kde")
    baeume.datei(heim, NL + ".vor-alpe-1.1", "ältere Sicherung (Testbaum)\n")
    st_v = baeume.stand(heim, [NL + ".vor-alpe-1.1"])
    r = lauf(heim, "KDE")
    check(r.returncode == 0 and baeume.unterschiede(st_v, baeume.stand(heim, [NL + ".vor-alpe-1.1"])) == []
          and (kuerzel_plan(heim).get("befehle") or [{"sicherung": "?"}])[0].get("sicherung") is None
          and "alpe-dienst" in (lies(heim, NL) or ""),
          "F1.6: eine schon vorhandene *.vor-alpe-1.1 bleibt bytegleich, umgeschrieben wird trotzdem", r.stdout)
    # Nachbesserung 1, Befund 8: eine Fensterregel in kwinrulesrc mit der App-ID von 1.0 → neue App-ID; Rückweg zurück
    heim, sich = baum("kde")
    regel = lies(heim, ".config/kwinrulesrc") + "\n[a1b2c3d4-0000-4000-8000-00000000beef]\nDescription=Alpe-Fenster\n" \
        "wmclass=dev.duxlabs.shell\nwmclassmatch=1\n"
    baeume.datei(heim, ".config/kwinrulesrc", regel)
    regel_hin = ("kwriteconfig6 --file kwinrulesrc --group a1b2c3d4-0000-4000-8000-00000000beef --key wmclass "
                 "io.github.alpe_shell.Alpe")
    regel_rueck = ("kwriteconfig6 --file kwinrulesrc --group a1b2c3d4-0000-4000-8000-00000000beef --key wmclass "
                   "dev.duxlabs.shell")
    st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
    pr = lauf(heim, "KDE", "--check")
    gleich_probe = baeume.unterschiede(st0, baeume.stand(heim)) == []
    vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
    r = lauf(heim, "KDE")
    hin = [a for a in attrappen_seit(vorher_a) if "kwinrulesrc" in a]
    sich_hin = baeume.unterschiede(st_sich, baeume.stand(heim, sich))
    baeume.datei(heim, ".config/kwinrulesrc", regel.replace("wmclass=dev.duxlabs.shell", "wmclass=io.github.alpe_shell.Alpe"))
    vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
    zr = lauf(heim, "KDE", "--zurueck")
    rueck = [a for a in attrappen_seit(vorher_a) if "kwinrulesrc" in a]
    check(pr.returncode == 0 and gleich_probe
          and "kwinrulesrc [a1b2c3d4-0000-4000-8000-00000000beef] wmclass: dev.duxlabs.shell → io.github.alpe_shell.Alpe"
          in pr.stdout
          and r.returncode == 0 and hin == [regel_hin] and rueck == [regel_rueck] and sich_hin == []
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
          "F1.6, Nachbesserung 1 und K-c: Fensterregel mit wmclass dev.duxlabs.shell → io.github.alpe_shell.Alpe; Probelauf "
          "nennt sie und ändert nichts; Rückweg zurück; Sicherungen nach Hin- und Rückweg unverändert",
          pr.stdout + r.stdout + str(hin) + str(rueck) + str(sich_hin))
    shutil.rmtree(heim, ignore_errors=True)
    # K-c: Gegenfall – wmclass inzwischen von Hand geändert → der Rückweg lässt die Regel
    heim, sich = baum("kde")
    baeume.datei(heim, ".config/kwinrulesrc", regel)
    lauf(heim, "KDE")
    baeume.datei(heim, ".config/kwinrulesrc", regel.replace("wmclass=dev.duxlabs.shell", "wmclass=meine.app"))
    vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
    zr = lauf(heim, "KDE", "--zurueck")
    rueck = [a for a in attrappen_seit(vorher_a) if "kwinrulesrc" in a]
    check(zr.returncode == 0 and rueck == [] and "wmclass=meine.app" in lies(heim, ".config/kwinrulesrc"),
          "F1.6, K-c: Rückweg lässt eine Regel, deren wmclass inzwischen von Hand geändert ist", zr.stdout + str(rueck))
    shutil.rmtree(heim, ignore_errors=True)
    # K-c: Abbruch zwischen Umstellen und Vermerk der Regel → fortgesetzt, Regel umgestellt, Rückweg zurück
    regel_stellen = 0
    for n in range(1, 400):
        heim, sich = baum("kde")
        baeume.datei(heim, ".config/kwinrulesrc", regel)
        vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
        ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        if "der Regel" not in ab.stdout:
            shutil.rmtree(heim, ignore_errors=True)
            continue
        regel_stellen += 1
        fort = lauf(heim, "KDE")
        hin = [a for a in attrappen_seit(vorher_a) if "kwinrulesrc" in a]
        regeln = kuerzel_plan(heim).get("regeln", [])
        baeume.datei(heim, ".config/kwinrulesrc",
                     regel.replace("wmclass=dev.duxlabs.shell", "wmclass=io.github.alpe_shell.Alpe"))
        vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
        zr = lauf(heim, "KDE", "--zurueck")
        rueck = [a for a in attrappen_seit(vorher_a) if "kwinrulesrc" in a]
        check(ab.returncode == 99 and fort.returncode == 0 and set(hin) == {regel_hin} and len(hin) <= 2
              and [x["status"] for x in regeln] == ["fertig"] and zr.returncode == 0 and rueck == [regel_rueck],
              "F1.6, K-c: Abbruch an Stelle %d bei der Regel in kwinrulesrc: fortgesetzt (höchstens einmal doppelt "
              "gesetzt, derselbe Wert), Rückweg zurück" % n, ab.stdout[-300:] + fort.stdout[-300:] + str(hin) + str(rueck))
        shutil.rmtree(heim, ignore_errors=True)
    check(regel_stellen >= 1, "F1.6, K-c: Abbruchstellen bei der Regel in kwinrulesrc erzwungen: %d" % regel_stellen)

    # Nachbesserung 1, Befund 4: Rückweg nach einem Abbruch im Schritt «Kürzel» und Abbruch im Rückweg selbst (KDE)
    stellen6r = 0
    for n in range(1, 400):
        heim, sich = baum("kde")
        st0 = baeume.stand(heim)
        ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        if not kuerzel_plan(heim) or juengstes(heim)["schritte"].get("kuerzel", {}).get("status") == "fertig":
            shutil.rmtree(heim, ignore_errors=True)
            continue
        stellen6r += 1
        bruecke = kuerzel_plan(heim).get("bruecke", "geplant")
        vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
        zr = lauf(heim, "KDE", "--zurueck")
        tasten_rueck = [a for a in attrappen_seit(vorher_a) if a.startswith("kwriteconfig6 --file kglobalshortcutsrc")]
        rest = nach_rueckweg(st0, heim)
        apps = os.path.join(heim, ".local/share/applications")
        # K-a: ist die Brücke nicht mehr «geplant», schreibt der Rückweg die Tasten aller neun gemerkten Aktionen zurück
        # (auch einer, die abgemeldet, aber noch nicht vermerkt ist) und sagt «neu starten»; sonst keine
        k_a = (len(tasten_rueck) == 9 and "jetzt den Rechner neu starten" in zr.stdout) if bruecke != "geplant" \
            else (tasten_rueck == [] and "neu starten" not in zr.stdout)
        check(ab.returncode == 99 and zr.returncode == 0 and rest == [] and lies(heim, NL) == nl_vorher
              and not [x for x in os.listdir(apps) if x.endswith(".neu")] and k_a,
              "F1.6, Abbruch an Stelle %d im Schritt «Kürzel», dann Rückweg: Befehle wie vorher, keine Temp-Reste, Baum wie "
              "vorher (eine neue *.vor-alpe-1.1 steht im Protokoll); Tasten zurück, sobald die Brücke nicht mehr «geplant» "
              "ist (K-a)" % n, ab.stdout[-300:] + zr.stdout[-300:] + str(rest) + bruecke + str(tasten_rueck))
        shutil.rmtree(heim, ignore_errors=True)
    check(stellen6r >= 10, "F1.6: Rückweg nach Abbrüchen im Schritt «Kürzel» erzwungen: %d" % stellen6r)
    stellen6z = 0
    for n in range(1, 400):
        heim, sich = baum("kde")
        st0 = baeume.stand(heim)
        lauf(heim, "KDE")
        ab = lauf(heim, "KDE", "--zurueck", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        stellen6z += 1
        fort = lauf(heim, "KDE", "--zurueck")
        rest = nach_rueckweg(st0, heim)
        check(ab.returncode == 99 and fort.returncode == 0 and rest == [] and lies(heim, NL) == nl_vorher,
              "F1.6/KDE, Rückweg mit Abbruch an Stelle %d: fortgesetzt, Baum wie vorher" % n,
              ab.stdout[-300:] + fort.stdout[-300:] + str(rest))
        shutil.rmtree(heim, ignore_errors=True)
    check(stellen6z >= 10, "F1.6: Abbruchstellen im Rückweg unter KDE erzwungen: %d" % stellen6z)

    # Abbruch an jeder Stelle des Schritts «Kürzel»: fortgesetzt, jede Aktion genau einmal abgemeldet, keine Temp-Reste
    stellen6 = 0
    for n in range(1, 400):
        heim, sich = baum("kde")
        vorher_a = open(attrappen_protokoll, encoding="utf-8").read()
        ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        if not kuerzel_plan(heim) or juengstes(heim)["schritte"].get("kuerzel", {}).get("status") == "fertig":
            # nur Stellen im Schritt «Kürzel» (die danach liegen im Schritt «Dienste»; Textauflage zu F1.6a-n1)
            shutil.rmtree(heim, ignore_errors=True)
            continue
        stellen6 += 1
        fort = lauf(heim, "KDE")
        unreg = [a for a in attrappen_seit(vorher_a) if " unregister " in a]
        apps = os.path.join(heim, ".local/share/applications")
        # Abmelden ist wiederholbar: bricht der Lauf zwischen dem Abmelden und dem Vermerk ab, meldet der nächste die eine
        # Aktion nochmals ab – höchstens eine doppelt
        check(ab.returncode == 99 and fort.returncode == 0 and len(set(unreg)) == 9 and len(unreg) <= 10
              and not [x for x in os.listdir(apps) if x.endswith(".neu")] and "alpe-dienst" in lies(heim, NL),
              "F1.6, Abbruch an Stelle %d im Schritt «Kürzel»: fortgesetzt, alle 9 Aktionen abgemeldet (höchstens eine "
              "doppelt), keine Temp-Reste" % n, ab.stdout[-300:] + fort.stdout[-300:] + str(unreg))
        shutil.rmtree(heim, ignore_errors=True)
    else:
        check(False, "F1.6: Abbruchschleife endete nicht")
    check(stellen6 >= 10, "F1.6: Abbruchstellen im Schritt «Kürzel» erzwungen: %d" % stellen6)

    # ==== F1.8a: Hyprland, Aufbau (Plan 7.4 Schritte 1–4; Nr. 2, 57, 148 (5), 150 (8), 152 (10); Auftrag 1.4) ==========
    def hypr_plan(heim):
        try:
            return juengstes(heim).get("schritte", {}).get("hyprland", {}).get("plan") or {}
        except (OSError, ValueError):
            return {}

    BL_ALT = ".config/hypr/dms/binds.lua"

    def bl_neu(heim):
        """binds.lua von 1.0 nach der Tabelle 7.4 (F1.8b): so steht sie als Kopie in hypr/alpe/."""
        return lies(heim, BL_ALT).replace("dms ipc call dankdash wallpaper", "alpe-dienst ipc call dash toggle wallpaper") \
            .replace("dms ipc", "alpe-dienst ipc")
    SPERRZEILE = 'hl.bind("SUPER + L", hl.dsp.exec_cmd("dms ipc call lock lock"))'
    # die Zeilen-Ebene: Verweise, Umlenkung, Start von 1.0; Kommentare bleiben
    tz = werkzeug_code(baum("kde")[0], "for z, l in %r:\n    print(json.dumps(u.hypr_zeile_neu(z, l), ensure_ascii=False))\n" % [
        ('require("dms.binds")', True), ("require 'dms.colors'", True), ('dofile(os.getenv("HOME") .. "/.config/hypr/dms/x.lua")', True),
        ("source = ~/.config/hypr/dms/binds.conf", False), ("source = ~/.config/hypr/alpe.conf", False),
        ("exec-once = dms run", False), ("exec-once = /usr/bin/dms run --session", False), ('\thl.exec_cmd("dms run")', True),
        ("# exec-once = dms run", False), ("-- require(\"dms.x\")", True), ("exec-once = waybar", False),
        ('require("dmsx.y")', True), ("source = ~/.config/hypr/dms-alt/a.conf", False)])
    tze = [json.loads(z) for z in tz.stdout.splitlines()] if tz.returncode == 0 else []
    check([e[0] for e in tze] == [
        'require("alpe.binds")', "require 'alpe.colors'", 'dofile(os.getenv("HOME") .. "/.config/hypr/alpe/x.lua")',
        "source = ~/.config/hypr/alpe/binds.conf", "# alpe-umzug 1.1: source = ~/.config/hypr/alpe.conf",
        "# alpe-umzug 1.1: exec-once = dms run", "# alpe-umzug 1.1: exec-once = /usr/bin/dms run --session",
        '\t-- alpe-umzug 1.1: hl.exec_cmd("dms run")', "# exec-once = dms run", "-- require(\"dms.x\")", "exec-once = waybar",
        'require("dmsx.y")', "source = ~/.config/hypr/dms-alt/a.conf"],
          "F1.8a: Zeilen – require/dofile/source auf hypr/alpe/, Umlenkung alpe.conf, «exec-once … dms run» und die "
          "Startzeile, die 1.0 ohne systemd in hl.on(\"hyprland.start\", …) schreibt (N1), auskommentiert (mit Einzug); "
          "Kommentare und fremde Namen bleiben", tz.stdout + tz.stderr)
    # N1/N4: ohne systemd-Start von 1.0 wird die Startzeile zu «alpe start»; N2: ein Verweis ohne Ziel in hypr/alpe/ bleibt
    tz2 = werkzeug_code(baum("kde")[0], "print(json.dumps([u.hypr_zeile_neu('\\thl.exec_cmd(\"/usr/bin/dms run\")', True, None, "
                        "False), u.hypr_zeile_neu('exec-once = dms run', False, None, False), "
                        "u.hypr_zeile_neu('require(\"dms.fehlt\")', True, lambda r: False), "
                        "u.hypr_zeile_neu('source = ~/.config/hypr/dms/da.conf', False, lambda r: r == 'da.conf')], "
                        "ensure_ascii=False))\n")
    tze2 = json.loads(tz2.stdout) if tz2.returncode == 0 else []
    check(len(tze2) == 4 and tze2[0][0] == '\thl.exec_cmd("alpe start")' and tze2[1][0] == "exec-once = alpe start"
          and "ohne systemd" in tze2[0][1] and tze2[2][0] == 'require("dms.fehlt")' and "fehlt in hypr/alpe/" in tze2[2][1]
          and tze2[3][0] == "source = ~/.config/hypr/alpe/da.conf",
          "F1.8a, N1/N2/N4: ohne systemd-Start → «alpe start»; Verweis nur umgeschrieben, wenn das Ziel in hypr/alpe/ "
          "da ist, sonst genannt", tz2.stdout + tz2.stderr)

    # Hinweg, Probelauf, Sicherungen, Rückweg (Hyprland-Baum; dazu source-Zeile der Umlenkung und ein exec-once)
    # der Startblock, den 1.0 ohne systemd in hyprland.lua schreibt (hyprland_lua.go, transformHyprlandLuaForNonSystemd),
    # gekürzt: von den fünf hl.env-Zeilen steht eine (für die Erkennung ohne Folge)
    STARTBLOCK = ('-- DMS_STARTUP_BEGIN\nhl.env("QT_QPA_PLATFORM", "wayland;xcb")\n\nhl.on("hyprland.start", function()\n'
                  '\thl.exec_cmd("dms run")\nend)\n-- DMS_STARTUP_END\n')

    def hypr_baum():
        heim, sich = baum("hyprland")
        baeume.datei(heim, ".config/hypr/hyprland.lua", lies(heim, ".config/hypr/hyprland.lua") + STARTBLOCK)
        baeume.datei(heim, ".config/hypr/hyprland.conf",
                     "source = ~/.config/hypr/alpe.conf\nsource = ~/.config/hypr/dms/extra.conf\nexec-once = dms run\n")
        baeume.datei(heim, ".config/hypr/dms/profiles/buero.lua", "-- Profil (Testbaum)\nrequire(\"dms.outputs\")\n")
        baeume.datei(heim, ".config/hypr/dms/extra.conf", "bind = SUPER, Q, killactive\n")
        return heim, sich

    heim, sich = hypr_baum()
    st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
    lua_vorher, conf_vorher = lies(heim, ".config/hypr/hyprland.lua"), lies(heim, ".config/hypr/hyprland.conf")
    pr = lauf(heim, "Hyprland", "--check")
    gleich_probe = baeume.unterschiede(st0, baeume.stand(heim)) == []
    r = lauf(heim, "Hyprland")
    hp = hypr_plan(heim)
    st1 = baeume.stand(heim)
    check(pr.returncode == 0 and gleich_probe and "~/.config/hypr/dms/binds.lua → ~/.config/hypr/alpe/binds.lua" in pr.stdout
          and "«require(\"dms.colors\")» → «require(\"alpe.colors\")»" in pr.stdout
          and "älteste hyprland.lua vor Alpe: ~/.config/hypr/.dms-backups/2026-09-01_08-00-00/hyprland.lua" in pr.stdout
          and "Umlenkung wird entfernt" in pr.stdout
          and "Hinweis: ~/.config/hypr/hyprland.lua: Start der Shell von 1.0 auskommentiert" in pr.stdout,
          "F1.8a: Probelauf nennt Kopien, umgeschriebene Verweise, die Umlenkung und die älteste hyprland.lua; ändert "
          "nichts (auch keine Zeiten)", pr.stdout[-1500:])
    check(r.returncode == 0 and juengstes(heim)["schritte"].get("hyprland", {}).get("status") == "fertig"
          and lies(heim, ".config/hypr/alpe/binds.lua") == bl_neu(heim)
          and lies(heim, ".config/hypr/alpe/profiles/buero.lua") == "-- Profil (Testbaum)\nrequire(\"alpe.outputs\")\n"
          and not os.path.lexists(os.path.join(heim, ".config/hypr/alpe/binds-user.lua.vor-umzug"))
          and 'require("alpe.binds")' in lies(heim, ".config/hypr/hyprland.lua") and "dms." not in lies(heim, ".config/hypr/hyprland.lua")
          and '\t-- alpe-umzug 1.1: hl.exec_cmd("dms run")\n' in lies(heim, ".config/hypr/hyprland.lua")
          and "Hinweis: ~/.config/hypr/hyprland.lua: Start der Shell von 1.0 auskommentiert" in r.stdout
          and lies(heim, ".config/hypr/hyprland.lua.vor-alpe-1.1") == lua_vorher
          and lies(heim, ".config/hypr/hyprland.conf") == "# alpe-umzug 1.1: source = ~/.config/hypr/alpe.conf\n"
              "source = ~/.config/hypr/alpe/extra.conf\n# alpe-umzug 1.1: exec-once = dms run\n"
          and not os.path.lexists(os.path.join(heim, ".config/hypr/alpe.conf"))
          and hp.get("aelteste") == ".config/hypr/.dms-backups/2026-09-01_08-00-00/hyprland.lua"
          and lies(heim, BL_ALT).splitlines()[0] == SPERRZEILE
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == []
          and umzug_unterschiede(st0, st1, heim) == [],
          "F1.8a: hypr/dms/ → hypr/alpe/ (auch Unterordner, ohne die *.vor-umzug darin), Verweise in hyprland.lua/.conf "
          "umgeschrieben mit *.vor-alpe-1.1, Umlenkung und exec-once auskommentiert, alpe.conf weg (im Archiv), älteste "
          "hyprland.lua im Protokoll; hypr/dms/ bleibt; .dms-backups und *.vor-alpe unverändert (Auftrag 1.4)",
          r.stdout[-1500:] + str(umzug_unterschiede(st0, st1, heim)) + str(baeume.unterschiede(st_sich, baeume.stand(heim, sich))))
    zweiter = lauf(heim, "Hyprland")
    check(zweiter.returncode == 0 and baeume.unterschiede(st1, baeume.stand(heim)) == [],
          "F1.8a: ein zweiter Lauf ändert nichts", zweiter.stdout[-600:] + str(baeume.unterschiede(st1, baeume.stand(heim))))
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(zr.returncode == 0 and nach_rueckweg(st0, heim) == [] and lies(heim, ".config/hypr/hyprland.lua") == lua_vorher
          and lies(heim, ".config/hypr/hyprland.conf") == conf_vorher and lies(heim, BL_ALT).splitlines()[0] == SPERRZEILE
          and not os.path.lexists(os.path.join(heim, ".config/hypr/alpe"))
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
          "F1.8a: Rückweg – Verweise zurück, Kopien und hypr/alpe/ weg, alpe.conf aus dem Archiv; die Zeile mit dem "
          "Sperrbefehl in binds.lua genau die alte; Sicherungen unverändert (Auftrag 1.4)",
          zr.stdout[-1200:] + str(nach_rueckweg(st0, heim)))
    shutil.rmtree(heim, ignore_errors=True)

    # Kollisionen (7.4 Schritt 2): hypr/alpe/ gibt es schon (Alpe 1.1 lief einmal vor dem Umzug)
    heim, sich = hypr_baum()
    baeume.datei(heim, ".config/hypr/alpe/colors.lua", "-- Farben von 1.1\n")                     # erzeugt: 1.1 gewinnt
    baeume.datei(heim, ".config/hypr/alpe/binds-user.lua", "-- eigene von 1.1\n")                 # von Hand: 1.0 gewinnt
    baeume.datei(heim, ".config/hypr/alpe/extra.conf", lies(heim, ".config/hypr/dms/extra.conf"))   # gleich
    baeume.datei(heim, ".config/hypr/alpe/layout.lua.vor-umzug", "-- Sicherung (Testbaum)\n")    # fremde Sicherung
    st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich + [".config/hypr/alpe/layout.lua.vor-umzug"])
    r = lauf(heim, "Hyprland")
    hp = hypr_plan(heim)
    faelle = {e["ziel"].rsplit("/", 1)[1]: e["fall"] for e in hp.get("kopien", []) if "/alpe/" in e["ziel"] and "/profiles/" not in e["ziel"]}
    check(r.returncode == 0 and faelle.get("colors.lua") == "bleibt" and faelle.get("binds-user.lua") == "ersetzen"
          and faelle.get("extra.conf") == "gleich" and faelle.get("layout.lua") == "neu"
          and lies(heim, ".config/hypr/alpe/colors.lua") == "-- Farben von 1.1\n"
          and lies(heim, ".config/hypr/alpe/binds-user.lua")
          == lies(heim, ".config/hypr/dms/binds-user.lua").replace("dms screenshot", "alpe-dienst screenshot")   # F1.8b
          and lies(heim, ".config/hypr/alpe/binds-user.lua.vor-umzug") == "-- eigene von 1.1\n"
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich + [".config/hypr/alpe/layout.lua.vor-umzug"])) == []
          and umzug_unterschiede(st0, baeume.stand(heim), heim) == [],
          "F1.8a: Kollisionen – erzeugte Datei von 1.1 bleibt, von Hand gepflegte aus 1.0 gewinnt (1.1 als *.vor-umzug "
          "daneben), gleiche bleibt; eine bestehende *.vor-umzug wird nie überschrieben", r.stdout[-1200:] + str(faelle)
          + str(umzug_unterschiede(st0, baeume.stand(heim), heim)))
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(zr.returncode == 0 and lies(heim, ".config/hypr/alpe/binds-user.lua") == "-- eigene von 1.1\n"
          and lies(heim, ".config/hypr/alpe/colors.lua") == "-- Farben von 1.1\n" and nach_rueckweg(st0, heim) == [],
          "F1.8a: Rückweg – die ersetzte Datei von 1.1 kommt aus ihrer *.vor-umzug zurück (die bleibt), die übrigen "
          "bleiben", zr.stdout[-800:] + str(nach_rueckweg(st0, heim)))
    shutil.rmtree(heim, ignore_errors=True)

    # Auftrag 1.4, Punkt 2.2: Abbruch an jeder Stelle des Schritts, dann fortgesetzt; danach Rückweg; Sicherungen jedes Mal
    # unverändert, keine Temp-Reste
    stellen8, stellen8r = 0, 0
    for n in range(1, 500):
        heim, sich = hypr_baum()
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        ab = lauf(heim, "Hyprland", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        hp = hypr_plan(heim)
        try:
            status = juengstes(heim)["schritte"].get("hyprland", {}).get("status")
        except (OSError, ValueError):
            status = None
        if not hp or status == "fertig":
            shutil.rmtree(heim, ignore_errors=True)
            continue
        stellen8 += 1
        sich_ab = baeume.unterschiede(st_sich, baeume.stand(heim, sich))
        if n % 2:
            fort = lauf(heim, "Hyprland")
            reste = [x for o in (".config/hypr", ".config/hypr/alpe") if os.path.isdir(os.path.join(heim, o))
                     for x in os.listdir(os.path.join(heim, o)) if x.endswith(".neu")]
            check(ab.returncode == 99 and fort.returncode == 0 and sich_ab == []
                  and lies(heim, ".config/hypr/alpe/binds.lua") == bl_neu(heim) and not reste
                  and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
                  "F1.8a: Abbruch an Stelle %d, dann fortgesetzt – fertig, keine Temp-Reste, Sicherungen unverändert" % n,
                  ab.stdout[-300:] + fort.stdout[-300:] + str(sich_ab) + str(reste))
        else:
            stellen8r += 1
            zr = lauf(heim, "Hyprland", "--zurueck")
            check(ab.returncode == 99 and zr.returncode == 0 and sich_ab == [] and nach_rueckweg(st0, heim) == []
                  and lies(heim, BL_ALT).splitlines()[0] == SPERRZEILE
                  and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
                  "F1.8a: Abbruch an Stelle %d, dann Rückweg – Baum wie vorher, Sperrzeile alt, Sicherungen unverändert" % n,
                  ab.stdout[-300:] + zr.stdout[-300:] + str(nach_rueckweg(st0, heim)))
        shutil.rmtree(heim, ignore_errors=True)
    check(stellen8 >= 20 and stellen8r >= 10, "F1.8a: Abbruchstellen im Schritt «Hyprland» erzwungen: %d (davon %d mit "
          "Rückweg)" % (stellen8, stellen8r))
    stellen8z = 0
    for n in range(1, 500):
        heim, sich = hypr_baum()
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        lauf(heim, "Hyprland")
        ab = lauf(heim, "Hyprland", "--zurueck", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        stellen8z += 1
        fort = lauf(heim, "Hyprland", "--zurueck")
        check(ab.returncode == 99 and fort.returncode == 0 and nach_rueckweg(st0, heim) == []
              and lies(heim, BL_ALT).splitlines()[0] == SPERRZEILE
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.8a/Hyprland, Rückweg mit Abbruch an Stelle %d: fortgesetzt, Baum wie vorher, Sicherungen unverändert" % n,
              ab.stdout[-300:] + fort.stdout[-300:] + str(nach_rueckweg(st0, heim)))
        shutil.rmtree(heim, ignore_errors=True)
    check(stellen8z >= 20, "F1.8a: Abbruchstellen im Rückweg unter Hyprland erzwungen: %d" % stellen8z)

    # KDE: der Schritt tut nichts
    heim, sich = baum("kde")
    st0 = baeume.stand(heim)
    r = lauf(heim, "KDE")
    check(r.returncode == 0 and hypr_plan(heim) == {"system": "kde"}
          and not os.path.lexists(os.path.join(heim, ".config/hypr/alpe")),
          "F1.8a: unter KDE tut der Schritt «Hyprland» nichts", r.stdout[-400:])
    shutil.rmtree(heim, ignore_errors=True)

    # N4: 1.0 startete ohne systemd (kein wants-Verweis auf dms.service) → die Startzeile wird «alpe start», sonst
    # startete nach dem Umzug keine Shell
    heim, sich = hypr_baum()
    for o in os.listdir(os.path.join(heim, ".config/systemd/user")):
        if o.endswith(".wants") and os.path.lexists(os.path.join(heim, ".config/systemd/user", o, "dms.service")):
            os.remove(os.path.join(heim, ".config/systemd/user", o, "dms.service"))
    st0 = baeume.stand(heim)
    r = lauf(heim, "Hyprland")
    check(r.returncode == 0 and '\thl.exec_cmd("alpe start")\n' in lies(heim, ".config/hypr/hyprland.lua")
          and "exec-once = alpe start" in lies(heim, ".config/hypr/hyprland.conf")
          and "Start der Shell von 1.0 → «alpe start» (1.0 startete ohne systemd)" in r.stdout
          and "alpe systemd enable" not in r.stdout
          and "die Shell startet über «alpe start» in der Hyprland-Konfiguration" in r.stdout,
          "F1.8a, N4 und M1: ohne systemd-Start von 1.0 wird die Startzeile «alpe start» (sonst keine Shell nach dem "
          "Umzug); «Dienste» rät dann nicht zusätzlich zu «alpe systemd enable» (sonst zwei Shells)", r.stdout[-1500:])
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(zr.returncode == 0 and nach_rueckweg(st0, heim) == [], "F1.8a, N4: Rückweg danach – Baum wie vorher",
          zr.stdout[-600:] + str(nach_rueckweg(st0, heim)))
    shutil.rmtree(heim, ignore_errors=True)

    # N2: hypr/dms ist ein Verweis bzw. fehlt – nichts kopiert, Verweise auf hypr/dms/ bleiben und werden genannt
    for fall in ("verweis", "fehlt"):
        heim, sich = hypr_baum()
        alt = os.path.join(heim, ".config/hypr/dms")
        if fall == "verweis":
            os.rename(alt, os.path.join(heim, "dotfiles-hypr-dms"))
            os.symlink(os.path.join(heim, "dotfiles-hypr-dms"), alt)
        else:
            shutil.rmtree(alt)
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, [s for s in sich if os.path.lexists(os.path.join(heim, s))])
        r = lauf(heim, "Hyprland")
        lua = lies(heim, ".config/hypr/hyprland.lua")
        check(r.returncode == 0 and 'require("dms.binds")' in lua and 'require("alpe.' not in lua
              and not os.path.lexists(os.path.join(heim, ".config/hypr/alpe"))
              and "fehlt in hypr/alpe/" in r.stdout and (fall == "fehlt" or "ist ein Verweis (auf" in r.stdout),
              "F1.8a, N2: hypr/dms %s – keine Einbindung ohne Ziel, genannt" % ("als Verweis" if fall == "verweis" else "fehlt"),
              r.stdout[-1200:])
        zr = lauf(heim, "Hyprland", "--zurueck")
        check(zr.returncode == 0 and nach_rueckweg(st0, heim) == [],
              "F1.8a, N2 (%s): Rückweg – Baum wie vorher" % fall, zr.stdout[-600:] + str(nach_rueckweg(st0, heim)))
        shutil.rmtree(heim, ignore_errors=True)

    # N3 / B3 (b): hyprland.conf ist ein Verweis – nicht umgeschrieben, genannt; alpe.conf bleibt, weil sie dort
    # eingebunden ist
    heim, sich = hypr_baum()
    conf = os.path.join(heim, ".config/hypr/hyprland.conf")
    os.rename(conf, os.path.join(heim, "dotfiles-hyprland.conf"))
    os.symlink(os.path.join(heim, "dotfiles-hyprland.conf"), conf)
    conf_vorher = lies(heim, "dotfiles-hyprland.conf")
    st0 = baeume.stand(heim)
    r = lauf(heim, "Hyprland")
    check(r.returncode == 0 and lies(heim, "dotfiles-hyprland.conf") == conf_vorher and os.path.islink(conf)
          and os.path.isfile(os.path.join(heim, ".config/hypr/alpe.conf"))
          and "hyprland.conf ist ein Verweis (auf" in r.stdout and "alpe.conf bleibt: eine Datei, die nicht umgeschrieben wird" in r.stdout
          and not os.path.lexists(conf + ".vor-alpe-1.1"),
          "F1.8a, N3: eine Konfigurationsdatei als Verweis wird nicht umgeschrieben, sondern genannt; die Umlenkung, die "
          "sie einbindet, bleibt (keine Einbindung ohne Ziel)", r.stdout[-1200:])
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(zr.returncode == 0 and nach_rueckweg(st0, heim) == [], "F1.8a, N3: Rückweg – Baum wie vorher",
          zr.stdout[-600:] + str(nach_rueckweg(st0, heim)))
    shutil.rmtree(heim, ignore_errors=True)

    # N5: Bytes – CRLF, kein UTF-8; «ersetzen» und Umschreiben behalten Zeilenenden; Rückweg stellt die Bytes her
    heim, sich = hypr_baum()
    crlf = b'hl.bind("SUPER + P", hl.dsp.exec_cmd("grim"))\r\nrequire("dms.binds")\r\n'
    baeume.datei(heim, ".config/hypr/dms/binds-user.lua", crlf)
    baeume.datei(heim, ".config/hypr/dms/bild.bin", b"\xff\xfe\x00dms\x80hypr/dms/\n")
    baeume.datei(heim, ".config/hypr/alpe/binds-user.lua", b"-- von 1.1\r\n\xe4\r\n")     # kein UTF-8, CRLF
    baeume.datei(heim, ".config/hypr/hyprland.conf", b"source = ~/.config/hypr/dms/extra.conf\r\nexec-once = waybar\r\n")
    st0 = baeume.stand(heim)
    r = lauf(heim, "Hyprland")

    def roh(rel_pfad):
        with open(os.path.join(heim, rel_pfad), "rb") as handle:
            return handle.read()
    check(r.returncode == 0 and roh(".config/hypr/alpe/binds-user.lua") == crlf.replace(b'"dms.binds"', b'"alpe.binds"')
          and roh(".config/hypr/alpe/binds-user.lua.vor-umzug") == b"-- von 1.1\r\n\xe4\r\n"
          and roh(".config/hypr/alpe/bild.bin") == b"\xff\xfe\x00dms\x80hypr/dms/\n"
          and roh(".config/hypr/hyprland.conf") == b"source = ~/.config/hypr/alpe/extra.conf\r\nexec-once = waybar\r\n",
          "F1.8a, N5: Kopien und Ersetzungen Byte für Byte (CRLF bleibt, Nicht-UTF-8 unverändert kopiert)", r.stdout[-800:])
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(zr.returncode == 0 and roh(".config/hypr/alpe/binds-user.lua") == b"-- von 1.1\r\n\xe4\r\n"
          and roh(".config/hypr/hyprland.conf") == b"source = ~/.config/hypr/dms/extra.conf\r\nexec-once = waybar\r\n"
          and nach_rueckweg(st0, heim) == [],
          "F1.8a, N5: Rückweg stellt die Bytes her (auch die ersetzte Datei von 1.1)", zr.stdout[-600:] + str(nach_rueckweg(st0, heim)))
    shutil.rmtree(heim, ignore_errors=True)

    # N6: ein Unterordner in hypr/dms/ als Verweis wird genannt, nicht kopiert; ein Zielordner in hypr/alpe/ als Verweis
    # lässt den Schritt «wartet» anhalten (Nr. 153 (5)), ohne etwas zu schreiben
    heim, sich = hypr_baum()
    os.makedirs(os.path.join(heim, "fremd"))          # ein Ordner (ein gebrochener Verweis zählt als Datei-Verweis)
    os.symlink(os.path.join(heim, "fremd"), os.path.join(heim, ".config/hypr/dms/themen"))
    r = lauf(heim, "Hyprland")
    check(r.returncode == 0 and "Ordner-Verweis ~/.config/hypr/dms/themen: nicht kopiert" in r.stdout
          and not os.path.lexists(os.path.join(heim, ".config/hypr/alpe/themen")),
          "F1.8a, N6: Ordner-Verweis in hypr/dms/ genannt, nicht kopiert", r.stdout[-800:])
    shutil.rmtree(heim, ignore_errors=True)
    heim, sich = hypr_baum()
    os.makedirs(os.path.join(heim, "anderswo"))
    os.makedirs(os.path.join(heim, ".config/hypr/alpe"))
    os.symlink(os.path.join(heim, "anderswo"), os.path.join(heim, ".config/hypr/alpe/profiles"))
    r = lauf(heim, "Hyprland")
    check(r.returncode != 0 and "wartet" in r.stdout and os.listdir(os.path.join(heim, "anderswo")) == []
          and hypr_plan(heim) == {},
          "F1.8a, N6: ein Zielordner in hypr/alpe/ als Verweis – der Schritt wartet, schreibt nicht hindurch", r.stdout[-800:])
    shutil.rmtree(heim, ignore_errors=True)

    # M1: alpe.service war schon eingeschaltet (kein dms.service) – die Startzeile von 1.0 wird auskommentiert
    heim, sich = hypr_baum()
    sd = os.path.join(heim, ".config/systemd/user")
    for o in os.listdir(sd):
        if o.endswith(".wants") and os.path.lexists(os.path.join(sd, o, "dms.service")):
            os.remove(os.path.join(sd, o, "dms.service"))
            os.symlink("/usr/lib/systemd/user/alpe.service", os.path.join(sd, o, "alpe.service"))
    r = lauf(heim, "Hyprland")
    check(r.returncode == 0 and '\t-- alpe-umzug 1.1: hl.exec_cmd("dms run")\n' in lies(heim, ".config/hypr/hyprland.lua")
          and "alpe start" not in lies(heim, ".config/hypr/hyprland.lua"),
          "F1.8a, M1: ist alpe.service schon eingeschaltet, wird die Startzeile von 1.0 auskommentiert (ein Startweg)",
          r.stdout[-800:])
    shutil.rmtree(heim, ignore_errors=True)

    # M2: ein Verweis auf den Ordner hypr/dms (ohne Schrägstrich) nur, wenn hypr/alpe danach da ist
    tm2 = werkzeug_code(baum("kde")[0], "print(json.dumps([u.hypr_zeile_neu(z, False, u._hypr_ziel_da(p))[0] for z, p in %r]))\n"
                        % [("source = ~/.config/hypr/dms", {"alpe_inhalt": [], "alpe_ordner": False}),
                           ("source = ~/.config/hypr/dms", {"alpe_inhalt": ["a.conf"], "alpe_ordner": True})])
    check(tm2.returncode == 0 and json.loads(tm2.stdout) == ["source = ~/.config/hypr/dms", "source = ~/.config/hypr/alpe"],
          "F1.8a, M2: «hypr/dms» ohne Schrägstrich nur umgeschrieben, wenn hypr/alpe danach da ist", tm2.stdout + tm2.stderr)

    # M3: eine Datei unter hypr/, die kein UTF-8 ist und alpe.conf einbindet, bzw. ein gebrochener Verweis – alpe.conf bleibt
    for fall in ("utf8", "gebrochen"):
        heim, sich = hypr_baum()
        if fall == "utf8":
            baeume.datei(heim, ".config/hypr/hyprland.conf", b"# \xe4\nsource = ~/.config/hypr/alpe.conf\n")
        else:
            os.remove(os.path.join(heim, ".config/hypr/hyprland.conf"))
            os.symlink(os.path.join(heim, "weg.conf"), os.path.join(heim, ".config/hypr/hyprland.conf"))
        r = lauf(heim, "Hyprland")
        check(r.returncode == 0 and os.path.isfile(os.path.join(heim, ".config/hypr/alpe.conf"))
              and "alpe.conf bleibt" in r.stdout
              and ("kein UTF-8" in r.stdout if fall == "utf8" else "gebrochener Verweis" in r.stdout),
              "F1.8a, M3: alpe.conf bleibt, wenn eine nicht umschreibbare Datei sie einbinden könnte (%s)" % fall,
              r.stdout[-800:])
        shutil.rmtree(heim, ignore_errors=True)

    # M4: Hinweise auch aus den Kopien (eine Startzeile in hypr/dms/extra.conf)
    heim, sich = hypr_baum()
    baeume.datei(heim, ".config/hypr/dms/extra.conf", "exec-once = dms run\n")
    pr = lauf(heim, "Hyprland", "--check")
    r = lauf(heim, "Hyprland")
    h = "Hinweis: ~/.config/hypr/dms/extra.conf: Start der Shell von 1.0 auskommentiert"
    check(pr.returncode == 0 and r.returncode == 0 and h in pr.stdout and h in r.stdout and r.stdout.count(h) == 1
          and lies(heim, ".config/hypr/alpe/extra.conf") == "# alpe-umzug 1.1: exec-once = dms run\n",
          "F1.8a, M4: Hinweise aus den Kopien im Probelauf und in der Ausgabe, ohne Doppelte", r.stdout[-800:])
    shutil.rmtree(heim, ignore_errors=True)

    # ==== F1.8b: Befehle, IPC-Ziele, Layer, Umgebung, eigene Regeln (Plan 7.4 Schritt 6, Tabelle; Nr. 44, 68, 75) ========
    tb8 = werkzeug_code(baum("kde")[0], "for z in %r:\n    print(json.dumps(u.hypr_befehle_neu(z), ensure_ascii=False))\n" % [
        'hl.bind("SUPER + L", hl.dsp.exec_cmd("dms ipc call lock lock"))', "bind = SUPER, W, exec, dms ipc call dankdash wallpaper",
        "on-timeout = dms ipc call lock lock", 'hl.layer_rule({ match = { namespace = "^dms:.*" }, no_anim = true })',
        "layerrule = noanim, dms:dankisland", "layerrule = noanim, dms-screenshot", "layer_rule = blur, dms-colorpicker",
        "env = ALPE_DANKBAR_LAYER,overlay", 'hl.env("ALPE_DANKISLAND_LAYER", "top")', "-- DMS-RULE: id=dms_rule_3, name=Rechner",
        "-- DMS-RULE: id=dms-window-opaque, name=Deckend", '-- ein Kommentar mit "dms ipc call lock lock"',
        "bind = SUPER, D, exec, xdg-open dms://settings", "exec = dms kill", "windowrule = float, class:dms-screenshot-tool"])
    erg8 = [json.loads(z) for z in tb8.stdout.splitlines()] if tb8.returncode == 0 else []
    check([e[0] for e in erg8] == [
        'hl.bind("SUPER + L", hl.dsp.exec_cmd("alpe-dienst ipc call lock lock"))',
        "bind = SUPER, W, exec, alpe-dienst ipc call dash toggle wallpaper", "on-timeout = alpe-dienst ipc call lock lock",
        'hl.layer_rule({ match = { namespace = "^alpe:.*" }, no_anim = true })', "layerrule = noanim, alpe:island",
        "layerrule = noanim, alpe:screenshot", "layer_rule = blur, alpe:eyedropper", "env = ALPE_BAR_LAYER,overlay",
        'hl.env("ALPE_ISLAND_LAYER", "top")', "-- ALPE-RULE: id=alpe_rule_3, name=Rechner",
        "-- ALPE-RULE: id=alpe-window-opaque, name=Deckend", '-- ein Kommentar mit "dms ipc call lock lock"',
        "bind = SUPER, D, exec, xdg-open dms://settings", "exec = dms kill", "windowrule = float, class:dms-screenshot-tool"]
          and erg8[12][1] and erg8[13][1],
          "F1.8b: Tabelle 7.4 – ipc und Unterbefehle, dankdash, Layer nur in layerrule/layer_rule, Ebenen-Variablen, "
          "Regelköpfe und IDs (Nr. 68); Kommentare, dms:// und «dms kill» bleiben (mit Hinweis), Fremdes bleibt",
          tb8.stdout + tb8.stderr)

    def hypr_baum_b():
        heim, sich = hypr_baum()
        baeume.datei(heim, ".config/hypr/hyprland.lua", lies(heim, ".config/hypr/hyprland.lua")
                     + 'hl.layer_rule({ match = { namespace = "^dms:.*" }, no_anim = true })\n')
        return heim, sich

    heim, sich = hypr_baum_b()
    st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
    idle_vorher, env_vorher = lies(heim, ".config/hypr/hypridle.conf"), lies(heim, ".config/environment.d/alpe-ebenen.conf")
    regeln_alt = lies(heim, ".config/hypr/dms/windowrules.lua")
    pr = lauf(heim, "Hyprland", "--check")
    gleich_probe = baeume.unterschiede(st0, baeume.stand(heim)) == []
    r = lauf(heim, "Hyprland")
    wr = lies(heim, ".config/hypr/alpe/windowrules.lua")
    check(pr.returncode == 0 and gleich_probe
          and 'in ~/.config/hypr/alpe/binds.lua: «hl.bind("SUPER + L", hl.dsp.exec_cmd("dms ipc call lock lock"))» → '
              '«hl.bind("SUPER + L", hl.dsp.exec_cmd("alpe-dienst ipc call lock lock"))»' in pr.stdout
          and "~/.config/environment.d/alpe-ebenen.conf: «ALPE_DANKBAR_LAYER=top» → «ALPE_BAR_LAYER=top»" in pr.stdout,
          "F1.8b: Probelauf nennt die umgeschriebenen Befehle in den Kopien und in den Dateien; ändert nichts", pr.stdout[-2000:])
    check(r.returncode == 0 and lies(heim, ".config/hypr/alpe/binds.lua") == bl_neu(heim)
          and lies(heim, ".config/hypr/alpe/binds-user.lua") == 'hl.bind("SUPER + P", hl.dsp.exec_cmd("alpe-dienst screenshot full"))\n'
          and lies(heim, ".config/hypr/hypridle.conf") == idle_vorher.replace("dms ipc", "alpe-dienst ipc")
          and lies(heim, ".config/hypr/hypridle.conf.vor-alpe-1.1") == idle_vorher
          and lies(heim, ".config/environment.d/alpe-ebenen.conf") == "ALPE_BAR_LAYER=top\n"
          and lies(heim, ".config/environment.d/alpe-ebenen.conf.vor-alpe-1.1") == env_vorher
          and '"^alpe:.*"' in lies(heim, ".config/hypr/hyprland.lua")
          and "-- ALPE-RULE: id=alpe_rule_1, name=Rechner" in wr and "id=alpe-floating-windows" in wr and "DMS-RULE" not in wr
          and lies(heim, ".config/hypr/dms/windowrules.lua") == regeln_alt
          and lies(heim, BL_ALT).splitlines()[0] == SPERRZEILE
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == []
          and umzug_unterschiede(st0, baeume.stand(heim), heim) == [],
          "F1.8b: Befehle und IPC-Ziele in den Kopien (B2 zu F1.8a, (a)) und in hypridle.conf (mit *.vor-alpe-1.1), "
          "Layer, environment.d, eigene Regeln ALPE-RULE; hypr/dms/ unverändert (Sperrzeile alt); Sicherungen gleich",
          r.stdout[-1500:] + str(umzug_unterschiede(st0, baeume.stand(heim), heim)))
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(zr.returncode == 0 and nach_rueckweg(st0, heim) == [] and lies(heim, ".config/hypr/hypridle.conf") == idle_vorher
          and lies(heim, ".config/environment.d/alpe-ebenen.conf") == env_vorher
          and lies(heim, BL_ALT).splitlines()[0] == SPERRZEILE and not os.path.lexists(os.path.join(heim, ".config/hypr/alpe"))
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
          "F1.8b: Rückweg – Befehle in hypridle.conf und environment.d zurück, Kopien weg; die Zeile mit dem Sperrbefehl in "
          "binds.lua (hypr/dms/) genau die alte, die umgeschriebene Kopie weg; Sicherungen unverändert (Auftrag 1.4)",
          zr.stdout[-1200:] + str(nach_rueckweg(st0, heim)))
    shutil.rmtree(heim, ignore_errors=True)

    # 7.7: eine nach dem Umzug angelegte Regel kommt im aktuellen Stand als DMS-RULE nach hypr/dms/ zurück; mit Abbrüchen
    stellen8b = 0
    for n in range(0, 300):
        heim, sich = hypr_baum_b()
        st_sich = baeume.stand(heim, sich)
        regeln_alt = lies(heim, ".config/hypr/dms/windowrules.lua")
        lauf(heim, "Hyprland")
        wr = lies(heim, ".config/hypr/alpe/windowrules.lua") + \
            '\n-- ALPE-RULE: id=alpe_rule_2, name=Neu\nhl.window_rule({ match = { class = "neu" }, float = true })\n'
        baeume.datei(heim, ".config/hypr/alpe/windowrules.lua", wr)
        ab = lauf(heim, "Hyprland", "--zurueck", extra={"ALPE_UMZUG_ABBRUCH": str(n)} if n else None)
        if n and ab.returncode == 0:
            break
        zr = lauf(heim, "Hyprland", "--zurueck") if n else ab
        dms_wr = lies(heim, ".config/hypr/dms/windowrules.lua")
        check(zr.returncode == 0 and "-- DMS-RULE: id=dms_rule_2, name=Neu" in dms_wr and "-- DMS-RULE: id=dms_rule_1, name=Rechner"
              in dms_wr and "ALPE-RULE" not in dms_wr and "id=dms-floating-windows" in dms_wr
              and lies(heim, ".config/hypr/dms/windowrules.lua.vor-alpe-1.1") == regeln_alt
              and lies(heim, ".config/hypr/alpe/windowrules.lua") == wr
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.8b, 7.7: Regeln im aktuellen Stand zurück nach hypr/dms/ (ALPE-RULE → DMS-RULE samt IDs, die Datei von 1.0 "
              "als *.vor-alpe-1.1), die geänderte Kopie bleibt%s" % (" – Abbruch an Stelle %d im Rückweg, fortgesetzt" % n if n else ""),
              (ab.stdout[-300:] if n else "") + zr.stdout[-600:])
        if n:
            stellen8b += 1
        shutil.rmtree(heim, ignore_errors=True)
    check(stellen8b >= 10, "F1.8b: Abbruchstellen im Rückweg mit Regeln erzwungen: %d" % stellen8b)

    # P1, P5 (Auflagen zu F1.8b): Ereignis dms:geometry; Pfad zu dms in einer Lua-Verkettung bleibt
    tp = werkzeug_code(baum("kde")[0], "print(json.dumps([u.hypr_befehle_neu(%r), u.hypr_befehle_neu(%r), "
                       "u.hypr_zeile_neu(%r, True, None, False), u.hypr_zeile_neu(%r, True, None, True)], ensure_ascii=False))\n" % (
                           'hl.bind("SUPER + SHIFT + left", hl.dsp.event("dms:geometry"))',
                           'hl.bind("SUPER + L", hl.dsp.exec_cmd(os.getenv("HOME") .. "/.local/bin/dms ipc call lock lock"))',
                           '\thl.exec_cmd(os.getenv("HOME") .. "/.local/bin/dms run")',
                           '\thl.exec_cmd(os.getenv("HOME") .. "/.local/bin/dms run")'))
    tpe = json.loads(tp.stdout) if tp.returncode == 0 else []
    check(len(tpe) == 4 and tpe[0][0] == 'hl.bind("SUPER + SHIFT + left", hl.dsp.event("alpe:geometry"))'
          and tpe[1][0] == 'hl.bind("SUPER + L", hl.dsp.exec_cmd(os.getenv("HOME") .. "/.local/bin/dms ipc call lock lock"))'
          and "Lua-Verkettung" in tpe[1][1][0]
          and tpe[2][0] == '\thl.exec_cmd(os.getenv("HOME") .. "/.local/bin/dms run")' and "Lua-Verkettung" in tpe[2][1]
          and tpe[3][0] == '\t-- alpe-umzug 1.1: hl.exec_cmd(os.getenv("HOME") .. "/.local/bin/dms run")',
          "F1.8b, P1/P5: hl.dsp.event(\"dms:geometry\") → alpe:geometry; ein Pfad zu dms in einer Lua-Verkettung bleibt (auch "
          "als Startzeile ohne systemd), wird genannt; mit systemd-Start auskommentiert", tp.stdout + tp.stderr)

    # P2: environment.d wird nach dem Hinweg ein Verweis – der Rückweg hält an, bevor er etwas ändert
    heim, sich = hypr_baum_b()
    lauf(heim, "Hyprland")
    envd = os.path.join(heim, ".config/environment.d")
    os.rename(envd, os.path.join(heim, "dotfiles-envd"))
    os.symlink(os.path.join(heim, "dotfiles-envd"), envd)
    vorher = baeume.stand(heim)
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(zr.returncode == 4 and "Rückweg angehalten, nichts geschrieben" in zr.stdout and "environment.d" in zr.stdout
          and baeume.unterschiede(vorher, baeume.stand(heim)) == []
          and lies(heim, "dotfiles-envd/alpe-ebenen.conf") == "ALPE_BAR_LAYER=top\n",
          "F1.8b, P2: ein Ordner-Verweis auf einem Weg des Rückwegs (environment.d) – der Rückweg hält an, ändert nichts",
          zr.stdout[-800:] + str(baeume.unterschiede(vorher, baeume.stand(heim))))
    shutil.rmtree(heim, ignore_errors=True)

    # P3: environment.d ist ein Verweis – gewartet wird nur, wenn dort etwas umzuschreiben ist; der Probelauf nennt es
    for umzuschreiben in (False, True):
        heim, sich = hypr_baum_b()
        envd = os.path.join(heim, ".config/environment.d")
        if not umzuschreiben:
            baeume.datei(heim, ".config/environment.d/alpe-ebenen.conf", "FOO=1\n")
        os.rename(envd, os.path.join(heim, "dotfiles-envd"))
        os.symlink(os.path.join(heim, "dotfiles-envd"), envd)
        pr = lauf(heim, "Hyprland", "--check")
        r = lauf(heim, "Hyprland")
        try:
            hs = juengstes(heim)["schritte"].get("hyprland", {}).get("status")
        except (OSError, ValueError):
            hs = None
        if umzuschreiben:
            ok = "wartet – " in pr.stdout and "environment.d" in pr.stdout and hs != "fertig" and "wartet" in r.stdout \
                and lies(heim, "dotfiles-envd/alpe-ebenen.conf") == "ALPE_DANKBAR_LAYER=top\n"
        else:
            ok = r.returncode == 0 and hs == "fertig" and "environment.d" not in pr.stdout.split("Hyprland", 1)[-1].split("Dienste")[0]
        check(ok, "F1.8b, P3: environment.d als Verweis %s – %s" % (
            ("mit Umzuschreibendem", "der Schritt wartet, der Probelauf nennt es") if umzuschreiben
            else ("ohne Umzuschreibendes", "der Schritt läuft durch")), pr.stdout[-800:] + r.stdout[-600:])
        shutil.rmtree(heim, ignore_errors=True)

    # P6: der Hinweis «startet über alpe start» nur unter Hyprland und auch, wenn die Startzeile nur in einer Kopie steht
    heim, sich = baum("hyprland")
    baeume.datei(heim, ".config/hypr/dms/extra.conf", "exec-once = dms run\n")
    sd = os.path.join(heim, ".config/systemd/user")
    for o in os.listdir(sd):
        if o.endswith(".wants") and os.path.lexists(os.path.join(sd, o, "dms.service")):
            os.remove(os.path.join(sd, o, "dms.service"))
    r = lauf(heim, "Hyprland")
    check(r.returncode == 0 and lies(heim, ".config/hypr/alpe/extra.conf") == "exec-once = alpe start\n"
          and "die Shell startet über «alpe start» in der Hyprland-Konfiguration" in r.stdout
          and "alpe systemd enable" not in r.stdout,
          "F1.8b, P6: Startzeile nur in einer Kopie (hypr/alpe/extra.conf) – kein zweiter Startweg empfohlen", r.stdout[-800:])
    shutil.rmtree(heim, ignore_errors=True)
    heim, sich = baum("kde")
    baeume.datei(heim, ".config/hypr/hyprland.conf", "exec-once = dms run\n")
    sd = os.path.join(heim, ".config/systemd/user")
    for o in os.listdir(sd):
        if o.endswith(".wants") and os.path.lexists(os.path.join(sd, o, "dms.service")):
            os.remove(os.path.join(sd, o, "dms.service"))
    r = lauf(heim, "KDE")
    check(r.returncode == 0 and "startet über «alpe start»" not in r.stdout and "alpe kde ein" in r.stdout,
          "F1.8b, P6: unter KDE gilt der Hinweis zum Einschalten (alpe kde ein), auch mit einer Hyprland-Datei im HOME",
          r.stdout[-800:])
    shutil.rmtree(heim, ignore_errors=True)

    # ==== F1.9a: Einbindungen der Ausgabedateien (Plan 7.6; Nr. 48, 50, 59) ===========================================
    te = werkzeug_code(baum("kde")[0], "for z, f, p in %r:\n    print(json.dumps(u.einbindung_zeile_neu(z, f, p)))\n" % [
        ('@import url("dank-colors.css");', r'@import', [["dank-colors.css", "alpe-colors.css"]]),
        ("/* dank-colors.css */", r'@import', [["dank-colors.css", "alpe-colors.css"]]),
        ("include dank-theme.conf", r'^\s*(?:glob)?include\s', [["dank-theme.conf", "alpe-theme.conf"]]),
        ("# include dank-theme.conf", r'^\s*(?:glob)?include\s', [["dank-theme.conf", "alpe-theme.conf"]]),
        ("include my-dank-theme.conf", r'^\s*(?:glob)?include\s', [["dank-theme.conf", "alpe-theme.conf"]]),
        ("theme = light:dankcolors,dark:dankcolors", r'^\s*theme\s*=', [["dankcolors", "alpecolors"]]),
        ("application/zip=dms-open.desktop;org.kde.ark.desktop;", None, [["dms-open.desktop", "alpe-open.desktop"]])])
    tee = [json.loads(z) for z in te.stdout.splitlines()] if te.returncode == 0 else []
    check(tee == ['@import url("alpe-colors.css");', "/* dank-colors.css */", "include alpe-theme.conf",
                  "# include dank-theme.conf", "include my-dank-theme.conf", "theme = light:alpecolors,dark:alpecolors",
                  "application/zip=alpe-open.desktop;org.kde.ark.desktop;"],
          "F1.9a: Zeilen – nur die alte Einbindung (ganzer Name, passende Zeile), Kommentare und fremde Namen bleiben",
          te.stdout + te.stderr)

    EIN = {".config/gtk-3.0/gtk.css": '@import url("alpe-colors.css");\n', ".config/gtk-4.0/gtk.css": '@import url("alpe-colors.css");\n',
           ".config/kitty/kitty.conf": "include alpe-theme.conf\ninclude alpe-tabs.conf\n",
           ".config/ghostty/config": "theme = alpecolors\n",
           ".config/alacritty/alacritty.toml": "[general]\nimport = [\"~/.config/alacritty/alpe-theme.toml\"]\n",
           ".config/mimeapps.list": "[Default Applications]\napplication/zip=alpe-open.desktop\n"}
    KOPIEN = {".config/gtk-3.0/alpe-colors.css": ".config/gtk-3.0/dank-colors.css",
              ".config/kitty/alpe-theme.conf": ".config/kitty/dank-theme.conf", ".config/kitty/alpe-tabs.conf": ".config/kitty/dank-tabs.conf",
              ".config/ghostty/themes/alpecolors": ".config/ghostty/themes/dankcolors",
              ".config/alacritty/alpe-theme.toml": ".config/alacritty/dank-theme.toml"}

    def ein_plan(heim):
        try:
            return juengstes(heim).get("schritte", {}).get("einbindungen", {}).get("plan") or {}
        except (OSError, ValueError):
            return {}

    for art, desktop in (("kde", "KDE"), ("hyprland", "Hyprland")):
        heim, sich = baum(art)
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        vorher = {p: lies(heim, p) for p in EIN}
        pr = lauf(heim, desktop, "--check")
        gleich_probe = baeume.unterschiede(st0, baeume.stand(heim)) == []
        r = lauf(heim, desktop)
        st1 = baeume.stand(heim)
        check(pr.returncode == 0 and gleich_probe
              and "kitty, ~/.config/kitty/kitty.conf: «include dank-theme.conf» → «include alpe-theme.conf»" in pr.stdout
              and "~/.config/kitty/alpe-theme.conf fehlt – als Kopie von ~/.config/kitty/dank-theme.conf angelegt" in pr.stdout
              and "~/.config/gtk-4.0/alpe-colors.css fehlt, ~/.config/gtk-4.0/dank-colors.css auch" in pr.stdout,
              "F1.9a (%s): Probelauf nennt Einbindungen, die Kopien und fehlende Ausgabedateien; ändert nichts" % art,
              pr.stdout[-2500:])
        check(r.returncode == 0 and all(lies(heim, p) == inhalt for p, inhalt in EIN.items())
              and all(lies(heim, p + ".vor-alpe-1.1") == vorher[p] for p in EIN)
              and all(lies(heim, n) == lies(heim, a) for n, a in KOPIEN.items())
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == []
              and umzug_unterschiede(st0, st1, heim) == [],
              "F1.9a (%s): Einbindungen auf alpe* (GTK, kitty, Ghostty, Alacritty, mimeapps.list) mit *.vor-alpe-1.1, fehlende "
              "Ausgabedateien als Kopie der alten; die alten bleiben; Sicherungen unverändert" % art,
              r.stdout[-1500:] + str(umzug_unterschiede(st0, st1, heim)))
        zr = lauf(heim, desktop, "--zurueck")
        check(zr.returncode == 0 and all(lies(heim, p) == vorher[p] for p in EIN)
              and not any(os.path.lexists(os.path.join(heim, n)) for n in KOPIEN) and nach_rueckweg(st0, heim) == []
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.9a (%s): Rückweg – Einbindungen wie vorher, Kopien weg, Sicherungen unverändert" % art,
              zr.stdout[-1200:] + str(nach_rueckweg(st0, heim)))
        shutil.rmtree(heim, ignore_errors=True)

    # Alpe 1.1 hat schon geschrieben bzw. schreibt die Kopie nach dem Umzug neu – sie bleibt im Rückweg
    heim, sich = baum("kde")
    baeume.datei(heim, ".config/kitty/alpe-theme.conf", "foreground #ffffff\n")
    r = lauf(heim, "KDE")
    ok_hin = r.returncode == 0 and lies(heim, ".config/kitty/alpe-theme.conf") == "foreground #ffffff\n" and \
        not [e for e in ein_plan(heim).get("neue", []) if e["ziel"] == ".config/kitty/alpe-theme.conf"]
    baeume.datei(heim, ".config/kitty/alpe-tabs.conf", "tab_bar_style fade\n")          # nach dem Umzug von 1.1 geschrieben
    zr = lauf(heim, "KDE", "--zurueck")
    check(ok_hin and zr.returncode == 0 and lies(heim, ".config/kitty/alpe-theme.conf") == "foreground #ffffff\n"
          and lies(heim, ".config/kitty/alpe-tabs.conf") == "tab_bar_style fade\n"
          and "~/.config/kitty/alpe-tabs.conf inzwischen von Alpe 1.1 geschrieben – bleibt" in zr.stdout,
          "F1.9a: eine vorhandene neue Ausgabedatei wird nicht kopiert; eine nach dem Umzug neu geschriebene Kopie bleibt im "
          "Rückweg (genannt)", r.stdout[-600:] + zr.stdout[-600:])
    shutil.rmtree(heim, ignore_errors=True)

    # gtk.css als Verweis auf die Farbdatei; kitty.conf als Verweis (nicht umgeschrieben, genannt); ohne alpe-open.desktop
    heim, sich = baum("kde")
    g4 = os.path.join(heim, ".config/gtk-4.0")
    baeume.datei(heim, ".config/gtk-4.0/dank-colors.css", "@define-color accent_color #3a7bd5;\n")
    os.remove(os.path.join(g4, "gtk.css"))
    os.symlink("dank-colors.css", os.path.join(g4, "gtk.css"))
    kc = os.path.join(heim, ".config/kitty/kitty.conf")
    os.rename(kc, os.path.join(heim, "dotfiles-kitty.conf"))
    os.symlink(os.path.join(heim, "dotfiles-kitty.conf"), kc)
    st0 = baeume.stand(heim)
    # ohne alpe-open.desktop (anderes XDG_DATA_DIRS nur hier, sonst fände Schritt 5 das Sperrpaket nicht): genannt, bleibt
    tm = werkzeug_code(heim, "os.environ['XDG_DATA_DIRS'] = %r\nprint(json.dumps(u.einbindungen_befund(), ensure_ascii=False))\n"
                       % os.path.join(heim, "leer-share"))
    bf = json.loads(tm.stdout.strip().splitlines()[-1]) if tm.returncode == 0 and tm.stdout.strip() else {}
    r = lauf(heim, "KDE")
    check(r.returncode == 0 and os.readlink(os.path.join(g4, "gtk.css")) == "alpe-colors.css"
          and lies(heim, ".config/gtk-4.0/alpe-colors.css") == "@define-color accent_color #3a7bd5;\n"
          and "kitty.conf ist ein Verweis (auf" in r.stdout and lies(heim, "dotfiles-kitty.conf") == "include dank-theme.conf\ninclude dank-tabs.conf\n"
          and any("alpe-open.desktop nicht gefunden – bleibt" in h for h in bf.get("hinweise", []))
          and not [d for d in bf.get("dateien", []) if d["datei"] == ".config/mimeapps.list"],
          "F1.9a: gtk.css als Verweis wird auf alpe-colors.css umgestellt; eine Konfiguration als Verweis wird genannt; ohne "
          "alpe-open.desktop bleibt mimeapps.list (genannt)", r.stdout[-1500:] + tm.stdout[-500:] + tm.stderr[-500:])
    link_vorher = os.readlink(os.path.join(g4, "gtk.css"))
    zr = lauf(heim, "KDE", "--zurueck")
    check(link_vorher == "alpe-colors.css" and zr.returncode == 0 and os.readlink(os.path.join(g4, "gtk.css")) == "dank-colors.css"
          and nach_rueckweg(st0, heim) == [],
          "F1.9a: Rückweg stellt den Verweis gtk.css zurück; Baum wie vorher", zr.stdout[-600:] + str(nach_rueckweg(st0, heim)))
    shutil.rmtree(heim, ignore_errors=True)

    # Punkt 2.2: Abbruch an jeder Stelle des Schritts, dann fortgesetzt bzw. zurückgenommen; Sicherungen jedes Mal gleich
    stellen9, stellen9r, n_theme = 0, 0, None
    for n in range(1, 800):
        heim, sich = baum("kde")
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        if "vor dem Anlegen von alpe-theme.conf" in ab.stdout:
            n_theme = n                                   # für Qa (unten)
        try:
            status = juengstes(heim)["schritte"].get("einbindungen", {}).get("status")
        except (OSError, ValueError):
            status = None
        if not ein_plan(heim) or status == "fertig":
            shutil.rmtree(heim, ignore_errors=True)
            continue
        stellen9 += 1
        if n % 2:
            fort = lauf(heim, "KDE")
            reste = [x for o in (".config/kitty", ".config/gtk-3.0", ".config") for x in os.listdir(os.path.join(heim, o))
                     if x.endswith(".neu")]
            check(ab.returncode == 99 and fort.returncode == 0 and all(lies(heim, p) == i for p, i in EIN.items()) and not reste
                  and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
                  "F1.9a: Abbruch an Stelle %d, dann fortgesetzt – fertig, keine Temp-Reste, Sicherungen unverändert" % n,
                  ab.stdout[-300:] + fort.stdout[-300:] + str(reste))
        else:
            stellen9r += 1
            zr = lauf(heim, "KDE", "--zurueck")
            check(ab.returncode == 99 and zr.returncode == 0 and nach_rueckweg(st0, heim) == []
                  and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
                  "F1.9a: Abbruch an Stelle %d, dann Rückweg – Baum wie vorher, Sicherungen unverändert" % n,
                  ab.stdout[-300:] + zr.stdout[-300:] + str(nach_rueckweg(st0, heim)))
        shutil.rmtree(heim, ignore_errors=True)
    check(stellen9 >= 20 and stellen9r >= 10, "F1.9a: Abbruchstellen im Schritt «Einbindungen» erzwungen: %d (davon %d mit "
          "Rückweg)" % (stellen9, stellen9r))
    stellen9z = 0
    for n in range(1, 800):
        heim, sich = baum("kde")
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        lauf(heim, "KDE")
        # Befund 3: nur ein Lauf mit umgestellten Einbindungen zählt (auf dem alten Stand gäbe es keine)
        ein_fertig = [d for d in ein_plan(heim).get("dateien", []) if d.get("status") == "fertig"]
        ab = lauf(heim, "KDE", "--zurueck", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        stellen9z += 1
        fort = lauf(heim, "KDE", "--zurueck")
        check(len(ein_fertig) >= 5 and ab.returncode == 99 and fort.returncode == 0 and nach_rueckweg(st0, heim) == []
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.9a/KDE, Rückweg mit Abbruch an Stelle %d: fortgesetzt, Baum wie vorher" % n,
              ab.stdout[-300:] + fort.stdout[-300:] + str(nach_rueckweg(st0, heim)))
        shutil.rmtree(heim, ignore_errors=True)
    check(stellen9z >= 20, "F1.9a: Abbruchstellen im Rückweg (KDE, mit Einbindungen) erzwungen: %d" % stellen9z)

    # Befund 1 (Nachbesserung 1): Alpe 1.1 macht den alten Namen zum Verweis auf den neuen (altnamen.go) – der Rückweg
    # lässt ihn nie ins Leere zeigen
    for fall in ("kopie", "von 1.1"):
        heim, sich = baum("kde")
        alt_inhalt = lies(heim, ".config/kitty/dank-theme.conf")
        lauf(heim, "KDE")
        alt, neu = os.path.join(heim, ".config/kitty/dank-theme.conf"), os.path.join(heim, ".config/kitty/alpe-theme.conf")
        if fall == "von 1.1":                                   # 1.1 schreibt dieselben Bytes neu (neuer Inode)
            baeume.datei(heim, ".config/kitty/alpe-theme.conf.tmp", alt_inhalt)
            os.replace(neu + ".tmp", neu)
        os.remove(alt)
        os.symlink("alpe-theme.conf", alt)                      # wie syncLegacyOutputs
        zr = lauf(heim, "KDE", "--zurueck")
        if fall == "kopie":
            ok = (zr.returncode == 0 and not os.path.islink(alt) and lies(heim, ".config/kitty/dank-theme.conf") == alt_inhalt
                  and not os.path.lexists(neu) and "war ein Verweis auf" in zr.stdout)
        else:
            ok = (zr.returncode == 0 and os.path.islink(alt) and os.path.isfile(neu)
                  and lies(heim, ".config/kitty/dank-theme.conf") == alt_inhalt and "inzwischen von Alpe 1.1 geschrieben" in zr.stdout)
        check(ok, "F1.9a, Befund 1 (%s): der alte Name als Verweis auf den neuen – %s" % (fall, (
            "vor dem Entfernen der Kopie wieder eine eigene Datei mit dem Inhalt" if fall == "kopie"
            else "die neue Datei bleibt (anderer Inode), der Verweis trägt")), zr.stdout[-800:])
        shutil.rmtree(heim, ignore_errors=True)

    # Befund 2: der Schritt steht nach «Dienste» – ein Ordner-Verweis bei kitty hält den Wechsel nicht auf
    heim, sich = baum("kde")
    kd = os.path.join(heim, ".config/kitty")
    os.rename(kd, os.path.join(heim, "dotfiles-kitty"))
    os.symlink(os.path.join(heim, "dotfiles-kitty"), kd)
    r = lauf(heim, "KDE")
    try:
        sch = juengstes(heim)["schritte"]
    except (OSError, ValueError):
        sch = {}
    check(sch.get("dienste", {}).get("status") == "fertig" and sch.get("einbindungen", {}).get("status") != "fertig"
          and "wartet" in r.stdout and lies(heim, "dotfiles-kitty/kitty.conf") == "include dank-theme.conf\ninclude dank-tabs.conf\n",
          "F1.9a, Befund 2: «Einbindungen» nach «Dienste» – ein Ordner-Verweis bei kitty lässt «Dienste» fertig werden, nur die "
          "Einbindungen warten", r.stdout[-800:])
    shutil.rmtree(heim, ignore_errors=True)

    # Befund 4, seit Nr. 154 (9) B2 (b): gtk.css als Verweis in einen fremden Ordner bleibt (genannt, keine Kopie dort);
    # ein Verweis in den anderen GTK-Ordner von 1.0 (gtk-3.0) wird weiter umgestellt, die Kopie entsteht neben dem
    # wirklichen Ziel. Befund 5: eine Konfiguration, die kein UTF-8 ist, wird genannt
    heim, sich = baum("kde")
    g4 = os.path.join(heim, ".config/gtk-4.0")
    baeume.datei(heim, ".config/gtk-themen/dank-colors.css", "@define-color accent_color #123456;\n")
    os.remove(os.path.join(g4, "gtk.css"))
    os.symlink("../gtk-themen/dank-colors.css", os.path.join(g4, "gtk.css"))
    baeume.datei(heim, ".config/foot/foot.ini", b"# \xe4\ninclude=~/.config/foot/dank-colors.ini\n")
    r = lauf(heim, "KDE")
    check(r.returncode == 0 and os.readlink(os.path.join(g4, "gtk.css")) == "../gtk-themen/dank-colors.css"
          and not os.path.lexists(os.path.join(heim, ".config/gtk-themen/alpe-colors.css"))
          and "Verweis auf ../gtk-themen/dank-colors.css in einem fremden Ordner – nicht umgestellt" in r.stdout
          and "foot.ini ist kein UTF-8 – nicht umgeschrieben" in r.stdout,
          "F1.9a, Befunde 4 und 5 (seit Nr. 154 (9)): GTK-Verweis in einen fremden Ordner bleibt und wird genannt, dort "
          "keine Kopie; Nicht-UTF-8 genannt", r.stdout[-1000:])
    shutil.rmtree(heim, ignore_errors=True)
    heim, sich = baum("kde")
    g4 = os.path.join(heim, ".config/gtk-4.0")
    os.remove(os.path.join(g4, "gtk.css"))
    os.symlink("../gtk-3.0/dank-colors.css", os.path.join(g4, "gtk.css"))
    r = lauf(heim, "KDE")
    check(r.returncode == 0 and os.readlink(os.path.join(g4, "gtk.css")) == "../gtk-3.0/alpe-colors.css"
          and lies(heim, ".config/gtk-3.0/alpe-colors.css") == lies(heim, ".config/gtk-3.0/dank-colors.css"),
          "F1.9a, Befund 4: GTK-Verweis in den anderen GTK-Ordner von 1.0 – umgestellt, die Kopie liegt neben dem "
          "wirklichen Ziel", r.stdout[-1000:])
    shutil.rmtree(heim, ignore_errors=True)
    heim, sich = baum("kde")
    os.remove(os.path.join(heim, ".config/gtk-3.0/gtk.css"))
    os.symlink("dank-colors.css", os.path.join(heim, ".config/gtk-3.0/gtk.css"))
    os.remove(os.path.join(heim, ".config/gtk-3.0/dank-colors.css"))
    r = lauf(heim, "KDE")
    check(r.returncode == 0 and os.readlink(os.path.join(heim, ".config/gtk-3.0/gtk.css")) == "dank-colors.css"
          and "Verweis auf dank-colors.css bleibt" in r.stdout,
          "F1.9a, Befund 4: fehlt das Ziel des GTK-Verweises (im eigenen GTK-Ordner), bleibt er (genannt) – nie ein Verweis "
          "ins Leere", r.stdout[-800:])
    shutil.rmtree(heim, ignore_errors=True)

    # Pa: eine nach P5 stehengebliebene Startzeile mit Pfad – «Dienste» nennt sie, statt «startet über alpe start»
    heim, sich = baum("hyprland")
    baeume.datei(heim, ".config/hypr/hyprland.lua", lies(heim, ".config/hypr/hyprland.lua")
                 + 'hl.on("hyprland.start", function()\n\thl.exec_cmd(os.getenv("HOME") .. "/.local/bin/dms run")\nend)\n')
    sd = os.path.join(heim, ".config/systemd/user")
    for o in os.listdir(sd):
        if o.endswith(".wants") and os.path.lexists(os.path.join(sd, o, "dms.service")):
            os.remove(os.path.join(sd, o, "dms.service"))
    r = lauf(heim, "Hyprland")
    check(r.returncode == 0 and "die Startzeile von 1.0 steht noch" in r.stdout
          and "die Shell startet über «alpe start»" not in r.stdout,
          "F1.8b, Pa: eine stehengebliebene Startzeile mit Pfad wird in «Dienste» genannt, nicht als Start von Alpe gezählt",
          r.stdout[-1000:])
    shutil.rmtree(heim, ignore_errors=True)

    # Pb: der Probelauf nennt dasselbe Warten wie der Lauf (Zielordner in hypr/alpe/ als Verweis)
    heim, sich = hypr_baum()
    os.makedirs(os.path.join(heim, "anderswo"))
    os.makedirs(os.path.join(heim, ".config/hypr/alpe"))
    os.symlink(os.path.join(heim, "anderswo"), os.path.join(heim, ".config/hypr/alpe/profiles"))
    pr = lauf(heim, "Hyprland", "--check")
    check(pr.returncode == 0 and "wartet – " in pr.stdout and "profiles" in pr.stdout,
          "F1.8b, Pb: der Probelauf nennt das Warten an einem Zielordner in hypr/alpe/ wie der Lauf", pr.stdout[-800:])
    shutil.rmtree(heim, ignore_errors=True)

    # Qa: Abbruch vor dem Anlegen der Kopie, dann schreibt 1.1 die neue Datei selbst – das Fortsetzen übernimmt sie
    heim, sich = baum("kde")
    ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n_theme)}) if n_theme else None
    if ab is not None:
        baeume.datei(heim, ".config/kitty/alpe-theme.conf", "foreground #abcdef\n")
    fort = lauf(heim, "KDE") if ab is not None else None
    zr = lauf(heim, "KDE", "--zurueck") if ab is not None else None
    check(ab is not None and ab.returncode == 99 and fort.returncode == 0
          and "alpe-theme.conf inzwischen von Alpe 1.1 geschrieben – übernommen" in fort.stdout
          and zr.returncode == 0 and lies(heim, ".config/kitty/alpe-theme.conf") == "foreground #abcdef\n"
          and [e["status"] for e in ein_plan(heim).get("neue", []) if e["ziel"] == ".config/kitty/alpe-theme.conf"] == ["vorhanden"],
          "F1.9a, Qa: nach einem Abbruch vor dem Anlegen schreibt 1.1 die neue Datei – das Fortsetzen übernimmt sie (kein "
          "Abbruch mit «entstand zwischen Planen und Kopieren»), der Rückweg lässt sie liegen (Stelle %s)" % n_theme,
          (ab.stdout[-300:] + fort.stdout[-500:] + zr.stdout[-300:]) if ab is not None else "keine Stelle gefunden")
    shutil.rmtree(heim, ignore_errors=True)

    # Qb: die Abbruchstelle «vor dem Ersetzen des Verweises» im Rückweg (alter Name als Verweis auf die Kopie)
    qb = None
    for n in range(1, 300):
        heim, sich = baum("kde")
        alt_inhalt = lies(heim, ".config/kitty/dank-theme.conf")
        lauf(heim, "KDE")
        alt = os.path.join(heim, ".config/kitty/dank-theme.conf")
        os.remove(alt)
        os.symlink("alpe-theme.conf", alt)
        ab = lauf(heim, "KDE", "--zurueck", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            shutil.rmtree(heim, ignore_errors=True)
            break
        if "vor dem Ersetzen des Verweises .config/kitty/dank-theme.conf" not in ab.stdout:
            shutil.rmtree(heim, ignore_errors=True)
            continue
        fort = lauf(heim, "KDE", "--zurueck")
        qb = (n, ab.returncode == 99 and fort.returncode == 0 and not os.path.islink(alt)
              and lies(heim, ".config/kitty/dank-theme.conf") == alt_inhalt
              and not os.path.lexists(os.path.join(heim, ".config/kitty/alpe-theme.conf"))
              and not [x for x in os.listdir(os.path.join(heim, ".config/kitty")) if x.endswith(".neu")])
        shutil.rmtree(heim, ignore_errors=True)
        break
    check(qb is not None and qb[1], "F1.9a, Qb: Abbruch «vor dem Ersetzen des Verweises» im Rückweg (Stelle %s), dann "
          "fortgesetzt – der alte Name eine eigene Datei mit dem Inhalt, die Kopie weg, keine Temp-Reste" % (qb and qb[0]))

    # Qb: Rückweg im Fall Befund 4 (Kopie in einem anderen Ordner); Meldung «Verweis inzwischen anders»
    heim, sich = baum("kde")
    g4 = os.path.join(heim, ".config/gtk-4.0")
    baeume.datei(heim, ".config/gtk-themen/dank-colors.css", "@define-color accent_color #123456;\n")
    os.remove(os.path.join(g4, "gtk.css"))
    os.symlink("../gtk-themen/dank-colors.css", os.path.join(g4, "gtk.css"))
    st0 = baeume.stand(heim)
    lauf(heim, "KDE")
    zr = lauf(heim, "KDE", "--zurueck")
    check(zr.returncode == 0 and os.readlink(os.path.join(g4, "gtk.css")) == "../gtk-themen/dank-colors.css"
          and not os.path.lexists(os.path.join(heim, ".config/gtk-themen/alpe-colors.css")) and nach_rueckweg(st0, heim) == [],
          "F1.9a, Qb: Rückweg im Fall Befund 4 – Verweis zurück, die Kopie im anderen Ordner weg", zr.stdout[-600:]
          + str(nach_rueckweg(st0, heim)))
    shutil.rmtree(heim, ignore_errors=True)
    heim, sich = baum("kde")
    g4 = os.path.join(heim, ".config/gtk-4.0")
    baeume.datei(heim, ".config/gtk-4.0/dank-colors.css", "@define-color accent_color #3a7bd5;\n")
    os.remove(os.path.join(g4, "gtk.css"))
    os.symlink("dank-colors.css", os.path.join(g4, "gtk.css"))
    lauf(heim, "KDE")
    pfad = os.path.join(heim, ".config/alpe/umzug-1.1/protokoll.json")
    p = json.load(open(pfad, encoding="utf-8"))
    # wie nach einem Abbruch vor dem Umstellen: der Verweis noch geplant, der Schritt nicht fertig – dazwischen ändert der
    # Nutzer den Verweis
    p["status"] = "begonnen"
    p["schritte"]["einbindungen"]["status"] = "begonnen"
    for l in p["schritte"]["einbindungen"]["plan"]["links"]:
        l["status"] = "geplant"
    with open(pfad, "w", encoding="utf-8") as handle:
        json.dump(p, handle, ensure_ascii=False, indent=2)
    os.remove(os.path.join(g4, "gtk.css"))
    os.symlink("mein-thema.css", os.path.join(g4, "gtk.css"))
    r = lauf(heim, "KDE")
    check(r.returncode == 0 and "gtk.css: Verweis inzwischen anders – nicht umgestellt" in r.stdout
          and os.readlink(os.path.join(g4, "gtk.css")) == "mein-thema.css",
          "F1.9a, Qb: ein inzwischen anders gesetzter Verweis gtk.css wird nicht umgestellt und genannt", r.stdout[-800:])
    shutil.rmtree(heim, ignore_errors=True)

    # Qc: alpe.service schon eingeschaltet, hyprland.lua ein Verweis mit der Startzeile von 1.0 – «Dienste» nennt sie
    heim, sich = baum("hyprland")
    hl = os.path.join(heim, ".config/hypr/hyprland.lua")
    baeume.datei(heim, "dotfiles-hyprland.lua", lies(heim, ".config/hypr/hyprland.lua")
                 + 'hl.on("hyprland.start", function()\n\thl.exec_cmd("dms run")\nend)\n')
    os.remove(hl)
    os.symlink(os.path.join(heim, "dotfiles-hyprland.lua"), hl)
    sd = os.path.join(heim, ".config/systemd/user")
    for o in os.listdir(sd):
        if o.endswith(".wants") and os.path.lexists(os.path.join(sd, o, "dms.service")):
            os.remove(os.path.join(sd, o, "dms.service"))
            os.symlink("/usr/lib/systemd/user/alpe.service", os.path.join(sd, o, "alpe.service"))
    r = lauf(heim, "Hyprland")
    check(r.returncode == 0 and "alpe.service ist schon eingeschaltet" in r.stdout
          and "die Startzeile von 1.0 steht noch" in r.stdout
          and "~/.config/hypr/hyprland.lua: hl.exec_cmd(\"dms run\")" in r.stdout.split("steht noch", 1)[-1],      # R2
          "F1.8b, Qc: auch mit schon eingeschaltetem alpe.service nennt «Dienste» eine stehengebliebene Startzeile von 1.0 "
          "(hier in einer Datei, die ein Verweis ist)", r.stdout[-1000:])
    shutil.rmtree(heim, ignore_errors=True)

    # ==== F1.9b: Einbindungen mit Namen, matugen-Vorlagen, Autostart (Plan 7.6; Nr. 47, 48, 59) ======================
    tb9 = werkzeug_code(baum("kde")[0], "aus = []\nfor e in u.EINBINDUNGEN:\n    for z in %r:\n"
                        "        n = u.einbindung_zeile_neu(z, e[2], e[3], (e[5] if len(e) > 5 else {}).get('kommentare', False))\n"
                        "        if n != z: aus.append([e[0], z, n])\nprint(json.dumps(aus, ensure_ascii=False))\n" % [
                            "ColorScheme=DankMatugenDark", "color_scheme_path=/home/x/.local/share/color-schemes/DankMatugen.colors",
                            '{"theme": {"light": "Dynamic Base16 DankShell", "dark": "DankShell Dunkel"}}',
                            "(load-theme 'dank-emacs t)", "Theme=dms", "DarkTheme=dms", "akzent = {{dank16.color4}}",
                            "# {{ dank16term.color1 }}", "After=dms.service graphical-session.target",
                            "Description=startet nach dms.service", "; (load-theme 'dank-emacs t)"])
    erg9 = json.loads(tb9.stdout.strip().splitlines()[-1]) if tb9.returncode == 0 and tb9.stdout.strip() else []
    erwartet9 = {("KDE-Farbschema", "ColorScheme=AlpeMatugenDark"),
                 ("qt5ct", "color_scheme_path=/home/x/.local/share/color-schemes/AlpeMatugen.colors"),
                 ("Zed", '{"theme": {"light": "Dynamic Base16 Alpe", "dark": "Alpe Dunkel"}}'),
                 ("Emacs", "(load-theme 'alpe-emacs t)"), ("fcitx5", "Theme=alpe"), ("fcitx5", "DarkTheme=alpe"),
                 ("matugen", "akzent = {{palette16.color4}}"), ("matugen", "# {{ palette16term.color1 }}"),
                 ("Autostart", "After=alpe.service graphical-session.target")}
    check({(p, n) for p, z, n in erg9} >= erwartet9 and not [x for x in erg9 if "Description=" in x[1] or x[1].startswith(";")]
          and not [x for x in erg9 if x[0] == "matugen" and "palette16term.color1" in x[2] and "dank16" in x[2]],
          "F1.9b: Zeilen – KDE-Farbschema, qt5ct/qt6ct, Zed, Emacs, fcitx5, matugen-Vorlagen (auch Kommentarzeilen; "
          "dank16term vor dank16), Autostart-Abhängigkeiten; Description und Kommentare (ausser matugen) bleiben",
          tb9.stdout + tb9.stderr)

    def baum_9b():
        heim, sich = baum("kde")
        baeume.datei(heim, ".local/share/color-schemes/DankMatugen.colors",
                     "[General]\nColorScheme=DankMatugen\nName=Dank Shell (matugen)\n")
        baeume.datei(heim, ".config/qt5ct/qt5ct.conf",
                     "[Appearance]\ncolor_scheme_path=%s/.local/share/color-schemes/DankMatugen.colors\n" % heim)
        baeume.datei(heim, ".config/fcitx5/conf/classicui.conf", "Theme=dms\nDarkTheme=dms\n")
        baeume.datei(heim, ".local/share/fcitx5/themes/dms/panel.svg", "<svg/>\n")
        return heim, sich

    heim, sich = baum_9b()
    st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
    vorher9 = {p: lies(heim, p) for p in (".config/kdeglobals", ".config/qt5ct/qt5ct.conf", ".config/zed/settings.json",
                                           ".config/emacs/init.el", ".config/fcitx5/conf/classicui.conf",
                                           ".config/matugen/templates/eigene.conf",
                                           ".config/systemd/user/app-beispielnotiz@autostart.service.d/alpe-autostart.conf")}
    pr = lauf(heim, "KDE", "--check")
    gleich_probe = baeume.unterschiede(st0, baeume.stand(heim)) == []
    r = lauf(heim, "KDE")
    st1 = baeume.stand(heim)
    check(pr.returncode == 0 and gleich_probe and "KDE-Farbschema, ~/.config/kdeglobals: «ColorScheme=DankMatugen» → "
          "«ColorScheme=AlpeMatugen»" in pr.stdout and "matugen, ~/.config/matugen/templates/eigene.conf" in pr.stdout,
          "F1.9b: Probelauf nennt die Einbindungen mit Namen und die matugen-Vorlage; ändert nichts", pr.stdout[-2500:])
    check(r.returncode == 0 and "ColorScheme=AlpeMatugen\n" in lies(heim, ".config/kdeglobals")
          and lies(heim, ".local/share/color-schemes/AlpeMatugen.colors") == "[General]\nColorScheme=AlpeMatugen\nName=Alpe (matugen)\n"
          and "AlpeMatugen.colors" in lies(heim, ".config/qt5ct/qt5ct.conf")
          and "Dynamic Base16 Alpe" in lies(heim, ".config/zed/settings.json")
          and lies(heim, ".config/zed/themes/alpe-zed-theme.json") == '{"name": "Dynamic Base16 Alpe"}\n'
          and lies(heim, ".config/emacs/init.el") == "(load-theme 'alpe-emacs t)\n"
          and lies(heim, ".config/emacs/themes/alpe-emacs-theme.el") == "(deftheme alpe-emacs)\n"
          and lies(heim, ".config/fcitx5/conf/classicui.conf") == "Theme=alpe\nDarkTheme=alpe\n"
          and lies(heim, ".local/share/fcitx5/themes/alpe/theme.conf") == "[Metadata]\nName=Alpe\n"
          and lies(heim, ".local/share/fcitx5/themes/alpe/panel.svg") == "<svg/>\n"
          and lies(heim, ".config/matugen/templates/eigene.conf") == "akzent = {{palette16.color4}}\n"
          and lies(heim, ".config/matugen/templates/eigene.conf.vor-alpe-1.1") == "akzent = {{dank16.color4}}\n"
          and lies(heim, ".config/systemd/user/app-beispielnotiz@autostart.service.d/alpe-autostart.conf") == "[Unit]\nAfter=alpe.service\n"
          and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [] and umzug_unterschiede(st0, st1, heim) == [],
          "F1.9b: KDE-Farbschema, qt5ct, Zed, Emacs, fcitx5 auf alpe* – die Kopien mit dem Namen im Inhalt wie altnamen.go "
          "(fcitx5 samt neuem Ordner), matugen-Vorlage dank16 → palette16, Autostart After=alpe.service; Sicherungen gleich",
          r.stdout[-1500:] + str(umzug_unterschiede(st0, st1, heim)))
    zr = lauf(heim, "KDE", "--zurueck")
    check(zr.returncode == 0 and all(lies(heim, p) == i for p, i in vorher9.items())
          and not os.path.lexists(os.path.join(heim, ".local/share/fcitx5/themes/alpe"))
          and not os.path.lexists(os.path.join(heim, ".local/share/color-schemes/AlpeMatugen.colors"))
          and nach_rueckweg(st0, heim) == [] and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
          "F1.9b: Rückweg – Einbindungen, Vorlage und Autostart wie vorher, Kopien und der neue fcitx5-Ordner weg",
          zr.stdout[-1200:] + str(nach_rueckweg(st0, heim)))
    shutil.rmtree(heim, ignore_errors=True)

    # R1: nach dem Umzug wechselt 1.1 auf hell (plasma-apply-colorscheme AlpeMatugenLight) und Zed auf «Alpe Light» – der
    # Rückweg stellt die Namen von 1.0 her (7.7: «auch wenn nach dem Umzug geändert»)
    heim, sich = baum_9b()
    lauf(heim, "KDE")
    baeume.datei(heim, ".config/kdeglobals", lies(heim, ".config/kdeglobals").replace("ColorScheme=AlpeMatugen\n",
                                                                                         "ColorScheme=AlpeMatugenLight\n"))
    baeume.datei(heim, ".config/zed/settings.json", '{"theme": {"light": "Alpe Light", "dark": "Alpe Dark Transparent"}}\n')
    zr = lauf(heim, "KDE", "--zurueck")
    check(zr.returncode == 0 and "ColorScheme=DankMatugenLight\n" in lies(heim, ".config/kdeglobals")
          and lies(heim, ".config/zed/settings.json") == '{"theme": {"light": "DankShell Light", "dark": "DankShell Dark Transparent"}}\n',
          "F1.9b, R1: Rückweg der Einträge mit Namen im aktuellen Stand – nach einem Wechsel hell/dunkel durch 1.1 "
          "DankMatugenLight, Zed-Themen von 1.0", zr.stdout[-800:] + lies(heim, ".config/kdeglobals"))
    shutil.rmtree(heim, ignore_errors=True)

    # R3: schreibt ein anderes Programm kdeglobals zwischen Lesen und Ersetzen, wird neu gelesen (kein falsches «fertig»)
    tr3 = werkzeug_code(baum("kde")[0], "import os\nzaehler = [0]\nalt = u._ersetze_bytes\n"
                        "def gestoert(p, a, n):\n    if p.endswith('/kdeglobals'):\n        zaehler[0] += 1\n"
                        "        if zaehler[0] == 1:\n            open(p, 'ab').write(b'# fremd\\n')\n    return alt(p, a, n)\n"
                        "u._ersetze_bytes = gestoert\n"
                        "ctx = {'protokoll': {'schritte': {}}, 'ordner': os.path.join(u.HOME, '.config/alpe/umzug-1.1')}\n"
                        "u.einbindungen_aus(ctx)\n"
                        "print(json.dumps([zaehler[0], open(os.path.join(u.HOME, '.config/kdeglobals')).read()]))\n")
    r3 = json.loads(tr3.stdout.strip().splitlines()[-1]) if tr3.returncode == 0 and tr3.stdout.strip() else []
    check(len(r3) == 2 and r3[0] == 2 and "ColorScheme=AlpeMatugen\n" in r3[1] and "# fremd\n" in r3[1],
          "F1.9b, R3: wird kdeglobals zwischen Lesen und Ersetzen geändert, liest der Schritt neu und ersetzt dann (die "
          "fremde Änderung bleibt)", tr3.stdout[-600:] + tr3.stderr[-600:])

    # Offen notiert vom 05.12. (Auflage 3 der Prüfung zu R): wird kdeglobals bei jedem Versuch geändert, hält der Schritt
    # nach drei Versuchen an (SchrittFehler, die Datei bleibt «geplant», nichts ersetzt); ungestört setzt er danach fort
    stoeren = ("import os\nalt = u._ersetze_bytes\nzaehler = [0]\n"
               "def immer(p, a, n):\n    if p.endswith(ZIEL):\n        zaehler[0] += 1\n"
               "        open(p, 'ab').write(b'# fremd %d\\n' % zaehler[0])\n    return alt(p, a, n)\n")
    tr3b = werkzeug_code(baum("kde")[0], "ZIEL = '/kdeglobals'\n" + stoeren +
                         "u._ersetze_bytes = immer\n"
                         "ctx = {'protokoll': {'schritte': {}}, 'ordner': os.path.join(u.HOME, '.config/alpe/umzug-1.1')}\n"
                         "try:\n    u.einbindungen_aus(ctx)\n    print('KEIN HALT')\nexcept u.SchrittFehler as f:\n"
                         "    print('HALT', f)\n"
                         "st = [d['status'] for d in ctx['protokoll']['schritte']['einbindungen']['plan']['dateien'] "
                         "if d['datei'] == '.config/kdeglobals']\n"
                         "vorher = open(os.path.join(u.HOME, '.config/kdeglobals')).read()\n"
                         "u._ersetze_bytes = alt\nu.einbindungen_aus(ctx)\n"
                         "st2 = [d['status'] for d in ctx['protokoll']['schritte']['einbindungen']['plan']['dateien'] "
                         "if d['datei'] == '.config/kdeglobals']\n"
                         "print(json.dumps([zaehler[0], st, 'ColorScheme=DankMatugen' in vorher, st2, "
                         "open(os.path.join(u.HOME, '.config/kdeglobals')).read()]))\n")
    r3b = json.loads(tr3b.stdout.strip().splitlines()[-1]) if tr3b.returncode == 0 and tr3b.stdout.strip() else []
    check(len(r3b) == 5 and "HALT ~/.config/kdeglobals wurde während des Umschreibens mehrfach geändert" in tr3b.stdout
          and r3b[0] == 3 and r3b[1] == ["geplant"] and r3b[2] and r3b[3] == ["fertig"]
          and "ColorScheme=AlpeMatugen\n" in r3b[4] and "# fremd 3\n" in r3b[4],
          "Offen notiert vom 05.12.: Einbindungen – nach drei gestörten Versuchen hält der Schritt an (SchrittFehler, Datei "
          "bleibt «geplant», nichts ersetzt); ungestört setzt er danach fort", tr3b.stdout[-800:] + tr3b.stderr[-800:])

    # … der Rückweg wertet den Rückgabewert von _ersetze_bytes aus: «wie vor dem Umzug» nur, wenn ersetzt; einmal gestört
    # → neu gelesen und ersetzt; immer gestört → angehalten (rc 1, Schritt nicht «zurückgenommen»), ein weiteres
    # «--zurueck» setzt fort
    heim, sich = baum_9b()
    lauf(heim, "KDE")
    tz = werkzeug_umzug(heim, "KDE", "ZIEL = '/kdeglobals'\n" + stoeren +
                        "u._ersetze_bytes = immer\nrc = u.zuruecknehmen(False)\n"
                        "_o, p = u.aktuelle_generation()\n"
                        "print(json.dumps([rc, zaehler[0], p['schritte']['einbindungen']['status'], p.get('status'), "
                        "open(os.path.join(u.HOME, '.config/kdeglobals')).read()]))\n")
    rz = json.loads(tz.stdout.strip().splitlines()[-1]) if tz.returncode == 0 and tz.stdout.strip() else []
    zr = lauf(heim, "KDE", "--zurueck")
    check(len(rz) == 5 and rz[0] == 1 and rz[1] == 3 and rz[2] != "zurueckgenommen" and rz[3] != "zurueckgenommen"
          and "ColorScheme=AlpeMatugen\n" in rz[4] and "Rückweg angehalten" in tz.stdout
          and "KDE-Farbschema, ~/.config/kdeglobals: Einbindung wie vor dem Umzug" not in tz.stdout
          and zr.returncode == 0 and "KDE-Farbschema, ~/.config/kdeglobals: Einbindung wie vor dem Umzug" in zr.stdout
          and "ColorScheme=DankMatugen\n" in lies(heim, ".config/kdeglobals"),
          "Offen notiert vom 05.12.: Rückweg der Einbindungen – immer gestört: angehalten (rc 1), keine Meldung «wie vor "
          "dem Umzug», Schritt nicht zurückgenommen; ein weiteres --zurueck setzt fort",
          tz.stdout[-1000:] + tz.stderr[-800:] + zr.stdout[-600:])
    heim, sich = baum_9b()
    lauf(heim, "KDE")
    tz = werkzeug_umzug(heim, "KDE", "ZIEL = '/kdeglobals'\nimport os\nalt = u._ersetze_bytes\nzaehler = [0]\n"
                        "def einmal(p, a, n):\n    if p.endswith(ZIEL):\n        zaehler[0] += 1\n"
                        "        if zaehler[0] == 1:\n            open(p, 'ab').write(b'# fremd\\n')\n    return alt(p, a, n)\n"
                        "u._ersetze_bytes = einmal\nrc = u.zuruecknehmen(False)\n"
                        "print(json.dumps([rc, zaehler[0], open(os.path.join(u.HOME, '.config/kdeglobals')).read()]))\n")
    rz = json.loads(tz.stdout.strip().splitlines()[-1]) if tz.returncode == 0 and tz.stdout.strip() else []
    check(len(rz) == 3 and rz[0] == 0 and rz[1] == 2 and "ColorScheme=DankMatugen\n" in rz[2] and "# fremd\n" in rz[2]
          and "KDE-Farbschema, ~/.config/kdeglobals: Einbindung wie vor dem Umzug" in tz.stdout,
          "Offen notiert vom 05.12.: Rückweg der Einbindungen – einmal gestört: neu gelesen, dann ersetzt und erst dann "
          "«wie vor dem Umzug» (die fremde Zeile bleibt)", tz.stdout[-1000:] + tz.stderr[-800:])

    # … dasselbe im Schritt Hyprland (Hin- und Rückweg): hyprland.lua bei jedem Versuch geändert → der Hinweg hält an
    # (rc 1, Status «fehler», nichts ersetzt) und setzt ungestört fort; der Rückweg hält an und setzt danach fort
    heim, sich = baum("hyprland")
    th = werkzeug_umzug(heim, "Hyprland", "ZIEL = '/.config/hypr/hyprland.lua'\n" + stoeren +
                        "u._ersetze_bytes = immer\nrc = u.umziehen()\n_o, p = u.aktuelle_generation()\n"
                        "print(json.dumps([rc, zaehler[0], p['schritte']['hyprland']['status'], "
                        "p['schritte']['hyprland'].get('meldung', '')]))\n")
    rh = json.loads(th.stdout.strip().splitlines()[-1]) if th.returncode == 0 and th.stdout.strip() else []
    r = lauf(heim, "Hyprland")
    check(len(rh) == 4 and rh[0] == 1 and rh[1] == 3 and rh[2] == "fehler" and "mehrfach geändert" in rh[3]
          and r.returncode == 0 and juengstes(heim)["schritte"]["hyprland"]["status"] == "fertig"
          and "# fremd 3\n" in lies(heim, ".config/hypr/hyprland.lua"),
          "Offen notiert vom 05.12.: Hyprland, Hinweg – nach drei gestörten Versuchen angehalten (Status «fehler»), "
          "ungestört fortgesetzt", th.stdout[-1000:] + th.stderr[-800:] + r.stdout[-400:])
    vorher_h = lies(heim, ".config/hypr/hyprland.lua")
    th = werkzeug_umzug(heim, "Hyprland", "ZIEL = '/.config/hypr/hyprland.lua'\n" + stoeren +
                        "u._ersetze_bytes = immer\nrc = u.zuruecknehmen(False)\n_o, p = u.aktuelle_generation()\n"
                        "print(json.dumps([rc, p['schritte']['hyprland']['status']]))\n")
    rh = json.loads(th.stdout.strip().splitlines()[-1]) if th.returncode == 0 and th.stdout.strip() else []
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(len(rh) == 2 and rh[0] == 1 and rh[1] != "zurueckgenommen" and "Rückweg angehalten" in th.stdout
          and "~/.config/hypr/hyprland.lua: Zeilen wie vor dem Umzug" not in th.stdout
          and zr.returncode == 0 and "~/.config/hypr/hyprland.lua: Zeilen wie vor dem Umzug" in zr.stdout
          and lies(heim, ".config/hypr/hyprland.lua") != vorher_h,
          "Offen notiert vom 05.12.: Hyprland, Rückweg – immer gestört: angehalten (rc 1), keine Meldung «wie vor dem "
          "Umzug»; ein weiteres --zurueck setzt fort", th.stdout[-1000:] + th.stderr[-800:] + zr.stdout[-600:])

    # Nr. 154 (9), B2 (b): gtk.css als Verweis in einen fremden Ordner – nicht umgestellt, nur genannt, keine Kopie dort
    heim, sich = baum("kde")
    baeume.datei(heim, "dotfiles-gtk/dank-colors.css", "@define-color accent_color #112233;\n")
    os.remove(os.path.join(heim, ".config/gtk-4.0/gtk.css"))
    baeume.verweis(heim, ".config/gtk-4.0/gtk.css", "../../dotfiles-gtk/dank-colors.css")
    st_d = baeume.stand(heim, ["dotfiles-gtk"])
    pr = lauf(heim, "KDE", "--check")
    r = lauf(heim, "KDE")
    check(pr.returncode == 0 and r.returncode == 0 and "in einem fremden Ordner – nicht umgestellt" in pr.stdout
          and "in einem fremden Ordner – nicht umgestellt" in r.stdout
          and os.readlink(os.path.join(heim, ".config/gtk-4.0/gtk.css")) == "../../dotfiles-gtk/dank-colors.css"
          and baeume.unterschiede(st_d, baeume.stand(heim, ["dotfiles-gtk"])) == []
          and lies(heim, ".config/gtk-3.0/gtk.css") == '@import url("alpe-colors.css");\n',
          "Nr. 154 (9): gtk.css als Verweis in einen fremden Ordner bleibt, wie er ist (genannt im Probelauf und im Lauf), "
          "im fremden Ordner entsteht nichts; gtk-3.0 wird weiter umgestellt", pr.stdout[-1500:] + r.stdout[-1500:])

    # Nr. 154 (10), B4 (b): nie in einen Git-Arbeitsbaum von 1.0 – eine matugen-Vorlage in ~/dux-shell (die eigene
    # config.toml zeigt dorthin) wird nur genannt, nicht umgeschrieben, keine *.vor-alpe-1.1 dort; Schritt 1 nennt die
    # Bäume; die Schreibwege selbst halten vor einem solchen Baum an
    heim, sich = baum("kde")
    baeume.datei(heim, "dux-shell/quickshell/matugen/vorlage.conf", "farbe = {{dank16.color2}}\n")
    baeume.datei(heim, ".config/matugen/config.toml", lies(heim, ".config/matugen/config.toml")
                 + "\n[templates.aus10]\ninput_path = \"~/dux-shell/quickshell/matugen/vorlage.conf\"\n"
                   "output_path = \"~/.cache/aus10.conf\"\n")
    st_g = baeume.stand(heim, ["dux-shell", "alpe"])
    pr = lauf(heim, "KDE", "--check")
    r = lauf(heim, "KDE")
    zr = lauf(heim, "KDE", "--zurueck")
    check(pr.returncode == 0 and r.returncode == 0 and zr.returncode == 0
          and "Git-Arbeitsbaum von 1.0: ~/alpe" in pr.stdout
          and "~/dux-shell/quickshell/matugen/vorlage.conf liegt in einem Git-Arbeitsbaum von 1.0 – nicht umgeschrieben" in pr.stdout
          and "liegt in einem Git-Arbeitsbaum von 1.0" in r.stdout
          and baeume.unterschiede(st_g, baeume.stand(heim, ["dux-shell", "alpe"])) == [],
          "Nr. 154 (10): eine matugen-Vorlage in ~/dux-shell wird nur genannt (Probelauf und Lauf), ~/dux-shell und ~/alpe "
          "bleiben nach Hin- und Rückweg gleich (sha256, Inode, Zeit); Schritt 1 nennt die Bäume",
          pr.stdout[-2000:] + r.stdout[-1200:])
    tg = werkzeug_code(heim, "z = os.path.join(u.HOME, 'dux-shell/quickshell/matugen/vorlage.conf')\nfor f in ("
                             "lambda: u.sicherung_anlegen(z, z + '.vor-alpe-1.1'), lambda: u._eigene_reste(z), "
                             "lambda: u._exklusiv(z, z + '.kopie', 'x'), lambda: u._ersetze_bytes(z, b'', b'x')):\n"
                             "    try:\n        f()\n        print('GESCHRIEBEN')\n    except RuntimeError as e:\n"
                             "        print('HALT', e)\nprint(json.dumps(u.git_baeume_10()))\n")
    check(tg.returncode == 0 and tg.stdout.count("liegt in einem Git-Arbeitsbaum von Alpe 1.0 – der Umzug schreibt dort "
                                                  "nicht") == 4 and tg.stdout.count("HALT ") == 4
          and "GESCHRIEBEN" not in tg.stdout
          and json.loads(tg.stdout.strip().splitlines()[-1]) == sorted([os.path.realpath(os.path.join(heim, "alpe")),
                                                                         os.path.realpath(os.path.join(heim, "dux-shell"))])
          and baeume.unterschiede(st_g, baeume.stand(heim, ["dux-shell", "alpe"])) == [],
          "Nr. 154 (10): sicherung_anlegen, _eigene_reste, _exklusiv und _ersetze_bytes halten vor ~/dux-shell an "
          "(RuntimeError, nichts geschrieben); git_baeume_10 nennt ~/alpe und ~/dux-shell, nicht HOME",
          tg.stdout[-800:] + tg.stderr[-800:])

    # K1 zu 0.2: ein Shell-Baum von 1.0 an einem anderen Ort, den nur ein Drop-in (KDE) bzw. nur hypr/alpe.conf
    # (Hyprland) nennt – beide entfernt der Umzug vor «Einbindungen». Schritt 1 hält den Baum im Protokoll fest; eine
    # matugen-Vorlage darin bleibt über den ganzen Lauf und den Rückweg unberührt (nur genannt)
    for art, desktop in (("kde", "KDE"), ("hyprland", "Hyprland")):
        heim, sich = baum(art)
        baeume.datei(heim, "shell-eigen/.git/HEAD", "ref: refs/heads/alpe\n")
        baeume.datei(heim, "shell-eigen/quickshell/vorlage.conf", "farbe = {{dank16.color3}}\n")
        if art == "kde":
            baeume.datei(heim, ".config/systemd/user/dms.service.d/eigen.conf",
                         "[Service]\nExecStart=\nExecStart=/usr/bin/qs -c %s/shell-eigen/quickshell\n" % heim)
        else:
            baeume.datei(heim, ".config/hypr/alpe.conf", "env = DMS_SHELL_DIR,%s/shell-eigen/quickshell\n" % heim)
        baeume.datei(heim, ".config/matugen/config.toml", lies(heim, ".config/matugen/config.toml")
                     + "\n[templates.eigen]\ninput_path = \"~/shell-eigen/quickshell/vorlage.conf\"\n"
                       "output_path = \"~/.cache/eigen.conf\"\n")
        st_e = baeume.stand(heim, ["shell-eigen"])
        r = lauf(heim, desktop)
        gb = (juengstes(heim)["schritte"].get("pruefen", {}).get("daten") or {}).get("git_baeume") or []
        quelle_weg = not os.path.exists(os.path.join(heim, ".config/systemd/user/dms.service.d/eigen.conf"
                                                     if art == "kde" else ".config/hypr/alpe.conf"))
        zr = lauf(heim, desktop, "--zurueck")
        check(r.returncode == 0 and zr.returncode == 0 and os.path.realpath(os.path.join(heim, "shell-eigen")) in gb
              and quelle_weg and "shell-eigen/quickshell/vorlage.conf liegt in einem Git-Arbeitsbaum von 1.0" in r.stdout
              and baeume.unterschiede(st_e, baeume.stand(heim, ["shell-eigen"])) == [],
              "K1 zu 0.2 (%s): Schritt 1 hält einen Baum von 1.0, den nur %s nennt, im Protokoll fest; obwohl der Umzug "
              "die Quelle vor «Einbindungen» entfernt, bleibt die Vorlage darin über Hin- und Rückweg unberührt"
              % (art, "ein Drop-in" if art == "kde" else "hypr/alpe.conf"), r.stdout[-1500:] + str(gb))
        shutil.rmtree(heim, ignore_errors=True)

    # C1 zu F1.9c: der Weg über das Protokoll – «Einbindungen» wartet (Ordner-Verweis bei kitty), «Dienste» hat den Drop-in
    # schon entfernt; ein neuer Prozess setzt fort und kennt den Baum nur noch aus Schritt 1. Danach eine zweite
    # Generation, nachdem der zurückgespielte Drop-in entfernt ist: der Baum aus dem Protokoll von Generation 1 gilt weiter
    heim, sich = baum("kde")
    baeume.datei(heim, "shell-eigen/.git/HEAD", "ref: refs/heads/alpe\n")
    baeume.datei(heim, "shell-eigen/quickshell/vorlage.conf", "farbe = {{dank16.color3}}\n")
    baeume.datei(heim, ".config/systemd/user/dms.service.d/eigen.conf",
                 "[Service]\nExecStart=\nExecStart=/usr/bin/qs -c %s/shell-eigen/quickshell\n" % heim)
    baeume.datei(heim, ".config/matugen/config.toml", lies(heim, ".config/matugen/config.toml")
                 + "\n[templates.eigen]\ninput_path = \"~/shell-eigen/quickshell/vorlage.conf\"\n"
                   "output_path = \"~/.cache/eigen.conf\"\n")
    os.rename(os.path.join(heim, ".config/kitty"), os.path.join(heim, "dotfiles-kitty"))
    baeume.verweis(heim, ".config/kitty", "../dotfiles-kitty")
    st_e = baeume.stand(heim, ["shell-eigen"])
    r1 = lauf(heim, "KDE")
    sch = juengstes(heim)["schritte"]
    dropin_weg = not os.path.exists(os.path.join(heim, ".config/systemd/user/dms.service.d/eigen.conf"))
    os.remove(os.path.join(heim, ".config/kitty"))
    os.rename(os.path.join(heim, "dotfiles-kitty"), os.path.join(heim, ".config/kitty"))
    r2 = lauf(heim, "KDE")
    check(r1.returncode == 4 and sch.get("dienste", {}).get("status") == "fertig"
          and sch.get("einbindungen", {}).get("status") == "wartet" and dropin_weg and r2.returncode == 0
          and "shell-eigen/quickshell/vorlage.conf liegt in einem Git-Arbeitsbaum von 1.0" in r2.stdout
          and baeume.unterschiede(st_e, baeume.stand(heim, ["shell-eigen"])) == [],
          "C1 zu F1.9c: «Einbindungen» in einem neuen Prozess fortgesetzt, nachdem «Dienste» den Drop-in entfernt hat – "
          "der Baum aus Schritt 1 (Protokoll) bleibt geschützt, die Vorlage wird nur genannt",
          r1.stdout[-600:] + r2.stdout[-1200:])
    zr = lauf(heim, "KDE", "--zurueck")
    if os.path.exists(os.path.join(heim, ".config/systemd/user/dms.service.d/eigen.conf")):
        os.remove(os.path.join(heim, ".config/systemd/user/dms.service.d/eigen.conf"))
    r3 = lauf(heim, "KDE")
    gens = sorted(n for n in os.listdir(os.path.join(heim, U)) if os.path.isfile(os.path.join(heim, U, n, "protokoll.json")))
    check(zr.returncode == 0 and r3.returncode == 0 and len(gens) == 1
          and "shell-eigen/quickshell/vorlage.conf liegt in einem Git-Arbeitsbaum von 1.0" in r3.stdout
          and baeume.unterschiede(st_e, baeume.stand(heim, ["shell-eigen"])) == [],
          "C1 zu F1.9c: zweite Generation ohne den Drop-in – der Baum aus dem Protokoll von Generation 1 gilt weiter",
          r3.stdout[-1200:] + str(gens))
    # CA2 zu C: unlesbare Protokolle anderer Generationen (kaputtes JSON, Liste statt Objekt, git_baeume keine Liste)
    # liegen in der Reihenfolge vor der einzigen Generation, die den Baum noch kennt – sie lassen diese gelten
    zr2 = lauf(heim, "KDE", "--zurueck")
    p1 = protokoll(heim)
    del p1["schritte"]["pruefen"]["daten"]["git_baeume"]
    baeume.datei(heim, U + "/protokoll.json", json.dumps(p1, ensure_ascii=False, indent=2) + "\n", 0o600)
    for name, inhalt in (("19990101-000000", "{kaputt\n"), ("19990101-000001", "[]\n"),
                         ("19990101-000002", '{"schritte": {"pruefen": {"daten": {"git_baeume": 5}}}}\n')):
        baeume.datei(heim, "%s/%s/protokoll.json" % (U, name), inhalt, 0o600)
    r4 = lauf(heim, "KDE")
    check(zr2.returncode == 0 and r4.returncode == 0
          and "shell-eigen/quickshell/vorlage.conf liegt in einem Git-Arbeitsbaum von 1.0" in r4.stdout
          and baeume.unterschiede(st_e, baeume.stand(heim, ["shell-eigen"])) == [],
          "CA2 zu C: drei unlesbare Protokolle (kaputtes JSON, Liste, git_baeume keine Liste) vor der Generation, die den "
          "Baum kennt – sie gilt weiter, die Vorlage bleibt unberührt", zr2.stdout[-400:] + r4.stdout[-1200:])
    shutil.rmtree(heim, ignore_errors=True)

    # K2 zu 0.2: Befehlskürzel – ändert ein anderes Programm die .desktop-Datei bei jedem Versuch, hält der Schritt
    # «Kürzel» nach drei Versuchen an (rc 1, Status «fehler», nichts ersetzt) und setzt ungestört fort; der Rückweg hält
    # ebenso an (rc 1, keine Meldung «zurück auf 1.0») und setzt beim nächsten --zurueck fort
    stoeren_text = ("import os\nalt = u._ersetze_atomar\nzaehler = [0]\n"
                    "def immer(p, a, n):\n    if p.endswith(ZIEL):\n        zaehler[0] += 1\n"
                    "        open(p, 'a').write('# fremd %d\\n' % zaehler[0])\n    return alt(p, a, n)\n"
                    "u._ersetze_atomar = immer\n")
    heim, sich = baum("kde")
    nl_vorher = lies(heim, NL)
    tk = werkzeug_umzug(heim, "KDE", "ZIEL = %r\n" % ("/" + os.path.basename(NL)) + stoeren_text +
                        "rc = u.umziehen()\n_o, p = u.aktuelle_generation()\n"
                        "print(json.dumps([rc, zaehler[0], p['schritte']['kuerzel']['status']]))\n")
    rk = json.loads(tk.stdout.strip().splitlines()[-1]) if tk.returncode == 0 and tk.stdout.strip() else []
    vorher_k = lies(heim, NL)
    r = lauf(heim, "KDE")
    check(len(rk) == 3 and rk == [1, 3, "fehler"] and "mehrfach geändert" in tk.stdout and "dms" in vorher_k
          and r.returncode == 0 and "alpe-dienst" in lies(heim, NL) and "# fremd 3\n" in lies(heim, NL),
          "K2 zu 0.2: Befehlskürzel – nach drei gestörten Versuchen angehalten (rc 1, «fehler»), ungestört fortgesetzt",
          tk.stdout[-800:] + tk.stderr[-800:] + r.stdout[-400:])
    tk = werkzeug_umzug(heim, "KDE", "ZIEL = %r\n" % ("/" + os.path.basename(NL)) + stoeren_text +
                        "rc = u.zuruecknehmen(False)\n_o, p = u.aktuelle_generation()\n"
                        "print(json.dumps([rc, p['schritte']['kuerzel']['status']]))\n")
    rk = json.loads(tk.stdout.strip().splitlines()[-1]) if tk.returncode == 0 and tk.stdout.strip() else []
    zr = lauf(heim, "KDE", "--zurueck")
    check(len(rk) == 2 and rk[0] == 1 and rk[1] != "zurueckgenommen" and "Rückweg angehalten" in tk.stdout
          and "Befehle zurück auf 1.0" not in tk.stdout and zr.returncode == 0 and "Befehle zurück auf 1.0" in zr.stdout
          and lies(heim, NL).startswith(nl_vorher),
          "K2 zu 0.2: Befehlskürzel im Rückweg – immer gestört: angehalten (rc 1), keine Meldung; das nächste --zurueck "
          "setzt fort", tk.stdout[-800:] + tk.stderr[-800:] + zr.stdout[-400:])
    shutil.rmtree(heim, ignore_errors=True)

    # K3 zu 0.2: ein RuntimeError im Rückweg (Schutzliste, Git-Baum von 1.0) endet wie im Hinweg – rc 1, Schritt bleibt,
    # kein Traceback; ein weiteres --zurueck setzt fort
    heim, sich = baum("hyprland")
    lauf(heim, "Hyprland")
    tk = werkzeug_umzug(heim, "Hyprland", "def nein(*a, **k):\n    raise RuntimeError('Testfall: Schutzliste')\n"
                        "u._ersetze_bytes = nein\nrc = u.zuruecknehmen(False)\n_o, p = u.aktuelle_generation()\n"
                        "print(json.dumps([rc, p.get('status')]))\n")
    rk = json.loads(tk.stdout.strip().splitlines()[-1]) if tk.returncode == 0 and tk.stdout.strip() else []
    zr = lauf(heim, "Hyprland", "--zurueck")
    check(len(rk) == 2 and rk[0] == 1 and rk[1] != "zurueckgenommen" and "Traceback" not in tk.stderr
          and "Rückweg angehalten – Testfall: Schutzliste – Ursache beheben" in tk.stdout and zr.returncode == 0,
          "K3 zu 0.2: RuntimeError im Rückweg → rc 1, angehalten, fortsetzbar (wie im Hinweg)",
          tk.stdout[-800:] + tk.stderr[-800:] + zr.stdout[-300:])
    shutil.rmtree(heim, ignore_errors=True)

    # K5 zu 0.2: (a) ein Ordner-Verweis unterhalb eines Basisordners, der selbst ein Verweis ist, hält weiter an;
    # (b) XDG_CONFIG_HOME an einem anderen Ort in HOME (als Verweis) ist der Basisordner – genannt, hält nichts an
    heim, sich = wp_baum("nur_alt")
    os.rename(os.path.join(heim, ".config"), os.path.join(heim, "dotfiles-config"))
    baeume.verweis(heim, ".config", "dotfiles-config")
    os.rename(os.path.join(heim, "dotfiles-config/wireplumber"), os.path.join(heim, "dotfiles-wp-ordner"))
    baeume.verweis(heim, "dotfiles-config/wireplumber", "../dotfiles-wp-ordner")
    r = lauf(heim, "KDE")
    check(r.returncode == 4 and "~/.config/wireplumber ist ein Verweis" in r.stdout and wp_da(heim) == [WA],
          "K5 zu 0.2 (a): ~/.config ist ein Verweis (Basisordner), ~/.config/wireplumber darunter auch – Schritt 4 wartet, "
          "nichts umbenannt", r.stdout[-800:])
    shutil.rmtree(heim, ignore_errors=True)
    heim, sich = baum("hyprland")
    os.rename(os.path.join(heim, ".config"), os.path.join(heim, "dotfiles-konf"))
    baeume.verweis(heim, ".konf", "dotfiles-konf")
    xdg = {"XDG_CONFIG_HOME": os.path.join(heim, ".konf")}
    pr = lauf(heim, "Hyprland", "--check", extra=xdg)
    r = lauf(heim, "Hyprland", extra=xdg)
    check(pr.returncode == 0 and "Basisordner als Verweis: ~/.konf" in pr.stdout and "hält an" not in pr.stdout
          and r.returncode == 0 and os.path.isfile(os.path.join(heim, "dotfiles-konf/alpe/settings.json")),
          "K5 zu 0.2 (b): XDG_CONFIG_HOME=~/.konf (ein Verweis) ist der Basisordner – Schritt 1 nennt ihn, der Umzug läuft "
          "durch und schreibt durch ihn", pr.stdout[-1200:] + r.stdout[-600:])
    shutil.rmtree(heim, ignore_errors=True)

    # Nr. 155 (7): ein XDG-Ordner ausserhalb von HOME (hier XDG_STATE_HOME neben dem Temp-HOME) – der Probelauf nennt den
    # Halt, der volle Umzug hält in Schritt 1 an (rc 1) und ändert nichts, auch kein Protokoll; «--nur-dateien» bleibt
    for name7 in ("XDG_STATE_HOME", "XDG_CONFIG_HOME"):
        heim, sich = baum("kde")
        aussen = heim + "-aussen"
        shutil.copytree(os.path.join(heim, ".local/state" if name7 == "XDG_STATE_HOME" else ".config"), aussen,
                        symlinks=True)
        xdg = {name7: aussen}
        st0 = baeume.stand(heim)
        st0a = baeume.stand(aussen)
        pr = lauf(heim, "KDE", "--check", extra=xdg)
        r = lauf(heim, "KDE", extra=xdg)
        st1 = baeume.stand(heim)
        st1a = baeume.stand(aussen)
        # vor «--nur-dateien» (das legt zu Recht ein Protokoll an): der volle Umzug hat keines geschrieben
        ohne_protokoll = not os.path.lexists(os.path.join(aussen if name7 == "XDG_CONFIG_HOME" else os.path.join(heim, ".config"),
                                                         "alpe", "umzug-1.1", "protokoll.json"))
        nd = lauf(heim, "KDE", "--nur-dateien", extra=xdg)
        check(pr.returncode == 0 and ("hält an (Rückgabewert 1): %s=%s ausserhalb von HOME" % (name7, aussen)) in pr.stdout
              and r.returncode == 1 and "Schritt 1 – Prüfen: angehalten – %s=%s ausserhalb von HOME" % (name7, aussen) in r.stdout
              and "von Hand umziehen" in r.stdout and st1 == st0 and st1a == st0a and ohne_protokoll
              and nd.returncode == 0 and "Einstellungen übernommen" in nd.stdout,
              "Nr. 155 (7): %s ausserhalb von HOME – Probelauf nennt den Halt, der volle Umzug hält in Schritt 1 an (rc 1) "
              "und ändert nichts (HOME und der äussere Ordner gleich, kein Protokoll); --nur-dateien hält nicht an" % name7,
              pr.stdout[-1000:] + r.stdout[-600:] + nd.stdout[-400:] + str(r.returncode))
        shutil.rmtree(heim, ignore_errors=True)
        shutil.rmtree(aussen, ignore_errors=True)

    # R4 und Nachtrag: ~/.emacs.el wird umgestellt; jede Datei, die der Schritt umschreiben kann (einbindung_pfade),
    # liegt unverändert im Archiv – auch ~/.emacs.el, eine Unit unter systemd/user und eine matugen-Vorlage ausserhalb
    # von ~/.config/matugen (archiv_quellen nimmt dieselbe Auswahl wie der Schritt)
    heim, sich = baum_9b()
    baeume.datei(heim, ".emacs.el", "(load-theme 'dank-emacs t)\n")
    baeume.datei(heim, ".config/systemd/user/beispiel-nach.service", "[Unit]\nAfter=dms.service\n")
    baeume.datei(heim, "vorlagen/fremd.conf", "farbe = {{dank16.color1}}\n")
    baeume.datei(heim, ".config/matugen/config.toml", lies(heim, ".config/matugen/config.toml")
                 + "\n[templates.fremd]\ninput_path = \"~/vorlagen/fremd.conf\"\noutput_path = \"~/.cache/fremd.conf\"\n")
    neu4 = {".emacs.el": ("(load-theme 'dank-emacs t)\n", "(load-theme 'alpe-emacs t)\n"),
            ".config/systemd/user/beispiel-nach.service": ("[Unit]\nAfter=dms.service\n", "[Unit]\nAfter=alpe.service\n"),
            "vorlagen/fremd.conf": ("farbe = {{dank16.color1}}\n", "farbe = {{palette16.color1}}\n")}
    ta = werkzeug_code(heim, "print(json.dumps([sorted(u.rel(p) for e in u.EINBINDUNGEN for p in u.einbindung_pfade(e)),"
                             " [u.rel(p) for p in u.archiv_eintraege()]]))\n")
    ra = json.loads(ta.stdout.strip().splitlines()[-1]) if ta.returncode == 0 and ta.stdout.strip() else [[], []]
    st0 = baeume.stand(heim)
    r = lauf(heim, "KDE")
    try:
        with tarfile.open(os.path.join(heim, U, "sicherung.tar.gz"), "r:gz") as tar:
            im_tar = {m.name: tar.extractfile(m).read().decode() for m in tar.getmembers() if m.isfile()}
    except (OSError, tarfile.TarError):
        im_tar = {}
    fehlen4 = [p for p in ra[0] if p not in ra[1]]
    check(all(n in ra[0] for n in neu4) and not fehlen4 and r.returncode == 0
          and all(lies(heim, n) == v[1] and im_tar.get(n) == v[0] for n, v in neu4.items()),
          "F1.9b, R4: ~/.emacs.el wird umgestellt; jede Datei, die der Schritt umschreiben kann, liegt unverändert im "
          "Archiv (auch ~/.emacs.el, eine Unit unter systemd/user, eine matugen-Vorlage ausserhalb von ~/.config/matugen)",
          str(fehlen4) + ta.stderr[-400:] + r.stdout[-800:] + str({n: lies(heim, n) for n in neu4}))
    zr = lauf(heim, "KDE", "--zurueck")
    check(zr.returncode == 0 and all(lies(heim, n) == v[0] for n, v in neu4.items()) and nach_rueckweg(st0, heim) == [],
          "F1.9b, R4: Rückweg – ~/.emacs.el, die Unit und die Vorlage ausserhalb von ~/.config/matugen wie vorher",
          zr.stdout[-800:] + str(nach_rueckweg(st0, heim)))
    shutil.rmtree(heim, ignore_errors=True)

    # Abbruch an jeder Stelle (Baum mit allen Einbindungen), dann fortgesetzt bzw. zurückgenommen
    stellen9b = 0
    for n in range(1, 900):
        heim, sich = baum_9b()
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        try:
            status = juengstes(heim)["schritte"].get("einbindungen", {}).get("status")
        except (OSError, ValueError):
            status = None
        if not ein_plan(heim) or status == "fertig":
            shutil.rmtree(heim, ignore_errors=True)
            continue
        stellen9b += 1
        if n % 2:
            fort = lauf(heim, "KDE")
            ok = fort.returncode == 0 and lies(heim, ".local/share/fcitx5/themes/alpe/theme.conf") == "[Metadata]\nName=Alpe\n" \
                and "Theme=alpe" in lies(heim, ".config/fcitx5/conf/classicui.conf")
        else:
            fort = lauf(heim, "KDE", "--zurueck")
            ok = fort.returncode == 0 and nach_rueckweg(st0, heim) == [] \
                and not os.path.lexists(os.path.join(heim, ".local/share/fcitx5/themes/alpe"))
        check(ab.returncode == 99 and ok and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.9b: Abbruch an Stelle %d, dann %s – Sicherungen unverändert" % (n, "fortgesetzt" if n % 2 else "Rückweg"),
              ab.stdout[-300:] + fort.stdout[-400:])
        shutil.rmtree(heim, ignore_errors=True)
    check(stellen9b >= 30, "F1.9b: Abbruchstellen im Schritt «Einbindungen» (alle Einbindungen) erzwungen: %d" % stellen9b)

    # ==== F1.9c: eigene matugen-Konfigurationen unter matugen/dms/configs (0.8 Nr. 154 (10), B3 (a); Plan 7.6) ==========
    KA, KN = ".config/matugen/dms/configs", ".config/matugen/alpe/configs"
    KONF_EIGEN = ("[templates.eigen2]\ninput_path = \"~/vorlagen-dms/eigen2.conf\"\noutput_path = \"~/.cache/eigen2.conf\"\n"
                  "# Beispiel: {{dank16.color1}}\n")
    VORLAGE2 = "x = {{dank16term.color2}}\ny = {{ dank16.color5 }}\n"

    def baum_9c(art="kde", mit_vorhandener=False):
        heim, sich = baum(art)
        baeume.datei(heim, KA + "/eigen.toml", KONF_EIGEN)
        baeume.datei(heim, KA + "/notiz.txt", "keine Konfiguration (Testbaum)\n")
        baeume.datei(heim, "vorlagen-dms/eigen2.conf", VORLAGE2)
        if mit_vorhandener:
            baeume.datei(heim, KA + "/zwei.toml", "# von 1.0\n")
            baeume.datei(heim, KN + "/zwei.toml", "# schon von 1.1 (Testbaum)\n")
        return heim, sich

    for art, desktop in (("kde", "KDE"), ("hyprland", "Hyprland")):
        heim, sich = baum_9c(art, mit_vorhandener=True)
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        st_ka = baeume.stand(heim, [KA])
        pr = lauf(heim, desktop, "--check")
        gleich_probe = baeume.unterschiede(st0, baeume.stand(heim)) == []
        r = lauf(heim, desktop)
        with tarfile.open(os.path.join(heim, U, "sicherung.tar.gz"), "r:gz") as tar:
            im_archiv = {KA + "/eigen.toml", "vorlagen-dms/eigen2.conf"} <= set(tar.getnames())
        nach = {p: lies(heim, p) for p in (KN + "/eigen.toml", KN + "/zwei.toml", "vorlagen-dms/eigen2.conf",
                                           "vorlagen-dms/eigen2.conf.vor-alpe-1.1")}
        check(pr.returncode == 0 and gleich_probe
              and "matugen, ~/%s/eigen.toml: eigene Konfiguration von 1.0 als Kopie von ~/%s/eigen.toml angelegt" % (KN, KA)
              in pr.stdout and "matugen, ~/vorlagen-dms/eigen2.conf: «x = {{dank16term.color2}}» → «x = "
              "{{palette16term.color2}}»" in pr.stdout and "~/%s/zwei.toml gibt es schon – bleibt" % KN in pr.stdout
              and "notiz.txt" not in pr.stdout,
              "F1.9c (%s): Probelauf nennt die Kopie der eigenen Konfiguration, die umgeschriebene Vorlage und die schon "
              "vorhandene Datei von 1.1; ändert nichts" % art, pr.stdout[-2500:])
        check(r.returncode == 0 and im_archiv
              and nach[KN + "/eigen.toml"] == KONF_EIGEN.replace("{{dank16.", "{{palette16.")
              and nach[KN + "/zwei.toml"] == "# schon von 1.1 (Testbaum)\n"
              and nach["vorlagen-dms/eigen2.conf"] == "x = {{palette16term.color2}}\ny = {{ palette16.color5 }}\n"
              and nach["vorlagen-dms/eigen2.conf.vor-alpe-1.1"] == VORLAGE2
              and baeume.unterschiede(st_ka, baeume.stand(heim, [KA])) == []
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.9c (%s): Kopie nach matugen/alpe/configs mit palette16 (auch im Kommentar), die vorhandene Datei von "
              "1.1 bleibt, die genannte Vorlage umgeschrieben (*.vor-alpe-1.1), matugen/dms/configs unverändert, Quelle und "
              "Vorlage im Archiv; Sicherungen gleich" % art, r.stdout[-1500:] + str(nach))
        zr = lauf(heim, desktop, "--zurueck")
        check(zr.returncode == 0 and not os.path.lexists(os.path.join(heim, KN, "eigen.toml"))
              and lies(heim, KN + "/zwei.toml") == "# schon von 1.1 (Testbaum)\n"
              and lies(heim, "vorlagen-dms/eigen2.conf") == VORLAGE2 and nach_rueckweg(st0, heim) == []
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.9c (%s): Rückweg – Kopie weg, die Datei von 1.1 bleibt, Vorlage wieder mit dank16; Baum wie vorher" % art,
              zr.stdout[-800:] + str(nach_rueckweg(st0, heim)))
        shutil.rmtree(heim, ignore_errors=True)
    # ohne matugen/alpe/configs: der Umzug legt die Ordner an, der Rückweg entfernt sie wieder; eine nach dem Umzug
    # geänderte Kopie bleibt (genannt nicht nötig – sie gehört 1.1)
    heim, sich = baum_9c()
    st0 = baeume.stand(heim)
    lauf(heim, "KDE")
    da = os.path.isdir(os.path.join(heim, KN))
    zr = lauf(heim, "KDE", "--zurueck")
    check(da and zr.returncode == 0 and not os.path.lexists(os.path.join(heim, ".config/matugen/alpe"))
          and nach_rueckweg(st0, heim) == [],
          "F1.9c: matugen/alpe/configs neu angelegt und nach dem Rückweg wieder weg; Baum wie vorher",
          zr.stdout[-600:] + str(nach_rueckweg(st0, heim)))
    heim, sich = baum_9c()
    lauf(heim, "KDE")
    baeume.datei(heim, KN + "/eigen.toml", "# nach dem Umzug in 1.1 geändert\n")
    zr = lauf(heim, "KDE", "--zurueck")
    check(zr.returncode == 0 and lies(heim, KN + "/eigen.toml") == "# nach dem Umzug in 1.1 geändert\n"
          and lies(heim, "vorlagen-dms/eigen2.conf") == VORLAGE2
          and "~/%s/eigen.toml nach dem Umzug geändert – bleibt" % KN in zr.stdout and "von Alpe 1.1 geschrieben" not in zr.stdout,
          "F1.9c: eine nach dem Umzug geänderte Kopie bleibt im Rückweg und wird so genannt (C4); die Vorlage kommt "
          "trotzdem zurück", zr.stdout[-600:])
    # C2 zu F1.9c: matugen liegt unter XDG_CONFIG_HOME – mit XDG_CONFIG_HOME=~/.konf kommen config.toml, die
    # Konfigurationen unter dms/configs und ihre Vorlagen von dort; die Kopie entsteht unter ~/.konf/matugen/alpe/configs
    heim, sich = baum("hyprland")
    os.rename(os.path.join(heim, ".config"), os.path.join(heim, "dotfiles-konf"))
    baeume.verweis(heim, ".konf", "dotfiles-konf")
    baeume.datei(heim, "dotfiles-konf/matugen/dms/configs/eigen.toml", KONF_EIGEN)
    baeume.datei(heim, "vorlagen-dms/eigen2.conf", VORLAGE2)
    xdg = {"XDG_CONFIG_HOME": os.path.join(heim, ".konf")}
    st0 = baeume.stand(heim)
    pr = lauf(heim, "Hyprland", "--check", extra=xdg)
    r = lauf(heim, "Hyprland", extra=xdg)
    kopie = lies(heim, "dotfiles-konf/matugen/alpe/configs/eigen.toml")
    vorlage_neu = lies(heim, "vorlagen-dms/eigen2.conf")
    eigene_neu = lies(heim, "dotfiles-konf/matugen/templates/eigene.conf")
    zr = lauf(heim, "Hyprland", "--zurueck", extra=xdg)
    check(pr.returncode == 0 and "matugen, ~/.konf/matugen/alpe/configs/eigen.toml: eigene Konfiguration" in pr.stdout
          and r.returncode == 0 and kopie == KONF_EIGEN.replace("{{dank16.", "{{palette16.")
          and "palette16term" in (vorlage_neu or "") and eigene_neu is not None
          and zr.returncode == 0 and not os.path.lexists(os.path.join(heim, "dotfiles-konf/matugen/alpe"))
          and lies(heim, "vorlagen-dms/eigen2.conf") == VORLAGE2,
          "C2 zu F1.9c: XDG_CONFIG_HOME=~/.konf – config.toml, dms/configs und ihre Vorlagen von dort, die Kopie unter "
          "~/.konf/matugen/alpe/configs; der Rückweg nimmt alles zurück", pr.stdout[-1500:] + r.stdout[-800:])
    shutil.rmtree(heim, ignore_errors=True)
    # Nr. 155 (8): alle «.config/»-Muster von EINBINDUNGEN relativ zu XDG_CONFIG_HOME (hier ~/.konf, ein echter Ordner):
    # kitty, GTK und Ghostty unter ~/.konf werden umgestellt, die neuen Ausgabedateien entstehen dort; eine gleichnamige
    # Datei unter ~/.config (nicht gelesen) bleibt; ~/.emacs.el (festes HOME) wird weiter umgestellt; der Rückweg nimmt
    # alles zurück
    heim, sich = baum("hyprland")
    os.rename(os.path.join(heim, ".config"), os.path.join(heim, ".konf"))
    baeume.datei(heim, ".config/kitty/kitty.conf", "include dank-theme.conf\n")
    baeume.datei(heim, ".emacs.el", "(load-theme 'dank-emacs t)\n")
    xdg = {"XDG_CONFIG_HOME": os.path.join(heim, ".konf")}
    vorher8 = {n: lies(heim, n) for n in (".konf/kitty/kitty.conf", ".konf/gtk-3.0/gtk.css", ".konf/ghostty/config",
                                          ".emacs.el", ".config/kitty/kitty.conf")}
    pr = lauf(heim, "Hyprland", "--check", extra=xdg)
    r = lauf(heim, "Hyprland", extra=xdg)
    nach8 = {n: lies(heim, n) for n in vorher8}
    neu8 = [n for n in (".konf/kitty/alpe-theme.conf", ".konf/kitty/alpe-tabs.conf", ".konf/ghostty/themes/alpecolors")
            if os.path.isfile(os.path.join(heim, n))]
    zr = lauf(heim, "Hyprland", "--zurueck", extra=xdg)
    zurueck8 = {n: lies(heim, n) for n in vorher8}
    check(pr.returncode == 0 and "kitty, ~/.konf/kitty/kitty.conf" in pr.stdout and r.returncode == 0
          and "alpe-theme.conf" in (nach8[".konf/kitty/kitty.conf"] or "") and "dank-theme.conf" not in nach8[".konf/kitty/kitty.conf"]
          and "alpe-colors.css" in (nach8[".konf/gtk-3.0/gtk.css"] or "")
          and "alpecolors" in (nach8[".konf/ghostty/config"] or "") and len(neu8) == 3
          and nach8[".emacs.el"] == "(load-theme 'alpe-emacs t)\n"
          and nach8[".config/kitty/kitty.conf"] == vorher8[".config/kitty/kitty.conf"]
          and zr.returncode == 0 and zurueck8 == vorher8,
          "Nr. 155 (8): XDG_CONFIG_HOME=~/.konf – kitty, GTK und Ghostty dort umgestellt, neue Ausgabedateien dort, "
          "~/.config/kitty/kitty.conf bleibt, ~/.emacs.el (festes HOME) umgestellt, der Rückweg nimmt alles zurück",
          pr.stdout[-1500:] + r.stdout[-800:] + zr.stdout[-600:] + str(nach8) + str(neu8) + str(zurueck8))
    shutil.rmtree(heim, ignore_errors=True)
    # Nr. 154 (10): eine Konfiguration unter dms/configs, die eine Vorlage in ~/dux-shell nennt – die Kopie entsteht, die
    # Vorlage im Baum von 1.0 wird nur genannt
    heim, sich = baum_9c()
    baeume.datei(heim, "dux-shell/quickshell/matugen/aus-dms.conf", "farbe = {{dank16.color6}}\n")
    baeume.datei(heim, KA + "/aus10.toml", "[templates.aus10]\ninput_path = \"~/dux-shell/quickshell/matugen/aus-dms.conf\"\n")
    st_g = baeume.stand(heim, ["dux-shell"])
    r = lauf(heim, "KDE")
    check(r.returncode == 0 and os.path.isfile(os.path.join(heim, KN, "aus10.toml"))
          and "~/dux-shell/quickshell/matugen/aus-dms.conf liegt in einem Git-Arbeitsbaum von 1.0" in r.stdout
          and baeume.unterschiede(st_g, baeume.stand(heim, ["dux-shell"])) == [],
          "F1.9c, Nr. 154 (10): Vorlage einer Konfiguration aus dms/configs in ~/dux-shell – nur genannt, der Baum bleibt",
          r.stdout[-1200:])

    # Punkt 2.2: Abbruch an jeder Stelle des Schritts mit den Konfigurationen, dann fortgesetzt bzw. zurückgenommen
    stellen9c = 0
    for n in range(1, 900):
        heim, sich = baum_9c()
        st0, st_sich = baeume.stand(heim), baeume.stand(heim, sich)
        ab = lauf(heim, "KDE", extra={"ALPE_UMZUG_ABBRUCH": str(n)})
        if ab.returncode == 0:
            break
        try:
            status = juengstes(heim)["schritte"].get("einbindungen", {}).get("status")
        except (OSError, ValueError):
            status = None
        if not ein_plan(heim) or status == "fertig":
            shutil.rmtree(heim, ignore_errors=True)
            continue
        stellen9c += 1
        if n % 2:
            fort = lauf(heim, "KDE")
            ok = fort.returncode == 0 and lies(heim, KN + "/eigen.toml") == KONF_EIGEN.replace("{{dank16.", "{{palette16.") \
                and "palette16term" in lies(heim, "vorlagen-dms/eigen2.conf")
        else:
            fort = lauf(heim, "KDE", "--zurueck")
            ok = fort.returncode == 0 and nach_rueckweg(st0, heim) == [] \
                and not os.path.lexists(os.path.join(heim, ".config/matugen/alpe"))
        reste = [x for o in (KN, "vorlagen-dms") if os.path.isdir(os.path.join(heim, o))
                 for x in os.listdir(os.path.join(heim, o)) if x.endswith(".neu")]
        check(ab.returncode == 99 and ok and not reste and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.9c: Abbruch an Stelle %d, dann %s – keine Temp-Reste, Sicherungen unverändert"
              % (n, "fortgesetzt" if n % 2 else "Rückweg"), ab.stdout[-300:] + fort.stdout[-400:] + str(reste))
        shutil.rmtree(heim, ignore_errors=True)
    check(stellen9c >= 25, "F1.9c: Abbruchstellen im Schritt «Einbindungen» (mit Konfigurationen) erzwungen: %d" % stellen9c)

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
    def lauf_pty(heim, antwort, *args, extra=None, desktop="KDE"):
        baeume.heim_pruefen(heim)
        zusatz = dict(attrappen)
        zusatz.update({"ALPE_UMZUG_NUR_TEMP": "1", "ALPE_UMZUG_WURZEL": wurzel,
                       "XDG_DATA_DIRS": os.path.join(wurzel, "usr", "share"),
                       "ATTRAPPE_KREADCONFIG6_AUSGABE": "org.alpe.desktop"})
        zusatz.update(boot_fuer(args))
        zusatz.update(extra or {})
        env = baeume.umgebung(heim, desktop, pfad_vorne=[fallen], extra=zusatz)
        master, slave = os.openpty()
        p = subprocess.Popen([sys.executable, "-I", UMZUG] + list(args), stdin=slave, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, text=True, env=env, cwd=heim)
        os.close(slave)
        os.write(master, antwort.encode() + b"\n")
        out, err = p.communicate(timeout=180)
        os.close(master)
        return p.returncode, out + err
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
         r"geändert \(Inode, Änderungszeit\): (.+)",
         lambda m, st0, st1, ar, z: m.group(1) + ".vor-alpe-1.1" in st1 and m.group(1) + ".vor-alpe-1.1" not in st0),
        ("Ordnerzeiten ausserhalb der Bäume …/alpe bleiben auf dem Stand des Rückwegs (Nr. 153 (9))",
         r"geändert \(Änderungszeit\): (.+)",
         lambda m, st0, st1, ar, z: st0[m.group(1)][0] == "ordner" and not in_alpe_baum(m.group(1))),
    )

    def archiv_namen(heim, gen=""):
        with tarfile.open(os.path.join(heim, ".config/alpe/umzug-1.1", gen, "sicherung.tar.gz"), "r:gz") as tar:
            return {m.name.rstrip("/") for m in tar.getmembers()}

    def abweichungen(st0, st1, ar, regeln, z):
        """(nicht erlaubte Zeilen, {Grund: Zahl der Treffer}); Z wie bei ERLAUBT_RUECKWEG."""
        offen, treffer = [], {}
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
    # robust für Gegenproben gegen Stände ohne die Liste
    liste_kde = getattr(werkzeug, "rueckweg_liste", lambda d: ["(rueckweg_liste fehlt)"])("kde")
    liste_hypr = getattr(werkzeug, "rueckweg_liste", lambda d: ["(rueckweg_liste fehlt)"])("hyprland")
    alle_regeln_getroffen = {}
    for art, desktop in (("kde", "KDE"), ("hyprland", "Hyprland")):
        liste = liste_kde if art == "kde" else liste_hypr
        for mit_umzug_ordner in (False, True):
            heim, sich = baum(art, mit_umzug_ordner=mit_umzug_ordner)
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
                 "vorher, Nr. 58)", r"geändert \(Inhalt, Inode, Änderungszeit\): \.config/hypr/dms/windowrules\.lua"),
                ("geänderte Kopien in hypr/alpe/ (Regeln, layout.lua) bleiben samt ihrem Ordner (Plan 7.7)",
                 r"neu: \.config/hypr/alpe(/windowrules\.lua|/layout\.lua)?"),
            ]
        st_vor = baeume.stand(heim)
        zr = lauf(heim, desktop, "--zurueck")
        regeln = ERLAUBT_RUECKWEG + tuple((g, m, lambda *_a: True) for g, m in NACH_DEM_UMZUG)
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
              and all(g in treffer for g, _m in NACH_DEM_UMZUG)
              and lies(heim, ".config/alpe/settings.json") == einstellungen
              and os.path.isfile(os.path.join(heim, ".config/alpe/plugins/nachUmzug/plugin.json")) and ok_regeln
              and baeume.unterschiede(st_sich, baeume.stand(heim, sich)) == [],
              "F1.11 (%s): was nach dem Umzug geändert wurde, bleibt (Einstellungen, neues Plugin%s); jede weitere "
              "Abweichung mit Grund; Sicherungen bytegleich"
              % (art, ", Regeln als DMS-RULE mit den IDs von 1.0, geänderte Kopien in hypr/alpe/" if art == "hyprland" else ""),
              "%s\nTreffer: %s\nnicht erlaubt: %s" % (zr.stdout[-500:], sorted(treffer), offen))
        shutil.rmtree(heim, ignore_errors=True)

    # Seit F1.5 ruft Schritt 5 unter KDE «lockscreen.sh install» mit Attrappen für kreadconfig6, kwriteconfig6 (nur
    # plasmashellrc, kscreenlockerrc) und den Greeter; jede andere Attrappe (systemctl, busctl, qdbus6, Pakete …) bleibt
    # unberührt
    neue_aufrufe = open(attrappen_protokoll, encoding="utf-8").read()[len(attrappen_vorher):].splitlines()
    # F1.7: systemctl nur in den drei Läufen mit --jetzt und der Antwort «j» (gelingt; daemon-reload scheitert; start
    # scheitert) – genau diese fünf Aufrufe in dieser Folge
    jetzt = ["systemctl --user daemon-reload", "systemctl --user start alpe.service", "systemctl --user daemon-reload",
             "systemctl --user daemon-reload", "systemctl --user start alpe.service"]
    systemctl_ok = [a for a in neue_aufrufe if a.startswith("systemctl")] == jetzt
    neue_aufrufe = [a for a in neue_aufrufe if not a.startswith("systemctl")]
    fremd = [a for a in neue_aufrufe if not (
        (a.startswith("kreadconfig6 --file ") and a.split()[2] in ("plasmashellrc", "kscreenlockerrc"))
        or a.startswith("kscreenlocker_greet --testing --shell org.alpe.desktop")
        or (a.startswith("kwriteconfig6 --file ") and a.split()[2] in ("plasmashellrc", "kscreenlockerrc", "kwinrc",
                                                                         "kglobalshortcutsrc", "kwinrulesrc"))
        # F1.6: die Brücke von 1.0 entladen und genau ihre Aktionen abmelden
        or a == "busctl --user call org.kde.KWin /Scripting org.kde.kwin.Scripting unloadScript s dms-bridge"
        or re.fullmatch(r"busctl --user call org\.kde\.kglobalaccel /kglobalaccel org\.kde\.KGlobalAccel unregister ss "
                        r"kwin dms-(launcher|clipboard|processlist|settings|notifications|control-center|dash|powermenu|"
                        r"notepad)", a))]
    check(not os.path.exists(fallen_protokoll) and open(attrappen_protokoll, encoding="utf-8").read().startswith(attrappen_vorher)
          and not fremd and systemctl_ok,
          "F1.1–F1.10: kein fremdes Programm aufgerufen (keine Falle – auch kein sudo, pacman, paru, dnf –), Attrappen nur "
          "kreadconfig6 (plasmashellrc, kscreenlockerrc), kwriteconfig6 (plasmashellrc, kscreenlockerrc, kwinrc, "
          "kglobalshortcutsrc, kwinrulesrc), der Greeter, busctl (Brücke von 1.0 entladen, ihre neun Aktionen abmelden) und "
          "systemctl nur in den drei Läufen mit --jetzt und «j» (%d übrige Aufrufe)" % len(neue_aufrufe),
          (open(fallen_protokoll, encoding="utf-8").read() if os.path.exists(fallen_protokoll) else "") + str(fremd))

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
        handle.write('#!/bin/sh\necho "paru $*" >>"%s"\ncp -R "%s/usr" "$ALPE_UMZUG_WURZEL/"\n' % (attr12_protokoll, wurzel))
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
        handle.write('#!/bin/sh\necho "qs $*" >>"%s"\nexit 1\n' % attr12_protokoll)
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
    check(o_kaputt[0] == 3 and o_kaputt[1].startswith("alpe umzug --offen: Stand nicht lesbar (JSONDecodeError")
          and i_kaputt[0] == 1 and "endete mit 3 – nichts geändert" in i_kaputt[1] and "[j/N]" not in i_kaputt[1]
          and u_kaputt[0] == 1 and "Stand des Umzugs nicht lesbar («alpe umzug --offen» endete mit 3" in u_kaputt[1]
          and "kein Umzug ausgelöst" in u_kaputt[1] and "nicht im Entwicklungsmodus" in u_kaputt[1]
          and "[j/N]" not in u_kaputt[1] and stand12() == a12
          and baeume.unterschiede(st_heim, baeume.stand(heim)) == [],
          "F1.12 (CD2): unlesbares Protokoll – «alpe umzug --offen» 3 mit Grund, install.sh 1 («nichts geändert»), «alpe "
          "update» warnt und nimmt den bisherigen Weg (1); kein git, kein Paketbefehl, keine Rückfrage, Baum samt Zeiten "
          "unverändert", "%s\n---\n%s\n---\n%s\nAufrufe: %s" % (o_kaputt, i_kaputt[1][-400:], u_kaputt[1][-500:],
                                                            stand12()[len(a12):]))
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
finally:
    shutil.rmtree(tmp, ignore_errors=True)
    for h in heime:
        shutil.rmtree(h, ignore_errors=True)
    for art in ("kde", "hyprland"):
        try:
            shutil.rmtree(baeume_sicherungen[art][0], ignore_errors=True)
        except (NameError, KeyError):
            pass

print()
print("%d FEHLER" % failures if failures else "alle Prüfungen bestanden")
sys.exit(1 if failures else 0)
