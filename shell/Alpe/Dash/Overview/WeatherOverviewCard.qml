pragma ComponentBehavior: Bound

import QtQuick
import qs.Common
import qs.Services
import qs.Alpe.Widgets
import qs.Alpe.Dash
import qs.Alpe.Dash.Weather
import "../Weather/WeatherVisuals.js" as Visuals

Card {
    id: root

    property bool live: Window.window?.visible ?? false
    property bool weatherRefHeld: false
    property bool singleColumn: false

    readonly property bool available: WeatherService.weather.available
    readonly property bool tall: height > width
    // Beim Wechsel zur breiten Zeile muss die ganze Temperatur samt Einheit
    // auch neben einem vergrösserten Wettersymbol Platz haben.
    readonly property bool narrow: width < DashMetrics.gridRowUnit * 2
                                   || (available && height < DashMetrics.gridRowUnit * 2
                                       && rowSpace < minTemp.requiredWidth)
    // Die verfügbare Breite vor der Layoutwahl berechnen, da der Innenrand davon abhängt.
    readonly property real rowIconWidth: Math.max(0, Math.min(DashMetrics.weatherChipSize, height - Theme.spacingM * 2))
    readonly property real rowSpace: Math.max(0, (width - rowIconWidth - Theme.spacingM * 4) / 2)
    TextMetrics {
        id: minTemp
        // Ein fettes C kann rechts über den Vorschub hinausragen.
        readonly property real requiredWidth: Math.ceil(Math.max(advanceWidth, boundingRect.right))
        text: root.tempText
        font.family: tempLabel.font.family
        font.pixelSize: tempLabel.minimumPixelSize
        font.weight: tempLabel.font.weight
    }
    readonly property bool compact: narrow && !tall
    // In einer besonders schmalen Rasterspalte stehen Symbol und Wert untereinander.
    readonly property bool slim: tall && width <= DashMetrics.gridRowUnit
    readonly property bool shortStack: slim && height <= DashMetrics.gridRowUnit
    readonly property bool wide: width >= DashMetrics.gridRowUnit * 3
    readonly property bool roomy: !narrow && height >= DashMetrics.gridRowUnit * 2
    readonly property bool stacked: tall || narrow || roomy
    readonly property bool heroLayout: available && roomy && wide
    readonly property bool showReadings: options.readings !== false
    readonly property bool showCity: options.city === true && available && !!WeatherService.weather.city
    readonly property string cityText: WeatherService.weather.city ?? ""
    readonly property string rowTitle: showCity && wide ? cityText + " · " + conditionText : conditionText
    readonly property string rowSubtitle: {
        if (showReadings)
            return wide ? readingsText : feelsLikeText;
        return showCity && !wide ? cityText : "";
    }
    readonly property string iconName: available ? WeatherService.getWeatherIcon(WeatherService.weather.wCode, WeatherService.weather.isDay) : WeatherService.setupIcon
    readonly property string tempText: available ? WeatherService.currentTempText(false) : WeatherService.setupText || I18n.tr("No Weather")
    readonly property string conditionText: available ? WeatherService.getWeatherCondition(WeatherService.weather.wCode) : ""
    readonly property string feelsLikeText: {
        if (!available)
            return "";
        const feelsLike = SettingsData.useFahrenheit ? (WeatherService.weather.feelsLikeF ?? WeatherService.weather.tempF) : (WeatherService.weather.feelsLike ?? WeatherService.weather.temp);
        return feelsLike == null ? "" : I18n.tr("Feels Like %1°", "weather feels like temperature").arg(feelsLike);
    }
    readonly property string readingsText: [feelsLikeText, moreReadings].filter(s => s).join(" · ")
    readonly property string moreReadings: {
        if (!available)
            return "";
        const parts = [];
        const humidity = WeatherService.formatPercent(WeatherService.weather.humidity);
        if (humidity)
            parts.push(humidity);
        const wind = WeatherService.formatSpeed(WeatherService.weather.wind);
        if (wind)
            parts.push(wind);
        return parts.join(" · ");
    }

    entryId: "weather"
    tone: options.tone ?? ""
    clickable: true
    pad: (compact || slim) && !summary.active ? Theme.spacingS : Theme.spacingM
    implicitHeight: summary.active ? summary.implicitHeight + 2 * pad : 0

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

    onLiveChanged: syncWeatherRef(live)
    Component.onCompleted: syncWeatherRef(live)
    Component.onDestruction: syncWeatherRef(false)

    // Referenz 0.19, S. 31: Die einspaltige Übersicht kann mit der Schrift
    // wachsen. Temperatur links, freies Symbol rechts, darunter die Angaben.
    Loader {
        id: summary
        active: root.singleColumn && root.available
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.verticalCenter: parent.verticalCenter

        sourceComponent: Item {
            implicitHeight: Math.max(labels.implicitHeight, symbol.height)

            AlpeIcon {
                id: symbol
                anchors.right: parent.right
                anchors.verticalCenter: parent.verticalCenter
                name: root.iconName
                size: Math.max(1, Math.min(DashMetrics.weatherChipSize, parent.width / 4))
                color: root.accentColor
            }

            Column {
                id: labels
                anchors.left: parent.left
                width: Math.max(1, parent.width - symbol.width - Theme.spacingM)
                anchors.verticalCenter: parent.verticalCenter
                spacing: Theme.spacingXXS

                StyledText {
                    width: parent.width
                    text: root.tempText
                    font.pixelSize: Theme.fontSizeDisplay
                    font.weight: Theme.fontWeightMedium
                    fontSizeMode: Text.HorizontalFit
                    minimumPixelSize: Theme.fontSizeSmall
                    wrapMode: Text.NoWrap
                    color: root.contentColor
                }

                StyledText {
                    id: description
                    readonly property var parts: [root.showCity ? root.cityText : "", root.conditionText,
                        root.showReadings ? root.feelsLikeText : ""].filter(s => s)
                    width: parent.width
                    text: parts.join(measure.advanceWidth > width ? "\n" : " · ")
                    font.pixelSize: Theme.fontSizeMedium
                    wrapMode: Text.Wrap
                    elide: Text.ElideNone
                    color: root.contentColor

                    TextMetrics {
                        id: measure
                        font: description.font
                        text: description.parts.join(" · ")
                    }
                }

                StyledText {
                    width: parent.width
                    visible: root.showReadings && text !== ""
                    text: root.moreReadings
                    font.pixelSize: Theme.fontSizeSmall
                    wrapMode: Text.Wrap
                    elide: Text.ElideNone
                    color: root.mutedColor
                }
            }
        }
    }

    Column {
        anchors.fill: parent
        spacing: Theme.spacingXS
        visible: root.compact && !summary.active

        Row {
            width: parent.width
            height: parent.height - compactCondition.height - parent.spacing
            spacing: Theme.spacingXS

            Item {
                id: compactIcon
                anchors.verticalCenter: parent.verticalCenter
                // Die Einheit bleibt lesbar, auch wenn nur eine Rasterspalte Platz hat.
                readonly property real spaceForIcon: parent.width - parent.spacing - Math.ceil(compactTemp.advanceWidth)
                width: Math.min(parent.height, parent.width * DashMetrics.weatherCompactIconRatio, root.available ? Math.max(0, spaceForIcon) : parent.width)
                visible: width > 0
                height: width

                AlpeIcon {
                    anchors.centerIn: parent
                    name: root.iconName
                    size: parent.width
                    color: root.accentColor
                    visible: !WeatherService.loading
                }

                AlpeSpinner {
                    anchors.centerIn: parent
                    size: parent.width
                    color: root.contentColor
                    visible: WeatherService.loading
                }
            }

            TextMetrics {
                id: compactTemp
                text: compactValue.text
                font.family: compactValue.font.family
                font.pixelSize: compactValue.minimumPixelSize
                font.weight: compactValue.font.weight
            }

            StyledText {
                id: compactValue
                anchors.verticalCenter: parent.verticalCenter
                width: Math.max(0, parent.width - compactIcon.width - (compactIcon.width > 0 ? parent.spacing : 0))
                height: parent.height
                text: root.available ? root.tempText : ""
                font.pixelSize: Theme.fontSizeXXLarge
                minimumPixelSize: Theme.fontSizeSmall
                fontSizeMode: Text.Fit
                font.weight: Theme.fontWeightMedium
                color: root.contentColor
                horizontalAlignment: Text.AlignRight
                verticalAlignment: Text.AlignVCenter
                elide: Text.ElideRight
            }
        }

        StyledText {
            id: compactCondition
            width: parent.width
            maximumLineCount: 1
            fontSizeMode: Text.HorizontalFit
            minimumPixelSize: Theme.fontSizeXSmall
            text: root.available ? (root.showCity ? root.cityText : root.conditionText) : root.tempText
            font.pixelSize: Theme.fontSizeSmall
            font.weight: Theme.fontWeightMedium
            color: root.mutedColor
            elide: Text.ElideRight
        }
    }

    Item {
        id: stackedLayout
        anchors.fill: parent
        visible: root.stacked && !root.compact && !root.heroLayout && !summary.active

        AlpeMaterialShape {
            id: stackedChip
            readonly property var sizes: Visuals.stackedIcon(parent.width, parent.height,
                stackedDetails.implicitHeight, Theme.spacingXS, root.slim ? Theme.iconSizeLarge : 0)
            width: sizes.box
            height: width
            shape: Visuals.conditionShape(WeatherService.weather.wCode, WeatherService.weather.isDay)
            color: root.slim ? "transparent" : root.chipColor

            AlpeIcon {
                anchors.centerIn: parent
                name: root.iconName
                size: stackedChip.sizes.size
                color: root.accentColor
                visible: !WeatherService.loading
            }

            AlpeSpinner {
                anchors.centerIn: parent
                size: stackedChip.sizes.size
                color: root.contentColor
                visible: WeatherService.loading
            }
        }

        StyledText {
            anchors.top: parent.top
            anchors.right: parent.right
            anchors.left: stackedChip.right
            anchors.leftMargin: Theme.spacingS
            text: root.cityText
            font.pixelSize: Theme.fontSizeSmall
            font.weight: Theme.fontWeightMedium
            color: root.mutedColor
            horizontalAlignment: Text.AlignRight
            maximumLineCount: 1
            elide: Text.ElideRight
            visible: root.showCity && !root.narrow
        }

        FontMetrics {
            id: stackedTempMetrics
            font: stackedTemp.font
        }

        Column {
            id: stackedDetails
            readonly property int captionMin: root.slim ? Math.min(Theme.fontSizeXSmall, 12) : Theme.fontSizeXSmall
            // Bei acht Rasterspalten bleibt sonst weniger als ein Wort Platz.
            readonly property real sideRoom: root.slim ? Math.max(0, Math.min(Theme.spacingS - Theme.spacingXXS, (48 - width) / 2)) : 0
            readonly property int compactSize: Math.min(Theme.fontSizeSmall, Theme.iconSizeSmall)
            // Eine Zeile für Symbol und gegebenenfalls Ort freihalten.
            readonly property real tempRoom: stackedLayout.height - Theme.spacingXS
                - Math.max(Theme.iconSize, root.showCity && !root.narrow ? Theme.fontSizeSmall * 1.5 : 0)
                - (stackedCondition.visible ? stackedCondition.height : 0)
                - (stackedReadings.visible ? stackedReadings.height : 0)
                - (bottomCity.visible ? bottomCity.height : 0)
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.bottom: parent.bottom
            spacing: 0

            StyledText {
                id: stackedTemp
                x: -stackedDetails.sideRoom
                width: parent.width + 2 * stackedDetails.sideRoom
                height: root.available ? Math.max(1, Math.min(Math.ceil(stackedTempMetrics.height), stackedDetails.tempRoom)) : undefined
                text: root.tempText
                font.pixelSize: root.available ? Math.min(Theme.fontSizeDisplay * 1.5, stackedLayout.height * 0.32) : Theme.fontSizeMedium
                font.weight: Theme.fontWeightMedium
                minimumPixelSize: root.slim ? stackedDetails.compactSize : Theme.fontSizeSmall
                wrapMode: root.slim && root.available ? Text.NoWrap : Text.WordWrap
                fontSizeMode: Text.Fit
                color: root.contentColor
                elide: Text.ElideRight
            }

            StyledText {
                id: stackedCondition
                width: parent.width
                // Wie bei der kompakten Karte hat eine Rasterzeile genau eine Nebenzeile.
                text: root.shortStack && root.showCity ? root.cityText : root.conditionText
                fontSizeMode: Text.HorizontalFit
                minimumPixelSize: stackedDetails.captionMin
                font.pixelSize: root.shortStack ? stackedDetails.compactSize
                    : root.narrow ? Theme.fontSizeSmall : Theme.fontSizeMedium
                font.weight: Theme.fontWeightMedium
                color: root.mutedColor
                elide: Text.ElideRight
                maximumLineCount: 1
                visible: text !== ""
            }

            StyledText {
                id: stackedReadings
                x: -stackedDetails.sideRoom
                width: parent.width + 2 * stackedDetails.sideRoom
                text: root.narrow ? root.feelsLikeText : root.readingsText
                wrapMode: root.narrow ? Text.WordWrap : Text.NoWrap
                maximumLineCount: 2
                fontSizeMode: Text.HorizontalFit
                minimumPixelSize: root.slim ? stackedDetails.captionMin : Math.round(Theme.fontSizeSmall * 0.75)
                font.pixelSize: root.slim ? stackedDetails.compactSize : Theme.fontSizeSmall
                color: root.mutedColor
                elide: Text.ElideRight
                visible: !root.shortStack && root.showReadings && text !== ""
            }

            StyledText {
                id: bottomCity
                width: parent.width
                text: root.cityText
                maximumLineCount: 1
                fontSizeMode: root.slim ? Text.HorizontalFit : Text.FixedSize
                minimumPixelSize: stackedDetails.captionMin
                font.pixelSize: Theme.fontSizeSmall
                font.weight: Theme.fontWeightMedium
                color: root.mutedColor
                elide: Text.ElideRight
                visible: root.showCity && root.narrow && !root.shortStack
            }
        }
    }

    WeatherHero {
        anchors.fill: parent
        visible: root.heroLayout && !summary.active
        showCity: root.showCity
        showSunTimes: root.showReadings
        showFeelsLike: root.showReadings
        tone: root.tone
        flat: true
    }

    Row {
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.verticalCenter: parent.verticalCenter
        spacing: Theme.spacingM
        visible: !root.stacked && !summary.active

        AlpeMaterialShape {
            id: iconChip
            anchors.verticalCenter: parent.verticalCenter
            width: root.rowIconWidth
            height: width
            shape: Visuals.conditionShape(WeatherService.weather.wCode, WeatherService.weather.isDay)
            color: root.chipColor

            AlpeIcon {
                anchors.centerIn: parent
                name: root.iconName
                size: Theme.iconSize
                color: root.accentColor
            }
        }

        Column {
            anchors.verticalCenter: parent.verticalCenter
            width: parent.width - iconChip.width - tempLabel.width - parent.spacing * 2
            spacing: 0

            StyledText {
                width: parent.width
                text: root.available ? root.rowTitle : root.tempText
                wrapMode: Text.NoWrap
                font.pixelSize: Theme.fontSizeMedium
                font.weight: Theme.fontWeightMedium
                fontSizeMode: Text.HorizontalFit
                minimumPixelSize: Theme.fontSizeXSmall
                color: root.contentColor
                elide: Text.ElideRight
            }

            StyledText {
                width: parent.width
                text: root.rowSubtitle
                wrapMode: Text.NoWrap
                font.pixelSize: Theme.fontSizeSmall
                font.weight: Theme.fontWeightMedium
                fontSizeMode: Text.HorizontalFit
                minimumPixelSize: Theme.fontSizeXSmall
                color: root.mutedColor
                elide: Text.ElideRight
                visible: text !== ""
            }
        }

        TextMetrics {
            id: rowReadings
            font.family: tempLabel.resolvedFontFamily
            font.pixelSize: Theme.fontSizeXSmall
            font.weight: Theme.fontWeightMedium
            text: root.rowSubtitle
        }

        StyledText {
            id: tempLabel
            anchors.verticalCenter: parent.verticalCenter
            // Der zweiten Zeile nur dann Platz abgeben, wenn anschliessend
            // alle Messwerte und die Temperatur samt Einheit lesbar bleiben.
            readonly property real remaining: 2 * root.rowSpace - Math.ceil(rowReadings.advanceWidth)
            width: Math.min(implicitWidth, root.rowSpace, root.wide && remaining >= minTemp.requiredWidth + Theme.spacingXS
                ? remaining : root.rowSpace)
            text: root.available ? root.tempText : ""
            font.pixelSize: DashMetrics.weatherTempSize
            fontSizeMode: Text.HorizontalFit
            minimumPixelSize: Theme.fontSizeXSmall
            wrapMode: Text.NoWrap
            font.weight: Theme.fontWeightMedium
            color: root.contentColor
        }
    }
}
