#!/usr/bin/env bash
# Übergang von Alpe 1.0 auf 1.1 (F2.5, Plan 6.4). Alpe 1.1 kommt als Paket alpe-shell (get.sh); bootstrap.sh richtet
# nichts mehr ein und schreibt nur mit --undo.
#
#   bash ~/alpe/bootstrap.sh                nur der Hinweis (Rückgabewert 1)
#   bash ~/alpe/bootstrap.sh --check        steht der Umzug von 1.0 an: dessen Probelauf, sonst der Hinweis (0)
#   bash ~/alpe/bootstrap.sh --undo         die Umlenkung des Starts von 1.0 zurücknehmen (Drop-in dms.service.d/alpe.conf,
#                                           hypr/alpe.conf samt source-Zeile); hält an, solange ein Umzug offen ist
#   bash ~/alpe/bootstrap.sh --undo --check nur zeigen, was --undo täte
#
# --build-backend und --force gibt es nicht mehr. Rückgabewerte von --undo: 0 erledigt, 1 etwas nicht entfernt (genannt),
# 4 angehalten (Umzug offen oder Stand nicht lesbar; nichts geändert). systemctl nur über ALPE_SYSTEMCTL.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}"
DROPIN="$CONFIG/systemd/user/dms.service.d/alpe.conf"
HYPR_MAIN="$CONFIG/hypr/hyprland.conf"
HYPR_ALPE="$CONFIG/hypr/alpe.conf"
SYSTEMCTL="${ALPE_SYSTEMCTL:-systemctl}"
UMZUG="$HERE/tools/umzug.py"

CHECK=0; UNDO=0; ENTFALLEN=""
for arg in "$@"; do
    case "$arg" in
        --check) CHECK=1 ;;
        --undo) UNDO=1 ;;
        --build-backend|--force) ENTFALLEN="$arg" ;;
        *) sed -n '2,13p' "$0" | sed 's/^# \{0,1\}//'; exit 2 ;;
    esac
done

say() { printf '%s\n' "$*"; }
run() { if [ "$CHECK" = 1 ]; then say "   würde: $*"; else "$@"; fi; }
umzug() { python3 "$UMZUG" "$@"; }
hinweis() {
    say "bootstrap.sh richtet Alpe 1.1 nicht ein. Alpe 1.1 kommt als Paket alpe-shell:"
    say "   curl -fsSL https://raw.githubusercontent.com/alpe-shell/alpe/main/get.sh | bash   (danach: alpe einrichten)"
    say "Entwicklung aus diesem Repository: nach dem Paket «alpe entwicklung ein»."
    say "Von Alpe 1.0: «alpe update» zieht um (Probelauf: bash $HERE/bootstrap.sh --check)."
}

if [ -n "$ENTFALLEN" ]; then
    say "bootstrap.sh $ENTFALLEN gibt es nicht mehr: den Dienst bringt das Paket alpe-shell mit."
    hinweis
    say "bootstrap.sh: nichts geändert."
    exit 1
fi

