# Datenschutz und lokale Kontrolle

[Übersicht](README.md) · [English](PRIVACY.en.md)

> **Für welchen Stand gilt das?** Für alpe 1.1.0, den Quellcode in diesem Repository. Beschrieben ist ein neues Profil. Eine früher gespeicherte Auswahl, etwa von Liedtextanbietern, gilt nach einer Übernahme weiter.

alpe speichert Einstellungen lokal. Du brauchst kein alpe-Konto, und alpe betreibt keinen eigenen Server für diese Funktionen. Onlinefunktionen fragen die Anbieter direkt an, teils auch bei geschlossenem Fenster. Der Empfänger sieht die öffentliche IP-Adresse des Anschlusses und die Angaben, die er für die Antwort benötigt.

## Was in einem neuen Profil gilt

| Funktion | Voreinstellung |
|---|---|
| Automatischer Standort | aus |
| Standort aus der IP-Adresse schätzen | aus, eigene Zustimmung nötig |
| Wetter | an, fragt aber erst ab, wenn ein Ort gewählt ist |
| Liedtexte online suchen | aus, kein Anbieter gewählt |
| Animierte Cover von Apple | aus |
| Cover von der Adresse des Players | an, kein Schalter |
| MeteoSchweiz, Radar und Sport | aus, bis `alpe einrichten` oder `alpe design apply` die Plugins einschaltet |
| Fussball und NBA von ESPN | aus, bis du den Schalter unter «Einstellungen → Sport» umlegst |

## Wetter, Radar und Standort

- **Fester Ort:** Unter «Wetter» in den Einstellungen suchst du deinen Ort oder gibst Koordinaten ein. Der Suchtext geht nach 500 Millisekunden Schreibpause an Nominatim von OpenStreetMap. Open-Meteo kann einen Ortsnamen in Koordinaten umwandeln. Umgekehrt können Nominatim, Photon oder BigDataCloud Koordinaten erhalten, um den Ortsnamen zu bestimmen.
- **Automatischer Standort:** Eingeschaltet fragt alpe den Standortdienst des Systems. Die Koordinaten gehen an die Wetteranbieter und für den Ortsnamen an OpenStreetMap oder einen Ersatzdienst.
- **Standort aus der IP-Adresse:** Nur wenn du auch das erlaubst und das System keinen Ort liefert, fragt alpe ip-api.com. Diese Verbindung ist unverschlüsselt. Für Nachtmodus und automatischen Wechsel zwischen hell und dunkel gilt ein eigener Schalter, auch er ist aus.
- **Prognosen:** Open-Meteo erhält die Koordinaten des Orts, auch wenn MeteoSchweiz an erster Stelle steht. Die Lokalprognose von MeteoSchweiz lädt alpe als Dateien von data.geo.admin.ch, ohne deine Koordinaten zu senden. MET Norway ist aus und erhält die Koordinaten nur, wenn du es einschaltest.
- **Radar:** Das Plugin lädt Niederschlagsbilder von MeteoSchweiz über data.geo.admin.ch.

Willst du keine dieser Abfragen, schalte das Wetter aus und deaktiviere die Plugins für MeteoSchweiz und Radar.

## Musik und Liedtexte

Der Medienplayer liest Titelangaben aus Wiedergabeprogrammen auf deinem Gerät. Liedtexte, die der Player mitliefert oder die neben der Musikdatei liegen, kann alpe ohne Netz zeigen.

Die Suche im Netz schaltest du unter «Sound & Medien» → «Medienplayer» mit «Liedtexte online suchen» ein und wählst dort mindestens einen Anbieter. Zur Wahl stehen Better Lyrics, Unison, LyricsPlus, KuGou, LRCLIB und YouTube Music, dazu Anbieter aus eigenen Plugins. Solange ein Liedtext angezeigt wird, gehen Titel, Interpret, Album und Spieldauer an die gewählten Anbieter. Das gilt auch für die Liedzeile in der Leiste.

## Cover

Nennt der Player eine Bildadresse im Netz, lädt alpe das Cover von dort. Fehlt sie bei einem YouTube-Video, lädt alpe das Vorschaubild anhand der Video-ID von img.youtube.com. Der fremde Server sieht dabei deine IP-Adresse. **Einen Schalter dafür gibt es noch nicht.**

Animierte Cover sind aus. Eingeschaltet sendet alpe Interpret und Album für die Bildsuche an Apple. Die Schalter für Liedtexte betreffen nur die Texte.

## Sport

**Ab Werk** lädt das Plugin Spielpläne, Resultate und Tabellen nur von der Swiss Ice Hockey Federation (data.sihf.ch und sihf.ch). Anfragen können Wettbewerb, Datum oder Spiel erkennen lassen. Statt Vereinslogos zeigt alpe dort Kürzel, dafür gibt es keine Abfrage.

**ESPN ist ab Werk aus.** Das gilt auch beim Wechsel von rc.1 bis rc.3. Eine in rc.4 gespeicherte Wahl bleibt erhalten. Ist ESPN ausgeschaltet, bleiben deine Ligen und Favoriten gespeichert, ohne Abfragen bei ESPN auszulösen. Die Bedingungen von ESPN untersagen Abfragen durch Programme. Ob du sie trotzdem einschaltest, entscheidest du unter «Einstellungen → Sport» mit «Fussball und NBA von ESPN».

