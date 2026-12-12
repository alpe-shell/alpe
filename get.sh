#!/usr/bin/env bash
# Alpe installieren – ein Befehl:
#
#   curl -fsSL https://raw.githubusercontent.com/alpe-shell/alpe/main/get.sh | bash
#
# Was geschieht (Paketbefehle und Eingriffe in die laufende Sitzung nur nach Rückfrage am Terminal):
#   1. prüft Rechner und Sitzung; hält an bei Alpe 1.0 (Einstellungen, Pakete, Unit oder Drop-ins; dann: alpe update von
#      1.0 – ist 1.1 schon installiert: alpe doctor) und bei einem XDG-Ordner ausserhalb von HOME
#   2. installiert das Paket alpe-shell (Arch/CachyOS: AUR, Fedora/Asahi: COPR alpe-shell/alpe) – nur an einem
#      Terminal und nach Rückfrage; ohne Terminal zeigt es die Befehle und endet mit 1
#   3. empfohlene Pakete (Regenradar, Video-Hintergründe, Terminal im Alpe-Design, KWin-Effekte)
#   4. alpe einrichten, Umschalten (KDE: alpe kde ein; Hyprland: alpe-dienst systemd enable, eigene Startzeilen der
#      Shell auskommentiert), Design
#
# Optionen (bei «| bash» so: curl … | bash -s -- --check):
#   --check       nur zeigen, was getan würde
#   --ja          Fragen ohne Paketbefehl mit der Vorgabe beantworten (Fragen vor einem Paketbefehl kommen immer
#                 am Terminal; ohne Terminal werden die Befehle nur gezeigt)
#   --ohne-design das Design nicht einspielen (eigene Einstellungen bleiben, wie sie sind)
#   --zurueck-start  die von get.sh auskommentierten Startzeilen unter ~/.config/hypr wieder einsetzen
#   --aus-quelle  für die Entwicklung ohne Paket: ~/alpe bauen und nach ~/.local installieren (nur ohne Alpe 1.0 und
#                 ohne Paket alpe-shell); --aus-quelle --zurueck entfernt genau das wieder
set -euo pipefail

REPO_URL="${ALPE_REPO_URL:-https://github.com/alpe-shell/alpe.git}"
# F2.1 (Nachtrag PA1): Quelle des PKGBUILD für den Weg ohne AUR-Helfer – vor dem Merge für die echten Tests überschreibbar
PKGBUILD_URL="${ALPE_PKGBUILD_URL:-https://raw.githubusercontent.com/alpe-shell/alpe/main/packaging/arch/PKGBUILD}"
DIR="${ALPE_HOME:-$HOME/alpe}"
CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}"

# F2.0 (Plan 6.4, Aufteilung von F2; Nachtrag PA2): Was installiert ist, liest get.sh unter der Wurzel ALPE_GET_WURZEL
# (Vorgabe /), nie über den PATH des Rechners; jeder feste Programmpfad entsteht aus ihr. Fremde Programme über
# ALPE_*-Variablen (Namen wie in tools/alpe), das Terminal über ALPE_TTY. Mit dem Testhaken ALPE_GET_NUR_TEMP=1 bricht
# get.sh ab, wenn HOME oder die Wurzel nicht unter einem Temp-Ordner liegt.
WURZEL="${ALPE_GET_WURZEL:-/}"
W="${WURZEL%/}"
TTY="${ALPE_TTY:-/dev/tty}"
PACMAN="${ALPE_PACMAN:-pacman}"
RPM="${ALPE_RPM:-rpm}"
DNF="${ALPE_DNF:-dnf}"
SUDO="${ALPE_SUDO:-sudo}"
GIT="${ALPE_GIT:-git}"
PARU="${ALPE_PARU:-paru}"
YAY="${ALPE_YAY:-yay}"
CURL="${ALPE_CURL:-curl}"
MAKEPKG="${ALPE_MAKEPKG:-makepkg}"
MAKE="${ALPE_MAKE:-make}"   # F2.6 (--aus-quelle); in den Tests eine Attrappe
if [ "${ALPE_GET_NUR_TEMP:-}" = 1 ]; then
    # HOME, die Wurzel, der Ordner der Einstellungen und das Ziel des Klons unter dem Temp-Ordner, nie im echten Home
    # (Prüfung zu F2.0); Pfade aufgelöst, auch wenn es sie noch nicht gibt
    temp_wurzel="$(realpath -m -- "${TMPDIR:-/tmp}" 2>/dev/null || true)"
    echtes_heim="$(getent passwd "$(id -u)" 2>/dev/null | cut -d: -f6 || true)"
    [ -n "$echtes_heim" ] && echtes_heim="$(realpath -m -- "$echtes_heim" 2>/dev/null || true)"
    for pruef in "${HOME:-}" "$WURZEL" "$CONFIG" "$DIR"; do
        echt_pfad="$(realpath -m -- "${pruef:-/}" 2>/dev/null || true)"
        case "$echt_pfad/" in
            "$temp_wurzel"/?*) ;;
            *) printf 'ABBRUCH: %s liegt nicht unter %s (ALPE_GET_NUR_TEMP)\n' "${pruef:-(leer)}" "$temp_wurzel"; exit 2 ;;
        esac
        case "$echt_pfad/" in
            "$echtes_heim"/*)
                [ -n "$echtes_heim" ] && [ "$echtes_heim" != / ] \
                    && { printf 'ABBRUCH: %s liegt im echten Home (ALPE_GET_NUR_TEMP)\n' "$pruef"; exit 2; } ;;
        esac
    done
fi

CHECK=0; YES=0; DESIGN=1; ZURUECK_START=0; AUS_QUELLE=0; ZURUECK=0
for arg in "$@"; do
    case "$arg" in
        --check) CHECK=1 ;;
        --ja|--yes|-y) YES=1 ;;
        --ohne-design) DESIGN=0 ;;
        --zurueck-start) ZURUECK_START=1 ;;
        --aus-quelle) AUS_QUELLE=1 ;;
        --zurueck) ZURUECK=1 ;;
        *) sed -n '2,22p' "$0" 2>/dev/null | sed 's/^# \{0,1\}//'; exit 2 ;;
    esac
done
if [ "$ZURUECK" = 1 ] && [ "$AUS_QUELLE" = 0 ]; then
    sed -n '2,22p' "$0" 2>/dev/null | sed 's/^# \{0,1\}//'; exit 2
fi

bold() { printf '\n\033[1m%s\033[0m\n' "$*"; }
say() { printf '   %s\n' "$*"; }
warn() { printf '   \033[33m!\033[0m %s\n' "$*"; }
die() { printf '\n\033[31mAbgebrochen:\033[0m %s\n' "$*"; exit 1; }
# Programm vorhanden: als Datei unter der Wurzel (usr/bin, usr/local/bin) oder in ~/.local/bin – nicht über den PATH
have() {
    local d
    for d in "$W/usr/bin" "$W/usr/local/bin" "$HOME/.local/bin"; do [ -x "$d/$1" ] && return 0; done
    return 1
}
# Python-Modul vorhanden (h5py): als Ordner unter der Wurzel, ohne python3 zu starten
have_py() {
    local d
    for d in "$W"/usr/lib/python3*/site-packages/"$1" "$W"/usr/lib64/python3*/site-packages/"$1"; do
        [ -d "$d" ] && return 0
    done
    return 1
}

# Fragen kommen vom Terminal, auch wenn das Skript über eine Pipe läuft.
ask() {   # ask "Frage" j|n  -> 0 für ja
    local question="$1" default="$2" answer hint
    [ "$default" = j ] && hint="[J/n]" || hint="[j/N]"
    if [ "$YES" = 1 ] || [ "$CHECK" = 1 ] || ! { : <"$TTY"; } 2>/dev/null; then
        printf '   %s %s %s\n' "$question" "$hint" "$([ "$default" = j ] && echo ja || echo nein)"
        [ "$default" = j ]; return
    fi
    printf '   %s %s ' "$question" "$hint"
    read -r answer <"$TTY" || answer=""
    answer="$(printf '%s' "${answer:-$default}" | tr '[:upper:]' '[:lower:]')"
    case "$answer" in j|ja|y|yes) return 0 ;; *) return 1 ;; esac
}
run() { if [ "$CHECK" = 1 ]; then say "würde: $*"; else "$@"; fi; }
# Paketverwaltungen fragen nach: Eingabe vom Terminal, nie aus der Pipe, in der dieses Skript steckt
# F2.1 (Plan 6.4): Paketbefehle nur an einem Terminal – ohne Terminal nichts ausgeführt (Rückgabewert 1)
run_tty() {
    if [ "$CHECK" = 1 ]; then say "würde: $*"
    elif { : <"$TTY"; } 2>/dev/null; then "$@" <"$TTY"
    else say "kein Terminal – nicht ausgeführt: $*"; return 1; fi
}
# Frage vor einem Paketbefehl: nur am Terminal beantwortet (nicht mit --ja); Vorgabe «nein»; im Probelauf nur gezeigt
ask_paket() {
    local answer
    if [ "$CHECK" = 1 ]; then printf '   %s [j/N] (Probelauf: nichts ausgeführt)\n' "$1"; return 1; fi
    if ! { : <"$TTY"; } 2>/dev/null; then printf '   %s – kein Terminal: nichts installiert\n' "$1"; return 1; fi
    printf '   %s [j/N] ' "$1"
    read -r answer <"$TTY" || answer=""
    case "$answer" in j|J|ja|Ja|JA) return 0 ;; *) return 1 ;; esac
}

cat <<'EOF'

           ▲
          ▟█▙         ▲          A L P E
     ▲   ▟███▙       ▟█▙         Desktop-Shell aus der Schweiz
    ▟█▙ ▟█████▙     ▟███▙        für KDE Plasma und Hyprland
   ▟███▟███████▙   ▟█████▙
EOF

# ---------------------------------------------------------------- 1. Rechner
bold "1. Rechner"
[ "$(id -u)" = 0 ] && [ -z "${ALPE_ALLOW_ROOT:-}" ] && die "Bitte als normaler Benutzer ausführen, nicht als root (sudo fragt Alpe selbst)."
ID="" ID_LIKE="" PRETTY_NAME=""
if [ -r "$W/etc/os-release" ]; then . "$W/etc/os-release"
elif [ -r "$W/usr/lib/os-release" ]; then . "$W/usr/lib/os-release"; fi
family=""
case " ${ID:-} ${ID_LIKE:-} " in
    *" arch "*|*" cachyos "*|*" endeavouros "*|*" manjaro "*) family=arch ;;
    *" fedora "*) family=fedora ;;
esac
desktop="$(printf '%s' "${XDG_CURRENT_DESKTOP:-}" | tr '[:upper:]' '[:lower:]')"
session=""
case "$desktop" in *kde*|*kwin*) session=kde ;; *hyprland*) session=hyprland ;; esac
[ -z "$session" ] && [ -n "${HYPRLAND_INSTANCE_SIGNATURE:-}" ] && session=hyprland
say "${PRETTY_NAME:-unbekanntes System}, $(uname -m), Sitzung: ${XDG_CURRENT_DESKTOP:-unbekannt}"
PKG=(); H5=""; FF=""; GO=(); EXTRA=()
case "$family" in
    arch) PKG=("$SUDO" "$PACMAN" -S --needed); H5=python-h5py; FF=ffmpeg; GO=(go make); EXTRA=() ;;
    # Nr. 156 (4), B2 zu F2.3: ohne -y – dnf zeigt die Transaktion und fragt selbst (wie pacman ohne --noconfirm)
    fedora) PKG=("$SUDO" "$DNF" install); H5=python3-h5py; FF=ffmpeg-free; GO=(golang make); EXTRA=(slurp) ;;
    *) warn "Alpe ist für Arch/CachyOS und Fedora (auch Asahi) gebaut. Hier fehlen die Paketnamen – Pakete bitte selbst installieren." ;;
esac
case "$session" in
    kde) say "KDE Plasma: Alpe ersetzt Plasmas Oberfläche, KWin und alle KDE-Programme bleiben." ;;
    hyprland) say "Hyprland: Alpe startet als Shell von Hyprland." ;;
    *) warn "Weder KDE Plasma noch Hyprland erkannt. Getestet ist Alpe unter KDE Plasma 6.8 (KWin) und Hyprland."
       ask "Trotzdem weiter?" n || exit 0 ;;
esac

