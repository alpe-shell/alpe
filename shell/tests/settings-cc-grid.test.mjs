import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";
import test from "node:test";
import { loadScript } from "./qml-script.mjs";

const store = loadScript(new URL("../Common/settings/SettingsStore.js", import.meta.url));

test("control center width percentages become square grid cells", () => {
    const migrated = store.migrateToVersion({
        configVersion: 26,
        controlCenterWidth: 800,
        controlCenterWidgets: [{ id: "wifi", width: 75 }, { id: "diskUsage", width: 25, mountPath: "/", instanceId: "disk" }, { id: "battery" }, { id: "plugin_x", width: 100, w: 3, h: 2, enabled: false }]
    }, 27);
    assert.equal(migrated.configVersion, 27);
    assert.equal(migrated.controlCenterColumns, 12);
    assert.equal(migrated.controlCenterWidth, undefined);
    assert.deepEqual(JSON.parse(JSON.stringify(migrated.controlCenterWidgets)), [{ id: "wifi", w: 6, h: 1 }, { id: "diskUsage", mountPath: "/", instanceId: "disk", w: 2, h: 1 }, { id: "battery", w: 4, h: 1 }, { id: "plugin_x", w: 6, h: 2, enabled: false }]);
    assert.equal(store.migrateToVersion(migrated, 27), null);
});

test("sparse settings migrate without inventing grid keys", () => {
    const sparse = store.migrateToVersion({ configVersion: 26 }, 27);
    assert.equal(sparse.controlCenterColumns, undefined);
    assert.equal(sparse.controlCenterWidgets, undefined);
});

test("header entries become a user row and lock, power and settings tiles", () => {
    const released = store.migrateToVersion({ configVersion: 18, controlCenterWidgets: [{ id: "wifi", width: 50 }] }, 35);
    assert.deepEqual(JSON.parse(JSON.stringify(released.controlCenterWidgets.map(w => [w.id, w.w, w.h, !!w.footer]))), [["user", 5, 1, false], ["settings", 1, 1, false], ["lock", 1, 1, false], ["power", 1, 1, false], ["wifi", 4, 1, false], ["runningApps", 4, 1, true]]);
});

test("the edit button is added once and keeps a placed one", () => {
    const migrated = store.migrateToVersion({ configVersion: 36, controlCenterWidgets: [{ id: "wifi", w: 4, h: 1 }] }, 37);
    assert.equal(migrated.configVersion, 37);
    assert.deepEqual(JSON.parse(JSON.stringify(migrated.controlCenterWidgets)), [{ id: "wifi", w: 4, h: 1 }, { id: "edit", enabled: true, w: 1, h: 1, small: true }]);
    const placed = store.migrateToVersion({ configVersion: 36, controlCenterWidgets: [{ id: "edit", w: 1, h: 1, col: 2, row: 0 }] }, 37);
    assert.deepEqual(JSON.parse(JSON.stringify(placed.controlCenterWidgets)), [{ id: "edit", w: 1, h: 1, col: 2, row: 0 }]);
    assert.equal(store.migrateToVersion({ configVersion: 36 }, 37).controlCenterWidgets, undefined);
});

test("footer entries form a row under the grid in footer order, fills sharing the spare width and end entries right-aligned", () => {
    const migrated = store.migrateToVersion({
        configVersion: 40,
        controlCenterFooterPosition: "top",
        controlCenterWidgets: [{ id: "edit", w: 1, h: 1, small: true, footer: true, footerEnd: true }, { id: "wifi", w: 4, h: 1, col: 0, row: 0 }, { id: "runningApps", w: 4, h: 1, col: 2, row: 1, footer: true, footerW: 3.5, footerFill: true }, { id: "bluetooth", w: 4, h: 1 }, { id: "volumeSlider", w: 4, h: 1, footer: true }]
    }, 41);
    assert.equal(migrated.configVersion, 41);
    assert.equal(migrated.controlCenterFooterPosition, undefined);
    assert.deepEqual(JSON.parse(JSON.stringify(migrated.controlCenterWidgets)), [{ id: "wifi", w: 4, h: 1, col: 0, row: 0 }, { id: "bluetooth", w: 4, h: 1 }, { id: "runningApps", w: 3, h: 1, col: 0, row: 1, small: true }, { id: "volumeSlider", w: 4, h: 1, col: 3, row: 1 }, { id: "edit", w: 1, h: 1, small: true, col: 7, row: 1 }]);
    assert.equal(store.migrateToVersion({ configVersion: 40 }, 41).controlCenterWidgets, undefined);
});

