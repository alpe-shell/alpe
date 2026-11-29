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
    local befehl
    befehl="$(printf '%q ' "$SYSTEMCTL")--user stop alpe.service dms.service; exec $(printf '%q ' "$SYSTEMCTL")--user start plasma-plasmashell.service"
    say "Alpe wird angehalten, danach startet Plasma (ein Terminal aus dem Starter von Alpe schliesst sich dabei)."
    if command -v "$SYSTEMD_RUN" >/dev/null 2>&1; then
        "$SYSTEMD_RUN" --user --no-block --collect --quiet --unit="alpe-zu-plasma-$$" /bin/sh -c "$befehl" \
            || { say "Umschalten nicht gestartet – von Hand: systemctl --user stop alpe.service; systemctl --user start plasma-plasmashell.service"; return 1; }
    else
        sc stop alpe.service dms.service 2>/dev/null
        sc start plasma-plasmashell.service && say "Plasma läuft jetzt."
    fi
}
# Haken wie bei «alpe start» (E4.3, Plan 0.8 Nr. 100): Ohne übernommene Einstellungen von 1.0 startet alpe.service nicht
# (Rückgabewert 78) – dann gäbe es nach «ein» keine Oberfläche.
# alpe-namen-ausnahme: umzug-ende – Einstellungen von 1.0
ohne_umzug() { [ ! -f "$CONFIG/alpe/settings.json" ] && [ -f "$CONFIG/dms/settings.json" ]; }
# alpe-namen-ausnahme: umzug-ende

case "${1:-status}" in
status)
    if masked && enabled; then say "Alpe stellt die Oberfläche (plasmashell abgeschaltet, alpe.service an)."
    elif masked; then say "plasmashell ist abgeschaltet, alpe.service aber nicht eingeschaltet – nach der Anmeldung fehlt die Oberfläche. Beheben: bash $0 ein"
    elif enabled; then say "alpe.service ist an, plasmashell aber auch – beide Oberflächen laufen. Beheben: bash $0 ein"
    else say "Plasma stellt die Oberfläche. Wechseln: bash $0 ein"; fi
    sc is-enabled --quiet dms.service 2>/dev/null && say "HINWEIS: Die Unit von Alpe 1.0 (dms.service) ist noch eingeschaltet – «bash $0 ein» schaltet sie ab."
    systemd_boot || say "HINWEIS: Plasma startet nicht über systemd (startkderc systemdBoot=false) – das Abschalten von plasmashell wirkt so nicht."
    ;;
ein)
    sc cat alpe.service >/dev/null 2>&1 || { say "alpe.service fehlt – zuerst das Paket alpe-shell installieren."; exit 1; }
    systemd_boot || { say "Plasma startet nicht über systemd (startkderc systemdBoot=false). Bitte zuerst einschalten:"
        say "   kwriteconfig6 --file startkderc --group General --key systemdBoot --delete"; exit 1; }
    ohne_umzug && { say "Die Einstellungen von Alpe 1.0 sind noch nicht übernommen – zuerst «alpe umzug». Nichts umgeschaltet."; exit 1; }
    sc mask plasma-plasmashell.service >/dev/null 2>&1 && say "plasmashell abgeschaltet (maskiert)"
    # Plan 6.2: «alpe kde ein» schaltet die Unit von 1.0 ab – nie zwei Shells (bis Umzug-Ende)
    if sc is-enabled --quiet dms.service 2>/dev/null; then
        sc disable dms.service >/dev/null 2>&1 && say "dms.service (Alpe 1.0) ausgeschaltet"
    fi
    sc enable alpe.service >/dev/null 2>&1 && say "alpe.service eingeschaltet"
    if [ "${2:-}" = "--jetzt" ]; then
        sc stop plasma-plasmashell.service 2>/dev/null
        # Conflicts=dms.service in alpe.service hält eine laufende Shell von 1.0 dabei an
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
    if sc is-enabled --quiet dms.service 2>/dev/null; then
        sc disable dms.service >/dev/null 2>&1 && say "dms.service (Alpe 1.0) ausgeschaltet"
    fi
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
