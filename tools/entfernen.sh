#!/usr/bin/env bash
# Alpe entfernen – der Rechner wie vor der Installation.
#
#   alpe entfernen [--check]           Alpe weg, KDE/Hyprland wie vorher (unter Hyprland zuerst der Rückweg von
#                                      «alpe einrichten»: seine Zeilen in hyprland.lua und seine unveränderten
#                                      Dateien unter ~/.config/hypr/alpe); Paket, Einstellungen und Ordner von DMS
#                                      bleiben (in die Ordner von DMS schreibt das Skript nie), ebenso
#                                      ~/.config/alpe (Sicherungen)
#   alpe entfernen --alles [--check]   dazu: kitty und fastfetch (soweit sie erst mit Alpe kamen),
#                                      ~/.config/alpe, ~/.local/state/alpe, ~/.cache/alpe, ~/.config/hypr/alpe
#                                      (nur wenn die eigene Hyprland-Konfiguration sie nicht mehr einbindet) und
#                                      das Repository, aus dem das Skript läuft (ein Klon mit .git oder
#                                      bootstrap.sh, etwa ~/alpe von 1.0; nicht, solange der Start von 1.0 noch
#                                      umgelenkt ist – dann bleibt es und wird genannt); aus einer Installation
#                                      (Paket unter /usr/share/alpe, get.sh --aus-quelle unter
#                                      ~/.local/share/alpe) nie – ein Klon ~/alpe bleibt dann liegen; auch die
#                                      Ordner von DMS bleiben (sie werden genannt); das Paket
#                                      alpe-shell und die Pakete, die get.sh installiert hat, werden nur
#                                      gezeigt (pacman -Rs --print), entfernt werden sie nie – den Befehl
#                                      dazu nennt das Skript
#   --ja                               ohne Rückfragen
#
# Zurückgespielt wird die älteste Sicherung unter ~/.config/alpe/design-sicherung: der Stand
# unmittelbar vor dem ersten «alpe design apply» (KWin, Sperrbildschirm, kitty, fastfetch …). Was dabei ersetzt wird,
# bleibt daneben als <Name>.vor-entfernen-<Zeit>.alpe-backup, auch mit --alles. Die Einstellungen der
# Shell (settings.json, plugin_settings.json, session.json) kommen ohne --alles nach ~/.config/alpe bzw.
# ~/.local/state/alpe zurück, und nur aus der ältesten Sicherung mit der Marke herkunft.json von «alpe design apply»,
# wenn keine ältere Sicherung ohne Marke vorliegt – sonst nennt es auch für sie nur den Handgriff; die bisherige
# Fassung bleibt als <Datei>.vor-entfernen-<Zeit>.alpe-backup. Aus einer Sicherung ohne Marke (etwa von Alpe 1.0) kommt
# nichts zurück; ohne --alles nennt das Skript je Datei den Handgriff.
# Sicherungen bleiben liegen, auch mit --alles (design-sicherung, umzug-1.1, plugins.beiseite,
# layout.vorher*.json, *.vor-alpe*, *.vor-umzug, *.bak, .alpe-backups …); das Skript nennt sie.
# fastfetch kommt aus der eigenen Sicherung von vor Alpe zurück, solange Alpe es angepasst hat; hatte es vor
# Alpe keine Einstellung, geht die config.jsonc von Alpe.
set -uo pipefail

HERE="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/.." && pwd)"
SHELL_DIR="${ALPE_SHELL_DIR:-$HERE/shell}"
CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}"
STATE="${XDG_STATE_HOME:-$HOME/.local/state}"
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
CACHE="${XDG_CACHE_HOME:-$HOME/.cache}"

# Hilfe = der Kopf dieser Datei bis zur ersten Zeile ohne «#» (unabhängig von seiner Länge)
hilfe() {
    local z
    while IFS= read -r z; do
        case "$z" in
            '#!'*) ;;
            '#'*) z="${z#\#}"; printf '%s\n' "${z# }" ;;
            *) break ;;
        esac
    done <"${BASH_SOURCE[0]}"
}

CHECK=0; ALL=0; YES=0
for arg in "$@"; do
    case "$arg" in
        --check) CHECK=1 ;;
        --alles) ALL=1 ;;
        --ja) YES=1 ;;
        *) hilfe; exit 2 ;;
    esac
done

# Fremde Programme über Variablen (Tests setzen Attrappen ein);
# ohne Variable wie bisher.
SYSTEMCTL="${ALPE_SYSTEMCTL:-systemctl}"
KWRITECONFIG="${ALPE_KWRITECONFIG:-kwriteconfig6}"
QDBUS="${ALPE_QDBUS:-qdbus6}"
PACMAN="${ALPE_PACMAN:-pacman}"
RPM="${ALPE_RPM:-rpm}"

say() { printf '   %s\n' "$*"; }
bold() { printf '\n\033[1m%s\033[0m\n' "$*"; }
run() { if [ "$CHECK" = 1 ]; then say "würde: $*"; else "$@"; fi; }
gone() { local p; for p in "$@"; do [ -e "$p" ] || [ -L "$p" ] || continue; run rm -rf "$p"; [ "$CHECK" = 1 ] || say "entfernt: ${p/#"$HOME"/\~}"; done; }
ask() {
    [ "$YES" = 1 ] || [ "$CHECK" = 1 ] && return 0
    local answer; printf '   %s [J/n] ' "$1"; read -r answer </dev/tty || answer=""
    case "${answer:-j}" in j|J|ja|y|Y) return 0 ;; *) return 1 ;; esac
}
# Textkonsole und ssh nennen keinen Desktop. Ersetzt Alpe dort noch Plasma («alpe kde ein»), gilt KDE trotzdem – sonst
# bliebe plasmashell maskiert und der Bildschirm nach der nächsten Anmeldung schwarz. Einmal am Anfang bestimmt: «aus»
# nimmt die Merkmale weg. Maskiert und eingeschaltet wie in packaging/arch/alpe-shell-entfernen.sh. kde-nach-ein liegt auch
# nach einem Abbruch dieses Skripts noch da (unten), die eigene kde.conf auch ohne kde-vorher (etwa nach «alpe umzug»).
nach_ein="$CONFIG/alpe/kde-nach-ein"
case "${XDG_CURRENT_DESKTOP:-}" in
    *KDE*|*kwin*|*KWIN*) auf_kde=1 ;;
    "") auf_kde=0
        if [ -f "$CONFIG/alpe/kde-vorher" ] || [ -f "$nach_ein" ] \
            || [[ $(head -n 1 "$CONFIG/systemd/user/alpe.service.d/kde.conf" 2>/dev/null) == "# Angelegt von «alpe kde ein»"* ]] \
            || { [ "$(readlink "$CONFIG/systemd/user/plasma-plasmashell.service" 2>/dev/null)" = /dev/null ] \
                 && [ -L "$CONFIG/systemd/user/graphical-session.target.wants/alpe.service" ]; }; then auf_kde=1; fi ;;
    *) auf_kde=0 ;;
esac
kde() { [ "$auf_kde" = 1 ]; }
kwrite() { command -v "$KWRITECONFIG" >/dev/null && run "$KWRITECONFIG" "$@"; }

# Sicherungen werden nie gelöscht, auch nicht mit --alles.
# Die Namen der Sicherungen, dazu die Ordner unter ~/.config/alpe und die Sicherungen des
# Sperr-Layouts (layout.vorher.json, auch layout.vorher-<Zeitstempel>.json, unter ~/.local/state/alpe und
# bis Umzug-Ende ~/.cache/alpe).
# Die Namen von 1.0 bleiben auch nach Umzug-Ende in der Liste – die Sicherungen von 1.0 liegen weiter auf den Rechnern.
# kde-vorher (Zustand vor «alpe kde ein») bleibt, bis «alpe kde aus» ihn wiederhergestellt und die
# Datei selbst entfernt hat – unten «KDE Plasma» (unter KDE) bzw. genannt (sonst)
SICHERUNGEN=(design-sicherung umzug-1.1 plugins.beiseite 'layout.vorher*.json' .alpe-backups .dms-backups
             '*.vor-alpe' '*.vor-alpe-*' '*.vor-umzug' '*.bak' '*.dms-backup' '*.alpe-backup' '*.vor-undo' kde-vorher)
