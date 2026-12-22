pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Shapes
import qs.Common
import qs.Services
import qs.Alpe.Widgets
import qs.Alpe.Dash
import "WeatherVisuals.js" as Visuals

Rectangle {
    id: root

    property bool live: Window.window?.visible ?? false
    property bool moon: false
    property var widgetOptions: ({})
    property var currentDate: WeatherService.currentDate
    readonly property var sunTimes: live && !moon
        ? Visuals.sunDisplay(serviceWeather, currentDate, WeatherService) : null
    readonly property var moonTrack: live && moon ? WeatherService.getMoonTrack(currentDate) : null
    readonly property string riseText: moon ? (serviceWeather.moonrise ? WeatherService.formatTime(serviceWeather.moonrise) : "--")
        : (sunTimes?.riseText ?? "--")
    readonly property string setText: moon ? (serviceWeather.moonset ? WeatherService.formatTime(serviceWeather.moonset) : "--")
        : (sunTimes?.setText ?? "--")
    readonly property real sunriseTime: sunTimes?.sunrise?.getTime() ?? NaN
    readonly property real sunsetTime: sunTimes?.sunset?.getTime() ?? NaN
    readonly property bool hasSunTimes: Number.isFinite(sunriseTime) && Number.isFinite(sunsetTime) && sunsetTime > sunriseTime
    readonly property real dayProgress: hasSunTimes ? Math.max(0, Math.min(1, (currentDate.getTime() - sunriseTime) / (sunsetTime - sunriseTime))) : 0

    readonly property var serviceWeather: WeatherService.weather

    implicitHeight: DashMetrics.gridRowUnit * 2 + DashMetrics.gridGap
    radius: Theme.cornerRadiusXL
    color: toneColors.surfaceColor
    border.width: Theme.layerOutlineWidth
    border.color: Theme.outlineMedium

    AlpeTone {
        id: toneColors
        tone: root.widgetOptions.tone ?? ""
    }

    Row {
        id: title
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        anchors.margins: Theme.spacingM
        spacing: Theme.spacingS

        AlpeIcon {
            anchors.verticalCenter: parent.verticalCenter
            name: root.moon ? "dark_mode" : "light_mode"
            size: Theme.iconSize
            color: toneColors.contentColor
        }

        StyledText {
            id: titleText
            anchors.verticalCenter: parent.verticalCenter
            width: Math.max(1, parent.width - Theme.iconSize - parent.spacing)
            text: root.moon ? I18n.tr("Moon", "Weather moon position widget title") : I18n.tr("Sun", "Weather daylight widget title")
            font.pixelSize: Theme.fontSizeLarge
            font.weight: Theme.fontWeightMedium
            fontSizeMode: Text.HorizontalFit
            wrapMode: Text.NoWrap
            color: toneColors.contentColor
        }
    }

    Item {
        id: arc
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: title.bottom
        anchors.bottom: times.top
        anchors.leftMargin: Theme.spacingL
        anchors.rightMargin: Theme.spacingL
        anchors.topMargin: Theme.iconSize / 2 + Theme.spacingXS
        anchors.bottomMargin: Theme.spacingM
        LayoutMirroring.enabled: false
        LayoutMirroring.childrenInherit: true

        Shape {
            anchors.fill: parent
            visible: !root.moon
            preferredRendererType: Shape.CurveRenderer

            ShapePath {
                fillColor: Theme.withAlpha(toneColors.accentColor, Theme.stateLayerDrag)
                strokeColor: "transparent"
                strokeWidth: 0
                startX: 0
                startY: arc.height
                PathQuad {
                    x: arc.width
                    y: arc.height
                    controlX: arc.width / 2
                    controlY: -arc.height
                }
                PathLine {
                    x: 0
                    y: arc.height
                }
            }
        }

        Rectangle {
            y: root.moon ? parent.height / 2 : parent.height - height
            width: parent.width
            height: Theme.dividerWidth
            color: Theme.outlineVariant
        }

        AlpeMaterialShape {
            readonly property real progress: I18n.isRtl ? 1 - root.dayProgress : root.dayProgress
            x: arc.width * progress - width / 2
            y: arc.height * (1 - 4 * progress * (1 - progress)) - height / 2
            width: Theme.iconSize
            height: width
            shape: "sunny"
            color: toneColors.accentColor
            visible: !root.moon && root.hasSunTimes && root.currentDate.getTime() >= root.sunriseTime && root.currentDate.getTime() <= root.sunsetTime
        }

        AlpeSparkline {
            anchors.fill: parent
            visible: root.moon
            values: I18n.isRtl ? (root.moonTrack?.values ?? []).slice().reverse() : (root.moonTrack?.values ?? [])
            minimum: -1
            maximum: 1
            insetTop: 0
            insetBottom: 0
            lineWidth: Theme.outlineWidth
            lineColor: toneColors.accentColor
            fillOpacity: Theme.stateLayerDrag
        }

        AlpeNFIcon {
            readonly property real progress: root.moonTrack?.progress ?? 0
            x: arc.width * (I18n.isRtl ? 1 - progress : progress) - width / 2
            y: arc.height * (1 - (root.moonTrack?.altitude ?? 0)) / 2 - height / 2
            name: WeatherService.getMoonPhase(root.currentDate)
            size: Theme.iconSize
            color: toneColors.accentColor
            visible: root.moon && root.moonTrack !== null
        }
    }

    TextMetrics {
        id: labelMetrics
        text: "Untergang"
        font.family: titleText.font.family
        font.pixelSize: Theme.fontSizeSmall
        font.weight: Theme.fontWeight
    }

    TextMetrics {
        id: riseMetrics
        text: root.riseText
        font.family: titleText.font.family
        font.pixelSize: Theme.fontSizeMedium
        font.weight: Theme.fontWeightMedium
    }

    TextMetrics {
        id: setMetrics
        text: root.setText
        font: riseMetrics.font
    }

    Grid {
        id: times
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        anchors.margins: Theme.spacingM
        columnSpacing: Theme.spacingM
        rowSpacing: Theme.spacingXS
        columns: width >= 2 * Math.max(Theme.iconSize * 2.5, Theme.fontSizeSmall * 3) + columnSpacing ? 2 : 1

        // In sehr schmalen Karten beide Zeiten untereinander setzen und dem
        // Bogen auch bei grosser Schrift mindestens eine Symbolhöhe lassen.
        readonly property real cellWidth: columns === 1 ? width : (width - columnSpacing) / 2
        readonly property real lineRoom: Math.max(1, Math.floor((root.height - title.y - title.height
            - arc.anchors.topMargin - Theme.iconSize - arc.anchors.bottomMargin - anchors.bottomMargin - 3 * rowSpacing) / 4))
        // Jeweils beide Angaben gleich gross setzen, auch im Zwölfstundenformat.
        readonly property real labelSize: fittedSize(Theme.fontSizeSmall, labelMetrics.advanceWidth)
        readonly property real timeSize: fittedSize(Theme.fontSizeMedium, Math.max(riseMetrics.advanceWidth, setMetrics.advanceWidth))

        function fittedSize(size, measuredWidth) {
            return Math.max(1, Math.floor(size * Math.min(1, cellWidth / Math.max(1, measuredWidth))));
        }

        Repeater {
            model: 2
            Column {
                id: block
                required property int index
                readonly property bool rise: index === 0
                readonly property int alignment: rise || times.columns === 1 ? Text.AlignLeft : Text.AlignRight
                width: times.cellWidth
                spacing: times.rowSpacing

                StyledText {
                    width: parent.width
                    height: times.columns === 1 ? Math.min(implicitHeight, times.lineRoom) : implicitHeight
                    text: block.rise ? "Aufgang" : "Untergang"
                    Accessible.name: block.rise
                        ? (root.moon ? I18n.tr("Moonrise", "Weather moonrise time") : I18n.tr("Sunrise"))
                        : (root.moon ? I18n.tr("Moonset", "Weather moonset time") : I18n.tr("Sunset"))
                    color: toneColors.mutedColor
                    font.pixelSize: times.labelSize
                    fontSizeMode: Text.Fit
                    wrapMode: Text.NoWrap
                    horizontalAlignment: block.alignment
                }
                StyledText {
                    width: parent.width
                    height: times.columns === 1 ? Math.min(implicitHeight, times.lineRoom) : implicitHeight
                    text: block.rise ? root.riseText : root.setText
                    color: toneColors.contentColor
                    font.pixelSize: times.timeSize
                    font.weight: Theme.fontWeightMedium
                    fontSizeMode: Text.Fit
                    wrapMode: Text.NoWrap
                    horizontalAlignment: block.alignment
                }
            }
        }
    }
}
