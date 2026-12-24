# Bekannte Grenzen von alpe 1.1.0-rc.3

[Übersicht](../README.md) · [Installation](installation.md) · [English](#english)

## Stand der Prüfung

- Der Schwerpunkt liegt auf CachyOS und Arch Linux, x86_64, KDE Plasma und Wayland.
- **rc.3 ist nur in einer virtuellen Maschine geprüft:** Neuinstallation, Update von rc.1 und rc.2, Anmelden, Sperren (auch mit einem zweiten virtuellen Bildschirm) und Entfernen.
- Auf echter Hardware liefen bisher nur rc.1 und rc.2, auf einem einzigen PC. Eine erste persönliche Erprobung von rc.1 mit CachyOS, KDE Plasma, Wayland und zwei Bildschirmen war erfolgreich. WLAN, Bluetooth, Ton sowie Sperren und Entsperren haben dabei funktioniert. Für rc.3 ist das nicht wiederholt.
- Akku, Ruhezustand auf echter Hardware, Bildschirmleser und Energieverbrauch sind nicht geprüft.
- Nur nachgestellt geprüft sind die VPN-Anmeldung über den Browser, die Rückkehr von ESPN nach einer Ablehnung und die Anmeldung über SDDM. In der virtuellen Maschine lief der Plasma Login Manager.
- Fedora, aarch64 und Hyprland sind für rc.3 nicht freigegeben, auch wenn der Quellcode Teile dafür enthält.

## Entfernen und zurückkehren

- Nach `alpe entfernen` bleiben einige Farbdateien für GTK, KDE und Kitty und eine Datei mit Namen für Audiogeräte liegen. Plasma läuft normal.
- Nach `alpe kde aus` bleiben die Tastenkürzel von alpe in KDE belegt, etwa `Meta+Leertaste`, `Meta+N` und `Meta+Q`. `alpe kuerzel zurueck --abmelden` gibt alle frei, solange alpe installiert ist.
- Entfernst du das Paket ohne `alpe entfernen`, kann in seltenen Fällen die Sperre nach der Anmeldung ausgeschaltet bleiben. Halte dich an die [Reihenfolge](installation.md#entfernen).
- Willst du von rc.2 oder rc.3 zurück auf rc.1, führe vorher `alpe kde aus` aus. Sonst lässt rc.1 später eine Datei der neueren Fassung liegen. Schaden richtet sie nicht an.
- Der Umstieg von alpe 1.0 ist experimentell. Mach ihn nur nach einer vollständigen Sicherung.

## Sport, Wetter und Cover

- **National League:** Der Verband hat den öffentlichen Zugang zu seinen Daten geschlossen. Spiele, Tabelle und Statistiken fehlen.
- **ESPN:** Die Schnittstelle ist nicht dokumentiert. Sie kann sich ändern oder ausfallen, und je nach Netz lehnt ESPN die Verbindung ab. Dann fehlen neue Resultate und Teamlogos, und alpe zeigt einen Hinweis. Nach einer Ablehnung kann ein Tor bis zu fünf Minuten später erscheinen. Lehnt ESPN länger ab, wartet alpe bis zu einer Stunde.
- Das Radar braucht zusätzlich `python-h5py`.
- Cover lädt alpe von der Adresse, die der Player nennt. Einen Schalter dafür gibt es noch nicht. Mehr dazu: [Datenschutz](../PRIVACY.md#cover).

## Plugins

- Plugins für alpe 1.0 oder die Dux Modular Shell laden meist erst nach einer Anpassung: [Plugins anpassen](plugins-anpassen.md).

## Bedienung

- In der englischen Oberfläche stehen noch deutsche Texte: in den Plugins Sport und Radar, auf mehreren Einstellungsseiten (etwa Sperrbildschirm, Gerät und Tastenkürzel), im Passwortfeld der Sperre, bei einigen Themennamen und Wetterangaben. Auch Befehle und Ausgaben von `alpe` sind deutsch.
- Bei 200 % Schrift fehlen im Kontrollzentrum und Systemmonitor einzelne Angaben.
- Nach einer automatischen Anmeldung sperrt das Design den Bildschirm einmal. Nach einer Anmeldung mit Passwort entfällt das, wenn sie über SDDM oder den Plasma Login Manager läuft. Abschalten: «Nach der Anmeldung sperren». Nach `alpe kde aus` sperrt Plasma auch nach einer Anmeldung mit Passwort. Willst du das nicht, schalte es vorher in alpe aus, oder danach mit `kwriteconfig6 --file kscreenlockerrc --group Daemon --key LockOnStart false`.
- **Sperre mit zwei Bildschirmen:** Warte nach dem Sperren eine Sekunde, bevor du tippst. Sonst gehen Zeichen verloren, und das Passwort wird zuerst abgelehnt.
- Manche AVI-Videos als Hintergrund füllen das Journal. Nimm MP4, MKV oder WebM.
- Bildschirme ordnest du in den Systemeinstellungen von Plasma an.

Etwas gefunden, das hier fehlt? Eröffne ein [Issue](https://github.com/alpe-shell/alpe/issues).

---

## English

[Overview](../README.en.md) · [Installation](installation.en.md)

### State of testing

- The focus is on CachyOS and Arch Linux, x86_64, KDE Plasma and Wayland.
- **rc.3 has been tested in a virtual machine only:** new installation, update from rc.1 and rc.2, logging in, locking (also with a second virtual display) and removal.
- So far, only rc.1 and rc.2 have run on physical hardware, on a single PC. A first personal trial of rc.1 with CachyOS, KDE Plasma, Wayland and two displays was successful. Wi-Fi, Bluetooth, sound, and locking and unlocking worked in that trial. This has not been repeated for rc.3.
- Batteries, suspend on physical hardware, screen readers and power use have not been tested.
- VPN login through the browser, recovery after a refusal by ESPN and login through SDDM have been tested only in simulation. The virtual machine used Plasma Login Manager.
- Fedora, aarch64 and Hyprland are not cleared for rc.3, even though the source code contains parts for them.

### Removing alpe and going back

- After `alpe entfernen`, some colour files for GTK, KDE and Kitty and a file with names for audio devices remain. Plasma runs normally.
- After `alpe kde aus`, alpe’s keyboard shortcuts stay assigned in KDE, such as `Meta+Space`, `Meta+N` and `Meta+Q`. `alpe kuerzel zurueck --abmelden` releases all of them, as long as alpe is installed.
- If you remove the package without running `alpe entfernen`, locking after login can, in rare cases, stay switched off. Keep to the [order given](installation.en.md#removing-alpe).
- To go back from rc.2 or rc.3 to rc.1, run `alpe kde aus` first. Otherwise rc.1 later leaves a file from the newer version behind. It does no harm.
- Moving from alpe 1.0 is experimental. Do it only after a full backup.

### Sport, weather and cover art

- **National League:** The federation has closed public access to its data. Games, standings and statistics are missing.
- **ESPN:** The interface is undocumented. It can change or fail, and on some networks ESPN refuses the connection. New results and team logos are then missing, and alpe shows a note. After a refusal, a goal can appear up to five minutes late. If ESPN keeps refusing, alpe waits up to an hour.
- The radar also needs `python-h5py`.
- Cover art is loaded from the address your player supplies. There is no switch for this yet. See [Privacy](../PRIVACY.en.md#cover-art).

### Plugins

- Most plugins written for alpe 1.0 or Dux Modular Shell need changes before they load: [Adapting plugins](plugins-anpassen.md) (in German).

### Everyday use

- Some German text remains in the English interface: in the sport and radar plugins, on several settings pages (such as lock screen, device and shortcuts), the lock screen’s password field, some theme names and a few weather labels. The `alpe` command and its output are also in German.
- At 200% text size, some details are missing from the control centre and system monitor.
- After an automatic login, the design locks the screen once. After a login with a password it does not, provided the login goes through SDDM or Plasma Login Manager. You can turn this off in the lock screen settings: «Nach der Anmeldung sperren» (lock after login). After `alpe kde aus`, Plasma also locks after a login with a password. If you do not want that, switch it off in alpe beforehand, or afterwards with `kwriteconfig6 --file kscreenlockerrc --group Daemon --key LockOnStart false`.
- **Lock screen with two displays:** Wait a second after locking before you type. Otherwise characters are lost and the password is rejected at first.
- Some AVI videos used as wallpaper flood the journal. Use MP4, MKV or WebM.
- Displays are arranged in Plasma’s System Settings.

Found something that is not listed? Open an [issue](https://github.com/alpe-shell/alpe/issues).
