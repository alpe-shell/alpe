# alpe 1.1.0-rc.1 installieren

[Übersicht](../README.md) · [English](installation.en.md) · [Bekannte Grenzen](bekannte-grenzen.md)

Diese Anleitung gilt für CachyOS und Arch Linux auf x86_64 mit KDE Plasma und Wayland. rc.1 ist ein Release Candidate: Sichere vorher deine Daten. Hyprland, Fedora und aarch64 sind für rc.1 nicht freigegeben.

Die Befehle gehen in fish und in bash. Führe sie einzeln aus.

## Voraussetzungen

- CachyOS oder Arch Linux auf x86_64, aktuell gehalten
- KDE Plasma 6.8 mit KWin unter Wayland
- `kora-icon-theme` aus dem AUR

Alle übrigen Pflichtpakete holt `pacman` selbst: `quickshell` ab 0.3.2, `qt6-base`, `qt6-declarative`, `qt6-multimedia`, `qt6-svg`, `accountsservice`, `python`, `matugen` ab 4.1, `wireplumber`, `breeze-icons`, `hicolor-icon-theme` und `sound-theme-freedesktop`. Wahlweise Pakete nennt `optdepends` im [PKGBUILD](../packaging/arch/PKGBUILD). Für das Niederschlagsradar brauchst du `python-h5py`.

System aktualisieren und das Symbolthema installieren, hier mit `paru` (`yay` geht ebenso):

```sh
sudo pacman -Syu
paru -S kora-icon-theme
sudo pacman -S python-h5py
```

## Weg A: fertiges Paket