# Was Alpe selbst installiert, merkt es sich – «alpe entfernen --alles» zeigt genau das an und nennt den Befehl zum
# Entfernen (es entfernt selbst keine Pakete).
LEDGER="$CONFIG/alpe/pakete"
installed_pkg() {   # in der Paketdatenbank (Arch: var/lib/pacman/local unter der Wurzel, gelesen; Fedora: rpm -q)
    local d
    case "$family" in
        arch)
            for d in "$W"/var/lib/pacman/local/"$1"-*/desc; do
                [ -f "$d" ] && [ "$(sed -n '/^%NAME%$/{n;p;q}' "$d")" = "$1" ] && return 0
            done
            # wie «pacman -Q NAME»: auch ein Paket, das den Namen über %PROVIDES% liefert (NAME oder NAME=Fassung),
            # etwa kwin-effect-rounded-corners-git (K1 der Prüfung zu F2.0) – ein Lauf von awk über alle Einträge
            [ -d "$W/var/lib/pacman/local" ] || return 1
            awk -v n="$1" '/^%PROVIDES%$/ { p = 1; next } /^%/ { p = 0 }
                p && ($0 == n || index($0, n "=") == 1) { f = 1; exit } END { exit !f }' \
                "$W"/var/lib/pacman/local/*/desc 2>/dev/null ;;
        fedora) "$RPM" -q "$1" >/dev/null 2>&1 ;;
        *) return 1 ;;
    esac
}
# F2.3 (Plan 6.4): Merkliste der von get.sh installierten Pakete. Vor jeder Installation stehen die neuen Pakete in
# LEDGER.offen; danach – und zu Beginn jedes Laufs vor den Halten, falls ein Lauf dazwischen abbrach – trägt nachtragen()
# die installierten davon in LEDGER nach: nie doppelt, die bestehende Liste bleibt als Anfang unverändert (fehlt ihr das
# Zeilenende, kommt es dazu), geschrieben über eine Temp-Datei und Umbenennen; LEDGER.offen geht erst danach weg. Im
# Probelauf wird nichts geschrieben.
# Testhaken (Punkt 2.2): ALPE_GET_ABBRUCH=N bricht an der N-ten Abbruchstelle mit 99 ab – nur mit ALPE_GET_NUR_TEMP=1
abbruch_zaehler=0
abbruchstelle() {   # abbruchstelle BESCHREIBUNG
    [ "${ALPE_GET_NUR_TEMP:-}" = 1 ] && [ -n "${ALPE_GET_ABBRUCH:-}" ] || return 0
    abbruch_zaehler=$((abbruch_zaehler + 1))
    if [ "$abbruch_zaehler" = "$ALPE_GET_ABBRUCH" ]; then
        printf 'ABBRUCH (erzwungen) an Stelle %s: %s\n' "$abbruch_zaehler" "$1"
        exit 99
    fi
}
merken_vorher() {   # merken_vorher paket…   (Rückgabewert ungleich 0: dann kein Paketbefehl)
    [ "$CHECK" = 1 ] && return 0
    mkdir -p "$(dirname "$LEDGER")" || return 1
    { cat "$LEDGER.offen" 2>/dev/null; printf '%s\n' "$@"; } > "$LEDGER.offen.neu" || return 1
    mv -f "$LEDGER.offen.neu" "$LEDGER.offen" || return 1
    abbruchstelle "nach dem Vermerk pakete.offen, vor dem Paketbefehl"
}
nachtragen() {
    [ "$CHECK" = 1 ] && return 0
    [ -f "$LEDGER.offen" ] || return 0
    if [ -e "$LEDGER" ] && [ ! -r "$LEDGER" ]; then
        warn "Merkliste ${LEDGER/#"$HOME"/\~} nicht lesbar – nichts nachgetragen (pakete.offen bleibt)"
        return 1
    fi
    local p neu=()
    while IFS= read -r p; do
        [ -n "$p" ] || continue
        installed_pkg "$p" || continue
        grep -Fqx -- "$p" "$LEDGER" 2>/dev/null && continue
        printf '%s\n' "${neu[@]}" | grep -Fqx -- "$p" && continue
        neu+=("$p")
    done < "$LEDGER.offen"
    if [ "${#neu[@]}" -gt 0 ]; then
        (
            if [ -s "$LEDGER" ]; then
                cat "$LEDGER" || exit 1
                if [ -n "$(tail -c 1 "$LEDGER")" ]; then printf '\n'; fi
            fi
            printf '%s\n' "${neu[@]}"
        ) > "$LEDGER.neu" || { warn "Merkliste nicht geschrieben – pakete.offen bleibt"; return 1; }
        abbruchstelle "Merkliste pakete.neu geschrieben, vor dem Umbenennen"
        mv -f "$LEDGER.neu" "$LEDGER" || { warn "Merkliste nicht geschrieben – pakete.offen bleibt"; return 1; }
        abbruchstelle "Merkliste umbenannt, vor dem Entfernen von pakete.offen"
    fi
    rm -f "$LEDGER.offen"
}
install_pkgs() {
    [ "${#PKG[@]}" -gt 0 ] || { warn "bitte selbst installieren: $*"; return 1; }
    local p new=() rc=0
    for p in "$@"; do installed_pkg "$p" || new+=("$p"); done
    [ "${#new[@]}" -gt 0 ] || return 0
    merken_vorher "${new[@]}" || { warn "Vermerk für die Merkliste nicht geschrieben – nichts installiert"; return 1; }
    run_tty "${PKG[@]}" "${new[@]}" || rc=$?
    abbruchstelle "nach dem Paketbefehl, vor dem Nachtragen"
    nachtragen
    return "$rc"
}

