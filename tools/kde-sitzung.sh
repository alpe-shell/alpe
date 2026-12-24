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
# maskiert); «aus» stellt ihn ohne Alpe 1.0 wieder her.
# «aus» stellt auch Sperrbildschirm und Titelleisten von KDE wieder ein, ein späteres «ein» die von Alpe.
set -uo pipefail
# Fremde Programme über Variablen (Tests setzen Attrappen ein)
SYSTEMCTL="${ALPE_SYSTEMCTL:-systemctl}"
KREADCONFIG="${ALPE_KREADCONFIG:-kreadconfig6}"
SYSTEMD_RUN="${ALPE_SYSTEMD_RUN:-systemd-run}"
CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}"
say() { printf '%s\n' "$*"; }
sc() { "$SYSTEMCTL" --user "$@"; }
# Ohne Benutzerbus (etwa nach «su») erreicht systemctl keine Unit: jeder Schritt scheiterte still. Dann nichts anfangen –
# Rückgabewert 3 heisst «nichts geändert» (so liest es auch tools/entfernen.sh).
bus_oder_ende() {
    sc show-environment >/dev/null 2>&1 && return 0
    say "FEHLER: kein Zugriff auf Deine Benutzerdienste (systemctl --user) – nichts umgeschaltet."
    say "Melde Dich direkt mit diesem Benutzer an (grafisch, auf einer Textkonsole oder über ssh), nicht mit su oder sudo."
    exit 3
}
# Läuft gerade eine Sitzung, in der ZIEL etwas zu suchen hat? Nein: niemand ist grafisch angemeldet (Textkonsole, ssh),
# oder ZIEL ist plasmashell und es läuft ein anderer Desktop (Hyprland neben KDE im selben Home).
sitzung_fuer() {
    case "$(sc is-active graphical-session.target 2>/dev/null)" in inactive|failed) return 1 ;; esac
    [ "$1" = plasma-plasmashell.service ] || return 0
    case "$(sc show-environment 2>/dev/null | sed -n 's/^XDG_CURRENT_DESKTOP=//p')" in
        ""|*KDE*|*kwin*|*KWIN*) return 0 ;;
    esac
    return 1
}

