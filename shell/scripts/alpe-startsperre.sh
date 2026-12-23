#!/usr/bin/env bash
# Alpe – «Nach der Anmeldung sperren» unter KDE, ohne nach einer Anmeldung mit Passwort nochmals zu sperren.
#
#   alpe-startsperre.sh vor-kwin        direkt vor dem Start von KWin (Drop-in 50-alpe.conf von plasma-kwin_wayland.service)
#   alpe-startsperre.sh anmeldung       einmal je Anmeldung, von der Shell (Lock.qml), mit «Nach der Anmeldung sperren»
#   alpe-startsperre.sh setzen true|false   der Schalter in den Einstellungen
#
# KWin sperrt selbst beim Start, wenn in kscreenlockerrc [Daemon] LockOnStart=true steht – bevor der Desktop zu sehen ist.
# Dieser Wert bleibt der Ruhezustand. Nur wenn die laufende Sitzung nachweislich mit Passwort begann, setzt «vor-kwin» ihn
# für diesen einen Start aus, und «anmeldung» stellt ihn gleich danach zurück. Die Art der Anmeldung nennt logind: den
# PAM-Dienst der Sitzung. plasmalogin und sddm benutzen für die automatische Anmeldung einen eigenen (…-autologin).
# In jedem anderen Fall wird gesperrt: anderer PAM-Dienst (Textkonsole, greetd …), keine oder mehrere grafische Sitzungen,
# PAM-Regeln mit Anmeldung ohne Passwort, keine Antwort von logind, KWin startet in derselben Sitzung nochmals, Alpe ist
# nicht eingeschaltet (dann käme «anmeldung» nie).
# Endet immer mit 0: KWin startet auch dann, wenn hier etwas fehlt.
set -u

LOGINCTL="${ALPE_LOGINCTL:-loginctl}"
KREADCONFIG="${ALPE_KREADCONFIG:-kreadconfig6}"
KWRITECONFIG="${ALPE_KWRITECONFIG:-kwriteconfig6}"
BUSCTL="${ALPE_BUSCTL:-busctl}"
SYSTEMCTL="${ALPE_SYSTEMCTL:-systemctl}"
KONFIG="${XDG_CONFIG_HOME:-$HOME/.config}"
# Der Wert ist gerade ausgesetzt (Inhalt: Sitzung). Liegt im Home: Kommt «anmeldung» nicht mehr dazu, weiss der nächste
# Start trotzdem, dass der Schalter eingeschaltet ist.
AUSGESETZT="${XDG_STATE_HOME:-$HOME/.local/state}/alpe/startsperre-ausgesetzt"
LAUF="${XDG_RUNTIME_DIR:-}"
IFS=: read -ra PAM_ORDNER <<<"${ALPE_PAM_ORDNER:-/etc/pam.d:/usr/lib/pam.d}"

command -v "$KREADCONFIG" >/dev/null 2>&1 && command -v "$KWRITECONFIG" >/dev/null 2>&1 || exit 0

gesetzt() { [ "$("$KREADCONFIG" --file kscreenlockerrc --group Daemon --key LockOnStart 2>/dev/null)" = true ]; }
setze() { "$KWRITECONFIG" --file kscreenlockerrc --group Daemon --key LockOnStart "$1"; }
inhalt() { local z=""; [ -f "$1" ] && read -r z <"$1"; printf '%s' "$z"; }

# Die eine grafische Sitzung dieses Benutzers: SITZUNG und DIENST (PAM). Keine oder mehrere: Rückgabe 1.
SITZUNG=""; DIENST=""
sitzung_lesen() {
    local s z ids anzahl=0
    ids="$("$LOGINCTL" show-user "$(id -u)" -p Sessions --value 2>/dev/null)" || return 1
    for s in $ids; do
        z="$("$LOGINCTL" show-session "$s" -p Class -p Type -p State -p Service 2>/dev/null)" || return 1
        [[ $'\n'$z$'\n' == *$'\nClass=user\n'* && $'\n'$z$'\n' != *$'\nState=closing\n'* ]] || continue
        [[ $'\n'$z$'\n' == *$'\nType=wayland\n'* || $'\n'$z$'\n' == *$'\nType=x11\n'* ]] || continue
        anzahl=$((anzahl + 1))
        SITZUNG="$s"
        DIENST="$(sed -n 's/^Service=//p' <<<"$z")"
    done
    [ "$anzahl" = 1 ] && return 0
    SITZUNG=""; DIENST=""
    return 1
}

