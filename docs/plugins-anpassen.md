# Plugins anpassen: von Alpe 1.0 auf 1.1

Mit Alpe 1.1 heissen viele interne Namen anders als in Alpe 1.0 und in der Dux Modular Shell, auf der Alpe aufbaut.
Ein Plugin, das für 1.0 geschrieben ist, lädt unter 1.1 darum meist nicht («DankIcon is not a type», «module
"qs.DCommon.Widgets" is not installed»). Diese Anleitung ist für zwei Leser:

- **Du benutzt ein Plugin, das nicht mit Alpe kommt** (ein «fremdes» Plugin): Du passt eine eigene Kopie an – Abschnitte
  «Was der Umzug selbst tut», «Grundsatz», «Was sich ändert», «Beispiele» und «Prüfen».
- **Du schreibst ein Plugin:** Abschnitt «Für Autoren von Plugins».

Die Plugins, die mit Alpe kommen (Wetter, Radar, Sport und die übrigen unter `plugins/` im Repository), sind schon
angepasst; an ihnen ist nichts zu tun.

## Was der Umzug selbst tut

`alpe umzug` (der Wechsel einer Einrichtung von 1.0 auf 1.1; zuerst immer `alpe umzug --check`) tut für Plugins genau
das:

- **Einstellungen:** Die Einstellungen der Plugins (`plugin_settings.json`) übernimmt er nach `~/.config/alpe/`,
  ebenso, welche Plugins eingeschaltet sind.
- **Plugins, die mit Alpe kommen:** Sie kommen aus dem Paket. Liegt unter `~/.config/alpe/plugins/` eine eigene Kopie
  davon, verdeckte sie die Fassung des Pakets; der Umzug legt sie darum zur Seite nach
  `~/.config/alpe/plugins.beiseite/<Zeit>/`, wo sie unverändert bleibt. Kopien davon unter `~/.config/dms/plugins/`
  bleiben liegen, bis `alpe umzug aufraeumen` (nach dem Neustart) sie entfernt.
- **Fremde Plugins:** Er kopiert sie nicht und ändert nichts an ihnen. Sie bleiben unter `~/.config/dms/plugins/`, wo
  Alpe 1.0 sie liest. Der Probelauf kann auf alte Namen hinweisen. Prüfe auch schon vorhandene Kopien unter
  `~/.config/alpe/plugins/`. Die Anleitung findest du im Paket unter
  `/usr/share/doc/alpe-shell/plugins-anpassen.md`, im Netz auf GitHub zur Fassung von Alpe.
- **Was er nicht tut:** Er schreibt kein fremdes Plugin um. Das ist deine Kopie (unten) bzw. Sache des Autors.

## Grundsatz: zwei Ordner, die alte Kopie bleibt

| Ordner | Wer liest ihn | Was dort liegt |
|---|---|---|
| `~/.config/dms/plugins/` | Alpe 1.0 | die Plugins wie bisher – **nicht anfassen**, solange auf dem Rechner noch 1.0 läuft |
| `~/.config/alpe/plugins/` | Alpe 1.1 | die angepasste Fassung |

Du kopierst das Plugin aus dem alten Ordner in den neuen und änderst nur die Kopie. So läuft 1.0
unverändert weiter, und 1.1 findet beim ersten Start schon die passende Fassung. Der Umzug
(`alpe umzug`) überschreibt eine Fassung, die unter `~/.config/alpe/plugins/` schon
liegt, nicht.

Die Befehle unten sind für fish geschrieben, ein Befehl pro Zeile. In fish sucht `**.qml` auch in allen Unterordnern;
in bash und zsh trifft dieselbe Zeile nur die Dateien im obersten Ordner – dort die Zeilen darum in fish ausführen (etwa
nach `fish` im Terminal; falls nicht installiert: Paket `fish`).

**Drei Regeln, damit kein Befehl am falschen Ort läuft:**

1. **Jeder Block gilt nur, wenn der Prüfbefehl am Anfang des Blocks den Ordner des Plugins nennt.**
   Meldet `ls` «nicht gefunden», liegt das Plugin auf diesem Rechner nicht: den ganzen Block auslassen.
2. **Kein `cd`, keine relativen Muster.** Jeder `sed`-Befehl nennt den vollen Pfad unter
   `~/.config/alpe/plugins/<Plugin>/`. Einen Befehl nie auf ein Muster wie `**.qml` ohne Pfad
   davor kürzen – er träfe alle QML-Dateien unter dem Ordner, in dem das Terminal gerade steht.