test("footer widths keep half steps, follow the saved column count and wrap when they overflow it", () => {
    const migrated = store.migrateToVersion({
        configVersion: 40,
        controlCenterColumns: 6,
        controlCenterWidgets: [{ id: "wifi", w: 6, h: 1 }, { id: "runningApps", w: 4, h: 1, footer: true, footerW: 3.5 }, { id: "battery", w: 4, h: 1, footer: true, footerW: 2 }, { id: "edit", w: 1, h: 1, footer: true, footerEnd: true }]
    }, 41);
    assert.deepEqual(JSON.parse(JSON.stringify(migrated.controlCenterWidgets)), [{ id: "wifi", w: 6, h: 1 }, { id: "runningApps", w: 3.5, h: 1, col: 0, row: 1, small: true }, { id: "battery", w: 2, h: 1, col: 3.5, row: 1, small: true }, { id: "edit", w: 1, h: 1, col: 0, row: 2, small: true }]);
});

test("tall footer entries shrink to one row, full-height ones keep theirs, and stale footer keys are dropped", () => {
    const migrated = store.migrateToVersion({
        configVersion: 40,
        controlCenterWidgets: [{ id: "diskUsage", w: 4, h: 2, footer: true }, { id: "bluetooth", w: 4, h: 1.5, footer: true }, { id: "user", w: 5, h: 2, footer: true }, { id: "wifi", w: 4, h: 2, col: 0, row: 1, footerW: 3, footerFill: true, footer: false }]
    }, 41);
    assert.deepEqual(JSON.parse(JSON.stringify(migrated.controlCenterWidgets)), [{ id: "wifi", w: 4, h: 2, col: 0, row: 1 }, { id: "diskUsage", w: 1, h: 1, col: 0, row: 2, small: true }, { id: "bluetooth", w: 1, h: 1, col: 1, row: 2, small: true }, { id: "user", w: 3, h: 2, col: 2, row: 2 }]);
});

test("Im begrenzten Kontrollzentrum folgen ganze Kacheln dem Tastaturfokus", () => {
    const qml = readFileSync(new URL("../Modules/ControlCenter/ControlCenterContent.qml", import.meta.url), "utf8");
    const control = qml.match(/property Item focusedControl: \{([\s\S]*?)\n    \}/);
    const reveal = qml.match(/function revealControl\(\) \{([\s\S]*?)\n    \}/);
    assert.ok(control && reveal, "Fokusziel und Scrollen sind erforderlich");
    const bounds = loadScript(new URL("../Alpe/Widgets/Reveal.js", import.meta.url));
    const viewport = {
        originY: 0, contentY: 0, contentHeight: 486, height: 318, contentItem: {}, stops: 0,
        stopMomentum() { this.stops++; },
        revealRange(top, bottom) { this.contentY = bounds.contentYFor(this, top, bottom, 24, 24); }
    };
    class Tile {
        parent = viewport.contentItem;
        height = 91;
        constructor(y) { this.y = y; }
        mapToItem(item) { assert.equal(item, viewport.contentItem); return { y: this.y }; }
    }
    const page = vm.createContext({
        activeFocus: true, visible: true, live: true, widgetSheetOpen: false,
        root: {}, Tiles: { CcTile: Tile }, contentFlickable: viewport, focusTip: {}, Qt: { callLater() {} }
    });
    function focus(item) {
        page.focusedItem = item;
        page.focusedControl = vm.runInContext("(() => {" + control[1] + "})()", page);
        vm.runInContext("(() => {" + reveal[1] + "})()", page);
    }
    const last = new Tile(395);
    focus({ parent: last });
    assert.equal(page.focusedControl, last);
    assert.equal(viewport.contentY, 168);
    focus({ parent: page.root });
    assert.equal(page.focusedControl, null);
    assert.equal(viewport.stops, 1);
    page.widgetSheetOpen = true;
    focus(new Tile(7));
    assert.equal(viewport.contentY, 168);
    page.widgetSheetOpen = false;
    focus(new Tile(7));
    assert.equal(viewport.contentY, 0);
    focus(new Tile(298));
    assert.equal(viewport.contentY, 95);
});

