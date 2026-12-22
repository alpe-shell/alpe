pragma ComponentBehavior: Bound

import QtQuick
import qs.Common
import qs.Services
import qs.Alpe.Widgets
import qs.Alpe.Dash

Card {
    id: root

    property bool live: Window.window?.visible ?? false
    property bool dgopRefHeld: false

    // Alpe: Auslastung von Prozessor, Grafikkarte und Arbeitsspeicher in Prozent. Die
    // Temperatur ist abwählbar geblieben, aber nicht mehr Vorgabe.
    readonly property bool showTemperature: options.temperature === true
    readonly property bool wantGpu: options.gpu !== false
    readonly property string gpuId: DgopService.availableGpus?.[0]?.pciId ?? ""
    readonly property var gpu: gpuId === "" ? null : (DgopService.availableGpus.find(g => g.pciId === gpuId) ?? null)
    readonly property bool showGpu: wantGpu && gpuId !== ""
    readonly property var meters: ["cpu"].concat(showGpu ? ["gpu"] : [], showTemperature ? ["temp"] : [], ["memory"])
    property string heldGpuId: ""

    function meterLabel(key) {
        switch (key) {
        case "gpu":
            return "GPU-Auslastung" + (gpu?.displayName ? " · " + gpu.displayName : "");
        case "temp":
            return I18n.tr("CPU temperature");
        case "memory":
            return I18n.tr("Memory usage");
        }
        return I18n.tr("CPU usage");
    }

    // Zahl und Füllung folgen derselben Probe. Eine gemessene Null bleibt sichtbar.
    function meterValue(key) {
        if (!DgopService.dgopAvailable)
            return -1;
        let value;
        switch (key) {
        case "gpu":
            value = gpu?.usage;
            break;
        case "temp":
            value = DgopService.cpuSampleCount > 0 && DgopService.cpuTemperature > 0 ? DgopService.cpuTemperature : -1;
            break;
        case "memory":
            value = DgopService.memoryInfo !== null && DgopService.totalMemoryKB > 0 ? DgopService.memoryUsage : -1;
            break;
        default:
            value = DgopService.cpuSampleCount > 0 ? DgopService.cpuUsage : -1;
        }
        return Number.isFinite(value) && value >= 0 ? value : -1;
    }

    function meterText(key, compact = false) {
        const value = Math.round(meterValue(key));
        if (value < 0)
            return "–";
        return key === "temp" ? value + "°" : value + (compact ? "%" : " %");
    }

    // Kurzname unter dem Balken (Referenz 0.19 S. 26: «8 %» über «CPU»).
    function meterShort(key) {
        switch (key) {
        case "gpu":
            return "GPU";
        case "temp":
            // Kürzel wie «CPU»/«RAM»; deutsch und englisch gleich, daher ohne neuen Katalogeintrag.
            return "Temp.";
        case "memory":
            return "RAM";
        }
        return "CPU";
    }

    function levelColor(key) {
        const value = meterValue(key);
        let warn = DashMetrics.cpuWarnPercent;
        let critical = DashMetrics.cpuCriticalPercent;
        switch (key) {
        case "temp":
            warn = DashMetrics.tempWarnDegrees;
            critical = DashMetrics.tempCriticalDegrees;
            break;
        case "memory":
            warn = DashMetrics.memoryWarnPercent;
            critical = DashMetrics.memoryCriticalPercent;
            break;
        }
        if (value > critical)
            return Theme.error;
        if (value > warn)
            return Theme.warning;
        return root.accentColor;
    }

    entryId: "sysmon"
    tone: options.tone ?? ""

    function syncDgopRef(wanted) {
        if (wanted === dgopRefHeld)
            return;
        dgopRefHeld = wanted;
        if (wanted) {
            DgopService.addRef(["cpu", "memory", "system", "gpu"]);
            return;
        }
        DgopService.removeRef(["cpu", "memory", "system", "gpu"]);
    }

    // Der Dienst liest Werte nur für angemeldete Grafikkarten; angemeldet ist sie, solange die Karte sichtbar ist.
    function syncGpu() {
        const wanted = live && wantGpu ? gpuId : "";
        if (wanted === heldGpuId)
            return;
        if (heldGpuId !== "")
            DgopService.removeGpuPciId(heldGpuId);
        heldGpuId = wanted;
        if (wanted !== "")
            DgopService.addGpuPciId(wanted);
    }

    onLiveChanged: {
        syncDgopRef(live);
        syncGpu();
    }
    onGpuIdChanged: syncGpu()
    onWantGpuChanged: syncGpu()
    Component.onCompleted: {
        syncDgopRef(live);
        syncGpu();
    }
    Component.onDestruction: {
        syncDgopRef(false);
        if (heldGpuId !== "")
            DgopService.removeGpuPciId(heldGpuId);
        heldGpuId = "";
    }

    StyledTextMetrics {
        id: nameMetrics
        text: root.showTemperature ? "Temp." : "RAM"
        font.pixelSize: Theme.fontSizeMedium
        font.weight: Theme.fontWeightBold
    }

    StyledTextMetrics {
        id: valueMetrics
        text: "100 %"
        font.pixelSize: Theme.fontSizeMedium
        font.weight: Theme.fontWeightMedium
    }

    StyledTextMetrics {
        id: columnMetrics
        text: "100 %"
        font.pixelSize: Theme.fontSizeSmall
        font.weight: Theme.fontWeightBold
    }

    FontMetrics {
        id: minimumMetrics
        font.family: valueMetrics.font.family
        font.pixelSize: root.minimumSize
        font.weight: Theme.fontWeightMedium
    }

    readonly property int nameWidth: Math.ceil(nameMetrics.advanceWidth)
    readonly property int valueWidth: Math.ceil(valueMetrics.advanceWidth)
    readonly property int minimumSize: 10
    readonly property var arrangement: meterLayout(width, height, meters.length)
    pad: arrangement.pad

    // Die Belegung hängt von der Schrift und den gewählten Messungen ab, nie vom
    // momentanen Prozentwert. So wechselt die Anordnung beim Messen nicht.
    function meterLayout(w, h, count) {
        const gap = Theme.spacingXS;
        const bar = DashMetrics.meterBarThickness * 2;
        const columnWidth = Math.max(columnMetrics.advanceWidth, nameWidth * Theme.fontSizeSmall / Theme.fontSizeMedium);
        const line = Math.ceil(Math.max(nameMetrics.height, valueMetrics.height));
        let alternative;
        for (const margin of [Theme.spacingM, Theme.spacingS, gap]) {
            const rowGap = Math.min(gap, Math.floor((h - margin * 2 - line * count) / (count - 1)));
            const rowsFit = w - margin * 2 >= nameWidth + margin + bar + Theme.spacingS + valueWidth
                && rowGap >= Theme.spacingXXS;
            const columnsFit = w - margin * 2 >= Math.ceil(columnWidth) * count + margin * (count - 1)
                && h - margin * 2 >= columnMetrics.height * 2 + Theme.spacingS * 2 + bar;
            if (!rowsFit && !columnsFit)
                continue;
            const rows = rowsFit && (w > h || !columnsFit);
            const choice = {rows: rows, columns: rows ? 1 : count, pad: margin, gap: rows ? rowGap : margin, bars: true};
            if (rows === (w > h))
                return choice;
            if (!alternative)
                alternative = choice;
        }
        if (alternative)
            return alternative;

        // Bei knappen Zellen zuerst Fugen und Balken abgeben. Unter den
        // vollständigen Zeilen und Spalten die grösste lesbare Schrift wählen.
        const memory = minimumMetrics.advanceWidth("RAM 100%");
        // Proportionale Ziffern können breiter sein als die Null. Die
        // Reserve hängt von der Schrift ab und bleibt bei Messungen gleich.
        let temperature = 0;
        for (let digit = 0; digit < 10; ++digit)
            temperature = Math.max(temperature, minimumMetrics.advanceWidth("Temp. 1" + digit + digit + "°"));
        const minimum = Math.ceil(Math.max(memory, temperature));
        // Beide Zeilenformate brauchen ein Pixel für den rechten Rand.
        // Die längere Zeile darf ihre Laufweite erst dann lockern, wenn
        // dafür auch bei zehn Zeichen genug Platz bleibt.
        const available = w - 1;
        const spacing = Math.min(0, (available - memory) / 8, (available - temperature) / 10);
        const tracking = Math.max(-0.5, Math.floor(64 * spacing) / 64);
        const inset = Math.min(gap, Math.max(0, Math.floor((w - minimum) / 2)));
        const innerW = Math.max(0, w - 2 * inset);
        const innerH = Math.max(0, h - 2 * inset);
        const rowHeight = (innerH - gap * (count - 1)) / count;
        let best = Math.min(1, innerW / (nameWidth + gap + valueWidth), rowHeight / line) * Theme.fontSizeMedium;
        let columns = 0;
        for (let across = 1; across <= count; ++across) {
            if (count % across !== 0)
                continue;
            const down = count / across;
            const cellWidth = (innerW - gap * (across - 1)) / across;
            const cellHeight = (innerH - gap * (down - 1)) / down;
            const size = Math.min(1, cellWidth / columnWidth, cellHeight / (2 * columnMetrics.height)) * Theme.fontSizeSmall;
            if (size >= minimumSize && size >= Math.min(best, Theme.fontSizeSmall)) {
                columns = across;
                best = size;
            }
        }
        // Bei breiten Schriften übersteigt die Kombination selbst in der
        // kleinsten Schrift den Platz. Messung samt Einheit in die nächste Zeile.
        if (!columns && spacing < -0.5)
            return {rows: true, columns: 1, pad: 0, gap: 0, bars: false,
                    inlineSize: minimumSize, tracking: 0, paired: true};
        // Fettdruck kann am rechten Rand ein Pixel weiter reichen als die Vorbreite.
        const rowInset = innerW < minimum + 1 ? Math.max(0, inset - 1) : inset;
        return {rows: !columns, columns: columns || 1, pad: columns ? inset : rowInset, gap: gap, bars: false,
                inlineSize: Math.max(minimumSize, Math.ceil(best)), tracking: tracking};
    }

    Grid {
        id: grid
        anchors.fill: parent
        columns: root.arrangement.columns
        spacing: root.arrangement.gap
        readonly property int rowCount: root.meters.length / columns

        Repeater {
            model: root.meters

            Item {
                id: meter
                required property string modelData
                readonly property bool row: root.arrangement.rows
                readonly property bool inlineText: row && !root.arrangement.bars
                readonly property bool paired: root.arrangement.paired === true
                readonly property real value: root.meterValue(modelData)
                readonly property real lineHeight: Math.min(height / 2, Math.ceil(columnMetrics.height))
                readonly property real barHeight: Math.max(0, height - lineHeight * 2 - Theme.spacingS * 2)
                readonly property bool flat: !row && barHeight < DashMetrics.meterBarThickness * 2
                                             && height >= lineHeight * 2 + DashMetrics.meterBarThickness + Theme.spacingS
                property real fraction: Math.min(1, Math.max(0, value / 100))

                width: Math.max(0, (grid.width - grid.spacing * (grid.columns - 1)) / grid.columns)
                height: Math.max(0, (grid.height - grid.spacing * (grid.rowCount - 1)) / grid.rowCount)
                Accessible.role: Accessible.StaticText
                Accessible.name: root.meterLabel(modelData) + " " + (value < 0 ? I18n.tr("Not available") : root.meterText(modelData))

                Behavior on fraction {
                    enabled: meter.value >= 0 && DashMetrics.animationsEnabled
                    NumberAnimation {
                        duration: DashMetrics.meterDuration
                        easing.type: Easing.BezierSpline
                        easing.bezierCurve: Theme.expressiveCurves.standard
                    }
                }

                Rectangle {
                    id: track
                    visible: root.arrangement.bars || meter.flat || (!meter.row && meter.barHeight >= DashMetrics.meterBarThickness * 2)
                    anchors.left: parent.left
                    anchors.leftMargin: meter.row ? root.nameWidth + root.pad : (parent.width - width) / 2
                    y: meter.row ? (parent.height - height) / 2 : 0
                    width: meter.row ? Math.max(0, parent.width - root.nameWidth - root.pad - root.valueWidth - Theme.spacingS) : meter.flat ? parent.width - Theme.spacingS : DashMetrics.meterBarThickness
                    height: meter.row || meter.flat ? DashMetrics.meterBarThickness : meter.barHeight
                    radius: Theme.fullRadius(width, height)
                    color: Theme.withAlpha(root.contentColor, Theme.stateLayerFocus)

                    Rectangle {
                        anchors.bottom: parent.bottom
                        anchors.left: parent.left
                        visible: meter.value >= 0
                        width: parent.width * (meter.row || meter.flat ? meter.fraction : 1)
                        height: parent.height * (meter.row || meter.flat ? 1 : meter.fraction)
                        radius: parent.radius
                        color: root.levelColor(meter.modelData)
                    }
                }

                StyledText {
                    anchors.right: parent.right
                    y: meter.row ? 0 : (track.visible ? track.height + Theme.spacingS : parent.height / 2 - height)
                    width: meter.row && !meter.inlineText ? root.valueWidth : parent.width
                    height: meter.row ? parent.height : meter.lineHeight
                    text: meter.inlineText ? root.meterShort(meter.modelData) + (meter.paired ? "\n" : " ") + root.meterText(meter.modelData, true) : root.meterText(meter.modelData)
                    lineHeightMode: meter.paired ? Text.FixedHeight : Text.ProportionalHeight
                    lineHeight: meter.paired ? Math.max(root.minimumSize, Math.min(root.minimumSize + 2, Math.floor(height / 2) - 2)) : 1
                    font.pixelSize: meter.inlineText ? root.arrangement.inlineSize : meter.row ? Theme.fontSizeMedium : Theme.fontSizeSmall
                    font.letterSpacing: meter.inlineText ? root.arrangement.tracking : 0
                    font.weight: meter.row ? Theme.fontWeightMedium : Theme.fontWeightBold
                    horizontalAlignment: meter.row && !meter.inlineText ? Text.AlignRight : Text.AlignHCenter
                    wrapMode: Text.NoWrap
                    fontSizeMode: Text.Fit
                    minimumPixelSize: root.minimumSize
                    color: root.contentColor
                    Accessible.ignored: true
                }

                StyledText {
                    visible: !meter.inlineText
                    anchors.left: parent.left
                    y: meter.row ? 0 : (track.visible ? parent.height - height : parent.height / 2)
                    width: meter.row ? root.nameWidth : parent.width
                    height: meter.row ? parent.height : meter.lineHeight
                    text: root.meterShort(meter.modelData)
                    font.pixelSize: meter.row ? Theme.fontSizeMedium : Theme.fontSizeSmall * 0.85
                    font.weight: meter.row ? Theme.fontWeightBold : Theme.fontWeight
                    horizontalAlignment: meter.row ? Text.AlignLeft : Text.AlignHCenter
                    wrapMode: Text.NoWrap
                    fontSizeMode: Text.Fit
                    minimumPixelSize: root.minimumSize
                    color: meter.row ? root.contentColor : root.mutedColor
                    Accessible.ignored: true
                }
            }
        }
    }
}
