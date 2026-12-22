pragma ComponentBehavior: Bound

import QtQuick
import qs.Common
import qs.Widgets
import qs.Alpe.Widgets
import qs.Modules.Settings.Widgets

FocusScope {
    id: root

    property var model: []
    property string currentKey: ""
    property int historyLength: 0
    property int hiddenCount: 0
    property bool showHidden: false
    property bool focusOnly: false

    signal selected(string key)
    signal showHiddenToggled

    // Virtual devices sit below the toggle, so the toggle stays where it was clicked.
    readonly property var shownEntries: (model ?? []).filter(e => !e.hidden)
    readonly property var hiddenEntries: (model ?? []).filter(e => e.hidden)

    function controlAt(index) {
        const row = index < shownEntries.length ? entries.itemAt(index) : hiddenRows.itemAt(index - shownEntries.length);
        return (row as DeviceEntry)?.control ?? null;
    }

    function focusAt(index) {
        const target = controlAt(index);
        if (!target?.visible || !target.enabled)
            return false;
        target.forceActiveFocus(Qt.TabFocusReason);
        return target.activeFocus;
    }

    function focusSelection() {
        const items = shownEntries.concat(hiddenEntries);
        return items.length > 0 && focusAt(Math.max(0, items.findIndex(e => e.key === currentKey)));
    }

    // Beim Umsortieren können dieselben Zeilen inzwischen andere Geräte anzeigen.
    property string focusedKey: ""

    function restoreRow() {
        if (!visible || !enabled || !activeFocus || !focusedKey || toggle.activeFocus)
            return;
        const items = shownEntries.concat(hiddenEntries);
        const index = items.findIndex(e => e.key === focusedKey);
        if (index < 0)
            focusSelection();
        else if (!controlAt(index)?.activeFocus)
            focusAt(index);
    }

    onModelChanged: if (activeFocus) Qt.callLater(restoreRow)
    onActiveFocusChanged: if (!activeFocus) focusedKey = ""

    function reveal(target: Item) {
        if (!target?.visible || !target.activeFocus || flick.height <= 0)
            return;
        const top = target.mapToItem(flick.contentItem, 0, 0).y;
        flick.stopMomentum();
        flick.revealRange(top, top + target.height);
    }

    function revealFocus() {
        if (!activeFocus)
            return;
        if (toggle.activeFocus) {
            reveal(toggle);
            return;
        }
        for (let i = 0; i < shownEntries.length + hiddenEntries.length; ++i) {
            const target = controlAt(i);
            if (target?.activeFocus) {
                reveal(target);
                return;
            }
        }
    }

    onHeightChanged: Qt.callLater(revealFocus)
    onWidthChanged: Qt.callLater(revealFocus)

    function move(step) {
        const items = shownEntries.concat(hiddenEntries);
        if (!items.length)
            return;
        // Nach Tab kann der Tastaturfokus bereits mehrere Zeilen von der Auswahl entfernt sein.
        const focused = items.findIndex((_, index) => controlAt(index)?.activeFocus);
        const current = focused < 0 ? items.findIndex(e => e.key === currentKey) : focused;
        const adjacent = Math.max(0, Math.min(items.length - 1, current < 0 ? 0 : current + step));
        const next = toggle.activeFocus ? shownEntries.length - (step < 0 ? 1 : 0) : adjacent;
        if (next < items.length && next >= 0 && focusAt(next) && !root.focusOnly)
            root.selected(items[next].key);
    }

    Keys.onUpPressed: event => {
        root.move(-1);
        event.accepted = true;
    }
    Keys.onDownPressed: event => {
        root.move(1);
        event.accepted = true;
    }

    component DeviceEntry: Column {
        required property AlpeListItem control
    }

    component Rows: Repeater {
        id: rows

        required property var items

        model: rows.items.length

        DeviceEntry {
            id: entry
            control: item

            required property int index
            readonly property var modelData: rows.items[index] ?? ({})
            readonly property string deviceKey: modelData.key ?? ""
            onDeviceKeyChanged: claimFocus()
            function claimFocus() {
                if (root.activeFocus && root.focusedKey && root.focusedKey === deviceKey && item.visible && item.enabled && !item.activeFocus) {
                    item.forceActiveFocus(Qt.TabFocusReason);
                    Qt.callLater(root.revealFocus);
                }
            }

            Component.onCompleted: claimFocus()
            readonly property bool newGroup: !modelData.hidden && (index === 0 || (modelData.group ?? "") !== (rows.items[index - 1]?.group ?? ""))
            readonly property bool lastInGroup: index === rows.items.length - 1 || (modelData.group ?? "") !== (rows.items[index + 1]?.group ?? "")

            width: column.width

            SettingsSectionLabel {
                visible: entry.newGroup
                width: parent.width
                topGap: entry.index === 0 ? 0 : Theme.spacingL
                text: entry.modelData.group ?? ""
            }

            AlpeListItem {
                id: item
                width: parent.width
                readonly property bool stackChart: width < Theme.fontSizeMedium * 10 + Theme.iconButtonSize * 1.6 + Theme.spacingM * 6
                implicitHeight: Math.max(Theme.listItemHeight, labels.implicitHeight + Theme.spacingM + (stackChart ? spark.height + Theme.spacingXS : 0))
                onActiveFocusChanged: {
                    if (activeFocus) {
                        root.focusedKey = entry.modelData.key ?? "";
                        root.reveal(item);
                    }
                }
                onHeightChanged: if (activeFocus) Qt.callLater(root.revealFocus)
                isSelected: entry.modelData.key === root.currentKey
                firstInGroup: entry.newGroup || entry.index === 0
                lastInGroup: entry.lastInGroup
                Accessible.name: entry.modelData.name + ", " + (entry.modelData.value ?? "")
                onClicked: root.selected(entry.modelData.key)

                FocusRing {
                    visible: item.visualFocus
                    anchors.margins: Theme.spacingXXS
                    z: 2
                }

                Item {
                    anchors.fill: parent
                    anchors.leftMargin: Theme.spacingL
                    anchors.rightMargin: Theme.spacingM

                    DeviceIcon {
                        id: deviceIcon
                        anchors.left: parent.left
                        anchors.verticalCenter: parent.verticalCenter
                        name: entry.modelData.icon ?? ""
                        color: item.isSelected ? item.contentColor : item.supportingContentColor
                    }

                    Column {
                        id: labels
                        anchors.left: deviceIcon.right
                        anchors.leftMargin: Theme.spacingM
                        anchors.right: item.stackChart ? parent.right : spark.left
                        anchors.rightMargin: item.stackChart ? 0 : Theme.spacingM
                        anchors.verticalCenter: parent.verticalCenter
                        anchors.verticalCenterOffset: item.stackChart ? -(spark.height + Theme.spacingXS) / 2 : 0

                        StyledText {
                            width: parent.width
                            text: entry.modelData.name ?? ""
                            wrapMode: Text.Wrap
                            color: item.contentColor
                            font.pixelSize: Theme.fontSizeMedium
                            font.weight: Theme.fontWeightMedium
                            elide: Text.ElideRight
                            maximumLineCount: 2
                        }

                        StyledText {
                            id: valueLabel
                            width: parent.width
                            text: entry.modelData.value ?? ""
                            color: item.supportingContentColor
                            font.pixelSize: Theme.fontSizeSmall
                            wrapMode: Text.Wrap
                            maximumLineCount: 2
                            elide: Text.ElideRight

                            MouseArea {
                                id: valueHover
                                anchors.fill: parent
                                enabled: (entry.modelData.valueTooltip ?? "") !== ""
                                hoverEnabled: true
                                acceptedButtons: Qt.NoButton
                                cursorShape: Qt.PointingHandCursor
                            }

                            AlpeTooltipHost {
                                text: entry.modelData.valueTooltip ?? ""
                                target: valueLabel
                                hoverArea: valueHover
                            }
                        }
                    }

                    MetricChart {
                        id: spark
                        anchors.right: parent.right
                        y: item.stackChart ? labels.y + labels.height + Theme.spacingXS : Math.round((parent.height - height) / 2)
                        width: item.stackChart ? labels.width : Theme.iconButtonSize * 1.6
                        height: Theme.iconButtonSize * 0.7
                        compact: true
                        values: entry.modelData.values ?? []
                        secondaryValues: entry.modelData.secondaryValues ?? []
                        color: item.isSelected ? item.contentColor : Theme.primary
                        secondaryColor: item.isSelected ? item.supportingContentColor : Theme.tertiary
                        maximum: entry.modelData.maximum ?? 0
                        historyLength: root.historyLength
                    }
                }
            }
        }
    }

    AlpeFlickable {
        id: flick
        clip: true
        anchors.fill: parent
        contentWidth: width
        contentHeight: column.implicitHeight
        // In der Softwaredarstellung zeichnen Kurven und Gerätesymbole
        // sonst über den Ausschnitt hinaus in die Fensterleiste.
        layer.enabled: GraphicsInfo.api === GraphicsInfo.Software && contentHeight > height

        Column {
            id: column
            width: flick.width
            spacing: Theme.groupedListGap
            // Beim Neuaufbau übernehmen die Zeilen den Fokus, bevor die Spalte
            // ihre endgültigen Positionen kennt. Nur das aktuelle Ziel nachführen.
            onPositioningComplete: if (root.activeFocus) Qt.callLater(root.revealFocus)

            Rows {
                id: entries
                items: root.shownEntries
            }

            AlpeButton {
                id: toggle
                visible: root.hiddenCount > 0
                maximumWidth: column.width
                wrapText: true
                buttonHeight: Math.max(44, Theme.buttonHeightS)
                onActiveFocusChanged: {
                    if (activeFocus) {
                        root.focusedKey = "";
                        root.reveal(toggle);
                    }
                }
                text: root.showHidden ? I18n.tr("Hide") : I18n.tr("Show virtual devices")
                variant: "text"
                onClicked: root.showHiddenToggled()
            }

            Rows {
                id: hiddenRows
                items: root.hiddenEntries
            }
        }
    }
}