# Zurück auf «sperren». Der Merker geht erst, wenn der Wert wirklich steht: kwriteconfig6 endet auch bei voller Platte mit 0.
zurueckstellen() { setze true; gesetzt && rm -f "$AUSGESETZT"; return 0; }

# Lässt eine Regel des PAM-Dienstes oder der üblichen gemeinsamen Dateien ohne Passwort hinein (Gruppe nopasswdlogin)? Was
# hier nicht gelesen wird, gilt als unklar, also ohne Passwort: andere eingebundene Dateien, Zeilen mit «\» am Ende.
pam_verlangt_passwort() {
    local name ordner datei ziel gefunden=0 bekannt=" $1 system-login system-local-login system-auth password-auth common-auth postlogin "
    for name in $bekannt; do
        for ordner in "${PAM_ORDNER[@]}"; do
            datei="$ordner/$name"
            [ -e "$datei" ] || continue
            [ -r "$datei" ] || return 1
            [ "$name" = "$1" ] && gefunden=1
            # libpam verbindet die Zeilen auch, wenn nach dem «\» noch Leerzeichen stehen
            grep -q '\\[[:space:]]*$' "$datei" && return 1
            # die letzte Zeile kann ohne Zeilenende stehen; Gross- und Kleinschreibung gilt PAM gleich
            while read -r ziel || [ -n "$ziel" ]; do
                [[ $bekannt == *" $ziel "* ]] || return 1
            done < <(sed -nE 's/^[[:space:]]*(@include|-?auth[[:space:]]+(include|substack))[[:space:]]+([^[:space:]#]+).*/\3/Ip' "$datei")
            grep -Eiq '^[[:space:]]*-?auth[[:space:]].*pam_(succeed_if|listfile|rhosts)\.so' "$datei" && return 1
            grep -Ei '^[[:space:]]*-?auth[[:space:]].*pam_permit\.so' "$datei" \
                | grep -Eivq '^[[:space:]]*-?auth[[:space:]]+optional[[:space:]]' && return 1
            break
        done
    done
    [ "$gefunden" = 1 ]
}

# Begann die laufende Sitzung nachweislich mit Passwort?
mit_passwort() {
    [ -n "$SITZUNG" ] || return 1
    case "$DIENST" in plasmalogin|sddm) pam_verlangt_passwort "$DIENST" ;; *) return 1 ;; esac
}

# Startet die Shell mit dieser Sitzung (alpe.service eingeschaltet, vom Benutzer oder für alle)? Nur sie ruft «anmeldung» auf.
alpe_startet() {
    local ordner
    for ordner in "$KONFIG" /etc; do
        [ -L "$ordner/systemd/user/graphical-session.target.wants/alpe.service" ] && return 0
    done
    return 1
}

gesperrt() {
    [ "$("$BUSCTL" --user --auto-start=no --timeout=5 call org.freedesktop.ScreenSaver /ScreenSaver \
        org.freedesktop.ScreenSaver GetActive 2>/dev/null)" = "b true" ]
}
hinweis() {
    "$BUSCTL" --timeout=5 --quiet call org.freedesktop.login1 /org/freedesktop/login1/session/auto \
        org.freedesktop.login1.Session SetLockedHint b "$1" 2>/dev/null
}
# Sperrt KWin schon beim Start, fehlt logind der Hinweis (LockedHint=no), und die Shell hielte die Sitzung für entsperrt.
# Nur nachtragen, solange die Sperre steht; ist sie inzwischen weg, gleich wieder zurück.
hinweis_nachtragen() {
    [ -n "$SITZUNG" ] && gesperrt || return 0
    [ "$("$LOGINCTL" show-session "$SITZUNG" -p LockedHint --value 2>/dev/null)" = no ] || return 0
    hinweis true
    gesperrt || hinweis false
}