# ---------------------------------------------------------------- Startzeilen der Shell unter Hyprland (F2.4)
# F2.4 (Plan 6.4): Startet ~/.config/hypr die Shell selbst (exec-once mit «dms run» oder «alpe start», Lua
# hl.exec_cmd("dms run") u. ä.), liefe sie neben alpe.service doppelt. Solche Zeilen kommentiert get.sh nach Rückfrage aus,
# mit der Marke «# alpe-get: » bzw. «-- alpe-get: » (Lua); vorher eine Sicherung <datei>.vor-alpe-get (nur, wenn es sie
# noch nicht gibt – die Marke allein erlaubt den Rückweg), geschrieben über eine Temp-Datei und Umbenennen, nur wenn die
# Datei seit dem Lesen unverändert ist. Rückweg: get.sh --zurueck-start setzt genau die Zeilen mit der Marke wieder ein.
# Sicherungen (*.vor-*, .dms-backups, .alpe-backups) und Kommentarzeilen bleiben unberührt.
# Plan 0.8 Nr. 160 (6): Der Teil zwischen den zwei Marken ist die eine Regel für get.sh und «alpe doctor» – «alpe doctor»
# liest tools/hypr-startzeilen.sh, get.sh (auch als «curl … | bash» ohne Checkout) trägt ihn Zeichen für Zeichen gleich;
# tests/test_hypr_startzeilen.py prüft die Gleichheit, tests/test_get.py vergleicht die Ausgaben von doctor und get.sh.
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
unter_hypr() {   # unter_hypr DATEI – liegt die Datei selbst (realpath) unter realpath ~/.config/hypr?
    local basis real
    basis="$(realpath -e -- "$CONFIG/hypr" 2>/dev/null)" || return 1
    real="$(realpath -e -- "$1" 2>/dev/null)" || return 1
    # C-L1: nie in eine Sicherung schreiben, auch nicht über einen Ordner-Verweis dorthin
    case "$real" in */.dms-backups/*|*/.alpe-backups/*|*.vor-*) return 1 ;; esac
    case "$real" in "$basis"/*) return 0 ;; *) return 1 ;; esac
}
sicherung_anlegen() {   # sicherung_anlegen DATEI – .vor-alpe-get über eine eigene Temp-Datei, exklusiv verknüpft (C2)
    local s="$1.vor-alpe-get" t="$1.vor-alpe-get.alpe-get.neu"
    if [ -e "$s" ] || [ -L "$s" ]; then return 0; fi     # eine vorhandene Sicherung bleibt, wie sie ist
    rm -f -- "$t"
    if ! { ( umask 077; cat -- "$1" > "$t" ) && touch -r "$1" "$t" && chmod --reference="$1" "$t"; }; then
        rm -f -- "$t"; return 1
    fi
    abbruchstelle "Startzeilen: Sicherung als Temp-Datei, vor dem Verknüpfen"
    if ! ln -- "$t" "$s" 2>/dev/null; then rm -f -- "$t"; return 1; fi
    rm -f -- "$t"
}
neue_fassung() {   # neue_fassung aus|ein DATEI KOMMENTAR  – auf stdout, bytegenau (sed lässt Zeilenenden, wie sie sind)
    if [ "$1" = aus ]; then
        local sicher="$SICHER_CONF"
        [ "$3" = "--" ] && sicher="$SICHER_LUA"
        sed -E -e '\%^[[:space:]]*(#|--)%b' -e "\\%${START_RE}%!b" -e "\\%${sicher}%s%^%${3} ${MARKE}%" -- "$2"
    else
        sed -E -e "s%^${3} ${MARKE}%%" -- "$2"
    fi
}
unsichere_zeilen() {   # Startzeilen, die keine vollständige Anweisung in einer Zeile sind (nur nennen)
    local sicher="$SICHER_CONF"
    [ "$2" = "--" ] && sicher="$SICHER_LUA"
    grep -nE -- "$START_RE" "$1" | grep -vE '^[0-9]+:[[:space:]]*(#|--)' | grep -vE "^[0-9]+:${sicher#^}" || true
}
temp_aufraeumen() {   # eigene Temp-Dateien eines abgebrochenen Laufs: nur dieser Name, nur unter ~/.config/hypr (-H wie
                      # bei der Suche), nie in den Sicherungsordnern (K4 zu 282d4db: -delete schaltet -depth ein, dann
                      # wirkt -prune nicht – darum -print und rm je Pfad)
    if [ "$CHECK" = 1 ] || [ ! -d "$CONFIG/hypr" ]; then return 0; fi
    find -H "$CONFIG/hypr" \( -name .dms-backups -o -name .alpe-backups \) -prune \
        -o -name '*.alpe-get.neu' -type f -print 2>/dev/null | while IFS= read -r t; do rm -f -- "$t"; done || true
}
startzeilen_umstellen() {   # startzeilen_umstellen aus|ein   (Rückgabewert 1: etwas nicht umgestellt – von Hand)
    local richtung="$1" f kom summe tmpf rc=0 unsicher geschrieben=0 real
    temp_aufraeumen
    while IFS= read -r f; do
        [ -n "$f" ] || continue
        kom="#"; case "$f" in *.lua) kom="--" ;; esac
        # Nachtrag F2.4 (5), C1: Datei- und Ordner-Verweise, Hardlinks und schreibgeschützte Dateien nur nennen (mv machte
        # sie zur Datei bzw. schriebe ausserhalb von ~/.config/hypr)
        if [ -L "$f" ] || ! unter_hypr "$f" || [ "$(stat -c %h -- "$f")" -gt 1 ] || [ ! -w "$f" ]; then
            warn "${f/#"$HOME"/\~} ist ein Verweis (auch über einen Ordner), ein Hardlink oder schreibgeschützt – bitte von Hand umstellen"
            rc=1
            continue
        fi
        if [ "$richtung" = aus ]; then
            unsicher="$(unsichere_zeilen "$f" "$kom")"
            if [ -n "$unsicher" ]; then
                warn "${f/#"$HOME"/\~}: diese Startzeilen sind keine einzelne Anweisung – bitte von Hand auskommentieren:"
                printf '%s\n' "$unsicher" | sed 's/^/      /'
                rc=1
            fi
        fi
        summe="$(sha256sum < "$f")"
        if [ "$CHECK" = 1 ]; then
            say "würde in ${f/#"$HOME"/\~} $([ "$richtung" = aus ] && echo auskommentieren || echo wieder einsetzen):"
            diff <(cat "$f") <(neue_fassung "$richtung" "$f" "$kom") | sed -n 's/^[<>] /      /p' || true
            continue
        fi
        if cmp -s "$f" <(neue_fassung "$richtung" "$f" "$kom"); then continue; fi
        if [ "$richtung" = aus ] && ! sicherung_anlegen "$f"; then
            warn "Sicherung ${f/#"$HOME"/\~}.vor-alpe-get nicht angelegt – nichts geändert"; rc=1; continue
        fi
        abbruchstelle "Startzeilen: Sicherung da, vor dem Schreiben"
        tmpf="$f.alpe-get.neu"
        neue_fassung "$richtung" "$f" "$kom" > "$tmpf" && chmod --reference="$f" "$tmpf" || { rm -f "$tmpf"; rc=1; continue; }
        abbruchstelle "Startzeilen: Temp-Datei geschrieben, vor dem Umbenennen"
        # Testhaken (nur mit ALPE_GET_NUR_TEMP): eine fremde Änderung zwischen Lesen und Umbenennen
        if [ "${ALPE_GET_NUR_TEMP:-}" = 1 ] && [ -n "${ALPE_GET_STOEREN:-}" ]; then printf '%s\n' "$ALPE_GET_STOEREN" >> "$f"; fi
        if [ "$(sha256sum < "$f")" != "$summe" ]; then
            rm -f "$tmpf"
            warn "${f/#"$HOME"/\~} wurde seit dem Lesen geändert – nichts geschrieben"
            rc=1
            continue
        fi
        mv -f -- "$tmpf" "$f" || { rm -f "$tmpf"; rc=1; continue; }
        geschrieben=1
        if [ "$richtung" = aus ]; then
            say "${f/#"$HOME"/\~}: Startzeile(n) der Shell auskommentiert (Sicherung: .vor-alpe-get)"
            # Frage zu C1 (Weg a): ist ~/.config/hypr ein Verweis (Dotfiles), liegen Marke und Sicherung im Verweisziel
            real="$(realpath -e -- "$f" 2>/dev/null || true)"
            if [ -n "$real" ] && [ "$real" != "$f" ]; then say "   (die Datei liegt im Verweisziel ${real/#"$HOME"/\~})"; fi
        else
            say "${f/#"$HOME"/\~}: Startzeile(n) wieder eingesetzt"
        fi
    done < <(startzeilen_dateien "$richtung")
    if [ "$richtung" = aus ] && [ "$geschrieben" = 1 ]; then
        # T3 der Prüfung zu F2.4: get.sh liegt nicht im Paket – der Rückweg über curl, danach die Unit ausschalten (nur,
        # wenn etwas geschrieben wurde)
        say "zurück: $RUECKWEG_START, dann alpe-dienst systemd disable"
    fi
    return "$rc"
}
# Plan 0.8 Nr. 160 (8): ein Basisordner, der – Verweise aufgelöst – in einer Sicherung liegt (etwa ~/.config als Verweis
# auf ~/.config.vor-phase-a), hält wie im Umzug vor dem Paket an: dieselbe Regel wie basis_in_sicherung() und
# ist_geschuetzt() mit SCHUTZ_NAMEN in tools/umzug.py; tests/test_get.py vergleicht mit «alpe umzug --auskunft xdg» und
# die Muster hier mit SCHUTZ_NAMEN. Liegt ein Basisordner zugleich ausserhalb von HOME, nennt get.sh nur den XDG-Halt
# (der kommt zuerst); «--auskunft xdg» nennt beide Sätze – angehalten wird in beiden Fällen. Nr. 161 (5) (Q5 (b)): ebenso
# halten beide Rückwege (--zurueck-start, --aus-quelle --zurueck) vor jeder Änderung an – wie der Umzug seit A1 in
# Rückweg, «aufraeumen» und «--nur-dateien»; darum steht die Ermittlung hier, vor den Rückwegen.
# alpe-namen-ausnahme: umzug-ende
in_sicherung() {   # in_sicherung PFAD – relativ zu HOME (oder absolut, wenn ausserhalb): in oder unter einer Sicherung?
    local t
    case "/$1/" in
        /.local/bin/alpe.vorher/*|/.local/bin/dms.vor-alpe/*) return 0 ;;
    esac
    # K8-4, KK-1 zu 3.8K: zerlegen nur an «/», ohne Globbing und ohne Bezug zum Arbeitsordner – auch ein Pfadteil mit
    # Zeilenumbruch bleibt ganz (wie fnmatchcase je Pfadteil; «read» las nur bis zum ersten Umbruch); «local -» stellt
    # die Shell-Optionen (set -f) beim Verlassen wieder her
    local -
    set -f
    local IFS=/
    for t in $1; do
        case "$t" in
            .dms-backups|.alpe-backups|*.vor-alpe|*.vor-alpe-*|*.vor-umzug|*.bak|*.dms-backup|*.alpe-backup) return 0 ;;
            layout.vorher*.json|design-sicherung|umzug-1.1|plugins.beiseite|*.vor-phase-a|*.vor-d7|*.vor-undo) return 0 ;;
        esac
    done
    return 1
}
# alpe-namen-ausnahme: umzug-ende
# Prüfung zu 3.5 vom 13.12.2026, N3: «$(…)» schnitte Zeilenumbrüche am Ende eines Pfads ab (Python behält sie) – dann
# prüfte «[ -e … ]» einen anderen Pfad und ein Halt bliebe aus. Darum schreiben realpfad und relativ_zu_heim in eine
# Variable: realpath gibt genau einen Umbruch aus, die Endmarke «.» schützt die Umbrüche des Pfads davor.
realpfad() {   # realpfad NAME OPTION… -- PFAD: realpath nach NAME; scheitert es, PFAD (K8-5: Rückfall statt Abbruch)
    local _n="$1" _x
    shift
    if _x="$(realpath "$@" 2>/dev/null && printf .)"; then
        _x="${_x%.}"
        _x="${_x%$'\n'}"
    else
        _x="${!#}"
    fi
    printf -v "$_n" '%s' "$_x"
}
relativ_zu_heim() {   # relativ_zu_heim NAME PFAD – wie rel() in tools/umzug.py: relativ zu HOME, sonst PFAD (nach NAME)
    local _r
    realpfad _r -ms --relative-to="$HOME" -- "$2"
    [ "$_r" != "$2" ] || _r=..   # Rückfall von realpfad: wie bisher als «ausserhalb» behandeln
    case "$_r" in ..|../*) _r="$2" ;; esac
    printf -v "$1" '%s' "$_r"
}
basis_sicherung=()
realpfad heim_real -m -- "$HOME"
gesehen_basis=" "
for paar in XDG_CONFIG_HOME:.config -:.local XDG_DATA_HOME:.local/share XDG_STATE_HOME:.local/state XDG_CACHE_HOME:.cache; do
    name="${paar%%:*}" b="$HOME/${paar#*:}"
    if [ "$name" != - ]; then
        case "${!name:-}" in /*) b="${!name}" ;; esac
    fi
    realpfad b -ms -- "$b"
    case "$gesehen_basis" in *" $b "*) continue ;; esac
    gesehen_basis="$gesehen_basis$b "
    [ -e "$b" ] || [ -L "$b" ] || continue
    realpfad r -m -- "$b"
    # K8-3: HOME selbst ist «.» (wie os.path.relpath), nicht der absolute Pfad
    case "$r" in "$heim_real") r_rel=. ;; "$heim_real"/*) r_rel="${r#"$heim_real"/}" ;; *) r_rel="$r" ;; esac
    relativ_zu_heim b_rel "$b"
    if in_sicherung "$b_rel" || in_sicherung "$r_rel"; then
        basis_sicherung+=("${b/#"$HOME"/\~} liegt in einer Sicherung (${r/#"$HOME"/\~})")
    fi
done
halt_rueckweg_sicherung() {   # Nr. 161 (5): ein Rückweg hält vor jeder Änderung an (auch im Probelauf, Rückgabewert 1 –
                              # wie der Rückweg und «aufraeumen» des Umzugs mit --check)
    [ "${#basis_sicherung[@]}" -gt 0 ] || return 0
    say "$(IFS=';'; printf '%s' "${basis_sicherung[*]}" | sed 's/;/; /g') – get.sh schreibt nie in eine Sicherung;"
    say "zuerst den Verweis bzw. die XDG-Variable auf einen eigenen Ordner richten, dann den Rückweg nochmals."
    if [ "$CHECK" = 1 ]; then say "Probelauf: der Rückweg hielte hier an, nichts geändert."
    else say "Rückweg angehalten, nichts geändert."; fi
    exit 1
}
RUECKWEG_START="curl -fsSL https://raw.githubusercontent.com/alpe-shell/alpe/main/get.sh | bash -s -- --zurueck-start"
if [ "$ZURUECK_START" = 1 ]; then
    bold "Startzeilen unter ${CONFIG/#"$HOME"/\~}/hypr wieder einsetzen"
    halt_rueckweg_sicherung   # Nr. 161 (5): vor temp_aufraeumen – auch das schriebe unter ~/.config/hypr
    if [ -z "$(startzeilen_dateien ein)" ]; then
        temp_aufraeumen
        say "keine Zeilen mit der Marke «alpe-get:» – nichts zu tun"
        exit 0
    fi
    startzeilen_umstellen ein || exit 1
    [ "$CHECK" = 1 ] && say "Das war ein Probelauf, verändert wurde nichts."
    exit 0
fi

# ---------------------------------------------------------------- Aus der Quelle (F2.6): Dateien und Rückweg
# F2.6 (Plan 6.4, Nachtrag PA5): «make» kennt kein «uninstall». --aus-quelle hält darum vor dem Installieren die
# Dateiliste von «make install DESTDIR=<Temp> PREFIX=~/.local» fest (je Zeile sha256 bzw. «verweis:<Ziel>», Tabulator,
# Pfad unter ~/.local; die Kopie der Unit als Zeile «<sha256>\t@unit»); der Rückweg entfernt genau diese Dateien, soweit
# unverändert. Ein zweiter Lauf behält die Einträge des ersten, die nicht mehr gebaut werden (Frage B-2 der Prüfung zu
# 64f0608, entschieden Weg (b): vereinigen, Plan 0.8 Nr. 156 (7)); eine unveränderte eigene Unit-Kopie wird erneuert, eine
# geänderte bleibt (B-3, Weg (b)).
AQ_PREFIX="$HOME/.local"
AQ_LISTE="$AQ_PREFIX/share/alpe/aus-quelle-dateien"
AQ_UNIT_QUELLE="$AQ_PREFIX/lib/systemd/user/alpe.service"
AQ_UNIT="$CONFIG/systemd/user/alpe.service"
AQ_KOPF="# Angelegt von get.sh --aus-quelle (Alpe), entfernt von get.sh --aus-quelle --zurueck"
aq_eigene_unit() { [ -f "$AQ_UNIT" ] && [ ! -L "$AQ_UNIT" ] && [ "$(head -1 -- "$AQ_UNIT")" = "$AQ_KOPF" ]; }
aq_eintrag() {   # aq_eintrag PFAD – «<sha256>» bzw. «verweis:<Ziel>»; leer, wenn es den Pfad nicht gibt
    if [ -L "$1" ]; then printf 'verweis:%s' "$(readlink -- "$1")"
    elif [ -f "$1" ]; then sha256sum < "$1" | cut -d' ' -f1
    fi
}
aq_gleich() { [ -n "$1" ] && [ "$(aq_eintrag "$2")" = "$1" ]; }   # aq_gleich EINTRAG PFAD
# F2.6-1 (offen notiert am 07.12.): während eines Laufs gilt neben der Liste auch die vorige weiter (AQ_VORHER, angelegt
# vor dem Schreiben der neuen, entfernt erst am Ende eines vollständigen Laufs). Gibt es sie schon (ein früherer Lauf brach
# ab), wird sie um die Einträge der Liste erweitert, bevor die Liste ersetzt wird (Befund 1 der Prüfung zu 10d33a8) – so
# stimmt auch nach mehreren abgebrochenen Läufen hintereinander jede Datei, die ein eigener Bau dort ablegte, mit einem
# Eintrag: der nächste Hinweg setzt fort, der Rückweg entfernt sie.
AQ_VORHER="$AQ_LISTE.vorher"
aq_alle() {   # aq_alle REL – alle Einträge der Liste und der vorigen Liste für REL (je eine Zeile)
    local f
    for f in "$AQ_LISTE" "$AQ_VORHER"; do
        [ -f "$f" ] || continue
        awk -F'\t' -v r="$1" '$2 == r { print $1 }' "$f" 2>/dev/null || true
    done
}
aq_gleich_alt() {   # aq_gleich_alt REL PFAD – stimmt PFAD mit einem Eintrag für REL (Liste oder vorige Liste)?
    local e
    while IFS= read -r e; do aq_gleich "$e" "$2" && return 0; done < <(aq_alle "$1")
    return 1
}
aq_alt() {   # aq_alt REL PFAD – der Eintrag für REL, mit dem PFAD stimmt (sonst der erste; leer, wenn keiner)
    local e erst=""
    while IFS= read -r e; do
        [ -n "$erst" ] || erst="$e"
        if [ -n "${2:-}" ] && aq_gleich "$e" "$2"; then printf '%s' "$e"; return 0; fi
    done < <(aq_alle "$1")
    printf '%s' "$erst"
}
aq_laufzeit() {   # Entscheid Nr. 156 (7), B-5 (b): die Laufzeit-Abhängigkeiten aus PKGBUILD bzw. Spec im Checkout
    local f
    case "$family" in
        arch)
            f="$DIR/packaging/arch/PKGBUILD"
            [ -f "$f" ] && awk '/^depends=\(/ { an = 1 } an { print } an && /\)/ { exit }' "$f" \
                | sed -e 's/^depends=(//' -e 's/)$//' -e "s/'//g" | tr -s ' \n' ' ' | sed 's/^ //; s/ $//' ;;
        fedora)
            f="$DIR/packaging/fedora/alpe-shell.spec"
            [ -f "$f" ] && sed -n 's/^Requires:[[:space:]]*//p' "$f" | sed 's/[[:space:]]*$//' | paste -sd ',' - \
                | sed 's/,/, /g' ;;
    esac
    return 0   # ohne PKGBUILD bzw. Spec im Checkout leer – nie ein Fehler (set -e)
}
aq_eingerichtet() {   # K1 der Prüfung zu 64f0608, nur lesend: ist Alpe eingerichtet bzw. eingeschaltet?
    local w
    if [ -L "$CONFIG/systemd/user/plasma-plasmashell.service" ] \
        && [ "$(readlink -- "$CONFIG/systemd/user/plasma-plasmashell.service")" = /dev/null ]; then
        echo "plasma-plasmashell.service ist maskiert (alpe kde ein) – zurück: ~/.local/bin/alpe kde aus"
    fi
    for w in "$CONFIG"/systemd/user/*.wants/alpe.service; do
        if [ -e "$w" ] || [ -L "$w" ]; then
            echo "alpe.service ist eingeschaltet (${w/#"$HOME"/\~}) – zurück: ~/.local/bin/alpe-dienst systemd disable"
            break
        fi
    done
    if grep -qs '^ShellPackage=org\.alpe\.desktop' "$CONFIG/plasmashellrc"; then
        # F2.6-5: gezielt die Sperre zurück, statt des grossen Eingriffs «alpe entfernen»
        echo "die Sperre von Alpe ist eingestellt (plasmashellrc) – zurück: bash ~/.local/share/alpe/tools/lockscreen.sh use kde"
    fi
}
if [ "$AUS_QUELLE" = 1 ] && [ "$ZURUECK" = 1 ]; then
    bold "Aus der Quelle: zurück"
    halt_rueckweg_sicherung   # Nr. 161 (5): vor jeder Änderung, auch vor dem Halt «noch eingerichtet»
    # K1 (Frage B-1, Weg (a)): ist Alpe noch eingerichtet, bliebe die Sitzung ohne Oberfläche bzw. Sperre – anhalten
    eingerichtet="$(aq_eingerichtet)"
    # F2.6-5: angehalten wird nur, wenn der Rückweg etwas zu entfernen hätte (eine Liste oder eine eigene Unit-Kopie) –
    # bei einem Alpe aus dem Paket ohne Liste wäre der Halt irreführend
    aq_etwas=0
    if [ -f "$AQ_LISTE" ] || [ -f "$AQ_VORHER" ] || aq_eigene_unit; then aq_etwas=1; fi
    if [ -n "$eingerichtet" ] && [ "$aq_etwas" = 1 ]; then
        say "Alpe aus der Quelle ist noch eingerichtet – der Rückweg hält an, nichts entfernt:"
        while IFS= read -r z; do say "   $z"; done <<< "$eingerichtet"
        say "Danach nochmals: get.sh --aus-quelle --zurueck"
        exit 4
    fi
    aq_rc=0
    if [ "$CHECK" = 0 ]; then rm -f -- "$AQ_UNIT.alpe-get.neu" "$AQ_LISTE.alpe-get.neu" "$AQ_VORHER.alpe-get.neu"; fi
    if [ -f "$AQ_LISTE" ] || [ -f "$AQ_VORHER" ]; then
        for f in "$AQ_LISTE" "$AQ_VORHER"; do
            if [ -f "$f" ] && [ ! -r "$f" ]; then warn "Dateiliste ${f/#"$HOME"/\~} nicht lesbar – nichts entfernt"; exit 1; fi
        done
        # F2.6-1: jeder Pfad aus der Liste und der vorigen Liste einmal; eine Datei geht, wenn sie mit einem der Einträge
        # stimmt (ein abgebrochener zweiter Lauf hinterlässt Dateien beider Stände)
        while IFS= read -r rel; do
            [ -n "$rel" ] || continue
            if [ "$rel" = @unit ]; then p="$AQ_UNIT"; else p="$AQ_PREFIX/$rel"; fi
            if [ ! -e "$p" ] && [ ! -L "$p" ]; then continue; fi
            if [ "$rel" = @unit ] && ! aq_eigene_unit; then
                say "bleibt: ${p/#"$HOME"/\~} (nicht von get.sh --aus-quelle)"; aq_rc=1; continue
            fi
            if ! aq_gleich_alt "$rel" "$p"; then
                say "bleibt (seit der Installation geändert): ${p/#"$HOME"/\~}"; aq_rc=1; continue
            fi
            if [ "$CHECK" = 1 ]; then say "würde entfernen: ${p/#"$HOME"/\~}"; continue; fi
            abbruchstelle "Rückweg: vor dem Entfernen von $rel"
            rm -f -- "$p" || { warn "nicht entfernt: ${p/#"$HOME"/\~}"; aq_rc=1; continue; }
            if [ "$rel" = @unit ]; then say "entfernt: ${p/#"$HOME"/\~} – danach: systemctl --user daemon-reload"; fi
        done < <(for f in "$AQ_LISTE" "$AQ_VORHER"; do [ -f "$f" ] && cut -f2 -- "$f"; done | awk '!g[$0]++')
        if aq_eigene_unit && ! { [ -f "$AQ_LISTE" ] && grep -q $'\t@unit$' "$AQ_LISTE"; } \
            && ! { [ -f "$AQ_VORHER" ] && grep -q $'\t@unit$' "$AQ_VORHER"; }; then
            say "bleibt: ${AQ_UNIT/#"$HOME"/\~} (Kopie von get.sh --aus-quelle ohne Eintrag in der Liste – von Hand)"; aq_rc=1
        fi
    else
        say "keine Dateiliste (${AQ_LISTE/#"$HOME"/\~}) – nichts aus der Quelle installiert oder schon entfernt"
        if aq_eigene_unit; then
            say "bleibt: ${AQ_UNIT/#"$HOME"/\~} (Kopie von get.sh --aus-quelle, ohne Liste nicht geprüft – von Hand)"; aq_rc=1
        fi
    fi
    if [ "$CHECK" = 1 ]; then say "Das war ein Probelauf, verändert wurde nichts."; exit "$aq_rc"; fi
    # die Liste geht zuletzt und nur, wenn alles weg ist – sonst setzt ein zweiter Lauf fort
    if [ "$aq_rc" = 0 ]; then
        if [ -f "$AQ_LISTE" ] || [ -f "$AQ_VORHER" ]; then
            # F2.6-1: zuerst die vorige, dann die Liste – ein Abbruch dazwischen lässt die Liste für einen zweiten Lauf
            if [ -f "$AQ_VORHER" ]; then
                rm -f -- "$AQ_VORHER" || { warn "vorige Dateiliste nicht entfernt"; exit 1; }
                # Befund 2 der Prüfung zu 10d33a8: auch dieser Zustand ist eine Abbruchstelle (nur, wenn es eine vorige gab)
                abbruchstelle "Rückweg: vorige Liste entfernt, vor der Liste"
            fi
            rm -f -- "$AQ_LISTE" || { warn "Dateiliste nicht entfernt"; exit 1; }
            say "Dateien aus der Liste entfernt (leere Ordner unter ~/.local bleiben)"
        fi
    else
        say "Bis auf die genannten Dateien entfernt; die Liste bleibt – ein zweiter Lauf setzt fort."
    fi
    say "~/alpe bleibt (eigener Ordner)."
    # Entscheid Nr. 156 (7), B-7 (c): ein nur ausgeschaltetes, noch laufendes alpe.service läuft bis zum Abmelden weiter
    # (aus ~/.local) – nur ein Hinweis, nichts abgefragt
    say "Läuft Alpe noch (nur ausgeschaltet, nicht angehalten), läuft es bis zum Abmelden weiter – danach ist es weg."
    exit "$aq_rc"
fi

# ---------------------------------------------------------------- Alpe 1.0 und XDG-Ordner (F2.2)
# F2.2 (Plan 6.4, Nachtrag PA3; Frage B7 entschieden Weg (b), Plan 0.8 Nr. 156 (1)): Ist Alpe 1.0 eingerichtet –
# Einstellungen unter ~/.config/dms, ein Paket von 1.0 (dieselbe Liste wie PAKETE_10 in tools/umzug.py), die Unit
# dms.service eingeschaltet oder Drop-ins an ihr (wie befund()) – oder liegt ein XDG-Ordner ausserhalb von HOME (dieselbe
# Regel wie xdg_ausserhalb() in tools/umzug.py, Nr. 155 (7)), hält get.sh vor dem Paket an: nichts installiert, nichts
# eingerichtet. Der Text nennt mit ~/alpe als Repository «alpe update» dort (Plan 7.1), sonst den Paketbefehl des Systems
# und danach «alpe umzug --check». Ist 1.1 schon installiert (Weg (c)), hält get.sh nur bei dem an, was befund() als
# erkannt zählt, und nennt «alpe doctor»; liegen nur noch Pakete von 1.0, ist das ein Hinweis mit dem Befehl zum
# Entfernen, kein Halt (Frage B1, entschieden Weg (c), Nr. 156 (2)).
xdg_aussen=()
for name in XDG_CONFIG_HOME XDG_STATE_HOME XDG_CACHE_HOME XDG_DATA_HOME; do
    wert="${!name:-}"
    case "$wert" in
        /*) case "$(realpath -ms --relative-to="$HOME" -- "$wert" 2>/dev/null || true)" in
                ..|../*) xdg_aussen+=("$name=$wert") ;;
            esac ;;
    esac
done
# Plan 0.8 Nr. 160 (8): basis_sicherung (ein Basisordner in einer Sicherung) wird seit Nr. 161 (5) vor den Rückwegen
# ermittelt (oben, vor --zurueck-start); hier hält get.sh damit vor dem Paket an (unten, nach dem XDG-Halt).
# wie befund() in tools/umzug.py (K2 der Prüfung zu F2.2): Einstellungen (Datei), ein Verweis dms.service in jedem
# Ordner *.wants (auch ein verwaister), Drop-ins dms.service.d/*.conf; dazu die Pakete von 1.0
zeichen_10=()
[ -f "$CONFIG/dms/settings.json" ] && zeichen_10+=("${CONFIG/#"$HOME"/\~}/dms/settings.json")
case "$family" in
    arch) pakete_10=(dux-shell dux-gop) ;;
    fedora) pakete_10=(dms dms-cli dgop) ;;
    *) pakete_10=() ;;
esac
# Plan 0.8 Nr. 157 (2): wird ein Paket von 1.0 nur über %PROVIDES% erkannt (etwa dux-shell-git, das dux-shell liefert),
# nennt jeder Befehl den %NAME% des liefernden Pakets – pacman -R nimmt Paketnamen; dieselbe Regel wie
# _pacman_liefernder() in tools/umzug.py. Unter Fedora fragt installed_pkg() «rpm -q NAME» (nur Paketnamen), dort ist
# der Name immer der eigene.
liefernder_name() {   # liefernder_name NAME – gibt den Namen des installierten Pakets aus, das NAME ist oder liefert
    local d
    if [ "$family" = arch ] && [ -d "$W/var/lib/pacman/local" ]; then
        for d in "$W"/var/lib/pacman/local/"$1"-*/desc; do
            [ -f "$d" ] && [ "$(sed -n '/^%NAME%$/{n;p;q}' "$d")" = "$1" ] && { printf '%s\n' "$1"; return 0; }
        done
        awk -v n="$1" 'FNR == 1 { p = 0; name = "" } /^%NAME%$/ { getline name; next } /^%PROVIDES%$/ { p = 1; next }
            /^%/ { p = 0 } p && ($0 == n || index($0, n "=") == 1) { print name; f = 1; exit } END { exit !f }' \
            "$W"/var/lib/pacman/local/*/desc 2>/dev/null && return 0
    fi
    printf '%s\n' "$1"
}
pakete_10_da=()
for p in "${pakete_10[@]}"; do
    installed_pkg "$p" || continue
    n="$(liefernder_name "$p")"
    if [ "$n" = "$p" ]; then zeichen_10+=("Paket $p"); else zeichen_10+=("Paket $n (liefert $p)"); fi
    case " ${pakete_10_da[*]} " in *" $n "*) ;; *) pakete_10_da+=("$n") ;; esac
