# Bekannte Grenzen von alpe 1.1.0-rc.1

[Übersicht](../README.md) · [Installation](installation.md) · [English](#english)

## Stand der Prüfung

- Der Schwerpunkt liegt auf CachyOS und Arch Linux, x86_64, KDE Plasma und Wayland.
- Die Neuinstallation ist in einer virtuellen Maschine geprüft. Eine erste persönliche Erprobung auf echter Hardware mit CachyOS, KDE Plasma, Wayland und zwei Bildschirmen war erfolgreich. Die Erprobung im Alltag läuft.
- Fedora, aarch64 und Hyprland sind für rc.1 nicht freigegeben, auch wenn der Quellcode Teile dafür enthält.
- WLAN, Bluetooth, Ton sowie Sperren und Entsperren haben in dieser Erprobung auf einem Gerät funktioniert. Akku, Ruhezustand, Bildschirmleser und Energieverbrauch sind nicht geprüft.

## Entfernen und zurückkehren

- **`alpe entfernen` auf einer Textkonsole oder über SSH lässt Plasma ausgeschaltet.** Der Befehl erkennt die Plasma-Sitzung dort nicht, die Schlussmeldung sagt trotzdem, alles sei wie vorher. Nach der nächsten Anmeldung bleibt der Bildschirm leer. Abhilfe, solange das Paket installiert ist: `alpe kde aus --jetzt`. Ist es schon entfernt, hilft der [Weg von Hand](installation.md#wenn-etwas-schiefgeht).
- Der Umstieg von alpe 1.0 ist experimentell. Mach ihn nur nach einer vollständigen Sicherung.
- Einige Farb- und Kürzeldateien bleiben nach dem Entfernen liegen.

## Sport, Wetter und Cover

- **National League:** Der Verband hat den öffentlichen Zugang zu seinen Daten geschlossen. Spiele, Tabelle und Statistiken fehlen.
- **ESPN:** Die Schnittstelle ist nicht dokumentiert und kann ausfallen. Je nach Netz ist sie gesperrt, dann fehlen Resultate und Teamlogos.
- Das Radar braucht zusätzlich `python-h5py`.
- Cover lädt alpe von der Adresse, die der Player nennt. Einen Schalter dafür gibt es noch nicht. Mehr dazu: [Datenschutz](../PRIVACY.md#cover).

## Plugins

- Plugins für alpe 1.0 oder die Dux Modular Shell laden meist erst nach einer Anpassung: [Plugins anpassen](plugins-anpassen.md).

## Bedienung

- In der englischen Oberfläche stehen noch deutsche Texte: in den Plugins Sport und Radar, im Passwortfeld der Sperre, bei einigen Themennamen und Wetterangaben. Auch Befehle und Ausgaben von `alpe` sind deutsch.
- In der deutschen Oberfläche zeigen Mitteilungen ihr Alter auf Englisch.
- Bei 200 % Schrift überlappen im Starter lange Titel, und im Kontrollzentrum und Systemmonitor fehlen einzelne Angaben.
- Das Design sperrt den Bildschirm nach jeder Anmeldung einmal. Abschalten: «Nach der Anmeldung sperren».
- Bildschirme ordnest du in den Systemeinstellungen von Plasma an.

Etwas gefunden, das hier fehlt? Eröffne ein [Issue](https://github.com/alpe-shell/alpe/issues).

---

## English

[Overview](../README.en.md) · [Installation](installation.en.md)

### State of testing

- The focus is on CachyOS and Arch Linux, x86_64, KDE Plasma and Wayland.
- A new installation has been tested in a virtual machine. A first personal trial on physical hardware, with CachyOS, KDE Plasma, Wayland and two displays, was successful. Everyday testing is under way.
- Fedora, aarch64 and Hyprland are not cleared for rc.1, even though the source code contains parts for them.
- Wi-Fi, Bluetooth, sound, and locking and unlocking worked in that trial on one device. Batteries, suspend, screen readers and power use have not been tested.

### Removing alpe and going back

- **`alpe entfernen` on a text console or over SSH leaves Plasma switched off.** The command does not recognise the Plasma session there, yet its final message says everything is as before. The screen stays empty after the next login. To fix it while the package is still installed, run `alpe kde aus --jetzt`. If the package is already gone, use the [manual steps](installation.en.md#if-something-goes-wrong).
- Moving from alpe 1.0 is experimental. Do it only after a full backup.
- Some colour and shortcut files remain after removal.

### Sport, weather and cover art

- **National League:** The federation has closed public access to its data. Games, standings and statistics are missing.
- **ESPN:** The interface is undocumented and can fail. Some networks block it; results and team logos are then missing.
- The radar also needs `python-h5py`.
- Cover art is loaded from the address your player supplies. There is no switch for this yet. See [Privacy](../PRIVACY.en.md#cover-art).

### Plugins

- Most plugins written for alpe 1.0 or Dux Modular Shell need changes before they load: [Adapting plugins](plugins-anpassen.md) (in German).

### Everyday use

- Some German text remains in the English interface: in the sport and radar plugins, the lock screen’s password field, some theme names and a few weather labels. The `alpe` command and its output are also in German.
- At 200% text size, long titles overlap in the launcher, and some details are missing from the control centre and system monitor.
- The design locks the screen once after every login. You can turn this off in the lock screen settings.
- Displays are arranged in Plasma’s System Settings.

Found something that is not listed? Open an [issue](https://github.com/alpe-shell/alpe/issues).