sicherung() { local m n="${1##*/}"; for m in "${SICHERUNGEN[@]}"; do [[ $n == $m ]] && return 0; done; return 1; }
enthaelt_sicherung() {
    local m args=()
    for m in "${SICHERUNGEN[@]}"; do args+=(-o -name "$m"); done
    [ -n "$(find "$1" -mindepth 1 \( "${args[@]:1}" \) -print -quit 2>/dev/null)" ]
}
# liegt PFAD in einer Sicherung (ein Teil des Pfads unterhalb von ~/.config trägt einen Sicherungsnamen)?
in_sicherung() {
    local teil rest="${1#"$CONFIG"/}"
    while [ -n "$rest" ]; do
        teil="${rest%%/*}"
        sicherung "$teil" && return 0
        [ "$rest" = "$teil" ] && break
        rest="${rest#*/}"
    done
    return 1
}
# Ordner wegnehmen, Sicherungen darin stehen lassen und nennen
leeren() {
    local d="$1" p
    [ -e "$d" ] || [ -L "$d" ] || return 0
    if sicherung "$d"; then say "bleibt (Sicherung): ${d/#"$HOME"/\~}"; return 0; fi
    if [ -L "$d" ] || [ ! -d "$d" ] || ! enthaelt_sicherung "$d"; then gone "$d"; return 0; fi
    for p in "$d"/* "$d"/.[!.]* "$d"/..?*; do
        [ -e "$p" ] || [ -L "$p" ] || continue
        leeren "$p"
    done
}
# Zeilen «Datei:Nr:Text» unter ~/.config/hypr, die MUSTER (grep -E) treffen – rekursiv und durch Verweise hindurch
# (-R: eine hyprland.lua als Verweis in ein Dotfiles-Repo zählt mit), ohne Sicherungen und ohne auskommentierte Zeilen
# («#», «--»). Weitere Argumente gehen an grep.
hypr_zeilen() {
    local z t
    while IFS= read -r z; do
        in_sicherung "${z%%:*}" && continue
        [[ ${z#*:*:} =~ ^[[:space:]]*(#|--) ]] && continue
        # Im Probelauf zählt nicht, was der Rückweg von «alpe einrichten» entfernen würde – seine Dateien
        # und seine Zeilen in hyprland.lua (die Ausführung entfernt sie vor diesen Prüfungen)
        if [ "${#hypr_weg_dateien[@]}" -gt 0 ] || [ "${#hypr_weg_zeilen[@]}" -gt 0 ]; then
            [[ " ${hypr_weg_dateien[*]} " == *" ${z%%:*} "* ]] && continue
            t="${z#*:*:}"; t="${t#"${t%%[![:space:]]*}"}"; t="${t%"${t##*[![:space:]]}"}"
            if [ "${z%%:*}" = "$CONFIG/hypr/hyprland.lua" ]; then
                printf '%s\n' "${hypr_weg_zeilen[@]}" | grep -qxF -- "$t" && continue
            fi
        fi
        printf '%s\n' "$z"
    done < <(grep -sRnE "$1" "${@:2}" "$CONFIG/hypr")
}
hypr_weg_dateien=()
hypr_weg_zeilen=()

# Ist ein Umzug offen (Sperre gehalten, jüngste Generation läuft, wartet oder ist
# angehalten; --auskunft laeuft = 0), hält «alpe entfernen» vor jeder Änderung an (4) – auch im Probelauf, wie
# «bootstrap.sh --undo». Ist sein Stand nicht lesbar, ebenso Halt mit 4 vor jeder Änderung (auch
# im Probelauf; mit unlesbarem Protokoll geht auch «alpe umzug --zurueck» nicht) – die Meldung nennt den Ordner des Umzugs
# samt Archiven (auch die Generationen darunter), die Sicherungen von 1.0 und den Ausweg. Den Ordner
# beiseitezulegen, nennt sie nicht: ein solcher Name stünde in keiner Schutzliste, und «alpe entfernen --alles» entfernte
# ihn samt Archiv. Darum wird nichts
# verschoben; geprüft werden alle Generationen, die Meldung nennt Datei und Grund.
if [ -f "$HERE/tools/umzug.py" ]; then
    u_rc=0; u_aus="$(python3 "$HERE/tools/umzug.py" --auskunft laeuft 2>&1)" || u_rc=$?
    u_ordner="$CONFIG/alpe/umzug-1.1"
    # Alle Generationen prüfen, nicht nur die jüngste («--auskunft laeuft» liest nur sie) – 0 nennt
    # je Zeile die Datei, die nicht lesbar ist, samt Grund; jeder andere Wert ausser 1 heisst ebenfalls «nicht lesbar»
    # Warnungen von Python gehören nicht in die Liste «Datei und Grund»
    n_rc=0; n_aus="$(python3 -W ignore "$HERE/tools/umzug.py" --auskunft unlesbar 2>&1)" || n_rc=$?
    if [ "$n_rc" != 1 ]; then
        u_rc="$n_rc"
        u_aus="$n_aus"
    fi
    if [ "$n_rc" = 1 ] && [ "$u_rc" = 0 ]; then
        printf '\n'
        [ -n "$u_aus" ] && printf '%s\n' "$u_aus" | sed 's/^/   /'
        say "alpe entfernen hält an – nichts geändert. Zuerst den Umzug zu Ende bringen («alpe umzug») oder"
        say "zurücknehmen («alpe umzug --zurueck»), dann nochmals «alpe entfernen»."
        exit 4
    elif [ "$u_rc" != 1 ]; then
        # Die Meldung des Umzugs mit ausgeben (wie bootstrap.sh)
        printf '\n'
        if [ "$n_rc" = 0 ]; then
            say "Stand des Umzugs nicht lesbar (alle Generationen geprüft) – Datei und Grund:"
            [ -n "$u_aus" ] && printf '%s\n' "$u_aus" | sed 's/^/      /'
            say "Ob ein Umzug offen ist, lässt sich so nicht sagen."
        else
            [ -n "$u_aus" ] && printf '%s\n' "$u_aus" | sed 's/^/   /'
            say "Stand des Umzugs nicht lesbar (Rückgabewert $u_rc) – ob ein Umzug offen ist, lässt sich nicht sagen."
        fi
        say "alpe entfernen hält an – nichts geändert. Die Sicherungen bleiben, wo sie sind: Protokolle und Archive des"
        say "Umzugs unter ${u_ordner/#"$HOME"/\~}/ (protokoll.json und sicherung.tar.gz, weitere Generationen in den"
        say "Unterordnern mit Zeitstempel), die Sicherungen von Alpe 1.0 unter"
        # alpe-namen-ausnahme: umzug-ende – Sicherungsordner von 1.0
        say "~/.config/hypr/.dms-backups/."
        # alpe-namen-ausnahme: umzug-ende
        # Nichts verschieben
        # «--offen» sieht nur die jüngste Generation – alle nennen «--auskunft unlesbar» und doctor
        say "Ausweg: «alpe umzug --auskunft unlesbar» und «alpe doctor» nennen, was nicht lesbar ist; die genannte Datei von"
        say "Hand prüfen und richten (Rechte, JSON, Aufbau – nichts darunter löschen oder verschieben). Erst wenn «alpe umzug"
        say "--auskunft unlesbar» nichts mehr nennt (Rückgabewert 1), nochmals «alpe entfernen»."
        exit 4
    fi
fi
# alpe-namen-ausnahme: umzug-ende – «DMS erkannt»
# Die Art des Rechners, vor jeder Änderung gelesen – «dms» (DMS erkannt: Spuren von DMS
# ohne Merkmal von Alpe 1.0), «1.0», leer (keine Spuren) oder «?» (nicht zu bestimmen: Werkzeug oder python3 fehlt,
# Absturz). Die Ordner von DMS und dms.service gehören nur dann zu Alpe (zu_10=1: leeren bzw. anhalten wie bisher), wenn
# die Art «1.0» ist oder es keine Spuren, aber ein Merkmal von 1.0 gibt (Reste von 1.0, etwa nach «alpe umzug
# aufraeumen»). Sonst – «dms», keine Spuren und kein Merkmal (DMS schreibt settings.json erst beim ersten Speichern) und
# «?» – bleiben sie unberührt und werden genannt (gelöscht wird nie, wenn unklar ist, wem sie
# gehören).
dms_art="?"
zu_10=0
if [ -f "$HERE/tools/umzug.py" ] && command -v python3 >/dev/null 2>&1; then
    a_rc=0; a_aus="$(python3 -W ignore "$HERE/tools/umzug.py" --auskunft art 2>/dev/null)" || a_rc=$?
    case "$a_rc" in
        0) dms_art="$a_aus" ;;
        1) dms_art="" ;;
    esac
    # Die Regel steht an einer Stelle (alpe umzug --auskunft zu-10), wie in kde-sitzung.sh
    if [ "$dms_art" != "?" ] && python3 -W ignore "$HERE/tools/umzug.py" --auskunft zu-10 >/dev/null 2>&1; then
        zu_10=1
    fi
fi
case "$dms_art" in
    dms) say "DMS erkannt (kein Alpe 1.0) – die Ordner von DMS und dms.service bleiben, wie sie sind." ;;
    "?") say "Ob die Ordner von DMS und dms.service zu Alpe 1.0 gehören, ist nicht zu bestimmen (alpe umzug --auskunft art) –"
         say "sie bleiben, wie sie sind; von Hand prüfen." ;;
esac
# kde-sitzung.sh (aus, plasma-jetzt) schaltet dms.service mit ALPE_DMS_LASSEN=1 weder aus noch hält es die Unit an; sonst
# bestimmt es selbst (nur «1» wirkt als Vorgabe – kein «0», das die Bestimmung übergeht)
if [ "$zu_10" = 1 ]; then unset ALPE_DMS_LASSEN; else export ALPE_DMS_LASSEN=1; fi
# alpe-namen-ausnahme: umzug-ende

# Ohne Benutzerbus (etwa nach «su») liesse sich plasmashell nicht wieder zulassen – dann gar nicht erst anfangen
if kde && [ -f "$HERE/tools/kde-sitzung.sh" ] && ! "$SYSTEMCTL" --user show-environment >/dev/null 2>&1; then
    printf '\n'
    say "alpe entfernen hält an – nichts geändert: kein Zugriff auf Deine Benutzerdienste (systemctl --user). Melde Dich"
    say "direkt mit diesem Benutzer an (grafisch, auf einer Textkonsole oder über ssh), nicht mit su oder sudo."
    exit 1
fi
kde_fehler=0; kuerzel_fehler=0
[ "$CHECK" = 1 ] && printf '\nProbelauf – nichts wird verändert.\n'
if [ "$CHECK" = 0 ] && [ "$YES" = 0 ]; then
    printf '\nAlpe wird entfernt%s.\n' "$([ "$ALL" = 1 ] && echo ' – mit allen Einstellungen; die von Alpe installierten Pakete werden nur angezeigt')"
    ask "Weiter?" || exit 0
fi

# Merkliste der Pakete lesen, bevor ~/.config/alpe verschwindet
pkgs=()
[ -f "$CONFIG/alpe/pakete" ] && mapfile -t pkgs < <(grep -v '^\s*$' "$CONFIG/alpe/pakete")
# Die Sicherungen unter design-sicherung, älteste zuerst (Namen wie Python sortiert, ohne «/» am Ende – «…-2» nach dem
# Namen ohne Zusatz), je mit ihrer Herkunft aus «design.py herkunft»: «1.1» nur mit Marke, sonst «unklar». Scheitert die
# Abfrage oder fehlt eine Zeile in der erwarteten Form, gilt die Sicherung als «unklar», nie als «keine Sicherung».
sich_basis="$CONFIG/alpe/design-sicherung"
sich_namen=()
if [ -d "$sich_basis" ]; then
    while IFS= read -r n; do
        [ -n "$n" ] && sich_namen+=("$n")
    done < <(find "$sich_basis" -mindepth 1 -maxdepth 1 -type d -printf '%f\n' 2>/dev/null | LC_ALL=C sort)
fi
declare -A sich_art=() sich_grund=()
h_fehler=""
if [ "${#sich_namen[@]}" -gt 0 ]; then
    if [ -f "$HERE/tools/design.py" ] && command -v python3 >/dev/null 2>&1; then
        h_rc=0; h_aus="$(python3 -W ignore "$HERE/tools/design.py" herkunft 2>/dev/null)" || h_rc=$?
        if [ "$h_rc" = 0 ]; then
            while IFS=$'\t' read -r h_a h_o h_g h_rest; do
                [ -z "$h_rest" ] && [ -n "$h_g" ] && [ "${h_o%/*}" = "$sich_basis" ] || continue
                case "$h_a" in 1.1|unklar) sich_art["${h_o##*/}"]="$h_a"; sich_grund["${h_o##*/}"]="$h_g" ;; esac
            done <<<"$h_aus"
        else
            h_fehler="design.py herkunft endete mit $h_rc"
        fi
    else
        h_fehler="tools/design.py oder python3 fehlt"
    fi
    for n in "${sich_namen[@]}"; do
        if [ -z "${sich_art[$n]+x}" ]; then
            sich_art["$n"]="unklar"
            sich_grund["$n"]="Herkunft nicht bestimmbar (${h_fehler:-keine Zeile in der erwarteten Form})"
        fi
    done
fi
oldest=""
[ "${#sich_namen[@]}" -gt 0 ] && oldest="$sich_basis/${sich_namen[0]}"
# fastfetch.py legt alpe-logo.txt bei jeder Anpassung an, dieses Skript nimmt es weg –
# solange es da ist, gilt fastfetch als von Alpe angepasst. Nur dann kommen die eigenen Sicherungen von fastfetch.py
# (config.json*.vor-alpe, Stand vor Alpe) zurück, und sie gehen dem Ordner programme/fastfetch der ältesten
# design-sicherung vor (die entstand erst nach install.sh und hält schon die Fassung von Alpe). Festgestellt, bevor
# --alles den Ordner leert.
# Gibt es dabei keine Sicherung von fastfetch.py (auch keine mit Zeitstempel,
# config.json*.vor-alpe-*), hatte fastfetch vor Alpe keine Einstellung – fastfetch.py legte config.jsonc neu an. Dann
# wird programme/fastfetch der Sicherung übergangen (schon die Fassung von Alpe) und die config.jsonc von Alpe entfernt.
# ff_fertig: alpe-logo.txt ist weg, aber fastfetch war von Alpe angepasst – ein früherer Lauf hat es zurückgestellt. Was
# jetzt da ist, bleibt; programme/fastfetch der Sicherung brächte die Fassung von Alpe wieder.
ff_vor=()
ff_ohne=0
ff_fertig=0
if [ -e "$CONFIG/fastfetch/alpe-logo.txt" ]; then
    for b in "$CONFIG"/fastfetch/config.json*.vor-alpe; do [ -f "$b" ] && ff_vor+=("$b"); done
    ff_ohne=1
    for b in "$CONFIG"/fastfetch/config.json*.vor-alpe*; do [ -e "$b" ] && ff_ohne=0; done
else
    for b in "$CONFIG"/fastfetch/config.json*.vor-alpe "$oldest"/programme/fastfetch/alpe-logo.txt; do
        [ -f "$b" ] && ff_fertig=1
    done
fi
# Wo frühere Fassungen von fastfetch liegen. Ohne alpe-logo.txt entstand programme/fastfetch vor fastfetch.py: Wer das
# Design vor «alpe einrichten» einspielte, hat seine eigene Fassung dort, und .vor-alpe hält die des Designs.
ff_fassungen() {
    local b
    for b in "$CONFIG"/fastfetch/config.json*.vor-alpe "$oldest"/programme/fastfetch; do
        [ -e "$b" ] && [ ! -e "$b/alpe-logo.txt" ] || continue
        [ "$1" = ordner ] && [ ! -d "$b" ] && continue
        say "   frühere Fassung, falls Dir Deine Einstellung fehlt: ${b/#"$HOME"/\~}"
    done
}

# ---------------------------------------------------------------- Oberfläche
if kde; then
    bold "KDE Plasma"
    # Hier nur zurückschalten (ab der nächsten Anmeldung); Alpe anhalten und Plasma starten erst am Schluss
    # (kde-sitzung.sh plasma-jetzt) – vorher endete ein Terminal aus dem Starter samt Skript, bevor etwas zurückgespielt war
    # alpe-namen-ausnahme: umzug-ende – «DMS erkannt»
    # «aus» stellt bei «DMS erkannt» den Zustand vor «alpe kde ein» wieder her – im Probelauf genannt
    # «aus» stellt nur bei zu10=nein wieder her, und nur, was bekannt ist
    if [ "$CHECK" = 1 ] && [ -f "$CONFIG/alpe/kde-vorher" ]; then
        kv="$(grep -E '^(dms\.service|plasmashell)=' "$CONFIG/alpe/kde-vorher" | tr '\n' ' ')"
        if [ "$zu_10" = 0 ] && grep -qx 'zu10=nein' "$CONFIG/alpe/kde-vorher"; then
            say "Zustand vor «alpe kde ein» (~/.config/alpe/kde-vorher): $kv– «kde-sitzung.sh aus» stellt wieder her, was"
            say "davon bekannt ist («unbekannt»: wie bisher – plasmashell wieder zugelassen, dms.service nicht angefasst)"
        else
            say "Zustand vor «alpe kde ein» (~/.config/alpe/kde-vorher): $kv– gehört bei «ein» oder jetzt zu Alpe 1.0, nicht wiederhergestellt"
        fi
        say "(die Datei nennt der Probelauf unten als Sicherung; der Lauf entfernt sie schon hier, wenn «aus» gelingt)"
    fi
    # alpe-namen-ausnahme: umzug-ende
    # Vormerken, dass dieser Abschnitt läuft: nach einem Abbruch gilt KDE auch beim nächsten Lauf auf einer Textkonsole
    if [ "$CHECK" = 0 ] && [ -d "$CONFIG/alpe" ]; then
        grep -qsx entfernen "$nach_ein" || printf 'entfernen\n' >>"$nach_ein"
    fi
    if [ -f "$HERE/tools/kde-sitzung.sh" ]; then
        k_rc=0
        run bash "$HERE/tools/kde-sitzung.sh" aus | sed 's/^/   /' || k_rc=$?
        if [ "$k_rc" = 3 ]; then
            say "alpe entfernen hält hier an: Alpe stellt weiterhin die Oberfläche, sonst ist nichts entfernt."
            exit 1
        fi
        [ "$k_rc" = 0 ] || kde_fehler=1
    fi
    [ -f "$HERE/tools/lockscreen.sh" ] && run bash "$HERE/tools/lockscreen.sh" use kde | sed 's/^/   /'
elif [ -f "$CONFIG/alpe/kde-vorher" ]; then
    # Ausserhalb von KDE stellt nichts den Zustand wieder her – die Datei bleibt (auch mit --alles)
    say "bleibt: ~/.config/alpe/kde-vorher – Zustand vor «alpe kde ein»; in einer KDE-Sitzung mit «alpe kde aus» wiederherstellen"
fi
# Was «alpe einrichten» unter Hyprland angelegt hat, nimmt sein Rückweg zurück – erst die Zeilen mit
# Marke in hyprland.lua, dann die eigenen, unveränderten Dateien unter ~/.config/hypr/alpe, die nichts mehr lädt; die
# Sicherung bleibt. Vor allem, was ~/.config/hypr prüft, und vor dem Leeren von ~/.config/alpe (dort liegt das Protokoll).
# Hält der Rückweg an (oder fehlt er), bleibt ~/.config/alpe samt Protokoll, auch mit --alles.
hypr_rueck_offen=0
if [ -f "$CONFIG/alpe/hypr-einrichten.json" ]; then
    bold "Hyprland – Einrichtung durch «alpe einrichten»"
    if [ -f "$HERE/tools/hypr_einrichten.py" ] && command -v python3 >/dev/null 2>&1; then
        h_args=(--zurueck)
        [ "$CHECK" = 1 ] && h_args+=(--check)
        h_rc=0
        h_aus="$(python3 -W ignore "$HERE/tools/hypr_einrichten.py" "${h_args[@]}" 2>&1)" || h_rc=$?
        [ -n "$h_aus" ] && printf '%s\n' "$h_aus" | sed 's/^/   /'
        # Mit --alles gehen auch die Teile, die der Rückweg als geändert stehen lässt
        if [ "$h_rc" = 0 ] && [ "$ALL" = 1 ] && [[ $h_aus == *"bleibt (seit dem Anlegen geändert)"* ]]; then
            say "mit --alles gehen auch die geänderten Teile unter ~/.config/hypr/alpe (Einstellungen von Alpe), sobald"
            say "nichts sie mehr einbindet (unten, «Alles übrige»)."
        fi
        if [ "$h_rc" != 0 ]; then
            hypr_rueck_offen=1
            say "Rückweg angehalten (Rückgabewert $h_rc) – ~/.config/alpe bleibt samt Protokoll; danach nochmals «alpe entfernen»."
        elif [ "$CHECK" = 1 ]; then
            while IFS= read -r z; do
                case "$z" in
                    *"würde entfernen: ~/"*) z="${z#*würde entfernen: \~/}"; hypr_weg_dateien+=("$HOME/$z") ;;
                    *"würde entfernen – Zeile: "*) hypr_weg_zeilen+=("${z#*würde entfernen – Zeile: }") ;;
                esac
            done <<<"$h_aus"
        fi
    else
        hypr_rueck_offen=1
        say "Rückweg nicht möglich (tools/hypr_einrichten.py oder python3 fehlt) – ~/.config/alpe bleibt samt Protokoll."
    fi
