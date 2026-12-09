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
# «ein» hält den Zustand vorher fest (~/.config/alpe/kde-vorher: Unit der bisherigen Shell eingeschaltet, plasmashell
# maskiert); «aus» stellt ihn ohne Alpe 1.0 wieder her (Plan 0.8 Nr. 158 (3)).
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
# alpe-namen-ausnahme: umzug-ende – die Unit von 1.0 mit anhalten (E4.18); «DMS erkannt» (Plan 7.11)
# Plan 0.8 Nr. 158 (3): stellt DMS die Oberfläche wieder (plasmashell war schon vor «ein» maskiert, dms.service ist
# eingeschaltet), startet zu_plasma statt Plasma DMS – ZIEL «dms» (nur bei DMS ohne Alpe 1.0, dann hält es dms.service
# nicht an)
zu_plasma() {
    local befehl units ziel="plasma-plasmashell.service" name="Plasma"
    if [ "${1:-}" = dms ]; then ziel="dms.service"; name="DMS"; fi
    units="alpe.service dms.service"
    # Plan 7.11 (D3.5, N2): gehört dms.service nicht zu Alpe 1.0, nur alpe.service – dms.service gehört zu DMS
    { [ "${1:-}" = dms ] || ! dms_zu_10; } && units="alpe.service"
    befehl="$(printf '%q ' "$SYSTEMCTL")--user stop $units; exec $(printf '%q ' "$SYSTEMCTL")--user start $ziel"
    say "Alpe wird angehalten, danach startet $name (ein Terminal aus dem Starter von Alpe schliesst sich dabei)."
    if command -v "$SYSTEMD_RUN" >/dev/null 2>&1; then
        "$SYSTEMD_RUN" --user --no-block --collect --quiet --unit="alpe-zu-plasma-$$" /bin/sh -c "$befehl" \
            || { say "Umschalten nicht gestartet – von Hand: systemctl --user stop alpe.service; systemctl --user start $ziel"; return 1; }
    else
        # shellcheck disable=SC2086 – $units sind zwei bzw. ein Name ohne Leerzeichen
        sc stop $units 2>/dev/null
        sc start "$ziel" && say "$name läuft jetzt."
    fi
}
# alpe-namen-ausnahme: umzug-ende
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
# Plan 7.11 (D3.5, N2 der Prüfung): gehört dms.service zu Alpe 1.0 (dann ausschalten bzw. anhalten wie bisher)? Die eine
# Regel in «alpe umzug --auskunft zu-10» (K15 der Prüfung zu D3.5N; wie «alpe entfernen»): ja bei der Art «1.0» und bei
# keinen Spuren mit einem Merkmal von 1.0 (Reste); nein bei «dms», bei keinen Spuren ohne Merkmal und wenn es nicht zu
# bestimmen ist. ALPE_DMS_LASSEN=1 (von «alpe entfernen») heisst nein; ein anderer Wert wirkt nicht (K14).
dms_zu_10() {
    [ "${ALPE_DMS_LASSEN:-}" = 1 ] && return 1
    local u
    u="$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/umzug.py"
    { [ -f "$u" ] && command -v python3 >/dev/null 2>&1; } || return 1
    python3 -W ignore "$u" --auskunft zu-10 >/dev/null 2>&1
}

