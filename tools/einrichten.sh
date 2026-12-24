#!/usr/bin/env bash
# alpe einrichten – Alpe für diesen Benutzer einrichten (nach dem Paket alpe-shell).
#
#   alpe einrichten [--check]   Plugins einschalten; unter KDE Sperrbildschirm und Titelleisten; unter
#                               Hyprland ~/.config/hypr/alpe anlegen und einbinden (fragt am Terminal; ohne
#                               Terminal nur zeigen; Rückgabewert 3 nach «n», 4 ohne Konfiguration von Hyprland,
#                               5 ohne Terminal nur gezeigt bzw. angehalten);
#                               fastfetch und Proton VPN, wenn eingerichtet; Kürzel unter KDE einmal,
#                               wenn die Shell läuft. Zeigt, ob alpe.service mit der Sitzung startet,
#                               und nennt den Befehl zum Umschalten – es schaltet selbst nie um (kein
#                               «alpe kde ein», kein «alpe systemd enable»). Kopiert nichts ins Home und
#                               startet nichts neu; mehrfach ausführbar.
#   --check                     nur zeigen, was getan würde
#   --hypr-zeigen               unter Hyprland den Schritt Hyprland nur zeigen und den Befehl nennen, auch am
#                               Terminal nicht fragen (für «alpe update»); sonst wie ohne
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
HYPR_ZEIGEN=0
for arg in "$@"; do
    case "$arg" in
        --check) CHECK=1 ;;
        --hypr-zeigen) HYPR_ZEIGEN=1 ;;
        *) hilfe; exit 2 ;;
    esac
done

say() { printf '%s\n' "$*"; }
schritt() { printf '\n== %s\n' "$*"; }
kde() { case "${XDG_CURRENT_DESKTOP:-}" in *KDE*|*kwin*|*KWIN*) return 0 ;; esac; return 1; }
hyprland() { case "${XDG_CURRENT_DESKTOP:-}" in *Hyprland*|*hyprland*) return 0 ;; esac; return 1; }

# Haken wie «alpe start» – vor enable oder start
# alpe-namen-ausnahme: umzug-ende – Einstellungen von 1.0
# Nur bei «Alpe 1.0» – Einstellungen von DMS ohne Merkmal von 1.0 («DMS erkannt») halten nicht an,
# Alpe läuft daneben mit Werkseinstellungen; ist die Art nicht zu bestimmen, wie bisher anhalten
if [ ! -f "$CONFIG/alpe/settings.json" ] && [ -f "$CONFIG/dms/settings.json" ]; then
    art="$(python3 -W ignore "$HERE/tools/umzug.py" --auskunft art 2>/dev/null)" || art=""
    if [ "$art" != dms ]; then
        say "Die Einstellungen von Alpe 1.0 sind noch nicht übernommen – zuerst «alpe umzug». Nichts eingerichtet."
        exit 1
    fi
fi
# alpe-namen-ausnahme: umzug-ende
# Steht ein Umzug an (etwa nach «alpe start», der nur die Einstellungen holt),
# nennt «alpe einrichten» den Befehl – es ruft den Umzug nie selbst auf
if umzug_grund="$(python3 "$HERE/tools/umzug.py" --offen 2>/dev/null)"; then
    say "HINWEIS: $umzug_grund – «alpe umzug» (alpe einrichten ruft ihn nicht auf)."
fi
[ -f "$SHELL_DIR/shell.qml" ] || { say "FEHLER: $SHELL_DIR/shell.qml fehlt – ist das Paket alpe-shell vollständig?"; exit 1; }
[ "$CHECK" = 1 ] && say "Probelauf – nichts wird verändert."

schritt "Plugins einschalten"
if [ "$CHECK" = 1 ]; then python3 "$HERE/tools/activate-plugins.py" --check; else python3 "$HERE/tools/activate-plugins.py"; fi

if kde; then
    schritt "Sperrbildschirm (KDE)"
    if [ "$CHECK" = 1 ]; then
        bash "$HERE/tools/lockscreen.sh" status | sed 's/^/   /'
    elif [ "$("$SYSTEMCTL" --user is-enabled plasma-plasmashell.service 2>/dev/null)" != masked ]; then
        # Plasma stellt noch die Oberfläche: plasmashell zeigte mit dem Sperrpaket von Alpe keine Leiste (kde-sitzung.sh).
        # Hier und unten zählt «masked-runtime» (Maske unter /run) bewusst nicht: Nach dem Neustart ist plasmashell wieder da
        if grep -qs '^ShellPackage=org\.alpe\.desktop$' "$CONFIG/plasmashellrc"; then
            bash "$HERE/tools/lockscreen.sh" use kde | sed 's/^/   /'
        fi
        grep -qsx sperre "$CONFIG/alpe/kde-nach-ein" \
            || { mkdir -p "$CONFIG/alpe" && printf 'sperre\n' >>"$CONFIG/alpe/kde-nach-ein"; }
        say "   Den Sperrbildschirm von Alpe schaltet «alpe kde ein» ein – bis dahin bleibt der von KDE."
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

