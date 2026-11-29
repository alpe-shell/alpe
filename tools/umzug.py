#!/usr/bin/env python3
"""Alpe – Umzug von Alpe 1.0 auf 1.1 (Plan 7, 7.10; 0.8 Nr. 57, 150 (8), 152).

    alpe umzug                 Umzug ausführen bzw. fortsetzen (jeder fertige Schritt läuft nicht noch einmal)
    alpe umzug --check         Probelauf: zeigt, was 1.0 hinterlassen hat und was geschähe; ändert nichts
    alpe umzug --zurueck       Rückweg: nimmt die Schritte des Umzugs in umgekehrter Folge zurück (--check: nur zeigen)
    alpe umzug --nur-dateien   nur die Einstellungen, von «alpe start» aufgerufen: settings.json, plugin_settings.json,
                               session.json und die Plugins (Nutzerkopien mitgelieferter Plugins beiseite)
    alpe umzug aufraeumen      alte Ordner von 1.0 entfernen (kommt mit F1.10)
    Option --jetzt             Units sofort umschalten (nur an einem Terminal und nach Rückfrage; kommt mit F1.7)

Aufbau (Plan 7.10): ein Schritt je Funktion mit Probelauf (probe), Ausführung (aus) und Rückweg (zurueck). Das Protokoll
~/.config/alpe/umzug-1.1/protokoll.json hält je Schritt den Status (begonnen, fertig, fehler – angezeigt «angehalten»,
wartet – angezeigt «wartet auf Paket», nur_dateien – nur «--nur-dateien» lief, zurueckgenommen) und wird
nach jeder Änderung atomar geschrieben (Temp-Datei im selben Ordner, dann umbenennen); ein abgebrochener Umzug setzt
beim ersten nicht fertigen Schritt fort. Genau eine Sperre (flock auf umzug-1.1/sperre) für alle Generationen
verhindert zwei Läufe. Nach einem Rückweg legt ein neuer Umzug eine weitere Generation umzug-1.1/<Zeitstempel>/ mit
eigenem Protokoll und Archiv an; die vorige bleibt unverändert (Nr. 152 (12)). SCHUTZ_NAMEN ist die eine Schutzliste
für alle Schritte: darin wird nie geschrieben, nichts umbenannt, gelöscht oder verändert. Ausnahmen (Plan 7.10): unter
umzug-1.1/ die eigenen Dateien (EIGENE_DATEIEN samt ihren Temp-Dateien über schreibe_atomar, die Sperrdatei über
sperre_nehmen, Generationen im Aufbau-Ordner .generation-*.neu über umziehen, Reste eines Abbruchs über
reste_entfernen, generation_sicherstellen); in fremden Sicherungen nur neue Unterordner unter plugins.beiseite/
(neuer_ordner_beiseite; für Schritt 4 über den Aufbau-Ordner plugins.beiseite/.<Zeit>.<pid>.neu/ in plugins_beiseite, der
danach in <Zeit> umbenannt wird – nach einem Abbruch bewegt plugins_zurueck ihn zurück und entfernt ihn, er war noch keine
Sicherung) und neue *.vor-alpe-1.1 bzw. *.vor-umzug, nur wenn es sie noch nicht gibt (sicherung_anlegen) – das sind die
einzigen Wege in eine fremde Sicherung (die Zusammenführung über eine benannte Funktion ist Auflage C-c zu F1.3b). Dazu legt Schritt 4 einmal die Sicherung des Sperr-Layouts
~/.local/state/alpe/layout.vorher.json als Kopie des alten Orts an, nur wenn es sie nicht gibt (Nr. 149 (4), 151 (7));
sie bleibt auch nach dem Rückweg. Schritt 2 legt das Archiv umzug-1.1/sicherung.tar.gz an (ohne Sicherungen darin);
aus_archiv() spielt Einträge daraus zurück, nie über eine Sicherung.

Fremde Programme nur über ALPE_*-Variablen. Für Tests: ALPE_UMZUG_NUR_TEMP=1 lässt das Werkzeug abbrechen, wenn HOME
nicht unter dem Temp-Ordner liegt; nur dann wirken ALPE_UMZUG_ABBRUCH=N (harter Abbruch an der N-ten Abbruchstelle,
Rückgabewert 99) und ALPE_UMZUG_FREI (freier Platz in Byte). ALPE_UMZUG_WURZEL setzt die Wurzel, unter der die Dateien
des Pakets gesucht werden (Vorgabe /) – nur zum Lesen, nie als Schreibziel.

Rückgabewerte: 0 erledigt (oder nichts zu tun, auch «--zurueck» nach einem schon vollständigen Rückweg), 1 Fehler (auch
«--zurueck» ohne jeden Umzug), 2 Aufruf/Abbruch ohne Temp-HOME, 3 noch nicht verfügbar, 75 ein anderer Umzug hält die
Sperre, 4 angehalten und fortsetzbar (Status «wartet auf Paket»: erst installieren, dann nochmals «alpe umzug»),
99 erzwungener Abbruch (nur Tests). «--nur-dateien»: 0, wenn ~/.config/alpe/settings.json danach da ist (auch «nichts zu
tun»), sonst 1; mit --check oder --zurueck verbunden 2.
"""
import argparse
import fcntl
import fnmatch
import hashlib
import json
import os
import re
import shutil
import sys
import tarfile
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


def testbetrieb():
    """Testhaken (ALPE_UMZUG_ABBRUCH, ALPE_UMZUG_FREI) wirken nur mit ALPE_UMZUG_NUR_TEMP und einem HOME unter dem
    Temp-Ordner – eine liegengebliebene Variable bricht nie einen echten Umzug ab und umgeht keine Platzprüfung."""
    return bool(os.environ.get("ALPE_UMZUG_NUR_TEMP")) and heim_im_temp()


def abbruchstelle(wo):
    """Mit ALPE_UMZUG_ABBRUCH=N endet der Prozess an der N-ten Stelle hart (wie ein Absturz, ohne Aufräumen)."""
    global _abbruch_zaehler
    _abbruch_zaehler += 1
    ziel = os.environ.get("ALPE_UMZUG_ABBRUCH", "")
    if ziel.isdigit() and int(ziel) == _abbruch_zaehler and testbetrieb():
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
    ordner_sync(os.path.dirname(pfad))
    abbruchstelle("nach dem Umbenennen von %s" % os.path.basename(pfad))


