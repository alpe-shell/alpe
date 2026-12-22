import QtQuick
import qs.Common
import qs.Services
import qs.Alpe.Widgets
import qs.Widgets
import qs.Alpe.Dash

Card {
    id: root

    property bool live: Window.window?.visible ?? false
    property bool batteryRefHeld: false

    readonly property bool wide: width >= DashMetrics.gridRowUnit * 2
    readonly property bool tall: height >= DashMetrics.gridRowUnit * 2
    readonly property bool measured: BatteryService.hasBatteryReading && Number.isFinite(BatteryService.displayBatteryLevel)
    readonly property string levelText: measured ? Math.round(BatteryService.displayBatteryLevel) + "%" : "–"
    readonly property string meterStyle: options.style ?? "solid"
    readonly property bool levelColors: options.color !== "theme"
    readonly property string healthText: options.health === true && BatteryService.batteryHealth.endsWith("%") ? I18n.tr("Health %1", "battery health, %1 is a percentage").arg(BatteryService.batteryHealth) : ""

    entryId: "battery"
    tone: options.tone ?? ""
    pad: width < DashMetrics.gridRowUnit ? Theme.spacingXS : tall ? Theme.spacingM : Theme.spacingS
    Accessible.role: Accessible.StaticText
    Accessible.name: I18n.tr("Battery") + " " + (measured ? levelText : I18n.tr("Not available"))
    Accessible.description: [BatteryService.batteryStatus, healthText].filter(Boolean).join(", ")

    function syncBatteryRef(wanted) {
        if (wanted === batteryRefHeld)
            return;
        batteryRefHeld = wanted;
        if (wanted) {
            BatteryService.addRef();
            return;
        }
        BatteryService.removeRef();
    }

    onLiveChanged: syncBatteryRef(live)
    Component.onCompleted: syncBatteryRef(live)
    Component.onDestruction: syncBatteryRef(false)

    TextMetrics {
        id: levelMetrics
        font: level.font
        text: root.levelText
    }

    TextMetrics {
        id: statusMetrics
        font: status.font
        text: BatteryService.batteryStatus
    }

    TextMetrics {
        id: healthMetrics
        font: health.font
        text: root.healthText
    }

    FontMetrics {
        id: shortest
        font.family: status.font.family
        font.pixelSize: status.minimumPixelSize
        font.weight: status.font.weight
    }

    Item {
        id: body
        // Bei grosser Schrift gibt der Akku die ganze Breite für die Zeilen frei.
        readonly property real textWidth: Math.max(statusMetrics.advanceWidth, healthMetrics.advanceWidth, levelMetrics.advanceWidth)
        readonly property bool row: root.wide && (!root.tall || width >= symbol.width + Theme.spacingM + textWidth)
        readonly property real gap: row ? Theme.spacingM : Theme.spacingXS
        anchors.centerIn: parent
        width: parent.width
        height: row ? Math.max(symbol.height, details.height) : symbol.height + gap + details.height

        Item {
            id: symbol
            anchors.left: parent.left
            anchors.leftMargin: body.row ? 0 : (parent.width - width) / 2
            y: body.row ? (parent.height - height) / 2 : 0
            width: root.measured ? battery.width : Math.min(body.width, Math.ceil(missing.implicitWidth))
            height: root.measured ? battery.height : missing.implicitHeight

            BatteryMeter {
                id: battery
                visible: root.measured
                thickness: root.wide ? (root.tall ? DashMetrics.batteryMeterThicknessHero : DashMetrics.batteryMeterThickness) : DashMetrics.batteryMeterThicknessCompact
                meterStyle: root.meterStyle
                levelColors: root.levelColors
                showNumber: false
            }

            StyledText {
                id: missing
                visible: !root.measured
                width: parent.width
                text: I18n.tr("Battery")
                font.pixelSize: Theme.fontSizeMedium
                color: root.contentColor
                wrapMode: Text.NoWrap
                fontSizeMode: Text.HorizontalFit
                minimumPixelSize: 10
                Accessible.ignored: true
            }
        }

        Column {
            id: details
            readonly property real availableHeight: root.height - 2 * root.pad - (body.row ? 0 : symbol.height + body.gap)
            anchors.left: parent.left
            anchors.leftMargin: body.row ? symbol.width + body.gap : 0
            y: body.row ? (parent.height - height) / 2 : symbol.height + body.gap
            width: Math.max(0, parent.width - anchors.leftMargin)
            spacing: Theme.spacingXXS

            StyledText {
                id: level
                width: parent.width
                height: Math.max(0, Math.min(Math.ceil(levelMetrics.height), details.availableHeight - (status.visible ? status.height + details.spacing : 0) - (health.visible ? health.height + details.spacing : 0)))
                text: root.levelText
                font.pixelSize: root.wide ? (root.tall ? Theme.fontSizeDisplay : Theme.fontSizeXXLarge) : Theme.fontSizeXLarge
                font.weight: Theme.fontWeightMedium
                color: root.contentColor
                horizontalAlignment: body.row ? Text.AlignLeft : Text.AlignHCenter
                wrapMode: Text.NoWrap
                fontSizeMode: Text.Fit
                minimumPixelSize: 10
                Accessible.ignored: true
            }

            StyledText {
                id: status
                width: parent.width
                visible: (root.wide || root.tall) && text !== ""
                height: {
                    const line = Math.ceil(statusMetrics.height);
                    if (!root.tall || root.wide || statusMetrics.advanceWidth <= width)
                        return line;
                    const room = details.availableHeight - Math.ceil(levelMetrics.height) - details.spacing;
                    return Math.min(room, line * (wrapMode === Text.Wrap ? 4 : 2));
                }
                text: BatteryService.batteryStatus
                font.pixelSize: Theme.fontSizeSmall
                font.weight: root.wide ? Theme.fontWeightMedium : Theme.fontWeight
                color: root.mutedColor
                horizontalAlignment: body.row ? Text.AlignLeft : Text.AlignHCenter
                wrapMode: text.split(" ").some(word => shortest.advanceWidth(word) > width) ? Text.Wrap : Text.WordWrap
                fontSizeMode: Text.Fit
                minimumPixelSize: 10
                Accessible.ignored: true
            }

            StyledText {
                id: health
                width: parent.width
                height: Math.ceil(statusMetrics.height)
                text: root.healthText
                font.pixelSize: Theme.fontSizeSmall
                color: root.mutedColor
                horizontalAlignment: body.row ? Text.AlignLeft : Text.AlignHCenter
                wrapMode: Text.NoWrap
                fontSizeMode: Text.Fit
                minimumPixelSize: 10
                visible: root.wide && root.tall && text !== ""
                Accessible.ignored: true
            }
        }
    }
}
