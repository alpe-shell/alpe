pragma ComponentBehavior: Bound

import QtQuick
import Quickshell
import qs.Common
import qs.Services
import qs.Alpe.Widgets
import qs.Modules.Settings.Widgets

// Alpe: Leistung. Was Oberfläche und Dienst gerade an Speicher und Rechenzeit brauchen
// (scripts/alpe-perf.py, nur solange die Seite offen ist), und Schalter für Teile, die nicht
// jeder braucht: im Dienst (~/.config/alpe/aus, wirkt nach einem Neustart der Shell, nur mit
// dem eigenen Dienst) und in der Oberfläche (Einstellungen der Shell, wirken sofort).
Item {
    id: root

    property var parentModal: null
    // Beim animierten Seitenwechsel sind beide Tabs kurz sichtbar, aber nur einer ist aktiv.
    property bool pageActive: true

    property var info: null
    property bool measurementFailed: false
    property double measurementDeadline: 0
    property bool refreshPending: false
    property bool restartNeeded: false
    readonly property int measurementTimeout: 10000
    readonly property string script: Quickshell.shellDir + "/scripts/alpe-perf.py"

    function isStringList(value) {
        return Array.isArray(value) && value.every(name => typeof name === "string");
    }

    function parseMeasurement(output) {
        let data;
        try {
            data = JSON.parse(output);
        } catch (e) {
            return null;
        }
        // Die Liste darf leer sein. Optionale Felder müssen, wenn vorhanden, zum Messformat passen.
        if (!Array.isArray(data?.processes) || !isStringList(data.off)
                || !Number.isFinite(data.totalPss) || !Number.isFinite(data.memTotal) || !Number.isFinite(data.memAvailable)
                || (data.ownBackend !== undefined && typeof data.ownBackend !== "boolean")
                || (data.arenaLimited !== undefined && typeof data.arenaLimited !== "boolean")
                || (data.parts !== undefined && !isStringList(data.parts)))
            return null;
        for (const p of data.processes) {
            if (typeof p?.name !== "string" || !Number.isFinite(p.pid) || !Number.isFinite(p.threads)
                    || !Number.isFinite(p.pss) || !Number.isFinite(p.cpu)
                    || (p.exe !== undefined && typeof p.exe !== "string")
                    || (p.arenaLimited !== undefined && typeof p.arenaLimited !== "boolean")
                    || (p.rss !== undefined && !Number.isFinite(p.rss))
                    || (p.private !== undefined && !Number.isFinite(p.private))
                    || (p.rss !== undefined && p.rss !== 0 && p.private === undefined))
                return null;
        }
        return data;
    }

    function refresh() {
        // Proc teilt die Rückruffunktion je Kennung. Weitere Anfragen bis zur Antwort bündeln.
        if (Date.now() < measurementDeadline)
            refreshPending = true;
        else
            Qt.callLater(measure);
    }

    function measure() {
        if (!pageActive || !visible)
            return;
        // Fehlt auch nach der Frist ein Abschluss, darf er den nächsten Takt nicht blockieren.
        if (measurementDeadline) {
            releaseMeasurement();
            measurementFailed = true;
        }
        measurementDeadline = Date.now() + measurementTimeout;
        refreshPending = false;
        Proc.runCommand("alpe-perf", ["python3", "-I", script], (output, code) => {
            root.measurementDeadline = 0;
            const next = code === 0 ? root.parseMeasurement(output) : null;
            if (next !== null) {
                // Der Pakethinweis verschiebt die Schalter bereits beim Zuweisen.
                const showPackageNote = !next.ownBackend;
                if (page.visible && packageNote.visible !== showPackageNote) {
                    page.rememberFocus();
                    if (!page.moving && !page.isMomentumActive)
                        page.packageScroll = page.contentY;
                }
                root.info = next;
            }
            root.measurementFailed = next === null;
            if (root.refreshPending)
                root.refresh();
        }, 0, measurementTimeout, root);
    }

    function releaseMeasurement() {
        if (measurementDeadline)
            Proc.release("alpe-perf");
        measurementDeadline = 0;
        refreshPending = false;
    }

    // Mehrere Seitenwahlen im selben Durchlauf können beim bisherigen Tab bleiben.
    function releaseInactiveMeasurement() {
        if (!pageActive)
            releaseMeasurement();
    }

    onPageActiveChanged: if (!pageActive) Qt.callLater(releaseInactiveMeasurement)
    onVisibleChanged: if (!visible) releaseMeasurement()
    Component.onDestruction: releaseMeasurement()

    Timer {
        interval: 3000
        repeat: true
        triggeredOnStart: true
        running: root.visible
        onTriggered: root.refresh()
    }

    function mb(kb) {
        return (kb / 1024).toFixed(kb < 102400 ? 1 : 0) + " MB";
    }

    function setPart(name, off) {
        Proc.runCommand("alpe-perf-off-" + name, ["python3", "-I", script, "off", name, off ? "on" : "off"], () => {
            root.restartNeeded = true;
            root.refresh();
        }, 0, 10000);
    }

    // Teile des Dienstes: [Name, Titel, Beschreibung]
    readonly property var parts: [
        ["bluetooth", "Bluetooth", "Geräte, Akkustände und Kopplung über BlueZ. Aus, wenn der Rechner kein Bluetooth nutzt."],
        ["wellbeing", "Digitales Wohlbefinden", "Erfasst Bildschirmzeit je Programm für die Statistik und App-Limits."],
        ["clipboard", "Verlauf der Zwischenablage", "Merkt sich Kopiertes; ohne ihn bleibt nur das Einfügen des Letzten."],
        ["location", "Standort", "Für Nachtlicht und Dunkelmodus nach Sonnenstand. Das Wetter von MeteoSchweiz braucht ihn nicht."],
        ["trayrecovery", "Tray-Wiederherstellung", "Holt Symbole im Systembereich nach einem Absturz von Programmen zurück."],
        ["evdev", "Tastatur-Ereignisse", "Für die Anzeigen von Feststell- und Num-Taste."],
        ["notifyactions", "Aktionen in Mitteilungen", "Knöpfe in Mitteilungen anderer Programme."]
    ]

    // Teile der Oberfläche: [Einstellung, Titel, Beschreibung, an ist teuer?]
    readonly property var uiParts: [
        ["audioVisualizerEnabled", "Audio-Visualisierung", "Startet cava, solange Musik läuft; kostet dauernd etwas CPU."],
        ["launcherHistoryEnabled", "Verlauf im Starter", "Merkt sich gestartete Programme für die Reihenfolge."],
        ["notificationHistoryEnabled", "Verlauf der Mitteilungen", "Hält alte Mitteilungen im Speicher."],
        ["soundsEnabled", "Systemklänge", "Klänge bei Mitteilungen, Lautstärke usw."]
    ]

    SettingsPage {
        id: page

        // Umbruch und Pakethinweis können die Karten im selben Durchlauf mehrfach verschieben.
        property var layoutFocus

        function rememberFocus() {
            if (layoutFocus)
                return;
            const scope = root.parentModal?.modalFocusScope;
            const target = scope?.focusedItem;
            if (!target?.visualFocus || !scope.contains(page, target))
                return;
            // Vor dem Layout zählt die ganze Zeile, der Navigationsrand erst danach.
            const y = target.mapToItem(page, 0, 0).y;
            layoutFocus = { target, scroll: contentY, wasVisible: y >= 0 && y + target.height <= height };
        }

        function clearLayoutFocus() {
            layoutFocus = null;
            packageScroll = null;
        }

        // Ein Radschritt vor dem Umbruch ist die neue Ausgangslage.
        property var packageScroll: null
        property bool arranging: false
        Connections {
            target: page
            ignoreUnknownSignals: true
            function onContentYChanged() {
                if (page.packageScroll !== null && !page.arranging) {
                    page.packageScroll = page.contentY;
                    page.layoutFocus = null;
                }
            }
        }

        function layoutChanged(column) {
            if (packageScroll === null) {
                keepFocus(column);
                return;
            }
            Qt.callLater(clearLayoutFocus);
            if (moving || isMomentumActive)
                return;
            arranging = true;
            try {
                if (layoutFocus) {
                    keepFocus(column);
                } else {
                    // Nur die Begrenzung durch ein kürzeres Zwischenlayout ausgleichen.
                    column.forceLayout();
                    contentY = Math.min(packageScroll, originY + Math.max(0, contentHeight - height));
                }
            } finally {
                arranging = false;
            }
        }

        function keepFocus(column) {
            rememberFocus();
            if (!layoutFocus)
                return;
            Qt.callLater(clearLayoutFocus);
            const target = layoutFocus.target;
            if (!target?.visualFocus)
                return;
            column.forceLayout();
            // Eine vorübergehend kürzere Spalte kann den Scrollwert bereits begrenzt haben.
            if (contentY !== layoutFocus.scroll)
                contentY = Math.min(layoutFocus.scroll, originY + Math.max(0, contentHeight - height));
            const content = root.parentModal.modalFocusScope.content;
            // Eine bereits weggescrollte Zeile nicht zurückholen.
            if (!layoutFocus.wasVisible || content._inViewport(target))
                return;
            // Bei wenig Platz die Zeile ganz zeigen und den freien Rand teilen.
            const spare = height - target.height;
            if (spare >= 0 && spare < 2 * Theme.spacingL + revealInsetTop + revealInsetBottom) {
                const top = target.mapToItem(contentItem, 0, 0).y;
                contentY = Math.max(originY, Math.min(top - spare / 2, originY + contentHeight - height));
            } else {
                content._reveal(target);
            }
        }

        SettingsCard {
            width: parent.width
            iconName: "speed"
            title: "Verbrauch"
            settingKey: "alpePerformance"
            tags: ["leistung", "ram", "speicher", "cpu", "performance"]

            onHeightChanged: page.layoutChanged(parent)

            SettingsNoteRow {
                visible: root.info === null || root.measurementFailed
                noteIconName: root.measurementFailed ? "warning" : "info"
                neutralNote: true
                text: !root.measurementFailed ? I18n.tr("Measuring…")
                    : root.info === null ? I18n.tr("Measurement unavailable") : I18n.tr("Last measurement · Refresh failed")
            }

            Repeater {
                model: root.info ? root.info.processes : []

                SettingsRow {
                    required property var modelData
                    width: parent ? parent.width : 0
                    title: modelData.name
                    // Alpe: RSS zählt geteilte Bibliotheken und Grafiktreiber voll (so steht es im
                    // Systemmonitor); PSS teilt sie auf, «privat» gehört nur diesem Prozess.
                    subtitle: "PID " + modelData.pid + " · " + modelData.threads + " Threads" + (modelData.rss ? " · RSS " + root.mb(modelData.rss) + ", privat " + root.mb(modelData.private) : "")
                    iconName: modelData.name.startsWith("Oberfläche") ? "web_asset" : "deployed_code"
                    trailingBadge: root.mb(modelData.pss) + " · " + modelData.cpu.toFixed(1) + " % CPU"
                }
            }

            SettingsNoteRow {
                visible: root.info !== null && root.info.arenaLimited === false
                neutralNote: true
                noteIconName: "info"
                text: "Speicher-Arenen nicht begrenzt: alpe.service setzt MALLOC_ARENA_MAX=2 – das gilt nur, wenn die Shell über alpe.service läuft (alpe doctor dienst). Das hält RSS bei vielen Zeichen-Threads tiefer."
            }

            SettingsRow {
                visible: root.info !== null
                title: "Zusammen"
                subtitle: root.info ? "von " + root.mb(root.info.memTotal) + " Arbeitsspeicher, frei " + root.mb(root.info.memAvailable) + ". Gemessen als PSS: geteilte Bibliotheken zählen anteilig." : ""
                iconName: "memory"
                trailingBadge: root.info ? root.mb(root.info.totalPss) : ""
            }
        }

        SettingsCard {
            width: parent.width
            iconName: "deployed_code"
            title: "Teile des Dienstes"
            settingKey: "alpePerformanceBackend"

            onHeightChanged: if (page.layoutFocus || page.packageScroll !== null) page.layoutChanged(parent)

            SettingsNoteRow {
                id: packageNote
                neutralNote: true

                visible: root.info !== null && !root.info.ownBackend
                text: "Läuft mit dem Dienst aus dem Paket: Diese Schalter wirken erst mit einem eigenen Bau des Dienstes («alpe entwicklung ein», dann «alpe restart»)."
            }

            Repeater {
                model: root.parts

                SettingsToggleRow {
                    required property var modelData
                    width: parent ? parent.width : 0
                    text: modelData[1]
                    description: modelData[2]
                    checked: !(root.info && root.info.off.indexOf(modelData[0]) >= 0)
                    onToggled: checked => root.setPart(modelData[0], !checked)
                }
            }

            SettingsRow {
                id: restartRow
                visible: root.restartNeeded
                title: "Wirkt nach einem Neustart der Shell"
                subtitle: "Offene Fenster bleiben."
                iconName: "restart_alt"

                AlpeButton {
                    id: restartButton
                    property point pointer: Qt.point(NaN, NaN)
                    anchors.verticalCenter: parent.verticalCenter
                    text: "Neu starten"
                    variant: "tonal"
                    // Alpe: Neu starten nur bei ganz sichtbarer Taste und nur, wenn sie seit dem Druck nicht
                    // unter dem Zeiger weggerollt ist. Sonst die Taste einblenden und nichts auslösen.
                    onPressedChanged: if (pressed) pointer = mapToItem(null, pressX, pressY)
                    onPressXChanged: if (pressed) pointer = mapToItem(null, pressX, pressY)
                    onPressYChanged: if (pressed) pointer = mapToItem(null, pressX, pressY)
                    onClicked: {
                        const pressedAt = Qt.point(pointer.x, pointer.y);
                        pointer = Qt.point(NaN, NaN);
                        if (!isNaN(pressedAt.x) && !restartRow.pointerStillOver(restartButton, pressedAt)) {
                            restartRow.activationReady(restartButton);
                            return;
                        }
                        if (restartRow.activationReady(restartButton))
                            Quickshell.execDetached(Proc.shellRestartCommand);
                    }
                }
            }
        }

        SettingsCard {
            width: parent.width
            iconName: "web_asset"
            title: "Teile der Oberfläche"
            settingKey: "alpePerformanceUi"

            Repeater {
                model: root.uiParts

                SettingsToggleRow {
                    required property var modelData
                    width: parent ? parent.width : 0
                    text: modelData[1]
                    description: modelData[2]
                    checked: !!SettingsData[modelData[0]]
                    onToggled: checked => SettingsData.set(modelData[0], checked)
                }
            }
        }
    }
}
