#!/usr/bin/env bash
# Alpe – Sperrbildschirm für den KDE-Sperrdienst einrichten.
#
#   lockscreen.sh status      was eingestellt ist und ob es lädt
#   lockscreen.sh install     das Alpe-Design aus dem Paket (/usr/share/plasma/shells) unsichtbar
#                             zur Probe laden und nur einschalten, wenn es fehlerfrei lädt
#   lockscreen.sh use alpe    Alpe-Design verwenden (nach erfolgreicher Probe)
#   lockscreen.sh use kde     Design von KDE verwenden
#   lockscreen.sh repair      kaputte Verweise aufräumen (etwa auf ein entferntes Caelestia)
#   lockscreen.sh hyprlock DATEI
#                             eine hyprlock.conf als eigenes Layout übernehmen (ersetzt das in
#                             den Einstellungen gestaltete; dort lässt es sich weiter bearbeiten)
#   lockscreen.sh vorlage     eigenes Layout löschen, zurück zur Vorlage
#   lockscreen.sh show [SEK]  Sperrbildschirm zur Ansicht zeigen (sperrt nicht), Vorgabe 15 s
#
# Gestaltet wird der Sperrbildschirm in Alpes Einstellungen (Sicherheit → Sperrbildschirm
# gestalten); gespeichert ist das Layout in kscreenlockerrc ([Greeter][LnF][General] Layout).
# Ohne eigenes Layout gilt die neutrale Vorlage im Paket (lockscreen/hyprlock.conf).
#
# Der Sperrdienst nimmt sein Design aus dem «Shell-Paket», das in plasmashellrc steht
# ([Shell] ShellPackage). Zeigt der Eintrag auf ein Paket, dessen Bausteine fehlen, erscheint
# KDEs blaues Notdesign. Dieses Skript schaltet nur auf ein Paket um, das zur Probe geladen hat.
# Seit 1.1 kopiert es nichts mehr nach ~/.local/share/plasma/shells: das Design kommt mit dem
# Paket alpe-shell, Eigenes steht in kscreenlockerrc.
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# E4.11 (Plan 0.8 Nr. 86, Variante A; 6.7): Das Sperrpaket liegt als Systempaket unter <XDG_DATA_DIRS>/plasma/shells
# (make install, Paket alpe-shell). Eine Nutzerkopie unter ~/.local/share/plasma/shells (aus 1.0 oder von «make
# sperrpaket» für «alpe entwicklung») verdeckt es; sie wird genannt, nie angelegt, geändert oder gelöscht.
SHELLS="${XDG_DATA_HOME:-$HOME/.local/share}/plasma/shells"
NUTZERKOPIE="$SHELLS/org.alpe.desktop"
ATTIC="${XDG_DATA_HOME:-$HOME/.local/share}/alpe/alte-shells"
LOG="${XDG_CACHE_HOME:-$HOME/.cache}/alpe/lock-probe.log"

# Fremde Programme über Variablen (Tests setzen Attrappen ein, Muster tests/data/kwinstub; E4.11-0, Nachtlauf vom
# 27.11.2026, 3.1); ohne Variable wie bisher. ALPE_GREETER ersetzt die Suche nach kscreenlocker_greet ganz.
KREADCONFIG="${ALPE_KREADCONFIG:-kreadconfig6}"
KWRITECONFIG="${ALPE_KWRITECONFIG:-kwriteconfig6}"

say() { printf '%s\n' "$*"; }
have() { command -v "$1" >/dev/null 2>&1; }

