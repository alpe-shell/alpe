pragma ComponentBehavior: Bound

import QtQuick
import qs.Common
import qs.Services
import qs.Alpe.Widgets
import qs.Alpe.Dash
import qs.Alpe.Dash.Weather
import qs.Modules.ControlCenter.Widgets

Item {
    id: root

    property string entryId: "weather"
    property bool live: Window.window?.visible ?? false
    property bool editMode: false
    property bool weatherRefHeld: false
    property var transientSurfaceTracker: null
    readonly property bool available: WeatherService.hasWeatherForLocation
    readonly property var addable: widgets.addable
    readonly property Item focusTarget: available ? widgets.focusTarget : WeatherService.needsSetup ? setupButton : refreshButton
    readonly property var menuActions: [
        {
            label: I18n.tr("Refresh Weather"),
            iconName: "refresh",
            enabled: !WeatherService.fetching && !WeatherService.needsSetup,
            action: () => WeatherService.forceRefresh()
        },
        {
            label: I18n.tr("Settings"),
            iconName: "settings",
            action: () => {
                PopoutService.closeDash();
                PopoutService.openSettingsWithTab("weather");
            }
        }
    ]
    readonly property bool blocksTabNavigation: widgets.blocksTabNavigation
    readonly property bool cardInteracting: widgets.cardInteracting
    readonly property var forecastOptions: [DashRegistry.choice("forecast", I18n.tr("Forecast", "weather widget option label for forecast display type"), "chart", [
            {
                "value": "chart",
                "text": I18n.tr("Chart", "noun, weather forecast display option")
            },
            {
                "value": "cards",
                "text": I18n.tr("Cards", "noun, weather forecast display option")
            }
        ])]
    readonly property var metricOptions: [DashRegistry.toggle("graphics", I18n.tr("Show graphics", "Dashboard widget option for decorative data graphics"), true), DashRegistry.toneOption()]

    implicitWidth: DashMetrics.contentWidthFor(SettingsData.showWeekNumber, DashMetrics.panelColumnsFor(entryId))
    implicitHeight: widgets.implicitHeight + widgets.anchors.topMargin
    LayoutMirroring.enabled: I18n.isRtl
    LayoutMirroring.childrenInherit: true

    function syncWeatherRef(wanted) {
        if (wanted === weatherRefHeld)
            return;
        weatherRefHeld = wanted;
        if (wanted) {
            WeatherService.addRef();
            return;
        }
        WeatherService.removeRef();
    }

    function openAddMenu(anchor) {
        widgets.openAddMenu(anchor);
    }
    function resetWidgets() {
        widgets.resetWidgets();
    }
    function clearWidgets() {
        widgets.clearWidgets();
    }
    function handleKeyEvent(event) {
        return widgets.handleKeyEvent(event);
    }
    function cycleFocus(backwards) {
        return widgets.cycleFocus(backwards);
    }

    onLiveChanged: syncWeatherRef(live)
    Component.onCompleted: syncWeatherRef(live)
    Component.onDestruction: syncWeatherRef(false)

    Rectangle {
        id: notice

        visible: root.available && WeatherService.refreshFailed
        width: parent.width
        implicitHeight: Math.max(warningIcon.height, message.implicitHeight) + Theme.spacingS * 2
        color: Theme.cardSurface
        radius: Theme.cornerRadius

        AlpeIcon {
            id: warningIcon
            anchors.left: parent.left
            anchors.leftMargin: Theme.spacingS
            anchors.verticalCenter: parent.verticalCenter
            name: "warning"
            size: Theme.fontSizeLarge
            color: Theme.surfaceText
        }

        StyledText {
            id: message
            anchors.left: warningIcon.right
            anchors.right: parent.right
            anchors.margins: Theme.spacingS
            anchors.verticalCenter: parent.verticalCenter
            text: I18n.tr("Last known data · Refresh failed")
            font.pixelSize: Theme.fontSizeSmall
            color: Theme.surfaceText
            wrapMode: Text.Wrap
            elide: Text.ElideNone
        }
    }

    DashWidgetGrid {
        id: widgets
        anchors.fill: parent
        anchors.topMargin: notice.visible ? notice.height + (root.editMode ? PopoutMetrics.editOverflow : DashMetrics.gridGap) : 0
        onYChanged: {
            if (live)
                Qt.callLater(revealFocus);
        }
        entryId: root.entryId
        transientSurfaceTracker: root.transientSurfaceTracker
        live: root.live && root.available
        editMode: root.editMode
        visible: root.available || root.editMode
        definitions: [
            {
                id: "conditions",
                text: I18n.tr("Current conditions", "Weather dashboard widget"),
                icon: "partly_cloudy_day",
                component: conditions,
                w: 2,
                h: 2,
                minW: 2,
                minH: 2,
                maxW: 4,
                maxH: 3,
                options: [DashRegistry.toneOption("primary"), DashRegistry.toggle("city", I18n.tr("Show city"), false)]
            },
            {
                id: "readings",
                text: I18n.tr("Readings", "weather widget title, grid of current measurements"),
                icon: "grid_view",
                component: readings,
                w: 2,
                h: 2,
                minW: 2,
                minH: 1,
                maxW: 4,
                maxH: 2,
                options: [DashRegistry.toneOption()]
            },
            {
                id: "hourly",
                text: I18n.tr("Hourly", "adjective, hourly weather forecast widget title"),
                icon: "schedule",
                component: hourly,
                w: 4,
                h: 2,
                minW: 2,
                minH: 2,
                maxW: 4,
                maxH: 4,
                options: root.forecastOptions
            },
            {
                id: "sun",
                text: I18n.tr("Sun", "Weather daylight widget title"),
                icon: "sunny",
                component: sun,
                w: 1,
                h: 2,
                minH: 2,
                maxW: 4,
                maxH: 3,
                options: [DashRegistry.toneOption()],
                enabled: false
            },
            {
                id: "moon",
                text: I18n.tr("Moon", "Weather moon position widget title"),
                icon: "dark_mode",
                component: moon,
                w: 1,
                h: 2,
                minH: 2,
                maxW: 4,
                maxH: 3,
                options: [DashRegistry.toneOption()],
                enabled: false
            },
            {
                id: "humidity",
                text: I18n.tr("Humidity"),
                icon: "humidity_low",
                component: metric,
                w: 1,
                h: 2,
                minH: 2,
                maxW: 2,
                maxH: 3,
                options: root.metricOptions,
                enabled: false
            },
            {
                id: "wind",
                text: I18n.tr("Wind"),
                icon: "air",
                component: metric,
                w: 1,
                h: 2,
                minH: 2,
                maxW: 2,
                maxH: 3,
                options: root.metricOptions,
                enabled: false
            },
            {
                id: "daily",
                text: I18n.tr("Daily", "adjective, daily weather forecast widget title"),
                icon: "calendar_month",
                component: daily,
                w: 4,
                h: 2,
                minW: 2,
                minH: 2,
                maxW: 4,
                maxH: 4,
                options: root.forecastOptions
            },
            {
                id: "pressure",
                text: I18n.tr("Pressure"),
                icon: "speed",
                component: metric,
                w: 1,
                h: 2,
                minH: 2,
                maxW: 2,
                maxH: 3,
                options: root.metricOptions,
                enabled: false
            },
            {
                id: "precipitation",
                text: I18n.tr("Precipitation"),
                icon: "rainy",
                component: metric,
                w: 1,
                h: 2,
                minH: 2,
                maxW: 2,
                maxH: 3,
                options: root.metricOptions,
                enabled: false
            },
            {
                id: "visibility",
                text: I18n.tr("Visibility", "weather visibility distance metric", true),
                icon: "visibility",
                component: metric,
                w: 1,
                h: 2,
                minH: 2,
                maxW: 2,
                maxH: 3,
                options: root.metricOptions,
                enabled: false
            },
            {
                id: "uv",
                text: I18n.tr("UV Index"),
                icon: "light_mode",
                component: metric,
                w: 1,
                h: 2,
                minH: 2,
                maxW: 2,
                maxH: 3,
                options: root.metricOptions,
                enabled: false
            }
        ]
    }

    Component {
        id: conditions
        WeatherHero {
            showCity: widgetOptions.city === true
            showSunTimes: true
        }
    }

    Component {
        id: metric
        WeatherMetricCard {}
    }

    Component {
        id: readings
        WeatherReadingsCard {}
    }

    Component {
        id: hourly
        WeatherForecastWidget {
            chartMode: widgetOptions.forecast !== "cards"
        }
    }

    Component {
        id: daily
        WeatherForecastWidget {
            daily: true
            chartMode: widgetOptions.forecast !== "cards"
        }
    }

    Component {
        id: sun
        WeatherSky {}
    }

    Component {
        id: moon
        WeatherSky {
            moon: true
        }
    }

    Column {
        anchors.centerIn: parent
        width: parent.width
        spacing: Theme.spacingM
        visible: !root.available && !root.editMode

        CcEmptyState {
            iconName: WeatherService.setupIcon
            title: {
                if (WeatherService.needsLocation)
                    return I18n.tr("No location chosen yet", "Title of the empty weather page");
                if (WeatherService.needsProvider)
                    return I18n.tr("No weather provider is enabled", "Title of the empty weather page");
                return I18n.tr("No weather data available");
            }
            subtitle: {
                if (WeatherService.needsLocation)
                    return I18n.tr("alpe loads weather only once you choose a place or allow automatic location.", "Explanation on the empty weather page");
                return WeatherService.needsSetup || WeatherService.weather.available ? "" : WeatherService.lastFetchError;
            }
        }

        Row {
            anchors.horizontalCenter: parent.horizontalCenter
            spacing: Theme.spacingS

            AlpeRefreshButton {
                id: refreshButton
                visible: !WeatherService.needsSetup
                busy: WeatherService.fetching
                Accessible.name: I18n.tr("Refresh Weather")
                onClicked: WeatherService.forceRefresh()
            }

            AlpeButton {
                id: setupButton
                text: WeatherService.setupText || I18n.tr("Settings")
                iconName: WeatherService.needsLocation ? "add_location_alt" : "settings"
                onClicked: PopoutService.openWeatherSetup()
            }
        }
    }
}
