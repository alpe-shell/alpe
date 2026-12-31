pragma ComponentBehavior: Bound

import QtQuick
import Quickshell
import qs.Common
import qs.Services
import qs.Alpe.Widgets
import qs.Widgets
import qs.Alpe.Dash
import "../../../Common/DateOnly.js" as DateOnly
import "../../../Common/HtmlSanitize.js" as HtmlSanitize

Card {
    id: root

    // Beide Loader aktivieren die Karte erst nach dem Laden, auch beim asynchronen Raster.
    property bool live: false
    property bool showEventDetails: false
    property date selectedDate: systemClock.date
    property var selectedDateEvents: []
    readonly property bool hasEvents: selectedDateEvents && selectedDateEvents.length > 0
    readonly property bool canCreate: CalendarService.canCreateEvents
    property var calendarMemory: null

    function restoreCalendar(memory) {
        if (!memory.drafts)
            memory.drafts = {};
        if (!memory.edits)
            memory.edits = {};
        if (memory.selectedDate) {
            selectedDate = memory.selectedDate;
            calendarGrid.selectedDate = selectedDate;
        }
        if (memory.displayDate) {
            const previous = calendarGrid.displayDate;
            const changed = previous.getFullYear() !== memory.displayDate.getFullYear() || previous.getMonth() !== memory.displayDate.getMonth();
            calendarGrid.displayDate = memory.displayDate;
            if (changed)
                Qt.callLater(loadEventsForMonth);
        }
        calendarMemory = memory;
        restoreDraft();
        showEventDetails = memory.details ?? false;
    }

    // Beim Blättern bekommt dieselbe Zelle ein anderes Datum. Ausserhalb der Karte
    // das Ziel behalten (undefined), bei einem anderen Ziel in der Karte löschen (null).
    // Beim Bearbeiten gibt die deaktivierte Tageszelle den Fokus kurz an die Karte ab.
    readonly property Item cursorItem: activeFocus && visible && live && interactive ? Window.activeFocusItem : null
    readonly property var cursorDate: cursorItem ? cursorDay(cursorItem) : undefined
    function cursorDay(item) {
        return item?.parent === calendarGrid && "dayDate" in item ? item.dayDate : null;
    }

    onCursorDateChanged: {
        if (cursorDate === undefined || !calendarMemory)
            return;
        calendarMemory.focusDate = cursorDate;
        if (cursorDate)
            calendarMemory.monthOpen = true;
    }

    function restoreDayFocus(open = false) {
        const date = calendarMemory?.focusDate;
        if (showEventDetails || !date || !calendarGrid.focusDay(date))
            return false;
        if (open) {
            selectDay(date);
            showEventDetails = true;
        }
        return true;
    }

    function restoreDraft() {
        if (calendarMemory)
            taskInput.text = calendarMemory.drafts[Qt.formatDate(selectedDate, "yyyy-MM-dd")] ?? "";
    }

    property int eventsRevision: 0

    signal navFocusRequested
    signal detailRequested(var eventData)
    signal editorRequested(var eventData, var initialDate)

    focusTarget: root
    blocksTabNavigation: showEventDetails
    // Qt erlaubt das Abmelden aus der Tab-Reihenfolge erst nach dem Fokuswechsel.
    activeFocusOnTab: interactive || Window.activeFocusItem === root

    entryId: "calendar"
    pad: Theme.spacingS

    readonly property real minimumDaySize: 44
    readonly property real minimumDayHeight: Math.ceil(dayMetrics.height) + Theme.spacingXS * 3
    readonly property real monthChrome: pad * 2 + duxWarning.height + header.anchors.topMargin + header.monthHeight + body.anchors.topMargin + calendarGrid.weekdayRowHeight
    readonly property real touchHeight: monthChrome + calendarGrid.rows * (Math.max(minimumDaySize, minimumDayHeight) + calendarGrid.cellGap)
    // Das Raster braucht die Mindestmasse unabhängig von der gerade zugewiesenen Breite.
    implicitHeight: touchHeight
    implicitWidth: pad * 2 + calendarGrid.minimumWidth(SettingsData.showWeekNumber)
    // Pfeiltasten auf der Karte ändern die Auswahl, im Tagesraster zunächst nur den Fokus.
    readonly property Item revealTarget: {
        const target = Window.activeFocusItem;
        return target === root || target === header ? calendarGrid.selectedCell ?? header : target;
    }

    FontMetrics {
        id: dayMetrics
        font.family: Theme.fontFamily
        font.pixelSize: Theme.fontSizeMedium
        font.weight: Theme.fontWeightBold
    }

    FontMetrics {
        id: weekdayMetrics
        font.family: Theme.fontFamily
        font.pixelSize: Theme.fontSizeSmall
        font.weight: Theme.fontWeightMedium
    }

    function weekStartQt() {
        if (SettingsData.firstDayOfWeek >= 7 || SettingsData.firstDayOfWeek < 0)
            return Qt.locale().firstDayOfWeek;
        return SettingsData.firstDayOfWeek;
    }

    function weekStartJs() {
        return weekStartQt() % 7;
    }

    function startOfWeek(dateOnly) {
        const diff = (dateOnly.dayOfWeek() - weekStartJs() + 7) % 7;
        return dateOnly.addDays(-diff);
    }

    function endOfWeek(dateOnly) {
        const add = (weekStartJs() + 6 - dateOnly.dayOfWeek() + 7) % 7;
        return dateOnly.addDays(add);
    }

    function getWeekNumber(dateObj) {
        const weekStartDay = startOfWeek(DateOnly.fromDate(dateObj));
        const isoWeeks = weekStartJs() === 1;
        const yearTarget = weekStartDay.addDays(isoWeeks ? 3 : 6);
        const week1Start = startOfWeek(DateOnly.of(yearTarget.year, 0, isoWeeks ? 4 : 1));
        const diffDays = week1Start.daysUntil(weekStartDay);
        return Math.floor(diffDays / 7) + 1;
    }

    function eventColorsFor(date) {
        if (!CalendarService.calendarAvailable || !CalendarService.hasEventsForDate(date))
            return [];
        return CalendarService.getEventsForDate(date).map(event => event.color?.length ? event.color : Theme.primary);
    }

    function updateSelectedDateEvents() {
        const events = CalendarService.calendarAvailable ? CalendarService.getEventsForDate(selectedDate) : [];
        if (JSON.stringify(events) === JSON.stringify(selectedDateEvents))
            return;
        selectedDateEvents = events;
    }

    readonly property bool canLoadMonth: live && visible && enabled && width > 0 && CalendarService.calendarAvailable

    // Erst nach der Übergabe durch die Loader steht fest, welche Ansicht aktiv ist.
    onCanLoadMonthChanged: {
        if (canLoadMonth)
            Qt.callLater(loadEventsForMonth);
    }

    function loadEventsForMonth() {
        if (!canLoadMonth)
            return;
        const year = calendarGrid.displayDate.getFullYear();
        const month = calendarGrid.displayDate.getMonth();
        const startDate = startOfWeek(DateOnly.firstOfMonth(year, month)).addDays(-7);
        const endDate = endOfWeek(DateOnly.lastOfMonth(year, month)).addDays(7);
        CalendarService.loadEvents(startDate.toDate(), endDate.toDate());
    }

    function goToToday() {
        const now = systemClock.date;
        selectDay(now);
        displayMonth(now);
    }

    function selectDay(dayDate) {
        calendarGrid.selectedDate = dayDate;
        root.selectedDate = dayDate;
        if (calendarMemory) {
            calendarMemory.selectedDate = new Date(dayDate.getTime());
            calendarMemory.displayDate = new Date(calendarGrid.displayDate.getTime());
            calendarMemory.monthOpen = true;
        }
        restoreDraft();
    }

    function displayMonth(date) {
        calendarGrid.displayDate = date;
        if (calendarMemory) {
            calendarMemory.displayDate = new Date(date.getTime());
            calendarMemory.monthOpen = true;
        }
        loadEventsForMonth();
    }

    function moveSelection(days) {
        const moved = DateOnly.fromDate(calendarGrid.selectedDate).addDays(days);
        const d = moved.toDate();
        selectDay(d);
        if (moved.month === calendarGrid.displayDate.getMonth() && moved.year === calendarGrid.displayDate.getFullYear())
            return;
        displayMonth(d);
    }

    function shiftMonth(delta) {
        displayMonth(DateOnly.fromDate(calendarGrid.displayDate).addMonths(delta).toDate());
    }

    function openEditor(eventData) {
        root.editorRequested(eventData, root.selectedDate);
    }

    function closeEventDetails() {
        // Die Karte ist ein FocusScope. Ihr Kopf bleibt auch beim Wechsel sichtbar.
        header.forceActiveFocus(Qt.OtherFocusReason);
        showEventDetails = false;
    }

    function handleKeyEvent(event) {
        if (!interactive)
            return false;
        if (showEventDetails) {
            if (event.key !== Qt.Key_Escape)
                return false;
            closeEventDetails();
            return true;
        }
        switch (event.key) {
        case Qt.Key_Left:
        case Qt.Key_H:
            moveSelection(I18n.isRtl ? 1 : -1);
            return true;
        case Qt.Key_Right:
        case Qt.Key_L:
            moveSelection(I18n.isRtl ? -1 : 1);
            return true;
        case Qt.Key_Up:
        case Qt.Key_K:
            moveSelection(-7);
            return true;
        case Qt.Key_Down:
        case Qt.Key_J:
            moveSelection(7);
            return true;
        case Qt.Key_PageUp:
            shiftMonth(-1);
            return true;
        case Qt.Key_PageDown:
            shiftMonth(1);
            return true;
        case Qt.Key_T:
            goToToday();
            return true;
        case Qt.Key_Return:
        case Qt.Key_Enter:
        case Qt.Key_Space:
            selectDay(calendarGrid.selectedDate);
            showEventDetails = true;
            return true;
        }
        return false;
    }

    onSelectedDateChanged: updateSelectedDateEvents()

    onShowEventDetailsChanged: {
        if (calendarMemory) {
            // Beim Wiederherstellen nur das lokale Fokusziel setzen. Die Navigation bleibt beim Aufrufer.
            if (calendarMemory.details === showEventDetails) {
                if (showEventDetails)
                    taskInput.focus = true;
                else
                    header.focus = true;
                return;
            }
            calendarMemory.details = showEventDetails;
        }
        if (showEventDetails) {
            taskInput.forceActiveFocus();
            return;
        }
        navFocusRequested();
    }

    Component.onCompleted: updateSelectedDateEvents()

    Connections {
        target: CalendarService

        function onEventsByDateChanged() {
            root.eventsRevision++;
            root.updateSelectedDateEvents();
        }

        function onCalendarAvailableChanged() {
            root.updateSelectedDateEvents();
        }
    }

    Rectangle {
        id: duxWarning

        readonly property bool showWarning: CalendarService.duxNeedsLaunch ?? false

        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        visible: showWarning
        height: showWarning ? Math.max(Theme.buttonHeightXS, warningRow.implicitHeight) + Theme.spacingXS * 2 : 0
        radius: Theme.cornerRadiusS
        color: Theme.foregroundColor(Theme.chipSurface, Theme.isFloatingWindow(root))

        Row {
            id: warningRow
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.verticalCenter: parent.verticalCenter
            anchors.leftMargin: Theme.spacingS
            anchors.rightMargin: Theme.spacingS
            spacing: Theme.spacingS

            AlpeIcon {
                name: "warning"
                size: Theme.iconSizeSmall
                color: Theme.warning
                anchors.verticalCenter: parent.verticalCenter
            }

            StyledText {
                width: parent.width - Theme.iconSizeSmall - Theme.spacingS - (launchButton.visible ? launchButton.width + Theme.spacingS : 0)
                anchors.verticalCenter: parent.verticalCenter
                text: CalendarService.duxBinaryExists ? I18n.tr("Dux Calendar isn't running") : I18n.tr("Dux Calendar isn't installed")
                font.pixelSize: Theme.fontSizeSmall
                color: Theme.surfaceText
                wrapMode: Text.Wrap
            }

            AlpeButton {
                id: launchButton
                anchors.verticalCenter: parent.verticalCenter
                visible: CalendarService.duxBinaryExists
                text: I18n.tr("Launch")
                buttonHeight: Theme.buttonHeightXS
                onClicked: CalendarService.launchDuxCalendar()
            }
        }
    }

    Item {
        id: header

        readonly property bool weekInHeader: SettingsData.showWeekNumber && !calendarGrid.showWeekNumbers
        readonly property bool separateTitle: weekInHeader || width < DashMetrics.monthNavSize * 4 + Theme.fontSizeLarge * 5
        readonly property real monthHeight: separateTitle ? monthTitle.implicitHeight + Theme.spacingXS + DashMetrics.monthNavSize : Math.max(DashMetrics.monthNavSize, monthTitle.implicitHeight)
        readonly property real buttonY: separateTitle ? height - DashMetrics.monthNavSize : (height - DashMetrics.monthNavSize) / 2

        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: duxWarning.bottom
        anchors.topMargin: duxWarning.visible ? Theme.spacingS : 0
        height: root.showEventDetails ? Math.max(DashMetrics.monthNavSize, detailTitle.implicitHeight) : monthHeight

        Item {
            anchors.fill: parent
            visible: !root.showEventDetails

            NavButton {
                anchors.left: parent.left
                y: header.buttonY
                iconName: I18n.isRtl ? "chevron_right" : "chevron_left"
                iconColor: Theme.onSurfaceVariant
                Accessible.name: I18n.tr("Previous")
                onClicked: root.shiftMonth(-1)
            }

            StyledText {
                id: monthTitle
                anchors.horizontalCenter: parent.horizontalCenter
                y: header.separateTitle ? 0 : (parent.height - height) / 2
                width: header.separateTitle ? parent.width : parent.width - DashMetrics.monthNavSize * 4
                wrapMode: Text.Wrap
                text: calendarGrid.displayDate.toLocaleDateString(I18n.locale(), "MMMM yyyy")
                font.pixelSize: Theme.fontSizeLarge
                font.weight: Theme.fontWeightMedium
                color: Theme.surfaceText
                horizontalAlignment: Text.AlignHCenter
                elide: Text.ElideRight
            }

            // Ohne Platz für die Spalte gilt die Woche am Tastaturfokus,
            // sonst die Auswahl oder der Bereich der sechs sichtbaren Wochen.
            StyledText {
                anchors.left: parent.left
                anchors.leftMargin: DashMetrics.monthNavSize
                anchors.right: parent.right
                anchors.rightMargin: DashMetrics.monthNavSize * 2
                horizontalAlignment: Text.AlignHCenter
                y: header.buttonY + (DashMetrics.monthNavSize - height) / 2
                visible: header.weekInHeader
                text: {
                    if (!visible)
                        return "";
                    const prefix = calendarGrid.weekColumnLabel + " ";
                    if (root.cursorDate)
                        return prefix + root.getWeekNumber(root.cursorDate);
                    if (calendarGrid.selectedCell)
                        return prefix + root.getWeekNumber(root.selectedDate);
                    const last = (calendarGrid.rows - 1) * calendarGrid.columns;
                    return prefix + root.getWeekNumber(calendarGrid.dateAt(0)) + "–" + root.getWeekNumber(calendarGrid.dateAt(last));
                }
                font.pixelSize: Theme.fontSizeSmall
                color: Theme.onSurfaceVariant
            }

            Row {
                anchors.right: parent.right
                y: header.buttonY

                NavButton {
                    readonly property bool isToday: {
                        const now = systemClock.date;
                        const disp = calendarGrid.displayDate;
                        const sel = calendarGrid.selectedDate;
                        return disp.getFullYear() === now.getFullYear() && disp.getMonth() === now.getMonth() && sel.toDateString() === now.toDateString();
                    }

                    iconName: "today"
                    enabled: !isToday
                    Accessible.name: I18n.tr("Today")
                    onClicked: root.goToToday()
                }

                NavButton {
                    iconName: I18n.isRtl ? "chevron_left" : "chevron_right"
                    iconColor: Theme.onSurfaceVariant
                    Accessible.name: I18n.tr("Next")
                    onClicked: root.shiftMonth(1)
                }
            }
        }

        Item {
            anchors.fill: parent
            visible: root.showEventDetails

            NavButton {
                id: backButton
                anchors.left: parent.left
                iconName: I18n.isRtl ? "arrow_forward" : "arrow_back"
                KeyNavigation.backtab: taskInput
                onClicked: root.closeEventDetails()
            }

            StyledText {
                id: detailTitle
                anchors.centerIn: parent
                width: parent.width - DashMetrics.monthNavSize * 2 - Theme.spacingS * 2
                text: {
                    const dateStr = root.selectedDate.toLocaleDateString(I18n.locale(), I18n.dayMonthFormat());
                    if (!root.hasEvents)
                        return dateStr;
                    const count = root.selectedDateEvents.length;
                    const eventCount = count === 1 ? I18n.tr("1 task", "task count next to a date") : I18n.tr("%1 tasks", "task count next to a date, %1 is the number of tasks").arg(count);
                    return dateStr + " • " + eventCount;
                }
                font.pixelSize: Theme.fontSizeMedium
                font.weight: Theme.fontWeightMedium
                color: Theme.surfaceText
                horizontalAlignment: Text.AlignHCenter
                elide: Text.ElideRight
            }

            NavButton {
                anchors.right: parent.right
                iconName: "add"
                visible: root.canCreate
                Accessible.name: I18n.tr("New event")
                onClicked: root.openEditor(null)
            }
        }
    }

    Item {
        id: body

        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: header.bottom
        anchors.topMargin: Theme.spacingS
        anchors.bottom: parent.bottom

        AlpeMonthGrid {
            id: calendarGrid

            anchors.fill: parent
            // Zuerst den seitlichen Innenrand nutzen, dann die KW in den Kopf verschieben.
            anchors.leftMargin: Math.max(-root.pad, Math.min(0, (parent.width - minimumWidth(showWeekNumbers)) / 2))
            anchors.rightMargin: anchors.leftMargin
            // Tage als Pillen (Referenz 0.19 S. 26); AlpeMonthGrid begrenzt auf die halbe Zellhöhe.
            cellRadius: Number.MAX_VALUE
            visible: !root.showEventDetails
            displayDate: systemClock.date
            selectedDate: systemClock.date
            today: systemClock.date
            firstDayOfWeek: root.weekStartJs()
            dayNames: {
                const days = [];
                const qtFirst = root.weekStartQt();
                // «Mo», «Di» … ohne Abkürzungspunkt (Referenz 0.19 S. 26)
                for (let i = 0; i < 7; ++i)
                    days.push(I18n.locale().dayName(((qtFirst - 1 + i) % 7) + 1, Locale.ShortFormat).replace(/\.$/, ""));
                return days;
            }
            // advanceWidth() allein bindet die Berechnung nicht an einen Schriftwechsel.
            readonly property real dayWidth: {
                const dayFont = dayMetrics.font;
                const weekdayFont = weekdayMetrics.font;
                return Math.ceil(Math.max(root.minimumDaySize, dayMetrics.advanceWidth("88"), ...weekdayLabels.map(label => weekdayMetrics.advanceWidth(label))));
            }
            readonly property real weekWidth: {
                const weekdayFont = weekdayMetrics.font;
                return Math.ceil(Math.max(weekdayMetrics.advanceWidth(weekColumnLabel), weekdayMetrics.advanceWidth("88"))) + Theme.spacingXXS;
            }
            function minimumWidth(withWeeks) {
                // Eine Fuge von 1 px zwischen den Spalten.
                return columns * dayWidth + columns - 1 + (withWeeks ? weekWidth + 1 : 0);
            }
            showWeekNumbers: SettingsData.showWeekNumber && root.width >= minimumWidth(true) + Theme.spacingXXS * 2
            highlightWeekends: root.options.weekends === true
            readonly property real remainingSpace: width - columns * dayWidth
            weekdayRowHeight: Math.max(Theme.iconSizeMedium, Math.ceil(weekdayMetrics.height))
            weekColumnWidth: Math.max(weekWidth, Math.min(DashMetrics.weekColumnWidth, remainingSpace - columns * Theme.spacingXXS))
            cellGap: {
                const gap = showWeekNumbers ? (remainingSpace - weekColumnWidth) / columns : remainingSpace / (columns - 1);
                return Math.min(Theme.spacingXS, Math.max(0, Math.floor(gap)));
            }
            weekNumberFor: date => root.getWeekNumber(date)
            weekColumnLabel: I18n.tr("Wk", "Calendar column header over the week numbers")
            dotColorsFor: date => root.eventColorsFor(date)
            revision: root.eventsRevision
            interactive: root.interactive
            onDayClicked: date => {
                root.forceActiveFocus(Qt.MouseFocusReason);
                root.selectDay(date);
                root.showEventDetails = true;
            }
        }

        Column {
            anchors.fill: parent
            visible: root.showEventDetails
            enabled: visible
            spacing: Theme.spacingS

            AlpeFlickable {
                id: flickableArea
                showScrollBar: false
                width: parent.width
                height: parent.height - taskInput.height - parent.spacing
                clip: true
                contentWidth: width
                contentHeight: listViewContainer.height
                interactive: listViewContainer.draggedItem === null

                Item {
                    id: listViewContainer

                    property var draggedItem: null
                    property bool orderChanged: false

                    width: parent.width
                    height: 0

                    function sortedItems() {
                        const items = [];
                        for (let i = 0; i < repeater.count; i++) {
                            const item = repeater.itemAt(i);
                            if (item)
                                items.push(item);
                        }
                        items.sort((a, b) => a.visualIndex - b.visualIndex);
                        return items;
                    }

                    function resetAndLayout() {
                        for (let i = 0; i < repeater.count; i++) {
                            const item = repeater.itemAt(i);
                            if (!item)
                                continue;
                            item.visualIndex = i;
                            item.isDragging = false;
                            item.restoreEdit();
                        }
                        updateLayout();
                    }

                    function updateLayout() {
                        const items = sortedItems();
                        let currentY = 0;
                        for (let i = 0; i < items.length; i++) {
                            if (!items[i].isDragging)
                                items[i].y = currentY;
                            currentY += items[i].height + Theme.groupedListGap;
                        }
                        listViewContainer.height = Math.max(0, currentY - Theme.groupedListGap);
                    }

                    function checkAndReorder(dragged) {
                        const items = sortedItems();
                        let swapped = false;

                        const targetY = index => {
                            let y = 0;
                            for (let i = 0; i < index; i++)
                                y += items[i].height + Theme.groupedListGap;
                            return y;
                        };

                        for (; ; ) {
                            const draggedIdx = items.indexOf(dragged);
                            if (draggedIdx < 0)
                                break;
                            let neighbour = null;
                            let neighbourIdx = -1;
                            if (draggedIdx > 0 && dragged.y < targetY(draggedIdx - 1) + items[draggedIdx - 1].height / 2)
                                neighbourIdx = draggedIdx - 1;
                            else if (draggedIdx < items.length - 1 && dragged.y + dragged.height > targetY(draggedIdx + 1) + items[draggedIdx + 1].height / 2)
                                neighbourIdx = draggedIdx + 1;
                            if (neighbourIdx < 0)
                                break;
                            neighbour = items[neighbourIdx];
                            const temp = dragged.visualIndex;
                            dragged.visualIndex = neighbour.visualIndex;
                            neighbour.visualIndex = temp;
                            items[draggedIdx] = neighbour;
                            items[neighbourIdx] = dragged;
                            listViewContainer.orderChanged = true;
                            swapped = true;
                        }

                        if (swapped)
                            updateLayout();
                    }

                    function saveNewOrder() {
                        if (!orderChanged)
                            return;
                        const orderedIds = sortedItems().map(item => item.taskId).filter(id => id.startsWith("task_")).map(id => id.replace("task_", ""));
                        if (orderedIds.length > 0)
                            CalendarService.reorderTasksForDate(root.selectedDate, orderedIds);
                        orderChanged = false;
                    }

                    // Der Loader beendet den Timer auch bei mehreren Ansichtswechseln im selben Durchlauf.
                    Timer {
                        id: layoutTimer
                        interval: 0
                        onTriggered: {
                            listViewContainer.resetAndLayout();
                            // Beim Ersetzen der bearbeiteten Zeile kann Qt den Fokus auf die Karte
                            // zurückgeben. Ein bereits gewähltes anderes Ziel bleibt unangetastet.
                            if (root.showEventDetails && root.Window.activeFocusItem === root && taskInput.visible && taskInput.enabled)
                                taskInput.forceActiveFocus(Qt.OtherFocusReason);
                        }
                    }

                    Repeater {
                        id: repeater
                        model: root.selectedDateEvents

                        onModelChanged: layoutTimer.restart()

                        delegate: EventRow {}
                    }
                }
            }

            AlpeTextField {
                id: taskInput
                width: parent.width
                height: Math.max(DashMetrics.taskInputHeight, Math.ceil(weekdayMetrics.height) + topPadding + bottomPadding)
                cornerRadius: Theme.fullRadius(width, height)
                font.pixelSize: Theme.fontSizeSmall
                leftIconName: "add_task"
                leftIconSize: Theme.iconSizeSmall
                placeholderText: I18n.tr("Add a task...", "placeholder in the new-task input field")
                hidePlaceholderOnFocus: false
                keyNavigationTab: backButton
                keyForwardTargets: [taskKeyHandler]

                onAccepted: {
                    const txt = text.trim();
                    if (txt === "")
                        return;
                    CalendarService.addTaskForDate(root.selectedDate, txt);
                    text = "";
                }

                onTextEdited: {
                    if (!root.calendarMemory)
                        return;
                    if (inputFocused)
                        root.calendarMemory.activeEdit = "";
                    const key = Qt.formatDate(root.selectedDate, "yyyy-MM-dd");
                    if (text.length)
                        root.calendarMemory.drafts[key] = text;
                    else
                        delete root.calendarMemory.drafts[key];
                }

                onFocusStateChanged: hasFocus => {
                    if (hasFocus && root.calendarMemory && listViewContainer.sortedItems().some(item => item.isEditing))
                        root.calendarMemory.activeEdit = "";
                }

                Item {
                    id: taskKeyHandler

                    Keys.onEscapePressed: event => {
                        root.closeEventDetails();
                        event.accepted = true;
                    }
                }
            }
        }
    }

    FocusRing {
        anchors.margins: -root.pad
        radius: root.radius
        visible: !root.showEventDetails && (Window.activeFocusItem === root || Window.activeFocusItem === header)
    }

    component NavButton: AlpeActionButton {
        buttonSize: DashMetrics.monthNavSize
        iconSize: DashMetrics.monthNavIconSize
        iconColor: Theme.primary
    }

    component EventRow: Rectangle {
        id: taskItem

        required property int index
        required property var modelData

        property int visualIndex: index
        property bool isDragging: false
        property bool isEditing: false

        readonly property string taskId: modelData?.id ?? ""
        readonly property string editKey: Qt.formatDate(root.selectedDate, "yyyy-MM-dd") + "/" + taskId
        readonly property bool isLocalTask: taskId.startsWith("task_")
        readonly property bool isDuxTask: taskId.startsWith("vtodo_")
        readonly property bool isTask: isLocalTask || isDuxTask
        readonly property bool completed: isTask && !!modelData?.completed
        readonly property bool canModify: isLocalTask || (isDuxTask && !!modelData && !modelData.readOnly)
        readonly property string quickUrl: {
            if (isTask || !modelData)
                return "";
            // Der Ort ist meistens keine Adresse. Alles kommt vom Absender, darum nur Adressarten wie in der Beschreibung.
            const loc = (modelData.location || "").trim();
            const place = /^https?:\/\/\S+$/i.test(loc) ? loc : /^www\.\S+$/i.test(loc) ? "https://" + loc : "";
            return HtmlSanitize.safeLink(modelData.meetingUrl) || HtmlSanitize.safeLink(place) || HtmlSanitize.safeLink(modelData.url);
        }
        readonly property color baseAccent: (isLocalTask || !modelData?.color?.length) ? Theme.primary : modelData.color
        readonly property color accentColor: completed ? Theme.withAlpha(baseAccent, Theme.stateLayerDrag) : baseAccent
        readonly property real leadingWidth: Theme.spacingM + DashMetrics.eventAccentWidth + Theme.spacingM + (isLocalTask ? DashMetrics.eventActionSize + Theme.spacingXS : 0) + (isTask ? DashMetrics.eventActionSize + Theme.spacingXS : 0)
        readonly property real trailingWidth: {
            if (canModify)
                return DashMetrics.eventActionSize * 2 + Theme.spacingXS + Theme.spacingS * 2;
            if (quickUrl !== "")
                return DashMetrics.eventActionSize + Theme.spacingS * 2;
            return Theme.spacingS;
        }

        width: parent ? parent.width : 0
        height: Math.max(DashMetrics.eventRowMinHeight, eventContent.implicitHeight + Theme.spacingS * 2)
        radius: Theme.cornerRadiusS
        color: isDragging ? Theme.withAlpha(Theme.primary, Theme.stateLayerDrag) : Theme.foregroundColor(Theme.chipSurface, Theme.isFloatingWindow(root))
        z: isDragging ? 100 : visualIndex
        activeFocusOnTab: !!modelData && !isEditing && root.interactive

        function activate() {
            if (isTask && canModify) {
                CalendarService.toggleTask(taskId);
                return;
            }
            root.detailRequested(modelData);
        }

        Keys.onPressed: event => {
            if (!activeFocusOnTab)
                return;
            switch (event.key) {
            case Qt.Key_Space:
            case Qt.Key_Return:
            case Qt.Key_Enter:
                activate();
                event.accepted = true;
                break;
            }
        }

        StateLayer {
            cornerRadius: taskItem.radius
            stateColor: taskItem.accentColor
            disabled: !taskItem.modelData || taskItem.isEditing || !root.interactive
            onClicked: taskItem.activate()
        }

        FocusRing {}

        onIndexChanged: visualIndex = index

        onYChanged: {
            if (isDragging)
                listViewContainer.checkAndReorder(taskItem);
        }

        Behavior on y {
            enabled: !taskItem.isDragging && DashMetrics.animationsEnabled
            NumberAnimation {
                duration: Theme.expressiveDurations.expressiveFastSpatial
                easing.type: Easing.BezierSpline
                easing.bezierCurve: Theme.expressiveCurves.standard
            }
        }

        Component.onCompleted: {
            visualIndex = index;
            listViewContainer.updateLayout();
        }

        onHeightChanged: listViewContainer.updateLayout()

        function restoreEdit() {
            if (visible && canModify && root.calendarMemory?.edits[editKey] !== undefined)
                isEditing = true;
        }

        onVisibleChanged: {
            if (visible)
                Qt.callLater(restoreEdit);
            else
                isEditing = false;
        }

        onIsEditingChanged: {
            if (!isEditing) {
                if (visible && root.calendarMemory) {
                    delete root.calendarMemory.edits[editKey];
                    if (root.calendarMemory.activeEdit === editKey)
                        root.calendarMemory.activeEdit = "";
                }
                return;
            }
            const draft = root.calendarMemory?.edits[editKey];
            editInput.text = draft ?? modelData?.title ?? "";
            if (draft !== undefined) {
                if (root.calendarMemory.activeEdit === editKey)
                    editInput.focus = true;
                editInput.cursorPosition = draft.length;
                return;
            }
            editInput.forceActiveFocus();
            editInput.selectAll();
        }

        function commitEdit() {
            const txt = editInput.text.trim();
            finishEdit();
            if (txt !== "" && taskItem.taskId !== "")
                CalendarService.editTask(taskItem.taskId, txt);
        }

        function finishEdit() {
            taskItem.forceActiveFocus(Qt.OtherFocusReason);
            taskItem.isEditing = false;
        }

        Rectangle {
            anchors.left: parent.left
            anchors.leftMargin: Theme.spacingM
            anchors.verticalCenter: parent.verticalCenter
            width: DashMetrics.eventAccentWidth
            height: parent.height - Theme.spacingM * 2
            radius: Theme.fullRadius(width, height)
            color: taskItem.accentColor
        }

        AlpeIcon {
            id: dragHandle
            anchors.left: parent.left
            anchors.leftMargin: Theme.spacingM + DashMetrics.eventAccentWidth + Theme.spacingM
            anchors.verticalCenter: parent.verticalCenter
            name: "drag_indicator"
            size: DashMetrics.eventActionIconSize
            color: dragMouseArea.containsMouse ? Theme.primary : Theme.onSurfaceVariant
            visible: taskItem.isLocalTask && !taskItem.isEditing

            MouseArea {
                id: dragMouseArea
                anchors.fill: parent
                anchors.margins: -Theme.spacingS
                hoverEnabled: true
                cursorShape: Qt.SizeAllCursor
                preventStealing: true
                drag.target: taskItem
                drag.axis: Drag.YAxis
                drag.minimumY: 0
                drag.maximumY: listViewContainer.height - taskItem.height

                onPressed: {
                    taskItem.isDragging = true;
                    listViewContainer.orderChanged = false;
                    listViewContainer.draggedItem = taskItem;
                }

                onReleased: {
                    taskItem.isDragging = false;
                    listViewContainer.draggedItem = null;
                    if (listViewContainer.orderChanged)
                        listViewContainer.saveNewOrder();
                    else
                        listViewContainer.updateLayout();
                }

                onCanceled: {
                    taskItem.isDragging = false;
                    listViewContainer.draggedItem = null;
                    listViewContainer.resetAndLayout();
                }
            }
        }

        AlpeActionButton {
            anchors.left: parent.left
            anchors.leftMargin: Theme.spacingM + DashMetrics.eventAccentWidth + Theme.spacingM + (taskItem.isLocalTask && !taskItem.isEditing ? DashMetrics.eventActionSize + Theme.spacingXS : 0)
            anchors.verticalCenter: parent.verticalCenter
            buttonSize: DashMetrics.eventActionSize
            iconSize: DashMetrics.eventActionIconSize
            iconName: taskItem.completed ? "check_box" : "check_box_outline_blank"
            Accessible.name: taskItem.completed ? I18n.tr("Mark incomplete") : I18n.tr("Mark complete")
            iconColor: taskItem.completed ? Theme.primary : Theme.onSurfaceVariant
            visible: taskItem.isTask
            enabled: taskItem.canModify && !taskItem.isEditing
            onClicked: CalendarService.toggleTask(taskItem.taskId)
        }

        Column {
            id: eventContent

            anchors.left: parent.left
            anchors.right: parent.right
            anchors.verticalCenter: parent.verticalCenter
            anchors.leftMargin: taskItem.leadingWidth
            anchors.rightMargin: taskItem.trailingWidth
            spacing: Theme.spacingXXS
            visible: !taskItem.isEditing

            StyledText {
                width: parent.width
                text: taskItem.modelData?.title ?? ""
                font.pixelSize: Theme.fontSizeMedium
                font.weight: Theme.fontWeightMedium
                color: taskItem.completed ? Theme.onSurfaceVariant : Theme.surfaceText
                elide: Text.ElideRight
                maximumLineCount: 1
            }

            StyledText {
                width: parent.width
                text: {
                    const data = taskItem.modelData;
                    if (!data)
                        return "";
                    const cal = data.calendar?.length ? " · " + data.calendar : "";
                    if (data.allDay)
                        return I18n.tr("All day", "calendar task with no specific time") + cal;
                    if (!data.start || !data.end)
                        return "";
                    const timeFormat = SettingsData.use24HourClock ? "HH:mm" : "h:mm AP";
                    const startTime = Qt.formatTime(data.start, timeFormat);
                    if (data.start.getTime() !== data.end.getTime())
                        return startTime + " – " + Qt.formatTime(data.end, timeFormat) + cal;
                    return startTime + cal;
                }
                font.pixelSize: Theme.fontSizeSmall
                color: Theme.onSurfaceVariant
                visible: text !== "" && !taskItem.isLocalTask
            }
        }

        AlpeTextField {
            id: editInput
            onFocusStateChanged: hasFocus => {
                if (hasFocus && taskItem.isEditing && root.calendarMemory)
                    root.calendarMemory.activeEdit = taskItem.editKey;
            }
            onTextEdited: {
                if (inputFocused && taskItem.isEditing && root.calendarMemory)
                    root.calendarMemory.edits[taskItem.editKey] = text;
            }
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.leftMargin: taskItem.leadingWidth
            anchors.rightMargin: taskItem.trailingWidth
            anchors.verticalCenter: parent.verticalCenter
            height: DashMetrics.eventActionSize
            visible: taskItem.isEditing
            enabled: visible
            font.pixelSize: Theme.fontSizeSmall
            backgroundColor: "transparent"
            borderWidth: 0
            focusedBorderWidth: 0
            topPadding: 0
            bottomPadding: 0
            text: taskItem.modelData?.title ?? ""
            keyForwardTargets: [editKeyHandler]
            onAccepted: taskItem.commitEdit()

            Item {
                id: editKeyHandler

                Keys.onEscapePressed: event => {
                    taskItem.finishEdit();
                    event.accepted = true;
                }

                // Enter darf nach dem Speichern die Aufgabe nicht zusätzlich umschalten.
                Keys.onPressed: event => {
                    if (editInput.composing || (event.key !== Qt.Key_Return && event.key !== Qt.Key_Enter))
                        return;
                    event.accepted = true;
                    taskItem.commitEdit();
                }
            }
        }

        AlpeActionButton {
            anchors.right: parent.right
            anchors.rightMargin: Theme.spacingS
            anchors.verticalCenter: parent.verticalCenter
            buttonSize: DashMetrics.eventActionSize
            iconSize: DashMetrics.eventActionIconSize
            iconName: HtmlSanitize.isSafeLink(taskItem.modelData?.meetingUrl) ? "videocam" : "link"
            iconColor: Theme.primary
            visible: taskItem.quickUrl !== "" && !taskItem.canModify
            tooltipText: taskItem.quickUrl
            tooltipSide: "left"
            onClicked: Qt.openUrlExternally(taskItem.quickUrl)
        }

        AlpeActionButton {
            id: deleteButton
            anchors.right: parent.right
            anchors.rightMargin: Theme.spacingS
            anchors.verticalCenter: parent.verticalCenter
            buttonSize: DashMetrics.eventActionSize
            iconSize: DashMetrics.eventActionIconSize
            iconName: taskItem.isEditing ? "close" : "delete"
            Accessible.name: taskItem.isEditing ? I18n.tr("Cancel") : I18n.tr("Delete")
            iconColor: taskItem.isEditing ? Theme.onSurfaceVariant : Theme.error
            visible: taskItem.canModify
            onClicked: {
                if (taskItem.isEditing) {
                    taskItem.finishEdit();
                    return;
                }
                if (taskItem.taskId !== "")
                    CalendarService.removeTask(taskItem.taskId);
            }
        }

        AlpeActionButton {
            anchors.right: deleteButton.left
            anchors.rightMargin: Theme.spacingXS
            anchors.verticalCenter: parent.verticalCenter
            buttonSize: DashMetrics.eventActionSize
            iconSize: DashMetrics.eventActionIconSize
            iconName: taskItem.isEditing ? "check" : "edit"
            Accessible.name: taskItem.isEditing ? I18n.tr("Save") : I18n.tr("Edit")
            iconColor: taskItem.isEditing ? Theme.primary : Theme.onSurfaceVariant
            visible: taskItem.canModify
            onClicked: {
                if (taskItem.isEditing) {
                    taskItem.commitEdit();
                    return;
                }
                taskItem.isEditing = true;
            }
        }
    }

    SystemClock {
        id: systemClock
        enabled: root.live
        precision: SystemClock.Hours
    }

    Connections {
        target: SessionService

        function onSessionResumed() {
            if (!root.live)
                return;
            systemClock.enabled = false;
            systemClock.enabled = true;
        }
    }
}