3. **Nur mit einem freien Zielpfad fortfahren.** Ist schon eine Kopie vorhanden, sichere sie unter einem
   neuen Namen ausserhalb beider Plugin-Ordner. Prüfe vor dem nächsten Versuch, ob die Sicherung vollständig
   ist und das Ziel frei ist. Unterbrich die Arbeit bei unerwarteten Verknüpfungen oder einem Kopierfehler.
   Die Beispiele verwenden GNU `cp` mit `-T` gegen verschachtelte Kopien und `--update=none-fail` gegen
   das Überschreiben von Dateien. Ändere nur die neue Kopie. Prüfe fremden Code vor dem Einschalten.

Die Pfade setzen den Standardort `~/.config` voraus. Hast du `XDG_CONFIG_HOME` geändert, passe die
Pfade an. Führe nur Befehle für die von dir verwendete Fassung des Plugins aus.

## Was sich ändert

| Bisher | Alpe 1.1 |
|---|---|
| `import qs.DCommon.Widgets` | `import qs.Alpe.Widgets` |
| `DButton`, `DTextField`, `DActionButton` … (aus `qs.DCommon.Widgets`) | `AlpeButton`, `AlpeTextField`, `AlpeActionButton` … |
| `DankIcon`, `DankSlider`, `DankButton` … (aus `qs.Widgets`) | `AlpeIcon`, `AlpeSlider`, `AlpeButton` … aus `qs.Alpe.Widgets` |
| `DModal`, `DPopout`, `DTooltip` … und `DankModal`, `DankPopout`, `DankTooltip`, `DankOSD`, `DankSeekbar`, `DankSlideout`, `DankBackdrop`, `DankFloatingWindow`, `DankFocusGrab`, `DankAnimatedAlbumArt` (aus `qs.Modals.Common`, `qs.Widgets`) | `AlpeModal`, `AlpePopout`, `AlpeTooltip` … – **das Modul bleibt** (`qs.Modals.Common` bzw. `qs.Widgets`), kein Import von `qs.Alpe.Widgets` nötig |
| `DankAnim`, `DankColorAnim`, `DankSocket` (aus `qs.Common`) | `AlpeAnim`, `AlpeColorAnim`, `AlpeSocket` aus `qs.Alpe.Common` |
| `import qs.Modules.DDash` | `import qs.Alpe.Dash` |
| Programm `dms` (`dms notify`, `dms ipc call …`, `dms cl copy`) | `alpe-dienst` (gleiche Unterbefehle) |
| `plugin.json`: `requires_dms` | `requires_alpe` (bezieht sich auf die Version von Alpe, siehe unten) |
| `plugin.json`: Fähigkeit `dankbar-widget` | `bar-widget` |
| `plugin.json`: `"requires": ["dms"]` | `"requires": ["alpe-dienst"]` |
| Ablage `~/.config/DankMaterialShell/plugins/` bzw. `~/.config/dms/plugins/` | `~/.config/alpe/plugins/` |

Unverändert bleiben `qs.Common`, `qs.Services`, `qs.Modules.Plugins`, `qs.Modals.Common` (als
Modul) und die Plugin-ID. Die Einstellungen der Plugins (`plugin_settings.json`) überträgt der
Umzug. Die Seite der Einstellungen heisst weiterhin `plugins`
(`alpe-dienst ipc call settings openWith plugins`).

**Ein alter Typ, zwei alte Namen, ein neuer.** `DButton` und `DankButton`, `DDropdown` und
`DankDropdown`, `DToggle` und `DankToggle` (und alle anderen Paare) werden zu demselben Typ
`AlpeButton`, `AlpeDropdown`, `AlpeToggle`. Das ist kein Zusammenlegen zweier Bauteile: Die
`Dank*`-Namen waren schon in der Dux Modular Shell reine Weiterleitungen auf die `D*`-Typen, und
Alpe 1.1 hat nur umbenannt. Eigenschaften, Signale und Funktionen sind dieselben wie vorher (geprüft
gegen den Stand des Ursprungs für `Button`, `Dropdown`, `Toggle`, `ListView`, `Spinner`, `Icon`,
`Slider`, `ActionButton`, `TextField`); `AlpeListView` und `AlpeSpinner` gibt es.

