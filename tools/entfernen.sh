#!/usr/bin/env bash
# Alpe entfernen – der Rechner wie vor der Installation.
#
#   alpe entfernen [--check]           Alpe weg, KDE/Hyprland wie vorher; DMS-Paket und
#                                      DMS-Einstellungen bleiben, ebenso ~/.config/alpe (Sicherungen)
#   alpe entfernen --alles [--check]   dazu: Einstellungen von DMS, kitty und fastfetch (soweit sie
#                                      erst mit Alpe kamen), ~/.config/alpe und ~/alpe; die Pakete, die
#                                      get.sh installiert hat, werden nur gezeigt (pacman -Rs --print),
#                                      entfernt werden sie nie – den Befehl dazu nennt das Skript
#   --ja                               ohne Rückfragen
#
# Zurückgespielt wird die älteste Sicherung unter ~/.config/alpe/design-sicherung: der Stand
# unmittelbar vor dem ersten «alpe design apply» (KWin, Sperrbildschirm, kitty, fastfetch …).
set -uo pipefail

HERE="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/.." && pwd)"
SHELL_DIR="${ALPE_SHELL_DIR:-$HERE/shell}"
CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}"
STATE="${XDG_STATE_HOME:-$HOME/.local/state}"
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
CACHE="${XDG_CACHE_HOME:-$HOME/.cache}"

CHECK=0; ALL=0; YES=0
for arg in "$@"; do
    case "$arg" in
        --check) CHECK=1 ;;
        --alles) ALL=1 ;;
        --ja) YES=1 ;;
        *) sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'; exit 2 ;;
    esac
done

# Fremde Programme über Variablen (Tests setzen Attrappen ein, Muster tests/data/kwinstub; E4.15-0, Nachtlauf vom
# 27.11.2026, 3.1); ohne Variable wie bisher.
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
kde() { case "${XDG_CURRENT_DESKTOP:-}" in *KDE*|*kwin*|*KWIN*) return 0 ;; esac; return 1; }
kwrite() { command -v "$KWRITECONFIG" >/dev/null && run "$KWRITECONFIG" "$@"; }

[ "$CHECK" = 1 ] && printf '\nProbelauf – nichts wird verändert.\n'
if [ "$CHECK" = 0 ] && [ "$YES" = 0 ]; then
    printf '\nAlpe wird entfernt%s.\n' "$([ "$ALL" = 1 ] && echo ' – mit allen Einstellungen; die von Alpe installierten Pakete werden nur angezeigt')"
    ask "Weiter?" || exit 0
fi

# Merkliste der Pakete lesen, bevor ~/.config/alpe verschwindet
pkgs=()
[ -f "$CONFIG/alpe/pakete" ] && mapfile -t pkgs < <(grep -v '^\s*$' "$CONFIG/alpe/pakete")
oldest="$(ls -1d "$CONFIG"/alpe/design-sicherung/*/ 2>/dev/null | sort | head -1)"
oldest="${oldest%/}"

# ---------------------------------------------------------------- Oberfläche
if kde; then
    bold "KDE Plasma"
    [ -f "$HERE/tools/kde-sitzung.sh" ] && run bash "$HERE/tools/kde-sitzung.sh" aus --jetzt | sed 's/^/   /'
    [ -f "$HERE/tools/lockscreen.sh" ] && run bash "$HERE/tools/lockscreen.sh" use kde | sed 's/^/   /'
fi
# E4.15a (Plan 6.6): alpe.service aus, unter KDE und Hyprland. «disable» entfernt alle Verweise auf die Unit, auch den
# in hyprland-session.target.wants von «alpe-dienst systemd enable» (man systemctl, «disable»). Angehalten wird sie erst
# ganz am Schluss: Programme aus dem Starter der Shell (etwa das Terminal, in dem dieses Skript läuft) liegen in ihrer
# Kontrollgruppe und endeten mit ihr.
# Nur wenn es die Unit gibt (sie kommt mit dem Paket; eine Einrichtung aus 1.0 hat sie nicht) – lesende Abfrage, auch
# unter --check.
unit=0
[ "$("$SYSTEMCTL" --user show -p LoadState --value alpe.service 2>/dev/null)" = loaded ] && unit=1
if [ "$unit" = 0 ]; then
    say "alpe.service gibt es hier nicht – nichts auszuschalten"