Eingeschaltet lädt alpe Spielpläne, Resultate, Tabellen, Statistiken, Spielerwerte und Bilder von Servern unter espn.com und espncdn.com. ESPN erhält dabei deine IP-Adresse, die Kennung «Alpe-Shell sport plugin» und die Adresse der Abfrage. Diese lässt Wettbewerb, Datum, Spiel, Mannschaft oder Spieler erkennen. Die Liste deiner Favoriten schickt alpe nicht mit, aus den Abfragen kann ESPN aber auf sie schliessen. Schaltest du ESPN wieder aus, fragt alpe dort nicht mehr an.

Mit gewählten Favoriten fragt das Plugin auch bei geschlossenem Dashboard an, je nach Spielplan. Bei gesperrtem Bildschirm ruht es nur, wenn keine Mitteilungen gewünscht sind. Deaktiviere das Plugin, um diese Abfragen zu stoppen. Die [Diagnose](docs/diagnose.md#sportdaten) mit `alpe doctor` oder `alpe doctor sport` prüft die Anbieter auch bei deaktiviertem Plugin über das Netz. `alpe doctor dienst` und `alpe doctor pakete` lassen die Sportabfragen aus. Das mitgelieferte Plugin fragt ESPN bei dieser Prüfung nur ab, wenn du es eingeschaltet hast. Eine ältere eigene Kopie kann sich anders verhalten.

Lehnt ein Anbieter die Abfrage von Spieldaten ab, wartet alpe zuerst fünf Minuten und nach jeder weiteren Ablehnung doppelt so lang, höchstens eine Stunde. Bei data.sihf.ch sind es höchstens 24 Stunden. Hat dieser Server in den letzten 24 Stunden nie geantwortet, wartet alpe sofort so lange. Früher fragt alpe nur nach einem Wechsel des Netzes und, ausser bei data.sihf.ch, wenn du aktualisierst. Um einen Wechsel zu erkennen, speichert alpe unter `~/.cache/alpe/sport` eine Prüfsumme aus der lokalen Netzadresse und der Standardroute. Sie wird nicht verschickt.

## Weitere mitgelieferte Plugins

«Claude Code Usage» ist aus, und `alpe einrichten` schaltet es nicht ein. Eingeschaltet liest es die lokalen Nutzungsdaten und die Anmeldedatei von Claude Code und fragt damit api.anthropic.com ab. Preise und Wechselkurse holt es von raw.githubusercontent.com und api.frankfurter.app.

## Lokale Daten

Konfiguration, Sitzungsstand und Zwischenspeicher liegen unter `~/.config/alpe`, `~/.local/state/alpe` und `~/.cache/alpe`. Zwischenablageverlauf und Bildschirmzeit können vertrauliche Angaben auf dem Gerät festhalten. Unter «Leistung» kannst du nicht benötigte Dienste ausschalten. Einige Änderungen wirken beim nächsten Start von alpe. Bereits gespeicherte Daten können erhalten bleiben.

Leere die Verläufe der Zwischenablage und der Bildschirmzeit getrennt. Angeheftete Einträge bleiben erhalten. Lösche sie bei Bedarf einzeln. Was du gerade einfügen kannst, bleibt in der Zwischenablage, bis du etwas anderes kopierst. Eine dafür benötigte Bildkopie kann so lange im Ordner `~/.cache/alpe/clipboard` liegen.

Meldet alpe einen Teilerfolg, prüfe den angezeigten Ordner. Eine Rettungskopie wie `db.corrupt` kann noch den ganzen alten Verlauf enthalten. Gib solche Dateien nicht weiter. Das Löschen in alpe betrifft die aktiven Verlaufsdateien und die zugehörigen Bildkopien. Auf SSDs, in Btrfs-Snapshots und in Sicherungen können Daten erhalten bleiben. [Grenzen beim Löschen](docs/bekannte-grenzen.md#verlauf-löschen)

Unter `~/.config/alpe/` liegen unter anderem `settings.json` für die Oberfläche und `plugin_settings.json` für Erweiterungen. Eigene [Plugins](docs/plugins-anpassen.md) liegen im Unterordner `plugins/`. Bei eigenen XDG-Pfaden können die Orte abweichen. Behandle diese Dateien und Sicherungen vertraulich. Die [Deinstallation](docs/installation.md#entfernen) lässt persönliche Daten im Benutzerverzeichnis bestehen.

Im Systemjournal können auch nach einer Aktualisierung vertrauliche Einträge früherer Versionen stehen. Die [Sicherheitshinweise](SECURITY.md#stand-der-versionen) erläutern, wann du Zugangsdaten wechseln oder ein WLAN neu einrichten solltest.

Diese Angaben betreffen die mitgelieferten Funktionen. Andere Programme und zusätzliche Plugins können eigene Anfragen senden. Ein vollständig netzfreier Betrieb ist nicht zugesichert.
