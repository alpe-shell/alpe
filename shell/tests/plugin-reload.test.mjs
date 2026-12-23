import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";
import test from "node:test";

const source = readFileSync(new URL("../Services/PluginService.qml", import.meta.url), "utf8");

// Like Qt's arg(): replaces the lowest placeholder left and can be chained.
function translated(text) {
    return Object.assign(new String(text), {
        arg: value => translated(text.replace(text.includes("%1") ? "%1" : "%2", value))
    });
}

function service({ enabled = true, type = "widget" } = {}) {
    const compiled = new Map();
    const files = new Map();
    const requests = [];
    const pending = [];
    const failures = [];
    const destroyed = [];
    const manifest = { id: "fixture", name: "Fixture", type, component: "./Widget.qml", settings: "./Settings.qml" };
    const context = vm.createContext({
        Date, Object,
        availablePlugins: {}, loadedPlugins: {}, knownManifests: {}, pathToPluginId: {},
        pluginWidgetComponents: {}, pluginDesktopComponents: {}, pluginDaemonComponents: {},
        pluginLauncherComponents: {}, pluginDashComponents: {}, pluginDashCardComponents: {},
        pluginInstances: {}, pluginDaemonInstances: {}, installingPlugins: {}, _componentRevisions: {},
        _daemonSpawnQueue: [], _daemonSpawnTimer: { restart() {} },
        pluginSurfaceKeys: ["widget", "desktop", "daemon", "launcher", "dash", "dashCard"],
        log: { error() {}, warn() {} },
        Paths: { toFileUrl: path => path.startsWith("file://") ? path : "file://" + path },
        SettingsData: { getPluginSetting: () => enabled, setPluginSetting() {} },
        ShellBackend: { installedPlugins: [] },
        Brand: { version: "1.1", upstreamVersion: "2.1.2" },
        Component: { Error: 3, PreferSynchronous: 0 },
        I18n: { tr: text => translated(text) },
        ToastService: { showError() {} },
        // Like Qt's type loader, a URL keeps whatever it first compiled to, errors included.
        Qt: { createComponent(url) {
            if (!compiled.has(url)) {
                const value = files.get(url.split("?")[0]);
                compiled.set(url, value instanceof Error
                    ? { status: 3, errorString: () => value.message, destroy() {} }
                    : { value, createObject() { return this.value; }, destroy() { destroyed.push(url); } });
            }
            return compiled.get(url);
        } },
        pluginLoaded() {}, pluginUnloaded() {}, pluginListUpdated() {},
        pluginLoadFailed: (id, error) => failures.push(error),
        _clearLoadError() {}, _setLoadError() {}, _updateAvailablePluginsList() {},
        _loadPluginTranslations() {}, _cleanupPluginStateWriter() {},
        isPluginLoaded: id => !!context.loadedPlugins[id],
        loadPluginManifestFile: (path, source, time) => pending.push(() => context._onManifestParsed(path, manifest, source, time))
    });
    context.root = context;
    for (const match of source.matchAll(/^    function (\w+)\([^\n]*\)(?:: \w+)? \{\n[\s\S]*?^    \}/gm)) {
        if (match[1] in context)
            continue;
        vm.runInContext(match[0], context);
    }
    files.set("file:///plugins/fixture/Widget.qml", 12);
    context._onManifestParsed("/plugins/fixture/plugin.json", manifest, "user", 1);
    return { context, files, requests, pending, failures, manifest, destroyed };
}

test("reload and rescan retain fresh components across disable and enable", () => {
    const { context, files, pending } = service();
    for (let value = 13; value <= 16; value++) {
        files.set("file:///plugins/fixture/Widget.qml", value);
        assert.equal(context.reloadPlugin("fixture"), true);
        assert.equal(context.pluginWidgetComponents.fixture.value, value);
        context.unloadPlugin("fixture");
        context.loadPlugin("fixture");
        assert.equal(context.pluginWidgetComponents.fixture.value, value);
    }
    files.set("file:///plugins/fixture/Widget.qml", 20);
    context.forceRescanPlugin("fixture");
    pending.shift()();
    assert.equal(context.pluginWidgetComponents.fixture.value, 20);
});

test("rescan picks up changed surfaces and preserves automatic desktop loading", () => {
    const { context, files, pending, manifest } = service({ enabled: false, type: "desktop" });
    assert.equal(context.pluginDesktopComponents.fixture.value, 12);
    manifest.component = "./Desktop.qml";
    files.set("file:///plugins/fixture/Desktop.qml", 24);
    context.forceRescanPlugin("fixture");
    pending.shift()();
    assert.equal(context.pluginDesktopComponents.fixture.value, 24);
});

test("single component dash plugins load onto their dash surface", () => {
    for (const [type, key] of [["dash", "pluginDashComponents"], ["dashCard", "pluginDashCardComponents"]]) {
        const { context } = service({ type });
        assert.deepEqual(context.availablePlugins.fixture.surfaces, [type]);
        assert.equal(context[key].fixture.value, 12);
        assert.equal(context.pluginWidgetComponents.fixture, undefined);
    }
});

