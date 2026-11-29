#!/usr/bin/env bash
# alpe einrichten – Alpe für diesen Benutzer einrichten (nach dem Paket alpe-shell).
#
#   alpe einrichten [--check]   Plugins einschalten; unter KDE Sperrbildschirm und Titelleisten;
#                               fastfetch und Proton VPN, wenn eingerichtet; alpe.service einschalten
#                               (unter KDE statt plasmashell, unter Hyprland mit der Sitzung); Kürzel
#                               unter KDE, wenn die Shell läuft. Kopiert nichts ins Home und startet
#                               nichts neu; mehrfach ausführbar.
#   --check                     nur zeigen, was getan würde
#
# Liegen die Einstellungen von Alpe 1.0 vor und fehlt ~/.config/alpe/settings.json, bricht es vor allem
# anderen ab – derselbe Haken wie «alpe start» (sonst endete alpe.service mit 78 und es gäbe keine Shell).
set -uo pipefail

HERE="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/.." && pwd)"
SHELL_DIR="${ALPE_SHELL_DIR:-$HERE/shell}"
CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}"
SYSTEMCTL="${ALPE_SYSTEMCTL:-systemctl}"

hilfe() { sed -n '2,/^[^#]/{/^#/p}' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; }
CHECK=0
for arg in "$@"; do
    case "$arg" in
        --check) CHECK=1 ;;
        *) hilfe; exit 2 ;;
    esac
done

say() { printf '%s\n' "$*"; }
schritt() { printf '\n== %s\n' "$*"; }
kde() { case "${XDG_CURRENT_DESKTOP:-}" in *KDE*|*kwin*|*KWIN*) return 0 ;; esac; return 1; }

# E4.13 (Auftrag vom 02.12.2026, 1.3): Haken wie «alpe start» (E4.3, Plan 0.8 Nr. 100) – vor enable oder start
# alpe-namen-ausnahme: umzug-ende – Einstellungen von 1.0
if [ ! -f "$CONFIG/alpe/settings.json" ] && [ -f "$CONFIG/dms/settings.json" ]; then
    say "Die Einstellungen von Alpe 1.0 sind noch nicht übernommen – zuerst «alpe umzug». Nichts eingerichtet."
    exit 1
fi
# alpe-namen-ausnahme: umzug-ende
[ -f "$SHELL_DIR/shell.qml" ] || { say "FEHLER: $SHELL_DIR/shell.qml fehlt – ist das Paket alpe-shell vollständig?"; exit 1; }
[ "$CHECK" = 1 ] && say "Probelauf – nichts wird verändert."

schritt "Plugins einschalten"
if [ "$CHECK" = 1 ]; then python3 "$HERE/tools/activate-plugins.py" --check; else python3 "$HERE/tools/activate-plugins.py"; fi

if kde; then
    schritt "Sperrbildschirm (KDE)"
    if [ "$CHECK" = 1 ]; then
        bash "$HERE/tools/lockscreen.sh" status | sed 's/^/   /'
    else
        # ohne Sperrpaket (rc 1) geht es weiter: der Sperrbildschirm bleibt der von KDE
        ALPE_SHELL_DIR="$SHELL_DIR" bash "$HERE/tools/lockscreen.sh" install \
            || say "   Sperrbildschirm übersprungen – es bleibt der von KDE (bash $HERE/tools/lockscreen.sh status)"
    fi
fi

if [ -e "$CONFIG/fastfetch/config.jsonc" ] || [ -e "$CONFIG/fastfetch/config.json" ]; then
    schritt "fastfetch"
    if [ "$CHECK" = 1 ]; then python3 "$HERE/tools/fastfetch.py" --check; else python3 "$HERE/tools/fastfetch.py"; fi
fi

# Proton VPN mit schlanker Kopfleiste – einmalig; «alpe kopfleiste aus» bleibt aus
marke="$CONFIG/alpe/kopfleiste-eingerichtet"
if command -v protonvpn-app >/dev/null 2>&1 && [ ! -e "$marke" ]; then
    schritt "Proton VPN"
    if [ "$CHECK" = 1 ]; then say "   würde: Kopfleiste schlank (alpe kopfleiste)"
    else python3 "$HERE/tools/kopfleiste.py" schlank | sed 's/^/   /' && mkdir -p "$(dirname "$marke")" && touch "$marke"; fi
fi

# Fenster ohne Titelleiste als KWin-Regel – einmalig; «alpe titelleisten an» bleibt an
if kde; then
    schritt "Titelleisten (KWin)"
    marke="$CONFIG/alpe/titelleisten-eingerichtet-2"
    if [ "$CHECK" = 1 ]; then
        ALPE_SHELL_DIR="$SHELL_DIR" python3 "$HERE/tools/titelleisten.py" status | sed 's/^/   /'
    else
        python3 -I "$SHELL_DIR/scripts/alpe-kwin.py" migrate >/dev/null || say "   kwinrulesrc nicht ins Format von KWin 6.8 gebracht"
        if [ ! -e "$marke" ]; then
            ALPE_SHELL_DIR="$SHELL_DIR" python3 "$HERE/tools/titelleisten.py" aus | sed 's/^/   /' \
                && mkdir -p "$(dirname "$marke")" && touch "$marke"
        else
            ALPE_SHELL_DIR="$SHELL_DIR" python3 "$HERE/tools/titelleisten.py" status | sed 's/^/   /'
        fi
    fi
fi

schritt "alpe.service"
dienst_rc=0
if kde; then
    # wie «alpe kde ein»: plasmashell maskiert, alpe.service eingeschaltet, Unit von 1.0 aus (prüft selbst noch einmal)
    if [ "$CHECK" = 1 ]; then say "   würde: alpe kde ein (plasmashell abschalten, alpe.service einschalten)"
    else bash "$HERE/tools/kde-sitzung.sh" ein | sed 's/^/   /' || dienst_rc=1; fi
else
    # Hyprland: alpe.service mit hyprland-session.target (Plan 6.1)
    if [ "$CHECK" = 1 ]; then say "   würde: alpe-dienst systemd enable"
    else bash "$HERE/tools/alpe" systemd enable | sed 's/^/   /' || dienst_rc=1; fi
fi
if [ "$dienst_rc" != 0 ]; then
    say "   alpe.service nicht eingeschaltet (Meldung oben) – der Rest ist eingerichtet."
    exit 1
fi

if kde; then
    schritt "Kürzel (KDE)"
    if [ "$CHECK" = 0 ] && "$SYSTEMCTL" --user is-active --quiet alpe.service 2>/dev/null; then
        ALPE_SHELL_DIR="$SHELL_DIR" python3 "$HERE/tools/kuerzel.py" vorgaben
    else
        say "   Meta+Q und Meta+M setzt «alpe kuerzel vorgaben», sobald Alpe läuft"
    fi
fi

schritt "Fertig"
if kde; then say "   Wirksam ab der nächsten Anmeldung (sofort: alpe kde ein --jetzt)."
else say "   Wirksam ab der nächsten Anmeldung."; fi
