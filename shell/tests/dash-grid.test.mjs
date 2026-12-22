import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";
import test from "node:test";

const grid = vm.createContext({});
vm.runInContext(readFileSync(new URL("../Common/GridLayout.js", import.meta.url), "utf8"), grid);
const cards = [{ id: "clock", w: 2, h: 1 }, { id: "weather", w: 1, h: 1 }, { id: "notifications", w: 3, h: 5 }, { id: "calendar", w: 3, h: 3 }, { id: "media", w: 3, h: 1 }];
const order = cards.map((card, i) => i);
const unit = { w: 1, h: 1 };
const plain = value => JSON.parse(JSON.stringify(value));

test("card spans pack into rows without overlap", () => {
    assert.equal(grid.packCells(cards, order, 6).rows, 5);
    assert.deepEqual(plain(grid.packCards(cards, order, 6, 600, 0, 100, false).slots[4]), { x: 0, y: 400, w: 300, h: 100, col: 0, row: 4, cols: 3, rows: 1 });
});

test("resize keeps the board within its rows", () => {
    assert.deepEqual(plain(grid.fitResize(cards, order, 6, 5, 4, { w: 3, h: 2 }, unit)), { w: 3, h: 1 });
    assert.deepEqual(plain(grid.fitResize(cards, order, 6, 5, 4, { w: 1, h: 1 }, unit)), { w: 1, h: 1 });
    assert.deepEqual(plain(grid.fitResize(cards, order, 6, 8, 4, { w: 3, h: 2 }, unit)), { w: 3, h: 2 });
});

test("resize on an overflowing board may shrink but not grow the overflow", () => {
    const over = cards.concat([{ id: "user", w: 3, h: 2 }]);
    const overOrder = over.map((card, i) => i);
    assert.equal(grid.packCells(over, overOrder, 6).rows, 7);
    assert.deepEqual(plain(grid.fitResize(over, overOrder, 6, 5, 5, { w: 3, h: 1 }, unit)), { w: 3, h: 1 });
    assert.deepEqual(plain(grid.fitResize(over, overOrder, 6, 5, 5, { w: 3, h: 3 }, unit)), { w: 3, h: 2 });
});

test("new cards shrink to free space or are rejected", () => {
    const partial = [{ id: "clock", w: 6, h: 4 }, { id: "user", w: 2, h: 1 }];
    assert.equal(grid.fitNewCard(cards, 6, 5, "user", { w: 3, h: 1 }, unit), null);
    assert.deepEqual(plain(grid.fitNewCard(partial, 6, 5, "weather", { w: 1, h: 2 }, unit)), { w: 1, h: 1 });
    assert.deepEqual(plain(grid.fitNewCard(partial, 6, 5, "media", { w: 2, h: 1 }, unit)), { w: 2, h: 1 });
    assert.equal(grid.fitNewCard(partial, 6, 5, "calendar", { w: 3, h: 3 }, { w: 3, h: 3 }), null);
    assert.deepEqual(plain(grid.fitNewCard(partial, 6, 5, "user", { w: 4, h: 3 }, unit)), { w: 4, h: 1 });
});

test("unavailable cards take no space", () => {
    const isAvailable = id => id !== "notifications";
    assert.equal(grid.packCells(cards, order, 6, isAvailable).cells[2], null);
    assert.deepEqual(plain(grid.fitNewCard(cards, 6, 5, "user", { w: 3, h: 3 }, unit, isAvailable)), { w: 3, h: 3 });
});

test("positioned cards keep their cells and push only what they collide with", () => {
    const board = [{ id: "a", w: 2, h: 1, col: 0, row: 0 }, { id: "b", w: 2, h: 1, col: 2, row: 0 }, { id: "c", w: 2, h: 1, col: 4, row: 2 }];
    const packed = grid.packCells(board, [0, 1, 2], 6);
    assert.deepEqual(plain(packed.cells.map(c => [c.col, c.row])), [[0, 0], [2, 0], [4, 2]]);
    const grown = board.map((card, i) => i === 0 ? Object.assign({}, card, { w: 3 }) : card);
    assert.deepEqual(plain(grid.packCells(grown, [0, 1, 2], 6).cells.map(c => [c.col, c.row])), [[0, 0], [2, 1], [4, 2]]);
    assert.deepEqual(plain(grid.packCells(grown, [1, 0, 2], 6).cells.map(c => [c.col, c.row])), [[0, 1], [2, 0], [4, 2]]);
});

test("cards without a cell take the first free one and cells clamp to the columns", () => {
    const board = [{ id: "a", w: 2, h: 2, col: 0, row: 0 }, { id: "b", w: 1, h: 1 }, { id: "c", w: 3, h: 1, col: 5, row: 0 }];
    assert.deepEqual(plain(grid.packCells(board, [0, 1, 2], 6).cells.map(c => [c.col, c.row])), [[0, 0], [2, 0], [3, 0]]);
    assert.deepEqual(plain(grid.packCells([{ id: "a", w: 1, h: 1, col: 0.5, row: 1.5 }], [0], 4, null, 0.5).cells[0]), { col: 0.5, row: 1.5, cols: 1, rows: 1 });
});

