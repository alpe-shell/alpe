#!/usr/bin/env bash
# Alpe: alle Prüfungen auf einmal – dieselben wie auf GitHub (Actions) vor jedem Push.
#
#   bash tools/test.sh          Tests gegen shell/ und core/ im Repository (Oberfläche anderswo: $ALPE_SHELL_DIR)
#   alpe test                   dasselbe über den Befehl alpe
#
# Seitenladen (QML) läuft nur, wenn PySide6 da ist; Go-Test nur, wenn go da ist.
set -uo pipefail
ALPE_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/.." && pwd)"
export ALPE_SHELL_DIR="${ALPE_SHELL_DIR:-$ALPE_DIR/shell}"
cd "$ALPE_DIR" || exit 1
fails=0
step() { printf '\n\033[1m== %s\033[0m\n' "$1"; }
run() { "$@" || { fails=$((fails + 1)); printf '\033[31m✗ fehlgeschlagen:\033[0m %s\n' "$*"; }; }

step "Neue Dateien: nichts über 1 MB, keine Programme (gegenüber origin/phase-a)"
run bash tools/neue-dateien-pruefen.sh

step "KWin-Brücke (node)"
if command -v node >/dev/null; then run node tests/test_bridge.js; else echo "node fehlt – übersprungen"; fi

step "Einstellungen: Migration, Sicherungen aus 1.0 (node)"
if command -v node >/dev/null; then run node --test tests/test_einstellungen.mjs tests/test_logoform.mjs tests/test_sicherungen.mjs; else echo "node fehlt – übersprungen"; fi

step "Oberfläche: alle Node-Tests (bekannte Fehlschläge: tests/data/node-bekannte-fehlschlaege.txt)"
if command -v node >/dev/null; then run python3 tools/node-tests.py; else echo "node fehlt – übersprungen"; fi

# == Umzug: Teile starten ==
# F1 (Auftrag vom 04.12.2026): Der Test des Umzugs bricht ab, wenn HOME nicht unter einem Temp-Ordner liegt. Seit dem
# Nachtlauf vom 07.12.2026 (Teil 1) ist er in Teile nach Schritten aufgeteilt (tests/test_umzug_*.py, gemeinsames Gerüst in
# tests/umzug_gemeinsam.py), die hier im Hintergrund nebeneinander starten, während die übrigen Tests laufen. Jeder Teil
# hat einen eigenen Temp-Ordner: TMPDIR darin (Wurzel seiner Temp-HOMEs), HOME darunter, ohne Session-Bus und Display.
# Die XDG-Ordner (ausser XDG_RUNTIME_DIR) liegen bewusst ausserhalb dieses HOME, in einem Nachbarordner xdg/ (Befund vom
# Mac, Nachtlauf vom 08.12.2026, 1.3): Ein Teil darf nichts aus den XDG-Ordnern des Testprozesses ableiten – jeder Lauf des
# Umzugs bekommt sein eigenes Temp-HOME samt XDG-Ordnern. Die Ausgabe kommt je Teil in eine Datei neben TMPDIR und
# erscheint unten in fester Reihenfolge.
umzug_teile=()
umzug_pids=()
umzug_ordner=()
umzug_stoppen() {
    local p
    for p in "${umzug_pids[@]}"; do kill "$p" 2>/dev/null; done
    for p in "${umzug_ordner[@]}"; do rm -rf "$p"; done
    exit 130
}
trap umzug_stoppen INT TERM
for t in tests/test_umzug_*.py; do
    [ -e "$t" ] || continue
    o="$(mktemp -d)"
    h="$o/tmp/heim"
    x="$o/xdg"
    mkdir -p "$h/run" "$x/config" "$x/data" "$x/state" "$x/cache"
    chmod 700 "$h/run"
    env -u DBUS_SESSION_BUS_ADDRESS -u WAYLAND_DISPLAY -u DISPLAY TMPDIR="$o/tmp" \
        HOME="$h" XDG_CONFIG_HOME="$x/config" XDG_DATA_HOME="$x/data" XDG_STATE_HOME="$x/state" \
        XDG_CACHE_HOME="$x/cache" XDG_RUNTIME_DIR="$h/run" python3 "$t" >"$o/ausgabe.txt" 2>&1 </dev/null &
    umzug_pids+=("$!")
    umzug_teile+=("$t")
    umzug_ordner+=("$o")