test("Hinweis zur fokussierten Kachel weicht nach der Rückkehr aus den Audiodetails aus", () => {
    const qml = readFileSync(new URL("../Modules/ControlCenter/ControlCenterContent.qml", import.meta.url), "utf8");
    const method = qml.match(/^    function reserveLabelSpace\([^)]*\) \{\n[\s\S]*?^    \}/m);
    assert.ok(method);
    const view = {
        originY: 0, height: 280, contentHeight: 486, contentY: 206,
        get revealInsetTop() { return this.revealInsetBottom; },
        get revealInsetBottom() {
            return context.focusTip.reserve ? context.labelFade(this.height, item.height, context.focusTip.reserve) : 24;
        }
    };
    const item = { width: 242, height: 91, mapToItem() { return { x: 258, y: 298 - view.contentY }; } };
    const window = { width: 510, height: view.height };
    const context = vm.createContext({ contentFlickable: view, focusTip: { target: item }, Theme: { spacingXS: 4, spacingXL: 24 } });
    const fade = qml.match(/^    function labelFade\([^)]*\) \{\n[\s\S]*?^    \}/m);
    assert.ok(fade);
    vm.runInContext(fade[0], context);
    vm.runInContext(method[0], context);
    function move(width, space) {
        context.reserveLabelSpace(window, width, space);
        return item.mapToItem().y;
    }
    assert.equal(move(230, 125), 92, "genug Platz links");
    assert.equal(move(340, 65), 92, "genug Platz unten");
    assert.equal(move(340, 125), 125);
    assert.equal(view.contentY, 173);
    assert.equal(move(340, 125), 125, "zweite Messung steht still");
    view.contentY = 133;
    assert.equal(move(340, 125), 165, "Kachel bleibt am unteren Rand");
    view.contentY = 206;
    window.height = view.height = 220;
    move(340, 125);
    assert.ok(item.mapToItem().y + item.height <= window.height - view.revealInsetBottom);
    assert.ok(view.contentY <= view.contentHeight - view.height);
    assert.equal(item.mapToItem().y, 125, "auch der volle Hinweis hat Platz");
    assert.equal(view.revealInsetBottom, 4);
    assert.equal(move(340, 125), 125, "keine zweite Bewegung");
    window.height = view.height = 318;
    assert.equal(view.revealInsetBottom, 24, "normaler Verlauf bei genügend Platz");
});

test("Sehr lange Fokusnamen nutzen ganze Zeilen bei unveränderter Schrift", () => {
    const qml = readFileSync(new URL("../Alpe/Widgets/AlpeTooltipV2.qml", import.meta.url), "utf8");
    const context = vm.createContext({});
    for (const name of ["labelPageHeight", "changePage"]) {
        const found = qml.match(new RegExp("^    function " + name + "\\([^)]*\\) \\{\\n[\\s\\S]*?^    \\}", "m"));
        assert.ok(found, name);
        vm.runInContext(found[0], context);
    }
    assert.equal(context.labelPageHeight(93, 3, 93), 93);
    assert.equal(context.labelPageHeight(124, 4, 93), 93);
    assert.equal(context.labelPageHeight(248, 8, 92), 62);
    assert.equal(context.labelPageHeight(248, 8, 30), 0);
    assert.equal(context.labelPageHeight(0, 0, -1), 0);
    context.root = { presenting: true, pageHeight: 93, pageOffset: 0 };
    context.textContent = { contentHeight: 248 };
    for (const [step, expected] of [[1, 93], [1, 155], [1, 155], [-1, 93], [-1, 0], [-1, 0]]) {
        assert.ok(context.changePage(step));
        assert.equal(context.root.pageOffset, expected);
    }
    context.root.presenting = false;
    assert.equal(context.changePage(1), false);
    context.root.presenting = true;
    context.root.pageHeight = 0;
    assert.equal(context.changePage(1), false);
});

test("Normale Hinweise passen sich der tatsächlich verfügbaren Breite an", () => {
    const qml = readFileSync(new URL("../Alpe/Widgets/AlpeTooltipV2.qml", import.meta.url), "utf8");
    const width = qml.match(/id: textContent\b[\s\S]*?^\s*width:\s*(.+)$/m);
    assert.ok(width);
    // Qt verkleinert den Inhalt bei Platzmangel um Rand und Innenabstand.
    // Vor der automatischen Platzwahl benötigt die Messung die natürliche Breite.
    const measure = (outer, natural, limit = 0) => vm.runInNewContext(width[1], {
        implicitWidth: natural,
        root: { lineLimit: limit, textLimit: limit || 300 },
        parent: { width: Math.min(outer - 32, natural, limit || 300) }
    });
    for (const w of [244, 280, 300, 324, 331, 332, 510]) {
        assert.equal(measure(w, 450), Math.min(w - 32, 300));
        assert.equal(measure(w, 93), 93);
    }
    assert.equal(measure(324, 463, 308), 308, "schmales Polster beim Messen");
    assert.equal(measure(510, 470, 478), 470);
    assert.equal(measure(324, 360, 292), 292);
});

