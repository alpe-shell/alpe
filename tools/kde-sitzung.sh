#!/usr/bin/env bash
# Alpe unter KDE Plasma: Plasmas eigene Oberfläche (plasmashell: Leiste, Desktop) durch Alpe ersetzen.
# KWin, die Systemeinstellungen, KRunner und alle KDE-Programme bleiben; nur die Oberfläche wechselt.
#
#   bash tools/kde-sitzung.sh status     zeigt, wer die Oberfläche stellt
#   bash tools/kde-sitzung.sh ein        ab der nächsten Anmeldung Alpe statt plasmashell
#   bash tools/kde-sitzung.sh ein --jetzt  dazu sofort umschalten (ohne Abmelden)
#   bash tools/kde-sitzung.sh aus        zurück zu Plasmas Oberfläche
#   bash tools/kde-sitzung.sh aus --jetzt  dazu sofort umschalten
#   bash tools/kde-sitzung.sh plasma-jetzt nur umschalten: Alpe anhalten, dann Plasma starten (für alpe entfernen)
#
# Technisch: plasma-plasmashell.service wird maskiert (Plasma startet seine Dienste über systemd)
# und alpe.service eingeschaltet (gehört zur grafischen Sitzung). «aus» nimmt beides zurück.
# «ein» legt dazu den Drop-in alpe.service.d/kde.conf an (QT_QPA_PLATFORMTHEME=kde, nur unter KDE richtig),
# «aus» entfernt ihn wieder.
set -uo pipefail
# Fremde Programme über Variablen (Tests setzen Attrappen ein; E4.12a, Muster tests/data/kwinstub)
SYSTEMCTL="${ALPE_SYSTEMCTL:-systemctl}"
KREADCONFIG="${ALPE_KREADCONFIG:-kreadconfig6}"
SYSTEMD_RUN="${ALPE_SYSTEMD_RUN:-systemd-run}"
CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}"
say() { printf '%s\n' "$*"; }
sc() { "$SYSTEMCTL" --user "$@"; }

masked() { [ "$(sc is-enabled plasma-plasmashell.service 2>/dev/null)" = masked ]; }
enabled() { sc is-enabled --quiet alpe.service 2>/dev/null; }
systemd_boot() {
    command -v "$KREADCONFIG" >/dev/null 2>&1 || return 0
    [ "$("$KREADCONFIG" --file startkderc --group General --key systemdBoot 2>/dev/null)" != false ]
}
# E4.12a (Plan 6.6, «Offen notiert» vom 30.11.): Alpe anhalten, erst danach plasmashell starten – nie beide zugleich
# (Busnamen wie org.freedesktop.Notifications). Ein Terminal aus dem Starter von Alpe liegt in der Kontrollgruppe von
# alpe.service und endet mit ihr, samt diesem Skript; darum laufen Anhalten und Start in einer kurzlebigen eigenen Unit
# (systemd-run), die das überlebt. Die Unit von 1.0 hält sie mit an (bis Umzug-Ende).
zu_plasma() {
    local befehl units
    # alpe-namen-ausnahme: umzug-ende – die Unit von 1.0 mit anhalten (E4.18)
    units="alpe.service dms.service"
    # Plan 7.11 (D3.5, N2): gehört dms.service nicht zu Alpe 1.0, nur alpe.service – dms.service gehört zu DMS
    dms_zu_10 || units="alpe.service"
    befehl="$(printf '%q ' "$SYSTEMCTL")--user stop $units; exec $(printf '%q ' "$SYSTEMCTL")--user start plasma-plasmashell.service"
    say "Alpe wird angehalten, danach startet Plasma (ein Terminal aus dem Starter von Alpe schliesst sich dabei)."
    if command -v "$SYSTEMD_RUN" >/dev/null 2>&1; then
        "$SYSTEMD_RUN" --user --no-block --collect --quiet --unit="alpe-zu-plasma-$$" /bin/sh -c "$befehl" \
            || { say "Umschalten nicht gestartet – von Hand: systemctl --user stop alpe.service; systemctl --user start plasma-plasmashell.service"; return 1; }
    else
        # shellcheck disable=SC2086 – $units sind zwei bzw. ein Name ohne Leerzeichen
        sc stop $units 2>/dev/null
        sc start plasma-plasmashell.service && say "Plasma läuft jetzt."
    fi
    # alpe-namen-ausnahme: umzug-ende
}
# Haken wie bei «alpe start» (E4.3, Plan 0.8 Nr. 100): Ohne übernommene Einstellungen von 1.0 startet alpe.service nicht
# (Rückgabewert 78) – dann gäbe es nach «ein» keine Oberfläche.
# alpe-namen-ausnahme: umzug-ende – Einstellungen von 1.0
# Plan 7.11 (D3.3): nur bei «Alpe 1.0» – Einstellungen von DMS ohne Merkmal von 1.0 («DMS erkannt») zählen nicht; ist die
# Art nicht zu bestimmen, wie bisher
ohne_umzug() {
    [ ! -f "$CONFIG/alpe/settings.json" ] && [ -f "$CONFIG/dms/settings.json" ] || return 1
    local art
    art="$(python3 -W ignore "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/umzug.py" --auskunft art 2>/dev/null)" || art=""
    [ "$art" != dms ]
}
# Plan 7.11 (D3.5, N2 der Prüfung): gehört dms.service zu Alpe 1.0 (dann ausschalten bzw. anhalten wie bisher)? Wie
# «alpe entfernen»: ja bei der Art «1.0» und bei keinen Spuren mit einem Merkmal von 1.0 (Reste); nein bei «dms», bei keinen
# Spuren ohne Merkmal und wenn die Art nicht zu bestimmen ist. ALPE_DMS_LASSEN (von «alpe entfernen», schon bestimmt) geht
# vor: 1 heisst nein, 0 ja.
dms_zu_10() {
    case "${ALPE_DMS_LASSEN:-}" in 1) return 1 ;; 0) return 0 ;; esac
    local u art rc=0
    u="$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/umzug.py"
    { [ -f "$u" ] && command -v python3 >/dev/null 2>&1; } || return 1
    art="$(python3 -W ignore "$u" --auskunft art 2>/dev/null)" || rc=$?
    case "$rc" in
        0) [ "$art" = 1.0 ] ;;
        1) python3 -W ignore "$u" --auskunft merkmale >/dev/null 2>&1 ;;
        *) return 1 ;;
    esac
}
# alpe-namen-ausnahme: umzug-ende

