# alpe 1.1.0-rc.4 installieren

[Übersicht](../README.md) · [English](installation.en.md) · [Systeme und Geräte](geraete.md) · [Fehlerdiagnose](diagnose.md) · [Bekannte Grenzen](bekannte-grenzen.md)

Für **CachyOS und Arch Linux auf x86_64 mit KDE Plasma 6.8, KWin und Wayland**. rc.4 ist eine Vorabversion. Sichere deine Daten und halte einen Weg zurück zu Plasma bereit.

| Wo stehst du? | So geht es weiter |
|---|---|
| Noch kein alpe | [Voraussetzungen](#voraussetzungen), [Arch-Paket](#weg-a-fertiges-paket), dann [erster Start](#erster-start) |
| alpe 1.1.0-rc.1, rc.2 oder rc.3 | [Aktualisieren](#aktualisieren). Deine Einrichtung bleibt bestehen. |
| alpe 1.0 | Zuerst den [experimentellen Umzug](#wechsel-von-alpe-10-experimentell) lesen. Der erste Start ist hier anders. |
| Zurück zur gewohnten Oberfläche | [Zu Plasma wechseln](#zurück-zu-plasma) oder [alpe entfernen](#entfernen) |
| Leiste oder Dock fehlen | [Hilfe beim Start](#wenn-etwas-schiefgeht) |

Die [Erprobung am MacBook Air M2](geraete.md#macbook-air-m2-experimentell) beruhte auf einem selbst gebauten RPM von rc.3 und lokalen Anpassungen. Für Fedora, Hyprland und ARM64 gibt es in rc.4 keinen freigegebenen Installationsweg. Das mitgelieferte Design setzt KDE-Werkzeuge voraus.

Führe die Befehle im Terminal in fish oder Bash **einzeln** aus. Lies die Meldungen und halte bei Fehlern an. Die Befehle von alpe laufen immer unter deinem eigenen Konto, ohne `sudo`.

## Voraussetzungen

KDE muss seine Sitzung über systemd starten. Das ist die Voreinstellung. Aktualisiere zuerst das ganze System. Ist ein Neustart nötig, erledige ihn vor dem Wechsel der Oberfläche.

```sh
sudo pacman -Syu
```

Das Pflichtpaket [`kora-icon-theme`](https://aur.archlinux.org/packages/kora-icon-theme) kommt aus dem AUR. Prüfe die Bauanleitung vor dem Bau. Mit bereits eingerichtetem `paru` geht das so.

```sh
paru -S kora-icon-theme
```

`pacman` löst die weiteren Abhängigkeiten aus den eingerichteten Paketquellen auf. Dazu gehören `quickshell` ab 0.3.2, `qt6-base`, `qt6-declarative`, `qt6-multimedia`, `qt6-svg`, `accountsservice`, `python`, `matugen` ab 4.1, `bubblewrap`, `wireplumber`, `breeze-icons`, `hicolor-icon-theme` und `sound-theme-freedesktop`. Die vollständigen Listen stehen im [PKGBUILD](../packaging/arch/PKGBUILD). Fehlt ein Pflichtpaket, kläre die Ursache vor der Installation.

**Optional** ist `python-h5py` für das Niederschlagsradar. `ffmpeg` erzeugt für die Sperre ein Standbild aus einem Video.

```sh
sudo pacman -S --needed python-h5py ffmpeg
```

## Weg A: fertiges Paket

1. Öffne die [Downloads von rc.4](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0-rc.4). Lade `alpe-shell-1.1.0rc4-1-x86_64.pkg.tar.zst` und `SHA256SUMS` in einen neuen, leeren Ordner.
2. Öffne dort ein Terminal. Prüfe genau den Eintrag für das Paket.

```sh
awk '$2 == "alpe-shell-1.1.0rc4-1-x86_64.pkg.tar.zst"' SHA256SUMS | sha256sum --check --strict -
```

Nur bei **`alpe-shell-1.1.0rc4-1-x86_64.pkg.tar.zst: OK`** und fehlerfreier Prüfung weitergehen. Fehlt der Eintrag oder stimmt die Summe nicht, halte an und kontrolliere Version und Download. Die Summe prüft die Datei gegen die veröffentlichte Liste. rc.4 ist nicht signiert.

```sh
sudo pacman -U ./alpe-shell-1.1.0rc4-1-x86_64.pkg.tar.zst
pacman -Q alpe-shell
```

Erwartet wird `alpe-shell 1.1.0rc4-1`. Das ist die Paketbezeichnung für `1.1.0-rc.4`. Die Installation allein schaltet deinen Desktop nicht um. Weiter mit [erster Start](#erster-start), [Aktualisieren](#aktualisieren) oder [Umzug](#wechsel-von-alpe-10-experimentell).

## Weg B: aus den Quellen

Wähle **eine** der beiden Varianten. Du brauchst die obigen Voraussetzungen, `base-devel`, `git`, `go` und `make`. Die benötigte Go-Version steht in [go.mod](../core/go.mod). Starte `makepkg` als normaler Benutzer. Es kann für Abhängigkeiten und Installation nach Berechtigungen fragen.

```sh
sudo pacman -S --needed base-devel git go make
```

### Mit dem Quellarchiv

Lade aus den [Dateien von rc.4](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0-rc.4) das Archiv `alpe-shell-1.1.0-rc.4.tar.gz` und `SHA256SUMS` herunter. Speichere dazu die [Bauanleitung von rc.4](https://raw.githubusercontent.com/alpe-shell/alpe/v1.1.0-rc.4/packaging/arch/PKGBUILD) als `PKGBUILD` im selben, sonst leeren Ordner. Den automatisch erzeugten «Source code»-Archiven von GitHub fehlen die Go-Module.

```sh
awk '$2 == "alpe-shell-1.1.0-rc.4.tar.gz"' SHA256SUMS | sha256sum --check --strict -
```

Warte auf **`alpe-shell-1.1.0-rc.4.tar.gz: OK`** und prüfe das `PKGBUILD`. Seine Prüfsumme steht auf `SKIP`. Es prüft das Archiv also nicht selbst. Lass die geprüfte Datei beim Bau in diesem Ordner.

```sh
makepkg --syncdeps --install
```

### Mit dem Repository

Beginne in einem Ordner, der noch kein Verzeichnis `alpe` enthält. `make dist` nimmt den eingecheckten Stand von `HEAD` und kann Go-Module aus dem Netz laden. Die Go-Version kann das erzeugte Archiv beeinflussen.

```sh
git clone --branch v1.1.0-rc.4 --single-branch https://github.com/alpe-shell/alpe.git
cd alpe
make dist
cp build/alpe-shell-1.1.0-rc.4.tar.gz packaging/arch/
cd packaging/arch
makepkg --syncdeps --install
```

## Erster Start

Nur für eine Neuinstallation. Speichere offene Arbeiten und öffne in deiner Plasma-Sitzung ein Terminal. Lass es offen, bis die Leiste läuft.

```sh
alpe einrichten --check
```

Lies die Vorschau. Wird eine ältere Einrichtung erkannt, prüfe zuerst den [Umzug](#wechsel-von-alpe-10-experimentell). Sonst richte dein Konto ein und schalte danach um.

```sh
alpe einrichten
alpe kde ein --jetzt
```

- `alpe einrichten` aktiviert Wetter, Radar und Sport. Es kann auch die Sperre, Titelleisten, fastfetch und die Kopfleiste von Proton VPN anpassen. Einzelheiten zu den [Netzabfragen](../PRIVACY.md).
- `alpe kde ein --jetzt` ersetzt die Leiste und den Desktop von Plasma sofort und ab der nächsten Anmeldung. KWin und deine Programme bleiben. Fehlt die Oberfläche, geh [zurück zu Plasma](#zurück-zu-plasma).
- **Optional** übernimmt `alpe design apply` nach Rückfrage im Terminal das gezeigte Design. Dabei sichert alpe bestehende Einstellungen unter `~/.config/alpe/design-sicherung/` und kann eigene Farben, Tastenkürzel und Programmeinstellungen ändern. Überspringe diesen Schritt, wenn du deine Gestaltung behalten willst.

Sobald alpe läuft, setzt ein erneutes Einrichten die vorgesehenen Tastenkürzel, darunter `Meta+Q` zum Schliessen eines Fensters und `Meta+M` für den Systemmonitor.

```sh
alpe einrichten
alpe version --short
alpe doctor dienst
```

Die Ausgabe sollte `1.1.0-rc.4` nennen und der Dienst sollte laufen. Wähle unter «Wetter» deinen Ort. Nach einer automatischen Anmeldung sperrt das Design den Bildschirm einmal. Prüfe die Einstellung «Nach der Anmeldung sperren», bevor du dich abmeldest.

## Aktualisieren

**Von rc.1, rc.2 oder rc.3** kannst du direkt auf rc.4 wechseln. Wer von rc.1 kommt, liest zuerst den [Hinweis zu früheren Journaleinträgen](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0-rc.2). Ein Update entfernt alte Einträge nicht. Lies vor dem Update auch die [Sicherheitshinweise](../SECURITY.md#stand-der-versionen). Bei einigen älteren Einstellungen sind weitere Schritte nötig.

Sichere deine Daten. Spiele das geprüfte Paket über [Weg A](#weg-a-fertiges-paket) oder [Weg B](#weg-b-aus-den-quellen) ein. Starte in der laufenden Plasma-Sitzung danach nur alpe neu.

```sh
alpe restart
alpe version --short
alpe doctor dienst
```

Erst der Neustart übernimmt den neuen Dienst und die Oberfläche. Leiste und Dock verschwinden kurz, die Programme bleiben offen. Deine Einstellungen bleiben erhalten. Du brauchst weder die Einrichtung noch das Design erneut einzuspielen.

Fussball und NBA von ESPN sind nach dem Aktualisieren aus. Deine Ligen und Favoriten bleiben gespeichert. Wieder einschalten: «Einstellungen → Sport» → «Fussball und NBA von ESPN». Was dann übertragen wird, steht im [Datenschutz](../PRIVACY.md#sport).

## Wechsel von alpe 1.0 (experimentell)

1. **Sichere dein vollständiges Home-Verzeichnis auf ein anderes Laufwerk.** Prüfe, ob du die Daten zurückspielen kannst. `alpe backup` erfasst ausgewählte Einstellungen. Es lässt unter anderem die Design- und Umzugssicherungen aus.
2. Installiere das Paket von 1.1 nach [Weg A](#weg-a-fertiges-paket) oder [Weg B](#weg-b-aus-den-quellen). Lass die Pakete von 1.0 installiert. Überspringe «Erster Start». `alpe` allein kann noch auf 1.0 zeigen, deshalb gilt hier der volle Pfad.
3. Lies den Probelauf bis zum Ende. Er verändert nichts. Auch ein erfolgreicher Aufruf kann auf ein Hindernis hinweisen.

```sh
/usr/bin/alpe umzug --check
```

Kläre zuerst, ob ein Paket fehlt, ein ungeeigneter Verweis vorliegt oder bereits ein Umzug läuft. Erscheint «DMS erkannt» oder «Keine Einrichtung von Alpe 1.0 gefunden», prüfe deine Ausgangslage. Fahre nur mit einer erkannten 1.0-Einrichtung fort.

```sh
/usr/bin/alpe umzug
```

Das Protokoll `protokoll.json` und das Archiv `sicherung.tar.gz` liegen normalerweise unter `~/.config/alpe/umzug-1.1/`. Nach einer Rückkehr zu 1.0 legt ein neuer Umzug darin einen eigenen Unterordner an. Bewahre diesen Ordner privat auf. Bei «wartet» oder «angehalten» behebe die gemeldete Ursache und wiederhole denselben Befehl. Der Umzug geht an der letzten Stelle weiter. Starte keinen zweiten Umzug gleichzeitig.

Wenn «Umzug fertig» erscheint, **starte den Rechner neu**. Bis dahin können alte Kürzel ausser Betrieb sein. Prüfe danach die Fassung, den Dienst, deine Einstellungen und die wichtigsten Kürzel.

```sh
/usr/bin/alpe version --short
/usr/bin/alpe doctor dienst
```

Plugin-Einstellungen ziehen mit. Eigene Kopien mitgelieferter Plugins können unter `~/.config/alpe/plugins.beiseite/` landen. Fremde Plugins bleiben im alten Ordner. [Passe eine Kopie an](plugins-anpassen.md), bevor du sie in 1.1 verwendest.

### Zurück zu 1.0

Sichere auch die seit dem Wechsel entstandenen Daten. Der Rückweg macht protokollierte Schritte rückgängig. 1.0 liest wieder die alten Einstellungen. Neuere Einstellungen, Plugins, Zwischenablage und Mitteilungsverlauf aus 1.1 werden nicht nach 1.0 übertragen. Die Vorschau nennt Änderungen, die er zurücksetzt oder stehen lässt.

```sh
/usr/bin/alpe umzug --zurueck --check
```

Nur wenn du wirklich zurückkehren willst und die Voraussetzungen erfüllt sind, führe den Rückweg aus.

```sh
/usr/bin/alpe umzug --zurueck
```

Starte den Rechner nach «Rückweg fertig» neu. Erst dann wechseln Dienste und Kürzel. Das Paket `alpe-shell` bleibt installiert. Prüfe zuerst, ob 1.0 wieder wie erwartet funktioniert.

### Bei 1.1 bleiben

Warte, bis 1.1 nach einem Neustart zuverlässig funktioniert. Die folgende Vorschau zeigt, welche alten Dateien betroffen wären.

```sh
/usr/bin/alpe umzug aufraeumen --check
```

`/usr/bin/alpe umzug aufraeumen` entfernt nach Rückfrage den alten Bau und umgezogene Dateien. Die alten Pakete entfernt dieser Befehl nicht. Solange du den Rückweg brauchst, behalte die Pakete, Dateien und Sicherungen von 1.0.

## Zurück zu Plasma

Für den Wechsel der Oberfläche bei installiertem alpe genügt in deiner KDE-Sitzung dieser Befehl.

```sh
alpe kde aus --jetzt
```

Prüfe, ob die Leiste von Plasma wieder da ist. Beachte Meldungen über eine gesperrte oder «maskierte» `plasmashell`, bevor du dich abmeldest. Prüfe in den Systemeinstellungen die Bildschirmsperre. Belegte alpe-Kürzel kannst du in Plasma mit `alpe kuerzel zurueck --abmelden` freigeben. `alpe kde ein --jetzt` schaltet wieder zu alpe um.

## Entfernen

Führe den Rückbau zuerst für jedes betroffene Konto aus. Am einfachsten geht das in der grafischen Sitzung. Seit rc.2 geht es auch auf einer Textkonsole oder über SSH mit direkter Anmeldung als dieser Benutzer. Vermeide `su` und `sudo` für die alpe-Befehle.

**Noch auf rc.1?** Aktualisiere vor dem Entfernen auf rc.4. Auf einer Textkonsole oder über SSH lässt rc.1 Plasma sonst ausgeschaltet. Ist es schon passiert, hilft `alpe kde aus --jetzt`, solange das Paket noch installiert ist.

```sh
alpe entfernen --check
```

Lies die Vorschau. Die normale Entfernung bewahrt Sicherungen auf. Beim Wiederherstellen überschriebene Einstellungen können daneben als `*.vor-entfernen-<Zeit>.alpe-backup` liegen. Verzichte für den normalen Rückbau auf `--alles`. Diese Option kann zusätzlich Einstellungen, Sitzungsdaten, Zwischenspeicher und bei einem Aufruf aus einem Klon sogar diesen Klon entfernen.

```sh
alpe entfernen
```

Erledige alle gemeldeten Handschritte, solange das Paket vorhanden ist. Achte besonders auf Tastenkürzel und die Rückkehr von Plasma. Melde dich einmal ab und wieder an. Bleibt ein Fehler, entferne das Paket noch nicht.

```sh
pacman -R --print alpe-shell
```

Stimmt die Vorschau, entferne nur das Paket. So bleiben seine Abhängigkeiten installiert.

```sh
sudo pacman -R alpe-shell
```

Hält die [Paketprüfung](../packaging/arch/alpe-shell-entfernen.hook) an, stelle im genannten Konto zuerst Plasma wieder her. Wiederhole die Entfernung erst danach.

## Wenn etwas schiefgeht

- **Leiste und Dock fehlen.** Wechsle mit `Strg+Alt+F3` auf eine Textkonsole und melde dich direkt mit deinem Konto an. Prüfe `alpe kde status` und `alpe doctor dienst`. War alpe aktiv, versuche `alpe restart`. Andernfalls oder bei erneutem Fehler hilft der [Rückweg zu Plasma](#zurück-zu-plasma).
- **Das Paket fehlt schon und der Desktop bleibt leer.** Spiele das geprüfte [Paket](#weg-a-fertiges-paket) erneut ein. Melde dich direkt mit dem betroffenen Konto an und stelle mit `/usr/bin/alpe kde aus --jetzt` Plasma wieder her. Lies vor dem Abmelden die Ausgabe. Wende dich bei einer systemweiten Sperre an die Systemverwaltung.
- **Die Sperre reagiert nicht.** Prüfe Tastaturbelegung und Feststelltaste. Warte bei zwei Bildschirmen kurz, bevor du tippst. Entsperre keine fremden Sitzungen.
- **Nach einem Qt-Update fehlt die Leiste.** Prüfe [Quickshell und Qt](nach-qt-update.md).
- **Ein Plugin, das Radar oder ein Video fehlt.** Die [Fehlerdiagnose](diagnose.md) hilft dir, die Ursache einzugrenzen.

Für einen [Fehlerbericht](../CONTRIBUTING.md#deutsch) genügen die Version, die Schritte und die relevante, bereinigte Meldung. Keine vollständigen Protokolle oder Sicherungen anhängen.
