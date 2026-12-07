"""Alpe: Testbäume wie nach Alpe 1.0 für den Umzug (F1.0; Plan 7.5, 7.9, 7.10, 0.8 Nr. 152 (1)).

Hilfsmodul für die Tests des Umzugs, tests/test_umzug_*.py mit dem Gerüst tests/umzug_gemeinsam.py (kein eigener Test,
darum ohne «test_» im Namen). Es baut in einem Temp-HOME je
einen Baum wie nach 1.0 auf – KDE (PC) und Hyprland mit Lua (Mac) – nach der Bestandsliste in Plan 7.9, aus frei
erfundenen Werten: Namen, Pfade, Orts-IDs und Rechnernamen sind ausgedacht, Adressen stammen nur aus RFC 7042
(00:00:5E:00:53:xx) und RFC 5737 (192.0.2.0/24, 198.51.100.0/24, 203.0.113.0/24). Nichts kommt vom echten System;
Pfade ins Home entstehen erst zur Laufzeit aus dem Temp-HOME.

Dazu:
- heim_pruefen(): bricht den ganzen Test ab (Rückgabewert 2), wenn ein HOME nicht unter einem Temp-Ordner liegt oder
  das echte Home des Benutzers ist bzw. darin liegt (Auftrag vom 04.12.2026). Jeder Teil tests/test_umzug_*.py prüft
  als Erstes sein eigenes HOME (mit eigener Kopie des Wächters); neues_heim(), umgebung() und baue_*() prüfen zusätzlich jedes HOME, das sie anlegen oder weitergeben.
- attrappen_anlegen(): Attrappen fremder Programme für die ALPE_*-Variablen (Muster tests/data/kwinstub): jeder Aufruf
  steht im Protokoll; Ausgabe und Rückgabewert über ATTRAPPE_<NAME>_AUSGABE und ATTRAPPE_<NAME>_RC.
- SCHUTZ_NAMEN: die Namen der Schutzliste aus Plan 7.10, wie der Plan sie nennt – die Erwartung der Tests; die
  Schutzliste selbst steht an einer Stelle im Werkzeug (tools/umzug.py, ab F1.1).
- stand() und unterschiede(): Stand eines Baums je Eintrag mit Art, sha256 (Dateien) bzw. Ziel (Verweise), Inode,
  Änderungszeit in Nanosekunden und Rechten – damit erkennt der Vergleich jede Änderung an einer Sicherung, auch ein
  Ersetzen durch eine gleiche Datei (neuer Inode) oder ein blosses «touch».
- fallen_anlegen(): Fallen unter den echten Namen fremder Programme für den Anfang des PATH; jeder Aufruf wird
  festgehalten und endet mit 97.
"""
import hashlib
import os
import pwd
import stat
import sys
import tempfile

# Feste, vergangene Änderungszeit für alles, was die Bäume anlegen (1. November 2026, 12:00 UTC): So bleibt jede
# spätere Änderung sichtbar, auch innerhalb derselben Sekunde wie der Aufbau.
ALT_NS = 1793534400 * 10**9

TEMP = os.path.realpath(tempfile.gettempdir())

# Namen der Schutzliste nach Plan 7.10 (mit dem Nachtrag 3 vom 03.12.2026): darin schreibt der Umzug nie, nichts wird
# umbenannt, gelöscht oder verändert. Für jeden Namen legen beide Bäume mindestens eine Sicherung an
# (SICHERUNGEN_KDE, SICHERUNGEN_HYPRLAND).
SCHUTZ_NAMEN = (
    ".dms-backups", ".alpe-backups", "*.vor-alpe", "*.vor-alpe-*", "*.vor-umzug", "*.bak", "*.dms-backup",
    "*.alpe-backup", "layout.vorher*.json", "design-sicherung/", "umzug-1.1/", "plugins.beiseite/", "*.vor-phase-a",
    "*.vor-d7", "~/.local/bin/alpe.vorher", "~/.local/bin/dms.vor-alpe",
    # F2.5: Sicherungen von «bootstrap.sh --undo» (N5 b der Prüfung zu b2dcadb)
    "*.vor-undo",
)

# Fremde Programme, die der Umzug nie selbst erreichen darf: die 16 des Fallenordners der Nachtläufe, dazu kquitapp6,
# make, go und – seit dem Nachtrag zu F1.2b – yay, dnf5, makepkg, run0; seit F1.12 git (git pull nur als Attrappe, kein
# Netz; Auftrag vom 06.12.2026)
FALLEN_NAMEN = ("systemctl", "systemd-run", "journalctl", "loginctl", "busctl", "qdbus6", "kwriteconfig6",
                "kreadconfig6", "pacman", "paru", "dnf", "rpm", "sudo", "pkexec", "hyprctl", "plasmashell", "kquitapp6",
                "make", "go", "yay", "dnf5", "makepkg", "run0", "git")


def echtes_home():
    try:
        return os.path.realpath(pwd.getpwuid(os.getuid()).pw_dir)
    except KeyError:
        return ""


def heim_ist_temp(heim):
    """Liegt HEIM unter dem Temp-Ordner (nicht der Temp-Ordner selbst) und weder im echten Home noch darüber?"""
    if not heim:
        return False
    wirklich = os.path.realpath(heim)
    echt = echtes_home()
    if not wirklich.startswith(TEMP + os.sep):
        return False
    if echt and (wirklich == echt or wirklich.startswith(echt + os.sep) or echt.startswith(wirklich + os.sep)):
        return False
    return True


def heim_pruefen(heim, wozu="Lauf des Umzugs"):
    if not heim_ist_temp(heim):
        print("ABBRUCH: HOME=%r liegt nicht unter einem Temp-Ordner (%s) – %s nicht gestartet" % (heim, TEMP, wozu))
        sys.stdout.flush()
        sys.exit(2)


def neues_heim(praefix):
    """Neues Temp-HOME mit den XDG-Ordnern (Laufzeitordner 0700); gibt den Pfad zurück."""
    heim = tempfile.mkdtemp(prefix=praefix, dir=TEMP)
    heim_pruefen(heim, "Aufbau des Testbaums")
    for d in (".config", ".local/share", ".local/state", ".cache", "run"):
        os.makedirs(os.path.join(heim, d), exist_ok=True)
    os.chmod(os.path.join(heim, "run"), 0o700)
    return heim


