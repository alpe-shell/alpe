#!/usr/bin/env bash
# Prüfung vor «pacman -R alpe-shell» (alpe-shell-entfernen.hook): Rückgabewert 1, solange Alpe für einen Benutzer die
# Oberfläche von KDE ersetzt. Liest nur, ändert nichts – zurückstellen kann es nur der Benutzer in seiner Sitzung.
set -uo pipefail

# ALPE_PASSWD und ALPE_SYSTEMD_USER: Benutzerliste und Ordner für die Tests
benutzer() { if [ -n "${ALPE_PASSWD:-}" ]; then cat "$ALPE_PASSWD"; else getent passwd; fi; }
systemweit="${ALPE_SYSTEMD_USER:-/etc/systemd/user}"
maskiert() { [ "$(readlink "$1/plasma-plasmashell.service" 2>/dev/null)" = /dev/null ]; }

betroffen=()
while IFS=: read -r name _ _ _ _ heim _; do
    k="$heim/.config"
    [ -n "$heim" ] && [ -d "$k" ] || continue
    # plasmashell maskiert (im Home oder für alle Benutzer) und alpe.service eingeschaltet («alpe kde ein»)
    if { maskiert "$k/systemd/user" || maskiert "$systemweit"; } \
        && [ -L "$k/systemd/user/graphical-session.target.wants/alpe.service" ]; then
        betroffen+=("$name")
    # Sperrpaket von Alpe eingetragen: ohne das Paket startet plasmashell nicht – ausser mit einer Kopie im Home (so bei
    # Alpe 1.0, das ohne dieses Paket läuft)
    elif [ ! -d "$heim/.local/share/plasma/shells/org.alpe.desktop" ] && [ -f "$k/plasmashellrc" ] && grep -qs '^ShellPackage=org\.alpe\.desktop$' "$k/plasmashellrc"; then
        betroffen+=("$name")
    fi
done < <(benutzer)

[ "${#betroffen[@]}" -gt 0 ] || exit 0
printf '%s\n' "Alpe stellt noch die Oberfläche von: ${betroffen[*]}" \
    "Ohne Alpe bliebe der Bildschirm nach der nächsten Anmeldung leer. Darum zuerst als dieser Benutzer, in seiner Sitzung:" \
    "   alpe entfernen          (alles zurück wie vor Alpe)" \
    "   alpe kde aus --jetzt    (nur zurück zu Plasma, die Einstellungen bleiben)" \
    "Danach das Paket nochmals entfernen. Es wurde nichts entfernt." >&2
exit 1
