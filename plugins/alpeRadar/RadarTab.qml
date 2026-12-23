pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Effects
import Quickshell.Io
import qs.Common
import qs.Services
import qs.Alpe.Widgets
import qs.Modules.Plugins
import qs.Alpe.Dash

DashTabComponent {
    id: root

    // Ausschnitt in LV95 (West, Sued, Ost, Nord); das Hilfsprogramm meldet denselben.
    property var extent: [2400000, 1000000, 2920000, 1370000]
    property var frames: []
    property var legend: []
    property int current: 0
    property bool playing: true
    property bool loaded: false
    property string failure: ""
    property bool incomplete: false
    property bool forecastFailed: false
    property var contentViewport: null
    property real nowMs: Date.now()

    readonly property string lastStatus: I18n.trFor(pluginId, "Letzter Stand · Aktualisierung fehlgeschlagen")
    readonly property string unavailable: I18n.trFor(pluginId, "Radar nicht verfügbar")
    readonly property string missingPackage: I18n.trFor(pluginId, "Paket python-h5py fehlt")
    readonly property bool singleFrame: frames.length === 1

    readonly property string helper: decodeURIComponent(Qt.resolvedUrl("radar").toString().replace(/^file:\/\//, ""))
    readonly property int frameCount: Number(options.frames ?? 12) || 12
    readonly property int aheadMinutes: Number(options.ahead ?? 60) || 0
    // Index des juengsten gemessenen Bildes; danach folgt die Hochrechnung.
    readonly property int nowIndex: {
        let last = -1;
        for (let i = 0; i < frames.length; i++) {
            if (!frames[i].forecast)
                last = i;
        }
        return last;
    }
    readonly property bool onForecast: frames[current]?.forecast === true
    readonly property var cities: [
        ["Zürich", 47.3769, 8.5417], ["Bern", 46.948, 7.4474], ["Genf", 46.2044, 6.1432],
        ["Basel", 47.5596, 7.5886], ["Luzern", 47.0502, 8.3093], ["St. Gallen", 47.4245, 9.3767],
        ["Lugano", 46.0037, 8.9511], ["Chur", 46.8508, 9.532], ["Sion", 46.2331, 7.3606],
        ["Lausanne", 46.5197, 6.6323]
    ]

    focusTarget: playButton
    implicitHeight: Math.max(DashMetrics.tabMinHeight, content.implicitHeight + Theme.spacingM * 2)

    // Letzter gelungener Abruf; kurzes Schliessen und Öffnen fragt nicht erneut, nach einem Fehlschlag schon.
    property real lastSuccess: 0

    onLiveChanged: {
        nowMs = Date.now();
        if (live && (failure !== "" || Math.abs(nowMs - lastSuccess) >= 60000))
            refresh();
    }
    // Mit anderer Bilderzahl oder Hochrechnung ist der geladene Film veraltet, auch wenn die Karte gerade zu ist.
    onFrameCountChanged: {
        lastSuccess = 0;
        if (live)
            refresh();
    }
    onAheadMinutesChanged: {
        lastSuccess = 0;
        if (live)
            refresh();
    }
    Component.onCompleted: {
        if (live)
            refresh();
    }

    // Naeherungsformel von swisstopo, in der Schweiz auf etwa einen Meter genau.
    function lv95(latitude, longitude) {
        const p = (latitude * 3600 - 169028.66) / 10000;
        const q = (longitude * 3600 - 26782.5) / 10000;
        return {
            east: 2600072.37 + 211455.93 * q - 10938.51 * q * p - 0.36 * q * p * p - 44.54 * q * q * q,
            north: 1200147.07 + 308807.95 * p + 3745.25 * q * q + 76.63 * p * p - 194.56 * q * q * p + 119.79 * p * p * p
        };
    }

    function refresh() {
        if (updater.running)
            return;
        updater.command = [root.helper, "update", "--frames", String(root.frameCount), "--ahead", String(root.aheadMinutes)];
        updater.running = true;
    }

    // Nur bekannte Ursachen benennen. Fehlertexte können Dateipfade und Serverantworten enthalten.
    function diagnosis(data) {
        const raw = typeof data?.error === "string" ? data.error : "";
        // Beim Ausfall aller Bilder trägt der erste Befund zusätzlich eine Uhrzeit.
        const error = raw.replace(/^kein Bild umgerechnet: \d\d:\d\d: /, "");
        if (data?.missing === "python-h5py" || error === "Das Paket python-h5py fehlt.")
            return missingPackage;
        // Eine HTTP-Antwort belegt, dass der Server erreichbar war. Der Helfer
        // meldet den Status bei der Bildliste in einer anderen Form als beim Bild.
        const listError = /^keine Radarbilder gefunden \(\d{8}-ch: HTTP (\d{3})\b/.exec(error);
        const status = listError?.[1] ?? /^HTTP Error (\d{3})\b/.exec(error)?.[1];
        switch (status) {
        case "401":
        case "403":
            return I18n.trFor(pluginId, "Zugriff verweigert");
        case "404":
            return listError ? I18n.trFor(pluginId, "Liste nicht gefunden") : I18n.trFor(pluginId, "Bild nicht gefunden");
        case "408":
        case "504":
            return I18n.trFor(pluginId, "Zeitüberschreitung");
        case "429":
            return I18n.trFor(pluginId, "Zu viele Anfragen");
        case "503":
            return I18n.trFor(pluginId, "Dienst nicht verfügbar");
        }
        if (status?.startsWith("5"))
            return I18n.trFor(pluginId, "Serverfehler");
        if (status)
            return I18n.trFor(pluginId, "Abruf fehlgeschlagen");
        if (error.startsWith("keine Radarbilder gefunden"))
            return I18n.trFor(pluginId, "Keine Bilder gefunden");
        if (error.startsWith("[Errno 28]"))
            return I18n.trFor(pluginId, "Speicher voll");
        if (error.startsWith("[Errno 13]"))
            return I18n.trFor(pluginId, "Zugriff verweigert");
        if (error.startsWith("[Errno 2]"))
            return I18n.trFor(pluginId, "Datei oder Ordner fehlt");
        if (/^(?:<urlopen error )?(?:\[Errno 110\] )?(?:Connection |The read operation )?timed out\b/i.test(error))
            return I18n.trFor(pluginId, "Zeitüberschreitung");
        if (error.startsWith("<urlopen error"))
            return I18n.trFor(pluginId, "Abruf fehlgeschlagen");
        if (raw.startsWith("kein Bild umgerechnet:"))
            return I18n.trFor(pluginId, "Kein Bild lesbar");
        if (error === "ungueltige Angabe zu --frames oder --ahead")
            return I18n.trFor(pluginId, "Ungültige Zeitspanne");
        if (!data || error === "Keine Antwort")
            return I18n.trFor(pluginId, "Keine Antwort");
        return I18n.trFor(pluginId, "Keine gültigen Bilder");
    }

    function receive(text) {
        let data = null;
        try {
            data = JSON.parse(text.trim());
        } catch (error) {
            data = null;
        }
        if (!data || data.error || !Array.isArray(data.frames) || data.frames.length === 0) {
            // Ein Fehler beim Nachladen laesst den vorhandenen Film stehen.
            failure = diagnosis(data);
            return;
        }
        failure = "";
        const wasNow = !loaded || current === nowIndex;
        if (Array.isArray(data.extent) && data.extent.length === 4)
            extent = data.extent;
        legend = Array.isArray(data.legend) ? data.legend : [];
        frames = data.frames;
        incomplete = Array.isArray(data.errors) && data.errors.length > 0;
        // Auch eine vollständige Messreihe kann bei Trockenheit ohne Hochrechnung bleiben.
        forecastFailed = incomplete && aheadMinutes > 0 && !frames.some(frame => frame.forecast)
            && data.errors.some(e => typeof e === "string" && e.startsWith("Hochrechnung: "));
        if (wasNow || current >= frames.length)
            current = Math.max(0, nowIndex);
        loaded = true;
        nowMs = Date.now();
        lastSuccess = nowMs;
    }

    function step(delta) {
        if (frames.length === 0)
            return;
        playing = false;
        current = (current + delta + frames.length) % frames.length;
    }

    function clock(index) {
        const frame = frames[index];
        return frame ? Qt.formatTime(new Date(frame.time), "HH:mm") : "";
    }

    function age(index) {
        const frame = frames[index];
        if (!frame)
            return "";
        const minutes = Math.round((nowMs - new Date(frame.time).getTime()) / 60000);
        if (frame.forecast)
            return minutes >= 0 ? I18n.trFor(pluginId, "Hochrechnung") : I18n.trFor(pluginId, "Hochrechnung · in %1 Min.").arg(-minutes);
        return minutes < 60 ? I18n.trFor(pluginId, "vor %1 Min.").arg(Math.max(0, minutes)) : I18n.trFor(pluginId, "vor %1 Std.").arg(Math.round(minutes / 60));
    }

    function restoreFocus() {
        playButton.keyboardEntry = false;
        playButton.forceActiveFocus(Qt.OtherFocusReason);
        Qt.callLater(showControls);
    }

    onSingleFrameChanged: if (singleFrame && live) Qt.callLater(showControls)

    function showControls() {
        if (live && enabled && (playButton.activeFocus || !playButton.enabled))
            revealSection(false);
    }

    function revealSection(showMap) {
        const view = contentViewport;
        if (typeof view?.revealRange !== "function" || view.contentHeight <= view.height
                || view.moving || view.isMomentumActive || playButton.pressed || ticks.pressed)
            return false;
        if (showMap) {
            view.contentY = view.originY;
        } else {
            const top = notice.mapToItem(view.contentItem, 0, 0).y;
            const bottom = footer.mapToItem(view.contentItem, 0, footer.height).y;
            view.revealRange(top, bottom);
        }
        return true;
    }

    function handleKeyEvent(event) {
        if (event.modifiers & (Qt.ControlModifier | Qt.AltModifier))
            return false;
        switch (event.key) {
        case Qt.Key_Space:
            if (!playButton.enabled)
                return false;
            playing = !playing;
            return true;
        case Qt.Key_Left:
            step(-1);
            return true;
        case Qt.Key_Right:
            step(1);
            return true;
        case Qt.Key_Home:
        case Qt.Key_PageUp:
        case Qt.Key_End:
        case Qt.Key_PageDown:
            return (event.modifiers & ~Qt.KeypadModifier) === Qt.NoModifier
                && revealSection(event.key === Qt.Key_Home || event.key === Qt.Key_PageUp);
        }
        return false;
    }

    Process {
        id: updater

        stdout: StdioCollector {
            onStreamFinished: root.receive(text)
        }
    }

    // Kommt das Netz zurück, nicht erst den nächsten Takt abwarten.
    Connections {
        target: NetworkService
        enabled: root.live && root.failure !== ""

        function onNetworkStatusChanged() {
            if (NetworkService.networkStatus !== "disconnected")
                reconnected.restart();
        }
    }

    Timer {
        id: reconnected

        interval: 3000
        onTriggered: {
            if (root.live && root.failure !== "")
                root.refresh();
        }
    }

    // Alle 2 Minuten nachsehen, alle 5 Minuten gibt es ein neues Bild. Nur solange der Tab sichtbar ist.
    Timer {
        interval: 120000
        repeat: true
        running: root.live
        onTriggered: {
            root.nowMs = Date.now();
            root.refresh();
        }
    }

    Timer {
        interval: root.current >= root.frames.length - 1 ? 1800 : 450
        repeat: true
        running: root.live && root.playing && root.frames.length > 1
        onTriggered: root.current = (root.current + 1) % root.frames.length
    }

    Column {
        id: content

        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        anchors.margins: Theme.spacingM
        spacing: Theme.spacingS

        Rectangle {
            id: map

            function viewX(east) {
                return (east - root.extent[0]) / (root.extent[2] - root.extent[0]) * width;
            }

            function viewY(north) {
                return (root.extent[3] - north) / (root.extent[3] - root.extent[1]) * height;
            }

            // Die Reihenfolge der Orte entscheidet über den Vorrang. Punkte und die Marke
            // der Hochrechnung auch im Messbild freihalten, damit Namen beim Abspielen stehen bleiben.
            readonly property var places: {
                if (root.options.cities === false)
                    return [];
                const gap = Theme.spacingXXS;
                const offset = Theme.spacingS;
                const result = root.cities.map(city => {
                    const point = root.lv95(city[1], city[2]);
                    return { name: city[0], x: viewX(point.east), y: viewY(point.north) };
                });
                const used = result.map(p => Qt.rect(p.x - gap, p.y - gap, gap * 2, gap * 2));
                used.push(Qt.rect(0, 0, badge.width + offset, badge.height + offset));
                for (const p of result) {
                    const w = Math.ceil(placeFont.advanceWidth(p.name)) + 2 * gap;
                    const h = Math.ceil(placeFont.height);
                    const right = p.x + offset;
                    const left = p.x - offset - w;
                    const middle = p.y - h / 2;
                    for (const pos of [[right, middle], [left, middle], [p.x - w / 2, p.y - offset - h], [p.x - w / 2, p.y + offset]]) {
                        const x = Math.round(pos[0]), y = Math.round(pos[1]);
                        if (x < gap || y < gap || x + w > width - gap || y + h > height - gap)
                            continue;
                        if (used.some(r => x < r.x + r.width + gap && x + w + gap > r.x
                                && y < r.y + r.height + gap && y + h + gap > r.y))
                            continue;
                        p.label = Qt.rect(x, y, w, h);
                        used.push(p.label);
                        break;
                    }
                }
                return result;
            }

            FontMetrics {
                id: placeFont
                font: sourceText.font
            }

            width: parent.width
            height: Math.round(width * (root.extent[3] - root.extent[1]) / (root.extent[2] - root.extent[0]))
            radius: Theme.cornerRadius
            color: Theme.surfaceContainerHigh
            clip: true

            Item {
                id: mapLayer

                width: map.width
                height: map.height

                Image {
                    anchors.fill: parent
                    source: Qt.resolvedUrl("map-water.png")
                    opacity: 0.35
                    layer.enabled: true
                    layer.effect: MultiEffect {
                        colorization: 1
                        colorizationColor: Theme.primary
                    }
                }

                Repeater {
                    model: root.frames

                    Image {
                        required property int index
                        required property var modelData

                        anchors.fill: parent
                        source: "file://" + modelData.path
                        smooth: true
                        asynchronous: true
                        visible: index === root.current
                    }
                }

                Image {
                    anchors.fill: parent
                    source: Qt.resolvedUrl("map-lines.png")
                    opacity: 0.7
                    layer.enabled: true
                    layer.effect: MultiEffect {
                        colorization: 1
                        colorizationColor: Theme.surfaceText
                    }
                }
            }

            Repeater {
                id: cityMarkers
                model: map.places

                Item {
                    id: city

                    required property var modelData
                    readonly property rect label: modelData.label ?? Qt.rect(0, 0, 0, 0)

                    x: modelData.x
                    y: modelData.y
                    visible: x > 0 && x < map.width && y > 0 && y < map.height

                    Rectangle {
                        width: 4
                        height: 4
                        radius: 2
                        x: -2
                        y: -2
                        color: Theme.surfaceVariantText
                    }

                    Rectangle {
                        x: city.label.x - city.x
                        y: city.label.y - city.y
                        width: city.label.width
                        height: city.label.height
                        visible: width > 0
                        radius: Theme.cornerRadiusXS
                        color: Theme.surfaceContainerHigh

                        StyledText {
                            anchors.centerIn: parent
                            text: city.modelData.name
                            font: placeFont.font
                            color: Theme.surfaceText
                        }
                    }
                }
            }

            Rectangle {
                id: badge
                anchors.left: parent.left
                anchors.top: parent.top
                anchors.margins: Theme.spacingS
                visible: root.onForecast
                width: forecastLabel.implicitWidth + Theme.spacingM * 2
                height: forecastLabel.implicitHeight + Theme.spacingXS * 2
                radius: height / 2
                color: Theme.surfaceText

                StyledText {
                    id: forecastLabel

                    anchors.centerIn: parent
                    text: I18n.trFor(root.pluginId, "Hochrechnung")
                    font.pixelSize: Theme.fontSizeSmall
                    font.weight: Font.Medium
                    color: Theme.surfaceContainerHigh
                }
            }

        }

        Item {
            id: notice

            readonly property bool waiting: !root.loaded && !root.failure
            width: parent.width
            height: Math.max(statusIcon.height, statusMeasure.implicitHeight)

            AlpeIcon {
                id: statusIcon
                anchors.verticalCenter: parent.verticalCenter
                visible: noticeText.text !== ""
                name: notice.waiting ? "info" : "warning"
                size: Theme.fontSizeLarge
                color: noticeText.color
                Accessible.ignored: true
            }

            // Eine Hinweiszeile mit Platz für die Ursache, bei grosser Schrift mit Umbruch.
            StyledText {
                id: statusMeasure
                visible: false
                width: noticeText.width
                font.pixelSize: Theme.fontSizeSmall
                wrapMode: Text.Wrap
                text: root.lastStatus + " · " + root.missingPackage
            }

            StyledText {
                id: noticeText
                anchors.left: statusIcon.right
                anchors.leftMargin: Theme.spacingS
                anchors.right: parent.right
                anchors.verticalCenter: parent.verticalCenter
                height: parent.height
                wrapMode: Text.Wrap
                text: {
                    if (root.failure)
                        return (root.loaded ? root.lastStatus : root.unavailable) + " · " + root.failure;
                    if (notice.waiting)
                        return I18n.trFor(root.pluginId, "Lade Radarbilder …");
                    if (!root.incomplete)
                        return "";
                    return root.forecastFailed && root.aheadMinutes > 0
                        ? I18n.trFor(root.pluginId, "Hochrechnung fehlt")
                        : I18n.trFor(root.pluginId, "Radardaten unvollständig");
                }
                font.pixelSize: Theme.fontSizeSmall
                color: notice.waiting ? Theme.surfaceVariantText : Theme.surfaceText
            }
        }

        // Bei einem Einzelbild verliert die Wiedergabe den Fokus. Der Dash soll
        // dann die Bedienleiste im Blick behalten, nicht den seitenhohen Loader.
        FocusScope {
            id: controls

            readonly property real rowHeight: Math.max(playButton.height, timeColumn.height)
            readonly property bool stacked: width - timeColumn.x - timeColumn.width - Theme.spacingM
                < (root.frameCount + root.aheadMinutes / 5) * Theme.spacingXS
            width: parent.width
            height: rowHeight + (stacked ? ticks.height + Theme.spacingXS : 0)

            AlpeActionButton {
                id: playButton

                anchors.left: parent.left
                y: (controls.rowHeight - height) / 2
                iconName: root.playing ? "pause" : "play_arrow"
                iconColor: Theme.surfaceText
                enabled: root.frames.length > 1
                // Der Dash scrollt beim Fokussieren. Erst nach dem Loslassen fokussieren.
                focusPolicy: Qt.TabFocus
                // F6 kann den bereits aktiven Knopf erreichen. In diesem Fall
                // aktualisiert forceActiveFocus allein den Fokusgrund nicht.
                property bool keyboardEntry: false
                function requestFocus(backwards) {
                    keyboardEntry = true;
                    const reason = backwards ? Qt.BacktabFocusReason : Qt.TabFocusReason;
                    if (activeFocus)
                        focusReason = reason;
                    else
                        forceActiveFocus(reason);
                }
                // Nach einem Einzelbild kehrt der Fokus ohne neuen Tastendruck zurück.
                onActiveFocusChanged: if (activeFocus && keyboardEntry) focusReason = Qt.TabFocusReason
                onClicked: {
                    root.playing = !root.playing;
                    if (!activeFocus)
                        forceActiveFocus(Qt.MouseFocusReason);
                }
            }

            StyledText {
                id: ageMeasure
                visible: false
                font: ageText.font
                text: I18n.trFor(root.pluginId, "Hochrechnung · in %1 Min.").arg(120)
            }

            Column {
                id: timeColumn

                anchors.left: playButton.right
                anchors.leftMargin: Theme.spacingS
                y: (controls.rowHeight - height) / 2
                width: Math.min(parent.width - x, Math.max(clockText.reservedWidth, ageMeasure.implicitWidth))

                NumericText {
                    id: clockText

                    text: root.loaded ? root.clock(root.current) : "--:--"
                    reserveText: "00:00"
                    font.pixelSize: Theme.fontSizeMedium
                    font.weight: Font.Medium
                    color: Theme.surfaceText
                }

                StyledText {
                    id: ageText

                    width: parent.width
                    height: ageMeasure.implicitHeight
                    wrapMode: Text.NoWrap
                    text: root.loaded ? root.age(root.current) : ""
                    font.pixelSize: Theme.fontSizeSmall
                    color: Theme.surfaceVariantText
                }
            }

            // Eine durchgehende Trefferfläche. Auch die Zwischenräume und der rechte
            // Innenrand gehören zu einem Bild. Ein Modellwechsel ersetzt kein Druckziel.
            MouseArea {
                id: ticks

                anchors.left: controls.stacked ? parent.left : timeColumn.right
                anchors.leftMargin: controls.stacked ? 0 : Theme.spacingM
                anchors.right: parent.right
                y: controls.stacked ? parent.height - height : (controls.rowHeight - height) / 2
                height: 20
                enabled: root.frames.length > 0
                readonly property real stepWidth: width / Math.max(1, root.frames.length)
                readonly property real gap: Math.min(Theme.spacingXXS, stepWidth / 2)
                property real pressedStep: 0
                property int pressedIndex: -1
                property var pressedFrame: null
                onPressed: mouse => {
                    pressedStep = stepWidth;
                    pressedIndex = Math.floor(mouse.x / pressedStep);
                    pressedFrame = root.frames[pressedIndex];
                }
                onClicked: mouse => {
                    // Wegziehen aus dem ursprünglichen Feld bricht den Klick ab.
                    if (!pressedFrame || Math.floor(mouse.x / pressedStep) !== pressedIndex)
                        return;
                    // Beim Nachladen können sich die Balken verschieben. Nur das
                    // getroffene Bild wählen, auch wenn es jetzt anderswo steht.
                    const index = root.frames.findIndex(frame => frame.time === pressedFrame.time
                        && frame.forecast === pressedFrame.forecast);
                    if (index < 0)
                        return;
                    root.playing = false;
                    root.current = index;
                }

                Repeater {
                    model: root.frames.length

                    Rectangle {
                        required property int index
                        readonly property bool ahead: root.frames[index]?.forecast === true
                        anchors.verticalCenter: parent.verticalCenter
                        x: index * ticks.stepWidth + ticks.gap / 2
                        width: ticks.stepWidth - ticks.gap
                        height: index === root.current ? 8 : 4
                        radius: height / 2
                        color: ahead ? Theme.tertiary : index === root.current ? Theme.primary
                            : index < root.current ? Theme.surfaceVariantText : Theme.outline
                    }
                }
            }

        }

        Item {
            id: footer

            // Alle zehn Stufen und die längere Quelle auch vor der ersten Antwort einplanen.
            readonly property real swatchWidth: Math.min(30, (width - unitText.implicitWidth) / 10)
            readonly property bool stacked: swatchWidth * 10 + unitText.implicitWidth
                + Theme.spacingS + forecastSource.implicitWidth > width
            readonly property real legendHeight: 6 + Theme.spacingXXS + unitText.implicitHeight
            width: parent.width
            height: stacked ? legendHeight + Theme.spacingXXS + sourceText.height : Math.max(legendHeight, sourceText.height)

            Row {
                id: legendRow

                anchors.left: parent.left
                y: footer.stacked ? 0 : (parent.height - height) / 2
                spacing: 0

                Repeater {
                    model: root.legend

                    Column {
                        id: swatch

                        required property int index
                        required property var modelData

                        spacing: Theme.spacingXXS

                        Rectangle {
                            width: footer.swatchWidth
                            height: 6
                            color: swatch.modelData.color
                        }

                        StyledText {
                            text: swatch.index % 2 === 0 && Number.isFinite(swatch.modelData.from) ? String(swatch.modelData.from) : ""
                            font.pixelSize: Theme.fontSizeSmall
                            color: Theme.surfaceVariantText
                        }
                    }
                }

                StyledText {
                    id: unitText
                    leftPadding: Theme.spacingS
                    visible: root.legend.length > 0
                    text: "mm/h"
                    font.pixelSize: Theme.fontSizeSmall
                    color: Theme.surfaceVariantText
                }
            }

            StyledText {
                id: forecastSource

                visible: false
                width: parent.width
                font: sourceText.font
                text: I18n.trFor(root.pluginId, "Eigene Hochrechnung aus Daten von MeteoSchweiz")
            }

            StyledText {
                id: sourceText

                anchors.right: parent.right
                y: footer.stacked ? parent.height - height : (parent.height - height) / 2
                width: Math.min(implicitWidth, parent.width)
                height: forecastSource.implicitHeight
                horizontalAlignment: Text.AlignRight
                // Ein ausgefallener Bereich ist grau gezeichnet; ohne Hinweis läse man ihn als Niederschlag.
                text: root.onForecast ? forecastSource.text : root.frames[root.current]?.gaps === true ? I18n.trFor(root.pluginId, "Grau: keine Messung · MeteoSchweiz") : I18n.trFor(root.pluginId, "Quelle: MeteoSchweiz")
                font.pixelSize: Theme.fontSizeSmall
                color: Theme.surfaceVariantText
            }
        }
    }
}
