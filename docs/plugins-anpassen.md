# Plugins für alpe 1.1.0 · Plugins for alpe

[Deutsch](#deutsch) · [English](#english) · [Beispiel / Example](#beispiel--example)

## Deutsch

### Mitgelieferte Erweiterungen

Öffne **Einstellungen → Plugins**. Ändere den Filter «Aktiviert», um auch ausgeschaltete Plugins zu sehen. `alpe einrichten` schaltet MeteoSchweiz, Radar und Sport ein. Das Niederschlagsradar braucht zusätzlich `python-h5py`. Im Sport-Plugin ist ESPN ab Werk aus. Ein Modul kann auch bei geschlossenem Dashboard Daten abrufen.

Das Paket liegt unter `/usr/share/alpe/plugins/`. Lass die Dateien dort unverändert. Für eigene Erweiterungen ist `~/.config/alpe/plugins/` vorgesehen. Bei einem anderen `XDG_CONFIG_HOME` beginnt der Pfad dort. Eine eigene Kopie mit derselben ID hat Vorrang vor der mitgelieferten Fassung. Entferne eine veraltete Kopie erst aus dem Suchpfad, wenn du sie separat gesichert hast.

### Ein Plugin beurteilen

**Plugins führen Code mit den Rechten deines Kontos aus.** Prüfe vor dem Kopieren Herkunft, Lizenz, QML-Dateien, Hilfsprogramme und Netzabfragen. Die Angaben im Manifest bilden keine Sicherheitsgrenze. Eine getrennte grafische Sitzung allein verhindert keine Zugriffe auf Dateien oder Netzwerk.

- Arbeite an einer Kopie in einem neuen Ordner und behalte das Original. Halte bei einem Kopierfehler, unerwarteten Verknüpfungen oder einem belegten Ziel an. Verwende keine pauschalen Ersetzungen über mehrere Ordner.
- Teste unbekannte Erweiterungen nur in einer getrennten Umgebung ohne persönliche Daten, Zugang zum echten Sitzungsbus oder zu laufenden Diensten. Übernimm insbesondere keinen `ALPE_SOCKET`. Programme und Netzzugriffe eines Plugins sind auch bei einer Ladeprobe echt. Halte Protokolle privat.
- Übergib freien Text als einzelnes Argument nach `--`, etwa `["alpe-dienst", "cl", "copy", "--", text]`. Damit wird ein führendes Minuszeichen als Text behandelt. Zugangsdaten gehören nie in Befehlszeilen. Andere Prozesse können sie lesen.

### Ein Widget schreiben

Das [Beispiel](#beispiel--example) zählt Klicks. Erstelle die drei Dateien in einem freien Ordner `beispielZaehler`. Prüfe sie und lege den Ordner in der Testumgebung unter `~/.config/alpe/plugins/` ab. Öffne «Plugins», aktiviere den Zähler und füge ihn der Leiste hinzu. Öffne sein Fenster, erhöhe den Wert, ändere in den Plugin-Einstellungen die Schrittweite und prüfe den nächsten Klick. Der Zählerstand gilt nur für die laufende Instanz.

Die ID in `plugin.json` und `pluginId` in `Settings.qml` müssen gleich sein. Die Einstellungen liegen standardmässig in `~/.config/alpe/plugin_settings.json`. Ohne `settings_write` kann die Einstellungsseite den Wert nicht speichern. `requires_alpe` ist ein Versionshinweis. Auch bei einer Warnung kann das Plugin geladen werden. Der Vergleich verwendet drei Zahlen, ergänzt fehlende Stellen mit null und lässt Zusätze wie `-rc.4` weg. Zulässig sind `>=`, `>`, `<=`, `<` und `=`. Ohne Operator gilt `>=`.

### Fehler eingrenzen

Ein Klick auf das Fehlersymbol zeigt Datei und Zeile. Nach «Type … unavailable» steht die Ursache oft in der nächsten Zeile. Prüfe bei «is not a type» die [Namen und Importe](#qml-und-manifest--qml-and-manifest), bei «module … is not installed» auch die benötigten Module. Prüfe eigene Hilfsprogramme gesondert. Ein Plugin kann laden, obwohl ein Aufruf erst bei einem Klick fehlschlägt.

Die [Befehle zur Diagnose](#befehle--commands) starten die Suche neu und zeigen bis zu 256 Einträge. Warte nach der Suche kurz auf das Ergebnis. Der Befehl `reload` gilt für ein eingeschaltetes Plugin nach Änderungen an der Hauptdatei. Nach Änderungen in anderen QML-Dateien kann `alpe restart` nötig sein. Das startet die ganze Oberfläche neu. Sichere offene Arbeiten. Teile keine vollständigen Ausgaben von `alpe log`.

## English

### Bundled extensions

Open **Settings → Plugins**. Change the Enabled filter to see disabled plugins. `alpe einrichten` enables MeteoSwiss, radar and sport. Precipitation radar also needs `python-h5py`. ESPN is off by default in the sport plugin. A plugin may fetch data even with the dashboard closed.

Leave the packaged files under `/usr/share/alpe/plugins/` unchanged. Put your own extensions in `~/.config/alpe/plugins/`. If you set `XDG_CONFIG_HOME`, the path starts there instead. A user copy with the same ID takes precedence over the bundled version. Back up an obsolete copy elsewhere before moving it out of the search path.

### Review a plugin

**Plugins run code with your account’s permissions.** Check the source, licence, QML files, helper programs and network requests before copying an extension. A manifest does not confine the plugin. A separate graphical session by itself cannot prevent access to your files or network.

- Work on a copy in a fresh folder and keep the original. Stop if copying fails, you find unexpected links or the destination is in use. Avoid blanket replacements across directories.
- Test unfamiliar extensions in a separate environment with no personal data or access to your real session bus or running services. In particular, do not inherit `ALPE_SOCKET`. Even a load test can run programs and make real network requests. Keep logs private.
- Pass free text as a single argument after `--`, for example `["alpe-dienst", "cl", "copy", "--", text]`. This treats a leading minus sign as text. Keep credentials out of command lines, where other processes can read them.

### Write a widget

The [example](#beispiel--example) counts clicks. Create its three files in a new `beispielZaehler` folder. Review them and place the folder under `~/.config/alpe/plugins/` in the test environment. Open Plugins, enable the counter and add it to the bar. Open its panel and increment the counter. Change the step size in the plugin’s settings and check the next click. The count lasts for the current instance only.

The ID in `plugin.json` must match `pluginId` in `Settings.qml`. The default settings file is `~/.config/alpe/plugin_settings.json`. The settings page needs `settings_write` to save a value. `requires_alpe` is advisory. A plugin can still load despite a warning. The check compares three numbers, fills in missing parts with zero and ignores suffixes such as `-rc.4`. It accepts `>=`, `>`, `<=`, `<` and `=`. The default is `>=`.

### Troubleshooting

Click the error icon for the file and line. The cause often follows “Type … unavailable” on the next line. For “is not a type”, check [names and imports](#qml-und-manifest--qml-and-manifest). For “module … is not installed”, check the required modules as well. Test helpers separately. A plugin may load even if a command fails when clicked.

The [diagnostic commands](#befehle--commands) rescan plugins and list up to 256 entries. Allow a moment after scanning before listing the results. Use `reload` after editing the main file of an enabled plugin. Other QML changes may require `alpe restart`. This restarts the entire interface. Save your work first. Keep full `alpe log` output private.

## QML und Manifest / QML and manifest

Bei Erweiterungen für die Dux Modular Shell prüfst du jede Verwendung einzeln. Beachte lokale Komponenten mit ähnlichen Namen und mehrzeilige Befehle. Erhalte die Plugin-ID, wenn sie weiterhin dieselbe Erweiterung bezeichnet.

For Dux Modular Shell extensions, check each use individually. Watch for similarly named local components and commands split over multiple lines. Keep the plugin ID if it still identifies the same extension.

| Dux Modular Shell | alpe |
|---|---|
| `qs.DCommon.Widgets` | `qs.Alpe.Widgets` |
| `DButton`, `DankButton` | `AlpeButton` |
| `DankIcon`, `DankSlider` | `AlpeIcon`, `AlpeSlider` |
| `DModal`, `DankPopout` | `AlpeModal`, `AlpePopout` |
| `DankAnim`, `DankSocket` | `AlpeAnim`, `AlpeSocket` |
| `qs.Modules.DDash` | `qs.Alpe.Dash` |
| `requires_dms` | `requires_alpe` |
| `dankbar-widget` | `bar-widget` |
| `dms` | `alpe-dienst` |

Weitere Typen folgen demselben Muster. Aus `D…` und `Dank…` wird `Alpe…`, etwa `AlpeTextField`, `AlpeDropdown` und `AlpeToggle` aus `qs.Alpe.Widgets`. `AlpeModal` bleibt in `qs.Modals.Common`. `AlpePopout`, `AlpeTooltip`, `AlpeOSD`, `AlpeSeekbar`, `AlpeSlideout`, `AlpeBackdrop`, `AlpeFloatingWindow`, `AlpeFocusGrab` und `AlpeAnimatedAlbumArt` bleiben in `qs.Widgets`. `AlpeAnim`, `AlpeColorAnim` und `AlpeSocket` kommen aus `qs.Alpe.Common`. Prüfe auch `requires` im Manifest und alle Aufrufe von Hilfsprogrammen. Bei gleichnamigen Typen ist die Reihenfolge der Importe wichtig.

Other types follow the same pattern. `D…` and `Dank…` become `Alpe…`, for example `AlpeTextField`, `AlpeDropdown` and `AlpeToggle` from `qs.Alpe.Widgets`. `AlpeModal` stays in `qs.Modals.Common`. `AlpePopout`, `AlpeTooltip`, `AlpeOSD`, `AlpeSeekbar`, `AlpeSlideout`, `AlpeBackdrop`, `AlpeFloatingWindow`, `AlpeFocusGrab` and `AlpeAnimatedAlbumArt` stay in `qs.Widgets`. Import `AlpeAnim`, `AlpeColorAnim` and `AlpeSocket` from `qs.Alpe.Common`. Check `requires` in the manifest and every helper invocation. Import order matters for types with the same name.

## Befehle / Commands

```sh
alpe-dienst ipc call plugin-scan scan
```

Nach einem Moment / After a moment

```sh
alpe-dienst ipc call plugin-scan list
```

Nur für das aktive Beispiel / Only for the enabled example

```sh
alpe-dienst ipc call plugin-scan reload beispielZaehler
```

## Beispiel / Example

`plugin.json`

```json
{
  "id": "beispielZaehler",
  "name": "Beispiel Zähler",
  "description": "Zählt in der Leiste, mit wählbarer Schrittweite",
  "version": "0.1.0",
  "author": "Dein Name",
  "icon": "add_circle",
  "type": "widget",
  "component": "./Widget.qml",
  "settings": "./Settings.qml",
  "requires_alpe": ">=1.1.0",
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
