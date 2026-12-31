<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/bilder/de/titel-dunkel.webp">
  <img src="docs/bilder/de/titel-hell.webp" width="100%" alt="alpe 1.1 «Zugerberg» für KDE Plasma und Wayland mit Dohle, Schriftzug und Kontrollzentrum">
</picture></p>

# alpe 1.1 «Zugerberg»

**Der Schweizer Desktop für Linux.**

alpe ersetzt die Leiste und den Desktop von KDE Plasma durch eine schmale Leiste, ein Dock und ein Dashboard mit Kalender, Wetter und Sport. KWin verwaltet deine Fenster weiter. Du behältst deine Programme und deine Linux-Distribution. Ein alpe-Konto brauchst du nicht.

Deutsch · [English](README.en.md)

> **alpe 1.1.0 ist die erste stabile öffentliche Fassung.** Sie unterstützt CachyOS und Arch Linux auf x86_64 mit KDE Plasma 6.8 und KWin unter Wayland.

**[1.1.0 herunterladen](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0)** · [Installation](docs/installation.md) · [Funktionen](#der-desktop) · [Systeme und Geräte](docs/geraete.md) · [Bekannte Grenzen](docs/bekannte-grenzen.md)

## Der Desktop

Die folgenden Aufnahmen zeigen rc.1 mit einem Beispielprofil. Einige Voreinstellungen haben sich seitdem geändert, besonders bei [Sport](#sport).

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/bilder/de/desktop.webp">
  <img src="docs/bilder/desktop.webp" width="100%" alt="Berglandschaft mit der Leiste am oberen und dem Dock am unteren Rand">
</picture></p>

Links in der Leiste stehen Uhrzeit, Wetter und Musik, rechts Mikrofon, Mitteilungen und System. Die Mitte bleibt frei. Ein kurzer Strich im Dock zeigt, welche Programme offen sind.

Die Dohle im Dock öffnet den Starter. Er findet Programme und einzelne Einstellungen, während du tippst.

<p><img src="docs/bilder/de/starter.webp" width="100%" alt="Starter mit der Suche nach «datei»: das Programm Dateien und mehrere passende Einstellungen"></p>

## Dashboard

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/bilder/de/dashboard-dunkel.webp">
  <img src="docs/bilder/de/dashboard-hell.webp" width="100%" alt="Dashboard mit Uhr, Monatskalender, aktuellem Wetter, Spielresultaten und Auslastung von Prozessor und Arbeitsspeicher">
</picture></p>

Ein Klick auf die Uhr öffnet das Dashboard. Punkte im Kalender stehen für Termine und Aufgaben, ein Klick auf das Datum zeigt sie. Die Karten ordnest du selbst an. Die NBA-Resultate auf dem Bild stammen vom 22. Dezember. In einem neuen Profil ist [ESPN](#sport) ausgeschaltet.

## Kontrollzentrum

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/bilder/de/kontrollzentrum-dunkel.webp">
  <img src="docs/bilder/de/kontrollzentrum-hell.webp" width="100%" alt="Kontrollzentrum mit Reglern für Helligkeit und Lautstärke sowie Netzwerk, Lautsprecher, Mikrofon, Energieprofil und VPN">
</picture></p>

Helligkeit, Ton, Netzwerk, Energieprofil und VPN liegen auf einer Fläche. Welche Schalter erscheinen, hängt von deinem Gerät ab.

## Wetter und Radar

<p><img src="docs/bilder/de/wetter.webp" width="100%" alt="Wetteransicht für Bern mit Stundenverlauf, Niederschlag, Sonne, Mond, Wind und Prognose für sieben Tage"></p>

Die Lokalprognose kommt von MeteoSchweiz, ergänzt durch [Open-Meteo](https://open-meteo.com/) ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). Fehlt ein Wert, bleibt die Kurve an dieser Stelle offen.

<p><img src="docs/bilder/de/radar.webp" width="100%" alt="Niederschlagsradar von MeteoSchweiz mit Landesgrenze, Seen, Städten und Zeitleiste"></p>

Das Radar zeigt den Niederschlag der letzten Stunden. Den Ausblick auf die nächste Stunde rechnet alpe selbst aus den Bildern von MeteoSchweiz.

## Sport

Das mitgelieferte Sport-Plugin zeigt bei verfügbaren Daten die Länderspiele der Schweizer Männer im Eishockey. Die Abfragen für Fussball und NBA bei ESPN sind seit rc.4 standardmässig ausgeschaltet. Eine in rc.4 gespeicherte Wahl bleibt bestehen. Die Einstellung heisst «Fussball und NBA von ESPN».

Warum ab Werk aus? Die Schnittstelle von ESPN ist nicht dokumentiert, und die Bedingungen von ESPN untersagen Abfragen durch Programme. Eingeschaltet fragt alpe direkt bei ESPN an, und ESPN sieht deine IP-Adresse. Die Daten können jederzeit ausfallen.

Die National League fehlt derzeit. Der Eishockeyverband hat den öffentlichen Zugang zu seinen Daten geschlossen.

## Musik und Liedtext

<p><img src="docs/bilder/de/musik.webp" width="100%" alt="Medienansicht mit einem erfundenen Lied: links der Liedtext mit hervorgehobener Zeile, rechts die Wiedergabe"></p>

alpe steuert Player, die MPRIS unterstützen. Liegt ein zeitlich abgestimmter Liedtext vor, läuft die aktuelle Zeile mit. Du kannst vorauslesen und danach zur aktuellen Stelle zurückkehren.

## Dein Desktop

<p><img src="docs/bilder/de/hell-dunkel.webp" width="100%" alt="Einstellungen für Hintergrundbild und Farben, links in der hellen und rechts in der dunklen Ansicht"></p>

Über die Suche findest du die passende Einstellung für helle oder dunkle Farben, die Position der Leiste, grössere Schrift und weniger Bewegung. Die Oberfläche spricht Deutsch in Schweizer Schreibweise und Englisch.

<p><img src="docs/bilder/de/sperrbildschirm.webp" width="100%" alt="Sperrbildschirm mit grosser Uhr, Datum und Passwortfeld vor der weichgezeichneten Berglandschaft"></p>

Auch den Sperrbildschirm gestaltest du in den Einstellungen.

## Datenschutz

Einstellungen, Aufgaben und Verlauf bleiben auf deinem Gerät.

Für Wetter, Radar, Sport und die Ortssuche fragt alpe externe Anbieter direkt an, vor allem MeteoSchweiz, Open-Meteo, OpenStreetMap und den Schweizer Eishockeyverband. Sie sehen dabei deine IP-Adresse. Die Ortung, die Liedtextsuche im Netz und die Sportdaten von ESPN sind ausgeschaltet, bis du sie einschaltest. Cover lädt alpe von der Adresse, die dein Player nennt. Einen Schalter dafür gibt es noch nicht.

Welche Daten wohin gehen und was du abschalten kannst, steht unter [Datenschutz und lokale Kontrolle](PRIVACY.md).

## Voraussetzungen

- CachyOS oder Arch Linux auf x86_64
- KDE Plasma 6.8 mit KWin unter Wayland
- Das Symbolthema `kora-icon-theme` und die [weiteren Abhängigkeiten](docs/installation.md#voraussetzungen)

### Was bereits erprobt ist

Auf einem **PC mit CachyOS und NVIDIA-Grafik** lief rc.3 im Alltag.

Auf einem **MacBook Air M2** mit Fedora Asahi Remix 45 und Hyprland kam ein selbst gebautes RPM von rc.3 zum Einsatz. Sperre und Verhalten beim Zuklappen waren lokal angepasst. Anmeldung, Sperren und Standby funktionierten. Nach einem Systemupdate funktionierten die Anmeldung und die Sperre beim Start erneut. Die vollständige Prüfung von Sperre und Standby wurde danach nicht wiederholt.

Die Installation von 1.1.0, die Aktualisierung und der Rückweg zu rc.4 wurden in einer virtuellen Maschine mit KDE Plasma geprüft. Der Versuch am MacBook war experimentell. Fedora, Hyprland und ARM64 sind für 1.1.0 nicht freigegeben. Die [Geräteübersicht](docs/geraete.md) zeigt, was auf welchem System geprüft ist.

## Installation und erste Schritte

[Lade das Arch-Paket für x86_64 und `SHA256SUMS` herunter](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0). Die [Installationsanleitung](docs/installation.md) erklärt die Prüfung der Dateien, die Voraussetzungen und den Bau aus dem Quellarchiv mit dem [PKGBUILD](packaging/arch/PKGBUILD).

**Von rc.1 bis rc.4** kannst du [direkt aktualisieren](docs/installation.md#aktualisieren). Lies zuerst die [Hinweise zu WLAN-Profilen, früheren Protokollen, Druckaufträgen und Plugins](SECURITY.md#stand-der-versionen). Für die Fehlerdiagnose gibt es einen [Rückweg zu rc.4](docs/rc4.md).

So gehst du bei einer Neuinstallation vor.

1. Du installierst `kora-icon-theme` aus dem AUR und danach das alpe-Paket mit `pacman`. An deinem Desktop ändert sich noch nichts. Für das Radar brauchst du zusätzlich `python-h5py`.
2. `alpe einrichten --check` zeigt die geplanten Änderungen. `alpe einrichten` aktiviert Wetter, Radar und Sport und richtet unter anderem die Sperre und die Titelleisten unter KDE ein.
3. `alpe kde ein --jetzt` ersetzt Leiste und Desktop von Plasma durch alpe.
4. Wenn du das mitgelieferte Design möchtest, spielt `alpe design apply` es nach einer Sicherung ein. Sobald alpe läuft, setzt ein zweites `alpe einrichten` die Tastenkürzel.
5. In den Einstellungen wählst du unter «Wetter» deinen Ort. Vorher ruft alpe kein Wetter ab.

## Aktualisieren, zurückkehren, entfernen

| Vorhaben | Befehl |
|---|---|
| Von rc.1 bis rc.4 auf 1.1.0 aktualisieren | [Paket einspielen](docs/installation.md#aktualisieren), dann `alpe restart` |
| Zurück zu Plasma, alpe bleibt installiert | `alpe kde aus --jetzt` |
| Ansehen, was beim Entfernen geschieht | `alpe entfernen --check` |
| Entfernen | zuerst `alpe entfernen`, dann das Paket |
| Dienst und Speicher prüfen | [`alpe doctor dienst` und `alpe ram`](docs/diagnose.md) |

`alpe entfernen` geht seit rc.2 auch auf einer Textkonsole oder über SSH. In rc.1 bleibt Plasma dort danach ausgeschaltet. Dann hilft `alpe kde aus --jetzt`, solange das Paket noch installiert ist.

## Bekannte Grenzen

- Bei der Erprobung von rc.3 blieben Standby auf dem PC, externe Bildschirme am MacBook, Akkulaufzeit und Bildschirmleser offen.
- Plugins der Dux Modular Shell brauchen meist eine [Anpassung](docs/plugins-anpassen.md).
- Die englische Oberfläche enthält noch deutsche Texte, etwa in Sport und Radar, in den Einstellungen und auf dem Sperrbildschirm.
- Nach einer automatischen Anmeldung sperrt das Design den Bildschirm einmal. Die Option heisst «Nach der Anmeldung sperren».
- Bei sehr grosser Schrift fehlen im Systemmonitor Spalten.
- Bildschirme ordnest du weiterhin in den Systemeinstellungen von Plasma an.

[Fehlerdiagnose](docs/diagnose.md) · [Bekannte Grenzen](docs/bekannte-grenzen.md)

Die vollständige Prüfung mit `alpe doctor` ruft auch bei deaktiviertem Sport-Plugin die [Sportquellen](PRIVACY.md#sport) ab. Das mitgelieferte Plugin fragt ESPN nur ab, wenn du es eingeschaltet hast.

## Technik und Mitarbeit

Die Oberfläche ist in QML geschrieben und läuft mit Qt 6 und Quickshell. Ein Dienst in Go verbindet sie mit dem System. Wetter, Radar und Sport sind Plugins mit Python.

[Oberfläche](shell/) · [Dienst](core/) · [Plugins](plugins/) · [Design](design/kde/) · [Änderungen](CHANGELOG.md)

[Entwickeln und testen](docs/entwicklung.md) · [Fehler melden oder mitwirken](CONTRIBUTING.md#deutsch) · [Sicherheitsprobleme vertraulich melden](SECURITY.md#deutsch)

## Herkunft und Lizenzen

alpe ist aus der [Dux Modular Shell](https://github.com/duxlabs-dev/dux-shell) entstanden und baut auf [Quickshell](https://quickshell.org/), Qt und [KDE Plasma](https://kde.org/plasma-desktop/) auf. Danke an Avenge Media, an alle Mitwirkenden dieser Projekte, an MeteoSchweiz und Open-Meteo und an die Urheber der Schriften, Klänge und [Kora-Symbole](docs/kora/). Die Radarkarte nutzt Natural Earth.

Der alpe-Programmcode steht unter der [MIT-Lizenz](LICENSE), ausgenommen die in NOTICE anders bezeichneten Teile, der gebundene Dienst als Ganzes unter der [GPLv3](LICENSES/GPL-3.0-only.txt). [NOTICE](NOTICE) nennt die fremden Bestandteile, die CC0-Landschaft und die Rechte an der Dohle. Für die Dohle wird keine zusätzliche Lizenz erteilt. [Lizenzen im Überblick](docs/lizenzen.md)

<sub>Die Bilder sind echte Aufnahmen von alpe 1.1.0-rc.1 in einer virtuellen Maschine vom 22. und 23. Dezember 2026. Titelbild sowie Hell/Dunkel sind aus solchen Aufnahmen zusammengesetzt. Das Profil «alpe», Termine, Dateien und Musik sind Beispiele. Wetteransicht, Radar und Spielresultate stammen vom 22. Dezember, der Ort Bern ist ein Beispiel. Die gezeigten NBA-Resultate stammen von ESPN. Der Abruf ist seit rc.4 standardmässig ausgeschaltet. Für die Aufnahmen wurden Teamlogos gesperrt, darum stehen Kürzel an ihrer Stelle.</sub>
