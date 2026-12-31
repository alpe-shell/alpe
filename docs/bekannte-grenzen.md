# Bekannte Grenzen von alpe 1.1.0

## Deutsch

[Übersicht](../README.md) · [Installation](installation.md) · [Fehlerdiagnose](diagnose.md) · [English](#english)

### Stand der Prüfung

Die [Übersicht der Systeme und Geräte](geraete.md) trennt die Ergebnisse auf echter Hardware von den Prüfungen in der virtuellen Maschine. Geprüft wurde 1.1.0 in einer virtuellen Maschine mit CachyOS und KDE Plasma. Die Angaben zu den beiden physischen Geräten beziehen sich auf frühere Fassungen.

- **PC mit CachyOS, KDE Plasma und NVIDIA** · rc.3 lief im Alltag. Die Prüfung mit zwei echten Bildschirmen stammt von rc.1. Mit rc.3 wurde diese Kombination nur mit virtuellen Bildschirmen geprüft.
- **[MacBook Air M2](geraete.md#macbook-air-m2-experimentell)** · Mit rc.3 funktionierten Anmeldung, Sperre und Standby mit lokalen Anpassungen. Nach dem Systemupdate sind die Anmeldung und die Sperre beim Start erneut bestätigt. Die vollständige Prüfung von Sperre und Standby steht danach noch aus.
- **Bei rc.3 offen** blieben Standby auf dem PC, externe Bildschirme am MacBook, Akkulaufzeit, Energieverbrauch und Bildschirmleser.
- Nur in Tests mit nachgestellten Bedingungen geprüft sind die VPN-Anmeldung über den Browser, das Ein- und Ausschalten von ESPN, die Rückkehr von ESPN nach einer Ablehnung und die Anmeldung über SDDM. In der virtuellen Maschine lief der Plasma Login Manager.
- Fedora, ARM64 (aarch64) und Hyprland sind für 1.1.0 nicht freigegeben.

### Entfernen und zurückkehren

- Nach `alpe entfernen` bleiben einige Farbdateien für GTK, KDE und Kitty und eine Datei mit Namen für Audiogeräte liegen. Plasma läuft normal.
- Nach `alpe kde aus` bleiben die Tastenkürzel von alpe in KDE belegt, etwa `Meta+Leertaste`, `Meta+N` und `Meta+Q`. `alpe kuerzel zurueck --abmelden` gibt alle frei, solange alpe installiert ist.
- Entfernst du das Paket ohne `alpe entfernen`, kann in seltenen Fällen die Sperre nach der Anmeldung ausgeschaltet bleiben. Halte dich an die [Reihenfolge](installation.md#entfernen).
- Willst du zurück auf rc.1, führe vorher `alpe kde aus` aus. Sonst lässt rc.1 später eine Datei der neueren Fassung liegen. Schaden richtet sie nicht an.
- [Zurück zu rc.4](rc4.md) bringt die Risiken bei Protokollen, Druckaufträgen, in der Dateiauswahl und beim Entfernen von Plugins zurück. Auch die übrigen Korrekturen von 1.1.0 fehlen dort. Für die normale [Rückkehr zu Plasma](installation.md#zurück-zu-plasma) genügt ein Wechsel der Oberfläche.

### Verlauf löschen

- Ausdrückliches Löschen schreibt die verbliebenen Einträge einmal pro Auftrag in eine neue Datei. Bei vielen grossen Bildern kann das mehrere Sekunden dauern. Die Suche wartet, und für die neue Datei ist vorübergehend zusätzlicher Speicherplatz nötig.
- Kürzt alpe den Verlauf beim Kopieren automatisch, können alte Inhalte in freien Bereichen der Datei bis zum nächsten Leeren oder ausdrücklichen Löschen lesbar bleiben. Das gilt auch beim Ersetzen doppelter Einträge.
- alpe bewahrt Bildkopien auf, die ein verbliebener Eintrag oder die aktuelle Zwischenablage noch braucht. Sobald du etwas anderes kopierst, kann alpe die freigewordene Kopie entfernen. Ist die Aufzeichnung aus, prüft alpe die Zwischenablage beim Leeren und beim nächsten Start.
- Ältere Bildkopien sind nicht markiert. alpe prüft im eigenen Ordner den Namen aus 19 Ziffern mit `.png` und den PNG-Kopf. Die Schreibzeit und, falls verfügbar, die Erstellungszeit müssen zwischen vier Millisekunden vor und zwei Sekunden nach dem Zeitpunkt im Namen liegen. Ein in dieser Zeit ersetztes Bild oder eine Datei mit künstlich gesetzten Zeiten kann wie die alte Kopie aussehen. Bewahre dort keine eigenen Bilder auf. Bei unklarer Zuordnung bleibt die Datei liegen und alpe meldet den Ordner.
- Starte alpe nach jedem Paketwechsel mit `alpe restart` neu und lass nie zwei Fassungen gleichzeitig laufen. Wartet beim Löschen bereits ein älterer Dienst auf die Datei und bricht der laufende Dienst während des Austauschs ab, kann der ältere Dienst noch in die abgelöste Datei schreiben. Dann fehlen selbst bestätigte neue Einträge nach dem Neustart. Dasselbe kann passieren, wenn ein wartender älterer Dienst länger angehalten wird.

### Sport, Wetter und Cover

- **National League:** Der Verband hat den öffentlichen Zugang zu seinen Daten geschlossen. Spiele, Tabelle und Statistiken fehlen.
- **Fussball und NBA** sind ab Werk aus, auch beim Wechsel von rc.1 bis rc.3. Eine in rc.4 gespeicherte Wahl bleibt erhalten. Ohne ESPN zeigt der Sport-Tab nur Länderspiele im Eishockey, mit Kürzeln statt Flaggen. Einschalten: «Einstellungen → Sport» → «Fussball und NBA von ESPN». Ligen und Favoriten von früher sind danach wieder da.
- **ESPN eingeschaltet:** Die Bedingungen von ESPN untersagen Abfragen durch Programme. Die Schnittstelle ist nicht dokumentiert. Sie kann sich ändern oder ausfallen, und je nach Netz lehnt ESPN die Verbindung ab. Dann fehlen neue Resultate und Teamlogos, und alpe zeigt einen Hinweis. Nach einer Ablehnung kann ein Tor bis zu fünf Minuten später erscheinen. Lehnt ESPN länger ab, wartet alpe bis zu einer Stunde.
- Das Radar braucht zusätzlich `python-h5py`.
- Cover lädt alpe von der Adresse, die der Player nennt. Einen Schalter dafür gibt es noch nicht. Mehr dazu: [Datenschutz](../PRIVACY.md#cover).

### Plugins

- Erweiterungen aus der Dux Modular Shell brauchen meist [Anpassungen für alpe](plugins-anpassen.md). Prüfe fremden Code, bevor du ihn aktivierst.
- Entfernst du das letzte Plugin einer Sammlung, bleibt die Sammlung auf der Festplatte. Die Oberfläche weist dich darauf nicht hin. Ist die Auswahl unklar, bricht alpe ab. Haben etwa `eins` und die Sicherung `eins.bak` im Plugin-Ordner dieselbe Kennung, behält alpe beide.

### Sicherheit und Privatsphäre

- **Firmen- und Hochschul-WLAN:** Lässt sich nur ein neues Passwort nicht speichern, verbindet alpe mit den bisherigen Zugangsdaten. Die Prüfung des Anmeldeservers bleibt dabei bestehen. Vergiss das Netz in diesem Fall und richte es neu ein.
- **VPN:** Programme und Plugins in deinem Konto können gespeicherte Profile auch direkt bei NetworkManager abfragen. Verwende nur Plugins, denen du vertraust.

### Drucker

- **Abgebrochene Passwortabfrage.** Brichst du beim Anlegen oder Löschen eines Druckers die Passwortabfrage ab, kann alpe die Änderung trotzdem ausführen, wenn dein Konto Drucker verwalten darf. Kontrolliere danach die Druckerliste.
- Geht beim Anlegen oder Löschen die Antwort des Rechtehelfers verloren, kann alpe die Änderung ein zweites Mal versuchen. Dabei kann ein Fehler erscheinen, obwohl sie schon wirkt. Sieh zuerst in der Druckerliste nach. Druckaufträge sendet alpe dadurch nicht doppelt.
- Ist der Systembus beim ersten Öffnen der Druckerseite noch nicht bereit, können spätere Änderungen dort fehlen. Dasselbe gilt, wenn die Druckerseite länger als einen Tag ununterbrochen offen bleibt oder das Druckersymbol in der Leiste eingeschaltet ist. `alpe restart` hilft.
- Hast du die Rechte in CUPS selbst angepasst, kann alpe Erfolg melden, obwohl ein neuer Drucker angehalten bleibt. Gib ihn dann in der Druckerverwaltung des Systems frei.

### Einstellungen, Updates und Sicherungen

- **Standardprogramme** wählst du vorerst in den Systemeinstellungen von KDE. Änderst du sie in alpe, behält `~/.config/mimeapps.list` unter «Default Applications» pro Dateityp nur das erste Programm. Hinterlegte Ausweichprogramme fallen dort weg, auch bei anderen Dateitypen.
- **Sicherungen:** `alpe-dienst backup create` prüft die neue Sicherung, bevor sie gespeichert wird. Der Befehl bricht ab und nennt den Grund, etwa wenn `settings.json` fehlt, wenn dein Konto in einen Unterordner mit Dateien nicht schreiben darf oder wenn ein Verweis einen absoluten Pfad oder `..` enthält, zum Beispiel zu einem anderswo abgelegten Plugin. Kopiere den Ordner und die verlinkten Dateien dann von Hand. Ältere Sicherungen mit solchen Ordnern oder Verweisen kann alpe weiterhin nicht zurückspielen. Entpacke sie von Hand. Ersetzt du eine bestehende Sicherung, braucht alpe vorübergehend Platz für beide. Hattest du sie für andere freigegeben, musst du das danach neu tun. Auf FAT-Datenträgern bestimmt das System, wer sie lesen kann. Wird der Befehl mittendrin beendet, kann daneben eine Datei zurückbleiben, die mit `.alpe-` beginnt und auf `.tmp` endet. Du kannst sie löschen.
- **Flatpak:** Halte Programme mit `flatpak mask` und der Kennung des Programms zurück, bei Installationen nur für dein Konto mit `flatpak mask --user`. Hältst du sie in alpe zurück, kann alpe sie trotzdem aktualisieren, etwa nach einem Neustart von alpe oder wenn für ein Systempaket mit demselben Namen ebenfalls ein Update bereitsteht.
- **Suche nach Updates:** Scheitert sie, kann weiterhin die alte Liste dastehen. Sieh im Zweifel im Terminal nach.
- **Hell und Dunkel:** Wechselt alpe nach Zeitplan oder Standort, kann es nach einem Start am Tag dunkel erscheinen und so bleiben. Stelle dann «Automatische Steuerung» auf «Manuell», warte einen laufenden Wechsel ab und schalte den «Dunkelmodus» aus. Der Zeitplan pausiert, seine Uhrzeiten bleiben erhalten. Warte auch nach einem Wechsel zu Hell oder Dunkel einen Moment, bevor du «Hintergrundbild» wählst. Sonst kann die neue Wahl verloren gehen.

### Bedienung

- In der englischen Oberfläche stehen noch deutsche Texte: in den Plugins Sport und Radar, auf mehreren Einstellungsseiten (etwa Sperrbildschirm, Gerät und Tastenkürzel), im Passwortfeld der Sperre, bei einigen Themennamen und Wetterangaben. Auch Befehle und Ausgaben von `alpe` sind deutsch.
- Bei 200 % Schrift fehlen im Kontrollzentrum und Systemmonitor einzelne Angaben.
- Nach einer automatischen Anmeldung sperrt das Design den Bildschirm einmal. Nach einer Anmeldung mit Passwort entfällt das, wenn sie über SDDM oder den Plasma Login Manager läuft. Nach `alpe kde aus` kann Plasma auch nach einer Anmeldung mit Passwort sperren. Prüfe die [Einstellungen für Anmeldung und Standby](diagnose.md#anmeldung-und-standby) und nach dem Wechsel die Bildschirmsperre in den Systemeinstellungen.
- **Sperre mit zwei Bildschirmen:** Warte nach dem Sperren eine Sekunde, bevor du tippst. Sonst gehen Zeichen verloren, und das Passwort wird zuerst abgelehnt.
- **Firmen- und Hochschul-WLAN:** Hast du ein solches Netz mit rc.1 bis rc.3 über alpe eingerichtet, prüft sein Profil den Server nicht. Besteht das alte Profil noch, wähle nach dem Update und dem Neustart von alpe «Netzwerk vergessen». Erscheint das Netz noch als gespeichert, wähle «Netzwerk vergessen» nochmals. Richte das Netz erst danach neu ein. In den Systemeinstellungen von Plasma eingerichtete Netze sind nicht betroffen. Anmeldungen mit einem eigenen Zertifikat (TLS) und versteckte Firmennetze richtest du in den Systemeinstellungen ein. Mit iwd allein lassen sich versteckte WLANs in alpe noch nicht einrichten.
- **Druckaufträge.** Auf den Pausenknopf für einen wartenden Auftrag kannst du dich nicht verlassen. Verwende dafür die Druckerverwaltung deines Systems und kontrolliere den Status der Warteschlange.
- **Standby:** Ist «Sperren vor Standby» eingeschaltet, wartet alpe nicht zuverlässig auf die Sperre. Sperre den Bildschirm deshalb selbst, bevor du das Gerät in den Standby schickst.
- **Tastaturbeleuchtung:** Ziehst du den Regler sehr schnell, kann ein kurz zuvor überfahrener Wert stehen bleiben, obwohl der Regler den richtigen zeigt. Bewege ihn dann nochmals.
- **Zwischenablage:** Kopierst du eine kleine Datei aus dem Verlauf, lässt sie sich zunächst einfügen. Der neue Eintrag im Verlauf ist aber unbrauchbar. Von mehreren zusammen kopierten Dateien kommt nur die erste. Kopiere Dateien im Dateimanager neu.
- **WLAN mit `iwd`:** Brichst du die Frage nach dem Passwort ab, löscht alpe das gespeicherte Netz. Richte es dann neu ein.
- Ein Hintergrundvideo ohne ein einziges Bild, etwa ein abgebrochener Download, startet endlos neu. Wähle eine andere Datei.
- Im Starter findet der Stil «Spotlight» nach einer Ordnersuche mit `/d` keine Dateien mehr, bis du `/f` eingibst.
- Steuerst du das Nachtlicht nach Standort, bleibt es ganz im Norden oder Süden aus, wenn es den ganzen Tag dunkel ist, etwa im Winter auf Spitzbergen. Stelle dann feste Uhrzeiten ein.
- **Bildschirmzeit:** Ist die Aufzeichnung eines Tages beschädigt, lässt alpe sie stehen. Der Tag zählt dann nicht weiter, und Limits melden sich an diesem Tag nicht. Leerst du den Verlauf der Bildschirmzeit, zählt alpe wieder. Damit löschst du aber alle Tage.
- Auf den Azoren, in Chile und in Kuba kann der Dienst in der Nacht auf die Sommerzeit hängen bleiben und den Prozessor belasten. `alpe restart` hilft.
- **Dateiauswahl:** Wird ein Ordner gelöscht oder umbenannt, während du ihn öffnest, kann die alte Liste stehen bleiben. In einem Ordner mit mehr als 500 Einträgen kann nach dem Umbenennen einer Datei beim Weiterblättern ein Eintrag doppelt erscheinen. Öffne den Ordner dann neu. Wird ein Ordner beim Öffnen gelöscht und sofort durch einen gleichnamigen ersetzt, kann die Dateiauswahl in seltenen Fällen eine Ebene nach oben wechseln. Öffne den Ordner dann neu.
- Sehr grosse Bilder können für die Vorschau viel Arbeitsspeicher brauchen. Wähle Bilder und Hintergrundbilder nur aus Ordnern, denen du vertraust.
- Manche AVI-Videos als Hintergrund füllen das Journal. Versuche [MP4, MKV oder WebM](diagnose.md#video-und-standbild).
- Stürzt die Oberfläche mehrmals dicht hintereinander ab, startet sie nicht mehr von selbst, und auch Plasma erscheint nicht. `alpe restart`, etwa auf einer Textkonsole, holt sie zurück.
- Startet PipeWire erst nach alpe, fehlen die Tonregler. `alpe restart` hilft.
- Bildschirme ordnest du in den Systemeinstellungen von Plasma an.

Etwas gefunden, das hier fehlt? [Fehler melden](../CONTRIBUTING.md#deutsch) · [Sicherheitsprobleme vertraulich melden](../SECURITY.md#deutsch)

---

## English

[Overview](../README.en.md) · [Installation](installation.en.md) · [Troubleshooting](diagnose.en.md) · [Deutsch](#deutsch)

### State of testing

The [systems and devices overview](geraete.md#english) separates physical hardware trials from virtual machine tests. The virtual machine tests used 1.1.0 on CachyOS with KDE Plasma. The physical trials described below used earlier versions.

- **PC with CachyOS, KDE Plasma and NVIDIA graphics** · rc.3 was used day to day. The trial with two physical displays was on rc.1. The two-display test with rc.3 used virtual displays only.
- **[MacBook Air M2](geraete.md#macbook-air-m2-experimental)** · On rc.3, login, locking and suspend worked on a locally customised system. Login and locking at startup worked again after the system update. The full lock and suspend checks were not repeated afterwards.
- **The rc.3 trials did not cover** suspend on the PC, external displays on the MacBook, battery life, power consumption or screen readers.
- VPN login through the browser, turning ESPN on and off, recovery after a refusal by ESPN and login through SDDM have been tested only in simulation. The virtual machine used Plasma Login Manager.
- Fedora, ARM64 (aarch64) and Hyprland are unsupported in 1.1.0.

### Removing alpe and going back

- After `alpe entfernen`, some colour files for GTK, KDE and Kitty and a file with names for audio devices remain. Plasma runs normally.
- After `alpe kde aus`, alpe’s keyboard shortcuts stay assigned in KDE, such as `Meta+Space`, `Meta+N` and `Meta+Q`. `alpe kuerzel zurueck --abmelden` releases all of them, as long as alpe is installed.
- If you remove the package without running `alpe entfernen`, locking after login can, in rare cases, stay switched off. Keep to the [order given](installation.en.md#removing-alpe).
- To go back to rc.1, run `alpe kde aus` first. Otherwise rc.1 later leaves a file from the newer version behind. It does no harm.
- [Returning to rc.4](rc4.md#english) reintroduces risks involving logs, print jobs, the file picker and plugin removal. The other fixes in 1.1.0 are missing there too. To [return to Plasma](installation.en.md#back-to-plasma), just switch desktops.

### Deleting history

- Each explicit deletion writes the remaining entries to a new file once per request. With many large images this can take several seconds. Searches wait during the rewrite, and the new file temporarily needs extra disk space.
- When alpe trims the history automatically as you copy, old content may remain readable in unused parts of the file until you next clear the history or explicitly delete an entry. This also applies when alpe replaces duplicates.
- alpe keeps image copies that a remaining entry or the current clipboard still needs. Once you copy something else, alpe can remove the unused copy. If history recording is off, alpe checks the clipboard when you clear the history and at the next start.
- Older image copies have no identifying tag. In its own folder, alpe checks for 19 digits followed by `.png` and a PNG signature. The modification time and, if available, the creation time must be between four milliseconds before and two seconds after the timestamp in the name. A file replaced within that interval or given artificial timestamps can look like the original copy. Keep your own pictures elsewhere. If alpe cannot identify a copy, it leaves the file in place and reports the folder.
- Run `alpe restart` each time you install a different version, and never run two versions at once. If an older service is already waiting for the history file and the running service stops abruptly during replacement, the older service may write to the old file. Even new entries it confirms can then be missing after a restart. The same can happen if an older service is suspended for a long time while waiting.

### Sport, weather and cover art

- **National League:** The federation has closed public access to its data. Games, standings and statistics are missing.
- **Football and NBA** are off by default, including when upgrading from rc.1 through rc.3. A choice saved in rc.4 carries over. With ESPN off, the sport tab shows only national-team ice hockey, with abbreviations instead of flags. To turn them on: Settings → Sport → «Fussball und NBA von ESPN» (football and NBA from ESPN). Leagues and favourites chosen earlier are then back.
- **With ESPN turned on:** ESPN’s terms prohibit requests by automated programs. The interface is undocumented. It can change or fail, and on some networks ESPN refuses the connection. New results and team logos are then missing, and alpe shows a note. After a refusal, a goal can appear up to five minutes late. If ESPN keeps refusing, alpe waits up to an hour.
- The radar also needs `python-h5py`.
- Cover art is loaded from the address your player supplies. There is no switch for this yet. See [Privacy](../PRIVACY.en.md#cover-art).

### Plugins and collections

- Extensions from Dux Modular Shell generally need [adapting for alpe](plugins-anpassen.md#english). Review third-party code before enabling it.
- When you remove the last plugin in a collection, the collection stays on disk. The interface gives no indication of this. If alpe cannot tell which plugin to remove, it stops. For example, if `eins` and its backup `eins.bak` share an ID in the plugins folder, alpe keeps both.

### Security and privacy

- **Company and university Wi-Fi:** If only a new password can’t be saved, alpe connects with the previous credentials. The check of the login server stays in place. In that case, forget the network and set it up again.
- **VPN:** Programs and plugins in your account can also query saved profiles directly from NetworkManager. Use only plugins you trust.

### Printers

- **Cancelled password prompt.** If you cancel the password prompt while adding or removing a printer, alpe may still make the change if your account is allowed to manage printers. Check the printer list afterwards.
- If the reply from the system’s authorisation helper is lost while you add or remove a printer, alpe may attempt the change a second time. You may see an error even though the change has already taken effect. Check the printer list first. This does not cause print jobs to be sent twice.
- If the system bus is not ready when you first open the printer page, later changes may be missing there. The same applies if the printer page stays open for more than a day or the printer icon is enabled in the bar. `alpe restart` helps.
- If you have customised the permissions in CUPS, alpe may report success even though a new printer remains paused. Enable it in your system’s printer controls.

### Settings, updates and backups

- **Default applications:** For now, choose them in KDE System Settings. If you change them in alpe, the “Default Applications” section of `~/.config/mimeapps.list` keeps only the first application for each file type. Any fallback applications listed there are lost, including those for other file types.
- **Backups:** `alpe-dienst backup create` checks the new backup before saving it. The command stops and tells you why, for example if `settings.json` is missing, if your account can’t write to a subfolder that contains files, or if a link contains an absolute path or `..`, such as one to a plugin stored elsewhere. In that case, copy the folder and the linked files by hand. alpe still can’t restore older backups with such folders or links. Unpack them by hand. When you replace an existing backup, alpe temporarily needs space for both. If you had shared the old file with others, share the new one again. On FAT drives, the system decides who can read it. If the command is interrupted, a file starting with `.alpe-` and ending in `.tmp` may be left beside the backup. You can delete it.
- **Flatpak:** Hold back apps with `flatpak mask` followed by the app’s ID, or `flatpak mask --user` for apps installed only for your account. If you hold them back in alpe, alpe may still update them, for example after alpe restarts or when a system package with the same name also has an update.
- **Checking for updates:** If the check fails, the previous list may stay on screen. When in doubt, check in a terminal.
- **Light and dark:** If alpe switches by schedule or location, it may come up dark after a daytime start and stay that way. If so, set “Automatic control” to “Manual”, let any change in progress finish, then turn off “Dark mode”. This pauses the schedule but keeps its times. After switching to light or dark, wait a moment before choosing “Wallpaper”. Otherwise your new choice may be lost.

### Everyday use

- Some German text remains in the English interface: in the sport and radar plugins, on several settings pages (such as lock screen, device and shortcuts), the lock screen’s password field, some theme names and a few weather labels. The `alpe` command and its output are also in German.
- At 200% text size, some details are missing from the control centre and system monitor.
- After an automatic login, the design locks the screen once. After a login with a password it does not, provided the login goes through SDDM or Plasma Login Manager. After `alpe kde aus`, Plasma can lock even after a password login. Check the [login and suspend settings](diagnose.en.md#login-and-suspend) and review the screen lock in System Settings after switching back.
- **Lock screen with two displays:** Wait a second after locking before you type. Otherwise characters are lost and the password is rejected at first.
- **Company and university Wi-Fi:** If you set up such a network through alpe with rc.1 through rc.3, its profile does not check the server. If the original profile is still in use, update and restart alpe, then forget the network. If the network still appears as saved, forget it again. Then set it up again. Networks set up in Plasma’s System Settings are not affected. Set up logins with a personal certificate (TLS) and hidden company networks in System Settings. On systems using only iwd, alpe cannot set up hidden Wi-Fi networks yet.
- **Print jobs.** The pause button for a queued job is unreliable. Use your system’s printer controls and check the queue status.
- **Suspend:** With “Lock before suspend” turned on, alpe does not reliably wait for the screen to lock. Lock the screen yourself before you suspend the device.
- **Keyboard backlight:** If you drag the slider very quickly, the light may stay at a level you passed just before, even though the slider shows the right one. Move the slider again.
- **Clipboard:** If you copy a small file from the history, you can paste it at first, but its new history entry is unusable. If you copied several files together, only the first one comes back. Copy files again in your file manager.
- **Wi-Fi with `iwd`:** If you cancel the password prompt, alpe deletes the saved network. Set it up again.
- A video wallpaper without a single frame, such as an interrupted download, restarts endlessly. Choose another file.
- After a folder search with `/d`, the launcher’s “Spotlight” style finds no files until you enter `/f`.
- If night light follows your location, it stays off in the far north or south when it is dark all day, for example in winter on Svalbard. Set fixed times instead.
- **Screen time:** If the record for a day is damaged, alpe leaves it untouched. That day then stops counting, and its limits no longer alert you. Clearing the screen time history makes alpe count again, but deletes every day.
- In the Azores, Chile and Cuba, the service can hang on the night daylight saving time begins and load the processor. `alpe restart` helps.
- **File picker:** If a folder is deleted or renamed while you are opening it, the old list may stay on screen. In a folder with more than 500 entries, an entry may appear twice as you scroll after a file has been renamed. Open the folder again if this happens. If a folder is deleted and immediately replaced by one of the same name while you open it, the file picker may in rare cases move up one level. Open the folder again if this happens.
- Previews of very large images can use a lot of memory. Choose images and wallpapers only from folders you trust.
- Some AVI videos used as wallpaper flood the journal. Try [MP4, MKV or WebM](diagnose.en.md#video-and-still-images).
- If the interface crashes several times in quick succession, it no longer restarts by itself, and Plasma does not appear either. `alpe restart`, for example on a text console, brings it back.
- If PipeWire starts after alpe, the volume controls are missing. `alpe restart` helps.
- Displays are arranged in Plasma’s System Settings.

Found something missing? [Report a bug](../CONTRIBUTING.md#english) · [Report security issues privately](../SECURITY.md#english)