test("gravity pulls positioned cards up into holes without jumping over blockers", () => {
    const board = [{ id: "a", w: 2, h: 1, col: 0, row: 0 }, { id: "b", w: 2, h: 1, col: 2, row: 0 }, { id: "c", w: 2, h: 1, col: 0, row: 2 }, { id: "d", w: 2, h: 1, col: 2, row: 3 }];
    assert.deepEqual(plain(grid.packCells(board, [0, 1, 2, 3], 6).cells.map(c => [c.col, c.row])), [[0, 0], [2, 0], [0, 2], [2, 3]]);
    assert.deepEqual(plain(grid.packCells(board, [0, 1, 2, 3], 6, null, 1, true).cells.map(c => [c.col, c.row])), [[0, 0], [2, 0], [0, 1], [2, 1]]);
    const blocked = [{ id: "a", w: 2, h: 1, col: 0, row: 1 }, { id: "b", w: 2, h: 1, col: 0, row: 3 }];
    assert.deepEqual(plain(grid.packCells(blocked, [1, 0], 6, null, 1, true).cells.map(c => [c.col, c.row])), [[0, 0], [0, 1]]);
});

test("a dragged tile snaps to the cell under its corner", () => {
    const layout = grid.packCards(cards, order, 6, 600, 0, 100, false);
    assert.deepEqual(plain(grid.cellAt(layout, 240, 160, 2, 1)), { col: 2, row: 2 });
    assert.deepEqual(plain(grid.cellAt(layout, 560, -30, 2, 1)), { col: 4, row: 0 });
    assert.deepEqual(plain(grid.cellAt(grid.packCards(cards, order, 6, 600, 0, 100, true), 0, 0, 2, 1)), { col: 4, row: 0 });
    assert.deepEqual(plain(grid.placedItems([{ id: "x" }, { id: "y" }], [null, { col: 1, row: 2 }])), [{ id: "x" }, { id: "y", col: 1, row: 2 }]);
});

test("panel step follows the pointer and holds on a pinned edge", () => {
    const rightEdge = step => Math.min(1000, 500 + step * 36);
    assert.equal(grid.nearestStep(rightEdge, 8, 6, 30, rightEdge(8) + 50), 9);
    assert.equal(grid.nearestStep(rightEdge, 20, 6, 30, 1400), 20);
});

const dropped = (cells, index, target, columns = 2, step = 1) => {
    const items = cells.map((cell, i) => ({ id: String(i), w: cell.cols, h: cell.rows, col: cell.col, row: cell.row }));
    const moved = items.map((item, i) => i === index ? Object.assign({}, item, target) : item);
    const order = [index].concat(items.map((item, i) => i).filter(i => i !== index));
    const pack = trial => grid.packCells(trial, order, columns, null, step, true).cells;
    return plain(pack(grid.dropInto(moved, cells, index, target, pack, step)).map(cell => [cell.col, cell.row]));
};

test("a tile dragged down its own stack lands where dropped instead of back above the tile it covers", () => {
    const cells = [{ col: 0, row: 0, cols: 1, rows: 1 }, { col: 0, row: 1, cols: 1, rows: 1 }, { col: 0, row: 2, cols: 1, rows: 2 }];
    assert.deepEqual(dropped(cells, 0, { col: 0, row: 1 }), [[0, 1], [0, 0], [0, 2]]);
    assert.deepEqual(dropped(cells, 0, { col: 0, row: 2 }), [[0, 3], [0, 0], [0, 1]]);
    assert.deepEqual(dropped(cells, 2, { col: 0, row: 0 }), [[0, 2], [0, 3], [0, 0]]);
    assert.deepEqual(dropped(cells, 1, { col: 0, row: 2 }), [[0, 0], [0, 3], [0, 1]]);
});

test("a half-width tile dragged down beside a blocked stack moves one step per half row", () => {
    const cells = [{ col: 0, row: 0, cols: 1, rows: 1 }, { col: 1, row: 0, cols: 0.5, rows: 1 }, { col: 1.5, row: 0, cols: 0.5, rows: 1 }, { col: 0, row: 1, cols: 2, rows: 1 }, { col: 0, row: 2, cols: 2, rows: 1 }];
    const rowOf = target => dropped(cells, 1, { col: 1, row: target }, 2, 0.5)[1][1];
    assert.deepEqual([1, 1.5, 2, 2.5, 3].map(rowOf), [2, 2, 2, 3, 3]);
});

test("a tile dragged down from another column lands where dropped unless gravity would lift it back", () => {
    const cells = [{ col: 0, row: 0, cols: 1, rows: 1 }, { col: 0, row: 1, cols: 1, rows: 1 }, { col: 0, row: 2, cols: 1, rows: 1 }, { col: 1, row: 0, cols: 1, rows: 1 }];
    const items = cells.map((cell, i) => ({ id: "abcd"[i], col: cell.col, row: cell.row }));
    const drop = (index, target) => {
        const moved = items.map((item, i) => i === index ? Object.assign({}, item, target) : item);
        const order = [index].concat(items.map((item, i) => i).filter(i => i !== index));
        const pack = trial => grid.packCells(trial, order, 2, null, 1, true).cells;
        return plain(grid.packCells(grid.dropInto(moved, cells, index, target, pack), order, 2, null, 1, true).cells.map(cell => [cell.col, cell.row]));
    };
    assert.deepEqual(drop(3, { col: 0, row: 1 }), [[0, 0], [0, 2], [0, 3], [0, 1]]);
    assert.deepEqual(drop(0, { col: 0, row: 1 }), [[0, 1], [0, 0], [0, 2], [1, 0]]);
});

