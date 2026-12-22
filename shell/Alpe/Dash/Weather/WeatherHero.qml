pragma ComponentBehavior: Bound

import QtQuick
import qs.Common
import qs.Services
import qs.Alpe.Widgets
import "WeatherVisuals.js" as Visuals

Rectangle {
    id: root

    property bool showCity: false
    property bool showSunTimes: true
    property bool showFeelsLike: true
    property var widgetOptions: ({})
    property string tone: widgetOptions.tone ?? "primary"
    property bool flat: false
    // Zwischen Temperatur und Symbol müssen auch beide Sonnenzeiten Platz haben.
    readonly property bool wide: width >= Theme.smallBreakpoint
        && width >= Theme.fontSizeDisplay * 3 + Theme.spacingL * 4 + Theme.iconSize * 4 + Theme.fontSizeSmall * 8
    readonly property var weather: WeatherService.weather
    readonly property var sun: visible && showSunTimes ? Visuals.sunDisplay(weather, WeatherService.currentDate, WeatherService) : null
    readonly property string cityText: [weather.city, weather.country].filter(s => !!s).join(", ")
    readonly property bool hasCity: showCity && cityText !== ""
    // Beide Raster geben die Höhe vor. Die Eigenhöhe bleibt unabhängig vom
    // verfügbaren Platz. In der Übersicht bringt die äussere Karte den Rand mit.
    readonly property real readingsHeight: condition.height + (showFeelsLike && feelsLike.text ? details.spacing + feelsLike.height : 0)
        + (showSunTimes ? sunTimes.implicitHeight + details.spacing : 0)
    readonly property real detailsHeight: readingsHeight + (hasCity ? city.implicitHeight + details.spacing : 0)
    readonly property real temperatureRoom: height - (flat ? 0 : Theme.spacingS * 2) - readingsHeight - details.spacing
    readonly property bool cityBeside: !wide && hasCity && temperatureRoom < city.implicitHeight + details.spacing + Theme.fontSizeXXLarge
    readonly property bool fitHeader: !wide && header.height < Math.ceil(temperatureMetrics.height)
    readonly property real emblemSize: Math.min(Theme.iconSize * 4, Math.max(1, height - Theme.spacingL * 2))

    implicitHeight: (wide ? Math.max(detailsHeight, Math.ceil(temperatureMetrics.height))
                          : detailsHeight + details.spacing + Math.ceil(temperatureMetrics.height)) + Theme.spacingL * 2
    radius: Theme.cornerRadiusXL
    color: flat ? "transparent" : toneColors.surfaceColor
    border.width: flat ? 0 : Theme.layerOutlineWidth
    border.color: Theme.outlineMedium

    AlpeTone {
        id: toneColors
        tone: root.tone
        floatingWindow: Theme.isFloatingWindow(root)
    }

    Column {
        id: details
        anchors.left: parent.left
        anchors.leftMargin: root.wide ? Theme.fontSizeDisplay * 3 + Theme.spacingL * 2 : Theme.spacingL
        anchors.right: parent.right
        anchors.rightMargin: root.wide ? Theme.iconSize * 4 + Theme.spacingL * 2 : Theme.spacingL
        anchors.verticalCenter: parent.verticalCenter
        spacing: Theme.spacingXS

        StyledText {
            id: city
            visible: root.hasCity && !root.cityBeside
            width: parent.width
            text: root.cityText
            color: toneColors.contentColor
            font.pixelSize: Theme.fontSizeMedium
            font.weight: Theme.fontWeightMedium
            wrapMode: root.flat || root.wide ? Text.NoWrap : Text.WordWrap
            maximumLineCount: 2
            elide: Text.ElideRight
        }

        Item {
            id: header
            visible: !root.wide
            width: parent.width
            height: Math.max(1, Math.min(Math.ceil(temperatureMetrics.height),
                root.temperatureRoom - (root.hasCity && !root.cityBeside ? city.height + details.spacing : 0)))

            StyledText {
                visible: root.cityBeside
                anchors.verticalCenter: parent.verticalCenter
                anchors.left: parent.left
                anchors.leftMargin: temperature.contentWidth + Theme.spacingS
                anchors.right: parent.right
                anchors.rightMargin: emblem.width + Theme.spacingS
                text: city.text
                color: city.color
                font: city.font
                wrapMode: Text.NoWrap
                elide: Text.ElideRight
            }
        }

        StyledText {
            id: condition
            readonly property bool twoLines: conditionMetrics.advanceWidth > width
            width: parent.width
            text: WeatherService.getWeatherCondition(root.weather.wCode)
            color: toneColors.contentColor
            font.pixelSize: twoLines ? Theme.fontSizeSmall : Theme.fontSizeLarge
            wrapMode: twoLines ? Text.Wrap : Text.NoWrap
            maximumLineCount: 2
            fontSizeMode: twoLines ? Text.FixedSize : Text.HorizontalFit
            minimumPixelSize: Theme.fontSizeSmall
        }

        StyledText {
            id: feelsLike
            visible: root.showFeelsLike && text !== ""
            width: parent.width
            text: {
                const value = SettingsData.useFahrenheit ? (root.weather.feelsLikeF ?? root.weather.tempF) : (root.weather.feelsLike ?? root.weather.temp);
                return value == null ? "" : I18n.tr("Feels Like %1°").arg(value);
            }
            color: toneColors.contentColor
            font.pixelSize: Theme.fontSizeSmall
            wrapMode: Text.NoWrap
            fontSizeMode: Text.HorizontalFit
        }

        Flow {
            id: sunTimes
            readonly property real timeWidth: (width - spacing) / 2 - Theme.iconSizeSmall - Theme.spacingXS
            width: parent.width
            spacing: Theme.spacingS
            visible: root.showSunTimes

            Repeater {
                model: [
                    {
                        icon: "sunrise",
                        label: I18n.tr("Sunrise", "sunrise time label, also time of day period name"),
                        time: root.sun?.riseText
                    },
                    {
                        icon: "sunset",
                        label: I18n.tr("Sunset", "sunset time label, also time of day period name"),
                        time: root.sun?.setText
                    }
                ]

                Row {
                    id: sunTime
                    required property var modelData
                    spacing: Theme.spacingXS
                    Accessible.role: Accessible.StaticText
                    Accessible.name: modelData.label + " " + (modelData.time || "--")

                    AlpeNFIcon {
                        anchors.verticalCenter: parent.verticalCenter
                        name: sunTime.modelData.icon
                        size: Theme.iconSizeSmall
                        color: toneColors.contentColor

                        StateLayer {
                            acceptedButtons: Qt.NoButton
                            cursorShape: Qt.ArrowCursor
                            stateColor: "transparent"
                            enableRipple: false
                            tooltipText: sunTime.modelData.label
                        }
                    }

                    StyledText {
                        anchors.verticalCenter: parent.verticalCenter
                        text: sunTime.modelData.time || "--"
                        font.pixelSize: Theme.fontSizeSmall
                        font.weight: Theme.fontWeightMedium
                        width: Math.max(1, Math.min(implicitWidth, sunTimes.timeWidth))
                        fontSizeMode: Text.HorizontalFit
                        wrapMode: Text.NoWrap
                        color: toneColors.contentColor
                    }
                }
            }
        }
    }

    FontMetrics {
        id: temperatureMetrics
        font: temperature.font
    }

    TextMetrics {
        id: conditionMetrics
        font.family: condition.resolvedFontFamily
        font.weight: Theme.fontWeight
        font.pixelSize: Theme.fontSizeSmall
        text: condition.text
    }

    StyledText {
        id: temperature
        anchors.left: parent.left
        anchors.leftMargin: Theme.spacingL
        y: root.wide ? (root.height - height) / 2 : details.y + header.y
        width: root.wide ? Theme.fontSizeDisplay * 3 : (details.width - emblem.width - Theme.spacingS) / (root.cityBeside ? 2 : 1)
        height: root.fitHeader ? header.height : undefined
        text: WeatherService.currentTempText(true)
        color: toneColors.contentColor
        font.pixelSize: Theme.fontSizeDisplay * 1.5
        font.weight: Theme.fontWeightMedium
        minimumPixelSize: Theme.fontSizeSmall
        wrapMode: Text.NoWrap
        fontSizeMode: root.fitHeader ? Text.Fit : Text.HorizontalFit
    }

    AlpeMaterialShape {
        id: emblem
        // Bei langem Wettertext darf das Symbol nicht bis in dessen Zeile reichen.
        readonly property bool inHeader: !root.wide && (root.fitHeader || root.cityBeside
            || Math.max(condition.contentWidth, root.hasCity ? city.contentWidth : 0)
                + Theme.spacingS + Theme.iconSize * 4 > details.width)
        anchors.right: parent.right
        anchors.rightMargin: Theme.spacingL
        anchors.top: parent.top
        anchors.topMargin: root.wide ? (root.height - height) / 2 : inHeader
            ? temperature.y + (header.height - height) / 2 : Theme.spacingL + (root.hasCity ? Theme.fontSizeMedium + Theme.spacingXS : 0)
        width: inHeader ? Math.min(root.emblemSize, header.height) : root.emblemSize
        height: width
        shape: Visuals.conditionShape(root.weather.wCode, root.weather.isDay)
        // Visuelle Referenz 0.19, S. 7: das Wettersymbol steht frei neben der Temperatur, ohne helle Form dahinter
        color: "transparent"

        AlpeIcon {
            anchors.centerIn: parent
            name: WeatherService.getWeatherIcon(root.weather.wCode, root.weather.isDay)
            size: parent.width * 0.8
            color: toneColors.contentColor
        }
    }
}