def ordner_sync(ordner):
    """Den Ordner nach einem Umbenennen oder Verknüpfen auf die Platte bringen (der neue Name übersteht einen Absturz)."""
    fd = os.open(ordner, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


GEN_TEMP = ".generation-"          # umzug-1.1/.generation-<Zeitstempel>.<pid>.neu: Generation im Aufbau


def _eigene_temp(name, namen=EIGENE_DATEIEN):
    teile = name.rsplit(".", 2)
    return len(teile) == 3 and teile[2] == "neu" and teile[1].isdigit() and teile[0] in namen


def reste_entfernen(ordner):
    """Liegengebliebene eigene Temp-Dateien (*.<pid>.neu) eines abgebrochenen Laufs entfernen – nur die eigenen. Unter
    umzug-1.1/ dazu eine Generation im Aufbau (.generation-*.neu), wenn sie nur eigene Dateien enthält."""
    try:
        namen = os.listdir(ordner)
    except FileNotFoundError:
        return
    for name in namen:
        pfad = os.path.join(ordner, name)
        if _eigene_temp(name) and os.path.isfile(pfad) and not os.path.islink(pfad):
            os.remove(pfad)
        elif (ordner == UMZUG and name.startswith(GEN_TEMP) and name.endswith(".neu") and os.path.isdir(pfad)
              and not os.path.islink(pfad)):
            innen = os.listdir(pfad)
            if all(n in EIGENE_DATEIEN or _eigene_temp(n) for n in innen):
                for n in innen:
                    os.remove(os.path.join(pfad, n))
                os.rmdir(pfad)


# --- Ausnahmen der Schutzliste für den Umzug selbst (Plan 7.10) -----------------------------------------------------

NEUE_SICHERUNGEN = (".vor-alpe-1.1", ".vor-umzug")


def neuer_ordner_beiseite(zeitpunkt):
    """Legt ~/.config/alpe/plugins.beiseite/<ZEITPUNKT>/ neu an und gibt den Pfad zurück; ein bestehender Unterordner
    wird nie benutzt (FileExistsError). Bestehendes unter plugins.beiseite/ bleibt unverändert."""
    if "/" in zeitpunkt or zeitpunkt in ("", ".", ".."):
        raise ValueError("ungültiger Zeitpunkt: %r" % zeitpunkt)
    basis = os.path.join(KONF, "alpe", "plugins.beiseite")
    os.makedirs(basis, exist_ok=True)
    pfad = os.path.join(basis, zeitpunkt)
    os.mkdir(pfad)
    abbruchstelle("nach dem Anlegen von plugins.beiseite/%s" % zeitpunkt)
    return pfad


def sicherung_anlegen(quelle, ziel):
    """Legt die Sicherung ZIEL (*.vor-alpe-1.1 oder *.vor-umzug) als Kopie von QUELLE an – nur, wenn es sie noch nicht
    gibt: über eine Temp-Datei und os.link (exklusiv, nie überschreibend). True = angelegt, False = gab es schon (bleibt
    unverändert, der Aufrufer vermerkt es im Protokoll). Nie in einem geschützten Ordner (etwa unter .dms-backups/).
    Die eigene Temp-Datei <ziel>.<pid>.neu trägt einen Namen der Schutzliste (*.vor-alpe-*); ihr Löschen hier ist die
    einzige Löschung des Umzugs ausserhalb von umzug-1.1/, die einen solchen Namen trifft."""
    if not ziel.endswith(NEUE_SICHERUNGEN):
        raise RuntimeError("Schutzliste: %s ist keine Sicherung, die der Umzug anlegt" % zeige(ziel))
    ordner, name = os.path.split(ziel)
    if ist_geschuetzt(ordner):
        raise RuntimeError("Schutzliste: %s liegt in einer Sicherung" % zeige(ziel))
    for alt in os.listdir(ordner):
        if _eigene_temp(alt, (name,)) and os.path.isfile(os.path.join(ordner, alt)):
            os.remove(os.path.join(ordner, alt))
    if os.path.lexists(ziel):
        return False
    temp = "%s.%d.neu" % (ziel, os.getpid())
    shutil.copy2(quelle, temp)
    fd = os.open(temp, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)
    abbruchstelle("vor dem Verknüpfen der Sicherung %s" % name)
    try:
        os.link(temp, ziel)
    except FileExistsError:
        os.remove(temp)
        return False
    os.remove(temp)
    ordner_sync(ordner)
    abbruchstelle("nach dem Anlegen der Sicherung %s" % name)
    return True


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

def sperre_nehmen(versuche=20):
    """Die eine Sperre umzug-1.1/sperre (für alle Generationen und den Vermerk der Shell). Gibt die offene Datei zurück
    oder None, wenn ein anderer Lauf sie hält. Die Sperrdatei ist die einzige eigene Datei, die nicht über eine
    Temp-Datei entsteht (sie bleibt leer; flock braucht genau diese Datei). Kurz wiederholt (bis 1 s), damit die
    kurze Abfrage eines Probelaufs (sperre_gehalten) keinen echten Lauf abweist."""
    os.makedirs(UMZUG, exist_ok=True)
    fd = os.open(os.path.join(UMZUG, "sperre"), os.O_RDWR | os.O_CREAT, 0o644)
    for versuch in range(versuche):
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return fd
        except BlockingIOError:
            if versuch == 0:
                print("Ein anderer Lauf hält die Sperre – warte bis %.1f s …" % (versuche * 0.05))
                sys.stdout.flush()
            if versuch + 1 < versuche:
                time.sleep(0.05)
    os.close(fd)
    return None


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


# --- Schritt 2: Archiv (Plan 7.2 Schritt 2, ergänzt nach 7.10) -----------------------------------------------------

BILDER = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".svg", ".mp4", ".webm")


def archiv_quellen():
    """Orte, die Schritt 2 sichert (nur, was es gibt): die Liste aus Plan 7.2 Schritt 2, ergänzt um hypr/, die
    wants-Verweise, Autostart-Drop-ins, mimeapps.list, kdeglobals, die Einbindungen aus 7.6 (samt qtengine und
    ~/.emacs.d/early-init.el), alle Ausgabedateien unter den alten Namen aus core/internal/matugen/altnamen.go (Farbschemata,
    gtk, kitty, alacritty, wezterm, ghostty, foot, Discord-Clients, zed, emacs, fcitx5/themes/dms, wal/dank-pywalfox.json),
    ~/.local/bin/{alpe,dms} (Verweise als Verweise), net.local.*.desktop, matugen/ und environment.d/."""
    systemd = os.path.join(KONF, "systemd", "user")
    orte = [os.path.join(KONF, "dms"), os.path.join(STATE, "dms"), os.path.join(STATE, "DankMaterialShell"),
            os.path.join(CACHE, "dms", "clipboard"), os.path.join(CACHE, "dms", "notification_history.json"),
            os.path.join(KONF, "alpe"), os.path.join(systemd, "dms.service.d")]
    try:
        for name in sorted(os.listdir(systemd)):
            pfad = os.path.join(systemd, name)
            if name.endswith(".wants") and os.path.lexists(os.path.join(pfad, "dms.service")):
                orte.append(os.path.join(pfad, "dms.service"))
            elif (name.endswith(".service.d") and name not in ("dms.service.d", "alpe.service.d")
                  and os.path.isdir(pfad) and not os.path.islink(pfad)):
                for d in sorted(os.listdir(pfad)):
                    p = os.path.join(pfad, d)
                    if d.endswith(".conf") and os.path.isfile(p) and "dms.service" in _lies(p):
                        orte.append(p)
    except FileNotFoundError:
        pass
    for n in ("kglobalshortcutsrc", "kwinrc", "kwinrulesrc", "kscreenlockerrc", "plasmashellrc", "kdeglobals",
              "mimeapps.list", "hypr", "kitty", "environment.d", "matugen", "gtk-3.0/gtk.css", "gtk-4.0/gtk.css",
              "gtk-3.0/dank-colors.css", "gtk-4.0/dank-colors.css", "qt5ct/qt5ct.conf", "qt6ct/qt6ct.conf",
              "zed/settings.json", "ghostty/config", "alacritty/alacritty.toml", "foot/foot.ini", "wezterm/wezterm.lua",
              "emacs/init.el", "emacs/early-init.el", "fcitx5/conf/classicui.conf", "equibop/settings/settings.json",
              "vesktop/settings/settings.json", "Vencord/settings/settings.json",
              "wireplumber/wireplumber.conf.d/51-dms-audio-aliases.conf", "qtengine",
              # Ausgabedateien unter den alten Namen (core/internal/matugen/altnamen.go, Basis ~/.config)
              "alacritty/dank-theme.toml", "wezterm/colors/dank-theme.toml", "ghostty/themes/dankcolors",
              "foot/dank-colors.ini", "equibop/themes/dank-discord.css", "vesktop/themes/dank-discord.css",
              "Vencord/themes/dank-discord.css", "zed/themes/dank-zed-theme.json", "emacs/themes/dank-emacs-theme.el"):
        orte.append(os.path.join(KONF, n))
    orte += [os.path.join(HOME, n) for n in (".wezterm.lua", ".emacs", ".emacs.d/init.el", ".emacs.d/early-init.el",
                                             ".emacs.d/themes/dank-emacs-theme.el", ".local/bin/alpe",
                                             ".local/bin/dms", ".local/lib/alpe")]
    orte += [os.path.join(DATEN, "plasma", "shells", "org.alpe.desktop"),
             os.path.join(DATEN, "applications", "dev.duxlabs.shell.desktop"),
             os.path.join(DATEN, "fcitx5", "themes", "dms"), os.path.join(CACHE, "wal", "dank-pywalfox.json")]
    for unter, praefix in (("color-schemes", "DankMatugen"), ("applications", "net.local.")):
        try:
            orte += [os.path.join(DATEN, unter, n) for n in sorted(os.listdir(os.path.join(DATEN, unter)))
                     if n.startswith(praefix)]
        except FileNotFoundError:
            pass
    return [o for o in orte if os.path.lexists(o)]