def umgebung(heim, desktop, pfad_vorne=(), extra=None):
    """Umgebung für einen Lauf im Temp-HOME: eigenes HOME und XDG_*, ohne Session-Bus und Display."""
    heim_pruefen(heim)
    env = {
        "HOME": heim, "XDG_CONFIG_HOME": os.path.join(heim, ".config"),
        "XDG_DATA_HOME": os.path.join(heim, ".local/share"), "XDG_STATE_HOME": os.path.join(heim, ".local/state"),
        "XDG_CACHE_HOME": os.path.join(heim, ".cache"), "XDG_RUNTIME_DIR": os.path.join(heim, "run"),
        "XDG_CURRENT_DESKTOP": desktop, "LANG": "C.UTF-8", "USER": "erika", "LOGNAME": "erika",
        "PATH": os.pathsep.join(list(pfad_vorne) + ["/usr/bin", "/bin"]),
    }
    if extra:
        env.update(extra)
    return env


# Attrappen: Name des Programms → ALPE_*-Variable, über die tools/umzug.py es aufruft (dieselben Namen wie in tools/alpe
# und tools/entfernen.sh, wo es sie gibt; ALPE_BUSCTL und ALPE_HYPRCTL neu für den Umzug, ALPE_KREADCONFIG wie in
# tools/kde-sitzung.sh; ALPE_LOGINCTL, ALPE_JOURNALCTL, ALPE_SYSTEMD_RUN kommen dazu, sobald der Umzug sie braucht)
ATTRAPPEN = {"systemctl": "ALPE_SYSTEMCTL", "kwriteconfig6": "ALPE_KWRITECONFIG", "kreadconfig6": "ALPE_KREADCONFIG",
             "busctl": "ALPE_BUSCTL", "qdbus6": "ALPE_QDBUS", "pacman": "ALPE_PACMAN", "paru": "ALPE_PARU",
             "dnf": "ALPE_DNF", "rpm": "ALPE_RPM", "hyprctl": "ALPE_HYPRCTL", "sudo": "ALPE_SUDO",
             # F1.5: der Greeter der Probe in tools/lockscreen.sh (ALPE_GREETER ersetzt die Suche ganz)
             "kscreenlocker_greet": "ALPE_GREETER",
             # F1.12: «alpe update» im Repository von 1.0 (git pull) – wie ALPE_GIT in tools/alpe
             "git": "ALPE_GIT"}


def attrappen_anlegen(ordner, protokoll):
    """Attrappen unter eigenen Namen (attrappe-NAME, nie unter dem echten Namen – der gehört den Fallen); gibt die
    Umgebung {ALPE_…: Pfad} zurück. Jeder Aufruf: «NAME ARGS» ins PROTOKOLL; Ausgabe ATTRAPPE_<NAME>_AUSGABE (\\n als
    Zeilenwechsel), Rückgabewert ATTRAPPE_<NAME>_RC (Vorgabe 0)."""
    os.makedirs(ordner, exist_ok=True)
    env = {}
    for name, variable in ATTRAPPEN.items():
        gross = name.upper().replace("-", "_")
        pfad = os.path.join(ordner, "attrappe-" + name)
        # Rückgabewert je Wort der Befehlszeile (D1 zu F1.7): ATTRAPPE_<NAME>_RC_<WORT> (Wort gross, Sonderzeichen «_»)
        # geht vor ATTRAPPE_<NAME>_RC – etwa ATTRAPPE_SYSTEMCTL_RC_START=1 nur für «systemctl … start …»
        # Protokoll mit printf, nicht echo: das echo von dash (/bin/sh unter Ubuntu, CI) wandelt «\n» und «\\» in den
        # Argumenten um (Nachtlauf vom 08.12.2026, Teil 5: «Meta+\» der Kürzel kam verkürzt an)
        with open(pfad, "w", encoding="utf-8") as handle:
            handle.write('#!/bin/sh\nprintf "%%s\\n" "%s $*" >>"%s"\n'
                         '[ -n "${ATTRAPPE_%s_AUSGABE-}" ] && printf "%%b\\n" "$ATTRAPPE_%s_AUSGABE"\n'
                         'for wort in "$@"; do\n'
                         '    v="$(printf "%%s" "$wort" | tr "a-z" "A-Z" | tr -c "A-Z0-9" "_")"\n'
                         '    eval "r=\\${ATTRAPPE_%s_RC_$v-}"\n'
                         '    [ -n "$r" ] && exit "$r"\n'
                         'done\n'
                         'exit "${ATTRAPPE_%s_RC:-0}"\n' % (name, protokoll, gross, gross, gross, gross))
        os.chmod(pfad, 0o755)
        env[variable] = pfad
    return env


def fallen_anlegen(ordner, protokoll):
    os.makedirs(ordner, exist_ok=True)
    for name in FALLEN_NAMEN:
        pfad = os.path.join(ordner, name)
        with open(pfad, "w", encoding="utf-8") as handle:
            handle.write('#!/bin/sh\nprintf "%%s\\n" "FALLE: %s $*" >>"%s"\nprintf "%%s\\n" "FALLE: %s $*" >&2\n'
                         'exit 97\n' % (name, protokoll, name))
        os.chmod(pfad, 0o755)


# --- Aufbau ----------------------------------------------------------------------------------------------------------

def _alt(pfad):
    os.utime(pfad, ns=(ALT_NS, ALT_NS), follow_symlinks=False)


def datei(heim, rel, inhalt, modus=0o644):
    pfad = os.path.join(heim, rel)
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    daten = inhalt.encode("utf-8") if isinstance(inhalt, str) else inhalt
    with open(pfad, "wb") as handle:
        handle.write(daten)
    os.chmod(pfad, modus)
    _alt(pfad)
    return pfad


def verweis(heim, rel, ziel):
    pfad = os.path.join(heim, rel)
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    os.symlink(ziel, pfad)
    _alt(pfad)
    return pfad


def _ordner_alt(heim):
    """Alle Ordner auf die feste Zeit setzen (nach dem Anlegen der Dateien, von innen nach aussen)."""
    for wurzel, ordner, _dateien in os.walk(heim, topdown=False):
        for o in ordner:
            pfad = os.path.join(wurzel, o)
            if not os.path.islink(pfad):
                _alt(pfad)
    _alt(heim)


EINSTELLUNGEN_10 = """{
    "configVersion": 42,
    "currentThemeName": "custom",
    "launcherLogoMode": "dank",
    "weatherLocation": "Beispielhausen",
    "weatherCoordinates": "46.5,7.5",
    "dankLauncherV2ShowFooter": true,
    "barConfigs": [{"id": "default", "leftWidgets": ["launcherButton", "workspaceSwitcher"]}]
}
"""
SESSION_10 = '{"isLightMode": false, "wallpaperPath": "", "weatherLocation": "Beispielhausen", "dockPins": []}\n'
PLUGIN_EINSTELLUNGEN_10 = '{"alpeMeteoSwiss": {"enabled": true, "ort": "999001"}, "wetterFremd": {"enabled": true}}\n'