const source = name => readFileSync(new URL("../Alpe/Dash/" + name + ".qml", import.meta.url), "utf8");

function method(qml, name, context) {
    const match = qml.match(new RegExp("^( +)function " + name + "\\([^\\n]+\\n[\\s\\S]*?^\\1}", "m"));
    assert.ok(match, name);
    vm.runInContext(match[0], context);
}

function evaluate(qml, name, context, type = "real") {
    const match = qml.match(new RegExp("^( +)(?:readonly property " + type + " )?" + name + ": (\\{\\n[\\s\\S]*?^\\1\\}|[^\\n]+)", "m"));
    assert.ok(match, name);
    const value = match[2];
    return vm.runInContext(value.startsWith("{") ? "(() => " + value + ")()" : value, context);
}

test("Im Anzeigeraster haben 42 Tagesziele Platz, beim Bearbeiten gilt die gespeicherte Grösse", () => {
    const card = source("Overview/CalendarOverviewCard");
    const binding = (name, context) => evaluate(card, name, context);
    const metrics = vm.createContext({ gridGap: 8, gridRowUnit: 96, minimumTabRows: 2 });
    method(source("DashMetrics"), "rowsForHeight", metrics);
    const dash = vm.createContext({ DashMetrics: metrics, width: 480, columnWidth: (480 - 5 * 8) / 6, editMode: false, visible: true });
    method(source("Overview/DashCardGrid"), "fitCalendar", dash);
    const saved = [{ id: "calendar", w: 3, h: 3 }];
    for (const scale of [1, 1.5, 2]) {
        const font = { advanceWidth: () => 18 * scale };
        const month = vm.createContext({
            Theme: { spacingXS: 4, spacingXXS: 2 }, dayMetrics: font, weekdayMetrics: font,
            columns: 7, rows: 6, cellGap: 4, weekdayLabels: ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"], weekColumnLabel: "KW"
        });
        const context = vm.createContext({ pad: 8, monthChrome: 76, minimumDayHeight: 18 * scale + 12, calendarGrid: month, SettingsData: {} });
        context.minimumDaySize = binding("minimumDaySize", context);
        context.touchHeight = binding("touchHeight", context);
        const height = binding("implicitHeight", context);
        assert.ok(height >= 76 + 6 * (Math.max(44, context.minimumDayHeight) + 4), "Monatshöhe " + height);
        month.root = context;
        month.dayWidth = binding("dayWidth", month);
        month.weekWidth = binding("weekWidth", month);
        method(card, "minimumWidth", month);
        for (const weeks of [true, false]) {
            context.SettingsData.showWeekNumber = weeks;
            dash.calendarSize = { width: binding("implicitWidth", context), height };
            const minWidth = 16 + 7 * 44 + 6 + (weeks ? 18 * scale + 3 : 0);
            assert.ok(dash.calendarSize.width >= minWidth);
            const slot = grid.packCards(dash.fitCalendar(saved), [0], 6, 480, 8, 96, false).slots[0];
            assert.ok(slot.w >= minWidth && slot.h >= height);
            assert.equal(slot.cols, 5);
            assert.equal(slot.rows, 4);
            dash.editMode = true;
            assert.equal(dash.fitCalendar(saved), saved);
            dash.editMode = false;
            assert.deepEqual(saved, [{ id: "calendar", w: 3, h: 3 }]);
        }
    }
});

test("Beim Umbruch bleibt die aktive Karte erhalten, auch wenn die Reihenfolge wechselt", () => {
    const kalender = { cardId: "calendar", visible: true, enabled: true };
    const wetter = { cardId: "weather", visible: true, enabled: true };
    const kompakt = vm.createContext({
        order: ["weather", "calendar"],
        slots: { itemAt: i => [wetter, kalender][i] },
        focusOf: item => item
    });
    method(source("Overview/CompactOverview"), "targetFor", kompakt);
    assert.equal(kompakt.targetFor("calendar"), kalender);
    assert.equal(kompakt.targetFor("weather"), wetter);
    assert.equal(kompakt.targetFor("clock"), null);
    const breit = vm.createContext({
        preferredFocusId: "weather",
        slotFor: id => [kalender, wetter].find(s => s.cardId === id),
        keyboardSlots: () => [kalender, wetter],
        focusSlot(slot) { breit.current = slot; }
    });
    const qml = source("Overview/DashCardGrid");
    for (const name of ["focusPreferred", "preferredSlot"])
        method(qml, name, breit);
    assert.ok(breit.focusPreferred(0, "calendar"));
    assert.equal(breit.current, kalender);
    assert.ok(breit.focusPreferred(0));
    assert.equal(breit.current, wetter);
    kalender.loading = true;
    assert.ok(breit.focusPreferred(2, "calendar"));
    assert.equal(breit.pendingFocusId, "calendar");
    assert.equal(breit.pendingFocusReason, 2);
    assert.equal(breit.preferredFocusId, "weather");
});

