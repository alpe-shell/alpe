pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Effects
import Quickshell.Widgets
import qs.Alpe.Common

Item {
    id: root

    required property string source
    property int size: 24
    property string cornerIcon: ""
    property int cornerIconSize: Math.max(10, size * 0.4)
    property color cornerIconColor: Style.surfaceText
    property color cornerIconBackground: Style.surface
    property color colorOverride: "transparent"
    property real brightnessOverride: 0.0
    property real contrastOverride: 0.0
    property real saturationOverride: 0.0
    property bool asynchronous: true

    readonly property int rasterSize: Style.iconRasterSize(size) * 2
    readonly property bool hasCornerIcon: cornerIcon !== ""
    // Die fünf internen Aktionen brauchen Platz neben dem Schwanz der Dohle.
    // Unter 16 px für die Dohle, H/4 Schutzraum und 10 px für die Aktion bleibt nur das Funktionssymbol.
    readonly property bool brandedAction: hasCornerIcon && source === Qt.resolvedUrl("../../assets/alpe-dohle.svg").toString()
    readonly property int actionSize: !brandedAction ? 0 : size < 16 * 1.25 + 10 ? size : Math.min(cornerIconSize, size - 16 * 1.25)
    readonly property int actionInset: brandedAction ? size - Math.floor((size - actionSize) / 1.25) : 0
    readonly property bool hasColorOverride: colorOverride.a > 0
    readonly property bool hasColorEffect: hasColorOverride || brightnessOverride !== 0.0 || contrastOverride !== 0.0 || saturationOverride !== 0.0
    readonly property string resolvedSource: {
        if (!source || (brandedAction && actionSize === size))
            return "";
        if (brandedAction && !hasColorOverride && Style.isLightMode)
            return Qt.resolvedUrl("../../assets/alpe-dohle-dunkel.svg").toString();
        if (source.startsWith("file://"))
            return source;
        if (source.startsWith("/"))
            return "file://" + source;
        if (source.startsWith("qrc:"))
            return source;
        return source;
    }

    implicitWidth: size
    implicitHeight: size

    IconImage {
        id: iconImage
        anchors.fill: parent
        anchors.rightMargin: root.actionInset
        anchors.bottomMargin: root.actionInset
        source: root.resolvedSource
        smooth: true
        mipmap: true
        asynchronous: root.asynchronous
        implicitSize: root.size * 2
        backer.sourceSize.width: root.rasterSize
        backer.sourceSize.height: root.rasterSize
        backer.cache: true
        layer.enabled: root.hasColorEffect
        layer.smooth: true
        layer.mipmap: true
        layer.effect: MultiEffect {
            saturation: root.saturationOverride
            colorization: root.hasColorOverride ? 1 : 0
            colorizationColor: root.colorOverride
            brightness: root.brightnessOverride
            contrast: root.contrastOverride
        }
    }

    Loader {
        active: root.hasCornerIcon
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        anchors.rightMargin: root.brandedAction ? 0 : -2
        anchors.bottomMargin: root.brandedAction ? 0 : -2
        sourceComponent: root.brandedAction ? actionGlyph : cornerBadge
    }

    Component {
        id: cornerBadge
        Rectangle {
            width: root.cornerIconSize + 4
            height: root.cornerIconSize + 4
            radius: width / 2
            color: root.cornerIconBackground
            border.width: 1
            border.color: Style.surfaceLight

            AlpeIcon {
                anchors.centerIn: parent
                name: root.cornerIcon
                size: root.cornerIconSize
                color: root.cornerIconColor
            }
        }
    }

    Component {
        id: actionGlyph
        AlpeIcon {
            name: root.cornerIcon
            size: root.actionSize
            color: root.hasColorOverride ? root.colorOverride : root.cornerIconColor
        }
    }
}
