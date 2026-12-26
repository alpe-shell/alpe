# An alpe mitarbeiten

[Mitwirkung](../CONTRIBUTING.md#deutsch) · [English](entwicklung.en.md) · [Installation](installation.md)

Die Beispiele beziehen sich auf den öffentlichen Quellstand von alpe 1.1.0-rc.3. Du kannst die kleinen Tests ausführen, ohne alpe zu installieren oder deine Sitzung umzuschalten.

## Einstieg

Beginne in einem Verzeichnis, in dem es noch keinen Ordner `alpe` gibt. Für Änderungen am aktuellen Stand nimm `main`. Für die unveränderten Quellen zur Veröffentlichung gibt es den Tag `v1.1.0-rc.3`.

```sh
git clone --branch main --single-branch https://github.com/alpe-shell/alpe.git
cd alpe
git status --short
```

Alle folgenden Befehle beginnen im Hauptverzeichnis. Je nach Test brauchst du Git, Node.js (hier mit Version 26 geprüft) oder Go ab der in [go.mod](../core/go.mod) genannten Version. Der [Bau](#bauen-und-weiter-prüfen) verwendet GNU Make und Werkzeuge aus `base-devel`.

## Wie die Teile zusammenspielen

| Aufgabe | Einstieg in den Quelltext |
|---|---|
| Start und Diagnose | Die [Benutzer-Unit](../packaging/systemd/alpe.service) startet [`alpe`](../tools/alpe). Das Skript wählt die Oberfläche und übergibt an [`alpe-dienst`](../core/cmd/alpe-dienst/). |
| Oberfläche | Quickshell lädt [shell.qml](../shell/shell.qml). In [Modules](../shell/Modules/) liegen die Ansichten, in [Services](../shell/Services/) die gemeinsam genutzten Zustände. |
| Systemzugriff | [ShellBackend.qml](../shell/Services/ShellBackend.qml) verbindet die Oberfläche über einen lokalen Socket mit dem [Dienst in Go](../core/internal/server/). |
| Plugins | [PluginService.qml](../shell/Services/PluginService.qml) liest die Manifeste. Unter [plugins](../plugins/) findest du unter anderem Wetter, Niederschlagsradar und Sport. [Ein Plugin anpassen](plugins-anpassen.md) |
| Gestaltung und Sperre | Das [KDE-Design](../design/kde/) liefert Einstellungen. Das [Plasma-Paket](../lockscreen/org.alpe.desktop/) und die [Ansicht der Sperre](../shell/Modules/Lock/Alpe/) kommen beim Bau zusammen. |
| Version und Paket | [Brand.qml](../shell/Common/Brand.qml) gibt die Version vor. Das [Makefile](../Makefile) übergibt sie dem Dienst und dem Sperrpaket. Das [PKGBUILD](../packaging/arch/PKGBUILD) benennt das Arch-Paket. |

### Ein Beispiel aus dem Kontrollzentrum

Woher kommt die Belegung der Laufwerke? Wenn das entsprechende Widget aktiv ist und noch keine laufende Abfrage die Werte liefert, fordert `initializeDiskMounts` in [DgopService.qml](../shell/Services/DgopService.qml) den ersten Stand an. Die Methode `dgop.meta` erreicht über `ShellBackend` die [Verarbeitung in Go](../core/internal/server/dgop/handlers.go).

Die Antwort kann spät eintreffen. Ist bereits eine neuere Liste da, verwirft die Oberfläche den alten Stand. Genau das lässt sich mit einer nachgestellten Antwort im [zugehörigen Test](../shell/tests/dgop-disk-mounts.test.mjs) prüfen.

## Kleine Tests

Für das Beispiel genügt Node.js. Der Test liest den QML-Code und stellt die Antworten des Dienstes nach. Er öffnet keine grafische Sitzung.

```sh
node --test shell/tests/dgop-disk-mounts.test.mjs
```

Für einen Einstieg in Go prüfen diese zwei Pakete die Programmkennung und Versionsvergleiche. Mit einer passenden lokalen Go-Installation brauchen sie keine externen Module.

```sh
env GOTOOLCHAIN=local GOPROXY=off go -C core test -p 2 ./internal/brand ./internal/version
```

Ergänze bei einer Änderung einen passenden Fall in [shell/tests](../shell/tests/) oder eine `*_test.go`-Datei beim betroffenen Paket in [core](../core/). Nutze künstliche Daten und ersetze Zugriffe auf Geräte und laufende Dienste durch Testdaten. Prüfe einen Fehler vor und nach der Korrektur mit denselben Schritten.

## Dokumentation prüfen

Die [Dokumentationsprüfung](../tools/check_docs.py) braucht nur Python ab 3.10. Sie läuft auch in einem Quellarchiv mit diesen Dateien, ohne Git oder Netz. Der zweite Befehl testet das Werkzeug mit [Beispielen für typische Fehler](../tests/test_check_docs.py).

```sh
python3 -IB tools/check_docs.py
python3 -IB -m unittest discover -s tests -p 'test_check_docs.py'
```

Geprüft werden lokale Ziele und Überschriften der verwendeten Markdown-Links, Bilder, Sprachpaare, Versionsangaben und wichtige Installationsschritte. Bei den Issue-Formularen werden Links und Text geprüft. Treffer für mögliche persönliche Angaben melden Datei und Zeile. Lies die Änderung trotzdem selbst. Die Prüfung kann weder eine Übersetzung beurteilen noch externe Seiten, die Darstellung auf GitHub oder die vollständige Entfernung persönlicher Angaben bestätigen.

## Bauen und weiter prüfen

```sh
make build
```

Der Bau erzeugt `build/alpe-dienst`, Vervollständigungen in `build/completions/` und das Sperrpaket in `build/plasma/org.alpe.desktop/`. Er installiert diese Dateien nicht. Ein Git-Klon kann beim Bau und bei weiteren Go-Tests Module aus dem Netz laden. Das [Quellarchiv der Veröffentlichung](installation.md#mit-dem-quellarchiv) enthält die Go-Module.

**Für einen umfassenderen Lauf** verwende eine getrennte Testumgebung ohne persönliche Daten oder Zugriff auf deine laufende Desktop-Sitzung. `make test` führt zuerst die Go-Tests in `core` aus und bei Erfolg die JavaScript-Tests. Prüfe die Ausgabe beider Teile.

```sh
make test
git diff --check
git status --short
```

Bei sichtbaren Änderungen prüfe zusätzlich Fokus, Tastatur, Fenstergrössen, helle und dunkle Farben sowie grosse Schrift in einer eigenen Sitzung. Halte im Bericht fest, welche [Geräte und Bildschirmkonfigurationen](geraete.md) du wirklich verwendet hast. Tests einzelner Komponenten lassen Anmeldung, Sperre und Standby offen.
