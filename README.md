<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo/logo/alpe-logo-dunkel.svg">
    <img src="assets/logo/alpe-logo-hell.svg" alt="Alpe «Zugerberg»" width="520">
  </picture>
</p>

# Alpe «Zugerberg»

[![Tests](https://github.com/alpe-shell/alpe/actions/workflows/tests.yml/badge.svg)](https://github.com/alpe-shell/alpe/actions/workflows/tests.yml)
[![Version](https://img.shields.io/github/v/release/alpe-shell/alpe?label=Version)](https://github.com/alpe-shell/alpe/releases)
[![Lizenz: MIT](https://img.shields.io/badge/Lizenz-MIT-blue.svg)](LICENSE)

**Eine Desktop-Shell für Linux, massgeschneidert für die Schweiz.** Wetter von MeteoSchweiz mit
Niederschlagsradar, National League und Nati im Sport-Tab, Schweizer Schreibweise überall – auf
einem KDE-Plasma-PC genauso wie auf einem MacBook mit Asahi Linux.

https://github.com/user-attachments/assets/fdb085bb-e699-43d1-967c-eb4ee050b9e3

> **English:** Alpe is a Linux desktop shell tailored to Switzerland: MeteoSwiss forecasts and
> precipitation radar, Swiss ice hockey and football next to the NBA and Europe's top leagues,
> Swiss German conventions throughout. It runs on KDE Plasma (replacing plasmashell, keeping KWin)
> and on Hyprland, and was built for a CachyOS desktop and an Apple Silicon MacBook running Fedora
> Asahi Remix. Install with one command (below); the interface is in German.

## Installation

```sh
curl -fsSL https://raw.githubusercontent.com/alpe-shell/alpe/main/get.sh | bash
```

Paketbefehle und Eingriffe in die laufende Sitzung macht der Installer nur nach Rückfrage an einem Terminal; ohne
Terminal zeigt er die Befehle nur:

1. prüft Rechner und Sitzung (KDE Plasma oder Hyprland, Arch/CachyOS oder Fedora/Asahi); ist Alpe 1.0 eingerichtet,
   hält er an und nennt den Umzug (mit `~/alpe` als Repository `alpe update` dort, sonst den Paketbefehl und danach
   `alpe umzug --check`),
2. installiert das Paket `alpe-shell` – unter Arch/CachyOS aus dem AUR (mit paru oder yay, sonst mit `makepkg`), unter
   Fedora/Asahi aus dem COPR `alpe-shell/alpe`; das Symbolthema kora kommt als Abhängigkeit mit (ohne paru oder yay
   vorher über `makepkg` aus dem AUR),
3. installiert auf Wunsch kitty und fastfetch (beide im Alpe-Design) und unter KDE die KWin-Effekte für Unschärfe und runde Ecken (Better Blur DX, KDE-Rounded-Corners; aus dem AUR mit paru oder yay),
4. richtet Alpe ein (`alpe einrichten`; unter KDE nach dem Umschalten nochmals, dann setzt es die Tastenkürzel),
   ersetzt unter KDE Plasmas Leiste und Desktop durch Alpe (KWin, Systemeinstellungen und alle KDE-Programme bleiben;
   zurück: `alpe kde aus`) bzw. startet Alpe unter Hyprland über
   `alpe.service` (eine eigene Startzeile der Shell in `~/.config/hypr` wird dafür mit Sicherung auskommentiert),
5. spielt das Alpe-Design ein: Leiste, Dock, Dash, Farben, Effekte, Sperrbildschirm, kitty und fastfetch wie auf den Bildern.

Danach einmal ab- und wieder anmelden. Nur schauen, was geschehen würde:
`curl -fsSL https://raw.githubusercontent.com/alpe-shell/alpe/main/get.sh | bash -s -- --check`

| | KDE-PC | MacBook (Apple Silicon) |
|---|---|---|
| System | CachyOS oder Arch Linux | Fedora Asahi Remix |
| Sitzung | KDE Plasma 6.8 (Wayland), Alpe anstelle von plasmashell | Hyprland |
| Fenster | ohne Titelleisten, an einer Griffleiste ziehen, Ecken und Ränder zum Grössenändern, Einrasten | wie von Hyprland gewohnt |
| Sperrbildschirm | KDE-Sperre im Alpe-Design | Sperre der Shell oder hyprlock, beide in Alpe gestaltet |
| Gerät | Headset-Akku (HyperX, HeadsetControl) | Ladegrenze, Deckel, Tastaturbeleuchtung |

Andere Distributionen mit KDE Plasma oder Hyprland gehen meist auch; die Pakete installiert man dort selbst.

## Was Alpe kann

| Bereich | |
|---|---|
| **Wetter** | Prognose von MeteoSchweiz (amtliche Tagesprognose, Stundenwerte aus ICON-CH), Niederschlagsradar der Schweiz als Film mit eigener Hochrechnung der nächsten Stunde |
| **Sport** | Spiele, Live-Resultate, Tabellen, Bestenlisten und Spieldetails: National League, Super League, Länderspiele der Schweiz im Eishockey und Fussball, Top-5-Ligen mit ihren Cups, Champions und Europa League, NBA. Favoriten mit Mitteilung bei Toren, laufendes Spiel in der Leiste, Streamingdienst je Wettbewerb |
| **Dash** | Übersicht mit Uhr, Kalender, Wetter, Sport und Systemlast; Tabs für Wetter, Radar und Sport; wächst mit, wenn man ein Spiel öffnet |
| **KDE Plasma** | Leiste, Dock, Arbeitsflächen und Fensterliste unter KWin; Fensterregeln, Effekte (runde Ecken, Unschärfe), Tastenkürzel und Dienste direkt in den Einstellungen der Shell |
| **Sperrbildschirm** | frei gestaltbar mit Live-Vorschau (Texte, Bilder, Passwortfeld, Hintergrund); nach der automatischen Anmeldung unter KDE gesperrt, bevor der Desktop erscheint |
| **Einstellungen** | nur, was der Rechner hat; Seiten für Leistung (Speicher von Oberfläche und Dienst), Geräte-Akkus, Wartung |
| **Befehl `alpe`** | `alpe doctor` prüft die Einrichtung, `alpe update` holt die neue Fassung, `alpe design`, `alpe backup`, `alpe ram`, `alpe fastfetch` … – `alpe help` zeigt alle |

## Nach der Installation

```sh
alpe doctor          # ist alles da und richtig eingerichtet?
alpe update          # neue Fassung holen und einspielen
alpe design apply    # das Alpe-Design (wieder) einspielen, mit Sicherung der eigenen Einstellungen
alpe kde aus         # KDE: zurück zu Plasmas eigener Oberfläche (alpe kde ein: wieder Alpe)
alpe entfernen       # Alpe entfernen, KDE bzw. Hyprland wie vorher (--alles: auch Einstellungen von Alpe; Pakete nur gezeigt)
```

Unter KDE haben Fenster keine Titelleiste. Gezogen wird am oberen Fensterrand (Griffleiste), die
Grösse an den Rändern und unteren Ecken; Rechtsklick auf den oberen Rand öffnet das Fenstermenü.

| Kürzel (KDE) | |
|---|---|
| Meta+Q oder Alt+F4 | Fenster schliessen |
| Meta+M | Systemmonitor |
| Meta+Space | Starter |
| Meta+N | Benachrichtigungen |
| Meta+, | Einstellungen |
| Meta+Ziehen | Fenster verschieben (wie in KDE) |

Ändern lassen sich alle in den Einstellungen der Shell (Tastenkürzel).

Das Wetter folgt dem Standort; einen festen Ort und die Sport-Favoriten stellt man in den Einstellungen
ein (Zeit & Wetter, Sport).

`alpe entfernen` schaltet Alpe aus (`alpe.service` startet nicht mehr mit der Sitzung), stellt unter KDE den Zustand
von vor `alpe kde ein` wieder her (in der Regel Plasmas Oberfläche; war Plasmas Oberfläche schon vorher abgeschaltet,
startet die Shell von vorher), dazu Titelleisten und Sperrbildschirm. Die Einstellungen der Shell von vor dem Design
(`settings.json`, `plugin_settings.json`, `session.json`) spielt es nach `~/.config/alpe` bzw. `~/.local/state/alpe`
zurück, aber nur aus der ältesten Sicherung, die `alpe design apply` mit einer Marke versehen hat (seit 1.1), und nur,
wenn keine ältere Sicherung ohne Marke vorliegt – sonst nennt es auch für sie nur den Handgriff; die bisherige Fassung
bleibt daneben als `….vor-entfernen-<Zeit>.alpe-backup`. Aus einer Sicherung ohne Marke (etwa von Alpe 1.0) spielt es
nichts zurück und nennt ohne `--alles` je Datei den Handgriff (auf einem von 1.0 umgezogenen Konto kommt darum nichts
von selbst zurück). Unter Hyprland nimmt es zuerst zurück, was `alpe einrichten`
angelegt hat (die Zeilen in `hyprland.lua` und die unveränderten Dateien unter `~/.config/hypr/alpe`); Startzeilen, die
`get.sh` auskommentiert hat, nennt es nur, samt dem Weg zurück (`get.sh --zurueck-start`), auch mit `--check`. Die
Einstellungen von DMS fasst es nie an, auch nicht mit `--alles`; Plugins von Alpe 1.0 dort nennt es nur.
`~/.config/alpe` bleibt.
`alpe entfernen --alles` nimmt dazu `~/.config/alpe`, `~/.local/state/alpe` und `~/.cache/alpe` und die Einstellungen
von kitty und fastfetch (soweit sie erst mit Alpe kamen); ein Repository von Alpe nur, wenn man `alpe entfernen --alles`
aus ihm selbst aufruft – aus einer Installation (Paket oder `get.sh --aus-quelle`) nie, dann bleibt `~/alpe`.
Sicherungen bleiben liegen. Pakete entfernt es nie: Das Paket `alpe-shell` (mit der Shell selbst) und die
Pakete, die der Installer selbst installiert hat, zeigt es nur an und nennt den Befehl dazu. Mit `--check` nur
schauen.

## Das Design

`design/` enthält das Aussehen, mit dem Alpe ausgeliefert wird – eines, unter KDE aufgenommen, das auch unter
Hyprland gilt.
Wer sein eigenes Aussehen weitergeben will, nimmt es mit `alpe design export` auf: Übernommen wird,
was man sieht; Wetterort, Favoriten, Bildschirmnamen, eigene Befehle und Pfade bleiben draussen, und
Bilder kommen nur mit, wenn man sie als eigene bestätigt. Einzelheiten in [design/README.md](design/README.md).

## Aufbau

Alpe ist aus der Dux Modular Shell (DMS) hervorgegangen; Herkunft und Lizenz des Ursprungs stehen in
[NOTICE](NOTICE). Seit 1.1 enthält das Repository die ganze Shell; das Paket `alpe-shell` bringt Oberfläche, Dienst,
Plugins, Design und Werkzeuge mit. Im Repository:

- `shell/` – die Oberfläche (Quickshell/QML), darunter die KWin-Unterstützung,
- `core/` – der Hintergrunddienst `alpe-dienst` (Go),
- `plugins/` – Wetter (MeteoSchweiz), Radar, Sport und Claude Code Usage,
- `design/`, `lockscreen/`, `assets/` – das ausgelieferte Aussehen, die Sperre (das Paket für KDEs Sperrbildschirm und
  die Vorlage `hyprlock.conf`), Logos,
- `tools/` – der Befehl `alpe` und seine Werkzeuge (Einrichten, Umzug von 1.0, Entfernen),
- `Makefile` – Bau und Installation (so bauen auch PKGBUILD und Spec),
- `get.sh` – die Installation; `bootstrap.sh` und `install.sh` – nur noch der Übergang von Alpe 1.0,
- `packaging/` – die Paketdateien für Arch (PKGBUILD) und Fedora (Spec, dazu quickshell, matugen und kora für das
  COPR), die Unit und die Desktop-Dateien,
- `tests/`, `entwicklung/` – Prüfungen (auch auf GitHub bei jedem Push) und Testumgebungen.

Wie die Teile arbeiten, steht in [docs/technik.md](docs/technik.md). Plugins von Alpe 1.0 für 1.1 anpassen:
[docs/plugins-anpassen.md](docs/plugins-anpassen.md). Startet die Leiste nach einem Update von Qt nicht mehr:
[docs/nach-qt-update.md](docs/nach-qt-update.md).

## Fehler melden, mitmachen

Fehler und Wünsche bitte als [Issue](https://github.com/alpe-shell/alpe/issues), am besten mit der
Ausgabe von `alpe doctor`. Vor einem Pull Request `alpe test` laufen lassen.

## Datenquellen

- **MeteoSchweiz** (Bundesamt für Meteorologie und Klimatologie): Prognosen und Radar aus Open Government
  Data. Quelle: MeteoSchweiz. Ortsangaben über data.geo.admin.ch (swisstopo).
- **Open-Meteo** (CC BY 4.0): Stundenwerte des Modells ICON-CH.
- **ESPN**: Spiele, Tabellen und Statistiken über die öffentlich erreichbare, aber nicht dokumentierte
  Schnittstelle der ESPN-Webseiten. Alpe hat keine Verbindung zu ESPN; die Schnittstelle kann sich
  jederzeit ändern.
- **Swiss Ice Hockey Federation**: National League und Nati. **TheSportsDB**: Logos der National League.

Die Daten gehören ihren Anbietern und sind für den persönlichen Gebrauch auf dem eigenen Desktop gedacht.

## Dank und Lizenz

Alpe baut auf der [Dux Modular Shell](https://github.com/duxlabs-dev/dux-shell) (MIT, © 2025 Avenge
Media LLC) und [Quickshell](https://quickshell.org) auf. Die Schriften des Sperrbildschirms (Alfa Slab One,
JetBrains Mono) stehen unter der SIL Open Font License.

Alpe selbst steht unter der [MIT-Lizenz](LICENSE); der gebaute Hintergrunddienst `alpe-dienst` enthält ein Modul unter
der GPL-3.0 und wird darum als Ganzes unter deren Bedingungen weitergegeben (siehe [NOTICE](NOTICE)). Gemacht in der
Schweiz.