done
# == Ende Umzug: Teile starten ==

for t in tests/test_*.py; do
    case "$t" in tests/test_umzug_*.py) continue ;; esac   # laufen nebenher (oben), Ausgabe unten
    step "$t"
    case "$t" in
        tests/test_get.py|tests/test_bootstrap*.py|tests/test_hypr_einrichten*.py)
            # Nachtlauf vom 10.12.2026, Teil 1 (CI zu 59fe68a): auch die Tests von «alpe einrichten» unter Hyprland
            # (D4.1, D4.3) brechen ab, wenn HOME nicht unter einem Temp-Ordner liegt
            # F2 (Plan 6.4): bricht ab, wenn HOME nicht unter einem Temp-Ordner liegt – eigenes HOME und alle
            # XDG-Ordner in einem Temp-Ordner, ohne Session-Bus und Display; anders als die Teile des Umzugs ohne
            # eigenes TMPDIR (läuft nicht nebenher; die Selbstprobe zählt nur Ordner mit dem Präfix alpe-test-get-)
            o="$(mktemp -d)"
            mkdir -p "$o/.config" "$o/.local/share" "$o/.local/state" "$o/.cache" "$o/run"
            chmod 700 "$o/run"
            run env -u DBUS_SESSION_BUS_ADDRESS -u WAYLAND_DISPLAY -u DISPLAY HOME="$o" XDG_CONFIG_HOME="$o/.config" \
                XDG_DATA_HOME="$o/.local/share" XDG_STATE_HOME="$o/.local/state" XDG_CACHE_HOME="$o/.cache" \
                XDG_RUNTIME_DIR="$o/run" python3 "$t"
            rm -rf "$o" ;;
        *) run python3 "$t" ;;
    esac
done

# == Umzug: Teile einsammeln ==
for i in "${!umzug_teile[@]}"; do
    step "${umzug_teile[$i]} (nebenher, eigenes Temp-HOME und TMPDIR)"
    wait "${umzug_pids[$i]}"
    rc=$?
    cat "${umzug_ordner[$i]}/ausgabe.txt"
    if [ "$rc" != 0 ]; then
        fails=$((fails + 1))
        printf '\033[31m✗ fehlgeschlagen:\033[0m python3 %s (Rückgabewert %s)\n' "${umzug_teile[$i]}" "$rc"
    fi
    rm -rf "${umzug_ordner[$i]}"
done
trap - INT TERM
# == Ende Umzug: Teile einsammeln ==

step "Namensprüfung (streng seit D7.8: jeder Fund ausserhalb der Ausnahmeliste ist ein Fehler; Plan 2.3.3)"
run bash tools/namen-pruefen.sh --streng

step "Skripte (bash -n)"
# V2 (Plan 0.8 Nr. 149 (1)): je Datei ein Aufruf – «bash -n a b» prüft nur a (b wäre ein Argument); dazu die Skripte
# unter packaging/
for f in get.sh install.sh bootstrap.sh tools/*.sh tools/alpe packaging/*/*.sh; do
    run bash -n "$f"
done
run python3 tools/hyprlock2qml.py lockscreen/hyprlock.conf --json >/dev/null

step "Einstellungsseiten laden (QML)"
if python3 -c 'import PySide6' 2>/dev/null; then
    run env QT_QPA_PLATFORM=offscreen python3 entwicklung/pageharness/loadall.py
    # Alpe: Kürzelseite mit 400 Aktionen – nur sichtbare Zeilen, Suche ohne Hänger; rot bei «Fehler:» oder rc ≠ 0
    run bash -c 'out=$(python3 entwicklung/pageharness/kuerzel_last.py 2>&1); rc=$?; echo "$out"; [ "$rc" = 0 ] && ! grep -q "Fehler:" <<<"$out"'
else
    echo "PySide6 fehlt – übersprungen (pip install PySide6)"
fi