test("Die Sportkarte darf nur vom neutralen Fokus aus zurückkehren", () => {
    const tab = source("OverviewTab");
    const sport = { entryId: "plugin_alpeSport", visible: true, enabled: true };
    const later = [], actions = [];
    const grid = {
        visible: true, pendingFocusId: "",
        forceActiveFocus() { page.Window.activeFocusItem = grid; },
        focusPreferred() { actions.push("Ersatzkarte"); return true; }
    };
    const page = vm.createContext({
        activeFocus: true, visible: true, enabled: true, editMode: false, live: true, compact: false,
        grid, compactView: {}, calendarCard: null, lastCardId: sport.entryId, sportId: sport.entryId, sportTarget: null,
        focusedSlot: { keyboardFocused: true, focusTarget: null }, Window: { activeFocusItem: grid },
        Qt: { callLater(f) { later.push(f); } }, revealCardFocus() { actions.push("sichtbar"); },
        DashRegistry: { cardComponentFor: () => null },
        FocusNavigation: { focusItem(item) { if (!item) return false; actions.push(item); return true; } }
    });
    page.root = page;
    method(tab, "restoreCalendarFocus", page);
    page.restoreCalendarFocus();
    assert.deepEqual(actions, [], "Kein Ausweichziel beim Umbruch ohne Sport");
    assert.equal(evaluate(tab, "sportId", page, "string"), sport.entryId);
    function changed() {
        page.sportTarget = evaluate(tab, "sportTarget", page, "Item");
        evaluate(tab, "onSportTargetChanged", page);
    }
    page.Window.activeFocusItem = { visible: false };
    changed();
    assert.equal(page.Window.activeFocusItem, grid);
    page.focusedSlot.focusTarget = { ...sport, visible: false };
    assert.equal(evaluate(tab, "sportTarget", page, "Item"), null);
    page.focusedSlot.focusTarget = sport;
    changed();
    assert.equal(later.length, 1);
    page.Window.activeFocusItem = { visible: true };
    later.shift()();
    assert.deepEqual(actions, [], "Eine neuere Wahl hat Vorrang");
    page.Window.activeFocusItem = grid;
    grid.pendingFocusId = "calendar";
    page.restoreCalendarFocus();
    assert.deepEqual(actions, [], "Eine laufende Tagesübergabe hat Vorrang");
    grid.pendingFocusId = "";
    page.restoreCalendarFocus();
    assert.equal(later.length, 1);
    later.shift()();
    assert.deepEqual(actions, [sport, "sichtbar"]);
});

test("Nach F2 darf eine fehlende Sportkarte keine Nachbaraktion auslösen", () => {
    for (const compact of [true, false]) {
        const sportId = "plugin_alpeSport";
        const calls = [];
        const page = vm.createContext({
            compact, sportId, preferredFocusId: "calendar", lastCardId: sportId,
            calendarMemory: {}, calendarCard: null, editMode: false, returningFromEdit: true,
            grid: { focus: true, focusPreferred(reason, id) { calls.push(id); return true; } },
            compactView: { focus: true, targetFor: id => id },
            DashRegistry: { placed: [{ id: sportId }], cardComponentFor: () => null },
            FocusNavigation: { focusItem(item) { calls.push(item); return true; } },
            Qt: { OtherFocusReason: 4 }, forceActiveFocus(reason) { calls.push(reason); }
        });
        page.root = page;
        method(source("OverviewTab"), "restoreFocus", page);
        assert.ok(page.restoreFocus());
        assert.deepEqual(calls, [4]);
        assert.ok(!page.grid.focus && !page.compactView.focus);
        assert.equal(page.lastCardId, sportId);
        page.lastCardId = "weather";
        page.returningFromEdit = true;
        assert.ok(page.restoreFocus());
        assert.deepEqual(calls, [4, "weather"]);
    }
});

test("Die Rückkehr zum Tastaturziel verdrängt kein aktives Register", () => {
    const weather = { visible: true, enabled: true };
    const calendar = { visible: true, enabled: true, restoreDayFocus: () => false };
    const page = vm.createContext({
        activeFocus: true, visible: true, enabled: true, editMode: false, compact: true,
        calendarCard: calendar, lastCardId: "calendar", root: {}, grid: {},
        compactView: { targetFor: id => id === "calendar" ? calendar : weather },
        FocusNavigation: { focusItem(item) { page.target = item; return true; } },
        Window: { activeFocusItem: { visible: false } },
        restoreFocus() { page.target = weather; }
    });
    method(source("OverviewTab"), "restoreCalendarFocus", page);
    page.restoreCalendarFocus();
    assert.equal(page.target, calendar);
    page.target = null;
    page.Window.activeFocusItem = { visible: true };
    page.restoreCalendarFocus();
    assert.equal(page.target, null);
    page.activeFocus = false;
    page.Window.activeFocusItem = null;
    page.restoreCalendarFocus();
    assert.equal(page.target, null);
});