# Plan 0.8 Nr. 158 (3), 7.11: der Zustand vor «ein» – dms.service eingeschaltet oder nicht, plasmashell maskiert oder
# nicht. «ein» hält ihn vor der ersten Änderung fest: über eine Temp-Datei im selben Ordner und eine harte Verknüpfung
# (ln schlägt fehl, wenn es die Datei schon gibt – nie überschreibend; ein weiteres «ein» lässt sie stehen, auch nach
# einem Abbruch). «aus» stellt ihn wieder her, wenn dms.service nicht zu Alpe 1.0 gehört («DMS erkannt», auch wenn es
# nicht zu bestimmen ist), und entfernt die Datei erst danach; bei «Alpe 1.0» bleibt «aus» wie bisher, die Datei geht
# ebenfalls weg. Der Name steht in den Schutzlisten SICHERUNGEN in tools/entfernen.sh und BACKUP_SKIP/RESTORE_SKIP in
# tools/alpe; für den Umzug ist er eine Ausnahme mit Grund im Test F1.11 (tests/test_umzug_aufraeumen_rueckweg.py) – der
# Umzug ändert die Datei nie. «alpe entfernen --alles» lässt sie stehen, solange sie nicht wiederhergestellt ist.
# Nachbesserung (Prüfung zu aea064c, Befund 1): Die Datei hält auch fest, ob dms.service bei «ein» zu Alpe 1.0 gehörte
# (zu10=ja|nein) – wiederhergestellt wird nur, wenn nicht (bei Alpe 1.0 bleibt alles wie bisher, auch wenn die Merkmale
# später verschwinden). Wirkt «ein» schon (plasmashell maskiert und alpe.service an, oder die eigene kde.conf liegt da,
# etwa von einem Stand vor dieser Datei oder von «alpe umzug», das sie unter KDE mit demselben Inhalt anlegt), ist der
# Zustand vorher nicht mehr zu sehen: dann «unbekannt», und «aus» behandelt ihn wie bisher (plasmashell wieder
# zugelassen, dms.service nicht angefasst). ALPE_KDE_ABBRUCH=STELLE (nur Tests) endet an dieser Stelle mit 9.
VORHER="$CONFIG/alpe/kde-vorher"
abbruch() { if [ "${ALPE_KDE_ABBRUCH:-}" = "$1" ]; then say "ABBRUCH (Test): $1"; exit 9; fi; }
vorher_wert() { sed -n "s/^$1=//p" "$VORHER" 2>/dev/null | head -n 1; }
# eigene Temp-Reste eines abgebrochenen «ein» (kde-vorher.<PID>.neu, nur gewöhnliche Dateien)
vorher_reste() {
    local r
    for r in "$VORHER".*.neu; do
        if [ -f "$r" ] && [ ! -L "$r" ]; then rm -f "$r"; fi
    done
    return 0
}
vorher_festhalten() {
    local dms=aus plasma=zugelassen zu10=nein tmp
    vorher_reste
    if [ -e "$VORHER" ] || [ -L "$VORHER" ]; then return 0; fi
    sc is-enabled --quiet dms.service 2>/dev/null && dms=an
    masked && plasma=maskiert
    dms_zu_10 && zu10=ja
    if { masked && enabled; } || dropin_unser; then
        # «ein» wirkt schon – was vorher galt, ist nicht mehr zu sehen
        plasma=unbekannt
        [ "$dms" = an ] || dms=unbekannt
        say "HINWEIS: «alpe kde ein» wirkt schon – der Zustand davor ist nicht mehr zu sehen (plasmashell $plasma, dms.service $dms)."
    fi
    mkdir -p "$(dirname "$VORHER")" || return 1
    tmp="$VORHER.$$.neu"
    printf '%s\n' "# Zustand vor «alpe kde ein» – «alpe kde aus» und «alpe entfernen» stellen ihn bei DMS ohne Alpe 1.0 wieder her (Alpe, Plan 0.8 Nr. 158 (3))" \
        "dms.service=$dms" "plasmashell=$plasma" "zu10=$zu10" >"$tmp" || { rm -f "$tmp"; return 1; }
    abbruch ein-nach-temp
    ln "$tmp" "$VORHER" 2>/dev/null
    rm -f "$tmp"
    [ -f "$VORHER" ] || return 1
    say "Zustand vorher festgehalten (${VORHER/#"$HOME"/\~}): dms.service $dms, plasmashell $plasma, zu Alpe 1.0: $zu10"
    abbruch ein-nach-festhalten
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
    # Nachbesserung (Prüfung zu aea064c, Befund 6; Punkt 2.2): über eine Temp-Datei im selben Ordner und ln (nie
    # überschreibend); eigene Reste eines Abbruchs (kde.conf.<PID>.neu) gehen vorher weg
    local tmp r
    mkdir -p "$(dirname "$DROPIN")" || { say "Drop-in ${DROPIN/#"$HOME"/\~} nicht angelegt"; return 1; }
    for r in "$DROPIN".*.neu; do
        if [ -f "$r" ] && [ ! -L "$r" ]; then rm -f "$r"; fi
    done
    tmp="$DROPIN.$$.neu"
    printf '%s\n' "$DROPIN_INHALT" >"$tmp" || { rm -f "$tmp"; say "Drop-in ${DROPIN/#"$HOME"/\~} nicht angelegt"; return 1; }
    abbruch ein-dropin-temp
    ln "$tmp" "$DROPIN" 2>/dev/null
    rm -f "$tmp"
    dropin_unser || { say "Drop-in ${DROPIN/#"$HOME"/\~} nicht angelegt"; return 1; }
    say "Drop-in angelegt: ${DROPIN/#"$HOME"/\~} (QT_QPA_PLATFORMTHEME=kde)"
    sc daemon-reload >/dev/null 2>&1
}
dropin_entfernen() {
    local r rest=0
    # Auflage (Befund 4 der Prüfung zu b6fac9a): eigene Reste eines abgebrochenen dropin_anlegen (kde.conf.<PID>.neu);
    # war das alles, geht auch der dann leere Ordner weg (rmdir nur leer)
    for r in "$DROPIN".*.neu; do
        if [ -f "$r" ] && [ ! -L "$r" ]; then rm -f "$r" && rest=1; fi
    done
    if [ "$rest" = 1 ] && ! dropin_unser; then rmdir "$(dirname "$DROPIN")" 2>/dev/null; fi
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
    # Plan 0.8 Nr. 158 (3): vor der ersten Änderung den Zustand vorher festhalten
    vorher_festhalten || { say "Zustand vorher nicht festgehalten (${VORHER/#"$HOME"/\~}) – nichts umgeschaltet."; exit 1; }
    sc mask plasma-plasmashell.service >/dev/null 2>&1 && say "plasmashell abgeschaltet (maskiert)"
    abbruch ein-nach-mask
    # Plan 6.2: «alpe kde ein» schaltet die Unit von 1.0 ab – nie zwei Shells (bis Umzug-Ende)
    # alpe-namen-ausnahme: umzug-ende – Unit von 1.0 abschalten
    # Plan 7.11 (D3.5), 0.8 Nr. 158 (3): auch bei DMS ohne Alpe 1.0 – «aus» und «alpe entfernen» schalten es dann wieder
    # ein (Zustand vorher, oben festgehalten)
    if sc is-enabled --quiet dms.service 2>/dev/null; then
        if dms_zu_10; then
            sc disable dms.service >/dev/null 2>&1 && say "dms.service (Alpe 1.0) ausgeschaltet"
        else
            sc disable dms.service >/dev/null 2>&1 \
                && say "dms.service (DMS) ausgeschaltet – nie zwei Shells; «alpe kde aus» und «alpe entfernen» schalten es wieder ein"
        fi
    fi
    abbruch ein-nach-dms
    # alpe-namen-ausnahme: umzug-ende
    # vor enable und start, damit schon der erste Start ihn hat (daemon-reload in dropin_anlegen)
    dropin_anlegen
    abbruch ein-nach-dropin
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
    # alpe-namen-ausnahme: umzug-ende – Unit von 1.0 abschalten; «DMS erkannt» (Plan 7.11, 0.8 Nr. 158 (3))
    # Plan 0.8 Nr. 158 (3): bei DMS ohne Alpe 1.0 (auch wenn nicht zu bestimmen) den Zustand vor «ein» wiederherstellen –
    # festgestellt, bevor etwas geändert wird
    dms_lassen=0
    dms_zu_10 || dms_lassen=1
    vorher_reste
    v_dms=""
    v_plasma=""
    # Nachbesserung (Befund 1): nur, wenn dms.service auch bei «ein» nicht zu Alpe 1.0 gehörte (zu10=nein)
    if [ "$dms_lassen" = 1 ] && [ -f "$VORHER" ] && [ "$(vorher_wert zu10)" = nein ]; then
        v_dms="$(vorher_wert dms.service)"
        v_plasma="$(vorher_wert plasmashell)"
    fi
    aus_fehler=0
    if [ "$v_plasma" = maskiert ]; then
        say "plasmashell bleibt maskiert (war es schon vor «alpe kde ein»)"
    else
        sc unmask plasma-plasmashell.service >/dev/null 2>&1 && say "plasmashell wieder zugelassen"
    fi
    abbruch aus-nach-plasma
    sc disable alpe.service >/dev/null 2>&1 && say "alpe.service ausgeschaltet"
    abbruch aus-nach-alpe
    # Wie vor E4.12a: auch die Unit von 1.0 aus (eine mit 1.0 eingerichtete Sitzung) – sonst liefen ab der nächsten
    # Anmeldung plasmashell und die Shell von 1.0 nebeneinander (Plan 6.2; bis Umzug-Ende)
    # Plan 7.11 (D3.5, N2): gehört die Unit nicht zu Alpe 1.0 (auch bei «alpe kde aus» direkt), wird sie nicht
    # ausgeschaltet; war sie vor «ein» eingeschaltet, schaltet «aus» sie wieder ein (0.8 Nr. 158 (3))
    if [ "$dms_lassen" = 1 ]; then
        if [ "$v_dms" = an ]; then
            if sc is-enabled --quiet dms.service 2>/dev/null; then
                say "dms.service ist eingeschaltet"
            elif sc enable dms.service >/dev/null 2>&1; then
                # Plan 0.8 Nr. 159 (5): festgehalten ist nur ja oder nein – «enable» legt die Verweise nach [Install] der
                # Unit an, nicht unbedingt dieselben wie vorher; der Satz verspricht nicht mehr
                say "dms.service wieder eingeschaltet (nach [Install] der Unit)"
            else
                say "dms.service liess sich nicht wieder einschalten – von Hand: systemctl --user enable dms.service"
                say "(der Zustand vorher bleibt in ${VORHER/#"$HOME"/\~})"
                aus_fehler=1
            fi
        elif sc is-enabled --quiet dms.service 2>/dev/null; then
            say "dms.service bleibt eingeschaltet (gehört zu DMS, nicht zu Alpe 1.0) – startet bei der nächsten Anmeldung neben Plasma; ausschalten: systemctl --user disable dms.service"
        fi
    elif sc is-enabled --quiet dms.service 2>/dev/null; then
        sc disable dms.service >/dev/null 2>&1 && say "dms.service (Alpe 1.0) ausgeschaltet"
    fi
    abbruch aus-nach-dms
    dropin_entfernen
    abbruch aus-nach-dropin
    # der Zustand vorher ist wiederhergestellt (bzw. bei Alpe 1.0 nicht wiederherzustellen) – erst jetzt weg
    if [ "$aus_fehler" = 0 ] && { [ -e "$VORHER" ] || [ -L "$VORHER" ]; }; then
        rm -f "$VORHER" && say "Zustand vor «alpe kde ein» erledigt: ${VORHER/#"$HOME"/\~} entfernt"
    fi
    if [ "${2:-}" = "--jetzt" ]; then
        # Nachbesserung (Befund 2): bleibt plasmashell maskiert und ist dms.service nicht eingeschaltet, könnte jetzt nichts
        # starten – Alpe läuft dann bis zum Abmelden weiter
        if [ "$dms_lassen" = 1 ] && masked && sc is-enabled --quiet dms.service 2>/dev/null; then zu_plasma dms
        elif masked; then
            say "plasmashell bleibt maskiert und dms.service ist nicht eingeschaltet – jetzt startet keine andere Oberfläche;"
            say "Alpe läuft bis zum Abmelden weiter. Wirksam ab der nächsten Anmeldung."
        else zu_plasma; fi
    else
        say "Wirksam ab der nächsten Anmeldung."
    fi
    [ "$aus_fehler" = 0 ] || exit 1
    ;;
plasma-jetzt)
    # Plan 0.8 Nr. 158 (3): war plasmashell schon vor «ein» maskiert und stellt DMS die Oberfläche (eingeschaltet, nicht
    # Alpe 1.0), startet statt Plasma DMS
    if masked && ! dms_zu_10 && sc is-enabled --quiet dms.service 2>/dev/null; then zu_plasma dms; exit $?; fi
    # alpe-namen-ausnahme: umzug-ende
    # Bei maskiertem plasmashell gäbe es danach keine Oberfläche – Alpe nicht anhalten (Nachbesserung, Befund 2: war
    # plasmashell schon vor «ein» maskiert, hat «aus» es so gelassen)
    masked && { say "plasmashell ist maskiert und keine andere Oberfläche eingeschaltet – nichts umgeschaltet, Alpe läuft bis"
                say "zum Abmelden weiter. War plasmashell schon vor «alpe kde ein» maskiert, gilt das so; sonst zuerst: bash $0 aus"
                exit 1; }
    zu_plasma ;;
*)
    # der ganze Kopf bis zur ersten Zeile ohne «#», unabhängig von seiner Länge
    sed -n '2,/^[^#]/{/^#/p}' "$0" | sed 's/^# \{0,1\}//'; exit 2 ;;
esac