step "Sport-Tab laden (QML, Musterdaten)"
if python3 -c 'import PySide6' 2>/dev/null; then
    # Musterdaten in einem Temp-Ordner neu erzeugen; die eingecheckten bleiben unverändert.
    fixtures="$(mktemp -d)"
    before="$(cd entwicklung/sportharness/fixtures && find . -type f -not -path './cache/*' -print0 | sort -z | xargs -0 sha256sum | sha256sum)"
    cp -r entwicklung/sportharness/fixtures/. "$fixtures/"
    rm -rf "$fixtures/cache"
    export ALPE_SPORT_FIXTURES="$fixtures"
    python3 -c 'import PIL' 2>/dev/null && python3 entwicklung/sportharness/make_fixtures.py >/dev/null
    for scene in tab_wide tab_table tab_detail_narrow tab_hockey tab_nba card rail_closes_detail tab_nati query_supersede table_link league_stats nl_stats player_from_detail stream_chip bar_widget tab_grows; do
        run env QT_QPA_PLATFORM=offscreen SHOT_DELAY=1200 python3 entwicklung/sportharness/shot.py "entwicklung/sportharness/scenes/$scene.qml"
    done
    unset ALPE_SPORT_FIXTURES
    rm -rf "$fixtures"
    after="$(cd entwicklung/sportharness/fixtures && find . -type f -not -path './cache/*' -print0 | sort -z | xargs -0 sha256sum | sha256sum)"
    run test "$before" = "$after"   # eingecheckte Musterdaten unverändert
else
    echo "PySide6 fehlt – übersprungen (pip install PySide6)"
fi

step "Plugin claudeCodeUsage (eigene Tests; Temp-HOME, curl als Attrappe)"
for t in plugins/claudeCodeUsage/tests/test-*.sh; do
    run bash "$t" >/dev/null
done

step "Hintergrunddienst (go test)"
if [ -n "${ALPE_SKIP_GO:-}" ]; then
    echo "ALPE_SKIP_GO gesetzt – übersprungen"
elif command -v go >/dev/null && [ -d "$ALPE_DIR/core" ]; then
    run bash -c 'cd "$1" && go test ./internal/server -run TestReadAlpeOff -count=1' _ "$ALPE_DIR/core"
else
    echo "go oder $ALPE_DIR/core fehlt – übersprungen"
fi

# Plan 0.8 Nr. 136: PAM-Dienste und Richtlinie des Dienstes (sicherheitsrelevant) bei jedem Lauf, abgeschottet – eigenes
# HOME und alle XDG-Ordner in einem Temp-Ordner, ohne Session-Bus und Display; die Go-Caches werden vor dem Wechsel von
# HOME festgehalten (CLAUDE.md, Plan 0.8 Nr. 40).
step "Dienst: PAM und Richtlinie (go test -count=1 ./internal/pam ./internal/clipolicy, abgeschottet)"
if [ -n "${ALPE_SKIP_GO:-}" ]; then
    echo "ALPE_SKIP_GO gesetzt – übersprungen"
elif command -v go >/dev/null && [ -d "$ALPE_DIR/core" ]; then
    go_heim="$(mktemp -d)"
    mkdir -p "$go_heim/.config" "$go_heim/.local/share" "$go_heim/.local/state" "$go_heim/.cache" "$go_heim/run"
    chmod 700 "$go_heim/run"
    run env -u DBUS_SESSION_BUS_ADDRESS -u WAYLAND_DISPLAY -u DISPLAY \
        GOMODCACHE="$(go env GOMODCACHE)" GOCACHE="$(go env GOCACHE)" GOPATH="$(go env GOPATH)" \
        HOME="$go_heim" XDG_CONFIG_HOME="$go_heim/.config" XDG_DATA_HOME="$go_heim/.local/share" \
        XDG_STATE_HOME="$go_heim/.local/state" XDG_CACHE_HOME="$go_heim/.cache" XDG_RUNTIME_DIR="$go_heim/run" \
        bash -c 'cd "$1" && go test -count=1 ./internal/pam ./internal/clipolicy' _ "$ALPE_DIR/core"
    rm -rf "$go_heim"
else
    echo "go oder $ALPE_DIR/core fehlt – übersprungen"
fi

echo
if [ "$fails" = 0 ]; then printf '\033[32malles grün\033[0m\n'; else printf '\033[31m%d Prüfung(en) fehlgeschlagen\033[0m\n' "$fails"; fi
exit $((fails > 0))
