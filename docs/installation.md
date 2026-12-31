# alpe 1.1.0 installieren

[Übersicht](../README.md) · [English](installation.en.md) · [Systeme und Geräte](geraete.md) · [Fehlerdiagnose](diagnose.md) · [Bekannte Grenzen](bekannte-grenzen.md)

Du brauchst **CachyOS oder Arch Linux auf x86_64 mit KDE Plasma 6.8, KWin und Wayland**. alpe ersetzt die Leiste und den Desktop von Plasma. Deine Programme und die Fensterverwaltung bleiben. Speichere offene Arbeiten, sichere deine Daten und lies den [Weg zurück zu Plasma](#zurück-zu-plasma), bevor du die Oberfläche wechselst.

- **Zum ersten Mal hier?** Prüfe die [Voraussetzungen](#voraussetzungen), installiere das [fertige Paket](#weg-a-für-das-fertige-paket) und folge dem Abschnitt [Erster Start](#erster-start).
- **Schon auf rc.1 bis rc.4?** Beginne bei [Aktualisieren](#aktualisieren). Du kannst direkt auf 1.1.0 wechseln.
- **Du baust selbst?** Verwende das [Quellarchiv oder den Git-Tag](#weg-b-aus-den-quellen).
- **Du brauchst Hilfe?** [Startprobleme](#wenn-etwas-schiefgeht) · [Zurück zu rc.4](rc4.md) · [Deinstallation](#entfernen)

Die [Erprobung am MacBook Air M2](geraete.md#macbook-air-m2-experimentell) beruhte auf einem selbst gebauten RPM von rc.3 und lokalen Anpassungen. Für Fedora, Hyprland und ARM64 gibt es in 1.1.0 keinen freigegebenen Installationsweg. Das mitgelieferte Design setzt KDE-Werkzeuge voraus.

Führe die Befehle im Terminal in fish oder Bash **einzeln** aus. Lies die Meldungen und halte bei Fehlern an. Die Befehle von alpe laufen immer unter deinem eigenen Konto, ohne `sudo`.

## Voraussetzungen

Prüfe die Architektur mit `uname -m` und die Sitzungsart mit `echo "$XDG_SESSION_TYPE"`. Erwartet werden `x86_64` und `wayland`. Die Plasma-Version findest du im Infozentrum. KDE muss die Sitzung über systemd starten. Das ist die Voreinstellung. Aktualisiere zuerst das ganze System. Ist ein Neustart nötig, erledige ihn vor dem Wechsel der Oberfläche.

```sh
sudo pacman -Syu
```

Das Symbolthema [`kora-icon-theme`](https://aur.archlinux.org/packages/kora-icon-theme) ist erforderlich. Nur dieser Schritt nutzt hier das Arch User Repository (AUR). Prüfe das fremde Baurezept und die Quellen vor dem Bau. Wer `paru` bereits nutzt, kann das Paket damit installieren. Alternativ gilt die [Anleitung des Arch-Projekts](https://wiki.archlinux.org/title/Arch_User_Repository#Installing_and_upgrading_packages).

```sh
paru -S kora-icon-theme
```

`pacman` löst die weiteren Abhängigkeiten aus den eingerichteten Paketquellen auf. Dazu gehören `quickshell` ab 0.3.2, `qt6-base`, `qt6-declarative`, `qt6-multimedia`, `qt6-svg`, `accountsservice`, `python`, `matugen` ab 4.1, `bubblewrap`, `wireplumber`, `breeze-icons`, `hicolor-icon-theme` und `sound-theme-freedesktop`. Die vollständigen Listen stehen im [PKGBUILD](../packaging/arch/PKGBUILD). Fehlt ein Pflichtpaket, kläre die Ursache vor der Installation.

**Optional** ist `python-h5py` für das Niederschlagsradar. `ffmpeg` erzeugt für die Sperre ein Standbild aus einem Video.

```sh
sudo pacman -S --needed python-h5py ffmpeg
```

## Weg A für das fertige Paket

1. Öffne auf GitHub die [Downloads von 1.1.0](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0). Lade `alpe-shell-1.1.0-3-x86_64.pkg.tar.zst` und `SHA256SUMS` aus dem Bereich **Assets** in einen neuen, leeren Ordner. Für eine normale Installation brauchst du kein Quellarchiv.
2. Öffne dort ein Terminal. Prüfe genau den Eintrag für das Paket.

```sh
awk '$2 == "alpe-shell-1.1.0-3-x86_64.pkg.tar.zst"' SHA256SUMS | sha256sum --check --strict -
```

Nur bei **`alpe-shell-1.1.0-3-x86_64.pkg.tar.zst: OK`** und fehlerfreier Prüfung weitergehen. Fehlt der Eintrag oder stimmt die Summe nicht, halte an und kontrolliere Version und Download. Vergleiche die Summe auch mit der Angabe auf der Release-Seite. Die Dateien sind unsigniert. Eine Prüfsumme aus derselben Quelle erkennt Übertragungsfehler, liefert aber keinen unabhängigen Herkunftsnachweis.

```sh
sudo pacman -U ./alpe-shell-1.1.0-3-x86_64.pkg.tar.zst
pacman -Q alpe-shell
```

Erwartet wird `alpe-shell 1.1.0-3`. Das letzte `-3` ist die Paketrevision von Arch. Bei rc.4 hiess das Paket noch `alpe-shell 1.1.0rc4-1`. Die Installation allein schaltet deinen Desktop nicht um. Bei einer Neuinstallation geht es mit dem [ersten Start](#erster-start) weiter. Hast du einen Release Candidate ersetzt, [lade alpe neu](#nach-dem-paketwechsel).

## Weg B aus den Quellen

Wähle **eine** der beiden Varianten. Du brauchst die obigen Voraussetzungen, `base-devel`, `git`, `go` und `make`. Die benötigte Go-Version steht in [go.mod](../core/go.mod). Starte `makepkg` als normaler Benutzer. Es kann für Abhängigkeiten und Installation nach Berechtigungen fragen.

```sh
sudo pacman -S --needed base-devel git go make
```

### Mit dem Quellarchiv

Lade aus den [Dateien von 1.1.0](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0) das Archiv `alpe-shell-1.1.0.tar.gz` und `SHA256SUMS` herunter. Speichere dazu die [Bauanleitung von 1.1.0](https://raw.githubusercontent.com/alpe-shell/alpe/v1.1.0/packaging/arch/PKGBUILD) als `PKGBUILD` im selben, sonst leeren Ordner. Den automatisch erzeugten «Source code»-Archiven von GitHub fehlen die Go-Module.

```sh
awk '$2 == "alpe-shell-1.1.0.tar.gz"' SHA256SUMS | sha256sum --check --strict -
```

Warte auf **`alpe-shell-1.1.0.tar.gz: OK`** und prüfe das `PKGBUILD`. Seine Prüfsumme steht auf `SKIP`. Es prüft das Archiv also nicht selbst. Lass die geprüfte Datei beim Bau in diesem Ordner.

```sh
makepkg --syncdeps --install
```

### Mit dem Repository

Beginne in einem Ordner, der noch kein Verzeichnis `alpe` enthält. `make dist` nimmt den eingecheckten Stand von `HEAD` und kann Go-Module aus dem Netz laden. Die Go-Version kann das erzeugte Archiv beeinflussen.

```sh
git clone --branch v1.1.0 --single-branch https://github.com/alpe-shell/alpe.git
cd alpe
make dist
cp build/alpe-shell-1.1.0.tar.gz packaging/arch/
cd packaging/arch
makepkg --syncdeps --install
```

## Erster Start

Nur für eine Neuinstallation. Speichere offene Arbeiten und öffne in deiner Plasma-Sitzung ein Terminal. Lass es für alle folgenden Schritte offen.

```sh
alpe einrichten --check
```

Lies die Vorschau. Kläre zuerst alle gemeldeten Hindernisse. Wenn du mit den Änderungen einverstanden bist, richte alpe ein und schalte die Oberfläche um.

```sh
alpe einrichten
alpe kde ein --jetzt
```

- `alpe einrichten` aktiviert Wetter, Radar und Sport. Es kann auch die Sperre, Titelleisten, fastfetch und die Kopfleiste von Proton VPN anpassen. Einzelheiten zu den [Netzabfragen](../PRIVACY.md).
- `alpe kde ein --jetzt` ersetzt die Leiste und den Desktop von Plasma sofort und ab der nächsten Anmeldung. KWin und deine Programme bleiben. Fehlt die Oberfläche, geh [zurück zu Plasma](#zurück-zu-plasma).
- **Optional** übernimmt `alpe design apply` nach Rückfrage im Terminal das mitgelieferte Design. Dabei sichert alpe bestehende Einstellungen unter `~/.config/alpe/design-sicherung/` und kann eigene Farben, Tastenkürzel und Programmeinstellungen ändern. Überspringe diesen Schritt, wenn du deine Gestaltung behalten willst. Nimm dafür das bereits geöffnete Terminal oder eines, das du über ein KWin-Kürzel gestartet hast. Ein Terminal aus dem alpe-Starter kann zusammen mit dem Dienst enden. In diesem Fall bricht der Designwechsel vorsorglich ab.

Sobald alpe läuft, setzt ein erneutes Einrichten die vorgesehenen Tastenkürzel, darunter `Meta+Q` zum Schliessen eines Fensters und `Meta+M` für den Systemmonitor.

```sh
alpe einrichten
alpe version --short
alpe doctor dienst
```

Die Ausgabe sollte `1.1.0` nennen und der Dienst sollte laufen. Möchtest du eine Prognose, wähle unter «Wetter» einen Ort. Unter `~/.config/alpe/` findest du deine Einstellungen. Nach einer automatischen Anmeldung sperrt das Design den Bildschirm einmal. Prüfe die Einstellung «Nach der Anmeldung sperren», bevor du dich abmeldest.

## Aktualisieren

Der direkte Wechsel von rc.1, rc.2, rc.3 und rc.4 auf 1.1.0 ist möglich. **Vor dem Wechsel** lies die [Sicherheitshinweise](../SECURITY.md#stand-der-versionen). Wer rc.1 verwendet hat, beachtet auch den [Hinweis zu früheren VPN-Anmeldungen](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0-rc.2). Alte Journaleinträge bleiben bestehen. Wechsle Zugangsdaten, die darin stehen könnten.

1. Speichere offene Arbeiten. Sichere deine Einstellungen und den Sitzungsstand aus `~/.config/alpe/` und `~/.local/state/alpe/` an einem privaten Ort. [Entferne vor dem Update keine Plugins](../SECURITY.md#plugins-aus-sammlungen). Sichere auch versteckte Dateien und die Ziele von Verweisen. Lege die Kopien ausserhalb des Plugin-Ordners ab.
2. Prüfe die [Voraussetzungen](#voraussetzungen) und installiere das geprüfte Paket über [Weg A](#weg-a-für-das-fertige-paket) oder [Weg B](#weg-b-aus-den-quellen). Ist bereits `alpe-shell 1.1.0-3` installiert, fahre direkt mit dem Neustart fort.

### Nach dem Paketwechsel

Starte alpe in deiner laufenden Plasma-Sitzung neu und prüfe die Fassung und den Dienst. Verwende möglichst ein über KWin gestartetes Terminal. Stammt es aus dem alpe-Starter, kann es beim Neustart schliessen. Öffne dann ein neues für die beiden Prüfungen.

```sh
alpe restart
alpe version --short
alpe doctor dienst
```

Erwarte `1.1.0` und einen laufenden Dienst. Erst der Neustart übernimmt den neuen Dienst und die Oberfläche. Leiste und Dock verschwinden kurz. Deine Einstellungen bleiben erhalten. Du brauchst weder die Einrichtung noch das Design erneut einzuspielen.

**Zwischenablage und Bildschirmzeit** · Falls ein Verlauf vertrauliche Einträge enthielt, lies die [Hinweise zum Update](../SECURITY.md#zwischenablage-und-bildschirmzeit). Leere den betroffenen Verlauf nach dem Update erneut. Prüfe vor dem Entfernen von Rettungskopien, ob du sie noch brauchst.

**Firmen- und Hochschul-WLAN aus rc.1 bis rc.3** · Hast du das Netz über alpe eingerichtet, wähle nach dem Neustart «Netzwerk vergessen». Erscheint das Netz noch als gespeichert, wähle «Netzwerk vergessen» nochmals. [Richte das Netz erst danach neu ein](bekannte-grenzen.md#bedienung). Verwende die Serverdomain deiner IT-Stelle. Ein in rc.4 neu angelegtes Profil, ein Heimnetz mit Passwort oder ein in Plasma eingerichtetes Netz kannst du behalten.

Beim Wechsel von rc.1 bis rc.3 ist ESPN im mitgelieferten Sport-Plugin ausgeschaltet. Hast du in rc.4 bereits eine Wahl getroffen, bleibt sie erhalten. Deine Ligen und Favoriten bleiben gespeichert. Prüfe «Fussball und NBA von ESPN» unter «Einstellungen → Sport» und lies die [Hinweise zum Datenschutz](../PRIVACY.md#sport).

Bei Problemen kannst du [zu Plasma wechseln](#zurück-zu-plasma) und alpe installiert lassen. Für eine vorübergehende Rückkehr zum letzten Release Candidate beachte die [Anleitung zu rc.4 und deren Risiken](rc4.md).

## Zurück zu Plasma

Für den Wechsel der Oberfläche bei installiertem alpe genügt in deiner KDE-Sitzung dieser Befehl.

```sh
alpe kde aus --jetzt
```

Prüfe, ob die Leiste von Plasma wieder da ist. Beachte Meldungen über eine gesperrte oder «maskierte» `plasmashell`, bevor du dich abmeldest. Prüfe in den Systemeinstellungen die Bildschirmsperre. Belegte alpe-Kürzel kannst du in Plasma mit `alpe kuerzel zurueck --abmelden` freigeben. `alpe kde ein --jetzt` schaltet wieder zu alpe um.

## Entfernen

Speichere offene Arbeiten. Führe den Rückbau zuerst für jedes betroffene Konto aus. Am einfachsten geht das in der grafischen Sitzung. Seit rc.2 geht es auch auf einer Textkonsole oder über SSH mit direkter Anmeldung als dieser Benutzer. Vermeide `su` und `sudo` für die alpe-Befehle.

**Noch auf rc.1?** Aktualisiere vor dem Entfernen auf 1.1.0. Auf einer Textkonsole oder über SSH lässt rc.1 Plasma sonst ausgeschaltet. Ist es schon passiert, hilft `alpe kde aus --jetzt`, solange das Paket noch installiert ist.

```sh
alpe entfernen --check
```

Lies die Vorschau. Die normale Entfernung bewahrt Sicherungen auf. Beim Wiederherstellen überschriebene Einstellungen können daneben als `*.vor-entfernen-<Zeit>.alpe-backup` liegen.

**Lass `--alles` beim normalen Entfernen weg.** Die Option kann auch deine eigenen Plugins und Sammlungen, Einstellungen, Sitzungsdaten und Zwischenspeicher löschen. Rufst du den Befehl aus einem Git-Klon auf, kann er sogar den Klon selbst entfernen.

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
- **Das Paket fehlt schon und der Desktop bleibt leer.** Spiele das geprüfte [Paket](#weg-a-für-das-fertige-paket) erneut ein. Melde dich direkt mit dem betroffenen Konto an und stelle mit `/usr/bin/alpe kde aus --jetzt` Plasma wieder her. Lies vor dem Abmelden die Ausgabe. Wende dich bei einer systemweiten Sperre an die Systemverwaltung.
- **Die Sperre reagiert nicht.** Prüfe Tastaturbelegung und Feststelltaste. Warte bei zwei Bildschirmen eine Sekunde, bevor du tippst. Entsperre keine fremden Sitzungen.
- **Nach einem Qt-Update fehlt die Leiste.** Prüfe [Quickshell und Qt](nach-qt-update.md).
- **Ein Plugin, das Radar oder ein Video fehlt.** Die [Fehlerdiagnose](diagnose.md) hilft dir, die Ursache einzugrenzen.

Für einen [Fehlerbericht](../CONTRIBUTING.md#deutsch) genügen die Version, die Schritte und die relevante, bereinigte Meldung. Keine vollständigen Protokolle oder Sicherungen anhängen.
