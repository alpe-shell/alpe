import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";

// Die Methoden der Oberfläche selbst verwenden. Die Ziele haben absichtlich keine festen Kinderpositionen.
function methods(scope, path, names) {
    const source = readFileSync(new URL("../" + path, import.meta.url), "utf8");
    const context = vm.createContext(scope);
    for (const name of names) {
        const fn = source.match(new RegExp("^    function " + name + "\\([^\\n]*\\n[\\s\\S]*?^    }", "m"));
        assert.ok(fn, name);
        vm.runInContext(fn[0].replace("(target: Item)", "(target)"), context);
    }
    return context;
}

function list() {
    const events = [];
    const scope = {
        currentKey: "cpu",
        shownEntries: ["cpu", "memory", "gpu", "disk"].map(key => ({ key })),
        hiddenEntries: [{ key: "virtual" }],
        toggle: { activeFocus: false },
        Qt: { TabFocusReason: 1 },
        selected: key => events.push(["wahl", key]),
        events
    };
    scope.root = scope;
    const targets = scope.shownEntries.concat(scope.hiddenEntries).map(({ key }) => ({
        key, activeFocus: false, visible: true, enabled: true,
        forceActiveFocus(reason) {
            targets.forEach(o => o.activeFocus = o === this);
            events.push(["fokus", key, reason]);
        }
    }));
    const rail = methods(scope, "Modules/ProcessList/DeviceRail.qml", ["focusAt", "focusSelection", "move", "restoreRow"]);
    rail.controlAt = index => targets[index] ?? null;
    return { rail, targets, events };
}

test("Pfeil nach Tab beginnt am fokussierten Gerät und nicht erneut an der offenen CPU", () => {
    const { rail, targets, events } = list();
    targets[2].activeFocus = true;
    rail.move(1);
    assert.deepEqual(events, [["fokus", "disk", 1], ["wahl", "disk"]]);
    rail.move(-1);
    assert.deepEqual(events.slice(-2), [["fokus", "gpu", 1], ["wahl", "gpu"]]);
});

test("Vom Schalter aus führen die Pfeile zu den angrenzenden Geräten", () => {
    for (const [step, target] of [[1, "virtual"], [-1, "disk"]]) {
        const { rail, events } = list();
        rail.toggle.activeFocus = true;
        rail.move(step);
        assert.deepEqual(events, [["fokus", target, 1], ["wahl", target]]);
    }
});

test("Die Rückkehr zum gewählten Gerät löst keine neue Wahl aus", () => {
    const { rail, events } = list();
    rail.currentKey = "virtual";
    rail.focusSelection();
    assert.deepEqual(events, [["fokus", "virtual", 1]]);
    rail.currentKey = "entfernt";
    rail.focusSelection();
    assert.deepEqual(events[1], ["fokus", "cpu", 1]);
});

test("Ein inzwischen ausgeblendetes oder fehlendes Ziel wird nicht bedient", () => {
    const { rail, targets, events } = list();
    targets[0].activeFocus = true;
    targets[1].visible = false;
    rail.move(1);
    targets[1].visible = true;
    targets[1].enabled = false;
    rail.move(1);
    rail.shownEntries = [];
    rail.hiddenEntries = [];
    rail.move(-1);
    rail.focusSelection();
    assert.deepEqual(events, []);
});

function detail() {
    const scope = { Theme: { spacingL: 16, fontSizeMedium: 14, fontSizeSmall: 12, spacingS: 8 }, Math };
    const devices = methods(scope, "Modules/ProcessList/DevicePane.qml", ["separateActions"]);
    const cpu = methods({ Theme: scope.Theme, Math }, "Modules/ProcessList/CpuPane.qml", ["threadColumns"]);
    return { cpu, devices };
}

test("Bei zu wenig Platz stehen die Diagrammtasten unter dem Gerätetitel", () => {
    const { devices } = detail();
    assert.equal(devices.separateActions(316, 160), false);
    assert.equal(devices.separateActions(315, 160), true);
    assert.equal(devices.separateActions(140, 0), false);
    devices.Theme.fontSizeMedium = 28;
    assert.equal(devices.separateActions(384, 290), true);
    assert.equal(devices.separateActions(586, 290), false);
});

test("Die Zellen lassen Platz für Index und vollen Messwert, auch bei vielen Threads", () => {
    const { cpu } = detail();
    for (const count of [0, 1, 12, 16, 32, 128, 256]) {
        for (const minWidth of [66, 88, 137]) {
            for (let width = 0; width < 1450; width += 5) {
                const n = cpu.threadColumns(width, minWidth, 8, count);
                assert.ok(n >= 1 && n <= 8 && n <= Math.max(1, count));
                assert.ok(n === 1 || n * minWidth + (n - 1) * 8 <= width);
                assert.ok(n >= Math.min(8, count) || (n + 1) * minWidth + n * 8 > width);
            }
        }
    }
});

