# Änderungen · Changes

[Deutsch](#deutsch) · [English](#english)

## Deutsch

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
- **Umzug von 1.0.** `alpe umzug` ist enthalten, in rc.1 aber experimentell. Plugins von Dritten brauchen eine [Anpassung](docs/plugins-anpassen.md).

## English

### 1.1.0-rc.2 «Zugerberg» · 23 December 2026

Release candidate, not a stable release yet. rc.2 fixes bugs found in rc.1; its scope is unchanged.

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
- **Moving from 1.0.** `alpe umzug` is included but experimental in rc.1. Third-party plugins need [changes](docs/plugins-anpassen.md) (in German).
