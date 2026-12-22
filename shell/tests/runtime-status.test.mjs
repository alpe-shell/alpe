import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";
import test from "node:test";

const source = readFileSync(new URL("../ShellIpc.qml", import.meta.url), "utf8");
const block = source.match(/    IpcHandler \{\s+target: "runtime"\s+function status\(\): string \{([\s\S]*?)\n        \}\n    \}/);
const ready = { requestConnected: true, eventsConnected: true, apiVersion: 40, cliVersion: "1.1", kwinConnected: true };

function shell() {
    assert.ok(block, "Das lesende IPC-Ziel runtime status fehlt.");
    const backend = { isConnected: true, subscribeConnected: true, apiVersion: 40, cliVersion: "1.1",
                      connectionCapabilities: [], capabilities: ["irrelevant"] };
    const kwin = { active: true, connected: true };
    const status = vm.runInNewContext("(() => {" + block[1] + "})", { ShellBackend: backend, KwinService: kwin });
    return { backend, kwin, read: () => JSON.parse(status()) };
}

test("Der Laufzeitstatus enthält ausschliesslich Verbindungsmerkmale und Versionen", () => {
    const view = shell();
    Object.freeze(view.backend);
    Object.freeze(view.kwin);
    assert.deepEqual(view.read(), ready);
});

test("Die Verbindung zum Dienst und das Abonnement werden bei jedem Aufruf neu gelesen", () => {
    const view = shell();
    assert.deepEqual(view.read(), ready);
    view.backend.isConnected = false;
    view.backend.apiVersion = 0;
    assert.deepEqual(view.read(), { ...ready, requestConnected: false, apiVersion: 0 });
    view.backend.isConnected = true;
    view.backend.apiVersion = 41;
    view.backend.cliVersion = "1.2";
    view.backend.subscribeConnected = false;
    assert.deepEqual(view.read(), { ...ready, apiVersion: 41, cliVersion: "1.2", eventsConnected: false });
    view.backend.subscribeConnected = true;
    view.backend.connectionCapabilities = null;
    assert.equal(view.read().eventsConnected, false, "Erst auf das aktuelle Serverereignis warten");
    view.backend.connectionCapabilities = [];
    assert.equal(view.read().eventsConnected, true);
});

test("Eine verlorene oder inaktive KWin-Brücke gilt als getrennt", () => {
    const view = shell();
    view.kwin.connected = false;
    assert.deepEqual(view.read(), { ...ready, kwinConnected: false });
    view.kwin.connected = true;
    view.kwin.active = false;
    assert.deepEqual(view.read(), { ...ready, kwinConnected: false });
});

const service = readFileSync(new URL("../Services/KwinService.qml", import.meta.url), "utf8");

function monitor() {
    const events = [];
    const clock = () => ({ attempts: 0, stop() {}, restart() { events.push("retry"); } });
    const m = {
        active: true, connected: true, busMonitor: { running: true }, bridgeLoader: { running: false },
        configReload: clock(), bridgeWatchdog: clock(), _bridgeConfig: '{"gripEnabled":true}',
        _bridgeSerial: 0, _bridgeLoad: "", _loadingConfig: "", _pendingState: null, _reloadPending: false,
        _bridgeLoading: false, snapPreview: null, Qt: { callLater: fn => fn() }, Quickshell: { processId: 7 },
        log: { info() {}, warn() {} }, _bridgePath: "synthetisch",
        _applyGrips() {}, _apply(state) { m.connected = true; events.push(state.seq); },
        send(seq, bridgeLoad) {
            const raw = JSON.stringify({ seq, bridgeLoad, windows: [], desktops: [] });
            m._handleLine(JSON.stringify({ member: "state", payload: { data: [raw] } }));
        },
        events
    };
    m.root = m;
    vm.createContext(m);
    for (const fn of ["_invalidateBridge", "reloadBridge", "_loaderFinished", "_handleLine", "_acceptState"]) {
        const code = service.match(new RegExp("^    function " + fn + "\\([^)]*\\) \\{[\\s\\S]*?\\n    \\}", "m"));
        if (code) vm.runInContext(code[0], m);
    }
    return m;
}

test("Neuladen trennt die Brücke und verwirft Nachzügler der vorigen Ladung", () => {
    const m = monitor();
    m.reloadBridge();
    assert.equal(m.connected, false);
    const first = m._bridgeLoad;
    assert.ok(first);
    assert.equal(JSON.parse(m._loadingConfig).bridgeLoad, first);
    assert.equal(JSON.parse(m._loadingConfig).gripEnabled, true);
    m._loaderFinished(0);
    m.send(1);
    assert.equal(m.connected, false);
    m.send(2, first);
    assert.equal(m.connected, true);
    m.reloadBridge();
    assert.equal(m.connected, false);
    assert.notEqual(m._bridgeLoad, first);
    m._loaderFinished(0);
    m.send(3, first);
    assert.equal(m.connected, false);
    m.send(4, m._bridgeLoad);
    assert.equal(m.connected, true);
    assert.deepEqual(m.events, ["retry", 2, "retry", 4]);
});

test("Fehlgeschlagenes Laden oder Ausführen entwertet auch einen vorzeitig empfangenen Zustand", () => {
    for (const code of [2, 3, -1]) {
        const m = monitor();
        m.reloadBridge();
        const failed = m._bridgeLoad;
        m.send(1, failed);
        assert.equal(m.connected, false);
        m._loaderFinished(code);
        m.send(2, failed);
        m.send(3);
        assert.equal(m.connected, false);
        m.reloadBridge();
        m.send(4, m._bridgeLoad);
        m.send(5, m._bridgeLoad);
        m._loaderFinished(0);
        assert.equal(m.connected, true);
        assert.deepEqual(m.events, ["retry", 5]);
    }
});

test("Zwei rasche Änderungen starten nur einen Lader gleichzeitig", () => {
    const m = monitor();
    m.reloadBridge();
    const first = m._bridgeLoad;
    m.send(1, first);
    m._bridgeConfig = '{"gripEnabled":false}';
    m.reloadBridge();
    m.reloadBridge();
    assert.equal(m._bridgeSerial, 1);
    m._loaderFinished(0);
    assert.equal(m.connected, false);
    assert.equal(m._bridgeSerial, 2);
    assert.equal(JSON.parse(m._loadingConfig).gripEnabled, false);
    m.send(2, first);
    m._loaderFinished(0);
    assert.equal(m.connected, false);
    m.send(3, m._bridgeLoad);
    assert.deepEqual(m.events, ["retry", 3]);
});

test("Ein Monitorabbruch während des Ladens lässt keinen Zustand durch", () => {
    const m = monitor();
    m.reloadBridge();
    const stale = m._bridgeLoad;
    m.send(1, stale);
    m.busMonitor.running = false;
    m._loaderFinished(0);
    m.busMonitor.running = true;
    m.send(2, stale);
    assert.equal(m.connected, false);
    assert.deepEqual(m.events, []);
});