fi
# alpe.service aus, unter KDE und Hyprland. «disable» entfernt alle Verweise auf die Unit, auch den
# in hyprland-session.target.wants von «alpe-dienst systemd enable» (man systemctl, «disable»). Angehalten wird sie erst
# ganz am Schluss: Programme aus dem Starter der Shell (etwa das Terminal, in dem dieses Skript läuft) liegen in ihrer
# Kontrollgruppe und endeten mit ihr.
# Nur wenn es die Unit gibt (sie kommt mit dem Paket; eine Einrichtung aus 1.0 hat sie nicht) – lesende Abfrage, auch
# unter --check. LoadState und ActiveState zusammen; eine maskierte oder nicht mehr gefundene Unit, die noch
# läuft, wird am Schluss trotzdem angehalten (ausschalten lässt sie sich nicht); ohne Antwort (Benutzerbus) eine eigene
# Meldung.
unit=0
zustand="$("$SYSTEMCTL" --user show -p LoadState -p ActiveState alpe.service 2>/dev/null)"
load="$(printf '%s\n' "$zustand" | sed -n 's/^LoadState=//p')"
aktiv="$(printf '%s\n' "$zustand" | sed -n 's/^ActiveState=//p')"
if [ -z "$load" ]; then
    say "Zustand von alpe.service nicht lesbar (Benutzerbus?) – von Hand: systemctl --user disable --now alpe.service"
elif [ "$load" = loaded ]; then
    unit=1
    if run "$SYSTEMCTL" --user disable alpe.service 2>/dev/null; then
        [ "$CHECK" = 1 ] || say "alpe.service ausgeschaltet (startet nicht mehr mit der Sitzung)"
    else
        say "alpe.service nicht ausgeschaltet – von Hand: systemctl --user disable alpe.service"
    fi
