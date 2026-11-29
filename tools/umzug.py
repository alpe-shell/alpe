#!/usr/bin/env python3
"""Alpe – Umzug von Alpe 1.0 auf 1.1 (Plan 7, 7.10; 0.8 Nr. 57, 150 (8), 152).

    alpe umzug                 Umzug ausführen bzw. fortsetzen (jeder fertige Schritt läuft nicht noch einmal)
    alpe umzug --check         Probelauf: zeigt, was 1.0 hinterlassen hat und was geschähe; ändert nichts
    alpe umzug --zurueck       Rückweg: nimmt die Schritte des Umzugs in umgekehrter Folge zurück (--check: nur zeigen)
    alpe umzug --nur-dateien   nur die Einstellungen (ruft «alpe start»; kommt mit F1.3)
    alpe umzug aufraeumen      alte Ordner von 1.0 entfernen (kommt mit F1.10)
    Option --jetzt             Units sofort umschalten (nur an einem Terminal und nach Rückfrage; kommt mit F1.7)

Aufbau (Plan 7.10): ein Schritt je Funktion mit Probelauf (probe), Ausführung (aus) und Rückweg (zurueck). Das Protokoll
~/.config/alpe/umzug-1.1/protokoll.json hält je Schritt den Status («begonnen», «fertig», «zurückgenommen») und wird
nach jeder Änderung atomar geschrieben (Temp-Datei im selben Ordner, dann umbenennen); ein abgebrochener Umzug setzt
beim ersten nicht fertigen Schritt fort. Genau eine Sperre (flock auf umzug-1.1/sperre) für alle Generationen
verhindert zwei Läufe. Nach einem Rückweg legt ein neuer Umzug eine weitere Generation umzug-1.1/<Zeitstempel>/ mit
eigenem Protokoll und Archiv an; die vorige bleibt unverändert (Nr. 152 (12)). SCHUTZ_NAMEN ist die eine Schutzliste
für alle Schritte: darin wird nie geschrieben, nichts umbenannt, gelöscht oder verändert – ausgenommen die eigenen
Dateien des Umzugs unter umzug-1.1/ (EIGENE_DATEIEN, Generationsordner) und neue Unterordner unter plugins.beiseite/.

Fremde Programme nur über ALPE_*-Variablen. Für Tests: ALPE_UMZUG_NUR_TEMP=1 lässt das Werkzeug abbrechen, wenn HOME
nicht unter dem Temp-Ordner liegt; ALPE_UMZUG_ABBRUCH=N bricht an der N-ten Abbruchstelle hart ab (Rückgabewert 99);
ALPE_UMZUG_WURZEL setzt die Wurzel für die Dateien des Pakets (Vorgabe /), ALPE_UMZUG_FREI den freien Platz in Byte.

Rückgabewerte: 0 erledigt (oder nichts zu tun), 1 Fehler, 2 Aufruf/Abbruch ohne Temp-HOME, 3 noch nicht verfügbar,
75 ein anderer Umzug hält die Sperre, 99 erzwungener Abbruch (nur Tests).
"""
import argparse
import fcntl
import fnmatch
import json
import os
import shutil
import sys
import tempfile
import time

FORMAT = 1
UMZUG_ORDNER = "umzug-1.1"

# Die Schutzliste (Plan 7.10, Nachtrag 3 vom 03.12.2026; Namensmuster nach 0.8 Nr. 148 (5), 149 (3)): Namen von
# Pfadteilen (Muster wie bei «tar --exclude»), Ordnernamen mit «/» am Ende, feste Pfade relativ zu HOME mit «~/».
SCHUTZ_NAMEN = (
    ".dms-backups", ".alpe-backups", "*.vor-alpe", "*.vor-alpe-*", "*.vor-umzug", "*.bak", "*.dms-backup",
    "*.alpe-backup", "layout.vorher*.json", "design-sicherung/", "umzug-1.1/", "plugins.beiseite/", "*.vor-phase-a",
    "*.vor-d7", "~/.local/bin/alpe.vorher", "~/.local/bin/dms.vor-alpe",
)
# Eigene Dateien des Umzugs unter umzug-1.1/ bzw. in einem Generationsordner (Ausnahme der Schutzliste, Plan 7.10)
EIGENE_DATEIEN = ("protokoll.json", "sperre", "sicherung.tar.gz", "fertig")

