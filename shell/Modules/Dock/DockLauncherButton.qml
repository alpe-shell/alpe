import QtQuick
import qs.Common
import qs.Services
import qs.Widgets

Item {
    id: root
    required property var options
    property color iconColor: Theme.widgetIconColor
    property color logoColor: Theme.surfaceText
    readonly property real logoExtent: Math.abs(hoverAnimOffset) + logo.size * logo.parent.scale / 2

    clip: false
    property var dockApps: null
    property bool isVertical: root.options.position === SettingsData.Position.Left || root.options.position === SettingsData.Position.Right
    property bool isHovered: mouseArea.containsMouse
    property bool showTooltip: mouseArea.containsMouse
    property real actualIconSize: 40

    readonly property string tooltipText: I18n.tr("Applications")

    function activate() {
        PopoutService.toggleLauncher();
    }

    MouseArea {
        id: mouseArea

        anchors.fill: parent
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        acceptedButtons: Qt.LeftButton | Qt.RightButton
        // Rechtsklick öffnete die Übersicht von niri; er bleibt angenommen und tut nichts.
        onClicked: mouse => {
            if (mouse.button === Qt.LeftButton)
                root.activate();
        }
    }

    readonly property real hoverAnimOffset: hoverBounce.offset

    DockHoverBounce {
        id: hoverBounce
        hovered: root.isHovered
        suppressed: mouseArea.pressed
        barHosted: root.dockApps?.barHosted ?? false
        position: root.options.position
        distance: root.actualIconSize
        // die angehobene Dohle bleibt ganz in der Dockfläche. Von der Mitte des Felds bis
        // zur Kante sind es das halbe Feld und der Dockabstand (DockBody: Strip um spacing eingerückt); davon geht die
        // halbe, beim Überfahren vergrösserte Dohle ab. Nachbarn verschiebt der Hub nicht (nur Translate).
        maxOffset: (root.isVertical ? root.width : root.height) / 2 + (root.options.spacing ?? 0) - root.logoHalfExtent
    }

    readonly property real logoHalfExtent: logo.size * (root.options?.enlargeOnHover ? (root.options?.enlargePercentage ?? 125) / 100 : 1) / 2

    Item {
        id: visualContent
        anchors.fill: parent

        transform: Translate {
            x: isVertical ? hoverAnimOffset : 0
            y: isVertical ? 0 : hoverAnimOffset
        }

        Item {
            anchors.centerIn: parent
            width: actualIconSize
            height: actualIconSize
            scale: root.options?.enlargeOnHover && root.isHovered ? (root.options?.enlargePercentage ?? 125) / 100 : 1

            LauncherLogo {
                id: logo
                anchors.centerIn: parent
                mode: root.options.launcherLogoMode
                size: fittedSize(root.actualIconSize + root.options.launcherLogoSizeOffset, root.width, root.height)
                logoColor: root.logoColor
                appsIconSize: actualIconSize - 4
                appsIconColor: root.iconColor
                colorOverride: root.options.launcherLogoColorOverride
                brightness: root.options.launcherLogoBrightness
                contrast: root.options.launcherLogoContrast
                customPath: root.options.launcherLogoCustomPath
            }
        }
    }
}