def _lies(pfad):
    try:
        with open(pfad, encoding="utf-8", errors="replace") as handle:
            return handle.read()
    except OSError:
        return ""


def archiv_eintraege():
    """Alle Einträge des Archivs in der Reihenfolge des Packens (Ordner vor ihrem Inhalt), ohne jede Sicherung der
    Schutzliste (samt allem darunter) und ohne Bilder unter hypr/; Verweise werden nicht verfolgt."""
    gesehen, aus = set(), []
    hypr = os.path.join(KONF, "hypr")

    def nimm(p):
        if p in gesehen or ist_geschuetzt(p):
            return
        if os.path.isabs(rel(p)):
            return                                  # ausserhalb von HOME: nicht ins Archiv
        if (p == hypr or p.startswith(hypr + os.sep)) and p.lower().endswith(BILDER):
            return
        gesehen.add(p)
        aus.append(p)

    for ort in archiv_quellen():
        if ist_geschuetzt(ort):
            continue
        nimm(ort)
        if os.path.isdir(ort) and not os.path.islink(ort):
            for wurzel, ordner, dateien in os.walk(ort):
                ordner[:] = sorted(o for o in ordner if not ist_geschuetzt(os.path.join(wurzel, o)))
                for n in ordner + sorted(dateien):
                    nimm(os.path.join(wurzel, n))
    return aus


def archiv_lesbar(pfad):
    """Anzahl der Einträge eines vollständigen, lesbaren Archivs, sonst None."""
    try:
        with tarfile.open(pfad, "r:gz") as tar:
            return len(tar.getmembers())
    except (OSError, tarfile.TarError, EOFError):
        return None


def archiv_packen(ziel):
    """Das Archiv erst als <ziel>.<pid>.neu vollständig schreiben (fsync), dann umbenennen; nie ein halbes Archiv.
    Eine Datei, die während des Packens verschwindet, wird übersprungen und genannt; jeder andere Fehler (unlesbar,
    Platte voll) entfernt die Temp-Datei und hält den Schritt an. Gibt (Zahl, übersprungen) zurück."""
    eintraege = archiv_eintraege()
    temp = "%s.%d.neu" % (ziel, os.getpid())
    uebersprungen = []
    try:
        with open(temp, "wb") as roh:
            with tarfile.open(fileobj=roh, mode="w:gz") as tar:
                for i, pfad in enumerate(eintraege):
                    try:
                        tar.add(pfad, arcname=rel(pfad), recursive=False)
                    except FileNotFoundError:
                        uebersprungen.append(rel(pfad))
                    if i % 25 == 24:
                        abbruchstelle("beim Packen des Archivs (%d Einträge)" % (i + 1))
            roh.flush()
            os.fsync(roh.fileno())
    except OSError as fehler:
        try:
            os.remove(temp)
        except FileNotFoundError:
            pass
        raise SchrittFehler("Archiv nicht angelegt (%s: %s) – nichts geändert; Ursache beheben, dann nochmals «alpe umzug»"
                            % (fehler.strerror or fehler, zeige(fehler.filename) if fehler.filename else "?"))
    abbruchstelle("vor dem Umbenennen von sicherung.tar.gz")
    os.replace(temp, ziel)
    ordner_sync(os.path.dirname(ziel))
    abbruchstelle("nach dem Umbenennen von sicherung.tar.gz")
    return len(eintraege) - len(uebersprungen), uebersprungen