def _plugin(heim, rel_ordner, pid, qml, zusatz=""):
    datei(heim, rel_ordner + "/plugin.json",
          '{\n    "id": "%s",\n    "name": "%s",\n    "version": "1.0.0",%s\n    "component": "./Haupt.qml"\n}\n'
          % (pid, pid, zusatz))
    datei(heim, rel_ordner + "/Haupt.qml", qml)


def _sicherungsordner(heim, name, zeit, rel, inhalt):
    """Sicherung im Aufbau des Dienstes von 1.0 (deployer.go): <NAME>/<2006-01-02_15-04-05>/<Pfad unter hypr>."""
    datei(heim, ".config/hypr/%s/%s/%s" % (name, zeit, rel), inhalt)


def _aufbau_10(heim, rel):
    """D3.7: der Aufbau des Repositorys von 1.0 unter REL (wie v1.0: BASE und Patches unter shell/, kein shell/shell.qml) –
    ohne .git; so zählt ~/alpe als Merkmal nur mit .git, ein Verweis …/tools/alpe in diesen Baum auch ohne."""
    datei(heim, rel + "/BASE", "0000000000000000000000000000000000000000\n")
    datei(heim, rel + "/shell/0001-Alpe-1.0-Zugerberg.patch", "From 0000 (Testbaum)\n")


