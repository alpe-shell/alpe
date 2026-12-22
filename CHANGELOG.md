# Änderungen · Changes

[Deutsch](#deutsch) · [English](#english)

## Deutsch

### 1.1.0-rc.1 «Zugerberg» · 23. Dezember 2026

Release Candidate, noch keine stabile Fassung.

- **Ein Paket.** Oberfläche, Hintergrunddienst und Plugins kommen zusammen in `alpe-shell`. Eine installierte Dux Modular Shell braucht es nicht mehr. Der Dienst heisst `alpe-dienst` und startet über `alpe.service`.
- **Umschalten und zurück.** `alpe kde ein` ersetzt Leiste und Desktop von Plasma, `alpe kde aus` stellt sie wieder her. Solange alpe die Oberfläche stellt, hält `pacman` das Entfernen des Pakets an.
- **Netz nach deiner Wahl.** Ein neues Profil fragt kein Wetter ab, bis ein Ort gewählt ist. Ortung, Ortung über die IP-Adresse und Liedtextsuche im Netz sind aus. Eine früher gespeicherte Wahl gilt weiter.
- **Weniger Arbeit im Hintergrund.** Sport fragt nach Spielplan statt in festem Takt und wartet nach Fehlern länger. Bei gesperrtem Bildschirm fragt es nur, wenn Mitteilungen gewünscht sind.
- **Wetter und Radar.** Prognose von MeteoSchweiz, ergänzt durch Open-Meteo. Fehlende Werte bleiben als Lücke sichtbar.
- **Bedienung.** Kalender, Medien, Wetter, Einstellungen und Leiste sind für schmale Fenster, grosse Schrift und Tastatur überarbeitet.
- **Umzug von 1.0.** `alpe umzug` ist enthalten, in rc.1 aber experimentell. Plugins von Dritten brauchen eine [Anpassung](docs/plugins-anpassen.md).

Offene Punkte: [Bekannte Grenzen](docs/bekannte-grenzen.md).

## English

### 1.1.0-rc.1 «Zugerberg» · 23 December 2026

Release candidate, not a stable release yet.

- **One package.** The interface, background service and plugins come together in `alpe-shell`. Dux Modular Shell no longer needs to be installed. The service is called `alpe-dienst` and starts through `alpe.service`.
- **Switching, and back.** `alpe kde ein` replaces Plasma’s panel and desktop, and `alpe kde aus` restores them. While alpe provides the desktop, `pacman` stops the package from being removed.
- **Online access is your choice.** A new profile requests no weather until a place is chosen. Location, IP-based location and online lyrics search are off. Choices saved earlier stay in effect.
- **Less background work.** Sport follows the fixture list instead of a fixed interval and waits longer after errors. While the screen is locked, it makes requests only if notifications are wanted.
- **Weather and radar.** MeteoSwiss forecasts with additional data from Open-Meteo. Missing readings stay visible as gaps.
- **Everyday use.** Calendar, media, weather, settings and the bar have been reworked for narrow windows, large text and the keyboard.
- **Moving from 1.0.** `alpe umzug` is included but experimental in rc.1. Third-party plugins need [changes](docs/plugins-anpassen.md) (in German).

Open points: [Known limitations](docs/bekannte-grenzen.md#english).