**`requires_alpe`.** Die Angabe in `plugin.json` wird mit der Fassung von Alpe verglichen (in der
Ausgabe von `alpe version`, im Quelltext `Brand.version`). Erlaubt sind `>=`, `>`, `<=`, `<` und `=` vor einer Fassung
wie `1.1`; ohne Zeichen gilt `>=`. Passt sie nicht, zeigt die Seite «Plugins» einen Hinweis («Braucht Alpe …», in
englischer Oberfläche «Requires Alpe …»),
geladen wird das Plugin trotzdem – die Angabe ist ein Hinweis, keine Sperre. In dieser Anleitung steht `">=1.1"`.
Die Prüfung vergleicht nur die drei Zahlen. Eine fehlende dritte Zahl wird zu null, der Zusatz
`-rc.3` bleibt ausser Betracht. Für `1.1.0-rc.3` sind `>=1.1` und `>=1.1.0` daher beide erfüllt.
Die mitgelieferten Plugins verwenden `>=1.1.0`.

`import qs.Widgets` bleibt nur stehen, wenn die Datei ausser den `Dank*`-Typen noch andere Typen
daraus benutzt. Steht beides da, gewinnt bei gleichen Namen der zuletzt importierte Typ.

## Beispiele: drei verbreitete Plugins

Die folgenden Blöcke zeigen den Weg an drei Plugins, die für die Dux Modular Shell geschrieben sind und nicht mit Alpe
kommen. Für ein anderes Plugin gehst du gleich vor: kopieren, die alten Namen aus der Tabelle oben ersetzen, prüfen.

### hueManager (derethil/dms-hue-manager)

Benutzt `DankIcon`, `DankSlider`, `DankListView`, `DankToggle`, `DankDropdown`, `DankButton`
aus `qs.Widgets` in `src/HueSettings.qml` und `src/Widgets/*.qml`. Kein Aufruf von `dms` im
Plugin selbst (nur in `devenv.nix`, für die Entwicklung).

Zuerst prüfen, ob das Plugin auf diesem Rechner liegt und ob es die Kopie noch nicht gibt – die
erste Zeile muss den Ordner nennen, die zweite «nicht gefunden» melden:

```
ls -d ~/.config/dms/plugins/hueManager
ls -d ~/.config/alpe/plugins/hueManager
```

Nur dann:

```
mkdir -p ~/.config/alpe/plugins
cp -rT --update=none-fail ~/.config/dms/plugins/hueManager ~/.config/alpe/plugins/hueManager
sed -i -E 's/\bDank(Icon|Slider|ListView|Toggle|Dropdown|Button)\b/Alpe\1/g' ~/.config/alpe/plugins/hueManager/src/**.qml
sed -i -E 's/^import qs\.Widgets$/import qs.Widgets\nimport qs.Alpe.Widgets/' ~/.config/alpe/plugins/hueManager/src/**.qml
```

**Die letzte Zeile (Import) darf nur einmal laufen.** Sie hängt hinter jedes `import qs.Widgets`
eine Zeile `import qs.Alpe.Widgets`; ein zweiter Lauf hängt sie noch einmal an, und der Import
steht doppelt. Das schadet beim Laden nicht, ist aber unsauber. Nachsehen (gibt nichts aus, wenn
keine Datei den Import mehr als einmal hat):

```
grep -rc --include='*.qml' '^import qs.Alpe.Widgets' ~/.config/alpe/plugins/hueManager | grep -v ':[01]$'
```

`plugin.json`: **keine Änderung nötig.** Die Datei von hueManager 0.5.0 enthält weder
`requires_dms` noch eine Fähigkeit `dankbar-widget` noch `"requires"` (nur `id`, `name`,
`description`, `version`, `author`, `icon`, `type`, `component`, `settings`, `permissions`).
Freiwillig: die Beschreibung «from DMS» anpassen und `"requires_alpe": ">=1.1"` ergänzen. Hat eine
neuere Fassung des Plugins einen der drei Einträge, gelten die Zeilen aus dem Abschnitt zu
calculator.

Das Plugin sucht `openhue` und `jq` mit dem Programm `which`. Bleibt es bei «Pairing…» stehen, obwohl beide da sind, fehlt
meist `which` (`command -v which` gibt dann nichts aus): das Paket `which` installieren.

### sathiAi (Shinda Singh)

Benutzt `qs.DCommon.Widgets` mit `DActionButton`, `DTextField`, `DDropdown`, `DButton`,
`DToggle`, `DSpinner`, ausserdem `ConfirmModal` aus `qs.Modals.Common` (bleibt) und ruft
`dms notify` sowie `dms ipc call settings openWith plugins` auf. `ui/DankRectangle.qml` ist eine
eigene Datei des Plugins und darf so heissen; umbenennen ist freiwillig. Eigene Änderungen an der
alten Kopie (etwa ein anderes Symbol in `Sathi.qml`) kommen mit der Kopie mit.