done
for wants in "$CONFIG"/systemd/user/*.wants/dms.service; do
    if [ -e "$wants" ] || [ -L "$wants" ]; then zeichen_10+=("dms.service eingeschaltet"); break; fi
done
for dropin in "$CONFIG"/systemd/user/dms.service.d/*.conf; do
    if [ -e "$dropin" ] || [ -L "$dropin" ]; then zeichen_10+=("Drop-ins an dms.service"); break; fi
done
# Entscheid Nr. 156 (2): was befund() als «erkannt» zählt – alles ausser den Paketen
befund_10=()
for z in "${zeichen_10[@]}"; do case "$z" in "Paket "*) ;; *) befund_10+=("$z") ;; esac; done
# Plan 7.11 (0.8 Nr. 157 (6)): Merkmale von Alpe 1.0 – eine Kopie der Liste MERKMALE_10 in tools/umzug.py (get.sh läuft
# vor dem Paket, ohne dieses Werkzeug); tests/test_umzug_merkmale.py vergleicht beide je Testbaum. Pfade wie zeige() dort.
# alpe-namen-ausnahme: umzug-ende – Merkmale von 1.0 (Unit und Ordner von 1.0)
merkmal_zeige() { case "$1" in "$HOME"/*) printf '%s\n' "~/${1#"$HOME"/}" ;; *) printf '%s\n' "$1" ;; esac; }
# D3.7 (Nachtrag zu Nr. 157, Merkmale 3 und 6, Weg (c)) – wie baum_wie_10() und zweig_alpe() in tools/umzug.py: ein Baum im
# Aufbau des Repositorys von 1.0 (BASE und mindestens eine shell/*.patch, kein shell/shell.qml); ein Arbeitsbaum auf dem
# Zweig alpe (erste Zeile von HEAD, .git als Ordner oder Datei «gitdir: …»)
baum_wie_10() {
    local b="$1" p
    [ -f "$b/BASE" ] || return 1
    { [ -e "$b/shell/shell.qml" ] || [ -L "$b/shell/shell.qml" ]; } && return 1
    for p in "$b"/shell/*.patch; do { [ -e "$p" ] || [ -L "$p" ]; } && return 0; done
    return 1
}
zweig_alpe() {
    local g="$1/.git" z
    if [ -f "$g" ]; then
        z="$(sed -n 's/^[[:space:]]*gitdir:[[:space:]]*//p' "$g" | head -n 1)"
        z="${z%"${z##*[![:space:]]}"}"
        [ -n "$z" ] || return 1
        case "$z" in /*) g="$z" ;; *) g="$1/$z" ;; esac
    fi
    z="$(head -n 1 "$g/HEAD" 2>/dev/null)" || return 1
    z="${z#"${z%%[![:space:]]*}"}"; z="${z%"${z##*[![:space:]]}"}"
    [ "$z" = "ref: refs/heads/alpe" ]
}
merkmale_10() {   # gibt die Merkmale je Zeile aus, in der Reihenfolge der Liste
    local p ordner id ziel
    for p in "$CONFIG/systemd/user/dms.service.d/zz-alpe-name.conf" "$CONFIG/systemd/user/dms.service.d/alpe.conf" \
             "$CONFIG/systemd/user/dms.service.d/zz-alpe-backend.conf" "$CONFIG/alpe/kopfleiste-eingerichtet" \
             "$CONFIG/alpe/titelleisten-eingerichtet-2"; do
        if { [ -e "$p" ] || [ -L "$p" ]; } && [ ! -d "$p" ]; then merkmal_zeige "$p"; fi
    done
    p="$HOME/.local/bin/alpe"
    if [ -L "$p" ]; then
        case "$(readlink -- "$p")" in
            # K30 der Prüfung zu D3.7: liefert readlink -f nichts (toter Verweis, Ordner davor fehlt), kein Baum – sonst
            # prüfte baum_wie_10 «.», den Arbeitsordner
            */tools/alpe)
                ziel="$(readlink -f -- "$p" 2>/dev/null)" || ziel=""
                [ -n "$ziel" ] && baum_wie_10 "$(dirname -- "$(dirname -- "$ziel")")" && merkmal_zeige "$p" ;;
        esac
    fi
    for ordner in "$CONFIG"/dms/plugins/*/; do
        [ -d "$ordner" ] || continue
        ordner="${ordner%/}"
        # K2 der Prüfung zu D3.1: wie _PLUGIN_ID_RE im Umzug – zeilenweise, nur Leerzeichen und Tabulatoren ([:blank:]),
        # -a: auch eine Datei mit NUL-Byte wird als Text gelesen (sonst gäbe grep nichts aus)
        id="$(grep -a -o '"id"[[:blank:]]*:[[:blank:]]*"[^"]*"' "$ordner/plugin.json" 2>/dev/null | head -n 1 \
              | sed 's/.*"\([^"]*\)"$/\1/')" || true
        case "$id" in alpeMeteoSwiss|alpeRadar|alpeSport) merkmal_zeige "$ordner" ;; esac
    done
    p="$CONFIG/hypr/alpe.conf"
    if { [ -e "$p" ] || [ -L "$p" ]; } && [ ! -d "$p" ]; then merkmal_zeige "$p"; fi
    if [ -d "$HOME/alpe" ] && { [ -e "$HOME/alpe/.git" ] || [ -L "$HOME/alpe/.git" ]; } && baum_wie_10 "$HOME/alpe"; then
        merkmal_zeige "$HOME/alpe"
    fi
    if [ -d "$HOME/dux-shell" ] && zweig_alpe "$HOME/dux-shell"; then merkmal_zeige "$HOME/dux-shell"; fi
}
# alpe-namen-ausnahme: umzug-ende
merkmale_10_da=()
while IFS= read -r z; do [ -n "$z" ] && merkmale_10_da+=("$z"); done < <(merkmale_10)
# Plan 0.8 Nr. 158 (7): die Zeile «… keine» nur, wenn Spuren von DMS da sind (zeichen_10: Einstellungen, Unit, Drop-ins,
# Pakete) – auf einem Rechner ohne jede Spur sagte sie nichts. Merkmale ohne Spur (Reste von 1.0) nennt sie weiter
# (Auflage K4 der Gruppenprüfung)
if [ "$CHECK" = 1 ] && { [ "${#zeichen_10[@]}" -gt 0 ] || [ "${#merkmale_10_da[@]}" -gt 0 ]; }; then
    if [ "${#merkmale_10_da[@]}" -gt 0 ]; then
        say "Merkmale von Alpe 1.0: $(printf '%s|' "${merkmale_10_da[@]}" | sed 's/|$//; s/|/, /g')"
    else
        say "Merkmale von Alpe 1.0: keine"
    fi
fi
# KB2 der Prüfung zu F2.3: ein früherer Lauf brach zwischen Paketbefehl und Merkliste ab – jetzt nachtragen, vor den
# Halten (nicht im Probelauf); K8-2 der Prüfung zu Nr. 160 (8): nicht, wenn ein Basisordner in einer Sicherung liegt –
# die Merkliste liegt unter $CONFIG/alpe, es würde in die Sicherung geschrieben
if [ "${#basis_sicherung[@]}" -eq 0 ]; then nachtragen || true; fi
alpe_11_da=0
installed_pkg alpe-shell && alpe_11_da=1
halt_vor_paket() {   # halt_vor_paket ZEILE…: anhalten, im Probelauf mit 0, sonst mit 1
    bold "Halt"
    local z
    for z in "$@"; do say "$z"; done
    if [ "$CHECK" = 1 ]; then say "Probelauf: get.sh hielte hier an – nichts installiert, nichts eingerichtet."; exit 0; fi
    say "Nichts installiert, nichts eingerichtet."
    exit 1
}
if [ "${#xdg_aussen[@]}" -gt 0 ]; then
    halt_vor_paket "$(IFS=,; printf '%s' "${xdg_aussen[*]}" | sed 's/,/, /g') ausserhalb von HOME – diesen Aufbau bitte" \
        "von Hand umziehen bzw. einrichten (der Umzug und get.sh kennen nur Ordner unter HOME)."
fi
if [ "${#basis_sicherung[@]}" -gt 0 ]; then
    halt_vor_paket "$(IFS=';'; printf '%s' "${basis_sicherung[*]}" | sed 's/;/; /g') – get.sh und der Umzug schreiben nie" \
        "in eine Sicherung; zuerst den Verweis bzw. die XDG-Variable auf einen eigenen Ordner richten."
fi
pakete_zeile=()
if [ "${#pakete_10_da[@]}" -gt 0 ]; then
    if [ "$family" = fedora ]; then
        # K-b der Prüfung zu F2.4: ob «dnf remove --assumeno» ohne root läuft, ist unbelegt – nur der Befehl mit sudo
        # (dnf zeigt die Transaktion und fragt)
        pakete_zeile=("Pakete von 1.0 entfernen (dnf zeigt vorher, was es entfernt, und fragt): sudo dnf remove ${pakete_10_da[*]}")
    else
        pakete_zeile=("Pakete von 1.0 entfernen – zuerst anzeigen: pacman -Rs --print ${pakete_10_da[*]}, dann: sudo pacman -Rns ${pakete_10_da[*]}")
    fi
fi
# alpe-namen-ausnahme: umzug-ende – «DMS erkannt» (Plan 7.11)
# Plan 7.11 (D3.6, 0.8 Nr. 157 (6)): Spuren oder Pakete von DMS, aber kein Merkmal von Alpe 1.0 – «DMS erkannt», wie
# _art() in tools/umzug.py: kein Halt als 1.0, sondern ein Absatz (Alpe kommt neben DMS, DMS bleibt installiert, nicht
# beide Shells zugleich, unter Hyprland der Befehl zum Ausschalten – Nr. 159 (6)), dann nach Rückfrage weiter; mit
# installiertem alpe-shell nur ein Hinweis, kein Rat zum Entfernen der Pakete. Unter KDE sagt der Absatz, dass Schritt 4
# dms.service ausschaltet und wie es zurückkommt (Plan 0.8 Nr. 158 (3), seit Nr. 159 (5): «alpe kde ein» hält nur fest,
# ob dms.service eingeschaltet war; «alpe kde aus» und «alpe entfernen» schalten es dann wieder ein, nach [Install] der
# Unit – mehr verspricht der Absatz nicht), unter Hyprland, dass er die Startzeilen von DMS bzw. Alpe (Nr. 161 (4)) nach
# Rückfrage auskommentiert.
dms_erkannt=0
[ "${#zeichen_10[@]}" -gt 0 ] && [ "${#merkmale_10_da[@]}" -eq 0 ] && dms_erkannt=1
dms_absatz() {
    local z n=0
    say "DMS erkannt, aber kein Merkmal von Alpe 1.0 ($(IFS=,; printf '%s' "${zeichen_10[*]}" | sed 's/,/, /g'))."
    say "Alpe wird neben DMS installiert: DMS bleibt installiert, seine Einstellungen (~/.config/dms) bleiben, wie sie"
    say "sind. Nicht beide Shells zugleich – alpe.service hält dms.service an (Conflicts=)."
    # Plan 0.8 Nr. 159 (6): der Rat zum Ausschalten nur ausserhalb von KDE – unter KDE übernimmt es Schritt 4 («alpe kde
    # ein», hält fest, ob dms.service eingeschaltet war – Nr. 159 (5)); wer es vorher von Hand tut, bekommt DMS über den
    # Rückweg nicht zurück
    if [ "$session" != kde ]; then
        case " ${zeichen_10[*]} " in
            *"dms.service eingeschaltet"*)
                say "dms.service ist eingeschaltet. Ausschalten (wirkt beim nächsten Anmelden; mit --now endete die laufende"
                say "Oberfläche von DMS sofort):"
                say "   systemctl --user disable dms.service" ;;
        esac
    fi
    if [ "$session" = hyprland ]; then
        # Plan 0.8 Nr. 160 (6): dieselben Zeilen, die «alpe doctor» nennt (startzeilen_zeilen im gemeinsamen Teil). Nr. 161
        # (4) (Q4 (b)): die Überschrift nennt, wen die Zeilen starten – «alpe start» bzw. «alpe-dienst … run» starten Alpe
        # (etwa nach «alpe umzug --von-dms»), doctor nennt sie als «Startzeile von Alpe»
        local zeilen=() wer dms_re='(^|[^a-zA-Z0-9_-])dms( +-[a-z-]+)* +run([^a-zA-Z0-9_-]|$)' d=0 a=0
        while IFS= read -r z; do
            [ -n "$z" ] || continue
            zeilen+=("$z")
            if [[ "${z#*: *: }" =~ $dms_re ]]; then d=1; else a=1; fi
        done < <(startzeilen_zeilen)
        case "$d$a" in 10) wer="von DMS" ;; 01) wer="von Alpe" ;; *) wer="von DMS und Alpe" ;; esac
        for z in ${zeilen[@]+"${zeilen[@]}"}; do
            [ "$n" = 0 ] && say "Startzeilen $wer unter ~/.config/hypr (Schritt 4 kommentiert sie nach Rückfrage aus, wenn"
            [ "$n" = 0 ] && say "«alpe einrichten» durch ist;"
            [ "$n" = 0 ] && say "zurück: get.sh --zurueck-start):"
            n=1
            say "   ${z/#"$HOME"/\~}"
        done
    elif [ "$session" = kde ]; then
        # Plan 0.8 Nr. 159 (5): festgehalten ist für dms.service nur ja oder nein; wiederhergestellt wird der Zustand «nach
        # [Install] der Unit» (systemctl --user enable), nicht mehr versprochen. 0.8 Nr. 162 (6), B-7 (b): «eingeschaltet
        # war» nur einmal, wie im Rat von «alpe doctor»
        say "Unter KDE schaltet Schritt 4 («alpe kde ein») dms.service aus und hält fest, ob es eingeschaltet war"
        say "(~/.config/alpe/kde-vorher); «alpe kde aus» und «alpe entfernen» schalten es dann wieder ein (nach [Install]"
        say "der Unit) und lassen plasmashell maskiert, wenn es das vorher war."
    fi
    say "Die Einstellungen von DMS übernimmt auf Wunsch später «alpe umzug --von-dms» (zuerst ansehen: --check --von-dms)."
}
if [ "$dms_erkannt" = 1 ] && [ "$alpe_11_da" = 1 ]; then
    # mit installiertem alpe-shell: nur ein Hinweis, kein Halt, kein Rat zum Entfernen der Pakete von DMS
    bold "Hinweis"
    dms_absatz
elif [ "$dms_erkannt" = 1 ]; then
    bold "DMS erkannt"
    dms_absatz
    # D3.7 (Nachtrag zu Nr. 157, Merkmale 3 und 6, Weg (c)): die Sperre von --aus-quelle neben DMS (K16 der Prüfung zu
    # D3.6) ist aufgehoben – das Repository von 1.1 unter ~/alpe (mit shell/shell.qml, ohne BASE) und der Verweis
    # ~/.local/bin/alpe aus dessen Installation zählen nicht mehr als Merkmale von Alpe 1.0, der Rechner heisst danach
    # weiter «DMS erkannt»
    if [ "$CHECK" = 1 ]; then
        say "Probelauf: get.sh fragte hier «Alpe neben DMS installieren?» – der Probelauf zeigt weiter, was folgte."
    elif ! { : <"$TTY"; } 2>/dev/null; then
        say "Kein Terminal – get.sh fragt hier, ob Alpe neben DMS installiert werden soll. Nichts installiert, nichts eingerichtet."
        exit 1
    else
        printf '   Alpe neben DMS installieren? [j/N] '
        read -r antwort_dms <"$TTY" || antwort_dms=""
        case "$antwort_dms" in
            j|J|ja|Ja|JA) ;;
            *) say "Nichts installiert, nichts eingerichtet."; exit 1 ;;
        esac
    fi
# alpe-namen-ausnahme: umzug-ende
elif [ "${#befund_10[@]}" -gt 0 ] && [ "$alpe_11_da" = 1 ]; then
    # Weg (c) der Prüfung zu F2.2 (bestätigt mit Nr. 156 (1), (2)): 1.1 ist installiert, von 1.0 liegt noch, was befund()
    # als erkannt zählt – Halt mit «alpe doctor»; liegen auch Pakete von 1.0, dazu der Befehl zum Entfernen
    halt_vor_paket "Alpe 1.1 (alpe-shell) ist installiert; von Alpe 1.0 liegt noch: $(IFS=,; printf '%s' "${zeichen_10[*]}" \
        | sed 's/,/, /g')." "Zustand prüfen: alpe doctor; ist der Umzug fertig: alpe umzug aufraeumen --check." \
        "${pakete_zeile[@]}"
elif [ "${#pakete_10_da[@]}" -gt 0 ] && [ "$alpe_11_da" = 1 ]; then
    # Nr. 156 (2): 1.1 installiert, von 1.0 nur noch Pakete – kein Halt, nur ein Hinweis mit dem Befehl
    bold "Hinweis"
    say "Alpe 1.1 (alpe-shell) ist installiert; von Alpe 1.0 liegen nur noch Pakete: ${pakete_10_da[*]}."
    say "${pakete_zeile[0]}"
elif [ "${#zeichen_10[@]}" -gt 0 ]; then
    # Nr. 156 (1), B7 Weg (b): Halt vor dem Paket; mit ~/alpe als Repository «alpe update» dort, sonst der Paketbefehl
    # des Systems und danach «alpe umzug --check»
    if [ -e "$DIR/.git" ]; then
        halt_vor_paket "Alpe 1.0 ist eingerichtet ($(IFS=,; printf '%s' "${zeichen_10[*]}" | sed 's/,/, /g'))." \
            "Der Weg auf 1.1 ist der Umzug: «alpe update» in ${DIR/#"$HOME"/\~} – es holt den neuen Stand (git pull)," \
            "installiert das Paket alpe-shell nach Rückfrage und zieht dann um."
    else
        case "$family" in
            fedora) paket_cmd="sudo dnf copr enable alpe-shell/alpe, dann: sudo dnf install alpe-shell" ;;
            # N2 der Prüfung zu 7556f88: wie der Weg in Schritt 2 – mit paru bzw. yay ein Befehl; ohne AUR-Helfer zuerst
            # kora aus dem AUR (fehlt es), dann das PKGBUILD
            arch)
                if have paru; then paket_cmd="paru -S --needed alpe-shell"
                elif have yay; then paket_cmd="yay -S --needed alpe-shell"
                elif installed_pkg kora-icon-theme; then
                    paket_cmd="ohne AUR-Helfer: das PKGBUILD von $PKGBUILD_URL, darin makepkg -si"
                else
                    paket_cmd="ohne AUR-Helfer: zuerst kora-icon-theme aus dem AUR (git clone https://aur.archlinux.org/kora-icon-theme.git, darin makepkg -si --asdeps), dann das PKGBUILD von $PKGBUILD_URL, darin makepkg -si"
                fi ;;
            *) paket_cmd="(für dieses System gibt es kein Paket alpe-shell – Arch/CachyOS oder Fedora/Asahi)" ;;
        esac
        halt_vor_paket "Alpe 1.0 ist eingerichtet ($(IFS=,; printf '%s' "${zeichen_10[*]}" | sed 's/,/, /g'))." \
            "Ohne Repository von 1.0 unter ${DIR/#"$HOME"/\~}: zuerst das Paket alpe-shell installieren:" \
            "   $paket_cmd" \
            "danach zeigt «alpe umzug --check», was der Umzug täte (dann: alpe umzug)."
    fi
fi

# ---------------------------------------------------------------- 2. Aus der Quelle (F2.6)
# F2.6 (Plan 6.4, «Fallback»; Nachtrag PA5): Weg ohne Paket für die Entwicklung – nur ohne Alpe 1.0 (die Halte oben) und
# ohne Paket alpe-shell; Abhängigkeiten für den Bau nach Rückfrage wie F2.1; ~/alpe nach Rückfrage geklont (ein
# vorhandenes Repository wird so gebaut, ohne git pull); Dateiliste (oben), dann «make install PREFIX=~/.local»; die Unit
# unter ~/.local/lib/systemd/user liegt nicht im Suchpfad von systemd – darum eine Kopie mit Kopfzeile nach
# ~/.config/systemd/user (exklusiv; eine fremde bleibt – get.sh hält dann nach den Halten für XDG, 1.0 und das Paket, vor
# den Abhängigkeiten an). Liegt unter ~/.local schon etwas an einem Pfad der neuen Liste, das nicht unverändert aus der
# vorigen Liste stammt, hält get.sh vor «make install» an (K4 der Prüfung zu 64f0608). Alles, was schreibt, nur nach
# Rückfrage am Terminal; ohne Terminal nur gezeigt (Rückgabewert 1).
if [ "$AUS_QUELLE" = 1 ]; then
    bold "2. Aus der Quelle (Entwicklung, ohne Paket)"
    if [ "$alpe_11_da" = 1 ]; then
        halt_vor_paket "Das Paket alpe-shell ist installiert – für die Entwicklung daneben: alpe entwicklung ein" \
            "(--aus-quelle ist der Weg ohne Paket; zwei Installationen verdeckten einander)."
    fi
    if { [ -e "$AQ_UNIT" ] || [ -L "$AQ_UNIT" ]; } && ! aq_eigene_unit; then
        halt_vor_paket "${AQ_UNIT/#"$HOME"/\~} gibt es schon (nicht von get.sh --aus-quelle) – sie bleibt."
    fi
    aq_offen=0
    case "$family" in
        arch) aq_deps=(go make git quickshell breeze-icons); aq_aur=(kora-icon-theme) ;;
        fedora) aq_deps=(golang make git quickshell breeze-icon-theme kora-icon-theme); aq_aur=() ;;
        *) halt_vor_paket "Für dieses System kennt get.sh die Pakete für den Bau nicht – Arch/CachyOS oder Fedora/Asahi." ;;
    esac
    aq_fehlt=(); aq_aur_fehlt=()
    for p in "${aq_deps[@]}"; do installed_pkg "$p" || aq_fehlt+=("$p"); done
    for p in "${aq_aur[@]}"; do installed_pkg "$p" || aq_aur_fehlt+=("$p"); done
    if [ "${#aq_fehlt[@]}" -gt 0 ]; then
        say "für den Bau fehlt: ${aq_fehlt[*]}"
        [ "$family" = fedora ] && say "   (quickshell und kora-icon-theme kommen aus dem COPR alpe-shell/alpe: sudo dnf copr enable alpe-shell/alpe)"
        if ask_paket "Jetzt installieren (${PKG[*]} ${aq_fehlt[*]})?"; then
            if [ "$family" = fedora ]; then run_tty "$SUDO" "$DNF" copr enable alpe-shell/alpe || die "COPR nicht eingeschaltet – nichts gebaut."; fi
            install_pkgs "${aq_fehlt[@]}" || die "Pakete für den Bau nicht installiert – nichts gebaut."
        elif [ "$CHECK" = 0 ]; then
            aq_offen=1
        fi
    fi
    if [ "${#aq_aur_fehlt[@]}" -gt 0 ]; then
        # kora kommt unter Arch aus dem AUR – get.sh nennt den Befehl nur (Frage B-6, Weg (b): ohne --asdeps, sonst wäre
        # kora ohne Paket alpe-shell gleich eine Waise)
        say "aus dem AUR, bitte selbst installieren: paru -S ${aq_aur_fehlt[*]} (oder yay)"
        [ "$CHECK" = 1 ] || aq_offen=1
    fi
    if [ -d "$DIR/.git" ]; then
        say "${DIR/#"$HOME"/\~} vorhanden – wird so gebaut, wie es ist (kein git pull)"
    elif [ -e "$DIR" ] || [ -L "$DIR" ]; then
        halt_vor_paket "${DIR/#"$HOME"/\~} gibt es schon, ist aber kein Git-Repository – es bleibt; nichts gebaut."
    elif [ "$aq_offen" = 0 ] && ask_paket "${DIR/#"$HOME"/\~} jetzt klonen ($REPO_URL)?"; then
        "$GIT" clone --quiet "$REPO_URL" "$DIR" </dev/null || die "git clone scheiterte – nichts gebaut."
    else
        [ "$CHECK" = 1 ] && say "würde: git clone $REPO_URL ${DIR/#"$HOME"/\~}"
        [ "$CHECK" = 1 ] || aq_offen=1
    fi
    if [ "$CHECK" = 1 ]; then
        say "würde: make -C ${DIR/#"$HOME"/\~} build; Dateiliste über make install DESTDIR=<Temp> PREFIX=~/.local nach ${AQ_LISTE/#"$HOME"/\~}"
        say "würde: make -C ${DIR/#"$HOME"/\~} install PREFIX=~/.local; Kopie der Unit mit Kopfzeile nach ${AQ_UNIT/#"$HOME"/\~}"
        bold "Fertig"
        say "Das war ein Probelauf, verändert wurde nichts."
        exit 0
    fi
    if [ "$aq_offen" = 1 ] || ! ask_paket "Jetzt bauen und nach ~/.local installieren?"; then
        bold "Fertig"
        say "Nicht alles da bzw. nicht bestätigt – nichts gebaut. Danach an einem Terminal wiederholen; get.sh führt dann aus:"
        say "   make -C ${DIR/#"$HOME"/\~} build; make install in einen Temp-Ordner (Dateiliste); make -C ${DIR/#"$HOME"/\~} install PREFIX=~/.local"
        exit 1
    fi
    "$MAKE" -C "$DIR" build </dev/null || die "make build scheiterte – nichts installiert."
    aq_tmp="$(mktemp -d)" || die "kein Temp-Ordner – nichts installiert."
    trap 'rm -rf "$aq_tmp"; exit 130' INT TERM
    # F2.6-4: der Temp-Ordner geht bei jedem Ausstieg (auch bei einem erzwungenen Abbruch mit 99 und bei die)
    trap 'rm -rf "$aq_tmp"' EXIT
    "$MAKE" -C "$DIR" install DESTDIR="$aq_tmp" PREFIX="$AQ_PREFIX" </dev/null >/dev/null \
        || { rm -rf "$aq_tmp"; die "make install in den Temp-Ordner scheiterte – nichts installiert."; }
    aq_abbruch() { rm -rf "$aq_tmp"; die "$1"; }
    # die Einträge des neuen Baus (K6: jede Prüfsumme 64 Hex-Zeichen, sonst Abbruch; keine leere Liste). F2.6-6: legte
    # make install gar nichts an, fehlt schon der Ordner – dann diese Meldung, nicht die zur Prüfsumme (find scheiterte)
    [ -d "$aq_tmp$AQ_PREFIX" ] || aq_abbruch "make install legte nichts an – nichts installiert."
    find "$aq_tmp$AQ_PREFIX" \( -type f -o -type l \) -print 2>/dev/null | sort | while IFS= read -r q; do
        e="$(aq_eintrag "$q")"
        case "$e" in
            verweis:?*) ;;
            *) [[ "$e" =~ ^[0-9a-f]{64}$ ]] || exit 3 ;;
        esac
        printf '%s\t%s\n' "$e" "${q#"$aq_tmp$AQ_PREFIX"/}"
    done > "$aq_tmp/liste.neu" || aq_abbruch "Prüfsumme einer gebauten Datei nicht lesbar – nichts installiert."
    [ -s "$aq_tmp/liste.neu" ] || aq_abbruch "make install legte nichts an – nichts installiert."
    aq_unit_neu=""
    if [ -f "$aq_tmp$AQ_UNIT_QUELLE" ]; then
        aq_unit_neu="$aq_tmp/unit.neu"
        { printf '%s\n' "$AQ_KOPF"; cat -- "$aq_tmp$AQ_UNIT_QUELLE"; } > "$aq_unit_neu" \
            || aq_abbruch "Kopie der Unit nicht vorbereitet – nichts installiert."
    fi
    # K4: liegt an einem Pfad der neuen Liste schon etwas, das nicht unverändert aus der vorigen Liste stammt (eine fremde
    # Datei, ein Sperrpaket ohne Marke, eine geänderte Datei) – anhalten, nichts installiert
    aq_fremd=()
    while IFS=$'\t' read -r art rel; do
        p="$AQ_PREFIX/$rel"
        if [ ! -e "$p" ] && [ ! -L "$p" ]; then continue; fi
        if aq_gleich_alt "$rel" "$p"; then continue; fi
        aq_fremd+=("${p/#"$HOME"/\~}")
    done < "$aq_tmp/liste.neu"
    if [ "${#aq_fremd[@]}" -gt 0 ]; then
        rm -rf "$aq_tmp"
        bold "Halt"
        say "Unter ~/.local liegt schon, was make install überschriebe (nicht von einem früheren get.sh --aus-quelle oder"
        say "seither geändert) – nichts installiert:"
        for p in "${aq_fremd[@]}"; do say "   $p"; done
        exit 1
    fi
    # B-3, Weg (b): eine eigene Unit-Kopie, die seit der Installation geändert wurde, bleibt (ihr alter Eintrag auch)
    aq_unit_bleibt=0
    if aq_eigene_unit && ! aq_gleich_alt @unit "$AQ_UNIT"; then aq_unit_bleibt=1; fi
    mkdir -p "$(dirname "$AQ_LISTE")" || aq_abbruch "Ordner für die Dateiliste nicht angelegt – nichts installiert."
    # F2.6-1: vor dem Ersetzen der Liste die vorige festhalten (über Temp-Datei und Umbenennen). Gibt es schon eine vorige
    # (ein früherer Lauf brach ab), wird sie um die Einträge der Liste erweitert – je Prüfsumme und Pfad einmal –, damit
    # auch Dateien eines abgebrochenen Laufs, der schon in make install kam, weiter einen Eintrag haben
    if [ -f "$AQ_LISTE" ]; then
        aq_v="$AQ_VORHER.alpe-get.neu"
        if [ -e "$AQ_VORHER" ]; then
            awk '!g[$0]++' "$AQ_VORHER" "$AQ_LISTE" > "$aq_v" && mv -f -- "$aq_v" "$AQ_VORHER" \
                || { rm -f -- "$aq_v"; aq_abbruch "vorige Dateiliste nicht erweitert – nichts installiert."; }
        else
            cp -p -- "$AQ_LISTE" "$aq_v" && mv -f -- "$aq_v" "$AQ_VORHER" \
                || { rm -f -- "$aq_v"; aq_abbruch "vorige Dateiliste nicht festgehalten – nichts installiert."; }
        fi
    fi
    abbruchstelle "Aus der Quelle: vorige Liste festgehalten, vor der neuen Liste"
    # K3 (Frage B-2, Weg (b)): die neue Liste behält die Einträge der vorigen, die nicht mehr gebaut werden (aus der
    # Liste und der vorigen Liste, je einmal). F2.6-3: jeder Teil einzeln geprüft – ein scheiterndes cat oder awk ergäbe
    # sonst eine gekürzte Liste ohne Meldung (errexit wirkt in der Gruppe nicht)
    aq_neu="$AQ_LISTE.alpe-get.neu"
    aq_liste_ok=1
    cat -- "$aq_tmp/liste.neu" > "$aq_neu" || aq_liste_ok=0
    if [ "$aq_liste_ok" = 1 ] && { [ -f "$AQ_LISTE" ] || [ -f "$AQ_VORHER" ]; }; then
        aq_alte=()
        for f in "$AQ_LISTE" "$AQ_VORHER"; do [ -f "$f" ] && aq_alte+=("$f"); done
        awk -F'\t' 'NR == FNR { neu[$2] = 1; next } !($2 in neu) && $2 != "@unit" && !(($1 "\t" $2) in gesehen) {
                        gesehen[$1 "\t" $2] = 1; print }' "$aq_tmp/liste.neu" "${aq_alte[@]}" >> "$aq_neu" || aq_liste_ok=0
    fi
    if [ "$aq_liste_ok" = 1 ]; then
        if [ "$aq_unit_bleibt" = 1 ]; then
            u="$(aq_alt @unit "$AQ_UNIT")"; [ -z "$u" ] || printf '%s\t@unit\n' "$u" >> "$aq_neu" || aq_liste_ok=0
        elif [ -n "$aq_unit_neu" ]; then
            printf '%s\t@unit\n' "$(aq_eintrag "$aq_unit_neu")" >> "$aq_neu" || aq_liste_ok=0
        elif aq_eigene_unit && aq_gleich_alt @unit "$AQ_UNIT"; then
            # F2.6-2: liefert der Bau keine Unit, behält eine unveränderte eigene Kopie ihren Eintrag
            printf '%s\t@unit\n' "$(aq_alt @unit "$AQ_UNIT")" >> "$aq_neu" || aq_liste_ok=0
        fi
    fi
    if [ "$aq_liste_ok" = 1 ] && [ "${ALPE_GET_NUR_TEMP:-}" = 1 ] && [ -n "${ALPE_GET_LISTE_SCHEITERT:-}" ]; then
        aq_liste_ok=0   # Testhaken (F2.6-3): ein scheiternder Teil beim Schreiben der Liste
    fi
    if [ "$aq_liste_ok" != 1 ] || ! mv -f -- "$aq_neu" "$AQ_LISTE"; then
        rm -f -- "$aq_neu"; aq_abbruch "Dateiliste nicht geschrieben – nichts installiert."
    fi
    say "Dateiliste: ${AQ_LISTE/#"$HOME"/\~} ($(wc -l < "$AQ_LISTE") Einträge)"
    abbruchstelle "Aus der Quelle: Dateiliste geschrieben, vor make install"
    "$MAKE" -C "$DIR" install PREFIX="$AQ_PREFIX" </dev/null \
        || aq_abbruch "make install scheiterte – Rückweg: get.sh --aus-quelle --zurueck (entfernt, was in der Liste steht)."
    aq_rc=0
    aq_t="$AQ_UNIT.alpe-get.neu"
    # Befund 6 der Prüfung zu 10d33a8: eine Temp-Datei eines abgebrochenen Laufs geht in jedem Zweig, nicht nur beim Erneuern
    rm -f -- "$aq_t"
    if [ -z "$aq_unit_neu" ]; then
        # K6: ohne Unit kein vollständiger Lauf
        warn "keine Unit unter ${AQ_UNIT_QUELLE/#"$HOME"/\~} – make install unvollständig?"; aq_rc=1
    elif [ "$aq_unit_bleibt" = 1 ]; then
        say "Kopie der Unit wurde seit der Installation geändert – bleibt, wie sie ist (${AQ_UNIT/#"$HOME"/\~})"
    elif aq_eigene_unit && cmp -s -- "$aq_unit_neu" "$AQ_UNIT"; then
        say "Kopie der Unit unverändert (${AQ_UNIT/#"$HOME"/\~})"
    else
        mkdir -p "$(dirname "$AQ_UNIT")" || aq_abbruch "Ordner für die Unit-Kopie nicht angelegt."
        rm -f -- "$aq_t"
        cp -- "$aq_unit_neu" "$aq_t" && chmod 644 "$aq_t" || { rm -f -- "$aq_t"; aq_abbruch "Kopie der Unit nicht angelegt."; }
        abbruchstelle "Aus der Quelle: Unit-Kopie als Temp-Datei, vor dem Verknüpfen"
        if aq_eigene_unit; then
            # eine eigene, unveränderte Kopie wird erneuert (B-3, Weg (b))
            mv -f -- "$aq_t" "$AQ_UNIT" || { rm -f -- "$aq_t"; aq_abbruch "Kopie der Unit nicht erneuert."; }
            say "Kopie der Unit erneuert: ${AQ_UNIT/#"$HOME"/\~}"
        elif ln -- "$aq_t" "$AQ_UNIT" 2>/dev/null; then
            rm -f -- "$aq_t"
            say "Kopie der Unit: ${AQ_UNIT/#"$HOME"/\~} (mit Kopfzeile)"
        else
            rm -f -- "$aq_t"
            aq_abbruch "${AQ_UNIT/#"$HOME"/\~} entstand inzwischen anders – sie bleibt; Rückweg: get.sh --aus-quelle --zurueck"
        fi
    fi
    rm -rf "$aq_tmp"
    trap - INT TERM EXIT
    # F2.6-1: der Lauf ist vollständig – die vorige Liste gilt nicht mehr
    rm -f -- "$AQ_VORHER" || { warn "vorige Dateiliste ${AQ_VORHER/#"$HOME"/\~} nicht entfernt"; aq_rc=1; }
    bold "Fertig"
    say "Alpe aus ${DIR/#"$HOME"/\~} liegt unter ~/.local. Danach: systemctl --user daemon-reload, dann"
    say "~/.local/bin/alpe einrichten (unter KDE: ~/.local/bin/alpe kde ein; unter Hyprland: ~/.local/bin/alpe-dienst systemd enable)."
    # K6 (Plan-Zeile F2.4: der Hinweis auf ~/.local/bin im PATH gilt bei --aus-quelle)
    case ":$PATH:" in
        *":$HOME/.local/bin:"*) ;;
        *) say "~/.local/bin steht nicht im PATH dieser Sitzung – Notizblock und «Öffnen mit» rufen alpe-dienst über den PATH;"
           say "bitte ~/.local/bin in den PATH der Sitzung aufnehmen (etwa in ~/.config/environment.d)." ;;
    esac
    # Frage B-5, entschieden (b) als Text im Schluss (Plan 0.8 Nr. 156 (7)): die Laufzeit-Abhängigkeiten aus PKGBUILD
    # bzw. Spec dieses Checkouts nennen; geprüft werden sie nicht
    aq_lz="$(aq_laufzeit)"
    say "Für den Betrieb braucht Alpe ausserdem die Laufzeit-Abhängigkeiten des Pakets – get.sh prüft sie hier nicht:"
    if [ -n "$aq_lz" ]; then say "   $aq_lz"
    else say "   (siehe PKGBUILD depends bzw. Spec Requires im Repository; mindestens quickshell >= 0.3.2, matugen >= 4.1)"; fi
    say "Die Kopie der Unit verdeckt später die eines Pakets – alpe doctor nennt sie. Unter KDE liegt die Sperre jetzt als"
    say "Nutzerkopie unter ~/.local/share/plasma/shells/org.alpe.desktop (ein späteres Paket nimmt seine erst ohne sie)."
    # F2.6-5: der Rückweg nennt auch die Sperre unter KDE (alpe einrichten stellt sie ein)
    say "Rückweg: zuerst ~/.local/bin/alpe kde aus bzw. ~/.local/bin/alpe-dienst systemd disable, unter KDE dazu die"
    say "Sperre zurück (bash ~/.local/share/alpe/tools/lockscreen.sh use kde), dann"
    say "get.sh --aus-quelle --zurueck (entfernt genau die installierten Dateien, soweit unverändert)."
    exit "$aq_rc"
fi

# ---------------------------------------------------------------- 2. Paket alpe-shell
# F2.1 (Plan 6.4, Aufteilung von F2; Nachtrag PA1): kein DMS mehr. Alpe kommt als Paket alpe-shell – Arch über einen
# AUR-Helfer (paru, yay; kora und breeze über die Abhängigkeiten), ohne AUR-Helfer zuerst kora-icon-theme aus dem AUR
# (--asdeps), dann das PKGBUILD aus dem Repository, je mit makepkg in einem Temp-Ordner (0.8 Nr. 105); Fedora über das
# COPR alpe-shell/alpe. Paketbefehle nur nach Rückfrage am Terminal (auch nicht mit --ja); ohne Terminal werden sie nur
# gezeigt, und der Lauf endet mit 1, ohne etwas einzurichten. Die Zeile mit paru und die Befehle für Fedora gleichen denen
# von «alpe umzug --paket» (tools/umzug.py, paket_befehle); «installiert» heisst hier «in der Paketdatenbank», im Umzug
# «die Dateien des Pakets liegen da» (paket_da).
bold "2. Paket alpe-shell"
paket_fehlt=0
paket_neu=0
aur_name=""
aur_befehl=""
if have paru; then aur_name=paru; aur_befehl="$PARU"; elif have yay; then aur_name=yay; aur_befehl="$YAY"; fi
paket_installieren() {
    local tmp rc=0
    case "$family" in
        fedora)
            run_tty "$SUDO" "$DNF" copr enable alpe-shell/alpe && run_tty "$SUDO" "$DNF" install alpe-shell ;;
        arch)
            if [ -n "$aur_name" ]; then
                run_tty "$aur_befehl" -S --needed alpe-shell
                return
            fi
            for p in git curl makepkg; do have "$p" || { warn "fehlt: $p (base-devel, git, curl)"; return 1; }; done
            tmp="$(mktemp -d)" || return 1
            # K3 der Prüfung zu F2.1: der Temp-Ordner geht auch bei Ctrl-C weg (nur dieser Ordner); Baureste ausserhalb
            # bleiben, wenn makepkg.conf BUILDDIR, PKGDEST oder SRCDEST setzt. Prüfung zu Teil 2 vom 09.12.2026: auch bei
            # jedem anderen vorzeitigen Ende (exit, set -e) – vorher blieb er dann liegen (tmp.*/kora)
            trap 'rm -rf "$tmp"; exit 130' INT TERM
            trap 'rm -rf "$tmp"' EXIT
            if ! installed_pkg kora-icon-theme; then
                # F2.3: auch kora vom Weg ohne AUR-Helfer kommt in die Merkliste; ohne Vermerk kein Paketbefehl (KB4)
                if merken_vorher kora-icon-theme; then
                    "$GIT" clone --quiet --depth 1 https://aur.archlinux.org/kora-icon-theme.git "$tmp/kora" </dev/null \
                        && (cd "$tmp/kora" && run_tty "$MAKEPKG" -si --asdeps) || rc=1
                    abbruchstelle "nach dem Paketbefehl (kora), vor dem Nachtragen"
                    nachtragen || true
                else
                    rc=1
                fi
            fi
            if [ "$rc" = 0 ]; then
                mkdir -p "$tmp/alpe-shell"
                "$CURL" -fsSL "$PKGBUILD_URL" -o "$tmp/alpe-shell/PKGBUILD" </dev/null \
                    && (cd "$tmp/alpe-shell" && run_tty "$MAKEPKG" -si) || rc=1
            fi
            rm -rf "$tmp"
            trap - INT TERM EXIT
            return "$rc" ;;
        *) return 1 ;;
    esac
}
if installed_pkg alpe-shell; then
    say "alpe-shell installiert"
