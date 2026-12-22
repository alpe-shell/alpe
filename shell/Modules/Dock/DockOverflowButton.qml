import QtQuick
import qs.Common
import qs.Alpe.Widgets

Item {
    id: root
    required property var options

    property color iconColor: Theme.surfaceText
    property real actualIconSize: 40
    property int overflowCount: 0
    property bool overflowExpanded: false
    property bool isVertical: false
    readonly property bool showTooltip: mouseArea.containsMouse
    readonly property string countText: "+" + overflowCount
    readonly property string tooltipText: (overflowExpanded ? "" : countText + " · ") + I18n.tr("Applications") + " · " + (overflowExpanded ? I18n.tr("Collapse") : I18n.tr("Expand"))

    function activate() {
        clicked();
    }
    signal clicked

    Rectangle {
        id: buttonBackground
        anchors.centerIn: parent
        width: Math.max(0, Math.min(root.width, root.height, root.actualIconSize))
        height: width
        radius: Theme.cornerRadius
        // Tönung in der Symboltinte: auch auf dem dunklen Dock im Hellmodus sichtbar.
        color: Theme.withAlpha(root.iconColor, mouseArea.containsMouse ? 0.2 : 0.1)

        Behavior on color {
            ColorAnimation {
                duration: Theme.shortDuration
            }
        }

        AlpeIcon {
            id: arrowIcon
            anchors.centerIn: parent
            visible: !badge.visible
            size: Math.max(1, buttonBackground.width * 0.6)
            name: "expand_more"
            color: root.iconColor
            rotation: root.isVertical ? (root.overflowExpanded ? 180 : 0) : (root.overflowExpanded ? 90 : -90)

            Behavior on rotation {
                NumberAnimation {
                    duration: Theme.shortDuration
                    easing.type: Easing.OutCubic
                }
            }
        }
    }

    // Zahl und Pfeil teilen sich die Taste. Der vollständige Wert steht auch bei
    // sehr kleinen Symbolen im Hinweis und im Namen für die Sprachausgabe.
    TextMetrics {
        id: klein
        font.family: badgeText.font.family
        font.weight: badgeText.font.weight
        font.pixelSize: badgeText.minimumPixelSize
        text: root.countText
    }

    Rectangle {
        id: badge
        readonly property real platz: Math.max(0, Math.floor(buttonBackground.width) - 6)
        visible: root.overflowCount > 0 && !root.overflowExpanded && root.options.showOverflowBadge && platz >= klein.height + 2
        anchors.centerIn: parent
        width: Math.min(platz, Math.max(height, Math.ceil(badgeText.implicitWidth) + 2))
        height: Math.min(platz, Math.max(18, Math.ceil(badgeText.implicitHeight) + 2))
        radius: height / 2
        color: Theme.primary
        z: 10

        StyledText {
            id: badgeText
            anchors.centerIn: parent
            width: Math.max(0, parent.width - 2)
            height: Math.max(0, parent.height - 2)
            text: klein.advanceWidth <= badge.platz - 2 ? root.countText : "+"
            font.pixelSize: Theme.fontSizeSmall
            minimumPixelSize: 10
            fontSizeMode: Text.Fit
            horizontalAlignment: Text.AlignHCenter
            verticalAlignment: Text.AlignVCenter
            font.weight: Theme.fontWeightMedium
            wrapMode: Text.NoWrap
            elide: Text.ElideNone
            color: Theme.onPrimary
            Accessible.ignored: true
        }
    }

    MouseArea {
        id: mouseArea
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: root.clicked()
    }
}
