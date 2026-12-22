pragma ComponentBehavior: Bound

import QtQuick
import qs.Common
import qs.Services
import qs.Alpe.Widgets
import qs.Alpe.Dash
import "../../../Alpe/Common/WheelInput.js" as WheelInput
import "WeatherVisuals.js" as Visuals

Item {
    id: root

    LayoutMirroring.enabled: false
    LayoutMirroring.childrenInherit: true

    property bool daily: false
    required property int currentIndex
    property int startIndex: 0
    property int visibleCount: daily ? DashMetrics.dailyVisibleCount : DashMetrics.chartHourlyCount

    signal pageRequested(int delta)

    readonly property var source: (daily ? WeatherService.weather.forecast : WeatherService.weather.hourlyForecast) ?? []
    readonly property int maxStart: Math.max(0, source.length - visibleCount)
    readonly property int start: Math.max(0, Math.min(maxStart, startIndex))
    readonly property var slice: source.slice(start, start + visibleCount)
    readonly property var temps: slice.map(f => Visuals.forecastValue(f, daily ? "tempMax" : "temp", SettingsData.useFahrenheit))
    readonly property var lows: daily ? slice.map(f => Visuals.forecastValue(f, "tempMin", SettingsData.useFahrenheit)) : []
    readonly property int nowIndex: currentIndex - start
    readonly property real columnWidth: slice.length > 0 ? (width - Theme.spacingM * 2) / slice.length : 0
    // Vor einer Kürzung der Schrift zuerst die vertikalen Ränder
    // und das Symbol verkleinern. Die Kurve braucht Platz zwischen den Punkten.
    readonly property int textRows: 3 + amountRows
    readonly property real fullRowHeight: Math.max(Theme.fontSizeSmall + Theme.spacingXS, Math.ceil(Theme.fontSizeSmall * 1.32))
    function needsCompactLayout(rows) {
        return height < Theme.spacingM * 4 + Theme.iconSize + fullRowHeight * rows + 16;
    }

    readonly property bool tight: needsCompactLayout(textRows)
    readonly property real marginY: tight ? Visuals.chartMargin(height - header.height - footer.height - 2 * plotGap,
            DashMetrics.chartDotRadius, Theme.spacingXS, Theme.spacingM) : Theme.spacingM
    readonly property real plotGap: tight ? Theme.spacingXXS : Theme.spacingS
    readonly property real iconSide: tight ? Theme.iconSizeSmall : Theme.iconSize
    readonly property int labelSize: tight ? Math.max(12, Math.min(Theme.fontSizeSmall,
            Math.floor((height - 2 * (Theme.spacingXS + plotGap) - iconSide - 28) / (1.32 * textRows)))) : Theme.fontSizeSmall
    readonly property real rowHeight: tight ? Math.ceil(labelSize * 1.32) : fullRowHeight
    readonly property real chartTop: marginY + header.height + plotGap
    readonly property real chartBottom: height - marginY - footer.height - plotGap
    // Alpe: amtliche Regenmenge je Tag, wenn der Wetteranbieter sie liefert.
    readonly property var amounts: daily ? slice.map(f => WeatherService.formatPrecipRange(f.precipMin, f.precipMax)) : []
    readonly property bool hasAmounts: amounts.some(value => value !== null)
    readonly property real amountWidth: Math.max(0, columnWidth - 2 * Theme.spacingXXS)
    // Auch «200–400 mm» muss vollständig bleiben. Bei Platzmangel alle
    // Einheiten unter den Zahlen ausrichten, ohne das Runden zu ändern.
    readonly property int amountRows: {
        if (!hasAmounts)
            return 0;
        // advanceWidth() selbst meldet keinen Wechsel von Schrift oder Gewicht.
        void minimumMetrics.font;
        return amounts.some(value => value && minimumMetrics.advanceWidth(value) > amountWidth) ? 2 : 1;
    }

    FontMetrics {
        id: minimumMetrics
        font.family: Theme.fontFamily
        font.weight: Theme.fontWeight
        // Die Probebreite gilt für eine Regenzeile. Die zweite könnte selbst
        // den kompakten Modus mit seiner Mindestgrösse von 12 px auslösen.
        font.pixelSize: root.needsCompactLayout(4) ? 12 : Math.min(12, Theme.fontSizeSmall)
    }

    function visualIndex(index) {
        return I18n.isRtl ? slice.length - 1 - index : index;
    }

    function step(delta) {
        const next = Math.max(0, Math.min(maxStart, start + delta));
        if (next === start)
            return false;
        startIndex = next;
        return true;
    }

    function labelFor(f, index) {
        if (daily)
            return WeatherService.formatForecastDay(f.rawDate || f.rawSunrise, start + index);
        if (!f.rawTime)
            return f.time ?? "--";
        return Visuals.clockTime(f.rawTime)?.toLocaleTimeString(I18n.locale(), SettingsData.use24HourClock ? "HH:mm" : "h AP") ?? "--";
    }

    StyledText {
        anchors.centerIn: parent
        visible: root.slice.length === 0
        text: I18n.tr("Forecast Not Available")
        color: Theme.onSurfaceVariant
    }

    MouseArea {
        anchors.fill: parent
        acceptedButtons: Qt.NoButton
        onWheel: wheel => {
            if (!WheelInput.isHorizontal(wheel) || root.maxStart === 0) {
                wheel.accepted = false;
                return;
            }
            const delta = WheelInput.dominantDelta(wheel.angleDelta);
            const step = delta > 0 ? -1 : 1;
            const next = root.start + step;
            if (delta !== 0 && next >= 0 && next <= root.maxStart)
                root.pageRequested(step);
            wheel.accepted = true;
        }
    }

    Rectangle {
        x: Theme.spacingM + root.visualIndex(root.nowIndex) * root.columnWidth
        // Zeit und Regenmenge gehören ganz in die aktuelle Spalte.
        y: Math.max(Theme.spacingXXS, root.marginY - Theme.spacingXS)
        width: root.columnWidth
        height: Math.max(0, parent.height - y * 2)
        radius: Theme.cornerRadiusM
        color: Theme.withAlpha(Theme.primary, Theme.stateLayerHover)
        visible: root.nowIndex >= 0 && root.nowIndex < root.slice.length
    }

    Item {
        id: header

        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        anchors.margins: Theme.spacingM
        anchors.topMargin: root.marginY
        height: root.iconSide + 2 * root.rowHeight + (root.tight ? 2 * Theme.spacingXXS : 0)

        Repeater {
            model: root.slice

            Column {
                id: column

                required property var modelData
                required property int index

                readonly property bool current: index === root.nowIndex

                x: root.visualIndex(index) * root.columnWidth
                width: root.columnWidth
                spacing: Theme.spacingXXS

                StyledText {
                    width: parent.width
                    text: root.labelFor(column.modelData, column.index)
                    font.pixelSize: root.labelSize
                    font.weight: column.current ? Theme.fontWeightBold : Theme.fontWeightMedium
                    color: column.current ? Theme.primary : Theme.onSurfaceVariant
                    horizontalAlignment: Text.AlignHCenter
                    elide: Text.ElideRight
                }

                AlpeIcon {
                    anchors.horizontalCenter: parent.horizontalCenter
                    name: WeatherService.getWeatherIcon(column.modelData.wCode, column.modelData.isDay ?? true)
                    size: root.iconSide
                    color: column.current ? Theme.primary : Theme.onSurfaceVariant
                }

                StyledText {
                    width: parent.width
                    text: Visuals.forecastTemperature(column.modelData, root.daily ? "tempMax" : "temp", SettingsData.useFahrenheit)
                    font.pixelSize: root.labelSize
                    font.weight: Theme.fontWeightMedium
                    color: column.current ? Theme.primary : Theme.surfaceText
                    horizontalAlignment: Text.AlignHCenter
                    elide: Text.ElideRight
                }
            }
        }
    }

    AlpeSparkline {
        // Bei nur einer Spalte die volle Breite behalten und den einzelnen
        // Punkt in ihre Mitte setzen. Zwischenwerte gibt es dann keine.
        readonly property bool single: root.slice.length === 1
        x: Theme.spacingM + (single ? 0 : root.columnWidth / 2)
        y: root.chartTop
        width: Math.max(0, root.width - 2 * x)
        xValues: single ? [0.5] : []
        height: Math.max(0, root.chartBottom - root.chartTop)
        values: I18n.isRtl ? root.temps.slice().reverse() : root.temps
        secondaryValues: I18n.isRtl ? root.lows.slice().reverse() : root.lows
        periods: {
            const times = root.slice.map(f => Visuals.periodNumber(f, root.daily));
            return I18n.isRtl ? times.reverse() : times;
        }
        autoRange: true
        showDots: true
        dotRadius: DashMetrics.chartDotRadius
        lineWidth: Theme.outlineWidthFocused
        lineColor: Theme.primary
        secondaryLineColor: Theme.tertiary
        fillOpacity: 0
        edgeExtension: single ? 0 : root.columnWidth / 2
        insetTop: dotRadius * 2
        insetBottom: dotRadius * 2
    }

    Item {
        id: footer

        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        anchors.margins: Theme.spacingM
        anchors.bottomMargin: root.marginY
        height: root.rowHeight * (1 + root.amountRows)

        Repeater {
            model: root.slice

            Item {
                id: footerColumn
                required property var modelData
                required property int index

                x: root.visualIndex(index) * root.columnWidth
                width: root.columnWidth
                height: footer.height

                StyledText {
                    anchors.horizontalCenter: parent.horizontalCenter
                    anchors.bottom: parent.bottom
                    width: root.amountWidth
                    height: root.rowHeight * root.amountRows
                    horizontalAlignment: Text.AlignHCenter
                    wrapMode: Text.NoWrap
                    fontSizeMode: Text.HorizontalFit
                    minimumPixelSize: Math.min(12, font.pixelSize)
                    visible: root.hasAmounts
                    readonly property string rangeText: root.amounts[footerColumn.index] ?? ""
                    text: root.amountRows === 2 ? rangeText.replace(" ", "\n") : rangeText
                    Accessible.name: rangeText
                    font.pixelSize: root.labelSize
                    color: (footerColumn.modelData.precipMax ?? 0) >= 0.5 ? Theme.primary : Theme.outline
                }

                Row {
                    anchors.horizontalCenter: parent.horizontalCenter
                    y: (root.rowHeight - height) / 2
                    spacing: Theme.spacingXXS

                    AlpeIcon {
                        visible: !root.daily
                        name: "rainy"
                        size: Theme.iconSizeSmall
                        color: Theme.onSurfaceVariant
                    }

                    StyledText {
                        text: root.daily ? Visuals.forecastTemperature(footerColumn.modelData, "tempMin", SettingsData.useFahrenheit)
                                         : (WeatherService.formatPercent(footerColumn.modelData.precipitationProbability) ?? "--")
                        font.pixelSize: root.labelSize
                        font.weight: footerColumn.index === root.nowIndex ? Theme.fontWeightBold : Theme.fontWeightMedium
                        color: footerColumn.index === root.nowIndex ? Theme.primary : Theme.onSurfaceVariant
                    }
                }
            }
        }
    }
}