def _sha256(pfad):
    h = hashlib.sha256()
    with open(pfad, "rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def aus_archiv(archiv, namen):
    """Einträge NAMEN (relativ zu HOME) aus dem Archiv zurückspielen – Dateien und Verweise über eine Temp-Datei im
    Zielordner und Umbenennen, mit Rechten und Änderungszeit des Archivs; nie über eine Sicherung der Schutzliste
    (übersprungen) – geprüft am Namen und am wirklichen Pfad des Ziels und seines Ordners (ein Verweis in eine
    Sicherung zählt als Sicherung). Eigene Temp-Reste eines Abbruchs werden vorher entfernt. Gibt (zurückgespielt,
    übersprungen) zurück."""
    zurueck, uebersprungen = [], []
    with tarfile.open(archiv, "r:gz") as tar:
        mitglieder = {m.name: m for m in tar.getmembers()}
        for name in namen:
            m = mitglieder.get(name)
            ziel = os.path.join(HOME, name)
            if (m is None or ist_geschuetzt(name) or name.startswith("/") or ".." in name.split("/")
                    or ist_geschuetzt(os.path.realpath(os.path.dirname(ziel)))
                    or (os.path.lexists(ziel) and not os.path.islink(ziel) and ist_geschuetzt(os.path.realpath(ziel)))):
                uebersprungen.append(name)
                continue
            if m.isdir():
                if os.path.islink(ziel):                 # nie einem Verweis folgen (er könnte in eine Sicherung zeigen)
                    uebersprungen.append(name)
                    continue
                os.makedirs(ziel, exist_ok=True)
                os.chmod(ziel, m.mode)
            else:
                os.makedirs(os.path.dirname(ziel), exist_ok=True)
                ordner_ziel, basis = os.path.split(ziel)
                for alt in os.listdir(ordner_ziel):
                    if _eigene_temp(alt, (basis,)) and not os.path.isdir(os.path.join(ordner_ziel, alt)):
                        os.remove(os.path.join(ordner_ziel, alt))
                temp = "%s.%d.neu" % (ziel, os.getpid())
                if m.issym():
                    os.symlink(m.linkname, temp)
                elif m.isfile():
                    with tar.extractfile(m) as quelle, open(temp, "wb") as handle:
                        shutil.copyfileobj(quelle, handle)
                        handle.flush()
                        os.fsync(handle.fileno())
                    os.chmod(temp, m.mode)
                else:
                    uebersprungen.append(name)
                    continue
                os.utime(temp, (m.mtime, m.mtime), follow_symlinks=False)
                abbruchstelle("vor dem Zurückspielen von %s" % basis)
                os.replace(temp, ziel)
                ordner_sync(os.path.dirname(ziel))
                abbruchstelle("nach dem Zurückspielen von %s" % basis)
            zurueck.append(name)
    return zurueck, uebersprungen


def sichern_probe(ctx):
    ordner = ctx.get("ordner_vorschau")
    if ordner:
        archiv = os.path.join(ordner, "sicherung.tar.gz")
    elif generationen():
        archiv = os.path.join(UMZUG, "<Zeitstempel>", "sicherung.tar.gz")      # weitere Generation
    else:
        archiv = os.path.join(UMZUG, "sicherung.tar.gz")                       # erste Generation
    if ordner and archiv_lesbar(archiv) is not None:
        return ["Archiv %s liegt schon vor (vollständig, bleibt)" % zeige(archiv)]
    eintraege = archiv_eintraege()
    groesse = sum(os.path.getsize(p) for p in eintraege if os.path.isfile(p) and not os.path.islink(p))
    return ["Archiv %s: %d Einträge, etwa %s vor dem Packen; Sicherungen kommen nicht hinein" %
            (zeige(archiv), len(eintraege), _mb(groesse))]


def sichern_aus(ctx):
    archiv = os.path.join(ctx["ordner"], "sicherung.tar.gz")
    n = archiv_lesbar(archiv)
    uebersprungen = []
    if n is None:
        n, uebersprungen = archiv_packen(archiv)
        neu = True
        for u in uebersprungen:
            print("    während des Packens verschwunden, nicht im Archiv: ~/%s" % u)
    else:
        neu = False
        print("    Archiv %s liegt schon vor – bleibt, wie es ist" % zeige(archiv))
    return {"archiv": os.path.relpath(archiv, UMZUG), "eintraege": n, "bytes": os.path.getsize(archiv),
            "sha256": _sha256(archiv), "neu_angelegt": neu, "verschwunden": uebersprungen}


def sichern_zurueck(ctx):
    """Das Archiv ist selbst die Sicherung und bleibt liegen (Plan 7.7); die übrigen Schritte spielen daraus zurück."""
    return None


# --- Schritt 3: Paket (Plan 7.2 Schritt 3; 0.8 Nr. 152 (11)) --------------------------------------------------------

PAKET_DATEIEN = ("usr/lib/systemd/user/alpe.service", "usr/bin/alpe")


def paket_da():
    """Nur lesend: liegen die Dateien des Pakets alpe-shell unter der Wurzel? (keine Paketverwaltung gefragt)"""
    return all(os.path.exists(os.path.join(WURZEL, p)) for p in PAKET_DATEIEN)


def paket_befehle():
    """Die Befehle zum Installieren je Distribution, nach os-release unter der Wurzel (nur gelesen)."""
    werte = {}
    # os-release(5): zuerst /etc/os-release, fehlt sie, dann /usr/lib/os-release; Werte mit "…" oder '…'
    inhalt = _lies(os.path.join(WURZEL, "etc", "os-release")) or _lies(os.path.join(WURZEL, "usr", "lib", "os-release"))
    for zeile in inhalt.splitlines():
        if "=" in zeile and not zeile.lstrip().startswith("#"):
            k, v = zeile.split("=", 1)
            v = v.strip()
            if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
                v = v[1:-1]
            werte[k.strip()] = v
    familie = " ".join((werte.get("ID", ""), werte.get("ID_LIKE", ""))).split()
    if "fedora" in familie or "fedora-asahi-remix" in familie:
        return ["sudo dnf copr enable alpe-shell/alpe", "sudo dnf install alpe-shell"]
    if "arch" in familie or "cachyos" in familie:          # CachyOS ohne ID_LIKE (bei manchen Installationen)
        return ["paru -S alpe-shell"]
    return ["Paket alpe-shell über die Paketverwaltung installieren (Arch: paru -S alpe-shell; Fedora: COPR "
            "alpe-shell/alpe, dann sudo dnf install alpe-shell)"]


class SchrittWartet(Exception):
    """Der Schritt kann erst weiter, wenn etwas von aussen geschehen ist (Status «wartet», fortsetzbar)."""


def paket_probe(ctx):
    if paket_da():
        return ["alpe-shell ist installiert (%s)" % ", ".join("/" + p for p in PAKET_DATEIEN)]
    return ["alpe-shell fehlt – der Umzug zeigt den Befehl und hält an (Status «wartet auf Paket»):"] + \
        ["    " + b for b in paket_befehle()]


def paket_aus(ctx):
    """Installiert nichts (Nr. 152 (11)): zeigt den Befehl und hält an, bis das Paket da ist."""
    if not paket_da():
        raise SchrittWartet("wartet auf Paket – zuerst installieren, dann nochmals «alpe umzug»:\n" +
                            "\n".join("    " + b for b in paket_befehle()))
    return {"paket": True, "dateien": ["/" + p for p in PAKET_DATEIEN]}


def paket_zurueck(ctx):
    """Der Umzug installiert nichts – darum nimmt er auch nichts zurück; alpe-shell bleibt (Plan 7.2 «Rückweg»)."""
    return None


# --- Schritt 4: Dateien (Plan 7.2 Schritt 4, «Sicherheitsnetz»; 0.8 Nr. 69, 100, 149 (4), 151 (7), 152 (8)) ---------

def _exklusiv(quelle, ziel, wo):
    """ZIEL als Kopie von QUELLE anlegen, nur wenn es ZIEL noch nicht gibt: Temp-Datei im Zielordner (mit fsync),
    dann os.link (nie überschreibend), Temp-Datei weg, Ordner fsync. Verweise bleiben Verweise. True = angelegt."""
    ordner, name = os.path.split(ziel)
    for alt in os.listdir(ordner):
        if _eigene_temp(alt, (name,)) and not os.path.isdir(os.path.join(ordner, alt)):
            os.remove(os.path.join(ordner, alt))
    if os.path.lexists(ziel):
        return False
    temp = "%s.%d.neu" % (ziel, os.getpid())
    if os.path.islink(quelle):
        os.symlink(os.readlink(quelle), temp)
    else:
        shutil.copy2(quelle, temp)
        fd = os.open(temp, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    abbruchstelle("vor dem Anlegen von %s" % wo)
    try:
        os.link(temp, ziel, follow_symlinks=False)
    except FileExistsError:
        os.remove(temp)
        return False
    os.remove(temp)
    ordner_sync(ordner)
    return True


def kopiere_exklusiv(quelle, ziel):
    """Eine Datei des Umzugs anlegen (nie überschreiben, nie in eine Sicherung, auch nicht über einen Verweis)."""
    if ist_geschuetzt(ziel) or ist_geschuetzt(os.path.realpath(os.path.dirname(ziel))):
        raise RuntimeError("Schutzliste: %s wird nicht geschrieben" % zeige(ziel))
    return _exklusiv(quelle, ziel, os.path.basename(ziel))


def _ordner_anlegen(ordner, angelegt):
    """Fehlende Ordner anlegen (nie in einer Sicherung) und die neu angelegten in ANGELEGT vermerken."""
    fehlend = []
    p = ordner
    while not os.path.isdir(p):
        fehlend.append(p)
        p = os.path.dirname(p)
    for f in reversed(fehlend):
        if ist_geschuetzt(f):
            raise RuntimeError("Schutzliste: Ordner %s wird nicht angelegt" % zeige(f))
        os.mkdir(f)
        angelegt.append(rel(f))


def dateien_paare(nur):
    """(Quelle, Ziel) für Schritt 4, ohne Sicherungen der Schutzliste und ohne plugins/ (F1.3b). NUR=True: nur die
    Einstellungen für «alpe start» (settings.json, plugin_settings.json, session.json; Nr. 152 (8))."""
    alt_k, neu_k = os.path.join(KONF, "dms"), os.path.join(KONF, "alpe")
    alt_s, neu_s = os.path.join(STATE, "dms"), os.path.join(STATE, "alpe")
    if nur:
        kandidaten = [(os.path.join(alt_k, n), os.path.join(neu_k, n)) for n in ("settings.json", "plugin_settings.json")]
        kandidaten.append((os.path.join(alt_s, "session.json"), os.path.join(neu_s, "session.json")))
        return [(q, z) for q, z in kandidaten if os.path.lexists(q) and not ist_geschuetzt(q)]
    paare = []
    for alt, neu, ohne in ((alt_k, neu_k, ("plugins",)), (alt_s, neu_s, ())):
        if not os.path.isdir(alt):
            continue
        for wurzel, ordner, dateien in os.walk(alt):
            ordner[:] = sorted(o for o in ordner if not ist_geschuetzt(os.path.join(wurzel, o))
                               and not (wurzel == alt and o in ohne))
            for d in sorted(dateien):
                q = os.path.join(wurzel, d)
                if not ist_geschuetzt(q) and (os.path.isfile(q) or os.path.islink(q)):
                    paare.append((q, os.path.join(neu, os.path.relpath(q, alt))))
    for n in ("notification_history.json",):
        q = os.path.join(CACHE, "dms", n)
        if os.path.lexists(q):
            paare.append((q, os.path.join(CACHE, "alpe", n)))
    clip = os.path.join(CACHE, "dms", "clipboard")
    if os.path.isdir(clip) and not ist_geschuetzt(clip):
        for wurzel, ordner, dateien in os.walk(clip):
            ordner[:] = sorted(o for o in ordner if not ist_geschuetzt(os.path.join(wurzel, o)))
            for d in sorted(dateien):
                q = os.path.join(wurzel, d)
                if not ist_geschuetzt(q) and (os.path.isfile(q) or os.path.islink(q)):
                    paare.append((q, os.path.join(CACHE, "alpe", "clipboard", os.path.relpath(q, clip))))
    return paare


def ordner_verweise():
    """Verweise auf Ordner in ~/.config/dms und ~/.local/state/dms: Schritt 4 übergeht sie (er kopiert nur Dateien) und
    nennt sie (geparkte Frage 2 zu F1.2)."""
    aus = []
    for alt in (os.path.join(KONF, "dms"), os.path.join(STATE, "dms")):
        for wurzel, ordner, _dateien in os.walk(alt):
            ordner[:] = [o for o in ordner if not ist_geschuetzt(os.path.join(wurzel, o))
                         and not (wurzel == os.path.join(KONF, "dms") and o == "plugins")]
            aus += [rel(os.path.join(wurzel, o)) for o in ordner if os.path.islink(os.path.join(wurzel, o))]
    return sorted(aus)


LAYOUT_ALT = ("alpe", "layout.vorher.json")

# --- Schritt 4, Plugins (F1.3b; Plan 7.2 Schritt 4, 0.8 Nr. 32, 69) -------------------------------------------------

ALPE_DIR = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
VORGABE_EIGENE_PLUGINS = ("alpeMeteoSwiss", "alpeRadar", "alpeSport", "claudeCodeUsage")
# Zeichen, dass ein Plugin noch für 1.0 geschrieben ist (Plan 7.2 Schritt 4, «Meldung»)
ALTE_PLUGIN_NAMEN = re.compile(r"\bDank[A-Z]\w*|qs\.DCommon|qs\.Modules\.DDash|requires_dms|\bdms (?:ipc|run|cl|notify)\b")


def eigene_plugin_ids():
    """IDs der Plugins, die Alpe selbst mitliefert (plugins/ neben tools/, im Paket <PREFIX>/share/alpe/plugins)."""
    ids = set()
    ordner = os.path.join(ALPE_DIR, "plugins")
    try:
        for n in sorted(os.listdir(ordner)):
            try:
                with open(os.path.join(ordner, n, "plugin.json"), encoding="utf-8") as handle:
                    ids.add(json.load(handle).get("id") or n)
            except (OSError, ValueError):
                continue
    except FileNotFoundError:
        pass
    return ids or set(VORGABE_EIGENE_PLUGINS)


def _plugin_alt(ordner):
    """Trägt ein Plugin-Ordner noch alte Namen (QML, JS, plugin.json)?"""
    for wurzel, _o, dateien in os.walk(ordner):
        for d in dateien:
            if d.endswith((".qml", ".js", ".json")):
                if ALTE_PLUGIN_NAMEN.search(_lies(os.path.join(wurzel, d))):
                    return True
    return False


def plugin_befund():
    """Nur lesend: (IDs eigener Kopien unter ~/.config/alpe/plugins, die beiseite müssen; Meldungen)."""
    alt, neu = os.path.join(KONF, "dms", "plugins"), os.path.join(KONF, "alpe", "plugins")
    eigene = eigene_plugin_ids()
    beiseite = sorted(n for n in (os.listdir(neu) if os.path.isdir(neu) else []) if n in eigene
                      and (os.path.isdir(os.path.join(neu, n)) or os.path.islink(os.path.join(neu, n))))
    eingeschaltet = set()
    for p in (os.path.join(KONF, "alpe", "plugin_settings.json"), os.path.join(KONF, "dms", "plugin_settings.json")):
        try:
            with open(p, encoding="utf-8") as handle:
                eingeschaltet |= {k for k, v in json.load(handle).items() if isinstance(v, dict) and v.get("enabled")}
        except (OSError, ValueError, AttributeError):
            pass
    meldungen = []
    for n in sorted(os.listdir(alt) if os.path.isdir(alt) else []):
        if n.startswith(".") or n in eigene or not os.path.isdir(os.path.join(alt, n)):
            continue
        if not os.path.isdir(os.path.join(neu, n)):
            meldungen.append("%s (~/.config/dms/plugins/%s%s): lädt unter 1.1 nicht ohne Anpassung – siehe "
                             "docs/plugins-anpassen.md; es bleibt unter ~/.config/dms/plugins"
                             % (n, n, ", eingeschaltet" if n in eingeschaltet else ""))
    for n in sorted(os.listdir(neu) if os.path.isdir(neu) else []):
        p = os.path.join(neu, n)
        if n not in eigene and os.path.isdir(p) and _plugin_alt(p):
            meldungen.append("%s (~/.config/alpe/plugins/%s): trägt noch alte Namen (Dank*, qs.DCommon, dms …) – lädt "
                             "unter 1.1 nicht ohne Anpassung" % (n, n))
    return beiseite, meldungen


def plugins_beiseite(ctx, eintrag):
    """Kopien eigener Plugins unter ~/.config/alpe/plugins (sie verdeckten die des Pakets) nach
    ~/.config/alpe/plugins.beiseite/<Zeit>/ legen (Nr. 32): erst geplant ins Protokoll, dann in einem neuen Aufbau-Ordner
    plugins.beiseite/.<Zeit>.<pid>.neu sammeln, dann umbenennen (N3 zu F1.1) – ein bestehender Unterordner wird nie
    benutzt. Fremde Plugins bleiben, wo sie sind; Meldungen für die, die unter 1.1 nicht laden."""
    protokoll, ordner = ctx["protokoll"], ctx["ordner"]
    neu = os.path.join(KONF, "alpe", "plugins")
    basis = os.path.join(KONF, "alpe", "plugins.beiseite")
    plan = eintrag.get("plugins_beiseite")
    if plan is None:
        ids, meldungen = plugin_befund()
        eintrag["plugin_meldungen"] = meldungen
        if not ids:
            eintrag["plugins_beiseite"] = {"status": "nichts", "ids": []}
            schreibe_protokoll(ordner, protokoll)
            return meldungen
        zeit = time.strftime("%Y%m%d-%H%M%S")
        n = 2
        while os.path.lexists(os.path.join(basis, zeit)):
            zeit = "%s-%d" % (time.strftime("%Y%m%d-%H%M%S"), n)
            n += 1
        plan = {"status": "geplant", "ids": ids, "zeit": zeit, "aufbau": ".%s.%d.neu" % (zeit, os.getpid())}
        eintrag["plugins_beiseite"] = plan
        schreibe_protokoll(ordner, protokoll)
    if plan["status"] == "geplant":
        aufbau, ziel = os.path.join(basis, plan["aufbau"]), os.path.join(basis, plan["zeit"])
        if not os.path.lexists(ziel):
            os.makedirs(basis, exist_ok=True)
            if not os.path.isdir(aufbau):
                os.mkdir(aufbau)                          # neuer Unterordner unter plugins.beiseite/ (Ausnahme, 7.10)
            for pid in plan["ids"]:
                quelle = os.path.join(neu, pid)
                if os.path.lexists(quelle) and not os.path.lexists(os.path.join(aufbau, pid)):
                    os.rename(quelle, os.path.join(aufbau, pid))
                    abbruchstelle("nach dem Beiseitelegen von %s" % pid)
            os.rename(aufbau, ziel)
            ordner_sync(basis)
            abbruchstelle("nach dem Umbenennen von plugins.beiseite/%s" % plan["zeit"])
        plan["status"] = "beiseite"
        schreibe_protokoll(ordner, protokoll)
        for pid in plan["ids"]:
            print("    Plugin %s: Kopie von ~/.config/alpe/plugins nach %s gelegt (es gilt das Plugin des Pakets)"
                  % (pid, zeige(ziel)))
    return eintrag.get("plugin_meldungen", [])


def plugins_zurueck(eintrag):
    """Rückweg: die beiseitegelegten Plugins zurück**kopieren** (plugins.beiseite/ bleibt bytegleich); ein nicht fertig
    angelegter Aufbau-Ordner (Abbruch) wird zurückbewegt und entfernt – er war noch keine Sicherung."""
    plan = eintrag.get("plugins_beiseite") or {}
    neu = os.path.join(KONF, "alpe", "plugins")
    basis = os.path.join(KONF, "alpe", "plugins.beiseite")
    if plan.get("status") == "geplant":
        aufbau = os.path.join(basis, plan["aufbau"])
        if os.path.isdir(aufbau) and not os.path.lexists(os.path.join(basis, plan["zeit"])):
            for pid in os.listdir(aufbau):
                if not os.path.lexists(os.path.join(neu, pid)):
                    os.rename(os.path.join(aufbau, pid), os.path.join(neu, pid))
            if not os.listdir(aufbau):
                os.rmdir(aufbau)
            plan["status"] = "zurueckgenommen"
            return
        plan["status"] = "beiseite" if os.path.lexists(os.path.join(basis, plan["zeit"])) else plan["status"]
    if plan.get("status") == "beiseite":
        quelle_basis = os.path.join(basis, plan["zeit"])
        for pid in plan["ids"]:
            quelle, ziel = os.path.join(quelle_basis, pid), os.path.join(neu, pid)
            if os.path.lexists(ziel) or not os.path.lexists(quelle):
                continue
            temp = os.path.join(neu, ".%s.%d.neu" % (pid, os.getpid()))
            for alt in os.listdir(neu):                  # eigene Reste eines abgebrochenen Rückwegs
                if alt.startswith(".%s." % pid) and _eigene_temp(alt[1:], (pid,)):
                    p = os.path.join(neu, alt)
                    shutil.rmtree(p) if os.path.isdir(p) and not os.path.islink(p) else os.remove(p)
            if os.path.islink(quelle):
                os.symlink(os.readlink(quelle), temp)
            else:
                shutil.copytree(quelle, temp, symlinks=True)
                shutil.copystat(quelle, temp)
            abbruchstelle("vor dem Zurückkopieren von %s" % pid)
            os.rename(temp, ziel)
            print("    Plugin %s zurückkopiert nach %s" % (pid, zeige(ziel)))
        plan["status"] = "zurueckgenommen"


def dateien_probe(ctx):
    paare = dateien_paare(False)
    vom_umzug = set()
    if ctx.get("ordner_vorschau"):                  # nach einem Abbruch: schon kopierte Dateien sind keine Kollision
        try:
            d = lies_protokoll(ctx["ordner_vorschau"]).get("schritte", {}).get("dateien", {})
            vom_umzug = {e["ziel"] for e in d.get("dateien", [])}
        except (OSError, ValueError):
            pass
    da = [z for _q, z in paare if os.path.lexists(z) and rel(z) not in vom_umzug]
    zeilen = ["%d Dateien aus ~/.config/dms, ~/.local/state/dms und ~/.cache/dms (Zwischenablage, Mitteilungen) "
              "nach …/alpe; nie überschrieben" % len(paare)]
    if da:
        zeilen.append("%d gibt es dort schon – die Datei von 1.1 bleibt (Kollision im Protokoll), etwa %s"
                      % (len(da), zeige(da[0])))
    if os.path.isfile(os.path.join(CACHE, *LAYOUT_ALT)) and not os.path.lexists(os.path.join(STATE, *LAYOUT_ALT)):
        zeilen.append("Sicherung des Sperr-Layouts einmal nach %s kopiert (Nr. 149 (4))" % zeige(os.path.join(STATE, *LAYOUT_ALT)))
    for v in ordner_verweise():
        zeilen.append("Verweis auf einen Ordner, wird nicht kopiert (nur genannt): ~/%s" % v)
    ids, meldungen = plugin_befund()
    if ids:
        zeilen.append("Plugins: eigene Kopien unter ~/.config/alpe/plugins kommen nach plugins.beiseite/<Zeit>/: %s"
                      % ", ".join(ids))
    zeilen.append("Plugins: fremde bleiben, wo sie sind; mitgelieferte kommen aus dem Paket")
    zeilen += ["Plugin " + m for m in meldungen]
    return zeilen


def _dateien(ctx, nur):
    """Gemeinsamer Ablauf von Schritt 4 und «--nur-dateien»: zuerst alle geplanten Dateien ins Protokoll (Status
    «geplant»), dann exklusiv kopieren, am Ende «neu». Nach einem Abbruch gilt eine geplante Datei als vom Umzug
    angelegt, wenn sie da ist und den geplanten Inhalt hat. NUR=True kopiert nur die drei Dateien von Nr. 152 (8) –
    auch wenn ein angefangener voller Schritt 4 mehr geplant hat."""
    protokoll, ordner = ctx["protokoll"], ctx["ordner"]
    eintrag = protokoll["schritte"].setdefault("dateien", {})
    liste = eintrag.setdefault("dateien", [])
    bekannt = {e["ziel"]: e for e in liste}
    kollisionen = eintrag.setdefault("kollisionen", [])
    ordner_neu = eintrag.setdefault("ordner_neu", [])
    # Änderungszeiten der bestehenden Zielordner, einmal vor der ersten Kopie (der Rückweg setzt sie zurück)
    ordnerzeiten = eintrag.setdefault("ordnerzeiten", {})
    paare = dateien_paare(nur)
    if not nur:
        la, ln = os.path.join(CACHE, *LAYOUT_ALT), os.path.join(STATE, *LAYOUT_ALT)
        if os.path.isfile(la) and not os.path.islink(la):
            paare.append((la, ln))
    geplant = []
    for q, z in paare:
        rz = rel(z)
        if rz in bekannt:
            continue
        if os.path.lexists(z):
            if rz not in [k["ziel"] for k in kollisionen]:
                kollisionen.append({"ziel": rz, "quelle": rel(q)})
                print("    Kollision: %s gibt es schon – bleibt; die Datei von 1.0 bleibt unter %s"
                      % (zeige(z), zeige(q)))
            continue
        e = {"ziel": rz, "quelle": rel(q), "status": "geplant",
             "sha256": None if os.path.islink(q) else _sha256(q), "verweis": os.readlink(q) if os.path.islink(q) else None}
        liste.append(e)
        bekannt[rz] = e
        geplant.append(e)
        p = os.path.dirname(z)
        while not os.path.isdir(p):
            if rel(p) not in ordner_neu:               # Ordner, die der Umzug anlegen wird – vorher ins Protokoll
                ordner_neu.append(rel(p))
            p = os.path.dirname(p)
        if rel(p) not in ordnerzeiten and not os.path.isabs(rel(p)):
            ordnerzeiten[rel(p)] = os.stat(p).st_mtime_ns
    if geplant or kollisionen:
        schreibe_protokoll(ordner, protokoll)
    nur_ziele = {rel(z) for _q, z in paare} if nur else None
    if not nur:
        verweise = ordner_verweise()
        for v in verweise:
            print("    Verweis auf einen Ordner, nicht kopiert: ~/%s" % v)
        eintrag["ordner_verweise"] = verweise
    for e in liste:
        if e["status"] != "geplant" or (nur_ziele is not None and e["ziel"] not in nur_ziele):
            continue
        q, z = os.path.join(HOME, e["quelle"]), os.path.join(HOME, e["ziel"])
        _ordner_anlegen(os.path.dirname(z), [])                # schon im Protokoll (ordner_neu)
        if e["ziel"] == rel(os.path.join(STATE, *LAYOUT_ALT)):
            angelegt = _exklusiv(q, z, "layout.vorher.json")     # Ausnahme der Schutzliste: Nr. 149 (4), 151 (7)
        else:
            angelegt = kopiere_exklusiv(q, z)
        if not angelegt and not _gleich(z, e):
            raise SchrittFehler("%s entstand zwischen Planen und Kopieren – nicht überschrieben" % zeige(z))
        e["status"] = "neu"
    schreibe_protokoll(ordner, protokoll)
    meldungen = plugins_beiseite(ctx, eintrag)
    for m in meldungen:
        print("    Plugin %s" % m)
    return {"angelegt": len([e for e in liste if e["status"] == "neu"]), "kollisionen": len(kollisionen),
            "ordner_verweise": eintrag.get("ordner_verweise", []),
            "plugins_beiseite": (eintrag.get("plugins_beiseite") or {}).get("ids", []), "plugin_meldungen": meldungen}


def _gleich(pfad, e):
    if e.get("verweis") is not None:
        return os.path.islink(pfad) and os.readlink(pfad) == e["verweis"]
    return os.path.isfile(pfad) and not os.path.islink(pfad) and _sha256(pfad) == e["sha256"]


def dateien_aus(ctx):
    return _dateien(ctx, False)


def dateien_zurueck(ctx):
    """Entfernt nur, was laut Protokoll neu ist und unverändert (gleicher Inhalt wie beim Kopieren); geänderte Dateien
    bleiben und werden genannt; leer gewordene, vom Umzug angelegte Ordner gehen. Die Quellen bleiben unberührt."""
    eintrag = ctx["protokoll"]["schritte"].get("dateien", {})
    plugins_zurueck(eintrag)
    for e in reversed(eintrag.get("dateien", [])):
        z = os.path.join(HOME, e["ziel"])
        ordner_z, name_z = os.path.split(z)
        if os.path.isdir(ordner_z):
            for alt in os.listdir(ordner_z):                    # eigene Temp-Reste eines Abbruchs
                if _eigene_temp(alt, (name_z,)) and not os.path.isdir(os.path.join(ordner_z, alt)):
                    os.remove(os.path.join(ordner_z, alt))
        if ist_geschuetzt(z):
            # die vom Umzug angelegte Sicherung (layout.vorher.json) bleibt liegen wie neue *.vor-alpe-1.1 (Plan 7.7)
            if os.path.lexists(z):
                print("    Sicherung bleibt: %s" % zeige(z))
        elif e["status"] in ("neu", "geplant") and os.path.lexists(z):
            if _gleich(z, e):
                os.remove(z)
                abbruchstelle("nach dem Entfernen von %s" % os.path.basename(z))
            else:
                print("    nach dem Umzug geändert, bleibt: %s" % zeige(z))
        e["status"] = "zurueckgenommen"
    for o in sorted(eintrag.get("ordner_neu", []), key=len, reverse=True):
        try:
            os.rmdir(os.path.join(HOME, o))
        except OSError:
            pass
    for o, ns in eintrag.get("ordnerzeiten", {}).items():
        p = os.path.join(HOME, o)
        if os.path.isdir(p) and not os.path.islink(p) and not ist_geschuetzt(p):
            os.utime(p, ns=(os.stat(p).st_atime_ns, ns))
    return None


def _dateien_angefangen():
    """Nur lesend: hat ein abgebrochener Lauf Schritt 4 angefangen (Dateien noch «geplant»)? Dann setzt
    «--nur-dateien» fort, auch wenn settings.json schon da ist."""
    try:
        _ordner, protokoll = aktuelle_generation()
    except (OSError, ValueError):
        return False
    if protokoll is None or protokoll.get("status") == "zurueckgenommen":
        return False
    d = protokoll.get("schritte", {}).get("dateien", {})
    if not d.get("dateien"):
        return False
    if "status" not in d:                       # ein eigener Lauf brach nach dem Kopieren, vor dem Status ab
        return True
    drei = {rel(z) for _q, z in dateien_paare(True)}
    return any(e.get("status") == "geplant" and e["ziel"] in drei for e in d["dateien"])


def nur_dateien():
    """«alpe umzug --nur-dateien» (aus «alpe start», ohne Terminal, unter der Zeitgrenze; Nr. 152 (8)): zuerst
    settings.json prüfen, erst dann die Sperre (bis 5 s warten); endet mit 0, wenn ~/.config/alpe/settings.json danach
    da ist."""
    neu = os.path.join(KONF, "alpe", "settings.json")
    alt = os.path.join(KONF, "dms", "settings.json")
    if os.path.isfile(neu) and not _dateien_angefangen():
        print("alpe umzug --nur-dateien: ~/.config/alpe/settings.json ist schon da – nichts zu tun.")
        return 0
    if not os.path.isfile(alt):
        print("alpe umzug --nur-dateien: keine Einstellungen von Alpe 1.0 – nichts zu tun.")
        return 0
    sperre = sperre_nehmen(versuche=100)
    if sperre is None:
        print("alpe umzug --nur-dateien: ein Umzug hält die Sperre länger als 5 s.")
        return 0 if os.path.isfile(neu) else 1
    try:
        if os.path.isfile(neu) and not _dateien_angefangen():
            return 0
        vorher_da = os.path.isfile(neu)
        ordner, protokoll = generation_sicherstellen()
        eintrag = protokoll["schritte"].setdefault("dateien", {})
        if eintrag.get("status") == "fertig":
            # Schritt 4 ist schon fertig, settings.json fehlt trotzdem (nach dem Umzug gelöscht): nichts übernommen,
            # das Verhalten dafür ist geparkt (Frage F5 zu F1.3a) – bis dahin kein stilles Zurückholen von 1.0
            print("alpe umzug --nur-dateien: Der Umzug hat die Einstellungen schon übernommen, %s fehlt aber seither –"
                  " nichts übernommen. Alpe startet erst wieder, wenn %s da ist (etwa aus %s) oder %s nicht mehr da ist."
                  % (zeige(neu), zeige(neu), zeige(os.path.join(ordner, "sicherung.tar.gz")), zeige(alt)))
        else:
            daten = _dateien({"ordner": ordner, "protokoll": protokoll}, True)
            if eintrag.get("status") in (None, "nur_dateien"):    # einen angefangenen vollen Schritt 4 lässt es stehen
                eintrag.update({"status": "nur_dateien", "nur_dateien": time.strftime("%Y-%m-%dT%H:%M:%S"),
                                "daten": daten})
                schreibe_protokoll(ordner, protokoll)
            if os.path.isfile(neu) and not vorher_da:
                print("alpe umzug --nur-dateien: Einstellungen übernommen (%s); den Rest holt «alpe umzug» nach."
                      % zeige(neu))
    except (SchrittFehler, RuntimeError, OSError) as fehler:
        print("alpe umzug --nur-dateien: %s" % fehler)
    finally:
        os.close(sperre)
    return 0 if os.path.isfile(neu) else 1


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
    paket = [p for p in PAKET_DATEIEN if os.path.exists(os.path.join(WURZEL, p))]
    # Platz: das Archiv (ungepackt gerechnet, Schritt 2), dazu die Kopien der Einstellungen (Schritt 4) und Reserve
    archiv = sum(os.path.getsize(p) for p in archiv_eintraege() if os.path.isfile(p) and not os.path.islink(p))
    noetig = archiv + sum(_groesse(p) for p in (os.path.join(KONF, "dms"), os.path.join(STATE, "dms"))) \
        + 10 * 1024 * 1024
    frei_text = os.environ.get("ALPE_UMZUG_FREI", "")
    if frei_text.isdigit() and testbetrieb():
        frei = int(frei_text)
    else:
        frei = shutil.disk_usage(KONF if os.path.isdir(KONF) else HOME).free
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


# Reihenfolge der Schritte (Plan 7.10); die Plugins kommen mit F1.3b in Schritt 4, die übrigen Schritte mit F1.4 ff.
SCHRITTE = (
    ("pruefen", "Prüfen", pruefen_probe, pruefen_aus, pruefen_zurueck),
    ("sichern", "Sichern", sichern_probe, sichern_aus, sichern_zurueck),
    ("paket", "Paket", paket_probe, paket_aus, paket_zurueck),
    ("dateien", "Dateien", dateien_probe, dateien_aus, dateien_zurueck),
)

# --- Abläufe --------------------------------------------------------------------------------------------------------


def status_text(s):
    return {"fertig": "fertig", "begonnen": "begonnen, wird fortgesetzt", "zurueckgenommen": "zurückgenommen",
            "fehler": "angehalten", "wartet": "wartet auf Paket",
            "nur_dateien": "nur Dateien (der volle Umzug holt den Rest nach)"}.get(s, "offen")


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
    if not neu:
        ctx["ordner_vorschau"] = ordner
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


def generation_sicherstellen():
    """Unter der Sperre: Reste entfernen, die jüngste laufende Generation lesen oder eine neue anlegen (die erste
    direkt in umzug-1.1/, jede weitere erst vollständig im Aufbau-Ordner, dann umbenennen). Gibt (Ordner, Protokoll)."""
    reste_entfernen(UMZUG)
    ordner, protokoll = aktuelle_generation()
    if protokoll is None or protokoll.get("status") == "zurueckgenommen":
        ordner = neue_generation_ordner()
        protokoll = {"format": FORMAT, "programm": "alpe umzug", "begonnen": time.strftime("%Y-%m-%dT%H:%M:%S"),
                     "generation": os.path.relpath(ordner, UMZUG), "status": "laeuft", "schritte": {},
                     "eintraege": []}
        if ordner == UMZUG:
            schreibe_protokoll(ordner, protokoll)
        else:
            # weitere Generation: erst vollständig im Aufbau-Ordner, dann umbenennen – nie ein halber Ordner
            aufbau = os.path.join(UMZUG, "%s%s.%d.neu" % (GEN_TEMP, os.path.basename(ordner), os.getpid()))
            os.mkdir(aufbau)
            schreibe_protokoll(aufbau, protokoll)
            abbruchstelle("vor dem Umbenennen der neuen Generation")
            os.rename(aufbau, ordner)
            abbruchstelle("nach dem Umbenennen der neuen Generation")
            print("Neue Generation: %s (die vorige bleibt unverändert)" % zeige(ordner))
    reste_entfernen(ordner)
    return ordner, protokoll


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
        ordner, protokoll = generation_sicherstellen()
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
            except SchrittWartet as warten:
                eintrag.update({"status": "wartet", "meldung": str(warten)})
                schreibe_protokoll(ordner, protokoll)
                print("Schritt %d – %s: %s" % (nr, titel, warten))
                return 4
            except (RuntimeError, OSError) as fehler:
                # Schutzliste (RuntimeError) oder Dateisystem (keine Rechte, Platte voll, kein Hardlink …): anhalten
                meldung = "%s – Ursache beheben, dann nochmals «alpe umzug»" % (
                    fehler if isinstance(fehler, RuntimeError) else "%s: %s" % (
                        fehler.strerror or fehler, zeige(fehler.filename) if fehler.filename else "?"))
                eintrag.update({"status": "fehler", "meldung": meldung})
                schreibe_protokoll(ordner, protokoll)
                print("Schritt %d – %s: %s" % (nr, titel, meldung))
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


# Status, bei denen der Rückweg einen Schritt zurücknimmt (auch angefangene, angehaltene und wartende)
ZURUECKZUNEHMEN = ("fertig", "begonnen", "fehler", "wartet", "nur_dateien")


def _schon_zurueck(ordner, protokoll):
    """Kein Umzug (rc 1) oder der jüngste schon zurückgenommen (rc 0, wiederholbar); sonst None."""
    if protokoll is None:
        print("Kein Umzug zum Zurücknehmen.")
        return 1
    if protokoll.get("status") == "zurueckgenommen":
        print("Der Umzug ist schon zurückgenommen (%s)." % zeige(os.path.join(ordner, "protokoll.json")))
        return 0
    return None


def zuruecknehmen(nur_zeigen):
    ordner, protokoll = aktuelle_generation()
    rc = _schon_zurueck(ordner, protokoll)
    if rc is not None:
        return rc
    offen = [(nr, s) for nr, s in enumerate(SCHRITTE, 1)
             if protokoll["schritte"].get(s[0], {}).get("status") in ZURUECKZUNEHMEN]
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
        # unter der Sperre neu lesen: ein Lauf, der eben endete, hat das Protokoll womöglich fortgeschrieben
        reste_entfernen(UMZUG)
        ordner, protokoll = aktuelle_generation()
        rc = _schon_zurueck(ordner, protokoll)
        if rc is not None:
            return rc
        reste_entfernen(ordner)
        offen = [(nr, s) for nr, s in enumerate(SCHRITTE, 1)
                 if protokoll["schritte"].get(s[0], {}).get("status") in ZURUECKZUNEHMEN]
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
    if args.jetzt:
        print("alpe umzug --jetzt: kommt mit F1.7 (Plan 7.10) – noch nicht verfügbar, nichts geändert.")
        return 3
    if args.nur_dateien:
        if args.check or args.zurueck:
            print("alpe umzug: --nur-dateien lässt sich nicht mit --check oder --zurueck verbinden – nichts geändert.")
            return 2
        return nur_dateien()
    if args.zurueck:
        return zuruecknehmen(args.check)
    if args.check:
        return probelauf()
    return umziehen()


if __name__ == "__main__":
    sys.exit(main())