# --- Umgebung -------------------------------------------------------------------------------------------------------

HOME = os.path.expanduser("~")


def xdg(name, vorgabe):
    wert = os.environ.get(name, "")
    return wert if os.path.isabs(wert) else os.path.join(HOME, vorgabe)


KONF = xdg("XDG_CONFIG_HOME", ".config")
STATE = xdg("XDG_STATE_HOME", ".local/state")
CACHE = xdg("XDG_CACHE_HOME", ".cache")
DATEN = xdg("XDG_DATA_HOME", ".local/share")
UMZUG = os.path.join(KONF, "alpe", UMZUG_ORDNER)
WURZEL = os.environ.get("ALPE_UMZUG_WURZEL", "/")


def rel(pfad):
    """Pfad relativ zu HOME (für die Schutzliste und die Ausgabe)."""
    try:
        r = os.path.relpath(pfad, HOME)
    except ValueError:
        return pfad
    return pfad if r.startswith("..") else r


def zeige(pfad):
    r = rel(pfad)
    return pfad if os.path.isabs(r) else "~/" + r


def ist_geschuetzt(pfad):
    """Liegt PFAD (absolut oder relativ zu HOME) in oder unter einer Sicherung der Schutzliste?"""
    r = rel(pfad) if os.path.isabs(pfad) else pfad
    teile = [t for t in r.split("/") if t not in ("", ".")]
    for name in SCHUTZ_NAMEN:
        if name.startswith("~/"):
            fest = name[2:].split("/")
            if teile[:len(fest)] == fest:
                return True
        elif name.endswith("/"):
            if name[:-1] in teile:
                return True
        elif any(fnmatch.fnmatchcase(t, name) for t in teile):
            return True
    return False


def eigene_datei(pfad):
    """Eigene Datei des Umzugs (Ausnahme der Schutzliste): EIGENE_DATEIEN und ihre Temp-Dateien (*.neu) direkt unter
    umzug-1.1/ oder einem Generationsordner darin."""
    ordner, name = os.path.split(pfad)
    if ordner != UMZUG and os.path.dirname(ordner) != UMZUG:
        return False
    return name in EIGENE_DATEIEN or (name.endswith(".neu") and any(name.startswith(e + ".") for e in EIGENE_DATEIEN))


# --- Abbruchstellen (nur Tests) und atomares Schreiben ---------------------------------------------------------------

_abbruch_zaehler = 0


def abbruchstelle(wo):
    """Mit ALPE_UMZUG_ABBRUCH=N endet der Prozess an der N-ten Stelle hart (wie ein Absturz, ohne Aufräumen)."""
    global _abbruch_zaehler
    _abbruch_zaehler += 1
    ziel = os.environ.get("ALPE_UMZUG_ABBRUCH", "")
    if ziel.isdigit() and int(ziel) == _abbruch_zaehler:
        print("ABBRUCH (erzwungen) an Stelle %d: %s" % (_abbruch_zaehler, wo))
        sys.stdout.flush()
        os._exit(99)


def schreibe_atomar(pfad, daten):
    """Datei über eine Temp-Datei im Zielordner schreiben, dann umbenennen (Plan 7.10). Nie in eine Sicherung."""
    if ist_geschuetzt(pfad) and not eigene_datei(pfad):
        raise RuntimeError("Schutzliste: %s wird nicht geschrieben" % zeige(pfad))
    temp = "%s.%d.neu" % (pfad, os.getpid())
    with open(temp, "wb") as handle:
        handle.write(daten)
        handle.flush()
        os.fsync(handle.fileno())
    abbruchstelle("vor dem Umbenennen von %s" % os.path.basename(pfad))
    os.replace(temp, pfad)
    abbruchstelle("nach dem Umbenennen von %s" % os.path.basename(pfad))


