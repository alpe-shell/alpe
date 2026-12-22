pragma ComponentBehavior: Bound

import QtQuick
import Quickshell
import qs.Common
import qs.Services
import qs.Alpe.Widgets
import qs.Widgets
import qs.Alpe.Dash
import "../../../Common/DateOnly.js" as DateOnly

// The overview in one column, for panels too narrow for two (about 375 px). Clock and weather come
// first, then a calendar entry that opens the month view, then the remaining cards, and the
// measurements last, as bars across the full width. Only cards placed in the overview are shown.
FocusScope {
    id: root

    property bool live: true
    property bool interactive: true
    property var transientSurfaceTracker: null
    property bool monthOpen: false

    signal cardClicked(string cardId)
    signal cardFocusChanged(string id)
    signal navFocusRequested(bool backwards)
    signal detailRequested(var eventData)
    signal editorRequested(var eventData, var initialDate)

    readonly property var placedIds: DashRegistry.placed.map(card => card.id).filter(id => DashRegistry.isCardAvailable(id))
    readonly property var leading: ["clock", "weather", "calendar"].filter(id => placedIds.includes(id))
    readonly property var trailing: ["sysmon"].filter(id => placedIds.includes(id))
    readonly property var order: leading.concat(placedIds.filter(id => !leading.includes(id) && !trailing.includes(id)), trailing)
    readonly property bool blocksTabNavigation: focusTargets.some(target => target.activeFocus && target.blocksTabNavigation === true)
    readonly property var focusTargets: {
        const targets = [];
        for (let i = 0; i < slots.count; i++) {
            const target = root.focusOf(slots.itemAt(i));
            if (target?.visible && target.enabled)
                targets.push(target);
        }
        return targets;
    }

    implicitHeight: column.implicitHeight

    function targetFor(id) {
        const index = order.indexOf(id);
        return index < 0 ? null : focusOf(slots.itemAt(index));
    }

    function heightFor(id, card) {
        switch (id) {
        case "clock":
        case "sysmon":
            return DashMetrics.heightForRows(1);
        case "weather":
            return Math.max(DashMetrics.heightForRows(1), card?.implicitHeight ?? 0);
        case "calendar":
            return monthOpen ? Math.max(DashMetrics.heightForRows(3), card?.touchHeight ?? 0) : Theme.minimumTouchTargetSize * 2;
        }
        return DashMetrics.heightForRows(Math.min(2, DashRegistry.defaultSize(id)?.h ?? 1));
    }

    // Like DashCardSlot.inject: cards differ in what they take, so they are set by name.
    function inject(card, id) {
        if (!card)
            return;
        if ("entryId" in card)
            card.entryId = id;
        if (id === "weather" && "singleColumn" in card)
            card.singleColumn = true;
        if ("transientSurfaceTracker" in card)
            card.transientSurfaceTracker = Qt.binding(() => root.transientSurfaceTracker);
        if ("live" in card)
            card.live = Qt.binding(() => root.live);
        if ("interactive" in card)
            card.interactive = Qt.binding(() => root.interactive);
        const entry = DashRegistry.entry(id);
        if (!entry?.isPlugin)
            return;
        if ("pluginId" in card)
            card.pluginId = entry.pluginId;
        if ("pluginService" in card)
            card.pluginService = PluginService;
        if ("popoutService" in card)
            card.popoutService = PopoutService;
    }

    function focusOf(card) {
        return card && "focusTarget" in card ? card.focusTarget : null;
    }

    function opensTab(card) {
        return card?.opensTab !== false;
    }

    // Same rule as CalendarOverviewCard.getWeekNumber, so entry and month view agree.
    function weekStartJs() {
        if (SettingsData.firstDayOfWeek >= 7 || SettingsData.firstDayOfWeek < 0)
            return Qt.locale().firstDayOfWeek % 7;
        return SettingsData.firstDayOfWeek % 7;
    }

    function weekNumber(date) {
        const day = DateOnly.fromDate(date);
        const weekStart = day.addDays(-((day.dayOfWeek() - weekStartJs() + 7) % 7));
        const iso = weekStartJs() === 1;
        const target = weekStart.addDays(iso ? 3 : 6);
        const first = DateOnly.of(target.year, 0, iso ? 4 : 1);
        const firstStart = first.addDays(-((first.dayOfWeek() - weekStartJs() + 7) % 7));
        return Math.floor(firstStart.daysUntil(weekStart) / 7) + 1;
    }

    SystemClock {
        id: clock
        precision: SystemClock.Minutes
    }

    Column {
        id: column

        width: parent.width
        spacing: DashMetrics.gridGap

        Repeater {
            id: slots

            model: root.order

            Item {
                id: slot

                required property string modelData
                readonly property bool isCalendar: modelData === "calendar"
                readonly property Item focusTarget: isCalendar && !root.monthOpen ? entry : root.focusOf(loader.item)

                readonly property bool focused: focusTarget?.activeFocus ?? false
                onFocusedChanged: {
                    if (focused)
                        root.cardFocusChanged(modelData);
                }

                width: column.width
                height: isCalendar ? entry.height + (root.monthOpen ? loader.height + DashMetrics.gridGap : 0) : loader.height

                Card {
                    id: entry

                    width: parent.width
                    height: Math.max(Theme.minimumTouchTargetSize * 2, labels.implicitHeight + Theme.spacingS * 2)
                    visible: slot.isCalendar
                    clickable: true
                    interactive: root.interactive
                    Accessible.role: Accessible.Button
                    Accessible.name: monthText.text + ", " + weekText.text
                    onClicked: {
                        if (root.monthOpen)
                            entry.forceActiveFocus(Qt.OtherFocusReason);
                        root.monthOpen = !root.monthOpen;
                        if (root.monthOpen && entry.activeFocus)
                            slot.focusTarget?.forceActiveFocus(Qt.TabFocusReason);
                    }

                    Row {
                        anchors.left: parent.left
                        anchors.right: chevron.left
                        anchors.verticalCenter: parent.verticalCenter
                        anchors.leftMargin: Theme.spacingL
                        spacing: Theme.spacingM

                        AlpeIcon {
                            id: calendarIcon
                            anchors.verticalCenter: parent.verticalCenter
                            name: "calendar_month"
                            size: Theme.iconSize
                            color: Theme.surfaceText
                        }

                        Column {
                            id: labels
                            width: Math.max(0, parent.width - calendarIcon.width - parent.spacing)
                            anchors.verticalCenter: parent.verticalCenter
                            spacing: Theme.spacingXS

                            StyledText {
                                id: monthText
                                width: parent.width
                                wrapMode: Text.Wrap
                                text: clock.date.toLocaleDateString(I18n.locale(), "MMMM yyyy")
                                color: Theme.surfaceText
                                font.pixelSize: Theme.fontSizeLarge
                                font.weight: Theme.fontWeightBold
                            }

                            StyledText {
                                id: weekText
                                width: parent.width
                                wrapMode: Text.Wrap
                                text: {
                                    const day = I18n.locale().dayName(clock.date.getDay(), Locale.LongFormat);
                                    return SettingsData.showWeekNumber ? I18n.tr("%1, %2").arg(day).arg(I18n.tr("Week") + " " + root.weekNumber(clock.date)) : day;
                                }
                                color: Theme.onSurfaceVariant
                                font.pixelSize: Theme.fontSizeMedium
                            }
                        }
                    }

                    AlpeIcon {
                        id: chevron
                        anchors.right: parent.right
                        anchors.rightMargin: Theme.spacingL
                        anchors.verticalCenter: parent.verticalCenter
                        name: root.monthOpen ? "expand_more" : "chevron_right"
                        size: Theme.iconSize
                        color: Theme.surfaceText
                    }
                }

                Loader {
                    id: loader

                    width: parent.width
                    y: slot.isCalendar ? entry.height + DashMetrics.gridGap : 0
                    height: root.heightFor(slot.modelData, item)
                    // Cards load only while the single column is shown; the grid holds its own.
                    active: root.visible && (!slot.isCalendar || root.monthOpen)
                    sourceComponent: DashRegistry.cardComponentFor(slot.modelData)
                    onLoaded: root.inject(item, slot.modelData)
                }

                Connections {
                    target: loader.item
                    ignoreUnknownSignals: true

                    function onClicked() {
                        if (root.opensTab(loader.item))
                            root.cardClicked(slot.modelData);
                    }

                    function onNavFocusRequested() {
                        root.navFocusRequested(false);
                    }

                    function onDetailRequested(eventData) {
                        root.detailRequested(eventData);
                    }

                    function onEditorRequested(eventData, initialDate) {
                        root.editorRequested(eventData, initialDate);
                    }
                }
            }
        }
    }
}