def _gemeinsam(heim, art, mit_umzug_ordner):
    """Was 1.0 unter KDE und unter Hyprland hinterlässt (Plan 7.9, «Gemeinsam»)."""
    # Repository von 1.0 und der Shell-Code von 1.0 (install.sh baut ihn in ~/dux-shell)
    datei(heim, "alpe/tools/alpe", "#!/usr/bin/env bash\necho 'alpe 1.0 (Testbaum)'\n", 0o755)
    datei(heim, "alpe/install.sh", "#!/usr/bin/env bash\necho 'install.sh von 1.0 (Testbaum)'\n", 0o755)
    datei(heim, "alpe/.git/HEAD", "ref: refs/heads/main\n")
    _aufbau_10(heim, "alpe")
    datei(heim, "dux-shell/.git/HEAD", "ref: refs/heads/alpe\n")
    datei(heim, "dux-shell/quickshell/shell.qml", "// Shell-Code von 1.0 (Testbaum)\n")
    # ~/.config/dms: Einstellungen, Sicherung *.bak, Plugins (Kopien der Alpe-Plugins, fremde, .repos)
    datei(heim, ".config/dms/settings.json", EINSTELLUNGEN_10)
    datei(heim, ".config/dms/settings.json.bak", EINSTELLUNGEN_10.replace("42", "41"))
    datei(heim, ".config/dms/plugin_settings.json", PLUGIN_EINSTELLUNGEN_10)
    datei(heim, ".config/dms/plugins.lock.json", '{"plugins": {}}\n')
    datei(heim, ".config/dms/.firstlaunch", "")
    datei(heim, ".config/dms/.changelog-1.0", "")
    datei(heim, ".config/dms/firefox.css", "/* Browser-CSS von 1.0 (Testbaum) */\n")
    # ein Datei-Verweis (absolutes, hier nicht vorhandenes Ziel) und ein Verweis auf einen Ordner (wird nur genannt)
    verweis(heim, ".config/dms/thema-verweis.css", "/usr/share/beispiel-themen/hell.css")
    verweis(heim, ".config/dms/themen", "../gtk-3.0")
    for pid in ("alpeMeteoSwiss", "alpeRadar", "alpeSport", "claudeCodeUsage"):
        _plugin(heim, ".config/dms/plugins/" + pid, pid, "import QtQuick\nItem {}\n")
    _plugin(heim, ".config/dms/plugins/wetterFremd", "wetterFremd",
            "import QtQuick\nimport qs.DCommon\nDankBarPill {}\n")
    _plugin(heim, ".config/dms/plugins/notizFremd", "notizFremd", "import QtQuick\nItem {}\n")
    # eine Kopie eines mitgelieferten Plugins unter einem anderen Ordnernamen: erkannt an der ID (C-a zu F1.3b); sie
    # bleibt liegen, ihre ID kommt ins Protokoll (Nr. 153 (7))
    _plugin(heim, ".config/dms/plugins/sport-kopie", "alpeSport", "import QtQuick\nItem {}\n")
    datei(heim, ".config/dms/plugins/.repos/beispiel-repo/README", "fremdes Plugin-Repository (Testbaum)\n")
    # ~/.config/alpe: Marken und Dateien von 1.0, ohne settings.json (0.8 Nr. 100); dazu Sicherungen von Alpe und ein
    # angepasstes fremdes Plugin (0.8 Nr. 69)
    datei(heim, ".config/alpe/aus", "")
    datei(heim, ".config/alpe/kopfleiste-eingerichtet", "")
    datei(heim, ".config/alpe/titelleisten-eingerichtet-2", "")
    datei(heim, ".config/alpe/pakete", "kitty\nfastfetch\n")
    datei(heim, ".config/alpe/hyprlock.conf", "# hyprlock von Alpe 1.0 (Testbaum)\n")
    _plugin(heim, ".config/alpe/plugins/notizFremd", "notizFremd", "import QtQuick\nimport qs.Alpe\nItem { DropArea {} }\n")
    # eine Nutzerkopie eines mitgelieferten Plugins unter ~/.config/alpe/plugins (verdeckte das des Pakets) und ein
    # angepasstes fremdes Plugin, das noch alte Namen trägt
    _plugin(heim, ".config/alpe/plugins/alpeSport", "alpeSport", "import QtQuick\nItem {} // Nutzerkopie (Testbaum)\n")
    _plugin(heim, ".config/alpe/plugins/halbFremd", "halbFremd", "import QtQuick\nimport qs.DCommon\nItem {}\n")
    # eine zweite Nutzerkopie eines mitgelieferten Plugins, Ordnername anders als die ID (C-a, C-d zu F1.3b)
    _plugin(heim, ".config/alpe/plugins/radar-alt", "alpeRadar", "import QtQuick\nItem {} // zweite Kopie (Testbaum)\n")
    # angepasste fremde Plugins, die nur noch an weniger offensichtlichen alten Namen hängen (C-b zu F1.3b): «requires»
    # mit "dms" in der Array-Form neben einem anderen Eintrag, ein D*-Typ aus qs.DCommon.Widgets ohne Import in der Datei;
    # notizFremd (oben) bleibt sauber – auch mit DropArea, das kein alter Name ist
    _plugin(heim, ".config/alpe/plugins/listeFremd", "listeFremd", "import QtQuick\nItem {}\n",
            '\n    "requires": ["quickshell", "dms"],')
    _plugin(heim, ".config/alpe/plugins/knopfFremd", "knopfFremd", "import QtQuick\nDButton {}\n")
    datei(heim, ".config/alpe/design-sicherung/20261020-081500/settings.json", EINSTELLUNGEN_10)
    datei(heim, ".config/alpe/plugins.beiseite/20261021-091500/alpeRadar/plugin.json", '{"id": "alpeRadar"}\n')
    # ein Ordner umzug-1.1 mit fremdem Inhalt, aber ohne Protokoll: der Umzug legt seine Dateien daneben, ändert
    # Bestehendes darin nie (Plan 7.10, Ausnahme für den Umzug selbst); ohne ihn mit mit_umzug_ordner=False (erster Umzug)
    if mit_umzug_ordner:
        datei(heim, ".config/alpe/umzug-1.1/notiz-des-nutzers.txt", "nicht anfassen (Testbaum)\n")
    # Zustand, Cache
    datei(heim, ".local/state/dms/session.json", SESSION_10)
    datei(heim, ".local/state/dms/appusage.json", '{"kitty": 3}\n')
    datei(heim, ".local/state/dms/plugins/wetterFremd/zustand.json", "{}\n")
    datei(heim, ".local/state/dms/pam/faillock-hinweis", "")
    datei(heim, ".local/state/dms/wellbeing/tage.json", '{"2026-10-30": 312}\n')
    datei(heim, ".cache/dms/lyrics/beispiel.lrc", "[00:01.00] Testbaum\n")
    verweis(heim, ".local/state/DankMaterialShell", "dms")
    datei(heim, ".local/state/alpe/lockstil-1.4.3", "")
    datei(heim, ".local/state/alpe/update.json", '{"zuletzt": "2026-10-30"}\n')
    datei(heim, ".local/state/alpe/layout.vorher-20261025-070000.json", '{"Layout": "alt"}\n')
    datei(heim, ".cache/dms/clipboard/verlauf.db", b"SQLite format 3\x00Testbaum")
    datei(heim, ".cache/dms/notification_history.json", "[]\n")
    datei(heim, ".cache/dms/imagecache/bild.png", b"\x89PNG\r\n\x1a\nTestbaum")
    datei(heim, ".cache/alpe/layout.vorher.json", '{"Layout": "vor Alpe"}\n')
    # Start, Drop-ins der Werkzeuge von 1.0
    ziel = "graphical-session.target.wants" if art == "kde" else "hyprland-session.target.wants"
    verweis(heim, ".config/systemd/user/%s/dms.service" % ziel, "/usr/lib/systemd/user/dms.service")
    # Inhalt wie install.sh von 1.0 (Name und Speicher-Arenen)
    datei(heim, ".config/systemd/user/dms.service.d/zz-alpe-name.conf",
          "# Alpe (install.sh): Name in systemctl und Prozessanzeigen, begrenzte Speicher-Arenen\n"
          "[Unit]\nDescription=Alpe (Shell)\n\n[Service]\nEnvironment=MALLOC_ARENA_MAX=2 ALPE_SHELL_ARENA=1\n")
    # Autostart-Drop-in der Autostart-Seite von 1.0 (startet nach der Shell von 1.0)
    datei(heim, ".config/systemd/user/app-beispielnotiz@autostart.service.d/alpe-autostart.conf",
          "[Unit]\nAfter=dms.service\n")
    # ~/.local/bin, ~/.local/lib/alpe (eigener Bau von backend.sh), Desktop-Datei
    verweis(heim, ".local/bin/alpe", os.path.join(heim, "alpe/tools/alpe"))
    datei(heim, ".local/bin/alpe.vorher", "#!/bin/sh\necho 'alpe vor install.sh (Testbaum)'\n", 0o755)
    datei(heim, ".local/bin/dms.vor-alpe", "#!/bin/sh\necho 'dms vor backend.sh (Testbaum)'\n", 0o755)
    datei(heim, ".local/lib/alpe/alpe", b"\x7fELF-Testbaum-Dienst", 0o755)
    datei(heim, ".local/lib/alpe/alpe.prev", b"\x7fELF-Testbaum-Dienst-alt", 0o755)
    verweis(heim, ".local/bin/dms", os.path.join(heim, ".local/lib/alpe/alpe"))
    datei(heim, ".local/share/applications/dev.duxlabs.shell.desktop",
          "[Desktop Entry]\nName=Alpe\nType=Application\nNoDisplay=true\n")
    # Ausgabedateien und Einbindungen (Plan 7.6)
    datei(heim, ".local/share/color-schemes/DankMatugen.colors", "[General]\nName=DankMatugen\n")
    datei(heim, ".config/gtk-3.0/dank-colors.css", "@define-color accent_color #3a7bd5;\n")
    datei(heim, ".config/gtk-3.0/gtk.css", '@import url("dank-colors.css");\n')
    datei(heim, ".config/gtk-3.0/gtk-theme.dms-backup", "Adwaita\n")
    datei(heim, ".config/gtk-4.0/gtk.css", '@import url("dank-colors.css");\n')
    datei(heim, ".config/gtk-4.0/gtk.css.alpe-backup", "/* gtk.css vor Alpe (Testbaum) */\n")
    # F2.5: Sicherung von «bootstrap.sh --undo» (Schutzliste, N5 b der Prüfung zu b2dcadb)
    datei(heim, ".config/gtk-4.0/gtk.css.vor-undo", "/* Sicherung von bootstrap.sh --undo (Testbaum) */\n")
    datei(heim, ".config/kitty/kitty.conf", "include dank-theme.conf\ninclude dank-tabs.conf\n")
    datei(heim, ".config/matugen/config.toml",
          "[templates.eigene]\ninput_path = \"~/.config/matugen/templates/eigene.conf\"\n"
          "output_path = \"~/.config/beispielprogramm/farben.conf\"\n")
    datei(heim, ".config/matugen/templates/eigene.conf", "akzent = {{dank16.color4}}\n")
    # weitere Ausgabedateien unter den alten Namen (core/internal/matugen/altnamen.go) samt Einbindung (Plan 7.6)
    datei(heim, ".config/alacritty/alacritty.toml", "[general]\nimport = [\"~/.config/alacritty/dank-theme.toml\"]\n")
    datei(heim, ".config/alacritty/dank-theme.toml", "[colors.primary]\nbackground = \"#1e1e2e\"\n")
    datei(heim, ".config/ghostty/config", "theme = dankcolors\n")
    datei(heim, ".config/ghostty/themes/dankcolors", "background = 1e1e2e\n")
    datei(heim, ".config/zed/settings.json", '{"theme": {"light": "Dynamic Base16 DankShell", "dark": "Dynamic Base16 DankShell"}}\n')
    datei(heim, ".config/zed/themes/dank-zed-theme.json", '{"name": "Dynamic Base16 DankShell"}\n')
    datei(heim, ".config/emacs/init.el", "(load-theme 'dank-emacs t)\n")
    datei(heim, ".config/emacs/themes/dank-emacs-theme.el", "(deftheme dank-emacs)\n")
    datei(heim, ".local/share/fcitx5/themes/dms/theme.conf", "[Metadata]\nName=DMS\n")
    datei(heim, ".cache/wal/dank-pywalfox.json", '{"wallpaper": ""}\n')
    datei(heim, ".config/kitty/dank-theme.conf", "foreground #e0e0e0\n")
    datei(heim, ".config/kitty/dank-tabs.conf", "tab_bar_style powerline\n")
    datei(heim, ".config/mimeapps.list", "[Default Applications]\napplication/zip=dms-open.desktop\n")
    datei(heim, ".config/wireplumber/wireplumber.conf.d/51-dms-audio-aliases.conf",
          "monitor.alsa.rules = [ { matches = [ { node.name = \"alsa_output.beispiel\" } ] } ]\n")
    datei(heim, ".config/fastfetch/config.jsonc", '{"logo": {"source": "alpe-logo.txt"}}\n')
    datei(heim, ".config/fastfetch/config.jsonc.vor-alpe", '{"logo": {"source": "auto"}}\n')
    datei(heim, ".config/fastfetch/config.jsonc.vor-alpe-20261019-101010", '{"logo": {"source": "arch"}}\n')
    datei(heim, ".config/fastfetch/alpe-logo.txt", "  /\\\n /  \\\n")
    # Sicherungen der Mac-Tests (Plan Abschnitt 10, F1) – auf beiden Bäumen, damit jeder Name vorkommt
    datei(heim, ".config/dms.vor-d7/settings.json", EINSTELLUNGEN_10)
    datei(heim, ".local/state/alpe.vor-phase-a/session.json", SESSION_10)
    # Netzwerkwerte nur aus RFC 7042 und RFC 5737 (etwa ein gemerkter Drucker und ein VPN-Ziel)
    datei(heim, ".config/dms/netz-beispiel.json",
          '{"drucker": "192.0.2.17", "vpn": "198.51.100.4", "geraet": "00:00:5E:00:53:2A"}\n')


