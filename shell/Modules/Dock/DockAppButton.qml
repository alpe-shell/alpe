pragma ComponentBehavior: Bound

import QtQuick
import qs.Common
import qs.Services
import qs.Alpe.Widgets
import "../SurfaceWidgets/ApplicationModel.js" as ApplicationModel

Item {
    id: root
    required property var options
    readonly property string coreThemeIcon: ApplicationModel.themedCoreIcon(appData?.isCoreApp ? appData.coreAppData : null, name => Paths.themedIconPath(name))
    property color labelInk: Theme.surfaceText
    // Ersatzbuchstabe einer App ohne Symbol: Tinte der Trägerfläche samt der leichten Kachel; Vorgabe wie die
    // übrige Beschriftung.
    property color fallbackInk: labelInk
    property color fallbackSurface: Theme.surfaceLight
    property color runningInk: Theme.surfaceTextSecondary
    property color focusedInk: Theme.primary

    clip: false
    property var appData
    property var contextMenu: null
    property var dockApps: null
    property int index: -1
    property var parentDockScreen: null
    property bool longPressing: false
    property bool dragging: false
    property point dragStartPos: Qt.point(0, 0)
    property real dragAxisOffset: 0
    property int targetIndex: -1
    property int originalIndex: -1
    property bool isVertical: root.options.position === SettingsData.Position.Left || root.options.position === SettingsData.Position.Right
    property bool showWindowTitle: false
    property string windowTitle: ""
    property bool isHovered: mouseArea.containsMouse && !dragging
    property bool showTooltip: mouseArea.containsMouse && !dragging
    property var cachedDesktopEntry: dockApps?.desktopEntries[appData?.appId] ?? null
    property real actualIconSize: 40
    readonly property real iconLoadScale: {
        const config = dockApps?.surfaceContext?.config;
        const magnified = config?.magnification ? config.magnificationScale / 100 : 1;
        const enlarged = options?.enlargeOnHover ? (options?.enlargePercentage ?? 125) / 100 : 1;
        return Math.max(1, magnified * enlarged);
    }
    readonly property bool indicatorAtFarEdge: root.options.position === SettingsData.Position.Bottom || root.options.position === SettingsData.Position.Right
    readonly property bool indicatorInPadding: !(root.dockApps?.barHosted ?? false)
    readonly property real indicatorThickness: indicatorInPadding ? root.options.spacing : Math.max(0, ((isVertical ? width : height) - actualIconSize) / 2)
    property bool shouldShowIndicator: {
        if (root.options.hideIndicators)
            return false;
        if (!appData)
            return false;
        if (appData.type === "window")
            return true;
        if (appData.type === "grouped")
            return appData.windowCount > 0;
        return appData.isRunning;
    }
    readonly property string coreIconColorOverride: root.options.launcherLogoColorOverride
    readonly property bool coreIconHasCustomColor: coreIconColorOverride !== "" && coreIconColorOverride !== "primary" && coreIconColorOverride !== "surface"
    readonly property color effectiveCoreIconColor: {
        if (coreIconColorOverride === "primary")
            return Theme.primary;
        if (coreIconColorOverride === "surface")
            return Theme.surfaceText;
        if (coreIconColorOverride !== "")
            return coreIconColorOverride;
        return Theme.surfaceText;
    }
    readonly property real effectiveCoreIconBrightness: coreIconHasCustomColor ? root.options.launcherLogoBrightness : 0.0
    readonly property real effectiveCoreIconContrast: coreIconHasCustomColor ? root.options.launcherLogoContrast : 0.0

    function updateDesktopEntry() {
        dockApps?.refreshDesktopEntries();
    }

    function launchAppInstance() {
        if (!appData?.appId)
            return;
        if (appData.isCoreApp && appData.coreAppData) {
            AppSearchService.executeCoreApp(appData.coreAppData);
            return;
        }
        const desktopEntry = cachedDesktopEntry;
        if (!desktopEntry)
            return;
        AppUsageHistoryData.addAppUsage({
            "id": appData.appId,
            "name": desktopEntry.name || appData.appId,
            "icon": desktopEntry.icon ? String(desktopEntry.icon) : "",
            "exec": desktopEntry.exec || "",
            "comment": desktopEntry.comment || ""
        });
        SessionService.launchDesktopEntry(desktopEntry);
    }

    property bool isWindowFocused: {
        if (!appData) {
            return false;
        }

        if (appData.type === "window") {
            const toplevel = getToplevelObject();
            return isToplevelFocused(toplevel);
        }
        if (appData.type === "grouped")
            return getGroupedToplevels().some(toplevel => isToplevelFocused(toplevel));

        return false;
    }
    readonly property bool isMinimized: {
        if (!CompositorService.supportsMinimize || !appData) {
            return false;
        }

        switch (appData.type) {
        case "window":
            return getToplevelObject()?.minimized === true;
        case "grouped":
            {
                const toplevels = getGroupedToplevels();
                return toplevels.length > 0 && toplevels.every(t => t.minimized);
            }
        default:
            return false;
        }
    }
    property string tooltipText: {
        if (!appData || !appData.appId) {
            return "";
        }

        let appName;
        if (appData.isCoreApp && appData.coreAppData) {
            appName = appData.coreAppData.name || appData.appId;
        } else {
            appName = Paths.getAppName(appData.appId, cachedDesktopEntry);
        }

        if ((appData.type === "window" && showWindowTitle) || (appData.type === "grouped" && appData.windowTitle)) {
            const title = appData.type === "window" ? windowTitle : appData.windowTitle;
            return appName + (title ? " • " + title : "");
        }

        return appName;
    }

    function getToplevelObject() {
        return appData?.toplevel || null;
    }

    function getGroupedToplevels() {
        return appData?.allWindows?.map(w => w.toplevel).filter(t => t !== null) || [];
    }

    function isToplevelFocused(toplevel) {
        if (!toplevel)
            return false;
        return !!toplevel.activated;
    }

    function restoreSpecialWorkspaceWindow(waylandToplevel) {
        if (!root.options.restoreSpecialWorkspaceOnClick || !waylandToplevel)
            return false;

        const specialName = CompositorService.specialWorkspaceName(waylandToplevel);
        if (!specialName)
            return false;

        HyprlandService.toggleSpecial(specialName);
        Qt.callLater(() => CompositorService.activateToplevel(waylandToplevel));
        return true;
    }

    function getActiveGroupedToplevelIndex(toplevels) {
        for (let i = 0; i < toplevels.length; i++) {
            if (isToplevelFocused(toplevels[i]))
                return i;
        }

        return -1;
    }

    function cycleGroupedToplevels() {
        const toplevels = getGroupedToplevels();
        if (toplevels.length === 0)
            return;

        const currentIndex = getActiveGroupedToplevelIndex(toplevels);
        const nextToplevel = toplevels[(currentIndex + 1) % toplevels.length];
        if (restoreSpecialWorkspaceWindow(nextToplevel))
            return;
        CompositorService.activateToplevel(nextToplevel);
    }

    function showContextMenu() {
        if (!contextMenu)
            return;
        const shouldHidePin = Paths.isShellAppId(appData.appId);
        contextMenu.showForButton(root, appData, root.height, shouldHidePin, cachedDesktopEntry, parentDockScreen, dockApps);
    }
    function activate() {
        mouseArea.handleLeftClick();
    }

    Rectangle {
        anchors.fill: parent
        radius: Theme.cornerRadiusS
        color: Theme.withAlpha(root.activeColor, Theme.stateLayerPressed)
        visible: root.options.colorizeActive && root.isWindowFocused
        z: -1
    }
    readonly property color activeColor: {
        switch (root.options.activeColorMode) {
        case "secondary":
            return Theme.secondary;
        case "primaryContainer":
            return Theme.primaryContainer;
        case "error":
            return Theme.error;
        case "success":
            return Theme.success;
        default:
            return Theme.primary;
        }
    }
    StyledText {
        visible: root.options.compact === false && !root.isVertical
        x: root.actualIconSize + Theme.spacingM
        width: Math.max(0, parent.width - x - Theme.spacingS)
        anchors.verticalCenter: parent.verticalCenter
        text: root.windowTitle || root.tooltipText
        elide: Text.ElideRight
        maximumLineCount: 1
        color: root.labelInk
        font.pixelSize: Theme.fontSizeSmall
    }

    Timer {
        id: longPressTimer

        interval: 500
        repeat: false
        onTriggered: {
            if (root.appData && root.appData.isPinned) {
                root.longPressing = true;
            }
        }
    }

    function cancelDrag() {
        longPressTimer.stop();
        longPressing = false;
        dragging = false;
        dragAxisOffset = 0;
        targetIndex = -1;
        originalIndex = -1;
        if (!dockApps)
            return;
        dockApps.draggedIndex = -1;
        dockApps.dropTargetIndex = -1;
    }

    MouseArea {
        id: mouseArea

        anchors.fill: parent
        hoverEnabled: true
        enabled: true
        preventStealing: root.dragging || root.longPressing
        cursorShape: root.longPressing ? Qt.DragMoveCursor : Qt.PointingHandCursor
        acceptedButtons: Qt.LeftButton | Qt.RightButton | Qt.MiddleButton
        onPressed: mouse => {
            if (mouse.button === Qt.LeftButton && root.appData && root.appData.isPinned) {
                root.dragStartPos = Qt.point(mouse.x, mouse.y);
                longPressTimer.start();
            }
        }
        onCanceled: root.cancelDrag()

        onReleased: mouse => {
            longPressTimer.stop();

            const wasDragging = root.dragging;
            const didReorder = wasDragging && root.targetIndex >= 0 && root.dockApps && (root.targetIndex !== root.originalIndex || root.dockApps.mixedDropIndex >= 0);

            if (didReorder) {
                const from = root.originalIndex;
                const to = root.dockApps.dropTarget(root.targetIndex);
                root.dockApps.settleDrag(() => root.dockApps.movePinnedApp(from, to));
            }

            root.cancelDrag();

            if (wasDragging || mouse.button !== Qt.LeftButton)
                return;

            handleLeftClick();
        }

        function handleLeftClick() {
            if (!root.appData)
                return;

            switch (root.appData.type) {
            case "pinned":
                if (!root.appData.appId)
                    return;
                if (root.appData.isCoreApp && root.appData.coreAppData) {
                    AppSearchService.executeCoreApp(root.appData.coreAppData);
                    return;
                }
                const pinnedEntry = root.cachedDesktopEntry;
                if (pinnedEntry) {
                    AppUsageHistoryData.addAppUsage({
                        "id": root.appData.appId,
                        "name": pinnedEntry.name || root.appData.appId,
                        "icon": pinnedEntry.icon ? String(pinnedEntry.icon) : "",
                        "exec": pinnedEntry.exec || "",
                        "comment": pinnedEntry.comment || ""
                    });
                }
                SessionService.launchDesktopEntry(pinnedEntry);
                break;
            case "window":
                const windowToplevel = root.getToplevelObject();
                if (windowToplevel) {
                    if (root.restoreSpecialWorkspaceWindow(windowToplevel))
                        return;
                    CompositorService.toggleToplevel(windowToplevel);
                }
                break;
            case "grouped":
                if (root.appData.windowCount === 0) {
                    if (!root.appData.appId)
                        return;
                    if (root.appData.isCoreApp && root.appData.coreAppData) {
                        AppSearchService.executeCoreApp(root.appData.coreAppData);
                        return;
                    }
                    const groupedEntry = root.cachedDesktopEntry;
                    if (groupedEntry) {
                        AppUsageHistoryData.addAppUsage({
                            "id": root.appData.appId,
                            "name": groupedEntry.name || root.appData.appId,
                            "icon": groupedEntry.icon ? String(groupedEntry.icon) : "",
                            "exec": groupedEntry.exec || "",
                            "comment": groupedEntry.comment || ""
                        });
                    }
                    SessionService.launchDesktopEntry(groupedEntry);
                } else if (root.appData.windowCount === 1) {
                    const groupedToplevel = root.getToplevelObject();
                    if (groupedToplevel) {
                        if (root.restoreSpecialWorkspaceWindow(groupedToplevel))
                            return;
                        CompositorService.toggleToplevel(groupedToplevel);
                    }
                } else {
                    root.cycleGroupedToplevels();
                }
                break;
            }
        }
        onPositionChanged: mouse => {
            if (root.longPressing && !root.dragging) {
                const distance = Math.sqrt(Math.pow(mouse.x - root.dragStartPos.x, 2) + Math.pow(mouse.y - root.dragStartPos.y, 2));
                if (distance > 5) {
                    root.dragging = true;
                    root.targetIndex = root.index;
                    root.originalIndex = root.index;
                    if (root.dockApps) {
                        root.dockApps.draggedIndex = root.index;
                        root.dockApps.dropTargetIndex = root.index;
                    }
                }
            }

            if (!root.dragging || !root.dockApps)
                return;

            const axisOffset = root.isVertical ? (mouse.y - root.dragStartPos.y) : (mouse.x - root.dragStartPos.x);
            root.dragAxisOffset = axisOffset;
            root.dockApps.updateMixedDrag(mouseArea, mouse.x, mouse.y);

            const slotOffset = Math.round(axisOffset / (root.dockApps.targetSize + root.dockApps.itemSpacing));
            const newTargetIndex = Math.max(0, Math.min(root.dockApps.pinnedAppCount - 1, root.originalIndex + slotOffset));

            if (newTargetIndex !== root.targetIndex) {
                root.targetIndex = newTargetIndex;
                root.dockApps.dropTargetIndex = newTargetIndex;
            }
        }
        onClicked: mouse => {
            if (!root.appData)
                return;

            if (mouse.button === Qt.MiddleButton) {
                if (root.options.middleClickAction === "launch") {
                    root.launchAppInstance();
                    return;
                }
                switch (root.appData.type) {
                case "window":
                    root.appData.toplevel?.close();
                    break;
                case "grouped":
                    const groupedToplevels = root.getGroupedToplevels();
                    if (groupedToplevels.length === 0)
                        return;
                    const activeIndex = root.getActiveGroupedToplevelIndex(groupedToplevels);
                    const groupedToplevelToClose = groupedToplevels[activeIndex >= 0 ? activeIndex : 0];
                    groupedToplevelToClose?.close();
                    break;
                default:
                    if (!root.appData.appId)
                        return;
                    root.launchAppInstance();
                    break;
                }
            } else if (mouse.button === Qt.RightButton) {
                root.showContextMenu();
            }
        }
    }

    readonly property real hoverAnimOffset: hoverBounce.offset

    DockHoverBounce {
        id: hoverBounce
        hovered: root.isHovered
        suppressed: mouseArea.pressed || root.dragging
        barHosted: root.dockApps?.barHosted ?? false
        position: root.options.position
        distance: root.actualIconSize
    }

    Item {
        id: visualContent
        x: root.options.compact === false && !root.isVertical ? 0 : (parent.width - width) / 2
        y: (parent.height - height) / 2
        width: root.options.compact === false && !root.isVertical ? root.actualIconSize + Theme.spacingS : parent.width
        height: parent.height

        transform: Translate {
            id: iconTransform
            x: {
                if (root.dragging && !root.isVertical)
                    return root.dragAxisOffset;
                if (!root.dragging && root.isVertical)
                    return root.hoverAnimOffset;
                return 0;
            }
            y: {
                if (root.dragging && root.isVertical)
                    return root.dragAxisOffset;
                if (!root.dragging && !root.isVertical)
                    return root.hoverAnimOffset;
                return 0;
            }
        }

        Rectangle {
            anchors.fill: parent
            radius: Theme.cornerRadius
            color: Theme.primarySelected
            border.width: 2
            border.color: Theme.primary
            visible: root.dragging
            z: -1
        }

        Item {
            id: iconSlot

            anchors.fill: parent
            scale: root.options?.enlargeOnHover && root.isHovered ? (root.options?.enlargePercentage ?? 125) / 100 : 1

            AppIconRenderer {
                id: coreIcon

                anchors.centerIn: parent
                iconSize: root.actualIconSize
                iconValue: root.appData && root.appData.isCoreApp && root.appData.coreAppData && root.coreThemeIcon === "" ? (root.appData.coreAppData.icon || "") : ""
                colorOverride: root.effectiveCoreIconColor
                brightnessOverride: root.effectiveCoreIconBrightness
                contrastOverride: root.effectiveCoreIconContrast
                fallbackText: "?"
                visible: iconValue !== ""
            }

            Image {
                id: iconImg

                readonly property real displaySize: root.actualIconSize

                anchors.centerIn: parent
                width: displaySize
                height: displaySize
                fillMode: Image.PreserveAspectFit
                sourceSize: Qt.size(displaySize * root.iconLoadScale, displaySize * root.iconLoadScale)
                source: {
                    if (!root.appData || root.appData.appId === "__SEPARATOR__") {
                        return "";
                    }
                    if (root.appData.isCoreApp && root.appData.coreAppData) {
                        return root.coreThemeIcon;
                    }
                    return Paths.getAppIcon(root.appData.appId, root.cachedDesktopEntry);
                }
                mipmap: true
                smooth: true
                asynchronous: true
                visible: status === Image.Ready && !coreIcon.visible
                opacity: !root.isMinimized ? 1 : Paths.isShellAppId(root.appData?.appId ?? "") ? Theme.pendingOpacity : 0.4
            }

            Rectangle {
                width: root.actualIconSize
                height: root.actualIconSize
                anchors.centerIn: parent
                visible: !coreIcon.visible && iconImg.status !== Image.Ready && root.appData && root.appData.appId && !Paths.isSteamApp(root.appData.appId)
                opacity: root.isMinimized ? 0.4 : 1
                color: root.fallbackSurface
                radius: Theme.cornerRadius
                border.width: 1
                border.color: Theme.withAlpha(root.fallbackInk, 0.4)

                StyledText {
                    anchors.centerIn: parent
                    text: {
                        if (!root.appData || !root.appData.appId) {
                            return "?";
                        }

                        let appName;
                        if (root.appData.isCoreApp && root.appData.coreAppData) {
                            appName = root.appData.coreAppData.name || root.appData.appId;
                        } else {
                            appName = Paths.getAppName(root.appData.appId, root.cachedDesktopEntry);
                        }
                        return appName.charAt(0).toUpperCase();
                    }
                    font.pixelSize: Math.max(8, parent.width * 0.35)
                    color: root.fallbackInk
                    font.weight: Theme.fontWeightMedium
                }
            }

            AlpeIcon {
                anchors.centerIn: parent
                size: root.actualIconSize
                name: "sports_esports"
                color: root.labelInk
                visible: !coreIcon.visible && iconImg.status !== Image.Ready && root.appData && root.appData.appId && Paths.isSteamApp(root.appData.appId)
                opacity: root.isMinimized ? 0.4 : 1
            }
        }

        Item {
            id: indicatorSlot

            readonly property real cellSize: root.isVertical ? parent.width : parent.height
            readonly property real crossStart: {
                if (root.indicatorAtFarEdge)
                    return root.indicatorInPadding ? cellSize : cellSize - root.indicatorThickness;
                return root.indicatorInPadding ? -root.indicatorThickness : 0;
            }

            x: root.isVertical ? crossStart : 0
            y: root.isVertical ? 0 : crossStart
            width: root.isVertical ? root.indicatorThickness : parent.width
            height: root.isVertical ? parent.height : root.indicatorThickness

            Loader {
                anchors.centerIn: parent
                width: (item as Item)?.implicitWidth ?? 0
                height: (item as Item)?.implicitHeight ?? 0
                sourceComponent: root.isVertical ? columnIndicator : rowIndicator
                visible: root.shouldShowIndicator
            }
        }
    }

    Component {
        id: rowIndicator

        Row {
            spacing: Theme.spacingXXS
            width: implicitWidth
            height: implicitHeight

            Repeater {
                model: {
                    if (!root.appData)
                        return 0;
                    if (root.appData.type === "grouped") {
                        return Math.min(root.appData.windowCount, 4);
                    } else if (root.appData.type === "window" || root.appData.isRunning) {
                        return 1;
                    }
                    return 0;
                }

                Rectangle {
                    required property int index
                    readonly property bool dotFocused: {
                        if (!root.appData)
                            return false;
                        if (root.appData.type !== "grouped" || root.appData.windowCount === 1)
                            return root.isWindowFocused;
                        const groupToplevels = root.getGroupedToplevels();
                        return index < groupToplevels.length && root.isToplevelFocused(groupToplevels[index]);
                    }
                    readonly property real baseWidth: {
                        if (root.options.indicatorStyle === "circle")
                            return Math.max(4, root.actualIconSize * 0.1);
                        return root.appData && root.appData.type === "grouped" && root.appData.windowCount > 1 ? Math.max(3, root.actualIconSize * 0.1) : Math.max(6, root.actualIconSize * 0.2);
                    }
                    width: dotFocused ? baseWidth * 3 : baseWidth
                    height: {
                        if (root.options.indicatorStyle === "circle") {
                            return Math.max(4, root.actualIconSize * 0.1);
                        }
                        return Math.max(2, root.actualIconSize * 0.05);
                    }
                    radius: height / 2
                    color: !root.appData ? "transparent" : (dotFocused ? root.focusedInk : root.runningInk)

                    Behavior on width {
                        NumberAnimation {
                            duration: Theme.shortDuration
                            easing.type: Easing.OutCubic
                        }
                    }
                    Behavior on color {
                        ColorAnimation {
                            duration: Theme.shortDuration
                        }
                    }
                }
            }
        }
    }

    Component {
        id: columnIndicator

        Column {
            spacing: Theme.spacingXXS
            width: implicitWidth
            height: implicitHeight

            Repeater {
                model: {
                    if (!root.appData)
                        return 0;
                    if (root.appData.type === "grouped") {
                        return Math.min(root.appData.windowCount, 4);
                    } else if (root.appData.type === "window" || root.appData.isRunning) {
                        return 1;
                    }
                    return 0;
                }

                Rectangle {
                    required property int index
                    readonly property bool dotFocused: {
                        if (!root.appData)
                            return false;
                        if (root.appData.type !== "grouped" || root.appData.windowCount === 1)
                            return root.isWindowFocused;
                        const groupToplevels = root.getGroupedToplevels();
                        return index < groupToplevels.length && root.isToplevelFocused(groupToplevels[index]);
                    }
                    readonly property real baseHeight: {
                        if (root.options.indicatorStyle === "circle")
                            return Math.max(4, root.actualIconSize * 0.1);
                        return root.appData && root.appData.type === "grouped" && root.appData.windowCount > 1 ? Math.max(3, root.actualIconSize * 0.1) : Math.max(6, root.actualIconSize * 0.2);
                    }
                    width: {
                        if (root.options.indicatorStyle === "circle") {
                            return Math.max(4, root.actualIconSize * 0.1);
                        }
                        return Math.max(2, root.actualIconSize * 0.05);
                    }
                    height: dotFocused ? baseHeight * 3 : baseHeight
                    radius: width / 2
                    color: !root.appData ? "transparent" : (dotFocused ? root.focusedInk : root.runningInk)

                    Behavior on height {
                        NumberAnimation {
                            duration: Theme.shortDuration
                            easing.type: Easing.OutCubic
                        }
                    }
                    Behavior on color {
                        ColorAnimation {
                            duration: Theme.shortDuration
                        }
                    }
                }
            }
        }
    }
}
