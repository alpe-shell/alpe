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
        *) sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'; exit 2 ;;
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
#
# Punkt 2.2 (N2 der Prüfung zu b2dcadb): Testhaken nur mit ALPE_BOOTSTRAP_NUR_TEMP=1 – dann bricht bootstrap.sh ab, wenn
# HOME oder der Ordner der Einstellungen nicht unter dem Temp-Ordner liegt, und ebenso, wenn einer von beiden im echten
# Home des Benutzers liegt (getent passwd). ALPE_BOOTSTRAP_ABBRUCH=N
# bricht an der N-ten Abbruchstelle mit 99 ab; ALPE_BOOTSTRAP_STOEREN hängt zwischen Lesen und Umbenennen eine Zeile an
# hyprland.conf an (eine fremde Änderung).
if [ "${ALPE_BOOTSTRAP_NUR_TEMP:-}" = 1 ]; then
    temp_wurzel="$(realpath -m -- "${TMPDIR:-/tmp}" 2>/dev/null || true)"
    echtes_heim="$(getent passwd "$(id -u)" 2>/dev/null | cut -d: -f6 || true)"
    [ -n "$echtes_heim" ] && echtes_heim="$(realpath -m -- "$echtes_heim" 2>/dev/null || true)"
    for pruef in "${HOME:-}" "$CONFIG"; do
        echt_pfad="$(realpath -m -- "${pruef:-/}" 2>/dev/null || true)"
        case "$echt_pfad/" in
            "$temp_wurzel"/?*) ;;
            *) printf 'ABBRUCH: %s liegt nicht unter %s (ALPE_BOOTSTRAP_NUR_TEMP)\n' "${pruef:-(leer)}" "$temp_wurzel"; exit 2 ;;
        esac
        case "$echt_pfad/" in
            "$echtes_heim"/*)
                if [ -n "$echtes_heim" ] && [ "$echtes_heim" != / ]; then
                    printf 'ABBRUCH: %s liegt im echten Home (ALPE_BOOTSTRAP_NUR_TEMP)\n' "$pruef"; exit 2
                fi ;;
        esac
    done
fi
abbruch_zaehler=0
abbruchstelle() {   # abbruchstelle BESCHREIBUNG
    [ "${ALPE_BOOTSTRAP_NUR_TEMP:-}" = 1 ] && [ -n "${ALPE_BOOTSTRAP_ABBRUCH:-}" ] || return 0
    abbruch_zaehler=$((abbruch_zaehler + 1))
    if [ "$abbruch_zaehler" = "$ALPE_BOOTSTRAP_ABBRUCH" ]; then
        printf 'ABBRUCH (erzwungen) an Stelle %s: %s\n' "$abbruch_zaehler" "$1"
        exit 99
    fi
}
zeig() { printf '%s' "${1/#"$HOME"/\~}"; }
verweisziel() {   # verweisziel PFAD – liegt der Ordner hinter einem Verweis (Dotfiles), das Ziel nennen (N5 l)
    local d r
    d="$(dirname -- "$1")"
    r="$(realpath -e -- "$d" 2>/dev/null || true)"
    if [ -n "$r" ] && [ "$r" != "$(realpath -s -m -- "$d")" ]; then say "   (liegt im Verweisziel $(zeig "$r"))"; fi
    return 0
}
eigene_datei() {   # eigene_datei PFAD – von bootstrap.sh von 1.0 geschrieben (Kopfzeile bzw. nur seine Zeilen)?
    awk '/^# Alpe: die Shell aus .* starten\. Zurueck: bash .*\/bootstrap\.sh --undo$/ { next }
         /^\[Service\]$/ || /^ExecStart=$/ || /^ExecStart=[^ ]+ -c [^ ]+ run( .*)?$/ || /^env = DMS_SHELL_DIR,/ { next }
         /^[[:space:]]*$/ { next }
         { fremd = 1 } END { exit fremd }' "$1"
}
# Eigene Temp-Dateien: nur diese Namen. Ein abgebrochener Lauf lässt sie liegen; der nächste räumt sie zuerst weg,
# unabhängig davon, ob die source-Zeile noch steht (N2); bei SIGINT/SIGTERM/SIGHUP räumt der trap.
TEMP_DATEIEN=("$HYPR_MAIN.alpe-undo.neu" "$HYPR_MAIN.vor-undo.alpe-undo.neu" "$HYPR_ALPE.vor-undo.alpe-undo.neu"
              "$DROPIN.vor-undo.alpe-undo.neu")
reste_aufraeumen() {
    local t
    for t in "${TEMP_DATEIEN[@]}"; do
        if [ -f "$t" ] && [ ! -L "$t" ]; then
            if [ "$CHECK" = 1 ]; then say "   würde entfernen (Rest eines abgebrochenen Laufs): $(zeig "$t")"
            else rm -f -- "$t"; fi
        fi
    done
}
vor_undo_herkunft() {   # vor_undo_herkunft PFAD – Satz zur Herkunft einer vorhandenen, abweichenden .vor-undo (NA1)
    # Befund 2 der Prüfung zu c4fc74f: die Änderungszeit der Sicherung ist die des Originals (touch -r); angelegt bzw.
    # verknüpft wurde sie zur Statusänderungszeit (ctime) – die ändern auch chmod, chown oder ein weiterer Link, darum
    # «angelegt oder zuletzt verändert» (T-b der Prüfung zu 439e86d, beide Zeiten im selben Format). Woher sie stammt, ist
    # nicht geprüft – nur «womöglich»
    printf 'angelegt oder zuletzt verändert %s, Stand vom %s – womöglich von einem früheren «bootstrap.sh --undo»; seither wurde %s geändert' \
        "$(date -d "@$(stat -c %Z -- "$1.vor-undo" 2>/dev/null)" '+%d.%m.%Y %H:%M' 2>/dev/null || echo '?')" \
        "$(date -r "$1.vor-undo" '+%d.%m.%Y %H:%M' 2>/dev/null || echo '?')" "$(zeig "$1")"
}
sicherung_vorbereiten() {   # sicherung_vorbereiten PFAD – .vor-undo zuerst nur als eigene Temp-Datei (umask 077); eine
                            # vorhandene gleiche bleibt (keine Temp-Datei), eine abweichende oder ein Verweis hält an
    local s="$1.vor-undo" t="$1.vor-undo.alpe-undo.neu"
    if [ -L "$s" ]; then say "   $(zeig "$s") ist ein Verweis – $(zeig "$1") bleibt, bitte von Hand"; return 1; fi
    if [ -e "$s" ]; then
        if [ -f "$s" ] && cmp -s -- "$1" "$s"; then rm -f -- "$t"; return 0; fi
        say "   $(zeig "$s") gibt es schon (anderer Inhalt; $(vor_undo_herkunft "$1")) – $(zeig "$1") bleibt, bitte von Hand"
        return 1
    fi
    rm -f -- "$t"
    if ! { ( umask 077; cat -- "$1" > "$t" ) && touch -r "$1" "$t" && chmod --reference="$1" "$t"; }; then
        rm -f -- "$t"; say "   Sicherung $(zeig "$s") nicht angelegt – $(zeig "$1") bleibt"; return 1
    fi
}
sicherung_verknuepfen() {   # sicherung_verknuepfen PFAD – die vorbereitete Temp-Datei exklusiv als .vor-undo verknüpfen
                            # (wie get.sh, C2); ohne Temp-Datei (gleiche Sicherung schon da) nichts zu tun
    local s="$1.vor-undo" t="$1.vor-undo.alpe-undo.neu"
    [ -f "$t" ] || return 0
    abbruchstelle "Sicherung ${1##*/}.vor-undo als Temp-Datei, vor dem Verknüpfen"
    if ! ln -- "$t" "$s" 2>/dev/null; then
        rm -f -- "$t"; say "   Sicherung $(zeig "$s") nicht angelegt – $(zeig "$1") bleibt"; return 1
    fi
    rm -f -- "$t"
}
sicherung_undo() {   # sicherung_undo PFAD – vorbereiten und gleich verknüpfen (für Dateien, die danach nur entfernt werden)
    sicherung_vorbereiten "$1" && sicherung_verknuepfen "$1"
}
# Genau die Zeile, die bootstrap.sh von 1.0 an den Anfang von hyprland.conf schrieb («source = $HYPR_ALPE», 1.0:
# sed -i "1i source = $HYPR_ALPE"). Jede andere Nicht-Kommentarzeile, die alpe.conf nennt (anders geschrieben, eingerückt,
# CRLF, in einer anderen Datei unter ~/.config/hypr – oder eine source-Zeile auf eine andere …/hypr/alpe.conf, Punkt
# «nach Ermessen» der Prüfung zu 84392b7), lässt Zeile und Datei stehen und wird genannt (N5 c). Der Pfad ist für ERE und
# den sed-Trenner «%» maskiert.
# Befund 6 der Prüfung zu c4fc74f: für grep -E nur die Zeichen maskieren, die ausserhalb einer Klammer etwas bedeuten
# (kein «\]», «\}», «\%» – grep ab 3.8 warnt bei überflüssigem «\»); für sed dazu den Trenner «%»
QUELLE_RE="^source = $(printf '%s' "$HYPR_ALPE" | sed 's/[[\\.*^$+?(){|]/\\&/g')\$"
QUELLE_SED="$(printf '%s' "$QUELLE_RE" | sed 's/%/\\%/g')"
ERW_RE='(^|[^A-Za-z0-9_.-])alpe\.conf([^A-Za-z0-9_.-]|$)'
fremde_einbindungen() {   # Zeilen «datei:nr:inhalt», die alpe.conf anders einbinden
    if [ -f "$HYPR_MAIN" ]; then
        grep -nE -- "$ERW_RE" "$HYPR_MAIN" 2>/dev/null | grep -vE '^[0-9]+:[[:space:]]*#' \
            | grep -vE "^[0-9]+:${QUELLE_RE#^}" | sed "s|^|$(zeig "$HYPR_MAIN"):|" || true
    fi
    [ -d "$CONFIG/hypr" ] || return 0
    # NA3: auch Datei-Verweise (stow je Datei) – grep liest das Ziel
    find -H "$CONFIG/hypr" \( -name .dms-backups -o -name .alpe-backups \) -prune -o \( -type f -o -type l \) -name '*.conf' -print \
        2>/dev/null | while IFS= read -r f; do
            if [ "$f" = "$HYPR_MAIN" ] || [ "$f" = "$HYPR_ALPE" ]; then continue; fi
            grep -nE -- "$ERW_RE" "$f" 2>/dev/null | grep -vE '^[0-9]+:[[:space:]]*#' | sed "s|^|$(zeig "$f"):|" || true
        done || true
}
source_zeile_entfernen() {   # source_zeile_entfernen SICHERN(0|1) – über Temp-Datei und Umbenennen statt sed -i
    local tmpf="$HYPR_MAIN.alpe-undo.neu" summe
    if [ -L "$HYPR_MAIN" ] || [ "$(stat -c %h -- "$HYPR_MAIN")" -gt 1 ] || [ ! -w "$HYPR_MAIN" ]; then
        say "   $(zeig "$HYPR_MAIN") ist ein Verweis, ein Hardlink oder schreibgeschützt – die Zeile «source = …/hypr/alpe.conf» bitte von Hand entfernen"
        return 1
    fi
    if [ "$CHECK" = 1 ]; then
        # NA4: der Probelauf nennt auch, woran der echte Lauf anhielte (vorhandene, abweichende Sicherung) – nur eine
        # zweite Absicherung: in der Welt von 1.1 hält hypr_teil an dieser Stelle schon vorher an (T6/T-a der Prüfung)
        if [ "$1" = 1 ] && { [ -L "$HYPR_MAIN.vor-undo" ] || { [ -e "$HYPR_MAIN.vor-undo" ] && ! cmp -s -- "$HYPR_MAIN" "$HYPR_MAIN.vor-undo"; }; }; then
            say "   hielte an: $(zeig "$HYPR_MAIN.vor-undo") gibt es schon (anderer Inhalt oder ein Verweis)"; return 1
        fi
        say "   würde aus $(zeig "$HYPR_MAIN") entfernen: $(grep -E -- "$QUELLE_RE" "$HYPR_MAIN" | head -1)"; return 0
    fi
    # NA1 der Prüfung zu 84392b7: die Sicherung entsteht zuerst nur als Temp-Datei und wird erst unmittelbar vor dem
    # Umbenennen verknüpft – eine Störung oder ein Abbruch davor lässt keine veraltete .vor-undo zurück
    if [ "$1" = 1 ]; then sicherung_vorbereiten "$HYPR_MAIN" || return 1; fi
    summe="$(sha256sum < "$HYPR_MAIN")" || { rm -f -- "$HYPR_MAIN.vor-undo.alpe-undo.neu"; return 1; }
    if [ -f "$HYPR_MAIN.vor-undo.alpe-undo.neu" ] && [ "$(sha256sum < "$HYPR_MAIN.vor-undo.alpe-undo.neu")" != "$summe" ]; then
        rm -f -- "$HYPR_MAIN.vor-undo.alpe-undo.neu"
        say "   $(zeig "$HYPR_MAIN") wurde seit dem Lesen geändert – nichts geschrieben"; return 1
    fi
    sed -E -e "\\%${QUELLE_SED}%d" -- "$HYPR_MAIN" > "$tmpf" && chmod --reference="$HYPR_MAIN" "$tmpf" \
        || { rm -f -- "$tmpf" "$HYPR_MAIN.vor-undo.alpe-undo.neu"; return 1; }
    abbruchstelle "Temp-Datei von hyprland.conf geschrieben, vor dem Umbenennen"
    if [ "${ALPE_BOOTSTRAP_NUR_TEMP:-}" = 1 ] && [ -n "${ALPE_BOOTSTRAP_STOEREN:-}" ]; then
        printf '%s\n' "$ALPE_BOOTSTRAP_STOEREN" >> "$HYPR_MAIN"
    fi
    if [ "$(sha256sum < "$HYPR_MAIN" || true)" != "$summe" ]; then
        rm -f -- "$tmpf" "$HYPR_MAIN.vor-undo.alpe-undo.neu"
        say "   $(zeig "$HYPR_MAIN") wurde seit dem Lesen geändert – nichts geschrieben"; return 1
    fi
    if [ "$1" = 1 ]; then sicherung_verknuepfen "$HYPR_MAIN" || { rm -f -- "$tmpf"; return 1; }; fi
    # Befund 1 der Prüfung zu c4fc74f: auch der Stand «Sicherung verknüpft, hyprland.conf noch nicht ersetzt» ist eine
    # Abbruchstelle – der nächste Lauf findet eine gleiche .vor-undo und setzt fort
    abbruchstelle "Sicherung von hyprland.conf verknüpft, vor dem Umbenennen"
    mv -f -- "$tmpf" "$HYPR_MAIN" || { rm -f -- "$tmpf"; return 1; }
    say "   Verweis auf hypr/alpe.conf aus $(zeig "$HYPR_MAIN") entfernt$([ "$1" = 1 ] && printf ' (Sicherung: .vor-undo)')"
    verweisziel "$HYPR_MAIN"
    abbruchstelle "source-Zeile entfernt, vor hypr/alpe.conf"
}
datei_entfernen() {   # datei_entfernen PFAD – Welt von 1.1: nur eine eigene Datei, mit Sicherung .vor-undo
    local f="$1"
    if [ -L "$f" ] || [ ! -f "$f" ] || ! eigene_datei "$f"; then
        say "   bleibt: $(zeig "$f") (ein Verweis oder nicht von bootstrap.sh) – bitte von Hand"; return 1
    fi
    if [ "$CHECK" = 1 ]; then
        # NA4: der Probelauf nennt, woran der echte Lauf anhielte (vorhandene, abweichende .vor-undo oder ein Verweis)
        if [ -L "$f.vor-undo" ] || { [ -e "$f.vor-undo" ] && ! { [ -f "$f.vor-undo" ] && cmp -s -- "$f" "$f.vor-undo"; }; }; then
            say "   hielte an: $(zeig "$f.vor-undo") gibt es schon (anderer Inhalt oder ein Verweis) – $(zeig "$f") bliebe"
            return 1
        fi
        say "   würde entfernen: $(zeig "$f") (Sicherung: .vor-undo)"; return 0
    fi
    sicherung_undo "$f" || return 1
    abbruchstelle "Sicherung von ${f##*/} da, vor dem Entfernen"
    # NA4: «entfernt» nur, wenn rm gelang
    if ! rm -f -- "$f" || [ -e "$f" ]; then say "   nicht entfernt: $(zeig "$f") – bitte von Hand"; return 1; fi
    say "   entfernt: $(zeig "$f") (Sicherung: $(zeig "$f").vor-undo)"
    verweisziel "$f"
}
hypr_teil() {   # hypr_teil WELT(10|11) – source-Zeile vor hypr/alpe.conf; Rückgabewert 1: etwas bleibt (genannt)
    local welt="$1" zeile=0 da=0 fremd f
    if [ -f "$HYPR_MAIN" ] && grep -qE -- "$QUELLE_RE" "$HYPR_MAIN"; then zeile=1; fi
    if [ -e "$HYPR_ALPE" ] || [ -L "$HYPR_ALPE" ]; then da=1; fi
    fremd="$(fremde_einbindungen)"
    if [ "$zeile" = 0 ] && [ "$da" = 0 ] && [ -z "$fremd" ]; then return 0; fi
    if [ -n "$fremd" ]; then
        say "   alpe.conf wird anders eingebunden, als bootstrap.sh von 1.0 es schrieb – Zeile und Datei bleiben, bitte von Hand:"
        printf '%s\n' "$fremd" | sed 's/^/      /'
        return 1
    fi
    # N3: zuerst alpe.conf prüfen – ist sie fremd, erweitert oder ein Verweis, bleiben Datei und Zeile (genannt); seit
    # Plan 0.8 Nr. 156 (6) auch in der Welt von 1.0 (vorher löschte sie dort jede alpe.conf ohne Sicherung). In der Welt
    # von 1.1 ebenso, wenn eine der beiden Sicherungen nicht angelegt werden könnte (vorhandene .vor-undo, Verweis)
    if [ "$da" = 1 ] && { [ -L "$HYPR_ALPE" ] || [ ! -f "$HYPR_ALPE" ] || ! eigene_datei "$HYPR_ALPE"; }; then
        say "   bleibt: $(zeig "$HYPR_ALPE") (ein Verweis oder nicht von bootstrap.sh) und die Zeile, die sie einbindet – bitte von Hand"
        return 1
    fi
    if [ "$welt" = 11 ]; then
        for f in "$HYPR_ALPE" "$HYPR_MAIN"; do
            if [ "$f" = "$HYPR_ALPE" ] && [ "$da" = 0 ]; then continue; fi
            if [ "$f" = "$HYPR_MAIN" ] && [ "$zeile" = 0 ]; then continue; fi
            if [ -L "$f.vor-undo" ] || { [ -e "$f.vor-undo" ] && ! { [ -f "$f.vor-undo" ] && cmp -s -- "$f" "$f.vor-undo"; }; }; then
                # NA1: die Meldung nennt die Herkunft einer abweichenden Sicherung
                if [ -L "$f.vor-undo" ]; then wie="ein Verweis"; else wie="anderer Inhalt; $(vor_undo_herkunft "$f")"; fi
                say "   $(zeig "$f.vor-undo") gibt es schon ($wie) – $(zeig "$HYPR_ALPE") und die Zeile, die sie einbindet, bleiben, bitte von Hand"
                return 1
            fi
        done
    fi
    # zuerst die Zeile, dann die Datei – sonst fehlte Hyprland eine eingebundene Datei; fehlt die Datei, geht die Zeile
    # trotzdem (N5 d)
    if [ "$zeile" = 1 ]; then
        source_zeile_entfernen "$([ "$welt" = 11 ] && echo 1 || echo 0)" \
            || { [ "$da" = 1 ] && say "   $(zeig "$HYPR_ALPE") bleibt, solange der Verweis darauf steht"; return 1; }
    fi
    if [ "$da" = 1 ]; then
        if [ "$welt" = 11 ]; then
            datei_entfernen "$HYPR_ALPE" || return 1
        else
            # NA4: «entfernt» nur, wenn rm gelang
            if [ "$CHECK" = 1 ]; then say "   würde: rm -f $HYPR_ALPE"
            elif rm -f -- "$HYPR_ALPE" && [ ! -e "$HYPR_ALPE" ]; then say "   entfernt: $(zeig "$HYPR_ALPE")"
            else say "   nicht entfernt: $(zeig "$HYPR_ALPE") – bitte von Hand"; return 1
            fi
        fi
    fi
    return 0
}
if [ "$UNDO" = 1 ]; then
    say "== Start der Shell zurücksetzen"
    trap 'rm -f -- "${TEMP_DATEIEN[@]}" 2>/dev/null; exit 130' INT TERM HUP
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
    reste_aufraeumen
    welt=10
    prc=0; umzug --paket >/dev/null 2>&1 || prc=$?
    grc=0; generation="$(umzug --auskunft generation 2>/dev/null)" || grc=$?
    if [ "$prc" != 1 ] || [ "$grc" != 1 ]; then welt=11; fi
    rc=0
    if [ "$welt" = 10 ]; then
        # N5 a: zuerst der Hyprland-Teil, dann der Drop-in; was bleibt, steht in der Ausgabe (Rückgabewert 1)
        hypr_teil 10 || rc=1
        if [ -e "$DROPIN" ]; then
            # NA4: «entfernt» und daemon-reload nur, wenn rm gelang
            if [ "$CHECK" = 1 ]; then
                say "   würde: rm -f $DROPIN"; say "   würde: $SYSTEMCTL --user daemon-reload"
            elif rm -f -- "$DROPIN" && [ ! -e "$DROPIN" ]; then
                "$SYSTEMCTL" --user daemon-reload
                say "   entfernt: $(zeig "$DROPIN")"
            else
                say "   nicht entfernt: $(zeig "$DROPIN") – bitte von Hand"; rc=1
            fi
        fi
        if [ -x "$HOME/.local/lib/alpe/alpe" ]; then
            if [ "$CHECK" = 1 ]; then say "   würde: eigenen Hintergrunddienst abmelden (tools/backend.sh use system)"
            else bash "$HERE/tools/backend.sh" use system | sed 's/^/   /'; fi
        fi
        if [ "$CHECK" = 1 ]; then say "Probelauf – verändert wurde nichts."; exit "$rc"; fi
        say "Fertig. Shell neu starten (dms restart oder systemctl --user restart dms.service)."
        # N5 h: Rückweg
        say "Rückweg: keiner – bootstrap.sh richtet Alpe 1.0 nicht mehr ein (hyprland.conf.vor-alpe bleibt liegen)."
        exit "$rc"
    fi
    # Welt von 1.1
    say "   Alpe 1.1 ist da (Paket alpe-shell oder ein Umzug${generation:+ unter $generation}) – nur die eigenen Dateien"
    say "   von bootstrap.sh gehen (mit Sicherung .vor-undo); kein systemctl, kein tools/backend.sh."
    if [ ! -e "$DROPIN" ] && [ ! -L "$DROPIN" ] && [ ! -e "$HYPR_ALPE" ] && [ ! -L "$HYPR_ALPE" ] \
        && ! { [ -f "$HYPR_MAIN" ] && grep -qE -- "$ERW_RE" "$HYPR_MAIN"; }; then
        say "   nichts zu tun"
        exit 0
    fi
    reload=0
    hypr_teil 11 || rc=1
    if [ -e "$DROPIN" ] || [ -L "$DROPIN" ]; then
        if datei_entfernen "$DROPIN"; then
            if [ "$CHECK" = 0 ]; then reload=1; fi
        else
            rc=1
        fi
    fi
    if [ "$CHECK" = 1 ]; then say "Probelauf – verändert wurde nichts."; exit "$rc"; fi
    if [ "$reload" = 1 ]; then say "   Danach: systemctl --user daemon-reload"; fi
    # N5 h: Rückweg
    say "Rückweg: die Sicherungen zurückkopieren (cp -p DATEI.vor-undo DATEI), dann systemctl --user daemon-reload."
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