test("Die neu geöffnete Statistik gehört zusammen mit ihrer Taste in den sichtbaren Bereich", () => {
    const revealed = [];
    const s = {
        visible: true,
        advancedGrid: { y: 834, height: 96, visible: false },
        advancedHeader: { y: 766, height: 52, visible: true },
        stopMomentum() {},
        revealRange: (...args) => revealed.push(args)
    };
    const pane = methods(s, "Modules/ProcessList/DevicePane.qml", ["revealAdvanced"]);
    s.pendingToggle = true;
    pane.revealAdvanced();
    s.advancedGrid.visible = true;
    pane.revealAdvanced(); // Fokus hat den Schalter bereits verlassen
    s.pendingToggle = true;
    pane.revealAdvanced();
    s.visible = false;
    s.pendingToggle = true;
    pane.revealAdvanced();
    assert.deepEqual(revealed, [[766, 818], [766, 930]]);
});

test("Nur ein sichtbares Fokusziel der eigenen Seite führt den Ausschnitt nach", () => {
    const contentItem = {};
    const revealed = [];
    const control = {
        visible: true,
        activeFocus: true,
        parent: { parent: contentItem },
        width: 44,
        height: 44,
        mapToItem(to, rect) {
            assert.equal(to, contentItem);
            return { ...rect, y: 918 };
        }
    };
    const s = {
        root: {}, visible: true, contentItem, focusedControl: control,
        Qt: { rect: (x, y, width, height) => ({ x, y, width, height }) },
        stopMomentum() {},
        revealRange: (...args) => revealed.push(args)
    };
    const pane = methods(s, "Modules/ProcessList/DevicePane.qml", ["revealControl"]);
    pane.revealControl();
    control.activeFocus = false;
    pane.revealControl();
    control.activeFocus = true;
    control.visible = false;
    pane.revealControl();
    control.visible = true;
    control.parent = { parent: {} };
    pane.revealControl();
    assert.deepEqual(revealed, [[918, 962]]);
});

test("In der einzelnen Geräteliste blättern die Pfeile ohne eine Detailseite zu öffnen", () => {
    const { rail, events } = list();
    rail.focusOnly = true;
    rail.focusSelection();
    rail.move(1);
    rail.move(1);
    rail.move(-1);
    assert.deepEqual(events, ["cpu", "memory", "gpu", "memory"].map(key => ["fokus", key, 1]));
});

function monitor() {
    const trace = [];
    const pin = name => ({ visible: true, forceActiveFocus: () => trace.push(name) });
    const devices = { visible: true, focusSelection: () => trace.push("Gerät") };
    const backButton = pin("Zurück");
    const performancePage = methods({
        visible: true, compact: true, deviceOpen: false, devices, backTarget: backButton, currentKey: "cpu",
        activeKey: "cpu", Qt: { TabFocusReason: 1 },
        get atDevice() { return this.deviceOpen && this.compact; }
    }, "Modules/ProcessList/PerformanceView.qml", ["chooseDevice", "focusDevice", "restoreDevice", "showDevices", "verifyDevice"]);
    const window = methods({
        visible: true, mainColumn: { visible: true }, overlayOpen: false, compact: true,
        currentTab: 0, atSections: true, performancePage, backButton, searchField: pin("Suche"),
        viewNavigation: { ...pin("Leiste"), implicitHeight: 292 }, railWidth: 96,
        Theme: { navigationRailWidth: 96, spacingS: 8, spacingXL: 24, windowInset: 12, minimumTouchTargetSize: 48 },
        sectionList: { focusIndex: i => trace.push("Bereich " + i) },
        Qt: { TabFocusReason: 1 },
        get sectionsVisible() { return this.compact && this.atSections; }
    }, "Modals/ProcessListModal.qml", ["focusPage", "openPage", "goBack", "needsPages"]);
    return { trace, window, page: performancePage, devices };
}

test("Bereich, Gerät und zwei Rückwege behalten die Auswahl und geben den Fokus zurück", () => {
    const { trace, window, page } = monitor();
    assert.equal(window.goBack(), false);
    window.openPage(1);
    assert.equal(trace.at(-1), "Gerät");
    page.chooseDevice("memory");
    assert.equal(page.atDevice, true);
    assert.equal(trace.at(-1), "Zurück");
    assert.equal(window.goBack(), true);
    assert.equal(page.atDevice, false);
    assert.equal(trace.at(-1), "Gerät");
    assert.equal(window.goBack(), true);
    assert.equal(window.sectionsVisible, true);
    assert.equal(trace.at(-1), "Bereich 1");
    window.openPage(1);
    assert.equal(page.currentKey, "memory");
    assert.equal(page.deviceOpen, false);
    assert.equal(trace.at(-1), "Gerät");
});

