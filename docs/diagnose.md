# Fehler finden in alpe 1.1.0

[Übersicht](../README.md) · [English](diagnose.en.md) · [Installation](installation.md) · [Bekannte Grenzen](bekannte-grenzen.md)

| Was fällt auf? | Erste Prüfung |
|---|---|
| Leiste oder Dock fehlen | [Start und Dienst](#start-und-dienst) |
| Andere Symbole oder kein Radar | [Pakete](#pakete-und-werkzeuge) |
| Hoher Speicherbedarf | [Speicher und CPU-Zeit](#speicher-und-cpu-zeit) |
| Ein Plugin fehlt oder lädt nicht | [Plugins](#plugins) |
| Resultate oder Tabellen fehlen | [Sportdaten](#sportdaten) |
| Das Hintergrundvideo stockt | [Video und Standbild](#video-und-standbild) |
| Sperre bei der Anmeldung oder nach dem Aufwachen | [Anmeldung und Standby](#anmeldung-und-standby) |

## Start und Dienst

Melde dich mit deinem eigenen Konto an. Unter KDE zeigen diese Befehle die installierte Fassung, die gewählte Oberfläche und den Zustand des Dienstes. Sie brauchen kein `sudo` und lösen keine Sportabfragen aus.

```sh
alpe version --short
alpe kde status
alpe doctor dienst
```

- **Plasma stellt die Oberfläche.** Wenn du noch nicht umgeschaltet hast, ist ein ausgeschaltetes alpe normal. Lies die [Anleitung für den ersten Start](installation.md#erster-start).
- **Der Dienst läuft, die Leiste fehlt.** Prüfe mit `alpe ram`, ob auch eine «Oberfläche» erscheint. Prüfe die letzte Fehlermeldung. Nach einem Paketupdate lädt `alpe restart` die neue Fassung. Starte keine zweite Instanz daneben.
- **Dienst und Oberfläche passen nicht zusammen.** `alpe version` zeigt die gefundenen Pfade. Beachte Hinweise von `alpe doctor dienst` auf ältere Benutzerkopien oder abweichende Startpfade. Kläre erst ihre Herkunft. Sichere eigene Anpassungen, bevor du irgendetwas ersetzt.
- **Kein Zugriff auf die Benutzerdienste.** Melde dich direkt mit dem betroffenen Konto an. Bei Status 78 liegt ein Problem mit der Einrichtung vor. Lies die vorangehende Meldung und kläre die Ursache, bevor du den Dienst erneut startest.

```sh
alpe log
```

Das zeigt die letzten 200 Journaleinträge des Dienstes und wartet auf neue. Mit `Strg+C` beendest du die Anzeige. **Gib keine vollständigen Protokolle weiter.** Auch nach einem Update können [ältere Einträge](../SECURITY.md#stand-der-versionen) Zugangsdaten enthalten. Achte auf den Zeitpunkt des letzten Starts. Bei «built against Qt» hilft der [Qt-Abgleich](nach-qt-update.md). Ist der Desktop unbenutzbar, öffne mit `Strg+Alt+F3` eine Textkonsole und folge der [Anleitung zur Rückkehr](installation.md#wenn-etwas-schiefgeht).

## Pakete und Werkzeuge

```sh
alpe doctor pakete
pacman -Q alpe-shell quickshell qt6-base qt6-declarative qt6-multimedia matugen bubblewrap
```

`alpe doctor pakete` prüft auf Arch und CachyOS die Symbolthemen `kora-icon-theme` und `breeze-icons`. Eine Herkunft aus dem AUR ist bei Kora üblich. Die zweite Zeile zeigt die installierten Versionen einiger zentraler Pakete. Die [Voraussetzungen](installation.md#voraussetzungen) nennen alle Pflichtpakete. Für das Radar brauchst du zusätzlich `python-h5py`.

Für eine umfassendere Prüfung gibt es `alpe doctor`. **Dabei fragt alpe auch bei deaktiviertem Sport die [Sportquellen](../PRIVACY.md#sport) im Netz ab.** Das mitgelieferte Sport-Plugin prüft ESPN nur, wenn du es eingeschaltet hast. Wenn du die Sportabfragen vermeiden möchtest, bleib bei `dienst` und `pakete`. In der Gesamtprüfung bedeutet `✗` einen Fehler, `!` eine Einschränkung und `·` einen Hinweis. Lies den Text und die Bilanz. Der Rückgabewert allein sagt wenig aus.

## Speicher und CPU-Zeit

```sh
alpe ram
```

Warte nach dem Start etwa fünf Minuten. Vergleiche zwei Messungen bei derselben Tätigkeit und mit denselben Bildschirmen.

- **Dienst, Oberfläche und Hilfsprozesse** stehen getrennt in der Ausgabe. Ein fehlender Dienst oder eine fehlende Oberfläche ergibt keine vollständige Messung.
- **PSS** rechnet gemeinsam genutzten Speicher anteilig an. Lies die Zeile «zusammen». Bei einer Warnung über fehlende PSS verwendet alpe für den betroffenen Prozess RSS. Dadurch kann die Summe zu hoch sein. Ausgelagerter Speicher (Swap) steht separat.
- **CPU-Zeit** zählt seit dem Start des jeweiligen Prozesses. Der Zuwachs zwischen zwei Messungen zeigt, wie viel Rechenzeit er in diesem Zeitraum brauchte. Nach einem Neustart beginnt die Zählung von vorn.

## Plugins

1. Öffne in den Einstellungen «Plugins» und ändere den Filter «Aktiviert», damit du ausgeschaltete Plugins siehst. Klicke bei einem Ladefehler auf das Fehlersymbol. Lies auch die Zeile nach «Type … unavailable».
2. Prüfe, ob unter `~/.config/alpe/plugins/` eine ältere eigene Kopie die Paketfassung verdeckt. Sichere deine Änderungen ausserhalb des Plugin-Ordners. Bearbeite nur eine separate Kopie.
3. Bei «is not a type» oder «module … is not installed» prüfe die genannte QML-Datei und ihre Importe. `requires_alpe` in `plugin.json` ist ein Versionshinweis. Alte Typnamen korrigiert er nicht. Die [Anleitung für Plugins](plugins-anpassen.md) erklärt die Anpassung. Bei geänderten QML-Unterdateien kann `alpe restart` nötig sein.

## Sportdaten

Falls du die Anbieter jetzt kontaktieren möchtest, prüfe nur den Sportteil. Der Test kann bis zu einer Minute dauern. Er bevorzugt eine ausführbare Benutzerkopie des Sport-Plugins.

```sh
alpe doctor sport
```

**National League** · Der Verband hat den öffentlichen Zugang zu diesen Daten geschlossen. Eine Meldung über erreichbare *freigegebene* Quellen schliesst diese Lücke nicht aus. Eine Neuinstallation bringt die Tabelle nicht zurück.

**ESPN** · Fussball und NBA sind ab Werk und beim Wechsel von rc.1 bis rc.3 ausgeschaltet. Eine in rc.4 gespeicherte Wahl bleibt erhalten. Ligen und Favoriten bleiben gespeichert. Prüfe unter «Einstellungen → Sport» den Schalter «Fussball und NBA von ESPN» und lies vorher die [Hinweise zu den Anfragen](../PRIVACY.md#sport). Je nach Netz können alle oder einzelne Abfragen abgelehnt werden. Bei wiederholter Ablehnung wartet alpe erst fünf Minuten, später bis zu einer Stunde. Prüfe die Meldung pro Anbieter und warte, bevor du es erneut versuchst. Andere Wettbewerbe können weiter funktionieren.

## Video und Standbild

Wähle für einen Vergleich vorübergehend ein Standbild. Bleibt der Desktop damit flüssig, prüfe ein kurzes lokales Video in MP4, MKV oder WebM. Manche AVI-Dateien erzeugen sehr viele Journaleinträge. Wechsle in diesem Fall wieder zum Bild. Im Vollbild kann das verdeckte Video von selbst pausieren.

Fehlt nur das Standbild auf der Sperre, prüfe `ffmpeg`. Es erzeugt das Bild für eigene Videos. Zum mitgelieferten Design kann bereits ein Standbild gehören. Auf einem Notebook spart ein unbewegter Hintergrund Rechenzeit.

## Anmeldung und Standby

- **Gleich nach der Anmeldung gesperrt.** Das Design kann nach automatischer Anmeldung einmal sperren. Prüfe «Nach der Anmeldung sperren» und unterscheide automatische Anmeldung von einer Anmeldung mit Passwort. Nach dem Wechsel zurück zu Plasma kann die Sperre auch nach einer Passworteingabe erscheinen.
- **Passwort zunächst abgelehnt.** Prüfe Belegung und Feststelltaste. Warte bei zwei Bildschirmen nach dem Sperren eine Sekunde, bevor du tippst.
- **Nach dem Aufwachen fehlt die Leiste oder die Sperre verhält sich anders.** Halte getrennt fest, ob schon die Anmeldung betroffen war, ob der Rechner tatsächlich in Standby ging und was nach dem Aufwachen sichtbar war. Prüfe die Einstellungen der Sitzung für Sperre und Energie, am Notebook für Akku und Netzteil. Sichere offene Arbeiten. Prüfe die Sperre in deiner Anwesenheit, bevor du den Rechner unbeaufsichtigt lässt.

Die [Gerätetabelle](geraete.md) zeigt, was auf welchem Gerät geprüft wurde. Die Sperre unter Hyprland ist für 1.1.0 nicht freigegeben.

## Einen Fehler melden

Notiere Fassung, System, Desktop, Zahl der Bildschirme, Schritte und **eine bereinigte Meldung**. Entferne Namen, Pfade, Adressen und Zugangsdaten. Auch wenn `alpe doctor` das eigene Home oft als `~` schreibt, können persönliche Angaben übrig bleiben. Teile keine unveränderten Protokolle, Konfigurationen oder Archive. [Fehler melden](../CONTRIBUTING.md#deutsch) · [Sicherheitsprobleme vertraulich melden](../SECURITY.md#deutsch)
