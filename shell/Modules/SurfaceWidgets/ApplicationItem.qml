pragma ComponentBehavior: Bound

import QtQuick
import qs.Common
import qs.Modules.Dock
import qs.Modules.Bar

Item {
    id: delegateItem
    required property var strip
    property real slotScale: 1
    readonly property var inkLayers: BarMetrics.applicationLayers(strip)
    readonly property color itemInk: BarMetrics.surfaceInk(inkLayers, Theme.surfaceText)
    readonly property color focusInk: BarMetrics.surfaceInk(inkLayers, Theme.focusRingColor, 3, true)

    function activate() {
        if (visible && enabled && !isDragging && itemData.type !== "separator")
            dockButton?.activate();
    }
    readonly property var hoveredButton: dockButton?.showTooltip ? dockButton : null
    readonly property bool interactionActive: isDragging
    required property var modelData
    required property int index

    // Im gemischten Dock übernimmt das umgebende Feld Fokus und Bedienung.
    activeFocusOnTab: strip.renderItems && !collapsed && itemData.type !== "separator"
    Accessible.ignored: !activeFocusOnTab
    Accessible.name: dockButton?.tooltipText ?? I18n.tr("Applications")
    Accessible.role: Accessible.Button
    Accessible.onPressAction: if (activeFocusOnTab)
        activate()
    onActiveFocusChanged: if (activeFocus)
        strip.surfaceContext.ensureVisible(delegateItem)
    Keys.onPressed: event => {
        if (!strip.renderItems)
            return;
        if (event.key === Qt.Key_Space || event.key === Qt.Key_Return || event.key === Qt.Key_Enter) {
            if (!event.isAutoRepeat)
                activate();
            event.accepted = true;
            return;
        }
        const previous = strip.isVertical ? Qt.Key_Up : (I18n.isRtl ? Qt.Key_Right : Qt.Key_Left);
        const next = strip.isVertical ? Qt.Key_Down : (I18n.isRtl ? Qt.Key_Left : Qt.Key_Right);
        const direction = event.key === previous ? -1 : event.key === next ? 1 : 0;
        if (!direction)
            return;
        for (let i = index + direction; i >= 0 && i < strip.renderedCount; i += direction) {
            const target = strip.itemAt(i);
            if (!target?.activeFocusOnTab)
                continue;
            target.forceActiveFocus();
            event.accepted = true;
            return;
        }
    }
    Rectangle {
        anchors.fill: parent
        // Ohne Ring markiert die Fokusfläche die bedienbare Anwendung.
        color: Theme.focusRingWidth > 0 ? "transparent" : Theme.withAlpha(delegateItem.focusInk, Theme.stateLayerFocus)
        radius: Theme.cornerRadiusS
        border.width: Theme.focusRingWidth
        border.color: delegateItem.focusInk
        visible: delegateItem.activeFocus && delegateItem.activeFocusOnTab
        z: Theme.focusRingWidth > 0 ? 1 : -1
    }
    property var dockButton: {
        switch (itemData.type) {
        case "launcher":
            return launcherButton;
        case "trash":
            return trashButton;
        case "overflow-toggle":
            return overflowButton;
        default:
            return button;
        }
    }
    property var itemData: modelData
    readonly property bool isOverflowToggle: itemData.type === "overflow-toggle"
    readonly property bool isTrash: itemData.type === "trash"
    readonly property bool isInOverflow: itemData.isInOverflow === true
    readonly property bool isDragging: button.dragging

    clip: false
    z: isDragging ? 100 : 0
    visible: !isInOverflow || strip.overflowExpanded
    opacity: (isInOverflow && !strip.overflowExpanded) ? 0 : 1
    scale: (isInOverflow && !strip.overflowExpanded) ? 0.8 : 1

    readonly property bool collapsed: isInOverflow && !strip.overflowExpanded
    readonly property real primarySize: {
        if (itemData.type === "separator")
            return 8;
        if (strip.options.compact === false && !strip.isVertical)
            return strip.targetSize + Theme.listItemHeight * 2;
        return strip.targetSize;
    }

    width: collapsed ? 0 : (strip.isVertical ? strip.crossSize : primarySize)
    height: collapsed ? 0 : (strip.isVertical ? primarySize : strip.crossSize)

    Behavior on opacity {
        NumberAnimation {
            duration: Theme.shortDuration
            easing.type: Easing.OutCubic
        }
    }

    Behavior on scale {
        NumberAnimation {
            duration: Theme.shortDuration
            easing.type: Easing.OutCubic
        }
    }

    property real shiftOffset: {
        if (!strip.renderItems || strip.draggedIndex < 0 || !itemData.isPinned || itemData.type === "separator")
            return 0;
        if (delegateItem.index === strip.draggedIndex)
            return 0;

        const dragIdx = strip.draggedIndex;
        const dropIdx = strip.dropTargetIndex;
        const myIdx = delegateItem.index;
        const shiftAmount = strip.targetSize + strip.itemSpacing;

        if (dropIdx < 0)
            return 0;
        if (dragIdx < dropIdx && myIdx > dragIdx && myIdx <= dropIdx)
            return -shiftAmount;
        if (dragIdx > dropIdx && myIdx >= dropIdx && myIdx < dragIdx)
            return shiftAmount;
        return 0;
    }

    readonly property var shiftSpringParams: Theme.springPreset("fast", 150)

    SpringMotion {
        id: shiftSpring
        enabled: !delegateItem.strip.suppressShiftAnimation
        positionEpsilon: 0.05
        velocityEpsilon: 0.05
        stiffness: delegateItem.shiftSpringParams.stiffness
        damping: delegateItem.shiftSpringParams.damping

        Component.onCompleted: snapTo(delegateItem.shiftOffset)
    }

    onShiftOffsetChanged: shiftSpring.retarget(shiftOffset)

    transform: Translate {
        x: delegateItem.strip.isVertical ? 0 : shiftSpring.value
        y: delegateItem.strip.isVertical ? shiftSpring.value : 0
    }

    Rectangle {
        visible: delegateItem.itemData.type === "separator"
        width: delegateItem.strip.isVertical ? delegateItem.strip.iconSize * 0.5 : 2
        height: delegateItem.strip.isVertical ? 2 : delegateItem.strip.iconSize * 0.5
        color: Theme.outlineHeavy
        radius: 1
        anchors.centerIn: parent
    }

    // Visuelle Referenz 0.19, S. 11: ein Trenner steht vor dem Papierkorb. Nur gezeichnet, in der Lücke vor dem Feld;
    // Reihenfolge, Einheiten und Ziehen bleiben unverändert.
    Rectangle {
        id: trashSeparator
        readonly property bool vertical: delegateItem.strip.isVertical
        readonly property real gap: (delegateItem.strip.options?.itemSpacing ?? Theme.spacingS) / 2
        readonly property bool leadingRight: !vertical && I18n.isRtl
        visible: delegateItem.itemData.type === "trash" && !delegateItem.strip.barHosted && delegateItem.index > 0
        width: vertical ? delegateItem.strip.iconSize * 0.5 : 1
        height: vertical ? 1 : delegateItem.strip.iconSize * 0.6
        x: vertical ? (delegateItem.width - trashSeparator.width) / 2 : (leadingRight ? delegateItem.width + gap - trashSeparator.width / 2 : -gap - trashSeparator.width / 2)
        y: vertical ? -gap - trashSeparator.height / 2 : (delegateItem.height - trashSeparator.height) / 2
        // Auf dem dunklen Dock im Hellmodus folgt der Trenner der Tinte der Symbole (sonst unsichtbar).
        color: delegateItem.inkLayers.adjust ? Theme.withAlpha(delegateItem.itemInk, 0.4) : Theme.outlineHeavy
    }

    DockOverflowButton {
        id: overflowButton
        iconColor: delegateItem.itemInk
        options: delegateItem.strip.options
        visible: delegateItem.isOverflowToggle
        anchors.centerIn: parent
        width: delegateItem.width
        height: delegateItem.height
        actualIconSize: delegateItem.strip.iconSize * (delegateItem.strip.options.iconSizePercentage ?? 100) / 100
        overflowCount: delegateItem.itemData.overflowCount || 0
        overflowExpanded: delegateItem.strip.overflowExpanded
        isVertical: delegateItem.strip.isVertical
        onClicked: delegateItem.strip.toggleOverflow(delegateItem.index)
    }

    DockLauncherButton {
        id: launcherButton
        iconColor: delegateItem.itemInk
        // Die Dohle trägt in Ruhe und angehoben dieselbe Tinte wie ihre Nachbarn.
        logoColor: delegateItem.itemInk
        options: delegateItem.strip.options
        visible: delegateItem.itemData.type === "launcher"
        anchors.centerIn: parent
        width: delegateItem.width
        height: delegateItem.height
        actualIconSize: delegateItem.strip.iconSize * (delegateItem.strip.options.iconSizePercentage ?? 100) / 100
        dockApps: delegateItem.strip
    }

    DockTrashButton {
        id: trashButton
        iconColor: delegateItem.itemInk
        activeColor: BarMetrics.surfaceInk(delegateItem.inkLayers, Theme.primary, 3, true)
        options: delegateItem.strip.options
        visible: delegateItem.itemData.type === "trash"
        anchors.centerIn: parent
        width: delegateItem.width
        height: delegateItem.height
        actualIconSize: delegateItem.strip.iconSize * (delegateItem.strip.options.iconSizePercentage ?? 100) / 100
        dockApps: delegateItem.strip
        contextMenu: delegateItem.strip.trashContextMenu
        parentDockScreen: delegateItem.strip.dockScreen
    }

    DockAppButton {
        id: button
        labelInk: delegateItem.itemInk
        // Der Buchstabe liegt auf der Kachel über der Trägerfläche. Ziel für Text 4,5 : 1.
        fallbackSurface: BarMetrics.applicationFallbackSurface(delegateItem.inkLayers)
        fallbackInk: BarMetrics.surfaceInk(delegateItem.inkLayers, Theme.surfaceText, 4.5, false, fallbackSurface)
        runningInk: BarMetrics.surfaceInk(delegateItem.inkLayers, Theme.surfaceTextSecondary, 3)
        focusedInk: BarMetrics.surfaceInk(delegateItem.inkLayers, Theme.primary, 3, true)
        options: delegateItem.strip.options
        visible: !delegateItem.isOverflowToggle && delegateItem.itemData.type !== "separator" && delegateItem.itemData.type !== "launcher" && delegateItem.itemData.type !== "trash"
        anchors.centerIn: parent
        width: delegateItem.width
        height: delegateItem.height
        actualIconSize: delegateItem.strip.iconSize * (delegateItem.strip.options.iconSizePercentage ?? 100) / 100
        appData: delegateItem.itemData
        contextMenu: delegateItem.strip.contextMenu
        dockApps: delegateItem.strip
        index: delegateItem.index
        parentDockScreen: delegateItem.strip.dockScreen
        showWindowTitle: delegateItem.itemData?.type === "window" || delegateItem.itemData?.type === "grouped"
        windowTitle: {
            const title = delegateItem.itemData?.toplevel?.title || "(Unnamed)";
            return title.length > 50 ? title.substring(0, 47) + "..." : title;
        }
    }
}