else
    case "$family" in
        arch)
            if [ -n "$aur_name" ]; then
                say "fehlt – wird mit $aur_name installiert (kora und breeze kommen als Abhängigkeiten mit):"
                say "   $aur_name -S --needed alpe-shell"
            else
                say "fehlt – ohne paru oder yay mit makepkg aus dem AUR bzw. dem Repository (in einem Temp-Ordner):"
                installed_pkg kora-icon-theme || say "   git clone https://aur.archlinux.org/kora-icon-theme.git, dann makepkg -si --asdeps"
                say "   PKGBUILD von $PKGBUILD_URL, dann makepkg -si"
                say "   (das PKGBUILD prüft das Archiv der Fassung noch nicht über eine Prüfsumme: sha256sums=('SKIP'))"
            fi ;;
        fedora)
            say "fehlt – aus dem COPR alpe-shell/alpe:"
            say "   sudo dnf copr enable alpe-shell/alpe"
            say "   sudo dnf install alpe-shell" ;;
        *) warn "Für dieses System gibt es kein Paket alpe-shell – Arch/CachyOS oder Fedora/Asahi." ;;
    esac
    # Auftrag vom 08.12.2026, Teil 3: nur nennen, was der Weg wirklich tut – ohne AUR-Helfer kommt kora über makepkg
    # (Zeile oben), mit AUR-Helfer bzw. unter Fedora als Abhängigkeit des Pakets. N2 der Prüfung zu 7556f88: unter Arch
    # entscheidet wie der Weg selbst nur das Paket kora-icon-theme (ein von Hand abgelegtes Thema zählt dort nicht); B5
    # der Prüfung zu Teil 3 vom 08.12.: unter Fedora ebenso (dnf installiert kora als Abhängigkeit, ein abgelegtes Thema
    # ersetzt das Paket nicht)
    if [ "$family" = arch ]; then
        if installed_pkg kora-icon-theme; then say "kora vorhanden (Paket kora-icon-theme)"
        elif [ -z "$aur_name" ]; then say "kora fehlt – kommt zuerst über makepkg (oben), dann das Paket"
        else say "kora kommt mit dem Paket"; fi
    elif [ "$family" = fedora ] && installed_pkg kora-icon-theme; then
        say "kora vorhanden (Paket kora-icon-theme)"
    elif [ -n "$family" ]; then
        say "kora kommt mit dem Paket"
    fi
    if [ -z "$family" ]; then
        paket_fehlt=1
    elif ask_paket "Paket alpe-shell jetzt installieren (sudo fragt nach dem Passwort)?"; then
        paket_installieren || die "Paket nicht installiert – nichts weiter getan."
        paket_neu=1
    else
        paket_fehlt=1
    fi