Zuerst prüfen: Die erste Zeile muss den Ordner nennen, die zweite «nicht gefunden» melden.

```
ls -d ~/.config/dms/plugins/sathiAi
ls -d ~/.config/alpe/plugins/sathiAi
```

Nur dann:

```
mkdir -p ~/.config/alpe/plugins
cp -rT --update=none-fail ~/.config/dms/plugins/sathiAi ~/.config/alpe/plugins/sathiAi
sed -i -E 's/^(\s*)import qs\.DCommon\.Widgets/\1import qs.Alpe.Widgets/' ~/.config/alpe/plugins/sathiAi/**.qml
sed -i -E 's/\bD(ActionButton|TextField|Dropdown|Button|Toggle|Spinner)\b/Alpe\1/g' ~/.config/alpe/plugins/sathiAi/**.qml
sed -i -E 's/\["dms", /["alpe-dienst", /' ~/.config/alpe/plugins/sathiAi/**.qml
```

`Sathi.qml` fängt einen Fehlschlag von `notify` ab und zeigt dann eine Meldung über
`ToastService`; das funktioniert unverändert. Die dritte Zeile trifft die drei Aufrufe im Plugin
(`["dms", "notify", …` in `Sathi.qml`, `["dms", "ipc", "call", "settings", "openWith", "plugins"]`
in `ui/ChatBottomBar.qml` und `ui/EmptyChatState.qml`); die Seite `plugins` heisst in 1.1 gleich.
Die erste Zeile ersetzt den Import und kann darum gefahrlos zweimal laufen.

Beginnt eine Antwort mit «-» (etwa eine Liste), liest `notify` sie als Option, und der Hinweis bleibt aus; das war schon
unter 1.0 so. Wer es beheben will, ordnet den Aufruf in `Sathi.qml` um: zuerst `"--icon"` mit dem Pfad, dann `"--"`,
dann Titel und Text.

`plugin.json`: **keine Änderung nötig.** Die Datei von sathiAi 1.26.46 enthält weder
`requires_dms` noch eine Fähigkeit `dankbar-widget` noch `"requires"` (zusätzlich zu den üblichen
Feldern nur `"dependencies": []`). Freiwillig: `"requires_alpe": ">=1.1"` ergänzen. Der Eintrag
`dms ipc call plugins reload …` in `.vscode/settings.json` gehört zur Entwicklungsumgebung des
Autors und wird von Alpe nicht gelesen.

### calculator (rochacbruno/DankCalculator, AGPL-3.0)

Benutzt keine `Dank*`-Typen. Zu ändern sind der Aufruf der Zwischenablage (`dms cl copy`) und
zwei Einträge in `plugin.json`.

Hast du schon eine für Alpe angepasste Fassung (etwa aus einem eigenen Repository), kopierst du diese statt der Befehle
unten. Sonst zuerst prüfen: Die erste Zeile muss den Ordner nennen, die zweite «nicht gefunden» melden.

```
ls -d ~/.config/dms/plugins/calculator
ls -d ~/.config/alpe/plugins/calculator
```

Nur dann:

```
mkdir -p ~/.config/alpe/plugins
cp -rT --update=none-fail ~/.config/dms/plugins/calculator ~/.config/alpe/plugins/calculator
sed -i -E 's/\["dms", "cl", "copy"/["alpe-dienst", "cl", "copy", "--"/' ~/.config/alpe/plugins/calculator/CalculatorLauncher.qml
sed -i -E 's/"requires_dms": "[^"]*"/"requires_alpe": ">=1.1"/' ~/.config/alpe/plugins/calculator/plugin.json
sed -i -E 's/"requires": \["dms"\]/"requires": ["alpe-dienst"]/' ~/.config/alpe/plugins/calculator/plugin.json
```

Das `"--"` in der dritten Zeile trennt die Optionen vom Text. Ohne es liest das Programm ein negatives Ergebnis («-7»)
als Option und kopiert nichts.

**Hinweis zum Verlauf:** Ist in den Einstellungen des Plugins das Speichern des Verlaufs eingeschaltet, meldet das
Protokoll beim ersten Start «Read of ~/.config/alpe/plugins/calculator_history.json failed». Das Plugin legt seinen
Verlauf im Sammelordner der Plugins ab statt im eigenen Ordner; gibt es die Datei noch nicht, meldet Quickshell das
Lesen als gescheitert, und das Plugin beginnt mit leerem Verlauf. Das ist kein Fehler. Der Umzug kopiert den Ordner
`plugins/` nicht, also auch diese Datei nicht. Wer den alten Verlauf behalten will, kopiert ihn selbst (nur, wenn die
erste Zeile die Datei nennt und am Ziel noch kein Verlauf liegt):

