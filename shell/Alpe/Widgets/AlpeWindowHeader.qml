import QtQuick
import qs.Alpe.Common

Item {
    id: root

    required property var controls
    property string title: ""
    property real titleFontSize: Style.fontSizeLarge
    property int titleWeight: Style.fontWeightMedium
    property int titleAlignment: Text.AlignHCenter
    property bool wrapTitle: false
    property real horizontalPadding: -1
    property real verticalPadding: Style.windowInset
    property bool showDivider: false // !TODO: plugin compat, the header no longer draws a divider
    property string subtitle: ""
    property string iconName: "" // !TODO: plugin compat, the header no longer draws an icon
    property bool closeEnabled: true
    property string closeTooltipText: ""
    property int buttonFocusPolicy: Qt.StrongFocus
    default property alias actions: extraActions.data

    readonly property bool compositorDecorated: controls !== null && !Host.ownWindowDecorations
    readonly property bool hasActions: extraActions.implicitWidth > 0
    readonly property bool collapsed: compositorDecorated && !hasActions
    readonly property bool centered: titleAlignment === Text.AlignHCenter
    readonly property real edgeInset: horizontalPadding >= 0 ? horizontalPadding : Style.windowInset
    readonly property real titleGap: horizontalPadding >= 0 ? horizontalPadding : Style.spacingM
    // Der Rand für die Grössenänderung liegt über der Kopfzeile. Auch die äussersten
    // Punkte der Trefferflächen müssen innerhalb dieses Rands bleiben.
    readonly property real resizeEdge: !compositorDecorated && controls?.canMaximize ? (controls.edgeSize ?? 0) : 0
    readonly property real buttonsInset: resizeEdge > 0 ? Math.max(resizeEdge, edgeInset - windowButtonOverhang) : edgeInset - windowButtonOverhang
    readonly property real buttonsReserve: buttons.width + buttonsInset + titleGap

    signal closeRequested

    // Die Fenstertasten ragen mit ihrer Trefferfläche in den Innenabstand; die Kopfzeile bleibt so hoch wie zuvor.
    implicitHeight: collapsed ? verticalPadding : Math.max(buttons.implicitHeight - windowButtonOverhang * 2, extraActions.implicitHeight, titleColumn.implicitHeight) + verticalPadding * 2
    height: implicitHeight
    LayoutMirroring.enabled: I18n.isRtl
    LayoutMirroring.childrenInherit: true

    // Referenz 0.19 S. 19: drei feste Fenstertasten auf dezenten Kreisen von 24 px. Die Taste selbst ist das
    // Touch-Ziel von 44 × 44 px (S. 22); Hover, Druck und Tastaturfokus zeigen sich am Kreis.
    readonly property real windowButtonSize: 44
    readonly property real windowButtonOverhang: (windowButtonSize - Style.buttonHeightXS) / 2

    component WindowButton: StyledButton {
        id: windowButton
        property string iconName: ""
        property var tooltipText: null
        readonly property real disc: 24
        // gleich root.windowButtonSize (in der Komponente ohne Zugriff auf die Kopfzeile)
        readonly property real hitSize: 44

        implicitWidth: hitSize
        implicitHeight: hitSize
        color: "transparent"

        Rectangle {
            id: disc
            anchors.centerIn: parent
            width: windowButton.disc
            height: width
            radius: width / 2
            color: {
                if (!windowButton.enabled)
                    return Style.onSurface_10;
                if (windowButton.down)
                    return Style.withAlpha(Style.onSurface, 0.24);
                return Style.withAlpha(Style.onSurface, windowButton.hovered || windowButton.visualFocus ? 0.18 : 0.12);
            }

            FocusRing {
                visible: windowButton.visualFocus
            }
        }

        AlpeIcon {
            anchors.centerIn: parent
            name: windowButton.iconName
            size: Math.round(windowButton.disc * 0.6)
            color: windowButton.enabled ? Style.onSurfaceVariant : Style.onSurface_38
        }

        StateLayer {
            control: windowButton
            disabled: !windowButton.enabled
            stateColor: "transparent"
            enableRipple: false
            tooltipText: windowButton.tooltipText
        }
    }

    MouseArea {
        anchors.left: parent.left
        anchors.right: buttons.left
        anchors.top: parent.top
        anchors.bottom: parent.bottom
        anchors.rightMargin: Style.spacingM
        enabled: root.controls !== null && !root.compositorDecorated
        onPressed: root.controls.tryStartMove()
        onDoubleClicked: root.controls.tryToggleMaximize()
    }

    Column {
        id: titleColumn
        width: root.centered ? Math.max(0, root.width - 2 * Math.max(root.edgeInset, root.buttonsReserve)) : Math.max(0, root.width - root.edgeInset - root.buttonsReserve)
        x: root.centered ? (root.width - width) / 2 : (LayoutMirroring.enabled ? root.buttonsReserve : root.edgeInset)
        anchors.verticalCenter: parent.verticalCenter
        anchors.verticalCenterOffset: buttons.anchors.verticalCenterOffset
        spacing: Style.spacingXS
        visible: !root.compositorDecorated

        StyledText {
            width: parent.width
            text: root.title
            font.pixelSize: root.titleFontSize
            font.weight: root.titleWeight
            color: Style.surfaceText
            horizontalAlignment: root.titleAlignment
            elide: root.wrapTitle ? Text.ElideNone : Text.ElideRight
            wrapMode: root.wrapTitle ? Text.Wrap : Text.NoWrap
        }

        StyledText {
            width: parent.width
            text: root.subtitle
            font.pixelSize: Style.fontSizeSmall
            color: Style.surfaceTextMedium
            horizontalAlignment: root.titleAlignment
            elide: Text.ElideRight
            wrapMode: Text.NoWrap
            visible: text !== ""
        }
    }

    Row {
        id: buttons
        anchors.right: parent.right
        anchors.rightMargin: root.buttonsInset
        anchors.verticalCenter: parent.verticalCenter
        anchors.verticalCenterOffset: root.resizeEdge > 0 ? Math.max(0, root.resizeEdge - Math.floor((root.height - root.windowButtonSize) / 2)) : 0
        spacing: 0

        Row {
            id: extraActions
            anchors.verticalCenter: parent.verticalCenter
            spacing: Style.windowInset
            // Abstand zu den Fenstertasten wie zuvor (Fuge minus Überstand der Trefferfläche).
            rightPadding: visibleChildren.length > 0 ? Math.max(0, Style.windowInset - root.windowButtonOverhang) : 0
        }

        WindowButton {
            objectName: "minimizeWindow"
            focusPolicy: root.buttonFocusPolicy
            visible: !root.compositorDecorated && (root.controls?.canMinimize ?? false)
            iconName: "minimize"
            Accessible.name: I18n.tr("Minimize")
            onClicked: root.controls.tryMinimize()
        }

        WindowButton {
            objectName: "maximizeWindow"
            focusPolicy: root.buttonFocusPolicy
            visible: !root.compositorDecorated && (root.controls?.canMaximize ?? false)
            iconName: root.controls?.targetWindow?.maximized ? "collapse_content" : "expand_content"
            Accessible.name: root.controls?.targetWindow?.maximized ? I18n.tr("Restore") : I18n.tr("Maximize")
            onClicked: root.controls.tryToggleMaximize()
        }

        WindowButton {
            objectName: "closeWindow"
            focusPolicy: root.buttonFocusPolicy
            visible: !root.compositorDecorated
            enabled: root.closeEnabled
            iconName: "close"
            tooltipText: root.closeTooltipText || null
            Accessible.name: root.closeTooltipText || I18n.tr("Close")
            onClicked: root.closeRequested()
        }
    }
}