else
    case "$aktiv" in
        active|activating|reloading|deactivating|refreshing)
            unit=1
            say "alpe.service ist «$load», läuft aber noch – wird am Schluss angehalten" ;;
        *) say "alpe.service gibt es hier nicht – nichts auszuschalten" ;;
    esac
fi
[ -f "$HERE/tools/kopfleiste.py" ] && run python3 "$HERE/tools/kopfleiste.py" aus | sed 's/^/   /'
# Marke von «alpe einrichten» («schon eingerichtet»): eine neue Einrichtung setzt die schlanke Kopfleiste wieder
[ "$CHECK" = 1 ] || rm -f "$CONFIG/alpe/kopfleiste-eingerichtet-1.1"

# ---------------------------------------------------------------- Einstellungen von vorher
# «alpe entfernen» schreibt nie in die Ordner von DMS. Die
# Einstellungen der Shell von vor dem Design (settings.json, plugin_settings.json, session.json) kommen nur aus der ältesten
# Sicherung mit Marke (design.py herkunft «1.1») nach ~/.config/alpe bzw. ~/.local/state/alpe zurück, und nur, wenn keine
# unklare Sicherung älter ist (dann ist der Stand von vor dem Design nicht sicher). Aus einer unklaren
# Sicherung kommt nichts zurück; genannt werden je Datei der Ort und der Handgriff. Die vorige Fassung bleibt
# als <Datei>.vor-entfernen-<Zeit>.alpe-backup liegen (nur wenn sie sich unterscheidet; exklusiv angelegt; ein gleicher
# Rest eines abgebrochenen Laufs wird wiederverwendet), geschrieben wird über eine Temp-Datei im Zielordner und mv; Reste
# .alpe-entfernen.* in diesen zwei Ordnern räumt der nächste Lauf weg. Rückweg: die Sicherung zurückkopieren bzw. – gab
# es die Datei vorher nicht – die zurückgespielte Datei entfernen. Der Probelauf nennt dieselben Zeilen «zurück:»,
# «unverändert:» und «nicht zurückgespielt:» wie der Lauf.
zurueck_fehler=0
abbruchstelle() {
    if [ "${ALPE_ENTFERNEN_ABBRUCH:-}" = "$1" ]; then
        printf 'Abbruch (Test) an «%s»\n' "$1" >&2
        exit 9
    fi
}
zurueck_datei() {   # QUELLE ZIEL – eine Datei aus einer Sicherung mit Marke zurück
    local q="$1" z="$2" d="${2%/*}" a="${2/#"$HOME"/\~}" qa="${1/#"$HOME"/\~}" s="" t n
    [ -f "$q" ] || return 0
    # Der Handgriff muss so gehen, wie er dasteht
    if [ -L "$d" ]; then
        say "nicht zurückgespielt: $a – der Ordner ${d/#"$HOME"/\~} ist ein Verweis; von Hand: cp $qa $a"
        return 0
    fi
    if [ ! -d "$d" ]; then
        say "nicht zurückgespielt: $a – der Ordner fehlt; von Hand: mkdir -p ${d/#"$HOME"/\~} und cp $qa $a"
        return 0
    fi
    if [ -L "$z" ] || { [ -e "$z" ] && [ ! -f "$z" ]; }; then
        say "nicht zurückgespielt: $a – keine gewöhnliche Datei (Verweis?); von Hand: cp $qa $a"
        return 0
    fi
    if [ -f "$z" ] && cmp -s -- "$q" "$z"; then
        say "unverändert: $a (gleich der Sicherung $qa)"
        return 0
    fi
    if [ -f "$z" ]; then
        for n in "$z".vor-entfernen-*.alpe-backup; do
            [ -f "$n" ] && [ ! -L "$n" ] && cmp -s -- "$n" "$z" && s="$n"
        done
        say "zurück: $a (aus $qa; die vorige Fassung bleibt als $a.vor-entfernen-<Zeit>.alpe-backup – Rückweg: sie zurückkopieren)"
    else
        say "zurück: $a (aus $qa; vorher gab es die Datei nicht – Rückweg: sie entfernen)"
    fi
    [ "$CHECK" = 1 ] && return 0
    if [ -f "$z" ] && [ -n "$s" ]; then
        say "   vorige Fassung schon gesichert (abgebrochener Lauf): ${s/#"$HOME"/\~}"
    elif [ -f "$z" ]; then
        s="$z.vor-entfernen-$(date '+%Y%m%d-%H%M%S').alpe-backup"
        n=2
        while [ -e "$s" ] || [ -L "$s" ]; do
            s="$z.vor-entfernen-$(date '+%Y%m%d-%H%M%S')-$n.alpe-backup"; n=$((n + 1))
        done
        if ! t="$(mktemp "$d/.alpe-entfernen.XXXXXX")" || ! cp -p -- "$z" "$t"; then
            [ -n "${t:-}" ] && rm -f -- "$t"
            say "FEHLER: vorige Fassung von $a nicht gesichert – die Datei bleibt, wie sie ist"
            zurueck_fehler=1; return 1
        fi
        abbruchstelle "sicherung:${z##*/}"
        # exklusiv: ln legt die Sicherung nur an, wenn es den Namen noch nicht gibt
        if ! ln -- "$t" "$s" 2>/dev/null; then
            rm -f -- "$t"
            say "FEHLER: Sicherung ${s/#"$HOME"/\~} nicht angelegt – $a bleibt, wie sie ist"
            zurueck_fehler=1; return 1
        fi
        abbruchstelle "verweis:${z##*/}"      # Sicherung da, Temp-Datei noch ein zweiter Name derselben Datei
        rm -f -- "$t"
        say "   vorige Fassung gesichert: ${s/#"$HOME"/\~}"
    fi
    if ! t="$(mktemp "$d/.alpe-entfernen.XXXXXX")" || ! cp -p -- "$q" "$t"; then
        [ -n "${t:-}" ] && rm -f -- "$t"
        say "FEHLER: $a nicht zurückgespielt (Temp-Datei)"
        zurueck_fehler=1; return 1
    fi
    abbruchstelle "ziel:${z##*/}"
    if ! mv -f -- "$t" "$z"; then
        rm -f -- "$t"
        say "FEHLER: $a nicht zurückgespielt (mv)"
        zurueck_fehler=1; return 1
    fi
}
# je Datei einer Sicherung ORDNER der Handgriff nach ~/.config/alpe bzw. ~/.local/state/alpe
handgriffe() {
    local o="$1" oa="${1/#"$HOME"/\~}" f
    for f in settings.json plugin_settings.json; do
        [ -f "$o/$f" ] && say "   cp $oa/$f ${CONFIG/#"$HOME"/\~}/alpe/$f (überschreibt die Datei dort)"
    done
    [ -f "$o/session.json" ] && say "   cp $oa/session.json ${STATE/#"$HOME"/\~}/alpe/session.json (überschreibt die Datei dort)"
    return 0
}
hat_einstellungen() {
    local f
    for f in settings.json plugin_settings.json session.json; do [ -f "$1/$f" ] && return 0; done
    return 1
}
einstellungen_zurueck() {
    local n d r alt11="" sperre="" sb="${sich_basis/#"$HOME"/\~}"
    # Reste eines abgebrochenen Laufs – nur in den Ordnern, in die dieser Schritt schreibt, und nicht hinter
    # einem Verweis (dort schreibt zurueck_datei nie)
    for d in "$CONFIG/alpe" "$STATE/alpe"; do
        [ -d "$d" ] && [ ! -L "$d" ] || continue
        for r in "$d"/.alpe-entfernen.*; do
            [ -f "$r" ] && [ ! -L "$r" ] || continue
            if [ "$CHECK" = 1 ]; then
                say "würde wegräumen: ${r/#"$HOME"/\~} (Rest eines abgebrochenen «alpe entfernen»)"
            else
                rm -f -- "$r" && say "weggeräumt: ${r/#"$HOME"/\~} (Rest eines abgebrochenen «alpe entfernen»)"
            fi
        done
    done
    for n in "${sich_namen[@]}"; do
        if [ "${sich_art[$n]}" = 1.1 ]; then
            [ -z "$alt11" ] && alt11="$sich_basis/$n"
            continue
        fi
        if [ -n "$alt11" ]; then
            # Jünger als die älteste Sicherung mit Marke – nicht der Stand von vor dem
            # Design; kein Handgriff, der die zurückgespielte Fassung überschriebe
            hat_einstellungen "$sich_basis/$n" && say "nicht zurückgespielt: Sicherung $sb/$n – Herkunft unklar (${sich_grund[$n]}); jünger als $sb/${alt11##*/}, also nicht der Stand von vor dem Design – nichts zu tun"
            continue
        fi
        [ -z "$sperre" ] && sperre="$n"
        hat_einstellungen "$sich_basis/$n" || continue
        say "nicht zurückgespielt: Sicherung $sb/$n – Herkunft unklar (${sich_grund[$n]}). Gehört sie zu Alpe 1.1 und zum Stand von vor dem Design, von Hand:"
        handgriffe "$sich_basis/$n"
        say "   Stammt sie von Alpe 1.0, sind es Einstellungen von DMS: nach ${CONFIG/#"$HOME"/\~}/dms/ bzw. ${STATE/#"$HOME"/\~}/dms/ nur, wenn DMS wie vor Alpe aussehen soll."
    done
    [ -n "$alt11" ] || return 0
    if [ -n "$sperre" ]; then
        # Die sperrende Sicherung selbst nennen, und für die gesperrte mit Marke der Handgriff je Datei
        say "nicht zurückgespielt aus $sb/${alt11##*/}: die ältere Sicherung $sb/$sperre ist unklar (${sich_grund[$sperre]}) – der Stand von vor dem Design ist nicht sicher. Gehört $sb/${alt11##*/} zum Stand von vor dem Design, von Hand:"
        handgriffe "$alt11"
        return 0
    fi
    zurueck_datei "$alt11/settings.json" "$CONFIG/alpe/settings.json"
    zurueck_datei "$alt11/plugin_settings.json" "$CONFIG/alpe/plugin_settings.json"
    zurueck_datei "$alt11/session.json" "$STATE/alpe/session.json"
}
# Was hier ersetzt oder geleert wird, kann seit der Installation eigene Änderungen tragen. Die bisherige Fassung bleibt
# darum daneben als <Name>.vor-entfernen-<Zeit>.alpe-backup, ausser sie gleicht QUELLE oder einer früheren Kopie. Bei
# einem Verweis wird der Inhalt kopiert. Rückgabe 1: Die Kopie gelang nicht, dann bleibt PFAD, wie er ist.
vorige_behalten() {   # PFAD [QUELLE]
    local z="$1" q="${2:-}" a="${1/#"$HOME"/\~}" s t n=2 basis
    [ -e "$z" ] || return 0
    if [ -d "$z" ]; then
        [ -r "$z" ] && [ -z "$(ls -A -- "$z")" ] && return 0
        gleich() { [ -d "$1" ] && diff -rq --no-dereference -- "$1/" "$z/" >/dev/null 2>&1; }
    else
        gleich() { [ -f "$1" ] && cmp -s -- "$1" "$z"; }
    fi
    [ -n "$q" ] && gleich "$q" && return 0
    for s in "$z".vor-entfernen-*.alpe-backup; do gleich "$s" && return 0; done
    if [ "$CHECK" = 1 ]; then say "würde sichern: $a als $a.vor-entfernen-<Zeit>.alpe-backup"; return 0; fi
    basis="$z.vor-entfernen-$(date '+%Y%m%d-%H%M%S')"; s="$basis.alpe-backup"
    while [ -e "$s" ] || [ -L "$s" ]; do s="$basis-$n.alpe-backup"; n=$((n + 1)); done
    # erst unter einem Namen, der eine abgebrochene Kopie erkennen lässt; aufgeräumt wird nur, was dieser Lauf anlegte.
    # mv eines Ordners und ln scheitern, wenn ein gleichzeitiger Lauf den Namen inzwischen vergab; mv nur für
    # Dateisysteme ohne harte Verweise
    t="${s%.alpe-backup}.unvollstaendig"
    if ! mkdir -- "$t" 2>/dev/null; then t=""; fi
    if [ -z "$t" ] || ! { if [ -d "$z" ]; then cp -a -- "$z/." "$t/"; else cp -pL -- "$z" "$t/kopie"; fi; } \
        || ! { if [ -d "$z" ]; then mv -T -- "$t" "$s"; else { ln -T -- "$t/kopie" "$s" 2>/dev/null || mv -T --update=none-fail -- "$t/kopie" "$s"; } && rm -rf -- "$t"; fi; }; then
        [ -n "$t" ] && rm -rf -- "$t"
        say "FEHLER: vorige Fassung von $a nicht gesichert – sie bleibt, wie sie ist"
        zurueck_fehler=1; return 1
    fi
    say "vorige Fassung gesichert: ${s/#"$HOME"/\~}"
}
nicht_zurueck() {   # ZIEL QUELLE
    say "FEHLER: ${1/#"$HOME"/\~} nicht zurückgespielt – die Sicherung liegt in ${2/#"$HOME"/\~}"
    zurueck_fehler=1
}
ff_kopie=1   # 0: Kopie oder Zurückspielen von fastfetch gelang nicht, dann bleibt alpe-logo.txt
bold "Einstellungen von vor Alpe"
for b in "$CONFIG"/*.vor-entfernen-*.unvollstaendig "$CONFIG"/hypr/*.vor-entfernen-*.unvollstaendig; do
    [ -e "$b" ] && say "unvollständige Kopie eines abgebrochenen Laufs, kann weg: ${b/#"$HOME"/\~}"
done
if [ -n "$oldest" ]; then
    say "älteste Sicherung: ${oldest/#"$HOME"/\~}"
    for f in kwinrc kwinrulesrc kdeglobals kscreenlockerrc; do
        [ -f "$oldest/$f" ] && vorige_behalten "$CONFIG/$f" "$oldest/$f" || continue
        if run cp "$oldest/$f" "$CONFIG/$f"; then say "zurück: $f"; else nicht_zurueck "$CONFIG/$f" "$oldest/$f"; fi
    done
    # Die Einstellungen der Shell nur aus einer Sicherung mit Marke nach ~/.config/alpe bzw.
    # ~/.local/state/alpe (oben, einstellungen_zurueck) – mit --alles nicht (diese Ordner gehen ohnehin)
    [ "$ALL" = 0 ] && einstellungen_zurueck
    if [ -f "$oldest/hyprlock.conf" ] && vorige_behalten "$CONFIG/hypr/hyprlock.conf" "$oldest/hyprlock.conf"; then
        if run mkdir -p "$CONFIG/hypr" && run cp "$oldest/hyprlock.conf" "$CONFIG/hypr/hyprlock.conf"; then say "zurück: hypr/hyprlock.conf"
        else nicht_zurueck "$CONFIG/hypr/hyprlock.conf" "$oldest/hyprlock.conf"; fi
    fi
    for app in kitty fastfetch; do
        if [ "$app" = fastfetch ] && [ "${#ff_vor[@]}" -gt 0 ]; then
            # Die Sicherung von vor Alpe geht vor (unten); der Ordner bleibt, auch mit --alles
            if [ -d "$oldest/programme/$app" ]; then
                say "fastfetch: programme/fastfetch der Sicherung übergangen – die eigene Sicherung von vor Alpe geht vor"
                ff_fassungen ordner
            fi
        elif [ "$app" = fastfetch ] && [ "$ff_ohne" = 1 ]; then
            # fastfetch hatte vor Alpe keine Einstellung (unten)
            [ -d "$oldest/programme/$app" ] && say "fastfetch: programme/fastfetch der Sicherung übergangen – fastfetch hatte vor Alpe keine Einstellung"
        elif [ "$app" = fastfetch ] && [ "$ff_fertig" = 1 ]; then
            say "fastfetch: schon von einem früheren Lauf zurückgestellt – bleibt, wie es ist"
            ff_fassungen alle
        elif [ -d "$oldest/programme/$app" ]; then
            # Sicherungen im Ordner bleiben (leeren) und werden nicht überschrieben (--update=none)
            vorige_behalten "$CONFIG/$app" "$oldest/programme/$app" || { [ "$app" = fastfetch ] && ff_kopie=0; continue; }
            leeren "$CONFIG/$app"
            if run mkdir -p "$CONFIG/$app" && run cp -r --update=none -- "$oldest/programme/$app/." "$CONFIG/$app/"; then say "zurück: $app"
            else nicht_zurueck "$CONFIG/$app" "$oldest/programme/$app"; fi
        elif [ "$ALL" = 1 ]; then
            # kam erst mit dem Design; Sicherungen darin (fastfetch/config.json*.vor-alpe) bleiben, unten
            # spielt die Schleife sie zurück
            vorige_behalten "$CONFIG/$app" || { [ "$app" = fastfetch ] && ff_kopie=0; continue; }
            leeren "$CONFIG/$app"
        fi
    done
else
    say "keine Sicherung gefunden (Design nie eingespielt) – KDE-Dateien bleiben, wie sie sind"
fi
if kde; then
    # Nach dem Zurückspielen: die Sicherung entstand erst nach install.sh (Titelleisten-Regel, Sperre beim Start)
    kwrite --file kscreenlockerrc --group Daemon --key LockOnStart --delete
    # Merker von shell/scripts/alpe-startsperre.sh – ohne LockOnStart gibt es nichts wieder einzustellen
    if [ -f "$STATE/alpe/startsperre-ausgesetzt" ]; then run rm -f "$STATE/alpe/startsperre-ausgesetzt"; fi
    if [ -f "$SHELL_DIR/scripts/alpe-kwin.py" ]; then
        run env ALPE_SHELL_DIR="$SHELL_DIR" python3 "$HERE/tools/titelleisten.py" an | sed 's/^/   /'
        # nimmt bei Erfolg auch die Marke kuerzel-eingerichtet von «alpe einrichten» weg
        run env ALPE_SHELL_DIR="$SHELL_DIR" python3 "$HERE/tools/kuerzel.py" zurueck --abmelden || kuerzel_fehler=1
        # Marke von «alpe einrichten» («schon eingerichtet»): zurückgenommen, eine neue Einrichtung setzt die Regel wieder
        [ "$CHECK" = 1 ] || rm -f "$CONFIG/alpe/titelleisten-eingerichtet-1.1"
    fi
    command -v "$QDBUS" >/dev/null && run "$QDBUS" org.kde.KWin /KWin reconfigure >/dev/null 2>&1
    # KDE ist zurückgestellt – auch die Vormerkung von «kde-sitzung.sh aus» für ein späteres «ein» braucht es nicht mehr
    [ "$CHECK" = 1 ] || rm -f "$nach_ein"
fi
# fastfetch.py legt vor dem Umbau eine eigene Sicherung an. Zurückkopieren statt verschieben –
# die Sicherung bleibt bytegleich liegen. Nur, solange alpe-logo.txt da war (oben) – ein zweiter Lauf spielt
# nicht erneut zurück und lässt spätere Änderungen stehen.
# Die bisherige Fassung bleibt als Kopie des ganzen Ordners daneben. Ist config.jsonc ein Verweis, geht der Verweis
# (--remove-destination); die Datei dahinter bleibt unberührt.
if [ "${#ff_vor[@]}" -gt 0 ] || [ "$ff_ohne" = 1 ]; then
    vorige_behalten "$CONFIG/fastfetch" || { ff_kopie=0; ff_vor=(); ff_ohne=0; }
fi
for b in "${ff_vor[@]}"; do
    if run cp -p --remove-destination -- "$b" "${b%.vor-alpe}"; then say "zurück: fastfetch/$(basename "${b%.vor-alpe}")"
    else nicht_zurueck "${b%.vor-alpe}" "$b"; ff_kopie=0; fi   # alpe-logo.txt bleibt, der nächste Lauf versucht es nochmals
done
# Ohne Einstellung von vor Alpe geht die von fastfetch.py neu angelegte config.jsonc, und der Ordner, wenn er
# danach leer ist (fastfetch.py legte ihn an)
if [ "$ff_ohne" = 1 ]; then
    say "fastfetch hatte vor Alpe keine Einstellung – die config.jsonc von Alpe geht"
    gone "$CONFIG/fastfetch/config.jsonc"
fi
[ "$ff_kopie" = 0 ] || gone "$CONFIG/fastfetch/alpe-logo.txt"
if [ "$ff_ohne" = 1 ] && [ "$CHECK" = 0 ] && rmdir "$CONFIG/fastfetch" 2>/dev/null; then
    say "entfernt: leerer Ordner ~/.config/fastfetch"
fi

# ---------------------------------------------------------------- Start der Shell
bold "Start der Shell"
# alpe-namen-ausnahme: umzug-ende – Umlenkung von 1.0 an der Unit von 1.0 (bootstrap.sh --undo) und Drop-ins, die
# install.sh/backend.sh von 1.0 dort anlegten
# bootstrap.sh --undo hält an, solange ein Umzug offen ist (4), und lässt fremde Dateien stehen
# (1) – dann entfernt entfernen.sh seinen Drop-in nicht selbst, sondern nennt den Stand (kein halber Stand). Im Probelauf
# zeigt «--undo --check», was es täte.
boot_rc=0; entfernen_halb=0
if [ -f "$HERE/bootstrap.sh" ]; then
    boot_args=(--undo)
    [ "$CHECK" = 1 ] && boot_args+=(--check)
    boot_aus="$(bash "$HERE/bootstrap.sh" "${boot_args[@]}" 2>&1)" || boot_rc=$?
    [ -n "$boot_aus" ] && printf '%s\n' "$boot_aus" | sed 's/^/   /'
fi
if [ "$boot_rc" != 0 ]; then
    # Was bleibt, nennt bootstrap.sh selbst (oben)
    say "bootstrap.sh --undo endete mit $boot_rc – was bleibt, steht oben; erst den Umzug zu Ende bringen bzw. die"
    say "genannten Dateien von Hand prüfen, dann nochmals «alpe entfernen»"
    entfernen_halb=1
elif [ ! -f "$HERE/bootstrap.sh" ] && { [ -e "$CONFIG/systemd/user/dms.service.d/alpe.conf" ] || [ -L "$CONFIG/systemd/user/dms.service.d/alpe.conf" ]; }; then
    # Ohne bootstrap.sh (Paket unter
    # /usr/share/alpe) wird die Umlenkung von 1.0 nur genannt; dann endet entfernen.sh mit 1 und
    # sagt am Schluss, was liegen blieb
    say "bleibt: ~/.config/systemd/user/dms.service.d/alpe.conf (Umlenkung von Alpe 1.0) – nach dem Umzug von Hand prüfen"
    entfernen_halb=1
fi
gone "$CONFIG/systemd/user/dms.service.d/zz-alpe-name.conf" "$CONFIG/systemd/user/dms.service.d/zz-alpe-backend.conf"
# Im Probelauf nichts entfernen, auch keinen leeren Ordner
[ "$CHECK" = 1 ] || rmdir "$CONFIG/systemd/user/dms.service.d" 2>/dev/null
# alpe-namen-ausnahme: umzug-ende
# Den Drop-in von «alpe entwicklung ein» zurücknehmen – nur mit dessen Kopfzeile (wie
# ENTW_KOPF in tools/alpe); sonst zeigte alpe.service nach dem Entfernen von ~/.local/lib/alpe ins Leere. Ein fremder
# entwicklung.conf bleibt und wird genannt. daemon-reload folgt am Ende dieses Abschnitts.
entw_dropin="$CONFIG/systemd/user/alpe.service.d/entwicklung.conf"
ENTW_KOPF="# Angelegt von «alpe entwicklung ein», entfernt von «alpe entwicklung aus» (Alpe)"
# bis 1.1.0-rc.1 stand in der Klammer noch mehr – es zählt der Anfang
if [ -f "$entw_dropin" ] && [ ! -L "$entw_dropin" ] && [[ $(head -1 "$entw_dropin") == "${ENTW_KOPF%)}"* ]]; then
    gone "$entw_dropin"
    [ "$CHECK" = 1 ] || rmdir "$CONFIG/systemd/user/alpe.service.d" 2>/dev/null
elif [ -e "$entw_dropin" ] || [ -L "$entw_dropin" ]; then
    say "bleibt: ${entw_dropin/#"$HOME"/\~} (stammt nicht von «alpe entwicklung ein»)"
fi
# hyprland-session.target schreibt der Dienst für Hyprland vor 0.57 selbst
# (core/internal/config/hyprland_session_target.go). Weg nur, wenn die Datei genau einer seiner Fassungen gleicht,
# ausser alpe.service nichts die Unit mehr will und sie entweder nur ein mitgeliefertes Ziel verdeckt (Ordner wie
# packagedHyprlandSessionTargetDirs im Dienst; Tests setzen ALPE_SYSTEMD_PAKETORDNER) oder keine eigene Hyprland-Datei
# sie mehr startet (eine hyprland.lua, wie sie der Dienst früher mit «setup» schrieb, tut das und bleibt liegen). Der
# leere Ordner .wants geht mit. Sonst bleibt beides und wird genannt.
ziel="$CONFIG/systemd/user/hyprland-session.target"
mitgeliefert=0
IFS=: read -ra paketordner <<<"${ALPE_SYSTEMD_PAKETORDNER:-/usr/lib/systemd/user:/usr/local/lib/systemd/user}"
for p in "${paketordner[@]}"; do [ -n "$p" ] && [ -f "$p/hyprland-session.target" ] && mitgeliefert=1; done
startet=()
if [ "$mitgeliefert" = 0 ]; then
    while IFS= read -r z; do
        f="${z%%:*}"; f="${f/#"$HOME"/\~}"
        [[ " ${startet[*]} " == *" $f "* ]] || startet+=("$f")
    done < <(hypr_zeilen 'hyprland-session\.target')
fi
andere=()
if [ -d "$ziel.wants" ]; then
    for p in "$ziel.wants"/* "$ziel.wants"/.[!.]*; do
        [ -e "$p" ] || [ -L "$p" ] || continue
        [ "${p##*/}" = alpe.service ] || andere+=("${p##*/}")
    done
fi
eigenes_ziel() {
    local f
    for f in 'BindsTo=graphical-session.target\nWants=graphical-session-pre.target\nAfter=graphical-session-pre.target\nPropagatesStopTo=graphical-session.target' \
             'Requires=graphical-session.target\nAfter=graphical-session.target' \
             'BindsTo=graphical-session.target\nBefore=graphical-session.target\nWants=graphical-session-pre.target\nAfter=graphical-session-pre.target'; do
        cmp -s "$ziel" <(printf "[Unit]\nDescription=Hyprland Session Target\n$f\n") && return 0
    done
    return 1
}
if [ "${#andere[@]}" -gt 0 ]; then
    say "bleibt: ~/.config/systemd/user/hyprland-session.target – gewünscht von: ${andere[*]}"
elif [ -e "$ziel" ] || [ -d "$ziel.wants" ]; then
    if [ -d "$ziel.wants" ]; then
        if [ "$CHECK" = 1 ]; then say "würde: rmdir $ziel.wants"
        else rmdir "$ziel.wants" 2>/dev/null && say "entfernt: ~/.config/systemd/user/hyprland-session.target.wants (leer)"; fi
    fi
    if [ ! -e "$ziel" ]; then :
    elif [ "$CHECK" = 0 ] && [ -e "$ziel.wants" ]; then
        say "bleibt: ~/.config/systemd/user/hyprland-session.target – .wants nicht leer (alpe.service nicht ausgeschaltet?)"
    elif ! eigenes_ziel; then
        say "bleibt: ~/.config/systemd/user/hyprland-session.target (nicht die Fassung von Alpe)"
    elif [ "${#startet[@]}" -gt 0 ]; then
        say "bleibt: ~/.config/systemd/user/hyprland-session.target – gestartet von ${startet[*]}, Hyprland liefert hier keines mit"
    else
        gone "$ziel"
    fi
fi
run "$SYSTEMCTL" --user daemon-reload 2>/dev/null

# ---------------------------------------------------------------- Dateien
bold "Dateien von Alpe"
# alpe-namen-ausnahme: umzug-ende – Desktop-Eintrag, den install.sh von 1.0 anlegte
gone "$DATA/applications/dev.duxlabs.shell.desktop" "$DATA/plasma/shells/org.alpe.desktop"
# alpe-namen-ausnahme: umzug-ende
# Blieb der Start von 1.0 umgelenkt (oben), zeigt er womöglich auf den Bau unter
# ~/.local/lib/alpe (der Verweis von 1.0 unter ~/.local/bin, der Drop-in) – dann bleibt der Bau mit ihm, sonst zeigte
# beides ins Leere
if [ "$entfernen_halb" = 1 ] && { [ -e "$HOME/.local/lib/alpe" ] || [ -L "$HOME/.local/lib/alpe" ]; }; then
    say "bleibt: ~/.local/lib/alpe – der Start der Shell ist noch umgelenkt (oben) und kann darauf zeigen"
else
    gone "$HOME/.local/lib/alpe"
fi
# Liegt die Dateiliste von «get.sh --aus-quelle», bleibt
# ~/.local/share/alpe samt Liste – nur der Rückweg dort entfernt genau die installierten Dateien
if [ -f "$DATA/alpe/aus-quelle-dateien" ]; then
    say "bleibt: ${DATA/#"$HOME"/\~}/alpe (aus der Quelle installiert) – danach: get.sh --aus-quelle --zurueck"
else
    gone "$DATA/alpe"
fi
# alpe-namen-ausnahme: umzug-ende – Plugin-Ordner von DMS
# Alpe 1.0 legte seine Plugins in den Plugin-Ordner von DMS.
# Sie bleiben dort – «alpe entfernen» löscht nie in den Ordnern von DMS (ein gleichnamiges Plugin bei «DMS
# erkannt» gehört DMS, eine Kopie von 1.0 ist ein Merkmal von 1.0); bei einem Rechner «zu 1.0» werden sie genannt.
# Nach einem fertigen Umzug kann «alpe umzug aufraeumen» sie wegräumen, wenn sie unverändert sind (nach den IDs
# im Protokoll). Erkannt an der ID in plugin.json wie im Umzug (die erste «"id": "…"»), nur
# die Plugins, die 1.0 mitlieferte – dieselbe Liste wie PLUGIN_IDS_10 in tools/umzug.py (ein Test vergleicht beide).
PLUGIN_IDS_10=(alpeMeteoSwiss alpeRadar alpeSport)
if [ "$zu_10" = 1 ]; then
    for p in "$CONFIG"/dms/plugins/*/; do
        [ -f "$p/plugin.json" ] || continue
        pid="$(grep -m1 -oE '"id"[[:blank:]]*:[[:blank:]]*"[^"]*"' "$p/plugin.json" 2>/dev/null | sed -nE '1s/.*"([^"]*)"$/\1/p')"
        [[ " ${PLUGIN_IDS_10[*]} " == *" $pid "* ]] || continue
        say "bleibt: ${CONFIG/#"$HOME"/\~}/dms/plugins/$(basename "$p") (Plugin von Alpe 1.0, $pid) – nach einem fertigen Umzug kann «alpe umzug aufraeumen» es wegräumen, wenn es unverändert ist"
    done
fi
# alpe-namen-ausnahme: umzug-ende
if [ -L "$HOME/.local/bin/alpe" ]; then
    gone "$HOME/.local/bin/alpe"
    # Die Sicherung von install.sh zurückkopieren, sie bleibt liegen
    [ -e "$HOME/.local/bin/alpe.vorher" ] && run cp -a -- "$HOME/.local/bin/alpe.vorher" "$HOME/.local/bin/alpe" \
        && say "zurück: ~/.local/bin/alpe (die Sicherung alpe.vorher bleibt liegen)"
fi

if [ "$ALL" = 1 ]; then
    bold "Alles übrige"
    # «--alles» nimmt die Ordner von 1.1; Sicherungen darin bleiben (oben).
    # alpe-namen-ausnahme: umzug-ende – die Ordner von DMS
    # «--alles» leert die Ordner von DMS auch bei Alpe 1.0 bzw. dessen Resten nicht, sondern nennt sie – dort
    # liegen auch fremde Plugins, .repos und plugins.lock.json, die der Umzug stehen lässt; aufräumen, was der Umzug
    # übernommen hat, kann «alpe umzug aufraeumen».
    if [ "$zu_10" = 1 ]; then
        for d in "$CONFIG/dms" "$STATE/dms" "$CACHE/dms"; do
            { [ -e "$d" ] || [ -L "$d" ]; } || continue
            say "bleibt: ${d/#"$HOME"/\~} (Ordner von DMS mit Einstellungen von Alpe 1.0 – «alpe entfernen» löscht dort nichts; nach einem fertigen Umzug: «alpe umzug aufraeumen», sonst von Hand)"
        done
    else
        for d in "$CONFIG/dms" "$STATE/dms" "$CACHE/dms"; do
            { [ -e "$d" ] || [ -L "$d" ]; } || continue
            case "$dms_art" in
                dms) say "bleibt: ${d/#"$HOME"/\~} (DMS erkannt – gehört zu DMS, nicht zu Alpe)" ;;
                "?") say "bleibt: ${d/#"$HOME"/\~} (nicht zu bestimmen, ob von Alpe 1.0 – von Hand prüfen)" ;;
                *) say "bleibt: ${d/#"$HOME"/\~} (kein Merkmal von Alpe 1.0 – gehört zu DMS)" ;;
            esac
        done
    fi
    # ~/.config/alpe nur, wenn der Rückweg von «alpe einrichten» durch ist (sonst ginge sein Protokoll verloren)
    if [ "$hypr_rueck_offen" = 1 ]; then
        say "bleibt: ~/.config/alpe – Protokoll von «alpe einrichten» (Rückweg nicht abgeschlossen, oben)"
    else
        leeren "$CONFIG/alpe"
    fi
    for d in "$STATE/alpe" "$CACHE/alpe"; do leeren "$d"; done
    # alpe-namen-ausnahme: umzug-ende
    # ~/.config/hypr/alpe nur, wenn keine eigene Hyprland-Datei (ausser Sicherungen) sie noch einbindet – sonst fände
    # Hyprland beim nächsten Start die Teile nicht (eine hyprland.lua, wie sie der Dienst früher mit «setup» schrieb, holt
    # sie mit require("alpe.…"); den Befehl gibt es nicht mehr). Bleibt
    # der Ordner, nennt das Skript die älteste Sicherung der hyprland.lua (~/.config/hypr/.alpe-backups/<Zeitstempel>/
    # hyprland.lua, Zeitstempel sortierbar) zum Zurückspielen von Hand; es spielt sie nicht selbst zurück. Schrieb der
    # Dienst mehrmals, ist die älteste schon eine Fassung von Alpe – bindet sie selbst alpe ein, sagt das Skript das.
    if [ -e "$CONFIG/hypr/alpe" ]; then
        bindet=()
        while IFS= read -r z; do
            f="${z%%:*}"; f="${f/#"$HOME"/\~}"
            [[ " ${bindet[*]} " == *" $f "* ]] || bindet+=("$f")
        done < <(hypr_zeilen "(require[[:space:]]*\(?[[:space:]]*[\"']alpe[./]|source[[:space:]]*=.*hypr/alpe/)" \
                     --exclude-dir=alpe)
        if [ "${#bindet[@]}" -gt 0 ]; then
            say "bleibt: ~/.config/hypr/alpe – eingebunden von ${bindet[*]}"
            hl_alt=""
            for b in "$CONFIG"/hypr/.alpe-backups/*/hyprland.lua; do
                [ -f "$b" ] && { [ -z "$hl_alt" ] || [[ $b < $hl_alt ]]; } && hl_alt="$b"
            done
            if [ -n "$hl_alt" ]; then
                say "älteste Sicherung der hyprland.lua: ${hl_alt/#"$HOME"/\~}"
                if grep -qE "^[^#-]*(require[[:space:]]*\(?[[:space:]]*[\"']alpe[./]|source[[:space:]]*=.*hypr/alpe/)" "$hl_alt"; then
                    say "   (sie bindet selbst ~/.config/hypr/alpe ein – wohl schon eine Fassung von Alpe; dann bleibt der Ordner nötig)"
                fi
                say "zurückspielen von Hand: cp ${hl_alt/#"$HOME"/\~} ~/.config/hypr/hyprland.lua – danach nochmals «alpe entfernen --alles»"
            else
                say "keine Sicherung einer hyprland.lua unter ~/.config/hypr/.alpe-backups – die Einbindung von Hand entfernen"
            fi
        else
            leeren "$CONFIG/hypr/alpe"
        fi
    fi
    # Der Umzug hielt den Pfad der ältesten hyprland.lua vor Alpe im Protokoll fest
    # (unter den Sicherungen von 1.0) – nur nennen, nie zurückspielen; Sicherungen bleiben
    hl_10="$(python3 "$HERE/tools/umzug.py" --auskunft hyprland-sicherung 2>/dev/null)"
    case "$?" in
        0) say "älteste hyprland.lua vor Alpe (Sicherung, laut Umzug): $hl_10 – zurückspielen von Hand: cp $hl_10 ~/.config/hypr/hyprland.lua" ;;
        3)  # Protokoll unlesbar – den Ordner nennen, nicht raten. Ein ganz unlesbarer
            # Stand hält schon zu Beginn an; dieser Zweig greift nur noch, wenn «--auskunft laeuft» lesbar war, die Suche nach
            # der ältesten hyprland.lua (über alle Generationen) aber an einem unlesbaren älteren Protokoll scheitert
            # alpe-namen-ausnahme: umzug-ende – Sicherungsordner von 1.0
            say "Protokoll des Umzugs nicht lesbar – die älteste hyprland.lua vor Alpe von Hand unter ~/.config/hypr/.dms-backups/ suchen" ;;
            # alpe-namen-ausnahme: umzug-ende
    esac