```
ls ~/.config/dms/plugins/calculator_history.json
cp -T --update=none-fail ~/.config/dms/plugins/calculator_history.json ~/.config/alpe/plugins/calculator_history.json
```

Gibst du die angepasste Fassung weiter (auch, wenn du ein Repository damit veröffentlichst),
verlangt die AGPL (§ 5 a) gut sichtbare Hinweise, dass du sie geändert hast, mit einem Datum. Eine
vorsichtige Art, das zu erfüllen: ein Änderungsvermerk mit Datum im Kopf jeder geänderten Quelldatei
(etwa oben in `CalculatorLauncher.qml`), eine `CHANGES.md`, die jede geänderte Datei nennt (auch
`README.md` und `plugin.json`), und die unveränderte `LICENSE` des Originals; jede spätere Änderung –
etwa `requires_alpe` auf `">=1.1"` – bekommt einen eigenen Eintrag mit Datum.

## Für Autoren von Plugins

Was ein Plugin für Alpe 1.1 braucht:

- **Namen nach der Tabelle oben.** Typen `Alpe…` statt `D…`/`Dank…`, `import qs.Alpe.Widgets` statt
  `qs.DCommon.Widgets`, `qs.Alpe.Dash` statt `qs.Modules.DDash`, das Programm `alpe-dienst` statt `dms`.
- **`plugin.json`:** `"requires_alpe": ">=1.1"` statt `requires_dms`; `"requires": ["alpe-dienst"]`, wenn das Plugin
  das Programm aufruft; die Fähigkeit `bar-widget` statt `dankbar-widget`. Die ID bleibt – dann findet Alpe die
  Einstellungen, die der Umzug übernommen hat, unter derselben ID wieder.
- **Ablage:** Alpe 1.1 liest Plugins unter `~/.config/alpe/plugins/`; Alpe 1.0 und die Dux Modular Shell lesen
  `~/.config/dms/plugins/`.
- **Eine Fassung für beide geht nicht:** Die Typen heissen in 1.0 und 1.1 verschieden, ein Plugin lädt nur in einer
  der beiden. Wer beide bedienen will, führt zwei Fassungen (etwa zwei Zweige oder zwei Releases) und sagt in der
  Beschreibung, welche wofür ist.
- **Texte an `alpe-dienst`:** Freier Text (Ergebnis, Antwort, Titel) kommt nach `"--"`, sonst gilt ein Text mit «-» am
  Anfang als Option: `["alpe-dienst", "cl", "copy", "--", text]`. Geheimnisse gehören nicht in eine Befehlszeile; andere
  Programme auf dem Rechner können sie dort lesen.
- **Prüfen:** die Befehle aus «Prüfen» unten auf den eigenen Ordner, dann die Ladeprobe (unten), dann unter 1.1 das
  Plugin unter «Plugins» einschalten und das Protokoll ansehen (`alpe log`).

### Vorlage

Ein vollständiges kleines Plugin: ein Zähler in der Leiste mit Fenster und einer Einstellung. Es braucht weder Netz noch
Konto. Drei Dateien in einem Ordner `beispielZaehler`:

`plugin.json`

```json
{
  "id": "beispielZaehler",
  "name": "Beispiel Zähler",
  "description": "Zählt in der Leiste, mit wählbarer Schrittweite",
  "version": "1.0.0",
  "author": "Dein Name",
  "icon": "add_circle",
  "type": "widget",
  "component": "./Widget.qml",
  "settings": "./Settings.qml",
  "requires_alpe": ">=1.1",
  "permissions": ["settings_read", "settings_write"]
}
```

`Widget.qml`

```qml
import QtQuick
import qs.Common
import qs.Alpe.Widgets
import qs.Modules.Plugins

PluginComponent {
    id: root

    property int stand: 0
    readonly property int schritt: pluginData.schritt ?? 1

    horizontalBarPill: Component {
        StyledText {
            text: root.stand
            color: Theme.surfaceText
        }
    }

    verticalBarPill: horizontalBarPill

    popoutContent: Component {
        PopoutComponent {
            headerText: "Zähler"

            AlpeButton {
                text: "+" + root.schritt
                iconName: "add"
                onClicked: root.stand += root.schritt
            }
        }
    }
}
```

