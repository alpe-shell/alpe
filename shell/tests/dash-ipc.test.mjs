import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";
import test from "node:test";

const read = path => readFileSync(new URL(path, import.meta.url), "utf8");
const untype = body => body.replace(/\((.*?)\)(?:: \w+)? \{/, (_, params) => "(" + params.replace(/: \w+/g, "") + ") {").replace(/^ {4}/gm, "");

function functionsOf(source, names) {
    return names.map(name => untype(source.match(new RegExp(`^( {4}| {8})function ${name}\\([\\s\\S]*?^\\1\\}$`, "m"))[0]));
}

const ipc = read("../ShellIpc.qml");
const ipcBody = ipc.slice(ipc.indexOf("    function dashIslandActivity("), ipc.indexOf('        target: "dash"'));
const ipcFunctions = functionsOf(ipcBody, ["dashIslandActivity", "routeDashToIsland", "resolveDashPosition", "dashBar", "openDash", "dashOpenResult", "open", "openAt"]);
const registryFunctions = functionsOf(read("../Alpe/Dash/DashRegistry.qml"), ["hasTab", "indexId", "resolveId", "namedId", "isUnknownName"]);
const popout = read("../Widgets/AlpePopout.qml");

function shell({ bar = "A", loaded = true, ready = true } = {}) {
    const tabIds = ["overview", "media", "plugin_alpeSport"];
    const registry = vm.createContext({ tabIds, visibleTabIds: tabIds, defaultTabId: "overview" });
    for (const body of registryFunctions)
        vm.runInContext(body, registry);

    const calls = [];
    // triggerScreen bleibt leer, wie im echten Fenster: Beim Öffnen setzt setTriggerPosition nur screen.
    const dash = { shouldBeVisible: false, screen: null, triggerScreen: null, hoverDismissEnabled: true, requestTab: id => calls.push(["tab", id]) };
    const window = {
        screen: { name: bar },
        triggerDashTab(id, position) {
            calls.push(["trigger", id, position]);
            if (!ready)
                return false;
            // Wie PopoutManager: derselbe Auslöser auf demselben Bildschirm schliesst wieder.
            dash.shouldBeVisible = !(dash.shouldBeVisible && dash.screen?.name === this.screen.name);
            dash.screen = this.screen;
            return true;
        }
    };
    const root = { getPreferredBar: () => window, dashPopoutLoaderRef: { item: loaded ? dash : null } };
    const context = vm.createContext({ root, DashRegistry: registry, PopoutService: { routeToIsland: () => false } });
    for (const body of ipcFunctions)
        vm.runInContext(body, context);
    root.openDash = context.openDash;
    root.dashOpenResult = context.dashOpenResult;
    root.resolveDashPosition = context.resolveDashPosition;
    return { context, dash, window, calls };
}

test("opening a page twice keeps the dashboard open", () => {
    const { context, dash, calls } = shell();
    for (const tab of ["plugin_alpeSport", "plugin_alpeSport", "media", "media", "overview"]) {
        assert.equal(context.open(tab), "DASH_OPEN_SUCCESS");
        assert.equal(dash.shouldBeVisible, true, tab);
    }
    assert.deepEqual(calls, [["trigger", "plugin_alpeSport", ""], ["tab", "plugin_alpeSport"], ["tab", "media"], ["tab", "media"], ["tab", "overview"]]);
});

test("a dashboard opened by hovering stays once it is asked for", () => {
    const { context, dash } = shell();
    dash.shouldBeVisible = true;
    dash.screen = { name: "A" };
    context.open("media");
    assert.equal(dash.hoverDismissEnabled, false);
});

test("an open dashboard moves when the bar is on another screen", () => {
    const { context, dash, window, calls } = shell();
    context.open("media");
    window.screen = { name: "B" };
    context.open("media");
    assert.equal(dash.shouldBeVisible, true);
    assert.equal(dash.screen.name, "B");
    assert.deepEqual(calls, [["trigger", "media", ""], ["trigger", "media", ""]]);
});

test("the popout really records its screen in screen", () => {
    const body = popout.match(/^ {4}function setTriggerPosition\([\s\S]*?^ {4}\}$/m)[0];
    assert.match(body, /^ {8}screen = targetScreen;$/m);
    assert.doesNotMatch(body, /triggerScreen/);
});

test("an unknown page name opens the first page and says so", () => {
    const { context, calls } = shell();
    assert.equal(context.open("sport"), "DASH_OPEN_DEFAULT_TAB");
    assert.equal(context.openAt("sport", "left"), "DASH_OPEN_DEFAULT_TAB");
    assert.deepEqual(calls[0], ["trigger", "overview", ""]);
    for (const tab of ["", " ", "1", "MEDIA", " media ", "plugin_alpesport"])
        assert.equal(context.open(tab), "DASH_OPEN_SUCCESS", JSON.stringify(tab));
    assert.deepEqual(calls.slice(-2), [["tab", "media"], ["tab", "plugin_alpeSport"]]);
});

test("opening the control center twice keeps it open and follows the focused screen", () => {
    const block = ipc.slice(ipc.indexOf('        function open(): string {\n            if (PopoutService.routeToIsland("controlcenter"'), ipc.indexOf('        target: "control-center"'));
    const popout = { shouldBeVisible: false, screen: null, hoverDismissEnabled: true, close: () => popout.shouldBeVisible = false };
    const bar = {
        screen: { name: "A" },
        triggerControlCenter() {
            popout.shouldBeVisible = !(popout.shouldBeVisible && popout.screen?.name === this.screen.name);
            popout.screen = this.screen;
        }
    };
    const root = { controlCenterLoaderRef: { item: popout }, getPreferredBar: () => bar };
    const context = vm.createContext({ root, PopoutService: { routeToIsland: () => false, closeIslandActivity: () => false } });
    for (const body of functionsOf(block, ["open", "hide", "toggle"]))
        vm.runInContext(body, context);
    for (const name of ["A", "A", "B", "B"]) {
        bar.screen = { name };
        assert.equal(context.open(), "CONTROL_CENTER_OPEN_SUCCESS");
        assert.equal(popout.shouldBeVisible, true);
        assert.equal(popout.screen.name, name);
    }
    assert.equal(popout.hoverDismissEnabled, false, "mit dem Zeiger geöffnet, dann verlangt: bleibt offen");
    assert.equal(context.toggle(), "CONTROL_CENTER_TOGGLE_SUCCESS");
    assert.equal(popout.shouldBeVisible, false);
    root.controlCenterLoaderRef.item = null;
    root.getPreferredBar = () => null;
    assert.equal(context.open(), "CONTROL_CENTER_OPEN_FAILED");
});

test("a dashboard that cannot open reports the failure", () => {
    const { context } = shell({ loaded: false, ready: false });
    assert.equal(context.open("media"), "DASH_OPEN_FAILED");
    assert.equal(context.open("sport"), "DASH_OPEN_FAILED");
});
