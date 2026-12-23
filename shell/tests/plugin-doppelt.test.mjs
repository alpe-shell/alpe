// Ein Plugin liegt zweimal vor: mitgeliefert unter /usr/share/alpe/plugins und als eigene Fassung im Benutzerordner. Die eigene
// gilt, gleich welche Beschreibung zuerst gelesen ist; die Reihenfolge ist bei jedem Start Zufall.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";
import test from "node:test";

const source = readFileSync(new URL("../Services/PluginService.qml", import.meta.url), "utf8");
const system = "/usr/share/alpe/plugins/fixture/plugin.json";
const user = "/plugins/fixture/plugin.json";

function service(enabled = true) {
    const context = vm.createContext({
        Date, Object,
        availablePlugins: {}, loadedPlugins: {}, knownManifests: {}, pathToPluginId: {},
        pluginWidgetComponents: {}, pluginDesktopComponents: {}, pluginDaemonComponents: {},
        pluginLauncherComponents: {}, pluginDashComponents: {}, pluginDashCardComponents: {},
        pluginInstances: {}, pluginDaemonInstances: {}, _componentRevisions: {},
        _daemonSpawnQueue: [], _daemonSpawnTimer: { restart() {} },
        pluginSurfaceKeys: ["widget", "desktop", "daemon", "launcher", "dash", "dashCard"],
        log: { error() {}, warn() {}, info() {} },
        Paths: { toFileUrl: path => "file://" + path },
        SettingsData: { getPluginSetting: () => enabled },
        Component: { Error: 3, PreferSynchronous: 0 },
        PopoutService: {},
        Qt: { createComponent: url => ({ url, status: 1, destroy() {}, createObject: () => ({ url, destroy() {} }) }) },
        pluginLoaded() {}, pluginUnloaded() {}, pluginListUpdated() {}, pluginLoadFailed() {},
        _clearLoadError() {}, _setLoadError() {}, _updateAvailablePluginsList() {},
        _loadPluginTranslations() {}, _cleanupPluginStateWriter() {}
    });
    context.root = context;
    for (const match of source.matchAll(/^    function (\w+)\([^\n]*\)(?:: \w+)? \{\n[\s\S]*?^    \}/gm)) {
        if (!(match[1] in context))
            vm.runInContext(match[0], context);
    }
    const manifest = { id: "fixture", name: "Fixture", type: "daemon", component: "./Daemon.qml" };
    context.read = path => context._onManifestParsed(path, manifest, path === system ? "system" : "user", 1);
    return context;
}

const spawned = context => context.pluginDaemonInstances.fixture?.url;

for (const [name, order] of [["mitgelieferte zuerst", [system, user]], ["eigene zuerst", [user, system]]]) {
    test(`eigene Fassung läuft: ${name}`, () => {
        const context = service();
        order.forEach(context.read);
        context._drainDaemonSpawnQueue();
        assert.equal(context.isPluginLoaded("fixture"), true);
        assert.equal(context.availablePlugins.fixture.source, "user");
        assert.equal(context.availablePlugins.fixture.loaded, true);
        assert.equal(spawned(context), "file:///plugins/fixture/Daemon.qml");
    });
}

test("eigene Fassung löst eine schon laufende mitgelieferte ab", () => {
    const context = service();
    context.read(system);
    context._drainDaemonSpawnQueue();
    assert.equal(spawned(context), "file:///usr/share/alpe/plugins/fixture/Daemon.qml");
    context.read(user);
    context._drainDaemonSpawnQueue();
    assert.equal(spawned(context), "file:///plugins/fixture/Daemon.qml");
});

test("ein ausgeschaltetes Plugin bleibt in beiden Fassungen aus", () => {
    const context = service(false);
    context.read(system);
    context.read(user);
    context._drainDaemonSpawnQueue();
    assert.equal(context.isPluginLoaded("fixture"), false);
    assert.equal(context.availablePlugins.fixture.loaded, false);
    assert.equal(spawned(context), undefined);
});