test("Die Suche öffnet zuerst die Prozesse und belegt kein verborgenes Eingabefeld", () => {
    const { trace, window } = monitor();
    window.openPage(1);
    window.openPage(0);
    assert.equal(window.currentTab, 0);
    assert.equal(window.sectionsVisible, false);
    assert.equal(trace.at(-1), "Suche");
    window.goBack();
    assert.equal(trace.at(-1), "Bereich 0");
    const count = trace.length;
    window.mainColumn.visible = false;
    window.focusPage();
    assert.equal(trace.length, count);
});

test("Die Detailseite weicht erst bei Wegfall des aktiven Geräts", () => {
    const { page, trace, window } = monitor();
    window.openPage(1);
    page.chooseDevice("net:test");
    page.activeKey = "net:test";
    page.verifyDevice();
    assert.equal(page.atDevice, true);
    assert.equal(trace.at(-1), "Zurück");
    page.activeKey = "cpu";
    page.verifyDevice();
    assert.equal(page.atDevice, false);
    assert.equal(trace.at(-1), "Gerät");
});

test("Ein offener Dialog sperrt den Rückweg und die verborgene Navigation", () => {
    const { page, window, trace } = monitor();
    window.openPage(1);
    page.chooseDevice("memory");
    window.overlayOpen = true;
    trace.length = 0;
    assert.equal(window.goBack(), false);
    window.focusPage();
    assert.equal(page.atDevice, true);
    assert.deepEqual(trace, []);
});

test("Mehr Platz stellt alle Spalten wieder her, kurze und vergrösserte Ansichten nutzen einzelne Seiten", () => {
    const { page, window, devices, trace } = monitor();
    for (const [w, h, em, narrow] of [[375, 512, 14, true], [672, 476, 14, true], [832, 556, 14, false],
        [832, 556, 28, true], [1200, 320, 14, true], [1920, 960, 28, false]]) {
        assert.equal(window.needsPages(w, h, em), narrow);
    }
    window.openPage(1);
    page.chooseDevice("memory");
    page.compact = window.compact = false;
    devices.focusSelection = () => { page.deviceOpen = false; trace.push("Wahl"); };
    page.restoreDevice();
    assert.equal(trace.at(-1), "Wahl");
    assert.equal(window.goBack(), false);
    assert.equal(page.atDevice, false);
    page.compact = true;
    assert.equal(page.atDevice, true);
    assert.equal(page.currentKey, "memory");
});

test("Die Wahl einer anderen Seite deckt die Prozesstabelle auch kurzzeitig nicht auf", () => {
    for (const target of [1, 2, 3, 0]) {
        const { window } = monitor();
        let atSections = true;
        const shown = [];
        Object.defineProperty(window, "atSections", {
            get: () => atSections,
            set(value) {
                atSections = value;
                if (!value)
                    shown.push(window.currentTab);
            }
        });
        window.openPage(target);
        assert.deepEqual(shown, [target]);
    }
});

test("Bei ausgefallenem Dienst oder offenem Blatt gilt keine verdeckte Bereichswahl", () => {
    for (const offline of [false, true]) {
        const { window, trace } = monitor();
        window.mainColumn.visible = !offline;
        window.overlayOpen = !offline;
        for (const index of [1, 0, 2, 3]) {
            window.openPage(index);
            assert.equal(window.currentTab, 0);
            assert.equal(window.sectionsVisible, true);
        }
        assert.deepEqual(trace, []);
    }
});

test("Ein verschwundenes Gerät öffnet sich nach Verkleinern und Wiederkehr nicht von selbst", () => {
    for (const compact of [true, false]) {
        const { page, trace } = monitor();
        page.chooseDevice("net:test");
        page.compact = compact;
        trace.length = 0;
        page.activeKey = "cpu";
        page.verifyDevice();
        assert.equal(page.currentKey, "cpu");
        page.compact = true;
        assert.equal(page.atDevice, false);
        assert.deepEqual(trace, compact ? ["Gerät"] : []);
    }
});

