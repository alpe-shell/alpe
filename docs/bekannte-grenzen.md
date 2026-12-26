# Bekannte Grenzen von alpe 1.1.0-rc.4

[Übersicht](../README.md) · [Installation](installation.md) · [Fehlerdiagnose](diagnose.md) · [English](#english)

## Stand der Prüfung

Die [Übersicht der Systeme und Geräte](geraete.md) trennt die Ergebnisse auf echter Hardware von den Prüfungen in der virtuellen Maschine. Für rc.4 liegt die Prüfung in der virtuellen Maschine vor. Die Erprobung auf beiden Geräten stammt von rc.3.

- **PC mit CachyOS, KDE Plasma und NVIDIA** · rc.3 lief im Alltag. Die Prüfung mit zwei echten Bildschirmen stammt von rc.1. Mit rc.3 wurde diese Kombination nur mit virtuellen Bildschirmen geprüft.
- **[MacBook Air M2](geraete.md#macbook-air-m2-experimentell)** · Mit rc.3 funktionierten Umzug, Anmeldung, Sperre und Standby mit lokalen Anpassungen. Nach dem Systemupdate sind die Anmeldung und die Sperre beim Start erneut bestätigt. Die vollständige Prüfung von Sperre und Standby steht danach noch aus.
- **Offen** sind Standby auf dem PC, externe Bildschirme am MacBook, Akkulaufzeit, Energieverbrauch und Bildschirmleser.
- Nur nachgestellt geprüft sind die VPN-Anmeldung über den Browser, das Ein- und Ausschalten von ESPN, die Rückkehr von ESPN nach einer Ablehnung und die Anmeldung über SDDM. In der virtuellen Maschine lief der Plasma Login Manager.
- Fedora, ARM64 (aarch64) und Hyprland sind für rc.4 nicht freigegeben.

## Entfernen und zurückkehren

- Nach `alpe entfernen` bleiben einige Farbdateien für GTK, KDE und Kitty und eine Datei mit Namen für Audiogeräte liegen. Plasma läuft normal.
- Nach `alpe kde aus` bleiben die Tastenkürzel von alpe in KDE belegt, etwa `Meta+Leertaste`, `Meta+N` und `Meta+Q`. `alpe kuerzel zurueck --abmelden` gibt alle frei, solange alpe installiert ist.
- Entfernst du das Paket ohne `alpe entfernen`, kann in seltenen Fällen die Sperre nach der Anmeldung ausgeschaltet bleiben. Halte dich an die [Reihenfolge](installation.md#entfernen).
- Willst du zurück auf rc.1, führe vorher `alpe kde aus` aus. Sonst lässt rc.1 später eine Datei der neueren Fassung liegen. Schaden richtet sie nicht an.
- Der Umstieg von alpe 1.0 ist experimentell. Mach ihn nur nach einer vollständigen Sicherung.

## Sport, Wetter und Cover

- **National League:** Der Verband hat den öffentlichen Zugang zu seinen Daten geschlossen. Spiele, Tabelle und Statistiken fehlen.
- **Fussball und NBA:** Ab Werk aus, auch nach dem Aktualisieren von einem Release Candidate. Der Sport-Tab zeigt dann nur Länderspiele im Eishockey, mit Kürzeln statt Flaggen. Einschalten: «Einstellungen → Sport» → «Fussball und NBA von ESPN». Ligen und Favoriten von früher sind danach wieder da.
- **ESPN eingeschaltet:** Die Bedingungen von ESPN untersagen Abfragen durch Programme. Die Schnittstelle ist nicht dokumentiert. Sie kann sich ändern oder ausfallen, und je nach Netz lehnt ESPN die Verbindung ab. Dann fehlen neue Resultate und Teamlogos, und alpe zeigt einen Hinweis. Nach einer Ablehnung kann ein Tor bis zu fünf Minuten später erscheinen. Lehnt ESPN länger ab, wartet alpe bis zu einer Stunde.
- Das Radar braucht zusätzlich `python-h5py`.
- Cover lädt alpe von der Adresse, die der Player nennt. Einen Schalter dafür gibt es noch nicht. Mehr dazu: [Datenschutz](../PRIVACY.md#cover).

## Plugins

- Plugins für alpe 1.0 oder die Dux Modular Shell laden meist erst nach einer Anpassung: [Plugins anpassen](plugins-anpassen.md).

## Bedienung

- In der englischen Oberfläche stehen noch deutsche Texte: in den Plugins Sport und Radar, auf mehreren Einstellungsseiten (etwa Sperrbildschirm, Gerät und Tastenkürzel), im Passwortfeld der Sperre, bei einigen Themennamen und Wetterangaben. Auch Befehle und Ausgaben von `alpe` sind deutsch.
- Bei 200 % Schrift fehlen im Kontrollzentrum und Systemmonitor einzelne Angaben.
- Nach einer automatischen Anmeldung sperrt das Design den Bildschirm einmal. Nach einer Anmeldung mit Passwort entfällt das, wenn sie über SDDM oder den Plasma Login Manager läuft. Nach `alpe kde aus` kann Plasma auch nach einer Anmeldung mit Passwort sperren. Prüfe die [Einstellungen für Anmeldung und Standby](diagnose.md#anmeldung-und-standby) und nach dem Wechsel die Bildschirmsperre in den Systemeinstellungen.
- **Sperre mit zwei Bildschirmen:** Warte nach dem Sperren eine Sekunde, bevor du tippst. Sonst gehen Zeichen verloren, und das Passwort wird zuerst abgelehnt.
- **Firmen- und Hochschul-WLAN:** Hast du ein solches Netz mit rc.1 bis rc.3 über alpe eingerichtet, prüft sein Profil den Server nicht. Lösche es einmal («Netzwerk vergessen») und richte es neu ein. In den Systemeinstellungen von Plasma eingerichtete Netze sind nicht betroffen. Anmeldungen mit einem eigenen Zertifikat (TLS) und versteckte Firmennetze richtest du in den Systemeinstellungen ein.
- Manche AVI-Videos als Hintergrund füllen das Journal. Versuche [MP4, MKV oder WebM](diagnose.md#video-und-standbild).
- Stürzt die Oberfläche mehrmals dicht hintereinander ab, startet sie nicht mehr von selbst, und auch Plasma erscheint nicht. `alpe restart`, etwa auf einer Textkonsole, holt sie zurück.
- Startet PipeWire erst nach alpe, fehlen die Tonregler. `alpe restart` hilft.
- Bildschirme ordnest du in den Systemeinstellungen von Plasma an.

Etwas gefunden, das hier fehlt? [Fehler melden](../CONTRIBUTING.md#deutsch) · [Sicherheitsprobleme vertraulich melden](../SECURITY.md#deutsch)

---

## English

[Overview](../README.en.md) · [Installation](installation.en.md) · [Troubleshooting](diagnose.en.md)

### State of testing

The [systems and devices overview](geraete.md#english) separates physical hardware trials from virtual machine tests. Testing of rc.4 used a virtual machine. Both physical devices were tried with rc.3.

- **PC with CachyOS, KDE Plasma and NVIDIA graphics** · rc.3 was used day to day. The trial with two physical displays was on rc.1. The two-display test with rc.3 used virtual displays only.
- **[MacBook Air M2](geraete.md#macbook-air-m2-experimental)** · On rc.3, migration, login, locking and suspend worked on a locally customised system. Login and locking at startup worked again after the system update. The full lock and suspend checks were not repeated afterwards.
- **Still untested** are suspend on the PC, external displays on the MacBook, battery life, power consumption and screen readers.
- VPN login through the browser, turning ESPN on and off, recovery after a refusal by ESPN and login through SDDM have been tested only in simulation. The virtual machine used Plasma Login Manager.
- Fedora, ARM64 (aarch64) and Hyprland are unsupported in rc.4.

### Removing alpe and going back

- After `alpe entfernen`, some colour files for GTK, KDE and Kitty and a file with names for audio devices remain. Plasma runs normally.
- After `alpe kde aus`, alpe’s keyboard shortcuts stay assigned in KDE, such as `Meta+Space`, `Meta+N` and `Meta+Q`. `alpe kuerzel zurueck --abmelden` releases all of them, as long as alpe is installed.
- If you remove the package without running `alpe entfernen`, locking after login can, in rare cases, stay switched off. Keep to the [order given](installation.en.md#removing-alpe).
- To go back to rc.1, run `alpe kde aus` first. Otherwise rc.1 later leaves a file from the newer version behind. It does no harm.
- Moving from alpe 1.0 is experimental. Do it only after a full backup.

### Sport, weather and cover art

- **National League:** The federation has closed public access to its data. Games, standings and statistics are missing.
- **Football and NBA:** Off by default, also after updating from a release candidate. The sport tab then shows only national-team ice hockey, with abbreviations instead of flags. To turn them on: Settings → Sport → «Fussball und NBA von ESPN» (football and NBA from ESPN). Leagues and favourites chosen earlier are then back.
- **With ESPN turned on:** ESPN’s terms prohibit requests by automated programs. The interface is undocumented. It can change or fail, and on some networks ESPN refuses the connection. New results and team logos are then missing, and alpe shows a note. After a refusal, a goal can appear up to five minutes late. If ESPN keeps refusing, alpe waits up to an hour.
- The radar also needs `python-h5py`.
- Cover art is loaded from the address your player supplies. There is no switch for this yet. See [Privacy](../PRIVACY.en.md#cover-art).

### Plugins

- Most plugins written for alpe 1.0 or Dux Modular Shell need changes before they load: [Adapting plugins](plugins-anpassen.md) (in German).

### Everyday use

- Some German text remains in the English interface: in the sport and radar plugins, on several settings pages (such as lock screen, device and shortcuts), the lock screen’s password field, some theme names and a few weather labels. The `alpe` command and its output are also in German.
- At 200% text size, some details are missing from the control centre and system monitor.
- After an automatic login, the design locks the screen once. After a login with a password it does not, provided the login goes through SDDM or Plasma Login Manager. After `alpe kde aus`, Plasma can lock even after a password login. Check the [login and suspend settings](diagnose.en.md#login-and-suspend) and review the screen lock in System Settings after switching back.
- **Lock screen with two displays:** Wait a second after locking before you type. Otherwise characters are lost and the password is rejected at first.
- **Company and university Wi-Fi:** If you set up such a network through alpe with rc.1 through rc.3, its profile does not check the server. Forget the network once and set it up again. Networks set up in Plasma’s System Settings are not affected. Set up logins with a personal certificate (TLS) and hidden company networks in System Settings.
- Some AVI videos used as wallpaper flood the journal. Try [MP4, MKV or WebM](diagnose.en.md#video-and-still-images).
- If the interface crashes several times in quick succession, it no longer restarts by itself, and Plasma does not appear either. `alpe restart`, for example on a text console, brings it back.
- If PipeWire starts after alpe, the volume controls are missing. `alpe restart` helps.
- Displays are arranged in Plasma’s System Settings.

Found something missing? [Report a bug](../CONTRIBUTING.md#english) · [Report security issues privately](../SECURITY.md#english)
