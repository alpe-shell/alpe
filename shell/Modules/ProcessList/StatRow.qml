import QtQuick
import qs.Common
import qs.Alpe.Widgets

Item {
    id: root

    property string label: ""
    property string value: ""
    property string tooltip: ""
    property bool loading: false

    property bool allowWrap: false
    readonly property bool stacked: allowWrap && (width < Theme.fontSizeMedium * 19 || labelText.implicitWidth > width / 2 || (!loading && labelText.implicitWidth + Theme.spacingM + valueText.implicitWidth > width))

    height: stacked ? Math.max(Theme.iconButtonSize, labelText.implicitHeight + (loading ? Theme.iconSizeSmall : valueText.implicitHeight) + Theme.spacingM) : Theme.iconButtonSize

    StyledText {
        id: labelText
        anchors.left: parent.left
        y: root.stacked ? Theme.spacingXS : Math.round((parent.height - height) / 2)
        width: root.stacked ? root.width : Math.min(implicitWidth, root.width / 2)
        text: root.label
        font.pixelSize: Theme.fontSizeMedium
        color: Theme.surfaceVariantText
        wrapMode: root.stacked ? Text.Wrap : Text.NoWrap
        elide: root.stacked ? Text.ElideNone : Text.ElideRight
    }

    Loader {
        anchors.right: parent.right
        y: root.stacked ? labelText.y + labelText.height : Math.round((parent.height - height) / 2)
        active: root.loading
        sourceComponent: AlpeSpinner {
            size: Theme.iconSizeSmall
        }
    }

    NumericText {
        id: valueText
        visible: !root.loading
        anchors.left: root.stacked ? parent.left : labelText.right
        anchors.leftMargin: root.stacked ? 0 : Theme.spacingM
        anchors.right: parent.right
        y: root.stacked ? labelText.y + labelText.height : Math.round((parent.height - height) / 2)
        wrapMode: root.stacked ? Text.Wrap : Text.NoWrap
        text: root.value || "—"
        font.pixelSize: Theme.fontSizeMedium
        color: Theme.surfaceText
        horizontalAlignment: root.stacked ? Text.AlignLeft : Text.AlignRight
        elide: root.stacked ? Text.ElideNone : Text.ElideRight
    }

    MouseArea {
        id: rowHover
        anchors.fill: parent
        enabled: root.tooltip !== ""
        hoverEnabled: true
        acceptedButtons: Qt.NoButton
        onContainsMouseChanged: {
            if (containsMouse) {
                tip.text = root.tooltip;
                tip.schedule();
            } else {
                tip.dismiss();
            }
        }
    }

    // The tooltip is built on first hover; rows are rebuilt often and most are never hovered.
    AlpeTooltipHost {
        id: tip
        target: root
        hoverArea: rowHover
        multiline: true
    }
}