test("Nach dem Platzieren der Geräte wird nur die dann fokussierte Zeile eingeblendet", () => {
    const path = "Modules/ProcessList/DeviceRail.qml";
    const source = readFileSync(new URL("../" + path, import.meta.url), "utf8");
    const handler = source.match(/^ +onPositioningComplete: (.+)$/m);
    assert.ok(handler);
    const { rail, targets } = list();
    const queue = [];
    const seen = [];
    const scope = {
        root: rail, activeFocus: true, toggle: rail.toggle, shownEntries: rail.shownEntries, hiddenEntries: rail.hiddenEntries,
        controlAt: rail.controlAt, flick: { height: 380, contentItem: {}, stopMomentum() {}, revealRange(a, b) { seen.push([a, b]); } },
        Qt: { callLater: f => queue.push(f) }
    };
    const model = methods(scope, path, ["reveal", "revealFocus"]);
    rail.activeFocus = true;
    rail.revealFocus = model.revealFocus;
    targets[3].activeFocus = true;
    vm.runInContext(handler[1], model);
    targets[3].activeFocus = false;
    Object.assign(targets[4], { activeFocus: true, height: 56, mapToItem: () => ({ y: 574 }) });
    queue.shift()();
    assert.deepEqual(seen, [[574, 630]]);
    vm.runInContext(handler[1], model);
    model.activeFocus = rail.activeFocus = false;
    queue.shift()();
    vm.runInContext(handler[1], model);
    assert.equal(queue.length, 0);
    assert.equal(seen.length, 1);
});

test("Die Geräteliste hält die fokussierte Kennung nach dem Sortieren und respektiert andere Ziele", () => {
    const { rail, targets, events } = list();
    Object.assign(rail, { focusedKey: "gpu", activeFocus: true, visible: true, enabled: true });
    targets[2].activeFocus = true;
    rail.restoreRow();
    assert.deepEqual(events, []);
    rail.shownEntries.unshift(rail.shownEntries.pop());
    // Die physischen Zeilen behalten ihre Namen im Protokoll, die Geräte wandern um eine Zeile.
    rail.restoreRow();
    assert.equal(targets[3].activeFocus, true);
    assert.deepEqual(events, [["fokus", "disk", 1]]);
    events.length = 0;
    for (const prop of ["visible", "enabled", "activeFocus"]) {
        rail[prop] = false;
        rail.focusedKey = "memory";
        rail.restoreRow();
        rail[prop] = true;
    }
    rail.toggle.activeFocus = true;
    rail.restoreRow();
    assert.deepEqual(events, []);
    rail.toggle.activeFocus = false;
    rail.focusedKey = "entfernt";
    rail.restoreRow();
    assert.equal(targets[1].activeFocus, true);
    assert.deepEqual(events, [["fokus", "memory", 1]]);
});

function table() {
    const calls = [];
    const rows = [{ pid: 81, startTime: 1 }, { pid: 82, startTime: 2 }, { pid: 83, startTime: 3 }];
    const view = methods({
        active: true, visible: true, enabled: true, rowsReady: true, cachedProcesses: rows, filteredProcesses: rows,
        selectedIndex: -1, keyboardNavigationActive: false, expandedPid: "",
        nameHeader: { forceActiveFocus: () => calls.push("Kopf") },
        processListView: { activeFocus: true, revealIndex: i => calls.push(i) },
        revealExpanded: { restart() {} },
        contextMenu: { requestAction() { calls.push(this.processData.pid); } },
        Qt: { BacktabFocusReason: 1, Key_K: 2, ControlModifier: 4 }
    }, "Modules/ProcessList/ProcessesView.qml", [
        "sameProcess", "replaceRows", "refreshValues", "updateProcesses", "rowAt", "focusRow", "toggleExpand",
        "requestAction", "ensureVisible", "clearSelection", "handleKey"
    ]);
    return { view, rows, calls };
}

test("Eine frühe Filteränderung darf die Prozesstabelle beim Öffnen nicht leeren", () => {
    for (const data of [undefined, []]) {
        const { view, rows, calls } = table();
        view.rowsReady = false;
        view.filteredProcesses = undefined;
        view.cachedProcesses = data;
        view.updateProcesses();
        assert.equal(view.cachedProcesses, data);
        view.filteredProcesses = rows;
        view.updateProcesses();
        assert.equal(view.cachedProcesses, data);
        view.cachedProcesses = [];
        view.rowsReady = true;
        view.updateProcesses();
        assert.equal(view.cachedProcesses, rows);
        view.filteredProcesses = [];
        view.updateProcesses();
        assert.equal(view.cachedProcesses.length, 0);
        assert.deepEqual(calls, []);
    }
});