test("Bild ab ändert das Datum derselben Tageszelle, die Auswahl bleibt bis Enter erhalten", () => {
    const card = source("Overview/CalendarOverviewCard");
    const selected = new Date(2026, 11, 18, 12);
    const month = vm.createContext({
        firstDay: new Date(2026, 10, 30, 12), displayDate: selected, selectedDate: selected,
        Qt: { TabFocusReason: 1 }, dayRepeater: { count: 42, itemAt: index => ({
            visible: true, enabled: true, forceActiveFocus(reason) { month.focused = [index, reason]; }
        }) }
    });
    for (const name of ["dateAt", "sameDay", "focusDay"])
        method(source("../Widgets/AlpeMonthGrid"), name, month);
    const cell = { parent: month, get dayDate() { return month.dateAt(32); } };
    const memory = { selectedDate: selected };
    const view = vm.createContext({
        calendarGrid: month, calendarMemory: memory, activeFocus: true, visible: true, live: true, interactive: true,
        Window: { activeFocusItem: cell }, selectedDate: selected, showEventDetails: false, restoreDraft() {}
    });
    view.root = view;
    for (const name of ["cursorDay", "restoreDayFocus", "selectDay"])
        method(card, name, view);
    function update() {
        view.cursorItem = evaluate(card, "cursorItem", view, "Item");
        view.cursorDate = evaluate(card, "cursorDate", view, "var");
        evaluate(card, "onCursorDateChanged", view);
    }
    update();
    assert.equal(+memory.focusDate, +new Date(2027, 0, 1, 12));
    month.firstDay = new Date(2026, 11, 28, 12);
    month.displayDate = new Date(2027, 0, 18, 12);
    update();
    const target = new Date(2027, 0, 29, 12);
    assert.equal(+memory.focusDate, +target);
    assert.equal(memory.monthOpen, true);
    for (const key of ["activeFocus", "visible", "live"]) {
        view[key] = false;
        update();
        assert.equal(+memory.focusDate, +target);
        view[key] = true;
    }
    view.Window.activeFocusItem = null;
    update();
    assert.equal(+memory.focusDate, +target);
    month.firstDay = new Date(2027, 1, 1, 12);
    assert.equal(view.restoreDayFocus(true), false);
    assert.equal(month.focused, undefined);
    month.firstDay = new Date(2026, 11, 28, 12);
    assert.ok(view.restoreDayFocus());
    assert.deepEqual(month.focused, [32, 1]);
    assert.equal(memory.selectedDate, selected);
    assert.equal(month.selectedDate, selected);
    assert.equal(view.showEventDetails, false);
    assert.ok(view.restoreDayFocus(true));
    assert.equal(+view.selectedDate, +target);
    assert.equal(+memory.selectedDate, +target);
    assert.equal(+month.selectedDate, +target);
    assert.equal(view.showEventDetails, true);
    assert.equal(view.restoreDayFocus(), false);
    view.Window.activeFocusItem = { parent: month };
    update();
    assert.equal(memory.focusDate, null);
});

test("F2 erhält das Tagesziel für die Rückkehr in ein neues Monatsraster", () => {
    const card = source("Overview/CalendarOverviewCard");
    const selected = new Date(2026, 11, 18, 12);
    const day = new Date(2027, 0, 22, 12);
    const memory = { selectedDate: selected, focusDate: day };
    const view = vm.createContext({
        activeFocus: true, visible: true, live: true, interactive: false,
        calendarGrid: {}, calendarMemory: memory, showEventDetails: false, Window: {}
    });
    for (const name of ["cursorDay", "restoreDayFocus"])
        method(card, name, view);
    function focus(item) {
        view.Window.activeFocusItem = item;
        view.cursorItem = evaluate(card, "cursorItem", view, "Item");
        view.cursorDate = evaluate(card, "cursorDate", view, "var");
        evaluate(card, "onCursorDateChanged", view);
    }
    focus(view); // Beim Deaktivieren der Tageszelle geht der Fokus kurz an die Karte.
    assert.equal(memory.focusDate, day);
    const restored = [];
    view.interactive = true;
    view.calendarGrid = { focusDay(date) { restored.push(date); return true; } };
    assert.ok(view.restoreDayFocus());
    assert.deepEqual(restored, [day]);
    assert.equal(memory.selectedDate, selected);
    assert.equal(view.showEventDetails, false);
    focus({ parent: view });
    assert.equal(memory.focusDate, null);
    assert.equal(view.restoreDayFocus(), false);
});

test("Der wartende Kalender erhält zuerst seine Grösse und genau einmal das Tagesziel", () => {
    const calls = [];
    const card = {
        implicitWidth: 372, implicitHeight: 396,
        restoreDayFocus(open) {
            calls.push([dash.calendarSize, open]);
            return this.hasDay;
        }
    };
    const slot = { cardId: "calendar", cardItem: card, loading: true };
    const dash = vm.createContext({
        preferredFocusId: "calendar", editMode: false, live: true, visible: true, enabled: true, activeFocus: true,
        Qt: { size: (w, h) => [w, h] }, slotFor: () => slot, focusSlot(item, reason) { calls.push([item.cardId, reason]); }
    });
    for (const name of ["focusPreferred", "slotLoaded"])
        method(source("Overview/DashCardGrid"), name, dash);
    for (const [hasDay, open] of [[true, false], [true, true], [false, false]]) {
        calls.length = 0;
        card.hasDay = hasDay;
        dash.calendarSize = [0, 0];
        slot.loading = true;
        assert.ok(dash.focusPreferred(2));
        dash.openPendingDay = open;
        dash.slotLoaded({ cardId: "other" });
        assert.equal(dash.pendingFocusId, "calendar");
        slot.loading = false;
        dash.slotLoaded(slot);
        dash.slotLoaded(slot);
        assert.equal(dash.pendingFocusId, "");
        const expected = [[[372, 396], open]];
        if (!hasDay)
            expected.push(["calendar", 2]);
        assert.deepEqual(calls, expected);
    }
    calls.length = 0;
    for (const key of ["live", "visible", "enabled", "activeFocus", "editMode"]) {
        dash[key] = !dash[key];
        dash.pendingFocusId = "calendar";
        dash.slotLoaded(slot);
        dash[key] = !dash[key];
    }
    assert.deepEqual(calls, []);
});

