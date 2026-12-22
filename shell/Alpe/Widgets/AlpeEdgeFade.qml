import QtQuick
import QtQuick.Window
import qs.Alpe.Common
import "../Common/Surface.js" as Surface

// Die Kanten übernehmen die Farbe der nächsten Fläche. Der Verlauf folgt der Rollrichtung.
Item {
    id: root

    required property Flickable target
    property real length: Style.spacingXL
    property bool horizontal: false

    readonly property var surfaceHost: resolveSurfaceHost()
    readonly property color color: {
        const host = surfaceHost;
        if (!host)
            return Surface.isFloatingWindow(target) ? Style.floatingWindowSurface : Style.hostSurface;
        if (host.surfaceColor !== undefined)
            return host.surfaceColor;
        if (host.backgroundColor !== undefined)
            return host.backgroundColor;
        return host.color;
    }
    readonly property color clear: Style.withAlpha(color, 0)
    readonly property real before: horizontal ? target.contentX - target.originX : target.contentY - target.originY
    readonly property real after: (horizontal ? target.contentWidth - target.width : target.contentHeight - target.height) - before

    function resolveSurfaceHost() {
        for (let current = target.parent; current; current = current.parent) {
            if (current.surfaceColor !== undefined || current.backgroundColor !== undefined)
                return current;
            if (current instanceof Rectangle && current.color.a >= 0.5)
                return current;
        }
        const window = root.Window.window;
        if (window && (window.surfaceColor !== undefined || window.backgroundColor !== undefined))
            return window;
        return null;
    }

    Rectangle {
        anchors.top: parent.top
        anchors.left: parent.left
        width: root.horizontal ? root.length : parent.width
        height: root.horizontal ? parent.height : root.length
        opacity: Math.min(1, Math.max(0, root.before / root.length))
        visible: opacity > 0
        gradient: Gradient {
            orientation: root.horizontal ? Gradient.Horizontal : Gradient.Vertical
            GradientStop {
                position: 0
                color: root.color
            }
            GradientStop {
                position: 1
                color: root.clear
            }
        }
    }

    Rectangle {
        anchors.bottom: parent.bottom
        anchors.right: parent.right
        width: root.horizontal ? root.length : parent.width
        height: root.horizontal ? parent.height : root.length
        opacity: Math.min(1, Math.max(0, root.after / root.length))
        visible: opacity > 0
        gradient: Gradient {
            orientation: root.horizontal ? Gradient.Horizontal : Gradient.Vertical
            GradientStop {
                position: 0
                color: root.clear
            }
            GradientStop {
                position: 1
                color: root.color
            }
        }
    }
}
