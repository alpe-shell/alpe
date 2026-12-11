#!/usr/bin/env python3
"""Alpe: gemeinsames Gerüst der Tests des Umzugs 1.0 → 1.1 (F1; Plan 7, 7.9, 7.10, 0.8 Nr. 152) – kein eigener Test,
darum ohne «test_» im Namen. Die Prüfungen stehen in tests/test_umzug_*.py, je Datei eine Gruppe von Schritten des
Umzugs; tools/test.sh lässt sie nebeneinander laufen, jede mit eigenem HOME und eigener Temp-Wurzel (TMPDIR), damit die
Selbstprobe nur die eigenen Ordner zählt (Nachtlauf vom 07.12.2026, Teil 1; vorher eine Datei tests/test_umzug.py).

Beim Import geschieht nichts ausser Definitionen. Jede Testdatei prüft als Erstes ihr eigenes HOME (Wächter, vor dem
Import dieses Moduls) und ruft dann aufbau(__file__): Wurzel der Temp-HOMEs, Wächter-Probe, Fallen unter den echten
Namen, Selbstprobe der aufrufenden Datei, Attrappen über ALPE_*, das Werkzeug als Modul und die Paketwurzel. Die Helfer
(baum, lauf, protokoll, juengstes, umzug_unterschiede, nach_rueckweg, werkzeug_code, lauf_pty …) stehen hier im Wortlaut
der Abschnitte, aus denen sie stammen; sie lesen den Zustand, den aufbau() setzt.
"""
import fcntl  # noqa: F401 – die Abschnitte nutzen fcntl (Sperre), importiert hier wie zuvor in F1.1
import fnmatch
import hashlib  # noqa: F401 – wie zuvor in F1.2 für alle späteren Abschnitte
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile  # noqa: F401 – wie zuvor in F1.2
import tempfile
import time  # noqa: F401 – wie zuvor in F1.2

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


def passt(rel, name):
    """Trifft ein Name der Schutzliste (Plan 7.10) auf den relativen Pfad einer Sicherung?"""
    if name.startswith("~/"):
        return rel == name[2:]
    if name.endswith("/"):
        return name[:-1] in rel.split("/")
    return any(fnmatch.fnmatchcase(teil, name) for teil in rel.split("/"))


# Zustand, den aufbau() setzt (vorher Variablen auf oberster Ebene von tests/test_umzug.py)
tmp = None
heime = []
echt = probe = fallen = fallen_protokoll = vorher_temp = selbst = None
attrappen_protokoll = attrappen = a1 = a2 = falle = None
spec = werkzeug = attrappen_vorher = wurzel = leer_wurzel = None
UMZUG = os.path.join(REPO, "tools", "umzug.py")


def aufbau(datei):
    """Gerüst einer Testdatei DATEI (ihr __file__): Wurzel der Temp-HOMEs, Wächter-Probe, Fallen, Selbstprobe von DATEI,
    Attrappen; dann das Werkzeug als Modul und die Paketwurzel (vorher F1.1) und die leere Paketwurzel (vorher F1.4)."""
    global tmp, heime, echt, probe, fallen, fallen_protokoll, vorher_temp, selbst, attrappen_protokoll, attrappen
    global a1, a2, falle, spec, werkzeug, attrappen_vorher, wurzel, leer_wurzel
    # Wurzel aller Temp-HOMEs dieses Tests (unter dem Temp-Ordner; neues_heim() prüft jedes einzelne); weitere Bäume in
    # «heime», abgeräumt in aufraeumen(), auch nach einem Absturz
    tmp = tempfile.mkdtemp(prefix="alpe-test-umzug-", dir=baeume.TEMP)
    heime = []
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
    # A1 des Prüfers zu Teil 1: das Kind bekommt denselben TMPDIR (baeume.TEMP) – sonst legte es seine Temp-Ordner unter
    # /tmp an, während hier unter dem eigenen TMPDIR des Teils gezählt wird
    vorher_temp = sorted(n for n in os.listdir(baeume.TEMP) if n.startswith("alpe-test-umzug-"))
    # Nachtlauf vom 13.12.2026, Teil 4 (Muster b6d6538): statt /var/empty (fehlt etwa auf ubuntu-latest) ein HOME
    # ausserhalb des Temp-Ordners, das es überall gibt («/»), und eines, das es nirgends gibt
    fehlt = "/alpe-test-umzug-heim-fehlt-%d" % os.getpid()
    while os.path.lexists(fehlt):
        fehlt += "-x"
    for fremd in (echt, "/", fehlt):
        selbst = subprocess.run([sys.executable, "-I", os.path.abspath(datei)], capture_output=True, text=True,
                                timeout=30, env={"HOME": fremd, "PATH": fallen + os.pathsep + "/usr/bin:/bin",
                                                 "LANG": "C.UTF-8", "ALPE_UMZUG_SELBSTPROBE": "1",
                                                 "TMPDIR": baeume.TEMP})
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

    # --- vorher F1.1: das Werkzeug als Modul, die Paketwurzel ------------------------------------------------------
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
    # --- vorher F1.4: eine Paketwurzel ohne Pakete -----------------------------------------------------------------
    leer_wurzel = os.path.join(tmp, "wurzel-leer")
    os.makedirs(leer_wurzel, exist_ok=True)