greeter() {
    local candidate
    if [ -n "${ALPE_GREETER:-}" ]; then
        [ -x "$ALPE_GREETER" ] && { printf '%s' "$ALPE_GREETER"; return 0; }
        return 1
    fi
    for candidate in /usr/lib/kscreenlocker_greet /usr/libexec/kscreenlocker_greet \
        /usr/lib64/libexec/kscreenlocker_greet /usr/lib/*/libexec/kscreenlocker_greet; do
        [ -x "$candidate" ] && { printf '%s' "$candidate"; return 0; }
    done
    return 1
}

current() { have "$KREADCONFIG" && "$KREADCONFIG" --file plasmashellrc --group Shell --key ShellPackage 2>/dev/null; }

set_shell() {
    if [ -z "$1" ]; then
        "$KWRITECONFIG" --file plasmashellrc --group Shell --key ShellPackage --delete
    else
        "$KWRITECONFIG" --file plasmashellrc --group Shell --key ShellPackage "$1"
    fi
}

# Name -> Ordner, in der Reihenfolge, in der Plasma sucht: ~/.local/share, dann XDG_DATA_DIRS (ohne Angabe
# /usr/local/share und /usr/share)
shell_dir() {
    local base dirs
    IFS=: read -ra dirs <<<"${XDG_DATA_DIRS:-/usr/local/share:/usr/share}"
    for base in "$SHELLS" "${dirs[@]/%//plasma/shells}"; do
        [ "$base" = /plasma/shells ] && continue
        [ -d "$base/$1" ] && { printf '%s' "$base/$1"; return 0; }
    done
    return 1
}
# Nutzerkopie nennen: mit der Marke von «make sperrpaket» (Weg ohne Paket, PREFIX=~/.local, oder alpe entwicklung) oder
# ohne (wohl aus Alpe 1.0)
nutzerkopie_hinweis() {
    [ -e "$NUTZERKOPIE" ] || [ -L "$NUTZERKOPIE" ] || return 0
    if [ -f "$NUTZERKOPIE/alpe-sperrpaket" ]; then
        say "   HINWEIS: Nutzerkopie $NUTZERKOPIE (von «make sperrpaket»: Weg ohne Paket oder Entwicklung) – geht einem Systempaket vor"
    else
        say "   HINWEIS: Nutzerkopie $NUTZERKOPIE ohne Marke (wohl aus Alpe 1.0) verdeckt das Paket – der Umzug räumt sie ab"
    fi
}

# Probe: Sperrbildschirm im Testmodus mit dem angegebenen Paket. Er sperrt nichts; nach der
# Wartezeit wird er beendet. Rückgabe 0, wenn das Design ohne Rückfall auf das Notdesign lud.
probe() {   # Paketname, Sekunden
    local bin
    bin="$(greeter)" || { say "   kscreenlocker_greet nicht gefunden"; return 2; }
    mkdir -p "$(dirname "$LOG")"
    # Unsichtbar (offscreen): Geprüft wird nur, ob das Design fehlerfrei lädt. Sichtbar zeigt es «show».
    QT_QPA_PLATFORM=offscreen QT_LOGGING_RULES="kscreenlocker*=true" timeout "${2:-5}" "$bin" --testing --shell "$1" > "$LOG" 2>&1
    local rc=$?
    # Bricht der Greeter offscreen vorzeitig ab, ohne dass QML schuld ist: sichtbar wiederholen
    if [ "$rc" != 124 ] && [ "$rc" != 0 ] && ! grep -Eqi 'falling back|Failed to load|Lockscreen QML outdated' "$LOG"; then
        QT_LOGGING_RULES="kscreenlocker*=true" timeout "${2:-5}" "$bin" --testing --shell "$1" > "$LOG" 2>&1
    fi
    if grep -Eqi 'falling back|Failed to load|Lockscreen QML outdated' "$LOG"; then
        grep -Ei 'is not installed|is not a type|unavailable|Error' "$LOG" | sed 's/^/      /' | head -6
        return 1
    fi
    return 0
}

# E4.11: die neutrale Vorlage im installierten Baum. Eine eigene ~/.config/alpe/hyprlock.conf (Alpe 1.0) liest der
# KDE-Sperrbildschirm seit 1.1 nicht mehr – sie wird einmal ins Layout übernommen (Plan 0.8 Nr. 86, Frage 2; F1),
# bis dahin nur genannt.
conf_path() { printf '%s' "$HERE/lockscreen/hyprlock.conf"; }
eigene_conf_hinweis() {
    local own="${XDG_CONFIG_HOME:-$HOME/.config}/alpe/hyprlock.conf"
    [ -f "$own" ] && [ -z "$(lnf Layout)" ] || return 0
    say "   HINWEIS: $own wird nicht mehr gelesen – übernehmen mit: bash $0 hyprlock $own"
}
lnf() { "$KREADCONFIG" --file kscreenlockerrc --group Greeter --group LnF --group General --key "$1" 2>/dev/null; }
set_lnf() {
    if [ -z "$2" ]; then "$KWRITECONFIG" --file kscreenlockerrc --group Greeter --group LnF --group General --key "$1" --delete
    else "$KWRITECONFIG" --file kscreenlockerrc --group Greeter --group LnF --group General --key "$1" "$2"; fi
}

# Bildpfade des gültigen Layouts: aus den Einstellungen, sonst aus der Vorlage.
image_paths() {
    local layout
    layout="$(lnf Layout)"
    if [ -n "$layout" ] && have python3; then
        printf '%s' "$layout" | python3 -I -c 'import json,sys
try:
    for w in json.load(sys.stdin).get("widgets", []):
        if w.get("type") == "image" and w.get("path"): print(w["path"])
except Exception: pass'
    else
        awk '/^[[:space:]]*image[[:space:]]*\{/{img=1} img && /^[[:space:]]*path[[:space:]]*=/{sub(/^[^=]*=[[:space:]]*/,""); sub(/[[:space:]]*#.*/,""); print; img=0} /\}/{img=0}' "$(conf_path)"
    fi
}

