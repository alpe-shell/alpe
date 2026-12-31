<p><picture>
  <source media="(min-width: 900px)" srcset="docs/zugerberg/de/titel.webp">
  <source media="(max-width: 900px)" srcset="docs/zugerberg/de/titel-mobil.webp">
  <img src="docs/zugerberg/de/titel.webp" width="100%" alt="alpe 1.1 «Zugerberg» vor dem Matterhorn. Beispielansicht des Dashboards mit Uhr, Kalender, Wetter, NBA-Resultaten sowie CPU- und RAM-Auslastung oder, auf schmalen Bildschirmen, das Dock mit der Dohle.">
</picture></p>

alpe ist ein modularer Desktop für Linux.

**[Installieren](docs/installation.md)** · [Paket](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0) · [Galerie](docs/galerie.md) · [EN](README.en.md)

Ein Klick auf die Uhr in der Leiste öffnet dein Dashboard mit Kalender, Wetter und Musik. Die Leiste, das Dock und die einzelnen Module lassen sich an deinen Alltag anpassen.

Vom Hintergrundbild bis zum Sperrbildschirm bestimmst du, wie sich dein Desktop anfühlt.

<sub>Wetter von [Open-Meteo](https://open-meteo.com/) · [NBA-Beispiel im breiten Titelbild](docs/bildernachweis.md#wetter-radar-und-sport) · ESPN ab Werk aus</sub>

## Installation

Du brauchst **CachyOS oder Arch Linux** auf x86_64 mit KDE Plasma 6.8 und KWin unter Wayland. [Voraussetzungen](docs/installation.md#voraussetzungen) · [Zurück zu Plasma](docs/installation.md#zurück-zu-plasma)

<details>
<summary>Vor dem ersten Start, beim Aktualisieren und auf dem Weg zurück</summary>

Zu den Voraussetzungen gehört `kora-icon-theme` aus dem AUR. Lies die [bekannten Grenzen](docs/bekannte-grenzen.md). Vergleiche die SHA-256-Summe des Pakets mit `SHA256SUMS` von der [Release-Seite](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0).

- **Neu hier?** Die Installation allein lässt deinen bisherigen Desktop aktiv. Sichere deine Arbeit. Mit `alpe einrichten --check` siehst du vor dem [ersten Start](docs/installation.md#erster-start), was sich an Sperre und Plugins ändert.
- **Du nutzt bereits alpe?** Lies vor dem [Update auf 1.1.0](docs/installation.md#aktualisieren) die [Sicherheitshinweise](SECURITY.md#stand-der-versionen) zu WLAN-Profilen, Plugins und zur Dateiauswahl. Starte alpe danach mit `alpe restart` neu. Beachte die [Hinweise zur Zwischenablage und Bildschirmzeit](SECURITY.md#zwischenablage-und-bildschirmzeit), wenn du früher vertrauliche Einträge gelöscht hast.
- **Zurück zu Plasma?** `alpe kde aus --jetzt` wechselt die Oberfläche. Beachte die Hinweise zu [Sperre und Kürzeln](docs/installation.md#zurück-zu-plasma).

</details>

## Der Desktop

alpe ersetzt die Leiste und die Arbeitsfläche von KDE Plasma. Du behältst deine Programme. KWin verwaltet weiterhin die Fenster. Im Dock öffnet die Dohle den [Starter](docs/galerie.md#starter). Tippe den Namen eines Programms oder einer Einstellung ein.

![Schmale Leiste, grosse Uhr rechts und Dock am unteren Rand vor einer Berglandschaft](docs/zugerberg/de/desktop.webp)

[Desktop in Originalgrösse](docs/zugerberg/de/desktop.webp) · [Wetterdaten von Open-Meteo](https://open-meteo.com/) · [Bildnachweise](docs/bildernachweis.md)

### Alles auf einen Blick

Ein Punkt im Kalender des [Dashboards](docs/galerie.md#dashboard) markiert Tage mit Terminen oder Aufgaben. Klicke auf ein Datum, um die Einträge zu lesen.

Rechts oben öffnest du das [Kontrollzentrum](docs/galerie.md#kontrollzentrum). Hier wechselst du den Audioausgang oder schaltest den Dunkelmodus ein. Die Auswahl hängt von deinem Gerät ab.

<p align="center"><picture>
  <source media="(min-width: 900px)" srcset="docs/zugerberg/de/kontrollzentrum-tafel.webp">
  <source media="(max-width: 900px)" srcset="docs/zugerberg/de/kontrollzentrum-tafel-mobil.webp">
  <img src="docs/zugerberg/de/kontrollzentrum-tafel.webp" alt="Kontrollzentrum mit Lautstärkeregler, Ausgang Studio, Dunkelmodus und Farbwähler.">
</picture></p>

### Wetter und Radar

Bleibt es am Zugersee trocken? Die [Prognose](docs/galerie.md#wetter) zeigt für jede Stunde, wie wahrscheinlich Regen ist. Auf der [Radarkarte](docs/galerie.md#niederschlagsradar) siehst du die Messungen der letzten Stunde. alpe schätzt, wohin der Niederschlag in der nächsten Stunde zieht.

<p align="center"><picture>
  <source media="(min-width: 900px)" srcset="docs/zugerberg/de/wetter-tafel.webp">
  <source media="(max-width: 900px)" srcset="docs/zugerberg/de/wetter-tafel-mobil.webp">
  <img src="docs/zugerberg/de/wetter-tafel.webp" alt="Stundenprognose für Zug mit Temperaturkurve und Regenwahrscheinlichkeit von 20 bis 23 Uhr.">
</picture></p>

[Quelle: MeteoSchweiz](https://opendatadocs.meteoswiss.ch/general/terms-of-use) · [Open-Meteo](https://open-meteo.com/) · [Daten und Darstellung](docs/bildernachweis.md#wetter-radar-und-sport)

### Musik und Liedtext

Wechsle vom [Cover zum Liedtext](docs/galerie.md#musik). Hat der Text Zeitmarken, folgt die hervorgehobene Zeile der Wiedergabe. Du kannst vorauslesen und zur aktuellen Zeile zurückspringen. Den Player steuerst du über die Linux-Schnittstelle MPRIS.

<p align="center"><picture>
  <source media="(min-width: 900px)" srcset="docs/zugerberg/de/liedtext-tafel.webp">
  <source media="(max-width: 900px)" srcset="docs/zugerberg/de/liedtext-tafel-mobil.webp">
  <img src="docs/zugerberg/de/liedtext-tafel.webp" alt="Liedtext mit der hervorgehobenen Zeile «Der Zug biegt um den Hügel» aus dem Beispiel «Abendzug».">
</picture></p>

### Sport

Wann spielt die Schweizer Eishockey-Nati der Männer? Das [Sport-Plugin](docs/galerie.md#sport) zeigt ihre Länderspiele, wenn Daten vorliegen. Spiele der National League sind derzeit nicht verfügbar. Fussball und NBA von ESPN sind ab Werk ausgeschaltet. [Verfügbarkeit und Grenzen](docs/bekannte-grenzen.md#sport-wetter-und-cover)

## Design und Plugins

Wähle Hintergrundbild, Farben, Schriftgrösse und Position der Leiste. Reduziere Bewegungen oder passe die [Uhr auf dem Sperrbildschirm](docs/galerie.md#sperrbildschirm-gestalten) an.

<p align="center"><picture>
  <source media="(min-width: 900px)" srcset="docs/zugerberg/de/aussehen-tafel.webp">
  <source media="(max-width: 900px)" srcset="docs/zugerberg/de/aussehen-tafel-mobil.webp">
  <img src="docs/zugerberg/de/aussehen-tafel.webp" alt="Helle Darstellung mit Einstellung für den Dunkelmodus und Auswahl der Farben.">
</picture></p>

Unter [Plugins](docs/galerie.md#plugins) kannst du MeteoSchweiz, Radar und Sport einzeln ein- und ausschalten. [Eigene Erweiterungen](docs/plugins-anpassen.md) laufen mit deinen Benutzerrechten. Prüfe fremden Code vor dem Aktivieren.

## Was bleibt auf deinem Rechner?

Du brauchst kein alpe-Konto. Deine Einstellungen liegen in `~/.config/alpe/`. Auch Aufgaben und den Verlauf speichert alpe lokal. Die automatische Ortung und die Online-Suche nach Liedtexten sind ab Werk aus.

Wetter, Ortssuche und Sport fragen externe Dienste direkt an. Sie sehen deine IP-Adresse. Wählst du einen Wetterort, erhält Open-Meteo dessen Koordinaten. Cover kann alpe von der Adresse laden, die dein Player angibt. Dafür fehlt ein eigener Schalter. [Datenschutz und lokale Kontrolle](PRIVACY.md)

## Wo läuft alpe?

1.1.0 «Zugerberg» ist die erste stabile Veröffentlichung von alpe. Für **CachyOS und Arch Linux auf x86_64** mit KDE Plasma 6.8, KWin und Wayland gibt es ein gemeinsames Paket. Für das Radar brauchst du zusätzlich `python-h5py`.

Du kannst zwischen Deutsch (Schweiz) und Englisch wählen. Einige Texte und die Befehle im Terminal bleiben deutsch. [Geräte und bisherige Tests](docs/geraete.md) · [Bekannte Grenzen](docs/bekannte-grenzen.md)

## Hilfe und Mitarbeit

[Aus den Quellen bauen](docs/installation.md#weg-b-aus-den-quellen) · [Fehlerdiagnose](docs/diagnose.md) · [Deinstallation](docs/installation.md#entfernen) · [Änderungsliste](CHANGELOG.md)

Für die lokale Dienstprüfung genügt `alpe doctor dienst`. Das vollständige `alpe doctor` fragt auch bei deaktiviertem Sport-Plugin [Sportdaten](PRIVACY.md#sport) ab.

[Beschreibe einen Fehler](CONTRIBUTING.md#deutsch) mit System und Schritten zum Nachstellen. Entferne persönliche Angaben aus Bildern und Protokollen. Nutze bei Risiken für die Sicherheit den [vertraulichen Meldeweg](SECURITY.md#deutsch). [Entwickeln und testen](docs/entwicklung.md)

## Dank und Lizenzen

alpe ist aus der [Dux Modular Shell](https://github.com/duxlabs-dev/dux-shell) hervorgegangen. Danke an Avenge Media, die Mitwirkenden von [KDE Plasma](https://kde.org/plasma-desktop/), Qt und Quickshell sowie an alle, die Daten, Schriften und Symbole bereitstellen.

Für den Programmcode gilt die [MIT-Lizenz](LICENSE) mit den in [NOTICE](NOTICE) genannten Ausnahmen. Der gebundene Dienst als Ganzes steht unter der [GPLv3](LICENSES/GPL-3.0-only.txt). Für Dohle und Wortmarke wird keine zusätzliche Lizenz erteilt. [Lizenzen im Überblick](docs/lizenzen.md)

[Fotografie von Sam Ferrara, Aufnahmen und Datenquellen](docs/bildernachweis.md)

Entwickelt in der Schweiz.
