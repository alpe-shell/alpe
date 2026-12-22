pragma ComponentBehavior: Bound

import QtQuick
import qs.Common
import qs.Modules.Plugins
import qs.Services
import qs.Alpe.Widgets

BasePill {
    id: root

    visible: SettingsData.weatherEnabled
    readonly property real widthLimit: WeatherService.needsSetup ? 180 : 100
    readonly property string symbol: WeatherService.weather.available ? WeatherService.getWeatherIcon(WeatherService.weather.wCode) : WeatherService.setupIcon

    Component.onCompleted: WeatherService.addRef()
    Component.onDestruction: WeatherService.removeRef()

    content: Component {
        Item {
            implicitWidth: {
                if (!SettingsData.weatherEnabled)
                    return 0;
                if (root.isVerticalOrientation)
                    return root.contentThickness;
                return Math.min(root.widthLimit - root.horizontalPadding * 2, weatherRow.implicitWidth);
            }
            implicitHeight: root.isVerticalOrientation ? weatherColumn.implicitHeight : root.contentThickness

            Column {
                id: weatherColumn
                visible: root.isVerticalOrientation
                anchors.centerIn: parent
                spacing: 1

                AlpeIcon {
                    name: root.symbol
                    size: Theme.barIconSize(root.barThickness, -6, root.barConfig?.maximizeWidgetIcons, root.barConfig?.iconScale)
                    color: root.widgetIconColor
                    anchors.horizontalCenter: parent.horizontalCenter
                }

                StyledText {
                    visible: !WeatherService.needsSetup
                    text: {
                        if (!WeatherService.weather.available) {
                            return "--";
                        }
                        const temp = SettingsData.useFahrenheit ? WeatherService.weather.tempF : WeatherService.weather.temp;
                        return temp ?? "--";
                    }
                    font.pixelSize: Theme.barTextSize(root.barThickness, root.barConfig?.fontScale, root.barConfig?.maximizeWidgetText)
                    color: root.contentColor
                    anchors.horizontalCenter: parent.horizontalCenter
                }
            }

            Row {
                id: weatherRow
                visible: !root.isVerticalOrientation
                anchors.centerIn: parent
                spacing: Theme.spacingXS

                AlpeIcon {
                    name: root.symbol
                    size: Theme.barIconSize(root.barThickness, -6, root.barConfig?.maximizeWidgetIcons, root.barConfig?.iconScale)
                    color: root.widgetIconColor
                    anchors.verticalCenter: parent.verticalCenter
                }

                // Statt eines leeren Werts die Aufforderung; ein Klick öffnet die Wetterseite mit der Wahl.
                StyledText {
                    visible: WeatherService.needsSetup
                    width: Math.min(implicitWidth, root.widthLimit - root.horizontalPadding * 2 - Theme.barIconSize(root.barThickness, -6, root.barConfig?.maximizeWidgetIcons, root.barConfig?.iconScale) - Theme.spacingXS)
                    text: WeatherService.setupText
                    font.pixelSize: Theme.barTextSize(root.barThickness, root.barConfig?.fontScale, root.barConfig?.maximizeWidgetText)
                    wrapMode: Text.NoWrap
                    elide: Text.ElideRight
                    color: root.contentColor
                    anchors.verticalCenter: parent.verticalCenter
                }

                NumericText {
                    visible: !WeatherService.needsSetup
                    // Referenz 0.19 S. 23–25: «6°» ohne Einheitenbuchstabe.
                    text: WeatherService.currentTempText(true)
                    font.pixelSize: Theme.barTextSize(root.barThickness, root.barConfig?.fontScale, root.barConfig?.maximizeWidgetText)
                    color: root.contentColor
                    anchors.verticalCenter: parent.verticalCenter
                }
            }
        }
    }
}