test("Ein neuer Fokus verwirft die Kalenderanfrage samt früher Bestätigung", () => {
    const qml = source("Overview/DashCardGrid");
    const dash = vm.createContext({
        pendingFocusReason: 0, slotFor: id => ({ cardId: id, loading: true }),
        forceActiveFocus(reason) { dash.reason = reason; }
    });
    let pending = "";
    Object.defineProperty(dash, "pendingFocusId", {
        get() { return pending; },
        set(id) {
            pending = id;
            evaluate(qml, "onPendingFocusIdChanged", dash);
        }
    });
    method(qml, "focusPreferred", dash);
    assert.ok(dash.focusPreferred(3, "calendar"));
    assert.equal(dash.reason, 3);
    dash.openPendingDay = true;
    dash.activeFocus = false;
    evaluate(qml, "onActiveFocusChanged", dash);
    assert.equal(dash.pendingFocusId, "");
    assert.equal(dash.openPendingDay, false);
    dash.reason = null;
    assert.ok(dash.focusPreferred(2, "other"));
    evaluate(qml, "onActiveFocusChanged", dash);
    assert.equal(dash.reason, null);
    assert.equal(dash.pendingFocusId, "other");
});

test("Nach kompakter Ansicht zählt bei offenem Tagesziel die zuletzt gewählte Karte", () => {
    const page = vm.createContext({
        editMode: false, compact: false, calendarCard: null, Qt: { OtherFocusReason: 7 },
        sportId: "plugin_alpeSport", returningFromEdit: false,
        grid: { focusPreferred: (reason, id) => id, restoreFocus: () => "default" }
    });
    method(source("OverviewTab"), "restoreFocus", page);
    page.preferredFocusId = "other";
    page.lastCardId = "calendar";
    page.calendarMemory = { focusDate: new Date(2026, 11, 25) };
    assert.equal(page.restoreFocus(), "calendar");
    page.preferredFocusId = "calendar";
    page.lastCardId = "other";
    assert.equal(page.restoreFocus(), "other");
    page.calendarMemory = {};
    assert.equal(page.restoreFocus(), "default");
    page.returningFromEdit = true;
    assert.equal(page.restoreFocus(), "other");
    assert.equal(page.returningFromEdit, false);
    assert.equal(page.restoreFocus(), "default");
    page.preferredFocusId = "other";
    page.lastCardId = "calendar";
    page.calendarMemory.details = true;
    assert.equal(page.restoreFocus(), "calendar");
    page.editMode = true;
    assert.equal(page.restoreFocus(), "default");
});

test("Zurück ins breite Raster übernimmt die ladende Kalenderkarte die nächste Bestätigung", () => {
    const qml = source("OverviewTab");
    const calls = [];
    let loading = true;
    const root = { activeFocus: true, live: true, editMode: false, lastCardId: "calendar", calendarMemory: { focusDate: new Date(2027, 0, 22) } };
    const dash = vm.createContext({
        root, visible: true, enabled: true, Qt: { OtherFocusReason: 2 },
        slotFor: id => id === "calendar" ? { loading } : null,
        focusPreferred: (reason, id) => calls.push([reason, id])
    });
    const wechsel = () => evaluate(qml, "onVisibleChanged", dash);
    wechsel();
    assert.deepEqual(calls, [[2, "calendar"]]);
    calls.length = 0;
    for (const [obj, key, other] of [[dash, "visible", false], [dash, "enabled", false], [root, "activeFocus", false],
        [root, "live", false], [root, "editMode", true], [root, "lastCardId", "weather"],
        [root.calendarMemory, "focusDate", null], [root.calendarMemory, "details", true]]) {
        const before = obj[key];
        obj[key] = other;
        wechsel();
        obj[key] = before;
    }
    loading = false;
    wechsel();
    assert.deepEqual(calls, []);
});