# E4.12c (Plan 2.2, 7.2 Schritt 7, 0.8 Nr. 150 (7)): Unter KDE braucht Alpe QT_QPA_PLATFORMTHEME=kde (KDE-Dialoge und
# -Farben; 1.0 setzte es im Drop-in kwin.conf seiner Unit). Nicht im Paket, weil es unter Hyprland falsch wäre.
# Eine kde.conf mit anderem Inhalt gehört nicht diesem Skript: sie wird weder überschrieben noch entfernt, nur genannt.
DROPIN="$CONFIG/systemd/user/alpe.service.d/kde.conf"
DROPIN_INHALT="# Angelegt von «alpe kde ein», entfernt von «alpe kde aus» (Alpe, Plan 2.2)
[Service]
Environment=QT_QPA_PLATFORMTHEME=kde"
dropin_unser() { [ -f "$DROPIN" ] && [ "$(cat "$DROPIN")" = "$DROPIN_INHALT" ]; }
dropin_anlegen() {
    if dropin_unser; then return 0; fi
    if [ -e "$DROPIN" ] || [ -L "$DROPIN" ]; then
        say "bleibt: ${DROPIN/#"$HOME"/\~} mit eigenem Inhalt (QT_QPA_PLATFORMTHEME=kde bitte selbst prüfen)"
        return 0
    fi
    mkdir -p "$(dirname "$DROPIN")" && printf '%s\n' "$DROPIN_INHALT" >"$DROPIN" || { say "Drop-in ${DROPIN/#"$HOME"/\~} nicht angelegt"; return 1; }
    say "Drop-in angelegt: ${DROPIN/#"$HOME"/\~} (QT_QPA_PLATFORMTHEME=kde)"
    sc daemon-reload >/dev/null 2>&1
}
dropin_entfernen() {
    if dropin_unser; then
        rm -f "$DROPIN" && say "Drop-in entfernt: ${DROPIN/#"$HOME"/\~}"
        rmdir "$(dirname "$DROPIN")" 2>/dev/null
        sc daemon-reload >/dev/null 2>&1
    elif [ -e "$DROPIN" ] || [ -L "$DROPIN" ]; then
        say "bleibt: ${DROPIN/#"$HOME"/\~} mit eigenem Inhalt – nicht von «alpe kde ein»"
    fi
    return 0
}

case "${1:-status}" in
status)
    if masked && enabled; then say "Alpe stellt die Oberfläche (plasmashell abgeschaltet, alpe.service an)."
    elif masked; then say "plasmashell ist abgeschaltet, alpe.service aber nicht eingeschaltet – nach der Anmeldung fehlt die Oberfläche. Beheben: bash $0 ein"
    elif enabled; then say "alpe.service ist an, plasmashell aber auch – beide Oberflächen laufen. Beheben: bash $0 ein"
    else say "Plasma stellt die Oberfläche. Wechseln: bash $0 ein"; fi
    # alpe-namen-ausnahme: umzug-ende – Unit von 1.0 nur abfragen
    if sc is-enabled --quiet dms.service 2>/dev/null; then
        # Plan 7.11 (D3.5): bei DMS ohne Alpe 1.0 heisst die Unit so
        if dms_zu_10; then say "HINWEIS: Die Unit von Alpe 1.0 (dms.service) ist noch eingeschaltet – «bash $0 ein» schaltet sie ab."
        else say "HINWEIS: dms.service (DMS) ist eingeschaltet – «bash $0 ein» schaltet es ab (nie zwei Shells)."; fi
    fi
    # alpe-namen-ausnahme: umzug-ende
    systemd_boot || say "HINWEIS: Plasma startet nicht über systemd (startkderc systemdBoot=false) – das Abschalten von plasmashell wirkt so nicht."
    ;;