Lade von [Releases](https://github.com/alpe-shell/alpe/releases) das Arch-Paket und `SHA256SUMS` in denselben Ordner. Ist dort kein Arch-Paket aufgeführt, nimm Weg B.

```sh
cd ~/Downloads
sha256sum --check --ignore-missing SHA256SUMS
```

Hinter dem Paketnamen muss «OK» stehen. Sonst lade die Datei nochmals und installiere sie nicht. Die Prüfsumme zeigt, ob die Datei vollständig und unverändert angekommen ist. Eine Signatur ersetzt sie nicht.

```sh
sudo pacman -U ./alpe-shell-1.1.0rc1-1-x86_64.pkg.tar.zst
```

An deinem Desktop ändert sich damit noch nichts. Weiter mit [Erster Start](#erster-start).

## Weg B: aus den Quellen

Für den Bau brauchst du `base-devel`, `git`, `go` und `make`. `kora-icon-theme` muss schon installiert sein, `makepkg` holt nichts aus dem AUR.

```sh
sudo pacman -S --needed base-devel git go make
```

### Mit dem Quellarchiv

Lade `alpe-shell-1.1.0-rc.1.tar.gz` und `SHA256SUMS` von [Releases](https://github.com/alpe-shell/alpe/releases) sowie das [PKGBUILD](../packaging/arch/PKGBUILD) in einen leeren Ordner. Nimm nicht das Archiv «Source code» von GitHub: Ihm fehlen die Go-Module.

```sh
sha256sum --check --ignore-missing SHA256SUMS
makepkg --syncdeps --install
```

Das PKGBUILD in diesem Repository prüft die Summe des Archivs nicht selbst (`SKIP`). Darum gehört der erste Befehl dazu.

### Mit dem Repository

`make dist` erzeugt dasselbe Quellarchiv aus dem eingecheckten Stand und lädt dafür die Go-Module aus dem Netz.

```sh
git clone --branch v1.1.0-rc.1 https://github.com/alpe-shell/alpe.git
cd alpe
make dist
cp build/alpe-shell-1.1.0-rc.1.tar.gz packaging/arch/
cd packaging/arch
makepkg --syncdeps --install
```

## Erster Start

Öffne die Konsole in deiner Plasma-Sitzung. Die Befehle laufen **ohne** `sudo`:

```sh
alpe einrichten
alpe kde ein --jetzt
alpe design apply
alpe einrichten
```

1. `alpe einrichten` schaltet MeteoSchweiz, Radar und Sport ein. `alpe einrichten --check` zeigt vorher, was geschieht.
2. `alpe kde ein --jetzt` ersetzt Leiste und Desktop von Plasma durch alpe, auch nach jeder Anmeldung. KWin und deine Programme bleiben.
3. `alpe design apply` spielt das Aussehen von alpe ein. Es fragt nach und legt vorher eine Sicherung an.
4. Das zweite `alpe einrichten` setzt `Meta+Q` (Fenster schliessen) und `Meta+M` (Systemmonitor). Das geht erst, wenn alpe läuft.

Wähle danach in den Einstellungen unter «Wetter» deinen Ort, zum Beispiel Bern. Vorher ruft alpe kein Wetter ab. Das Design sperrt den Bildschirm nach jeder Anmeldung einmal. Abschalten: «Nach der Anmeldung sperren».

`alpe doctor` prüft die Einrichtung, `alpe log` zeigt das Protokoll.

## Aktualisieren

Spiele das neue Paket wie oben mit `pacman -U` ein. Deine Einstellungen bleiben.

```sh
alpe einrichten
alpe restart
```

## Wechsel von alpe 1.0 (experimentell)

**Nur nach einer Sicherung.** Der Umzug ist in rc.1 experimentell. Sichere dein Home-Verzeichnis vollständig auf ein anderes Laufwerk und prüfe, ob du es zurückspielen kannst.

Installiere zuerst das Paket von 1.1. Die Pakete von 1.0 lässt du installiert. Benutze den vollen Pfad, denn `alpe` allein kann noch 1.0 meinen:

```sh
/usr/bin/alpe umzug --check
```

`--check` ändert nichts. Lies die Ausgabe ganz. Nennt sie ein Hindernis, behebe es zuerst. Danach:

```sh
/usr/bin/alpe umzug
```

Meldet der Befehl, dass der Umzug fertig ist, starte den Rechner neu und prüfe mit `alpe version` und `alpe doctor`. Hält er an, kannst du ihn nach dem Beheben erneut aufrufen; er setzt fort.

- Zurück: `/usr/bin/alpe umzug --zurueck` nimmt die Schritte zurück. `/usr/bin/alpe umzug --zurueck --check` zeigt sie nur.
- Entferne die Pakete von 1.0 und führe `alpe umzug aufraeumen` erst aus, wenn 1.1 bei dir zuverlässig läuft. Bis dahin bleibt der Rückweg einfacher.
- Plugins von Dritten übernimmt der Umzug nicht. Sie brauchen eine [Anpassung](plugins-anpassen.md).

## Zurück zu Plasma

```sh
alpe kde aus --jetzt
```

Leiste und Desktop von Plasma sind wieder da, alpe bleibt installiert. Wieder einschalten: `alpe kde ein --jetzt`. Prüfe danach in den Systemeinstellungen von Plasma unter «Bildschirmsperre», wann der Bildschirm sperrt. Die Tastenkürzel gibt `alpe kuerzel zurueck` frei.

## Entfernen

Die Reihenfolge zählt: zuerst alpe zurückbauen, dann das Paket entfernen. Führe die Befehle in der **grafischen Sitzung** aus.

```sh
alpe entfernen --check
alpe entfernen
pacman -Rs --print alpe-shell
sudo pacman -Rns alpe-shell
```

`--check` zeigt nur, was geschehen würde. `alpe entfernen` stellt Plasma wieder her. Deine Sicherungen bleiben liegen. `alpe entfernen --alles` nimmt auch die Einstellungen von alpe weg. Melde dich danach einmal ab und wieder an.

**Bekannter Fehler in rc.1:** Auf einer Textkonsole oder über SSH erkennt `alpe entfernen` die Plasma-Sitzung nicht und lässt Plasma ausgeschaltet, obwohl die Schlussmeldung etwas anderes sagt. Nach der nächsten Anmeldung bleibt der Bildschirm dann leer. Abhilfe, solange das Paket installiert ist:

```sh
alpe kde aus --jetzt
```

Stellt alpe noch die Oberfläche, hält `pacman` das Entfernen des Pakets mit einem Hinweis an.

## Wenn etwas schiefgeht

**Die Oberfläche fehlt oder hängt.** Wechsle mit `Strg+Alt+F3` auf eine Textkonsole und melde dich an.

```sh
alpe restart
```

Hilft das nicht, geh mit `alpe kde aus --jetzt` zurück zu Plasma.

**Das Paket ist weg, und der Bildschirm bleibt nach der Anmeldung leer.** So schaltest du Plasma von Hand wieder ein:

```sh
kwriteconfig6 --file plasmashellrc --group Shell --key ShellPackage --delete
systemctl --user unmask plasma-plasmashell.service
systemctl --user reset-failed plasma-plasmashell.service
systemctl --user restart plasma-plasmashell.service
```

**Der Sperrbildschirm geht nicht auf.** Melde dich auf einer Textkonsole an und führe `loginctl unlock-sessions` aus.

**Nach einem Update von Qt startet alpe nicht.** Siehe [Nach einem Update von Qt](nach-qt-update.md).

Etwas anderes? Eröffne ein [Issue](https://github.com/alpe-shell/alpe/issues) mit der Ausgabe von `alpe version` und `alpe doctor`. Entferne vorher persönliche Angaben.