SICHERUNGEN_GEMEINSAM = (
    ".config/alpe/umzug-1.1/notiz-des-nutzers.txt",
    # plugins.beiseite/: der bestehende Unterordner ist die Sicherung; neue Unterordner legt der Umzug daneben an
    # (Ausnahme der Schutzliste, Plan 7.10), darum zählt nicht der ganze Ordner
    ".config/dms/settings.json.bak", ".config/alpe/design-sicherung", ".config/alpe/plugins.beiseite/20261021-091500", ".local/state/alpe/layout.vorher-20261025-070000.json",
    ".cache/alpe/layout.vorher.json", ".local/bin/alpe.vorher", ".local/bin/dms.vor-alpe",
    ".config/gtk-3.0/gtk-theme.dms-backup", ".config/gtk-4.0/gtk.css.alpe-backup",
    ".config/fastfetch/config.jsonc.vor-alpe",
    ".config/fastfetch/config.jsonc.vor-alpe-20261019-101010", ".config/dms.vor-d7", ".local/state/alpe.vor-phase-a",
    ".config/gtk-4.0/gtk.css.vor-undo",
)


def _sicherungen(gemeinsam_extra, mit_umzug_ordner):
    liste = [s for s in SICHERUNGEN_GEMEINSAM if mit_umzug_ordner or not s.startswith(".config/alpe/umzug-1.1/")]
    return liste + list(gemeinsam_extra)