else
    # Die Ordner von DMS bleiben auch mit --alles (oben)
    say "bleibt: ~/.config/alpe (Sicherungen) – ganz weg mit «alpe entfernen --alles»; die Ordner von DMS bleiben auch dann"
fi

# ---------------------------------------------------------------- Pakete
if [ "$ALL" = 1 ]; then
    bold "Pakete, die Alpe installiert hat"
    # Das Paket alpe-shell zuerst, dann die Merkliste von get.sh
    kandidaten=(alpe-shell)
    for p in "${pkgs[@]}"; do [ "$p" = alpe-shell ] || kandidaten+=("$p"); done
    [ "${#pkgs[@]}" -gt 0 ] || say "Keine Liste der von get.sh installierten Pakete (~/.config/alpe/pakete) – gezeigt wird nur alpe-shell."
    present=()
    for p in "${kandidaten[@]}"; do
        if command -v "$PACMAN" >/dev/null; then "$PACMAN" -Q "$p" >/dev/null 2>&1 && present+=("$p")
        elif command -v "$RPM" >/dev/null; then "$RPM" -q "$p" >/dev/null 2>&1 && present+=("$p"); fi
    done
    if [ "${#present[@]}" -eq 0 ]; then
        say "keine mehr installiert"
    elif command -v "$PACMAN" >/dev/null; then
        # Paketentfernung wird nur angezeigt, nie ausgeführt.
        say "würde entfernt (mit nicht mehr gebrauchten Abhängigkeiten):"
        "$PACMAN" -Rs --print "${present[@]}" 2>&1 | sed 's/^/      /'
        say "Alpe entfernt keine Pakete. Zum Entfernen selbst: sudo pacman -Rns ${present[*]}"
    else
        say "zum Entfernen: sudo dnf remove ${present[*]}"
    fi