# Unter Hyprland legt tools/hypr_einrichten.py ~/.config/hypr/alpe an und bindet es in hyprland.lua
# ein – es fragt selbst am Terminal. Ohne Terminal nur der Probelauf (ein angefangener Lauf setzte sonst ohne
# Rückfrage fort). Ist Hyprland danach nicht eingerichtet, endet «alpe einrichten» mit einem eigenen Rückgabewert (die
# 1 bleibt den Fehlern vorne): 3 abgelehnt («n»), 4 keine Konfiguration von Hyprland (Hyprland
# einmal starten), 5 ohne Terminal nur gezeigt oder angehalten (Grund oben). «alpe update» und get.sh Schritt 4 nennen
# 3–5 als offen, nicht als Fehler.
# Die Sitzung erkennt es wie kde() und wie get.sh (das «alpe einrichten» in Schritt 4 aufruft) nur an XDG_CURRENT_DESKTOP:
# so richtet es unter Hyprland genau dann ein, wenn get.sh die Sitzung als Hyprland zeigt.
hypr_rc=0
if hyprland; then
    schritt "Hyprland (~/.config/hypr/alpe)"
    if [ "$CHECK" = 1 ]; then
        python3 "$HERE/tools/hypr_einrichten.py" --check | sed 's/^/   /'
    elif [ ! -t 0 ] || [ "$HYPR_ZEIGEN" = 1 ]; then
        # Mit --hypr-zeigen («alpe update») auch am Terminal nur zeigen, nicht fragen
        python3 "$HERE/tools/hypr_einrichten.py" --check | sed 's/^/   /'
        o_rc=0
        o_aus="$(python3 "$HERE/tools/hypr_einrichten.py" --auskunft offen 2>&1)" || o_rc=$?
        # --auskunft offen – 0 es gäbe etwas anzulegen (5), 7 nichts
        # zu tun, 2 angehalten (5), 4 keine Konfiguration; jeder andere Wert ist ein Fehler (1): 6 (Protokoll nicht lesbar,
        # Vorlagen fehlen, Ausnahme) und auch 1 (Absturz von Python beim Laden)
        case "$o_rc" in
            0)
                if [ "$HYPR_ZEIGEN" = 1 ]; then
                    say "   nur gezeigt, nichts geschrieben – einrichten (fragt vorher): alpe einrichten"
                else
                    say "   kein Terminal – nichts geschrieben; an einem Terminal fragt «alpe einrichten» vorher."
                fi
                hypr_rc=5 ;;
            7) ;;
            2) hypr_rc=5 ;;
            4) hypr_rc=4 ;;
            *) say "   FEHLER: «hypr_einrichten.py --auskunft offen» endete mit $o_rc:"
               # Der Grund (Protokoll nicht lesbar, Ausnahme …) aus der Ausgabe der Auskunft
               [ -n "$o_aus" ] && printf '%s\n' "$o_aus" | sed 's/^/      /'
               hypr_rc=1 ;;
        esac
    else
        # Das Werkzeug gibt 3/4/5 selbst; jeder andere Wert ≠ 0 (Vorlagen fehlen, Absturz) ist ein Fehler (1)
        h_rc=0
        python3 "$HERE/tools/hypr_einrichten.py" || h_rc=$?
        case "$h_rc" in
            0) ;;
            3|4|5) hypr_rc="$h_rc" ;;
            *) hypr_rc=1 ;;
        esac
    fi
fi

# 1.1 legt kein Merkmal von Alpe 1.0 an – seine Marken heissen *-eingerichtet-1.1; die Marken von 1.0
# (kopfleiste-eingerichtet, titelleisten-eingerichtet-2; Merkmale in MERKMALE_10) gelten weiter als «schon eingerichtet»,
# damit nach einem Umzug von 1.0 nichts zum zweiten Mal läuft. Sonst hiesse ein Rechner, auf dem nur die Shell neben Alpe
# liegt, nach «alpe einrichten» «Alpe 1.0».
# Proton VPN mit schlanker Kopfleiste – einmalig; «alpe kopfleiste aus» bleibt aus
marke="$CONFIG/alpe/kopfleiste-eingerichtet-1.1"
if command -v protonvpn-app >/dev/null 2>&1 && [ ! -e "$marke" ] && [ ! -e "$CONFIG/alpe/kopfleiste-eingerichtet" ]; then
    schritt "Proton VPN"
    if [ "$CHECK" = 1 ]; then say "   würde: Kopfleiste schlank (alpe kopfleiste)"
    else python3 "$HERE/tools/kopfleiste.py" schlank | sed 's/^/   /' && mkdir -p "$(dirname "$marke")" && touch "$marke"; fi