# «masked-runtime»: Maske unter /run, bis zum Neustart
masked() { case "$(sc is-enabled plasma-plasmashell.service 2>/dev/null)" in masked|masked-runtime) return 0 ;; *) return 1 ;; esac; }
# Nur sie gilt auch nach dem Neustart
dauerhaft_maskiert() { [ "$(sc is-enabled plasma-plasmashell.service 2>/dev/null)" = masked ]; }
# Die im Home, wie «ein» sie anlegt
eigene_maske() { [ "$(readlink "$CONFIG/systemd/user/plasma-plasmashell.service" 2>/dev/null)" = /dev/null ]; }
# Der Befehl, der die Maske wirklich wegnimmt: Eine für alle Benutzer (/etc, /run/systemd) oder nur bis zum Neustart (/run)
# lässt «systemctl --user unmask» stehen (gleich in tools/entfernen.sh)
unmask_befehl() {
    case "$(sc show --value -p FragmentPath plasma-plasmashell.service 2>/dev/null)" in
        /etc/*) say "sudo systemctl --global unmask plasma-plasmashell.service" ;;
        /run/systemd/*) say "sudo systemctl --global --runtime unmask plasma-plasmashell.service" ;;
        /run/*) say "systemctl --user --runtime unmask plasma-plasmashell.service" ;;
        *) say "systemctl --user unmask plasma-plasmashell.service" ;;
    esac
}
enabled() { sc is-enabled --quiet alpe.service 2>/dev/null; }
systemd_boot() {
    command -v "$KREADCONFIG" >/dev/null 2>&1 || return 0
    [ "$("$KREADCONFIG" --file startkderc --group General --key systemdBoot 2>/dev/null)" != false ]
}
# Alpe anhalten, erst danach plasmashell starten – nie beide zugleich
# (Busnamen wie org.freedesktop.Notifications). Ein Terminal aus dem Starter von Alpe liegt in der Kontrollgruppe von
# alpe.service und endet mit ihr, samt diesem Skript; darum laufen Anhalten und Start in einer kurzlebigen eigenen Unit
# (systemd-run), die das überlebt. Die Unit von 1.0 hält sie mit an (bis Umzug-Ende).
# alpe-namen-ausnahme: umzug-ende – die Unit von 1.0 mit anhalten; «DMS erkannt»
# Stellt DMS die Oberfläche wieder (plasmashell war schon vor «ein» maskiert, dms.service ist
# eingeschaltet), startet zu_plasma statt Plasma DMS – ZIEL «dms» (nur bei DMS ohne Alpe 1.0, dann hält es dms.service
# nicht an)
zu_plasma() {
    local befehl units ziel="plasma-plasmashell.service" name="Plasma"
    if [ "${1:-}" = dms ]; then ziel="dms.service"; name="DMS"; fi
    units="alpe.service dms.service"
    # Gehört dms.service nicht zu Alpe 1.0, nur alpe.service – dms.service gehört zu DMS
    { [ "${1:-}" = dms ] || ! dms_zu_10; } && units="alpe.service"
    befehl="$(printf '%q ' "$SYSTEMCTL")--user stop $units; exec $(printf '%q ' "$SYSTEMCTL")--user start $ziel"
    if ! sitzung_fuer "$ziel"; then
        # shellcheck disable=SC2086 – $units sind zwei bzw. ein Name ohne Leerzeichen
        sc stop $units 2>/dev/null
        say "Alpe ist angehalten. Hier läuft keine Sitzung für $name – $name startet mit der nächsten Anmeldung."
        return 0
    fi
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
# Haken wie bei «alpe start»: Ohne übernommene Einstellungen von 1.0 startet alpe.service nicht
# (Rückgabewert 78) – dann gäbe es nach «ein» keine Oberfläche.
# alpe-namen-ausnahme: umzug-ende – Einstellungen von 1.0
# Nur bei «Alpe 1.0» – Einstellungen von DMS ohne Merkmal von 1.0 («DMS erkannt») zählen nicht; ist die
# Art nicht zu bestimmen, wie bisher
ohne_umzug() {
    [ ! -f "$CONFIG/alpe/settings.json" ] && [ -f "$CONFIG/dms/settings.json" ] || return 1
    local art
    art="$(python3 -W ignore "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/umzug.py" --auskunft art 2>/dev/null)" || art=""
    [ "$art" != dms ]
}
# Gehört dms.service zu Alpe 1.0 (dann ausschalten bzw. anhalten wie bisher)? Die eine
# Regel in «alpe umzug --auskunft zu-10» (wie «alpe entfernen»): ja bei der Art «1.0» und bei
# keinen Spuren mit einem Merkmal von 1.0 (Reste); nein bei «dms», bei keinen Spuren ohne Merkmal und wenn es nicht zu
# bestimmen ist. ALPE_DMS_LASSEN=1 (von «alpe entfernen») heisst nein; ein anderer Wert wirkt nicht.
dms_zu_10() {
    [ "${ALPE_DMS_LASSEN:-}" = 1 ] && return 1
    local u
    u="$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/umzug.py"
    { [ -f "$u" ] && command -v python3 >/dev/null 2>&1; } || return 1
    python3 -W ignore "$u" --auskunft zu-10 >/dev/null 2>&1
}

# Der Zustand vor «ein» – dms.service eingeschaltet oder nicht, plasmashell maskiert oder
# nicht. «ein» hält ihn vor der ersten Änderung fest: über eine Temp-Datei im selben Ordner und eine harte Verknüpfung
# (ln schlägt fehl, wenn es die Datei schon gibt – nie überschreibend; ein weiteres «ein» lässt sie stehen, auch nach
# einem Abbruch). «aus» stellt ihn wieder her, wenn dms.service nicht zu Alpe 1.0 gehört («DMS erkannt», auch wenn es
# nicht zu bestimmen ist), und entfernt die Datei erst danach; bei «Alpe 1.0» bleibt «aus» wie bisher, die Datei geht
# ebenfalls weg. Der Name steht in den Schutzlisten SICHERUNGEN in tools/entfernen.sh und BACKUP_SKIP/RESTORE_SKIP in
# tools/alpe; für den Umzug ist er eine Ausnahme – der
# Umzug ändert die Datei nie. «alpe entfernen --alles» lässt sie stehen, solange sie nicht wiederhergestellt ist.
# Die Datei hält auch fest, ob dms.service bei «ein» zu Alpe 1.0 gehörte
# (zu10=ja|nein) – wiederhergestellt wird nur, wenn nicht (bei Alpe 1.0 bleibt alles wie bisher, auch wenn die Merkmale
# später verschwinden). Wirkt «ein» schon (plasmashell maskiert und alpe.service an, oder die eigene kde.conf liegt da,
# etwa von einem Stand vor dieser Datei oder von «alpe umzug», das sie unter KDE mit demselben Inhalt anlegt), ist der
# Zustand vorher nicht mehr zu sehen: dann «unbekannt», und «aus» behandelt ihn wie bisher (plasmashell wieder
# zugelassen, dms.service nicht angefasst). ALPE_KDE_ABBRUCH=STELLE (nur Tests) endet an dieser Stelle mit 9.
VORHER="$CONFIG/alpe/kde-vorher"
abbruch() { if [ "${ALPE_KDE_ABBRUCH:-}" = "$1" ]; then say "ABBRUCH (Test): $1"; exit 9; fi; }
vorher_wert() { sed -n "s/^$1=//p" "$VORHER" 2>/dev/null | head -n 1; }
# Fällt der Strom kurz nach dem Umschalten aus, blieben die drei kleinen Dateien dieses Skripts sonst leer:
# sofort auf den Datenträger schreiben, nicht erst Sekunden später
auf_platte() { sync "$1" 2>/dev/null; return 0; }
# eigene Temp-Reste eines abgebrochenen «ein» (kde-vorher.<PID>.neu, nur gewöhnliche Dateien) und leere eigene Dateien
# nach einem Stromausfall – eine leere kde.conf gälte sonst für immer als fremd
vorher_reste() {
    local r
    for r in "$VORHER".*.neu; do
        if [ -f "$r" ] && [ ! -L "$r" ]; then rm -f "$r"; fi
    done
    for r in "$VORHER" "$DROPIN" "$NACH_EIN"; do
        if [ -f "$r" ] && [ ! -L "$r" ] && [ ! -s "$r" ]; then rm -f "$r"; fi
    done
    return 0
}
vorher_festhalten() {
    local dms=aus plasma=zugelassen zu10=nein tmp leer=0
    # Leere eigene Dateien nach einem Stromausfall: «ein» lief schon einmal, eine Maske kann von dort sein
    { [ -f "$VORHER" ] && [ ! -s "$VORHER" ]; } || { [ -f "$DROPIN" ] && [ ! -s "$DROPIN" ]; } && leer=1
    vorher_reste
    if [ -e "$VORHER" ] || [ -L "$VORHER" ]; then return 0; fi
    sc is-enabled --quiet dms.service 2>/dev/null && dms=an
    # Eine Maske unter /run ist nach dem Neustart weg: Als «maskiert» festgehalten, liesse «aus» später die von «ein» stehen
    dauerhaft_maskiert && plasma=maskiert
    dms_zu_10 && zu10=ja
    if [ "$leer" = 1 ] || { dauerhaft_maskiert && enabled; } || dropin_unser; then
        # «ein» wirkt schon – was vorher galt, ist nicht mehr zu sehen
        plasma=unbekannt
        [ "$dms" = an ] || dms=unbekannt
        say "HINWEIS: «alpe kde ein» wirkt schon – der Zustand davor ist nicht mehr zu sehen (plasmashell $plasma, dms.service $dms)."
    fi
    mkdir -p "$(dirname "$VORHER")" || return 1
    tmp="$VORHER.$$.neu"
    printf '%s\n' "# Zustand vor «alpe kde ein» – «alpe kde aus» und «alpe entfernen» stellen ihn bei DMS ohne Alpe 1.0 wieder her" \
        "dms.service=$dms" "plasmashell=$plasma" "zu10=$zu10" >"$tmp" || { rm -f "$tmp"; return 1; }
    auf_platte "$tmp"
    abbruch ein-nach-temp
    ln "$tmp" "$VORHER" 2>/dev/null
    rm -f "$tmp"
    [ -f "$VORHER" ] || return 1
    say "Zustand vorher festgehalten (${VORHER/#"$HOME"/\~}): dms.service $dms, plasmashell $plasma, zu Alpe 1.0: $zu10"
    abbruch ein-nach-festhalten
}
# alpe-namen-ausnahme: umzug-ende

# Unter KDE braucht Alpe QT_QPA_PLATFORMTHEME=kde (KDE-Dialoge und
# -Farben; 1.0 setzte es im Drop-in kwin.conf seiner Unit). Nicht im Paket, weil es unter Hyprland falsch wäre.
# Eine kde.conf mit anderem Inhalt gehört nicht diesem Skript: sie wird weder überschrieben noch entfernt, nur genannt.
DROPIN="$CONFIG/systemd/user/alpe.service.d/kde.conf"
DROPIN_INHALT="# Angelegt von «alpe kde ein», entfernt von «alpe kde aus» (Alpe)
[Service]
Environment=QT_QPA_PLATFORMTHEME=kde"
# Bis 1.1.0-rc.1 stand in der Klammer noch mehr: von der ersten Zeile zählt nur der Anfang
dropin_unser() {
    [ -f "$DROPIN" ] && [[ $(head -n 1 "$DROPIN") == "${DROPIN_INHALT%%")"$'\n'*}"* ]] \
        && [ "$(tail -n +2 "$DROPIN")" = "${DROPIN_INHALT#*$'\n'}" ]
}
dropin_anlegen() {
    if dropin_unser; then return 0; fi
    if [ -e "$DROPIN" ] || [ -L "$DROPIN" ]; then
        say "bleibt: ${DROPIN/#"$HOME"/\~} mit eigenem Inhalt (QT_QPA_PLATFORMTHEME=kde bitte selbst prüfen)"
        return 0
    fi
    # Über eine Temp-Datei im selben Ordner und ln (nie
    # überschreibend); eigene Reste eines Abbruchs (kde.conf.<PID>.neu) gehen vorher weg
    local tmp r
    mkdir -p "$(dirname "$DROPIN")" || { say "Drop-in ${DROPIN/#"$HOME"/\~} nicht angelegt"; return 1; }
    for r in "$DROPIN".*.neu; do
        if [ -f "$r" ] && [ ! -L "$r" ]; then rm -f "$r"; fi
    done
    tmp="$DROPIN.$$.neu"
    printf '%s\n' "$DROPIN_INHALT" >"$tmp" || { rm -f "$tmp"; say "Drop-in ${DROPIN/#"$HOME"/\~} nicht angelegt"; return 1; }
    auf_platte "$tmp"
    abbruch ein-dropin-temp
    ln "$tmp" "$DROPIN" 2>/dev/null
    rm -f "$tmp"
    dropin_unser || { say "Drop-in ${DROPIN/#"$HOME"/\~} nicht angelegt"; return 1; }
    say "Drop-in angelegt: ${DROPIN/#"$HOME"/\~} (QT_QPA_PLATFORMTHEME=kde)"
    sc daemon-reload >/dev/null 2>&1
}
dropin_entfernen() {
    local r rest=0
    # Eigene Reste eines abgebrochenen dropin_anlegen (kde.conf.<PID>.neu);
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

# plasmashell liest denselben Eintrag wie der Sperrdienst (plasmashellrc [Shell] ShellPackage) und zeigt mit dem Paket
# von Alpe weder Leiste noch Desktop. Darum gilt er nur, solange plasmashell abgeschaltet ist; ebenso die Regel «ohne
# Titelleiste» (die Griffleiste kommt von Alpe). Was «aus» zurücknimmt, steht in kde-nach-ein; «ein» stellt es wieder her.
WERKZEUGE="$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")"
NACH_EIN="$CONFIG/alpe/kde-nach-ein"
sperre_alpe() { grep -qs '^ShellPackage=org\.alpe\.desktop$' "$CONFIG/plasmashellrc"; }
merken() {
    grep -qsx "$1" "$NACH_EIN" && return 0
    mkdir -p "$(dirname "$NACH_EIN")" && printf '%s\n' "$1" >>"$NACH_EIN" && auf_platte "$NACH_EIN"
}
plasma_herrichten() {
    # erst vormerken, dann ändern: nach einem Abbruch dazwischen wüsste ein späteres «ein» sonst nichts davon
    if grep -qsx 'Description=Alpe: ohne Titelleiste' "$CONFIG/kwinrulesrc"; then
        merken titelleisten
        python3 "$WERKZEUGE/titelleisten.py" an
    fi
    sperre_alpe || return 0
    merken sperre
    bash "$WERKZEUGE/lockscreen.sh" use kde >/dev/null
    if sperre_alpe; then
        # nicht zurückgestellt: auch nichts wiederherzustellen
        local rest
        rest="$(grep -vx sperre "$NACH_EIN" 2>/dev/null)"
        if [ -n "$rest" ]; then printf '%s\n' "$rest" >"$NACH_EIN"; else rm -f "$NACH_EIN"; fi
        say "FEHLER: die Sperre von Alpe ist noch eingestellt – Plasma zeigte so keine Leiste. Von Hand:"
        say "   kwriteconfig6 --file plasmashellrc --group Shell --key ShellPackage --delete"
        return 1
    fi
    say "Sperrbildschirm wieder von KDE («alpe kde ein» stellt den von Alpe wieder ein)"
}
# Bleibt plasmashell maskiert, hat «aus» plasma_herrichten ausgelassen: Mit dem unmask-Befehl allein käme ein Plasma ohne
# Leiste. $1: der Zustand vorher ist erledigt (0) – dann räumt ein zweites «aus» den Rest ab, sonst nur der Befehl von Hand
rest_nennen() {
    sperre_alpe || return 0
    if [ "$1" = 0 ]; then say "   danach nochmals: alpe kde aus   (sonst zeigt Plasma keine Leiste)"
    else say "   und: kwriteconfig6 --file plasmashellrc --group Shell --key ShellPackage --delete   (sonst zeigt Plasma keine Leiste)"; fi
}
alpe_herrichten() {
    [ -f "$NACH_EIN" ] || return 0
    if grep -qx sperre "$NACH_EIN"; then bash "$WERKZEUGE/lockscreen.sh" install; fi
    if grep -qx titelleisten "$NACH_EIN"; then python3 "$WERKZEUGE/titelleisten.py" aus; fi
    rm -f "$NACH_EIN"
}

case "${1:-status}" in
status)
    bus_oder_ende
    if dauerhaft_maskiert && enabled; then say "Alpe stellt die Oberfläche (plasmashell abgeschaltet, alpe.service an)."
    elif masked && enabled; then say "Alpe stellt die Oberfläche, plasmashell ist aber nur bis zum Neustart abgeschaltet – danach liefen beide. Beheben: bash $0 ein"
    elif masked; then say "plasmashell ist abgeschaltet, alpe.service aber nicht eingeschaltet – nach der Anmeldung fehlt die Oberfläche. Beheben: bash $0 ein"
    elif enabled; then say "alpe.service ist an, plasmashell aber auch – beide Oberflächen laufen. Beheben: bash $0 ein"
    else say "Plasma stellt die Oberfläche. Wechseln: bash $0 ein"; fi
    # alpe-namen-ausnahme: umzug-ende – Unit von 1.0 nur abfragen
    if sc is-enabled --quiet dms.service 2>/dev/null; then
        # Bei DMS ohne Alpe 1.0 heisst die Unit so
        if dms_zu_10; then say "HINWEIS: Die Unit von Alpe 1.0 (dms.service) ist noch eingeschaltet – «bash $0 ein» schaltet sie ab."
        else say "HINWEIS: dms.service (DMS) ist eingeschaltet – «bash $0 ein» schaltet es ab (nie zwei Shells)."; fi
    fi
    # alpe-namen-ausnahme: umzug-ende
    systemd_boot || say "HINWEIS: Plasma startet nicht über systemd (startkderc systemdBoot=false) – das Abschalten von plasmashell wirkt so nicht."
    ;;
ein)
    bus_oder_ende
    sc cat alpe.service >/dev/null 2>&1 || { say "alpe.service fehlt – zuerst das Paket alpe-shell installieren."; exit 1; }
    systemd_boot || { say "Plasma startet nicht über systemd (startkderc systemdBoot=false). Bitte zuerst einschalten:"
        say "   kwriteconfig6 --file startkderc --group General --key systemdBoot --delete"; exit 1; }
    ohne_umzug && { say "Die Einstellungen von Alpe 1.0 sind noch nicht übernommen – zuerst «alpe umzug». Nichts umgeschaltet."; exit 1; }
    # Ein Umzug, der ansteht, wird genannt, aber nicht aufgerufen
    if umzug_grund="$(python3 "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/umzug.py" --offen 2>/dev/null)"; then
        say "HINWEIS: $umzug_grund – «alpe umzug» (alpe kde ein ruft ihn nicht auf)."
    fi
    # Vor der ersten Änderung den Zustand vorher festhalten
    vorher_festhalten || { say "Zustand vorher nicht festgehalten (${VORHER/#"$HOME"/\~}) – nichts umgeschaltet."; exit 1; }
    # Zuerst Alpe einschalten, zuletzt plasmashell abschalten: Bricht der Lauf dazwischen ab, starten beide Oberflächen –
    # umgekehrt startete keine, und der Bildschirm bliebe nach der nächsten Anmeldung schwarz.
    # Der Drop-in vor enable und start, damit schon der erste Start ihn hat (daemon-reload in dropin_anlegen)
    dropin_anlegen
    abbruch ein-nach-dropin
    if ! sc enable alpe.service >/dev/null 2>&1; then
        say "FEHLER: alpe.service liess sich nicht einschalten – plasmashell bleibt, wie es ist. Zurück: alpe kde aus"
        exit 1
    fi
    say "alpe.service eingeschaltet"
    abbruch ein-nach-enable
    # «alpe kde ein» schaltet die Unit von 1.0 ab – nie zwei Shells (bis Umzug-Ende)
    # alpe-namen-ausnahme: umzug-ende – Unit von 1.0 abschalten
    # Auch bei DMS ohne Alpe 1.0 – «aus» und «alpe entfernen» schalten es dann wieder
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
    # Schon für alle Benutzer maskiert (/etc): keine zweite Maske im Home – «aus» lässt sie stehen wie die andere, und der
    # Befehl, den es dann nennt, nähme nur eine von beiden weg
    if dauerhaft_maskiert && ! eigene_maske; then say "plasmashell ist schon abgeschaltet (maskiert für alle Benutzer)"
    elif sc mask plasma-plasmashell.service >/dev/null 2>&1; then say "plasmashell abgeschaltet (maskiert)"
    else
        say "FEHLER: plasmashell liess sich nicht abschalten – nach der nächsten Anmeldung liefen beide Oberflächen. Zurück: alpe kde aus"
        exit 1
    fi
    abbruch ein-nach-mask
    alpe_herrichten
    if [ "${2:-}" = "--jetzt" ]; then
        sc stop plasma-plasmashell.service 2>/dev/null
        # Conflicts= in alpe.service hält eine laufende Shell von 1.0 dabei an
        if ! sc start alpe.service; then
            say "FEHLER: Alpe liess sich nicht starten, plasmashell ist schon angehalten – der Bildschirm bleibt so leer."
            say "Zurück zu Plasma: alpe kde aus --jetzt      Grund: journalctl --user -b -u alpe.service"
            exit 1
        fi
        say "Alpe läuft jetzt."
    else
        say "Wirksam ab der nächsten Anmeldung. Zurück: bash $0 aus"
    fi
    ;;
aus)
    bus_oder_ende
    # alpe-namen-ausnahme: umzug-ende – Unit von 1.0 abschalten; «DMS erkannt»
    # Bei DMS ohne Alpe 1.0 (auch wenn nicht zu bestimmen) den Zustand vor «ein» wiederherstellen –
    # festgestellt, bevor etwas geändert wird
    dms_lassen=0
    dms_zu_10 || dms_lassen=1
    vorher_reste
    v_dms=""
    v_plasma=""
    # Nur, wenn dms.service auch bei «ein» nicht zu Alpe 1.0 gehörte (zu10=nein)
    if [ "$dms_lassen" = 1 ] && [ -f "$VORHER" ] && [ "$(vorher_wert zu10)" = nein ]; then
        v_dms="$(vorher_wert dms.service)"
        v_plasma="$(vorher_wert plasmashell)"
    fi
    aus_fehler=0
    sperre_fehler=0
    # Nahm inzwischen jemand die Maske von vor «ein» weg, startet Plasma wieder: Dann gehört auch seine Sperre zurück,
    # sonst käme es ohne Leiste
    if [ "$v_plasma" = maskiert ] && masked; then
        say "plasmashell bleibt maskiert (war es schon vor «alpe kde ein»)"
    else
        plasma_herrichten || sperre_fehler=1
        # Bleibt plasmashell maskiert, darf Alpe nicht ausgeschaltet werden: sonst gäbe es keine Oberfläche
        im_home=0
        eigene_maske && im_home=1
        if ! sc unmask plasma-plasmashell.service >/dev/null 2>&1 || masked; then
            alpe_herrichten >/dev/null
            say "FEHLER: plasmashell liess sich nicht wieder zulassen – nicht umgeschaltet, Alpe bleibt eingeschaltet. Von Hand:"
            say "   $(unmask_befehl)"
            say "Danach nochmals «alpe kde aus» bzw. «alpe entfernen»."
            # Die Maske von «ein» ist schon weg, die andere steht noch: ohne sie liefen beide Oberflächen, sobald die andere
            # geht (unter /run mit dem Neustart). Erst nach unmask_befehl, der den Ort der anderen liest
            if [ "$im_home" = 1 ]; then sc mask plasma-plasmashell.service >/dev/null 2>&1; fi
            exit 3
        fi
        say "plasmashell wieder zugelassen"
    fi
    abbruch aus-nach-plasma
    if sc disable alpe.service >/dev/null 2>&1; then say "alpe.service ausgeschaltet"
    elif enabled; then
        say "FEHLER: alpe.service liess sich nicht ausschalten – von Hand: systemctl --user disable alpe.service"
        aus_fehler=1
    fi
    # Setzte alpe-startsperre.sh «Nach der Anmeldung sperren» für diesen Start aus und kam die Shell nie dazu, stellt sonst
    # niemand mehr den Wert zurück (ginge danach das Paket, bliebe er für immer aus)
    if [ -e "${XDG_STATE_HOME:-$HOME/.local/state}/alpe/startsperre-ausgesetzt" ]; then
        bash "$WERKZEUGE/../shell/scripts/alpe-startsperre.sh" setzen true
    fi
    abbruch aus-nach-alpe
    # Auch die Unit von 1.0 aus (eine mit 1.0 eingerichtete Sitzung) – sonst liefen ab der nächsten
    # Anmeldung plasmashell und die Shell von 1.0 nebeneinander (bis Umzug-Ende)
    # Gehört die Unit nicht zu Alpe 1.0 (auch bei «alpe kde aus» direkt), wird sie nicht
    # ausgeschaltet; war sie vor «ein» eingeschaltet, schaltet «aus» sie wieder ein
    if [ "$dms_lassen" = 1 ]; then
        if [ "$v_dms" = an ]; then
            if sc is-enabled --quiet dms.service 2>/dev/null; then
                say "dms.service ist eingeschaltet"
            elif sc enable dms.service >/dev/null 2>&1; then
                # Festgehalten ist nur ja oder nein – «enable» legt die Verweise nach [Install] der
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
        # Bleibt plasmashell maskiert und ist dms.service nicht eingeschaltet, könnte jetzt nichts
        # starten – Alpe läuft dann bis zum Abmelden weiter
        if [ "$dms_lassen" = 1 ] && masked && sc is-enabled --quiet dms.service 2>/dev/null; then zu_plasma dms
        elif masked; then
            say "plasmashell bleibt maskiert und dms.service ist nicht eingeschaltet – jetzt startet keine andere Oberfläche;"
            say "Alpe läuft bis zum Abmelden weiter. Wirksam ab der nächsten Anmeldung."
            say "Damit Plasma dann eine Oberfläche hat, vorher: $(unmask_befehl)"
            rest_nennen "$aus_fehler"
        else zu_plasma; fi
    else
        say "Wirksam ab der nächsten Anmeldung."
        if masked && ! sc is-enabled --quiet dms.service 2>/dev/null; then
            say "ACHTUNG: plasmashell ist maskiert und keine andere Oberfläche eingeschaltet – der Bildschirm bliebe dann leer."
            say "Vor dem Abmelden: $(unmask_befehl)"
            rest_nennen "$aus_fehler"
        fi
    fi
    [ "$aus_fehler" = 0 ] && [ "$sperre_fehler" = 0 ] || exit 1
    ;;
plasma-jetzt)
    # War plasmashell schon vor «ein» maskiert und stellt DMS die Oberfläche (eingeschaltet, nicht
    # Alpe 1.0), startet statt Plasma DMS
    if masked && ! dms_zu_10 && sc is-enabled --quiet dms.service 2>/dev/null; then zu_plasma dms; exit $?; fi
    # alpe-namen-ausnahme: umzug-ende
    # Bei maskiertem plasmashell gäbe es danach keine Oberfläche – Alpe nicht anhalten (war
    # plasmashell schon vor «ein» maskiert, hat «aus» es so gelassen)
    masked && { say "plasmashell ist maskiert und keine andere Oberfläche eingeschaltet – nichts umgeschaltet, Alpe läuft bis"
                say "zum Abmelden weiter. War plasmashell schon vor «alpe kde ein» maskiert, gilt das so; sonst zuerst: bash $0 aus"
                exit 1; }
    zu_plasma ;;
*)
    # der ganze Kopf bis zur ersten Zeile ohne «#», unabhängig von seiner Länge
    sed -n '2,/^[^#]/{/^#/p}' "$0" | sed 's/^# \{0,1\}//'; exit 2 ;;
esac