test("Die ausgelieferte Übersicht schliesst beim Umbruch beide Spalten bündig ab", () => {
    const saved = JSON.parse(readFileSync(new URL("../../design/kde/settings.json", import.meta.url))).dashCards;
    const original = plain(saved);
    const metrics = vm.createContext({ gridColumns: 6, gridGap: 8, gridRowUnit: 96, minimumTabRows: 2 });
    method(source("DashMetrics"), "rowsForHeight", metrics);
    const dash = vm.createContext({
        DashMetrics: metrics, DashRegistry: { isCardAvailable: () => true },
        layoutItems: saved, editMode: false, visible: true, rowBudget: 6,
        calendarSize: { width: 330, height: 368 }
    });
    const qml = source("Overview/DashCardGrid");
    method(qml, "alignOverview", dash);
    method(qml, "fitCalendar", dash);
    const order = saved.map((_, i) => i);
    for (const width of [480, 510, 560, 667, 668, 680, 720, 832]) {
        dash.width = width;
        dash.columnWidth = (width - 40) / 6;
        const adjusted = dash.fitCalendar(saved);
        const before = grid.packCards(adjusted, order, 6, width, 8, 96, false);
        const display = dash.alignOverview(adjusted);
        for (const rtl of [true, false]) {
            const after = grid.packCards(display, order, 6, width, 8, 96, rtl);
            assert.equal(after.totalHeight, before.totalHeight);
            assert.ok(after.slots[2].w >= 330 && after.slots[2].h >= 368);
            const occupied = new Set();
            for (const s of after.slots) {
                assert.ok(s.x > -0.001 && s.x + s.w < width + 0.001);
                for (let row = s.row; row < s.row + s.rows; ++row)
                    for (let col = s.col; col < s.col + s.cols; ++col) {
                        assert.ok(!occupied.has(row * 6 + col));
                        occupied.add(row * 6 + col);
                    }
            }
            assert.equal(occupied.size, after.rows * 6, "keine leere Rasterzelle bei " + width);
        }
    }
    assert.deepEqual(saved, original);

    const adjusted = dash.fitCalendar(saved);
    for (const change of [{ col: 0, row: 6 }, { h: 3 }, { id: "media" }]) {
        dash.layoutItems = saved.map((c, i) => i === 4 ? { ...c, ...change } : c);
        const other = dash.fitCalendar(dash.layoutItems);
        assert.equal(dash.alignOverview(other), other);
    }
    dash.layoutItems = saved;
    dash.editMode = true;
    assert.equal(dash.alignOverview(dash.fitCalendar(saved)), saved);
    dash.editMode = false;
    dash.DashMetrics.gridColumns = 8;
    assert.equal(dash.alignOverview(adjusted), adjusted);
    dash.DashMetrics.gridColumns = 6;
    dash.DashRegistry.isCardAvailable = id => id !== "plugin_alpeSport";
    assert.equal(dash.alignOverview(adjusted), adjusted);
});

test("Im niedrigen Dashboard bleibt die fokussierte Sportkarte neben dem hohen Kalender lesbar", () => {
    const saved = JSON.parse(readFileSync(new URL("../../design/kde/settings.json", import.meta.url))).dashCards;
    const original = plain(saved);
    const metrics = vm.createContext({ gridColumns: 6, gridGap: 8, gridRowUnit: 96, minimumTabRows: 2 });
    for (const name of ["rowCapFor", "rowsForHeight"])
        method(source("DashMetrics"), name, metrics);
    const dash = vm.createContext({
        DashMetrics: metrics, DashRegistry: { isCardAvailable: () => true }, rowBudget: 2,
        layoutItems: saved, editMode: false, visible: true,
        calendarSize: { width: 372, height: 472 }
    });
    const qml = source("Overview/DashCardGrid");
    method(qml, "alignOverview", dash);
    method(qml, "fitCalendar", dash);
    for (const width of [751, 752, 832]) {
        dash.width = width;
        dash.columnWidth = (width - 40) / 6;
        const fitted = dash.fitCalendar(saved);
        assert.equal(fitted[2].w, width === 751 ? 4 : 3);
        assert.equal(fitted[2].h, 5);
        for (const available of [215, 303, 304, 407, 408, 720, 215]) {
            dash.rowBudget = metrics.rowCapFor(available);
            const aligned = dash.alignOverview(fitted);
            const result = grid.packCards(aligned, saved.map((_, i) => i), 6, width, 8, 96, false);
            for (const i of [3, 4]) {
                assert.ok(result.slots[i].h <= available, "Messung oder Spiel ausserhalb bei " + width + " × " + available);
                assert.ok(result.slots[i].h >= 200);
            }
            assert.ok(result.slots[2].h >= 472);
            if (available >= 408 && width >= 752)
                assert.equal(result.slots[2].y + result.slots[2].h, result.slots[4].y + result.slots[4].h);
        }
    }
    assert.deepEqual(saved, original);
});

test("Bei wenig Platz hält der Verlauf die Zeilen der fokussierten Karte frei", () => {
    const layout = vm.createContext({});
    method(source("DashPopout"), "focusFade", layout);
    vm.runInContext(readFileSync(new URL("../Alpe/Widgets/Reveal.js", import.meta.url), "utf8").replace(".pragma library", ""), layout);
    for (const [height, card, expected] of [[215,200,7], [304,304,1], [350,304,23], [380,304,24], [600,0,24], [165,200,24]]) {
        const fade = layout.focusFade(height, card, 24);
        assert.equal(fade, expected);
        if (!card || height < card)
            continue;
        for (const contentY of [0, 184, 205, 362]) {
            const y = layout.contentYFor({ contentY, height, contentHeight: 616, originY: 0 }, 208, 208 + card, fade, fade);
            assert.ok(208 + 12 >= y + fade);
            assert.ok(208 + card - 12 <= y + height - fade);
        }
    }
});

