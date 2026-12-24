pragma ComponentBehavior: Bound

import QtQuick
import qs.Common
import qs.Services
import qs.Alpe.Widgets
import qs.Modules.Settings.Widgets

Item {
    id: root

    LayoutMirroring.enabled: I18n.isRtl
    LayoutMirroring.childrenInherit: true

    property string currentPage: ""
    property string activeCategoryId: ""
    property var parentModal: null

    signal pageRequested(string pageId)
    signal searchEdited()

    Component.onCompleted: PortalService.lookForProfileImage()

    property bool searchActive: searchField.text.length > 0
    property bool searchFocused: false
    property int searchSelectedIndex: 0
    property var previousSearchResults: []
    property real navigationY: -1
    property string keyboardHighlightId: ""
    readonly property var categoryStructure: SettingsTabs.structure
    readonly property var navGroups: {
        const groups = [];
        let current = [];
        for (const entry of categoryStructure) {
            if (entry.separator) {
                if (current.length)
                    groups.push(current);
                current = [];
                continue;
            }
            current.push(entry);
        }
        if (current.length)
            groups.push(current);
        return groups;
    }

    // Die Rangfolge der Suche bleibt erhalten. Nur aufeinanderfolgende
    // Treffer desselben Bereichs teilen wie die Navigation eine Fläche.
    readonly property var searchGroups: {
        const groups = [];
        let group;
        const results = SettingsSearchService.results;
        for (let i = 0; i < results.length; ++i) {
            const result = results[i];
            const page = result.page || SettingsTabs.pageForTabIndex(result.tabIndex);
            const category = SettingsTabs.parentOf(page) || page || result.category;
            if (!group || group.category !== category) {
                group = { category, first: i, rows: [] };
                groups.push(group);
            }
            group.rows.push(result);
        }
        return groups;
    }

    function resultIndexAfterChange(before, after, index) {
        const old = before[index];
        if (old && !old.runtimeType && old.tabIndex === 6 && old.section) {
            const match = after.findIndex(entry => !entry.runtimeType && entry.tabIndex === old.tabIndex && entry.section === old.section);
            return Math.max(0, match);
        }
        return Math.max(0, Math.min(index, after.length - 1));
    }

    onSearchGroupsChanged: {
        const results = SettingsSearchService.results;
        searchSelectedIndex = resultIndexAfterChange(previousSearchResults, results, searchSelectedIndex);
        previousSearchResults = results;
        Qt.callLater(ensureSearchResultVisible);
    }

    function restoreNavigationPosition() {
        if (searchActive || navigationY < 0)
            return;
        sidebarColumn.forceLayout();
        sidebarFlickable.contentY = Math.max(0, Math.min(navigationY, sidebarFlickable.contentHeight - sidebarFlickable.height));
        navigationY = -1;
    }

    function focusSearch() {
        searchField.forceActiveFocus();
    }

    function focusAfterNavigation(keyboard, section = "") {
        if (keyboard || (parentModal?.isCompactMode && !parentModal.menuVisible)) {
            parentModal?.focusCurrentPage(keyboard, section);
            return;
        }
        parentModal?.focusSidebar();
    }

    function focusNavigation() {
        function findRow(item) {
            if (item.modelData?.id === root.activeCategoryId && item.visible && item.enabled)
                return item;
            for (const child of item.children ?? []) {
                const row = findRow(child);
                if (row)
                    return row;
            }
            return null;
        }
        const row = findRow(sidebarColumn);
        if (row && !searchActive) {
            row.forceActiveFocus(Qt.TabFocusReason);
            ensureRowVisible(row);
        } else {
            focusSearch();
        }
    }

    function moveRowFocus(forward) {
        const start = Window.activeFocusItem;
        if (start === root) {
            parentModal?.focusSidebar();
            return true;
        }
        let item = start;
        do {
            item = item?.nextItemInFocusChain(forward);
            if (!item || item === start)
                return false;
            let ancestor = item;
            while (ancestor && ancestor !== root)
                ancestor = ancestor.parent;
            if (!ancestor)
                return false;
        } while (!item.visible || !item.enabled)
        keyboardHighlightId = "";
        item.forceActiveFocus(forward ? Qt.TabFocusReason : Qt.BacktabFocusReason);
        ensureRowVisible(item);
        return true;
    }

    Keys.onPressed: event => {
        if ((event.modifiers & ~Qt.KeypadModifier) !== Qt.NoModifier)
            return;
        if (event.key === Qt.Key_Up || event.key === Qt.Key_Down)
            event.accepted = moveRowFocus(event.key === Qt.Key_Down);
    }

    function navigableIds() {
        const ids = [];
        for (const entry of categoryStructure) {
            if (entry.separator || !SettingsTabs.isVisible(SettingsTabs.page(entry.id)))
                continue;
            ids.push(entry.id);
        }
        return ids;
    }

    function moveHighlight(delta) {
        const ids = navigableIds();
        if (ids.length === 0)
            return;
        let position = ids.indexOf(keyboardHighlightId);
        if (position === -1)
            position = ids.indexOf(SettingsTabs.isPluginPage(currentPage) ? currentPage : activeCategoryId);
        keyboardHighlightId = ids[(position + delta + ids.length) % ids.length];
    }

    function selectHighlighted() {
        if (!keyboardHighlightId)
            return;
        pageRequested(keyboardHighlightId);
        keyboardHighlightId = "";
        root.focusAfterNavigation(true);
    }

    function ensureRowVisible(item) {
        if (!item || sidebarFlickable.height <= 0)
            return;
        // Die Suche steht fest. Der Fokuswechsel dorthin soll die Liste nicht verschieben.
        for (let p = item; p; p = p.parent) {
            if (p === searchField)
                return;
        }
        const itemY = item.mapToItem(sidebarFlickable.contentItem, 0, 0).y;
        const viewH = sidebarFlickable.height;
        if (itemY >= sidebarFlickable.contentY && itemY + item.height <= sidebarFlickable.contentY + viewH)
            return;
        sidebarFlickable.contentY = Math.max(0, Math.min(itemY - viewH / 4, sidebarFlickable.contentHeight - viewH));
    }

    function openBarWidget(widgetId, addIfMissing) {
        const widget = BarWidgetCatalog.get(widgetId);
        let where = SettingsData.locateBarWidget(widgetId, SettingsUiState.selectedBarId);
        if (!where && addIfMissing) {
            const barId = SettingsData.getBarConfig(SettingsUiState.selectedBarId) ? SettingsUiState.selectedBarId : (SettingsData.barConfigs[0]?.id ?? "default");
            const section = widget?.section ?? "right";
            const index = SettingsData.addBarWidget(barId, section, widgetId);
            if (index >= 0)
                where = {
                    "barId": barId,
                    "section": section,
                    "index": index
                };
        }
        if (!where)
            return;
        SettingsUiState.selectedBarId = where.barId;
        SettingsUiState.selectedWidgetSection = where.section;
        SettingsUiState.selectedWidgetIndex = where.index;
        SettingsUiState.selectedDockId = "";
        SettingsUiState.selectedWidgetTitle = widget?.text ?? widgetId;
        SettingsUiState.selectedWidgetDescription = widget?.description ?? "";
        SettingsUiState.selectedWidgetIcon = widget?.icon ?? "widgets";
        pageRequested("bar_widgets");
        if (BarWidgetCatalog.hasOptions(widgetId))
            parentModal?.navigateTo("bar_widget");
    }

    function selectSearchResult(result, keyboard = true) {
        if (!result)
            return;
        if (result.runtimeType === "barWidget" || result.runtimeType === "barWidgetAdd") {
            openBarWidget(result.runtimeId, result.runtimeType === "barWidgetAdd");
            keyboardHighlightId = "";
            root.focusAfterNavigation(keyboard);
            return;
        }
        const islandBar = SettingsSearchService.islandBarFor(result.conditionKey, SettingsUiState.selectedBarId);
        if (islandBar)
            SettingsUiState.selectedBarId = islandBar.id;
        if (result.section)
            SettingsSearchService.navigateToSection(result.section);
        const page = result.page || SettingsTabs.pageForTabIndex(result.tabIndex);
        if (page)
            pageRequested(page);
        keyboardHighlightId = "";
        root.focusAfterNavigation(keyboard, result.section || "");
    }

    function navigateSearchResults(delta) {
        if (SettingsSearchService.results.length === 0)
            return;
        searchSelectedIndex = Math.max(0, Math.min(searchSelectedIndex + delta, SettingsSearchService.results.length - 1));
        Qt.callLater(ensureSearchResultVisible);
    }

    onHeightChanged: if (searchActive) Qt.callLater(ensureSearchResultVisible)
    onWidthChanged: if (searchActive) Qt.callLater(ensureSearchResultVisible)
    onVisibleChanged: if (visible && searchActive) Qt.callLater(ensureSearchResultVisible)

    function ensureSearchResultVisible() {
        if (!visible || !searchActive)
            return;
        for (let i = 0; i < resultGroups.count; ++i) {
            const result = resultGroups.itemAt(i)?.rowAt(searchSelectedIndex);
            if (!result)
                continue;
            const top = result.mapToItem(sidebarFlickable.contentItem, 0, 0).y;
            sidebarFlickable.revealRange(top - Theme.spacingS, top + result.height + Theme.spacingS);
            return;
        }
    }

    implicitWidth: SettingsMetrics.sidebarWidth
    width: implicitWidth
    height: parent.height

    AlpeSearchField {
        id: searchField

        property real sideInset: root.searchActive ? Theme.spacingS : SettingsMetrics.paneMargin

        Behavior on sideInset {
            enabled: Theme.currentAnimationSpeed !== SettingsData.AnimationSpeed.None
            NumberAnimation {
                duration: Theme.expressiveDurations.expressiveFastSpatial
                easing.type: Easing.BezierSpline
                easing.bezierCurve: Theme.expressiveCurves.expressiveFastSpatial
            }
        }

        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        anchors.leftMargin: sideInset
        anchors.rightMargin: sideInset
        placeholderText: I18n.tr("Search settings", "settings search field placeholder")
        rightAccessoryWidth: avatarButton.visible ? avatarButton.width + Theme.spacingXS : 0
        onFocusStateChanged: hasFocus => {
            root.searchFocused = hasFocus;
            if (!hasFocus)
                root.keyboardHighlightId = "";
        }
        onTextChanged: {
            if (root.searchFocused)
                root.searchEdited();
            if (text.length > 0 && root.navigationY < 0) {
                root.navigationY = sidebarFlickable.contentY;
                root.keyboardHighlightId = "";
            }
            SettingsSearchService.search(text);
            root.searchSelectedIndex = 0;
            if (text.length > 0)
                sidebarFlickable.contentY = 0;
            else
                Qt.callLater(root.restoreNavigationPosition);
        }
        keyForwardTargets: [keyHandler]

        Item {
            id: keyHandler
            function navNext() {
                if (root.searchActive) {
                    root.navigateSearchResults(1);
                    return;
                }
                root.moveHighlight(1);
            }
            function navPrev() {
                if (root.searchActive) {
                    root.navigateSearchResults(-1);
                    return;
                }
                root.moveHighlight(-1);
            }
            function navSelect() {
                if (root.searchActive && SettingsSearchService.results.length > 0) {
                    root.selectSearchResult(SettingsSearchService.results[root.searchSelectedIndex]);
                    return;
                }
                if (!root.searchActive && root.keyboardHighlightId === "") {
                    root.parentModal?.focusCurrentPage();
                    return;
                }
                root.selectHighlighted();
            }
            Keys.onDownPressed: event => {
                navNext();
                event.accepted = true;
            }
            Keys.onUpPressed: event => {
                navPrev();
                event.accepted = true;
            }
            // Specific key handlers accept by default; with nothing to cycle, Tab must reach the focus chain
            Keys.onTabPressed: event => {
                event.accepted = !(event.modifiers & Qt.ControlModifier) && (root.searchActive || root.keyboardHighlightId !== "");
                if (event.accepted)
                    navNext();
            }
            Keys.onBacktabPressed: event => {
                event.accepted = !(event.modifiers & Qt.ControlModifier) && (root.searchActive || root.keyboardHighlightId !== "");
                if (event.accepted)
                    navPrev();
            }
            Keys.onEnterPressed: event => {
                navSelect();
                event.accepted = true;
            }
            Keys.onReturnPressed: event => {
                navSelect();
                event.accepted = true;
            }
            Keys.onEscapePressed: event => {
                if (root.searchActive) {
                    searchField.text = "";
                    SettingsSearchService.clear();
                } else {
                    root.keyboardHighlightId = "";
                }
                event.accepted = true;
            }
        }

        AlpeActionButton {
            id: avatarButton

            anchors.right: parent.right
            anchors.rightMargin: (searchField.height - buttonSize) / 2
            anchors.verticalCenter: parent.verticalCenter
            visible: !root.searchActive
            buttonSize: Theme.avatarSize
            radius: Theme.buttonRadius(width, height, buttonSize, false, circular)
            focusPolicy: Qt.TabFocus
            tooltipText: I18n.tr("Users & accounts", "settings sidebar category")
            onClicked: {
                root.pageRequested("user_accounts");
                root.focusAfterNavigation(visualFocus);
            }

            // Below the state layer so hover, press and focus tint the avatar
            AlpeCircularImage {
                z: -1
                anchors.fill: parent
                ringWidth: Theme.avatarRingWidth
                ringColor: Theme.avatarRingColor
                imageSource: PortalService.profileImage
                fallbackIcon: imageSource ? "material:person" : ""
                // Visuelle Referenz 0.19, S. 14/15: ohne eigenes Profilbild steht hier die Dohle statt der Initiale.
                fallbackText: imageSource ? (UserInfoService.fullName || I18n.tr("User")).charAt(0).toLocaleUpperCase() : ""
            }

            Image {
                z: -1
                anchors.centerIn: parent
                width: Math.round(parent.width * 0.62)
                height: width
                visible: !PortalService.profileImage
                source: Brand.mark(Theme.surfaceContainerHighest, false)
                sourceSize: Qt.size(width * 2, height * 2)
                fillMode: Image.PreserveAspectFit
                smooth: true
            }
        }
    }

    AlpeFlickable {
        id: sidebarFlickable
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: searchField.bottom
        anchors.bottom: parent.bottom
        anchors.topMargin: SettingsMetrics.searchBarGap
        clip: true
        contentHeight: sidebarColumn.height
        fadeSideInset: SettingsMetrics.paneMargin

        Column {
            id: sidebarColumn
            width: parent.width
            leftPadding: SettingsMetrics.paneMargin
            rightPadding: SettingsMetrics.paneMargin
            bottomPadding: SettingsMetrics.paneMargin
            spacing: SettingsMetrics.sidebarGroupGap

            Column {
                width: parent.width - parent.leftPadding - parent.rightPadding
                spacing: SettingsMetrics.sidebarGroupGap
                visible: root.searchActive

                Repeater {
                    id: resultGroups
                    model: root.searchGroups

                    Item {
                        id: resultGroup
                        required property var modelData
                        width: parent.width
                        height: resultRows.height

                        function rowAt(resultIndex) {
                            return results.itemAt(resultIndex - modelData.first);
                        }

                        Column {
                            id: resultRows
                            width: parent.width
                            spacing: SettingsMetrics.navGroupGap

                            Repeater {
                                id: results
                                model: resultGroup.modelData.rows

                                SettingsSidebarItem {
                                    id: resultDelegate
                                    required property int index
                                    required property var modelData
                                    readonly property int resultIndex: resultGroup.modelData.first + index

                                    onActiveFocusChanged: {
                                        if (activeFocus)
                                            root.ensureRowVisible(resultDelegate);
                                    }
                                    isFirstInGroup: index === 0
                                    isLastInGroup: index === results.count - 1
                                    iconName: modelData.icon || "settings"
                                    title: modelData.label
                                    hint: modelData.category
                                    accent: SettingsTabs.accentFor(modelData.page || SettingsTabs.pageForTabIndex(modelData.tabIndex))
                                    active: root.searchSelectedIndex === resultIndex
                                    showChevron: root.parentModal?.isCompactMode ?? false
                                    onClicked: keyboard => {
                                        root.searchSelectedIndex = resultIndex;
                                        root.selectSearchResult(modelData, keyboard);
                                    }
                                }
                            }
                        }

                        Rectangle {
                            anchors.fill: resultRows
                            radius: Theme.groupedListOuterRadius
                            color: "transparent"
                            border.width: SettingsMetrics.navGroupFrameWidth
                            border.color: Theme.outlineMedium
                            visible: border.width > 0
                        }
                    }
                }

                StyledText {
                    width: parent.width
                    text: I18n.tr("No matches")
                    font.pixelSize: Theme.fontSizeSmall
                    color: Theme.surfaceVariantText
                    horizontalAlignment: Text.AlignHCenter
                    visible: searchField.text.length > 0 && SettingsSearchService.results.length === 0
                    topPadding: Theme.spacingM
                }
            }

            Column {
                width: parent.width - parent.leftPadding - parent.rightPadding
                spacing: SettingsMetrics.sidebarGroupGap
                visible: !root.searchActive

                Repeater {
                    model: root.navGroups

                    Item {
                        id: groupFrame
                        required property var modelData

                        width: parent.width
                        height: groupColumn.height
                        visible: groupColumn.visibleIds.length > 0

                        Column {
                            id: groupColumn
                            width: parent.width
                            spacing: SettingsMetrics.navGroupGap

                            readonly property var visibleIds: {
                                const ids = [];
                                for (const entry of modelData) {
                                    if (SettingsTabs.isVisible(SettingsTabs.page(entry.id)))
                                        ids.push(entry.id);
                                }
                                return ids;
                            }

                            Repeater {
                                model: groupFrame.modelData

                                SettingsSidebarItem {
                                    id: categoryRow
                                    required property var modelData

                                    onActiveFocusChanged: {
                                        if (activeFocus)
                                            root.ensureRowVisible(categoryRow);
                                    }
                                    readonly property bool isHighlighted: root.keyboardHighlightId === modelData.id
                                    onIsHighlightedChanged: {
                                        if (isHighlighted)
                                            Qt.callLater(root.ensureRowVisible, categoryRow);
                                    }

                                    width: groupColumn.width
                                    visible: SettingsTabs.isVisible(SettingsTabs.page(modelData.id))
                                    isFirstInGroup: groupColumn.visibleIds[0] === modelData.id
                                    isLastInGroup: groupColumn.visibleIds[groupColumn.visibleIds.length - 1] === modelData.id
                                    iconName: modelData.icon || ""
                                    title: modelData.text || ""
                                    hint: SettingsTabs.hubHint(modelData)
                                    accent: SettingsTabs.accentFor(modelData.id)
                                    active: root.activeCategoryId === modelData.id && !SettingsTabs.isPluginPage(root.currentPage)
                                    showChevron: root.parentModal?.isCompactMode ?? false
                                    highlighted: isHighlighted
                                    onClicked: keyboard => {
                                        root.keyboardHighlightId = "";
                                        root.pageRequested(modelData.id);
                                        root.focusAfterNavigation(keyboard);
                                    }
                                }
                            }
                        }

                        Rectangle {
                            anchors.fill: groupColumn
                            radius: Theme.groupedListOuterRadius
                            color: "transparent"
                            border.width: SettingsMetrics.navGroupFrameWidth
                            border.color: Theme.outlineMedium
                            visible: border.width > 0
                        }
                    }
                }
            }
        }
    }
}