elif run "$SYSTEMCTL" --user disable alpe.service 2>/dev/null; then
    [ "$CHECK" = 1 ] || say "alpe.service ausgeschaltet (startet nicht mehr mit der Sitzung)"
else
    say "alpe.service nicht ausgeschaltet – von Hand: systemctl --user disable alpe.service"
fi
[ -f "$HERE/tools/kopfleiste.py" ] && run python3 "$HERE/tools/kopfleiste.py" aus | sed 's/^/   /'

# ---------------------------------------------------------------- Einstellungen von vorher
bold "Einstellungen von vor Alpe"
if [ -n "$oldest" ]; then
    say "älteste Sicherung: ${oldest/#"$HOME"/\~}"
    for f in kwinrc kwinrulesrc kdeglobals kscreenlockerrc; do
        [ -f "$oldest/$f" ] && run cp "$oldest/$f" "$CONFIG/$f" && say "zurück: $f"
    done
    # Alpe 1.0: Die Einstellungen von vorher gehören in die Ordner von DMS (~/.config/dms, ~/.local/state/dms).
    [ "$ALL" = 0 ] && for f in settings.json plugin_settings.json; do
        [ -f "$oldest/$f" ] && run cp "$oldest/$f" "$CONFIG/dms/$f" && say "zurück: dms/$f"
    done
    [ "$ALL" = 0 ] && [ -f "$oldest/session.json" ] && run cp "$oldest/session.json" "$STATE/dms/session.json" && say "zurück: dms/session.json"
    [ -f "$oldest/hyprlock.conf" ] && run cp "$oldest/hyprlock.conf" "$CONFIG/hypr/hyprlock.conf" && say "zurück: hypr/hyprlock.conf"
    for app in kitty fastfetch; do
        if [ -d "$oldest/programme/$app" ]; then
            gone "$CONFIG/$app"; run cp -r "$oldest/programme/$app" "$CONFIG/$app"; say "zurück: $app"
        elif [ "$ALL" = 1 ]; then
            gone "$CONFIG/$app"       # kam erst mit dem Design
        fi
    done
else
    say "keine Sicherung gefunden (Design nie eingespielt) – KDE-Dateien bleiben, wie sie sind"
fi
if kde; then
    # Nach dem Zurückspielen: die Sicherung entstand erst nach install.sh (Titelleisten-Regel, Sperre beim Start)
    kwrite --file kscreenlockerrc --group Daemon --key LockOnStart --delete
    if [ -f "$SHELL_DIR/scripts/alpe-kwin.py" ]; then
        run env ALPE_SHELL_DIR="$SHELL_DIR" python3 "$HERE/tools/titelleisten.py" an | sed 's/^/   /'
        run env ALPE_SHELL_DIR="$SHELL_DIR" python3 "$HERE/tools/kuerzel.py" zurueck
    fi
    command -v "$QDBUS" >/dev/null && run "$QDBUS" org.kde.KWin /KWin reconfigure >/dev/null 2>&1
fi
# fastfetch.py legt vor dem Umbau eine eigene Sicherung an. E4.8a (Plan 0.8 Nr. 57): zurückkopieren statt verschieben –
# die Sicherung bleibt bytegleich liegen.
for b in "$CONFIG"/fastfetch/config.json*.vor-alpe; do
    [ -f "$b" ] && [ -z "$oldest" -o ! -d "$oldest/programme/fastfetch" ] && run cp -p -- "$b" "${b%.vor-alpe}" && say "zurück: fastfetch/$(basename "${b%.vor-alpe}")"
done
gone "$CONFIG/fastfetch/alpe-logo.txt"

# ---------------------------------------------------------------- Start der Shell
bold "Start der Shell"
[ -f "$HERE/bootstrap.sh" ] && run bash "$HERE/bootstrap.sh" --undo | sed 's/^/   /'
gone "$CONFIG/systemd/user/dms.service.d/alpe.conf" "$CONFIG/systemd/user/dms.service.d/zz-alpe-name.conf" \
     "$CONFIG/systemd/user/dms.service.d/zz-alpe-backend.conf"
rmdir "$CONFIG/systemd/user/dms.service.d" 2>/dev/null
run "$SYSTEMCTL" --user daemon-reload 2>/dev/null

