# Alpe: Startzeilen der Shell unter ~/.config/hypr – die eine Regel für get.sh und «alpe doctor» (Plan 0.8 Nr. 160 (6)).
#
# Zum Einlesen mit «.», nicht zum Ausführen. Erwartet CONFIG (der Ordner, in dem hypr/ liegt, etwa
# ${XDG_CONFIG_HOME:-$HOME/.config}); setzt MARKE, START_RE, DMS_SETUP_RE, SICHER_CONF, SICHER_LUA und die Funktionen
# dms_setup, startzeilen_dateien und startzeilen_zeilen.
#
# get.sh läuft auch als «curl … | bash» ohne Checkout und kann diese Datei darum nicht einlesen: Es trägt den Teil zwischen
# den zwei Marken «hypr-startzeilen: Anfang/Ende» Zeichen für Zeichen gleich; tests/test_hypr_startzeilen.py prüft das,
# tests/test_get.py vergleicht die Ausgabe von «alpe doctor» mit «get.sh --check» an Bäumen mit Ordner-Verweisen.
# == hypr-startzeilen: Anfang (gleich in get.sh und tools/hypr-startzeilen.sh, Plan 0.8 Nr. 160 (6)) ==
MARKE="alpe-get: "
# Startzeile der Shell: «dms … run» (1.0), «alpe start», «alpe-dienst … run» (Deployer, hyprland_lua.go)
START_RE='(^|[^a-zA-Z0-9_-])(dms( +-[a-z-]+)* +run|alpe +start|alpe-dienst( +-[^ ]+)*( +[^ -][^ ]*)? +run)([^a-zA-Z0-9_-]|$)'
# Auflage K2 der Gruppenprüfung (Nr. 158 (1)): «dms setup» in hyprland.lua – dieselbe Regel wie requires() in
# tools/hypr_einrichten.py (RE_REQUIRE: require( "MODUL" ) irgendwo in einer Zeile, die nicht mit «--» beginnt; Modul «dms»
# oder «dms.…»/«dms/…»). tests/test_get.py vergleicht beide an Beispielzeilen.
# alpe-namen-ausnahme: umzug-ende
DMS_SETUP_RE="require\\([[:space:]]*[\"']dms([./][^\"']*)?[\"'][[:space:]]*\\)"
dms_setup() { [ -f "$1" ] && grep -vE '^[[:space:]]*--' "$1" 2>/dev/null | grep -qE "$DMS_SETUP_RE"; }
# alpe-namen-ausnahme: umzug-ende
# Nachtrag F2.4 (6): geändert werden nur vollständige Anweisungen in einer Zeile – conf «exec(-once) = …», Lua
# «hl.exec_cmd("…")» allein in der Zeile; jede andere Zeile mit einer Startzeile wird nur genannt
SICHER_CONF='^[[:space:]]*exec(-once)?[[:space:]]*=.*'
SICHER_LUA='^[[:space:]]*hl\.exec_cmd\("[^"]*"\)[[:space:]]*;?[[:space:]]*$'
startzeilen_dateien() {   # startzeilen_dateien aus|ein
    [ -d "$CONFIG/hypr" ] || return 0
    local muster="$START_RE" f d
    [ "$1" = ein ] && muster="^[[:space:]]*(#|--) ${MARKE}"
    # C1 der Prüfung zu 435f883: find -H folgt nur ~/.config/hypr selbst (ist es ein Verweis, etwa von stow), sonst keinem
    # Verweis – Datei-Verweise kommen als Pfad mit. Ein Ordner-Verweis darunter wird einmal betreten (find -H auf ihn: eine
    # Verweis-Ebene, darin jede Tiefe, auch Datei-Verweise – K3 zu 282d4db), weiteren Ordner-Verweisen folgt es nicht.
    # Geschrieben wird später nur eine Datei, die kein Verweis ist und deren realpath unter realpath ~/.config/hypr liegt
    # (unter_hypr); alles andere wird nur genannt.
    {
        find -H "$CONFIG/hypr" \( -name .dms-backups -o -name .alpe-backups \) -prune \
            -o \( -type f -o -type l \) \( -name '*.conf' -o -name '*.lua' \) -print 2>/dev/null
        find -H "$CONFIG/hypr" -mindepth 1 \( -name .dms-backups -o -name .alpe-backups \) -prune \
            -o -type l -xtype d -print 2>/dev/null | while IFS= read -r d; do
                find -H "$d" \( -type f -o -type l \) \( -name '*.conf' -o -name '*.lua' \) -print 2>/dev/null || true
            done
    } | grep -vE '\.vor-|/\.dms-backups/|/\.alpe-backups/' | sort -u \
      | { declare -A gesehen=(); pfade=(); while IFS= read -r f; do pfade+=("$f"); done
          # C-L1 (Punkt «nach Ermessen» der Prüfung zu 84392b7): Pfade ohne Verweis auf dem Weg zuerst – sonst verdrängte
          # ein Datei-Verweis oder ein Pfad durch einen Ordner-Verweis, der vor dem Ziel sortiert, den direkten Pfad
          for runde in direkt verweis; do
            for f in ${pfade[@]+"${pfade[@]}"}; do
              r="$(realpath -e -- "$f" 2>/dev/null || printf '%s' "$f")"
              if [ "$runde" = direkt ] && [ "$r" != "$(realpath -s -m -- "$f")" ]; then continue; fi
              if [ "$runde" = verweis ] && [ "$r" = "$(realpath -s -m -- "$f")" ]; then continue; fi
              [ -f "$f" ] && grep -qE -- "$muster" "$f" 2>/dev/null || continue
              # C-L1 zur Prüfung von 1d8961a: dieselbe Datei unter zwei Pfaden (Ordner-Verweis zurück nach hypr) nur einmal
              [ -z "${gesehen[$r]+x}" ] || continue
              gesehen[$r]=1
              # «aus»: nur Dateien mit einer Startzeile, die noch kein Kommentar ist
              if [ "$1" = ein ] || awk -v re="$START_RE" '$0 !~ /^[[:space:]]*(#|--)/ && $0 ~ re { t = 1 } END { exit !t }' "$f"; then
                  printf '%s\n' "$f"
              fi
            done
          done; } || true
}
startzeilen_zeilen() {   # Plan 0.8 Nr. 160 (6): je aktive Startzeile «DATEI: NR: ZEILE» aus «startzeilen_dateien aus»
    local f
    while IFS= read -r f; do
        [ -n "$f" ] || continue
        DATEI="$f" awk -v re="$START_RE" '$0 !~ /^[[:space:]]*(#|--)/ && $0 ~ re { print ENVIRON["DATEI"] ": " FNR ": " $0 }' "$f"
    done < <(startzeilen_dateien aus)
}
# == hypr-startzeilen: Ende ==