# ---------------------------------------------------------------- Rückbau (--undo)
# Welt von 1.0 (kein Paket, keine Generation des Umzugs): wie bisher, auch der eigene Dienst über tools/backend.sh. Welt
# von 1.1 (PA4): nur die eigenen Dateien, je mit Sicherung <datei>.vor-undo, ohne tools/backend.sh und ohne systemctl
# (ein Neustart von dms.service hielte über Conflicts= ein laufendes alpe.service an); daemon-reload wird nur genannt.
eigene_datei() {   # eigene_datei PFAD – von bootstrap.sh von 1.0 geschrieben (Kopfzeile bzw. nur seine Zeilen)?
    awk '/^# Alpe: die Shell aus .* starten\. Zurueck: bash .*\/bootstrap\.sh --undo$/ { next }
         /^\[Service\]$/ || /^ExecStart=$/ || /^ExecStart=[^ ]+ -c [^ ]+ run( .*)?$/ || /^env = DMS_SHELL_DIR,/ { next }
         /^[[:space:]]*$/ { next }
         { fremd = 1 } END { exit fremd }' "$1"
}
sicherung_undo() {   # sicherung_undo PFAD – exklusiv (noclobber); eine vorhandene gleiche bleibt, eine abweichende hält an
    local s="$1.vor-undo"
    if ( set -C; cat -- "$1" > "$s" ) 2>/dev/null; then
        touch -r "$1" "$s"; chmod --reference="$1" "$s"
        return 0
    fi
    [ -e "$s" ] && cmp -s -- "$1" "$s" && return 0
    say "   ${s/#"$HOME"/\~} gibt es schon (anderer Inhalt) – ${1/#"$HOME"/\~} bleibt, bitte von Hand"
    return 1
}
QUELLE_RE='^source = .*/hypr/alpe\.conf$'
source_zeile_entfernen() {   # source_zeile_entfernen SICHERN(0|1) – über Temp-Datei und Umbenennen statt sed -i
    local tmpf="$HYPR_MAIN.alpe-undo.neu" summe
    [ -f "$HYPR_MAIN" ] && grep -qE -- "$QUELLE_RE" "$HYPR_MAIN" || return 0
    if [ -L "$HYPR_MAIN" ] || [ "$(stat -c %h -- "$HYPR_MAIN")" -gt 1 ] || [ ! -w "$HYPR_MAIN" ]; then
        say "   ${HYPR_MAIN/#"$HOME"/\~} ist ein Verweis, ein Hardlink oder schreibgeschützt – die Zeile «source = …/hypr/alpe.conf» bitte von Hand entfernen"
        return 1
    fi
    if [ "$CHECK" = 1 ]; then say "   würde aus ${HYPR_MAIN/#"$HOME"/\~} entfernen: $(grep -E -- "$QUELLE_RE" "$HYPR_MAIN" | head -1)"; return 0; fi
    rm -f -- "$tmpf"
    if [ "$1" = 1 ]; then sicherung_undo "$HYPR_MAIN" || return 1; fi
    summe="$(sha256sum < "$HYPR_MAIN")"
    sed -E -e "\\%${QUELLE_RE}%d" -- "$HYPR_MAIN" > "$tmpf" && chmod --reference="$HYPR_MAIN" "$tmpf" \
        || { rm -f -- "$tmpf"; return 1; }
    if [ "$(sha256sum < "$HYPR_MAIN")" != "$summe" ]; then
        rm -f -- "$tmpf"; say "   ${HYPR_MAIN/#"$HOME"/\~} wurde seit dem Lesen geändert – nichts geschrieben"; return 1
    fi
    mv -f -- "$tmpf" "$HYPR_MAIN" || { rm -f -- "$tmpf"; return 1; }
    say "   Verweis auf hypr/alpe.conf aus ${HYPR_MAIN/#"$HOME"/\~} entfernt"
}
if [ "$UNDO" = 1 ]; then
    say "== Start der Shell zurücksetzen"
    # Halt, solange ein Umzug offen ist (Sperre gehalten, jüngste Generation läuft, wartet oder ist angehalten); ein
    # unlesbarer Stand hält ebenso an
    rc=0; laeuft="$(umzug --auskunft laeuft 2>&1)" || rc=$?
    if [ "$rc" != 1 ]; then
        [ -n "$laeuft" ] && say "   $laeuft"
        [ "$rc" = 0 ] || say "   Stand des Umzugs nicht lesbar (Rückgabewert $rc)"
        say "   bootstrap.sh --undo hält an – nichts geändert. Zuerst den Umzug zu Ende bringen («alpe umzug») oder"
        say "   zurücknehmen («alpe umzug --zurueck»)."
        exit 4
    fi
    welt=10
    prc=0; umzug --paket >/dev/null 2>&1 || prc=$?
    grc=0; generation="$(umzug --auskunft generation 2>/dev/null)" || grc=$?
    if [ "$prc" != 1 ] || [ "$grc" != 1 ]; then welt=11; fi
    if [ "$welt" = 10 ]; then
        if [ -e "$DROPIN" ]; then
            run rm -f "$DROPIN"
            run "$SYSTEMCTL" --user daemon-reload
            say "   entfernt: ${DROPIN/#"$HOME"/\~}"
        fi
        if [ -e "$HYPR_ALPE" ]; then
            # zuerst der Verweis, dann die Datei – sonst fehlte Hyprland eine eingebundene Datei
            source_zeile_entfernen 0 || { say "   ${HYPR_ALPE/#"$HOME"/\~} bleibt, solange der Verweis darauf steht"; exit 1; }
            run rm -f "$HYPR_ALPE"
            say "   entfernt: ${HYPR_ALPE/#"$HOME"/\~} und der Verweis darauf"
        fi
        if [ -x "$HOME/.local/lib/alpe/alpe" ]; then
            if [ "$CHECK" = 1 ]; then say "   würde: eigenen Hintergrunddienst abmelden (tools/backend.sh use system)"
            else bash "$HERE/tools/backend.sh" use system | sed 's/^/   /'; fi
        fi
        [ "$CHECK" = 1 ] && { say "Probelauf – verändert wurde nichts."; exit 0; }
        say "Fertig. Shell neu starten (dms restart oder systemctl --user restart dms.service)."
        exit 0
    fi
    # Welt von 1.1
    say "   Alpe 1.1 ist da (Paket alpe-shell oder ein Umzug${generation:+ unter $generation}) – nur die eigenen Dateien"
    say "   von bootstrap.sh gehen (mit Sicherung .vor-undo); kein systemctl, kein tools/backend.sh."
    rc=0; reload=0; ziele=()
    if [ -e "$HYPR_ALPE" ] || [ -L "$HYPR_ALPE" ]; then
        # zuerst der Verweis in hyprland.conf, dann die Datei – sonst fehlte Hyprland eine eingebundene Datei
        if source_zeile_entfernen 1; then
            ziele+=("$HYPR_ALPE")
        else
            say "   ${HYPR_ALPE/#"$HOME"/\~} bleibt, solange der Verweis darauf steht"; rc=1
        fi
    fi
    if [ -e "$DROPIN" ] || [ -L "$DROPIN" ]; then ziele+=("$DROPIN"); fi
    if [ "${#ziele[@]}" = 0 ] && [ "$rc" = 0 ]; then say "   nichts zu tun"; fi
    for f in "${ziele[@]}"; do
        if [ -L "$f" ] || [ ! -f "$f" ] || ! eigene_datei "$f"; then
            say "   bleibt: ${f/#"$HOME"/\~} (ein Verweis oder nicht von bootstrap.sh) – bitte von Hand"; rc=1; continue
        fi
        if [ "$CHECK" = 1 ]; then say "   würde entfernen: ${f/#"$HOME"/\~} (Sicherung: .vor-undo)"; continue; fi
        sicherung_undo "$f" || { rc=1; continue; }
        rm -f -- "$f"
        say "   entfernt: ${f/#"$HOME"/\~} (Sicherung: ${f/#"$HOME"/\~}.vor-undo)"
        [ "$f" = "$DROPIN" ] && reload=1
    done
    [ "$reload" = 1 ] && say "   Danach: systemctl --user daemon-reload"
    if [ "$CHECK" = 1 ]; then say "Probelauf – verändert wurde nichts."; fi
    exit "$rc"
fi

# ---------------------------------------------------------------- Probelauf (--check) und Hinweis
if [ "$CHECK" = 1 ]; then
    rc=0; grund="$(umzug --offen 2>&1)" || rc=$?
    case "$rc" in
        0)
            say "$grund"
            say "Probelauf des Umzugs (alpe update zieht um):"
            prc=0; umzug --check || prc=$?
            [ "$prc" = 0 ] || { say "Probelauf des Umzugs endete mit $prc."; exit 1; }
            exit 0 ;;
        1)
            hinweis
            exit 0 ;;
        *)
            [ -n "$grund" ] && say "$grund"
            say "Stand des Umzugs nicht lesbar (Rückgabewert $rc)."
            hinweis
            exit 1 ;;
    esac
fi
hinweis
say "bootstrap.sh: nichts geändert."
exit 1
