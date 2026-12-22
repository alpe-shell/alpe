pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Templates as T
import qs.Alpe.Common
import "../Common/WheelInput.js" as WheelInput

T.Control {
    id: root

    property alias model: destinations.model
    property int currentIndex: -1
    property int orientation: Qt.Horizontal
    property bool editable: false
    property bool evenlySpaced: true
    readonly property bool vertical: orientation === Qt.Vertical
    readonly property int count: destinations.count
    // Lange Namen zuerst einpassen. Der Rest teilt sich den Platz gleichmässig.
    // Nur scrollen, wenn schon die Mindestbreiten nicht mehr zusammenpassen.
    readonly property real slotWidth: {
        if (vertical || !evenlySpaced || count === 0)
            return 0;
        let room = width - (count - 1) * spacing;
        const sizes = items.children.map(item => item.implicitWidth).sort((a, b) => b - a);
        for (let i = 0; i < count; i++) {
            const share = room / (count - i);
            if (sizes[i] <= share)
                return share;
            room -= sizes[i];
        }
        return 0;
    }
    readonly property real destinationHeight: Math.max(Style.navigationHeight, ...items.children.map(item => item.implicitHeight))
    property Item nextFocusTarget: null
    property Item previousFocusTarget: null
    property bool tabHighlights: false
    property int highlightedIndex: -1

    signal activated(int index)
    signal editRequested(int index)

    spacing: 0
    focusPolicy: Qt.TabFocus
    implicitWidth: vertical ? Style.navigationRailWidth : count * Style.navigationItemMinWidth + Math.max(0, count - 1) * spacing
    implicitHeight: vertical ? count * destinationHeight + Math.max(0, count - 1) * spacing : destinationHeight
    LayoutMirroring.enabled: false

    function revealCurrent() {
        items.forceLayout();
        const item = destinations.itemAt(highlightedIndex >= 0 ? highlightedIndex : currentIndex);
        if (!item)
            return;
        if (vertical) {
            viewport.contentY = Math.max(0, Math.min(item.y, Math.max(viewport.contentY, item.y + item.height - viewport.height)));
            return;
        }
        const margin = Math.min(Style.spacingS, Math.max(0, (viewport.width - item.width) / 2));
        const start = item.x - margin;
        const end = item.x + item.width + margin - viewport.width;
        const offset = Math.min(start, Math.max(viewport.contentX, end));
        viewport.contentX = Math.max(0, Math.min(viewport.contentWidth - viewport.width, offset));
    }

    function isAction(index) {
        return destinations.itemAt(index)?.modelData?.action === true;
    }

    // Selection follows the arrow keys, so action destinations are click-only or arrowing past one would fire it.
    function activateSelectable(start, step) {
        for (let i = 1; i <= count; i++) {
            const index = ((start + step * i) % count + count) % count;
            if (!isAction(index)) {
                activated(index);
                return;
            }
        }
    }

    function moveSelection(step) {
        if (count === 0)
            return;
        activateSelectable(currentIndex < 0 ? (step > 0 ? -1 : 0) : currentIndex, step);
    }

    function moveHighlight(step) {
        if (count === 0)
            return;
        const from = highlightedIndex >= 0 ? highlightedIndex : currentIndex;
        highlightedIndex = from < 0 ? (step > 0 ? 0 : count - 1) : ((from + step) % count + count) % count;
    }

    onCurrentIndexChanged: {
        highlightedIndex = -1;
        revealTimer.restart();
    }
    onHighlightedIndexChanged: revealTimer.restart()
    onActiveFocusChanged: {
        if (!activeFocus)
            highlightedIndex = -1;
    }
    onWidthChanged: revealTimer.restart()
    onHeightChanged: revealTimer.restart()
    onOrientationChanged: {
        viewport.contentX = 0;
        viewport.contentY = 0;
        revealTimer.restart();
    }

    Timer {
        id: revealTimer
        interval: 0
        onTriggered: root.revealCurrent()
    }

    Keys.onPressed: event => {
        if (event.modifiers & (Qt.ControlModifier | Qt.AltModifier | Qt.MetaModifier))
            return;
        const highlighted = root.highlightedIndex;
        if (event.key !== Qt.Key_Tab && event.key !== Qt.Key_Backtab)
            root.highlightedIndex = -1;
        switch (event.key) {
        case Qt.Key_Tab:
        case Qt.Key_Backtab:
            if (!root.tabHighlights)
                return;
            root.moveHighlight(event.key === Qt.Key_Backtab || (event.modifiers & Qt.ShiftModifier) ? -1 : 1);
            break;
        case Qt.Key_Escape:
            if (highlighted < 0)
                return;
            break;
        case Qt.Key_F2:
            if (!root.editable || root.currentIndex < 0)
                return;
            root.editRequested(root.currentIndex);
            break;
        case Qt.Key_Left:
        case Qt.Key_Right:
            if (root.vertical)
                return;
            root.moveSelection((event.key === Qt.Key_Right) !== I18n.isRtl ? 1 : -1);
            break;
        case Qt.Key_Up:
        case Qt.Key_Down:
            if (!root.vertical)
                return;
            root.moveSelection(event.key === Qt.Key_Down ? 1 : -1);
            break;
        case Qt.Key_Home:
            root.activateSelectable(-1, 1);
            break;
        case Qt.Key_End:
            root.activateSelectable(root.count, -1);
            break;
        case Qt.Key_Return:
        case Qt.Key_Enter:
        case Qt.Key_Space:
            if (!event.isAutoRepeat && (highlighted >= 0 || root.currentIndex >= 0))
                root.activated(highlighted >= 0 ? highlighted : root.currentIndex);
            break;
        default:
            return;
        }
        event.accepted = true;
    }

    KeyNavigation.tab: tabHighlights ? null : nextFocusTarget
    KeyNavigation.backtab: tabHighlights ? null : previousFocusTarget

    AlpeEdgeFade {
        anchors.fill: parent
        z: 1
        target: viewport
        horizontal: true
        length: Style.spacingL
        visible: !root.vertical && viewport.contentWidth > viewport.width
    }

    AlpeFlickable {
        id: viewport
        anchors.fill: parent
        // Aufgeteilte Breiten können sich zu einem Rundungsrest über der verfügbaren Breite addieren.
        contentWidth: !root.vertical && items.implicitWidth - width > 0.001 ? items.implicitWidth : width
        contentHeight: root.vertical ? items.implicitHeight : height
        horizontal: !root.vertical
        wheelEnabled: root.vertical
        // Die Bildlaufleiste erhält nur den freien Streifen unter den Beschriftungen.
        horizontalScrollBar.topPadding: 0
        horizontalScrollBar.bottomPadding: 0
        horizontalScrollBar.implicitHeight: Math.min(Style.navigationVerticalPadding, Style.scrollbarThickness)
        clip: true

        function scrollByWheel(event, axis) {
            // Bei schrägen Gesten liefern beide Handler dasselbe Ereignis.
            const point = WheelInput.isTouchpad(event) ? event.pixelDelta : event.angleDelta;
            const dominantAxis = Math.abs(point.x) >= Math.abs(point.y) ? Qt.Horizontal : Qt.Vertical;
            if (axis === dominantAxis) {
                const delta = axis === Qt.Horizontal ? point.x : point.y;
                contentX = Math.max(0, Math.min(contentWidth - width, contentX - delta));
            }
            event.accepted = true;
        }

        WheelHandler {
            enabled: !root.vertical && viewport.contentWidth > viewport.width
            acceptedDevices: PointerDevice.Mouse | PointerDevice.TouchPad
            onWheel: event => viewport.scrollByWheel(event, orientation)
        }

        WheelHandler {
            enabled: !root.vertical && viewport.contentWidth > viewport.width
            acceptedDevices: PointerDevice.Mouse | PointerDevice.TouchPad
            orientation: Qt.Horizontal
            onWheel: event => viewport.scrollByWheel(event, orientation)
        }

        Grid {
            id: items
            columns: root.vertical ? 1 : Math.max(1, destinations.count)
            spacing: root.spacing
            layoutDirection: root.vertical || !I18n.isRtl ? Qt.LeftToRight : Qt.RightToLeft
            onLayoutDirectionChanged: revealTimer.restart()
            x: root.vertical ? 0 : Math.max(0, (viewport.width - implicitWidth) / 2)
            y: root.vertical ? Math.max(0, (viewport.height - implicitHeight) / 2) : 0
            onImplicitWidthChanged: revealTimer.restart()
            onImplicitHeightChanged: revealTimer.restart()

            Repeater {
                id: destinations
                onItemAdded: revealTimer.restart()
                onItemRemoved: revealTimer.restart()

                StyledButton {
                    id: destination

                    required property int index
                    required property var modelData
                    readonly property bool selected: root.currentIndex === index
                    implicitHeight: Math.max(Style.navigationHeight, Style.navigationVerticalPadding * 2 + Style.navigationIndicatorHeight + Style.spacingXS + label.implicitHeight)
                    implicitWidth: Math.max(Style.navigationItemMinWidth, Math.ceil(labelSize.advanceWidth) + Style.spacingS * 2)
                    width: root.vertical ? root.width : Math.max(Style.navigationItemMinWidth, root.slotWidth, Math.min(root.width, implicitWidth))
                    height: root.vertical && root.evenlySpaced ? Math.max(root.destinationHeight, (root.height - root.spacing * (root.count - 1)) / Math.max(1, root.count)) : root.destinationHeight
                    focusPolicy: Qt.NoFocus
                    Accessible.role: modelData?.action === true ? Accessible.Button : Accessible.PageTab
                    Accessible.name: modelData?.text ?? ""
                    Accessible.selected: selected
                    onClicked: root.activated(index)

                    Rectangle {
                        id: selectionMark
                        anchors.horizontalCenter: parent.horizontalCenter
                        y: (parent.height - destination.implicitHeight) / 2 + Style.navigationVerticalPadding
                        width: Style.navigationIndicatorWidth
                        height: Style.navigationIndicatorHeight
                        radius: Style.fullRadius(width, height)
                        color: destination.selected ? Style.selectedContainer : "transparent"

                        Behavior on color {
                            enabled: !Style.reduceMotion && Style.currentAnimationSpeed !== Style.AnimationSpeed.None
                            AlpeColorAnim {
                                duration: Style.expressiveDurations.expressiveEffects
                                easing.bezierCurve: Style.expressiveCurves.expressiveEffects
                            }
                        }

                        StateLayer {
                            control: destination
                            disabled: editButton.visible
                            hovered: destination.hovered || root.highlightedIndex === destination.index
                            stateColor: Style.onSelectedContainer
                        }
                    }

                    AlpeIcon {
                        id: tabIcon
                        x: (parent.width - width) / 2
                        y: selectionMark.y + (selectionMark.height - height) / 2
                        name: destination.modelData?.icon ?? ""
                        size: Style.iconSize
                        filled: destination.selected
                        color: destination.selected ? Style.onSelectedContainer : Style.onSurfaceVariant
                        visible: !editButton.revealed
                    }

                    // Auch die ausgewählte Seite muss ohne Breitenwechsel in die waagrechte Leiste passen.
                    StyledTextMetrics {
                        id: labelSize
                        text: label.text
                        font.pixelSize: Style.fontSizeSmall
                        font.weight: Style.fontWeightBold
                        renderType: label.renderType
                    }

                    StyledText {
                        id: label
                        x: Style.spacingXS
                        y: selectionMark.y + selectionMark.height + Style.spacingXS
                        width: parent.width - Style.spacingXS * 2
                        text: destination.modelData?.text ?? ""
                        // Nur Namen verkleinern, die selbst allein nicht in die Leiste passen.
                        // In der kleineren Schriftstufe umbrechen, damit der ganze Name lesbar bleibt.
                        font.pixelSize: !root.vertical && labelSize.advanceWidth > width
                                        ? Math.max(Style.fontSizeXSmall, Math.floor(Style.fontSizeSmall * width / labelSize.advanceWidth))
                                        : Style.fontSizeSmall
                        // The open destination reads as the heading: bold, in the text colour.
                        font.weight: destination.selected ? Style.fontWeightBold : Style.fontWeightMedium
                        horizontalAlignment: Text.AlignHCenter
                        wrapMode: Text.Wrap
                        color: destination.selected ? Style.surfaceText : Style.onSurfaceVariant
                    }

                    StyledButton {
                        id: editButton
                        readonly property bool revealed: root.editable && destination.selected && hovered
                        anchors.centerIn: tabIcon
                        width: selectionMark.width
                        height: Style.navigationIndicatorHeight
                        radius: Style.fullRadius(width, height)
                        visible: root.editable && destination.selected
                        focusPolicy: Qt.NoFocus
                        Accessible.name: I18n.tr("Edit")
                        onClicked: root.editRequested(destination.index)

                        AlpeIcon {
                            anchors.centerIn: parent
                            name: "edit"
                            size: Style.iconSize
                            color: Style.onSelectedContainer
                            visible: editButton.revealed
                        }

                        StateLayer {
                            control: editButton
                            stateColor: Style.onSelectedContainer
                        }
                    }
                }
            }
        }
    }
}
