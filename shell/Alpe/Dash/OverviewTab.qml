pragma ComponentBehavior: Bound

import QtQuick
import qs.Common
import qs.Services
import qs.Alpe.Dash.Overview
import qs.Alpe.Widgets
import qs.Modules.ControlCenter.Widgets
import "utils/cards.js" as CardUtils
import "../Common/FocusNavigation.js" as FocusNavigation

FocusScope {
    id: root

    LayoutMirroring.enabled: I18n.isRtl
    LayoutMirroring.childrenInherit: true

    property bool live: Window.window?.visible ?? false
    property bool editMode: false
    property int rowBudget: DashMetrics.minimumTabRows
    property int columnCap: DashMetrics.maximumGridColumns
    property string preferredFocusId: "calendar"
    property var transientSurfaceTracker: null
    property var calendarMemory: ({})
    property Item contentViewport: null

    readonly property var calendarCard: compact ? compactView.focusTargets.find(item => item.entryId === "calendar") ?? null : grid.cardItemFor("calendar")
    readonly property Item calendarFocus: {
        const view = contentViewport as AlpeFlickable;
        if (!view || editMode || !live || !calendarCard?.activeFocus)
            return null;
        if (!calendarCard.showEventDetails && calendarCard.height <= view.height - view.revealInsetTop - view.revealInsetBottom)
            return calendarCard;
        return calendarCard.revealTarget;
    }

    // Eine Nachbarkarte kann beim Umbruch des Kalenders die Reihe wechseln,
    // ohne dass sich der Tastaturfokus selbst ändert.
    property string lastCardId: ""
    onLastCardIdChanged: calendarMemory.focusCardId = lastCardId
    readonly property var focusedSlot: activeFocus && live && !editMode && !compact ? grid.slotFor(lastCardId) : null

    // Beim Entladen darf der Fokus nicht im leeren Loader bleiben.
    readonly property string sportId: "plugin_alpeSport"
    readonly property Item sportTarget: {
        if (compact)
            return compactView.focusTargets.find(item => item.entryId === sportId) ?? null;
        const target = lastCardId === sportId ? focusedSlot?.focusTarget : null;
        return target?.visible && target.enabled ? target : null;
    }
    onActiveFocusChanged: {
        // Wer zum Kopf oder in ein anderes Register wechselt, hat Vorrang.
        if (!activeFocus && grid.pendingFocusId === sportId)
            grid.pendingFocusId = "";
    }
    onSportTargetChanged: {
        if (!activeFocus || !live || !visible || !enabled || editMode)
            return;
        if (lastCardId === sportId && !sportTarget && !DashRegistry.cardComponentFor(sportId)) {
            if (focusedSlot?.keyboardFocused)
                grid.forceActiveFocus(Qt.OtherFocusReason);
            else if (compact && compactView.activeFocus)
                compactView.focus = false;
        } else if ((lastCardId === sportId && sportTarget) || (compact && compactView.activeFocus)) {
            // Die kompakte Liste baut beim Pluginwechsel auch die Nachbarkarten neu auf.
            Qt.callLater(restoreCalendarFocus);
        }
    }

    function revealCardFocus() {
        const view = contentViewport as AlpeFlickable;
        if (!view || !activeFocus || !visible || !live || editMode)
            return;
        const card = compact ? compactView.targetFor(lastCardId) : focusedSlot?.cardItem;
        const target = calendarFocus ?? (card?.activeFocus ? card : null);
        if (!target?.visible || !target.enabled)
            return;
        const top = target.mapToItem(view.contentItem, 0, 0).y;
        view.revealRange(top, top + target.height);
    }

    onCalendarFocusChanged: Qt.callLater(revealCardFocus)
    onImplicitHeightChanged: Qt.callLater(revealCardFocus)
    onWidthChanged: Qt.callLater(revealCardFocus)
    Connections {
        target: root.contentViewport
        function onHeightChanged() { Qt.callLater(root.revealCardFocus); }
    }

    Connections {
        target: root.focusedSlot
        function onYChanged() { Qt.callLater(root.revealCardFocus); }
        function onHeightChanged() { Qt.callLater(root.revealCardFocus); }
    }

    onCalendarMemoryChanged: {
        lastCardId = calendarMemory.focusCardId ?? "";
        compactView.monthOpen = calendarMemory.monthOpen ?? false;
        calendarCard?.restoreCalendar(calendarMemory);
    }
    onCalendarCardChanged: calendarCard?.restoreCalendar(calendarMemory)
    // Beim Umbruch kann die nächste Taste schon vor dem nächsten Bild eintreffen.
    // Im noch ladenden Raster übernimmt slotLoaded die Übergabe nach der Grössenanpassung.
    readonly property bool calendarReady: !!calendarCard?.live && calendarCard.visible && calendarCard.calendarMemory === calendarMemory
    onCalendarReadyChanged: {
        if (calendarReady && activeFocus && !editMode && lastCardId === "calendar" && (compact || grid.pendingFocusId !== "calendar"))
            calendarCard.restoreDayFocus(grid.openPendingDay);
    }
    onCompactChanged: {
        if (compact && (calendarMemory.monthOpen || (activeFocus && lastCardId === "calendar")))
            compactView.monthOpen = true;
        if (activeFocus && !editMode)
            Qt.callLater(restoreCalendarFocus);
    }

    function restoreCalendarFocus() {
        if (!activeFocus || !visible || !enabled || editMode)
            return;
        const target = Window.activeFocusItem;
        if (target?.visible && target !== root && target !== compactView && target !== grid && target !== calendarCard?.parent)
            return;
        if (lastCardId === root.sportId) {
            // Bei einem Umbruch während des Ausfalls keine Ersatzkarte auswählen.
            if (!live || grid.pendingFocusId)
                return;
            if (FocusNavigation.focusItem(sportTarget, false))
                Qt.callLater(revealCardFocus);
            else if (compact && grid.activeFocus)
                grid.focus = false;
            return;
        }
        if (lastCardId === "calendar" && calendarCard?.restoreDayFocus())
            return;
        if (calendarCard && target === calendarCard.parent)
            calendarCard.forceActiveFocus(Qt.OtherFocusReason);
        else {
            if (compact && FocusNavigation.focusItem(compactView.targetFor(lastCardId), false))
                return;
            if (!compact && lastCardId && grid.focusPreferred(Qt.OtherFocusReason, lastCardId))
                return;
            restoreFocus();
        }
    }

    signal cardFocusChanged(string id)
    // Below this width two columns get too narrow; the overview then stacks its cards (CompactOverview).
    // Editing keeps the grid, the only view that can place and size cards.
    readonly property bool compact: width > 0 && width < DashMetrics.overviewCompactWidth && !editMode
    readonly property Item focusTarget: compact ? (compactView.focusTargets[0] ?? compactView) : grid
    readonly property Item previousFocusTarget: compact ? (compactView.focusTargets.slice(-1)[0] ?? compactView) : grid.lastFocusTarget
    readonly property var addable: grid.addableEntries
    readonly property int usedColumns: grid.usedColumns
    readonly property bool cardResizing: grid.sizePreview !== null
    readonly property bool cardInteracting: grid.interacting
    readonly property bool blocksTabNavigation: (compact ? compactView.blocksTabNavigation : grid.blocksTabNavigation) || detailSheet.shown || editorSheet.shown || optionsSheet.shown || addMenu.open

    implicitWidth: DashMetrics.contentWidthFor(SettingsData.showWeekNumber)
    implicitHeight: compact ? compactView.implicitHeight : grid.implicitHeight

    signal tabRequested(string id)
    signal navFocusRequested(bool backwards)

    property bool returningFromEdit: false
    onEditModeChanged: {
        returningFromEdit = !editMode;
        if (!editMode) {
            optionsSheet.dismiss();
            addMenu.close();
        }
    }

    function handleKeyEvent(event) {
        if (detailSheet.shown || editorSheet.shown || optionsSheet.shown) {
            if (event.key !== Qt.Key_Escape)
                return false;
            detailSheet.dismiss();
            editorSheet.dismiss();
            optionsSheet.dismiss();
            return true;
        }
        if (addMenu.open) {
            if (event.key !== Qt.Key_Escape)
                return false;
            addMenu.close();
            return true;
        }
        if (compact)
            return false;
        return grid.handleKeyEvent(event);
    }

    function restoreFocus() {
        const keepCard = returningFromEdit && !editMode;
        returningFromEdit = false;
        // Eine noch platzierte, vorübergehend fehlende Karte ist kein Auftrag
        // zum Öffnen der ersten Nachbarkarte. Eine neue Auswahl bleibt möglich.
        if (!editMode && lastCardId === sportId && DashRegistry.placed.some(card => card.id === sportId)
                && !DashRegistry.cardComponentFor(sportId)) {
            grid.focus = false;
            compactView.focus = false;
            root.forceActiveFocus(Qt.OtherFocusReason);
            return true;
        }
        if (!editMode && lastCardId === "calendar" && calendarCard?.restoreDayFocus())
            return true;
        if (!editMode && calendarCard?.showEventDetails)
            return FocusNavigation.focusItem(calendarCard, false);
        if (compact)
            return FocusNavigation.focusItem(compactView.targetFor(lastCardId) ?? focusTarget, false);
        // Nach einer kompakten Ansicht kann die Vorwahl des Rasters älter sein
        // als das Tagesziel oder die inzwischen gewählte andere Karte.
        const calendarReturn = (calendarMemory.focusDate || calendarMemory.details) && (lastCardId === "calendar" || preferredFocusId === "calendar");
        if (!editMode && (calendarReturn || keepCard) && lastCardId && lastCardId !== preferredFocusId)
            return grid.focusPreferred(Qt.OtherFocusReason, lastCardId);
        return grid.restoreFocus();
    }

    function cycleFocus(backwards) {
        if (compact)
            return FocusNavigation.moveFocus(compactView.focusTargets, backwards);
        return grid.cycleFocus(backwards);
    }

    function moveCardFocus(direction) {
        if (compact)
            return false;
        return grid.moveCardFocus(direction);
    }

    function cycleCardFocus(backwards) {
        if (compact)
            return FocusNavigation.moveFocus(compactView.focusTargets, backwards);
        return grid.cycleCardFocus(backwards);
    }

    function openAddMenu(anchor) {
        addMenu.openAt(anchor);
    }

    function openCard(cardId) {
        // «Ort wählen» auf der Karte führt ohne Umweg zur Wahl.
        if (cardId === "weather" && WeatherService.needsSetup) {
            PopoutService.openWeatherSetup();
            return;
        }
        if (DashRegistry.hasTab(cardId))
            root.tabRequested(cardId);
    }

    CompactOverview {
        id: compactView

        width: parent.width
        visible: root.compact
        onMonthOpenChanged: root.calendarMemory.monthOpen = monthOpen
        onCardFocusChanged: id => root.lastCardId = id
        live: root.live && root.compact
        interactive: !root.editMode
        transientSurfaceTracker: root.transientSurfaceTracker
        onNavFocusRequested: backwards => {
            if (compactView.live && compactView.enabled)
                root.navFocusRequested(backwards);
        }
        onCardClicked: cardId => root.openCard(cardId)
        onDetailRequested: eventData => {
            detailSheet.eventData = eventData;
            detailSheet.present();
        }
        onEditorRequested: (eventData, initialDate) => {
            editorSheet.eventData = eventData;
            editorSheet.initialDate = initialDate;
            editorSheet.present();
        }
    }

    DashCardGrid {
        id: grid

        width: parent.width
        visible: !root.compact
        editMode: root.editMode
        rowBudget: root.rowBudget
        columnCap: root.columnCap
        live: root.live && !root.compact
        preferredFocusId: root.preferredFocusId
        transientSurfaceTracker: root.transientSurfaceTracker
        onPendingFocusIdChanged: {
            // Die Übersicht hält den Fokus, solange die Sportkarte lädt.
            // Sie bleibt auch beim Wechsel in die kompakte Liste sichtbar.
            if (pendingFocusId === root.sportId && live && visible && enabled && !editMode) {
                focus = false;
                compactView.focus = false;
                root.forceActiveFocus(Qt.OtherFocusReason);
            }
        }
        onVisibleChanged: {
            // Nach dem Wechsel aus der schmalen Ansicht kann die erste Bestätigung
            // noch vor dem verzögerten Wiederherstellen des Fokus eintreffen.
            if (visible && enabled && root.live && root.activeFocus && !root.editMode
                    && root.lastCardId === "calendar" && root.calendarMemory.focusDate
                    && !root.calendarMemory.details && slotFor("calendar")?.loading)
                focusPreferred(Qt.OtherFocusReason, "calendar");
        }
        Keys.onPressed: event => {
            if (!activeFocus || !live || editMode || pendingFocusId !== "calendar" || root.lastCardId !== "calendar")
                return;
            // Nur die Bestätigung des Tages merken. Nie eine Taste an ein Eingabefeld weiterreichen.
            if (!root.calendarMemory.focusDate || root.calendarMemory.details || (event.modifiers & ~Qt.KeypadModifier) !== Qt.NoModifier)
                return;
            if (event.key === Qt.Key_Return || event.key === Qt.Key_Enter || event.key === Qt.Key_Space) {
                openPendingDay = true;
                event.accepted = true;
            }
        }
        onCardFocusChanged: id => {
            root.lastCardId = id;
            root.cardFocusChanged(id);
        }

        onCardClicked: cardId => root.openCard(cardId)
        onNavFocusRequested: backwards => {
            if (grid.live && grid.enabled)
                root.navFocusRequested(backwards);
        }
        onOptionsRequested: cardId => optionsSheet.presentFor(cardId)
        onDetailRequested: eventData => {
            detailSheet.eventData = eventData;
            detailSheet.present();
        }
        onEditorRequested: (eventData, initialDate) => {
            editorSheet.eventData = eventData;
            editorSheet.initialDate = initialDate;
            editorSheet.present();
        }
    }

    CcMenu {
        id: addMenu
        transientSurfaceTracker: root.transientSurfaceTracker

        items: root.addable.map(candidate => ({
                    "label": candidate.entry.card.text,
                    "iconName": candidate.entry.card.icon,
                    "action": () => CardUtils.addCard(candidate.entry.id, candidate.size.w, candidate.size.h)
                }))
    }

    DashOptionsSheet {
        id: optionsSheet
        backdrop: grid
        onDismissed: root.navFocusRequested(false)
    }

    CcSheetDialog {
        id: detailSheet
        backdrop: grid
        showScrollBar: false

        property var eventData: null

        readonly property bool canEdit: CalendarService.canCreateEvents && !!eventData && !eventData.readOnly && !(eventData.id && eventData.id.startsWith("task_"))

        panelWidth: DashMetrics.sheetWidth
        iconName: "event"
        title: eventData?.title ?? ""
        subtitle: (detailLoader.item as CalendarEventDetail)?.timeText ?? ""

        onDismissed: {
            eventData = null;
            root.navFocusRequested(false);
        }

        Loader {
            id: detailLoader

            width: parent.width
            active: detailSheet.visible

            sourceComponent: CalendarEventDetail {
                eventData: detailSheet.eventData
                canEdit: detailSheet.canEdit
                onCloseRequested: detailSheet.dismiss()
                onEditRequested: {
                    editorSheet.eventData = detailSheet.eventData;
                    editorSheet.initialDate = detailSheet.eventData?.start ?? new Date();
                    detailSheet.dismiss();
                    editorSheet.present();
                }
                onDeleteRequested: {
                    if (detailSheet.eventData?.id)
                        CalendarService.deleteEvent(detailSheet.eventData.id, null);
                    detailSheet.dismiss();
                }
            }
        }
    }

    CcSheetDialog {
        id: editorSheet
        backdrop: grid
        showScrollBar: false

        property var eventData: null
        property date initialDate: new Date()

        panelWidth: DashMetrics.sheetWidth
        iconName: "edit_calendar"
        title: eventData ? I18n.tr("Edit event") : I18n.tr("New event")
        statusText: (editorLoader.item as CalendarEventEditor)?.errorText ?? ""
        statusColor: Theme.error

        onDismissed: {
            eventData = null;
            root.navFocusRequested(false);
        }

        Loader {
            id: editorLoader

            width: parent.width
            active: editorSheet.visible

            sourceComponent: CalendarEventEditor {
                eventData: editorSheet.eventData
                initialDate: editorSheet.initialDate
                transientSurfaceTracker: root.transientSurfaceTracker
                onSaved: editorSheet.dismiss()
                onCloseRequested: editorSheet.dismiss()
            }
        }
    }
}