def aufraeumen():
    """Wie zuvor «finally» von tests/test_umzug.py: die Wurzel und alle Bäume weg, auch nach einem Absturz."""
    if tmp:
        shutil.rmtree(tmp, ignore_errors=True)
    for h in heime:
        shutil.rmtree(h, ignore_errors=True)


def schluss():
    print()
    print("%d FEHLER" % failures if failures else "alle Prüfungen bestanden")
    sys.exit(1 if failures else 0)


def keine_falle(datei):
    """Am Ende jeder Testdatei (Gerüst): kein Aufruf hat eine Falle erreicht."""
    check(not os.path.exists(fallen_protokoll), "%s: keine Falle" % os.path.basename(datei),
          open(fallen_protokoll, encoding="utf-8").read() if os.path.exists(fallen_protokoll) else "")


def keine_fremden_aufrufe(datei, jetzt=()):
    """Vorher einmal am Ende von F1.11 in tests/test_umzug.py, für alle Läufe von F1.1 bis F1.10; jetzt je Testdatei
    über ihr eigenes Protokoll der Attrappen (Wortlaut der Bedingung). JETZT: die erwarteten Aufrufe von systemctl in
    dieser Datei (nur in tests/test_umzug_dienste.py, die drei Läufe mit --jetzt und «j»)."""
    # Seit F1.5 ruft Schritt 5 unter KDE «lockscreen.sh install» mit Attrappen für kreadconfig6, kwriteconfig6 (nur
    # plasmashellrc, kscreenlockerrc) und den Greeter; jede andere Attrappe (systemctl, busctl, qdbus6, Pakete …) bleibt
    # unberührt
    neue_aufrufe = open(attrappen_protokoll, encoding="utf-8").read()[len(attrappen_vorher):].splitlines()
    systemctl_ok = [a for a in neue_aufrufe if a.startswith("systemctl")] == list(jetzt)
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
          "%s: kein fremdes Programm aufgerufen (keine Falle – auch kein sudo, pacman, paru, dnf –), Attrappen nur "
          "kreadconfig6 (plasmashellrc, kscreenlockerrc), kwriteconfig6 (plasmashellrc, kscreenlockerrc, kwinrc, "
          "kglobalshortcutsrc, kwinrulesrc), der Greeter, busctl (Brücke von 1.0 entladen, ihre neun Aktionen abmelden) und "
          "systemctl %s (%d übrige Aufrufe)" % (os.path.basename(datei),
                                                 "nur in den drei Läufen mit --jetzt und «j»" if jetzt else "nie",
                                                 len(neue_aufrufe)),
          (open(fallen_protokoll, encoding="utf-8").read() if os.path.exists(fallen_protokoll) else "") + str(fremd)
          + " systemctl: " + str([a for a in open(attrappen_protokoll, encoding="utf-8").read()[len(attrappen_vorher):]
                                  .splitlines() if a.startswith("systemctl")]))


# ==== Helfer aus F1.1 (Wortlaut) =====================================================================================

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


# ==== Helfer aus 0.2 des Nachtlaufs vom 05.12.2026 (Wortlaut) ========================================================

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


# ==== Helfer aus F1.4 (Wortlaut) ======================================================================================

WA, WN = WP + "/51-dms-audio-aliases.conf", WP + "/51-alpe-audio-aliases.conf"
INHALT_NEU = "-- von 1.1 vor dem Umzug (Testbaum)\n"


def lies(heim, rel):
    with open(os.path.join(heim, rel), encoding="utf-8") as handle:
        return handle.read()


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


# ==== Helfer aus F1.5, F1.6 (Wortlaut) ================================================================================

def attrappen_seit(stand_text):
    return open(attrappen_protokoll, encoding="utf-8").read()[len(stand_text):].splitlines()


NL = ".local/share/applications/net.local.dms-screenshot.desktop"


# ==== Helfer aus F1.8a (Wortlaut) =====================================================================================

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


# ==== Helfer aus F1.9a, F1.9b (Wortlaut) ==============================================================================

def ein_plan(heim):
    try:
        return juengstes(heim).get("schritte", {}).get("einbindungen", {}).get("plan") or {}
    except (OSError, ValueError):
        return {}


stoeren = ("import os\nalt = u._ersetze_bytes\nzaehler = [0]\n"
           "def immer(p, a, n):\n    if p.endswith(ZIEL):\n        zaehler[0] += 1\n"
           "        open(p, 'ab').write(b'# fremd %d\\n' % zaehler[0])\n    return alt(p, a, n)\n")


# ==== Helfer aus F1.7 (Wortlaut) ======================================================================================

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