test("Beim Wechsel der fokussierten Zeile folgen Auswahl, Details und Menü derselben Kennung", () => {
    const { view, rows, calls } = table();
    view.focusRow(0, rows[0]);
    view.focusRow(1, rows[1]);
    view.focusRow(0, rows[1]);
    view.requestAction(1, "quit", rows[0]);
    assert.equal(view.selectedIndex, 1);
    view.toggleExpand();
    assert.equal(view.expandedPid, "82");
    view.filteredProcesses = [rows[1], rows[0]];
    view.refreshValues();
    assert.equal(view.selectedIndex, 1);
    view.updateProcesses();
    assert.equal(view.selectedIndex, 0);
    assert.equal(view.expandedPid, "82");
    view.handleKey({ key: 2, modifiers: 4 });
    assert.deepEqual(calls, [0, 1, 82]);
});

test("Eine fehlende Messung oder neu belegte Kennung hebt die Auswahl ohne Ersatzziel auf", () => {
    for (const refresh of ["refreshValues", "updateProcesses"]) {
        for (const mode of ["leer", "entfernt", "ersetzt"]) {
            const { view, rows, calls } = table();
            view.focusRow(1, rows[1]);
            view.toggleExpand();
            view.filteredProcesses = mode === "leer" ? [] : mode === "entfernt" ? [rows[2]] : [{ pid: 82, startTime: 99 }];
            view.requestAction(1, "quit");
            view[refresh]();
            view.handleKey({ key: 2, modifiers: 4 });
            assert.equal(view.selectedIndex, -1);
            assert.equal(view.keyboardNavigationActive, false);
            assert.equal(view.expandedPid, "");
            assert.deepEqual(calls, [1, "Kopf"]);
            if (mode === "leer")
                assert.equal(view.cachedProcesses.length, 0);
        }
    }
});

test("Verdeckte oder gesperrte Tabellen übergeben auch bei direkter Weiterleitung kein Ziel", () => {
    for (const [key, value] of [["visible", false], ["enabled", false], ["active", false], ["menu", true], ["confirmation", true]]) {
        const { view, rows, calls } = table();
        view.focusRow(1, rows[1]);
        if (key === "menu")
            view.contextMenu.visible = value;
        else if (key === "confirmation")
            view.contextMenu.confirmationOpen = value;
        else
            view[key] = value;
        view.focusRow(2, rows[2]);
        view.toggleExpand();
        view.requestAction(1, "quit");
        view.handleKey({ key: 2, modifiers: 4 });
        assert.equal(view.selectedIndex, 1);
        assert.equal(view.expandedPid, "");
        assert.deepEqual(calls, [1]);
    }
});

test("Im Gerätedetail liegt jede Messzeile einmal ganz im Lesebereich", () => {
    const Qt = { Key_PageUp: 1, Key_PageDown: 2, Key_Home: 3, Key_End: 4, KeypadModifier: 16, NoModifier: 0, ShortcutFocusReason: 7 };
    for (const size of [12, 18, 24]) {
        const events = [];
        const view = methods({
            Qt, Window: { window: null },
            visible: true, enabled: true, originY: -16, contentY: -16, contentHeight: 2410,
            revealInsetTop: 24, revealInsetBottom: 24, height: 336,
            Theme: { listItemHeight: 52, fontSizeSmall: size, spacingXL: 24, spacingL: 16 },
            stopMomentum: () => events.push("Halt"),
            reading: { pendingKeys: [], forceActiveFocus: reason => events.push(reason) }, restoreReading() {}
        }, "Modules/ProcessList/DevicePane.qml", ["pageStep", "scrollKey", "movePage"]);
        const press = (key, modifiers = 0) => {
            const event = { key, modifiers, accepted: false };
            view.scrollKey(event);
            return event.accepted;
        };
        assert.ok(!press(9) && !press(Qt.Key_End, 8));
        assert.equal(events.length, 0);
        const last = view.originY + view.contentHeight - view.height;
        const visible = [];
        do {
            const top = view.contentY;
            visible.push([top + (top === view.originY ? 0 : 24), top + view.height - (top === last ? 0 : 24)]);
            if (top === last)
                break;
            assert.ok(press(Qt.Key_PageDown, Qt.KeypadModifier));
            assert.ok(view.contentY > top && view.contentY <= last);
            assert.deepEqual(events.splice(0), ["Halt", Qt.ShortcutFocusReason]);
        } while (true);
        const row = Math.max(52, size * 2 + 32);
        for (let y = view.originY; y + row <= view.originY + view.contentHeight; ++y)
            assert.ok(visible.some(([start, end]) => y >= start && y + row <= end));
        assert.ok(press(Qt.Key_PageUp) && view.contentY < last);
        assert.ok(press(Qt.Key_Home) && view.contentY === view.originY);
        assert.ok(press(Qt.Key_End) && view.contentY === last);
        view.height = view.contentHeight;
        assert.ok(!press(Qt.Key_Home));
        const before = view.reading.offset;
        assert.ok(before > 0);
        view.reading.activeFocus = true;
        assert.ok(!press(Qt.Key_Home, 8));
        assert.equal(view.reading.offset, before);
        assert.ok(press(Qt.Key_Home));
        assert.equal(view.reading.offset, 0);
        assert.ok(!press(Qt.Key_Home));
        view.height = 336;
        view.enabled = false;
        assert.ok(!press(Qt.Key_PageDown));
        view.enabled = true;
        view.visible = false;
        assert.ok(!press(Qt.Key_PageUp));
    }
});