def baue_kde(heim, mit_umzug_ordner=True):
    """Baum wie nach 1.0 unter KDE Plasma mit KWin (PC). Gibt die Liste der Sicherungen (relativ zu HEIM) zurück.
    Mit mit_umzug_ordner=False ohne ~/.config/alpe/umzug-1.1 (erster Umzug)."""
    heim_pruefen(heim, "Aufbau des KDE-Baums")
    _gemeinsam(heim, "kde", mit_umzug_ordner)
    # fremder Drop-in an der Unit von 1.0 mit zwei Variablen (Name erfunden, nicht von den Werkzeugen von 1.0) und der
    # Drop-in von backend.sh auf den eigenen Bau (Inhalt wie «backend.sh use alpe» von 1.0)
    datei(heim, ".config/systemd/user/dms.service.d/thema.conf",
          "[Service]\nEnvironment=QT_QPA_PLATFORMTHEME=kde\nEnvironment=QT_QPA_PLATFORMTHEME_QT6=kde\n")
    datei(heim, ".config/systemd/user/dms.service.d/zz-alpe-backend.conf",
          "# Alpe: eigener Hintergrunddienst. Zurück: bash %s use system\n[Service]\nExecStart=\nExecStart=%s -c %s run --session\n"
          % (os.path.join(heim, "alpe/tools/backend.sh"), os.path.join(heim, ".local/lib/alpe/alpe"),
             os.path.join(heim, "dux-shell/quickshell")))
    verweis(heim, ".config/systemd/user/plasma-plasmashell.service", "/dev/null")
    # Nutzerkopie des Sperrpakets aus 1.0 – ohne Marke alpe-sperrpaket
    datei(heim, ".local/share/plasma/shells/org.alpe.desktop/metadata.json",
          '{"KPlugin": {"Id": "org.alpe.desktop", "Name": "Alpe"}}\n')
    datei(heim, ".local/share/plasma/shells/org.alpe.desktop/contents/lockscreen/LockScreen.qml",
          "import QtQuick\nItem {} // Sperre von 1.0 (Testbaum)\n")
    # KDE-Einstellungen
    datei(heim, ".config/kscreenlockerrc",
          "[Greeter]\nShell=org.alpe.desktop\n\n[Greeter][LnF][General]\nStyle=alpe\nLayout=links\n")
    datei(heim, ".config/plasmashellrc", "[Shell]\nShellPackage=org.alpe.desktop\n")
    # Kürzel von 1.0 neben schon vorhandenen von 1.1 (alpe-*), Befehlskürzel mit dms-Befehlen. Kennungen wie sie
    # dms-bridge.js von 1.0 anmeldet (Plan 7.9, 0.8 Nr. 153 (3)): dms-launcher, -clipboard, -processlist, -settings,
    # -notifications, -control-center, -dash, -powermenu, -notepad, dazu ohne Taste alpe-grip-begin/-end; eigene
    # Tasten (dms-dash, dms-clipboard) neben den Vorgaben. Eigener Fall «unbekannte Aktion»: dms-unbekannt meldet 1.0 nicht an.
    datei(heim, ".config/kglobalshortcutsrc",
          "[kwin]\n"
          "dms-launcher=Meta+Space,Meta+Space,Alpe: Starter\n"
          "dms-dash=Meta+D\\tMeta+Shift+D,Meta+Shift+D,Alpe: Dashboard\n"
          "dms-clipboard=Meta+V,Meta+Shift+V,Alpe: Zwischenablage\n"
          "dms-processlist=Meta+M,Meta+M,Alpe: Systemmonitor\n"
          # Dateiformat von KConfig (kconfigini.cpp/kconfiggroup.cpp, nicht von einem echten System): Liste mit «\,» für
          # ein Komma, danach jeder Backslash verdoppelt und TAB als «\t» – «Meta+,» steht als «Meta+\\,»
          "dms-settings=Meta+\\\\,,Meta+\\\\,,Alpe: Einstellungen\n"
          "dms-notifications=Meta+N,Meta+N,Alpe: Benachrichtigungen\n"
          "dms-control-center=Meta+Shift+C,Meta+Shift+C,Alpe: Kontrollzentrum\n"
          "dms-powermenu=Meta+Shift+X,Meta+Shift+X,Alpe: Energiemenü\n"
          "dms-notepad=Meta+\\\\\\\\,none,Alpe: Notizblock\n"            # eigene Taste «Meta+\» (Backslash)
          "alpe-grip-begin=none,none,Alpe: Fenster greifen (intern)\n"
          "alpe-grip-end=none,none,Alpe: Fenster loslassen (intern)\n"
          "dms-unbekannt=Meta+Shift+U,none,Unbekannte Aktion (Testfall: meldet 1.0 nicht an)\n"
          "alpe-launcher=none,Meta+Space,Alpe: Starter\n"
          "alpe-settings=Meta+I,Meta+I,Alpe: Einstellungen\n"
          "\n[net.local.dms-screenshot.desktop]\n_launch=Print,none,Bildschirmfoto (dms)\n"
          "\n[services][net.local.dms-screenshot.desktop]\n_launch=Print\n")
    datei(heim, ".local/share/applications/net.local.dms-screenshot.desktop",
          "[Desktop Entry]\nType=Application\nName=Bildschirmfoto\nExec=dms screenshot full\nNoDisplay=true\n")
    # Format von KWin 6.8 (Gruppen-ID, [General] Order, decorationpolicy; tools/titelleisten.py, alpe-kwin.py)
    datei(heim, ".config/kwinrulesrc",
          "[General]\nOrder=7d1e8a52-0000-4000-8000-00000000a1fe\n\n"
          "[7d1e8a52-0000-4000-8000-00000000a1fe]\nDescription=Alpe: ohne Titelleiste\n"
          "decorationpolicy=none\ndecorationpolicyrule=2\n")
    datei(heim, ".config/kwinrc", "[Plugins]\nblurEnabled=false\n\n[Effect-better-blur-dx]\nWindowClasses=dev.duxlabs.shell\n")
    datei(heim, ".config/kdeglobals", "[General]\nColorScheme=DankMatugen\nTerminalApplication=kitty\n")
    # Sicherungsordner mit Namen der Schutzliste, die unter KDE sonst nicht vorkämen
    _sicherungsordner(heim, ".dms-backups", "2026-10-01_10-00-00", "hyprland.lua", "-- alte Hyprland-Datei (Testbaum)\n")
    _sicherungsordner(heim, ".alpe-backups", "2026-10-05_10-00-00", "hyprland.lua", "-- Sicherung von Alpe (Testbaum)\n")
    datei(heim, ".config/kitty/kitty.conf.vor-umzug", "# Sicherung eines früheren Umzugs (Testbaum)\n")
    _ordner_alt(heim)
    return _sicherungen([".config/hypr/.dms-backups", ".config/hypr/.alpe-backups", ".config/kitty/kitty.conf.vor-umzug"],
                        mit_umzug_ordner)


