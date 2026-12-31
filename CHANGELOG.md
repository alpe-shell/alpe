# Änderungen · Changes

[Deutsch](#deutsch) · [English](#english)

## Deutsch

### 1.1.0 «Zugerberg» · 31. Dezember 2026

**Erste stabile öffentliche Veröffentlichung von alpe.** Wer rc.1 bis rc.4 verwendet, kann [direkt aktualisieren](docs/installation.md#aktualisieren). Prüfe vor dem Wechsel die [Sicherheitshinweise](SECURITY.md#stand-der-versionen), besonders zu WLAN-Profilen und alten Journaleinträgen.

Diese Korrekturen sind seit rc.4 hinzugekommen.

- **Zwischenablage.** Gelöschte Texte und Bilder konnten in der Verlaufsdatei oder als Bildkopie zurückbleiben. alpe schreibt den verbleibenden Verlauf neu und entfernt nicht mehr benötigte Bildkopien. Beim Leeren bleiben angeheftete Einträge und die aktuelle Zwischenablage erhalten.
- **Bildschirmzeit.** Beim Leeren entfernt alpe die Namen und Nutzungszeiten der Apps aus der Verlaufsdatei. Bei beiden Verläufen meldet alpe jetzt Schreibfehler und zeigt an, in welchem Ordner noch Dateien liegen können.
- **Einstellungen und eigene Befehle.** Bis rc.4 konnten Passwörter und Zugangsschlüssel ins Journal gelangen. Die betroffenen Meldungen lassen nun Werte von `alpe ipc call settings set`, eigene Befehle fürs Abmelden, Ausschalten und Aktualisieren, Befehle hinter Tastenkürzeln und die vollständige Umgebung neu gestarteter Programme weg. Das gilt auch für ungültige Suchmuster in Mitteilungsregeln. Alte Einträge bleiben, bis sie ablaufen oder du sie löschst. Wechsle betroffene Zugangsdaten und prüfe Protokolle vor der Weitergabe.
- **Netzwerk.** Die betroffenen Meldungen des Dienstes, auch zur Reihenfolge der Netze, lassen WLAN-Namen weg.
- **Plugins.** Beim Entfernen eines Plugins konnte alpe eine ganze Sammlung mit anderen Plugins und eigenen Dateien löschen. Jetzt bleibt die Sammlung erhalten, auch beim letzten Mitglied. Ist die Auswahl unklar, bricht alpe ab.
- **Drucker.** Bei Namen mit Umlauten oder Prozentzeichen konnte «Alle Aufträge löschen» auch andere Warteschlangen leeren. Der Befehl trifft jetzt nur den gewählten Drucker. Ohne Druckernamen lehnt alpe ihn ab. Ein Umlaut konnte zudem verhindern, dass die Druckerseite beim Start erschien. Neue Aufträge erscheinen bei allen Druckern auch dann, wenn die Seite schon offen ist.
- **Drucker einrichten.** Erlaubt CUPS die direkte Verwaltung, kannst du einen Drucker auch ohne eigene Fehlerregel anlegen. Ohne eingerichtete Drucker liefert alpe eine leere Klassenliste. Der Dienst kann eine Klasse mit ihrem ersten Drucker anlegen. Fehlen Angaben zu bisherigen Mitgliedern oder widersprechen sie sich, bricht er die Änderung ab.
- **Dateiauswahl.** Ein Ordner mit ungewöhnlichen Dateien konnte den Dienst aufhalten oder den Arbeitsspeicher füllen. alpe liest dort jetzt nur noch gewöhnliche Dateien und begrenzt die Menge. Wird ein Ordner, der sich ständig ändert, sehr oft gleichzeitig beobachtet, antwortet der Dienst jetzt schneller.
- **Kalender.** alpe öffnet aus Terminen nur Web- und E-Mail-Adressen und zeigt das Ziel vorher an. Andere Adressen stehen als Text da.
- **Hinweise.** Namen von Geräten und Angaben aus Terminen erscheinen in den Hinweisen als reiner Text.
- **Dateivorschauen.** Die abgeschotteten Vorschauprogramme verwenden einen eigenen Zwischenspeicher für Medien.
- **Firmen- und Hochschul-WLAN.** Richtest du ein Netz ein oder änderst du die Angaben zum Server, verbindet alpe erst, wenn sie gespeichert sind. Gelingt das nicht, erscheint ein Hinweis.
- **VPN.** Der Dienst gibt aus gespeicherten Profilen nur die Angaben weiter, die alpe anzeigt.
- **Sicherungen.** `alpe-dienst backup create` prüft eine neue Sicherung, bevor sie eine bestehende ersetzt, und meldet Fehler beim Schreiben. Die Datei ist nur für dein Konto lesbar. Beachte die [Einschränkungen bei verlinkten Plugins](docs/bekannte-grenzen.md#einstellungen-updates-und-sicherungen).
- **Bildschirmzeit, beschädigte Tage.** Ist die Aufzeichnung eines Tages beschädigt, überschreibt alpe sie nicht mehr. Der Tag zählt dann nicht weiter, und Limits melden sich an diesem Tag nicht.

[Was weiterhin eingeschränkt ist](docs/bekannte-grenzen.md)

### 1.1.0-rc.4 «Zugerberg» · 26. Dezember 2026

- **Sport: ESPN ist ab Werk aus.** Die Bedingungen von ESPN untersagen Abfragen durch Programme. Fussball und NBA erscheinen darum erst, wenn du unter «Einstellungen → Sport» den Schalter «Fussball und NBA von ESPN» umlegst. Das gilt auch, wenn du von rc.3 oder älter aktualisierst. Eine Wahl, die du schon in rc.4 getroffen hast, bleibt. Deine Ligen und Favoriten bleiben gespeichert. Was dann übertragen wird, steht im [Datenschutz](PRIVACY.md#sport).
- **National League.** Für Vereinslogos entfällt die Abfrage bei TheSportsDB. Die Rechte an den Logos sind ungeklärt. Für diese Liga fehlen derzeit auch Spiele, Tabelle und Statistiken.
- **Sicherheit: fremde Namen.** Ein bösartiger Name eines Klang-, Symbol- oder Zeigerthemas oder eines Tongeräts konnte einen Befehl mit deinen Rechten ausführen, wenn du das Thema gewählt oder den Namen im Umbenennen-Dialog gespeichert hast. Als Befehl werden solche Namen nicht mehr ausgeführt. Namen mit Leer- und Sonderzeichen funktionieren dadurch auch. Unter Hyprland konnte ein Programm auf ähnliche Weise über den Namen seines Fensters eigenen Code in die Konfiguration bringen, sobald du für das Fenster eine Regel gespeichert hast. Auch das ist behoben.
- **Sicherheit: Bilder im Verlauf der Zwischenablage.** Ein bösartiges Programm, auch eines aus einer Sandbox wie Flatpak, konnte mit einem erfundenen Bildtyp bestimmen, wohin alpe eine Datei schreibt, sobald du sein Bild aus dem Verlauf wieder kopiert hast. alpe schreibt jetzt nur noch in den eigenen Ordner, und den kann nur noch dein Konto lesen. Ausserdem konnte ein solches Programm mit einem Verweis auf eine endlose Datei den Arbeitsspeicher füllen. alpe liest jetzt nur noch gewöhnliche Dateien bis zur eingestellten Grösse.
- **Sicherheit: Firmen- und Hochschul-WLAN.** Richtest du ein solches Netz neu ein, verlangt alpe die Domain des Anmeldeservers. Das Zertifikat der IT-Stelle kannst du zusätzlich wählen. Bisher prüfte das Profil den Server nicht, und ein nachgemachtes Netz mit demselben Namen hätte deine Anmeldung entgegennehmen können. Bestehende Profile ändert alpe nicht. Hast du ein solches Profil mit alpe in rc.1 bis rc.3 erstellt, wähle nach dem Update und dem Neustart von alpe «Netzwerk vergessen». Erscheint das Netz noch als gespeichert, wähle «Netzwerk vergessen» nochmals. Richte das Netz erst danach neu ein.
- **Sicherheit: Dateivorschauen.** Vorschauen von Videos und Dokumenten erzeugen fremde Programme. `bubblewrap` sperrt sie ein und ist jetzt ein Pflichtpaket. Fehlt es trotzdem, startet alpe diese Programme nicht mehr ungeschützt, sondern zeigt ein Symbol und sagt, warum.
- **Sicherheit: WLAN-Passwort im Journal.** Auf Rechnern ohne NetworkManager und ohne iwd konnte das Passwort im Journal landen, wenn wpa_supplicant beim Verbinden nicht antwortete. Fehlermeldungen nennen jetzt nur noch den Befehl. Ein alter Eintrag bleibt im Journal, bis er abläuft oder du ihn löschst.
- **Versteckte WLANs** lassen sich jetzt über alpe einrichten.
- **Lange Systemupdates.** alpe bricht ein Update nicht mehr nach 30 Minuten ab, auch nicht im Terminal. Es gibt nur noch auf, wenn ein Update im Hintergrund eine halbe Stunde lang gar nichts mehr ausgibt.
- **`alpe update`** verweist unter CachyOS und Arch Linux auf die Releases. Die bisherige Suche nach einem alpe-Paket im AUR entfällt.

### 1.1.0-rc.3 «Zugerberg» · 24. Dezember 2026

Release Candidate, noch keine stabile Fassung. rc.3 behebt Fehler aus rc.2, der Umfang bleibt gleich.

- **Sperre unter KDE mit zwei Bildschirmen.** Ein Bildschirm blieb schwarz, und beim Entsperren konnte die Sperre abstürzen, im schlimmsten Fall samt der Sitzung. Jeder Bildschirm zeigt jetzt seinen eigenen Hintergrund. Selten nahm die Sperre dort gar kein Passwort an, weil die Tasten in einem Fenster ohne Fokus landeten. Sie holt sich die Tastatur jetzt selbst zurück.
- **Weniger Arbeitsspeicher.** Auf einem Prüfstand mit NVIDIA-Karte braucht die Oberfläche frisch gestartet rund 22 Prozent weniger als rc.2, wenn ein Video in 3440 × 1440 als Hintergrund läuft, und rund 5 Prozent weniger mit einem Standbild. Mit zwei virtuellen Bildschirmen und Video sind es rund 29 Prozent. Andere Grafikkarten sind nicht gemessen. Das Video dekodiert mit einem Faden, wo das sicher reicht. Zwischenablage und Farbwähler entstehen erst beim ersten Öffnen, und nach dem Schliessen von Ansichten gibt die Oberfläche freien Speicher zurück.
- **`alpe kde aus`** erkennt jetzt auch eine Sperre von plasmashell durch systemd (Maske), die für alle Benutzer oder nur bis zum Neustart gilt. Bisher meldete der Befehl dort Erfolg, und danach fehlte jede Oberfläche. Jetzt bleibt alpe eingeschaltet, und du siehst den Befehl, der die Maske am richtigen Ort wegnimmt.
- **`alpe entfernen`** meldet, wenn eine Einstellung nicht zurückkam, und holt es beim nächsten Lauf nach. Ein weiterer Lauf lässt fastfetch, wie es ist.
- **Prüfen.** `alpe doctor` und `alpe ram` trennen Hinweis, Warnung und Fehler. Sie zeigen den Speicher von Dienst, Oberfläche und Hilfsprozessen einzeln, samt ausgelagertem Teil.
- **Tastenkürzel und Skripte.** Ein zweites `dash open` oder `control-center open` schliesst nicht mehr. Unbekannte Namen werden gemeldet. Das Kürzel «Kontrollzentrum schliessen» wirkt.
- **Sport.** Bei älteren Daten steht nur noch ein Zeitpunkt da. `sport selftest --text --anbieter` prüft jede Quelle einmal und nennt den Grund einer Ablehnung.
- **Leiste.** Die Musik-Tasten kommen zurück, sobald wieder Platz ist.
- **Kleineres.** Text wie «-7» lässt sich kopieren und suchen. Ein fehlendes Kontobild füllt das Journal nicht mehr, ein später angelegtes erscheint. Zwölf Tippfehler sind berichtigt.

Offene Punkte: [Bekannte Grenzen](docs/bekannte-grenzen.md).

### 1.1.0-rc.2 «Zugerberg» · 23. Dezember 2026

Release Candidate, noch keine stabile Fassung. rc.2 behebt Fehler aus rc.1, der Umfang bleibt gleich.

- **Sicherheit: VPN-Anmeldung über den Browser.** Bei GlobalProtect schrieb der Hintergrunddienst das Anmelde-Cookie und den Benutzernamen ins Journal. Das geschieht nicht mehr. Auch die Fehlermeldungen einer Fortinet-Anmeldung enthalten die Sitzungsnummer nicht mehr. Einträge, die rc.1 schon ins Journal geschrieben hat, bleiben dort, bis sie ablaufen oder du sie löschst.
- **Sicherheit: weitere Angaben im Journal.** Ist alpe das Standardprogramm für eine Linkart, schrieb der Dienst jede damit geöffnete Adresse ganz ins Journal, auch Zugangsschlüssel darin. Dazu kamen Kopplungscodes von Bluetooth-Geräten und der Benutzername eines Firmen- oder Hochschul-WLANs. Auch das geschieht nicht mehr.
- **`alpe entfernen` stellt Plasma auch auf einer Textkonsole und über SSH wieder her.** In rc.1 blieb Plasma dort ausgeschaltet, und der Bildschirm war nach der nächsten Anmeldung leer. Der Befehl gibt jetzt auch die Tastenkürzel von alpe frei und nennt am Schluss, was noch von Hand zu tun ist.
- **`alpe entfernen` behält deine Änderungen.** Der Befehl stellt kitty, fastfetch, hyprlock und einige Dateien von KDE auf den Stand von vor alpe zurück. In rc.1 gingen deine Änderungen daran seit der Installation verloren. Jetzt bleibt die bisherige Fassung daneben liegen, mit der Endung `.vor-entfernen-<Zeit>.alpe-backup`.
- **Umschalten.** Brichst du `alpe kde ein` oder `alpe kde aus` mittendrin ab, kannst du den Befehl wiederholen. Ein Stromausfall kurz danach hinterlässt keine leeren Dateien mehr. Schlägt ein Schritt fehl, steht es da.
- **Sperre.** Nach einer Anmeldung mit Passwort über SDDM oder den Plasma Login Manager sperrt der Bildschirm nicht gleich nochmals. Nach einer automatischen Anmeldung sperrt er weiterhin. Dafür startet das Paket vor KWin ein kurzes Skript. Ohne eingerichtetes alpe ändert es nichts.
- **Sport.** Lehnt ein Anbieter die Verbindung ab oder ist er gestört, steht das in einem Satz da, und die übrigen Wettbewerbe laufen weiter. alpe wartet bei wiederholten Fehlern zunehmend länger. Ältere Daten tragen ihren Zeitpunkt, und ein alter Livestand gilt nicht mehr als laufend.
- **Netzausfall.** Wetter, Radar und Liedtext kommen nach der Rückkehr des Netzes von selbst nach. Die Ortssuche sagt, wenn keine Verbindung besteht. Das Radar zeichnet Gebiete ohne Messung grau statt trocken.
- **Weniger Arbeit im Hintergrund.** Hinter der Sperre von KDE ruhen Video-Hintergrund und Headset-Abfrage. Der Hintergrunddienst wacht im Leerlauf kaum noch auf. `alpe restart` wartet mit eingeschalteter Visualisierung nicht mehr zehn Sekunden.
- **Anzeige.** Im Starter überlappen lange Treffer bei grosser Schrift nicht mehr. Mitteilungen zeigen ihr Alter auf Deutsch. Einstellungen, Systemmonitor und Notizblock zeigen im Dock ein passendes Symbol statt des Zeichens von alpe. Datum, Laufzeit und die WLAN-Kachel ohne WLAN-Gerät sind berichtigt.
- **Plugins.** Lädt ein Plugin für eine ältere Fassung nicht, nennt die Meldung den alten Namen und die [Anleitung](docs/plugins-anpassen.md). Diese enthält neu eine Vorlage und eine Ladeprobe. Eine eigene Fassung eines mitgelieferten Plugins lädt jetzt bei jedem Start. Ein eingeschaltetes Plugin, das nicht lädt, steht weiterhin unter «Aktiviert».
- **Prüfen.** `alpe doctor` und `alpe ram` zählen die Oberfläche mit und geben bei einer Paketinstallation passende Hinweise.

Offene Punkte: [Bekannte Grenzen](docs/bekannte-grenzen.md).

### 1.1.0-rc.1 «Zugerberg» · 23. Dezember 2026

Release Candidate, noch keine stabile Fassung.

- **Ein Paket.** Oberfläche, Hintergrunddienst und Plugins kommen zusammen in `alpe-shell`. Eine installierte Dux Modular Shell braucht es nicht mehr. Der Dienst heisst `alpe-dienst` und startet über `alpe.service`.
- **Umschalten und zurück.** `alpe kde ein` ersetzt Leiste und Desktop von Plasma, `alpe kde aus` stellt sie wieder her. Solange alpe die Oberfläche stellt, hält `pacman` das Entfernen des Pakets an.
- **Netz nach deiner Wahl.** Ein neues Profil fragt kein Wetter ab, bis ein Ort gewählt ist. Ortung, Ortung über die IP-Adresse und Liedtextsuche im Netz sind aus. Eine früher gespeicherte Wahl gilt weiter.
- **Weniger Arbeit im Hintergrund.** Sport fragt nach Spielplan statt in festem Takt und wartet nach Fehlern länger. Bei gesperrtem Bildschirm fragt es nur, wenn Mitteilungen gewünscht sind.
- **Wetter und Radar.** Prognose von MeteoSchweiz, ergänzt durch Open-Meteo. Fehlende Werte bleiben als Lücke sichtbar.
- **Bedienung.** Kalender, Medien, Wetter, Einstellungen und Leiste sind für schmale Fenster, grosse Schrift und Tastatur überarbeitet.
- **Plugins.** Erweiterungen aus der Dux Modular Shell brauchen meist eine [Anpassung](docs/plugins-anpassen.md).

## English

### 1.1.0 «Zugerberg» · 31 December 2026

**The first stable public release of alpe.** If you use rc.1 through rc.4, you can [update directly](docs/installation.en.md#updating). Before updating, check the [security notes](SECURITY.md#version-status), particularly the advice on Wi-Fi profiles and earlier journal entries.

These fixes are new since rc.4.

- **Clipboard.** Deleted text and images could remain in the history file or as separate image copies. alpe now rewrites the remaining history and removes image copies it no longer needs. Clearing the history keeps pinned entries and the current clipboard contents.
- **Screen time.** Clearing the history removes app names and usage times from the history file. For both histories, alpe now reports write errors and tells you which folder to check for remaining files.
- **Settings and custom commands.** The affected log messages no longer include values passed to `alpe ipc call settings set`, custom logout, shutdown and update commands, commands assigned to shortcuts or the full environment of restarted programs. Invalid patterns in notification rules are also omitted. These entries could contain passwords and access keys. Old entries stay in the journal until they expire or you delete them. Replace affected credentials and review logs before sharing them.
- **Networking.** The affected service messages, including those about network priority, now omit Wi-Fi names.
- **Plugins.** Removing a plugin could delete its entire collection, including other plugins and your own files. alpe now keeps the collection even when you remove its last member. If the selection is unclear, alpe stops.
- **Printers.** For names with accents or percent signs, “Clear all jobs” could affect other queues too. It now clears only the selected printer’s queue. alpe rejects the request if the printer name is missing. An accented character could also keep the printer page from appearing at startup. For all printers, new jobs now appear even when the settings page is already open.
- **Printer setup.** When CUPS allows direct administration, you can add a printer without specifying an error policy. With no printers configured, alpe returns an empty list of classes. The service can create a class when you add its first printer. It stops if details about existing members are missing or inconsistent.
- **File picker.** A folder with unusual files could stall the service or fill up memory. alpe now reads only ordinary files there and limits how much it reads. If a constantly changing folder is watched many times at once, the service now responds faster.
- **Calendar.** alpe opens only web and email addresses from events and shows you the destination first. Other addresses appear as text.
- **Tooltips.** Device names and event details appear in tooltips as plain text.
- **File previews.** The sandboxed preview programs use a media cache of their own.
- **Company and university Wi-Fi.** When you set up a network or change its server details, alpe connects only once they are saved. If that fails, you see a message.
- **VPN.** From saved profiles, the service passes on only the details alpe displays.
- **Backups.** `alpe-dienst backup create` checks a new backup before it replaces an existing one, and reports write errors. Only your account can read the file. Note the [limitations with linked plugins](docs/bekannte-grenzen.md#settings-updates-and-backups).
- **Screen time, damaged days.** If the record for a day is damaged, alpe no longer overwrites it. That day then stops counting, and its limits no longer alert you.

[Known limitations](docs/bekannte-grenzen.md#english)

### 1.1.0-rc.4 «Zugerberg» · 26 December 2026

- **Sport: ESPN is off by default.** ESPN’s terms prohibit requests by automated programs. Football and the NBA therefore appear only once you turn on «Fussball und NBA von ESPN» under Sport in Settings. This also applies when you update from rc.3 or earlier. A choice you already made in rc.4 stays. Your leagues and favourites stay saved. [Privacy](PRIVACY.en.md#sport) says what is then sent.
- **National League.** alpe no longer contacts TheSportsDB for club logos. Rights to the logos remain unclear. Games, standings and statistics for this league are also currently unavailable.
- **Security: names from elsewhere.** A malicious name of a sound, icon or cursor theme or of an audio device could run a command with your rights if you selected the theme or saved the name in the rename dialog. Such names are no longer run as commands. As a result, names with spaces and special characters work too. On Hyprland, a program could use the name of its window in a similar way to put its own code into the configuration once you saved a rule for that window. This is fixed as well.
- **Security: images in the clipboard history.** A malicious program, even one in a sandbox such as Flatpak, could use a made-up image type to choose where alpe writes a file once you copied its image from the history again. alpe now writes only to its own folder, and only your account can read that folder. Such a program could also fill up memory by pointing to an endless file. alpe now reads only ordinary files up to the size you set.
- **Security: company and university Wi-Fi.** When you set up such a network, alpe now asks for the domain of the login server. You can also choose the certificate your IT department gave you. Until now the profile did not check the server, and a fake network with the same name could have received your login. alpe leaves existing profiles unchanged. If you created such a profile in alpe with rc.1 through rc.3, update and restart alpe, then forget the network. If the network still appears as saved, forget it again. Only then set up the network again.
- **Security: file previews.** Previews of videos and documents are made by other programs. `bubblewrap` confines them and is now a required package. If it is missing anyway, alpe no longer starts these programs unprotected. It shows an icon and says why.
- **Security: Wi-Fi password in the journal.** On computers without NetworkManager and without iwd, the password could end up in the journal if wpa_supplicant did not answer while connecting. Error messages now name only the command. An old entry stays in the journal until it expires or you delete it.
- **Hidden Wi-Fi networks** can now be set up through alpe.
- **Long system updates.** alpe no longer stops an update after 30 minutes, nor in the terminal. It only gives up when an update in the background has printed nothing at all for half an hour.
- **`alpe update`** points to the releases page on CachyOS and Arch Linux. It no longer looks for an alpe package in the AUR.

### 1.1.0-rc.3 «Zugerberg» · 24 December 2026

Release candidate. rc.3 fixes bugs found in rc.2 without changing its scope.

- **KDE lock screen with two displays.** One display stayed black, and unlocking could crash the lock screen, in the worst case together with the session. Each display now shows its own background. In rare cases, the lock screen accepted no password at all there, because the keys went to a window without focus. It now takes the keyboard back by itself.
- **Less memory.** On a test bench with an NVIDIA card, the freshly started interface needs about 22 percent less memory than rc.2 with a 3440 × 1440 video as wallpaper, and about 5 percent less with a still image. With two virtual displays and video, it needs about 29 percent less. Other graphics cards have not been measured. The video is decoded with one thread wherever that is sure to be enough. Clipboard and colour picker are created only when first opened, and after you close views, the interface returns free memory.
- **`alpe kde aus` (off)** now also recognises when systemd blocks plasmashell (a mask) for all users or only until the next restart. Until now, the command reported success there, and afterwards there was no desktop at all. alpe now stays switched on and names the command that removes the mask in the right place.
- **`alpe entfernen` (remove)** says when a setting was not restored and catches up on the next run. Running it again leaves fastfetch as it is.
- **Checks.** `alpe doctor` and `alpe ram` distinguish notes, warnings and errors. They show the memory of the service, the interface and helper processes separately, including the part in swap.
- **Shortcuts and scripts.** A second `dash open` or `control-center open` no longer closes the view. Unknown names are reported. The shortcut for closing the control centre works.
- **Sport.** Older data now shows only one time. `sport selftest --text --anbieter` checks each source once and gives the reason for a refusal.
- **Bar.** The music buttons return as soon as there is room again.
- **Smaller fixes.** Text such as “-7” can be copied and searched for. A missing account picture no longer fills the journal, and one added later appears. Twelve typing errors in the German interface have been corrected.

Open points: [Known limitations](docs/bekannte-grenzen.md#english).

### 1.1.0-rc.2 «Zugerberg» · 23 December 2026

Release candidate. rc.2 fixes bugs found in rc.1 without changing its scope.

- **Security: VPN login through the browser.** With GlobalProtect, the background service wrote the login cookie and the user name to the journal. It no longer does. Error messages from a Fortinet login no longer contain the session number either. Entries that rc.1 has already written stay in the journal until they expire or you delete them.
- **Security: other details in the journal.** If alpe is the default program for a type of link, the service wrote every address opened that way to the journal in full, including any access tokens in it. It also logged Bluetooth pairing codes and the user name for a company or university Wi-Fi. It no longer does.
- **`alpe entfernen` (remove) now restores Plasma from a text console and over SSH too.** In rc.1, Plasma stayed switched off there and the screen was empty after the next login. The command now also releases alpe’s keyboard shortcuts and says at the end if anything is left to do by hand.
- **`alpe entfernen` keeps your changes.** The command returns kitty, fastfetch, hyprlock and some KDE files to their state before alpe. In rc.1, any changes you had made to them since installation were lost. The previous version now stays next to the original, with the ending `.vor-entfernen-<time>.alpe-backup`.
- **Switching.** If you interrupt `alpe kde ein` (on) or `alpe kde aus` (off) halfway, you can run it again. A power cut shortly afterwards no longer leaves empty files behind. If a step fails, the command says so.
- **Locking.** After you log in with a password through SDDM or Plasma Login Manager, the screen no longer locks a second time. After an automatic login, it still locks. For this, the package runs a short script before KWin starts. Without alpe set up, it changes nothing.
- **Sport.** If a provider refuses the connection or is down, one sentence says so, and the other competitions carry on. After repeated errors, alpe waits longer each time. Older data shows its time, and an old live score no longer counts as running.
- **Network outages.** Weather, radar and lyrics catch up by themselves when the network returns. Place search says when there is no connection. The radar draws areas without readings in grey instead of showing them as dry.
- **Less background work.** Video wallpaper and headset checks pause behind the KDE lock screen. The background service hardly wakes up when idle. With the visualiser on, `alpe restart` no longer waits ten seconds.
- **Display.** Long launcher results no longer overlap at large text sizes. In the German interface, notifications show their age in German. In the dock, settings, system monitor and notepad show a fitting icon instead of alpe’s logo. The date, uptime and the Wi-Fi tile on devices without Wi-Fi have been corrected.
- **Plugins.** If a plugin for an older version does not load, the message names the old identifier and the [guide](docs/plugins-anpassen.md) (in German). The guide now has a template and a loading test. Your own version of a bundled plugin now loads at every start. A plugin that is switched on but fails to load stays listed as enabled.
- **Checks.** `alpe doctor` and `alpe ram` include the interface and give suitable advice for a package installation.

Open points: [Known limitations](docs/bekannte-grenzen.md#english).

### 1.1.0-rc.1 «Zugerberg» · 23 December 2026

Release candidate, not a stable release yet.

- **One package.** The interface, background service and plugins come together in `alpe-shell`. Dux Modular Shell no longer needs to be installed. The service is called `alpe-dienst` and starts through `alpe.service`.
- **Switching, and back.** `alpe kde ein` replaces Plasma’s panel and desktop, and `alpe kde aus` restores them. While alpe provides the desktop, `pacman` stops the package from being removed.
- **Online access is your choice.** A new profile requests no weather until a place is chosen. Location, IP-based location and online lyrics search are off. Choices saved earlier stay in effect.
- **Less background work.** Sport follows the fixture list instead of a fixed interval and waits longer after errors. While the screen is locked, it makes requests only if notifications are wanted.
- **Weather and radar.** MeteoSwiss forecasts with additional data from Open-Meteo. Missing readings stay visible as gaps.
- **Everyday use.** Calendar, media, weather, settings and the bar have been reworked for narrow windows, large text and the keyboard.
- **Plugins.** Extensions from Dux Modular Shell generally need [adapting](docs/plugins-anpassen.md#english).
