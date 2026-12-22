pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Effects
import Quickshell.Widgets
import qs.Common
import qs.Services
import qs.Alpe.Widgets
import qs.Widgets

Item {
    id: root

    property string mode: "apps"
    property real size: Theme.iconSize
    property real appsIconSize: size
    property color appsIconColor: Theme.widgetIconColor
    property color logoColor: appsIconColor
    property string colorOverride: ""
    property real brightness: 0.5
    property real contrast: 1
    property string customPath: ""
    property bool fallbackToApps: false

    readonly property string resolvedColor: {
        switch (colorOverride) {
        case "primary":
            return Theme.primary;
        case "surface":
            return Theme.surfaceText;
        default:
            return colorOverride;
        }
    }
    readonly property bool colorize: resolvedColor !== ""
    readonly property string resolvedMode: {
        const fallback = fallbackToApps ? "apps" : "";
        switch (mode) {
        case "custom":
            return customPath !== "" ? "custom" : fallback;
        case "compositor":
            return CompositorService.isKnownCompositor ? "compositor" : fallback;
        case "os":
        case "alpe":
            return mode;
        case "apps":
            return "apps";
        default:
            return fallback;
        }
    }
    // Neutral glyph from the bundled symbol font instead of the compositor's mark, same on Arch and Fedora
    readonly property string compositorGlyph: {
        switch (CompositorService.compositor) {
        case "hyprland":
            return "team_dashboard";
        default:
            return "";
        }
    }

    width: size
    height: size

    // Den Fokusrahmen und das Klickfeld auch bei grossem Symbol respektieren.
    function fittedSize(requested: real, fieldWidth: real, fieldHeight: real): real {
        if (mode !== "alpe")
            return requested;
        const field = Math.min(fieldWidth, fieldHeight);
        const margin = Math.ceil(Theme.focusRingWidth + Theme.outlineWidth);
        const limit = Math.max(Theme.iconSizeSmall, field - 2 * margin);
        return Math.max(0, Math.min(field, limit, Math.max(Theme.iconSizeSmall, requested)));
    }

    AlpeIcon {
        visible: root.resolvedMode === "apps"
        anchors.centerIn: parent
        name: "apps"
        size: root.appsIconSize
        color: root.appsIconColor
    }

    SystemLogo {
        visible: root.resolvedMode === "os"
        anchors.centerIn: parent
        width: root.size
        height: root.size
        colorOverride: root.resolvedColor
        brightnessOverride: root.brightness
        contrastOverride: root.contrast
    }

    // Die Dohle folgt unmittelbar der Vordergrundfarbe ihrer Fläche.
    Loader {
        active: root.resolvedMode === "alpe"
        anchors.centerIn: parent
        width: root.size
        height: root.size
        sourceComponent: AlpeMaterialShape {
            shape: "alpeLogo"
            respectThemeShape: false
            color: root.colorize ? root.resolvedColor : root.logoColor
        }
    }

    AlpeIcon {
        visible: root.resolvedMode === "compositor" && root.compositorGlyph.length > 0
        anchors.centerIn: parent
        name: root.compositorGlyph
        size: root.size
        color: root.colorize ? root.resolvedColor : root.appsIconColor
    }

    IconImage {
        visible: root.resolvedMode === "custom"
        anchors.centerIn: parent
        width: root.size
        height: root.size
        smooth: true
        asynchronous: true
        source: root.customPath ? "file://" + root.customPath.replace("file://", "") : ""
        layer.enabled: root.colorize
        layer.effect: MultiEffect {
            saturation: 0
            colorization: 1
            colorizationColor: root.resolvedColor
            brightness: root.brightness
            contrast: root.contrast
        }
    }
}