images_check() {
    local path missing=0
    while IFS= read -r path; do
        path="${path/#\~/$HOME}"
        if [ ! -f "$path" ]; then
            [ "$missing" = 0 ] && say "   Bilder des Layouts, die hier fehlen:"
            say "      $path"
            missing=$((missing + 1))
        fi
    done < <(image_paths)
    if [ "$missing" -gt 0 ]; then
        say "   (ohne sie bleibt die Stelle leer; vom MacBook holen, etwa: scp -r macbook:Pictures/Hyprlock ~/Pictures/)"
    else
        say "   alle Bilder des Layouts vorhanden"
    fi
}

repair() {
    local now dir
    now="$(current)"
    case "$now" in
        ""|org.kde.plasma.desktop|org.alpe.desktop) ;;
        *)
            dir="$(shell_dir "$now" || true)"
            say "   Verweis auf das Shell-Paket «$now» entfernt (KDE nimmt wieder sein eigenes)"
            set_shell ""
            if [ -n "$dir" ] && [ "${dir#"$SHELLS"/}" != "$dir" ]; then
                mkdir -p "$ATTIC"
                mv "$dir" "$ATTIC/$(basename "$dir").$(date +%Y%m%d-%H%M%S)"
                say "   Paket verschoben nach $ATTIC"
            fi
            ;;
    esac
    # Übrige Pakete unter ~/.local/share, die nicht von Alpe sind, nur nennen.
    for dir in "$SHELLS"/*; do
        [ -d "$dir" ] || continue
        case "$(basename "$dir")" in org.alpe.desktop) continue ;; esac
        say "   HINWEIS: weiteres Shell-Paket $dir (wird nicht verwendet, kann weg)"
    done
}

kde_check() {
    shell_dir org.kde.plasma.desktop >/dev/null || say "   HINWEIS: KDEs eigenes Design (Paket plasma-desktop) fehlt; ohne Alpe-Design bliebe nur das Notdesign."
}

pam_check() {
    local found=""
    for file in /etc/pam.d/kde /usr/lib/pam.d/kde; do [ -e "$file" ] && found="$file"; done
    if [ -n "$found" ]; then
        say "   Anmeldedienst (PAM) «kde»: $found"
    else
        say "   FEHLT: PAM-Dienst «kde» weder in /etc/pam.d noch in /usr/lib/pam.d."
        say "          Ohne ihn lehnt PAM jedes Passwort ab. Neu installieren: sudo pacman -S kscreenlocker"
    fi
}

case "${1:-}" in
status)
    now="$(current)"
    say "Shell-Paket für den Sperrbildschirm: ${now:-<Vorgabe: org.kde.plasma.desktop>}"
    if [ -n "$now" ] && ! shell_dir "$now" >/dev/null; then say "   FEHLT: Paket «$now» ist nicht installiert"; fi
    if dir="$(shell_dir org.alpe.desktop)"; then say "Alpe-Design installiert: $dir"
    else say "Alpe-Design nicht installiert (kommt mit dem Paket alpe-shell)"; fi
    nutzerkopie_hinweis
    style="$("$KREADCONFIG" --file kscreenlockerrc --group Greeter --group LnF --group General --key Style 2>/dev/null)"
    say "Stil: ${style:-hyprlock (Vorgabe)}"
    if [ -n "$(lnf Layout)" ]; then say "Layout: eigenes (in den Einstellungen gestaltet)"
    else say "Layout: Vorlage $(conf_path)"; fi
    eigene_conf_hinweis
    images_check
    kde_check
    pam_check
    ;;
repair)
    repair
    pam_check
    ;;
install)
    have "$KWRITECONFIG" && have "$KREADCONFIG" || { say "   kwriteconfig6/kreadconfig6 fehlen – kein KDE? übersprungen"; exit 0; }
    repair
    # E4.11: nichts kopieren – das Design kommt mit dem Paket (Variante A)
    dir="$(shell_dir org.alpe.desktop)" || {
        say "   Das Sperrpaket von Alpe ist nicht installiert (Paket alpe-shell: …/plasma/shells/org.alpe.desktop) – nichts eingeschaltet"
        exit 1
    }
    say "   Alpe-Design: $dir"
    nutzerkopie_hinweis
    eigene_conf_hinweis
    images_check
    # Einmalig mit 1.4.3: Wer den Stil nie bewusst gewählt hat oder noch «klar» (die alte
    # Vorgabe) hat, bekommt den Stil «hyprlock» wie am MacBook.
    marker="${XDG_STATE_HOME:-$HOME/.local/state}/alpe/lockstil-1.4.3"
    if [ ! -e "$marker" ]; then
        style="$("$KREADCONFIG" --file kscreenlockerrc --group Greeter --group LnF --group General --key Style 2>/dev/null)"
        if [ -z "$style" ] || [ "$style" = klar ]; then
            "$KWRITECONFIG" --file kscreenlockerrc --group Greeter --group LnF --group General --key Style hyprlock
            say "   Stil auf «hyprlock» (wie am MacBook) gestellt; zurück: Einstellungen → Sperrbildschirm → Stil"
        fi
        mkdir -p "$(dirname "$marker")" && touch "$marker"
    fi
    if [ "$(current)" = org.alpe.desktop ]; then
        say "   ist bereits eingeschaltet"
    elif [ "${ALPE_LOCK_PROBE:-1}" = 0 ]; then
        say "   Probe übersprungen; einschalten mit: bash $0 use alpe"
    else
        say "   Probe: Sperrbildschirm wird unsichtbar geladen (gesperrt wird nichts; ansehen: bash $0 show)"
        if probe org.alpe.desktop 5; then
            set_shell org.alpe.desktop
            say "   Probe bestanden – Alpe-Design eingeschaltet"
        else
            say "   Probe nicht bestanden – KDE-Design bleibt. Meldungen: $LOG"
        fi
    fi
    kde_check
    pam_check
    ;;
use)
    case "${2:-}" in
    alpe)
        shell_dir org.alpe.desktop >/dev/null || { say "Das Sperrpaket von Alpe ist nicht installiert (Paket alpe-shell)."; exit 1; }
        if probe org.alpe.desktop 5; then set_shell org.alpe.desktop; say "Alpe-Design eingeschaltet"
        else say "Probe nicht bestanden, nichts geändert. Meldungen: $LOG"; exit 1; fi
        ;;
    kde)
        set_shell ""
        say "KDE-Design eingeschaltet"
        ;;
    *) say "use alpe | use kde"; exit 2 ;;
    esac
    ;;
hyprlock)
    [ -f "${2:-}" ] || { say "Aufruf: bash $0 hyprlock /pfad/hyprlock.conf"; exit 1; }
    json="$(python3 -I "$HERE/tools/hyprlock2qml.py" "$2" --json)" || { say "Umsetzen fehlgeschlagen"; exit 1; }
    old="$(lnf Layout)"
    # E4.8c (Plan 0.8 Nr. 57): Die Sicherung entsteht nur, wenn es sie noch nicht gibt (auch nicht als Verweis) –
    # sie hält das Layout vor der ersten Übernahme und wird hier nie überschrieben.
    # E4.8c-2 (Plan 0.8 Nr. 149 (4)): Sie liegt unter ~/.local/state/alpe (der Cache wird geleert). Eine Sicherung am
    # alten Ort ~/.cache/alpe wird beim ersten Lauf dorthin kopiert, nie verschoben; der alte Ort wird erst mit
    # Umzug-Ende abgeräumt. Weicht das jetzige Layout von allen Sicherungen ab, kommt es in eine neue Datei mit
    # Zeitstempel (layout.vorher-JJJJMMTT-HHMMSS.json); bestehende Sicherungen werden nie angefasst.
    sicher="${XDG_STATE_HOME:-$HOME/.local/state}/alpe"
    saved="$sicher/layout.vorher.json"
    frueher="$(dirname "$LOG")/layout.vorher.json"
    # E4.8c-3 (Auflage zu E4.8c-2): entsteht eine nötige Sicherung nicht, Abbruch vor dem Überschreiben des Layouts –
    # nichts geht ungesichert verloren
    keine_sicherung() {
        say "   FEHLER: $1 – das Layout bleibt, wie es ist (nichts übernommen)."
        exit 1
    }
    if [ ! -e "$saved" ] && [ ! -L "$saved" ] && [ -f "$frueher" ]; then
        { mkdir -p "$sicher" && cp -p -- "$frueher" "$saved"; } 2>/dev/null \
            || keine_sicherung "Sicherung vom alten Ort $frueher nicht nach $saved kopiert"
        say "   Sicherung vom alten Ort übernommen (kopiert, sie bleibt dort): $frueher → $saved"
    fi
    if [ -n "$old" ]; then
        if [ ! -e "$saved" ] && [ ! -L "$saved" ]; then
            { mkdir -p "$sicher" && printf '%s\n' "$old" > "$saved"; } 2>/dev/null \
                || keine_sicherung "bisheriges Layout nicht gesichert ($saved)"
            say "   bisheriges Layout gesichert: $saved"
        else
            say "   Sicherung des früheren Layouts bleibt, wie sie ist: $saved"
            gleich=0
            for f in "$saved" "$sicher"/layout.vorher-*.json; do
                [ -f "$f" ] && [ "$(cat -- "$f")" = "$old" ] && gleich=1
            done
            if [ "$gleich" = 0 ]; then
                basis="$sicher/layout.vorher-$(date +%Y%m%d-%H%M%S)"
                neu="$basis.json"
                n=1
                while [ -e "$neu" ] || [ -L "$neu" ]; do neu="$basis-$n.json"; n=$((n + 1)); done
                { mkdir -p "$sicher" && (set -C; printf '%s\n' "$old" > "$neu"); } 2>/dev/null \
                    || keine_sicherung "jetziges Layout nicht gesichert ($neu)"
                say "   jetziges Layout zusätzlich gesichert (weicht von allen Sicherungen ab): $neu"
            fi
        fi
    fi
    set_lnf Layout "$json"
    set_lnf Style hyprlock
    say "   übernommen; weiter gestalten in den Einstellungen (Sicherheit → Sperrbildschirm gestalten)"
    images_check
    ;;
vorlage)
    set_lnf Layout ""
    say "   eigenes Layout gelöscht – es gilt die Vorlage ($(conf_path))"
    ;;
show)
    bin="$(greeter)" || { say "kscreenlocker_greet nicht gefunden"; exit 2; }
    say "Sperrbildschirm zur Ansicht, ${2:-15} Sekunden (sperrt nicht; Passwort entsperrt die Ansicht)"
    timeout "${2:-15}" "$bin" --testing --shell org.alpe.desktop >/dev/null 2>&1
    ;;
*)
    # der ganze Kopf bis zur ersten Zeile ohne «#», unabhängig von seiner Länge
    sed -n '2,/^[^#]/{/^#/p}' "$0" | sed 's/^# \{0,1\}//' >&2
    exit 2
    ;;
esac