`Settings.qml`

```qml
import QtQuick
import qs.Modules.Plugins

PluginSettings {
    pluginId: "beispielZaehler"

    SliderSetting {
        settingKey: "schritt"
        label: "Schrittweite"
        defaultValue: 1
        minimum: 1
        maximum: 10
    }
}
```

`pluginId` in den Einstellungen und `id` in `plugin.json` müssen übereinstimmen. Ohne die Berechtigung
`settings_write` speichert die Seite nichts.

### Ladeprobe ohne den eigenen Schreibtisch

So lädt ein Plugin mit den echten Modulen von Alpe, ohne dass die laufende Oberfläche oder die eigenen Einstellungen
beteiligt sind. Nötig ist `kwin_wayland`; `QT_QPA_PLATFORM=offscreen` allein genügt nicht, weil die Module ein
Wayland-Fenster brauchen. Der virtuelle Compositor öffnet kein sichtbares Fenster.

Verwende für die Probe eine eigene Testsitzung ohne persönliche Daten und nur ein geprüftes Plugin.
Die folgenden Befehle setzen das installierte Arch-Paket und den Standardpfad für die Konfiguration voraus.
Lege zuerst einen leeren Ordner an, auf den nur du Zugriff hast.

```fish
mkdir -m 700 /tmp/plugin-probe
```

**Bei einem Fehler sofort anhalten.** Verwende keinen bestehenden Probeordner. Führe die
folgenden Zeilen einzeln aus. `unlink` entfernt nur den eben erstellten Verweis auf `shell.qml`.

```
mkdir -p -m 700 /tmp/plugin-probe/shell /tmp/plugin-probe/config/alpe/plugins /tmp/plugin-probe/laufzeit
ln -s /usr/share/alpe/shell/* /tmp/plugin-probe/shell/
unlink /tmp/plugin-probe/shell/shell.qml
cp -r ~/.config/alpe/plugins/beispielZaehler /tmp/plugin-probe/config/alpe/plugins/
echo '{"beispielZaehler": {"enabled": true}}' > /tmp/plugin-probe/config/alpe/plugin_settings.json
```

Diese Datei als `/tmp/plugin-probe/shell/shell.qml` speichern:

```qml
import QtQuick
import Quickshell
import qs.Services

ShellRoot {
    id: root
    readonly property var plugins: PluginService.availablePlugins

    FloatingWindow {
        implicitWidth: 900
        implicitHeight: 700
        Item {
            id: flaeche
            anchors.fill: parent
        }
    }

    function probe(id, teil, komponente) {
        const objekt = komponente?.createObject(flaeche, teil === "Widget" ? { pluginId: id, pluginService: PluginService } : {});
        console.log("PROBE", id, teil, objekt ? "lädt" : "FEHLER " + (komponente?.errorString() ?? "keine Komponente"));
    }

    Timer {
        interval: 4000
        running: true
        onTriggered: {
            for (const id of Object.keys(root.plugins).filter(i => root.plugins[i].source === "user")) {
                const fehler = PluginService.pluginLoadErrors[id];
                console.log("PROBE", id, root.plugins[id].loaded ? "eingeschaltet" : "FEHLER " + (fehler ? fehler.title + " " + fehler.details : "nicht eingeschaltet"));
                if (!root.plugins[id].loaded)
                    continue;
                if (PluginService.pluginWidgetComponents[id])
                    root.probe(id, "Widget", PluginService.pluginWidgetComponents[id]);
                if (root.plugins[id].settingsPath)
                    root.probe(id, "Einstellungen", Qt.createComponent("file://" + root.plugins[id].settingsPath));
            }
            Qt.quit();
        }
    }
}
```

Starten (die lange Zeile ist ein einziger Befehl) und das Ergebnis lesen:

```
env -u ALPE_SOCKET -u DISPLAY -u WAYLAND_DISPLAY -u QT_QPA_PLATFORM HOME=/tmp/plugin-probe XDG_CONFIG_HOME=/tmp/plugin-probe/config XDG_STATE_HOME=/tmp/plugin-probe/state XDG_CACHE_HOME=/tmp/plugin-probe/cache XDG_DATA_HOME=/tmp/plugin-probe/data XDG_RUNTIME_DIR=/tmp/plugin-probe/laufzeit dbus-run-session -- kwin_wayland --virtual --no-lockscreen --exit-with-session "quickshell -p /tmp/plugin-probe/shell" > /tmp/plugin-probe/protokoll.txt 2>&1
grep PROBE -A1 /tmp/plugin-probe/protokoll.txt
grep config/alpe/plugins /tmp/plugin-probe/protokoll.txt
```

