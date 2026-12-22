pragma ComponentBehavior: Bound

import QtQuick
import qs.Common
import qs.Services
import qs.Alpe.Widgets
import qs.Alpe.Dash
import "WeatherVisuals.js" as Visuals

Rectangle {
    id: root

    property var date: null
    property bool daily: true
    property var forecastData: null
    property bool dense: false

    property bool isCurrent: {
        if (!date)
            return false;
        if (daily)
            return WeatherService.calendarDayDifference(new Date(), date) === 0;
        return WeatherService.calendarHourDifference(new Date(), date) === 0;
    }
    readonly property string dateText: {
        if (daily)
            return WeatherService.formatForecastDay(root.forecastData?.rawDate || root.forecastData?.rawSunrise || (date ? Qt.formatDate(date, "yyyy-MM-dd") : ""), 0);
        if (!root.forecastData?.rawTime)
            return root.forecastData?.time ?? "--";
        return Visuals.clockTime(root.forecastData.rawTime)?.toLocaleTimeString(I18n.locale(), SettingsData.use24HourClock ? "HH:mm" : "h:mm AP") ?? "--";
    }
    readonly property string tempText: {
        const temperature = key => Visuals.forecastTemperature(root.forecastData, key, SettingsData.useFahrenheit);
        if (daily)
            return temperature("tempMax") + " / " + temperature("tempMin");
        return temperature("temp");
    }
    readonly property var details: {
        void SettingsData.windSpeedUnit;
        void SettingsData.useFahrenheit;
        if (daily)
            return [];
        return [
            {
                "icon": "thermostat",
                "text": Visuals.forecastTemperature(root.forecastData, "feelsLike", SettingsData.useFahrenheit)
            },
            {
                "icon": "humidity_low",
                "text": WeatherService.formatPercent(root.forecastData?.humidity) ?? "--"
            },
            {
                "icon": "air",
                "text": WeatherService.formatSpeed(root.forecastData?.wind) ?? "--"
            },
            {
                "icon": "rainy",
                "text": WeatherService.formatPercent(root.forecastData?.precipitationProbability) ?? "--"
            }
        ];
    }
    // Zwei Temperaturzeilen in einer niedrigen Tageskarte freihalten.
    readonly property bool tight: dense && daily && height < Theme.iconSizeLarge + Theme.spacingXS * 2
                                    + (Theme.fontSizeSmall + Theme.fontSizeMedium * 2) * 1.3
    readonly property color foreground: isCurrent ? Theme.onPrimaryContainer : Theme.surfaceText
    readonly property color muted: isCurrent ? Theme.withAlpha(Theme.onPrimaryContainer, DashMetrics.mutedAlpha) : Theme.onSurfaceVariant

    radius: Theme.cornerRadiusL
    color: isCurrent ? Theme.foregroundColor(Theme.primaryContainer, false) : DashMetrics.chipColor

    Column {
        anchors.centerIn: parent
        width: parent.width - Theme.spacingS * 2
        spacing: root.tight ? Math.max(0, Math.min(Theme.spacingXXS,
                Math.floor((root.height - period.height - symbol.height - temperatures.height) / 2))) : Theme.spacingXS

        StyledText {
            id: period
            width: parent.width
            text: root.forecastData ? root.dateText : I18n.tr("Forecast Not Available")
            font.pixelSize: Theme.fontSizeSmall
            font.weight: Theme.fontWeightMedium
            color: root.forecastData ? root.foreground : Theme.outline
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.NoWrap
            fontSizeMode: Text.HorizontalFit
            minimumPixelSize: Math.min(12, font.pixelSize)
            elide: Text.ElideRight
        }

        AlpeIcon {
            id: symbol
            anchors.horizontalCenter: parent.horizontalCenter
            name: root.forecastData ? WeatherService.getWeatherIcon(root.forecastData.wCode, root.forecastData.isDay ?? true) : "cloud"
            size: root.tight ? Theme.iconSizeSmall : Theme.iconSizeLarge
            color: root.isCurrent ? root.foreground : Theme.primary
            visible: root.forecastData !== null
        }

        TextMetrics {
            id: pairMetrics
            font: temperatures.font
            text: root.dense && root.daily ? root.tempText : ""
        }

        StyledText {
            id: temperatures

            // Bei tiefen Werten beide Zeilen bis an den kleinen Innenrand
            // nutzen. Die Entscheidung über den Umbruch bleibt davon unabhängig.
            readonly property bool separate: root.dense && root.daily && pairMetrics.advanceWidth > parent.width
            anchors.horizontalCenter: parent.horizontalCenter
            width: separate ? Math.max(0, root.width - Theme.spacingXS * 2) : parent.width
            text: separate ? root.tempText.replace(" / ", "\n") : root.tempText
            Accessible.name: root.tempText
            font.pixelSize: Theme.fontSizeMedium
            font.weight: Theme.fontWeightMedium
            color: root.foreground
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.NoWrap
            fontSizeMode: Text.HorizontalFit
            minimumPixelSize: Math.min(12, font.pixelSize)
            elide: Text.ElideRight
            visible: root.forecastData !== null
        }

        Column {
            id: detailRows
            width: parent.width
            spacing: Theme.spacingXXS
            visible: !root.dense && root.details.length > 0

            Repeater {
                model: root.details

                Row {
                    required property var modelData

                    anchors.horizontalCenter: detailRows.horizontalCenter
                    spacing: Theme.spacingXS

                    AlpeIcon {
                        anchors.verticalCenter: parent.verticalCenter
                        name: parent.modelData.icon
                        size: Theme.iconSizeSmall
                        color: root.muted
                    }

                    StyledText {
                        anchors.verticalCenter: parent.verticalCenter
                        text: parent.modelData.text
                        font.pixelSize: Theme.fontSizeSmall
                        color: root.muted
                    }
                }
            }
        }
    }
}
