import QtQuick
import qs.Common
import qs.Widgets
import qs.Alpe.Widgets

Item {
    id: root

    property string text: ""
    property bool collapsed: true

    signal toggled

    width: parent?.width ?? 0
    height: Math.max(caption.height, collapseButton.height) + Theme.spacingXS * 2

    // Inside the bar's own bounds: a scrolling page clips anything that sticks out.
    Rectangle {
        anchors.fill: parent
        radius: Theme.cornerRadiusS
        color: "transparent"

        StateLayer {
            onClicked: root.toggled()
        }
    }

    StyledText {
        id: caption
        anchors.right: collapseButton.left
        anchors.rightMargin: Theme.spacingS
        wrapMode: Text.Wrap
        elide: Text.ElideNone
        anchors.left: parent.left
        anchors.leftMargin: Theme.spacingS
        anchors.verticalCenter: parent.verticalCenter
        text: root.text
        font.pixelSize: Theme.fontSizeMedium
        font.weight: Theme.fontWeightMedium
        color: Theme.surfaceText
    }

    AlpeActionButton {
        id: collapseButton
        anchors.right: parent.right
        anchors.rightMargin: Theme.spacingXS
        anchors.verticalCenter: parent.verticalCenter
        buttonSize: Math.max(44, Theme.buttonHeightXS)
        iconName: root.collapsed ? "expand_more" : "expand_less"
        Accessible.name: root.text + ", " + tooltipText
        tooltipSide: "top"
        tooltipText: root.collapsed ? I18n.tr("Expand") : I18n.tr("Collapse")
        onClicked: root.toggled()
    }
}