fi
if [ "$paket_fehlt" = 1 ] && [ "$CHECK" = 0 ]; then
    bold "Fertig"
    if [ -n "$family" ]; then
        say "Das Paket alpe-shell fehlt noch – nichts eingerichtet. Die Befehle stehen oben; danach diesen Befehl"
        say "an einem Terminal wiederholen."
    else
        say "Das Paket alpe-shell fehlt – für dieses System gibt es keines; nichts eingerichtet."
    fi
    exit 1
fi
# F2.2 (PA3): nach dem Paket entscheidet «alpe umzug --offen» des Pakets (fester Pfad unter der Wurzel, nie über den
# PATH): 0 – ein Umzug steht an, anhalten mit dem Hinweis auf «alpe umzug»; 1 – weiter; jeder andere Rückgabewert –
# anhalten, nichts einrichten. get.sh ruft «alpe umzug» nicht selbst auf (B7 Weg (b), Nr. 156 (1)).
halt_nach_paket() {   # K3 der Prüfung zu F2.2: eigener Halt nach dem Paket, mit eigener Meldung
    bold "Halt"
    local z
    for z in "$@"; do say "$z"; done
    if [ "$CHECK" = 1 ]; then say "Probelauf: get.sh hielte hier an – nichts eingerichtet."; exit 0; fi
    if [ "$paket_neu" = 1 ]; then say "alpe-shell ist installiert (in diesem Lauf), nichts eingerichtet."
    else say "alpe-shell ist installiert, nichts eingerichtet."; fi
    exit 1
}
if [ "$paket_fehlt" = 0 ]; then
    # K1 der Prüfung zu F2.2: fehlt der Befehl alpe aus dem Paket oder stürzt das Werkzeug ab (Rückgabewert 1 mit
    # «Traceback», wie doctor es erkennt), gilt das nicht als «nichts steht an»
    [ -x "$W/usr/bin/alpe" ] || halt_nach_paket "Der Befehl alpe aus dem Paket fehlt ($W/usr/bin/alpe) – Paket alpe-shell unvollständig?"
    set +e
    offen="$(ALPE_UMZUG_WURZEL="$WURZEL" "$W/usr/bin/alpe" umzug --offen </dev/null 2>&1)"
    rc_offen=$?
    set -e
    [ "$rc_offen" = 1 ] && [[ "$offen" == *"Traceback (most recent call last)"* ]] && rc_offen="1 (abgestürzt)"
    case "$rc_offen" in
        0) halt_nach_paket "$offen – weiter mit: alpe umzug (zeigt mit «alpe umzug --check» vorher, was geschieht)." ;;
        1) ;;
        *) halt_nach_paket "Stand des Umzugs nicht lesbar («alpe umzug --offen» endete mit $rc_offen):" "$offen" ;;
    esac