test("Nur überhohe Softwareansichten benötigen eine eigene Zeichenfläche für Kurven und Symbole", () => {
    for (const name of ["DeviceRail", "DevicePane"]) {
        const source = readFileSync(new URL("../Modules/ProcessList/" + name + ".qml", import.meta.url), "utf8");
        const guard = source.match(/^ +layer\.enabled: (.+)$/m);
        assert.ok(guard, name);
        const context = vm.createContext({ GraphicsInfo: { Software: 1, api: 1 }, contentHeight: 654, height: 404 });
        const checks = [
            [1, 404, true], [1, 654, false], [1, 700, false],
            [2, 404, false], [0, 404, false], [1, 653, true]
        ];
        for (const [api, height, active] of checks) {
            context.GraphicsInfo.api = api;
            context.height = height;
            assert.equal(vm.runInContext(guard[1], context), active, name);
        }
    }
});

test("Bei fehlenden Threadwerten wechselt der Fokus nur von der ausgeblendeten Wahl in den Lesebereich", () => {
    const moves = [];
    const detail = methods({
        visible: true, Qt: { OtherFocusReason: 7 },
        reading: { forceActiveFocus(reason) { moves.push(reason); } }
    }, "Modules/ProcessList/DevicePane.qml", ["releaseChoice"]);
    const choice = { activeFocus: true, visible: true };
    detail.releaseChoice(choice);
    choice.visible = false;
    detail.visible = false;
    detail.releaseChoice(choice);
    detail.visible = true;
    choice.activeFocus = false;
    detail.releaseChoice(choice);
    assert.deepEqual(moves, []);
    choice.activeFocus = true;
    detail.releaseChoice(choice);
    assert.deepEqual(moves, [7]);
    choice.visible = true;
    detail.releaseChoice(choice);
    assert.deepEqual(moves, [7], "Neue Werte holen den Fokus nicht zurück");
    const cpu = readFileSync(new URL("../Modules/ProcessList/CpuPane.qml", import.meta.url), "utf8");
    assert.match(cpu, /onVisibleChanged:\s*root\.releaseChoice\(modes\)/);
});

test("Ein verschobenes Ziel wird nach dem Layout neu gemessen und nur bei aktivem Fokus eingeblendet", () => {
    const calls = [];
    const pending = [];
    const detail = methods({
        visible: true, reading: { activeFocus: false }, contentItem: {}, pendingToggle: false, moving: false, isMomentumActive: false,
        Qt: { callLater(f) { pending.push(f); }, rect(x, y, width, height) { return { x, y, width, height }; } },
        stopMomentum() {}, revealRange(top, bottom) { calls.push([top, bottom]); },
        revealAdvanced() { calls.push("Erweitert"); }
    }, "Modules/ProcessList/DevicePane.qml", ["revealControl"]);
    detail.root = detail;
    const source = readFileSync(new URL("../Modules/ProcessList/DevicePane.qml", import.meta.url), "utf8");
    const layout = source.match(/^    onContentHeightChanged: \{([\s\S]+?)^    \}/m);
    assert.ok(layout);
    const change = () => vm.runInContext(layout[1], detail);
    const target = detail.focusedControl = {
        parent: detail.contentItem, visible: true, activeFocus: true, width: 44, height: 44, y: 359,
        mapToItem(parent, rect) { assert.equal(parent, this.parent); return { ...rect, y: this.y }; }
    };
    change();
    target.y = 847;
    pending.shift()();
    assert.deepEqual(calls, [[847, 891]]);
    change();
    target.activeFocus = false;
    pending.shift()();
    for (const key of ["moving", "isMomentumActive"]) {
        detail[key] = true;
        change();
        detail[key] = false;
    }
    assert.equal(pending.length, 0);
    detail.pendingToggle = true;
    change();
    pending.shift()();
    assert.deepEqual(calls, [[847, 891], "Erweitert"]);
});

