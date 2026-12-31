<p><picture>
  <source media="(min-width: 650px)" srcset="zugerberg/de/galerie.webp">
  <source media="(max-width: 650px)" srcset="zugerberg/de/galerie-mobil.webp">
  <img src="zugerberg/de/galerie.webp" width="100%" alt="alpe 1.1 «Zugerberg». Das Matterhorn unter rosafarbenen Wolken.">
</picture></p>

# Galerie

[Zur Startseite](../README.md) · [Installieren](installation.md) · [English](galerie.en.md)

Zwölf Aufnahmen führen vom Desktop über das Dashboard bis zur Vorschau des Sperrbildschirms. Sie entstanden am 27. Dezember 2026 mit einem Beispielprofil für alpe 1.1.0. [Bildnachweise](bildernachweis.md)

[Dashboard](#dashboard) · [Wetter](#wetter) · [Musik](#musik) · [Sport](#sport) · [Erscheinungsbild](#erscheinungsbild)

## Desktop

Die schmale Leiste lässt die Mitte der Arbeitsfläche frei. Links oben siehst du die Uhrzeit und das [Wetter von Open-Meteo](https://open-meteo.com/). Rechts öffnest du das Kontrollzentrum.

![Grosse Uhr rechts, schmale Leiste und Dock vor einer Berglandschaft](zugerberg/de/desktop.webp)

[Desktop in Originalgrösse](zugerberg/de/desktop.webp)

### Starter

Klicke auf die Dohle im Dock. Im Starter findest du Programme, Werkzeuge von alpe und die Suche nach Einstellungen.

![Programmstarter mit Suchfeld, Dateien, KCalc, Konsole und Werkzeugen von alpe](zugerberg/de/starter.webp)

### Dashboard

Die Leiste zeigt jetzt auch die Musiksteuerung. Ein Klick auf die Uhr öffnet das Dashboard. Neben dem Kalender siehst du das [Wetter in Zug](https://open-meteo.com/) und den aktuellen Titel. Du kannst die Karten verschieben.

![Sonntag, 27. Dezember, mit Kalender, bedecktem Himmel, sechs Grad und dem Stück «Abendzug»](zugerberg/de/dashboard.webp)

[Dashboard in Originalgrösse](zugerberg/de/dashboard.webp)

### Wetter

Um acht Uhr abends sind es in Zug sechs Grad. Rechts oben zeigt die Kurve, wie sich die Temperatur bis 23 Uhr entwickelt. Darunter siehst du Sonnenaufgang, Mondlauf, Wind und die Prognose für sieben Tage.

![Wetterkarten für Zug mit Stundenwerten, Tagesverlauf von Sonne und Mond sowie Wochenprognose](zugerberg/de/wetter.webp)

[Open-Meteo](https://open-meteo.com/) · [Quelle: MeteoSchweiz](https://opendatadocs.meteoswiss.ch/general/terms-of-use) · [Daten und Darstellung](bildernachweis.md#wetter-radar-und-sport)

### Niederschlagsradar

Die Zeitleiste führt von den Messbildern der letzten Stunde zur Hochrechnung von alpe. Hier steht der Regler 30 Minuten in der Zukunft. Das Radar braucht `python-h5py`.

![Schweizer Radarkarte mit blauem Niederschlag, der Kennzeichnung «Hochrechnung» und dem Regler bei 20.50 Uhr](zugerberg/de/radar.webp)

[Quelle: MeteoSchweiz](https://opendatadocs.meteoswiss.ch/general/terms-of-use) · [Open-Meteo](https://open-meteo.com/) · [Karte und Berechnung](bildernachweis.md#wetter-radar-und-sport)

## Musik

Auf dem Cover kehrt das Matterhorn aus dem Titelbild wieder. Der Player mpv spielt eine stumme Beispieldatei mit Zeitmarken ab. Welche Tasten aktiv sind, bestimmt der Player.

![Cover mit dem Matterhorn neben Titel, Fortschrittsbalken und Wiedergabetasten für «Abendzug»](zugerberg/de/medien.webp)

### Synchronisierter Liedtext

Drei Sekunden später ist «Liedtext» geöffnet. Die Markierung folgt der Wiedergabe. Der Text entstand für diese Aufnahmen. Die [Online-Suche nach Liedtexten](../PRIVACY.md#musik-und-liedtexte) ist ab Werk ausgeschaltet.

![Im Beispieltext von «Abendzug» ist die Zeile «Der Zug biegt um den Hügel» hervorgehoben](zugerberg/de/liedtext.webp)

### Kontrollzentrum

Im Kontrollzentrum kannst du die Musik leiser stellen oder den Audioausgang wechseln. «Studio» ist der Name des Beispielgeräts. Die verfügbaren Schalter hängen vom Rechner ab.

![Audioausgang Studio bei 42 Prozent neben Dunkelmodus, Farbwähler und «Wach halten»](zugerberg/de/kontrollzentrum.webp)

## Sport

**Beispieldaten.** Die Tageswahl zeigt ein fiktives Spiel mit der Kennzeichnung «Beispielspiel». Für diese Aufnahme wurden keine Live-Daten abgerufen.

![Ausschnitt aus der Tageswahl mit «Nati Eishockey» und «Schweiz, Herren · Beispielspiel»](zugerberg/de/sport-detail.webp)

Das Plugin zeigt Länderspiele der Schweizer Eishockey-Nati der Männer, wenn der Verband Daten liefert. Spiele der National League sind derzeit nicht verfügbar. Die Abfrage von Fussball und NBA bei ESPN ist ab Werk aus. Eine gespeicherte Wahl aus rc.4 bleibt bestehen. ESPN untersagt automatisierte Abfragen. [Verfügbarkeit](bekannte-grenzen.md#sport-wetter-und-cover) · [Datenschutz](../PRIVACY.md#sport)

## Erscheinungsbild

Wähle ein Bild für den Desktop und wechsle zwischen hellem und dunklem Modus. Hier ist «Hell» aktiv.

![Helle Einstellungen mit Bergmotiv, Auswahl für Hell und Dunkel und den Farben von «alpe hell»](zugerberg/de/aussehen.webp)

### Plugins

Im Filter «Aktiviert» siehst du die drei Erweiterungen, die `alpe einrichten` einschaltet. Die im Plugintext erwähnte National League ist derzeit nicht verfügbar. Prüfe den Code, bevor du [weitere Plugins](plugins-anpassen.md) aktivierst.

![Aktivierte Plugins für MeteoSchweiz, Niederschlagsradar und Sport](zugerberg/de/plugins.webp)

### Sperrbildschirm gestalten

Die Einstellungen zeigen eine Vorschau von Uhr und Datum vor deinem Hintergrund. Beachte die [Hinweise zur Sperre](bekannte-grenzen.md#bedienung).

![Vorschau der weissen Uhr über einer abgedunkelten Berglandschaft im Editor für den Sperrbildschirm](zugerberg/de/sperre.webp)

[alpe installieren](installation.md) · [Systeme und Geräte](geraete.md) · [Bildnachweise](bildernachweis.md) · [Zur Startseite](../README.md)