fi

# ---------------------------------------------------------------- Repository
if [ "$ALL" = 1 ] && [ -d "$HERE/.git" -o -f "$HERE/bootstrap.sh" ]; then
    bold "Alpe selbst"
    if [ "$entfernen_halb" = 1 ]; then
        # Hielt bootstrap.sh --undo an, zeigt der stehengebliebene Start von 1.0 noch in diesen
        # Ordner (shell/) – er bleibt, damit «alpe entfernen» danach nochmals laufen kann
        # Der Befehl «alpe» (~/.local/bin, ein Verweis hierher) kann oben schon entfernt sein
        say "bleibt: ${HERE/#"$HOME"/\~} – der Start der Shell ist noch umgelenkt (oben); erst danach nochmals:"
        say "   bash \"$HERE/tools/entfernen.sh\" --alles"
    elif [ "$zurueck_fehler" = 1 ]; then
        say "bleibt: ${HERE/#"$HOME"/\~} – nicht alles kam zurück (oben); erst danach nochmals:"
        say "   bash \"$HERE/tools/entfernen.sh\" --alles"
    else
        gone "$HERE"
    fi
fi

# Bleibt plasmashell maskiert (in einer Sitzung von Hyprland; oder es war schon vor «alpe kde ein» maskiert bzw. blieb es),
# hätte Plasma keine Leiste – dann nicht «wie vor Alpe», sondern der Befehl
# wie masked und unmask_befehl in tools/kde-sitzung.sh (mit --alles ist ein Klon hier schon weg)
plasma_maskiert() { case "$("$SYSTEMCTL" --user is-enabled plasma-plasmashell.service 2>/dev/null)" in masked|masked-runtime) return 0 ;; esac; return 1; }
unmask_befehl() {
    case "$("$SYSTEMCTL" --user show --value -p FragmentPath plasma-plasmashell.service 2>/dev/null)" in
        /etc/*) say "   sudo systemctl --global unmask plasma-plasmashell.service" ;;
        /run/systemd/*) say "   sudo systemctl --global --runtime unmask plasma-plasmashell.service" ;;
        /run/*) say "   systemctl --user --runtime unmask plasma-plasmashell.service" ;;
        *) say "   systemctl --user unmask plasma-plasmashell.service" ;;
    esac
}
# Unter Hyprland zeigt auch das Sperrpaket, dass KDE noch auf Alpe steht: War plasmashell schon vor «ein» für alle Benutzer
# maskiert, liegt keine Maske im Home
maskiert=0
heim_maske() { [ "$(readlink "$CONFIG/systemd/user/plasma-plasmashell.service" 2>/dev/null)" = /dev/null ]; }
if ! kde; then
    if heim_maske || grep -qs '^ShellPackage=org\.alpe\.desktop$' "$CONFIG/plasmashellrc"; then maskiert=1; fi
# alpe-namen-ausnahme: umzug-ende – stellt DMS von vorher wieder die Oberfläche, gehört die Maske dazu
elif [ "$CHECK" = 0 ] && [ -f "$HERE/tools/kde-sitzung.sh" ] && plasma_maskiert \
    && ! "$SYSTEMCTL" --user is-enabled --quiet dms.service 2>/dev/null; then
    maskiert=1
# alpe-namen-ausnahme: umzug-ende
fi

bold "Fertig"
if [ "$CHECK" = 1 ]; then say "Probelauf – nichts verändert."
else
    if [ "$entfernen_halb" = 1 ]; then
        # Nicht «wie vor Alpe», wenn etwas liegen blieb
        say "Nicht alles entfernt: liegen blieb, was oben unter «Start der Shell» und «bleibt:» steht (Umlenkung von 1.0)."
        say "Nach dem Abmelden ist der Rechner darum nicht ganz wie vor Alpe – die genannten Dateien von Hand prüfen."
    elif [ "$zurueck_fehler" = 1 ]; then
        # Nicht «wie vor Alpe», wenn eine Einstellung nicht zurückkam
        say "Nicht alles zurückgespielt: siehe «FEHLER» oben unter «Einstellungen von vor Alpe» – die genannten Dateien von Hand prüfen."
    elif [ "$kde_fehler" = 1 ]; then
        say "KDE ist nicht ganz zurückgestellt: siehe oben unter «KDE Plasma» – den genannten Befehl von Hand ausführen."
    elif [ "$maskiert" = 1 ] || [ "$kuerzel_fehler" = 1 ]; then
        say "Alpe ist entfernt; für KDE bleibt noch ein Schritt von Hand:"
    else
        say "Einmal ab- und wieder anmelden, dann ist der Rechner wie vor Alpe."
    fi
fi
if [ "$maskiert" = 1 ] && kde; then
    say "KDE Plasma: plasmashell ist noch abgeschaltet (maskiert). Vor dem Abmelden:"
    unmask_befehl
elif [ "$maskiert" = 1 ]; then
    # Unter Hyprland läuft der Teil für KDE nicht: Auch Shell-Paket, Sperre und Kürzel stehen noch auf Alpe
    noch=""; { heim_maske || plasma_maskiert; } && noch="plasmashell ist noch abgeschaltet (maskiert), "
    say "KDE Plasma: ${noch}KDE ist noch auf Alpe eingestellt. Wenn Du KDE wieder benutzt,"
    say "BEVOR Du das Paket alpe-shell entfernst, auf einer Textkonsole (Strg+Alt+F3) nochmals:"
    say "   alpe entfernen"
    say "Ist das Paket schon weg, vor der Anmeldung in Plasma:"
    [ -z "$noch" ] || unmask_befehl
    say "   kwriteconfig6 --file plasmashellrc --group Shell --key ShellPackage --delete"
fi
# Vor der Paketentfernung genannt: danach gibt es den Befehl nicht mehr, darum auch der Weg ohne ihn
if [ "$kuerzel_fehler" = 1 ]; then
    say "Tastenkürzel: KDE hat sie nicht alle zurückgenommen, die Tasten von Alpe (Meta+Leertaste, Meta+N …) bleiben belegt."
    say "In Plasma anmelden und, BEVOR Du das Paket alpe-shell entfernst, in einem Terminal:"
    say "   alpe kuerzel zurueck --abmelden"
    say "Gibt es den Befehl nicht mehr: Systemeinstellungen → Tastatur → Kurzbefehle → KWin, bei den Einträgen «Alpe: …» die"
    say "Taste entfernen."
fi
# Alpe 1.1 startet über alpe.service, nicht über exec-once; die Zeilen nennen, nur wenn es sie gibt (1.0).
# Muster wie bootstrap.sh (rekursiv unter ~/.config/hypr, mit Optionen, auch Lua), ohne Sicherungen und
# ohne auskommentierte Zeilen («#», «--»).
# Auch im Probelauf – er nennt dieselben Zeilen samt Rückweg wie der Lauf (beides liest nur).
if ! kde; then
    starts=()
    # alpe-namen-ausnahme: umzug-ende
    while IFS= read -r z; do starts+=("${z/#"$HOME"/\~}"); done < <(hypr_zeilen '\bdms( +-[a-z-]+)* +run')
    # alpe-namen-ausnahme: umzug-ende
    if [ "${#starts[@]}" -gt 0 ]; then
        say "Hyprland: diese Zeilen mit «dms run» bleiben, das gehört zu DMS:"
        printf '      %s\n' "${starts[@]}"
    fi
    # Startzeilen, die get.sh mit der Marke «alpe-get:» auskommentiert hat – nennen, mit dem Rückweg
    markiert=()
    while IFS= read -r z; do
        in_sicherung "${z%%:*}" && continue
        markiert+=("${z/#"$HOME"/\~}")
    done < <(grep -sRnE '^[[:space:]]*(#|--) alpe-get: ' "$CONFIG/hypr")
    if [ "${#markiert[@]}" -gt 0 ]; then
        say "Hyprland: diese Startzeilen hat get.sh auskommentiert (wieder einsetzen: curl -fsSL https://raw.githubusercontent.com/alpe-shell/alpe/main/get.sh | bash -s -- --zurueck-start):"
        printf '      %s\n' "${markiert[@]}"
    fi
fi
# alpe.service als Letztes anhalten – danach kann dieses Skript selbst enden (siehe oben).
# Unter Hyprland auch die Unit von 1.0, nur wenn sie läuft (lesende Abfrage, auch unter
# --check). Beide in einem Aufruf: ab systemd 262 nimmt systemd sie in einer Transaktion an (EnqueueUnitJobMany), auch
# wenn das Terminal mit diesem Skript in der Kontrollgruppe einer der beiden liegt und mit ihr endet; davor schickt
# systemctl sie nacheinander – läuft dabei die Unit, deren Kontrollgruppe das Terminal hält, zuerst ab, kann der zweite
# Auftrag ausbleiben (die Unit von 1.0 liefe dann bis zum Abmelden). Unter KDE hält kde-sitzung.sh die Unit von 1.0 an.
halten=()
[ "$unit" = 1 ] && halten+=(alpe.service)
# Unit von 1.0 bis Umzug-Ende
# alpe-namen-ausnahme: umzug-ende – Unit von 1.0 abfragen und mit anhalten
# Gehört dms.service nicht zu Alpe 1.0 («dms», keine Spuren ohne Merkmal, «?») – nur lesend abgefragt
# und genannt, nie angehalten (unter KDE auch nicht von kde-sitzung.sh plasma-jetzt: ALPE_DMS_LASSEN=1, oben exportiert)
if [ "$zu_10" = 0 ]; then
    "$SYSTEMCTL" --user is-active --quiet dms.service 2>/dev/null \
        && say "DMS läuft (dms.service) – bleibt; Alpe hält es nicht an. Nicht beide Shells zugleich: Alpe ist danach weg."
elif ! kde && "$SYSTEMCTL" --user is-active --quiet dms.service 2>/dev/null; then
    halten+=(dms.service)
    say "Alpe 1.0 läuft noch (dms.service) – wird mit angehalten."
fi
# alpe-namen-ausnahme: umzug-ende
# Unter KDE schaltet kde-sitzung.sh plasma-jetzt um – Alpe (und die Unit von 1.0) anhalten, danach plasmashell
# starten, in einer eigenen kurzlebigen Unit, die das Ende dieses Skripts überlebt; nie laufen beide zugleich.
umschalten=0
kde && [ -f "$HERE/tools/kde-sitzung.sh" ] && umschalten=1
if [ "$umschalten" = 1 ] || [ "${#halten[@]}" -gt 0 ]; then
    if [ "$CHECK" = 0 ]; then
        if [ "$umschalten" = 1 ]; then
            # Stellt die Shell von vorher wieder die Oberfläche, startet statt Plasma sie
            # (kde-sitzung.sh plasma-jetzt)
            say "Alpe wird jetzt angehalten, danach startet Plasma, wenn hier eine Sitzung von KDE läuft (ein Terminal aus dem"
            say "Starter von Alpe schliesst sich dabei)."
            say "War plasmashell schon vor «alpe kde ein» maskiert, startet stattdessen die Shell von vorher, wenn sie"
            say "eingeschaltet ist; sonst wird Alpe nicht angehalten und läuft bis zum Abmelden."
        else
            say "Alpe wird jetzt angehalten (ein Terminal aus dem Starter von Alpe schliesst sich dabei)."
        fi
        # Ohne --ja und mit einem Terminal an stdin erst nach Enter – die Ausgabe oben bleibt lesbar
        if [ "$YES" = 0 ] && [ -t 0 ]; then
            printf '   Enter drücken, um Alpe anzuhalten '
            read -r _ || true
        fi
    fi
    if [ "$umschalten" = 1 ]; then
        run bash "$HERE/tools/kde-sitzung.sh" plasma-jetzt | sed 's/^/   /'
    else
        # Scheitert das Anhalten, lebt das Skript noch und sagt es
        run "$SYSTEMCTL" --user stop "${halten[@]}" 2>/dev/null \
            || say "nicht angehalten – von Hand: systemctl --user stop ${halten[*]}"
    fi
fi
# Den Rückgabewert soll das «stop» am Schluss nicht bestimmen.
# Hielt bootstrap.sh --undo an, endet entfernen.sh mit 1 (der Start von 1.0 ist noch umgelenkt, oben genannt).
# Ebenso, wenn eine Einstellung nicht zurückgespielt werden konnte (FEHLER oben) oder sich KDE nicht ganz
# zurückstellen liess.
[ "$zurueck_fehler" = 1 ] || [ "$kde_fehler" = 1 ] && exit 1
exit "$entfernen_halb"