# ---------------------------------------------------------------- Dateien
bold "Dateien von Alpe"
gone "$DATA/applications/dev.duxlabs.shell.desktop" "$DATA/plasma/shells/org.alpe.desktop" \
     "$DATA/alpe" "$HOME/.local/lib/alpe"
# Alpe 1.0 legte seine Plugins in den Plugin-Ordner von DMS.
for p in "$HERE"/plugins/*/; do gone "$CONFIG/dms/plugins/$(basename "$p")"; done
if [ -L "$HOME/.local/bin/alpe" ]; then
    gone "$HOME/.local/bin/alpe"
    # E4.8a: die Sicherung von install.sh zurückkopieren, sie bleibt liegen (Plan 0.8 Nr. 57)
    [ -e "$HOME/.local/bin/alpe.vorher" ] && run cp -a -- "$HOME/.local/bin/alpe.vorher" "$HOME/.local/bin/alpe" \
        && say "zurück: ~/.local/bin/alpe (die Sicherung alpe.vorher bleibt liegen)"
fi

if [ "$ALL" = 1 ]; then
    bold "Alles übrige"
    # «--alles» nimmt auch die Ordner von DMS weg, in denen Alpe 1.0 seine Einstellungen hielt.
    gone "$CONFIG/dms" "$STATE/dms" "$CACHE/dms" "$CONFIG/alpe"
else
    say "bleibt: ~/.config/alpe (Sicherungen), Einstellungen von DMS – ganz weg mit «alpe entfernen --alles»"
fi

# ---------------------------------------------------------------- Pakete
if [ "$ALL" = 1 ] && [ "${#pkgs[@]}" -gt 0 ]; then
    bold "Pakete, die Alpe installiert hat"
    present=()
    for p in "${pkgs[@]}"; do
        if command -v "$PACMAN" >/dev/null; then "$PACMAN" -Q "$p" >/dev/null 2>&1 && present+=("$p")
        elif command -v "$RPM" >/dev/null; then "$RPM" -q "$p" >/dev/null 2>&1 && present+=("$p"); fi
    done
    if [ "${#present[@]}" -eq 0 ]; then
        say "keine mehr installiert"
    elif command -v "$PACMAN" >/dev/null; then
        # E4.15b (Nachtlauf vom 28.11.2026, 3.4): Paketentfernung wird nur angezeigt, nie ausgeführt.
        say "würde entfernt (mit nicht mehr gebrauchten Abhängigkeiten):"
        "$PACMAN" -Rs --print "${present[@]}" 2>&1 | sed 's/^/      /'
        say "Alpe entfernt keine Pakete. Zum Entfernen selbst: sudo pacman -Rns ${present[*]}"
    else
        say "zum Entfernen: sudo dnf remove ${present[*]}"
    fi
elif [ "$ALL" = 1 ]; then
    say "Keine Liste der von Alpe installierten Pakete (~/.config/alpe/pakete) – Pakete bleiben."
fi

# ---------------------------------------------------------------- Repository
if [ "$ALL" = 1 ] && [ -d "$HERE/.git" -o -f "$HERE/bootstrap.sh" ]; then
    bold "Alpe selbst"
    gone "$HERE"
fi

bold "Fertig"
if [ "$CHECK" = 1 ]; then say "Probelauf – nichts verändert."
else
    say "Einmal ab- und wieder anmelden, dann ist der Rechner wie vor Alpe."
    # E4.15b: Alpe 1.1 startet über alpe.service, nicht über exec-once; die Zeile nennen, nur wenn es sie gibt (1.0)
    if ! kde && grep -Eqs '^[[:space:]]*exec-once[[:space:]]*=[[:space:]]*dms run' "$CONFIG/hypr/hyprland.conf"; then
        say "Hyprland: die Zeile «exec-once = dms run» in der eigenen hyprland.conf bleibt – sie gehört zu DMS."
    fi
fi
# E4.15a: alpe.service als Letztes anhalten – danach kann dieses Skript selbst enden (siehe oben).
if [ "$unit" = 1 ]; then
    [ "$CHECK" = 1 ] || say "Alpe wird jetzt angehalten (ein Terminal aus dem Starter von Alpe schliesst sich dabei)."
    run "$SYSTEMCTL" --user stop alpe.service 2>/dev/null
fi
# Rückgabewert wie vor E4.15a (dort endete das Skript mit einer Meldung); das «stop» am Schluss soll ihn nicht bestimmen.
exit 0