case "${1:-}" in
vor-kwin)
    gesetzt || [ -e "$AUSGESETZT" ] || exit 0
    # nur mit dem Schalter von Alpe; einen eigenen Eintrag von KDE fasst das Skript nicht an
    grep -Eqs '"lockAtStartup"[[:space:]]*:[[:space:]]*true' "$KONFIG/alpe/settings.json" || exit 0
    # Steht der Wert noch vom letzten Mal aus, zuerst zurück: logind kann langsam sein, und die Zeitgrenze beendet das Skript
    gesetzt || setze true
    sitzung_lesen
    marke="$LAUF/alpe-kwin-sitzung"
    # Die Sitzung immer merken, auch ohne Alpe: Nach «alpe kde ein» in derselben Sitzung ist ein neuer Start von KWin
    # sonst wieder der erste. Lässt sich die Sitzung gerade nicht lesen, bleibt die gemerkte stehen.
    erster=0
    [ -d "$LAUF" ] && [ -n "$SITZUNG" ] && [ "$(inhalt "$marke")" != "$SITZUNG" ] && printf '%s\n' "$SITZUNG" >"$marke" && erster=1
    # Ohne Alpe in dieser Sitzung («alpe kde aus») stellte niemand den Wert zurück: Er bliebe aus, auch wenn das Paket geht
    if [ "$erster" = 1 ] && alpe_startet && mit_passwort \
        && mkdir -p "${AUSGESETZT%/*}" && printf '%s\n' "$SITZUNG" >"$AUSGESETZT"; then
        setze false
    else
        zurueckstellen
    fi
    ;;
anmeldung)
    # Einmal je Anmeldung, nicht bei jedem Neustart der Shell. Das Laufzeitverzeichnis überlebt eine schnelle neue
    # Anmeldung, darum steht die Sitzung in der Marke.
    sitzung_lesen
    marke="${LAUF:-/tmp}/alpe-locked-at-login"
    [ -e "$marke" ] && [ "$(inhalt "$marke")" = "${SITZUNG:-?}" ] && exit 0
    printf '%s\n' "${SITZUNG:-?}" >"$marke"
    # Nummern von Sitzungen wiederholen sich nach einem Neustart: Ein alter Merker spricht nur eine Anmeldung mit Passwort frei
    if [ -e "$AUSGESETZT" ] && [ -n "$SITZUNG" ] && [ "$(inhalt "$AUSGESETZT")" = "$SITZUNG" ] && mit_passwort; then
        zurueckstellen
        exit 0
    fi
    if gesetzt; then
        rm -f "$AUSGESETZT"
        hinweis_nachtragen
        exit 0
    fi
    # Der Wert stand beim Start nicht: erste Sitzung nach dem Einschalten, KWin hat nicht gesperrt
    zurueckstellen
    mit_passwort && exit 0
    # Startet die Shell erst mitten in der Sitzung («alpe kde ein --jetzt», Design einspielen), ist das keine Anmeldung
    seit="$("$SYSTEMCTL" --user show graphical-session.target -P ActiveEnterTimestamp --timestamp=unix 2>/dev/null)"
    seit="${seit#@}"
    case "$seit" in ""|*[!0-9]*) ;; *) [ "$seit" -gt 0 ] && [ $(($(date +%s) - seit)) -gt 90 ] && exit 0 ;; esac
    alter="$(ps -o etimes= -C kwin_wayland 2>/dev/null | sort -n | tail -1 | tr -d ' ')"
    case "$alter" in ""|*[!0-9]*) ;; *) [ "$alter" -gt 90 ] && exit 0 ;; esac
    "$LOGINCTL" lock-session
    ;;
setzen)
    case "${2:-}" in true) zurueckstellen ;; false) setze false; rm -f "$AUSGESETZT" ;; esac
    ;;
esac
exit 0