def reste_entfernen(ordner):
    """Liegengebliebene eigene Temp-Dateien (*.<pid>.neu) eines abgebrochenen Laufs entfernen – nur die eigenen."""
    try:
        namen = os.listdir(ordner)
    except FileNotFoundError:
        return
    for name in namen:
        teile = name.rsplit(".", 2)
        if (len(teile) == 3 and teile[2] == "neu" and teile[1].isdigit() and teile[0] in EIGENE_DATEIEN
                and os.path.isfile(os.path.join(ordner, name))):
            os.remove(os.path.join(ordner, name))


# --- Generationen und Protokoll -------------------------------------------------------------------------------------

def generationen():
    """Ordner aller Generationen mit Protokoll, älteste zuerst: umzug-1.1/ selbst, dann umzug-1.1/<Zeitstempel>/."""
    liste = []
    if os.path.isfile(os.path.join(UMZUG, "protokoll.json")):
        liste.append(UMZUG)
    try:
        namen = sorted(os.listdir(UMZUG))
    except FileNotFoundError:
        namen = []
    for name in namen:
        pfad = os.path.join(UMZUG, name)
        if len(name) >= 15 and name[:8].isdigit() and name[8] == "-" and os.path.isfile(os.path.join(pfad, "protokoll.json")):
            liste.append(pfad)
    return liste


def lies_protokoll(ordner):
    with open(os.path.join(ordner, "protokoll.json"), encoding="utf-8") as handle:
        return json.load(handle)