`-u ALPE_SOCKET` ist nötig: Ohne es verbindet sich die Probe mit dem Dienst der laufenden Oberfläche und verstellt dort
etwa «Vor dem Standby sperren».

Für die Vorlage stehen dort «PROBE beispielZaehler eingeschaltet», «… Widget lädt» und «… Einstellungen lädt»; die
letzte Zeile gibt nichts aus, sie zeigt sonst Warnungen aus dem Plugin mit Datei und Zeile. Erscheint gar keine Zeile
mit PROBE, hat die Probe selbst nicht funktioniert – dann das ganze Protokoll lesen. Ist kein Grafikgerät da (etwa in
einem Container), lädt das Plugin trotzdem, gezeichnet wird dann nichts.

Die Probe prüft das Laden. Prüfe die Funktionen getrennt. **Programme und Netzzugriffe des Plugins laufen dabei echt.**
Veröffentliche weder das vollständige Protokoll noch persönliche Daten daraus.

Bewahre bei Bedarf deine eigenen Ergebnisse privat auf. Beginne eine neue Probe nur mit einem freien Zielpfad.

Unter 1.1 liest `alpe-dienst ipc call plugin-scan reload beispielZaehler` ein eingeschaltetes Plugin nach einer Änderung
an seiner Hauptdatei neu, ohne Neustart der Oberfläche. Nach Änderungen an weiteren QML-Dateien des Plugins braucht es
`alpe restart`, sonst gilt der alte Inhalt weiter, auch ein schon behobener Fehler.

## Prüfen

Vor dem Wechsel auf 1.1 – in der Kopie darf keine alte Stelle mehr stehen. Die Befehle stehen für die drei Beispiele;
für ein anderes Plugin ersetzt du den Ordnernamen am Ende der Zeile.

**1. Bekannte alte Stellen.** Jeder Befehl gibt nichts aus, wenn alles angepasst ist. Bei sathiAi
bleiben die eigene Datei `ui/DankRectangle.qml` und ihre Verwendung als Treffer stehen; das ist
in Ordnung.

```
grep -rn -E --include='*.qml' --include='plugin.json' '\bDank[A-Z]|qs\.DCommon|qs\.Modules\.DDash|\["dms"|requires_dms|dankbar-widget' ~/.config/alpe/plugins/hueManager
grep -rn -E --include='*.qml' --include='plugin.json' '\bDank[A-Z]|qs\.DCommon|qs\.Modules\.DDash|\["dms"|requires_dms|dankbar-widget' ~/.config/alpe/plugins/sathiAi
grep -rn -E --include='*.qml' --include='plugin.json' '\bDank[A-Z]|qs\.DCommon|qs\.Modules\.DDash|\["dms"|requires_dms|dankbar-widget' ~/.config/alpe/plugins/calculator
```

**2. Breite Suche nach `dms`, von Hand durchsehen.** Das Muster oben findet `["dms"` nur, wenn es
so auf einer Zeile steht. Ein Aufruf in einem mehrzeiligen Array, in einem `sh -c`-Text oder in
einer zusammengesetzten Zeichenkette fällt durch. Darum zusätzlich jede Stelle mit dem Wort `dms`
ansehen (Gross- und Kleinschreibung egal) und einzeln entscheiden. Unbedenklich sind Texte und
Kommentare (Beschreibung «from DMS», README, `CHANGES.md`), Dateien der Entwicklungsumgebung
(`devenv.nix`, `.vscode/`) und beim calculator der Vermerk im Kopf von `CalculatorLauncher.qml`;
anzupassen ist jeder Aufruf des Programms `dms`.

```
grep -rn -i -w --exclude-dir=.git 'dms' ~/.config/alpe/plugins/hueManager
grep -rn -i -w --exclude-dir=.git 'dms' ~/.config/alpe/plugins/sathiAi
grep -rn -i -w --exclude-dir=.git 'dms' ~/.config/alpe/plugins/calculator
```