test("Bei einer erneuten Ladepause hat die jüngere Kartenwahl Vorrang", () => {
    const qml = source("Overview/DashCardGrid");
    const sport = { cardId: "plugin_alpeSport", loading: true };
    for (const newer of ["weather", "calendar", ""]) {
        const calls = [];
        const dash = vm.createContext({
            preferredFocusId: sport.cardId, openPendingDay: false, editMode: false, live: true, visible: true, enabled: true, activeFocus: true,
            Qt: { TabFocusReason: 1, BacktabFocusReason: 2 }, slotFor: () => sport, _focusReason: 0,
            cardFocusChanged(id) { calls.push(["Wahl", id, dash.pendingFocusId]); },
            focusSlot(slot, reason) { calls.push(["geladen", slot.cardId, reason]); },
            flashSlot: null
        });
        for (const name of ["focusPreferred", "slotLoaded", "noteSlotFocus"])
            method(qml, name, dash);
        assert.ok(dash.focusPreferred(3));
        assert.equal(dash.pendingFocusId, sport.cardId);
        if (newer)
            dash.noteSlotFocus({ cardId: newer });
        dash.slotLoaded(sport);
        dash.slotLoaded(sport);
        assert.equal(dash.pendingFocusId, "");
        assert.deepEqual(calls, newer ? [["Wahl", newer, ""]] : [["geladen", sport.cardId, 3]]);
    }
});

test("Die Ladereihenfolge und eine Bewegung aus dem Ursprung ändern die Tabfolge nicht", () => {
    const dash = vm.createContext({ I18n: { isRtl: false } });
    method(source("Overview/DashCardGrid"), "compareSlots", dash);
    const cards = [
        { id: "sport", x: 0, y: 0, slot: { x: 0, y: 200 } },
        { id: "calendar", x: 170, y: 0, slot: { x: 170, y: 0 } },
        { id: "weather", x: 0, y: 0, slot: { x: 0, y: 0 } }
    ];
    for (const rtl of [false, true]) {
        dash.I18n.isRtl = rtl;
        const order = rtl ? ["calendar", "weather", "sport"] : ["weather", "calendar", "sport"];
        for (const y of [0, 42, 200]) {
            cards[0].y = y;
            assert.deepEqual([...cards].sort(dash.compareSlots).map(card => card.id), order);
        }
    }
});

test("Ein inaktives Raster übergibt keine Taste an eine unsichtbar geladene Karte", () => {
    const sourceText = source("Overview/DashCardGrid");
    for (const cardId of ["calendar", "weather", "plugin_alpeSport"]) {
        const slot = { cardId };
        const dash = vm.createContext({
            editMode: false, live: false, visible: true, enabled: true,
            openPendingDay: false, activeFocus: true, pendingFocusId: cardId,
            focusSlot() { assert.fail("Nachgeladene Karte im verborgenen Raster"); }
        });
        method(sourceText, "slotLoaded", dash);
        evaluate(sourceText, "onLiveChanged", dash);
        assert.equal(dash.pendingFocusId, "");
        dash.live = true;
        dash.slotLoaded(slot);
        for (const flag of ["visible", "enabled", "live"]) {
            dash.pendingFocusId = cardId;
            dash[flag] = false;
            dash.slotLoaded(slot);
            dash[flag] = true;
            assert.equal(dash.pendingFocusId, "");
        }
    }
});

test("Während der Übergabe an Sport bleibt der Fokus beim sichtbaren Bereich", () => {
    const qml = source("OverviewTab");
    const calls = [];
    const grid = vm.createContext({
        focus: true, visible: true, enabled: true, live: true, editMode: false,
        Qt: { OtherFocusReason: 5 }, compactView: { focus: true },
        root: { sportId: "plugin_alpeSport", forceActiveFocus(reason) { calls.push(reason); } }
    });
    const owner = vm.createContext({ grid, sportId: grid.root.sportId, activeFocus: true });
    for (const id of ["", "calendar", "weather"]) {
        grid.pendingFocusId = id;
        evaluate(qml, "onPendingFocusIdChanged", grid);
        owner.activeFocus = false;
        evaluate(qml, "onActiveFocusChanged", owner);
        assert.equal(grid.pendingFocusId, id);
    }
    grid.pendingFocusId = grid.root.sportId;
    for (const key of ["visible", "enabled", "live", "editMode"]) {
        grid[key] = !grid[key];
        evaluate(qml, "onPendingFocusIdChanged", grid);
        grid[key] = !grid[key];
    }
    assert.deepEqual(calls, []);
    assert.ok(grid.focus && grid.compactView.focus);
    evaluate(qml, "onPendingFocusIdChanged", grid);
    assert.deepEqual(calls, [5]);
    assert.ok(!grid.focus && !grid.compactView.focus);
    owner.activeFocus = true;
    evaluate(qml, "onActiveFocusChanged", owner);
    assert.equal(grid.pendingFocusId, grid.root.sportId);
    owner.activeFocus = false;
    evaluate(qml, "onActiveFocusChanged", owner);
    assert.equal(grid.pendingFocusId, "");
});