def baue_hyprland(heim, mit_umzug_ordner=True):
    """Baum wie nach 1.0 unter Hyprland mit Lua (Mac). Gibt die Liste der Sicherungen (relativ zu HEIM) zurück.
    Mit mit_umzug_ordner=False ohne ~/.config/alpe/umzug-1.1 (erster Umzug)."""
    heim_pruefen(heim, "Aufbau des Hyprland-Baums")
    _gemeinsam(heim, "hyprland", mit_umzug_ordner)
    # Start aus ~/dux-shell über den Drop-in von bootstrap.sh – Form wie bootstrap.sh von 1.0 ihn schreibt (Kommentar,
    # «<Dienst> -c <UI> run --session»; F1.13 c)
    datei(heim, ".config/systemd/user/dms.service.d/alpe.conf",
          "# Alpe: die Shell aus %s starten. Zurueck: bash %s/bootstrap.sh --undo\n[Service]\nExecStart=\n"
          "ExecStart=/usr/bin/dms -c %s run --session\n"
          % (os.path.join(heim, "dux-shell/quickshell"), os.path.join(heim, "alpe"),
             os.path.join(heim, "dux-shell/quickshell")))
    datei(heim, ".config/hypr/hyprland.lua",
          "-- Hyprland (Testbaum)\n"
          "require(\"dms.colors\")\nrequire(\"dms.layout\")\nrequire(\"dms.outputs\")\nrequire(\"dms.cursor\")\n"
          "require(\"dms.input\")\nrequire(\"dms.windowrules\")\nrequire(\"dms.binds\")\nrequire(\"dms.binds-user\")\n")
    datei(heim, ".config/hypr/dms/binds.lua",
          "hl.bind(\"SUPER + L\", hl.dsp.exec_cmd(\"dms ipc call lock lock\"))\n"
          "hl.bind(\"SUPER + SPACE\", hl.dsp.exec_cmd(\"dms ipc call spotlight toggle\"))\n"
          "hl.bind(\"SUPER + W\", hl.dsp.exec_cmd(\"dms ipc call dankdash wallpaper\"))\n")
    datei(heim, ".config/hypr/dms/binds-user.lua",
          "hl.bind(\"SUPER + P\", hl.dsp.exec_cmd(\"dms screenshot full\"))\n")
    datei(heim, ".config/hypr/dms/colors.lua", "-- Farben (Testbaum)\nlocal akzent = \"rgb(3a7bd5)\"\n")
    datei(heim, ".config/hypr/dms/layout.lua", "-- Layout (Testbaum)\n")
    datei(heim, ".config/hypr/dms/outputs.lua", "-- Anzeige BEISPIEL-1, 2560x1600 (Testbaum)\n")
    datei(heim, ".config/hypr/dms/cursor.lua", "-- Mauszeiger (Testbaum)\n")
    datei(heim, ".config/hypr/dms/input.lua", "-- Eingabe (Testbaum)\n")
    datei(heim, ".config/hypr/dms/windowrules.lua",
          # Form von 1.0 (hyprland_parser.go, formatLuaManagedHyprRule): Kopf «-- DMS-RULE: id=…, name=…», dann die Regel
          "-- DMS-RULE: id=dms_rule_1, name=Rechner\nhl.window_rule({ match = { class = \"rechner\" }, float = true })\n\n"
          "-- DMS-RULE: id=dms-floating-windows, name=Dialoge\nhl.window_rule({ match = { class = \"dialog\" }, float = true })\n")
    # Sicherungen des Dienstes von 1.0 im Aufbau von deployer.go (<Zeit>/hyprland.lua, <Zeit>/dms/binds.lua): die
    # hyprland.lua von vor Alpe ist die älteste (Nr. 152 (10)); eine spätere enthält noch das alte Ziel dankdash
    _sicherungsordner(heim, ".dms-backups", "2026-09-01_08-00-00", "hyprland.lua", "-- Hyprland vor Alpe (Testbaum)\n")
    _sicherungsordner(heim, ".dms-backups", "2026-10-03_08-00-00", "hyprland.lua", "-- spätere Sicherung (Testbaum)\n")
    _sicherungsordner(heim, ".dms-backups", "2026-10-03_08-00-00", "dms/binds.lua",
                      "hl.bind(\"SUPER + W\", hl.dsp.exec_cmd(\"dms ipc call dankdash wallpaper\"))\n")
    _sicherungsordner(heim, ".alpe-backups", "2026-10-05_10-00-00", "hyprland.lua", "-- Sicherung von Alpe (Testbaum)\n")
    # Überbleibsel eines früheren bootstrap.sh ohne systemd-Start (nicht mehr eingebunden) und seine Sicherung
    datei(heim, ".config/hypr/alpe.conf", "env = DMS_SHELL_DIR,%s\n" % os.path.join(heim, "dux-shell/quickshell"))
    datei(heim, ".config/hypr/hyprland.conf.vor-alpe", "# hyprland.conf vor bootstrap.sh (Testbaum)\nexec-once = dms run\n")
    datei(heim, ".config/hypr/hyprlock.conf", "# Gestaltet in Alpe (Testbaum)\ngeneral {\n}\n")
    datei(heim, ".config/hypr/hyprlock.conf.vor-alpe", "# hyprlock vor Alpe (Testbaum)\ngeneral {\n}\n")
    datei(heim, ".config/hypr/hypridle.conf",
          "listener {\n    timeout = 300\n    on-timeout = dms ipc call lock lock\n}\n")
    datei(heim, ".config/hypr/dms/binds-user.lua.vor-umzug", "-- Sicherung eines früheren Umzugs (Testbaum)\n")
    datei(heim, ".config/environment.d/alpe-ebenen.conf", "ALPE_DANKBAR_LAYER=top\n")
    datei(heim, ".config/hypr.vor-d7/hyprland.lua", "-- Sicherung des Mac-Tests (Testbaum)\n")
    _ordner_alt(heim)
    return _sicherungen([".config/hypr/.dms-backups", ".config/hypr/.alpe-backups", ".config/hypr/hyprlock.conf.vor-alpe",
                         ".config/hypr/hyprland.conf.vor-alpe", ".config/hypr/dms/binds-user.lua.vor-umzug",
                         ".config/hypr.vor-d7"], mit_umzug_ordner)


# --- Plan 7.11 (Nachtlauf vom 09.12.2026, Teil 3): reines DMS und Bäume von 1.0 mit genau einem Merkmal ---------------

# alpe-namen-ausnahme: umzug-ende – Einstellungen, Unit und Ordner von DMS bzw. 1.0 im Testbaum
def baue_dms(heim, sitzung="hyprland", alter_verweis=False):
    """Ein Rechner mit reinem DMS, nie Alpe (Erhebung 4.1 vom 08.12.2026): Einstellungen und Session von DMS, ein fremdes
    Plugin, Ausgabedateien von DMS, die Unit eingeschaltet – kein Merkmal von Alpe 1.0 (Plan 7.11). Das Paket von DMS
    liegt in der Paketwurzel des Tests, nicht hier. SITZUNG «hyprland» oder «kde». Die Session liegt wie bei DMS unter
    ~/.local/state/dms (SessionData.qml); ALTER_VERWEIS: dazu der alte Verweis DankMaterialShell → dms (K3 der Prüfung
    zu D3.1). Gibt die Sicherungen (relativ) zurück."""
    heim_pruefen(heim, "Aufbau des Baums mit reinem DMS")
    datei(heim, ".config/dms/settings.json", '{\n  "currentThemeName": "purple",\n  "useAutoLocation": true,\n'
                                             '  "showDock": false\n}\n')
    datei(heim, ".config/dms/settings.json.bak", '{\n  "currentThemeName": "blue"\n}\n')
    datei(heim, ".config/dms/plugin_settings.json", "{}\n")
    _plugin(heim, ".config/dms/plugins/wetterFremd", "wetterFremd", "import QtQuick\nItem {}\n")
    datei(heim, ".local/state/dms/session.json", '{"wallpaperPath": ""}\n')
    if alter_verweis:
        verweis(heim, ".local/state/DankMaterialShell", "dms")
    datei(heim, ".cache/dms/notification_history.json", "[]\n")
    datei(heim, ".config/kitty/kitty.conf", "include dank-theme.conf\n")
    datei(heim, ".config/kitty/dank-theme.conf", "foreground #e0e0e0\n")
    ziel = "graphical-session.target.wants" if sitzung == "kde" else "hyprland-session.target.wants"
    verweis(heim, ".config/systemd/user/%s/dms.service" % ziel, "/usr/lib/systemd/user/dms.service")
    if sitzung == "kde":
        datei(heim, ".config/kglobalshortcutsrc", "[kwin]\nShow Desktop=Meta+D,Meta+D,Arbeitsfläche anzeigen\n")
    else:
        datei(heim, ".config/hypr/hyprland.conf", "monitor = , preferred, auto, 1\nbind = SUPER, Q, exec, kitty\n")
        # K5 der Prüfung zu D3.1 (Plan 7.11, D3.4): was «dms setup» unter Hyprland mit Lua anlegt – hyprland.lua mit den
        # require-Zeilen, die Teile unter hypr/dms/ und die Sicherung der vorigen hyprland.lua unter
        # hypr/.dms-backups/<Zeit>/ (Aufbau wie deployer.go, gleich wie im Baum von 1.0)
        datei(heim, ".config/hypr/hyprland.lua",
              "-- Hyprland (Testbaum, von dms setup)\n"
              "require(\"dms.colors\")\nrequire(\"dms.layout\")\nrequire(\"dms.binds\")\nrequire(\"dms.binds-user\")\n")
        datei(heim, ".config/hypr/dms/binds.lua",
              "hl.bind(\"SUPER + SPACE\", hl.dsp.exec_cmd(\"dms ipc call spotlight toggle\"))\n")
        datei(heim, ".config/hypr/dms/binds-user.lua", "hl.bind(\"SUPER + T\", hl.dsp.exec_cmd(\"kitty\"))\n")
        datei(heim, ".config/hypr/dms/colors.lua", "-- Farben (Testbaum)\nlocal akzent = \"rgb(8a5cf5)\"\n")
        datei(heim, ".config/hypr/dms/layout.lua", "-- Layout (Testbaum)\n")
        _sicherungsordner(heim, ".dms-backups", "2026-08-15_09-30-00", "hyprland.lua",
                          "-- Hyprland vor DMS (Testbaum)\n")
        _ordner_alt(heim)
        return [".config/dms/settings.json.bak", ".config/hypr/.dms-backups"]
    _ordner_alt(heim)
    return [".config/dms/settings.json.bak"]