**3. Typen ohne Import.** Zwei kurze Befehle je Plugin, ohne Pipe (lange Zeilen mit Pipe brechen
beim Einfügen um). Der erste nennt die Dateien, die einen `Alpe…`-Typ benutzen, der zweite die
Dateien, denen `import qs.Alpe.Widgets` fehlt. **Keine Datei aus der ersten Liste darf in der
zweiten stehen.** Eine Datei in beiden Listen ist nur dann in Ordnung, wenn sie ausschliesslich
Typen benutzt, deren Modul geblieben ist (`AlpeModal` aus `qs.Modals.Common`; `AlpePopout`,
`AlpeTooltip` und die anderen aus der Tabelle oben aus `qs.Widgets`). Beim calculator bleibt die
erste Liste leer (er benutzt keine solchen Typen), die zweite nennt dann alle seine QML-Dateien.

```
grep -rlE --include='*.qml' '\bAlpe[A-Z]' ~/.config/alpe/plugins/hueManager
grep -rL --include='*.qml' 'import qs.Alpe.Widgets' ~/.config/alpe/plugins/hueManager
```

```
grep -rlE --include='*.qml' '\bAlpe[A-Z]' ~/.config/alpe/plugins/sathiAi
grep -rL --include='*.qml' 'import qs.Alpe.Widgets' ~/.config/alpe/plugins/sathiAi
```

```
grep -rlE --include='*.qml' '\bAlpe[A-Z]' ~/.config/alpe/plugins/calculator
grep -rL --include='*.qml' 'import qs.Alpe.Widgets' ~/.config/alpe/plugins/calculator
```

**4. Die alte Kopie ist unverändert.** Ist die alte Kopie ein Git-Klon, zeigt `git status` es
direkt. Der erste Befehl sagt, ob sie einer ist (`true`); der zweite gibt dann nichts aus:

```
git -C ~/.config/dms/plugins/hueManager rev-parse --is-inside-work-tree
git -C ~/.config/dms/plugins/hueManager status --short
git -C ~/.config/dms/plugins/sathiAi rev-parse --is-inside-work-tree
git -C ~/.config/dms/plugins/sathiAi status --short
git -C ~/.config/dms/plugins/calculator rev-parse --is-inside-work-tree
git -C ~/.config/dms/plugins/calculator status --short
```

Bei sathiAi zeigt `git status` auch eigene Änderungen, die es schon vor der Anpassung gab; sie
sind kein Fehler. Meldet der erste Befehl einen Fehler («kein Git-Repository»), als Ausweg die
alte mit der neuen Kopie vergleichen. **Unterscheiden dürfen sich nur die Dateien, die die
`sed`-Zeilen oben angepasst haben** (bei hueManager QML-Dateien unter `src/`, bei sathiAi
QML-Dateien, beim calculator `CalculatorLauncher.qml` und `plugin.json`); jede andere Zeile der
Ausgabe heisst, dass an einer der beiden Kopien noch etwas geändert wurde:

```
diff -rq ~/.config/dms/plugins/hueManager ~/.config/alpe/plugins/hueManager
diff -rq ~/.config/dms/plugins/sathiAi ~/.config/alpe/plugins/sathiAi
diff -rq ~/.config/dms/plugins/calculator ~/.config/alpe/plugins/calculator
```

Unter 1.1: Plugin in den Einstellungen unter «Plugins» einschalten. Lädt es nicht, steht der Grund
auf derselben Seite beim Plugin (ein Klick auf das Fehlersymbol zeigt den ganzen Text) und im Protokoll
(`journalctl --user -u alpe.service -b`). Bei einer übersehenen alten Stelle steht dort «Für ein älteres Alpe geschrieben»
mit dem alten Namen und dem Pfad dieser Anleitung, darunter die Meldung von Qt mit Datei und Zeile: «… is not a type» oder
«module … is not installed». Beginnt sie mit «Type … unavailable» und einer Datei des Plugins, folgt die eigentliche
Ursache in der nächsten Zeile. Lag sie in einer weiteren QML-Datei, verschwindet die Meldung nach der Korrektur erst mit
`alpe restart`.

Erscheint ein neu kopiertes Plugin nicht auf der Seite, prüfe zuerst den Filter. Die Vorgabe «Aktiviert»
blendet ausgeschaltete Plugins aus. Stosse bei Bedarf eine neue Suche an. Warte einen Moment vor dem
zweiten Befehl, da die Suche asynchron läuft. Die Liste umfasst höchstens 256 Einträge.

```
alpe-dienst ipc call plugin-scan scan
alpe-dienst ipc call plugin-scan list
```

Ein Aufruf von `dms` fällt beim Laden nicht auf: Das Plugin lädt, und erst die Funktion (Kopieren, Hinweis) bleibt ohne
Wirkung. Darum gehört die breite Suche oben (2.) immer dazu.
