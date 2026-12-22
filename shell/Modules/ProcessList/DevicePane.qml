pragma ComponentBehavior: Bound

import QtQuick
import qs.Common
import qs.Services
import qs.Widgets
import qs.Alpe.Widgets
import qs.Modules.Settings.Widgets

AlpeFlickable {
    id: root
    clip: true

    property string title: ""
    property string titleTooltip: ""
    property string subtitle: ""
    property string subtitle2: ""
    property bool showChart: true
    // Content that replaces the chart matches this, so the stats below do not move when switching.
    readonly property real chartCardHeight: chartCard.implicitHeight
    property string chartLabel: ""
    property string chartValue: ""
    property string chartSecondaryLabel: ""
    property string chartSecondaryValue: ""
    property var values: []
    property var secondaryValues: []
    property real maximum: 0
    property string maximumText: ""
    // Entries: { label, value, tooltip, advanced }; advanced ones show only when expanded.
    property var leftStats: []
    property var rightStats: []
    default property alias content: slot.data
    property alias headerActions: headerActionsRow.data
    property alias topContent: topSlot.data

    // Rows that had a value keep their place, as "—", so the grid doesn't jump.
    property bool loaded: true
    property var seenLabels: ({})

    readonly property Item focusedControl: Window.activeFocusItem

    // Die Softwaredarstellung von Shape übermalt sonst beim Scrollen die Fensterleiste.
    layer.enabled: GraphicsInfo.api === GraphicsInfo.Software && contentHeight > height

    // Aufeinanderfolgende Ausschnitte sollen eine Diagrammzeile gemeinsam zeigen.
    function pageStep() {
        const space = Math.max(1, height - revealInsetTop - revealInsetBottom);
        const overlap = Math.max(Theme.listItemHeight, Theme.fontSizeSmall * 2 + Theme.spacingXL + Theme.spacingL);
        return Math.max(1, Math.floor(space - Math.min(overlap, space / 2)));
    }

    function scrollKey(event) {
        if (!visible || !enabled || height <= 0 || (event.modifiers & ~Qt.KeypadModifier) !== Qt.NoModifier)
            return;
        if (event.key !== Qt.Key_PageUp && event.key !== Qt.Key_PageDown && event.key !== Qt.Key_Home && event.key !== Qt.Key_End)
            return;

        // Das Fenster hat beim Tastendruck unter Umständen bereits die neue
        // Höhe, sein Inhalt aber noch die alte. Nur die Tasten merken.
        const host = Window.window;
        if (reading.activeFocus && (reading.pendingKeys.length || (host && host.height !== host.contentItem.height))) {
            stopMomentum();
            reading.pendingKeys.push(event.key);
            Qt.callLater(applyPendingKeys);
            event.accepted = true;
            return;
        }
        if (reading.activeFocus)
            restoreReading();
        if (movePage(event.key))
            event.accepted = true;
    }

    function applyPendingKeys() {
        const host = Window.window;
        if (host && host.height !== host.contentItem.height)
            return;
        const keys = reading.pendingKeys;
        reading.pendingKeys = [];
        if (!visible || !enabled || height <= 0 || !reading.activeFocus || !keys.length)
            return;

        restoreReading();
        for (const key of keys)
            movePage(key);
    }

    function movePage(key) {
        if (contentHeight <= height) {
            // Auch bei vorübergehend kurzer Ansicht darf Pos1 die Lesestelle zurücksetzen.
            if (reading.activeFocus && reading.offset > 0 && key === Qt.Key_Home) {
                reading.offset = 0;
                return true;
            }
            return false;
        }
        const end = originY + contentHeight - height;
        let target;
        switch (key) {
        case Qt.Key_PageUp:
            target = contentY - pageStep();
            break;
        case Qt.Key_PageDown:
            target = contentY + pageStep();
            break;
        case Qt.Key_Home:
            target = originY;
            break;
        case Qt.Key_End:
            target = end;
            break;
        default:
            return false;
        }

        // Der Schalter am alten Ort darf ausser Sicht keine Eingabe mehr annehmen.
        stopMomentum();
        const next = Math.max(originY, Math.min(target, end));
        // Ein bereits erreichtes Ende bei vorübergehend kurzem Inhalt
        // darf die Lesestelle nicht löschen. Pos1 und Ende gelten ausdrücklich.
        if (reading.activeFocus && key === Qt.Key_PageDown && contentY === next && reading.offset > next - originY)
            return true;
        reading.forceActiveFocus(Qt.ShortcutFocusReason);
        contentY = next;
        reading.offset = contentY - originY;
        return true;
    }

    // Beim Wegrollen darf eine verdeckte Taste keine Aktion mehr auslösen.
    function followScroll() {
        if (reading.pendingKeys.length)
            reading.pendingKeys = [];
        if (!visible)
            return;
        if (!reading.activeFocus) {
            const target = focusedControl;
            if (!target?.activeFocus || target === root)
                return;
            let owner = target.parent;
            while (owner && owner !== contentItem)
                owner = owner.parent;
            if (!owner)
                return;
            const y = target.mapToItem(root, 0, 0).y;
            if (y >= 0 && y + target.height <= height)
                return;
            reading.forceActiveFocus(Qt.OtherFocusReason);
        }
        reading.offset = contentY - originY;
    }

    function restoreReading() {
        if (visible && reading.activeFocus && !moving && !isMomentumActive && !verticalScrollBar.pressed)
            contentY = originY + Math.max(0, Math.min(reading.offset, contentHeight - height));
    }

    onVisibleChanged: {
        if (!visible)
            reading.pendingKeys = [];
    }
    onWheelScrolled: followScroll()
    onContentYChanged: {
        if (dragging || flicking || verticalScrollBar?.pressed)
            followScroll();
    }
    Keys.onPressed: event => scrollKey(event)

    Item {
        id: reading
        parent: root
        anchors.fill: parent
        z: 1.5
        activeFocusOnTab: root.contentHeight > root.height && !advancedHeader.visible && headerActionsRow.implicitWidth <= 0
        Accessible.role: Accessible.Pane
        Accessible.name: root.title
        Accessible.focusable: true

        // Ein kurz niedrigerer Inhalt bei einer Messlücke begrenzt contentY.
        // Solange hier gelesen wird, gilt weiterhin der gewählte Ausschnitt.
        property real offset: 0
        property var pendingKeys: []
        onActiveFocusChanged: {
            pendingKeys = [];
            offset = activeFocus ? root.contentY - root.originY : 0;
        }

        Connections {
            target: root.Window.window
            function onHeightChanged() {
                if (reading.pendingKeys.length)
                    Qt.callLater(root.applyPendingKeys);
            }
        }

        Connections {
            target: root.Window.contentItem
            function onHeightChanged() {
                if (reading.pendingKeys.length)
                    Qt.callLater(root.applyPendingKeys);
            }
        }

        // Vom Lesebereich aus führt Tab zu den Werten, Umschalt+Tab zur Diagrammwahl.
        Keys.onPressed: event => {
            if (event.modifiers & ~Qt.ShiftModifier)
                return;
            const reverse = event.key === Qt.Key_Backtab || (event.key === Qt.Key_Tab && (event.modifiers & Qt.ShiftModifier));
            if (reverse && headerActionsRow.implicitWidth > 0) {
                headerActionsRow.nextItemInFocusChain(true).forceActiveFocus(Qt.BacktabFocusReason);
                event.accepted = true;
            } else if (!reverse && event.key === Qt.Key_Tab && advancedHeader.visible && advancedHeader.enabled) {
                advancedHeader.nextItemInFocusChain(true).forceActiveFocus(Qt.TabFocusReason);
                event.accepted = true;
            }
        }

        FocusRing {
            anchors.margins: 0
            radius: Theme.cornerRadiusS
        }
    }

    // Bei Messlücken darf die ausgeblendete Diagrammwahl keine Eingabe mehr erhalten.
    function releaseChoice(choice) {
        if (visible && !choice.visible && choice.activeFocus)
            reading.forceActiveFocus(Qt.OtherFocusReason);
    }

    function revealControl() {
        const target = focusedControl;
        if (!visible || !target?.visible || !target.activeFocus || target === root)
            return;
        for (let p = target.parent; p; p = p.parent) {
            if (p !== contentItem)
                continue;
            const bounds = target.mapToItem(contentItem, Qt.rect(0, 0, target.width, target.height));
            stopMomentum();
            revealRange(bounds.y, bounds.y + bounds.height);
            return;
        }
    }

    onFocusedControlChanged: {
        pendingToggle = false;
        Qt.callLater(revealControl);
    }
    onWidthChanged: Qt.callLater(revealControl)
    onHeightChanged: {
        if (reading.activeFocus)
            Qt.callLater(restoreReading);
        else
            Qt.callLater(revealControl);
    }

    // Die Höhe der erweiterten Werte steht erst nach dem nächsten Layout fest.
    property bool pendingToggle: false
    onContentHeightChanged: {
        if (pendingToggle)
            Qt.callLater(revealAdvanced);
        else if (reading.activeFocus)
            Qt.callLater(restoreReading);
        else if (!moving && !isMomentumActive)
            Qt.callLater(revealControl);
    }

    function revealAdvanced() {
        if (!pendingToggle)
            return;
        pendingToggle = false;
        if (!visible || !advancedHeader.visible)
            return;
        stopMomentum();
        const end = advancedGrid.visible ? advancedGrid : advancedHeader;
        revealRange(advancedHeader.y, end.y + end.height);
    }

    function separateActions(available, actions) {
        return actions > 0 && available < actions + Theme.spacingL + Theme.fontSizeMedium * 10;
    }

    function hasValue(s) {
        return s.value !== null && s.value !== undefined && s.value !== "";
    }

    function present(list, advanced) {
        return (list ?? []).filter(s => s && (s.advanced === true) === advanced && (!loaded || hasValue(s) || seenLabels[s.label])).map(s => hasValue(s) ? s : Object.assign({}, s, {
                value: "—",
                loading: !loaded
            }));
    }

    function rememberLabels() {
        const seen = Object.assign({}, seenLabels);
        let added = false;
        for (const s of leftStats.concat(rightStats)) {
            if (s && hasValue(s) && !seen[s.label]) {
                seen[s.label] = true;
                added = true;
            }
        }
        if (added)
            seenLabels = seen;
    }

    onTitleChanged: seenLabels = {}
    onLeftStatsChanged: rememberLabels()
    onRightStatsChanged: rememberLabels()

    contentWidth: width
    contentHeight: body.implicitHeight

    Column {
        id: body
        width: root.width
        spacing: Theme.spacingL

        Item {
            width: parent.width
            id: head
            readonly property bool stacked: root.separateActions(width, headerActionsRow.implicitWidth)
            height: stacked ? titleColumn.implicitHeight + Theme.spacingS + headerActionsRow.implicitHeight : Math.max(titleColumn.implicitHeight, headerActionsRow.implicitHeight)

            Column {
                id: titleColumn
                width: parent.width - (!head.stacked && headerActionsRow.implicitWidth > 0 ? headerActionsRow.implicitWidth + Theme.spacingL : 0)

                StyledText {
                    id: titleText
                    width: parent.width
                    text: root.title
                    font.pixelSize: Theme.fontSizeXXLarge
                    color: Theme.surfaceText
                    elide: Text.ElideRight
                    maximumLineCount: 2
                    wrapMode: Text.Wrap

                    MouseArea {
                        id: titleHover
                        anchors.fill: parent
                        enabled: root.titleTooltip !== ""
                        hoverEnabled: true
                        acceptedButtons: Qt.NoButton
                    }

                    AlpeTooltipHost {
                        text: root.titleTooltip
                        target: titleText
                        hoverArea: titleHover
                    }
                }

                StyledText {
                    visible: text !== ""
                    width: parent.width
                    text: root.subtitle
                    font.pixelSize: Theme.fontSizeMedium
                    color: Theme.surfaceVariantText
                    wrapMode: Text.Wrap
                    maximumLineCount: 2
                    elide: Text.ElideRight
                }

                StyledText {
                    visible: text !== ""
                    width: parent.width
                    text: root.subtitle2
                    font.pixelSize: Theme.fontSizeMedium
                    color: Theme.surfaceVariantText
                    wrapMode: Text.Wrap
                    maximumLineCount: 2
                    elide: Text.ElideRight
                }
            }

            Row {
                id: headerActionsRow
                anchors.right: parent.right
                y: head.stacked ? titleColumn.height + Theme.spacingS : 0
                spacing: Theme.spacingS
            }
        }

        Column {
            id: topSlot
            width: parent.width
            visible: children.length > 0
        }

        ChartCard {
            id: chartCard
            visible: root.showChart
            width: parent.width
            chartHeight: Theme.listItemHeight * 4
            label: root.chartLabel
            valueText: root.chartValue
            secondaryLabel: root.chartSecondaryLabel
            secondaryValueText: root.chartSecondaryValue
            values: root.values
            secondaryValues: root.secondaryValues
            maximum: root.maximum
            maximumText: root.maximumText
            historyLength: DgopService.historySize
        }

        Column {
            id: slot
            width: parent.width
            spacing: Theme.spacingL
            visible: children.length > 0
        }

        StatGrid {
            leftGroup: root.present(root.leftStats, false)
            rightGroup: root.present(root.rightStats, false)
        }

        CollapsibleHeader {
            id: advancedHeader
            visible: advancedGrid.hasStats
            text: I18n.tr("Advanced")
            collapsed: !ProcessListMetrics.showAdvanced
            onToggled: {
                root.pendingToggle = true;
                ProcessListMetrics.showAdvanced = !ProcessListMetrics.showAdvanced;
            }
        }

        StatGrid {
            id: advancedGrid
            leftGroup: root.present(root.leftStats, true)
            rightGroup: root.present(root.rightStats, true)
            visible: hasStats && ProcessListMetrics.showAdvanced
        }
    }

    component StatGrid: Grid {
        id: statGrid

        property var leftGroup: []
        property var rightGroup: []
        readonly property bool hasStats: leftGroup.length + rightGroup.length > 0
        readonly property real cellWidth: columns === 2 ? (width - columnSpacing) / 2 : width

        width: parent.width
        columns: width >= Math.max(Theme.navigationRailWidth * 6, Theme.fontSizeMedium * 42) ? 2 : 1
        columnSpacing: Theme.spacingL
        rowSpacing: Theme.spacingL

        StatGroup {
            width: statGrid.cellWidth
            stats: statGrid.leftGroup
        }

        StatGroup {
            width: statGrid.cellWidth
            stats: statGrid.rightGroup
        }
    }

    component StatGroup: SettingsGroup {
        id: group

        property var stats: []

        visible: stats.length > 0
        customPaddingV: 0
        customPaddingH: Theme.spacingL

        Repeater {
            model: group.stats.length

            StatRow {
                required property int index
                readonly property var stat: group.stats[index] ?? ({})

                allowWrap: true
                label: stat.label ?? ""
                value: String(stat.value ?? "")
                tooltip: stat.tooltip ?? ""
                loading: stat.loading ?? false
            }
        }
    }
}