test("Die Messlücke begrenzt den Ausschnitt vorübergehend, neue Eingaben haben Vorrang", () => {
    const reading = { activeFocus: true, offset: 232, pendingKeys: [] };
    const pane = methods({
        reading, visible: true, activeFocus: true, height: 356, contentHeight: 407,
        moving: false, isMomentumActive: false, verticalScrollBar: { pressed: false },
        originY: -12, contentY: 220, Qt: { OtherFocusReason: 7 }
    }, "Modules/ProcessList/DevicePane.qml", ["followScroll", "restoreReading"]);
    pane.root = {};
    pane.contentItem = {};
    pane.restoreReading();
    assert.equal(pane.contentY, 51 - 12);
    assert.equal(reading.offset, 232);
    pane.contentHeight = 895;
    pane.restoreReading();
    assert.equal(pane.contentY, 232 - 12);
    pane.contentY = 0;
    pane.followScroll();
    pane.restoreReading();
    assert.equal(pane.contentY, 0);
    reading.activeFocus = false;
    pane.contentY = 359 - 12;
    pane.restoreReading();
    assert.equal(pane.contentY, 359 - 12);
    const button = pane.focusedControl = {
        activeFocus: true, height: 44, y: 308,
        mapToItem(item) { assert.equal(item, pane.root); return { y: this.y }; }
    };
    reading.forceActiveFocus = reason => {
        assert.equal(reason, 7);
        reading.activeFocus = true;
    };
    pane.followScroll();
    assert.equal(reading.activeFocus, false);
    button.y = 488;
    button.parent = {};
    pane.followScroll();
    assert.equal(reading.activeFocus, false);
    button.parent = { parent: pane.contentItem };
    pane.followScroll();
    assert.equal(reading.activeFocus, true);
    assert.equal(reading.offset, 359);
    for (const busy of ["moving", "isMomentumActive"]) {
        pane.contentY = 2;
        pane[busy] = true;
        pane.restoreReading();
        assert.equal(pane.contentY, 2);
        pane[busy] = false;
    }
    pane.restoreReading();
    assert.equal(pane.contentY, 359 - 12);
});

test("Nur ein wirksamer Radschritt meldet einen geänderten Ausschnitt", () => {
    for (const horizontal of [false, true]) {
        let changes = 0;
        const view = methods({
            horizontal, contentY: 0, contentX: 0, _axisMax: () => 120,
            wheelScrolled: () => { changes++; }
        }, "Alpe/Widgets/AlpeFlickable.qml", ["_axisPos", "_scrollTo"]);
        for (const offset of [0, -10, 20, 20, 121, 130])
            view._scrollTo(offset);
        assert.equal(changes, 2);
        assert.equal(view._axisPos(), 120);
        assert.equal(horizontal ? view.contentY : view.contentX, 0);
    }
});

test("Die CPU-Leseposition kehrt nach einem grösseren Fenster und einer Messlücke zurück", () => {
    const path = "Modules/ProcessList/DevicePane.qml";
    const source = readFileSync(new URL("../" + path, import.meta.url), "utf8");
    const pending = [];
    const pane = methods({
        reading: { activeFocus: true, offset: 232 }, visible: true, height: 356, contentHeight: 895,
        moving: false, isMomentumActive: false, verticalScrollBar: { pressed: false },
        pendingToggle: false, originY: -12, contentY: 220, Qt: { callLater(f) { pending.push(f); } },
        revealControl() {}
    }, path, ["restoreReading"]);
    const height = source.match(/^    onHeightChanged: (\{[\s\S]+?^    \}|[^\n]+)/m);
    const content = source.match(/^    onContentHeightChanged: (\{[\s\S]+?^    \})/m);
    assert.ok(height && content);
    function change(property, event, value) {
        pane[property] = value;
        pane.contentY = Math.min(pane.contentY, pane.originY + Math.max(0, pane.contentHeight - pane.height));
        vm.runInContext(event[1], pane);
        assert.ok(pending.length);
        for (const f of pending.splice(0))
            f();
        return pane.contentY - pane.originY;
    }
    assert.equal(change("height", height, 920), 0);
    assert.equal(change("height", height, 356), 232);
    assert.equal(change("contentHeight", content, 407), 51);
    assert.equal(change("height", height, 766), 0);
    assert.equal(change("contentHeight", content, 895), 129);
    assert.equal(change("height", height, 356), 232);
    assert.equal(change("height", height, 766), 129);
    pane.reading.offset = 69;
    assert.equal(change("height", height, 356), 69);
    pane.reading.activeFocus = false;
    pane.contentY = pane.originY;
    assert.equal(change("height", height, 413), 0);
});

