pragma ComponentBehavior: Bound

import QtQuick
import qs.Common
import qs.Services
import qs.Alpe.Widgets
import qs.Alpe.Dash
import "WeatherVisuals.js" as Visuals

Rectangle {
    id: root

    property bool daily: false
    property bool chartMode: true
    property var widgetOptions: ({})
    property bool live: false
    readonly property int visibleCount: Math.max(1, Math.min(daily ? DashMetrics.dailyVisibleCount : DashMetrics.chartHourlyCount, Math.floor(width / DashMetrics.gridRowUnit)))
    // Nur beim Wechsel von Stunde, Tag oder Antwort die Messreihe durchsuchen.
    readonly property string currentKey: forecastLoader.active ? Visuals.forecastKey(WeatherService.weather, WeatherService.currentDate, daily) : ""
    readonly property int currentIndex: Visuals.indexForKey(forecasts, daily, currentKey)
    // Beim Blättern das Datum merken. Nach einer neuen Antwort kann
    // derselbe Tag an einer anderen Stelle stehen.
    property var manualPage: null
    readonly property int startIndex: forecastLoader.active && manualPage ? Visuals.pageFor(forecasts, daily, manualPage.key, manualPage.occurrence) : -1
    readonly property int automaticStart: currentIndex >= 0 ? currentIndex
            : Visuals.pageFor(forecasts, daily, currentKey)
    readonly property var forecasts: (daily ? WeatherService.weather.forecast : WeatherService.weather.hourlyForecast) ?? []
    readonly property int maxStart: Math.max(0, forecasts.length - visibleCount)
    readonly property int start: Math.max(0, Math.min(maxStart, startIndex < 0 ? automaticStart : startIndex))

    radius: Theme.cornerRadiusXL
    color: DashMetrics.cardColor
    border.width: Theme.layerOutlineWidth
    border.color: Theme.outlineMedium

    function resetPage() {
        if (forecastLoader.active && enabled)
            manualPage = null;
    }

    function step(delta) {
        if (!forecastLoader.active || !enabled)
            return false;
        const next = Math.max(0, Math.min(maxStart, start + delta));
        if (next === start)
            return false;
        manualPage = Visuals.rememberPage(forecasts, daily, next);
        return true;
    }

    component PageButton: AlpeActionButton {
        buttonSize: Theme.buttonHeightS

        // Beim Einblenden kann die Leertaste noch gehalten sein. Nur der
        // echte Druck und das zugehörige Loslassen gehören zur Betätigung.
        Keys.onSpacePressed: event => event.accepted = event.isAutoRepeat
        Keys.onReleased: event => {
            if (event.key === Qt.Key_Space && event.isAutoRepeat)
                event.accepted = true;
        }

        // Bei deaktiviertem Raster kann Qt den logischen Fokus halten,
        // den Grund der Tastaturwahl aber verlieren. Nur den Ring ergänzen,
        // wenn Qt denselben Knopf wieder aktiviert. Keine neue Fokuswahl.
        property bool keyboardFocus: false
        onVisualFocusChanged: {
            if (activeFocus)
                keyboardFocus = visualFocus;
        }
        onFocusChanged: {
            if (!focus)
                keyboardFocus = false;
        }
        onActiveFocusChanged: {
            if (activeFocus && focusReason === Qt.MouseFocusReason)
                keyboardFocus = false;
            else if (activeFocus && keyboardFocus && focusReason === Qt.OtherFocusReason)
                focusReason = Qt.TabFocusReason;
        }
    }

    Item {
        id: header

        // Auf schmalen Karten zuerst die horizontalen Abstände abgeben.
        readonly property bool narrow: root.width < Theme.spacingM * 2 + Theme.buttonHeightS * 3
            + Theme.spacingXS * 2 + Theme.spacingS + 6 * heading.minimumPixelSize

        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        anchors.topMargin: Theme.spacingM
        anchors.leftMargin: narrow ? Theme.spacingS : Theme.spacingM
        anchors.rightMargin: narrow ? Theme.spacingXXS : Theme.spacingM
        height: Theme.buttonHeightS

        Row {
            id: title

            anchors.left: parent.left
            anchors.right: actions.left
            anchors.rightMargin: header.narrow ? 0 : Theme.spacingS
            anchors.verticalCenter: parent.verticalCenter
            spacing: Theme.spacingS

            AlpeIcon {
                id: periodIcon
                anchors.verticalCenter: parent.verticalCenter
                visible: title.width >= width + title.spacing + Math.min(periodMetrics.advanceWidth, Theme.fontSizeLarge * 4)
                name: root.daily ? "calendar_month" : "schedule"
                size: Theme.iconSize
                color: Theme.onSurface
            }

            StyledText {
                id: heading

                // Die Ortsangabe darf weder die erste Zeile der Vorhersage
                // noch die Blättertasten verdecken. Der ganze Name bleibt abrufbar.
                readonly property string period: root.daily ? I18n.tr("Daily") : I18n.tr("Hourly")
                readonly property string fullTitle: root.daily ? Visuals.dailyTitle(period, WeatherService.weather.source) : period

                anchors.verticalCenter: parent.verticalCenter
                width: Math.max(0, title.width - (periodIcon.visible ? periodIcon.width + title.spacing : 0))
                text: width < periodMetrics.advanceWidth + Theme.fontSizeLarge * 3 ? period : fullTitle
                font.pixelSize: Theme.fontSizeLarge
                font.weight: Theme.fontWeightMedium
                color: Theme.onSurface
                wrapMode: Text.NoWrap
                fontSizeMode: text === period ? Text.HorizontalFit : Text.FixedSize
                minimumPixelSize: Math.min(12, font.pixelSize)
                elide: Text.ElideRight
                Accessible.role: Accessible.StaticText
                Accessible.name: fullTitle

                StateLayer {
                    visible: root.live && (heading.truncated || heading.text !== heading.fullTitle)
                    acceptedButtons: Qt.NoButton
                    cursorShape: Qt.ArrowCursor
                    stateColor: "transparent"
                    enableRipple: false
                    tooltipText: heading.fullTitle
                    tooltipMultiline: true
                }

                TextMetrics {
                    id: periodMetrics
                    font: heading.font
                    text: heading.period
                }
            }
        }

        Row {
            id: actions

            // Eine in der Pause gedrückte Leertaste darf beim Einblenden
            // keine Aktion auslösen. Alle drei Ziele gemeinsam sperren.
            enabled: forecastLoader.active
            visible: forecastLoader.active

            anchors.right: parent.right
            anchors.verticalCenter: parent.verticalCenter
            spacing: header.narrow ? 0 : Theme.spacingXS

            PageButton {
                iconName: I18n.isRtl ? "chevron_right" : "chevron_left"
                Accessible.name: I18n.tr("Previous")
                enabled: !forecastLoader.active || root.start > 0
                onClicked: root.step(-1)
            }

            PageButton {
                iconName: "today"
                Accessible.name: I18n.tr("Today")
                onClicked: root.resetPage()
            }

            PageButton {
                iconName: I18n.isRtl ? "chevron_left" : "chevron_right"
                Accessible.name: I18n.tr("Next")
                enabled: !forecastLoader.active || root.start < root.maxStart
                onClicked: root.step(1)
            }
        }
    }

    Loader {
        id: forecastLoader

        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: header.bottom
        anchors.bottom: parent.bottom
        // Die Seite bleibt in manualPage gespeichert. Zeitstempel und
        // Kartendaten erst nach dem Wiedereinblenden neu auswerten.
        active: root.live && root.visible
        sourceComponent: root.chartMode ? chart : cards
    }

    Component {
        id: chart
        WeatherForecastChart {
            daily: root.daily
            currentIndex: root.currentIndex
            visibleCount: root.visibleCount
            startIndex: root.start
            onPageRequested: delta => root.step(delta)
        }
    }

    Component {
        id: cards
        Item {
            Row {
                id: cardRow
                anchors.fill: parent
                anchors.topMargin: Theme.spacingS
                anchors.leftMargin: Theme.spacingM
                anchors.rightMargin: Theme.spacingM
                anchors.bottomMargin: Theme.spacingM
                spacing: Theme.spacingS
                Repeater {
                    model: root.forecasts.slice(root.start, root.start + root.visibleCount)
                    WeatherForecastCard {
                        required property var modelData
                        required property int index
                        width: (cardRow.width - cardRow.spacing * (root.visibleCount - 1)) / root.visibleCount
                        height: cardRow.height
                        daily: root.daily
                        dense: true
                        forecastData: modelData
                        isCurrent: root.start + index === root.currentIndex
                    }
                }
            }

            StyledText {
                anchors.centerIn: parent
                visible: root.forecasts.length === 0
                text: I18n.tr("Forecast Not Available")
                color: Theme.onSurfaceVariant
            }
        }
    }
}
