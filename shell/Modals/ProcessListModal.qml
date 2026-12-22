pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Layouts
import qs.Common
import qs.Modules.ProcessList
import qs.Services
import qs.Alpe.Widgets
import qs.Widgets
import "../Modules/ProcessList/ProcessColumns.js" as ProcessColumns

AlpeFloatingWindow {
    id: processListModal
    readonly property var log: Log.scoped("ProcessListModal")

    property int currentTab: 0
    property string searchText: ""
    property string expandedPid: ""
    property var processColumns: ProcessColumns.DEFAULT_COLUMNS
    property bool shouldHaveFocus: visible
    readonly property alias modalFocusScope: contentFocusScope
    property alias shouldBeVisible: processListModal.visible

    readonly property var sections: [
        {
            text: I18n.tr("Processes"),
            icon: "list_alt"
        },
        {
            text: I18n.tr("Performance"),
            icon: "monitoring"
        },
        {
            text: I18n.tr("Disks", "process list window tab name"),
            icon: "storage"
        },
        {
            text: I18n.tr("System", "noun, tab name, process filter and app category"),
            icon: "computer"
        }
    ]
    readonly property ProcessesView processPage: processesTabLoader.item as ProcessesView
    readonly property PerformanceView performancePage: performanceTabLoader.item as PerformanceView
    readonly property real railWidth: Math.max(Theme.navigationRailWidth, Theme.fontSizeSmall * 8)
    readonly property bool compact: needsPages(contentFocusScope.width, contentFocusScope.height, Theme.fontSizeMedium)
    property bool atSections: false
    readonly property bool sectionsVisible: compact && atSections
    readonly property bool overlayOpen: processContextMenu.visible || processContextMenu.confirmationOpen || columnPicker.shown

    function needsPages(w, h, em) {
        const devices = Math.max(Theme.navigationRailWidth * 3, em * 16);
        const detail = Math.max(300, em * 22);
        const insets = Theme.spacingS + Theme.windowInset + 3 * Theme.spacingXL;
        return w < railWidth + devices + insets + detail || h < viewNavigation.implicitHeight + Theme.windowInset * 3 + Theme.minimumTouchTargetSize;
    }

    function focusPage() {
        if (!visible || overlayOpen || !mainColumn.visible)
            return;
        if (sectionsVisible)
            sectionList.focusIndex(currentTab);
        else if (currentTab === 0)
            searchField.forceActiveFocus();
        else if (compact && currentTab === 1 && !performancePage?.atDevice)
            performancePage?.focusDevice();
        else if (compact)
            backButton.forceActiveFocus(Qt.TabFocusReason);
        else
            viewNavigation.forceActiveFocus(Qt.TabFocusReason);
    }

    function openPage(index) {
        if (!visible || !mainColumn.visible || overlayOpen)
            return;
        // Die Seite erst nach der Auswahl anzeigen. Sonst fordert die Prozesstabelle kurz alle Zeilen an.
        currentTab = index;
        atSections = false;
        if (compact && index === 1)
            performancePage?.showDevices();
        focusPage();
    }

    function goBack() {
        if (!compact || sectionsVisible || overlayOpen || !mainColumn.visible)
            return false;
        if (currentTab === 1 && performancePage?.atDevice)
            performancePage.showDevices();
        else {
            atSections = true;
            focusPage();
        }
        return true;
    }

    function resizeNavigation() {
        if (!visible || overlayOpen)
            return;
        const focus = contentFocusScope.Window.activeFocusItem;
        if (!compact && atSections) {
            atSections = false;
            viewNavigation.forceActiveFocus(Qt.TabFocusReason);
        } else if (!compact && currentTab === 1 && backButton.activeFocus) {
            performancePage?.restoreDevice();
        } else if (compact && viewNavigation.activeFocus) {
            atSections = true;
            focusPage();
        } else if (focus && (!focus.visible || (compact && focus === contentFocusScope))) {
            focusPage();
        }
    }

    onCompactChanged: Qt.callLater(resizeNavigation)

    signal closingModal

    function show() {
        if (!DgopService.dgopAvailable) {
            log.warn("dgop is not available");
            return;
        }
        visible = true;
    }

    function hide() {
        visible = false;
        processContextMenu.dismiss();
    }

    function toggle() {
        if (!DgopService.dgopAvailable) {
            log.warn("dgop is not available");
            return;
        }
        visible = !visible;
    }

    function focusOrToggle() {
        if (!DgopService.dgopAvailable) {
            log.warn("dgop is not available");
            return;
        }
        if (!visible) {
            show();
            return;
        }
        const modalTitle = I18n.tr("System Monitor", "sysmon window title");
        for (const toplevel of Toplevels.toplevels.values) {
            if (toplevel.title !== "System Monitor" && toplevel.title !== modalTitle)
                continue;
            if (toplevel.activated) {
                hide();
                return;
            }
            toplevel.activate();
            return;
        }
        hide();
        show();
    }

    function nextTab() {
        openPage((currentTab + 1) % sections.length);
    }

    function previousTab() {
        openPage((currentTab + sections.length - 1) % sections.length);
    }

    objectName: "processListModal"
    title: I18n.tr("System Monitor", "sysmon window title")
    minimumSize: Qt.size(Math.min(Math.round(Theme.fontSizeMedium * 48), Screen.width), Math.min(Math.round(Theme.fontSizeMedium * 34), Screen.height))
    implicitWidth: Math.round(Theme.fontSizeMedium * 91)
    implicitHeight: ProcessListMetrics.windowHeight
    visible: false

    Ref {
        service: DgopService
        // Device histories keep filling while the window is open, whichever page is shown.
        modules: ["cpu", "memory", "network", "disk", "system", "gpu", "disk-rate", "net-rate"]
        active: processListModal.visible
    }

    // Held for the whole window, so drive cards survive tab switches and the SMART report is not read again.
    Ref {
        service: DriveService
        active: processListModal.visible
    }

    onClosed: hide()

    onCurrentTabChanged: {
        [processesTabLoader, performanceTabLoader, disksTabLoader, systemTabLoader][currentTab].item?.scrollToTop();
        if (visible && currentTab === 0 && searchField.visible && !viewNavigation.activeFocus)
            searchField.forceActiveFocus();
    }

    onVisibleChanged: {
        if (!visible) {
            DgopService.lock();
            processContextMenu.dismiss();
            columnPicker.dismiss();
            closingModal();
            searchText = "";
            expandedPid = "";
            processPage?.reset();
        } else {
            atSections = compact && currentTab === 0;
            Qt.callLater(() => {
                if (!visible || overlayOpen)
                    return;
                if (compact || currentTab === 0)
                    focusPage();
                else
                    contentFocusScope.forceActiveFocus();
            });
        }
    }

    ProcessContextMenu {
        id: processContextMenu
        parentFocusItem: contentFocusScope
    }

    FocusScope {
        id: contentFocusScope

        LayoutMirroring.enabled: I18n.isRtl
        LayoutMirroring.childrenInherit: true

        anchors.fill: parent
        focus: true

        Keys.onPressed: event => {
            if (processListModal.overlayOpen || !processListModal.visible)
                return;
            if (!mainColumn.visible) {
                if (event.key === Qt.Key_Escape) {
                    processListModal.hide();
                    event.accepted = true;
                }
                return;
            }
            const back = event.key === Qt.Key_Back || (event.key === Qt.Key_Backspace && !searchField.getActiveFocus() && event.modifiers === Qt.NoModifier);
            if (back && !event.isAutoRepeat && processListModal.goBack()) {
                event.accepted = true;
                return;
            }

            switch (event.key) {
            case Qt.Key_1:
            case Qt.Key_2:
            case Qt.Key_3:
            case Qt.Key_4:
                if (searchField.getActiveFocus() || event.modifiers & (Qt.AltModifier | Qt.ControlModifier | Qt.MetaModifier))
                    return;
                processListModal.openPage(event.key - Qt.Key_1);
                event.accepted = true;
                return;
            case Qt.Key_Escape:
                processListModal.hide();
                event.accepted = true;
                return;
            case Qt.Key_F:
                if (event.modifiers & Qt.ControlModifier) {
                    processListModal.openPage(0);
                    event.accepted = true;
                    return;
                }
                break;
            }

            if (processesTabLoader.visible && !backButton.activeFocus)
                processListModal.processPage?.handleKey(event);
        }

        Shortcut {
            sequence: "Alt+Left"
            autoRepeat: false
            enabled: processListModal.visible && mainColumn.visible && processListModal.compact && !processListModal.sectionsVisible && !processListModal.overlayOpen
            onActivated: processListModal.goBack()
        }

        ColumnLayout {
            anchors.fill: parent
            spacing: 0
            visible: !DgopService.dgopAvailable
            enabled: visible

            AlpeWindowHeader {
                Layout.fillWidth: true
                controls: windowControls
                onCloseRequested: processListModal.hide()
            }

            AlpeFlickable {
                Layout.fillHeight: true
                Layout.fillWidth: true
                contentWidth: width
                contentHeight: Math.max(height, warning.height + Theme.windowInset * 2)
                clip: true

                Rectangle {
                    id: warning
                    anchors.centerIn: parent
                    width: Math.max(0, Math.min(Math.max(400, Theme.fontSizeMedium * 26), parent.width - Theme.windowInset * 2))
                    height: Math.max(200, message.implicitHeight + Theme.spacingL * 2)
                    radius: Theme.cornerRadius
                    color: Theme.errorHover
                    border.color: Theme.error
                    border.width: Theme.outlineWidthFocused

                    Column {
                        id: message
                        width: Math.max(0, parent.width - Theme.spacingL * 2)
                        anchors.centerIn: parent
                        spacing: Theme.spacingL

                        AlpeIcon {
                            name: "error"
                            size: 48
                            color: Theme.error
                            anchors.horizontalCenter: parent.horizontalCenter
                        }

                        StyledText {
                            width: parent.width
                            text: I18n.tr("System Monitor Unavailable")
                            font.pixelSize: Theme.fontSizeLarge
                            font.weight: Theme.fontWeightMedium
                            color: Theme.error
                            horizontalAlignment: Text.AlignHCenter
                            wrapMode: Text.Wrap
                            elide: Text.ElideNone
                        }

                        StyledText {
                            width: parent.width
                            text: I18n.tr("%1 not available", "%1 is a tool or environment variable name").arg("ALPE_SOCKET")
                            font.pixelSize: Theme.fontSizeMedium
                            color: Theme.surfaceText
                            horizontalAlignment: Text.AlignHCenter
                            wrapMode: Text.Wrap
                            elide: Text.ElideNone
                        }
                    }
                }
            }
        }

        ColumnLayout {
            id: mainColumn
            anchors.fill: parent
            spacing: 0
            visible: DgopService.dgopAvailable
            enabled: visible && !columnPicker.shown

            Connections {
                target: DgopService
                enabled: processListModal.visible

                function onDgopAvailableChanged() {
                    if (DgopService.dgopAvailable) {
                        Qt.callLater(processListModal.focusPage);
                    } else {
                        columnPicker.dismiss();
                        processContextMenu.dismiss();
                        contentFocusScope.forceActiveFocus();
                    }
                }
            }

            Item {
                Layout.fillWidth: true
                id: titleBar
                readonly property bool stacked: narrowTitle.visible && !header.compositorDecorated
                                                && pageName.implicitWidth + Theme.windowInset + header.buttonsReserve
                                                   + (backButton.visible ? Theme.minimumTouchTargetSize + Theme.spacingS : 0) > width
                readonly property real rowHeight: narrowTitle.visible ? narrowTitle.implicitHeight + Theme.spacingM : 0
                implicitHeight: stacked ? header.implicitHeight + rowHeight : Math.max(header.implicitHeight, rowHeight)

                AlpeWindowHeader {
                    id: header
                    width: parent.width
                    height: titleBar.stacked ? implicitHeight : parent.height
                    controls: windowControls
                    title: processListModal.compact ? "" : I18n.tr("System Monitor")
                    onCloseRequested: processListModal.hide()
                }

                RowLayout {
                    id: narrowTitle
                    visible: processListModal.compact && (!header.compositorDecorated || !processListModal.sectionsVisible)
                    anchors.left: parent.left
                    anchors.leftMargin: Theme.windowInset
                    anchors.right: parent.right
                    anchors.rightMargin: header.compositorDecorated || titleBar.stacked ? Theme.windowInset : header.buttonsReserve
                    y: (parent.height - height + (titleBar.stacked ? header.height : 0)) / 2
                    spacing: Theme.spacingS

                    AlpeIconButton {
                        id: backButton
                        visible: !processListModal.sectionsVisible
                        KeyNavigation.tab: searchField.visible ? searchField : null
                        Layout.preferredWidth: Theme.minimumTouchTargetSize
                        Layout.preferredHeight: Theme.minimumTouchTargetSize
                        iconName: I18n.isRtl ? "arrow_forward" : "arrow_back"
                        Accessible.name: I18n.tr("Back")
                        onClicked: processListModal.goBack()
                    }

                    StyledText {
                        id: pageName
                        Layout.fillWidth: true
                        Layout.minimumWidth: 0
                        text: processListModal.sectionsVisible ? I18n.tr("System Monitor") : tools.countInTitle && countText.text ? countText.text : processListModal.sections[processListModal.currentTab].text
                        font.pixelSize: Theme.fontSizeLarge
                        font.weight: Theme.fontWeightMedium
                        color: Theme.surfaceText
                        wrapMode: Text.Wrap
                        maximumLineCount: 2
                    }
                }
            }

            AlpeFlickable {
                id: sectionList
                Layout.fillWidth: true
                Layout.fillHeight: true
                Layout.leftMargin: Theme.windowInset
                Layout.rightMargin: Theme.windowInset
                Layout.bottomMargin: Theme.windowInset
                visible: processListModal.sectionsVisible
                contentHeight: sectionColumn.implicitHeight
                contentWidth: width
                clip: true

                function focusIndex(index) {
                    const target = sectionItems.itemAt(Math.max(0, Math.min(index, sectionItems.count - 1)));
                    if (target?.visible)
                        target.forceActiveFocus(Qt.TabFocusReason);
                }

                function reveal() {
                    for (let i = 0; i < sectionItems.count; ++i) {
                        const row = sectionItems.itemAt(i);
                        if (row?.activeFocus) {
                            stopMomentum();
                            revealRange(row.y, row.y + row.height);
                        }
                    }
                }

                onHeightChanged: Qt.callLater(reveal)
                Keys.onPressed: event => {
                    if (event.key === Qt.Key_Home || event.key === Qt.Key_End) {
                        focusIndex(event.key === Qt.Key_Home ? 0 : sectionItems.count - 1);
                        event.accepted = true;
                    }
                }

                Column {
                    id: sectionColumn
                    width: sectionList.width
                    spacing: Theme.groupedListGap

                    Repeater {
                        id: sectionItems
                        model: processListModal.sections

                        AlpeListItem {
                            id: section
                            required property int index
                            required property var modelData

                            width: sectionColumn.width
                            implicitHeight: Math.max(Theme.listItemHeight, sectionName.implicitHeight + Theme.spacingL * 2)
                            firstInGroup: index === 0
                            lastInGroup: index === sectionItems.count - 1
                            isSelected: processListModal.currentTab === index
                            Accessible.name: modelData.text
                            onActiveFocusChanged: if (activeFocus) sectionList.reveal()
                            onClicked: processListModal.openPage(index)
                            Keys.onDownPressed: sectionList.focusIndex(index + 1)
                            Keys.onUpPressed: sectionList.focusIndex(index - 1)

                            FocusRing {
                                visible: section.visualFocus
                                anchors.margins: Theme.spacingXXS
                                z: 2
                            }

                            RowLayout {
                                anchors.fill: parent
                                anchors.leftMargin: Theme.spacingL
                                anchors.rightMargin: Theme.spacingL
                                spacing: Theme.spacingM

                                AlpeIcon {
                                    name: section.modelData.icon
                                    color: section.contentColor
                                    size: Theme.iconSize
                                }

                                StyledText {
                                    id: sectionName
                                    Layout.fillWidth: true
                                    Layout.minimumWidth: 0
                                    text: section.modelData.text
                                    font.pixelSize: Theme.fontSizeMedium
                                    color: section.contentColor
                                    wrapMode: Text.Wrap
                                    elide: Text.ElideNone
                                }

                                AlpeIcon {
                                    name: I18n.isRtl ? "chevron_left" : "chevron_right"
                                    color: section.contentColor
                                    size: Theme.iconSize
                                }
                            }
                        }
                    }
                }
            }

            RowLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                visible: !processListModal.sectionsVisible
                spacing: 0

                AlpeNavigationBar {
                    id: viewNavigation
                    visible: !processListModal.compact
                    Layout.preferredWidth: processListModal.railWidth
                    Layout.preferredHeight: implicitHeight
                    Layout.alignment: Qt.AlignTop
                    orientation: Qt.Vertical
                    evenlySpaced: false
                    spacing: Theme.spacingM
                    nextFocusTarget: processListModal.currentTab === 0 ? searchField : null
                    model: processListModal.sections
                    currentIndex: processListModal.currentTab
                    onActivated: index => processListModal.currentTab = index
                }

                ColumnLayout {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    Layout.leftMargin: processListModal.compact ? Theme.windowInset : Theme.spacingS
                    Layout.rightMargin: Theme.windowInset
                    Layout.bottomMargin: Theme.windowInset
                    spacing: Theme.spacingM

                    GridLayout {
                        id: tools
                        Layout.fillWidth: true
                        visible: processListModal.currentTab === 0
                        readonly property bool stacked: width < processFilterGroup.singleRowWidth + 180 + Theme.fontSizeMedium * 18
                        // In einer kurzen Ansicht bleiben Tabellenkopf und mindestens eine Zeile erreichbar.
                        readonly property bool countInTitle: processListModal.compact && stacked && processListModal.currentTab === 0
                        readonly property bool wrapFilters: stacked && !countInTitle && width < processFilterGroup.singleRowWidth + countText.implicitWidth + Theme.spacingM
                        columns: stacked ? 4 : 5
                        columnSpacing: Theme.spacingM
                        rowSpacing: Theme.spacingS

                        AlpeSearchField {
                            id: searchField
                            Layout.row: 0
                            Layout.column: 0
                            Layout.columnSpan: tools.stacked ? 2 : 1
                            Layout.fillWidth: true
                            Layout.minimumWidth: 0
                            Layout.maximumWidth: Theme.fontSizeMedium * 30
                            placeholderText: I18n.tr("Search processes...", "process search placeholder")
                            text: processListModal.searchText
                            onTextChanged: processListModal.searchText = text
                            ignoreUpDownKeys: true
                            keyForwardTargets: [contentFocusScope]
                            KeyNavigation.backtab: !visible ? null : processListModal.compact ? backButton : viewNavigation
                            onInputFocusedChanged: {
                                if (inputFocused)
                                    processListModal.processPage?.clearSelection();
                            }
                        }

                        AlpeFlickable {
                            id: filters
                            Layout.row: tools.stacked ? 1 : 0
                            Layout.column: tools.stacked ? 0 : 1
                            Layout.columnSpan: tools.stacked ? (tools.countInTitle || tools.wrapFilters ? 4 : 3) : 1
                            Layout.preferredWidth: Math.min(processFilterGroup.singleRowWidth, tools.width)
                            Layout.minimumWidth: 0
                            Layout.fillWidth: tools.stacked
                            Layout.preferredHeight: contentHeight + (interactive ? Theme.scrollbarThickness + Theme.scrollbarGap : 0)
                            readonly property bool singleLine: contentFocusScope.height < 480
                            readonly property Item activeControl: Window.activeFocusItem
                            clip: true
                            horizontal: true
                            interactive: singleLine && contentWidth > width
                            contentWidth: singleLine ? Math.max(width, Math.ceil(processFilterGroup.singleRowWidth)) : width
                            contentHeight: processFilterGroup.implicitHeight
                            fadeEdges: false

                            function reveal() {
                                const target = activeControl;
                                if (!visible || !interactive || !target?.visible || target.parent !== processFilterGroup)
                                    return;
                                stopMomentum();
                                const start = target.mapToItem(contentItem, 0, 0).x;
                                const end = start + target.width;
                                contentX = Math.max(0, Math.min(contentWidth - width, Math.min(start, Math.max(contentX, end - width))));
                            }

                            onActiveControlChanged: Qt.callLater(reveal)
                            onContentWidthChanged: Qt.callLater(reveal)
                            onWidthChanged: Qt.callLater(reveal)

                            ProcessFilterChips {
                                id: processFilterGroup
                                width: filters.contentWidth
                                chipHeight: tools.stacked ? Math.max(44, Theme.fontSizeMedium * 1.6) : Theme.buttonHeightXS
                                onCurrentIndexChanged: Qt.callLater(filters.reveal)
                            }
                        }

                        StyledText {
                            id: countText
                            visible: !tools.countInTitle
                            Layout.row: tools.wrapFilters ? 2 : tools.stacked ? 1 : 0
                            Layout.column: tools.wrapFilters ? 0 : tools.stacked ? 3 : 2
                            Layout.columnSpan: tools.wrapFilters ? 4 : 1
                            Layout.fillWidth: true
                            Layout.minimumWidth: 0
                            horizontalAlignment: Text.AlignRight
                            text: processListModal.processPage?.processCountText ?? ""
                            font.pixelSize: Theme.fontSizeSmall
                            color: Theme.surfaceVariantText
                        }

                        AlpeIconButton {
                            id: lockButton
                            Layout.preferredWidth: Theme.minimumTouchTargetSize
                            Layout.preferredHeight: Theme.minimumTouchTargetSize
                            Layout.row: 0
                            Layout.column: tools.stacked ? 2 : 3
                            readonly property bool busy: DgopService.unlocking || DgopService.unlockLoading
                            iconName: busy ? "" : DgopService.unlocked ? "lock_open" : "lock"
                            variant: DgopService.unlocked ? "tonal" : "standard"
                            enabled: !DgopService.unlocking
                            tooltipText: DgopService.unlocked ? I18n.tr("Lock") : I18n.tr("Unlock")
                            onClicked: DgopService.unlocked ? DgopService.lock() : DgopService.unlock()

                            AlpeSpinner {
                                anchors.centerIn: parent
                                size: Theme.iconSizeSmall
                                visible: lockButton.busy
                            }
                        }

                        AlpeIconButton {
                            Layout.row: 0
                            Layout.column: tools.stacked ? 3 : 4
                            Layout.preferredWidth: Theme.minimumTouchTargetSize
                            Layout.preferredHeight: Theme.minimumTouchTargetSize
                            iconName: "view_column"
                            tooltipText: I18n.tr("Columns")
                            onClicked: columnPicker.present()
                        }
                    }

                    Item {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        clip: true
                        readonly property bool isFloatingWindowSurface: true

                        Loader {
                            id: processesTabLoader
                            anchors.fill: parent
                            active: processListModal.visible
                            visible: processListModal.currentTab === 0
                            sourceComponent: ProcessesView {
                                fullList: true
                                searchText: processListModal.searchText
                                expandedPid: processListModal.expandedPid
                                contextMenu: processContextMenu
                                columns: processListModal.processColumns
                                onExpandedPidChanged: processListModal.expandedPid = expandedPid
                            }
                        }

                        Loader {
                            id: performanceTabLoader
                            anchors.fill: parent
                            active: processListModal.visible
                            visible: processListModal.currentTab === 1
                            sourceComponent: PerformanceView {
                                compact: processListModal.compact
                                backTarget: backButton
                            }
                        }

                        Loader {
                            id: disksTabLoader
                            anchors.fill: parent
                            active: processListModal.visible
                            visible: processListModal.currentTab === 2
                            sourceComponent: DisksView {}
                        }

                        Loader {
                            id: systemTabLoader
                            anchors.fill: parent
                            active: processListModal.visible
                            visible: processListModal.currentTab === 3
                            sourceComponent: SystemView {}
                        }
                    }
                }
            }
        }

        ColumnPickerSheet {
            id: columnPicker
            backdrop: mainColumn
            columns: processListModal.processColumns
            onColumnsEdited: cols => processListModal.processColumns = cols
            onDismissed: if (searchField.visible) searchField.forceActiveFocus()
        }
    }

    FloatingWindowControls {
        id: windowControls
        targetWindow: processListModal
    }
}