ein)
    sc cat alpe.service >/dev/null 2>&1 || { say "alpe.service fehlt – zuerst das Paket alpe-shell installieren."; exit 1; }
    systemd_boot || { say "Plasma startet nicht über systemd (startkderc systemdBoot=false). Bitte zuerst einschalten:"
        say "   kwriteconfig6 --file startkderc --group General --key systemdBoot --delete"; exit 1; }
    ohne_umzug && { say "Die Einstellungen von Alpe 1.0 sind noch nicht übernommen – zuerst «alpe umzug». Nichts umgeschaltet."; exit 1; }
    # F1.12 (Plan 7.1, 0.8 Nr. 152 (2)): ein Umzug, der ansteht, wird genannt, aber nicht aufgerufen
    if umzug_grund="$(python3 "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/umzug.py" --offen 2>/dev/null)"; then
        say "HINWEIS: $umzug_grund – «alpe umzug» (alpe kde ein ruft ihn nicht auf)."
    fi
    sc mask plasma-plasmashell.service >/dev/null 2>&1 && say "plasmashell abgeschaltet (maskiert)"
    # Plan 6.2: «alpe kde ein» schaltet die Unit von 1.0 ab – nie zwei Shells (bis Umzug-Ende)
    # alpe-namen-ausnahme: umzug-ende – Unit von 1.0 abschalten
    # Plan 7.11 (D3.5): auch bei DMS ohne Alpe 1.0 (bis zum Entscheid über die geparkte Frage B, Option (a)) – dann mit
    # dem Befehl zum Wiedereinschalten
    if sc is-enabled --quiet dms.service 2>/dev/null; then
        if dms_zu_10; then
            sc disable dms.service >/dev/null 2>&1 && say "dms.service (Alpe 1.0) ausgeschaltet"
        else
            sc disable dms.service >/dev/null 2>&1 \
                && say "dms.service (DMS) ausgeschaltet – nie zwei Shells; wieder einschalten: systemctl --user enable dms.service"
        fi
    fi
    # alpe-namen-ausnahme: umzug-ende
    # vor enable und start, damit schon der erste Start ihn hat (daemon-reload in dropin_anlegen)
    dropin_anlegen
    sc enable alpe.service >/dev/null 2>&1 && say "alpe.service eingeschaltet"
    if [ "${2:-}" = "--jetzt" ]; then
        sc stop plasma-plasmashell.service 2>/dev/null
        # Conflicts= in alpe.service hält eine laufende Shell von 1.0 dabei an
        sc start alpe.service && say "Alpe läuft jetzt."
    else
        say "Wirksam ab der nächsten Anmeldung. Zurück: bash $0 aus"
    fi
    ;;
aus)
    sc unmask plasma-plasmashell.service >/dev/null 2>&1 && say "plasmashell wieder zugelassen"
    sc disable alpe.service >/dev/null 2>&1 && say "alpe.service ausgeschaltet"
    # Wie vor E4.12a: auch die Unit von 1.0 aus (eine mit 1.0 eingerichtete Sitzung) – sonst liefen ab der nächsten
    # Anmeldung plasmashell und die Shell von 1.0 nebeneinander (Plan 6.2; bis Umzug-Ende)
    # alpe-namen-ausnahme: umzug-ende – Unit von 1.0 abschalten
    # Plan 7.11 (D3.5, N2): gehört die Unit nicht zu Alpe 1.0 (auch bei «alpe kde aus» direkt), nur genannt
    if ! dms_zu_10; then
        sc is-enabled --quiet dms.service 2>/dev/null \
            && say "dms.service bleibt eingeschaltet (gehört zu DMS, nicht zu Alpe 1.0) – startet bei der nächsten Anmeldung neben Plasma; ausschalten: systemctl --user disable dms.service"
    elif sc is-enabled --quiet dms.service 2>/dev/null; then
        sc disable dms.service >/dev/null 2>&1 && say "dms.service (Alpe 1.0) ausgeschaltet"
    fi
    # alpe-namen-ausnahme: umzug-ende
    dropin_entfernen
    if [ "${2:-}" = "--jetzt" ]; then
        zu_plasma
    else
        say "Wirksam ab der nächsten Anmeldung."
    fi
    ;;
plasma-jetzt)
    # Bei maskiertem plasmashell gäbe es danach keine Oberfläche
    masked && { say "plasmashell ist noch abgeschaltet – zuerst: bash $0 aus"; exit 1; }
    zu_plasma ;;
*)
    # der ganze Kopf bis zur ersten Zeile ohne «#», unabhängig von seiner Länge
    sed -n '2,/^[^#]/{/^#/p}' "$0" | sed 's/^# \{0,1\}//'; exit 2 ;;
esac