test("Bei aktiver Bewegung passt der einzeilige Hinweis schon vor der Qt-Platzierung ins Fenster", () => {
    const qml = readFileSync(new URL("../Alpe/Widgets/AlpeTooltipV2.qml", import.meta.url), "utf8");
    const width = qml.match(/^    readonly property real textLimit: (.+)$/m);
    assert.ok(width);
    const screen = { width: 219 };
    const context = vm.createContext({ sourceWindow: screen, multiline: false,
        Style: { tooltipMaxWidth: 300 }, tooltip: { margins: 4, leftPadding: 12, rightPadding: 12 }, lineLimit: 0 });
    const measure = () => vm.runInContext(width[1], context);
    for (const w of [219, 218, 248, 300, 324, 332, 375, 1024]) {
        screen.width = w;
        assert.equal(measure(), Math.min(300, w - 32));
    }
    context.sourceWindow = null;
    assert.equal(measure(), 300);
    screen.width = 219;
    context.sourceWindow = screen;
    context.multiline = true;
    context.lineLimit = 203;
    assert.equal(measure(), 203);
    context.lineLimit = 0;
    context.multiline = false;
    screen.width = 0;
    assert.equal(measure(), 1);
});

test("Ein Hinweis hält die Breite beim Ausblenden und gibt den neuen Tastaturfokus sofort frei", () => {
    const read = name => readFileSync(new URL("../Alpe/Widgets/" + name + ".qml", import.meta.url), "utf8");
    const tip = read("AlpeTooltipV2");
    const host = read("AlpeTooltipHost");
    const layer = read("StateLayer");
    const screen = { width: 219 };
    const events = [];
    const context = vm.createContext({
        Style: { tooltipMaxWidth: 300 }, lineLimit: 0, sourceWindow: screen,
        tooltip: {
            parent: screen, margins: 4, leftPadding: 12, rightPadding: 12,
            close() { events.push("zu"); }
        },
        sourceItem: screen, fadeOut() { events.push("aus"); },
        tooltipLoader: { host: null, tip: null }, containsMouse: false, controlFocused: false
    });
    context.root = context;
    const width = tip.match(/^    readonly property real textLimit: (.+)$/m);
    const measure = () => vm.runInContext(width[1], context);
    for (const w of [219, 248, 324, 375]) {
        screen.width = w;
        context.sourceWindow = screen;
        const before = measure();
        context.sourceWindow = null;
        assert.equal(measure(), before);
        assert.equal(before, Math.min(w - 32, 300));
    }

    // Im Modell getrennt prüfen, ob der Abgang mit Tab das offene Fenster sofort schliesst.
    for (const [name, source] of [["hide", tip], ["dismiss", host]]) {
        const fn = source.match(new RegExp("^    function " + name + "\\([^\\n]*\\n[\\s\\S]*?^    }", "m"));
        assert.ok(fn);
        vm.runInContext(fn[0], context);
    }
    const visible = layer.match(/^    onControlFocusedChanged: \{([\s\S]+?)^    \}/m);
    assert.ok(visible);
    context.tooltipLoader.host = context;
    context.tooltipLoader.tip = context;
    vm.runInContext("(function () {" + visible[1] + "})()", context);
    assert.equal(events[0], "zu");
    assert.equal(context.sourceItem, null);
    assert.equal(context.shown, false);
    events.length = 0;
    context.containsMouse = true;
    vm.runInContext("(function () {" + visible[1] + "})()", context);
    assert.deepEqual(events, [], "Weiterhin über der Taste");
    context.dismiss();
    assert.deepEqual(events, ["aus"], "Bei normalem Verlassen bleibt der Übergang erhalten");

    // Erst nach dem Wechsel mit Tab rollt die bisherige Taste unter dem Zeiger weg.
    context.Qt = { TabFocusReason: 1, BacktabFocusReason: 2, MouseFocusReason: 0 };
    for (const reason of [0, 1, 2]) {
        events.length = 0;
        context.control = { focusReason: reason, activeFocus: false };
        context.sourceItem = screen;
        vm.runInContext("(function () {" + visible[1] + "})()", context);
        assert.deepEqual(events, reason ? ["zu"] : []);
    }
});

test("Beim erneuten Öffnen schliesst das Anhalten der alten Bewegung keinen neuen Hinweis", () => {
    const tip = readFileSync(new URL("../Alpe/Widgets/AlpeTooltipV2.qml", import.meta.url), "utf8");
    const finished = tip.match(/id: fadeMotion[\s\S]+?onRunningChanged: \{([\s\S]+?)^        \}/m);
    assert.ok(finished);
    let count = 0;
    const motion = vm.createContext({
        running: true, target: 0, root: { sourceItem: null },
        tooltip: { close() { count++; } }
    });
    const tick = () => vm.runInContext(finished[1], motion);
    tick();
    motion.root.sourceItem = {};
    motion.running = false;
    tick();
    motion.target = 1;
    motion.root.sourceItem = null;
    tick();
    assert.equal(count, 0);
    motion.target = 0;
    tick();
    assert.equal(count, 1);
});