test("unloading destroys the plugin's components", () => {
    const { context, destroyed } = service();
    assert.equal(context.unloadPlugin("fixture"), true);
    assert.deepEqual(destroyed, ["file:///plugins/fixture/Widget.qml"]);
    assert.equal(context.pluginWidgetComponents.fixture, undefined);
});

test("settings and startup checks use the current plugin revision", () => {
    const { context, files } = service();
    const path = "/plugins/fixture/Settings.qml";
    files.set("file://" + path, 12);
    const before = context.pluginComponentUrl("fixture", path);
    assert.equal(context.Qt.createComponent(before).value, 12);
    files.set("file://" + path, 18);
    context.reloadPlugin("fixture");
    const after = context.pluginComponentUrl("fixture", path);
    assert.equal(context.Qt.createComponent(after).value, 18);
    assert.equal(context.pluginComponentUrl("fixture", "file://" + path), after);
    assert.equal(context.pluginComponentUrl("fixture", null), "");
    assert.equal(context._makeStartupCheckObject("fixture", { startupCheckPath: path }), 18);
});

test("unload failures abort reload and rescan without discarding the manifest", () => {
    const { context, pending } = service();
    const plugin = context.availablePlugins.fixture;
    context.unloadPlugin = () => false;
    assert.equal(context.reloadPlugin("fixture"), false);
    context.forceRescanPlugin("fixture");
    assert.equal(context.availablePlugins.fixture, plugin);
    assert.equal(pending.length, 0);
});

test("updated startup checks still prevent activation on failure", () => {
    const { context, files, pending, manifest, failures } = service();
    manifest.startupCheck = "./Check.qml";
    files.set("file:///plugins/fixture/Check.qml", {
        check: () => "dependency unavailable",
        destroy() {}
    });
    context.forceRescanPlugin("fixture");
    pending.shift()();
    assert.equal(context.isPluginLoaded("fixture"), false);
    assert.equal(failures.at(-1), "dependency unavailable");
    files.set("file:///plugins/fixture/Check.qml", {
        check: () => null,
        destroy() {}
    });
    context.forceRescanPlugin("fixture");
    pending.shift()();
    assert.equal(context.isPluginLoaded("fixture"), true);
    files.set("file:///plugins/fixture/Check.qml", {
        check: () => "dependency removed",
        destroy() {}
    });
    context.reloadPlugin("fixture");
    assert.equal(context.isPluginLoaded("fixture"), false);
    assert.equal(failures.at(-1), "dependency removed");
});

test("startup checks that cannot run prevent activation", () => {
    const { context, files, pending, manifest, failures } = service();
    const createComponent = context.Qt.createComponent;
    context.Qt.createComponent = url => url.startsWith("file:///plugins/fixture/Broken.qml") ? { status: 3, errorString: () => "module missing" } : createComponent(url);
    const cases = [
        ["./Broken.qml", null, "module missing"],
        ["./Check.qml", { destroy() {} }, "startupCheck has no check function"],
        ["./Check.qml", { check() { throw new Error("sync throw"); }, destroy() {} }, "sync throw"],
        ["./Check.qml", { check(done) { throw new Error("async throw"); }, destroy() {} }, "async throw"]
    ];
    for (const [path, probe, error] of cases) {
        manifest.startupCheck = path;
        files.set("file:///plugins/fixture/Check.qml", probe);
        context.forceRescanPlugin("fixture");
        pending.shift()();
        assert.equal(context.isPluginLoaded("fixture"), false, error);
        assert.equal(failures.at(-1), error);
    }
});

test("composite updates refresh every surface without creating daemons synchronously", () => {
    const { context, files, pending, manifest } = service();
    delete manifest.component;
    manifest.components = Object.fromEntries(context.pluginSurfaceKeys.map(surface => [surface, "./" + surface + ".qml"]));
    for (const value of [12, 20]) {
        for (const surface of context.pluginSurfaceKeys)
            files.set("file:///plugins/fixture/" + surface + ".qml", value);
        context.forceRescanPlugin("fixture");
        pending.shift()();
        for (const key of ["pluginWidgetComponents", "pluginDesktopComponents", "pluginDaemonComponents", "pluginLauncherComponents", "pluginDashComponents", "pluginDashCardComponents"])
            assert.equal(context[key].fixture.value, value);
        assert.equal(context.pluginDaemonInstances.fixture, undefined);
    }
});