# Je Merkmal von 1.0 (MERKMALE_10 in tools/umzug.py, merkmale_10 in get.sh) ein Name, was es anlegt und was die Ausgabe
# nennt (relativ zu HOME; XDG_CONFIG_HOME liegt in den Testbäumen unter HOME)
MERKMALE = {
    "dropin-name": ".config/systemd/user/dms.service.d/zz-alpe-name.conf",
    "dropin-bootstrap": ".config/systemd/user/dms.service.d/alpe.conf",
    "dropin-backend": ".config/systemd/user/dms.service.d/zz-alpe-backend.conf",
    "marke-kopfleiste": ".config/alpe/kopfleiste-eingerichtet",
    "marke-titelleisten": ".config/alpe/titelleisten-eingerichtet-2",
    "verweis-bin": ".local/bin/alpe",
    "plugin-alpeMeteoSwiss": ".config/dms/plugins/alpeMeteoSwiss",
    "plugin-alpeRadar": ".config/dms/plugins/radar-kopie",
    "plugin-alpeSport": ".config/dms/plugins/alpeSport",
    "hypr-alpe-conf": ".config/hypr/alpe.conf",
    "repo-alpe": "alpe",
    "repo-dux-shell": "dux-shell",
}


def merkmal_setzen(heim, name):
    """Legt genau das Merkmal NAME (Schlüssel von MERKMALE) im Baum HEIM an. alpeRadar liegt unter einem anderen
    Ordnernamen – erkannt wird an der ID in plugin.json."""
    heim_pruefen(heim, "Merkmal %s" % name)
    rel = MERKMALE[name]
    if name.startswith("dropin-") or name.startswith("marke-") or name == "hypr-alpe-conf":
        datei(heim, rel, "# Merkmal von Alpe 1.0 (Testbaum)\n")
    elif name == "verweis-bin":
        # D3.7: das Ziel liegt in einem Baum wie 1.0 – ohne .git, damit ~/alpe selbst kein Merkmal ist
        _aufbau_10(heim, "alpe")
        datei(heim, "alpe/tools/alpe", "#!/usr/bin/env bash\necho 'alpe 1.0 (Testbaum)'\n", 0o755)
        verweis(heim, rel, os.path.join(heim, "alpe/tools/alpe"))
    elif name.startswith("plugin-"):
        _plugin(heim, rel, name[len("plugin-"):], "import QtQuick\nItem {}\n")
    elif name == "repo-alpe":
        datei(heim, "alpe/.git/HEAD", "ref: refs/heads/main\n")
        datei(heim, "alpe/tools/alpe", "#!/usr/bin/env bash\necho 'alpe 1.0 (Testbaum)'\n", 0o755)
        _aufbau_10(heim, "alpe")                          # D3.7: wie das Repository von 1.0
    elif name == "repo-dux-shell":
        datei(heim, "dux-shell/.git/HEAD", "ref: refs/heads/alpe\n")
        datei(heim, "dux-shell/quickshell/shell.qml", "// Shell-Code von 1.0 (Testbaum)\n")
    _ordner_alt(heim)
# alpe-namen-ausnahme: umzug-ende


# --- Stand und Vergleich ---------------------------------------------------------------------------------------------

def _eintrag(pfad):
    st = os.lstat(pfad)
    if stat.S_ISLNK(st.st_mode):
        inhalt = "-> " + os.readlink(pfad)
        art = "verweis"
    elif stat.S_ISDIR(st.st_mode):
        inhalt = ""
        art = "ordner"
    else:
        h = hashlib.sha256()
        with open(pfad, "rb") as handle:
            for block in iter(lambda: handle.read(65536), b""):
                h.update(block)
        inhalt = h.hexdigest()
        art = "datei"
    return (art, inhalt, st.st_ino, st.st_mtime_ns, stat.S_IMODE(st.st_mode))


def stand(heim, pfade=None):
    """Stand unter HEIM (oder nur unter den relativen PFADEN, je samt Inhalt): {rel: (Art, sha256|Ziel, Inode,
    Änderungszeit in ns, Rechte)}. Verweise werden nicht verfolgt."""
    ergebnis = {}
    wurzeln = [os.path.join(heim, p) for p in pfade] if pfade is not None else [heim]
    for wurzel in wurzeln:
        if not os.path.lexists(wurzel):
            ergebnis[os.path.relpath(wurzel, heim)] = ("fehlt", "", 0, 0, 0)
            continue
        ergebnis[os.path.relpath(wurzel, heim)] = _eintrag(wurzel)
        if os.path.isdir(wurzel) and not os.path.islink(wurzel):
            for ort, ordner, dateien in os.walk(wurzel):
                for name in ordner + dateien:
                    pfad = os.path.join(ort, name)
                    ergebnis[os.path.relpath(pfad, heim)] = _eintrag(pfad)
    return ergebnis


def unterschiede(vorher, nachher):
    """Liste lesbarer Unterschiede zweier Stände (leer = gleich)."""
    aus = []
    for rel in sorted(set(vorher) | set(nachher)):
        a, b = vorher.get(rel), nachher.get(rel)
        if a == b:
            continue
        if a is None or a[0] == "fehlt":
            aus.append("neu: %s" % rel)
        elif b is None or b[0] == "fehlt":
            aus.append("weg: %s" % rel)
        else:
            felder = [n for n, x, y in zip(("Art", "Inhalt", "Inode", "Änderungszeit", "Rechte"), a, b) if x != y]
            aus.append("geändert (%s): %s" % (", ".join(felder), rel))
    return aus