fi

# ---------------------------------------------------------------- 3. Empfohlene Pakete (Plan 6.4 Punkt 3; F2.3)
# F2.3: dieselbe Regel wie für das Paket – Paketbefehle nur nach Rückfrage am Terminal (Vorgabe «nein», nicht mit --ja);
# ohne Terminal nur gezeigt, und der Lauf endet dann mit 1 (Plan 6.4, «Aufteilung von F2»).
bold "3. Empfohlene Pakete"
optional_offen=0
empfehlen() {   # empfehlen TEXT WARNUNG paket…
    local text="$1" warnung="$2"
    shift 2
    say "$text"
    if [ "$CHECK" = 1 ]; then
        install_pkgs "$@"                      # Probelauf: zeigt «würde: …»
    elif ask_paket "Mit installieren?"; then
        install_pkgs "$@" || warn "$warnung"
    else
        if kein_terminal; then
            # KB1 der Prüfung zu F2.3: ohne Terminal den Befehl zeigen, nichts ausführen, nichts vermerken
            local p neu=()
            for p in "$@"; do installed_pkg "$p" || neu+=("$p"); done
            [ "${#neu[@]}" -gt 0 ] && say "kein Terminal – nicht ausgeführt: ${PKG[*]} ${neu[*]}"
            optional_offen=1
        fi
        warn "$warnung"
    fi
}
kein_terminal() { ! { : <"$TTY"; } 2>/dev/null; }
opt=()
if [ -n "$family" ]; then
    have_py h5py || opt+=("$H5")
    have ffmpeg || opt+=("$FF")
    for p in "${EXTRA[@]}"; do have "$p" || opt+=("$p"); done
fi
if [ "${#opt[@]}" -gt 0 ]; then
    empfehlen "empfohlen: ${opt[*]} (Regenradar, Video-Hintergründe$([ "$family" = fedora ] && echo ', Fenster anklicken'))" \
        "ohne – einzelne Funktionen fehlen dann" "${opt[@]}"
fi

# Terminal und Systeminfo im Alpe-Design (Einstellungen kommen mit dem Design)
apps=()
have kitty || apps+=(kitty)
have fastfetch || apps+=(fastfetch)
if [ "${#apps[@]}" -gt 0 ] && [ -n "$family" ]; then
    empfehlen "Zum Design gehören: ${apps[*]} (Terminal und Systeminfo mit Alpe-Logo)" \
        "ohne – das Design spielt deren Einstellungen trotzdem ein" "${apps[@]}"
fi

# KDE: Unschärfe und runde Ecken. Beide Effekte gibt es nur im AUR (bzw. COPR) und sie müssen
# nach jedem KWin-Update neu gebaut werden – das AUR-Programm erledigt das beim nächsten Update.
if [ "$session" = kde ]; then
    fx=()
    for p in kwin-effects-better-blur-dx kwin-effect-rounded-corners; do installed_pkg "$p" || fx+=("$p"); done
    aur=""
    aur_befehl=""
    if have paru; then aur=paru; aur_befehl="$PARU"; elif have yay; then aur=yay; aur_befehl="$YAY"; fi
    if [ "${#fx[@]}" -eq 0 ]; then
        say "KWin-Effekte vorhanden (Better Blur DX, abgerundete Ecken)"
    elif [ "$family" = arch ] && [ -n "$aur" ]; then
        say "Für Unschärfe und runde Ecken: ${fx[*]} (AUR, wird mit $aur gebaut, dauert ein paar Minuten)"
        if [ "$CHECK" = 1 ]; then
            run_tty "$aur_befehl" -S --needed "${fx[@]}"      # Probelauf: zeigt «würde: …»
        elif ask_paket "Mit installieren?"; then
            fx_rc=0
            if merken_vorher "${fx[@]}"; then
                run_tty "$aur_befehl" -S --needed "${fx[@]}" || fx_rc=$?
                abbruchstelle "nach dem Paketbefehl, vor dem Nachtragen"
                nachtragen || true
            else
                fx_rc=1
            fi
            [ "$fx_rc" = 0 ] || warn "Effekte nicht installiert – später: $aur -S ${fx[*]}"
        elif kein_terminal; then
            say "kein Terminal – nicht ausgeführt: $aur_befehl -S --needed ${fx[*]}"
            optional_offen=1
        fi
    elif [ "$family" = arch ]; then
        warn "Für Unschärfe und runde Ecken fehlen ${fx[*]} (AUR) – ohne paru oder yay hier nicht installierbar."
    else
        warn "Für Unschärfe und runde Ecken: Better Blur DX und KDE-Rounded-Corners (Fedora: COPR infinality/kwin-effects-better-blur-dx und matinlotfali/KDE-Rounded-Corners)."
    fi
fi

