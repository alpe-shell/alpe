#!/usr/bin/env bash
# Übergang von Alpe 1.0 auf 1.1 (Plan 7.1; F1.12). Unter 1.0 hiess aktualisieren «alpe update»: git pull in ~/alpe,
# danach «bash install.sh». Seit 1.1 kommt Alpe als Paket alpe-shell und wird mit «alpe einrichten» eingerichtet; dieses
# Skript bleibt nur als Übergang und schreibt selbst nichts:
#   - Steht ein Umzug an (Alpe 1.0 eingerichtet oder ein Umzug nicht abgeschlossen; «alpe umzug --offen»), übernimmt
#     «alpe update» aus diesem Repository: das Paket nach Rückfrage, dann «alpe umzug» (Plan 0.8 Nr. 152 (2), (11)).
#   - Sonst nur der Hinweis auf das Paket und «alpe einrichten».
#
#   bash ~/alpe/install.sh            wie oben
#   bash ~/alpe/install.sh --check    nur zeigen, was der Umzug täte (alpe umzug --check)
#
# Kein Kopieren von Plugins, kein Sperrpaket, keine Drop-ins und kein ~/.local/bin/alpe mehr (das tat install.sh von
# 1.0; Plan 0.8 Nr. 149 (9), 151 (7)).
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
say() { printf '%s\n' "$*"; }

case "$#:${1:-}" in
    0:|1:--check) ;;
    *) say "Aufruf: bash install.sh [--check]"; exit 2 ;;
esac

grund="$(python3 "$HERE/tools/umzug.py" --offen)"
rc=$?
case "$rc" in
    0)
        say "$grund."
        if [ "${1:-}" = --check ]; then
            exec python3 "$HERE/tools/umzug.py" --check
        fi
        exec bash "$HERE/tools/alpe" update --ohne-pull ;;
    1) ;;
    *)
        [ -n "$grund" ] && say "$grund"
        say "«alpe umzug --offen» endete mit $rc – nichts geändert."
        exit 1 ;;
esac

say "install.sh ist seit Alpe 1.1 ersetzt: Alpe kommt als Paket alpe-shell und wird mit «alpe einrichten» eingerichtet."
befehle="$(python3 "$HERE/tools/umzug.py" --paket)"
case "$?" in
    0) say "Das Paket alpe-shell ist installiert – weiter mit: alpe einrichten" ;;
    1) say "Zuerst das Paket installieren:"
       while IFS= read -r z; do [ -n "$z" ] && say "    $z"; done <<<"$befehle"
       say "dann: alpe einrichten" ;;
    *) say "Paket alpe-shell installieren, dann: alpe einrichten" ;;
esac
say "Entwicklung aus diesem Repository: alpe entwicklung ein $HERE"
say "Nichts geändert."
exit 0