test("Bild ab vor dem Layout blättert vom gewählten Ausschnitt aus genau einmal weiter", () => {
    const path = "Modules/ProcessList/DevicePane.qml";
    const later = new Set();
    const Qt = { Key_PageUp: 1, Key_PageDown: 2, Key_Home: 3, Key_End: 4, KeypadModifier: 16, NoModifier: 0,
        ShortcutFocusReason: 7, callLater(fn) { later.add(fn); } };
    for (const oldHeight of [920, 766]) {
        const reading = { activeFocus: true, offset: 232, pendingKeys: [], forceActiveFocus() {} };
        const host = { height: 476, contentItem: { height: oldHeight + 120 } };
        const view = methods({
            Qt, reading, Window: { window: host }, visible: true, enabled: true,
            originY: -12, contentY: -12 + (oldHeight === 920 ? 0 : 129), height: oldHeight, contentHeight: 895,
            isMomentumActive: false, moving: false, verticalScrollBar: { pressed: false },
            stopMomentum() {}, pageStep() { return 232; }
        }, path, ["scrollKey", "movePage", "applyPendingKeys", "restoreReading", "followScroll"]);
        const press = key => {
            const event = { key, modifiers: 0, accepted: false };
            view.scrollKey(event);
            return event.accepted;
        };
        function flush() {
            const pending = [...later];
            later.clear();
            for (const fn of pending)
                fn();
        }

        assert.equal(press(17), false);
        assert.ok(press(Qt.Key_PageDown));
        flush(); // Das erste callLater kann noch die vorangehende Höhe sehen.
        assert.equal(reading.offset, 232);
        assert.deepEqual(reading.pendingKeys, [Qt.Key_PageDown]);
        host.contentItem.height = host.height;
        view.height = 356;
        view.applyPendingKeys();
        view.applyPendingKeys();
        assert.equal(view.contentY - view.originY, 464);
        assert.equal(reading.offset, 464);

        host.height = 600;
        assert.ok(press(Qt.Key_PageUp));
        assert.ok(press(Qt.Key_End));
        host.contentItem.height = host.height;
        view.height = 480;
        flush();
        assert.equal(reading.offset, 415);

        host.height = 476;
        assert.ok(press(Qt.Key_PageUp));
        view.contentY = view.originY + 182;
        view.followScroll();
        host.contentItem.height = host.height;
        view.height = 356;
        flush();
        assert.equal(reading.offset, 182);
        assert.equal(reading.pendingKeys.length, 0);
        host.height = 477;
        assert.ok(press(Qt.Key_End));
        reading.activeFocus = false;
        host.contentItem.height = host.height;
        flush();
        assert.equal(view.contentY - view.originY, 182);
    }
});

test("a pending page stops previous wheel movement and does not replace a clipped reading offset", () => {
    const path = "Modules/ProcessList/DevicePane.qml";
    const later = new Set();
    const Qt = { Key_PageUp: 1, Key_PageDown: 2, Key_Home: 3, Key_End: 4, KeypadModifier: 16, NoModifier: 0,
        ShortcutFocusReason: 7, callLater(fn) { later.add(fn); } };
    for (const key of [Qt.Key_PageDown, Qt.Key_End, Qt.Key_Home, Qt.Key_PageUp]) {
        const reading = { activeFocus: true, offset: 470, pendingKeys: [], forceActiveFocus() {} };
        const host = { height: 714, contentItem: { height: 1110 } };
        const view = methods({
            Qt, reading, Window: { window: host }, visible: true, enabled: true,
            originY: -12, contentY: -12 + 129, height: 990, contentHeight: 1119,
            isMomentumActive: true, moving: false, verticalScrollBar: { pressed: false },
            stopMomentum() { view.isMomentumActive = false; }, pageStep() { return 470; }
        }, path, ["scrollKey", "movePage", "applyPendingKeys", "restoreReading"]);
        const event = { key, modifiers: 0, accepted: false };
        view.scrollKey(event);
        assert.ok(event.accepted);
        assert.equal(view.isMomentumActive, false);
        for (const fn of later)
            fn();
        assert.equal(reading.offset, 470);
        assert.equal(reading.pendingKeys.length, 1);
        host.height = host.contentItem.height;
        view.applyPendingKeys();
        assert.equal(reading.pendingKeys.length, 0);
        assert.equal(reading.offset, key === Qt.Key_PageDown ? 470 : key === Qt.Key_End ? 129 : 0);
        later.clear();
    }
    const qml = readFileSync(new URL("../Modules/ProcessList/DevicePane.qml", import.meta.url), "utf8");
    const watched = [...qml.matchAll(/Connections\s*\{\s*target:\s*root\.Window\.(\w+)\s*function onHeightChanged\(\)\s*\{\s*if\s*\(reading.pendingKeys.length\)\s*Qt.callLater\(root.applyPendingKeys\);/g)];
    assert.deepEqual(watched.map(m => m[1]).sort(), ["contentItem", "window"]);
});