# ---------------------------------------------------------------- 4. Einrichten, Umschalten, Design (F2.4)
# F2.4 (Plan 6.4 Punkt 4, 5): alpe und alpe-dienst aus dem Paket mit festem Pfad unter der Wurzel. Jeder Eingriff in die
# laufende Sitzung – Tastenkürzel über kglobalaccel (alpe einrichten unter KDE, 0.8 Nr. 151 (1)), Umschalten, Design (hält
# die Shell an) – nur nach Rückfrage am Terminal (Vorgabe «nein», nicht mit --ja); ohne Terminal nur gezeigt, der Lauf
# endet dann mit 1. Rückwege: alpe kde aus, alpe-dienst systemd disable, get.sh --zurueck-start, die Sicherung des Designs
# unter ~/.config/alpe/design-sicherung/<Zeit>/.
bold "4. Einrichten"
alpe_bin="$W/usr/bin/alpe"
dienst_bin="$W/usr/bin/alpe-dienst"
schritt4_offen=0
startzeilen_fehler=0
# Frage B der Prüfung zu 435f883 (Rückgabewert, entschieden (b), Nr. 156 (5)): scheitert ein Befehl in Schritt 4, endet
# get.sh mit 1 (das System kann halb umgeschaltet sein); nach «n» bleibt es bei 0
schritt4_fehler=0
kuerzel_gesetzt=0
offene_befehle=()
eingriff_ja=0   # N1 der Prüfung zu 7556f88: hat der Nutzer beim letzten eingriff «j» gesagt (auch wenn der Befehl scheiterte)?
eingriff() {   # eingriff FRAGE BEFEHL…   – Probelauf: zeigen; ohne Terminal: zeigen, merken; sonst nach Rückfrage
    local frage="$1"
    shift
    eingriff_ja=0
    if [ "$CHECK" = 1 ]; then say "würde: $*"; return 1; fi
    if kein_terminal; then say "kein Terminal – nicht ausgeführt: $*"; schritt4_offen=1; return 1; fi
    ask_paket "$frage" || { offene_befehle+=("$*"); return 1; }
    eingriff_ja=1
    run_tty "$@" || { warn "«$*» ging nicht ganz durch – Ausgabe oben"; offene_befehle+=("$*"); schritt4_fehler=1; return 1; }
}
case "$session" in
    kde)
        say "«alpe einrichten» richtet Alpe 1.1 ein und setzt unter KDE die Tastenkürzel (kglobalaccel)."
        einrichten_ok=0
        eingriff "Alpe jetzt einrichten?" "$alpe_bin" einrichten && einrichten_ok=1
        einrichten_ja="$eingriff_ja"
        say "Plasmas Leiste und Desktop durch Alpe ersetzen (zurück: alpe kde aus)."
        if eingriff "Jetzt umschalten?" "$alpe_bin" kde ein --jetzt; then
            # Nr. 156 (5), B-1 (a): Alpe läuft jetzt – «alpe einrichten» erneut, es setzt die Tastenkürzel erst, wenn
            # alpe.service läuft. N1 der Prüfung zu 7556f88: nur, wenn der Nutzer das Einrichten oben angenommen hat
            # (ein Eingriff in die Sitzung nur nach Rückfrage); sonst bleibt es offen und der Schluss nennt es
            if [ "$einrichten_ja" = 1 ]; then
                say "Alpe läuft – «alpe einrichten» nochmals (setzt jetzt die Tastenkürzel):"
                if run_tty "$alpe_bin" einrichten; then
                    kuerzel_gesetzt=1
                    if [ "$einrichten_ok" = 0 ]; then
                        # der erste Aufruf scheiterte, der zweite ging durch: nicht mehr offen, kein Fehler (im Zweig für
                        # KDE setzt nur eingriff schritt4_fehler – das Umschalten ging durch)
                        rest=()
                        for b in "${offene_befehle[@]}"; do [ "$b" = "$alpe_bin einrichten" ] || rest+=("$b"); done
                        offene_befehle=("${rest[@]}")
                        schritt4_fehler=0
                    fi
                else
                    warn "«$alpe_bin einrichten» ging nicht ganz durch – Ausgabe oben"
                    [ "$einrichten_ok" = 1 ] && offene_befehle+=("$alpe_bin einrichten")
                    schritt4_fehler=1
                fi
            fi
        fi ;;
    hyprland)
        # Frage B-2 der Prüfung zu F2.4 (entschieden (b), Nr. 156 (5)): ohne Terminal auch «alpe einrichten» nur zeigen.
        # D4.5 (Plan 7.12, P7, T33): am Terminal mit dem Terminal als Eingabe (run_tty) – «alpe einrichten» legt unter
        # Hyprland ~/.config/hypr/alpe an und fragt dafür selbst; «--ja» beantwortet diese Frage nicht. Rückgabewert 3:
        # abgelehnt, 4: noch keine Konfiguration von Hyprland (Hyprland einmal starten), 5: angehalten (Grund oben) – offen,
        # kein Fehler (K26 der Prüfung zu D4.5); jeder andere Wert ≠ 0 ist ein Fehler
        e_rc=0
        if [ "$CHECK" = 1 ]; then say "würde: $alpe_bin einrichten (legt unter Hyprland ~/.config/hypr/alpe an, fragt vorher)"
        elif kein_terminal; then say "kein Terminal – nicht ausgeführt: $alpe_bin einrichten"; schritt4_offen=1
        else
            run_tty "$alpe_bin" einrichten || e_rc=$?
            case "$e_rc" in
                0) ;;
                3|5) offene_befehle+=("$alpe_bin einrichten") ;;
                4) offene_befehle+=("Hyprland einmal starten (es legt ~/.config/hypr/hyprland.lua an), dann: $alpe_bin einrichten") ;;
                *) warn "«alpe einrichten» ging nicht ganz durch – Ausgabe oben"
                   offene_befehle+=("$alpe_bin einrichten"); schritt4_fehler=1 ;;
            esac
        fi
        # Plan 0.8 Nr. 158 (1) (H11 (b)): «Jetzt einschalten?» nur, wenn «alpe einrichten» durch ist (Rückgabewert 0) –
        # sonst startet niemand hyprland-session.target, das Einschalten bliebe ohne Wirkung, und die Startzeilen der
        # bisherigen Shell wären danach auskommentiert (K27). Dann fragt get.sh nicht, und der Schluss nennt «zuerst alpe
        # einrichten, dann alpe-dienst systemd enable». Nach einem Fehler (1 u. a., T54) ebenso, mit dem Verweis auf die
        # Ausgabe oben. Hinweis 7 der Prüfung zu Teil 0: Ist DMS mit «dms setup» eingerichtet (require("dms.…") in
        # hyprland.lua, «DMS erkannt»), legt «alpe einrichten» nichts an und endet mit 0 – «zuerst alpe einrichten» führte im
        # Kreis; dann nennt der Schluss «alpe umzug --von-dms».
        # Auflagen K1–K3 der Gruppenprüfung: ohne Terminal lief «alpe einrichten» nicht – auch dann nicht «durch» (ohne);
        # «dms setup» erkennt dieselbe Regel wie requires() in tools/hypr_einrichten.py (DMS_SETUP_RE, Vergleichstest in
        # tests/test_get.py), auch im Probelauf
        hypr_durch=0
        if [ "$CHECK" = 0 ] && kein_terminal; then hypr_durch=ohne
        elif [ "$CHECK" = 0 ] && [ "$e_rc" != 0 ]; then hypr_durch=nein
        fi
        # Auflage K-a der Prüfung zu Teil 3: auch ohne Terminal («ohne») – sonst nennte der Schluss «zuerst alpe einrichten»,
        # das bei «dms setup» nichts anlegt
        if { [ "$hypr_durch" = 0 ] || [ "$hypr_durch" = ohne ]; } && [ "$dms_erkannt" = 1 ] \
            && dms_setup "$CONFIG/hypr/hyprland.lua"; then
            hypr_durch=dms
        fi
        case "$hypr_durch:$e_rc" in
            0:*) ;;
            dms:*)
                warn "DMS ist hier mit «dms setup» eingerichtet – «alpe einrichten» legt unter ~/.config/hypr nichts an."
                if [ "$CHECK" = 1 ]; then
                    say "Probelauf: get.sh schaltete deshalb nicht ein (ohne die Dateien unter ~/.config/hypr/alpe startete keine Shell)."
                else
                    say "Nicht eingeschaltet: ohne die Dateien unter ~/.config/hypr/alpe startete nach dem Anmelden keine Shell."
                fi ;;
            ohne:*)
                warn "Nicht eingeschaltet – ohne Terminal lief «alpe einrichten» nicht; die Folge steht im Schluss." ;;
            nein:3|nein:4|nein:5)
                warn "Alpe startet unter Hyprland erst, wenn «alpe einrichten» durch ist (~/.config/hypr/alpe mit start.lua)."
                say "Nicht eingeschaltet: bis dahin startete nach dem Anmelden keine Shell, und die Startzeilen deiner bisherigen"
                say "Shell wären auskommentiert." ;;
            *) warn "Nicht eingeschaltet – die Ausgabe von «alpe einrichten» oben prüfen." ;;
        esac
        if [ "$hypr_durch" != 0 ]; then
            # die offene Zeile zu «alpe einrichten» (oben) durch die Folge ersetzen
            rest=()
            for b in "${offene_befehle[@]}"; do
                case "$b" in "$alpe_bin einrichten"|*", dann: $alpe_bin einrichten") ;; *) rest+=("$b") ;; esac
            done
            offene_befehle=("${rest[@]}")
            # Plan 0.8 Nr. 159 (4): hat der Nutzer eigene Startzeilen der Shell unter ~/.config/hypr, bleibt der Wortlaut
            # und der Hinweis kommt dazu, danach get.sh nochmals laufen zu lassen – es kommentiert sie dann aus; sonst
            # starteten beim nächsten Anmelden zwei Shells. Bei «dms setup» nicht: «alpe umzug --von-dms» übernimmt die
            # Startzeilen von DMS selbst (tools/umzug.py, Schritt Hyprland)
            nochmals=""
            if [ -n "$(startzeilen_dateien aus)" ]; then
                nochmals="; danach get.sh nochmals laufen lassen – es kommentiert die Startzeilen deiner bisherigen Shell unter ~/.config/hypr aus (sonst starten beim nächsten Anmelden zwei Shells)"
            fi
            case "$hypr_durch:$e_rc" in
                dms:*) offene_befehle+=("zuerst $alpe_bin umzug --von-dms (übernimmt die Einrichtung von DMS), dann $dienst_bin systemd enable") ;;
                nein:4) offene_befehle+=("Hyprland einmal starten (es legt ~/.config/hypr/hyprland.lua an), dann: zuerst $alpe_bin einrichten, dann $dienst_bin systemd enable$nochmals") ;;
                *) offene_befehle+=("zuerst $alpe_bin einrichten, dann $dienst_bin systemd enable$nochmals") ;;
            esac
        fi
        say "Hyprland startet Alpe über alpe.service (hyprland-session.target; zurück: alpe-dienst systemd disable)."
        if [ "$hypr_durch" != 0 ]; then
            :   # Nr. 158 (1): nicht angeboten, die Startzeilen bleiben – der Schluss nennt die Folge
        elif [ -n "$(startzeilen_dateien aus)" ]; then
            say "Diese Zeilen starten die Shell schon selbst; neben alpe.service liefen sonst zwei Shells. Auskommentiert"
            say "werden einzelne Anweisungen in einer Zeile; andere Zeilen sowie Dateien, die Verweise, Hardlinks oder"
            say "schreibgeschützt sind, nennt get.sh nur:"
            startzeilen_dateien aus | while IFS= read -r f; do
                grep -nE -- "$START_RE" "$f" | grep -vE '^[0-9]+:[[:space:]]*(#|--)' | sed "s|^|      ${f/#"$HOME"/\~}:|" || true
            done
        fi
        if [ "$hypr_durch" != 0 ]; then
            :
        elif eingriff "Jetzt einschalten?" "$dienst_bin" systemd enable; then
            # Nachtrag F2.4 (1): gelingt das Auskommentieren nicht ganz, laufen zwei Shells – Rückgabewert 1
            startzeilen_umstellen aus || startzeilen_fehler=1
        elif [ "$CHECK" = 1 ]; then
            startzeilen_umstellen aus || true
        fi ;;
    *)
        # Nachtrag F2.4 (7), C3: unbekannte Sitzung – nur zeigen; der Schluss nennt die Befehle als offen
        say "Sitzung unbekannt – von Hand: $alpe_bin einrichten, dann KDE: alpe kde ein, Hyprland: alpe-dienst systemd enable"
        offene_befehle+=("$alpe_bin einrichten" "KDE: $alpe_bin kde ein  bzw.  Hyprland: $dienst_bin systemd enable") ;;
esac
if [ "$DESIGN" = 0 ]; then
    say "Design: übersprungen (--ohne-design)"
elif [ "$session" = kde ] || [ "$session" = hyprland ]; then
    if [ -f "$CONFIG/alpe/settings.json" ]; then
        say "Es gibt schon Einstellungen der Shell. Das Design ersetzt Leiste, Dock, Dash, Farben und Sperrbildschirm (mit Sicherung)."
    fi
    say "Alpe-Design einspielen (die Shell startet dafür kurz neu)."
    eingriff "Design jetzt einspielen?" "$alpe_bin" design apply --ja --variante "$session" || true
else
    say "Design: von Hand mit «alpe design apply --variante kde» bzw. «--variante hyprland»"
    offene_befehle+=("$alpe_bin design apply --variante kde  bzw.  --variante hyprland")
fi

# ---------------------------------------------------------------- Ende
bold "Fertig"
if [ "$CHECK" = 1 ]; then
    say "Das war ein Probelauf, verändert wurde nichts."
elif [ "$startzeilen_fehler" = 1 ]; then
    say "alpe.service ist eingeschaltet, aber nicht alle Startzeilen unter ~/.config/hypr sind auskommentiert (Ausgabe"
    say "oben) – starten sie die Shell, laufen bis dahin zwei. Die genannten Zeilen von Hand prüfen und auskommentieren."
    # K5 zu 282d4db: auch hier die offenen Befehle nennen
    if [ "${#offene_befehle[@]}" -gt 0 ]; then
        say "Noch nicht getan (später von Hand):"
        for b in "${offene_befehle[@]}"; do
            if [ -n "$W" ]; then b="${b//"$W"/}"; fi
            say "   $b"
        done
    fi
    exit 1
elif [ "$optional_offen" = 1 ] || [ "$schritt4_offen" = 1 ]; then
    say "Ohne Terminal nicht alles getan – die Befehle stehen oben; an einem Terminal wiederholen."
    # Auflage K1 der Gruppenprüfung (Nr. 158 (1) «sonst»): auch hier die offenen Befehle, etwa unter Hyprland die Folge
    # «zuerst alpe einrichten, dann alpe-dienst systemd enable»
    if [ "${#offene_befehle[@]}" -gt 0 ]; then
        say "Noch nicht getan (später von Hand):"
        for b in "${offene_befehle[@]}"; do
            if [ -n "$W" ]; then b="${b//"$W"/}"; fi
            say "   $b"
        done
    fi
    exit 1
elif [ "${#offene_befehle[@]}" -gt 0 ]; then
    # T2 der Prüfung zu F2.4: nach «n», einem gescheiterten Befehl oder bei unbekannter Sitzung die offenen Befehle
    # nennen; Frage B (Weg b): ist ein Befehl gescheitert, Rückgabewert 1
    say "Noch nicht getan (später von Hand):"
    for b in "${offene_befehle[@]}"; do
        if [ -n "$W" ]; then b="${b//"$W"/}"; fi
        say "   $b"
    done
    # Frage B-1 der Prüfung zu F2.4 (entschieden (a), Nr. 156 (5)): unter KDE setzt «alpe einrichten» die Tastenkürzel
    # erst, wenn alpe.service läuft – nach einem gelungenen Umschalten ruft get.sh es nochmals (oben); ist das nicht
    # geschehen, dieser Hinweis
    # B5 der Prüfung zu Teil 3 vom 08.12.: nach «n» beim Einrichten lief es nie – dann ohne «nochmals»
    if [ "$session" = kde ] && [ "$kuerzel_gesetzt" != 1 ]; then
        if [ "${einrichten_ja:-0}" = 1 ]; then
            say "Tastenkürzel: nach dem Umschalten «alpe einrichten» nochmals ausführen (setzt sie, sobald Alpe läuft)."
        else
            say "Tastenkürzel: nach dem Umschalten «alpe einrichten» ausführen (setzt sie, sobald Alpe läuft)."
        fi
    fi
    say "Hilfe: alpe help     Zustand prüfen: alpe doctor"
    if [ "$schritt4_fehler" = 1 ]; then exit 1; fi
else
    say "Einmal ab- und wieder anmelden, dann läuft Alpe vollständig."
    say "Hilfe: alpe help     Zustand prüfen: alpe doctor"
fi