test("enabling again after a failed load compiles the fixed files", () => {
    const cases = [
        ["Widget.qml", {}, "pluginWidgetComponents"],
        ["Check.qml", { startupCheck: "./Check.qml" }, "pluginWidgetComponents"]
    ];
    for (const [file, extra, key] of cases) {
        const { context, files, pending, manifest, failures } = service({ enabled: false });
        Object.assign(manifest, extra);
        context.forceRescanPlugin("fixture");
        pending.shift()();
        files.set("file:///plugins/fixture/" + file, new Error("Script unavailable"));
        assert.equal(context.enablePlugin("fixture") && context.isPluginLoaded("fixture"), false, file);
        assert.match(failures.at(-1), /Script unavailable/, file);
        files.set("file:///plugins/fixture/Widget.qml", 30);
        files.set("file:///plugins/fixture/Check.qml", { check: () => null, destroy() {} });
        context.enablePlugin("fixture");
        assert.equal(context.isPluginLoaded("fixture"), true, file);
        assert.equal(context[key].fixture.value, 30, file);
    }
});

test("a stale directory listing explains that the shell needs a restart", () => {
    const cases = [
        ["Script file:///plugins/fixture/Helper.js unavailable\nfile:///plugins/fixture/Helper.js: File name case mismatch", /Restart Alpe/],
        ["Widget.qml:3:1: Type Helper unavailable", /^$/]
    ];
    for (const [message, details] of cases) {
        const { context, files } = service({ enabled: false });
        const errors = [];
        context._setLoadError = (id, error) => errors.push(error);
        files.set("file:///plugins/fixture/Widget.qml", new Error(message));
        assert.equal(context.loadPlugin("fixture"), false);
        assert.equal(errors.at(-1).title, message);
        assert.match(String(errors.at(-1).details), details);
    }
});

// alpe-namen-ausnahme: umzug-ende
test("a plugin written for an older version is told which name is gone and where the guide is", () => {
    const cases = [
        ["Tab.qml:6:1: module \"qs.Modules.DDash\" is not installed", "qs.Modules.DDash"],
        ["Main.qml:9:1: module \"qs.DCommon.Widgets\" is not installed", "qs.DCommon.Widgets"],
        // The first line names only the plugin's own file; the cause follows below it.
        ["Main.qml:37:9: Type HueIcon unavailable\nHueIcon.qml:5:1: DankIcon is not a type", "DankIcon"],
        ["Main.qml:12:5: DButton is not a type", "DButton"],
        ["Main.qml:12:5: DropArea is not a type", ""],
        ["Main.qml:12:5: DBusMenu is not a type", ""],
        ["Main.qml:12:5: DNSCard is not a type", ""],
        ["Main.qml:3:1: module \"qs.Weather\" is not installed", ""]
    ];
    for (const [message, name] of cases) {
        const { context, files } = service({ enabled: false });
        const errors = [];
        context._setLoadError = (id, error) => errors.push(error);
        context.pluginGuidePath = "/doc/guide.md";
        files.set("file:///plugins/fixture/Widget.qml", new Error(message));
        assert.equal(context.loadPlugin("fixture"), false);
        const { title, details } = errors.at(-1);
        // The plugin card shows only the first two lines, so the explanation comes before Qt's own message.
        if (name)
            assert.ok(String(title).includes(`'${name}'`) && String(title).includes("/doc/guide.md"), String(title));
        else
            assert.equal(title, message);
        assert.equal(String(details), name ? message : "");
    }
});

test("an enabled plugin that failed to load stays in the default plugin list", () => {
    const header = readFileSync(new URL("../Modules/Settings/PluginsHubHeader.qml", import.meta.url), "utf8");
    const filter = header.match(/filteredPlugins: plugins\.filter\((row => \{[\s\S]*?\n    \})\)/)[1];
    const shown = index => {
        const keep = vm.runInNewContext(`(${filter})`, {
            filterIndex: index,
            searchQuery: "",
            PluginService: {
                loadedPlugins: { good: {} },
                pluginLoadErrors: { old: { title: "x", details: "" } },
                availablePlugins: {}
            }
        });
        return ["good", "old", "off"].filter(id => keep({ pluginId: id, text: id }));
    };
    assert.deepEqual(shown(0), ["good", "old", "off"]);
    assert.deepEqual(shown(1), ["good", "old"]);
    assert.deepEqual(shown(2), ["old", "off"]);
});
// alpe-namen-ausnahme: umzug-ende

test("requires_alpe is checked against the Alpe version in Brand, not the upstream base", () => {
    const { context } = service();
    assert.equal(context.checkPluginCompatibility(""), true);
    assert.equal(context.checkPluginCompatibility(">=1.0"), true);
    assert.equal(context.checkPluginCompatibility(">=1.1"), true);
    assert.equal(context.checkPluginCompatibility(">1.1"), false);
    assert.equal(context.checkPluginCompatibility(">=1.2"), false);
    assert.equal(context.checkPluginCompatibility("<2"), true);
    assert.equal(context.checkPluginCompatibility("=1.1"), true);
    assert.equal(context.checkPluginCompatibility(">=2.1"), false, "upstream base 2.1.2 must not count");
});