def schreibe_protokoll(ordner, protokoll):
    protokoll["geaendert"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    daten = (json.dumps(protokoll, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    schreibe_atomar(os.path.join(ordner, "protokoll.json"), daten)


def neue_generation_ordner():
    """Ordner für eine neue Generation: umzug-1.1/ selbst für die erste, sonst umzug-1.1/<Zeitstempel>/ (neu)."""
    if not generationen():
        return UMZUG
    stempel = time.strftime("%Y%m%d-%H%M%S")
    pfad = os.path.join(UMZUG, stempel)
    n = 2
    while os.path.lexists(pfad):
        pfad = os.path.join(UMZUG, "%s-%d" % (stempel, n))
        n += 1
    return pfad


# --- Sperre ---------------------------------------------------------------------------------------------------------

def sperre_nehmen():
    """Die eine Sperre umzug-1.1/sperre (für alle Generationen). Gibt die offene Datei zurück oder None, wenn ein
    anderer Lauf sie hält."""
    os.makedirs(UMZUG, exist_ok=True)
    fd = os.open(os.path.join(UMZUG, "sperre"), os.O_RDWR | os.O_CREAT, 0o644)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        os.close(fd)
        return None
    return fd


def sperre_gehalten():
    """Nur lesend (Probelauf): hält gerade ein anderer Lauf die Sperre? Legt nichts an."""
    pfad = os.path.join(UMZUG, "sperre")
    if not os.path.isfile(pfad):
        return False
    fd = os.open(pfad, os.O_RDONLY)
    try:
        fcntl.flock(fd, fcntl.LOCK_SH | fcntl.LOCK_NB)
    except BlockingIOError:
        return True
    finally:
        os.close(fd)
    return False


# --- Schritt 1: Prüfen ----------------------------------------------------------------------------------------------

def _groesse(pfad):
    summe = 0
    for ort, ordner, dateien in os.walk(pfad):
        ordner[:] = [o for o in ordner if not ist_geschuetzt(os.path.join(ort, o))]
        for d in dateien:
            p = os.path.join(ort, d)
            if not os.path.islink(p) and not ist_geschuetzt(p):
                try:
                    summe += os.path.getsize(p)
                except OSError:
                    pass
    return summe


def befund():
    """Was 1.0 hinterlassen hat (nur lesen): erkannt, System, Fundstellen, Paket, Platz."""
    systemd = os.path.join(KONF, "systemd", "user")
    funde = []
    einstellungen = os.path.join(KONF, "dms", "settings.json")
    if os.path.isfile(einstellungen):
        funde.append("Einstellungen von 1.0: %s" % zeige(einstellungen))
    wants = []
    try:
        for name in sorted(os.listdir(systemd)):
            verweis = os.path.join(systemd, name, "dms.service")
            if name.endswith(".wants") and os.path.lexists(verweis):
                wants.append(name[:-len(".wants")])
    except FileNotFoundError:
        pass
    for ziel in wants:
        funde.append("Unit von 1.0 eingeschaltet: dms.service, gewollt von %s" % ziel)
    dropins = os.path.join(systemd, "dms.service.d")
    if os.path.isdir(dropins):
        namen = sorted(n for n in os.listdir(dropins) if n.endswith(".conf"))
        if namen:
            funde.append("Drop-ins an der Unit von 1.0: %s" % ", ".join(namen))
    erkannt = bool(funde)
    lokal = os.path.join(HOME, ".local", "bin", "alpe")
    if os.path.islink(lokal):
        funde.append("%s → %s (verdeckt /usr/bin/alpe)" % (zeige(lokal), os.readlink(lokal)))
    if os.path.isdir(os.path.join(HOME, "dux-shell")):
        funde.append("Shell-Code von 1.0: ~/dux-shell (bleibt)")
    desktop = os.environ.get("XDG_CURRENT_DESKTOP", "")
    if "KDE" in desktop.upper() or "KWIN" in desktop.upper():
        system = "kde"
    elif "HYPRLAND" in desktop.upper():
        system = "hyprland"
    elif "graphical-session.target" in wants:
        system = "kde"
    elif "hyprland-session.target" in wants:
        system = "hyprland"
    elif os.path.isfile(os.path.join(KONF, "kglobalshortcutsrc")):
        system = "kde"
    elif os.path.isdir(os.path.join(KONF, "hypr")):
        system = "hyprland"
    else:
        system = ""
    paket = [p for p in ("usr/lib/systemd/user/alpe.service", "usr/bin/alpe") if os.path.exists(os.path.join(WURZEL, p))]
    noetig = 2 * sum(_groesse(p) for p in (os.path.join(KONF, "dms"), os.path.join(STATE, "dms"),
                                           os.path.join(KONF, "alpe"))) + 10 * 1024 * 1024
    frei_text = os.environ.get("ALPE_UMZUG_FREI", "")
    frei = int(frei_text) if frei_text.isdigit() else shutil.disk_usage(KONF if os.path.isdir(KONF) else HOME).free
    return {"erkannt": erkannt, "system": system, "funde": funde, "paket": len(paket) == 2, "noetig": noetig,
            "frei": frei}


def _mb(n):
    return "%d MB" % ((n + 1024 * 1024 - 1) // (1024 * 1024))


def pruefen_probe(ctx):
    b = ctx["befund"]
    zeilen = ["System: %s" % {"kde": "KDE Plasma mit KWin", "hyprland": "Hyprland"}.get(b["system"], "nicht erkannt")]
    zeilen += ["gefunden: " + f for f in b["funde"]]
    zeilen.append("Paket alpe-shell: %s" % ("installiert" if b["paket"] else
                                           "fehlt (der Umzug zeigt den Befehl und wartet, Plan 7.2 Schritt 3)"))
    zeilen.append("Platz: frei %s, nötig etwa %s" % (_mb(b["frei"]), _mb(b["noetig"])))
    return zeilen


def pruefen_aus(ctx):
    b = ctx["befund"]
    if not b["system"]:
        raise SchrittFehler("Sitzung weder KDE noch Hyprland erkannt (XDG_CURRENT_DESKTOP) – Umzug angehalten")
    if b["frei"] < b["noetig"]:
        raise SchrittFehler("zu wenig Platz: frei %s, nötig etwa %s" % (_mb(b["frei"]), _mb(b["noetig"])))
    return {"system": b["system"], "funde": b["funde"], "paket": b["paket"]}


def pruefen_zurueck(ctx):
    """Schritt 1 schreibt nur das Protokoll – nichts zurückzunehmen."""
    return None


class SchrittFehler(Exception):
    pass


# Reihenfolge der Schritte (Plan 7.10); weitere kommen mit F1.2 ff.
SCHRITTE = (
    ("pruefen", "Prüfen", pruefen_probe, pruefen_aus, pruefen_zurueck),
)

# --- Abläufe --------------------------------------------------------------------------------------------------------


def status_text(s):
    return {"fertig": "fertig", "begonnen": "begonnen, wird fortgesetzt", "zurueckgenommen": "zurückgenommen",
            "fehler": "angehalten"}.get(s, "offen")


def aktuelle_generation():
    """(Ordner, Protokoll) der jüngsten Generation oder (None, None)."""
    liste = generationen()
    if not liste:
        return None, None
    return liste[-1], lies_protokoll(liste[-1])


def probelauf():
    ctx = {"befund": befund()}
    print("Alpe 1.0 → 1.1 – Probelauf (ändert nichts)")
    ordner, protokoll = aktuelle_generation()
    if not ctx["befund"]["erkannt"] and ordner is None:
        print("Keine Einrichtung von Alpe 1.0 gefunden – nichts umzuziehen.")
        return 0
    if sperre_gehalten():
        print("Ein Umzug läuft gerade (Sperre %s)." % zeige(os.path.join(UMZUG, "sperre")))
    neu = protokoll is None or protokoll.get("status") == "zurueckgenommen"
    if ordner is not None:
        print("Protokoll: %s (Status: %s)" % (zeige(os.path.join(ordner, "protokoll.json")),
                                              status_text(protokoll.get("status"))))
    if neu and ordner is not None:
        print("Ein neuer Umzug legt eine weitere Generation unter %s/<Zeitstempel>/ an." % zeige(UMZUG))
    for nr, (name, titel, probe, _aus, _zurueck) in enumerate(SCHRITTE, 1):
        s = "offen" if neu else protokoll.get("schritte", {}).get(name, {}).get("status", "offen")
        print("Schritt %d – %s: %s" % (nr, titel, status_text(s)))
        for zeile in probe(ctx):
            print("    " + zeile)
    return 0


def umziehen():
    ctx = {"befund": befund()}
    ordner, protokoll = aktuelle_generation()
    if not ctx["befund"]["erkannt"] and (ordner is None or protokoll.get("status") == "zurueckgenommen"):
        print("Keine Einrichtung von Alpe 1.0 gefunden – nichts umzuziehen.")
        return 0
    sperre = sperre_nehmen()
    if sperre is None:
        print("Ein anderer Umzug läuft gerade (Sperre %s) – später nochmals «alpe umzug»." % zeige(os.path.join(UMZUG, "sperre")))
        return 75
    try:
        ordner, protokoll = aktuelle_generation()
        if protokoll is None or protokoll.get("status") == "zurueckgenommen":
            ordner = neue_generation_ordner()
            os.makedirs(ordner, exist_ok=True)
            protokoll = {"format": FORMAT, "programm": "alpe umzug", "begonnen": time.strftime("%Y-%m-%dT%H:%M:%S"),
                         "generation": os.path.relpath(ordner, UMZUG), "status": "laeuft", "schritte": {},
                         "eintraege": []}
            schreibe_protokoll(ordner, protokoll)
            if ordner != UMZUG:
                print("Neue Generation: %s (die vorige bleibt unverändert)" % zeige(ordner))
        reste_entfernen(ordner)
        ctx["ordner"], ctx["protokoll"] = ordner, protokoll
        for nr, (name, titel, _probe, aus, _zurueck) in enumerate(SCHRITTE, 1):
            eintrag = protokoll["schritte"].setdefault(name, {})
            if eintrag.get("status") == "fertig":
                print("Schritt %d – %s: schon erledigt" % (nr, titel))
                continue
            eintrag.update({"status": "begonnen", "begonnen": time.strftime("%Y-%m-%dT%H:%M:%S")})
            schreibe_protokoll(ordner, protokoll)
            try:
                daten = aus(ctx)
            except SchrittFehler as fehler:
                eintrag.update({"status": "fehler", "meldung": str(fehler)})
                schreibe_protokoll(ordner, protokoll)
                print("Schritt %d – %s: %s" % (nr, titel, fehler))
                return 1
            eintrag.update({"status": "fertig", "fertig": time.strftime("%Y-%m-%dT%H:%M:%S")})
            eintrag.pop("meldung", None)
            if daten is not None:
                eintrag["daten"] = daten
            schreibe_protokoll(ordner, protokoll)
            print("Schritt %d – %s: fertig" % (nr, titel))
        print("Weitere Schritte folgen mit den nächsten Stücken von F1 (Plan 7.10).")
        return 0
    finally:
        os.close(sperre)


def zuruecknehmen(nur_zeigen):
    ordner, protokoll = aktuelle_generation()
    if protokoll is None or protokoll.get("status") == "zurueckgenommen":
        print("Kein Umzug zum Zurücknehmen.")
        return 1
    offen = [(nr, s) for nr, s in enumerate(SCHRITTE, 1)
             if protokoll["schritte"].get(s[0], {}).get("status") in ("fertig", "begonnen", "fehler")]
    if nur_zeigen:
        print("Rückweg – Probelauf (ändert nichts): %s" % zeige(os.path.join(ordner, "protokoll.json")))
        for nr, (name, titel, *_r) in reversed(offen):
            print("Schritt %d – %s: würde zurückgenommen" % (nr, titel))
        return 0
    sperre = sperre_nehmen()
    if sperre is None:
        print("Ein anderer Umzug läuft gerade (Sperre) – später nochmals «alpe umzug --zurueck».")
        return 75
    try:
        ctx = {"ordner": ordner, "protokoll": protokoll}
        for nr, (name, titel, _probe, _aus, zurueck) in reversed(offen):
            zurueck(ctx)
            protokoll["schritte"][name]["status"] = "zurueckgenommen"
            schreibe_protokoll(ordner, protokoll)
            print("Schritt %d – %s: zurückgenommen" % (nr, titel))
        protokoll["status"] = "zurueckgenommen"
        protokoll["zurueckgenommen"] = time.strftime("%Y-%m-%dT%H:%M:%S")
        schreibe_protokoll(ordner, protokoll)
        print("Rückweg fertig. Ein neuer «alpe umzug» legt eine weitere Generation an; diese bleibt liegen.")
        return 0
    finally:
        os.close(sperre)


def heim_im_temp():
    temp = os.path.realpath(tempfile.gettempdir())
    return os.path.realpath(HOME).startswith(temp + os.sep)


def main(argv=None):
    if os.environ.get("ALPE_UMZUG_NUR_TEMP") and not heim_im_temp():
        print("alpe umzug: ABBRUCH – HOME=%s liegt nicht unter dem Temp-Ordner (ALPE_UMZUG_NUR_TEMP)" % HOME)
        return 2
    teile = argparse.ArgumentParser(prog="alpe umzug", description="Umzug von Alpe 1.0 auf 1.1 (Plan 7)")
    teile.add_argument("befehl", nargs="?", choices=["aufraeumen"], help="aufraeumen: alte Ordner von 1.0 entfernen")
    teile.add_argument("--check", action="store_true", help="Probelauf: nur zeigen, nichts ändern")
    teile.add_argument("--zurueck", action="store_true", help="Rückweg")
    teile.add_argument("--nur-dateien", action="store_true", help="nur die Einstellungen (alpe start)")
    teile.add_argument("--jetzt", action="store_true", help="Units sofort umschalten (Terminal, Rückfrage)")
    args = teile.parse_args(argv)
    if args.befehl == "aufraeumen":
        print("alpe umzug aufraeumen: kommt mit F1.10 (Plan 7.10) – noch nicht verfügbar, nichts geändert.")
        return 3
    if args.nur_dateien:
        print("alpe umzug --nur-dateien: kommt mit F1.3 (Plan 7.10) – noch nicht verfügbar, nichts geändert.")
        return 3
    if args.zurueck:
        return zuruecknehmen(args.check)
    if args.check:
        return probelauf()
    return umziehen()


if __name__ == "__main__":
    sys.exit(main())