fi

# Fenster ohne Titelleiste als KWin-Regel – einmalig; «alpe titelleisten an» bleibt an
if kde; then
    schritt "Titelleisten (KWin)"
    marke="$CONFIG/alpe/titelleisten-eingerichtet-1.1"
    if [ "$CHECK" = 1 ]; then
        ALPE_SHELL_DIR="$SHELL_DIR" python3 "$HERE/tools/titelleisten.py" status | sed 's/^/   /'
    else
        python3 -I "$SHELL_DIR/scripts/alpe-kwin.py" migrate >/dev/null || say "   kwinrulesrc nicht ins Format von KWin 6.8 gebracht"
        if [ ! -e "$marke" ] && [ ! -e "$CONFIG/alpe/titelleisten-eingerichtet-2" ]; then
            ALPE_SHELL_DIR="$SHELL_DIR" python3 "$HERE/tools/titelleisten.py" aus | sed 's/^/   /' \
                && mkdir -p "$(dirname "$marke")" && touch "$marke"
        else
            ALPE_SHELL_DIR="$SHELL_DIR" python3 "$HERE/tools/titelleisten.py" status | sed 's/^/   /'
        fi
    fi
fi

# Die Sitzung schaltet «alpe einrichten» nie um – auch nicht über «alpe update». Es zeigt
# nur den Zustand (lesende Abfragen) und nennt den Befehl; umgeschaltet wird mit «alpe kde ein» bzw. «alpe systemd
# enable» oder von get.sh nach Rückfrage.
schritt "alpe.service"
sitzung=0
if kde; then
    bash "$HERE/tools/kde-sitzung.sh" status | sed 's/^/   /'
    if [ "$("$SYSTEMCTL" --user is-enabled plasma-plasmashell.service 2>/dev/null)" = masked ] \
        && "$SYSTEMCTL" --user is-enabled --quiet alpe.service 2>/dev/null; then sitzung=1
    else say "   Umschalten (nicht von «alpe einrichten»): alpe kde ein – sofort: alpe kde ein --jetzt"; fi
else
    if "$SYSTEMCTL" --user is-enabled --quiet alpe.service 2>/dev/null; then
        sitzung=1
        say "   alpe.service startet mit der Sitzung."
    else
        say "   alpe.service startet nicht mit der Sitzung. Einschalten (nicht von «alpe einrichten»): alpe systemd enable"
    fi
fi

# Meta+Q und Meta+M einmal, Marke erst nach Erfolg – eine spätere Umbelegung bleibt
if kde; then
    schritt "Kürzel (KDE)"
    marke="$CONFIG/alpe/kuerzel-eingerichtet"
    if [ -e "$marke" ]; then
        say "   schon eingerichtet (neu setzen: alpe kuerzel vorgaben)"
    elif [ "$CHECK" = 0 ] && "$SYSTEMCTL" --user is-active --quiet alpe.service 2>/dev/null; then
        if ALPE_SHELL_DIR="$SHELL_DIR" python3 "$HERE/tools/kuerzel.py" vorgaben; then
            mkdir -p "$(dirname "$marke")" && touch "$marke"
        else
            say "   Kürzel nicht gesetzt (Meldung oben) – beim nächsten «alpe einrichten» noch einmal"
        fi
    else
        say "   Meta+Q und Meta+M setzt «alpe einrichten» einmal, sobald Alpe läuft (oder: alpe kuerzel vorgaben)"
    fi
fi

schritt "Fertig"
if [ "$sitzung" = 1 ]; then say "   Wirksam ab der nächsten Anmeldung."
else say "   Eingerichtet – Alpe startet erst nach dem Umschalten (Befehl oben)."; fi
# Hyprland nicht eingerichtet – Rückgabewert 3 (abgelehnt), 4 (keine Konfiguration), 5 (ohne Terminal nur gezeigt
# oder angehalten); bei 5 nur der Verweis auf den Grund oben (Umzug, 1.0, Zeilen anderer Shells …)
case "$hypr_rc" in
    0) ;;
    3) say "   Hyprland: nicht eingerichtet (abgelehnt) – später: alpe einrichten"; exit 3 ;;
    4) say "   Hyprland: noch keine Konfiguration – Hyprland einmal starten, dann: alpe einrichten"; exit 4 ;;
    5) say "   Hyprland: nicht eingerichtet – Grund und nächster Schritt oben (Abschnitt «Hyprland»)"; exit 5 ;;
    *) say "   Hyprland: FEHLER beim Einrichten (Ausgabe oben im Abschnitt «Hyprland»)"; exit 1 ;;
esac
