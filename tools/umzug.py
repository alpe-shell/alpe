#!/usr/bin/env python3
"""Alpe – Umzug von Alpe 1.0 auf 1.1 (Plan 7, 7.10; 0.8 Nr. 57, 150 (8), 152).

    alpe umzug                 Umzug ausführen bzw. fortsetzen (jeder fertige Schritt läuft nicht noch einmal)
    alpe umzug --check         Probelauf: zeigt, was 1.0 hinterlassen hat und was geschähe; ändert nichts
    alpe umzug --zurueck       Rückweg: nimmt die Schritte des Umzugs in umgekehrter Folge zurück (--check: nur zeigen)
    alpe umzug --nur-dateien   nur die Einstellungen, von «alpe start» aufgerufen: settings.json, plugin_settings.json,
                               session.json und die Plugins (Nutzerkopien mitgelieferter Plugins beiseite)
    alpe umzug aufraeumen      nach dem Neustart: den Bau und die umgezogenen Dateien von 1.0 entfernen (F1.10b; nur an
                               einem Terminal, nach Rückfrage; --check: nur die Liste)
    Option --jetzt             Units sofort umschalten (nur an einem Terminal und nach Rückfrage; seit F1.7): daemon-reload,
                               dms.service anhalten, alpe.service starten – ohne --jetzt nichts davon
    Option --von-dms           Rechner mit DMS ohne Alpe 1.0 («DMS erkannt», Plan 7.11): dessen Einstellungen übernehmen –
                               nur auf diesen Wunsch, nur an einem Terminal und nach Rückfrage (mit --check nur zeigen);
                               Protokoll «quelle: dms», die Pakete und Ordner von DMS bleiben (auch nach «aufraeumen»)

Aufbau (Plan 7.10): ein Schritt je Funktion mit Probelauf (probe), Ausführung (aus) und Rückweg (zurueck). Das Protokoll
~/.config/alpe/umzug-1.1/protokoll.json hält je Schritt den Status (begonnen, fertig, fehler – angezeigt «angehalten»,
wartet – angezeigt «wartet auf Paket», nur_dateien – nur «--nur-dateien» lief, zurueckgenommen) und wird
nach jeder Änderung atomar geschrieben (Temp-Datei im selben Ordner, dann umbenennen); ein abgebrochener Umzug setzt
beim ersten nicht fertigen Schritt fort. Genau eine Sperre (flock auf umzug-1.1/sperre) für alle Generationen
verhindert zwei Läufe. Sind alle Schritte fertig, bekommt das Protokoll den Status «fertig», und die Marke
umzug-1.1/fertig (bzw. <Generation>/fertig) entsteht; der Rückweg entfernt sie zuerst (F1.10). Nach einem Rückweg legt ein neuer Umzug eine weitere Generation umzug-1.1/<Zeitstempel>/ mit
eigenem Protokoll und Archiv an; die vorige bleibt unverändert (Nr. 152 (12)). SCHUTZ_NAMEN ist die eine Schutzliste
für alle Schritte: darin wird nie geschrieben, nichts umbenannt, gelöscht oder verändert. Ausnahmen (Plan 7.10): unter
umzug-1.1/ die eigenen Dateien (EIGENE_DATEIEN samt ihren Temp-Dateien über schreibe_atomar, die Sperrdatei über
sperre_nehmen, Generationen im Aufbau-Ordner .generation-*.neu über umziehen, Reste eines Abbruchs über
reste_entfernen, generation_sicherstellen); in fremden Sicherungen nur neue Unterordner unter plugins.beiseite/
(neuer_ordner_beiseite; für Schritt 4 über den Aufbau-Ordner plugins.beiseite/.<Zeit>.<pid>.neu/ in plugins_beiseite, der
danach in <Zeit> umbenannt wird – nach einem Abbruch bewegt plugins_zurueck ihn zurück und entfernt ihn, er war noch keine
Sicherung) und neue *.vor-alpe-1.1 bzw. *.vor-umzug, nur wenn es sie noch nicht gibt (sicherung_anlegen; ihre eigenen
Temp-Reste nach einem Abbruch entfernt sicherung_reste_entfernen, auch im Rückweg) – das sind die
einzigen Wege in eine fremde Sicherung (den Aufbau-Ordner legt die benannte Funktion beiseite_aufbau an, exklusiv). Dazu
legt Schritt 4 einmal die Sicherung des Sperr-Layouts ~/.local/state/alpe/layout.vorher.json als Kopie des alten Orts an,
nur wenn es sie nicht gibt (Nr. 149 (4), 151 (7)); sie bleibt auch nach dem Rückweg. Schritt 10 «Aufräumen» entfernt
~/.local/bin/alpe und dev.duxlabs.shell.desktop, nur unverändert gegenüber dem Archiv; den Bau von 1.0
(~/.local/bin/dms, ~/.local/lib/alpe/{alpe,alpe.prev}) nennt er nur – er geht mit «alpe umzug aufraeumen» nach dem
Neustart (Option (c) aus Plan 7.2 Schritt 9, bis zum Entscheid); ~/.local/bin/alpe.vorher und dms.vor-alpe
(Schutzliste) bleiben, die Pakete von 1.0 werden nur gezeigt. Schritt 2 legt das Archiv
umzug-1.1/sicherung.tar.gz an (ohne Sicherungen darin; von einer Konfigurationsdatei, die ein Verweis ist, zusätzlich der
Inhalt des Ziels unter VERWEIS_PRAEFIX, ausser das Ziel liegt in einer Sicherung – Nr. 153 (5)); aus_archiv() spielt
Einträge daraus zurück, nie über eine Sicherung. Rechte (Nr. 153 (6)): Archiv, Protokoll und Sperrdatei 0600, die
Ordner, die der Umzug unter umzug-1.1 anlegt (auch umzug-1.1 selbst), 0700 – unabhängig von der Umask. Ordner als
Verweis (Nr. 153 (5)): Schritt 1 nennt sie; ein Schritt, der durch einen Verweis auf einen Ordner schreiben müsste,
hält fortsetzbar an (Status «wartet», die Meldung nennt den Ordner und den Ausweg); liegt umzug-1.1 selbst hinter
einem solchen Verweis, schreibt der Umzug gar nichts und endet mit 4 – ebenso, wenn unter Hyprland ~/.config/hypr ein
Verweis ist und Schritt 7 dort schreiben müsste (0.8 Nr. 160 (7); hypr_verweis_vorab), und seit 0.8 Nr. 161 (2) bei
jedem Verweis, an dem Schritt 7 sonst wartete (hypr/alpe, ein Zielordner darunter, environment.d mit
Umzuschreibendem); «--auskunft verweise» (0.8 Nr. 161 (3)) nennt diese Halte, damit der Übergang vor dem Paket
anhält. Basisordner in einer Sicherung (Nachtlauf vom 11.12.2026, Teil 3, A1): liegt ein Basisordner – Verweise
aufgelöst – in einer Sicherung der Schutzliste (etwa ~/.config als Verweis auf ~/.config.vor-phase-a), halten Umzug,
Rückweg, «aufraeumen» und «--nur-dateien» vor der ersten Änderung an (Rückgabewert 1; basis_in_sicherung), und
«--auskunft xdg» nennt es, damit der Übergang vor dem Paket anhält (A1b).

Fremde Programme nur über ALPE_*-Variablen. Für Tests: ALPE_UMZUG_NUR_TEMP=1 lässt das Werkzeug abbrechen, wenn HOME
nicht unter dem Temp-Ordner liegt; nur dann wirken ALPE_UMZUG_ABBRUCH=N (harter Abbruch an der N-ten Abbruchstelle,
Rückgabewert 99) und ALPE_UMZUG_FREI (freier Platz in Byte). ALPE_UMZUG_WURZEL setzt die Wurzel, unter der die Dateien
des Pakets gesucht werden (Vorgabe /) – nur zum Lesen, nie als Schreibziel.

Rückgabewerte: 0 erledigt (oder nichts zu tun, auch «--zurueck» nach einem schon vollständigen Rückweg), 1 Fehler (auch
«--zurueck» ohne jeden Umzug), 2 Aufruf/Abbruch ohne Temp-HOME bzw. ohne Terminal (--jetzt, aufraeumen), 75 ein anderer
Umzug hält die Sperre, 4 angehalten und fortsetzbar (Status «wartet»: auf das Paket – erst installieren – oder auf das
Auflösen eines Ordner-Verweises; dann nochmals «alpe umzug»), 99 erzwungener Abbruch (nur Tests), 3 eigene Temp-Reste
eines Abbruchs lassen sich nicht entfernen (keine Schreibrechte; Umzug, Rückweg und «aufraeumen» nennen Ordner und Grund
und entfernen nichts – H-b im Nachtlauf vom 11.12.2026). «aufraeumen»: 0
fertig, nichts zu tun oder abgelehnt; 1 kein abgeschlossener Umzug, Rückweg begonnen, kein Neustart seit dem Umzug oder
angehalten; 2 kein Terminal oder mit --zurueck/--nur-dateien/--jetzt verbunden; 4 Ordner-Verweis oder Restverweis auf
hypr/dms/ (nichts geschrieben); 75 Sperre. «--nur-dateien»: 0, wenn
~/.config/alpe/settings.json danach da ist (auch «nichts zu tun»), und 0 ohne Kopie, wenn Schritt 4 schon fertig oder
«nur Dateien» ist und settings.json seither fehlt (Meldung SCHON_ERFOLGT, Nr. 153 (8)); sonst 1; mit --check oder
--zurueck verbunden 2. «--offen» (F1.12, nur lesend): 0 und ein Satz, wenn ein voller Umzug ansteht, sonst 1; 3, wenn
sich der Stand nicht lesen lässt (etwa ein unlesbares Protokoll).
«--paket» (F1.12, nur lesend): 0, wenn alpe-shell da ist, sonst 1 und die Befehle zum Installieren, einer je Zeile.
Beide mit etwas anderem verbunden: 2. «--auskunft aufraeumen|hyprland-sicherung» (F1.13b, nur lesend, für «alpe doctor»
und «alpe entfernen --alles»): 0 und der Satz bzw. Pfad, wenn es etwas zu sagen gibt, sonst 1; 3 wie bei --offen;
verbunden 2. Ebenso (F2.5, für «bootstrap.sh --undo») «--auskunft laeuft» (ein Lauf hält die Sperre oder die jüngste
Generation ist weder fertig noch zurückgenommen) und «--auskunft generation» (der Ordner der jüngsten Generation).
«--auskunft merkmale» (Plan 7.11, nur lesend): die Merkmale von Alpe 1.0 je Zeile (0), keines: 1. «--auskunft art»: «1.0»
oder «dms» (0), sonst 1. «--auskunft zu-10»: «ja» (0), wenn die Ordner von DMS und dms.service zu Alpe 1.0 gehören, sonst 1. «--auskunft umgezogen»:
«<status> <quelle>» der jüngsten Generation (0), wenn es eine gibt, die nicht zurückgenommen ist (ist sie nicht fertig, dahinter
der Satz von --offen), sonst 1.
"""
import argparse
import contextlib
import errno
import fcntl
import fnmatch
import glob
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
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
    # F2.5 (N5 b der Prüfung zu b2dcadb): Sicherungen von «bootstrap.sh --undo» in der Welt von 1.1
    "*.vor-undo",
)
# Eigene Dateien des Umzugs unter umzug-1.1/ bzw. in einem Generationsordner (Ausnahme der Schutzliste, Plan 7.10)
EIGENE_DATEIEN = ("protokoll.json", "sperre", "sicherung.tar.gz", "fertig")
# Rechte der eigenen Dateien und Ordner (Nr. 153 (6)), unabhängig von der Umask
EIGENE_RECHTE, EIGENE_ORDNER_RECHTE = 0o600, 0o700
# Präfix im Archiv für den Inhalt der Ziele von Verweisen (Nr. 153 (5)); kein Eintrag aus archiv_eintraege beginnt so
VERWEIS_PRAEFIX = ".alpe-umzug-verweisziele/"
# Meldung von «--nur-dateien», wenn der Umzug schon erfolgt ist und settings.json seither fehlt (Nr. 153 (8));
# «alpe start» erkennt den Fall an genau dieser Zeile und startet
SCHON_ERFOLGT = "Umzug schon erfolgt – Alpe startet mit Werkseinstellungen"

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
        SchrittAusgabe.notfall()                       # F1.13 a): gesammelte Meldungen des Schritts nicht verlieren
        os._exit(99)


class SchrittAusgabe:
    """F1.13 a) (Auftrag vom 06.12.2026, 1.5): die Meldungen eines Schritts stehen unter seiner Schrittzeile. Während
    der Schritt läuft, sammelt der Kontext seine Ausgabe; danach gibt der Aufrufer zuerst die Schrittzeile aus, dann
    ausgeben() die Meldungen, eingerückt. Endet der Prozess mitten im Schritt (erzwungener Abbruch) oder mit einer
    unerwarteten Ausnahme, gehen Schrittzeile und Meldungen vorher noch hinaus (notfall)."""
    aktiv = None

    def __init__(self, nr, titel, kopf=None):
        self.kopf = kopf or "Schritt %d – %s:" % (nr, titel)
        self.puffer = io.StringIO()
        self._umleitung = None

    def __enter__(self):
        self._umleitung = contextlib.redirect_stdout(self.puffer)
        self._umleitung.__enter__()
        SchrittAusgabe.aktiv = self
        return self

    def __exit__(self, typ, wert, spur):
        SchrittAusgabe.aktiv = None
        self._umleitung.__exit__(typ, wert, spur)
        if wert is not None and not isinstance(wert, (SchrittFehler, SchrittWartet, RuntimeError, OSError)):
            print(self.kopf + " unerwarteter Fehler")
            self.ausgeben()
        return False

    def ausgeben(self):
        for zeile in self.puffer.getvalue().splitlines():
            print(zeile if not zeile or zeile[0].isspace() else "    " + zeile)
        self.puffer = io.StringIO()
        sys.stdout.flush()

    @classmethod
    def notfall(cls):
        a = cls.aktiv
        if a is not None:
            sys.__stdout__.write(a.kopf + " abgebrochen\n" + a.puffer.getvalue())
            sys.__stdout__.flush()


def schreibe_atomar(pfad, daten, rechte=None):
    """Datei über eine Temp-Datei im Zielordner schreiben, dann umbenennen (Plan 7.10). Nie in eine Sicherung. RECHTE:
    feste Rechte der Datei, unabhängig von der Umask (Protokoll 0600, Nr. 153 (6))."""
    if ist_geschuetzt(pfad) and not eigene_datei(pfad):
        raise RuntimeError("Schutzliste: %s wird nicht geschrieben" % zeige(pfad))
    temp = "%s.%d.neu" % (pfad, os.getpid())
    with open(temp, "wb") as handle:
        if rechte is not None:
            os.fchmod(handle.fileno(), rechte)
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


def eigener_ordner(pfad):
    """Einen eigenen Ordner des Umzugs (umzug-1.1 selbst, eine Generation, eine Generation im Aufbau) neu anlegen, mit
    0700 unabhängig von der Umask (Nr. 153 (6)); fehlende Ordner darüber (~/.config/alpe) wie üblich. Ein bestehender
    Ordner bleibt, wie er ist."""
    if os.path.isdir(pfad):
        return
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    os.mkdir(pfad, EIGENE_ORDNER_RECHTE)
    os.chmod(pfad, EIGENE_ORDNER_RECHTE)


def basisordner():
    """Nr. 154 (1): die Basisordner ~/.config, ~/.local, ~/.local/share, ~/.local/state und ~/.cache – bzw. was
    XDG_CONFIG_HOME, XDG_DATA_HOME, XDG_STATE_HOME und XDG_CACHE_HOME stattdessen nennen. Als Verweis zählen sie nicht
    (Schritt 1 nennt sie nur)."""
    return [os.path.normpath(p) for p in (KONF, os.path.join(HOME, ".local"), DATEN, STATE, CACHE)]


XDG_NAMEN = (("XDG_CONFIG_HOME", ".config"), ("XDG_STATE_HOME", ".local/state"), ("XDG_CACHE_HOME", ".cache"),
             ("XDG_DATA_HOME", ".local/share"))


def xdg_ausserhalb():
    """Nr. 155 (7), nur lesend: die XDG-Basisordner, die ausserhalb von HOME liegen, als (Variable, Pfad). Dann hält der
    volle Umzug in Schritt 1 an und ändert nichts – dieser Aufbau ist von Hand umzuziehen; «--nur-dateien» bleibt."""
    return [(name, xdg(name, vorgabe)) for name, vorgabe in XDG_NAMEN if os.path.isabs(rel(xdg(name, vorgabe)))]


def xdg_meldung(liste):
    return ("%s ausserhalb von HOME – diesen Aufbau bitte von Hand umziehen (der Umzug kennt nur Ordner unter HOME); "
            "nichts geändert" % ", ".join("%s=%s" % (n, p) for n, p in liste))


def basis_in_sicherung():
    """Nachtlauf vom 11.12.2026, Teil 3 (A1), nur lesend: die Basisordner (~/.config, ~/.local, ~/.local/share,
    ~/.local/state, ~/.cache bzw. XDG_*), die – Verweise aufgelöst – in einer Sicherung der Schutzliste liegen, etwa
    ~/.config als Verweis auf ~/.config.vor-phase-a oder XDG_CONFIG_HOME=~/.config.vor-phase-a. Durch einen solchen Ordner
    schriebe jeder Schritt in die Sicherung (Protokoll, Archiv, Kopien) – darum hält der Umzug vor der ersten Änderung an.
    Liste von (Basisordner, aufgelöster Pfad)."""
    heim = os.path.realpath(HOME)
    aus = []
    for b in dict.fromkeys(basisordner()):
        if not os.path.lexists(b):
            continue
        r = os.path.realpath(b)
        r_rel = os.path.relpath(r, heim) if (r + os.sep).startswith(heim + os.sep) else r
        if ist_geschuetzt(b) or ist_geschuetzt(r_rel):
            aus.append((b, r))
    return aus


def sicherung_meldung(liste):
    return ("%s – der Umzug schreibt nie in eine Sicherung; zuerst den Verweis bzw. die XDG-Variable auf einen eigenen "
            "Ordner richten; nichts geändert" % "; ".join("%s liegt in einer Sicherung (%s)" % (zeige(b), zeige(r))
                                                          for b, r in liste))


def basis_verweise():
    """Nur lesend (Nr. 154 (1)): Basisordner unter HOME, die Verweise sind – Schritt 1 nennt sie, nichts hält an."""
    return [b for b in dict.fromkeys(basisordner()) if not os.path.isabs(rel(b)) and os.path.islink(b)]


def verweis_auf_weg(pfad):
    """Nur lesend: der erste Ordner zwischen HOME (ausschliesslich) und PFAD (einschliesslich), der ein Verweis ist –
    durch ihn schriebe der Umzug in einen fremden Ort (Nr. 153 (5)). Die Basisordner zählen nicht (Nr. 154 (1)). None,
    wenn es keinen gibt oder PFAD ausserhalb von HOME liegt."""
    r = rel(pfad)
    if os.path.isabs(r):
        return None
    basis = set(basisordner())
    p = HOME
    for teil in [t for t in r.split("/") if t not in ("", ".")]:
        p = os.path.join(p, teil)
        if os.path.islink(p) and p not in basis:  # auch ein Verweis ohne Ziel (K1 zu 0.2): nie hindurch schreiben
            return p
        if not os.path.lexists(p):
            return None
    return None


def _git_wurzel(pfad):
    """Der Ordner mit «.git» über PFAD (Verweise aufgelöst) – nie HOME selbst oder ein Ordner darüber (ein Dotfiles-
    Repository in HOME ist kein Baum von 1.0); None, wenn es keinen gibt."""
    heim = os.path.realpath(HOME)
    p = os.path.realpath(pfad)
    while p != os.path.dirname(p):
        if p == heim or heim.startswith(p + os.sep):
            return None
        if os.path.lexists(os.path.join(p, ".git")):
            return p
        p = os.path.dirname(p)
    return None


_GIT_BAEUME = None                  # je Prozess einmal bestimmt (K1 zu 0.2)


def git_baeume_10():
    """Nur lesend (Nr. 154 (10), B4 (b)): Git-Arbeitsbäume, aus denen 1.0 lief. Einmal je Lauf bestimmt (K1 zu 0.2):
    was _git_baeume_jetzt() findet, vereint mit den Bäumen, die Schritt 1 einer Generation im Protokoll festhielt –
    die Quellen (Drop-ins, hypr/alpe.conf) entfernt der Umzug selbst, bevor «Einbindungen» läuft (bei «quelle: dms»
    bleiben die Drop-ins stehen, Plan 0.8 Nr. 158 (4) – die Liste wird dann nur zur sicheren Seite hin länger)."""
    global _GIT_BAEUME
    if _GIT_BAEUME is None:
        baeume = set(_git_baeume_jetzt())
        for g in generationen():
            try:                                  # ein unlesbares Protokoll lässt die anderen Generationen gelten
                p = lies_protokoll(g) or {}
                baeume |= set(((p.get("schritte") or {}).get("pruefen") or {}).get("daten", {}).get("git_baeume") or [])
            except (OSError, ValueError, AttributeError, TypeError):
                continue
        _GIT_BAEUME = sorted(baeume)
    return _GIT_BAEUME


def _git_baeume_jetzt():
    """Nur lesend: ~/dux-shell und ~/alpe (beide, wenn es sie gibt, auch ohne «.git»), dazu der Baum hinter dem Verweis
    ~/.local/bin/alpe und hinter den Pfaden in den Drop-ins von dms.service und in hypr/alpe.conf. Verweise aufgelöst,
    sortiert."""
    baeume = {os.path.realpath(os.path.join(HOME, n)) for n in ("dux-shell", "alpe") if os.path.isdir(os.path.join(HOME, n))}
    pfade = []
    lokal = os.path.join(HOME, ".local", "bin", "alpe")
    if os.path.islink(lokal):
        pfade.append(os.path.join(os.path.dirname(lokal), os.readlink(lokal)))
    texte = [_lies(os.path.join(KONF, "hypr", "alpe.conf"))]
    d = os.path.join(KONF, "systemd", "user", "dms.service.d")
    if os.path.isdir(d):
        texte += [_lies(os.path.join(d, n)) for n in sorted(os.listdir(d)) if n.endswith(".conf")]
    for t in texte:
        for m in re.finditer(r'(?:^|(?<=[\s=,"\']))(~/|\$HOME/|/)[^\s"\',;]*', t, re.M):
            p = m.group(0)
            pfade.append(os.path.join(HOME, p.split("/", 1)[1]) if p.startswith(("~/", "$HOME/")) else p)
    for p in pfade:
        w = _git_wurzel(p)
        if w:
            baeume.add(w)
    return sorted(baeume)


def in_git_baum_10(pfad):
    """Liegt PFAD (der Eintrag selbst, sein Ordner mit aufgelösten Verweisen) in einem Git-Arbeitsbaum von 1.0?"""
    p = os.path.join(os.path.realpath(os.path.dirname(pfad)), os.path.basename(pfad))
    return any(p == b or p.startswith(b + os.sep) for b in git_baeume_10())


def nie_in_git_baum(pfad):
    """Nr. 154 (10): der Umzug schreibt nie in einen Git-Arbeitsbaum von 1.0 – sonst hält der Schritt an."""
    if in_git_baum_10(pfad):
        raise RuntimeError("%s liegt in einem Git-Arbeitsbaum von Alpe 1.0 – der Umzug schreibt dort nicht" % zeige(pfad))


def rueckweg_verweise(protokoll):
    """Nur lesend (K1 zu 0.2, Nr. 153 (5)): Ordner-Verweise auf den Wegen, auf denen der Rückweg laut Protokoll schreiben
    würde – umzug-1.1, die Zielordner der Dateien von Schritt 4, die neu angelegten Ordner, die Ordner mit vermerkter
    Zeit, ~/.config/alpe/plugins und plugins.beiseite. Der Rückweg hält dann an, bevor er etwas ändert."""
    wege = {UMZUG}
    d = protokoll.get("schritte", {}).get("dateien", {})
    wege |= {os.path.dirname(os.path.join(HOME, e["ziel"])) for e in d.get("dateien", [])}
    wege |= {os.path.join(HOME, o) for o in list(d.get("ordner_neu", [])) + list(d.get("ordnerzeiten", {}))}
    if (d.get("plugins_beiseite") or {}).get("ordner") or (d.get("plugins_beiseite") or {}).get("ids"):
        wege |= {os.path.join(KONF, "alpe", "plugins"), os.path.join(KONF, "alpe", "plugins.beiseite")}
    if (d.get("wireplumber") or {}).get("fall") in ("nur_alt", "beide"):             # F1.4
        wege.add(os.path.join(KONF, "wireplumber", "wireplumber.conf.d"))
    kp = protokoll.get("schritte", {}).get("kuerzel", {}).get("plan") or {}          # F1.6
    wege |= {os.path.dirname(os.path.join(HOME, b["datei"])) for b in kp.get("befehle", [])}
    dp = protokoll.get("schritte", {}).get("dienste", {}).get("plan") or {}          # F1.7
    if dp.get("wants") or dp.get("dropins") or dp.get("kde_conf") == "angelegt":
        wege.add(SYSTEMD)
        wege |= {os.path.dirname(os.path.join(HOME, w["neu"])) for w in dp.get("wants", [])}
    sp = protokoll.get("schritte", {}).get("sperre", {}).get("plan") or {}           # F1.5
    if sp.get("kopie") == "ohne_marke":
        wege.add(SHELLS)
    wege |= {os.path.dirname(os.path.join(HOME, s["ziel"])) for s in sp.get("standbilder", [])}
    hp = protokoll.get("schritte", {}).get("hyprland", {}).get("plan") or {}         # F1.8 (P2)
    if hp.get("system") == "hyprland":
        wege |= {os.path.dirname(os.path.join(HOME, u["datei"])) for u in hp.get("umschreiben", [])}
        wege |= {os.path.dirname(os.path.join(HOME, e["ziel"])) for e in hp.get("kopien", [])}
        wege |= {os.path.join(HOME, o) for o in hp.get("ordner_neu", [])}
        wege |= {os.path.dirname(os.path.join(HOME, e["quelle"])) for e in hp.get("kopien", [])
                 if os.path.basename(e["ziel"]) == "windowrules.lua"}             # Rückweg der Regeln nach hypr/dms/
        if hp.get("alpe_conf"):
            wege.add(os.path.dirname(HYPR_ALPE_CONF))
    ep = protokoll.get("schritte", {}).get("einbindungen", {}).get("plan") or {}   # F1.9a
    if ep:
        wege |= set(_einbindungen_wege(ep))
    ap = protokoll.get("schritte", {}).get("aufraeumen", {}).get("plan") or {}     # F1.10a (CA1)
    wege |= set(_aufraeumen_wege(ap.get("weg", []), ap.get("lib_ordner") == "entfernen"))
    wege |= set(_befehl_wege((protokoll.get("aufraeumen_befehl") or {}).get("plan") or {}))   # F1.10b
    return sorted({v for v in (verweis_auf_weg(w) for w in wege) if v})


def verweis_meldung(ordner):
    return ("%s ist ein Verweis auf einen Ordner (→ %s) – der Umzug schreibt nicht durch Verweise. Ausweg: den Verweis "
            "auflösen (durch einen echten Ordner mit dem Inhalt ersetzen), dann nochmals «alpe umzug»"
            % (zeige(ordner), os.readlink(ordner)))


GEN_TEMP = ".generation-"          # umzug-1.1/.generation-<Zeitstempel>.<pid>.neu: Generation im Aufbau


def _eigene_temp(name, namen=EIGENE_DATEIEN):
    teile = name.rsplit(".", 2)
    return len(teile) == 3 and teile[2] == "neu" and teile[1].isdigit() and teile[0] in namen


class ResteFehler(OSError):
    """Teil 5 des Nachtlaufs vom 11.12.2026 (H-b): eigene Temp-Reste lassen sich nicht entfernen – erkannt vor dem ersten
    Entfernen (keine Schreibrechte) oder, wenn es trotzdem scheitert, mit der Liste des schon Entfernten."""


def reste_entfernen(ordner, nur_zeigen=False):
    """Liegengebliebene eigene Temp-Dateien (*.<pid>.neu) eines abgebrochenen Laufs entfernen – nur die eigenen. Unter
    umzug-1.1/ dazu eine Generation im Aufbau (.generation-*.neu), wenn sie nur eigene Dateien enthält. Gibt die Namen
    zurück (Teil 3.2 des Nachtlaufs vom 10.12.2026); mit NUR_ZEIGEN wird nichts entfernt. H-b (11.12.2026): Fehlt das
    Schreibrecht an einem Ordner, aus dem entfernt werden müsste, entfernt es nichts und wirft ResteFehler; scheitert es
    trotzdem mittendrin, bringt es den Ordner auf die Platte (ordner_sync) und nennt das schon Entfernte."""
    weg, plan = [], []
    try:
        namen = sorted(os.listdir(ordner))
    except FileNotFoundError:
        return weg
    for name in namen:
        pfad = os.path.join(ordner, name)
        if _eigene_temp(name) and os.path.isfile(pfad) and not os.path.islink(pfad):
            weg.append(name)
            plan.append((pfad, []))
        elif (ordner == UMZUG and name.startswith(GEN_TEMP) and name.endswith(".neu") and os.path.isdir(pfad)
              and not os.path.islink(pfad)):
            try:
                innen = os.listdir(pfad)
            except OSError as fehler:
                # Hinweis (1) der Prüfung zu H-b (Nachtlauf vom 12.12.2026, Teil 3): eine Generation im Aufbau ohne Leserecht
                # (nur nach einem Eingriff von Hand) – nennen wie fehlende Schreibrechte, statt abzustürzen
                raise ResteFehler(fehler.errno, "Inhalt nicht lesbar – eigene Temp-Reste %s nicht entfernt"
                                  % (name + "/"), pfad)
            if all(n in EIGENE_DATEIEN or _eigene_temp(n) for n in innen):
                weg.append(name + "/")
                plan.append((pfad, innen))
    if nur_zeigen or not plan:
        return weg
    for o in [ordner] + [p for p, innen in plan if innen]:
        if not os.access(o, os.W_OK | os.X_OK):
            raise ResteFehler(errno.EACCES, "keine Schreibrechte – eigene Temp-Reste %s nicht entfernt" % ", ".join(weg), o)
    entfernt = []
    try:
        for pfad, innen in plan:
            for n in innen:
                os.remove(os.path.join(pfad, n))
                entfernt.append(os.path.relpath(os.path.join(pfad, n), ordner))
            if innen or os.path.isdir(pfad):
                os.rmdir(pfad)
            else:
                os.remove(pfad)
            entfernt.append(os.path.basename(pfad))
    except OSError as fehler:
        ordner_sync(ordner)
        raise ResteFehler(fehler.errno, "%s – eigene Temp-Reste nur teilweise entfernt (schon entfernt: %s)"
                          % (fehler.strerror or fehler, ", ".join(entfernt) or "nichts"), fehler.filename or ordner)
    return weg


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


def sicherung_reste_entfernen(ziel):
    """Die eigenen Temp-Dateien <ZIEL>.<pid>.neu einer Sicherung, die der Umzug anlegt (*.vor-alpe-1.1, *.vor-umzug), nach
    einem Abbruch entfernen – sie tragen einen Namen der Schutzliste (*.vor-alpe-*); dies und sicherung_anlegen sind die
    einzigen Löschungen des Umzugs ausserhalb von umzug-1.1/, die einen solchen Namen treffen (benannte Ausnahme, 7.10).
    Auch der Rückweg ruft sie auf (Nachbesserung 1 zu F1.6a)."""
    if not ziel.endswith(NEUE_SICHERUNGEN):
        raise RuntimeError("Schutzliste: %s ist keine Sicherung, die der Umzug anlegt" % zeige(ziel))
    ordner, name = os.path.split(ziel)
    if ist_geschuetzt(ordner):
        raise RuntimeError("Schutzliste: %s liegt in einer Sicherung" % zeige(ziel))
    if not os.path.isdir(ordner):
        return
    for alt in os.listdir(ordner):
        if _eigene_temp(alt, (name,)) and os.path.isfile(os.path.join(ordner, alt)):
            os.remove(os.path.join(ordner, alt))


def sicherung_anlegen(quelle, ziel):
    """Legt die Sicherung ZIEL (*.vor-alpe-1.1 oder *.vor-umzug) als Kopie von QUELLE an – nur, wenn es sie noch nicht
    gibt: über eine Temp-Datei und os.link (exklusiv, nie überschreibend). True = angelegt, False = gab es schon (bleibt
    unverändert, der Aufrufer vermerkt es im Protokoll). Nie in einem geschützten Ordner (etwa unter .dms-backups/).
    Die eigene Temp-Datei <ziel>.<pid>.neu trägt einen Namen der Schutzliste (*.vor-alpe-*); gelöscht wird sie nur über
    sicherung_reste_entfernen (benannte Ausnahme)."""
    nie_in_git_baum(ziel)
    sicherung_reste_entfernen(ziel)
    ordner = os.path.dirname(ziel)
    name = os.path.basename(ziel)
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


def _aufbau_fehler(p):
    """Plan 0.8 Nr. 158 (8): der Grund, warum ein gelesenes Protokoll nicht den erwarteten Aufbau hat, oder None –
    ein Objekt, «schritte» (wenn da) ein Objekt aus Objekten, «status» (wenn da) Text oder leer."""
    if not isinstance(p, dict):
        return "kein Objekt, sondern %s" % type(p).__name__
    schritte = p.get("schritte", {})
    if not isinstance(schritte, dict):
        return "«schritte» ist kein Objekt"
    for name, e in schritte.items():
        if not isinstance(e, dict):
            return "Schritt «%s» ist kein Objekt" % name
    if p.get("status") is not None and not isinstance(p.get("status"), str):
        return "«status» ist kein Text"
    return None


def protokoll_fehler(ordner):
    """Plan 0.8 Nr. 158 (8), nur lesend: «<Datei>: <Grund>», wenn das Protokoll der Generation ORDNER nicht lesbar ist
    (keine Rechte, kaputtes JSON, falscher Aufbau), sonst None."""
    pfad = os.path.join(ordner, "protokoll.json")
    try:
        with open(pfad, "rb") as handle:
            roh = handle.read()
    except PermissionError:
        return "%s: keine Rechte (Lesen verweigert)" % zeige(pfad)
    except OSError as fehler:
        return "%s: nicht lesbar (%s)" % (zeige(pfad), fehler.strerror or fehler)
    try:
        p = json.loads(roh.decode("utf-8"))
    except UnicodeDecodeError:
        return "%s: kaputtes JSON (kein UTF-8)" % zeige(pfad)
    except json.JSONDecodeError as fehler:
        return "%s: kaputtes JSON (Zeile %d, Spalte %d: %s)" % (zeige(pfad), fehler.lineno, fehler.colno, fehler.msg)
    except RecursionError:                                # K6 der Gruppenprüfung: tief verschachteltes JSON
        return "%s: kaputtes JSON (zu tief verschachtelt)" % zeige(pfad)
    grund = _aufbau_fehler(p)
    return "%s: falscher Aufbau (%s)" % (zeige(pfad), grund) if grund else None


def stand_unlesbar(alle=True):
    """Plan 0.8 Nr. 158 (8), nur lesend: die Liste «<Datei>: <Grund>» aller Generationen (ALLE) bzw. nur der jüngsten, deren
    Stand nicht lesbar ist – dazu Ordner von Generationen ohne Rechte (deren Protokoll sähe generationen() sonst nicht)."""
    aus = []
    try:
        namen = sorted(os.listdir(UMZUG))
    except FileNotFoundError:
        return aus
    except OSError as fehler:
        return ["%s: keine Rechte (Ordner nicht lesbar: %s)" % (zeige(UMZUG), fehler.strerror or fehler)]
    # Auflage K5 der Gruppenprüfung: ohne x am Ordner des Umzugs sähe generationen() kein Protokoll (isfile scheitert)
    if not os.access(UMZUG, os.R_OK | os.X_OK):
        return ["%s: keine Rechte (Ordner des Umzugs nicht lesbar)" % zeige(UMZUG)]
    gen_namen = [n for n in namen if len(n) >= 15 and n[:8].isdigit() and n[8] == "-"
                 and os.path.isdir(os.path.join(UMZUG, n))]
    # K5: auch ohne ALLE der Ordner der jüngsten Generation nach Namen – ohne Rechte liesse generationen() ihn still weg, und
    # die vorige gälte als jüngste
    for name in (gen_namen if alle else gen_namen[-1:]):
        pfad = os.path.join(UMZUG, name)
        if not os.access(pfad, os.R_OK | os.X_OK):
            aus.append("%s: keine Rechte (Ordner einer Generation nicht lesbar)" % zeige(pfad))
    liste = generationen()
    for ordner in (liste if alle else liste[-1:]):
        grund = protokoll_fehler(ordner)
        if grund:
            aus.append(grund)
    return aus


def _unlesbar_sicher(fehler):
    """Auflage K6 der Gruppenprüfung: für die Fehlerzweige in main – stand_unlesbar() der jüngsten Generation, und scheitert
    auch das (etwa RecursionError), wenigstens der Name der Ausnahme; nie ein Absturz, der als 1 («nichts») gälte."""
    try:
        return stand_unlesbar(alle=False) or ["%s: %s" % (type(fehler).__name__, fehler)]
    except Exception as zweiter:                          # noqa: BLE001 – hier zählt nur, dass 3 sicher folgt
        return ["%s: %s (beim Nennen: %s)" % (type(fehler).__name__, fehler, type(zweiter).__name__)]


def schreibe_protokoll(ordner, protokoll):
    protokoll["geaendert"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    daten = (json.dumps(protokoll, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    schreibe_atomar(os.path.join(ordner, "protokoll.json"), daten, EIGENE_RECHTE)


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
    eigener_ordner(UMZUG)
    neu = not os.path.lexists(os.path.join(UMZUG, "sperre"))
    fd = os.open(os.path.join(UMZUG, "sperre"), os.O_RDWR | os.O_CREAT, EIGENE_RECHTE)
    if neu:
        os.fchmod(fd, EIGENE_RECHTE)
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
    ~/.local/bin/{alpe,dms} (Verweise als Verweise), net.local.*.desktop, matugen/ und environment.d/, dazu jede Datei,
    die der Schritt «Einbindungen» umschreiben kann (einbindung_pfade)."""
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
    # Jede Datei, die der Schritt «Einbindungen» umschreiben kann, aus derselben Auswahl wie der Schritt – auch
    # ~/.emacs.el, Units unter systemd/user und matugen-Vorlagen ausserhalb von ~/.config/matugen (Nachtrag zu R4, F1.9b)
    for eintrag in EINBINDUNGEN:
        orte += einbindung_pfade(eintrag)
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


def verweis_ziele(eintraege):
    """Nr. 153 (5): Für jede Konfigurationsdatei (unter ~/.config, ~/.local/state, ~/.cache, ~/.local/share), die ein
    Verweis auf eine Datei ist, (Ziel, Name im Archiv unter VERWEIS_PRAEFIX) – ausser das Ziel liegt in einer Sicherung
    der Schutzliste (am Namen des Ziels und an seinem wirklichen Pfad geprüft) oder fehlt."""
    aus = []
    for p in eintraege:
        if not os.path.islink(p) or not any(p.startswith(b + os.sep) for b in (KONF, STATE, CACHE, DATEN)):
            continue
        ziel = os.path.realpath(p)
        if not os.path.isfile(ziel) or ist_geschuetzt(ziel) or ist_geschuetzt(os.path.join(os.path.dirname(p),
                                                                                         os.readlink(p))):
            continue
        aus.append((ziel, VERWEIS_PRAEFIX + rel(p)))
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
    ziele = verweis_ziele(eintraege)
    temp = "%s.%d.neu" % (ziel, os.getpid())
    uebersprungen = []
    try:
        with open(temp, "wb") as roh:
            os.fchmod(roh.fileno(), EIGENE_RECHTE)              # 0600, unabhängig von der Umask (Nr. 153 (6))
            with tarfile.open(fileobj=roh, mode="w:gz") as tar:
                for i, pfad in enumerate(eintraege):
                    try:
                        tar.add(pfad, arcname=rel(pfad), recursive=False)
                    except FileNotFoundError:
                        uebersprungen.append(rel(pfad))
                    if i % 25 == 24:
                        abbruchstelle("beim Packen des Archivs (%d Einträge)" % (i + 1))
                for quelle, name in ziele:                      # Inhalt der Verweisziele (Nr. 153 (5))
                    try:
                        tar.add(quelle, arcname=name, recursive=False)
                    except FileNotFoundError:
                        uebersprungen.append(name)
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
    return len(eintraege) + len(ziele) - len(uebersprungen), uebersprungen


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
    ordnerzeiten = []                                # F1.5: Zeiten der Ordner aus dem Archiv, gesetzt nach dem Inhalt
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
                ordnerzeiten.append((ziel, m.mtime))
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
    for ziel, mtime in sorted(ordnerzeiten, key=lambda e: e[0].count(os.sep), reverse=True):
        if os.path.isdir(ziel) and not os.path.islink(ziel):
            os.utime(ziel, (mtime, mtime))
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
    zeilen = ["Archiv %s: %d Einträge, etwa %s vor dem Packen; Sicherungen kommen nicht hinein; Rechte 0600" %
              (zeige(archiv), len(eintraege), _mb(groesse))]
    for _quelle, name in verweis_ziele(eintraege):
        zeilen.append("Verweis ~/%s: auch der Inhalt des Ziels kommt ins Archiv (%s)"
                      % (name[len(VERWEIS_PRAEFIX):], name.rstrip("/").split("/")[0] + "/…"))
    return zeilen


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


def os_familie():
    """«fedora», «arch» oder None – nach os-release unter der Wurzel (nur gelesen)."""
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
        return "fedora"
    if "arch" in familie or "cachyos" in familie:          # CachyOS ohne ID_LIKE (bei manchen Installationen)
        return "arch"
    return None


def paket_befehle():
    """Die Befehle zum Installieren je Distribution, nach os-release unter der Wurzel (nur gelesen)."""
    familie = os_familie()
    if familie == "fedora":
        return ["sudo dnf copr enable alpe-shell/alpe", "sudo dnf install alpe-shell"]
    if familie == "arch":
        return ["paru -S alpe-shell"]
    return ["Paket alpe-shell über die Paketverwaltung installieren (Arch: paru -S alpe-shell; Fedora: COPR "
            "alpe-shell/alpe, dann sudo dnf install alpe-shell)"]


class SchrittWartet(Exception):
    """Der Schritt kann erst weiter, wenn etwas von aussen geschehen ist (Status «wartet», fortsetzbar). WORAUF steht im
    Protokoll («Paket» oder «Verweis») und in der Anzeige des Status."""

    def __init__(self, meldung, worauf):
        super().__init__(meldung)
        self.worauf = worauf


def paket_anzeige():
    """0.8 Nr. 162 (6), B-5 (b): die Befehle, wie der Umzug sie anzeigt (Schritt 3, Probe und Halt) – unter Arch mit
    «(oder yay -S alpe-shell)» wie get.sh. paket_befehle() bleibt unverändert (Ausgabe von «--paket», paket_installieren
    in tools/alpe, Vergleich mit get.sh)."""
    return [b + " (oder yay -S alpe-shell)" if b == "paru -S alpe-shell" else b for b in paket_befehle()]


def paket_probe(ctx):
    if paket_da():
        return ["alpe-shell ist installiert (%s)" % ", ".join("/" + p for p in PAKET_DATEIEN)]
    return ["alpe-shell fehlt – der Umzug zeigt den Befehl und hält an (Status «wartet auf Paket»):"] + \
        ["    " + b for b in paket_anzeige()]


def paket_aus(ctx):
    """Installiert nichts (Nr. 152 (11)): zeigt den Befehl und hält an, bis das Paket da ist."""
    if not paket_da():
        raise SchrittWartet("wartet auf Paket – zuerst installieren, dann nochmals «alpe umzug»:\n" +
                            "\n".join("    " + b for b in paket_anzeige()), "Paket")
    return {"paket": True, "dateien": ["/" + p for p in PAKET_DATEIEN]}


def paket_zurueck(ctx):
    """Der Umzug installiert nichts – darum nimmt er auch nichts zurück; alpe-shell bleibt (Plan 7.2 «Rückweg»)."""
    return None


# --- Schritt 4: Dateien (Plan 7.2 Schritt 4, «Sicherheitsnetz»; 0.8 Nr. 69, 100, 149 (4), 151 (7), 152 (8)) ---------

def _exklusiv(quelle, ziel, wo):
    """ZIEL als Kopie von QUELLE anlegen, nur wenn es ZIEL noch nicht gibt: Temp-Datei im Zielordner (mit fsync),
    dann os.link (nie überschreibend), Temp-Datei weg, Ordner fsync. Verweise bleiben Verweise. True = angelegt."""
    nie_in_git_baum(ziel)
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
    """Verweise auf Ordner in ~/.config/dms und ~/.local/state/dms (Quellen): Schritt 4 übergeht sie (er kopiert nur
    Dateien), Schritt 1 und Schritt 4 nennen sie (Nr. 153 (5))."""
    aus = []
    for alt in (os.path.join(KONF, "dms"), os.path.join(STATE, "dms")):
        for wurzel, ordner, _dateien in os.walk(alt):
            ordner[:] = [o for o in ordner if not ist_geschuetzt(os.path.join(wurzel, o))
                         and not (wurzel == os.path.join(KONF, "dms") and o == "plugins")]
            aus += [rel(os.path.join(wurzel, o)) for o in ordner if os.path.islink(os.path.join(wurzel, o))]
    return sorted(aus)


LAYOUT_ALT = ("alpe", "layout.vorher.json")


WP_VOLL = ("nur_alt", "beide")      # WirePlumber: Fälle, in denen der volle Schritt 4 im Ordner schreibt (F1.4)
WP_NUR = ("nur_alt",)               # … und «--nur-dateien» (Nr. 154 (2))


def schreib_verweise(paare, wireplumber=()):
    """Nur lesend: Ordner-Verweise auf den Wegen, auf denen Schritt 4 schreiben würde – die Zielordner der Dateien, der
    Ort der Layout-Sicherung und, wenn Plugins beiseite müssen, ~/.config/alpe/plugins und plugins.beiseite (Nr. 153
    (5)); WIREPLUMBER: die Fälle, in denen der Schritt dazu im Ordner von WirePlumber schreibt (WP_VOLL, WP_NUR). Durch
    sie schreibt der Umzug nicht; der Schritt hält mit «wartet» an."""
    wege = {os.path.dirname(z) for _q, z in paare}
    if os.path.isfile(os.path.join(CACHE, *LAYOUT_ALT)):
        wege.add(os.path.join(STATE, LAYOUT_ALT[0]))
    if plugin_befund()[0]:
        wege |= {os.path.join(KONF, "alpe", "plugins"), os.path.join(KONF, "alpe", "plugins.beiseite")}
    if wireplumber and wireplumber_befund() in wireplumber:
        wege.add(wp_pfade()[0])
    return sorted({v for v in (verweis_auf_weg(w) for w in wege) if v})

# --- Schritt 4, Plugins (F1.3b; Plan 7.2 Schritt 4, 0.8 Nr. 32, 69) -------------------------------------------------

ALPE_DIR = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
VORGABE_EIGENE_PLUGINS = ("alpeMeteoSwiss", "alpeRadar", "alpeSport", "claudeCodeUsage")
# Zeichen, dass ein Plugin noch für 1.0 geschrieben ist (Plan 7.2 Schritt 4, «Meldung»; docs/plugins-anpassen.md, C-b zu
# F1.3b): Dank*-Typen, D*-Typen aus qs.DCommon.Widgets (DButton {, DTextField { …; nicht DBus…), die Module qs.DCommon und
# qs.Modules.DDash, requires_dms, «requires» mit "dms" (auch in der Array-Form neben anderen Einträgen), die Fähigkeit
# dankbar-widget, Aufrufe von dms (als Befehlszeile oder als Liste ["dms", …])
ALTE_PLUGIN_NAMEN = re.compile(r'\bDank[A-Z]\w*|\bD(?!Bus)[A-Z][a-z]\w*\s*\{|qs\.DCommon|qs\.Modules\.DDash|requires_dms'
                               r'|"requires"\s*:\s*\[[^\]]*"dms"|dankbar-widget'
                               r'|\bdms (?:ipc|run|cl|notify|screenshot)\b|\[\s*"dms"\s*,')
# Die Anleitung für fremde Plugins: seit Nr. 154 (3) als Doku im Paket (<PREFIX>/share/doc/alpe-shell/), dazu die
# Adresse auf den Tag der Fassung (C-e zu F1.3b, Nr. 154 (3)); genannt einmal je Lauf, nicht je Plugin
ANLEITUNG_NAME = "plugins-anpassen.md"
ANLEITUNG_ADRESSE = "https://github.com/alpe-shell/alpe/blob/v%s/docs/plugins-anpassen.md"


def alpe_fassung():
    """Die Fassung aus Common/Brand.qml der Oberfläche neben tools/ (Repository: shell/, Paket: share/alpe/shell)."""
    try:
        with open(os.path.join(ALPE_DIR, "shell", "Common", "Brand.qml"), encoding="utf-8") as handle:
            m = re.search(r'property string version:\s*"([^"]+)"', handle.read())
        return m.group(1) if m else ""
    except OSError:
        return ""


def anleitung_pfad():
    """(Pfad, Herkunft) der Anleitung: im Paket <PREFIX>/share/doc/alpe-shell/ (neben <PREFIX>/share/alpe), im
    Repository docs/; fehlt sie, (None, None)."""
    for p, wo in ((os.path.join(os.path.dirname(ALPE_DIR), "doc", "alpe-shell", ANLEITUNG_NAME), "im Paket"),
                  (os.path.join(ALPE_DIR, "docs", ANLEITUNG_NAME), "im Repository")):
        if os.path.isfile(p):
            return p, wo
    return None, None


def anleitung_zeile():
    """Nr. 154 (3): die eine Zeile mit der Anleitung – lokaler Pfad (mit Herkunft; fehlt die Doku, steht das da) und
    Adresse auf den Tag der Fassung."""
    fassung = alpe_fassung()
    adresse = ANLEITUNG_ADRESSE % fassung if fassung else ANLEITUNG_ADRESSE.replace("v%s", "main")
    pfad, wo = anleitung_pfad()
    lokal = "%s (%s)" % (pfad, wo) if pfad else "lokal nicht installiert"
    return "Anleitung zum Anpassen fremder Plugins: %s – im Netz: %s" % (lokal, adresse)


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


def _plugin_id(ordner):
    """Die ID eines Plugin-Ordners aus seinem plugin.json («id»), sonst der Ordnername (C-a zu F1.3b)."""
    try:
        with open(os.path.join(ordner, "plugin.json"), encoding="utf-8") as handle:
            pid = json.load(handle).get("id")
        if isinstance(pid, str) and pid:
            return pid
    except (OSError, ValueError, AttributeError):
        pass
    return os.path.basename(ordner)


def _plugin_ordner(basis):
    """Plugin-Ordner unter BASIS (ohne versteckte wie .repos), auch Verweise auf Ordner, sortiert."""
    try:
        namen = sorted(os.listdir(basis))
    except (FileNotFoundError, NotADirectoryError):
        return []
    return [n for n in namen if not n.startswith(".")
            and (os.path.isdir(os.path.join(basis, n)) or os.path.islink(os.path.join(basis, n)))]


def plugin_befund():
    """Nur lesend: (Ordner eigener Kopien unter ~/.config/alpe/plugins, die beiseite müssen – erkannt an der ID aus
    plugin.json, nicht am Ordnernamen; ihre IDs; Meldungen; Kopien mitgelieferter Plugins unter ~/.config/dms/plugins,
    die liegen bleiben, als [{"id", "ordner"}] für «aufraeumen» in F1.10, Nr. 153 (7))."""
    alt, neu = os.path.join(KONF, "dms", "plugins"), os.path.join(KONF, "alpe", "plugins")
    eigene = eigene_plugin_ids()
    ids_neu = {n: _plugin_id(os.path.join(neu, n)) for n in _plugin_ordner(neu)}
    ids_alt = {n: _plugin_id(os.path.join(alt, n)) for n in _plugin_ordner(alt)}
    beiseite = [n for n in sorted(ids_neu) if ids_neu[n] in eigene]
    liegen = [{"id": ids_alt[n], "ordner": n} for n in sorted(ids_alt) if ids_alt[n] in eigene]
    eingeschaltet = set()
    for p in (os.path.join(KONF, "alpe", "plugin_settings.json"), os.path.join(KONF, "dms", "plugin_settings.json")):
        try:
            with open(p, encoding="utf-8") as handle:
                eingeschaltet |= {k for k, v in json.load(handle).items() if isinstance(v, dict) and v.get("enabled")}
        except (OSError, ValueError, AttributeError):
            pass
    meldungen = []
    fremd_alt, fremd_neu = _fremde_plugin_ordner(alt, neu, ids_alt, ids_neu, eigene)
    # F1.13 e): jede ID höchstens einmal je Liste; zwei Ordner mit derselben ID stehen in derselben Zeile
    for pid in sorted(fremd_alt):
        meldungen.append("%s (%s%s): lädt unter 1.1 nicht ohne Anpassung (Anleitung unten); es bleibt unter "
                         "~/.config/dms/plugins" % (pid, ", ".join("~/.config/dms/plugins/%s" % n for n in fremd_alt[pid]),
                                                    ", eingeschaltet" if pid in eingeschaltet else ""))
    for pid in sorted(fremd_neu):
        meldungen.append("%s (%s): trägt noch alte Namen (Dank*, D*, qs.DCommon, requires dms …) – lädt unter 1.1 nicht "
                         "ohne Anpassung (Anleitung unten)"
                         % (pid, ", ".join("~/.config/alpe/plugins/%s" % n for n in fremd_neu[pid])))
    return beiseite, [ids_neu[n] for n in beiseite], meldungen, liegen


def _fremde_plugin_ordner(alt, neu, ids_alt, ids_neu, eigene):
    """Nur lesend: fremde Plugins, die unter 1.1 nicht ohne Anpassung laden – {ID: [Ordner]} unter ~/.config/dms/plugins
    (ohne Gegenstück unter ~/.config/alpe/plugins) und unter ~/.config/alpe/plugins (mit alten Namen)."""
    fremd_alt, fremd_neu = {}, {}
    for n in sorted(ids_alt):
        pid = ids_alt[n]
        if pid in eigene or not os.path.isdir(os.path.join(alt, n)):
            continue
        if pid not in ids_neu.values() and n not in ids_neu:
            fremd_alt.setdefault(pid, []).append(n)
    for n in sorted(ids_neu):
        p = os.path.join(neu, n)
        if ids_neu[n] not in eigene and os.path.isdir(p) and _plugin_alt(p):
            fremd_neu.setdefault(ids_neu[n], []).append(n)
    return fremd_alt, fremd_neu


def plugin_liste(paare):
    """F1.13 e): Paare (ID, Ordner) als Liste, jede ID einmal – heisst der einzige Ordner wie die ID, nur die ID; sonst
    «ID (Ordner a, b)»."""
    ordner = {}
    for pid, n in paare:
        ordner.setdefault(pid, []).append(n)
    return ", ".join(pid if o == [pid] else "%s (Ordner %s)" % (pid, ", ".join(o)) for pid, o in sorted(ordner.items()))


def fremde_plugins():
    """F1.13 b): IDs der fremden Plugins, die unter 1.1 nicht ohne Anpassung laden (für «Nächste Handgriffe»)."""
    alt, neu = os.path.join(KONF, "dms", "plugins"), os.path.join(KONF, "alpe", "plugins")
    ids_neu = {n: _plugin_id(os.path.join(neu, n)) for n in _plugin_ordner(neu)}
    ids_alt = {n: _plugin_id(os.path.join(alt, n)) for n in _plugin_ordner(alt)}
    fremd_alt, fremd_neu = _fremde_plugin_ordner(alt, neu, ids_alt, ids_neu, eigene_plugin_ids())
    return set(fremd_alt) | set(fremd_neu)


def beiseite_aufbau(name, fortsetzen):
    """Ausnahme der Schutzliste (Plan 7.10; C-c zu F1.3b), der einzige Weg zu einem Aufbau-Ordner unter
    ~/.config/alpe/plugins.beiseite/: legt plugins.beiseite/<NAME> (Form .<Zeit>.<pid>.neu) exklusiv an (os.mkdir, nie
    ein bestehender Ordner). Nur FORTSETZEN (der Name steht als «geplant» im Protokoll, der Ordner ist der eigene eines
    abgebrochenen Laufs) nimmt einen vorhandenen. Gibt den Pfad zurück."""
    if not (name.startswith(".") and name.endswith(".neu") and "/" not in name and name.count(".") >= 3):
        raise ValueError("ungültiger Aufbau-Ordner: %r" % name)
    basis = os.path.join(KONF, "alpe", "plugins.beiseite")
    os.makedirs(basis, exist_ok=True)
    pfad = os.path.join(basis, name)
    if fortsetzen and os.path.isdir(pfad) and not os.path.islink(pfad):
        return pfad
    os.mkdir(pfad)
    return pfad


def plugins_beiseite(ctx, eintrag):
    """Kopien eigener Plugins unter ~/.config/alpe/plugins (sie verdeckten die des Pakets) nach
    ~/.config/alpe/plugins.beiseite/<Zeit>/ legen (Nr. 32): erst geplant ins Protokoll, dann in einem neuen Aufbau-Ordner
    plugins.beiseite/.<Zeit>.<pid>.neu sammeln, dann umbenennen (N3 zu F1.1) – ein bestehender Unterordner wird nie
    benutzt. Fremde Plugins bleiben, wo sie sind; Meldungen für die, die unter 1.1 nicht laden."""
    protokoll, ordner = ctx["protokoll"], ctx["ordner"]
    neu = os.path.join(KONF, "alpe", "plugins")
    basis = os.path.join(KONF, "alpe", "plugins.beiseite")
    plan = eintrag.get("plugins_beiseite")
    aus_protokoll = plan is not None            # nur ein Plan aus dem Protokoll darf einen Aufbau-Ordner fortsetzen (K3)
    if plan is None:
        namen, ids, meldungen, liegen = plugin_befund()
        eintrag["plugin_meldungen"] = meldungen
        # Nr. 153 (7): Kopien mitgelieferter Plugins unter ~/.config/dms/plugins bleiben liegen, ihre IDs fürs Aufräumen
        eintrag["plugins_dms_liegen"] = liegen
        if not namen:
            eintrag["plugins_beiseite"] = {"status": "nichts", "ids": [], "ordner": []}
            schreibe_protokoll(ordner, protokoll)
            return meldungen
        zeit = time.strftime("%Y%m%d-%H%M%S")
        n = 2
        while os.path.lexists(os.path.join(basis, zeit)):
            zeit = "%s-%d" % (time.strftime("%Y%m%d-%H%M%S"), n)
            n += 1
        plan = {"status": "geplant", "ids": ids, "ordner": namen, "zeit": zeit,
                "aufbau": ".%s.%d.neu" % (zeit, os.getpid())}
        eintrag["plugins_beiseite"] = plan
        # Änderungszeit von ~/.config/alpe/plugins vor dem Beiseitelegen (der Rückweg setzt sie zurück, Nr. 153 (9))
        eintrag.setdefault("ordnerzeiten", {}).setdefault(rel(neu), os.stat(neu).st_mtime_ns)
        schreibe_protokoll(ordner, protokoll)
    if plan["status"] == "geplant":
        ziel = os.path.join(basis, plan["zeit"])
        if not os.path.lexists(ziel):
            aufbau = beiseite_aufbau(plan["aufbau"], fortsetzen=aus_protokoll)    # Ausnahme der Schutzliste (7.10)
            for name in plan.get("ordner", plan["ids"]):
                quelle = os.path.join(neu, name)
                if os.path.lexists(quelle) and not os.path.lexists(os.path.join(aufbau, name)):
                    os.rename(quelle, os.path.join(aufbau, name))
                    abbruchstelle("nach dem Beiseitelegen von %s" % name)
            os.rename(aufbau, ziel)
            ordner_sync(basis)
            abbruchstelle("nach dem Umbenennen von plugins.beiseite/%s" % plan["zeit"])
        plan["status"] = "beiseite"
        schreibe_protokoll(ordner, protokoll)
        # F1.13 e): jede ID einmal (zwei Ordner mit derselben ID in einer Zeile)
        gruppen = {}
        for name, pid in zip(plan.get("ordner", plan["ids"]), plan["ids"]):
            gruppen.setdefault(pid, []).append(name)
        for pid in sorted(gruppen):
            print("    Plugin %s: %s nach %s gelegt (es gilt das Plugin des Pakets)"
                  % (pid, ", ".join("Kopie %s" % zeige(os.path.join(KONF, "alpe", "plugins", n)) for n in gruppen[pid]),
                     zeige(ziel)))
    return eintrag.get("plugin_meldungen", [])


def plugins_zurueck(eintrag):
    """Rückweg: die beiseitegelegten Plugins zurück**kopieren** (plugins.beiseite/ bleibt bytegleich); ein nicht fertig
    angelegter Aufbau-Ordner (Abbruch) wird zurückbewegt und entfernt – er war noch keine Sicherung."""
    plan = eintrag.get("plugins_beiseite") or {}
    neu = os.path.join(KONF, "alpe", "plugins")
    basis = os.path.join(KONF, "alpe", "plugins.beiseite")
    namen = plan.get("ordner", plan.get("ids", []))
    if plan.get("status") == "geplant":
        aufbau = os.path.join(basis, plan["aufbau"])
        if os.path.isdir(aufbau) and not os.path.lexists(os.path.join(basis, plan["zeit"])):
            os.makedirs(neu, exist_ok=True)              # ~/.config/alpe/plugins inzwischen entfernt (C-f zu F1.3b)
            for name in os.listdir(aufbau):
                if not os.path.lexists(os.path.join(neu, name)):
                    os.rename(os.path.join(aufbau, name), os.path.join(neu, name))
                else:
                    # K4 des Prüfers zu 0.2: wie der Hinweg mit ID und Ordner
                    ids_aufbau = dict(zip(plan.get("ordner", []), plan.get("ids", [])))
                    print("    Plugin %s (Ordner %s) bleibt in %s: %s gibt es inzwischen"
                          % (ids_aufbau.get(name, name), name, zeige(aufbau), zeige(os.path.join(neu, name))))
            if not os.listdir(aufbau):
                os.rmdir(aufbau)
            plan["status"] = "zurueckgenommen"
            return
        plan["status"] = "beiseite" if os.path.lexists(os.path.join(basis, plan["zeit"])) else plan["status"]
    if plan.get("status") == "beiseite":
        quelle_basis = os.path.join(basis, plan["zeit"])
        os.makedirs(neu, exist_ok=True)                  # ~/.config/alpe/plugins inzwischen entfernt (C-f zu F1.3b)
        # Durchsicht des Maintainers (Nr. 155): wie der Hinweg mit ID und Ordner («Plugin alpeRadar: Kopie …/radar-alt»)
        ids = dict(zip(namen, plan.get("ids", namen)))
        for name in namen:
            quelle, ziel = os.path.join(quelle_basis, name), os.path.join(neu, name)
            if os.path.lexists(ziel):                    # übersprungen und genannt (C-f zu F1.3b)
                print("    Plugin %s: Kopie %s nicht zurückkopiert – %s gibt es inzwischen (bleibt)"
                      % (ids.get(name, name), zeige(quelle), zeige(ziel)))
                continue
            if not os.path.lexists(quelle):
                print("    Plugin %s: Kopie %s nicht zurückkopiert – sie fehlt" % (ids.get(name, name), zeige(quelle)))
                continue
            temp = os.path.join(neu, ".%s.%d.neu" % (name, os.getpid()))
            for alt in os.listdir(neu):                  # eigene Reste eines abgebrochenen Rückwegs
                if alt.startswith(".%s." % name) and _eigene_temp(alt[1:], (name,)):
                    p = os.path.join(neu, alt)
                    shutil.rmtree(p) if os.path.isdir(p) and not os.path.islink(p) else os.remove(p)
            if os.path.islink(quelle):
                os.symlink(os.readlink(quelle), temp)
            else:
                shutil.copytree(quelle, temp, symlinks=True)
                shutil.copystat(quelle, temp)
            abbruchstelle("vor dem Zurückkopieren von %s" % name)
            os.rename(temp, ziel)
            print("    Plugin %s: Kopie %s zurückkopiert nach %s" % (ids.get(name, name), zeige(quelle), zeige(ziel)))
        plan["status"] = "zurueckgenommen"


# --- Schritt 4, WirePlumber (F1.4; Plan 7.2 Schritt 4, 7.7; 0.8 Nr. 73) ---------------------------------------------
# WirePlumber liest jede Datei in wireplumber.conf.d – es liegen darum nie beide Namen dort (ausser 1.0 schreibt den alten
# nach dem Umzug neu, solange es in der laufenden Sitzung noch läuft; dann nennt der Probelauf beide).

WP_ALT, WP_NEU = "51-dms-audio-aliases.conf", "51-alpe-audio-aliases.conf"


def wp_pfade():
    ordner = os.path.join(KONF, "wireplumber", "wireplumber.conf.d")
    return ordner, os.path.join(ordner, WP_ALT), os.path.join(ordner, WP_NEU)


def wireplumber_befund():
    """Nur lesend: «keine», «nur_alt», «nur_neu» oder «beide»."""
    _o, alt, neu = wp_pfade()
    return {(False, False): "keine", (True, False): "nur_alt", (False, True): "nur_neu",
            (True, True): "beide"}[(os.path.lexists(alt), os.path.lexists(neu))]


def _im_archiv(archiv, pfad):
    """Liegt PFAD unverändert im Archiv – eine Datei mit gleichem Inhalt (sha256), ein Verweis mit gleichem Ziel (A3)?"""
    name = rel(pfad)
    try:
        with tarfile.open(archiv, "r:gz") as tar:
            m = tar.getmember(name)
            if os.path.islink(pfad):
                return m.issym() and m.linkname == os.readlink(pfad)
            if not m.isfile() or not os.path.isfile(pfad):
                return False
            with tar.extractfile(m) as handle:
                return hashlib.sha256(handle.read()).hexdigest() == _sha256(pfad)
    except (KeyError, OSError, tarfile.TarError, EOFError):
        return False


def _umbenennen_ohne_ueberschreiben(quelle, ziel):
    """QUELLE nach ZIEL im selben Ordner, nie über eine vorhandene Datei (Hinweis 4 der Prüfung zu F1.4): erst ein
    zweiter Name (os.link, scheitert, wenn ZIEL schon da ist), dann den alten entfernen. Ist ZIEL schon ein zweiter Name
    derselben Datei (Abbruch dazwischen), wird nur der alte entfernt. True = umbenannt, False = ZIEL ist eine andere Datei."""
    try:
        os.link(quelle, ziel, follow_symlinks=False)
    except FileExistsError:
        a, b = os.lstat(quelle), os.lstat(ziel)
        if (a.st_dev, a.st_ino) != (b.st_dev, b.st_ino):
            return False
    abbruchstelle("zwischen Verknüpfen und Entfernen von %s" % os.path.basename(quelle))
    os.remove(quelle)
    ordner_sync(os.path.dirname(ziel))
    return True


def wireplumber_probe():
    fall = wireplumber_befund()
    return {"keine": [], "nur_neu": ["WirePlumber: %s liegt schon unter dem neuen Namen – bleibt" % WP_NEU],
            "nur_alt": ["WirePlumber: %s → %s (umbenannt, Inhalt unverändert; nie beide im Ordner)" % (WP_ALT, WP_NEU)],
            "beide": ["WirePlumber: %s und %s liegen beide da – %s bleibt, die alte geht in die Sicherung (Archiv) "
                      "und wird entfernt" % (WP_ALT, WP_NEU, WP_NEU)]}[fall]


def wireplumber_aus(ctx, eintrag, nur=False):
    """F1.4: 51-dms-audio-aliases.conf → 51-alpe-audio-aliases.conf umbenennen (os.rename im selben Ordner – atomar, nie
    beide). Liegen beide da, bleibt die neue; die alte wird erst entfernt, wenn sie mit gleichem Inhalt im Archiv liegt
    (sonst vorher als *.vor-umzug daneben gesichert). Erst geplant ins Protokoll, dann ausgeführt (fortsetzbar).
    NUR («--nur-dateien», Nr. 154 (2)): nur im Fall «nur alt», vermerkt mit «nur_dateien» im Plan; einen Plan des vollen
    Schritts lässt es stehen. Der volle Schritt sieht nach einem solchen Plan nach, ob 1.0 den alten Namen inzwischen neu
    geschrieben hat (1.0 lief nach einem Neustart wieder) – dann gilt der Fall «beide», damit nie beide liegen."""
    protokoll, ordner = ctx["protokoll"], ctx["ordner"]
    o, alt, neu = wp_pfade()
    plan = eintrag.get("wireplumber")
    if nur:
        if (plan is None and wireplumber_befund() != "nur_alt") or (plan is not None and not plan.get("nur_dateien")):
            return
    elif plan is not None and plan.get("nur_dateien") and plan["status"] == "fertig" and wireplumber_befund() == "beide":
        plan.update({"fall": "beide", "status": "geplant", "nach_nur_dateien": True})
        schreibe_protokoll(ordner, protokoll)
        print("    WirePlumber: %s liegt nach «--nur-dateien» wieder da (von 1.0 neu geschrieben) – Fall «beide»" % WP_ALT)
    if plan is None:
        plan = {"fall": wireplumber_befund(), "status": "geplant"}
        if nur:
            plan["nur_dateien"] = True                # Nr. 154 (2): vermerkt; der Rückweg benennt zurück
        eintrag["wireplumber"] = plan
        schreibe_protokoll(ordner, protokoll)
    if plan["status"] != "geplant":
        return
    if plan["fall"] == "nur_alt" and os.path.lexists(alt):
        if _umbenennen_ohne_ueberschreiben(alt, neu):
            abbruchstelle("nach dem Umbenennen von %s" % WP_ALT)
            print("    WirePlumber: %s → %s" % (WP_ALT, WP_NEU))
        else:
            # die neue entstand inzwischen (1.1 schrieb sie): jetzt der Fall «beide», nichts überschrieben
            plan["fall"] = "beide"
            schreibe_protokoll(ordner, protokoll)
    elif plan["fall"] == "nur_alt":
        print("    WirePlumber: %s → %s" % (WP_ALT, WP_NEU))
    if plan["fall"] == "beide":
        if os.path.lexists(alt):
            if "sicherung" not in plan:
                if _im_archiv(os.path.join(ordner, "sicherung.tar.gz"), alt):
                    plan["sicherung"] = "archiv"
                else:
                    ziel = alt + ".vor-umzug"
                    if not sicherung_anlegen(alt, ziel) and not (os.path.isfile(ziel) and _sha256(ziel) == _sha256(alt)):
                        raise SchrittFehler("WirePlumber: %s weicht vom Archiv ab und %s gibt es schon mit anderem Inhalt –"
                                            " nichts entfernt" % (zeige(alt), zeige(ziel)))
                    plan["sicherung"] = rel(ziel)
                schreibe_protokoll(ordner, protokoll)
            os.remove(alt)
            ordner_sync(o)
            abbruchstelle("nach dem Entfernen von %s" % WP_ALT)
        print("    WirePlumber: %s bleibt, %s entfernt (gesichert: %s)" % (WP_NEU, WP_ALT, plan.get("sicherung")))
    plan["status"] = "fertig"
    schreibe_protokoll(ordner, protokoll)


def wireplumber_zurueck(ctx, eintrag):
    """Rückweg (Plan 7.7): den neuen Namen im aktuellen Stand der Datei zurück auf den alten (Gerätenamen nach dem Umzug
    bleiben), nie beide. Hat der Umzug die alte neben einer schon vorhandenen neuen entfernt, kommt die alte aus der
    Sicherung zurück und die neue geht weg – vorher als 51-alpe-audio-aliases.conf.vor-umzug gesichert (bleibt, 7.7)."""
    plan = eintrag.get("wireplumber") or {}
    o, alt, neu = wp_pfade()
    if plan.get("fall") in ("nur_alt", "keine"):
        # A2: auch im Fall «keine» – eine nach dem Umzug von 1.1 angelegte neue Datei kommt unter den alten Namen (7.7)
        if os.path.lexists(neu):
            if _umbenennen_ohne_ueberschreiben(neu, alt):
                abbruchstelle("nach dem Zurückbenennen von %s" % WP_NEU)
                print("    WirePlumber: %s → %s (aktueller Stand)" % (WP_NEU, WP_ALT))
            else:
                print("    WirePlumber: %s und %s liegen beide da (1.0 schrieb nach dem Umzug neu) – nichts umbenannt; "
                      "eine davon von Hand entfernen" % (WP_ALT, WP_NEU))
    elif plan.get("fall") == "beide" and plan.get("sicherung"):
        if not os.path.lexists(alt):
            if plan["sicherung"] == "archiv":
                aus_archiv(os.path.join(ctx["ordner"], "sicherung.tar.gz"), [rel(alt)])
            else:
                _exklusiv(os.path.join(HOME, plan["sicherung"]), alt, WP_ALT)
            print("    WirePlumber: %s aus der Sicherung zurück" % WP_ALT)
        if os.path.lexists(neu) and os.path.lexists(alt):
            ziel = neu + ".vor-umzug"
            if sicherung_anlegen(neu, ziel) or (os.path.isfile(ziel) and _sha256(ziel) == _sha256(neu)):
                os.remove(neu)
                ordner_sync(o)
                abbruchstelle("nach dem Entfernen von %s" % WP_NEU)
                print("    WirePlumber: %s entfernt (gesichert als %s)" % (WP_NEU, zeige(ziel)))
            else:
                print("    WirePlumber: %s bleibt – %s gibt es schon mit anderem Inhalt; eine der Dateien von Hand "
                      "entfernen" % (WP_NEU, zeige(ziel)))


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
        zeilen.append("Sicherung des Sperr-Layouts einmal nach %s kopiert (der alte Ort bleibt)"
                      % zeige(os.path.join(STATE, *LAYOUT_ALT)))
    for v in ordner_verweise():
        zeilen.append("Verweis auf einen Ordner, wird nicht kopiert (nur genannt): ~/%s" % v)
    for v in schreib_verweise(paare, WP_VOLL):
        zeilen.append("hält an (Status «wartet»): " + verweis_meldung(v))
    namen, ids, meldungen, liegen = plugin_befund()
    if namen:
        zeilen.append("Plugins: eigene Kopien unter ~/.config/alpe/plugins kommen nach plugins.beiseite/<Zeit>/: %s"
                      % plugin_liste(zip(ids, namen)))
    if liegen:
        zeilen.append("Plugins: Kopien mitgelieferter Plugins unter ~/.config/dms/plugins bleiben liegen (IDs im "
                      "Protokoll, für «alpe umzug aufraeumen»): %s" % plugin_liste((e["id"], e["ordner"]) for e in liegen))
    zeilen.append("Plugins: fremde bleiben, wo sie sind; mitgelieferte kommen aus dem Paket")
    zeilen += ["Plugin " + m for m in meldungen]
    if meldungen:
        zeilen.append(anleitung_zeile())          # Nr. 154 (3): einmal je Lauf
    vorschau = {}
    if ctx.get("ordner_vorschau"):
        try:
            vorschau = lies_protokoll(ctx["ordner_vorschau"]).get("schritte", {}).get("dateien", {}).get("wireplumber") or {}
        except (OSError, ValueError):
            pass
    if vorschau.get("status") != "fertig" or (vorschau.get("nur_dateien") and wireplumber_befund() == "beide"):
        zeilen += wireplumber_probe()
    elif vorschau.get("nur_dateien"):
        zeilen.append("WirePlumber: schon mit «--nur-dateien» umbenannt")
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
    verweise = schreib_verweise(paare, WP_NUR if nur else WP_VOLL)
    if verweise:                                  # nie durch einen Ordner-Verweis schreiben (Nr. 153 (5))
        raise SchrittWartet("wartet – " + "\n    ".join(verweis_meldung(v) for v in verweise), "Verweis")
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
    if meldungen and nur:
        # Nr. 154 (3): einmal je Lauf, nicht je Plugin – im vollen Umzug steht sie in «Nächste Handgriffe» (F1.13 b), hier
        # nur bei «--nur-dateien», das keine Handgriffe hat
        print("    " + anleitung_zeile())
    elif meldungen:
        ANLEITUNG_OFFEN["offen"] = True       # CE1 zu F1.13a: endet der Lauf ohne Handgriffe, kommt sie am Ende
    # F1.4; seit Nr. 154 (2) auch «--nur-dateien», dort nur im Fall «nur alt» (erweitert Nr. 152 (8))
    wireplumber_aus(ctx, eintrag, nur)
    # Nr. 153 (9): Änderungszeiten der vermerkten Ordner innerhalb der Bäume …/alpe am Ende von Schritt 4 – der Rückweg
    # setzt einen Ordner nur zurück, wenn seine Zeit seither unverändert ist
    nachher = eintrag.setdefault("ordnerzeiten_nachher", {})
    for o in eintrag.get("ordnerzeiten", {}):
        p = os.path.join(HOME, o)
        if alpe_baum(o) and os.path.isdir(p) and not os.path.islink(p):
            nachher[o] = os.stat(p).st_mtime_ns
    schreibe_protokoll(ordner, protokoll)
    return {"angelegt": len([e for e in liste if e["status"] == "neu"]), "kollisionen": len(kollisionen),
            "ordner_verweise": eintrag.get("ordner_verweise", []),
            "plugins_beiseite": (eintrag.get("plugins_beiseite") or {}).get("ids", []), "plugin_meldungen": meldungen}


def alpe_baum(o):
    """Liegt der Ordner O (relativ zu HOME) in einem der Bäume …/alpe (~/.config/alpe, ~/.local/state/alpe,
    ~/.cache/alpe samt allem darunter)? Nur dort setzt der Rückweg Ordnerzeiten zurück (Nr. 153 (9))."""
    for basis in (KONF, STATE, CACHE, DATEN):
        b = rel(os.path.join(basis, "alpe"))
        if not os.path.isabs(b) and (o == b or o.startswith(b + "/")):
            return True
    return False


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
    # Nr. 153 (9): welche Ordnerzeiten zurückgesetzt werden, steht vor dem ersten Entfernen fest – nur in den Bäumen
    # …/alpe und nur, wenn die Zeit seit dem Ende von Schritt 4 unverändert ist (endete Schritt 4 nie, etwa nach einem
    # Abbruch, gibt es nichts seither Geändertes: dann wird zurückgesetzt)
    # Die Auswahl steht beim ersten Versuch des Rückwegs im Protokoll, bevor etwas geändert wird – ein fortgesetzter
    # Rückweg nach einem Abbruch nimmt dieselbe (sonst hielte er die eigenen Änderungen für «seither geändert»)
    zuruecksetzen = eintrag.get("ordnerzeiten_zurueck")
    if zuruecksetzen is None:
        nachher = eintrag.get("ordnerzeiten_nachher")
        zuruecksetzen = {}
        for o, ns in eintrag.get("ordnerzeiten", {}).items():
            p = os.path.join(HOME, o)
            if not alpe_baum(o) or not os.path.isdir(p) or os.path.islink(p) or ist_geschuetzt(p):
                continue
            if nachher is None or nachher.get(o) == os.stat(p).st_mtime_ns:
                zuruecksetzen[o] = ns
            else:
                print("    Ordnerzeit bleibt (seit dem Umzug geändert): %s" % zeige(p))
        eintrag["ordnerzeiten_zurueck"] = zuruecksetzen
        if "ordner" in ctx:
            schreibe_protokoll(ctx["ordner"], ctx["protokoll"])
    wireplumber_zurueck(ctx, eintrag)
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
    for o, ns in zuruecksetzen.items():
        p = os.path.join(HOME, o)
        if os.path.isdir(p) and not os.path.islink(p) and not ist_geschuetzt(p):
            os.utime(p, ns=(os.stat(p).st_atime_ns, ns))
    return None


# --- Schritt 5: Sperrbildschirm (KDE), Standbild (beide Systeme) – F1.5; Plan 7.2 Schritt 5, 0.8 Nr. 106, 152 (9), (13)

SHELLS = os.path.join(DATEN, "plasma", "shells")
SPERR_KOPIE = os.path.join(SHELLS, "org.alpe.desktop")
SPERR_MARKE = "alpe-sperrpaket"
VIDEOS = (".mp4", ".webm", ".mkv", ".mov")


def kde_wert(datei, gruppe, schluessel):
    """Nur lesend: Wert von SCHLUESSEL in der Gruppe GRUPPE (etwa «[Greeter][LnF][General]») einer KDE-Konfiguration
    unter ~/.config; None, wenn es ihn nicht gibt."""
    aktuell = None
    for zeile in _lies(os.path.join(KONF, datei)).splitlines():
        z = zeile.strip()
        if z.startswith("["):
            aktuell = z
        elif aktuell == gruppe and "=" in z and z.split("=", 1)[0].strip() == schluessel:
            return z.split("=", 1)[1].strip()
    return None


def _sperr_kopie_art():
    """«ohne_marke» (Kopie aus 1.0, verdeckt das Paket), «mit_marke» (von make sperrpaket, bleibt) oder None."""
    if not os.path.lexists(SPERR_KOPIE):
        return None
    if os.path.isdir(SPERR_KOPIE) and not os.path.islink(SPERR_KOPIE) and os.path.isfile(
            os.path.join(SPERR_KOPIE, SPERR_MARKE)):
        return "mit_marke"
    return "ohne_marke"


def _kopie_eintraege():
    """Alle Pfade der Nutzerkopie (der Ordner selbst, darunter alles), wie Schritt 2 sie ins Archiv legt."""
    if os.path.islink(SPERR_KOPIE) or not os.path.isdir(SPERR_KOPIE):
        return [SPERR_KOPIE]
    aus = [SPERR_KOPIE]
    for wurzel, ordner, dateien in os.walk(SPERR_KOPIE):
        ordner.sort()
        aus += [os.path.join(wurzel, n) for n in ordner + sorted(dateien)]
    return aus


def _kopie_im_archiv(archiv):
    """Liegt die ganze Nutzerkopie unverändert im Archiv (jede Datei mit gleichem Inhalt, jeder Verweis mit gleichem Ziel,
    jeder Ordner)? Erst dann wird sie entfernt (Nr. 152 (9): «ins Archiv, dann entfernen»)."""
    try:
        with tarfile.open(archiv, "r:gz") as tar:
            namen = {m.name: m for m in tar.getmembers()}
    except (OSError, tarfile.TarError, EOFError):
        return False
    for p in _kopie_eintraege():
        m = namen.get(rel(p))
        if m is None:
            return False
        if os.path.isdir(p) and not os.path.islink(p):
            if not m.isdir():
                return False
        elif not _im_archiv(archiv, p):
            return False
    return True


def standbild_paare():
    """Nr. 106 (iii), (iv), Nr. 152 (13): Videos des Designs im Ordner des eingespielten Designs
    (<XDG_DATA_HOME>/alpe/design/) ohne ihr Standbild – (Bild aus dem Paket, Ziel neben dem Video). Ein Video zählt nur,
    wenn das Paket dasselbe Video (gleicher Name, gleicher Inhalt) samt Standbild liefert; eigene Videos nie."""
    paket = {}
    for wurzel, _o, dateien in os.walk(os.path.join(ALPE_DIR, "design")):
        for d in dateien:
            stamm, endung = os.path.splitext(d)
            if endung.lower() in VIDEOS and os.path.isfile(os.path.join(wurzel, stamm + ".jpg")):
                paket.setdefault(d, (os.path.join(wurzel, d), os.path.join(wurzel, stamm + ".jpg")))
    paare = []
    for wurzel, ordner, dateien in os.walk(os.path.join(DATEN, "alpe", "design")):
        ordner[:] = sorted(o for o in ordner if not ist_geschuetzt(os.path.join(wurzel, o)))
        for d in sorted(dateien):
            if d not in paket:
                continue
            video, ziel = os.path.join(wurzel, d), os.path.join(wurzel, os.path.splitext(d)[0] + ".jpg")
            if os.path.lexists(ziel) or os.path.islink(video) or not os.path.isfile(video):
                continue
            p_video, p_bild = paket[d]
            if os.path.getsize(video) == os.path.getsize(p_video) and _sha256(video) == _sha256(p_video):
                paare.append((p_bild, ziel))
    return paare


def _system(ctx):
    pruefen = (ctx.get("protokoll") or {}).get("schritte", {}).get("pruefen", {}).get("daten") or {}
    return pruefen.get("system") or (ctx.get("befund") or {}).get("system") or ""


def sperre_probe(ctx):
    zeilen = []
    if _system(ctx) == "kde":
        art = _sperr_kopie_art()
        if art == "ohne_marke":
            zeilen.append("Nutzerkopie %s ohne Marke (aus 1.0, verdeckt das Paket): kommt ins Archiv (Schritt 2) und wird "
                          "danach entfernt" % zeige(SPERR_KOPIE))
        elif art == "mit_marke":
            zeilen.append("Nutzerkopie %s mit Marke %s: bleibt" % (zeige(SPERR_KOPIE), SPERR_MARKE))
        zeilen.insert(0, "zuerst Probe des Sperrpakets aus dem Paket («lockscreen.sh use alpe» ohne Schreiben; unsichtbar, "
                         "bricht der Greeter ohne QML-Fehler ab, 5 s sichtbar wiederholt; scheitert sie, hält Schritt 5 "
                         "an, bevor etwas geändert ist)")
        zeilen.append("dann «lockscreen.sh install» mit dem Paket (ShellPackage nur bei Erfolg); ShellPackage jetzt: "
                      "%s" % (kde_wert("plasmashellrc", "[Shell]", "ShellPackage") or "<Vorgabe>"))
        v = verweis_auf_weg(SHELLS)
        if v and art == "ohne_marke":
            zeilen.append("hält an (Status «wartet»): " + verweis_meldung(v))
    else:
        zeilen.append("kein KDE – Sperrpaket entfällt")
    for quelle, ziel in standbild_paare():
        zeilen.append("Standbild aus dem Paket neben das Video des Designs: %s" % zeige(ziel))
    return zeilen


def sperre_aus(ctx):
    """F1.5 (Plan 7.2 Schritt 5): unter KDE eine Nutzerkopie des Sperrpakets ohne Marke erst entfernen, wenn sie
    vollständig im Archiv liegt (über einen Namen .org.alpe.desktop.<pid>.weg im selben Ordner, dann löschen); dann
    «lockscreen.sh install» mit dem Paket (es prüft und setzt ShellPackage nur bei Erfolg); ShellPackage und Stil von vorher
    ins Protokoll. Auf beiden Systemen das Standbild aus dem Paket neben das Video des eingespielten Designs, nur wo es fehlt
    (Nr. 106); «alpe design apply» wird nie aufgerufen. Erst geplant ins Protokoll, dann ausgeführt (fortsetzbar)."""
    protokoll, ordner = ctx["protokoll"], ctx["ordner"]
    eintrag = protokoll["schritte"].setdefault("sperre", {})
    plan = eintrag.get("plan")
    if plan is None:
        system = _system(ctx)
        plan = {"system": system, "kopie": _sperr_kopie_art() if system == "kde" else None,
                "shellpackage_vorher": kde_wert("plasmashellrc", "[Shell]", "ShellPackage"),
                "stil_vorher": kde_wert("kscreenlockerrc", "[Greeter][LnF][General]", "Style"),
                "standbilder": [{"quelle": q, "ziel": rel(z), "sha256": _sha256(q), "status": "geplant"}
                                for q, z in standbild_paare()],
                "kopie_status": "geplant", "lockscreen": None}
        wege = [os.path.dirname(os.path.join(HOME, s["ziel"])) for s in plan["standbilder"]]
        if plan["kopie"] == "ohne_marke":
            wege.append(SHELLS)
        verweise = sorted({v for v in (verweis_auf_weg(w) for w in wege) if v})
        if verweise:                               # nie durch einen Ordner-Verweis schreiben (Nr. 153 (5))
            raise SchrittWartet("wartet – " + "\n    ".join(verweis_meldung(v) for v in verweise), "Verweis")
        eintrag["plan"] = plan
        schreibe_protokoll(ordner, protokoll)
    if (plan["kopie"] == "ohne_marke" and plan["kopie_status"] == "geplant" and os.path.lexists(SPERR_KOPIE)
            and not _kopie_im_archiv(os.path.join(ordner, "sicherung.tar.gz"))):
        # C1 zu F1.5: die lesende Prüfung zuerst – vor der Probe und vor jeder Änderung
        raise SchrittFehler("Nutzerkopie %s liegt nicht vollständig und unverändert im Archiv – nicht entfernt "
                            "(wohl nach dem Sichern geändert). Ausweg: die Kopie selbst beiseitelegen (etwa nach "
                            "~/org.alpe.desktop.alt verschieben), dann nochmals «alpe umzug»" % zeige(SPERR_KOPIE))
    if plan["system"] == "kde" and not plan.get("probe"):
        # Nachbesserung 1 zu F1.5 (Plan 7.2 Schritt 5: «Probe mit dem Systempaket, ShellPackage nur bei Erfolg»): die Probe
        # läuft vor jeder Änderung und immer, auch wenn ShellPackage schon org.alpe.desktop ist (so bei jedem Nutzer von
        # 1.0). Mit einem leeren XDG_DATA_HOME findet sie das Sperrpaket des Pakets, nicht die Nutzerkopie, die es verdeckt.
        # Scheitert sie, hält Schritt 5 an, bevor die Kopie entfernt ist (nichts geändert ausser dem Protokoll der Probe).
        # Auch das Protokoll der Probe (lockscreen.sh: <XDG_CACHE_HOME>/alpe/lock-probe.log) entsteht im Temp-Ordner – der
        # Umzug hinterlässt keine Spur in ~/.cache/alpe; der Schluss kommt ins Protokoll des Umzugs
        leer = tempfile.mkdtemp(prefix="alpe-umzug-probe-")
        try:
            # C1 zu F1.5: kwriteconfig6 ist während der Probe ohne Wirkung (das Builtin «true» der Shell) – «use alpe»
            # setzte bei Erfolg sonst ShellPackage; das tut erst «lockscreen.sh install» nach dem Entfernen der Kopie
            aus = _lockscreen(["use", "alpe"], {"XDG_DATA_HOME": os.path.join(leer, "daten"),
                                                "XDG_CACHE_HOME": os.path.join(leer, "cache"),
                                                "ALPE_KWRITECONFIG": "true"})
            probe_log = _lies(os.path.join(leer, "cache", "alpe", "lock-probe.log")).splitlines()[-20:]
        finally:
            shutil.rmtree(leer, ignore_errors=True)
        _lockscreen_ausgabe("Probe «lockscreen.sh use alpe»", aus)
        plan["probe_log"] = probe_log
        if aus.returncode != 0:
            schreibe_protokoll(ordner, protokoll)
            raise SchrittFehler("Probe des Sperrpakets aus dem Paket nicht bestanden – nichts entfernt, ShellPackage "
                                "bleibt (Meldungen der Probe im Protokoll). Ausweg: das Paket alpe-shell prüfen "
                                "(Sperrbildschirm ansehen: «bash %s show»), dann nochmals «alpe umzug»"
                                % os.path.join(ALPE_DIR, "tools", "lockscreen.sh"))
        plan["probe"] = "bestanden"
        schreibe_protokoll(ordner, protokoll)
    if plan["kopie"] == "ohne_marke" and plan["kopie_status"] == "geplant":
        weg = os.path.join(SHELLS, ".org.alpe.desktop.%d.weg" % os.getpid())
        reste = [n for n in os.listdir(SHELLS) if n.startswith(".org.alpe.desktop.") and n.endswith(".weg")] \
            if os.path.isdir(SHELLS) else []
        if os.path.lexists(SPERR_KOPIE):
            if not _kopie_im_archiv(os.path.join(ordner, "sicherung.tar.gz")):
                raise SchrittFehler("Nutzerkopie %s liegt nicht vollständig und unverändert im Archiv – nicht entfernt "
                                    "(wohl nach dem Sichern geändert). Ausweg: die Kopie selbst beiseitelegen (etwa nach "
                                    "~/org.alpe.desktop.alt verschieben), dann nochmals «alpe umzug»" % zeige(SPERR_KOPIE))
            os.rename(SPERR_KOPIE, weg)
            ordner_sync(SHELLS)
            abbruchstelle("nach dem Beiseitelegen der Nutzerkopie")
            reste.append(os.path.basename(weg))
        for n in reste:                            # eigener Name eines Laufs (auch eines abgebrochenen), nie fremdes
            p = os.path.join(SHELLS, n)
            shutil.rmtree(p) if os.path.isdir(p) and not os.path.islink(p) else os.remove(p)
        plan["kopie_status"] = "entfernt"
        schreibe_protokoll(ordner, protokoll)
        print("    Nutzerkopie %s ohne Marke entfernt (liegt im Archiv)" % zeige(SPERR_KOPIE))
    elif plan["kopie"] == "mit_marke":
        print("    Nutzerkopie %s mit Marke bleibt" % zeige(SPERR_KOPIE))
    if plan["system"] == "kde" and (plan["lockscreen"] is None or plan["lockscreen"].get("status") == "begonnen"):
        # der Beginn steht vorher im Protokoll: auch ein gescheitertes oder abgebrochenes install nimmt der Rückweg zurück
        plan["lockscreen"] = {"status": "begonnen"}
        schreibe_protokoll(ordner, protokoll)
        aus = _lockscreen(["install"])
        _lockscreen_ausgabe("«lockscreen.sh install»", aus)
        if aus.returncode != 0:
            raise SchrittFehler("lockscreen.sh install endete mit %d – Sperrbildschirm nicht eingerichtet"
                                % aus.returncode)
        plan["lockscreen"] = {"status": "fertig", "rc": aus.returncode, "ausgabe": aus.stdout.splitlines()[-12:]}
        schreibe_protokoll(ordner, protokoll)
    for s in plan["standbilder"]:
        if s["status"] != "geplant":
            continue
        ziel = os.path.join(HOME, s["ziel"])
        # Zeit des Ordners vor dem Kopieren (Nr. 153 (9): der Rückweg setzt sie zurück, wenn sie seither gleich blieb)
        s.setdefault("ordner_vorher", os.stat(os.path.dirname(ziel)).st_mtime_ns)
        schreibe_protokoll(ordner, protokoll)
        if not kopiere_exklusiv(s["quelle"], ziel) and not (os.path.isfile(ziel) and _sha256(ziel) == s["sha256"]):
            raise SchrittFehler("Standbild %s entstand zwischen Planen und Kopieren – nicht überschrieben" % zeige(ziel))
        s["status"] = "neu"
        s["ordner_nachher"] = os.stat(os.path.dirname(ziel)).st_mtime_ns
        schreibe_protokoll(ordner, protokoll)
        print("    Standbild aus dem Paket: %s" % zeige(ziel))
    return {"kopie": plan["kopie"], "standbilder": len(plan["standbilder"]),
            "shellpackage_vorher": plan["shellpackage_vorher"]}


def _lockscreen_ausgabe(was, aus):
    """F1.13 e): die Ausgabe von lockscreen.sh eingerückt unter einer eigenen Zeile."""
    zeilen = [z.strip() for z in aus.stdout.splitlines() if z.strip()]
    if zeilen:
        print("    Ausgabe von %s (Rückgabewert %d):" % (was, aus.returncode))
        for z in zeilen:
            print("        " + z)


def _lockscreen(argumente, umgebung=None):
    """tools/lockscreen.sh aus dem eigenen Baum (im Paket <PREFIX>/share/alpe/tools), ohne Terminal, mit Zeitgrenze.
    Zeitüberschreitung und Startfehler halten den Schritt an (SchrittFehler), statt abzustürzen."""
    env = dict(os.environ)
    env.update(umgebung or {})
    try:
        return subprocess.run(["bash", os.path.join(ALPE_DIR, "tools", "lockscreen.sh")] + argumente,
                              stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=120, env=env)
    except (subprocess.TimeoutExpired, OSError) as fehler:
        raise SchrittFehler("lockscreen.sh %s nicht durchgelaufen (%s)" % (" ".join(argumente), fehler))


def _kde_setzen(datei, gruppen, schluessel, wert):
    """Über kwriteconfig6 (ALPE_KWRITECONFIG) einen Wert setzen oder (WERT None) löschen. True bei Erfolg."""
    befehl = [os.environ.get("ALPE_KWRITECONFIG", "kwriteconfig6"), "--file", datei]
    for g in gruppen:
        befehl += ["--group", g]
    befehl += ["--key", schluessel] + (["--delete"] if wert is None else [wert])
    try:
        # stdout nach DEVNULL (F1.13 a): eine Ausgabe ginge an der gesammelten Ausgabe des Schritts vorbei; Fehler auf stderr
        return subprocess.run(befehl, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, timeout=30,
                              check=False).returncode == 0
    except (subprocess.TimeoutExpired, OSError):
        return False


def _shell_paket_da(name):
    """Nur lesend: findet Plasma das Shell-Paket NAME (~/.local/share, dann XDG_DATA_DIRS)? Wie shell_dir in
    tools/lockscreen.sh."""
    basen = [DATEN] + [d for d in os.environ.get("XDG_DATA_DIRS", "/usr/local/share:/usr/share").split(":") if d]
    return any(os.path.isdir(os.path.join(b, "plasma", "shells", name)) for b in basen)


def sperre_zurueck(ctx):
    """Rückweg (7.10 F1.5): vom Umzug kopierte Standbilder weg (nur unverändert), ShellPackage und Stil wie vorher (nur,
    wenn sie heute anders sind), die Nutzerkopie aus dem Archiv zurück (samt Zeiten der Ordner)."""
    eintrag = ctx["protokoll"]["schritte"].get("sperre", {})
    plan = eintrag.get("plan") or {}
    for s in reversed(plan.get("standbilder", [])):
        z = os.path.join(HOME, s["ziel"])
        o = os.path.dirname(z)
        if s["status"] in ("neu", "geplant") and os.path.isfile(z) and not os.path.islink(z) and _sha256(z) == s["sha256"]:
            # Nr. 153 (9): die Ordnerzeit zurück, wenn sie seit dem Kopieren gleich blieb (Entscheid vor dem Entfernen)
            zeit_zurueck = s.get("ordner_vorher") is not None and os.stat(o).st_mtime_ns in (
                s.get("ordner_nachher"), s.get("ordner_vorher"))
            os.remove(z)
            if zeit_zurueck and alpe_baum(rel(o)):
                os.utime(o, ns=(os.stat(o).st_atime_ns, s["ordner_vorher"]))
            abbruchstelle("nach dem Entfernen des Standbilds %s" % os.path.basename(z))
        s["status"] = "zurueckgenommen"
    if plan.get("system") == "kde" and (plan.get("lockscreen") is not None or plan.get("probe")):
        vorher = plan.get("shellpackage_vorher")
        if kde_wert("plasmashellrc", "[Shell]", "ShellPackage") != vorher:
            # nie einen Wert schreiben, der ins Leere zeigt (Prüfer zu F1.5, Befund 3; Frage B2 geparkt): ein von
            # «lockscreen.sh install» nach alte-shells verschobenes Paket wird nur genannt
            if vorher not in (None, "org.alpe.desktop") and not _shell_paket_da(vorher):
                print("    ShellPackage nicht zurückgesetzt: das Paket «%s» gibt es nicht mehr (verschoben nach %s?)"
                      % (vorher, zeige(os.path.join(DATEN, "alpe", "alte-shells"))))
            elif _kde_setzen("plasmashellrc", ["Shell"], "ShellPackage", vorher):
                print("    ShellPackage wie vorher: %s" % (vorher or "<Vorgabe>"))
            else:
                print("    ShellPackage NICHT zurückgesetzt (kwriteconfig6 scheiterte) – von Hand: %s"
                      % (vorher or "<Vorgabe>"))
        if kde_wert("kscreenlockerrc", "[Greeter][LnF][General]", "Style") != plan.get("stil_vorher"):
            if _kde_setzen("kscreenlockerrc", ["Greeter", "LnF", "General"], "Style", plan.get("stil_vorher")):
                print("    Stil des Sperrbildschirms wie vorher: %s" % (plan.get("stil_vorher") or "<Vorgabe>"))
            else:
                print("    Stil NICHT zurückgesetzt (kwriteconfig6 scheiterte) – von Hand: %s"
                      % (plan.get("stil_vorher") or "<Vorgabe>"))
    if plan.get("kopie") == "ohne_marke" and plan.get("kopie_status") in ("entfernt", "geplant"):
        # eigene Reste eines Abbruchs (womöglich halb gelöscht) gehen weg; zurück kommt die Kopie immer aus dem Archiv,
        # das vor dem Entfernen als vollständig geprüft wurde
        reste = [n for n in os.listdir(SHELLS) if n.startswith(".org.alpe.desktop.") and n.endswith(".weg")] \
            if os.path.isdir(SHELLS) else []
        for n in reste:
            p = os.path.join(SHELLS, n)
            shutil.rmtree(p) if os.path.isdir(p) and not os.path.islink(p) else os.remove(p)
        if not os.path.lexists(SPERR_KOPIE) or plan.get("kopie_zurueck") == "begonnen":
            # der Beginn steht vorher im Protokoll – ein abgebrochenes Zurückspielen setzt der nächste Rückweg fort
            plan["kopie_zurueck"] = "begonnen"
            schreibe_protokoll(ctx["ordner"], ctx["protokoll"])
            archiv = os.path.join(ctx["ordner"], "sicherung.tar.gz")
            with tarfile.open(archiv, "r:gz") as tar:
                praefix = rel(SPERR_KOPIE)
                namen = [m.name for m in tar.getmembers() if m.name == praefix or m.name.startswith(praefix + "/")]
            aus_archiv(archiv, namen)
            print("    Nutzerkopie %s aus dem Archiv zurück" % zeige(SPERR_KOPIE))
        else:
            print("    Nutzerkopie %s liegt inzwischen wieder da – bleibt, wie sie ist" % zeige(SPERR_KOPIE))
        plan["kopie_zurueck"] = "fertig"
        plan["kopie_status"] = "zurueckgenommen"


# --- Befehle und IPC-Ziele umschreiben (Tabelle Plan 7.4 Schritt 6, gemeinsam für F1.6 und F1.8; 0.8 Nr. 44) -----------

# «dms» gilt nur als Befehl (nicht nach Buchstabe, «/», «.» oder «-»), nie als Teil eines Pfads oder Namens
SEITEN_IDS = {"dankbar_settings": "bar_settings", "dankbar_appearance": "bar_appearance", "dankbar_dot": "bar_dot",
              "dankbar_widgets": "bar_widgets", "dankbar": "bar", "dank_dash": "dash", "dank_island": "island",
              "dankdot": "dot"}


def befehl_neu(zeile):
    """Eine Zeile nach der Tabelle 7.4 umschreiben: (neue Zeile, Hinweise). Unveränderte Zeilen kommen gleich zurück."""
    hinweise = []
    neu = zeile
    if "dms://" in neu:
        # Tabelle 7.4: entfällt (0.8 Nr. 14) – die ganze Zeile bleibt, auch ein «dms open» darin (Prüfer zu F1.6a, Befund 3)
        return zeile, ["«dms://…» entfällt (0.8 Nr. 14) – Zeile bleibt: %s" % zeile.strip()]
    # der Befehl «dms», auch mit Pfad (/usr/bin/dms, ~/.local/bin/dms, $HOME/…/dms; Befund 5), nie als Teil eines Namens
    b = r'(?<![\w.\-/~$])(?:(?:~|\$HOME)?/(?:[\w.\-]+/)*)?dms'
    neu = re.sub(b + r'\s+(run|restart)\b', lambda m: "alpe " + ("start" if m.group(1) == "run" else "restart"), neu)
    if re.search(b + r'\s+kill\b', neu):
        hinweise.append("«dms kill» hat keine Entsprechung – Zeile bleibt: %s" % zeile.strip())
    neu = re.sub(b + r'\s+dank16\b', "alpe-dienst palette16", neu)
    neu = re.sub(b + r'(?=\s+(?!kill\b)[\w-])', "alpe-dienst", neu)
    neu = re.sub(r'\bipc call dankdash wallpaper\b', "ipc call dash toggle wallpaper", neu)
    for alt, ersatz in SEITEN_IDS.items():
        neu = re.sub(r'(\bipc call settings \w+ )%s\b' % alt, r'\g<1>' + ersatz, neu)
        neu = re.sub(r'(\bipc call settings )%s\b' % alt, r'\g<1>' + ersatz, neu)
    return neu, hinweise


def _ersetze_atomar(pfad, alt_text, neu_text):
    """Eine bestehende Datei über eine Temp-Datei im selben Ordner und Umbenennen ersetzen – nur, wenn sie noch ALT_TEXT
    enthält (sonst False, nichts geändert). Die Rechte bleiben die der Datei vorher; nie in eine Sicherung, nie durch
    einen Verweis, nie in einen Git-Arbeitsbaum von 1.0 (Nr. 154 (10))."""
    nie_in_git_baum(pfad)
    if ist_geschuetzt(pfad) or ist_geschuetzt(os.path.realpath(os.path.dirname(pfad))) or os.path.islink(pfad):
        raise RuntimeError("Schutzliste/Verweis: %s wird nicht geschrieben" % zeige(pfad))
    if _lies(pfad) != alt_text:
        return False
    _eigene_reste(pfad)
    st = os.stat(pfad)
    temp = "%s.%d.neu" % (pfad, os.getpid())
    with open(temp, "w", encoding="utf-8") as handle:
        handle.write(neu_text)
        handle.flush()
        os.fsync(handle.fileno())
    os.chmod(temp, st.st_mode & 0o7777)
    abbruchstelle("vor dem Umbenennen von %s" % os.path.basename(pfad))
    os.replace(temp, pfad)
    ordner_sync(os.path.dirname(pfad))
    abbruchstelle("nach dem Umbenennen von %s" % os.path.basename(pfad))
    return True


# --- Schritt «Kürzel» (F1.6; Plan 7.2 Schritt 6; 0.8 Nr. 44, 152 (4), 153 (1), (3)) ------------------------------------
# Liest die Tasten der Aktionen, die dms-bridge.js von 1.0 anmeldet (aus kglobalshortcutsrc, dem Speicher von
# kglobalaccel), merkt sie im Protokoll, entlädt die Brücke von 1.0 und meldet ihre Aktionen sofort ab (busctl über
# ALPE_BUSCTL). Die gemerkten Tasten setzt die Shell von 1.1 beim ersten Start selbst (eigener Commit, Nr. 153 (1)).

KENNUNGEN_10 = ("dms-launcher", "dms-clipboard", "dms-processlist", "dms-settings", "dms-notifications",
                "dms-control-center", "dms-dash", "dms-powermenu", "dms-notepad")
APP_ID_ALT, APP_ID_NEU = "dev.duxlabs.shell", "io.github.alpe_shell.Alpe"
BLUR_GRUPPE = "[Effect-better-blur-dx]"


def kconfig_entmaskieren(roh):
    """Wert aus einer KConfig-Datei → Zeichenkette (printableToString in kconfigini.cpp: «\\\\» → «\\», «\\t» → TAB,
    «\\n», «\\r», «\\s» (am Anfang und am Ende); «\\,» und «\\;» bleiben samt Backslash (K-b); «\\xHH» wird nicht
    behandelt – stringToPrintable schreibt es nur für Steuerzeichen). Nachbesserung 1 zu F1.6."""
    aus, i = [], 0
    while i < len(roh):
        c = roh[i]
        if c == "\\" and i + 1 < len(roh):
            n = roh[i + 1]
            aus.append({"\\": "\\", "t": "\t", "n": "\n", "r": "\r", "s": " "}.get(n, "\\" + n))
            i += 2
            continue
        aus.append(c)
        i += 1
    return "".join(aus)


def kconfig_liste_lesen(text):
    """Eine Liste von KConfig (deserializeList in kconfiggroup.cpp): Trennzeichen «,», «\\,» ist ein Komma, «\\\\» ein
    Backslash – auf die Zeichenkette nach kconfig_entmaskieren angewandt."""
    teile, aktuell, i = [], [], 0
    while i < len(text):
        c = text[i]
        if c == "\\" and i + 1 < len(text):
            aktuell.append(text[i + 1])
            i += 2
            continue
        if c == ",":
            teile.append("".join(aktuell))
            aktuell = []
        else:
            aktuell.append(c)
        i += 1
    teile.append("".join(aktuell))
    return teile


def kconfig_liste_schreiben(teile):
    """Gegenstück (serializeList): «\\» → «\\\\», «,» → «\\,», mit «,» verbunden. Das Maskieren für die Datei
    (stringToPrintable) übernimmt kwriteconfig6 selbst."""
    return ",".join(t.replace("\\", "\\\\").replace(",", "\\,") for t in teile)


def _kde_gruppe(datei, gruppe):
    """Nur lesend: {Schlüssel: roher Wert} einer Gruppe einer KDE-Konfiguration unter ~/.config."""
    aus, aktuell = {}, None
    for zeile in _lies(os.path.join(KONF, datei)).splitlines():
        z = zeile.strip()
        if z.startswith("["):
            aktuell = z
        elif aktuell == gruppe and "=" in z:
            k, v = z.split("=", 1)
            aus[k.strip()] = v
    return aus


def kuerzel_befund():
    """Nur lesend: bekannte Aktionen von 1.0 mit ihren Tasten (aktuell, Vorgabe, Name), unbekannte dms-*-Aktionen,
    eigene Befehlskürzel (net.local.*.desktop) mit Zeilen, die nach Tabelle 7.4 umgeschrieben würden, WindowClasses."""
    kwin = _kde_gruppe("kglobalshortcutsrc", "[kwin]")
    tasten, unbekannt = {}, []
    for k, v in sorted(kwin.items()):
        if not k.startswith("dms-"):
            continue
        if k in KENNUNGEN_10:
            # Nachbesserung 1: erst die Maskierung der Datei auflösen, dann die Liste zerlegen; mehrere Tasten trennt TAB.
            # Im Protokoll stehen echte Tastenfolgen («Meta+,»), «none» heisst keine Taste.
            teile = kconfig_liste_lesen(kconfig_entmaskieren(v)) + ["", "", ""]
            tasten[k] = {"tasten": [t for t in teile[0].split("\t") if t and t != "none"],
                         "vorgabe": [t for t in teile[1].split("\t") if t and t != "none"], "name": teile[2],
                         "ziel": "alpe-" + k[4:]}
        else:
            unbekannt.append(k)
    befehle = []
    ordner = os.path.join(DATEN, "applications")
    for n in (sorted(os.listdir(ordner)) if os.path.isdir(ordner) else []):
        p = os.path.join(ordner, n)
        if not (n.startswith("net.local.") and n.endswith(".desktop")) or os.path.islink(p) or ist_geschuetzt(p):
            continue
        ersetzungen, hinweise = [], []
        for zeile in _lies(p).splitlines():
            if zeile.startswith("Exec="):
                neu, h = befehl_neu(zeile)
                hinweise += h
                if neu != zeile:
                    ersetzungen.append([zeile, neu])
        if ersetzungen or hinweise:
            befehle.append({"datei": rel(p), "ersetzungen": ersetzungen, "hinweise": hinweise, "status": "geplant"})
    klassen = _kde_gruppe("kwinrc", BLUR_GRUPPE).get("WindowClasses")
    return tasten, unbekannt, befehle, klassen


def kwinregeln_befund():
    """Nur lesend (Plan 7.2 Schritt 6, letzter Absatz; Prüfer zu F1.6a, Befund 8): Fensterregeln in kwinrulesrc, deren
    Fensterklasse (wmclass) die App-ID von 1.0 nennt → [{"gruppe", "vorher", "nachher"}] (rohe Werte der Datei)."""
    aus, aktuell = [], None
    for zeile in _lies(os.path.join(KONF, "kwinrulesrc")).splitlines():
        z = zeile.strip()
        if z.startswith("["):
            aktuell = z
        elif aktuell and aktuell != "[General]" and z.startswith("wmclass="):
            v = z.split("=", 1)[1]
            if re.search(r'(?<![\w.])%s(?![\w.])' % re.escape(APP_ID_ALT), v):
                aus.append({"gruppe": aktuell, "vorher": v,
                            "nachher": re.sub(r'(?<![\w.])%s(?![\w.])' % re.escape(APP_ID_ALT), APP_ID_NEU, v),
                            "status": "geplant"})
    return aus


def _busctl(*argumente):
    befehl = [os.environ.get("ALPE_BUSCTL", "busctl"), "--user"] + list(argumente)
    try:
        return subprocess.run(befehl, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30).returncode
    except (subprocess.TimeoutExpired, OSError):
        return 1


def kuerzel_probe(ctx):
    if _system(ctx) != "kde":
        return ["kein KDE – Kürzel unter Hyprland stehen in hypr/ (Schritt «Hyprland»)"]
    tasten, unbekannt, befehle, klassen = kuerzel_befund()
    zeilen = []
    for k, t in tasten.items():
        zeilen.append("%s: Tasten «%s» gemerkt, Aktion sofort abgemeldet; die Shell setzt sie auf %s"
                      % (k, " und ".join(t["tasten"]) or "keine", t["ziel"]))
    if tasten:
        zeilen.insert(0, "KWin-Skript dms-bridge wird entladen (busctl), danach die Aktionen von 1.0 abgemeldet")
    zeilen += ["unbekannte Aktion %s (meldet 1.0 nicht an): bleibt, nur genannt" % k for k in unbekannt]
    for b in befehle:
        for alt, neu in b["ersetzungen"]:
            zeilen.append("Befehlskürzel ~/%s: «%s» → «%s» (Sicherung *.vor-alpe-1.1)" % (b["datei"], alt, neu))
        zeilen += ["Befehlskürzel ~/%s: %s" % (b["datei"], h) for h in b["hinweise"]]
    if klassen and APP_ID_ALT in klassen.split("\\n"):
        zeilen.append("kwinrc %s WindowClasses: %s → %s" % (BLUR_GRUPPE, APP_ID_ALT, APP_ID_NEU))
    for r in kwinregeln_befund():
        zeilen.append("kwinrulesrc %s wmclass: %s → %s" % (r["gruppe"], r["vorher"], r["nachher"]))
    return zeilen


def kuerzel_aus(ctx):
    """F1.6, Teil im Umzug: unter KDE Tasten merken, Brücke von 1.0 entladen, ihre Aktionen abmelden; Befehle der eigenen
    Befehlskürzel umschreiben (je Datei *.vor-alpe-1.1, nur wenn es sie noch nicht gibt); WindowClasses. Erst geplant ins
    Protokoll, dann ausgeführt (fortsetzbar)."""
    protokoll, ordner = ctx["protokoll"], ctx["ordner"]
    eintrag = protokoll["schritte"].setdefault("kuerzel", {})
    plan = eintrag.get("plan")
    if plan is None:
        if _system(ctx) != "kde":
            eintrag["plan"] = {"system": _system(ctx)}
            schreibe_protokoll(ordner, protokoll)
            return {"system": _system(ctx)}
        tasten, unbekannt, befehle, klassen = kuerzel_befund()
        verweise = sorted({v for v in (verweis_auf_weg(os.path.dirname(os.path.join(HOME, b["datei"])))
                                       for b in befehle) if v})
        if verweise:
            raise SchrittWartet("wartet – " + "\n    ".join(verweis_meldung(v) for v in verweise), "Verweis")
        plan = {"system": "kde", "tasten": tasten, "unbekannt": unbekannt, "befehle": befehle,
                "bruecke": "geplant", "abgemeldet": [], "regeln": kwinregeln_befund(),
                "klassen": {"vorher": klassen, "status": "geplant"} if klassen and APP_ID_ALT in klassen.split("\\n")
                else None}
        eintrag["plan"] = plan
        schreibe_protokoll(ordner, protokoll)
    if plan.get("system") != "kde":
        return {"system": plan.get("system")}
    if plan["tasten"] and plan["bruecke"] == "geplant":
        # die Brücke von 1.0 entladen (sie meldete ihre Aktionen sonst wieder an); fehlt sie, ist das kein Fehler
        rc = _busctl("call", "org.kde.KWin", "/Scripting", "org.kde.kwin.Scripting", "unloadScript", "s", "dms-bridge")
        plan["bruecke"] = "entladen" if rc == 0 else "nicht geladen (rc %d)" % rc
        schreibe_protokoll(ordner, protokoll)
    for k in plan["tasten"]:
        if k in plan["abgemeldet"]:
            continue
        rc = _busctl("call", "org.kde.kglobalaccel", "/kglobalaccel", "org.kde.KGlobalAccel", "unregister", "ss", "kwin", k)
        if rc != 0:
            raise SchrittFehler("%s liess sich nicht abmelden (busctl rc %d) – läuft KWin? Danach nochmals «alpe umzug»"
                                % (k, rc))
        abbruchstelle("nach dem Abmelden von %s, vor dem Vermerk" % k)   # K-a: der Rückweg deckt diese Lücke ab
        plan["abgemeldet"].append(k)
        schreibe_protokoll(ordner, protokoll)
        abbruchstelle("nach dem Abmelden von %s" % k)
    for k in plan["unbekannt"]:
        print("    unbekannte Aktion %s: bleibt (meldet 1.0 nicht an)" % k)
    for b in plan["befehle"]:
        if b["status"] != "geplant":
            continue
        p = os.path.join(HOME, b["datei"])
        for _versuch in range(3 if b["ersetzungen"] else 0):
            # K2 zu 0.2 (wie R3): ändert ein anderes Programm die Datei zwischen Lesen und Ersetzen, liefert
            # _ersetze_atomar False – neu lesen; nach drei Versuchen anhalten (fortsetzbar), nie «fertig» melden
            alt = _lies(p)
            neu = "\n".join(_ersetze_zeile(z, b["ersetzungen"]) for z in alt.split("\n"))
            if neu == alt:
                break
            if "sicherung" not in b:
                # vorher vermerken, ob sie neu entsteht (Prüfer zu F1.6a, Befund 4: ein Abbruch zwischen Anlegen und
                # Vermerk liesse sonst eine eigene Sicherung ohne Eintrag im Protokoll)
                b["sicherung"] = None if os.path.lexists(p + ".vor-alpe-1.1") else rel(p + ".vor-alpe-1.1")
                schreibe_protokoll(ordner, protokoll)
            if b["sicherung"]:
                sicherung_anlegen(p, p + ".vor-alpe-1.1")
            if _ersetze_atomar(p, alt, neu):
                break
        else:
            if b["ersetzungen"]:
                raise SchrittFehler("~/%s wurde während des Umschreibens mehrfach geändert – nichts ersetzt; danach "
                                    "nochmals «alpe umzug»" % b["datei"])
        b["status"] = "fertig"
        schreibe_protokoll(ordner, protokoll)
        for z_alt, z_neu in b["ersetzungen"]:
            print("    ~/%s: «%s» → «%s»" % (b["datei"], z_alt, z_neu))
        for h in b["hinweise"]:
            print("    ~/%s: %s" % (b["datei"], h))
    if plan["klassen"] and plan["klassen"]["status"] == "geplant":
        neu = "\n".join(APP_ID_NEU if c == APP_ID_ALT else c for c in plan["klassen"]["vorher"].split("\\n"))
        if not _kde_setzen("kwinrc", ["Effect-better-blur-dx"], "WindowClasses", neu):
            raise SchrittFehler("kwinrc WindowClasses nicht umgestellt (kwriteconfig6 scheiterte)")
        plan["klassen"]["nachher"] = neu.replace("\n", "\\n")
        plan["klassen"]["status"] = "fertig"
        schreibe_protokoll(ordner, protokoll)
    for r in plan.get("regeln", []):
        if r["status"] != "geplant":
            continue
        if not _kde_setzen("kwinrulesrc", [r["gruppe"][1:-1]], "wmclass", kconfig_entmaskieren(r["nachher"])):
            raise SchrittFehler("kwinrulesrc %s nicht umgestellt (kwriteconfig6 scheiterte)" % r["gruppe"])
        abbruchstelle("nach dem Umstellen der Regel %s, vor dem Vermerk" % r["gruppe"])   # K-c: wiederholbar
        r["status"] = "fertig"
        schreibe_protokoll(ordner, protokoll)
        print("    kwinrulesrc %s: Fensterklasse → %s" % (r["gruppe"], APP_ID_NEU))
    return {"gemerkt": sorted(plan["tasten"]), "unbekannt": plan["unbekannt"], "befehle": len(plan["befehle"])}


def _ersetze_zeile(zeile, ersetzungen):
    for alt, neu in ersetzungen:
        if zeile == alt:
            return neu
    return zeile


def kuerzel_zurueck(ctx):
    """Rückweg: Befehle im aktuellen Stand zurück (nur Zeilen, die noch genau so umgeschrieben sind), WindowClasses wie
    vorher (nur, wenn noch der Wert des Umzugs gilt), die gemerkten Tasten der Aktionen von 1.0 zurück in
    kglobalshortcutsrc (kwriteconfig6) – kglobalaccel liest sie beim nächsten Start, die Brücke von 1.0 meldet ihre
    Aktionen mit diesen Tasten wieder an (gefolgert; wirksam ab dem nächsten Neustart)."""
    plan = ctx["protokoll"]["schritte"].get("kuerzel", {}).get("plan") or {}
    if plan.get("system") != "kde":
        return
    for b in reversed(plan.get("befehle", [])):
        p = os.path.join(HOME, b["datei"])
        _eigene_reste(p)                                   # Temp-Reste eines Abbruchs (Nachbesserung 1 zu F1.6a)
        if b.get("sicherung"):
            sicherung_reste_entfernen(p + ".vor-alpe-1.1")
        if not b["ersetzungen"] or not os.path.isfile(p):
            continue
        rueck = [[neu, alt] for alt, neu in b["ersetzungen"]]
        # K2 zu 0.2: «zurück auf 1.0» nur, wenn wirklich ersetzt (bei fremder Änderung neu gelesen, sonst angehalten)
        if _zurueck_ersetzen(p, lambda t, rueck=rueck: "\n".join(_ersetze_zeile(z, rueck) for z in t.split("\n")),
                             text=True):
            # Teil 5 vom 11.12.2026: nach einem Umzug von DMS heisst die Quelle «DMS»
            print("    ~/%s: Befehle zurück auf %s" % (b["datei"], "DMS" if von_dms(ctx) else "1.0"))
    k = plan.get("klassen")
    if k and k.get("status") == "fertig" and _kde_gruppe("kwinrc", BLUR_GRUPPE).get("WindowClasses") == k.get("nachher"):
        _kde_setzen("kwinrc", ["Effect-better-blur-dx"], "WindowClasses", k["vorher"].replace("\\n", "\n"))
    for r in plan.get("regeln", []):
        if r.get("status") == "fertig" and _kde_gruppe("kwinrulesrc", r["gruppe"]).get("wmclass") == r["nachher"]:
            _kde_setzen("kwinrulesrc", [r["gruppe"][1:-1]], "wmclass", kconfig_entmaskieren(r["vorher"]))
    # K-a: sobald die Brücke nicht mehr «geplant» ist, die Tasten aller gemerkten Aktionen – auch einer, die abgemeldet,
    # aber wegen eines Abbruchs noch nicht vermerkt ist (unregister lässt kglobalaccel den Eintrag aus der Datei
    # entfernen); für eine noch angemeldete ist es derselbe Wert
    zurueck = sorted(plan.get("tasten", {})) if plan.get("bruecke", "geplant") != "geplant" else []
    for name in zurueck:
        t = plan["tasten"][name]
        # wie KGlobalAccel sie speichert: Liste (Tasten, Vorgabe, Name), mehrere Tasten mit TAB, keine als «none»
        wert = kconfig_liste_schreiben(["\t".join(t["tasten"]) or "none", "\t".join(t["vorgabe"]) or "none", t["name"]])
        if not _kde_setzen("kglobalshortcutsrc", ["kwin"], name, wert):
            print("    %s: Tasten nicht zurückgeschrieben (kwriteconfig6 scheiterte) – von Hand: %s" % (name, wert))
    if zurueck:
        # Prüfer zu F1.6a, Befund 2: ein laufendes kglobalaccel schreibt die Gruppe «kwin» womöglich aus dem Speicher neu
        # (ohne die abgemeldeten dms-*) – darum jetzt neu starten (gefolgert, für die echten Tests in der KDE-VM)
        print("    Tasten der Aktionen von 1.0 zurück in kglobalshortcutsrc – jetzt den Rechner neu starten (ein laufendes "
              "kglobalaccel kann die Einträge sonst wieder überschreiben)")
    kuerzel_shell_zurueck(ctx["protokoll"]["schritte"].get("kuerzel", {}), plan)


def _tasten_im_eintrag(roh):
    """Die Tasten (erstes Feld der Liste) eines Eintrags von kglobalshortcutsrc, wie er in der Datei steht; [] für «none»
    oder leer, None ohne Eintrag."""
    if roh is None:
        return None
    erstes = kconfig_liste_lesen(kconfig_entmaskieren(roh.strip()))[0]
    return [] if erstes in ("", "none") else erstes.split("\t")


def kuerzel_shell_zurueck(eintrag, plan):
    """0.8 Nr. 154 (7), B3: die alpe-*-Einträge, deren Stand die Shell von 1.1 vor dem ersten Setzen vermerkt hat
    (schritte.kuerzel.shell_vorher), über kwriteconfig6 auf diesen Stand zurück – gab es den Eintrag nicht: löschen. Auch
    ohne Abschluss-Vermerk der Shell (nach einem Fehler oder Abbruch). Im aktuellen Stand (Frage 2 des Prüfers zu 0.1
    geparkt, bis zum Entscheid (b)): nur ein Eintrag, der noch die von der Shell gesetzten Tasten trägt – mit Vermerk genau
    die vermerkten, ohne einen Teil der gemerkten Tasten von 1.0 –; einen danach geänderten lässt er und nennt ihn.
    Ohne Vorher-Vermerk hat die Shell nichts gesetzt."""
    vorher = eintrag.get("shell_vorher") or {}
    shell = eintrag.get("shell") or {}
    gemerkt = {t.get("ziel"): t.get("tasten") or [] for t in (plan.get("tasten") or {}).values()}
    jetzt = _kde_gruppe("kglobalshortcutsrc", "[kwin]")
    zurueck, geblieben, gescheitert = [], [], []
    for ziel in sorted(vorher):
        roh_vorher = vorher[ziel].get("roh")
        roh_jetzt = jetzt.get(ziel)
        roh_jetzt = roh_jetzt.strip() if roh_jetzt is not None else None
        if roh_jetzt == roh_vorher:
            continue                                  # nicht gesetzt oder schon zurück
        tasten = _tasten_im_eintrag(roh_jetzt)
        if shell:
            von_shell = ziel in (shell.get("gesetzt") or {}) and tasten == shell["gesetzt"][ziel]
        else:
            # ohne Abschluss-Vermerk: die Shell setzt nur gemerkte Tasten, eine leere Liste nur, wenn 1.0 keine hatte
            g = gemerkt.get(ziel, [])
            von_shell = tasten is not None and (set(tasten) <= set(g) if tasten else not g)
        if not von_shell:
            geblieben.append("%s (%s)" % (ziel, " und ".join(tasten) if tasten else "keine Taste" if tasten == [] else
                                          "Eintrag fehlt"))
            continue
        if _kde_setzen("kglobalshortcutsrc", ["kwin"], ziel, None if roh_vorher is None else kconfig_entmaskieren(roh_vorher)):
            zurueck.append(ziel)
        else:
            gescheitert.append(ziel)
    if zurueck:
        print("    Tasten, die die Shell von 1.1 gesetzt hatte, wieder wie vor dem Setzen (kglobalshortcutsrc): %s – jetzt "
              "den Rechner neu starten" % ", ".join(zurueck))
    if geblieben:
        print("    Nach dem Setzen durch die Shell von 1.1 geändert, bleibt: %s – zeigen die Systemeinstellungen bei den "
              "Kurzbefehlen einen Konflikt, dort die Tasten dieser Aktionen von Alpe 1.1 leeren" % ", ".join(geblieben))
    if gescheitert:
        print("    Nicht zurückgesetzt (kwriteconfig6 scheiterte): %s – dort die Tasten dieser Aktionen von Alpe 1.1 in den "
              "Systemeinstellungen leeren" % ", ".join(gescheitert))


# --- Schritt «Hyprland» (F1.8a: Aufbau; Plan 7.4 Schritte 1–4; 0.8 Nr. 2, 57, 148 (5), 150 (8), 152 (10)) ------------
# hypr/dms/ → hypr/alpe/ kopieren (die alte bleibt bis zum Aufräumen), Verweise auf hypr/dms/ umschreiben, nur mit Ziel
# in hypr/alpe/ (require("dms.…"), Pfade in source/dofile), die source-Zeile der Umlenkung hypr/alpe.conf auskommentieren
# und die Datei entfernen, eine Startzeile mit «dms run» auskommentieren (Start über systemd) oder zu «alpe start» machen
# (1.0 startete ohne systemd; geparkte Frage B4 zu F1.8a). Befehle und IPC-Ziele (Tabelle 7.4) folgen in F1.8b. Nie unter
# .dms-backups/.alpe-backups, nie in eine *.vor-alpe (Auftrag 1.4): die Schutzliste gilt für jedes Ziel.

HYPR = os.path.join(KONF, "hypr")
HYPR_ALT, HYPR_NEU = os.path.join(HYPR, "dms"), os.path.join(HYPR, "alpe")
HYPR_ALPE_CONF = os.path.join(HYPR, "alpe.conf")
# erzeugte Dateien (7.4 Schritt 2): die Fassung aus hypr/dms/ gewinnt nur, wenn hypr/alpe/ sie noch nicht hat
HYPR_ERZEUGT = ("outputs.lua", "layout.lua", "cursor.lua", "input.lua", "colors.lua")
HYPR_MARKE = "alpe-umzug 1.1: "                   # vor auskommentierten Zeilen (der Rückweg entfernt genau diese Marke)


def _hypr_text(pfad):
    return pfad.endswith((".lua", ".conf"))


DMS_BEFEHL = r'(?<![\w.\-/~$])(?:(?:~|\$HOME)?/(?:[\w.\-]+/)*)?dms'      # «dms», auch mit Pfad (wie befehl_neu)


def hypr_zeile_neu(zeile, lua, ziel_da=None, start_systemd=True):
    """Eine Zeile mit Verweisen auf hypr/dms/ → hypr/alpe/ – nur, wenn das Ziel in hypr/alpe/ danach da ist (ZIEL_DA(rel);
    None = nicht prüfen), sonst bleibt die Zeile und wird genannt (Prüfer zu F1.8a, N2). Die source-Zeile der Umlenkung
    alpe.conf wird auskommentiert. Eine Startzeile mit «dms run» – «exec-once = …» in .conf, ein exec-Aufruf in .lua wie
    hl.exec_cmd("dms run") im Block hl.on("hyprland.start", …), den 1.0 ohne systemd schreibt (hyprland_lua.go; N1) –
    wird auskommentiert, wenn 1.0 über systemd startete (START_SYSTEMD; alpe.service übernimmt), sonst zu «alpe start»
    (N4). Auskommentiert wird mit HYPR_MARKE nach dem Einzug (Rückweg exakt). Gibt (neu, hinweis) zurück."""
    kommentar = "-- " if lua else "# "
    s = zeile.strip()
    einzug = zeile[:len(zeile) - len(zeile.lstrip())]
    if RE_REGELKOPF_ALT.match(zeile):
        return hypr_befehle_neu(zeile)[0], None           # F1.8b: Kopf einer eigenen Regel von 1.0
    if s.startswith(("#", "--")):
        return zeile, None
    if not lua and re.match(r'^\s*source\s*=\s*\S*hypr/alpe\.conf\s*$', zeile):
        return einzug + kommentar + HYPR_MARKE + zeile[len(einzug):], "Umlenkung hypr/alpe.conf nicht mehr eingebunden"
    start = (re.search(r'\bexec\w*\s*\(', zeile) if lua else re.match(r'^\s*exec(?:-once)?\s*=', zeile))
    if start and re.search(DMS_BEFEHL + r'\s+run\b', zeile):
        if start_systemd:
            return (einzug + kommentar + HYPR_MARKE + zeile[len(einzug):],
                    "Start der Shell von 1.0 auskommentiert (alpe.service startet sie über systemd; sonst zwei Shells)")
        if RE_LUA_PFAD.search(zeile):                     # P5: Pfad in einer Lua-Verkettung – nicht zerschneiden
            return zeile, ("Startzeile mit Pfad zu «dms» in einer Lua-Verkettung – bleibt, von Hand auf «alpe start» "
                           "umstellen (1.0 startete ohne systemd)")
        return (re.sub(DMS_BEFEHL + r'\s+run\b', "alpe start", zeile),
                "Start der Shell von 1.0 → «alpe start» (1.0 startete ohne systemd)")
    fehlt = []

    def da(r):
        if ziel_da is None or ziel_da(r):
            return True
        fehlt.append(r or "(Ordner)")
        return False
    neu = re.sub(r'(require\s*\(?\s*["\'])dms\.([\w.\-]+)',
                 lambda m: m.group(1) + "alpe." + m.group(2) if da(m.group(2).replace(".", "/") + ".lua") else m.group(0),
                 zeile)
    neu = re.sub(r'(?<![\w.\-])hypr/dms/([\w.\-/]*)',
                 lambda m: "hypr/alpe/" + m.group(1) if da(m.group(1)) else m.group(0), neu)
    neu = re.sub(r'(?<![\w.\-])hypr/dms(?=["\'\s]|$)', lambda m: "hypr/alpe" if da("") else m.group(0), neu)
    neu, hinweise = hypr_befehle_neu(neu)                 # F1.8b: Tabelle 7.4
    if fehlt:
        hinweise.insert(0, "Verweis auf hypr/dms/ bleibt (%s fehlt in hypr/alpe/): %s" % (", ".join(fehlt), s))
    return neu, "; ".join(hinweise) or None


# --- F1.8b: Befehle, IPC-Ziele, Layer, Umgebung, eigene Regeln (Plan 7.4 Schritt 6, Tabelle; Nr. 44, 68, 75) -----------
RE_REGELKOPF_ALT = re.compile(r'^\s*--\s*DMS-RULE:')
RE_LUA_PFAD = re.compile(r'\.\.\s*["\'](?:[\w.\-~$]*/)+dms(?=[\s"\'])')
REGEL_NAMEN = (("dms-floating-windows", "alpe-floating-windows"), ("dms-window-opaque", "alpe-window-opaque"))
EBENEN_ENV = (("ALPE_DANKBAR_LAYER", "ALPE_BAR_LAYER"), ("ALPE_DANKISLAND_LAYER", "ALPE_ISLAND_LAYER"))
ENVD = os.path.join(KONF, "environment.d")


def hypr_befehle_neu(zeile):
    """Eine Zeile der Hyprland-Konfiguration nach der Tabelle 7.4 (F1.8b): Befehle und IPC-Ziele über befehl_neu (gemeinsam
    mit F1.6), Layer-Namensräume in layerrule/layer_rule (dms:… → alpe:…, dms:dankisland → alpe:island, dms-colorpicker →
    alpe:eyedropper, dms-screenshot → alpe:screenshot), ALPE_DANKBAR_LAYER/ALPE_DANKISLAND_LAYER, eigene Regeln (Kopf
    «-- DMS-RULE:» → «-- ALPE-RULE:», dms_rule_N → alpe_rule_N, dms-floating-windows, dms-window-opaque; Nr. 68). Andere
    Kommentare bleiben. Gibt (neu, hinweise) zurück."""
    neu = zeile
    if RE_REGELKOPF_ALT.match(neu):
        neu = neu.replace("DMS-RULE:", "ALPE-RULE:", 1)
    elif neu.strip().startswith(("#", "--")):
        return zeile, []
    neu = re.sub(r'(?<![\w\-])dms_rule_(\d+)', r'alpe_rule_\1', neu)
    for alt, ersatz in REGEL_NAMEN:
        neu = re.sub(r'(?<![\w\-])%s(?![\w\-])' % re.escape(alt), ersatz, neu)
    if re.search(r'layer_?rule', neu):
        neu = neu.replace("dms:dankisland", "alpe:island")
        neu = re.sub(r'(?<![\w\-])dms-colorpicker(?![\w\-])', "alpe:eyedropper", neu)
        neu = re.sub(r'(?<![\w\-])dms-screenshot(?![\w\-])', "alpe:screenshot", neu)
        neu = re.sub(r'(?<![\w\-])dms:', "alpe:", neu)
    for alt, ersatz in EBENEN_ENV:
        neu = neu.replace(alt, ersatz)
    if re.search(r'\bevent\b', neu):                      # P1: Ereignis der Shell (D7.7e), etwa hl.dsp.event("dms:geometry")
        neu = re.sub(r'(?<![\w\-])dms:geometry\b', "alpe:geometry", neu)
    if neu.lstrip().startswith("--"):
        return neu, []                                    # der umgeschriebene Regelkopf geht nicht durch befehl_neu
    if RE_LUA_PFAD.search(neu):
        # P5: ein Pfad zu «dms» in einer Lua-Verkettung (os.getenv("HOME") .. "/.local/bin/dms …") – befehl_neu schnitte
        # den Pfad ab und ergäbe einen kaputten Befehl; die Zeile bleibt und wird genannt (wie dms://, Nr. 14)
        return neu, ["Pfad zu «dms» in einer Lua-Verkettung – Befehl bleibt, von Hand anpassen: %s" % neu.strip()]
    return befehl_neu(neu)


def regeln_zurueck(zeile):
    """Rückweg der eigenen Regeln im aktuellen Stand (7.7): ALPE-RULE → DMS-RULE samt IDs."""
    neu = re.sub(r'^(\s*--\s*)ALPE-RULE:', r'\1DMS-RULE:', zeile)
    neu = re.sub(r'(?<![\w\-])alpe_rule_(\d+)', r'dms_rule_\1', neu)
    for alt, ersatz in REGEL_NAMEN:
        neu = re.sub(r'(?<![\w\-])%s(?![\w\-])' % re.escape(ersatz), alt, neu)
    return neu


def _hypr_zeilen(daten):
    """Bytes → Zeilen (getrennt an «\\n», ein «\\r» bleibt in der Zeile) oder None, wenn kein UTF-8 (N5)."""
    try:
        return daten.decode("utf-8").split("\n")
    except UnicodeDecodeError:
        return None


def _hypr_daten_hinweise(q, plan):
    """Inhalt der Kopie von Q als Bytes samt Hinweisen: Textdateien (*.lua, *.conf in UTF-8) zeilenweise umgeschrieben,
    alles andere Byte für Byte (N5)."""
    with open(q, "rb") as handle:
        daten = handle.read()
    zeilen = _hypr_zeilen(daten) if _hypr_text(q) else None
    if zeilen is None:
        return daten, [], []
    da, aus, hinweise, geaendert = _hypr_ziel_da(plan), [], [], []
    for z in zeilen:
        neu, h = hypr_zeile_neu(z, q.endswith(".lua"), da, plan.get("start_systemd", True))
        aus.append(neu)
        if h:
            hinweise.append(h)
        if neu != z and [z, neu] not in geaendert:
            geaendert.append([z, neu])
    return "\n".join(aus).encode("utf-8"), hinweise, geaendert


def _hypr_daten(q, plan):
    return _hypr_daten_hinweise(q, plan)[0]


def _hypr_ziel_da(plan):
    """Ziel R (relativ zu hypr/alpe/) danach da? «» heisst der Ordner selbst – nur, wenn hypr/alpe danach da ist (M2)."""
    inhalt = set(plan.get("alpe_inhalt", []))
    return lambda r: r.rstrip("/") in inhalt if r else bool(plan.get("alpe_ordner"))


def _hypr_start_systemd():
    """Startet die Shell über systemd – gibt es unter ~/.config/systemd/user einen Verweis *.wants/dms.service oder,
    schon eingeschaltet, *.wants/alpe.service (M1)?"""
    if not os.path.isdir(SYSTEMD):
        return False
    for name in os.listdir(SYSTEMD):
        if name.endswith(".wants") and any(os.path.lexists(os.path.join(SYSTEMD, name, u))
                                           for u in ("dms.service", "alpe.service")):
            return True
    return False


def hypr_start_ueber_zeile():
    """Startet die Shell über eine Zeile in hypr/*.lua|*.conf – «alpe start», oder «dms run», das der Schritt «Hyprland»
    zu «alpe start» macht (nicht eine Zeile mit Pfad in einer Lua-Verkettung, die nach P5 stehen bleibt; Pa)? Dann rät
    «Dienste» nicht zusätzlich zum Einschalten von alpe.service (sonst zwei Shells; M1)."""
    return bool(_hypr_startzeilen()[0])


def hypr_startzeilen_dms_pfad():
    """Pa, Qc: Startzeilen mit «dms run», die stehen bleiben (Pfad in einer Lua-Verkettung ohne systemd-Start, oder in einer
    Datei, die ein Verweis ist) – «Dienste» nennt sie."""
    return _hypr_startzeilen()[1]


def _hypr_startzeilen():
    alpe, dms_pfad = [], []
    if not os.path.isdir(HYPR):
        return alpe, dms_pfad
    dateien = [os.path.join(HYPR, n) for n in os.listdir(HYPR)]
    for basis in (HYPR_NEU, HYPR_ALT):        # P6: auch die Kopien unter hypr/alpe/ und (vor dem Schritt) ihre Quellen
        if os.path.isdir(basis) and not os.path.islink(basis):
            for ort, _ordner, namen in os.walk(basis):
                dateien += [os.path.join(ort, n) for n in namen]
    for p in dateien:
        if not _hypr_text(p) or not os.path.isfile(p) or ist_geschuetzt(p):
            continue
        for z in _lies(p).split("\n"):
            if z.strip().startswith(("#", "--")):
                continue
            start = re.search(r'\bexec\w*\s*\(', z) if p.endswith(".lua") else re.match(r'^\s*exec(?:-once)?\s*=', z)
            if not start:
                continue
            # stehen bleibt eine Startzeile von 1.0 in einer Datei, die ein Verweis ist (B3 zu F1.8a), oder mit Pfad in einer
            # Lua-Verkettung, wenn sie nicht auskommentiert wird (P5, ohne systemd-Start)
            bleibt = os.path.islink(p) or (RE_LUA_PFAD.search(z) and not _hypr_start_systemd())
            if re.search(DMS_BEFEHL + r'\s+run\b', z) and bleibt:
                if p.startswith(HYPR_ALT + os.sep):
                    continue                              # die Quelle in hypr/dms/ – genannt wird die Kopie bzw. die Datei
                dms_pfad.append("~/%s: %s" % (rel(p), z.strip()))
            elif re.search(DMS_BEFEHL + r'\s+run\b', z) and RE_LUA_PFAD.search(z):
                continue                                  # wird auskommentiert (Start über systemd)
            elif re.search(DMS_BEFEHL + r'\s+run\b|(?<![\w.\-/])alpe\s+start\b', z):
                alpe.append(rel(p))
    return alpe, dms_pfad


def _ersetze_bytes(pfad, alt, neu):
    """Wie _ersetze_atomar, aber Byte für Byte (Zeilenenden und Kodierung bleiben; N5)."""
    nie_in_git_baum(pfad)
    if ist_geschuetzt(pfad) or ist_geschuetzt(os.path.realpath(os.path.dirname(pfad))) or os.path.islink(pfad):
        raise RuntimeError("Schutzliste/Verweis: %s wird nicht geschrieben" % zeige(pfad))
    with open(pfad, "rb") as handle:
        if handle.read() != alt:
            return False
    _eigene_reste(pfad)
    st = os.stat(pfad)
    temp = "%s.%d.neu" % (pfad, os.getpid())
    with open(temp, "wb") as handle:
        handle.write(neu)
        handle.flush()
        os.fsync(handle.fileno())
    os.chmod(temp, st.st_mode & 0o7777)
    abbruchstelle("vor dem Umbenennen von %s" % os.path.basename(pfad))
    os.replace(temp, pfad)
    ordner_sync(os.path.dirname(pfad))
    abbruchstelle("nach dem Umbenennen von %s" % os.path.basename(pfad))
    return True


def _zurueck_ersetzen(pfad, berechne, wann="des Rückwegs", text=False):
    """PFAD neu lesen und mit BERECHNE(alt) ersetzen (Byte für Byte über _ersetze_bytes). Ändert ein anderes Programm
    die Datei zwischen Lesen und Ersetzen, liefert _ersetze_bytes False – dann neu lesen, bis zu dreimal; danach hält der
    Schritt an (SchrittFehler, fortsetzbar). True nur, wenn wirklich ersetzt wurde; False, wenn nichts zu tun war
    (BERECHNE liefert None oder dieselben Bytes) – «wie vor dem Umzug» meldet der Aufrufer nur bei True (Offen notiert
    vom 05.12.2026, Auflage 3 der Prüfung zu R). TEXT: als Text über _lies und _ersetze_atomar (Schritt «Kürzel», K2 zu
    0.2)."""
    for _versuch in range(3):
        if text:
            alt = _lies(pfad)
        else:
            with open(pfad, "rb") as handle:
                alt = handle.read()
        neu = berechne(alt)
        if neu is None or neu == alt:
            return False
        if (_ersetze_atomar if text else _ersetze_bytes)(pfad, alt, neu):
            return True
    raise SchrittFehler("%s wurde während %s mehrfach geändert – nichts ersetzt; danach nochmals «alpe umzug%s»"
                        % (zeige(pfad), wann, " --zurueck" if wann == "des Rückwegs" else ""))


def _hypr_neu_anlegen(q, z, daten):
    """Kopie Z mit DATEN anlegen, nie überschreibend; Rechte und Zeit der Quelle Q schon auf der Temp-Datei (N5)."""
    _eigene_reste(z)
    if os.path.lexists(z):
        return False
    temp = "%s.%d.neu" % (z, os.getpid())
    with open(temp, "wb") as handle:
        handle.write(daten)
        handle.flush()
        os.fsync(handle.fileno())
    shutil.copystat(q, temp)
    abbruchstelle("vor dem Anlegen von %s" % os.path.basename(z))
    try:
        os.link(temp, z)
    except FileExistsError:
        os.remove(temp)
        return False
    os.remove(temp)
    ordner_sync(os.path.dirname(z))
    return True


def hypr_befund():
    """Nur lesend: was der Schritt «Hyprland» täte. → dict mit kopien (rel, art, sha256 der Quelle, sha256 des
    Geschriebenen), umschreiben (Dateien mit Zeilen alt → neu), alpe_conf (ob es sie gibt), aelteste (Pfad der ältesten
    hyprland.lua unter .dms-backups)."""
    hinweise, paare, ordner_neu, ordner_ziele, ordner_verweise = [], [], [], [], []
    start_systemd = _hypr_start_systemd()
    if os.path.islink(HYPR_ALT):
        hinweise.append("~/%s ist ein Verweis (auf %s) – nicht kopiert; Verweise auf hypr/dms/ bleiben"
                        % (rel(HYPR_ALT), os.readlink(HYPR_ALT)))
    elif os.path.isdir(HYPR_ALT):
        for ort, ordner, dateien in os.walk(HYPR_ALT):
            ordner_verweise += [rel(os.path.join(ort, o)) for o in sorted(ordner) if os.path.islink(os.path.join(ort, o))]
            ordner[:] = sorted(o for o in ordner if not ist_geschuetzt(os.path.join(ort, o))
                               and not os.path.islink(os.path.join(ort, o)))
            ziel_ort = os.path.normpath(os.path.join(HYPR_NEU, os.path.relpath(ort, HYPR_ALT)))
            ordner_ziele.append(rel(ziel_ort))
            if not os.path.lexists(ziel_ort) and rel(ziel_ort) not in ordner_neu:
                ordner_neu.append(rel(ziel_ort))
            for name in sorted(dateien):
                q = os.path.join(ort, name)
                if not ist_geschuetzt(q):                 # Sicherungen in hypr/dms/ (etwa *.vor-umzug) bleiben, wo sie sind
                    paare.append((q, os.path.normpath(os.path.join(ziel_ort, name))))
    hinweise += ["Ordner-Verweis ~/%s: nicht kopiert (N6)" % o for o in ordner_verweise]
    # was in hypr/alpe/ danach liegt – Verweise werden nur dorthin umgeschrieben (N2)
    inhalt = {os.path.relpath(z, HYPR_NEU) for _q, z in paare}
    if os.path.isdir(HYPR_NEU) and not os.path.islink(HYPR_NEU):
        for ort, ordner, dateien in os.walk(HYPR_NEU):
            inhalt |= {os.path.relpath(os.path.join(ort, d), HYPR_NEU) for d in dateien}
    alpe_ordner = bool(paare) or (os.path.isdir(HYPR_NEU) and not os.path.islink(HYPR_NEU))
    vorplan = {"alpe_inhalt": sorted(inhalt), "start_systemd": start_systemd, "alpe_ordner": alpe_ordner}
    ziel_da = _hypr_ziel_da(vorplan)
    kopien = []
    for q, z in paare:
        name = os.path.basename(z)
        e = {"quelle": rel(q), "ziel": rel(z), "status": "geplant"}
        if os.path.islink(q):
            e.update(art="verweis", verweis=os.readlink(q))
        else:
            daten, h, geaendert = _hypr_daten_hinweise(q, vorplan)
            e.update(art="datei", sha256=hashlib.sha256(daten).hexdigest())
            if geaendert:
                e["zeilen"] = geaendert                   # F1.8b: im Probelauf genannt (B2 zu F1.8a, (a))
            for x in h:                                   # M4: alle Hinweise aus den Kopien, ohne Doppelte
                if "~/%s: %s" % (rel(q), x) not in hinweise:
                    hinweise.append("~/%s: %s" % (rel(q), x))
        if not os.path.lexists(z):
            e["fall"] = "neu"
        elif os.path.islink(z) or os.path.isdir(z):
            e["fall"] = "bleibt"                          # ein Verweis oder Ordner in hypr/alpe/ wird nie ersetzt
        elif os.path.dirname(z) == HYPR_NEU and name in HYPR_ERZEUGT:
            e["fall"] = "bleibt"                          # erzeugte Datei: die von 1.1 gewinnt
        elif e["art"] == "datei" and _sha256(z) == e["sha256"]:
            e["fall"] = "gleich"
        elif e["art"] == "verweis" or os.path.lexists(z + ".vor-umzug"):
            e["fall"] = "bleibt"                          # ohne eigene Sicherung kein Ersetzen
            e["grund"] = "%s.vor-umzug gibt es schon" % name if e["art"] == "datei" else "Verweis"
        else:
            e["fall"] = "ersetzen"                        # von Hand gepflegt oder unbekannt: die Fassung von 1.0 gewinnt
            e["sha256_vorher"] = _sha256(z)
        kopien.append(e)
    umschreiben, alpe_conf_bleibt = [], False
    for name in sorted(os.listdir(HYPR)) if os.path.isdir(HYPR) else []:
        p = os.path.join(HYPR, name)
        if not _hypr_text(p) or ist_geschuetzt(p) or p == HYPR_ALPE_CONF:
            continue
        if os.path.islink(p) and not os.path.exists(p):
            # M3: ein gebrochener Verweis lässt sich nicht lesen – er könnte alpe.conf einbinden: sie bleibt
            hinweise.append("~/%s ist ein gebrochener Verweis (auf %s) – nicht umgeschrieben" % (rel(p), os.readlink(p)))
            alpe_conf_bleibt = True
            continue
        if not os.path.isfile(p):
            continue
        with open(p, "rb") as handle:
            roh = handle.read()
        zeilen = _hypr_zeilen(roh)
        if zeilen is None:
            hinweise.append("~/%s ist kein UTF-8 – nicht umgeschrieben" % rel(p))
            alpe_conf_bleibt = alpe_conf_bleibt or b"hypr/alpe.conf" in roh       # M3
            continue
        ersetzungen, eigene = [], []
        for z in zeilen:
            neu, hinweis = hypr_zeile_neu(z, p.endswith(".lua"), ziel_da, start_systemd)
            if neu != z and [z, neu] not in ersetzungen:
                ersetzungen.append([z, neu])
            if hinweis and hinweis not in eigene:
                eigene.append(hinweis)
        if os.path.islink(p):
            # B3 zu F1.8a, (b): eine Datei als Verweis wird nicht umgeschrieben, sondern genannt; bindet sie die Umlenkung
            # ein, bleibt alpe.conf (keine Einbindung ohne Ziel; N3)
            if ersetzungen:
                hinweise.append("~/%s ist ein Verweis (auf %s) – nicht umgeschrieben; von Hand: %s"
                                % (rel(p), os.readlink(p), "; ".join("«%s» → «%s»" % (a.strip(), n.strip())
                                                                     for a, n in ersetzungen)))
                alpe_conf_bleibt = alpe_conf_bleibt or any("hypr/alpe.conf" in a for a, _n in ersetzungen)
            continue
        hinweise += ["~/%s: %s" % (rel(p), h) for h in eigene]
        if ersetzungen:
            umschreiben.append({"datei": rel(p), "ersetzungen": ersetzungen, "hinweise": eigene, "status": "geplant"})
    # F1.8b: ~/.config/environment.d/*.conf – nur die Namen der Ebenen-Variablen (Tabelle 7.4)
    for name in sorted(os.listdir(ENVD)) if os.path.isdir(ENVD) else []:
        p = os.path.join(ENVD, name)
        if not name.endswith(".conf") or ist_geschuetzt(p) or not os.path.isfile(p):
            continue
        with open(p, "rb") as handle:
            zeilen = _hypr_zeilen(handle.read())
        if zeilen is None:
            continue
        ersetzungen = []
        for z in zeilen:
            neu = z
            for alt, ersatz in EBENEN_ENV:
                neu = neu.replace(alt, ersatz)
            if neu != z and not z.lstrip().startswith("#") and [z, neu] not in ersetzungen:
                ersetzungen.append([z, neu])
        if ersetzungen and os.path.islink(p):
            hinweise.append("~/%s ist ein Verweis (auf %s) – nicht umgeschrieben; von Hand: %s"
                            % (rel(p), os.readlink(p), "; ".join("«%s» → «%s»" % (a, n) for a, n in ersetzungen)))
        elif ersetzungen:
            umschreiben.append({"datei": rel(p), "ersetzungen": ersetzungen, "hinweise": [], "status": "geplant"})
    alpe_conf = os.path.isfile(HYPR_ALPE_CONF) and not os.path.islink(HYPR_ALPE_CONF)
    if alpe_conf and alpe_conf_bleibt:
        hinweise.append("~/%s bleibt: eine Datei, die nicht umgeschrieben wird (Verweis oder kein UTF-8), bindet sie "
                        "womöglich ein" % rel(HYPR_ALPE_CONF))
        alpe_conf = False
    aelteste = None
    b = os.path.join(HYPR, ".dms-backups")
    if os.path.isdir(b):
        for name in sorted(os.listdir(b)):
            if os.path.isfile(os.path.join(b, name, "hyprland.lua")):
                aelteste = rel(os.path.join(b, name, "hyprland.lua"))
                break
    return {"kopien": kopien, "ordner_neu": ordner_neu, "ordner_ziele": ordner_ziele, "umschreiben": umschreiben,
            "alpe_conf": alpe_conf, "aelteste": aelteste, "hinweise": hinweise, "alpe_inhalt": sorted(inhalt),
            "start_systemd": start_systemd, "alpe_ordner": alpe_ordner}


def _hypr_envd_weg(bf):
    """P3: ~/.config/environment.d zählt als Weg nur, wenn dort etwas umzuschreiben ist (Nr. 153 (5): gewartet wird nur,
    wenn der Schritt durch den Verweis schreiben müsste)."""
    if any(u["datei"].startswith(rel(ENVD) + "/") for u in bf["umschreiben"]):
        return [verweis_auf_weg(ENVD)]
    return []


def _hypr_wartet(bf):
    """Ordner-Verweise, an denen der Schritt «Hyprland» wartet – eine Liste für Probelauf und Lauf (Pb)."""
    return sorted({v for v in [verweis_auf_weg(HYPR), verweis_auf_weg(HYPR_NEU)] + _hypr_envd_weg(bf)
                   + [verweis_auf_weg(os.path.join(HOME, o)) for o in bf["ordner_ziele"]] if v})


def hypr_verweis_vorab(system):
    """Nur lesend: Protokoll, Verweise und seit 0.8 Nr. 161 (2) die Dateien wie hypr_befund() (0.8 Nr. 160 (7), Nachtlauf vom
    12.12.2026, Teil 3.1 und 3.1K; ersetzt
    Nr. 153 (5) für diesen Fall): Ist ~/.config/hypr ein Verweis und müsste Schritt 7 dort schreiben, hält der Umzug vor
    jeder Änderung an, wie bei ~/.config/alpe als Verweis – sonst liefen die Schritte 1–6 und erst Schritt 7 wartete
    (Leiste von 1.1, Tasten von 1.0; das Archiv aus Schritt 2 enthielte hypr/ hinter dem Verweis nicht). Schritt 7 wartete an
    ~/.config/hypr als Verweis immer (es steht stets in _hypr_wartet). Das System wie _system(): bei einer laufenden,
    nicht zurückgenommenen Generation das aus Schritt 1, sonst SYSTEM (die Sitzung). Kein Halt, wenn Schritt 7 dieser
    Generation fertig ist oder sein Plan einem anderen System gilt; ein Plan für Hyprland, der nicht fertig ist, schriebe
    weiter – dann hält es an (K1 der Prüfung zu 3.1). Ergebnis (seit Nr. 161 (2), siehe unten): (Liste der Verweise,
    angefangen) oder None; «angefangen» heisst, es
    gibt eine laufende Generation (dann nicht «Schritt 1»).
    0.8 Nr. 161 (2) (Q2 (b), Nachtlauf vom 13.12.2026, Teil 3.2): nicht nur ~/.config/hypr – die ganze Liste, an der Schritt 7
    wartet (_hypr_wartet: hypr/alpe, ein Zielordner darunter, environment.d mit Umzuschreibendem), hält vorab; kein Umzug
    wartet mehr erst nach den Schritten 1–6. Ist ~/.config/hypr selbst ein Verweis, genügt er (die Dateien dahinter werden
    nicht gelesen); sonst liest der Halt die Dateien wie hypr_befund() (nur lesend, vor der Sperre). Ergebnis neu:
    (Liste der Verweise, angefangen) oder None."""
    _ordner, prot = aktuelle_generation()
    laufend = prot is not None and prot.get("status") != "zurueckgenommen"
    schritte = (prot.get("schritte") or {}) if laufend else {}
    daten = (schritte.get("pruefen") or {}).get("daten") or {}
    if (daten.get("system") or system) != "hyprland":
        return None
    e = schritte.get("hyprland") or {}
    if e.get("status") == "fertig" or (e.get("plan") and e["plan"].get("system") != "hyprland"):
        return None
    v = verweis_auf_weg(HYPR)
    liste = [v] if v else _hypr_wartet(hypr_befund())
    return (liste, laufend) if liste else None


def hypr_vorab_sicher(system):
    """hypr_verweis_vorab ohne Absturz (Prüfung zu 3.2 vom 13.12.2026, Befund 1): Seit 0.8 Nr. 161 (2) liest der Halt unter
    Hyprland vor der Sperre die Dateien unter ~/.config/hypr, environment.d und systemd/user (hypr_befund). Ein Lesefehler
    dort wird zum Halt mit 1 statt zu einem Traceback. → (Ergebnis von hypr_verweis_vorab, Fehlertext oder None)."""
    try:
        return hypr_verweis_vorab(system), None
    except OSError as fehler:
        return None, "%s: %s – Ursache beheben, dann nochmals «alpe umzug»" % (
            fehler.strerror or fehler.__class__.__name__, zeige(fehler.filename) if fehler.filename else "?")


def hypr_verweis_meldung(liste):
    """Meldung zu hypr_verweis_vorab (T6 der Prüfung zu 3.1: der Grund vor dem Ausweg); nennt jeden Verweis der Liste
    (0.8 Nr. 161 (2))."""
    if isinstance(liste, str):
        liste = [liste]
    verweise = "; ".join("%s ist ein Verweis auf einen Ordner (→ %s)" % (zeige(v), os.readlink(v)) for v in liste)
    return ("%s – Schritt 7 «Hyprland» müsste dort schreiben, der Umzug schreibt nicht durch Verweise. Ausweg: %s "
            "auflösen (durch einen echten Ordner mit dem Inhalt ersetzen), dann nochmals «alpe umzug»"
            % (verweise, "den Verweis" if len(liste) == 1 else "die Verweise"))


def hyprland_probe(ctx):
    if _system(ctx) != "hyprland":
        return ["kein Hyprland – nichts zu tun"]
    # P3, Pb: dieselbe Liste wie im Lauf; seit 0.8 Nr. 161 (2) hält der Lauf an ihr vorab – genannt wird der Halt nur, wenn
    # der Lauf wirklich hält (nicht bei fertigem Schritt 7), bei einer angefangenen Generation ohne «Schritt 1» (Prüfung zu
    # 3.2 vom 13.12.2026, Befund 2); ein Lesefehler wird zum Halt mit 1 wie im Lauf (Befund 1)
    hv, hfehler = hypr_vorab_sicher(ctx["befund"]["system"])
    if hfehler:
        return ["hält an (Rückgabewert 1): " + hfehler]
    zeilen = []
    for v in (hv[0] if hv else []):
        zeilen.append(("hält vor jeder Änderung an (Rückgabewert 4) – " if hv[1]
                       else "hält schon in Schritt 1 an (Rückgabewert 4) – ") + verweis_meldung(v))
    try:
        bf = hypr_befund()
    except OSError as fehler:
        grund = "%s: %s – Ursache beheben, dann nochmals «alpe umzug»" % (
            fehler.strerror or fehler.__class__.__name__, zeige(fehler.filename) if fehler.filename else "?")
        # Prüfung zu 3.2N, Befund 2: hält der Lauf schon am Verweis (4), bleibt das die Aussage; ein Lesefehler hinter dem
        # Verweis (~/.config/hypr selbst ein Verweis – der Halt las dort nichts) ist dann nur ein Hinweis für danach
        return zeilen + ["danach: " + grund] if hv else ["hält an (Rückgabewert 1): " + grund]
    for e in bf["kopien"]:
        zeilen.append({"neu": "~/%s → ~/%s", "gleich": "~/%s = ~/%s (schon gleich)",
                       "ersetzen": "~/%s → ~/%s (die Datei von 1.1 geht als *.vor-umzug daneben)",
                       "bleibt": "~/%s: ~/%s bleibt (erzeugt bzw. %s)"}[e["fall"]]
                      % ((e["quelle"], e["ziel"]) + ((e.get("grund", "von 1.1"),) if e["fall"] == "bleibt" else ())))
        if e["fall"] in ("neu", "ersetzen"):
            zeilen += ["    in ~/%s: «%s» → «%s»" % (e["ziel"], a.strip(), n.strip()) for a, n in e.get("zeilen", [])]
    for u in bf["umschreiben"]:
        for alt, neu in u["ersetzungen"]:
            zeilen.append("~/%s: «%s» → «%s» (Sicherung *.vor-alpe-1.1)" % (u["datei"], alt.strip(), neu.strip()))
    if bf["alpe_conf"]:
        zeilen.append("~/%s: Umlenkung wird entfernt (im Archiv)" % rel(HYPR_ALPE_CONF))
    if bf["aelteste"]:
        zeilen.append("älteste hyprland.lua vor Alpe: ~/%s (bleibt, ins Protokoll)" % bf["aelteste"])
    zeilen += ["Hinweis: %s" % _quelle_text(h, ctx) for h in bf["hinweise"]]     # N4
    return zeilen or ["nichts umzuschreiben"]


def _quelle_text(text, ctx):
    """Auflage K-d der Prüfung zu Teil 3 des Nachtlaufs vom 10.12.2026: in den Hinweisen des Schritts «Hyprland» (etwa
    «Start der Shell von 1.0 → «alpe start» (1.0 startete ohne systemd)») heisst die Quelle nach einem Umzug von DMS
    «DMS» – dort gibt es keine Alpe 1.0, jedes «1.0» meint die Shell, von der umgezogen wird."""
    # Auflage K-g der Prüfung zu adf9c6c: nur die eigenen Wendungen – Zeilen des Nutzers und Pfade in den Hinweisen bleiben
    # unverändert (eine Zeile mit «1.0», etwa eine Skalierung, darf nicht verfälscht werden)
    if not von_dms(ctx):
        return text
    for alt, neu in (("Start der Shell von 1.0", "Start der Shell von DMS"),
                     ("(1.0 startete ohne systemd)", "(DMS startete ohne systemd)")):
        text = text.replace(alt, neu)
    return text


def hyprland_aus(ctx):
    """F1.8a: erst geplant ins Protokoll, dann ausgeführt (fortsetzbar)."""
    protokoll, ordner = ctx["protokoll"], ctx["ordner"]
    eintrag = protokoll["schritte"].setdefault("hyprland", {})
    plan = eintrag.get("plan")
    if plan is None:
        if _system(ctx) != "hyprland":
            eintrag["plan"] = {"system": _system(ctx)}
            schreibe_protokoll(ordner, protokoll)
            return {"system": _system(ctx)}
        bf = hypr_befund()
        # nie durch einen Ordner-Verweis schreiben (Nr. 153 (5); N6): hypr/, hypr/alpe/ und jeder Zielordner darunter
        verweise = _hypr_wartet(bf)
        if verweise:
            raise SchrittWartet("wartet – " + "\n    ".join(verweis_meldung(v) for v in verweise), "Verweis")
        plan = dict(bf, system="hyprland", alpe_conf_status="geplant")
        eintrag["plan"] = plan
        schreibe_protokoll(ordner, protokoll)
    if plan.get("system") != "hyprland":
        return {"system": plan.get("system")}
    if plan["aelteste"]:
        print("    älteste hyprland.lua vor Alpe: ~/%s" % plan["aelteste"])
    for h in plan.get("hinweise", []):
        print("    Hinweis: %s" % _quelle_text(h, ctx))      # N4
    for o in plan["ordner_neu"]:
        _ordner_anlegen(os.path.join(HOME, o), [])        # im Protokoll (ordner_neu)
    for e in plan["kopien"]:
        if e["status"] != "geplant":
            continue
        q, z = os.path.join(HOME, e["quelle"]), os.path.join(HOME, e["ziel"])
        if ist_geschuetzt(z) or ist_geschuetzt(os.path.realpath(os.path.dirname(z))):
            raise SchrittFehler("Schutzliste: %s wird nicht geschrieben" % zeige(z))
        if e["fall"] == "neu":
            if e["art"] == "verweis":
                angelegt = _verweis_exklusiv(e["verweis"], z)
            else:
                angelegt = _hypr_neu_anlegen(q, z, _hypr_daten(q, plan))
            if not angelegt and not _hypr_gleich(z, e):
                raise SchrittFehler("%s entstand zwischen Planen und Kopieren – nicht überschrieben" % zeige(z))
        elif e["fall"] == "ersetzen":
            if not os.path.lexists(z + ".vor-umzug"):
                if not _hypr_gleich(z, e) and os.path.isfile(z) and _sha256(z) != e["sha256_vorher"]:
                    raise SchrittFehler("%s wurde zwischen Planen und Kopieren geändert – nicht ersetzt" % zeige(z))
                sicherung_anlegen(z, z + ".vor-umzug")
            if not _hypr_gleich(z, e):
                daten_10 = _hypr_daten(q, plan)
                _zurueck_ersetzen(z, lambda _alt, d=daten_10: d, "des Umzugs")
            print("    ~/%s: die Fassung von %s gewinnt, die von 1.1 liegt unter %s.vor-umzug"
                  % (e["ziel"], "DMS" if von_dms(ctx) else "1.0", os.path.basename(z)))   # Teil 5 vom 11.12.2026
        e["status"] = "fertig"
        schreibe_protokoll(ordner, protokoll)
        abbruchstelle("nach %s" % e["ziel"])
    for u in plan["umschreiben"]:
        if u["status"] != "geplant":
            continue
        p = os.path.join(HOME, u["datei"])
        for _versuch in range(3):
            # wie R3 in «Einbindungen»: ändert ein anderes Programm die Datei zwischen Lesen und Ersetzen, liefert
            # _ersetze_bytes False – neu lesen; nach drei Versuchen anhalten (fortsetzbar), nie «fertig» melden
            with open(p, "rb") as handle:
                alt = handle.read()
            zeilen = _hypr_zeilen(alt) or []
            neu = "\n".join(_ersetze_zeile(z, u["ersetzungen"]) for z in zeilen).encode("utf-8")
            if not zeilen or neu == alt:
                break
            if "sicherung" not in u:
                u["sicherung"] = None if os.path.lexists(p + ".vor-alpe-1.1") else rel(p + ".vor-alpe-1.1")
                schreibe_protokoll(ordner, protokoll)
            if u["sicherung"]:
                sicherung_anlegen(p, p + ".vor-alpe-1.1")
            if _ersetze_bytes(p, alt, neu):
                break
        else:
            raise SchrittFehler("~/%s wurde während des Umschreibens mehrfach geändert – nichts ersetzt; danach nochmals "
                                "«alpe umzug»" % u["datei"])
        u["status"] = "fertig"
        schreibe_protokoll(ordner, protokoll)
        for z_alt, z_neu in u["ersetzungen"]:
            print("    ~/%s: «%s» → «%s»" % (u["datei"], z_alt.strip(), z_neu.strip()))
    if plan["alpe_conf"] and plan["alpe_conf_status"] == "geplant":
        if os.path.isfile(HYPR_ALPE_CONF) and not os.path.islink(HYPR_ALPE_CONF):
            if not _im_archiv(os.path.join(ordner, "sicherung.tar.gz"), HYPR_ALPE_CONF):
                raise SchrittFehler("%s fehlt im Archiv – nicht entfernt" % zeige(HYPR_ALPE_CONF))
            os.remove(HYPR_ALPE_CONF)
            ordner_sync(HYPR)
        plan["alpe_conf_status"] = "entfernt"
        schreibe_protokoll(ordner, protokoll)
        print("    ~/%s entfernt (im Archiv)" % rel(HYPR_ALPE_CONF))
    return {"kopiert": len([e for e in plan["kopien"] if e["fall"] in ("neu", "ersetzen")]),
            "umgeschrieben": len(plan["umschreiben"]), "aelteste": plan["aelteste"]}


def _hypr_gleich(pfad, e):
    if e["art"] == "verweis":
        return os.path.islink(pfad) and os.readlink(pfad) == e["verweis"]
    return os.path.isfile(pfad) and not os.path.islink(pfad) and _sha256(pfad) == e["sha256"]


def _regeln_zurueck(ctx, e):
    """7.7 (F1.8b): eigene Fensterregeln, die nach dem Umzug in hypr/alpe/windowrules.lua geändert oder angelegt wurden,
    kommen im aktuellen Stand zurück nach hypr/dms/windowrules.lua (ALPE-RULE → DMS-RULE samt IDs), nicht aus der
    Sicherung – so behält 1.0 sie. Die Datei von 1.0 geht vorher als *.vor-alpe-1.1 daneben, wenn es sie nicht gibt
    (im Protokoll, bevor sie entsteht). Die geänderte Kopie bleibt und wird genannt."""
    z, q = os.path.join(HOME, e["ziel"]), os.path.join(HOME, e["quelle"])
    if not os.path.isfile(q) or os.path.islink(q) or ist_geschuetzt(q):
        print("    ~/%s fehlt oder ist ein Verweis – Regeln von ~/%s nicht zurückgeschrieben" % (e["quelle"], e["ziel"]))
        return
    with open(z, "rb") as handle:
        zeilen = _hypr_zeilen(handle.read())
    if zeilen is None:
        return
    ziel_daten = "\n".join(regeln_zurueck(x) for x in zeilen).encode("utf-8")
    with open(q, "rb") as handle:
        jetzt = handle.read()
    if jetzt == ziel_daten:
        return
    if "regeln_sicherung" not in e:
        e["regeln_sicherung"] = None if os.path.lexists(q + ".vor-alpe-1.1") else rel(q + ".vor-alpe-1.1")
        schreibe_protokoll(ctx["ordner"], ctx["protokoll"])
    if e["regeln_sicherung"]:
        sicherung_reste_entfernen(q + ".vor-alpe-1.1")
        sicherung_anlegen(q, q + ".vor-alpe-1.1")
    if _zurueck_ersetzen(q, lambda _alt: ziel_daten):
        print("    ~/%s: Regeln im aktuellen Stand zurück für %s (aus ~/%s)"
              % (e["quelle"], "DMS" if von_dms(ctx) else "1.0", e["ziel"]))          # Teil 5 vom 11.12.2026


def hyprland_zurueck(ctx):
    """Rückweg im aktuellen Stand: umgeschriebene Zeilen zurück (nur, solange sie genau so stehen), Kopien weg (nur
    unveränderte), ersetzte Dateien aus ihrer *.vor-umzug zurück (nur, solange die Fassung des Umzugs gilt; die
    *.vor-umzug bleibt, 7.7), neu angelegte leere Ordner weg, hypr/alpe.conf aus dem Archiv."""
    plan = ctx["protokoll"]["schritte"].get("hyprland", {}).get("plan") or {}
    if plan.get("system") != "hyprland":
        return
    for u in reversed(plan.get("umschreiben", [])):
        p = os.path.join(HOME, u["datei"])
        _eigene_reste(p)
        if u.get("sicherung"):
            sicherung_reste_entfernen(p + ".vor-alpe-1.1")
        if not os.path.isfile(p):
            continue
        rueck = [[neu, alt] for alt, neu in u["ersetzungen"]]
        with open(p, "rb") as handle:
            if _hypr_zeilen(handle.read()) is None:
                print("    ~/%s ist nicht mehr UTF-8 – bleibt" % u["datei"])
                continue

        def zurueck_daten(alt, rueck=rueck):
            zeilen = _hypr_zeilen(alt)
            return None if zeilen is None else "\n".join(_ersetze_zeile(z, rueck) for z in zeilen).encode("utf-8")
        if _zurueck_ersetzen(p, zurueck_daten):
            print("    ~/%s: Zeilen wie vor dem Umzug" % u["datei"])
    for e in reversed(plan.get("kopien", [])):
        z = os.path.join(HOME, e["ziel"])
        if os.path.isdir(os.path.dirname(z)):
            _eigene_reste(z)
            if e["fall"] == "ersetzen":
                sicherung_reste_entfernen(z + ".vor-umzug")
        if (os.path.basename(z) == "windowrules.lua" and e["fall"] in ("neu", "ersetzen") and e["art"] == "datei"
                and os.path.isfile(z) and not os.path.islink(z) and not _hypr_gleich(z, e)):
            _regeln_zurueck(ctx, e)
        if e["fall"] == "neu" and os.path.lexists(z):
            if _hypr_gleich(z, e):
                os.remove(z)
                abbruchstelle("nach dem Entfernen von %s" % e["ziel"])
            else:
                print("    nach dem Umzug geändert, bleibt: %s" % zeige(z))
        elif e["fall"] == "ersetzen" and os.path.isfile(z + ".vor-umzug") and _hypr_gleich(z, e):
            with open(z + ".vor-umzug", "rb") as b:
                fassung_11 = b.read()
            # nur, solange die Fassung des Umzugs gilt (bei einem fremden Schreiben zwischen Lesen und Ersetzen neu prüfen)
            if _zurueck_ersetzen(z, lambda alt, e=e, f=fassung_11: f if hashlib.sha256(alt).hexdigest() == e["sha256"]
                                 else None):
                print("    ~/%s: die Fassung von 1.1 zurück (aus %s.vor-umzug, die bleibt)"
                      % (e["ziel"], os.path.basename(z)))
            else:
                print("    ~/%s: nach dem Umzug geändert – bleibt, die Fassung von 1.1 liegt unter %s.vor-umzug"
                      % (e["ziel"], os.path.basename(z)))
    for o in sorted(plan.get("ordner_neu", []), key=len, reverse=True):
        try:
            os.rmdir(os.path.join(HOME, o))
        except OSError:
            pass
    if plan.get("alpe_conf_status") == "entfernt" and not os.path.lexists(HYPR_ALPE_CONF):
        aus_archiv(os.path.join(ctx["ordner"], "sicherung.tar.gz"), [rel(HYPR_ALPE_CONF)])
        print("    ~/%s aus dem Archiv zurück" % rel(HYPR_ALPE_CONF))


# --- Schritt «Einbindungen» (F1.9a: Verweise auf Ausgabedateien; Plan 7.6; 0.8 Nr. 48, 50, 59) ------------------------
# Je Programm wird die Einbindung auf den neuen Namen umgestellt – nur, wo die alte steht (Muster je Zeile), je Datei mit
# *.vor-alpe-1.1 (wenn es sie nicht gibt). Die Dateien unter den alten Namen bleiben (Nr. 59). Fehlt die neue
# Ausgabedatei noch (Alpe 1.1 hat noch keine Farben geschrieben), legt der Umzug sie vorher als Kopie der alten an, damit
# die Einbindung sofort trägt (eigene Wahl; 1.1 überschreibt sie beim nächsten Farbwechsel). Rückweg im aktuellen Stand.

# (Programm, Dateien relativ zu HOME (Muster), Zeilenfilter oder None, Paare alt → neu, Ausgabedateien (alt, neu))
EINBINDUNGEN = (
    ("GTK 3", (".config/gtk-3.0/gtk.css",), r'@import', (("dank-colors.css", "alpe-colors.css"),),
     ((".config/gtk-3.0/dank-colors.css", ".config/gtk-3.0/alpe-colors.css"),)),
    ("GTK 4", (".config/gtk-4.0/gtk.css",), r'@import', (("dank-colors.css", "alpe-colors.css"),),
     ((".config/gtk-4.0/dank-colors.css", ".config/gtk-4.0/alpe-colors.css"),)),
    ("kitty", (".config/kitty/*.conf",), r'^\s*(?:glob)?include\s',
     (("dank-theme.conf", "alpe-theme.conf"), ("dank-tabs.conf", "alpe-tabs.conf")),
     ((".config/kitty/dank-theme.conf", ".config/kitty/alpe-theme.conf"),
      (".config/kitty/dank-tabs.conf", ".config/kitty/alpe-tabs.conf"))),
    ("Alacritty", (".config/alacritty/alacritty.toml",), None, (("dank-theme.toml", "alpe-theme.toml"),),
     ((".config/alacritty/dank-theme.toml", ".config/alacritty/alpe-theme.toml"),)),
    ("foot", (".config/foot/foot.ini",), r'^\s*include\s*=', (("dank-colors.ini", "alpe-colors.ini"),),
     ((".config/foot/dank-colors.ini", ".config/foot/alpe-colors.ini"),)),
    ("Ghostty", (".config/ghostty/config",), r'^\s*theme\s*=', (("dankcolors", "alpecolors"),),
     ((".config/ghostty/themes/dankcolors", ".config/ghostty/themes/alpecolors"),)),
    ("WezTerm", (".config/wezterm/wezterm.lua", ".wezterm.lua"), r'color_scheme', (("dank-theme", "alpe-theme"),),
     ((".config/wezterm/colors/dank-theme.toml", ".config/wezterm/colors/alpe-theme.toml"),)),
    ("Equibop", (".config/equibop/settings/settings.json",), None, (("dank-discord.css", "alpe-discord.css"),),
     ((".config/equibop/themes/dank-discord.css", ".config/equibop/themes/alpe-discord.css"),)),
    ("Vesktop", (".config/vesktop/settings/settings.json",), None, (("dank-discord.css", "alpe-discord.css"),),
     ((".config/vesktop/themes/dank-discord.css", ".config/vesktop/themes/alpe-discord.css"),)),
    ("Vencord", (".config/Vencord/settings/settings.json",), None, (("dank-discord.css", "alpe-discord.css"),),
     ((".config/Vencord/themes/dank-discord.css", ".config/Vencord/themes/alpe-discord.css"),)),
    ("Standardprogramme", (".config/mimeapps.list",), None, (("dms-open.desktop", "alpe-open.desktop"),), ()),
    # --- F1.9b: Einbindungen mit Namen; die neuen Ausgabedateien tragen den Namen im Inhalt und werden beim Kopieren
    # umgeschrieben wie in core/internal/matugen/altnamen.go (Paare alt → neu, dort als (neu, alt) notiert)
    ("KDE-Farbschema", (".config/kdeglobals",), r'^\s*ColorScheme\s*=', None, None),
    ("qt5ct", (".config/qt5ct/qt5ct.conf",), r'^\s*color_scheme_path\s*=', None, None),
    ("qt6ct", (".config/qt6ct/qt6ct.conf",), r'^\s*color_scheme_path\s*=', None, None),
    ("Zed", (".config/zed/settings.json",), r'"(?:theme|light|dark)"',
     (("Dynamic Base16 DankShell", "Dynamic Base16 Alpe"), ("DankShell", "Alpe")),
     ((".config/zed/themes/dank-zed-theme.json", ".config/zed/themes/alpe-zed-theme.json",
       (("Dynamic Base16 DankShell", "Dynamic Base16 Alpe"), ('"name": "DankShell ', '"name": "Alpe '))),)),
    ("Emacs", (".config/emacs/init.el", ".config/emacs/early-init.el", ".emacs.d/init.el", ".emacs.d/early-init.el",
               ".emacs", ".emacs.el"), r'load-theme|custom-enabled-themes', (("dank-emacs", "alpe-emacs"),),
     ((".config/emacs/themes/dank-emacs-theme.el", ".config/emacs/themes/alpe-emacs-theme.el",
       (("dank-emacs", "alpe-emacs"),)),
      (".emacs.d/themes/dank-emacs-theme.el", ".emacs.d/themes/alpe-emacs-theme.el", (("dank-emacs", "alpe-emacs"),)))),
    ("fcitx5", (".config/fcitx5/conf/classicui.conf",), r'^\s*(?:Dark)?Theme\s*=', (("dms", "alpe"),),
     ((".local/share/fcitx5/themes/dms/theme.conf", ".local/share/fcitx5/themes/alpe/theme.conf",
       (("Name=DMS", "Name=Alpe"),)),
      (".local/share/fcitx5/themes/dms/panel.svg", ".local/share/fcitx5/themes/alpe/panel.svg"),
      (".local/share/fcitx5/themes/dms/highlight.svg", ".local/share/fcitx5/themes/alpe/highlight.svg"))),
    # Nr. 47: eigene matugen-Vorlagen – config.toml und die dort genannten Vorlagen (Kommentarzeilen auch, sie sind Ausgabe)
    # C2 zu F1.9c: matugen liegt unter XDG_CONFIG_HOME (die Shell gibt dem Dienst StandardPaths.ConfigLocation) – absolute
    # Muster unter KONF (einbindung_pfade nimmt sie, wie sie sind)
    ("matugen", (os.path.join(glob.escape(KONF), "matugen", "config.toml"),), None,
     ((re.compile(r'(\{\{\s*)dank16term\.'), r'\1palette16term.'), (re.compile(r'(\{\{\s*)dank16\.'), r'\1palette16.')),
     (), {"kommentare": True, "vorlagen": True,
          # F1.9c (Nr. 154 (10), B3): auch die Vorlagen, die eigene Konfigurationen unter matugen/dms/configs nennen
          # (1.0 hängt sie an, 1.1 liest matugen/alpe/configs); die Konfigurationen selbst bleiben unverändert
          "vorlagen_auch": (os.path.join(glob.escape(KONF), "matugen", "dms", "configs", "*.toml"),)}),
    # Autostart: Abhängigkeiten anderer Units auf die Shell von 1.0 (nicht deren eigene Unit und Drop-ins, F1.7)
    ("Autostart", (".config/systemd/user/*.service.d/*.conf", ".config/systemd/user/*.service"),
     r'^\s*(?:After|Before|Wants|Requires|Requisite|BindsTo|PartOf|Upholds)\s*=', (("dms.service", "alpe.service"),), (),
     {"ohne": r'/(?:dms|alpe)\.service(?:\.d/|$)'}),
)
# KDE-Farbschema und qt5ct/qt6ct: dieselben Paare und Ausgabedateien (altnamen.go, color-schemes)
_FS_PAARE = (("DankMatugenLight", "AlpeMatugenLight"), ("DankMatugenDark", "AlpeMatugenDark"), ("DankMatugen", "AlpeMatugen"))
_FS_INHALT = (("Name=Dank Shell (matugen)", "Name=Alpe (matugen)"), ("DankMatugen", "AlpeMatugen"))
_FS_AUSGABEN = tuple((".local/share/color-schemes/%s.colors" % a, ".local/share/color-schemes/%s.colors" % n, _FS_INHALT)
                     for a, n in (("DankMatugen", "AlpeMatugen"), ("DankMatugenLight", "AlpeMatugenLight"),
                                  ("DankMatugenDark", "AlpeMatugenDark")))
EINBINDUNGEN = tuple((e[0], e[1], e[2], _FS_PAARE if e[3] is None else e[3], _FS_AUSGABEN if e[4] is None else e[4])
                     + tuple(e[5:]) for e in EINBINDUNGEN)


# Nr. 155 (8): alle «.config/»-Muster und Ausgabedateien relativ zu XDG_CONFIG_HOME (dort schreibt 1.0 die Ausgabedateien
# und liest jedes Programm seine Konfiguration); die Ausnahmen mit festem HOME (~/.wezterm.lua, ~/.emacs*, ~/.emacs.d)
# bleiben. Muster werden absolut unter KONF (glob-sicher), Ausgabedateien relativ zu HOME wie bisher (rel; ausserhalb
# von HOME absolut – dann hält der volle Umzug ohnehin in Schritt 1 an, Nr. 155 (7)).
def _konf_muster(m):
    return os.path.join(glob.escape(KONF), m[len(".config/"):]) if m.startswith(".config/") else m


def _konf_ausgabe(a):
    if not a[0].startswith(".config/"):
        return a
    return (rel(os.path.join(KONF, a[0][len(".config/"):])), rel(os.path.join(KONF, a[1][len(".config/"):]))) \
        + tuple(a[2:])


EINBINDUNGEN = tuple((e[0], tuple(_konf_muster(m) for m in e[1]), e[2], e[3], tuple(_konf_ausgabe(a) for a in e[4]))
                     + tuple(e[5:]) for e in EINBINDUNGEN)
# R1 zu F1.9b: Rückweg der Einträge mit Namen im aktuellen Stand – Namen von Alpe → Namen von 1.0 auf den gefilterten
# Zeilen (Zed: nur die Themennamen aus shell/matugen/templates/alpe-zed.json, die längsten zuerst)
EINBINDUNGEN_RUECK = {e[0]: (e[2], tuple((n, a) for a, n in e[3])) for e in EINBINDUNGEN
                      if e[0] in ("KDE-Farbschema", "qt5ct", "qt6ct", "Emacs", "fcitx5")}
EINBINDUNGEN_RUECK["Zed"] = (r'"(?:theme|light|dark)"', tuple(
    ("Alpe" + s, "DankShell" + s) for s in (" Dark Transparent", " Light Transparent", " Dark", " Light"))
    + (("Dynamic Base16 Alpe", "Dynamic Base16 DankShell"),))


def _token(alt):
    return re.compile(r'(?<![\w.\-])%s(?![\w\-])' % re.escape(alt))


def einbindung_zeile_neu(zeile, filt, paare, kommentare=False):
    """Eine Zeile mit der alten Einbindung → neue (nur Zeilen, die zum Filter passen; Kommentare bleiben, ausser
    KOMMENTARE – in matugen-Vorlagen sind auch Kommentarzeilen Ausgabe). Ein Paar ist (Name, Name) – ganzer Name – oder
    (Muster, Ersatz)."""
    if (not kommentare and zeile.lstrip().startswith(("#", ";", "--", "//"))) or (filt and not re.search(filt, zeile)):
        return zeile
    for alt, neu in paare:
        zeile = alt.sub(neu, zeile) if isinstance(alt, re.Pattern) else _token(alt).sub(neu, zeile)
    return zeile


def _matugen_vorlagen(konfig):
    """Nr. 47: die in einer matugen-Konfiguration KONFIG genannten Vorlagen (input_path, ~ und relativ zum Ordner von
    KONFIG aufgelöst) – für config.toml und, seit F1.9c, für jede *.toml unter matugen/dms/configs (beide unter
    XDG_CONFIG_HOME)."""
    aus = []
    for m in re.finditer(r'^\s*input_path\s*=\s*["\']([^"\']+)["\']', _lies(konfig), re.M):
        p = HOME + m.group(1)[1:] if m.group(1).startswith("~/") else m.group(1)
        if not os.path.isabs(p):
            p = os.path.join(os.path.dirname(konfig), p)
        p = os.path.normpath(p)
        if (p == HOME or p.startswith(HOME + os.sep)) and p not in aus:
            aus.append(p)
    return aus


# F1.9c: 1.0 hängt *.toml aus <ConfigDir>/matugen/dms/configs an (matugen.go:729 von 1.0), 1.1 liest
# <ConfigDir>/matugen/alpe/configs (core/internal/matugen/matugen.go); ConfigDir ist XDG_CONFIG_HOME (C2 zu F1.9c)
MATUGEN_KONFIG_ALT = os.path.join(KONF, "matugen", "dms", "configs")
MATUGEN_KONFIG_NEU = os.path.join(KONF, "matugen", "alpe", "configs")


def _h(r):
    """Ein Pfad aus dem Protokoll (relativ zu HOME oder, ausserhalb von HOME, absolut) für die Ausgabe."""
    return zeige(os.path.join(HOME, r))


def _matugen_konfig_daten(daten):
    """F1.9c: Inhalt einer eigenen matugen-Konfiguration für 1.1 – dank16 → palette16 nach Nr. 47 (dieselben Muster
    wie für config.toml, auch in Kommentarzeilen); Bytes, die kein UTF-8 sind, bleiben unverändert."""
    paare = [e for e in EINBINDUNGEN if e[0] == "matugen"][0][3]
    try:
        text = daten.decode("utf-8")
    except UnicodeDecodeError:
        return daten
    for alt, neu in paare:
        text = alt.sub(neu, text)
    return text.encode("utf-8")


def _matugen_konfigs(neue, geplant_neu, hinweise):
    """F1.9c (0.8 Nr. 154 (10), B3 (a)): jede eigene Konfiguration <XDG_CONFIG_HOME>/matugen/dms/configs/*.toml als
    Kopie nach <XDG_CONFIG_HOME>/matugen/alpe/configs/ (dank16 → palette16); eine Datei, die es dort schon gibt, bleibt
    (Fassung von 1.1, genannt). Die Vorlagen, die sie nennen, schreibt der Eintrag «matugen» um (vorlagen_auch)."""
    try:
        namen = sorted(n for n in os.listdir(MATUGEN_KONFIG_ALT) if n.endswith(".toml"))
    except (FileNotFoundError, NotADirectoryError):
        return
    for n in namen:
        q, z = os.path.join(MATUGEN_KONFIG_ALT, n), os.path.join(MATUGEN_KONFIG_NEU, n)
        if not os.path.isfile(q) or ist_geschuetzt(q):
            continue
        if os.path.lexists(z):
            hinweise.append("%s gibt es schon – bleibt (Fassung von 1.1); %s nicht übernommen" % (zeige(z), zeige(q)))
            continue
        with open(q, "rb") as handle:
            roh = handle.read()
        daten = _matugen_konfig_daten(roh)
        # «umgeschrieben»: kam dank16 vor (Prüfung zu 2b2b588 – nur dann nennt «Einbindungen» die Hinweiszeile zu palette16)
        e = {"quelle": rel(q), "ziel": rel(z), "sha256": hashlib.sha256(daten).hexdigest(), "status": "geplant",
             "art": "matugen_konfig", "umgeschrieben": daten != roh}
        o, ordner_neu = os.path.dirname(z), []
        while not os.path.isdir(o) and (o + os.sep).startswith(HOME + os.sep):
            ordner_neu.insert(0, rel(o))
            o = os.path.dirname(o)
        if ordner_neu:
            e["ordner_neu"] = ordner_neu
        neue.append(e)
        geplant_neu.add(rel(z))


def _alpe_open_da():
    """Liefert das Paket alpe-open.desktop (Plan 6.1)? Gesucht wie von xdg: ~/.local/share/applications, XDG_DATA_DIRS."""
    orte = [os.path.join(DATEN, "applications")] + [os.path.join(d, "applications") for d in
                                                     (os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share").split(":") if d]
    return any(os.path.isfile(os.path.join(o, "alpe-open.desktop")) for o in orte)


def einbindung_pfade(eintrag):
    """Die Dateien, die ein Eintrag aus EINBINDUNGEN umschreiben kann: seine Muster unter HOME, bei «vorlagen» die in
    config.toml genannten Vorlagen, ohne die Schutzliste und ohne «ohne». Für den Schritt und für die Sicherung
    (archiv_quellen), damit der Schritt keine Datei umschreibt, die nicht im Archiv liegt."""
    muster = eintrag[1]
    opts = eintrag[5] if len(eintrag) > 5 else {}
    pfade = sorted({p for m in muster for p in glob.glob(os.path.join(glob.escape(HOME), m))})
    if opts.get("vorlagen"):                              # F1.9b, Nr. 47: die in config.toml genannten Vorlagen
        konfigs = list(pfade) + sorted({p for m in opts.get("vorlagen_auch", ())       # F1.9c
                                        for p in glob.glob(os.path.join(glob.escape(HOME), m))
                                        if os.path.isfile(p) and not ist_geschuetzt(p)})
        for k in konfigs:
            pfade += [v for v in _matugen_vorlagen(k) if v not in pfade]
    return [p for p in pfade if not ist_geschuetzt(p) and (os.path.isfile(p) or os.path.islink(p))
            and not (opts.get("ohne") and re.search(opts["ohne"], p))]


def _einbindung_noetig(p, filt, paare, opts):
    """Nur lesend: hätte die Datei P eine alte Einbindung (UTF-8 vorausgesetzt)?"""
    with open(p, "rb") as handle:
        zeilen = _hypr_zeilen(handle.read()) or []
    return any(einbindung_zeile_neu(z, filt, paare, opts.get("kommentare", False)) != z for z in zeilen)


def einbindungen_befund():
    """Nur lesend: je Datei die Ersetzungen, die nötigen neuen Ausgabedateien (als Kopie der alten), GTK-Verweise und
    Hinweise."""
    dateien, neue, links, hinweise = [], [], [], []
    geplant_neu = set()
    for eintrag in EINBINDUNGEN:
        programm, _muster, filt, paare, ausgaben = eintrag[:5]
        opts = eintrag[5] if len(eintrag) > 5 else {}
        for p in einbindung_pfade(eintrag):
            if os.path.islink(p) and programm.startswith("GTK") and os.path.basename(os.readlink(p)) == paare[0][0]:
                # gtk.css als Verweis auf die Farbdatei (Plan 7.6): die neue Datei liegt neben dem wirklichen Ziel des
                # Verweises; umgestellt wird nur, wenn sie danach da ist (Prüfer zu F1.9a, Befund 4)
                ziel = os.path.join(os.path.dirname(os.readlink(p)), paare[0][1])
                alt_abs = os.path.normpath(os.path.join(os.path.dirname(p), os.readlink(p)))
                neu_abs = os.path.normpath(os.path.join(os.path.dirname(p), ziel))
                if os.path.dirname(alt_abs) not in (os.path.join(KONF, "gtk-3.0"), os.path.join(KONF, "gtk-4.0")):
                    # Nr. 154 (9), B2 (b): zeigt gtk.css in einen fremden Ordner (keiner, in den 1.0 schreibt), bleibt
                    # der Verweis, wie er ist – nur genannt; der Umzug legt dort keine Kopie an
                    hinweise.append("~/%s: Verweis auf %s in einem fremden Ordner – nicht umgestellt; von Hand auf %s "
                                    "umstellen, wenn Alpe 1.1 die Farben liefern soll (%s)"
                                    % (rel(p), os.readlink(p), paare[0][1],
                                       zeige(os.path.join(KONF, os.path.basename(os.path.dirname(p)), paare[0][1]))))
                    continue
                if in_git_baum_10(neu_abs):
                    hinweise.append("~/%s: Verweis auf %s in einem Git-Arbeitsbaum von 1.0 – nicht umgestellt"
                                    % (rel(p), os.readlink(p)))
                    continue
                if not os.path.lexists(neu_abs) and rel(neu_abs) not in geplant_neu:
                    if os.path.isfile(alt_abs) and not ist_geschuetzt(neu_abs) and not os.path.isabs(rel(neu_abs)):
                        _einbindung_neue(((rel(alt_abs), rel(neu_abs)),), neue, geplant_neu, hinweise)
                    else:
                        hinweise.append("~/%s: Verweis auf %s bleibt (%s fehlt, nicht anlegbar)" % (rel(p), os.readlink(p), ziel))
                        continue
                links.append({"datei": rel(p), "vorher": os.readlink(p), "nachher": ziel, "status": "geplant"})
                continue
            if not os.path.exists(p):
                continue
            if in_git_baum_10(p):
                # Nr. 154 (10), B4 (b): nie in ~/dux-shell, ~/alpe oder einen anderen Git-Arbeitsbaum, aus dem 1.0 lief
                # (etwa eine matugen-Vorlage, auf die die eigene config.toml zeigt) – nur genannt
                if _einbindung_noetig(p, filt, paare, opts):
                    hinweise.append("%s liegt in einem Git-Arbeitsbaum von 1.0 – nicht umgeschrieben (%s)"
                                    % (zeige(p), programm))
                continue
            with open(p, "rb") as handle:
                zeilen = _hypr_zeilen(handle.read())
            if zeilen is None:
                hinweise.append("~/%s ist kein UTF-8 – nicht umgeschrieben (%s)" % (rel(p), programm))     # Befund 5
                continue
            ersetzungen = []
            for z in zeilen:
                n = einbindung_zeile_neu(z, filt, paare, opts.get("kommentare", False))
                if n != z and [z, n] not in ersetzungen:
                    ersetzungen.append([z, n])
            if not ersetzungen:
                continue
            if programm == "Standardprogramme" and not _alpe_open_da():
                hinweise.append("~/%s: alpe-open.desktop nicht gefunden – bleibt (kommt mit dem Paket alpe-shell)" % rel(p))
                continue
            if os.path.islink(p):
                hinweise.append("~/%s ist ein Verweis (auf %s) – nicht umgeschrieben; von Hand: %s"
                                % (rel(p), os.readlink(p), "; ".join("«%s» → «%s»" % (a.strip(), n.strip())
                                                                     for a, n in ersetzungen)))
                continue
            # F1.13 d): der Hinweis auf eine fehlende Farbdatei nur, wenn eine umgeschriebene Zeile sie nennt
            _einbindung_neue(ausgaben, neue, geplant_neu, hinweise, genannt=("\n".join(a for a, _n in ersetzungen), paare))
            dateien.append({"programm": programm, "datei": rel(p), "ersetzungen": ersetzungen, "status": "geplant"})
    _matugen_konfigs(neue, geplant_neu, hinweise)       # F1.9c
    return {"dateien": dateien, "neue": neue, "links": links, "hinweise": hinweise}


def _einbindung_inhalt(daten, inhalt):
    """F1.9b: der Name im Inhalt der Kopie, wie altnamen.go ihn umschreibt (Paare alt → neu, der Reihe nach)."""
    for a, n in inhalt or ():
        daten = daten.replace(a.encode("utf-8"), n.encode("utf-8"))
    return daten


def _farbdatei_genannt(alt, text, paare):
    """F1.13 d): Nennt der Text der alten Einbindungszeilen die Ausgabedatei ALT? Ihr Name in der Einbindung ist einer
    der alten Namen der Paare, der die Datei bezeichnet: Dateiname, Stamm, «<Name>-theme» (Emacs) oder ihr Ordner
    (fcitx5). Bezeichnet keiner sie (etwa Zed: Themenname statt Dateiname), gilt sie als genannt – der Hinweis bleibt."""
    b = os.path.basename(alt)
    stamm, ordner = os.path.splitext(b)[0], os.path.basename(os.path.dirname(alt))
    namen = [a for a, _n in paare if isinstance(a, str) and (a in (b, stamm, ordner) or stamm == a + "-theme")]
    return not namen or any(_token(a).search(text) for a in namen)


def _einbindung_neue(ausgaben, neue, geplant_neu, hinweise, genannt=None):
    """Neue Ausgabedateien als Kopie der alten planen. Fehlt eine alte Datei, ein Hinweis – mit GENANNT (Text der
    umgeschriebenen Zeilen, Paare der Einbindung) nur, wenn die Einbindung die Datei nennt (F1.13 d)."""
    fehlend, da = [], set()
    for ausgabe in ausgaben:
        alt, neu = ausgabe[:2]
        inhalt = ausgabe[2] if len(ausgabe) > 2 else ()
        a, n = os.path.join(HOME, alt), os.path.join(HOME, neu)
        if neu in geplant_neu or os.path.lexists(n):
            da.add(os.path.basename(neu))
            continue
        if os.path.isfile(a):
            geplant_neu.add(neu)
            da.add(os.path.basename(neu))
            with open(a, "rb") as handle:
                daten = _einbindung_inhalt(handle.read(), inhalt)
            e = {"quelle": alt, "ziel": neu, "sha256": hashlib.sha256(daten).hexdigest(), "status": "geplant"}
            if inhalt:
                e["inhalt"] = [list(x) for x in inhalt]
            o, ordner_neu = os.path.dirname(n), []                 # F1.9b: etwa fcitx5/themes/alpe/
            while not os.path.isdir(o) and (o + os.sep).startswith(HOME + os.sep):
                ordner_neu.insert(0, rel(o))
                o = os.path.dirname(o)
            if ordner_neu:
                e["ordner_neu"] = ordner_neu
            neue.append(e)
        else:
            fehlend.append((neu, alt))
    for neu, alt in fehlend:
        if genannt is not None and not _farbdatei_genannt(alt, *genannt):
            continue                                      # F1.13 d): die Einbindung nennt diese Datei nicht
        if os.path.basename(neu) not in da:               # zwei mögliche Orte (Emacs): nur nennen, wenn keiner trägt
            hinweise.append("~/%s fehlt, ~/%s auch – Alpe 1.1 schreibt sie beim nächsten Farbwechsel" % (neu, alt))
            da.add(os.path.basename(neu))


def _einbindungen_wege(bf):
    return sorted({os.path.dirname(os.path.join(HOME, d["datei"])) for d in bf["dateien"] + bf["links"]}
                  | {os.path.dirname(os.path.join(HOME, e["ziel"])) for e in bf["neue"]})


def einbindungen_probe(ctx):
    bf = einbindungen_befund()
    zeilen = ["wartet – " + verweis_meldung(v) for v in sorted({v for v in map(verweis_auf_weg, _einbindungen_wege(bf)) if v})]
    for e in bf["neue"]:
        if e.get("art") == "matugen_konfig":
            zeilen.append("matugen, %s: eigene Konfiguration von 1.0 als Kopie von %s angelegt (dank16 → palette16)"
                          % (_h(e["ziel"]), _h(e["quelle"])))
        else:
            zeilen.append("~/%s fehlt – als Kopie von ~/%s angelegt (Alpe 1.1 überschreibt sie)" % (e["ziel"], e["quelle"]))
    for d in bf["dateien"]:
        for a, n in d["ersetzungen"]:
            zeilen.append("%s, %s: «%s» → «%s» (Sicherung *.vor-alpe-1.1)" % (d["programm"], _h(d["datei"]), a.strip(),
                                                                                  n.strip()))
    for l in bf["links"]:
        zeilen.append("~/%s: Verweis %s → %s" % (l["datei"], l["vorher"], l["nachher"]))
    zeilen += ["Hinweis: %s" % h for h in bf["hinweise"]]
    # Plan 0.8 Nr. 156 (9), Weg (b): eine eigene Hinweiszeile, sobald «Einbindungen» dank16 → palette16 umschreibt
    if any(e.get("art") == "matugen_konfig" and e.get("umgeschrieben") for e in bf["neue"]) or any(
            "dank16" in a for d in bf["dateien"] for a, _n in d["ersetzungen"]):
        zeilen.append("Hinweis: bis zum Neustart kennt eine noch laufende Alpe 1.0 nur «dank16» – die auf «palette16» "
                      "umgeschriebenen matugen-Vorlagen greifen erst mit Alpe 1.1")
    return zeilen or ["keine alten Einbindungen gefunden"]


def einbindungen_aus(ctx):
    """F1.9a: erst geplant ins Protokoll, dann ausgeführt (fortsetzbar): zuerst die neuen Ausgabedateien, dann die
    Einbindungen – eine Einbindung zeigt nie auf eine fehlende Datei."""
    protokoll, ordner = ctx["protokoll"], ctx["ordner"]
    eintrag = protokoll["schritte"].setdefault("einbindungen", {})
    plan = eintrag.get("plan")
    if plan is None:
        bf = einbindungen_befund()
        verweise = sorted({v for v in map(verweis_auf_weg, _einbindungen_wege(bf)) if v})
        if verweise:
            raise SchrittWartet("wartet – " + "\n    ".join(verweis_meldung(v) for v in verweise), "Verweis")
        plan = eintrag["plan"] = bf
        schreibe_protokoll(ordner, protokoll)
    for h in plan["hinweise"]:
        print("    Hinweis: %s" % h)
    for e in plan["neue"]:
        if e["status"] != "geplant":
            continue
        q, z = os.path.join(HOME, e["quelle"]), os.path.join(HOME, e["ziel"])
        if ist_geschuetzt(z):
            raise SchrittFehler("Schutzliste: %s wird nicht geschrieben" % zeige(z))
        konfig = e.get("art") == "matugen_konfig"           # F1.9c
        if os.path.lexists(z) and not _einbindung_gleich(z, e):
            # Qa: inzwischen von Alpe 1.1 geschrieben (etwa nach einem Abbruch und Neustart – «Dienste» ist da schon fertig)
            # – übernommen, nie überschrieben; der Rückweg lässt sie liegen
            e["status"] = "vorhanden"
            schreibe_protokoll(ordner, protokoll)
            print("    %s gibt es inzwischen – bleibt, keine Kopie" % _h(e["ziel"]) if konfig else
                  "    ~/%s inzwischen von Alpe 1.1 geschrieben – übernommen, keine Kopie" % e["ziel"])
            continue
        if not os.path.isfile(q):
            e["status"] = "fehlt"                         # Qa: die alte Datei ist inzwischen weg
            schreibe_protokoll(ordner, protokoll)
            print("    %s fehlt inzwischen – keine Kopie" % _h(e["quelle"]) if konfig else
                  "    ~/%s fehlt inzwischen – keine Kopie; Alpe 1.1 schreibt ~/%s beim nächsten Farbwechsel"
                  % (e["quelle"], e["ziel"]))
            continue
        with open(q, "rb") as handle:
            if konfig:
                daten = _matugen_konfig_daten(handle.read())
            else:
                daten = _einbindung_inhalt(handle.read(), e.get("inhalt"))     # F1.9b: Name im Inhalt wie altnamen.go
        for o in e.get("ordner_neu", []):
            _ordner_anlegen(os.path.join(HOME, o), [])        # im Protokoll (ordner_neu)
        if not _hypr_neu_anlegen(q, z, daten) and not _einbindung_gleich(z, e):
            raise SchrittFehler("%s entstand zwischen Planen und Kopieren – nicht überschrieben" % zeige(z))
        st = os.stat(z)
        e["ino"], e["mtime_ns"] = st.st_ino, st.st_mtime_ns     # «unverändert» misst der Rückweg daran (Befund 1)
        e["status"] = "fertig"
        schreibe_protokoll(ordner, protokoll)
        print("    %s%s als Kopie von %s angelegt%s" % ("matugen, " if konfig else "", _h(e["ziel"]), _h(e["quelle"]),
                                                    " (dank16 → palette16)" if konfig else ""))
    for d in plan["dateien"]:
        if d["status"] != "geplant":
            continue
        p = os.path.join(HOME, d["datei"])
        for _versuch in range(3):
            # R3: schreibt ein anderes Programm (etwa ein KConfig-Schreiber in kdeglobals) zwischen Lesen und Ersetzen,
            # liefert _ersetze_bytes False – dann neu lesen; nach drei Versuchen anhalten (fortsetzbar), nie «fertig» melden
            with open(p, "rb") as handle:
                alt = handle.read()
            zeilen = _hypr_zeilen(alt) or []
            neu = "\n".join(_ersetze_zeile(z, d["ersetzungen"]) for z in zeilen).encode("utf-8")
            if not zeilen or neu == alt:
                break
            if "sicherung" not in d:
                d["sicherung"] = None if os.path.lexists(p + ".vor-alpe-1.1") else rel(p + ".vor-alpe-1.1")
                schreibe_protokoll(ordner, protokoll)
            if d["sicherung"]:
                sicherung_anlegen(p, p + ".vor-alpe-1.1")
            if _ersetze_bytes(p, alt, neu):
                break
        else:
            raise SchrittFehler("~/%s wurde während des Umschreibens mehrfach geändert – nichts ersetzt; danach nochmals "
                                "«alpe umzug»" % d["datei"])
        d["status"] = "fertig"
        schreibe_protokoll(ordner, protokoll)
        for a, n in d["ersetzungen"]:
            print("    %s, %s: «%s» → «%s»" % (d["programm"], _h(d["datei"]), a.strip(), n.strip()))
    for l in plan["links"]:
        if l["status"] != "geplant":
            continue
        p = os.path.join(HOME, l["datei"])
        if os.path.islink(p) and os.readlink(p) == l["vorher"]:
            _verweis_ersetzen(p, l["nachher"])
            print("    ~/%s: Verweis → %s" % (l["datei"], l["nachher"]))
        elif not (os.path.islink(p) and os.readlink(p) == l["nachher"]):
            print("    ~/%s: Verweis inzwischen anders – nicht umgestellt" % l["datei"])         # Befund 5
        l["status"] = "fertig"
        schreibe_protokoll(ordner, protokoll)
    return {"dateien": len(plan["dateien"]), "neue": len(plan["neue"]), "links": len(plan["links"])}


def _einbindung_gleich(pfad, e):
    return os.path.isfile(pfad) and not os.path.islink(pfad) and _sha256(pfad) == e["sha256"]


def _verweis_ersetzen(pfad, ziel):
    """Einen Verweis PFAD auf ZIEL umstellen: Temp-Verweis im selben Ordner, dann Umbenennen (atomar)."""
    if ist_geschuetzt(pfad) or ist_geschuetzt(os.path.realpath(os.path.dirname(pfad))):
        raise RuntimeError("Schutzliste: %s wird nicht geschrieben" % zeige(pfad))
    _eigene_reste(pfad)
    temp = "%s.%d.neu" % (pfad, os.getpid())
    os.symlink(ziel, temp)
    abbruchstelle("vor dem Umstellen des Verweises %s" % os.path.basename(pfad))
    os.replace(temp, pfad)
    ordner_sync(os.path.dirname(pfad))


def einbindungen_zurueck(ctx):
    """Rückweg im aktuellen Stand: Zeilen zurück (nur, solange sie genau so stehen), GTK-Verweise zurück (nur, solange sie
    auf die neue Datei zeigen), dann die angelegten Kopien weg (nur unveränderte; eine von Alpe 1.1 inzwischen geschriebene
    bleibt und wird genannt). Die *.vor-alpe-1.1 bleiben (7.7)."""
    plan = ctx["protokoll"]["schritte"].get("einbindungen", {}).get("plan") or {}
    for d in reversed(plan.get("dateien", [])):
        p = os.path.join(HOME, d["datei"])
        _eigene_reste(p)
        if d.get("sicherung"):
            sicherung_reste_entfernen(p + ".vor-alpe-1.1")
        if not os.path.isfile(p) or os.path.islink(p):
            continue

        def zurueck_daten(alt, d=d):
            zeilen = _hypr_zeilen(alt)
            if zeilen is None:
                return None
            zurueck = [_ersetze_zeile(z, [[n, a] for a, n in d["ersetzungen"]]) for z in zeilen]
            if d["programm"] in EINBINDUNGEN_RUECK:
                # R1 (7.7, «auch wenn nach dem Umzug geändert»): 1.1 setzt etwa ColorScheme=AlpeMatugenLight nach einem
                # Wechsel hell/dunkel – die Namen von Alpe gehen auf den gefilterten Zeilen zurück auf die von 1.0
                filt, paare = EINBINDUNGEN_RUECK[d["programm"]]
                zurueck = [einbindung_zeile_neu(z, filt, paare) for z in zurueck]
            return "\n".join(zurueck).encode("utf-8")
        if _zurueck_ersetzen(p, zurueck_daten):
            print("    %s, %s: Einbindung wie vor dem Umzug" % (d["programm"], _h(d["datei"])))
    for l in reversed(plan.get("links", [])):
        p = os.path.join(HOME, l["datei"])
        _eigene_reste(p)
        if os.path.islink(p) and os.readlink(p) == l["nachher"]:
            _verweis_ersetzen(p, l["vorher"])
    for e in reversed(plan.get("neue", [])):
        z, q = os.path.join(HOME, e["ziel"]), os.path.join(HOME, e["quelle"])
        _eigene_reste(z)
        _eigene_reste(q)
        if e.get("status") in ("vorhanden", "fehlt"):
            continue                                      # Qa: nicht vom Umzug angelegt
        unveraendert = False
        if os.path.lexists(z):
            st = os.lstat(z)
            unveraendert = (_einbindung_gleich(z, e) and st.st_ino == e.get("ino", st.st_ino)
                            and st.st_mtime_ns == e.get("mtime_ns", st.st_mtime_ns))
        # Befund 1 zu F1.9a: Alpe 1.1 macht den alten Namen nach jedem Farbwechsel zum Verweis auf den neuen
        # (altnamen.go). Zeigt er auf die Kopie, die gleich entfernt wird, bekommt er vorher ihren Inhalt – sonst zeigte
        # er für 1.0 ins Leere. Bleibt die neue Datei (von 1.1 geschrieben), trägt der Verweis weiter.
        if (unveraendert and os.path.islink(q) and os.path.isfile(z)
                and os.path.realpath(q) == os.path.realpath(z) and not ist_geschuetzt(q)):
            with open(z, "rb") as handle:
                daten = handle.read()
            temp = "%s.%d.neu" % (q, os.getpid())
            with open(temp, "wb") as handle:
                handle.write(daten)
                handle.flush()
                os.fsync(handle.fileno())
            shutil.copystat(z, temp)
            abbruchstelle("vor dem Ersetzen des Verweises %s" % e["quelle"])
            os.replace(temp, q)
            ordner_sync(os.path.dirname(q))
            print("    ~/%s war ein Verweis auf ~/%s – wieder eine eigene Datei mit dem Inhalt" % (e["quelle"], e["ziel"]))
        if os.path.lexists(z):
            if unveraendert:
                os.remove(z)
                ordner_sync(os.path.dirname(z))
                abbruchstelle("nach dem Entfernen von %s" % e["ziel"])
            else:
                # C4 zu F1.9c: eine Konfigurationskopie schreibt 1.1 nie – geändert hat sie der Nutzer
                print("    %s nach dem Umzug geändert – bleibt" % _h(e["ziel"]) if e.get("art") == "matugen_konfig" else
                      "    %s inzwischen von Alpe 1.1 geschrieben – bleibt" % _h(e["ziel"]))
        for o in reversed(e.get("ordner_neu", [])):          # F1.9b: vom Umzug angelegte, leer gewordene Ordner
            try:
                os.rmdir(os.path.join(HOME, o))
            except OSError:
                pass


# --- Schritt «Dienste» (F1.7; Plan 7.2 Schritt 7; 0.8 Nr. 120, 151 (1), 152 (3), (6), (7), 153 (2)) -------------------
# Der Umzug ändert nur wants-Verweise und Drop-ins. Units startet oder stoppt er nur mit --jetzt, an einem Terminal und
# nach Rückfrage (Auftrag vom 05.12.2026, 1.2); ohne --jetzt ruft er weder start noch stop noch daemon-reload auf.

SYSTEMD = os.path.join(KONF, "systemd", "user")
UNIT_PAKET = "/usr/lib/systemd/user/alpe.service"          # Ziel der neuen wants-Verweise (wie «systemctl enable»)
KDE_CONF = os.path.join(SYSTEMD, "alpe.service.d", "kde.conf")
EIGENER_BAU = re.compile(r"dux-shell|/alpe/shell|\.local/lib/alpe|/alpe/core")
# F1.13 c) (Auftrag vom 06.12.2026, 1.5): was die Werkzeuge von 1.0 selbst in Drop-ins von dms.service schrieben (gelesen
# aus ~/alpe von 1.0: install.sh «zz-alpe-name.conf», tools/backend.sh «use alpe» «zz-alpe-backend.conf», bootstrap.sh
# «alpe.conf» mit «<Dienst> -c <…>/quickshell run --session»; der Shell-Code lag in ~/dux-shell/quickshell). Solche
# Zeilen heissen «Startbefehl von 1.0, entfällt – 1.1 startet aus dem Paket» (ein Drop-in ohne ExecStart, etwa
# zz-alpe-name.conf: «Eintrag von 1.0 (install.sh), entfällt»; Durchsicht des Maintainers, Nr. 155), eine Zeile je Drop-in; ein leeres
# «ExecStart=» zählt nur dazu, wenn im selben Drop-in ein solcher Startbefehl steht. Abweichende Zeilen bleiben einzeln
# genannt (eigener Bau mit dem Hinweis auf «alpe entwicklung ein»).
DROPIN_10_ZEILEN = ("Description=Alpe (Shell)", "Environment=MALLOC_ARENA_MAX=2 ALPE_SHELL_ARENA=1")
DROPIN_10_START = re.compile(r"^ExecStart=\S+ -c \S+/quickshell run --session$")
# Der vorsichtigere Hinweis (Prüfer zu F1.7, Frage B1, geparkt): nach dem Abmelden läuft der Dienst-Manager des Nutzers
# womöglich weiter (UserStopDelaySec, weitere Sitzungen) und kennt die neuen Verweise ohne daemon-reload nicht
HINWEIS_ANMELDEN = ("Wirksam ab dem nächsten Neustart des Rechners – oder sofort an einem Terminal mit «alpe umzug "
                    "--jetzt» (fragt vorher)")
HINWEIS_OHNE_VERWEIS = ("Keine Unit von 1.0 war eingeschaltet – alpe.service selbst einschalten: unter KDE «alpe kde ein», "
                        "unter Hyprland «alpe systemd enable»")


def hinweis_dienste(wants, system=None, dms=False):
    """Was der Schritt am Ende meldet: mit Verweisen von 1.0 «wirksam ab dem Neustart»; ohne sie, ob alpe.service schon
    eingeschaltet ist (ein Verweis <ziel>.wants/alpe.service) – sonst, wie man es einschaltet (D2 zu F1.7). DMS (Auflage K-d
    der Prüfung zu Teil 3 des Nachtlaufs vom 10.12.2026): nach einem Umzug von DMS heisst die Quelle «DMS»."""
    q = "DMS" if dms else "1.0"
    if wants:
        return HINWEIS_ANMELDEN
    try:
        an = sorted(n[:-len(".wants")] for n in os.listdir(SYSTEMD)
                    if n.endswith(".wants") and os.path.lexists(os.path.join(SYSTEMD, n, "alpe.service")))
    except FileNotFoundError:
        an = []
    stehen = hypr_startzeilen_dms_pfad() if system == "hyprland" else []
    zusatz = (" – die Startzeile von %s steht noch (von Hand auf «alpe start» umstellen oder entfernen, sonst startet "
              "weiter %s): " % (q, q) + "; ".join(stehen)) if stehen else ""
    if an:                                                           # Qc: auch hier die stehengebliebene Startzeile
        return "Keine Unit von %s war eingeschaltet; alpe.service ist schon eingeschaltet (%s)" % (q, ", ".join(an)) + zusatz
    if stehen:                                                       # Pa: eine stehengebliebene Startzeile von 1.0
        return HINWEIS_OHNE_VERWEIS.replace("1.0", q) + zusatz
    if system == "hyprland" and hypr_start_ueber_zeile():          # P6: nur unter Hyprland
        # M1 zu F1.8a: der Schritt «Hyprland» macht die Startzeile von 1.0 zu «alpe start» – kein zweiter Startweg
        return ("Keine Unit von %s war eingeschaltet; die Shell startet über «alpe start» in der Hyprland-Konfiguration "
                "(aus der Startzeile von %s) – alpe.service nicht zusätzlich einschalten (sonst zwei Shells)" % (q, q))
    return HINWEIS_OHNE_VERWEIS.replace("1.0", q)


def dropin_inhalt():
    """DROPIN_INHALT aus tools/kde-sitzung.sh – eine Stelle für den Inhalt von kde.conf (Nr. 152 (7), 153 (2))."""
    m = re.search(r'^DROPIN_INHALT="(.*?)"$', _lies(os.path.join(ALPE_DIR, "tools", "kde-sitzung.sh")), re.S | re.M)
    if not m:
        raise SchrittFehler("DROPIN_INHALT in tools/kde-sitzung.sh nicht gefunden – kde.conf nicht angelegt")
    return m.group(1) + "\n"                                # wie «printf '%s\n'» in kde-sitzung.sh


def dienste_befund():
    """Nur lesend: wants-Verweise auf dms.service, Drop-ins der Unit von 1.0 samt Einordnung ihrer Zeilen."""
    wants, dropins = [], []
    try:
        namen = sorted(os.listdir(SYSTEMD))
    except FileNotFoundError:
        namen = []
    for n in namen:
        alt = os.path.join(SYSTEMD, n, "dms.service")
        if n.endswith(".wants") and os.path.lexists(alt):
            neu = os.path.join(SYSTEMD, n, "alpe.service")
            # neu_vorher: der Verweis war schon da (etwa nach «alpe systemd enable») – der Rückweg lässt ihn dann stehen
            wants.append({"ziel": n[:-len(".wants")], "alt": rel(alt), "neu": rel(neu),
                          "neu_vorher": os.path.lexists(neu), "status": "geplant"})
    ordner = os.path.join(SYSTEMD, "dms.service.d")
    for n in (sorted(os.listdir(ordner)) if os.path.isdir(ordner) and not os.path.islink(ordner) else []):
        p = os.path.join(ordner, n)
        if not n.endswith(".conf") or ist_geschuetzt(p):
            continue
        uebersetzt, genannt, bau, von_10 = [], [], [], []
        zeilen = [z.strip() for z in _lies(p).splitlines()]
        start_10 = any(DROPIN_10_START.match(z) for z in zeilen)
        for z in zeilen:
            if not z or z.startswith(("#", ";", "[")):
                continue
            if z in ("Environment=QT_QPA_PLATFORMTHEME=kde", 'Environment="QT_QPA_PLATFORMTHEME=kde"'):
                uebersetzt.append(z)
            elif z in DROPIN_10_ZEILEN or DROPIN_10_START.match(z) or (z == "ExecStart=" and start_10):
                von_10.append(z)            # F1.13 c): von install.sh, backend.sh oder bootstrap.sh von 1.0 geschrieben
            elif z.startswith("ExecStart=") and EIGENER_BAU.search(z):
                bau.append(z)
            else:
                genannt.append(z)
        dropins.append({"datei": rel(p), "uebersetzt": uebersetzt, "genannt": genannt, "eigener_bau": bau,
                        "von_10": von_10, "status": "geplant"})
    return wants, dropins


def _eigene_reste(pfad):
    """Eigene Temp-Reste <pfad>.<pid>.neu eines abgebrochenen Laufs (jeder PID) neben PFAD entfernen – nur die eigenen.
    Jeder Schreibweg, der hier beginnt, hält vor einem Git-Arbeitsbaum von 1.0 an (Nr. 154 (10))."""
    nie_in_git_baum(pfad)
    ordner, name = os.path.split(pfad)
    if not os.path.isdir(ordner):
        return
    for alt in os.listdir(ordner):
        p = os.path.join(ordner, alt)
        if _eigene_temp(alt, (name,)) and (os.path.islink(p) or not os.path.isdir(p)):
            os.remove(p)


def _verweis_exklusiv(ziel, pfad):
    """Verweis PFAD → ZIEL anlegen, nie überschreibend (Temp-Verweis, dann os.link). True = angelegt oder schon genau so da."""
    _eigene_reste(pfad)
    if os.path.lexists(pfad):
        return os.path.islink(pfad) and os.readlink(pfad) == ziel
    temp = "%s.%d.neu" % (pfad, os.getpid())
    os.symlink(ziel, temp)
    abbruchstelle("vor dem Anlegen des Verweises %s" % os.path.basename(pfad))
    try:
        os.link(temp, pfad, follow_symlinks=False)
    except FileExistsError:
        os.remove(temp)
        return os.path.islink(pfad) and os.readlink(pfad) == ziel
    os.remove(temp)
    ordner_sync(os.path.dirname(pfad))
    return True


def _datei_exklusiv(pfad, daten):
    """Datei PFAD mit DATEN anlegen, nie überschreibend (Temp-Datei mit fsync, dann os.link). True = angelegt."""
    _eigene_reste(pfad)
    if os.path.lexists(pfad):
        return False
    temp = "%s.%d.neu" % (pfad, os.getpid())
    with open(temp, "wb") as handle:
        handle.write(daten)
        handle.flush()
        os.fsync(handle.fileno())
    abbruchstelle("vor dem Anlegen von %s" % os.path.basename(pfad))
    try:
        os.link(temp, pfad)
    except FileExistsError:
        os.remove(temp)
        return False
    os.remove(temp)
    ordner_sync(os.path.dirname(pfad))
    return True


def dienste_probe(ctx):
    wants, dropins = dienste_befund()
    zeilen = []
    for w in wants:
        zeilen.append("Unit von %s aus, alpe.service ein: ~/%s → ~/%s (Verweis auf %s); der alte Verweis kommt ins Archiv"
                      % ("DMS" if von_dms(ctx) else "1.0", w["alt"], w["neu"], UNIT_PAKET))     # T7 zu D3.4
    kde_neu = _system(ctx) == "kde" and not os.path.lexists(KDE_CONF)
    for d in dropins:
        # Plan 0.8 Nr. 158 (4): bei «quelle: dms» bleiben die Drop-ins an der Unit von DMS stehen (DMS bleibt installiert,
        # samt seinen Unit-Einstellungen); übernommen wird nur QT_QPA_PLATFORMTHEME=kde nach kde.conf, der Rest genannt
        if von_dms(ctx):
            zeilen.append("Drop-in ~/%s: bleibt stehen (ein Drop-in an der Unit von DMS – gehört zu DMS)" % d["datei"])
        else:
            zeilen.append("Drop-in ~/%s: ins Archiv, dann entfernt" % d["datei"])
        zeilen += ["    " + z for z in _dropin_zeilen(d, kde_neu)]
    if _system(ctx) == "kde":
        if os.path.lexists(KDE_CONF):
            zeilen.append("~/%s liegt schon da – bleibt, wie sie ist" % rel(KDE_CONF))
        else:
            zeilen.append("~/%s wird angelegt (QT_QPA_PLATFORMTHEME=kde, wie «alpe kde ein»)" % rel(KDE_CONF))
        maske = os.path.join(SYSTEMD, "plasma-plasmashell.service")
        zeilen.append("plasma-plasmashell.service: %s (nicht geändert)"
                      % ("maskiert" if os.path.islink(maske) and os.readlink(maske) == "/dev/null"
                         else "NICHT maskiert – «alpe kde ein» schaltet es ab"))
    v = verweis_auf_weg(SYSTEMD)
    if v and (wants or dropins):
        zeilen.append("hält an (Status «wartet»): " + verweis_meldung(v))
    zeilen.append("ohne --jetzt kein «systemctl start», «stop» oder «daemon-reload»; gemeldet wird: "
                  + hinweis_dienste(wants, _system(ctx), von_dms(ctx)))
    return zeilen


def _dropin_zeilen(d, kde_neu):
    """Was mit den Zeilen eines Drop-ins von 1.0 geschieht (Nr. 152 (6), (7), 153 (2)); jede nicht übernommene Zeile wird
    genannt – auch QT_QPA_PLATFORMTHEME=kde, wenn keine kde.conf neu entsteht (Hyprland, vorhandene kde.conf)."""
    aus = []
    if d.get("von_10"):                                 # F1.13 c): eine Zeile je Drop-in
        # Durchsicht des Maintainers (Nr. 155): nur ein Drop-in mit Startbefehl heisst «Startbefehl …», einer ohne
        # ExecStart (etwa zz-alpe-name.conf von install.sh) «Eintrag von 1.0 (install.sh)»
        if any(z.startswith("ExecStart=") for z in d["von_10"]):
            aus.append("Startbefehl von 1.0, entfällt – 1.1 startet aus dem Paket")
        else:
            aus.append("Eintrag von 1.0 (install.sh), entfällt")
    for z in d["uebersetzt"]:
        aus.append(("übernommen in kde.conf: %s" if kde_neu else "nicht übernommen (nur genannt): %s") % z)
    aus += ["nicht übernommen (nur genannt): %s" % z for z in d["genannt"]]
    aus += ["eigener Bau aus 1.0 (nur genannt; wer weiter entwickelt: «alpe entwicklung ein»): %s" % z
            for z in d["eigener_bau"]]
    return aus


def dienste_aus(ctx):
    """F1.7: wants-Verweise dms.service → alpe.service (gleiche Targets), Drop-ins der Unit von 1.0 erst nach dem Abgleich
    mit dem Archiv entfernen, unter KDE kde.conf mit DROPIN_INHALT anlegen (eine vorhandene bleibt). Erst geplant ins
    Protokoll, dann ausgeführt (fortsetzbar). Kein start, stop, daemon-reload. Bei «quelle: dms» (Plan 0.8 Nr. 158 (4))
    trägt der Plan je Drop-in «bleibt»: er bleibt stehen, nur seine Zeilen werden genannt; ein Plan ohne diesen Vermerk
    (vor Nr. 158 (4) geplant) läuft mit der alten Bedeutung weiter."""
    protokoll, ordner = ctx["protokoll"], ctx["ordner"]
    eintrag = protokoll["schritte"].setdefault("dienste", {})
    plan = eintrag.get("plan")
    archiv = os.path.join(ordner, "sicherung.tar.gz")
    if plan is None:
        wants, dropins = dienste_befund()
        system = _system(ctx)
        kde = None
        if system == "kde":
            kde = "vorhanden" if os.path.lexists(KDE_CONF) else "anlegen"
        v = verweis_auf_weg(SYSTEMD) if (wants or dropins or kde == "anlegen") else None
        for w in wants:
            v = v or verweis_auf_weg(os.path.join(HOME, os.path.dirname(w["neu"])))
        if not v and kde == "anlegen":
            v = verweis_auf_weg(os.path.dirname(KDE_CONF))
        if v:
            raise SchrittWartet("wartet – " + verweis_meldung(v), "Verweis")
        # Plan 0.8 Nr. 158 (4): bei «quelle: dms» bleiben die Drop-ins stehen – im Plan vermerkt, damit ein Fortsetzen und
        # der Rückweg dasselbe sehen
        if von_dms(ctx):
            for d in dropins:
                d["bleibt"] = True
        plan = {"system": system, "wants": wants, "dropins": dropins, "kde_conf": kde,
                "kde_ordner_neu": kde == "anlegen" and not os.path.lexists(os.path.dirname(KDE_CONF)),
                "dropin_ordner": rel(os.path.join(SYSTEMD, "dms.service.d"))}
        eintrag["plan"] = plan
        schreibe_protokoll(ordner, protokoll)
    for w in plan["wants"]:
        if w["status"] == "fertig":
            continue
        alt, neu = os.path.join(HOME, w["alt"]), os.path.join(HOME, w["neu"])
        if not _verweis_exklusiv(UNIT_PAKET, neu):
            raise SchrittFehler("~/%s gibt es schon mit anderem Ziel – nicht überschrieben" % w["neu"])
        abbruchstelle("nach dem Anlegen von %s" % w["neu"])
        if os.path.lexists(alt):
            if not _im_archiv(archiv, alt):
                raise SchrittFehler("~/%s liegt nicht unverändert im Archiv – nicht entfernt" % w["alt"])
            os.remove(alt)
            ordner_sync(os.path.dirname(alt))
            abbruchstelle("nach dem Entfernen von %s" % w["alt"])
        w["status"] = "fertig"
        schreibe_protokoll(ordner, protokoll)
        print("    %s: dms.service → alpe.service" % w["ziel"])
    if plan["kde_conf"] == "anlegen":
        if plan["kde_ordner_neu"] and not os.path.isdir(os.path.dirname(KDE_CONF)):
            os.mkdir(os.path.dirname(KDE_CONF))
        inhalt = dropin_inhalt().encode("utf-8")
        if not _datei_exklusiv(KDE_CONF, inhalt) and _lies(KDE_CONF).encode("utf-8") != inhalt:
            raise SchrittFehler("~/%s entstand zwischen Planen und Anlegen mit anderem Inhalt – nicht überschrieben"
                                % rel(KDE_CONF))
        plan["kde_conf"] = "angelegt"
        schreibe_protokoll(ordner, protokoll)
        print("    ~/%s angelegt (QT_QPA_PLATFORMTHEME=kde)" % rel(KDE_CONF))
    elif plan["kde_conf"] == "vorhanden":
        print("    ~/%s liegt schon da – bleibt, wie sie ist" % rel(KDE_CONF))
    for d in plan["dropins"]:
        if d["status"] == "fertig":
            continue
        p = os.path.join(HOME, d["datei"])
        if d.get("bleibt"):
            d["status"] = "fertig"
            schreibe_protokoll(ordner, protokoll)
            print("    Drop-in ~/%s bleibt stehen (gehört zu DMS)" % d["datei"])
            for z in _dropin_zeilen(d, plan["kde_conf"] in ("anlegen", "angelegt")):
                print("        " + z)
            continue
        if os.path.lexists(p):
            if not _im_archiv(archiv, p):
                raise SchrittFehler("Drop-in ~/%s liegt nicht unverändert im Archiv – nicht entfernt" % d["datei"])
            os.remove(p)
            ordner_sync(os.path.dirname(p))
            abbruchstelle("nach dem Entfernen von %s" % os.path.basename(p))
        d["status"] = "fertig"
        schreibe_protokoll(ordner, protokoll)
        print("    Drop-in ~/%s entfernt (liegt im Archiv)" % d["datei"])
        for z in _dropin_zeilen(d, plan["kde_conf"] in ("anlegen", "angelegt")):
            print("        " + z)
    dropin_ordner = os.path.join(HOME, plan["dropin_ordner"])
    if [d for d in plan["dropins"] if not d.get("bleibt")] and os.path.isdir(dropin_ordner) \
            and not os.path.islink(dropin_ordner) and not os.listdir(dropin_ordner):
        plan["dropin_ordner_entfernt"] = True              # vorher vermerkt – ein Abbruch dazwischen setzt fort
        schreibe_protokoll(ordner, protokoll)
        os.rmdir(dropin_ordner)
        ordner_sync(os.path.dirname(dropin_ordner))
        abbruchstelle("nach dem Entfernen von dms.service.d")
    print("    " + hinweis_dienste(plan["wants"], _system(ctx), von_dms(ctx)))
    return {"wants": [w["ziel"] for w in plan["wants"]], "dropins": len(plan["dropins"]), "kde_conf": plan["kde_conf"]}


def dienste_zurueck(ctx):
    """Rückweg (7.10 F1.7): alpe.service-Verweise, die der Umzug angelegt hat, weg; die alten Verweise und Drop-ins aus dem
    Archiv zurück; nur eine vom Umzug angelegte, unveränderte kde.conf weg. Kein start, stop, daemon-reload. Drop-ins mit
    «bleibt» im Plan (Plan 0.8 Nr. 158 (4)) hat der Hinweg nie entfernt – sie kommen nicht aus dem Archiv."""
    eintrag = ctx["protokoll"]["schritte"].get("dienste", {})
    plan = eintrag.get("plan") or {}
    archiv = os.path.join(ctx["ordner"], "sicherung.tar.gz")
    _eigene_reste(KDE_CONF)                                # Temp-Rest eines abgebrochenen Hinwegs (Prüfer zu F1.7)
    if plan.get("kde_conf") in ("angelegt", "anlegen"):    # «anlegen»: Abbruch nach dem Anlegen, vor dem Vermerk
        if os.path.isfile(KDE_CONF) and not os.path.islink(KDE_CONF) and _lies(KDE_CONF) == dropin_inhalt():
            os.remove(KDE_CONF)
            abbruchstelle("nach dem Entfernen von kde.conf")
            print("    ~/%s entfernt (vom Umzug angelegt)" % rel(KDE_CONF))
        elif os.path.lexists(KDE_CONF):
            print("    ~/%s seit dem Umzug geändert – bleibt" % rel(KDE_CONF))
        if plan.get("kde_ordner_neu"):                     # auch nach einem Abbruch: der leere, selbst angelegte Ordner
            try:
                os.rmdir(os.path.dirname(KDE_CONF))
            except OSError:
                pass
    namen = []
    # Plan 0.8 Nr. 158 (4): stehen gebliebene Drop-ins (bleibt, «quelle: dms») nimmt der Rückweg nicht aus dem Archiv –
    # er hat sie nie entfernt; fehlt einer, hat der Nutzer ihn seither selbst entfernt
    entfernt = [d for d in plan.get("dropins", []) if not d.get("bleibt")]
    if plan.get("dropin_ordner_entfernt") or any(d.get("status") == "fertig" for d in entfernt):
        namen.append(plan["dropin_ordner"])
    namen += [d["datei"] for d in entfernt if not os.path.lexists(os.path.join(HOME, d["datei"]))]
    for w in reversed(plan.get("wants", [])):
        neu = os.path.join(HOME, w["neu"])
        _eigene_reste(neu)                                 # Temp-Rest eines abgebrochenen Hinwegs
        if os.path.islink(neu) and os.readlink(neu) == UNIT_PAKET and not w.get("neu_vorher"):
            os.remove(neu)
            abbruchstelle("nach dem Entfernen von %s" % w["neu"])
        elif w.get("neu_vorher"):
            print("    ~/%s war schon vor dem Umzug da – bleibt" % w["neu"])
        if not os.path.lexists(os.path.join(HOME, w["alt"])):
            namen.append(w["alt"])
    if namen:
        aus_archiv(archiv, namen)
        # Teil 3.1 (Nachtlauf vom 10.12.2026): nach einem Umzug von DMS heisst die Unit so; Drop-ins mit «bleibt» kamen
        # nicht aus dem Archiv
        if von_dms(ctx):
            print("    Unit von DMS wieder eingeschaltet (aus dem Archiv): %d Einträge%s"
                  % (len(namen), "" if entfernt else " – etwaige Drop-ins an dms.service blieben stehen"))
        else:
            print("    Unit von 1.0 wieder eingeschaltet, Drop-ins zurück (aus dem Archiv): %d Einträge" % len(namen))
    print("    Wirksam ab dem nächsten Neustart des Rechners (der Rückweg schaltet keine Unit um)")


def umschalten_jetzt():
    """--jetzt (Auftrag vom 05.12.2026, 1.2; Nr. 152 (3)): nur an einem Terminal und nach Rückfrage – daemon-reload, dann
    alpe.service starten (über ALPE_SYSTEMCTL); dms.service hält systemd dabei über Conflicts= an, zuerst wegen
    After=dms.service. Gibt den Rückgabewert für main zurück."""
    # Nachbesserung 1 zu F1.7: kein eigenes «stop dms.service» – ein Terminal aus dem Starter von 1.0 liegt in der cgroup
    # von dms.service und ende sonst samt Umzug vor dem Start. «start alpe.service» allein genügt: Conflicts=dms.service
    # in alpe.service lässt systemd die Unit von 1.0 in derselben Transaktion anhalten, und der Auftrag läuft im Manager
    # weiter, auch wenn der Aufrufer endet (wie «kde-sitzung.sh ein --jetzt»). Scheitert daemon-reload, nichts weiter.
    systemctl = os.environ.get("ALPE_SYSTEMCTL", "systemctl")
    print("Jetzt umschalten? systemctl --user daemon-reload, dann start alpe.service – systemd hält dabei dms.service an "
          "(die Shell von 1.0 endet). [j/N] ", end="")
    sys.stdout.flush()
    antwort = sys.stdin.readline().strip().lower()
    if antwort not in ("j", "ja", "y"):
        print("Nichts umgeschaltet. " + HINWEIS_ANMELDEN)
        return 0
    for befehl in (["daemon-reload"], ["start", "alpe.service"]):
        try:
            rc = subprocess.run([systemctl, "--user"] + befehl, stdin=subprocess.DEVNULL, timeout=90, check=False).returncode
        except (subprocess.TimeoutExpired, OSError) as fehler:
            print("systemctl --user %s: %s" % (" ".join(befehl), fehler))
            rc = 1
        if rc != 0 and befehl[0] == "daemon-reload":
            print("systemctl --user daemon-reload scheiterte (Rückgabewert %d) – nichts weiter umgeschaltet. %s"
                  % (rc, HINWEIS_ANMELDEN.split(" – ")[0]))
            return 1
        if rc != 0:
            # D1 zu F1.7: hier kann systemd dms.service schon angehalten haben (Conflicts=), und bei einer
            # Zeitüberschreitung läuft der Start im Dienst-Manager weiter – den möglichen Stand und den Ausweg nennen
            print("systemctl --user start alpe.service scheiterte oder brauchte zu lange (Rückgabewert %d). dms.service ist "
                  "womöglich schon angehalten; bei einer Zeitüberschreitung läuft der Start im Dienst-Manager weiter. "
                  "Nachsehen: systemctl --user status alpe.service – zurück zu Alpe 1.0: alpe umzug --zurueck (ein "
                  "blosses «start dms.service» liefe ohne die Drop-ins von 1.0)" % rc)
            return 1
    print("Umgeschaltet: alpe.service läuft, dms.service ist angehalten.")
    _umgeschaltet_vermerken()
    return 0


def _umgeschaltet_vermerken():
    """B3 zu F1.10b (bis zum Entscheid (b)): nach «--jetzt» läuft 1.1 schon – «aufraeumen» muss nicht auf den Neustart
    warten. Unter der Sperre im Protokoll der fertigen Generation vermerkt; hält ein anderer Lauf die Sperre, bleibt es
    beim Warten auf den Neustart (der vorsichtige Fall)."""
    sperre = sperre_nehmen()
    if sperre is None:
        return
    try:
        ordner, protokoll = aktuelle_generation()
        if protokoll is not None and protokoll.get("status") == "fertig" and not protokoll.get("umgeschaltet"):
            protokoll["umgeschaltet"] = time.strftime("%Y-%m-%dT%H:%M:%S")
            schreibe_protokoll(ordner, protokoll)
    finally:
        os.close(sperre)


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


def _schon_erfolgt():
    """Nur lesend (Nr. 153 (8)): Schritt 4 der jüngsten, nicht zurückgenommenen Generation ist «fertig» oder «nur
    Dateien» und kein angefangener Lauf ist fortzusetzen."""
    try:
        _ordner, protokoll = aktuelle_generation()
    except (OSError, ValueError):
        return False
    if protokoll is None or protokoll.get("status") == "zurueckgenommen":
        return False
    return (protokoll.get("schritte", {}).get("dateien", {}).get("status") in ("fertig", "nur_dateien")
            and not _dateien_angefangen())


def nur_dateien():
    """«alpe umzug --nur-dateien» (aus «alpe start», ohne Terminal, unter der Zeitgrenze; Nr. 152 (8)): zuerst
    settings.json prüfen, erst dann die Sperre (bis 5 s warten); endet mit 0, wenn ~/.config/alpe/settings.json danach
    da ist, und mit 0 ohne Kopie, wenn Schritt 4 schon «fertig» oder «nur Dateien» ist und settings.json seither fehlt
    (Meldung SCHON_ERFOLGT, Nr. 153 (8)). Liegt ein Ziel hinter einem Ordner-Verweis, hält es an (Status «wartet»; liegt
    umzug-1.1 selbst dahinter, ohne Protokoll) und endet mit 1 – ausser im Fall von Nr. 153 (8) (Nr. 153 (5))."""
    neu = os.path.join(KONF, "alpe", "settings.json")
    alt = os.path.join(KONF, "dms", "settings.json")
    if os.path.isfile(neu) and not _dateien_angefangen():
        print("alpe umzug --nur-dateien: ~/.config/alpe/settings.json ist schon da – nichts zu tun.")
        return 0
    if not os.path.isfile(alt):
        print("alpe umzug --nur-dateien: keine Einstellungen von Alpe 1.0 – nichts zu tun.")
        return 0
    _g, prot = aktuelle_generation()
    if (prot is None or prot.get("status") == "zurueckgenommen") and not merkmale_10():
        # Plan 7.11 (D3.3, 0.8 Nr. 157 (6)): Einstellungen von DMS, aber kein Merkmal von Alpe 1.0 und kein Umzug, der
        # läuft oder fertig ist – «DMS erkannt»: nichts übernehmen, Alpe startet mit Werkseinstellungen (tools/alpe start
        # erkennt den Satz). Auch nach einem zurückgenommenen Umzug (T3 (a) der Prüfung zu D3.3: sonst übernähme «alpe
        # start» nach «--von-dms» und Rückweg die Einstellungen von DMS ohne Rückfrage). Die Spuren sind hier die
        # Einstellungen selbst; befund() wäre für «alpe start» unter der Zeitgrenze zu teuer
        print("alpe umzug --nur-dateien: %s Nichts übernommen – Alpe startet mit Werkseinstellungen." % DMS_ERKANNT)
        return 0
    v = verweis_auf_weg(UMZUG)
    if v:
        # nichts durch einen Ordner-Verweis schreiben (Nr. 153 (5)); nur lesend prüfen, ob der Fall von Nr. 153 (8)
        # vorliegt – dann startet Alpe trotzdem (Prüfer zu 0.1, Frage 2)
        if _schon_erfolgt():
            print("alpe umzug --nur-dateien: %s (%s fehlt seit dem Umzug)." % (SCHON_ERFOLGT, zeige(neu)))
            return 0
        print("alpe umzug --nur-dateien: angehalten, nichts geschrieben – " + verweis_meldung(v))
        return 1
    sich = basis_in_sicherung()
    if sich:                                      # Teil 3 vom 11.12.2026 (A1): settings.json entstünde in der Sicherung
        print("alpe umzug --nur-dateien: angehalten, nichts geschrieben – " + sicherung_meldung(sich))
        return 1
    sperre = sperre_nehmen(versuche=100)
    if sperre is None:
        print("alpe umzug --nur-dateien: ein Umzug hält die Sperre länger als 5 s.")
        return 0 if os.path.isfile(neu) else 1
    try:
        if os.path.isfile(neu) and not _dateien_angefangen():
            return 0
        vorher_da = os.path.isfile(neu)
        ordner, _protokoll = aktuelle_generation()
        if not vorher_da and _schon_erfolgt():
            # Nr. 153 (8): Schritt 4 ist schon fertig oder «nur Dateien», settings.json fehlt seither (nach dem Umzug
            # gelöscht – wer das tut, will zurücksetzen): nichts kopieren, nichts schreiben, Alpe startet
            print("alpe umzug --nur-dateien: %s (%s fehlt seit dem Umzug; die Einstellungen von 1.0 liegen weiter in %s "
                  "und im Archiv %s)." % (SCHON_ERFOLGT, zeige(neu), zeige(alt),
                                          zeige(os.path.join(ordner, "sicherung.tar.gz"))))
            return 0
        ordner, protokoll = generation_sicherstellen()
        eintrag = protokoll["schritte"].setdefault("dateien", {})
        daten = _dateien({"ordner": ordner, "protokoll": protokoll}, True)
        if eintrag.get("status") in (None, "nur_dateien", "wartet"):  # einen angefangenen vollen Schritt 4 lässt es stehen
            eintrag.pop("wartet_auf", None)
            eintrag.pop("meldung", None)
            eintrag.update({"status": "nur_dateien", "nur_dateien": time.strftime("%Y-%m-%dT%H:%M:%S"),
                            "daten": daten})
            schreibe_protokoll(ordner, protokoll)
        if os.path.isfile(neu) and not vorher_da:
            print("alpe umzug --nur-dateien: Einstellungen übernommen (%s); den Rest holt «alpe umzug» nach."
                  % zeige(neu))
    except SchrittWartet as warten:
        # Nr. 153 (5): ein Ziel liegt hinter einem Ordner-Verweis – Status «wartet», nichts kopiert
        eintrag = protokoll["schritte"].setdefault("dateien", {})
        if eintrag.get("status") in (None, "nur_dateien"):
            eintrag.update({"status": "wartet", "wartet_auf": warten.worauf, "meldung": str(warten)})
            schreibe_protokoll(ordner, protokoll)
        print("alpe umzug --nur-dateien: %s" % warten)
    except (SchrittFehler, RuntimeError, OSError) as fehler:
        print("alpe umzug --nur-dateien: %s" % fehler)
    finally:
        os.close(sperre)
    return 0 if os.path.isfile(neu) else 1


# --- Schritt 10: Aufräumen (Plan 7.2 Schritt 9, 7.10 F1.10; Nr. 152 (5)) -------------------------------------------
# Verweise und Dateien von 1.0 unter ~/.local: sie liegen seit Schritt 2 im Archiv und gehen nur, wenn sie unverändert
# sind. Die Pakete von 1.0 werden nur gezeigt. Die alten Ordner (~/.config/dms …) entfernt erst «alpe umzug aufraeumen».

LOKAL_BIN = os.path.join(HOME, ".local", "bin")
LOKAL_LIB = os.path.join(HOME, ".local", "lib", "alpe")
DESKTOP_10 = os.path.join(DATEN, "applications", "dev.duxlabs.shell.desktop")
PAKETE_10 = {"arch": ("dux-shell", "dux-gop"), "fedora": ("dms", "dms-cli", "dgop")}
PAKETE_WANN = "nach dem Neustart, wenn Alpe 1.1 läuft und «alpe doctor» ohne Fehler endet"


def _aufraeumen_kandidaten(bau=False, umzug_von_dms=False):
    """Nur lesend: (zu entfernen, nur genannt). Schritt 10 (BAU=False): der Verweis ~/.local/bin/alpe (install.sh von
    1.0, verdeckt /usr/bin/alpe) und dev.duxlabs.shell.desktop (install.sh von 1.0). «alpe umzug aufraeumen» (BAU=True;
    Option (c) aus Plan 7.2 Schritt 9, bis zum Entscheid): der Bau von 1.0 – ~/.local/bin/dms als Verweis auf den eigenen
    Bau (backend.sh), ~/.local/lib/alpe/alpe und alpe.prev (nie alpe-dienst von «alpe entwicklung»); Schritt 10 nennt ihn
    nur. So bleibt der Bau, auf den die geladene ExecStart-Zeile von 1.0 zeigt, bis nach dem Rechnerneustart da (ein
    Neustart von dms.service davor findet ihn; Prüfer zu F1.10a, Befund 1). Alles andere an diesen Orten bleibt; die
    Sicherungen werden genannt. DMS (Plan 7.11, K11 der Prüfung zu D3.4): nach einem Umzug von DMS gehören der Befehl
    ~/.local/bin/alpe und dev.duxlabs.shell.desktop nicht zu Alpe 1.0 (DMS bringt die Desktop-Datei selbst mit, etwa bei
    «make install PREFIX=~/.local») – sie werden in Schritt 10 nur genannt, nie entfernt."""
    weg, genannt = [], []

    def nimm(p, was, ist_bau):
        if umzug_von_dms and not ist_bau and not bau:
            genannt.append("~/%s – bleibt (Umzug von DMS: gehört zu DMS, nicht zu Alpe 1.0)" % rel(p))
            return
        if ist_bau != bau:
            if not bau:
                genannt.append("~/%s – %s: bleibt bis «alpe umzug aufraeumen» (nach dem Neustart)" % (rel(p), was))
        elif os.path.isabs(rel(p)):               # ausserhalb von HOME: nicht im Archiv – bleibt
            genannt.append("%s liegt ausserhalb von HOME (nicht im Archiv) – bleibt" % p)
        else:
            weg.append({"pfad": rel(p), "was": was})

    alpe = os.path.join(LOKAL_BIN, "alpe")
    if os.path.islink(alpe):
        nimm(alpe, "Befehl alpe von 1.0, Verweis auf %s (verdeckt /usr/bin/alpe)" % os.readlink(alpe), False)
    elif os.path.lexists(alpe) and not bau:
        genannt.append("~/.local/bin/alpe ist kein Verweis (nicht von 1.0 angelegt) – bleibt; verdeckt /usr/bin/alpe, "
                       "solange ~/.local/bin im PATH vorne steht")
    dms = os.path.join(LOKAL_BIN, "dms")
    if os.path.islink(dms) and os.path.realpath(dms) == os.path.realpath(os.path.join(LOKAL_LIB, "alpe")):
        nimm(dms, "Befehl dms von 1.0, Verweis auf den eigenen Bau (backend.sh)", True)
    elif os.path.lexists(dms):
        genannt.append("~/.local/bin/dms zeigt nicht auf den eigenen Bau von 1.0 – bleibt")
    for n, was in (("alpe", "eigener Bau des Dienstes von 1.0 (backend.sh)"),
                   ("alpe.prev", "voriger eigener Bau des Dienstes von 1.0 (backend.sh)")):
        p = os.path.join(LOKAL_LIB, n)
        if os.path.lexists(p) and not os.path.isdir(p):
            nimm(p, was, True)
    if os.path.lexists(os.path.join(LOKAL_LIB, "alpe-dienst")):
        genannt.append("~/.local/lib/alpe/alpe-dienst: eigener Bau von 1.1 («alpe entwicklung») – bleibt")
    if os.path.lexists(DESKTOP_10) and not os.path.isdir(DESKTOP_10):
        nimm(DESKTOP_10, "Desktop-Eintrag von 1.0 (install.sh, Name «Alpe» für dev.duxlabs.shell)", False)
    for n in ("alpe.vorher", "dms.vor-alpe"):
        if os.path.lexists(os.path.join(LOKAL_BIN, n)) and not bau:
            genannt.append("~/.local/bin/%s: Sicherung – bleibt" % n)
    return weg, genannt


def _aufraeumen_wege(weg, lib):
    """Nur lesend: die Ordner, in denen Schritt 10 entfernt bzw. sein Rückweg schreibt – die Ordner der Einträge, die
    nicht «bleibt» sind, dazu ~/.local/lib/alpe selbst, wenn der Schritt ihn entfernt (CA1 zu F1.10a)."""
    wege = [os.path.dirname(os.path.join(HOME, e["pfad"])) for e in weg if e.get("status") != "bleibt"]
    return wege + ([LOKAL_LIB] if lib else [])


def _pacman_liefernder(name):
    """Nur lesend: der %NAME% des installierten Pakets, das NAME ist oder über %PROVIDES% liefert (NAME oder
    NAME=Fassung) – NAME selbst, wenn es so heisst; False, wenn keines; None, wenn es die Datenbank von pacman unter der
    Wurzel nicht gibt. Keine Paketverwaltung gefragt. Plan 0.8 Nr. 156 (3) (Erkennung wie «pacman -Q NAME» und
    installed_pkg() in get.sh) und Nr. 157 (2) (jeder Befehl nennt den Namen des liefernden Pakets, wie liefernder_name()
    in get.sh)."""
    db = os.path.join(WURZEL, "var", "lib", "pacman", "local")
    if not os.path.isdir(db):
        return None
    for d in glob.glob(os.path.join(glob.escape(db), glob.escape(name) + "-*")):
        zeilen = _lies(os.path.join(d, "desc")).splitlines()
        if "%NAME%" in zeilen[:-1] and zeilen[zeilen.index("%NAME%") + 1] == name:
            return name
    for d in sorted(glob.glob(os.path.join(glob.escape(db), "*", "desc"))):
        zeilen = _lies(d).splitlines()
        eigener = zeilen[zeilen.index("%NAME%") + 1] if "%NAME%" in zeilen[:-1] else None
        liefert = False
        for z in zeilen:
            if z == "%PROVIDES%":
                liefert = True
            elif z.startswith("%"):
                liefert = False
            elif liefert and (z == name or z.startswith(name + "=")):
                return eigener or name
    return False


def _pacman_installiert(name):
    """Nur lesend: steht NAME (oder ein Paket, das NAME liefert) in der Datenbank von pacman? True/False, None ohne
    Datenbank (siehe _pacman_liefernder)."""
    gefunden = _pacman_liefernder(name)
    return None if gefunden is None else bool(gefunden)


def _pakete_10_namen_arch():
    """Die Namen der installierten Pakete von 1.0 unter Arch für die Befehle – je liefernder Name einmal, in der
    Reihenfolge von PAKETE_10; ohne Datenbank (None) wie bisher die Namen selbst."""
    namen = []
    for p in PAKETE_10["arch"]:
        n = _pacman_liefernder(p)
        if n is False:
            continue
        n = p if n is None else n
        if n not in namen:
            namen.append(n)
    return namen


def fremde_coprs():
    """Nur lesend (Nr. 141 (8)): eingeschaltete COPR-Quellen unter /etc/yum.repos.d ausser alpe-shell/alpe – sie können
    quickshell, matugen oder kora in einer höheren Fassung liefern. [(Anzeige owner/project, Kennung der Quelle)]"""
    ordner = os.path.join(WURZEL, "etc", "yum.repos.d")
    try:
        namen = sorted(os.listdir(ordner))
    except OSError:
        return []
    aus = []
    for n in namen:
        if not (n.startswith("_copr") and n.endswith(".repo")):
            continue
        text = _lies(os.path.join(ordner, n))
        if re.search(r'^\s*enabled\s*=\s*0\s*$', text, re.M) and not re.search(r'^\s*enabled\s*=\s*1\s*$', text, re.M):
            continue
        teile = n[:-len(".repo")].split(":")
        anzeige = "/".join(teile[-2:]) if n.startswith("_copr:") and len(teile) >= 3 else n[len("_copr_"):-len(".repo")]
        if anzeige == "alpe-shell/alpe":
            continue
        kopf = re.search(r'^\s*\[([^\]]+)\]', text, re.M)
        aus.append((anzeige, kopf.group(1) if kopf else n[:-len(".repo")]))
    return aus


def pakete_dms_hinweise():
    """Plan 7.11 (D3.4): nach einem Umzug von DMS heissen die Pakete «Pakete von DMS» – sie bleiben, kein Rat zum
    Entfernen (Alpe läuft daneben bzw. zurück zu DMS über den Rückweg)."""
    namen = _pakete_10_namen_arch() if os_familie() == "arch" else [
        n for n, p in (("dms", DATEIEN_DMS_FEDORA[0]), ("dms-cli", DATEIEN_DMS_FEDORA[1]), ("dgop", DATEIEN_DMS_FEDORA[2]))
        if os_familie() == "fedora" and os.path.exists(os.path.join(WURZEL, p))]
    return ["Pakete von DMS%s: bleiben installiert – der Umzug entfernt keines und rät nicht dazu"
            % (" (%s)" % ", ".join(namen) if namen else "")]


def pakete_10_hinweise():
    """Nur gezeigt, nie ausgeführt (Nr. 152 (5), 6.6): die Pakete von 1.0 zum Entfernen (zuerst anzeigen, dann der Befehl
    mit sudo), die IgnorePkg-Zeile in /etc/pacman.conf, fremde COPRs."""
    familie = os_familie()
    zeilen = []
    if familie == "arch":
        namen = _pakete_10_namen_arch()
        if namen:
            zeilen += ["Pakete von 1.0 entfernen – %s; der Umzug führt keinen dieser Befehle aus. Zuerst anzeigen:"
                       % PAKETE_WANN, "    pacman -Rs --print " + " ".join(namen), "dann:",
                       "    sudo pacman -Rns " + " ".join(namen)]
        else:
            zeilen.append("Pakete von 1.0 (%s): nicht installiert" % ", ".join(PAKETE_10["arch"]))
        for z in _lies(os.path.join(WURZEL, "etc", "pacman.conf")).splitlines():
            if re.match(r'\s*IgnorePkg\s*=', z) and re.search(r'(?<![\w-])dux-(?:shell|gop)(?![\w-])', z):
                zeilen.append("/etc/pacman.conf nimmt Pakete von 1.0 von Updates aus («%s») – die Zeile nach dem "
                              "Entfernen von Hand anpassen (der Umzug fasst die Datei nicht an)" % z.strip())
    elif familie == "fedora":
        namen = " ".join(PAKETE_10["fedora"])
        zeilen += ["Pakete von 1.0 entfernen – %s; der Umzug führt keinen dieser Befehle aus. Zuerst anzeigen:"
                   % PAKETE_WANN, "    dnf remove --assumeno " + namen, "dann:", "    sudo dnf remove " + namen]
        for anzeige, kennung in fremde_coprs():
            zeilen.append("fremdes COPR %s ist eingeschaltet – es kann quickshell, matugen oder kora in einer höheren "
                          "Fassung liefern als alpe-shell/alpe; nachsehen: dnf repoquery --repo=%s quickshell matugen "
                          "kora-icon-theme" % (anzeige, kennung))
    else:
        zeilen.append("Pakete von 1.0 mit der Paketverwaltung entfernen – %s (Arch: zuerst pacman -Rs --print dux-shell "
                      "dux-gop, dann sudo pacman -Rns …; Fedora: zuerst dnf remove --assumeno dms dms-cli dgop, dann "
                      "sudo dnf remove …)" % PAKETE_WANN)
    return zeilen


def pakete_10_punkt():
    """Durchsicht des Maintainers (Nr. 155): der eigene Punkt in «Nächste Handgriffe» für die Pakete von 1.0, mit dem
    Befehl des Systems (zuerst anzeigen, dann mit sudo; nie ausgeführt) – None, wenn unter Arch keines installiert ist."""
    familie = os_familie()
    if familie == "arch":
        namen = " ".join(_pakete_10_namen_arch())
        if not namen:
            return None
        anzeigen, entfernen = "pacman -Rs --print " + namen, "sudo pacman -Rns " + namen
    elif familie == "fedora":
        namen = " ".join(PAKETE_10["fedora"])
        anzeigen, entfernen = "dnf remove --assumeno " + namen, "sudo dnf remove " + namen
    else:
        return ("Nach «aufraeumen» die Pakete von Alpe 1.0 mit der Paketverwaltung entfernen (der Umzug tut es nicht) – "
                "Arch: zuerst «pacman -Rs --print dux-shell dux-gop», dann «sudo pacman -Rns dux-shell dux-gop»; Fedora: "
                "zuerst «dnf remove --assumeno dms dms-cli dgop», dann «sudo dnf remove dms dms-cli dgop».")
    return ("Nach «aufraeumen» die Pakete von Alpe 1.0 entfernen (der Umzug tut es nicht) – zuerst anzeigen: «%s», dann: "
            "«%s»." % (anzeigen, entfernen))


def aufraeumen_probe(ctx):
    weg, genannt = _aufraeumen_kandidaten(umzug_von_dms=von_dms(ctx))
    zeilen = ["entfernt, wenn unverändert seit dem Sichern (liegt im Archiv): ~/%s – %s" % (e["pfad"], e["was"])
              for e in weg] or ["unter ~/.local nichts %szu entfernen" % ("" if von_dms(ctx) else "von 1.0 ")]
    if von_dms(ctx):                              # Plan 7.11 (D3.4)
        zeilen += genannt + pakete_dms_hinweise()
        zeilen.append("Die Ordner von DMS (%s) bleiben, auch nach «alpe umzug aufraeumen»" % QUELLEN_DMS_TEXT)
        return zeilen
    zeilen += genannt + pakete_10_hinweise()
    zeilen.append("Der Bau und die alten Ordner von 1.0 bleiben bis «alpe umzug aufraeumen» (nach dem Neustart)")
    return zeilen


def aufraeumen_aus(ctx):
    """F1.10: erst geplant ins Protokoll, dann entfernen – nur, was unverändert im Archiv liegt (sonst bleibt es und wird
    genannt). Ein Abbruch setzt fort: ein geplanter Eintrag, den es nicht mehr gibt, ist entfernt. ~/.local/lib/alpe geht
    nur, wenn er beim Planen nur Einträge des Schritts enthielt und danach leer ist – seit Option (c) erreicht das kein
    Lauf mehr (der Bau darin bleibt bis «alpe umzug aufraeumen»; T2 zu F1.10b), der Weg bleibt für Protokolle aus der
    Zeit vor (c). Die Pakete von 1.0 nur zeigen."""
    protokoll, ordner = ctx["protokoll"], ctx["ordner"]
    eintrag = protokoll["schritte"].setdefault("aufraeumen", {})
    plan = eintrag.get("plan")
    archiv = os.path.join(ordner, "sicherung.tar.gz")
    # nie durch einen Ordner-Verweis entfernen (Nr. 153 (5)) – bei jedem Lauf geprüft, auch beim Fortsetzen (CA1 zu
    # F1.10a); beim ersten Lauf vor dem Plan, damit der Rückweg eines wartenden Schritts nichts vorfindet
    if plan is None:
        weg, genannt = _aufraeumen_kandidaten(umzug_von_dms=von_dms(ctx))     # K11 der Prüfung zu D3.4
        wege = _aufraeumen_wege(weg, False)
    else:
        wege = _aufraeumen_wege([e for e in plan["weg"] if e["status"] != "fertig"], plan.get("lib_ordner") == "entfernen")
    for v in (verweis_auf_weg(w) for w in wege):
        if v:
            raise SchrittWartet("wartet – " + verweis_meldung(v), "Verweis")
    if plan is None:
        eigene = {os.path.basename(e["pfad"]) for e in weg if os.path.join(HOME, os.path.dirname(e["pfad"])) == LOKAL_LIB}
        lib_ordner = None
        if eigene and os.path.isdir(LOKAL_LIB) and not os.path.islink(LOKAL_LIB) and set(os.listdir(LOKAL_LIB)) == eigene:
            lib_ordner = "entfernen"
        plan = {"weg": [dict(e, status="geplant") for e in weg], "genannt": genannt, "lib_ordner": lib_ordner}
        eintrag["plan"] = plan
        schreibe_protokoll(ordner, protokoll)
    for e in plan["weg"]:
        if e["status"] in ("fertig", "bleibt"):
            continue
        p = os.path.join(HOME, e["pfad"])
        if os.path.lexists(p):
            if ist_geschuetzt(p):
                raise RuntimeError("Schutzliste: %s wird nicht entfernt" % zeige(p))
            nie_in_git_baum(p)
            if not _im_archiv(archiv, p):
                e["status"] = "bleibt"
                print("    ~/%s seit dem Sichern geändert – bleibt" % e["pfad"])
                continue
            os.remove(p)
            ordner_sync(os.path.dirname(p))
            abbruchstelle("nach dem Entfernen von %s" % e["pfad"])
        e["status"] = "fertig"
        print("    entfernt (liegt im Archiv): ~/%s – %s" % (e["pfad"], e["was"]))
    if plan.get("lib_ordner") == "entfernen" and os.path.isdir(LOKAL_LIB) and not os.path.islink(LOKAL_LIB):
        try:
            os.rmdir(LOKAL_LIB)                   # nur leer: was seit dem Planen hinzukam, hält ihn
        except OSError:
            print("    ~/%s bleibt (nicht leer)" % rel(LOKAL_LIB))
        else:
            ordner_sync(os.path.dirname(LOKAL_LIB))
            abbruchstelle("nach dem Entfernen von %s" % rel(LOKAL_LIB))
            print("    ~/%s entfernt (leer)" % rel(LOKAL_LIB))
    schreibe_protokoll(ordner, protokoll)
    for z in plan["genannt"] + (pakete_dms_hinweise() if von_dms(ctx) else pakete_10_hinweise()):
        print("    " + z)
    return {"entfernt": [e["pfad"] for e in plan["weg"] if e["status"] == "fertig"],
            "bleibt": [e["pfad"] for e in plan["weg"] if e["status"] == "bleibt"]}


def aufraeumen_zurueck(ctx):
    """Rückweg (7.10 F1.10): die entfernten Einträge namentlich aus dem Archiv zurück, nie das Archiv als Ganzes – nur
    dort, wo heute nichts liegt; was seither dort neu entstand, bleibt und wird genannt."""
    plan = ctx["protokoll"]["schritte"].get("aufraeumen", {}).get("plan") or {}
    archiv = os.path.join(ctx["ordner"], "sicherung.tar.gz")
    namen = []
    if plan.get("lib_ordner") == "entfernen" and (plan.get("lib_zurueck") or not os.path.lexists(LOKAL_LIB)):
        # vorher ins Protokoll: ein abgebrochener Rückweg hat den Ordner womöglich schon angelegt – der fortgesetzte
        # spielt ihn trotzdem zurück (Rechte und Zeit aus dem Archiv, gesetzt nach dem Inhalt)
        if not plan.get("lib_zurueck"):
            plan["lib_zurueck"] = True
            schreibe_protokoll(ctx["ordner"], ctx["protokoll"])
        namen.append(rel(LOKAL_LIB))
    for e in plan.get("weg", []):
        if e.get("status") == "bleibt":
            continue
        p = os.path.join(HOME, e["pfad"])
        _eigene_reste(p)                          # Temp-Rest eines abgebrochenen Rückwegs (aus_archiv)
        if not os.path.lexists(p):
            namen.append(e["pfad"])
        elif e.get("status") == "fertig" and not _im_archiv(archiv, p):
            print("    ~/%s seit dem Umzug neu angelegt – bleibt" % e["pfad"])
    if namen:
        zurueck, uebersprungen = aus_archiv(archiv, namen)
        if zurueck:
            print("    aus dem Archiv zurück: " + ", ".join("~/" + n for n in zurueck))
        for n in uebersprungen:
            print("    nicht zurückgespielt (fehlt im Archiv oder Sicherung): ~/" + n)


# --- «alpe umzug aufraeumen» (F1.10b; Plan 7.2 Schritt 9, 7.10 F1.10; Auftrag vom 06.12.2026, 1.2) --------------------
# Nach dem Neustart, wenn Alpe 1.1 läuft: entfernt den Bau von 1.0 (Option (c) aus 7.2 Schritt 9, bis zum Entscheid), die
# Quellen, die Schritt 4 umgezogen hat, die Kopien mitgelieferter Plugins unter ~/.config/dms/plugins (Nr. 153 (7)), die
# Quellen in hypr/dms/, die der Schritt «Hyprland» kopiert hat (erst nach der Suche nach Restverweisen), die Zeilen mit der
# Marke HYPR_MARKE und danach leere Ordner. Nur, was laut Protokoll umgezogen ist und unverändert im Archiv liegt; nie die
# Schutzliste, das Archiv oder umzug-1.1/. Erst geplant ins Protokoll (Schlüssel «aufraeumen_befehl» der Generation), dann
# entfernt; ein Abbruch setzt fort. Der Rückweg spielt namentlich aus dem Archiv zurück und setzt die Zeilen mit der Marke
# wieder ein; «alpe umzug --zurueck» nimmt ihn vor allen Schritten zurück.

RE_MARKE = re.compile(r'^\s*(?:# |-- )' + re.escape(HYPR_MARKE))
# Restverweise auf hypr/dms/ (Offen notiert vom 05.12.2026 zu F1.10, Befund 6): der Pfad (auch Platzhalter wie
# hypr/dms/*.conf), Module require("dms.x") bzw. require("dms/x") (auch x/init.lua) und require("dms") bzw. require "dms"
# ohne Untermodul (CB5 zu F1.10b), source/dofile mit relativem dms/. Grenzen (Plan 7.2 Schritt 9): nur *.lua und *.conf;
# ausserhalb von hypr/ nur Einbindungen mit absolutem Pfad oder ~/$HOME; keine Lua-Verkettungen und kein package.path
RE_RESTVERWEIS = (re.compile(r'(?<![\w.\-])hypr/dms(?![\w.\-])'), re.compile(r'require\s*\(?\s*["\']dms(?:[./]|["\'])'),
                  re.compile(r'^\s*source\s*=\s*(?:\./)?dms/'), re.compile(r'dofile\s*\(\s*["\'](?:\./)?dms/'))
RE_EINGEBUNDEN = re.compile(r'^\s*source\s*=\s*(\S.*?)\s*$|dofile\s*\(\s*["\']([^"\']+)["\']')


def _befehl_wurzeln():
    """Die Ordner von 1.0, in denen «aufraeumen» entfernt (und leere Ordner bis hinauf zu ihnen)."""
    return [os.path.join(KONF, "dms"), os.path.join(STATE, "dms"), os.path.join(CACHE, "dms"), HYPR_ALT, LOKAL_LIB]


def _archiv_stand(archiv, namen):
    """Nur lesend, ein Durchgang durch das Archiv: {Name: ("verweis", Ziel) | ("datei", sha256) | ("ordner", None)} für
    die Einträge NAMEN, die es dort gibt (_im_archiv öffnete das Archiv für jede Datei neu)."""
    namen, aus = set(namen), {}
    try:
        with tarfile.open(archiv, "r:gz") as tar:
            for m in tar:
                if m.name not in namen:
                    continue
                if m.issym():
                    aus[m.name] = ("verweis", m.linkname)
                elif m.isdir():
                    aus[m.name] = ("ordner", None)
                elif m.isfile():
                    with tar.extractfile(m) as handle:
                        aus[m.name] = ("datei", hashlib.sha256(handle.read()).hexdigest())
    except (OSError, tarfile.TarError, EOFError):
        return {}
    return aus


def _wie_im_archiv(stand, pfad):
    """Liegt PFAD unverändert im Archiv (STAND aus _archiv_stand) – Datei mit gleichem sha256, Verweis mit gleichem Ziel?"""
    a = stand.get(rel(pfad))
    if a is None:
        return False
    if os.path.islink(pfad):
        return a == ("verweis", os.readlink(pfad))
    return os.path.isfile(pfad) and a == ("datei", _sha256(pfad))


def hypr_restverweise():
    """Nur lesend (Auftrag 1.2): Zeilen, die noch auf hypr/dms/ angewiesen sind (RE_RESTVERWEIS), in jeder *.lua/*.conf
    unter hypr/ ausser hypr/dms/ und den Sicherungen, und in Dateien ausserhalb von hypr/, die eine davon mit Pfad über
    «source =» bzw. dofile(…) einbindet (ein fehlendes Modul bricht die ganze Konfiguration ab). Kommentarzeilen zählen
    nicht. Dazu, nur genannt (Frage 2 zu F1.10a, A): Zeilen, die «dms» aufrufen, auch mit Pfad. → (Restverweise,
    Aufrufe) als «~/Datei: Zeile»."""
    dateien, gesehen, rest, aufrufe = [], set(), [], []
    if os.path.isdir(HYPR):
        for ort, ordner, namen in os.walk(HYPR):
            ordner[:] = sorted(o for o in ordner if not ist_geschuetzt(os.path.join(ort, o))
                               and os.path.join(ort, o) != HYPR_ALT)
            dateien += [os.path.join(ort, n) for n in sorted(namen)]
    while dateien and len(gesehen) < 500:
        p = dateien.pop(0)
        if (p in gesehen or not _hypr_text(p) or ist_geschuetzt(p) or not os.path.isfile(p)
                or p.startswith(HYPR_ALT + os.sep)):
            continue
        gesehen.add(p)
        for z in _lies(p).split("\n"):
            s = z.strip()
            if not s or s.startswith(("#", "--")):
                continue
            if any(r.search(z) for r in RE_RESTVERWEIS):
                rest.append("%s: %s" % (zeige(p), s))
            elif re.search(DMS_BEFEHL + r'\s+\w', z) or RE_LUA_PFAD.search(z):
                aufrufe.append("%s: %s" % (zeige(p), s))
            m = RE_EINGEBUNDEN.search(z)
            if m:
                ziel = re.sub(r'^(?:~|\$HOME)(?=/)', lambda _m: HOME, (m.group(1) or m.group(2)).strip().strip("\"'"))
                if os.path.isabs(ziel):
                    dateien += sorted(glob.glob(ziel))
    return rest, aufrufe


def _befehl_plan(ordner, protokoll):
    """Nur lesend: der Plan von «aufraeumen» aus dem Protokoll der Generation ORDNER – weg (Dateien und Verweise mit
    Gruppe bau/dateien/plugin/hypr), marken (Dateien mit Zeilen der Marke), ordner (die danach leer sind und als Ordner
    im Archiv liegen, die tiefsten zuerst), genannt."""
    s = protokoll.get("schritte", {})
    weg, gesehen = [], set()

    def nimm(p, gruppe):
        r = rel(p)
        if (r in gesehen or os.path.isabs(r) or ist_geschuetzt(r) or not os.path.lexists(p)
                or (os.path.isdir(p) and not os.path.islink(p))):
            return
        gesehen.add(r)
        weg.append({"pfad": r, "gruppe": gruppe, "status": "geplant"})

    bau, genannt = _aufraeumen_kandidaten(bau=True)                      # Option (c)
    for e in bau:
        nimm(os.path.join(HOME, e["pfad"]), "bau")
    dms = protokoll.get("quelle") == "dms"
    if dms:
        # Plan 7.11 (D3.4): nach einem Umzug von DMS bleiben seine Quellen – die Dateien unter den Ordnern von DMS, seine
        # Plugins und die Dateien unter ~/.config/hypr, aus denen der Schritt «Hyprland» kopierte; nur genannt. Die
        # Marken in den umgeschriebenen Dateien von Alpe gehen wie nach 1.0
        genannt.append("Umzug von DMS: die Ordner von DMS (%s) und seine Dateien unter ~/.config/hypr bleiben – DMS ist "
                       "weiter installiert" % QUELLEN_DMS_TEXT)
    d = {} if dms else s.get("dateien", {})
    quellen = [os.path.join(KONF, "dms"), os.path.join(STATE, "dms"), os.path.join(CACHE, "dms")]
    for e in d.get("dateien", []):
        q = os.path.join(HOME, e["quelle"])
        if e.get("status") == "neu" and any(q.startswith(w + os.sep) for w in quellen):
            nimm(q, "dateien")
    eigene, plugins = eigene_plugin_ids(), os.path.join(KONF, "dms", "plugins")
    for e in d.get("plugins_dms_liegen", []):                            # Nr. 153 (7)
        o = os.path.join(plugins, e["ordner"])
        if os.path.islink(o) or not os.path.isdir(o) or _plugin_id(o) != e["id"] or e["id"] not in eigene:
            if os.path.lexists(o):
                genannt.append("%s: als Kopie von %s vermerkt, jetzt ein Verweis oder mit anderer ID – bleibt"
                               % (zeige(o), e["id"]))
            continue
        for ort, unter, namen in os.walk(o):
            unter.sort()
            for n in sorted(namen) + [u for u in unter if os.path.islink(os.path.join(ort, u))]:
                nimm(os.path.join(ort, n), "plugin")
    hp, marken = s.get("hyprland", {}).get("plan") or {}, []
    if hp.get("system") == "hyprland":
        for e in [] if dms else hp.get("kopien", []):
            if e.get("status") == "fertig" and e.get("fall") in ("neu", "gleich", "ersetzen"):
                nimm(os.path.join(HOME, e["quelle"]), "hypr")
        kand = [u["datei"] for u in hp.get("umschreiben", []) if u.get("status") == "fertig"]
        kand += [e["ziel"] for e in hp.get("kopien", []) if e.get("status") == "fertig"
                 and e.get("fall") in ("neu", "ersetzen") and e.get("art") == "datei"]
        for datei in dict.fromkeys(kand):
            p = os.path.join(HOME, datei)
            if _hypr_text(p) and not ist_geschuetzt(p) and os.path.isfile(p) and not os.path.islink(p):
                zeilen = [z.strip() for z in _lies(p).split("\n") if RE_MARKE.match(z)]
                if zeilen:
                    marken.append({"datei": datei, "anzeige": zeilen, "status": "geplant"})
    kandidaten = set()
    for e in weg:
        p = os.path.dirname(os.path.join(HOME, e["pfad"]))
        for w in _befehl_wurzeln():
            if p == w or p.startswith(w + os.sep):
                while True:
                    kandidaten.add(rel(p))
                    if p == w:
                        break
                    p = os.path.dirname(p)
                break
    kandidaten = sorted(kandidaten, key=lambda o: (-o.count("/"), o))
    stand = _archiv_stand(os.path.join(ordner, "sicherung.tar.gz"), kandidaten)
    pfade, leer = {e["pfad"] for e in weg}, set()
    for o in kandidaten:
        p = os.path.join(HOME, o)
        if (not os.path.islink(p) and os.path.isdir(p) and not ist_geschuetzt(p) and stand.get(o) == ("ordner", None)
                and all(rel(os.path.join(p, n)) in pfade | leer for n in os.listdir(p))):
            leer.add(o)
    return {"weg": weg, "marken": marken, "ordner": [{"pfad": o, "status": "geplant"} for o in kandidaten if o in leer],
            "genannt": genannt}


def _befehl_wege(plan, nur_offen=False):
    """Nur lesend: die Ordner, in denen «aufraeumen» entfernt bzw. sein Rückweg schreibt (Nr. 153 (5), wie CA1 zu
    F1.10a) – NUR_OFFEN: nur die noch geplanten Einträge."""
    ok = ("geplant",) if nur_offen else ("geplant", "fertig")
    return ([os.path.dirname(os.path.join(HOME, e["pfad"])) for e in plan.get("weg", []) if e.get("status") in ok]
            + [os.path.dirname(os.path.join(HOME, o["pfad"])) for o in plan.get("ordner", []) if o.get("status") in ok]
            + [os.path.dirname(os.path.join(HOME, m["datei"])) for m in plan.get("marken", []) if m.get("status") in ok])


def _befehl_gruende(protokoll):
    """Nur lesend (F1 zu F1.10b, Wunsch): warum eine Datei in den Ordnern von 1.0 nicht umgezogen ist – {rel: Grund} für
    Kollisionen aus Schritt 4 und Quellen in hypr/dms/ im Fall «bleibt»."""
    s, gruende = protokoll.get("schritte", {}), {}
    for k in s.get("dateien", {}).get("kollisionen", []):
        gruende[k["quelle"]] = "nicht umgezogen (Kollision: ~/%s gab es schon, die Datei von 1.1 blieb)" % k["ziel"]
    for e in (s.get("hyprland", {}).get("plan") or {}).get("kopien", []):
        if e.get("fall") == "bleibt":
            gruende[e["quelle"]] = "nicht umgezogen (%s)" % (
                "die Fassung von 1.1 lag schon in hypr/alpe/" if not e.get("grund") else e["grund"])
    return gruende


def _verwaiste_verweise(plan):
    """Nur lesend (CB6 zu F1.10b): Verweise neben den Ordnern von 1.0 (etwa ~/.local/state/DankMaterialShell → dms), deren
    Ziel «aufraeumen» als leeren Ordner entfernt – sie bleiben und zeigen danach ins Leere."""
    leer = {os.path.realpath(os.path.join(HOME, o["pfad"])) for o in plan["ordner"] if o["status"] != "bleibt"}
    zeilen = []
    for basis in sorted({os.path.dirname(w) for w in _befehl_wurzeln()}):
        try:
            namen = sorted(os.listdir(basis))
        except OSError:
            continue
        for n in namen:
            p = os.path.join(basis, n)
            if os.path.islink(p) and os.path.realpath(p) in leer:
                zeilen.append("%s → %s – zeigt nach dem Aufräumen ins Leere – bleibt; von Hand entfernen"
                              % (zeige(p), os.readlink(p)))
    return zeilen


def _befehl_bleibt(plan, gruende=None):
    """Nur lesend: was in den Ordnern von 1.0 bleibt (Sicherungen, fremde Plugins und .repos, nicht Umgezogenes mit
    Grund aus GRUENDE), ~/dux-shell (nur genannt), verwaiste Verweise und die beim Planen genannten Einträge."""
    zeilen, gruende = list(plan.get("genannt", [])), gruende or {}
    weg = {e["pfad"] for e in plan["weg"] if e["status"] != "bleibt"}
    leer = {o["pfad"] for o in plan["ordner"] if o["status"] != "bleibt"}
    plugins = os.path.join(KONF, "dms", "plugins")
    for w in _befehl_wurzeln():
        if os.path.islink(w):
            zeilen.append("%s ist ein Verweis – bleibt" % zeige(w))
        if os.path.islink(w) or not os.path.isdir(w) or rel(w) in leer:
            continue
        for ort, unter, namen in os.walk(w):
            weiter = []
            for u in sorted(unter):
                pu = os.path.join(ort, u)
                hat = any(x.startswith(rel(pu) + "/") for x in weg)
                if ist_geschuetzt(pu):
                    zeilen.append("%s/ – Sicherung – bleibt" % zeige(pu))
                elif os.path.islink(pu):
                    zeilen.append("%s – Verweis auf einen Ordner – bleibt" % zeige(pu))
                elif ort == plugins and not hat:
                    zeilen.append("%s/ – %s – bleibt" % (zeige(pu), "Plugin-Quellen" if u.startswith(".")
                                                         else "fremdes Plugin (nicht mitgeliefert)"))
                elif not hat and rel(pu) not in leer:
                    zeilen.append("%s/ – nicht umgezogen – bleibt" % zeige(pu))
                else:
                    weiter.append(u)
            unter[:] = weiter
            for n in sorted(namen):
                p = os.path.join(ort, n)
                if rel(p) not in weg:
                    zeilen.append("%s – %s – bleibt" % (zeige(p), "Sicherung" if ist_geschuetzt(p)
                                                         else gruende.get(rel(p), "nicht umgezogen")))
    if os.path.isdir(os.path.join(HOME, "dux-shell")):
        zeilen.append("~/dux-shell/ – Shell-Code von 1.0 (install.sh) – bleibt; von Hand entfernen, wenn du ihn nicht mehr "
                      "brauchst")
    return zeilen + _verwaiste_verweise(plan)


def _befehl_abweichend(ordner, plan):
    """Nur lesend (CB3 zu F1.10b), ein Durchgang durch das Archiv: {rel: Grund} der geplanten Einträge, die heute nicht
    unverändert im Archiv liegen – «aufraeumen» liesse sie liegen."""
    offen = [e["pfad"] for e in plan["weg"] if e["status"] == "geplant"]
    stand = _archiv_stand(os.path.join(ordner, "sicherung.tar.gz"), offen)
    return {r: ("seit dem Sichern geändert" if r in stand else "nicht im Archiv") for r in offen
            if os.path.lexists(os.path.join(HOME, r)) and not _wie_im_archiv(stand, os.path.join(HOME, r))}


def _befehl_liste(plan, aufrufe, abweichend, gruende):
    """Die volle Liste – dieselbe für «--check» und vor der Rückfrage; je Eintrag schon mit dem heutigen Vergleich mit dem
    Archiv (ABWEICHEND aus _befehl_abweichend: bleibt, mit Grund)."""
    titel = (("bau", "Bau von 1.0 (backend.sh; bis zum Neustart braucht ihn die geladene Unit von 1.0)"),
             ("dateien", "nach …/alpe umgezogen (Schritt 4)"),
             ("plugin", "Kopien mitgelieferter Plugins (kommen aus dem Paket)"),
             ("hypr", "nach hypr/alpe/ kopiert (Schritt «Hyprland»)"))
    zeilen = ["Wird entfernt – unverändert seit dem Sichern (alles liegt im Archiv; zurück mit «alpe umzug --zurueck»):"]
    offen = [e for e in plan["weg"] if e["status"] == "geplant" and e["pfad"] not in abweichend
             and os.path.lexists(os.path.join(HOME, e["pfad"]))]
    for gruppe, text in titel:
        es = [e for e in offen if e["gruppe"] == gruppe]
        if es:
            zeilen += ["  %s:" % text] + ["    ~/" + e["pfad"] for e in es]
    marken = [m for m in plan["marken"] if m["status"] == "geplant"]
    if marken:
        zeilen.append("  Zeilen, die der Umzug mit «%s» auskommentiert hat:" % HYPR_MARKE.strip())
        zeilen += ["    ~/%s: %s" % (m["datei"], z) for m in marken for z in m["anzeige"]]
    # ein Ordner, in dem ein abweichender Eintrag liegt, wird nicht leer – er bleibt (auch für die verwaisten Verweise)
    halten = {o["pfad"] for o in plan["ordner"] if any(a.startswith(o["pfad"] + "/") for a in abweichend)}
    ordner = [o for o in plan["ordner"] if o["status"] == "geplant" and o["pfad"] not in halten]
    if ordner:
        zeilen += ["  Ordner, die danach leer sind:"] + ["    ~/%s/" % o["pfad"] for o in ordner]
    if not (offen or marken or ordner):
        zeilen.append("  nichts")
    zeilen += ["Bleibt:"] + ["    ~/%s – %s – bleibt" % (r, g) for r, g in sorted(abweichend.items())]
    sicht = dict(plan, ordner=[dict(o, status="bleibt") if o["pfad"] in halten else o for o in plan["ordner"]])
    zeilen += ["    " + b for b in _befehl_bleibt(sicht, gruende)]
    # T16 der Prüfung zu D3.5N (Plan 7.11, D3.4): nach einem Umzug von DMS bleibt DMS installiert – kein Rat zum Entfernen
    # seiner Pakete, und Aufrufe von «dms» gehen weiter
    dms = (aktuelle_generation()[1] or {}).get("quelle") == "dms"
    if aufrufe and not dms:
        zeilen.append("Zeilen der Hyprland-Konfiguration, die «dms» aufrufen – ohne den Bau und die Pakete von 1.0 gibt es "
                      "den Befehl nicht mehr; von Hand auf alpe-dienst bzw. alpe umstellen:")
        zeilen += ["    " + a for a in aufrufe]
    zeilen += ["Nur gezeigt, nie ausgeführt:"] + ["    " + z for z in (pakete_dms_hinweise() if dms else pakete_10_hinweise())]
    return zeilen


def _befehl_halt(plan):
    """Gründe, nichts zu entfernen: Ordner-Verweise auf den Wegen und auf umzug-1.1 (Nr. 153 (5), CB1 zu F1.10b: Sperre
    und Protokoll entstünden dahinter) und, solange Quellen in hypr/dms/ offen sind, Restverweise darauf (Auftrag 1.2).
    → (Gründe, Aufrufe)."""
    wege = _befehl_wege(plan, True) + [UMZUG]
    gruende = [verweis_meldung(v) for v in sorted({v for v in (verweis_auf_weg(w) for w in wege) if v})]
    rest, aufrufe = hypr_restverweise()
    if any(e["gruppe"] == "hypr" and e["status"] == "geplant" for e in plan["weg"]):
        gruende += ["noch auf hypr/dms/ angewiesen – %s" % r for r in rest]
    return gruende, aufrufe


def _befehl_aus(ordner, protokoll, ab):
    """Entfernt nach dem Plan (fortsetzbar): Einträge, die unverändert im Archiv liegen (sonst «bleibt»), die Zeilen mit
    der Marke (Zeilen und sha256 vorher ins Protokoll), dann leere Ordner, die als Ordner im Archiv liegen."""
    plan = ab["plan"]
    stand = _archiv_stand(os.path.join(ordner, "sicherung.tar.gz"),
                          [e["pfad"] for e in plan["weg"]] + [o["pfad"] for o in plan["ordner"]])
    for e in plan["weg"]:
        if e["status"] != "geplant":
            continue
        p = os.path.join(HOME, e["pfad"])
        if os.path.lexists(p):
            if ist_geschuetzt(p) or ist_geschuetzt(os.path.realpath(os.path.dirname(p))):
                raise RuntimeError("Schutzliste: %s wird nicht entfernt" % zeige(p))
            nie_in_git_baum(p)
            if not _wie_im_archiv(stand, p):
                e["status"] = "bleibt"
                print("    ~/%s seit dem Sichern geändert – bleibt" % e["pfad"])
                continue
            os.remove(p)
            ordner_sync(os.path.dirname(p))
            abbruchstelle("nach dem Entfernen von %s" % e["pfad"])
        e["status"] = "fertig"
    schreibe_protokoll(ordner, protokoll)
    for m in plan["marken"]:
        if m["status"] != "geplant":
            continue
        p = os.path.join(HOME, m["datei"])
        if not os.path.isfile(p) or os.path.islink(p):
            m["status"] = "bleibt"
            continue
        with open(p, "rb") as handle:
            alt = handle.read()
        if m.get("sha_nachher") == hashlib.sha256(alt).hexdigest():
            m["status"] = "fertig"                # ein Abbruch nach dem Ersetzen
            continue
        zeilen = _hypr_zeilen(alt)
        weg_z = [[i, z] for i, z in enumerate(zeilen or []) if RE_MARKE.match(z)]
        if not weg_z:
            m.update(status="fertig", zeilen=[])
            continue
        neu = "\n".join(z for z in zeilen if not RE_MARKE.match(z)).encode("utf-8")
        m.update(zeilen=weg_z, sha_vorher=hashlib.sha256(alt).hexdigest(), sha_nachher=hashlib.sha256(neu).hexdigest())
        schreibe_protokoll(ordner, protokoll)     # vor dem Ersetzen: der Rückweg setzt genau diese Zeilen wieder ein
        if not _ersetze_bytes(p, alt, neu):
            raise SchrittFehler("~/%s wurde während des Aufräumens geändert – nichts ersetzt; danach nochmals «alpe umzug "
                                "aufraeumen»" % m["datei"])
        m["status"] = "fertig"
        schreibe_protokoll(ordner, protokoll)
        print("    ~/%s: %d Zeile(n) mit der Marke entfernt" % (m["datei"], len(weg_z)))
    for o in plan["ordner"]:
        if o["status"] != "geplant":
            continue
        p = os.path.join(HOME, o["pfad"])
        if not os.path.lexists(p):
            o["status"] = "fertig"
            continue
        try:
            if os.path.islink(p) or ist_geschuetzt(p) or stand.get(o["pfad"]) != ("ordner", None):
                raise OSError
            os.rmdir(p)                           # nur leer: was seit dem Planen hinzukam oder bleibt, hält ihn
        except OSError:
            o["status"] = "bleibt"
            print("    ~/%s/ bleibt (nicht leer)" % o["pfad"])
            continue
        ordner_sync(os.path.dirname(p))
        abbruchstelle("nach dem Entfernen von %s" % o["pfad"])
        o["status"] = "fertig"
    schreibe_protokoll(ordner, protokoll)


def aufraeumen_befehl_zurueck(ctx):
    """Rückweg von «aufraeumen» (vor allen Schritten): die Zeilen mit der Marke wieder einsetzen – nur, solange die Datei
    genau so ist wie nach dem Aufräumen –, dann Ordner und Einträge namentlich aus dem Archiv, nur wo heute nichts liegt."""
    plan = (ctx["protokoll"].get("aufraeumen_befehl") or {}).get("plan") or {}
    archiv = os.path.join(ctx["ordner"], "sicherung.tar.gz")
    for m in plan.get("marken", []):
        if not m.get("zeilen"):
            continue
        p = os.path.join(HOME, m["datei"])
        _eigene_reste(p)
        if not os.path.isfile(p) or os.path.islink(p):
            print("    ~/%s fehlt oder ist ein Verweis – die Zeilen mit der Marke kommen nicht zurück" % m["datei"])
            continue
        with open(p, "rb") as handle:
            if hashlib.sha256(handle.read()).hexdigest() == m["sha_vorher"]:
                continue                          # schon wie vor dem Aufräumen (auch nach einem Abbruch)

        def einsetzen(alt, m=m):
            if hashlib.sha256(alt).hexdigest() != m["sha_nachher"]:
                return None
            zeilen = _hypr_zeilen(alt)
            for i, z in m["zeilen"]:
                zeilen.insert(i, z)
            return "\n".join(zeilen).encode("utf-8")
        if _zurueck_ersetzen(p, einsetzen):
            print("    ~/%s: Zeilen mit der Marke wieder eingesetzt" % m["datei"])
        else:
            print("    ~/%s seit dem Aufräumen geändert – die Zeilen mit der Marke kommen nicht zurück: %s"
                  % (m["datei"], " | ".join(z for _i, z in m["zeilen"])))
    # die Ordner, die zurückkommen, stehen vor dem ersten Zurückspielen im Protokoll: ein abgebrochener Rückweg hat sie
    # womöglich schon angelegt – der fortgesetzte spielt sie trotzdem zurück (Rechte und Zeit aus dem Archiv, gesetzt nach
    # dem Inhalt; wie lib_zurueck in Schritt 10)
    if plan.get("ordner_zurueck") is None:
        plan["ordner_zurueck"] = [o["pfad"] for o in sorted(plan.get("ordner", []), key=lambda o: o["pfad"].count("/"))
                                  if o.get("status") != "bleibt" and not os.path.lexists(os.path.join(HOME, o["pfad"]))]
        schreibe_protokoll(ctx["ordner"], ctx["protokoll"])
    namen = list(plan["ordner_zurueck"])
    for e in plan.get("weg", []):
        if e.get("status") == "bleibt":
            continue
        p = os.path.join(HOME, e["pfad"])
        if os.path.isdir(os.path.dirname(p)):
            _eigene_reste(p)                      # Temp-Rest eines abgebrochenen Rückwegs (aus_archiv)
        if not os.path.lexists(p):
            namen.append(e["pfad"])
        elif e.get("status") == "fertig" and not _im_archiv(archiv, p):
            print("    ~/%s seit dem Aufräumen neu angelegt – bleibt" % e["pfad"])
    if namen:
        zurueck, uebersprungen = aus_archiv(archiv, namen)
        if zurueck:
            print("    aus dem Archiv zurück: %d Einträge (etwa ~/%s)" % (len(zurueck), zurueck[0]))
        for n in uebersprungen:
            print("    nicht zurückgespielt (fehlt im Archiv oder Sicherung): ~/" + n)


def boot_kennung():
    """Nur lesend (B3 zu F1.10b, geparkt; bis zum Entscheid (b)): die Kennung des laufenden Starts des Rechners aus
    /proc/sys/kernel/random/boot_id, None, wenn sie sich nicht lesen lässt. Im Test (testbetrieb) ALPE_UMZUG_BOOT_ID."""
    if testbetrieb() and os.environ.get("ALPE_UMZUG_BOOT_ID"):
        return os.environ["ALPE_UMZUG_BOOT_ID"]
    try:
        with open("/proc/sys/kernel/random/boot_id", encoding="ascii") as handle:
            return handle.read().strip() or None
    except (OSError, ValueError):
        return None


def _befehl_nicht_bereit(ordner, protokoll):
    """CB2 zu F1.10b: Text, warum «aufraeumen» nicht läuft – der Umzug ist nicht abgeschlossen (Marke fertig fehlt, ein
    Schritt nicht fertig) oder ein Rückweg ist begonnen; sonst None."""
    schritte = protokoll.get("schritte", {})
    if ((protokoll.get("aufraeumen_befehl") or {}).get("status") == "zurueckgenommen"
            or any(schritte.get(s[0], {}).get("status") == "zurueckgenommen" for s in SCHRITTE)):
        return "Rückweg begonnen – zuerst «alpe umzug --zurueck» zu Ende"
    if not os.path.isfile(os.path.join(ordner, "fertig")) or any(
            schritte.get(s[0], {}).get("status") != "fertig" for s in SCHRITTE):
        return ("Umzug nicht abgeschlossen oder Rückweg begonnen (die Marke fertig fehlt) – zuerst «alpe umzug» bzw. «alpe "
                "umzug --zurueck» zu Ende")
    return None


def _gleicher_start(protokoll):
    """B3 zu F1.10b (bis zum Entscheid (b)): Lief der Umzug in diesem Start des Rechners und ohne «--jetzt»? Dann läuft
    womöglich noch 1.0, und ein Neustart von dms.service bräuchte den Bau (Befund 1 zu F1.10a)."""
    boot = protokoll.get("boot_id")
    return bool(boot) and not protokoll.get("umgeschaltet") and boot == boot_kennung()


GLEICHER_START = ("der Rechner wurde seit dem Umzug nicht neu gestartet – Alpe 1.0 läuft womöglich noch und braucht den "
                  "Bau (ein Neustart von dms.service fände ihn nicht mehr). Erst nach dem Neustart des Rechners")


def aufraeumen_befehl(nur_zeigen):
    """«alpe umzug aufraeumen [--check]» (Auftrag 1.2): nur nach einem abgeschlossenen Umzug ohne begonnenen Rückweg (CB2)
    und erst nach einem Neustart des Rechners oder «--jetzt» (B3, bis zum Entscheid (b)); zeigt die volle Liste (mit
    --check nur das, ohne jede Änderung); sonst nur an einem Terminal und nach Rückfrage. Rückgabewerte: 0 fertig, nichts
    zu tun oder abgelehnt; 1 kein abgeschlossener Umzug, Rückweg begonnen, kein Neustart seit dem Umzug oder angehalten;
    2 kein Terminal; 4 Ordner-Verweis (auch auf umzug-1.1) oder Restverweis auf hypr/dms/ (nichts geschrieben); 75 ein
    anderer Lauf hält die Sperre."""
    ordner, protokoll = aktuelle_generation()
    kopf = "alpe umzug aufraeumen" + (" – Probelauf (ändert nichts)" if nur_zeigen else "")
    sich = basis_in_sicherung()
    if sich:                                      # Teil 3 vom 11.12.2026 (A1): nie durch einen Basisordner in eine Sicherung
        print("%s: %s – %s" % (kopf, "hielte an" if nur_zeigen else "angehalten", sicherung_meldung(sich)))
        return 1
    if protokoll is None or protokoll.get("status") != "fertig":
        print("%s: kein fertiger Umzug%s – zuerst «alpe umzug», nach dem Neustart dann «alpe umzug aufraeumen»; nichts "
              "geändert." % (kopf, "" if protokoll is None else " (Status: %s)" % status_text(protokoll.get("status"))))
        return 1
    grund = _befehl_nicht_bereit(ordner, protokoll)
    if grund:
        print("%s: %s; nichts geändert." % (kopf, grund))
        return 1
    if not nur_zeigen and not sys.stdin.isatty():
        print("alpe umzug aufraeumen: nur an einem Terminal (es zeigt die Liste und fragt vor dem Entfernen) – nichts "
              "geändert; die Liste zeigt «alpe umzug aufraeumen --check».")
        return 2
    ab = protokoll.get("aufraeumen_befehl") or {}
    if ab.get("status") == "fertig":
        print("%s: schon aufgeräumt (%s) – nichts zu tun. Rückweg: alpe umzug --zurueck" % (kopf, ab.get("fertig", "?")))
        return 0
    if not nur_zeigen and _gleicher_start(protokoll):
        print("%s: %s; nichts geändert. Die Liste zeigt «alpe umzug aufraeumen --check»." % (kopf, GLEICHER_START))
        return 1
    plan = ab.get("plan") or _befehl_plan(ordner, protokoll)
    gruende, aufrufe = _befehl_halt(plan)
    print("%s: %s" % (kopf, zeige(os.path.join(ordner, "protokoll.json"))))
    for z in _befehl_liste(plan, aufrufe, _befehl_abweichend(ordner, plan), _befehl_gruende(protokoll)):
        print(z)
    if gruende:
        print(("Hielte an, nichts geschrieben (Rückgabewert 4):" if nur_zeigen else "Angehalten, nichts geschrieben:")
              + "".join("\n    " + g for g in gruende)
              + "\n    Ausweg: die Zeilen auf hypr/alpe/ umstellen bzw. den Verweis auflösen, dann nochmals «alpe umzug "
                "aufraeumen»")
        return 0 if nur_zeigen else 4
    if nur_zeigen:
        if _gleicher_start(protokoll):
            print("«alpe umzug aufraeumen» lehnte jetzt ab (Rückgabewert 1): %s." % GLEICHER_START)
        return 0
    offen = any(x["status"] == "geplant" for x in plan["weg"] + plan["marken"] + plan["ordner"])
    if not offen and not ab.get("plan"):
        print("Nichts zu entfernen – nichts geändert.")
        return 0
    if offen:
        print("Diese Einträge entfernen? Erst nach dem Neustart des Rechners, wenn Alpe 1.1 läuft. [j/N] ", end="")
        sys.stdout.flush()
        if sys.stdin.readline().strip().lower() not in ("j", "ja", "y"):
            print("Nichts entfernt.")
            return 0
    else:
        # ein Abbruch nach dem letzten Entfernen: nichts mehr offen – nur noch den Abschluss nachholen (ohne Rückfrage)
        print("Nichts mehr zu entfernen – das Aufräumen wird abgeschlossen.")
    sperre = sperre_nehmen()
    if sperre is None:
        print("Ein anderer Umzug läuft gerade (Sperre) – später nochmals «alpe umzug aufraeumen».")
        return 75
    try:
        # unter der Sperre neu lesen und neu prüfen: ein anderer Lauf kann seit der Liste etwas geändert haben; vorher die
        # eigenen Temp-Reste eines abgebrochenen Laufs weg (wie umziehen und zuruecknehmen)
        reste_entfernen(UMZUG)
        ordner_jetzt, protokoll = aktuelle_generation()
        if (ordner_jetzt != ordner or protokoll.get("status") != "fertig" or _befehl_nicht_bereit(ordner, protokoll)
                or _gleicher_start(protokoll)):
            print("Der Umzug hat sich seit der Liste geändert – nichts entfernt; nochmals «alpe umzug aufraeumen».")
            return 1
        reste_entfernen(ordner)
        ab = protokoll.setdefault("aufraeumen_befehl", {})
        if ab.get("status") == "fertig":
            print("Schon aufgeräumt – nichts zu tun.")
            return 0
        plan = ab.get("plan") or plan
        gruende, _a = _befehl_halt(plan)
        if gruende:
            print("Angehalten, nichts geschrieben:" + "".join("\n    " + g for g in gruende))
            return 4
        if not ab.get("plan"):
            ab.update(plan=plan, begonnen=time.strftime("%Y-%m-%dT%H:%M:%S"))
        ab["status"] = "laeuft"
        schreibe_protokoll(ordner, protokoll)
        try:
            _befehl_aus(ordner, protokoll, ab)
        except (SchrittFehler, RuntimeError, OSError) as fehler:
            if isinstance(fehler, OSError):
                fehler = "%s: %s" % (fehler.strerror or fehler, zeige(fehler.filename) if fehler.filename else "?")
            schreibe_protokoll(ordner, protokoll)
            print("Aufräumen angehalten – %s – Ursache beheben, dann nochmals «alpe umzug aufraeumen»" % fehler)
            return 1
        ab.update(status="fertig", fertig=time.strftime("%Y-%m-%dT%H:%M:%S"))
        schreibe_protokoll(ordner, protokoll)
        print("Aufgeräumt: %d Einträge entfernt, %d bleiben (seit dem Sichern geändert); Zeilen mit der Marke in %d "
              "Dateien; %d leere Ordner entfernt. Rückweg: alpe umzug --zurueck"
              % (len([e for e in plan["weg"] if e["status"] == "fertig"]),
                 len([e for e in plan["weg"] if e["status"] == "bleibt"]),
                 len([m for m in plan["marken"] if m["status"] == "fertig" and m.get("zeilen")]),
                 len([o for o in plan["ordner"] if o["status"] == "fertig"])))
        return 0
    except ResteFehler as fehler:                 # H-b (11.12.2026): statt Absturz nennen, 3
        print("alpe umzug aufraeumen: angehalten – %s: %s" % (zeige(fehler.filename) if fehler.filename else zeige(UMZUG),
                                                             fehler.strerror or fehler))
        return 3
    finally:
        os.close(sperre)


# Plan 7.11 (0.8 Nr. 157 (6)): Merkmale von Alpe 1.0 – die eine Liste. get.sh führt eine Kopie (merkmale_10 dort; es läuft
# vor dem Paket, ohne dieses Werkzeug), ein Test hält beide gleich. Je Eintrag (Art, Basis, Pfad): Basis «konf» =
# XDG_CONFIG_HOME, «heim» = HOME. Gelesen aus install.sh, bootstrap.sh, tools/backend.sh und plugins/ von v1.0.
# alpe-namen-ausnahme: umzug-ende – Merkmale von 1.0 (Unit und Ordner von 1.0)
MERKMALE_10 = (
    ("datei", "konf", "systemd/user/dms.service.d/zz-alpe-name.conf"),      # install.sh
    ("datei", "konf", "systemd/user/dms.service.d/alpe.conf"),              # bootstrap.sh
    ("datei", "konf", "systemd/user/dms.service.d/zz-alpe-backend.conf"),   # tools/backend.sh use alpe
    ("datei", "konf", "alpe/kopfleiste-eingerichtet"),                      # install.sh (Marke)
    ("datei", "konf", "alpe/titelleisten-eingerichtet-2"),                  # install.sh (Marke)
    ("verweis-tools-alpe", "heim", ".local/bin/alpe"),                      # install.sh: Verweis auf …/tools/alpe (Baum wie 1.0)
    ("plugin", "konf", "dms/plugins"),                                      # ID in plugin.json, siehe PLUGIN_IDS_10
    ("datei", "konf", "hypr/alpe.conf"),                                    # bootstrap.sh
    ("repo", "heim", "alpe"),                                               # Repository von 1.0 (.git, BASE, Patches)
    ("ordner-zweig-alpe", "heim", "dux-shell"),                             # Shell-Code von 1.0 (Zweig alpe)
)
# alpe-namen-ausnahme: umzug-ende
PLUGIN_IDS_10 = ("alpeMeteoSwiss", "alpeRadar", "alpeSport")              # plugins/ von v1.0
# Plan 7.11 (D3.3): Dateien der Pakete von DMS unter Fedora (dms, dms-cli, dgop) – so zählt befund() sie ohne rpm
# alpe-namen-ausnahme: umzug-ende – Pakete von DMS
DATEIEN_DMS_FEDORA = ("usr/lib/systemd/user/dms.service", "usr/bin/dms", "usr/bin/dgop")
# alpe-namen-ausnahme: umzug-ende
# Meldung bei «DMS erkannt» (Plan 7.11): Alpe läuft daneben, nichts umzuziehen
DMS_ERKANNT = ("DMS erkannt, aber kein Merkmal von Alpe 1.0 – Alpe läuft neben DMS mit eigenen Einstellungen; nichts "
               "umzuziehen. Die Einstellungen von DMS übernimmt auf Wunsch «alpe umzug --von-dms» (zuerst ansehen: "
               "«alpe umzug --check --von-dms»).")
# Plan 7.11 (D3.4): die Ordner von DMS, die ein Umzug von DMS als Quelle liest und die «aufraeumen» danach liegen lässt
QUELLEN_DMS_TEXT = "~/.config/dms, ~/.local/state/dms, ~/.cache/dms"
# T7 der Prüfung zu D3.4: was der Umzug von DMS ändert – derselbe Satz im Probelauf und vor der Rückfrage
VON_DMS_UMFANG = ("Alpe 1.1 übernimmt die Einstellungen von DMS (Kopien; die von DMS bleiben in %s) und startet statt DMS: "
                  "dms.service wird ausgeschaltet und alpe.service eingeschaltet, Drop-ins an dms.service bleiben stehen "
                  "(unter KDE legt der Umzug alpe.service.d/kde.conf mit QT_QPA_PLATFORMTHEME=kde an), unter Hyprland werden hyprland.lua und die Teile unter hypr/dms auf Alpe umgeschrieben bzw. "
                  "kopiert. DMS bleibt installiert, seine Ordner bleiben auch nach «alpe umzug aufraeumen». «alpe umzug "
                  "--zurueck» nimmt alles zurück." % QUELLEN_DMS_TEXT)


def von_dms(ctx):
    """Plan 7.11 (D3.4): kommt dieser Umzug von DMS ohne Alpe 1.0 (Protokoll «quelle: dms»; im Probelauf ctx["quelle"])?"""
    return ctx.get("quelle") == "dms" or (ctx.get("protokoll") or {}).get("quelle") == "dms"
# K2 der Prüfung zu D3.1: zeilenweise wie grep in get.sh (nur Leerzeichen und Tabulatoren zwischen den Teilen, kein
# Zeilenwechsel) – in beiden Fassungen gleich gelesen, nie der Ordnername
_PLUGIN_ID_RE = re.compile(r'"id"[ \t]*:[ \t]*"([^"\n]*)"')


def baum_wie_10(baum):
    """D3.7 (Nachtrag zu 0.8 Nr. 157, Merkmale 3 und 6, Weg (c)): ist BAUM aufgebaut wie das Repository von Alpe 1.0 – eine
    Datei BASE und mindestens eine shell/*.patch, aber kein shell/shell.qml (das hat erst 1.1)? Gelesen an v1.0: BASE,
    shell/0000-…patch, shell/0001-Alpe-1.0-Zugerberg.patch."""
    shell = os.path.join(baum, "shell")
    try:
        patches = [n for n in os.listdir(shell) if n.endswith(".patch") and not n.startswith(".")]   # wie der Glob in get.sh
    except OSError:
        patches = []
    return (os.path.isfile(os.path.join(baum, "BASE")) and bool(patches)
            and not os.path.lexists(os.path.join(shell, "shell.qml")))


def zweig_alpe(baum):
    """D3.7: steht der Git-Arbeitsbaum BAUM auf dem Zweig «alpe» (wie install.sh von 1.0 es verlangte: HEAD
    «ref: refs/heads/alpe»)? .git als Ordner oder als Datei «gitdir: …»."""
    git = os.path.join(baum, ".git")
    if os.path.isfile(git):
        zeilen = [m.group(1).strip() for m in (re.match(r"\s*gitdir:\s*(.*)", z) for z in _lies(git).splitlines()) if m]
        if not zeilen or not zeilen[0]:
            return False
        git = zeilen[0] if os.path.isabs(zeilen[0]) else os.path.join(baum, zeilen[0])
    return (_lies(os.path.join(git, "HEAD")).splitlines() or [""])[0].strip() == "ref: refs/heads/alpe"   # wie get.sh


def merkmale_10():
    """Nur lesend: die Merkmale von Alpe 1.0, die auf diesem Rechner liegen, je eine Zeile (Pfad wie zeige()), in der
    Reihenfolge von MERKMALE_10; Plugins nach Ordnername. Ein Plugin zählt an der ersten «"id": "…"» in plugin.json (wie
    get.sh, nicht am Ordnernamen). D3.7 (Weg (c)): ~/alpe nur als Repository im Aufbau von 1.0 (baum_wie_10, mit .git),
    ~/dux-shell nur auf dem Zweig alpe, ~/.local/bin/alpe nur mit einem Ziel …/tools/alpe in einem Baum wie 1.0 – so
    zählen das Repository von 1.1 (etwa von «get.sh --aus-quelle») und der Verweis aus dessen Installation nie."""
    aus = []
    for art, basis, rel in MERKMALE_10:
        pfad = os.path.join(KONF if basis == "konf" else HOME, rel)
        if art == "datei":
            if os.path.lexists(pfad) and not os.path.isdir(pfad):
                aus.append(zeige(pfad))
        elif art == "verweis-tools-alpe":
            if (os.path.islink(pfad) and os.readlink(pfad).endswith("/tools/alpe")
                    and baum_wie_10(os.path.dirname(os.path.dirname(os.path.realpath(pfad))))):
                aus.append(zeige(pfad))
        elif art == "plugin":
            try:
                ordner = sorted(os.listdir(pfad))
            except OSError:
                ordner = []
            for name in ordner:
                if name.startswith(".") or not os.path.isdir(os.path.join(pfad, name)):
                    continue                      # wie der Glob */ in get.sh: keine versteckten Ordner, keine Dateien
                m = _PLUGIN_ID_RE.search(_lies(os.path.join(pfad, name, "plugin.json")))
                if m and m.group(1) in PLUGIN_IDS_10:
                    aus.append(zeige(os.path.join(pfad, name)))
        elif art == "repo":
            if os.path.isdir(pfad) and os.path.lexists(os.path.join(pfad, ".git")) and baum_wie_10(pfad):
                aus.append(zeige(pfad))
        elif art == "ordner-zweig-alpe":
            if os.path.isdir(pfad) and zweig_alpe(pfad):
                aus.append(zeige(pfad))
    return aus


def _pakete_dms():
    """Nur lesend: liegt ein Paket von DMS (Arch über die Datenbank von pacman, auch über %PROVIDES%; Fedora an einer Datei
    des Pakets unter der Wurzel – K4 der Prüfung zu D3.1: dms die Unit, dms-cli /usr/bin/dms nach distro/fedora/dms.spec
    von DMS, dgop /usr/bin/dgop nach dgop.spec; ohne rpm)?"""
    familie = os_familie()
    if familie == "arch":
        return any(_pacman_installiert(p) for p in PAKETE_10["arch"])
    if familie == "fedora":
        return any(os.path.exists(os.path.join(WURZEL, p)) for p in DATEIEN_DMS_FEDORA)
    return False


def _art(spuren, merkmale):
    """Plan 7.11: «1.0» mit Spuren von DMS (ohne Pakete) und einem Merkmal, «dms» mit Spuren oder Paket ohne Merkmal,
    sonst «»."""
    if spuren and merkmale:
        return "1.0"
    if not merkmale and (spuren or _pakete_dms()):
        return "dms"
    return ""


def dms_art():
    """Nur lesend und schnell (ohne Platz und Archiv wie befund()): die Art des Rechners nach Plan 7.11 – für
    «--auskunft art» (tools/einrichten.sh, tools/kde-sitzung.sh, alpe doctor)."""
    systemd = os.path.join(KONF, "systemd", "user")
    spuren = os.path.isfile(os.path.join(KONF, "dms", "settings.json"))
    try:
        namen = os.listdir(systemd)
    except OSError:
        namen = []
    spuren = spuren or any(n.endswith(".wants") and os.path.lexists(os.path.join(systemd, n, "dms.service")) for n in namen)
    try:
        spuren = spuren or any(n.endswith(".conf") for n in os.listdir(os.path.join(systemd, "dms.service.d")))
    except OSError:
        pass
    return _art(spuren, merkmale_10())


def befund():
    """Was 1.0 hinterlassen hat (nur lesen): erkannt, System, Fundstellen, Paket, Platz. Plan 7.11: dazu «spuren» (von DMS,
    ohne Pakete – dasselbe, was «erkannt» zählt), «merkmale» (von Alpe 1.0) und «art» («1.0», «dms» oder «»); «erkannt»
    behält bis D3.3 seine Bedeutung."""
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
    spuren = list(funde)
    merkmale = merkmale_10()
    # Plan 7.11 (D3.3, 0.8 Nr. 157 (6)): «erkannt» heisst Alpe 1.0 – Spuren von DMS (ohne Pakete, Nr. 156 (2)) und mindestens
    # ein Merkmal von 1.0; Spuren ohne Merkmal heissen «DMS erkannt» (art «dms»)
    erkannt = bool(spuren) and bool(merkmale)
    art = _art(bool(spuren), merkmale)
    lokal = os.path.join(HOME, ".local", "bin", "alpe")
    if os.path.islink(lokal):
        funde.append("%s → %s (verdeckt /usr/bin/alpe)" % (zeige(lokal), os.readlink(lokal)))
    if os.path.isdir(os.path.join(HOME, "dux-shell")):
        funde.append("Shell-Code von 1.0: ~/dux-shell (bleibt)")
    # Nr. 153 (5): Ordner, die Verweise sind – in den Quellen (nur genannt, nicht kopiert) und auf den Wegen, auf denen
    # der Umzug schreiben würde (dort hält er an)
    for v in ordner_verweise():
        funde.append("Ordner als Verweis: ~/%s → %s (Quelle; wird nicht kopiert, nur genannt)"
                     % (v, os.readlink(os.path.join(HOME, v))))
    for v in sorted(set(filter(None, [verweis_auf_weg(UMZUG)])) | set(schreib_verweise(dateien_paare(False), WP_VOLL))):
        funde.append("Ordner als Verweis: %s → %s (der Umzug schreibt nicht hindurch und hält dort an)"
                     % (zeige(v), os.readlink(v)))
    for b in basis_verweise():                    # Nr. 154 (1): nur genannt, hält nichts an
        funde.append("Basisordner als Verweis: %s → %s (zählt nicht als Ordner-Verweis, hält nichts an)"
                     % (zeige(b), os.readlink(b)))
    for g in git_baeume_10():                     # Nr. 154 (10): dorthin schreibt der Umzug nie
        if g == os.path.realpath(os.path.join(HOME, "dux-shell")):
            continue                              # oben schon genannt
        funde.append("Git-Arbeitsbaum von 1.0: %s (der Umzug schreibt dort nie)" % zeige(g))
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
            "frei": frei, "spuren": spuren, "merkmale": merkmale, "art": art}


def _mb(n):
    return "%d MB" % ((n + 1024 * 1024 - 1) // (1024 * 1024))


def pruefen_probe(ctx):
    b = ctx["befund"]
    namen = {"kde": "KDE Plasma mit KWin", "hyprland": "Hyprland"}
    # Offen notiert vom 13.12.2026 (Prüfung zu 3.1, Befund 2; Nachtlauf vom 14.12.2026, Teil 2): bei einer laufenden
    # Generation das System aus Schritt 1 (_system), wie Halt und übrige Proben – nicht das der Sitzung; weicht die Sitzung
    # ab, steht sie dahinter
    system = _system(ctx)
    zeile = "System: %s" % namen.get(system, "nicht erkannt")
    if system and b["system"] != system:
        zeile += " (in Schritt 1 festgehalten; diese Sitzung: %s)" % namen.get(b["system"], "nicht erkannt")
    zeilen = [zeile]
    # T7 der Prüfung zu D3.4: im Umzug von DMS heissen die Fundstellen «von DMS» (nur die Anzeige)
    zeilen += ["gefunden: " + (f.replace(" von 1.0", " von DMS") if von_dms(ctx) else f) for f in b["funde"]]
    zeilen.append("Paket alpe-shell: %s" % ("installiert" if b["paket"] else
                                           "fehlt (der Umzug zeigt den Befehl zum Installieren und wartet)"))
    zeilen.append("Platz: frei %s, nötig etwa %s" % (_mb(b["frei"]), _mb(b["noetig"])))
    aussen = xdg_ausserhalb()
    if aussen:                                    # Nr. 155 (7): derselbe Halt wie beim Umzug
        zeilen.append("hält an (Rückgabewert 1): " + xdg_meldung(aussen))
    sich = basis_in_sicherung()
    if sich:                                      # Teil 3 vom 11.12.2026 (A1): derselbe Halt wie beim Umzug
        zeilen.append("hält an (Rückgabewert 1): " + sicherung_meldung(sich))
    hv, hfehler = hypr_vorab_sicher(b["system"])
    if hfehler:                                   # Prüfung zu 3.2 vom 13.12.2026, Befund 1: derselbe Halt wie beim Umzug
        zeilen.append("hält an (Rückgabewert 1): " + hfehler)
    if hv:                                        # 0.8 Nr. 160 (7), Nr. 161 (2): derselbe Halt wie beim Umzug
        zeilen.append("hält an (Rückgabewert 4): " + hypr_verweis_meldung(hv[0]))
    return zeilen


def pruefen_aus(ctx):
    b = ctx["befund"]
    if not b["system"]:
        raise SchrittFehler("Sitzung weder KDE noch Hyprland erkannt (XDG_CURRENT_DESKTOP) – Umzug angehalten")
    if b["frei"] < b["noetig"]:
        raise SchrittFehler("zu wenig Platz: frei %s, nötig etwa %s" % (_mb(b["frei"]), _mb(b["noetig"])))
    if xdg_ausserhalb():                          # Nr. 155 (7); umziehen hält schon vorher an, ohne etwas zu schreiben
        raise SchrittFehler(xdg_meldung(xdg_ausserhalb()))
    if basis_in_sicherung():                      # Teil 3 vom 11.12.2026 (A1); ebenso
        raise SchrittFehler(sicherung_meldung(basis_in_sicherung()))
    # K1 zu 0.2: die Git-Bäume von 1.0 einmal festhalten – spätere Schritte entfernen ihre Quellen (Drop-ins, alpe.conf)
    return {"system": b["system"], "funde": b["funde"], "paket": b["paket"], "git_baeume": git_baeume_10()}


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
    ("sperre", "Sperrbildschirm und Standbild", sperre_probe, sperre_aus, sperre_zurueck),
    ("kuerzel", "Kürzel", kuerzel_probe, kuerzel_aus, kuerzel_zurueck),     # Plan 7.2 Schritt 6 (F1.6)
    ("hyprland", "Hyprland", hyprland_probe, hyprland_aus, hyprland_zurueck),  # Plan 7.4 Schritte 1–4, 6 (F1.8)
    ("dienste", "Dienste", dienste_probe, dienste_aus, dienste_zurueck),     # Plan 7.2 Schritt 7 (F1.7)
    # Plan 7.2 Schritt 9 (F1.9a): nach «Dienste» – ein Ordner-Verweis bei einem Programm (Dotfiles) hält dann nur noch die
    # kosmetische Umstellung auf, nicht den Wechsel zu 1.1 (altnamen.go hält die alten Namen bis dahin aktuell)
    ("einbindungen", "Einbindungen", einbindungen_probe, einbindungen_aus, einbindungen_zurueck),  # Plan 7.6 (F1.9a)
    # Plan 7.2 Schritt 9 (F1.10): zuletzt – entfernt Befehle und den Bau von 1.0 unter ~/.local, zeigt die Pakete
    ("aufraeumen", "Aufräumen", aufraeumen_probe, aufraeumen_aus, aufraeumen_zurueck),
)

# --- Abläufe --------------------------------------------------------------------------------------------------------


def status_text(s, worauf=None):
    if s == "wartet" and worauf == "Verweis":
        return "wartet auf das Auflösen eines Ordner-Verweises"
    return {"fertig": "fertig", "begonnen": "begonnen, wird fortgesetzt", "zurueckgenommen": "zurückgenommen",
            "fehler": "angehalten", "wartet": "wartet auf Paket",
            "nur_dateien": "nur Dateien (der volle Umzug holt den Rest nach)"}.get(s, "offen")


def aktuelle_generation():
    """(Ordner, Protokoll) der jüngsten Generation oder (None, None)."""
    liste = generationen()
    if not liste:
        return None, None
    return liste[-1], lies_protokoll(liste[-1])


def _von_dms_abweisen(b):
    """Plan 7.11 (D3.4): «--von-dms» ohne «DMS erkannt» – Rückgabewert und Meldung (nichts geändert)."""
    if b["erkannt"]:
        print("Alpe 1.0 erkannt – «--von-dms» gilt nur für einen Rechner mit DMS ohne Alpe 1.0; den Umzug von 1.0 zeigt "
              "«alpe umzug --check». Nichts geändert.")
        return 1
    print("Keine Einstellungen von DMS gefunden – nichts umzuziehen.")
    return 0


def _eigene_einstellungen_zeile():
    """T3 (b) der Prüfung zu D3.3: hat Alpe schon eigene Einstellungen, bleiben sie (Kollision, nie überschrieben)."""
    neu = os.path.join(KONF, "alpe", "settings.json")
    if os.path.lexists(neu):
        return ("Alpe hat schon eigene Einstellungen (%s) – sie bleiben; die Einstellungen von DMS werden dafür nicht "
                "übernommen (Kollision, nie überschrieben). Wer die von DMS will: die eigene Datei vorher selbst "
                "umbenennen." % zeige(neu))
    return None


def probelauf(von_dms_gewuenscht=False):
    ctx = {"befund": befund()}
    ordner, protokoll = aktuelle_generation()
    neu = protokoll is None or protokoll.get("status") == "zurueckgenommen"
    art = ctx["befund"]["art"]
    if neu and von_dms_gewuenscht and art == "dms":
        ctx["quelle"] = "dms"
    elif not neu:
        ctx["protokoll"] = protokoll
    print("%s – Probelauf (ändert nichts)" % ("DMS → Alpe 1.1" if von_dms(ctx) else "Alpe 1.0 → 1.1"))
    if neu and von_dms_gewuenscht and art != "dms":
        return _von_dms_abweisen(ctx["befund"])
    if neu and art == "dms" and not von_dms(ctx):
        # Plan 7.11 (D3.3, D3.4): Hinweis, nichts geändert, Rückgabewert 1 – auch nach einem zurückgenommenen Umzug
        print(DMS_ERKANNT)
        return 1
    if not ctx["befund"]["erkannt"] and ordner is None and not von_dms(ctx):
        print("Keine Einrichtung von Alpe 1.0 gefunden – nichts umzuziehen.")
        return 0
    if von_dms(ctx) and neu:
        print("Der Umzug von DMS (nur am Terminal, nach Rückfrage): " + VON_DMS_UMFANG)
        eigene = _eigene_einstellungen_zeile()
        if eigene:
            print(eigene)
    v = verweis_auf_weg(UMZUG)
    if v:                                         # derselbe Halt wie beim Umzug (Nr. 153 (5); Prüfer zu 0.1, Frage 2)
        print("Der Umzug hielte sofort an und schriebe nichts (Rückgabewert 4): " + verweis_meldung(v))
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
        e = {} if neu else protokoll.get("schritte", {}).get(name, {})
        print("Schritt %d – %s: %s" % (nr, titel, status_text(e.get("status", "offen"), e.get("wartet_auf"))))
        for zeile in probe(ctx):
            print("    " + zeile)
    return 0


def offen_grund():
    """F1.12 (Plan 7.1; Nr. 152 (2), (11)), nur lesend: Steht ein voller Umzug an? Der Satz dazu für den Nutzer oder None.
    Er steht an, wenn die jüngste Generation weder fertig noch zurückgenommen ist, oder wenn es keine bzw. nur eine
    zurückgenommene gibt und Alpe 1.0 eingerichtet ist (wie «alpe umzug» es erkennt). install.sh, «alpe update» im
    Repository von 1.0, «alpe einrichten», «alpe kde ein» und «alpe doctor» fragen hier nach."""
    _ordner, protokoll = aktuelle_generation()
    if protokoll is not None and protokoll.get("status") not in ("fertig", "zurueckgenommen"):
        # Plan 7.11 (D3.4): ein angefangener Umzug von DMS heisst so
        von = "von DMS auf Alpe 1.1" if protokoll.get("quelle") == "dms" else "von Alpe 1.0 auf 1.1"
        for nr, (name, titel, _probe, _aus, _zurueck) in enumerate(SCHRITTE, 1):
            e = protokoll.get("schritte", {}).get(name, {})
            if e.get("status") != "fertig":
                return "Der Umzug %s ist nicht abgeschlossen (Schritt %d – %s: %s)" % (
                    von, nr, titel, status_text(e.get("status", "offen"), e.get("wartet_auf")))
        return "Der Umzug %s ist nicht abgeschlossen (alle Schritte erledigt, die Marke fehlt)" % von
    if (protokoll is None or protokoll.get("status") == "zurueckgenommen") and befund()["erkannt"]:
        if protokoll is not None:                 # Nr. 155 (1): nicht «noch nicht umgezogen» nach einem Rückweg
            return "Alpe 1.0 ist eingerichtet; auf 1.1 umgezogen und zurückgenommen"
        return "Alpe 1.0 ist eingerichtet und noch nicht auf 1.1 umgezogen"
    return None


def auskunft(was):
    """F1.13b, nur lesend, für «alpe doctor» und «alpe entfernen --alles»: der Satz dazu oder None.
    «aufraeumen»: der jüngste Umzug ist fertig, «alpe umzug aufraeumen» noch nicht gelaufen (Plan-Zeile F1.13: doctor
    erinnert daran). «hyprland-sicherung»: Pfad der ältesten hyprland.lua unter ~/.config/hypr/.dms-backups aus dem
    Protokoll (Nr. 152 (10)), die älteste Generation zuerst, nur wenn die Datei noch da ist. «merkmale» (Plan 7.11): die
    Merkmale von Alpe 1.0 auf diesem Rechner, je eine Zeile – zum Vergleich mit get.sh."""
    if was == "merkmale":
        return "\n".join(merkmale_10()) or None
    if was == "art":
        # Plan 7.11 (D3.3): «1.0» oder «dms» (Rückgabewert 0), sonst nichts (1)
        return dms_art() or None
    if was == "umgezogen":
        # Plan 7.12 (D4.2, K17 der Prüfung zu D4.1): Stand der jüngsten Generation für tools/hypr_einrichten.py – «<status>
        # <quelle>» (quelle «1.0» oder «dms»), wenn sie nicht zurückgenommen ist (0); sonst nichts (1). Dieselbe Zählung der
        # Generationen wie überall im Umzug (generationen())
        _ordner, protokoll = aktuelle_generation()
        if protokoll is None or protokoll.get("status") == "zurueckgenommen":
            return None
        # T43 der Prüfung zu D4.2N: bei nicht abgeschlossenem Umzug dazu der Satz von --offen (mit dem Text des Schritts)
        grund = offen_grund() if protokoll.get("status") != "fertig" else None
        return ("%s %s %s" % (protokoll.get("status") or "laeuft", protokoll.get("quelle") or "1.0", grund or "")).strip()
    if was == "zu-10":
        # Plan 7.11 (D3.5, K15 der Prüfung zu D3.5N): gehören die Ordner von DMS und dms.service zu Alpe 1.0? Ja (0) bei der
        # Art «1.0» und bei keinen Spuren mit einem Merkmal (Reste von 1.0, etwa nach «aufraeumen»); sonst nein (1). Die eine
        # Regel für «alpe entfernen» und tools/kde-sitzung.sh – ein Absturz (3) heisst dort «nein»
        art = dms_art()
        return "ja" if art == "1.0" or (art == "" and merkmale_10()) else None
    if was == "xdg":
        # K1 des Prüfers zu 0.2 (Nr. 155 (7)): liegt ein XDG-Basisordner ausserhalb von HOME, hält der volle Umzug in
        # Schritt 1 an – der Übergang («alpe update», install.sh) und doctor fragen das vorher ab, damit nichts geändert
        # wird (auch kein Paket installiert)
        # Teil 3 vom 11.12.2026 (A1b): ebenso ein Basisordner, der aufgelöst in einer Sicherung liegt (A1) – sonst
        # installierte «alpe update» das Paket, bevor der Umzug in Schritt 1 anhält
        liste = xdg_ausserhalb()
        sich = basis_in_sicherung()
        if not liste and not sich:
            return None
        saetze = []
        if liste:
            saetze.append("%s ausserhalb von HOME – der Umzug hält in Schritt 1 an; diesen Aufbau bitte von Hand umziehen "
                          "(der Umzug kennt nur Ordner unter HOME)" % ", ".join("%s=%s" % (n, p) for n, p in liste))
        if sich:
            saetze.append("%s – der Umzug hält in Schritt 1 an (er schreibt nie in eine Sicherung); zuerst den Verweis bzw. "
                          "die XDG-Variable auf einen eigenen Ordner richten"
                          % "; ".join("%s liegt in einer Sicherung (%s)" % (zeige(b), zeige(r)) for b, r in sich))
        return "; ".join(saetze)
    if was == "verweise":
        # 0.8 Nr. 161 (3) (Q3 (b), Nachtlauf vom 13.12.2026, Teil 3.3): eigene Auskunft für die Verweis-Halte – ist
        # ~/.config/alpe/umzug-1.1 ein Verweis (Nr. 153 (5)) oder hielte der Umzug unter Hyprland an einem Verweis, an dem
        # Schritt 7 schreiben müsste (Nr. 160 (7), Nr. 161 (2); System aus Schritt 1 einer laufenden Generation, sonst die
        # Sitzung), hält der Umzug vor jeder Änderung an (Rückgabewert 4) – der Übergang («alpe update», install.sh) hält
        # dann vor dem Paket, doctor nennt den Halt. Ein Lesefehler vor Schritt 1 (hypr_vorab_sicher) hielte ebenso an
        # (Rückgabewert 1) und wird hier genannt, nicht als «Stand nicht lesbar»
        saetze = []
        v = verweis_auf_weg(UMZUG)
        if v:
            saetze.append(verweis_meldung(v) + " – der Umzug hält vor jeder Änderung an")
        hv, hfehler = hypr_vorab_sicher(befund()["system"])
        if hv:
            saetze.append(hypr_verweis_meldung(hv[0]))
        if hfehler:
            saetze.append(hfehler + " – der Umzug hält vor jeder Änderung an")
        return "; ".join(saetze) or None
    if was == "laeuft":
        # F2.5 (Plan 6.4, PA4): «bootstrap.sh --undo» hält an, solange ein Umzug offen ist – ein anderer Lauf hält die
        # Sperre, oder die jüngste Generation ist weder fertig noch zurückgenommen (läuft, wartet, angehalten)
        if sperre_gehalten():
            return "Ein Umzug läuft gerade (die Sperre ist gehalten)"
        _ordner, protokoll = aktuelle_generation()
        if protokoll is not None and protokoll.get("status") not in ("fertig", "zurueckgenommen"):
            return offen_grund() or "Der Umzug von Alpe 1.0 auf 1.1 ist nicht abgeschlossen"
        return None
    if was == "generation":
        # F2.5 (PA4): gibt es eine Generation des Umzugs (Welt von 1.1, auch nach einem Rückweg)? Der Ordner der jüngsten
        liste = generationen()
        return zeige(liste[-1]) if liste else None
    if was == "zurueckgenommen":
        # Nr. 155 (1): die jüngste Generation ist zurückgenommen und 1.0 wieder eingerichtet – der Übergang fragt dann
        # vor einem erneuten Umzug (am Terminal) bzw. nennt nur den Hinweis
        _ordner, protokoll = aktuelle_generation()
        if protokoll is not None and protokoll.get("status") == "zurueckgenommen" and befund()["erkannt"]:
            return "Der letzte Umzug auf 1.1 ist zurückgenommen (alpe umzug --zurueck)"
        return None
    if was == "aufraeumen":
        ordner, protokoll = aktuelle_generation()
        if protokoll is None or protokoll.get("status") != "fertig":
            return None
        # CF2 zu F1.13b: ein angehaltener Rückweg lässt den Status auf «fertig» – dann nicht «aufraeumen» empfehlen (es
        # lehnte ab), sondern sagen, was zu Ende zu bringen ist. CG1 zu J: auch, wenn «aufraeumen» schon fertig war und
        # sein Rückweg angehalten hat (Marke fertig weg, aufraeumen_befehl noch «fertig») – darum vor der frühen Rückgabe
        grund = _befehl_nicht_bereit(ordner, protokoll)
        if grund:
            return "Umzug auf 1.1: %s" % grund
        if (protokoll.get("aufraeumen_befehl") or {}).get("status") == "fertig":
            return None
        wann = "nach dem Neustart des Rechners" if _gleicher_start(protokoll) else "jetzt"
        return ("Der Umzug auf 1.1 ist fertig; der Bau und die umgezogenen Dateien von 1.0 liegen noch – %s: «alpe umzug "
                "aufraeumen --check», dann «alpe umzug aufraeumen»" % wann)
    for ordner in generationen():
        hyprland = lies_protokoll(ordner).get("schritte", {}).get("hyprland", {})
        pfad = (hyprland.get("plan") or {}).get("aelteste") or (hyprland.get("daten") or {}).get("aelteste")
        if pfad and os.path.isfile(os.path.join(HOME, pfad)):
            return "~/" + pfad
    return None


def generation_sicherstellen(quelle=None):
    """Unter der Sperre: Reste entfernen, die jüngste laufende Generation lesen oder eine neue anlegen (die erste
    direkt in umzug-1.1/, jede weitere erst vollständig im Aufbau-Ordner, dann umbenennen). Gibt (Ordner, Protokoll).
    QUELLE «dms» (Plan 7.11, D3.4): die neue Generation vermerkt «quelle: dms»."""
    reste_entfernen(UMZUG)
    ordner, protokoll = aktuelle_generation()
    if protokoll is None or protokoll.get("status") == "zurueckgenommen":
        ordner = neue_generation_ordner()
        protokoll = {"format": FORMAT, "programm": "alpe umzug", "begonnen": time.strftime("%Y-%m-%dT%H:%M:%S"),
                     "generation": os.path.relpath(ordner, UMZUG), "status": "laeuft", "schritte": {},
                     "eintraege": []}
        if quelle:
            protokoll["quelle"] = quelle
        if ordner == UMZUG:
            schreibe_protokoll(ordner, protokoll)
        else:
            # weitere Generation: erst vollständig im Aufbau-Ordner, dann umbenennen – nie ein halber Ordner
            aufbau = os.path.join(UMZUG, "%s%s.%d.neu" % (GEN_TEMP, os.path.basename(ordner), os.getpid()))
            eigener_ordner(aufbau)                     # 0700 (Nr. 153 (6)); nach dem Umbenennen die Generation
            schreibe_protokoll(aufbau, protokoll)
            abbruchstelle("vor dem Umbenennen der neuen Generation")
            os.rename(aufbau, ordner)
            abbruchstelle("nach dem Umbenennen der neuen Generation")
            print("Neue Generation: %s (die vorige bleibt unverändert)" % zeige(ordner))
    reste_entfernen(ordner)
    return ordner, protokoll


def umziehen(handgriffe=True, von_dms_gewuenscht=False):
    """Der volle Umzug. HANDGRIFFE: am Ende «Nächste Handgriffe» (bei «--jetzt» gibt sie main nach dem Umschalten aus).
    VON_DMS_GEWUENSCHT (Plan 7.11, D3.4): bei «DMS erkannt» die Einstellungen von DMS übernehmen – eine neue Generation
    nur am Terminal nach Rückfrage, im Protokoll «quelle: dms»; eine angefangene setzt jeder Aufruf ohne neue Frage fort."""
    ctx = {"befund": befund()}
    ordner, protokoll = aktuelle_generation()
    neu = ordner is None or protokoll.get("status") == "zurueckgenommen"
    quelle = None
    if neu and von_dms_gewuenscht and ctx["befund"]["art"] != "dms":
        return _von_dms_abweisen(ctx["befund"])
    if not ctx["befund"]["erkannt"] and neu:
        if ctx["befund"]["art"] == "dms" and von_dms_gewuenscht:
            quelle = "dms"
        elif ctx["befund"]["art"] == "dms":       # Plan 7.11 (D3.3): Hinweis, nichts geändert, Rückgabewert 1
            print(DMS_ERKANNT)
            return 1
        else:
            print("Keine Einrichtung von Alpe 1.0 gefunden – nichts umzuziehen.")
            return 0
    if quelle == "dms":
        # Plan 7.11 (D3.4): vor allem anderen (nichts geschrieben) – nur am Terminal, nach Rückfrage
        if not sys.stdin.isatty():
            print("alpe umzug --von-dms: nur an einem Terminal (es fragt vor dem Umzug) – nichts geändert. Zuerst "
                  "ansehen: «alpe umzug --check --von-dms».")
            return 2
        eigene = _eigene_einstellungen_zeile()
        if eigene:
            print(eigene)
        print("Die Einstellungen von DMS übernehmen? %s [j/N] " % VON_DMS_UMFANG, end="")
        sys.stdout.flush()
        if sys.stdin.readline().strip().lower() not in ("j", "ja", "y"):
            print("Nichts übernommen, nichts geändert.")
            return 1
    aussen = xdg_ausserhalb()
    if aussen:
        # Nr. 155 (7): XDG-Ordner ausserhalb von HOME – vor Sperre, Protokoll und Archiv anhalten, nichts schreiben
        print("Schritt 1 – Prüfen: angehalten – " + xdg_meldung(aussen))
        return 1
    sich = basis_in_sicherung()
    if sich:
        # Teil 3 vom 11.12.2026 (A1): ein Basisordner liegt (aufgelöst) in einer Sicherung – vor Sperre, Protokoll und
        # Archiv anhalten (vorher entstanden sie in der Sicherung, erst Schritt 4 hielt an)
        print("Schritt 1 – Prüfen: angehalten – " + sicherung_meldung(sich))
        return 1
    v = verweis_auf_weg(UMZUG)
    if v:
        # Nr. 153 (5): auch Protokoll, Sperre und Archiv entstünden hinter dem Verweis – nichts schreiben, fortsetzbar
        print("Umzug angehalten, nichts geschrieben: " + verweis_meldung(v))
        return 4
    hv, hfehler = hypr_vorab_sicher(ctx["befund"]["system"])
    if hfehler:
        # Prüfung zu 3.2 vom 13.12.2026, Befund 1: ein Lesefehler unter ~/.config/hypr, environment.d oder systemd/user –
        # vor der Sperre anhalten, nichts geschrieben, kein Traceback; bei einer angefangenen Generation ohne «Schritt 1»
        # (T6 der Prüfung zu 3.1; Prüfung zu 3.2N, Befund 3)
        angefangen = not neu
        print(("Umzug angehalten, nichts geschrieben: " if angefangen
               else "Schritt 1 – Prüfen: angehalten, nichts geschrieben – ") + hfehler)
        return 1
    if hv:
        # 0.8 Nr. 160 (7), Nr. 161 (2): Schritt 7 müsste durch einen Verweis schreiben (~/.config/hypr, hypr/alpe, ein
        # Zielordner darunter, environment.d mit Umzuschreibendem) – vor Sperre, Protokoll und Archiv anhalten (wie oben
        # bei umzug-1.1), nicht erst nach den Schritten 1–6; bei einer angefangenen Generation ohne «Schritt 1» (T6 der
        # Prüfung zu 3.1)
        print(("Umzug angehalten, nichts geschrieben: " if hv[1] else "Schritt 1 – Prüfen: angehalten, nichts geschrieben – ")
              + hypr_verweis_meldung(hv[0]))
        return 4
    sperre = sperre_nehmen()
    if sperre is None:
        print("Ein anderer Umzug läuft gerade (Sperre %s) – später nochmals «alpe umzug»." % zeige(os.path.join(UMZUG, "sperre")))
        return 75
    try:
        ordner, protokoll = generation_sicherstellen(quelle)
        ctx["ordner"], ctx["protokoll"] = ordner, protokoll
        for nr, (name, titel, _probe, aus, _zurueck) in enumerate(SCHRITTE, 1):
            eintrag = protokoll["schritte"].setdefault(name, {})
            if eintrag.get("status") == "fertig":
                print("Schritt %d – %s: schon erledigt" % (nr, titel))
                continue
            eintrag.update({"status": "begonnen", "begonnen": time.strftime("%Y-%m-%dT%H:%M:%S")})
            schreibe_protokoll(ordner, protokoll)
            meldungen = SchrittAusgabe(nr, titel)       # F1.13 a): Meldungen unter der Schrittzeile
            try:
                with meldungen:
                    daten = aus(ctx)
            except SchrittFehler as fehler:
                eintrag.update({"status": "fehler", "meldung": str(fehler)})
                schreibe_protokoll(ordner, protokoll)
                print("Schritt %d – %s: %s" % (nr, titel, fehler))
                meldungen.ausgeben()
                return 1
            except SchrittWartet as warten:
                eintrag.update({"status": "wartet", "wartet_auf": warten.worauf, "meldung": str(warten)})
                schreibe_protokoll(ordner, protokoll)
                print("Schritt %d – %s: %s" % (nr, titel, warten))
                meldungen.ausgeben()
                return 4
            except (RuntimeError, OSError) as fehler:
                # Schutzliste (RuntimeError) oder Dateisystem (keine Rechte, Platte voll, kein Hardlink …): anhalten
                meldung = "%s – Ursache beheben, dann nochmals «alpe umzug»" % (
                    fehler if isinstance(fehler, RuntimeError) else "%s: %s" % (
                        fehler.strerror or fehler, zeige(fehler.filename) if fehler.filename else "?"))
                eintrag.update({"status": "fehler", "meldung": meldung})
                schreibe_protokoll(ordner, protokoll)
                print("Schritt %d – %s: %s" % (nr, titel, meldung))
                meldungen.ausgeben()
                return 1
            eintrag.update({"status": "fertig", "fertig": time.strftime("%Y-%m-%dT%H:%M:%S")})
            eintrag.pop("meldung", None)
            eintrag.pop("wartet_auf", None)
            if daten is not None:
                eintrag["daten"] = daten
            schreibe_protokoll(ordner, protokoll)
            print("Schritt %d – %s: fertig" % (nr, titel))
            meldungen.ausgeben()
        # Plan 7.2 Schritt 10 (F1.10): alle Schritte fertig – Status und Marke «fertig» der Generation (ein Abbruch
        # dazwischen: der nächste Lauf findet alle Schritte erledigt und holt beides nach)
        if protokoll.get("status") != "fertig":
            # B3 zu F1.10b (bis zum Entscheid (b)): der Start des Rechners, in dem der Umzug fertig wurde – «aufraeumen»
            # wartet auf den nächsten (oder «--jetzt»)
            protokoll.update({"status": "fertig", "fertig": time.strftime("%Y-%m-%dT%H:%M:%S"),
                              "boot_id": boot_kennung()})
            schreibe_protokoll(ordner, protokoll)
        marke = os.path.join(ordner, "fertig")
        if not os.path.isfile(marke):
            schreibe_atomar(marke, ("%s\n" % protokoll["fertig"]).encode("utf-8"), EIGENE_RECHTE)
        print("Umzug fertig (Marke %s)." % zeige(marke))
        if handgriffe:
            print("\n".join(naechste_handgriffe(_system(ctx))))
        return 0
    except ResteFehler as fehler:                 # H-b (11.12.2026): statt Absturz nennen, 3
        print("alpe umzug: angehalten – %s: %s" % (zeige(fehler.filename) if fehler.filename else zeige(UMZUG),
                                                   fehler.strerror or fehler))
        return 3
    finally:
        os.close(sperre)


# CE1 zu F1.13a: Hat Schritt 4 in diesem Prozess Plugin-Meldungen ausgegeben («Anleitung unten»), steht die Anleitung
# einmal am Ende – in «Nächste Handgriffe» oder, endet der Lauf ohne sie (Halt, Fehler, wartet, «--jetzt» mit rc ≠ 0),
# über anleitung_nachtragen (Nr. 154 (3): einmal je Lauf)
ANLEITUNG_OFFEN = {"offen": False}


def anleitung_nachtragen(rc):
    if ANLEITUNG_OFFEN["offen"]:
        ANLEITUNG_OFFEN["offen"] = False
        print(anleitung_zeile())
    return rc


def naechste_handgriffe(system, umgeschaltet=False):
    """F1.13 b) (Auftrag vom 06.12.2026, 1.5): der Schluss eines fertigen Umzugs, nummeriert – Neustart oder «--jetzt»
    (unter KDE mit dem Satz zu den Tasten von 1.0), fremde Plugins mit der Anleitung, wann «aufraeumen» dran ist, der
    Rückweg. Nach «--jetzt» (UMGESCHALTET) entfällt der Neustart."""
    punkte = []
    if umgeschaltet:
        punkte.append("Alpe 1.1 läuft schon (umgeschaltet mit «--jetzt») – ein Neustart ist dafür nicht nötig.")
    else:
        punkt = ("Den Rechner neu starten – erst dann startet Alpe 1.1. Sofort umschalten geht an einem Terminal: "
                 "«alpe umzug --jetzt».")
        if system == "kde":
            # T12 der Prüfung zu D3.5: nach einem Umzug von DMS heissen die abgemeldeten Kürzel «von DMS»
            von = "DMS" if (aktuelle_generation()[1] or {}).get("quelle") == "dms" else "Alpe 1.0"
            punkt += (" Bis dahin greifen die Tastenkürzel von %s nicht (sie sind abgemeldet; Alpe 1.1 setzt sie "
                      "beim ersten Start)." % von)
        punkte.append(punkt)
    fremde = fremde_plugins()
    if fremde:
        punkte.append("Fremde Plugins anpassen, sonst laden sie unter 1.1 nicht: %s. %s"
                      % (", ".join(sorted(fremde)), anleitung_zeile()))
        ANLEITUNG_OFFEN["offen"] = False
    dms = (aktuelle_generation()[1] or {}).get("quelle") == "dms"     # Plan 7.11 (D3.4)
    if dms:
        punkte.append("Wenn Alpe 1.1 läuft%s: zuerst «alpe umzug aufraeumen --check» (die Liste), dann «alpe umzug "
                      "aufraeumen» – die Ordner von DMS (%s) bleiben dabei."
                      % ("" if umgeschaltet else " (nach dem Neustart)", QUELLEN_DMS_TEXT))
        punkte.append("Die Pakete von DMS bleiben installiert – der Umzug rät nicht, sie zu entfernen.")
        punkte.append("Zurück zu DMS: «alpe umzug --zurueck» (zuerst ansehen: «alpe umzug --zurueck --check»).")
        return ["", "Nächste Handgriffe:"] + ["  %d. %s" % (i, p) for i, p in enumerate(punkte, 1)]
    punkte.append("Wenn Alpe 1.1 läuft%s: zuerst «alpe umzug aufraeumen --check» (die Liste), dann «alpe umzug "
                  "aufraeumen» – entfernt den Bau und die umgezogenen Dateien von 1.0."
                  % ("" if umgeschaltet else " (nach dem Neustart)"))
    paket_punkt = pakete_10_punkt()                 # Durchsicht des Maintainers (Nr. 155): eigener Punkt
    if paket_punkt:
        punkte.append(paket_punkt)
    punkte.append("Zurück zu Alpe 1.0: «alpe umzug --zurueck» (zuerst ansehen: «alpe umzug --zurueck --check»).")
    return ["", "Nächste Handgriffe:"] + ["  %d. %s" % (i, p) for i, p in enumerate(punkte, 1)]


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


def rueckweg_liste(desktop, dms=False):
    """Was der Rückweg zurücksetzt, auch wenn es nach dem Umzug geändert wurde, und was er nicht zurücksetzt (Plan 7.7;
    F1.11). Ausgegeben am Ende von «--zurueck» und von «--zurueck --check»; Zeilen nur für KDE bzw. Hyprland nur dort.
    DMS (Teil 3.1 des Nachtlaufs vom 10.12.2026): nach einem Umzug von DMS («quelle: dms») heisst die Quelle «DMS», nicht
    «1.0», und die Drop-ins an dms.service blieben stehen (Plan 0.8 Nr. 158 (4))."""
    kde, hypr = desktop == "kde", desktop == "hyprland"
    q = "DMS" if dms else "1.0"
    alpe_k, alpe_s = zeige(os.path.join(KONF, "alpe")), zeige(os.path.join(STATE, "alpe"))
    zeilen = ["Auch wenn seit dem Umzug geändert, zurückgesetzt:"]
    if hypr:
        zeilen.append("  Fensterregeln: wieder «DMS-RULE» mit den IDs von %s in %s – seither geänderte und neue Regeln "
                      "bleiben erhalten" % (q, zeige(os.path.join(KONF, "hypr", "dms", "windowrules.lua"))))
    zeilen += [
        "  Audio-Gerätenamen: 51-alpe-audio-aliases.conf heisst wieder 51-dms-audio-aliases.conf – seither vergebene "
        "Namen bleiben",
        "  Einträge mit dem Namen von Alpe 1.1 (KDE-Farbschema, qt5ct/qt6ct, Zed, Emacs, fcitx5) zeigen wieder auf die "
        "Namen von %s" % q,
        # CC3 zu F1.11 (Plan 7.7): was der Umzug selbst umgeschrieben hat, laut Protokoll
        "Zurückgeschrieben, was der Umzug umgeschrieben hat (laut Protokoll):",
    ]
    if hypr:
        zeilen.append("  Hyprland-Zeilen in hyprland.lua/hyprland.conf, den eingebundenen Dateien, hypridle.conf, "
                      "hyprlock.conf und environment.d (die Fassung vor dem Umzug liegt als *.vor-alpe-1.1 daneben)")
    if kde:
        zeilen += [
            "  Befehle in eigenen Kürzeln (%s) und WindowClasses in kwinrc"
            % zeige(os.path.join(DATEN, "applications", "net.local.*.desktop")),
            # CE3 zu F1.13a: Nr. 154 (7) B3, bis zum Entscheid (b)
            "  Tasten, die Alpe 1.1 beim ersten Start für die Aktionen alpe-* gesetzt hat: zurück auf den Stand davor, "
            "solange der Eintrag noch diese Tasten trägt (sonst bleibt er)",
        ]
    zeilen += [
        "  Einbindungen von GTK, Terminals (kitty, Alacritty, foot, Ghostty, WezTerm), Discord-Programmen, Zed, Emacs, "
        "fcitx5 und eigenen matugen-Vorlagen",
        "  Standardprogramme in %s" % zeige(os.path.join(KONF, "mimeapps.list")),
        "  Autostart: Abhängigkeiten anderer Units auf die Shell zeigen wieder auf dms.service (etwa After=)",
        "  Verknüpfungen der Dienste: die vom Umzug angelegten Verweise auf alpe.service weg, %s%s"
        % ("die Verweise von dms.service zurück (etwaige Drop-ins blieben stehen)" if dms
           else "die Verweise und Drop-ins von dms.service zurück", ", eine vom Umzug angelegte kde.conf weg" if kde else ""),
        "  zur Seite gelegte Plugin-Kopien: zurück nach %s" % zeige(os.path.join(KONF, "alpe", "plugins")),
        "Wirkt erst nach dem nächsten Neustart des Rechners:",
        "  Dienste: Der Rückweg schaltet keine Unit um – bis dahin läuft weiter, was gerade läuft",
    ]
    if kde:
        zeilen.append("  Kürzel: Die Tasten von %s greifen erst nach dem nächsten Neustart (kglobalaccel liest sie beim "
                      "Start)" % q)
    zeilen += [
        "Nicht zurückgesetzt:",
        "  seit dem Umzug geänderte Einstellungen und Session in %s und %s – %s liest wieder %s und %s im Stand des "
        "Umzugs" % (alpe_k, alpe_s, q, zeige(os.path.join(KONF, "dms")), zeige(os.path.join(STATE, "dms"))),
        "  seit dem Umzug installierte oder geänderte Plugins unter %s" % zeige(os.path.join(KONF, "alpe", "plugins")),
        "  Zwischenablage und Mitteilungsverlauf seit dem Umzug",
        "  eigene matugen-Vorlagen mit «palette16» (%s kennt nur «dank16»)" % q,
        "  Sicherungen unter neuem Namen (*.alpe-backup, .alpe-backups/); die Sicherungen von %s liegen unverändert "
        "daneben" % q,
        "  die Sicherungen des Umzugs: %s (Protokolle, Archive, weitere Generationen), die neuen Ordner unter %s, "
        "*.vor-alpe-1.1, *.vor-umzug und %s" % (zeige(UMZUG), zeige(os.path.join(KONF, "alpe", "plugins.beiseite")),
                                                zeige(os.path.join(STATE, "alpe", "layout.vorher.json"))),
        "  seit dem Umzug geänderte Kopien (oben einzeln genannt)",
        "  Zeiten: zurückgeschriebene und aus dem Archiv zurückgeholte Dateien sind neu angelegt; Ordner ausserhalb von "
        "%s, %s, %s und %s behalten die Zeit des Umzugs" % (alpe_k, alpe_s, zeige(os.path.join(CACHE, "alpe")),
                                                            zeige(os.path.join(DATEN, "alpe"))),
        # CC3 zu F1.11 (Plan 7.7, «Dienste»); kde.conf nur unter KDE (CE3 zu F1.13a)
        "  Dienste: %sein schon vor dem Umzug vorhandener Verweis auf alpe.service"
        % ("eine seit dem Umzug geänderte %s und " % zeige(KDE_CONF) if kde else ""),
    ]
    if hypr:
        zeilen.append("  seit dem Umzug unter %s angelegte Kürzel und Anzeigeprofile; seither geänderte Kopien dort "
                      "(oben genannt)" % zeige(os.path.join(KONF, "hypr", "alpe")))
    if kde:
        zeilen += [
            "  seit dem Umzug vergebene andere Tasten der Aktionen alpe-*",            # CE3 zu F1.13a
            "  was das Sperrpaket beim Einrichten selbst tat: ein zur Seite gelegtes fremdes Shell-Paket unter %s, die "
            "Marke lockstil-1.4.3" % zeige(os.path.join(DATEN, "alpe", "alte-shells")),
        ]
    zeilen.append("  die Verbindung «Alpe Hotspot», falls seit dem Umzug angelegt, und gekündigte CUPS-Abonnements von %s "
                  "(%s abonniert beim Start neu)" % (q, q))
    return zeilen


def _reste_ohne_protokoll(nur_zeigen):
    """Teil 3.2 des Nachtlaufs vom 10.12.2026 (T10 der Prüfung zu D3.4): «--zurueck» ohne Protokoll räumt die eigenen
    Temp-Reste unter umzug-1.1/ auf (etwa protokoll.json.<pid>.neu nach einem Abbruch vor dem ersten Umbenennen) – unter der
    Sperre, nur eigene Namen, den Ordner selbst nicht; im Probelauf nur genannt. Rückgabe: 75, wenn ein anderer Lauf die
    Sperre hält, 3 ohne Rechte am Ordner (bzw. wenn sich die Sperre nicht nehmen lässt), sonst None."""
    if not os.path.isdir(UMZUG) or os.path.islink(UMZUG):
        return None
    # Auflage K-b der Prüfung zu Teil 3: ohne Rechte am Ordner nennen (Datei und Grund, 3), statt beim Nehmen der Sperre
    # abzustürzen; die Sperre nur nehmen, wenn es Reste gibt (sonst legte «--zurueck» sperre ohne Not an)
    if not os.access(UMZUG, os.R_OK | os.X_OK):
        print("alpe umzug --zurueck: Stand nicht lesbar – %s: keine Rechte (Ordner des Umzugs nicht lesbar)" % zeige(UMZUG))
        return 3
    try:
        reste = reste_entfernen(UMZUG, nur_zeigen=True)
    except OSError as fehler:
        print("alpe umzug --zurueck: Stand nicht lesbar – %s: %s" % (zeige(UMZUG), fehler.strerror or fehler))
        return 3
    if nur_zeigen:
        if reste:
            print("Rückweg – Probelauf: würde eigene Temp-Reste unter %s entfernen: %s" % (zeige(UMZUG), ", ".join(reste)))
        return None
    if not reste:
        return None
    try:
        sperre = sperre_nehmen()
    except OSError as fehler:
        print("alpe umzug --zurueck: Sperre nicht zu nehmen – %s: %s" % (zeige(os.path.join(UMZUG, "sperre")),
                                                                      fehler.strerror or fehler))
        return 3
    if sperre is None:
        print("Ein anderer Umzug läuft gerade (Sperre) – später nochmals «alpe umzug --zurueck».")
        return 75
    try:
        if generationen():                         # unter der Sperre neu: ein Lauf hat eben ein Protokoll angelegt
            return None
        try:
            reste = reste_entfernen(UMZUG)
        except OSError as fehler:                 # K-f: etwa ein schreibgeschützter Ordner – nennen, 3, kein Absturz
            print("alpe umzug --zurueck: eigene Temp-Reste unter %s nicht entfernt – %s: %s"
                  % (zeige(UMZUG), zeige(fehler.filename) if fehler.filename else zeige(UMZUG), fehler.strerror or fehler))
            return 3
        if reste:
            ordner_sync(UMZUG)
            print("Eigene Temp-Reste unter %s entfernt: %s" % (zeige(UMZUG), ", ".join(reste)))
    finally:
        os.close(sperre)
    return None


def zuruecknehmen(nur_zeigen):
    # Auflage K-f der Prüfung zu adf9c6c: die Rechte am Ordner des Umzugs vor allem anderen prüfen, für beide Wege (mit und
    # ohne Protokoll) – sonst stürzte schon generationen() ab (os.listdir ohne Leserecht)
    if os.path.isdir(UMZUG) and not os.access(UMZUG, os.R_OK | os.X_OK):
        print("alpe umzug --zurueck: Stand nicht lesbar – %s: keine Rechte (Ordner des Umzugs nicht lesbar)" % zeige(UMZUG))
        return 3
    sich = basis_in_sicherung()
    if sich:
        # Teil 3 vom 11.12.2026 (A1): der Rückweg schriebe durch den Basisordner in die Sicherung – vor allem anderen halten
        print(("Rückweg – Probelauf: hielte an, nichts geschrieben: " if nur_zeigen
               else "Rückweg angehalten, nichts geschrieben: ") + sicherung_meldung(sich))
        return 1
    ordner, protokoll = aktuelle_generation()
    if protokoll is None:
        rc = _reste_ohne_protokoll(nur_zeigen)
        if rc is not None:
            return rc
        ordner, protokoll = aktuelle_generation()
    rc = _schon_zurueck(ordner, protokoll)
    if rc is not None:
        return rc
    offen = [(nr, s) for nr, s in enumerate(SCHRITTE, 1)
             if protokoll["schritte"].get(s[0], {}).get("status") in ZURUECKZUNEHMEN]
    verweise = rueckweg_verweise(protokoll)
    if nur_zeigen:
        print("Rückweg – Probelauf (ändert nichts): %s" % zeige(os.path.join(ordner, "protokoll.json")))
        if verweise:
            print("Der Rückweg hielte an, nichts geschrieben: " + "\n    ".join(verweis_meldung(v) for v in verweise))
            return 0
        if (protokoll.get("aufraeumen_befehl") or {}).get("status") in ("laeuft", "fertig"):
            print("«alpe umzug aufraeumen»: würde zurückgenommen (zuerst)")
        for nr, (name, titel, *_r) in reversed(offen):
            print("Schritt %d – %s: würde zurückgenommen" % (nr, titel))
        print("\n".join(rueckweg_liste(_system({"protokoll": protokoll}), von_dms({"protokoll": protokoll}))))
        return 0
    if verweise:                                  # nie durch einen Ordner-Verweis schreiben (Nr. 153 (5), K1 zu 0.2)
        print("Rückweg angehalten, nichts geschrieben: " + "\n    ".join(verweis_meldung(v) for v in verweise))
        return 4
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
        marke = os.path.join(ordner, "fertig")    # F1.10: die Marke dieser Generation gilt nicht mehr
        if os.path.lexists(marke):
            os.remove(marke)
            ordner_sync(ordner)
            abbruchstelle("nach dem Entfernen der Marke fertig")
        offen = [(nr, s) for nr, s in enumerate(SCHRITTE, 1)
                 if protokoll["schritte"].get(s[0], {}).get("status") in ZURUECKZUNEHMEN]
        ctx = {"ordner": ordner, "protokoll": protokoll}
        ab = protokoll.get("aufraeumen_befehl") or {}
        if ab.get("status") in ("laeuft", "fertig"):
            # F1.10b: zuerst – die Schritte «Hyprland» und «Dateien» brauchen die Quellen und die Zeilen mit der Marke
            meldungen = SchrittAusgabe(0, "", kopf="«alpe umzug aufraeumen»:")   # F1.13 a)
            try:
                with meldungen:
                    aufraeumen_befehl_zurueck(ctx)
            except (SchrittFehler, RuntimeError, OSError) as fehler:
                if isinstance(fehler, OSError):
                    fehler = "%s: %s" % (fehler.strerror or fehler, zeige(fehler.filename) if fehler.filename else "?")
                schreibe_protokoll(ordner, protokoll)
                print("«alpe umzug aufraeumen»: Rückweg angehalten – %s – Ursache beheben, dann nochmals «alpe umzug "
                      "--zurueck»" % fehler)
                meldungen.ausgeben()
                return 1
            ab["status"] = "zurueckgenommen"
            schreibe_protokoll(ordner, protokoll)
            print("«alpe umzug aufraeumen»: zurückgenommen")
            meldungen.ausgeben()
        for nr, (name, titel, _probe, _aus, zurueck) in reversed(offen):
            meldungen = SchrittAusgabe(nr, titel)          # F1.13 a): Meldungen unter der Schrittzeile, auch im Rückweg
            try:
                with meldungen:
                    zurueck(ctx)
            except (SchrittFehler, RuntimeError, OSError) as fehler:
                # etwa eine Datei, die ein anderes Programm während des Rückwegs mehrfach änderte, die Schutzliste, ein
                # Git-Baum von 1.0 oder das Dateisystem (K3 zu 0.2, wie im Hinweg): der Schritt bleibt, wie er ist
                # (nicht «zurückgenommen»); ein weiteres «--zurueck» setzt fort
                if isinstance(fehler, OSError):
                    fehler = "%s: %s" % (fehler.strerror or fehler, zeige(fehler.filename) if fehler.filename else "?")
                if not isinstance(fehler, SchrittFehler):
                    fehler = "%s – Ursache beheben, dann nochmals «alpe umzug --zurueck»" % fehler
                schreibe_protokoll(ordner, protokoll)
                print("Schritt %d – %s: Rückweg angehalten – %s" % (nr, titel, fehler))
                meldungen.ausgeben()
                return 1
            protokoll["schritte"][name]["status"] = "zurueckgenommen"
            schreibe_protokoll(ordner, protokoll)
            print("Schritt %d – %s: zurückgenommen" % (nr, titel))
            meldungen.ausgeben()
        protokoll["status"] = "zurueckgenommen"
        protokoll["zurueckgenommen"] = time.strftime("%Y-%m-%dT%H:%M:%S")
        schreibe_protokoll(ordner, protokoll)
        print("Rückweg fertig. Ein neuer «alpe umzug%s» legt eine weitere Generation an; diese bleibt liegen."
              % (" --von-dms" if von_dms(ctx) else ""))           # Plan 7.11 (D3.4)
        print("\n".join(rueckweg_liste(_system(ctx), von_dms(ctx))))
        return 0
    except ResteFehler as fehler:                 # H-b (11.12.2026): statt Absturz nennen, 3
        print("alpe umzug --zurueck: angehalten – %s: %s" % (zeige(fehler.filename) if fehler.filename else zeige(UMZUG),
                                                            fehler.strerror or fehler))
        return 3
    finally:
        os.close(sperre)


def heim_im_temp():
    temp = os.path.realpath(tempfile.gettempdir())
    return os.path.realpath(HOME).startswith(temp + os.sep)


def main(argv=None):
    if os.environ.get("ALPE_UMZUG_NUR_TEMP") and not heim_im_temp():
        print("alpe umzug: ABBRUCH – HOME=%s liegt nicht unter dem Temp-Ordner (ALPE_UMZUG_NUR_TEMP)" % HOME)
        return 2
    teile = argparse.ArgumentParser(prog="alpe umzug", description="Umzug von Alpe 1.0 auf 1.1")
    teile.add_argument("befehl", nargs="?", choices=["aufraeumen"], help="aufraeumen: nach dem Neustart Bau und umgezogene Dateien von 1.0 entfernen")
    teile.add_argument("--check", action="store_true", help="Probelauf: nur zeigen, nichts ändern")
    teile.add_argument("--zurueck", action="store_true", help="Rückweg")
    teile.add_argument("--nur-dateien", action="store_true", help="nur die Einstellungen (alpe start)")
    teile.add_argument("--jetzt", action="store_true", help="Units sofort umschalten (Terminal, Rückfrage)")
    # F1.12: nur lesend, für install.sh und tools/alpe (Plan 7.1)
    teile.add_argument("--offen", action="store_true", help="nur lesend: 0 und der Grund, wenn ein Umzug ansteht; sonst 1")
    teile.add_argument("--paket", action="store_true",
                       help="nur lesend: 0, wenn alpe-shell da ist; sonst 1 und die Befehle zum Installieren, je Zeile")
    # F1.13b: nur lesend, für «alpe doctor» und «alpe entfernen --alles»
    teile.add_argument("--auskunft", choices=["aufraeumen", "hyprland-sicherung", "zurueckgenommen", "xdg", "laeuft",
                                              "generation", "merkmale", "art", "zu-10", "umgezogen", "unlesbar",
                                              "verweise"],
                       help="nur lesend: 0 und der Satz bzw. Pfad, wenn es etwas zu sagen gibt; sonst 1")
    # Plan 7.11 (D3.4): die Einstellungen eines Rechners mit DMS ohne Alpe 1.0 übernehmen – nur auf ausdrücklichen Wunsch
    teile.add_argument("--von-dms", action="store_true",
                       help="DMS ohne Alpe 1.0: dessen Einstellungen übernehmen (Terminal, Rückfrage; mit --check nur zeigen)")
    args = teile.parse_args(argv)
    if args.von_dms and (args.befehl or args.zurueck or args.nur_dateien or args.offen or args.paket or args.auskunft):
        print("alpe umzug: --von-dms lässt sich nur mit --check oder --jetzt verbinden – nichts geändert.")
        return 2
    if args.auskunft:
        if args.befehl or args.check or args.zurueck or args.nur_dateien or args.jetzt or args.offen or args.paket:
            print("alpe umzug: --auskunft lässt sich mit nichts verbinden – nichts geändert.")
            return 2
        try:
            # Plan 0.8 Nr. 158 (8): «unlesbar» – je Zeile eine Datei aller Generationen, die nicht lesbar ist, samt Grund
            if args.auskunft == "unlesbar":
                text = "\n".join(stand_unlesbar(alle=True)) or None
            else:
                # Auflage K5 der Gruppenprüfung: Auskünfte über die Generationen (etwa «laeuft» für bootstrap.sh, install.sh,
                # get.sh) prüfen vorher die jüngste samt ihrem Ordner – sonst gälte ein gesperrter Ordner als «nichts»
                if args.auskunft in ("laeuft", "aufraeumen", "umgezogen", "generation", "zurueckgenommen",
                                     "hyprland-sicherung"):
                    unlesbar = stand_unlesbar(alle=False)
                    if unlesbar:
                        print("alpe umzug --auskunft: Stand nicht lesbar – %s" % "; ".join(unlesbar))
                        return 3
                text = auskunft(args.auskunft)
        except Exception as fehler:               # etwa ein unlesbares Protokoll: wie bei --offen
            print("alpe umzug --auskunft: Stand nicht lesbar – %s" % "; ".join(_unlesbar_sicher(fehler)))
            return 3
        if text is None:
            return 1
        print(text)
        return 0
    if args.offen or args.paket:
        if args.befehl or args.check or args.zurueck or args.nur_dateien or args.jetzt or (args.offen and args.paket):
            print("alpe umzug: --offen und --paket lassen sich mit nichts verbinden – nichts geändert.")
            return 2
        if args.paket:
            if paket_da():
                return 0
            print("\n".join(paket_befehle()))
            return 1
        # Plan 0.8 Nr. 158 (8): die Datei, die nicht lesbar ist, und der Grund (kaputtes JSON, falscher Aufbau, keine Rechte)
        try:
            unlesbar = stand_unlesbar(alle=False)
            if unlesbar:
                print("alpe umzug --offen: Stand nicht lesbar – %s" % "; ".join(unlesbar))
                return 3
            grund = offen_grund()
        except Exception as fehler:               # etwa ein unlesbares Protokoll: nicht «nichts steht an» (1)
            print("alpe umzug --offen: Stand nicht lesbar – %s" % "; ".join(_unlesbar_sicher(fehler)))
            return 3
        if grund is None:
            return 1
        print(grund)
        return 0
    if args.befehl == "aufraeumen":
        if args.zurueck or args.nur_dateien or args.jetzt:
            print("alpe umzug aufraeumen lässt sich nur mit --check verbinden – nichts geändert.")
            return 2
        return aufraeumen_befehl(args.check)
    if args.jetzt:
        # F1.7: Units sofort umschalten nur an einem Terminal und nach Rückfrage (Nr. 152 (3)); nichts geändert, wenn nicht
        if args.check or args.zurueck or args.nur_dateien:
            print("alpe umzug: --jetzt lässt sich nicht mit --check, --zurueck oder --nur-dateien verbinden – nichts "
                  "geändert.")
            return 2
        if not sys.stdin.isatty():
            print("alpe umzug --jetzt: nur an einem Terminal (es fragt vor dem Umschalten) – nichts geändert.")
            return 2
        rc = umziehen(handgriffe=False, von_dms_gewuenscht=args.von_dms)
        if rc != 0:
            return anleitung_nachtragen(rc)
        _ordner, protokoll = aktuelle_generation()
        if (protokoll or {}).get("schritte", {}).get("dienste", {}).get("status") != "fertig":
            print("alpe umzug --jetzt: Schritt «Dienste» ist nicht fertig – nichts umgeschaltet.")
            return anleitung_nachtragen(1)
        rc = umschalten_jetzt()
        if rc == 0:                               # F1.13 b): auch nach «--jetzt» (umgeschaltet oder «N»)
            print("\n".join(naechste_handgriffe(_system({"protokoll": protokoll}),
                                                umgeschaltet=bool(aktuelle_generation()[1].get("umgeschaltet")))))
        return anleitung_nachtragen(rc)
    if args.nur_dateien:
        if args.check or args.zurueck:
            print("alpe umzug: --nur-dateien lässt sich nicht mit --check oder --zurueck verbinden – nichts geändert.")
            return 2
        return nur_dateien()
    if args.zurueck:
        return zuruecknehmen(args.check)
    if args.check:
        return probelauf(von_dms_gewuenscht=args.von_dms)
    return anleitung_nachtragen(umziehen(von_dms_gewuenscht=args.von_dms))


if __name__ == "__main__":
    sys.exit(main())
