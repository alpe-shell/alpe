import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";
import test from "node:test";
import { loadScript } from "./qml-script.mjs";

const source = readFileSync(new URL("../Services/DgopService.qml", import.meta.url), "utf8");

function service() {
    const requests = [];
    const context = vm.createContext({
        dgopAvailable: true,
        diskMountsRequested: false,
        diskMounts: [],
        diskHistory: { read: [], write: [] },
        lastDiskStats: null, historySize: 60,
        Format: loadScript(new URL("../Common/Format.js", import.meta.url)),
        SysmonDevices: loadScript(new URL("../Services/SysmonDevices.js", import.meta.url)),
        refCount: 0,
        enabledModules: [],
        SettingsData: { controlCenterWidgets: [{ id: "diskUsage", enabled: true }] },
        ShellBackend: { sendRequest: (method, params, callback) => requests.push({ method, params, callback }) },
        log: { warn() {} },
        statsUpdated() {},
        deviceHistory: {}
    });
    const methods = ["initializeDiskMounts", "hasModule", "parseData", "releaseUnusedData", "removeDeviceHistory", "updateDiskSample"];
    const found = [];
    for (const match of source.matchAll(/^    function (\w+)\([^\n]*\)(?:: \w+)? \{\n[\s\S]*?^    \}/gm)) {
        if (!methods.includes(match[1]))
            continue;
        found.push(match[1]);
        vm.runInContext(match[0], context);
    }
    assert.deepEqual(found.sort(), [...methods].sort());
    for (const name of ["diskRateAvailable", "diskReadRate", "diskWriteRate"]) {
        const line = source.split("\n").find(s => s.includes(" " + name + ": "));
        assert.ok(line, name);
        const read = new vm.Script(line.slice(line.indexOf(": ") + 2));
        Object.defineProperty(context, name, { get: () => read.runInContext(context) });
    }
    return { context, requests };
}

test("Die Abmeldung einer Laufwerksrate ändert die getrennte Belegungsabfrage nicht", () => {
    const { context: c } = service();
    c.refCount = 1;
    c.enabledModules = ["disk", "diskmounts"];
    c.diskMounts = [{ mount: "/", percent: "0%" }];
    c.updateDiskSample([{ name: "sda", read: 0, write: 0 }], 1000);
    c.updateDiskSample([{ name: "sda", read: 0, write: 1 }], 2000);
    assert.equal(c.diskRateAvailable, true);
    assert.equal(c.diskWriteRate, 512);
    c.releaseUnusedData();
    assert.equal(c.diskRateAvailable, true);
    assert.equal(c.diskHistory.read.length, 1);
    c.enabledModules = ["diskmounts"];
    c.releaseUnusedData();
    assert.equal(c.diskRateAvailable, false);
    assert.equal(c.lastDiskStats, null);
    assert.equal(c.diskHistory.read.length, 0);
    assert.equal(c.diskWriteRate, 0);
    assert.equal(c.diskMounts[0].percent, "0%");
});

test("disk startup fetch waits for the backend and requires an enabled disk widget", () => {
    const { context, requests } = service();
    context.dgopAvailable = false;
    context.initializeDiskMounts();
    context.dgopAvailable = true;
    context.SettingsData.controlCenterWidgets = [{ id: "wifi" }, { id: "diskUsage", enabled: false }];
    context.initializeDiskMounts();
    assert.equal(requests.length, 0);
    assert.equal(context.diskMountsRequested, false);
    context.SettingsData.controlCenterWidgets = [{ id: "diskUsage", mountPath: "/" }, { id: "diskUsage", mountPath: "/home" }];
    context.initializeDiskMounts();
    assert.equal(requests.length, 1);
    assert.equal(requests[0].method, "dgop.meta");
    assert.deepEqual(Array.from(requests[0].params.modules), ["diskmounts"]);
});

test("disk startup fetch is asynchronous, runs once, and acquires no polling references", () => {
    const { context, requests } = service();
    const mounts = [{ mount: "/", used: "24G", size: "100G", percent: "24%" }];
    context.initializeDiskMounts();
    context.initializeDiskMounts();
    assert.equal(requests.length, 1);
    assert.equal(context.diskMounts.length, 0);
    assert.equal(context.refCount, 0);
    assert.equal(context.enabledModules.length, 0);
    requests[0].callback({ result: { diskmounts: mounts } });
    assert.equal(context.diskMounts, mounts);
    context.releaseUnusedData();
    context.initializeDiskMounts();
    assert.equal(context.diskMounts, mounts);
    assert.equal(context.refCount, 0);
    assert.equal(requests.length, 1);
});

test("active disk subscribers supply the initial snapshot without a startup request", () => {
    const { context, requests } = service();
    const mounts = [{ mount: "/home", used: "42G" }];
    context.refCount = 1;
    context.enabledModules = ["diskmounts"];
    context.initializeDiskMounts();
    assert.equal(requests.length, 0);
    context.parseData({ diskmounts: mounts });
    context.refCount = 0;
    context.enabledModules = [];
    context.releaseUnusedData();
    context.initializeDiskMounts();
    assert.equal(context.diskMounts, mounts);
    assert.equal(requests.length, 0);
});

test("a delayed startup response preserves a newer subscriber snapshot", () => {
    const { context, requests } = service();
    context.initializeDiskMounts();
    context.refCount = 1;
    context.enabledModules = ["diskmounts"];
    const mounts = [{ mount: "/", used: "25G" }];
    context.parseData({ diskmounts: mounts });
    context.refCount = 0;
    context.enabledModules = [];
    context.releaseUnusedData();
    requests[0].callback({ result: { diskmounts: [{ mount: "/", used: "24G" }] } });
    assert.equal(context.diskMounts, mounts);
});

test("a failed startup request does not retry or acquire references", () => {
    const { context, requests } = service();
    context.initializeDiskMounts();
    requests[0].callback({ error: "unavailable" });
    context.initializeDiskMounts();
    assert.equal(requests.length, 1);
    assert.equal(context.diskMounts.length, 0);
    assert.equal(context.refCount, 0);
});

const Format = loadScript(new URL("../Common/Format.js", import.meta.url));
const Drives = loadScript(new URL("../Modules/ProcessList/Drives.js", import.meta.url));
const pill = readFileSync(new URL("../Modules/Bar/Widgets/DiskUsage.qml", import.meta.url), "utf8");

function label(selectedMount, diskUsageMode = 0, suffix = "%") {
    const context = vm.createContext({ Format, selectedMount, diskUsageMode });
    const binding = pill.match(/readonly property real diskUsagePercent: ([\s\S]*?)\n\n    function valueText/)[1];
    context.diskUsagePercent = vm.runInContext("(() => " + binding + ")()", context);
    vm.runInContext(pill.match(/^    function valueText\(suffix\) \{\n[\s\S]*?^    \}/m)[0], context);
    return context.valueText(suffix);
}

test("Das Desktop-Widget liest das Dienstformat und bewahrt die frühere Byteangabe", () => {
    const widget = readFileSync(new URL("../Modules/BuiltinDesktopPlugins/SystemMonitorWidget.qml", import.meta.url), "utf8");
    const mounts = [{ mount: "/", size: "90G", used: "2G", percent: "3%" },
        { mount: "/home", size: "32G", used: "0G", percent: "0%" }, { mount: "/mnt/extern", percent: "7%" },
        { mountpoint: "/", used: 50, total: 200 }, { mount: "/", percent: "" }, { mount: "/home", percent: "120%" }];
    const model = widget.match(/model: (DgopService\.diskMounts\.filter.*)$/m)[1];
    const rows = vm.runInNewContext(model, { DgopService: { diskMounts: mounts } });
    const path = widget.match(/text: (mountRow\.modelData\.mount.*)$/m)[1];
    assert.deepEqual(Array.from(rows, modelData => vm.runInNewContext(path, { mountRow: { modelData } })), ["/", "/home", "/", "/", "/home"]);
    assert.deepEqual(Array.from(rows, m => Format.mountPercent(m)), [3, 0, 25, -1, 120]);
    for (const m of [{}, { used: 1, total: 0 }, { used: "2G", size: "100G" }, { used: -1, total: 7 }])
        assert.equal(Format.mountPercent(m), -1);
    assert.equal(Format.mountPercent({ used: 0, total: 12 }), 0);
});

test("Belegung zeigt echte Null, fehlende Werte bleiben unbekannt", () => {
    assert.equal(label(null), "–");
    for (const percent of ["", undefined, null, "–", "%", "0x", "0.0.1", [], [0], {}, false, -1, Infinity])
        assert.equal(label({ percent }), "–");
    for (const percent of ["0%", "0", 0, " 0.0 % "]) {
        assert.equal(label({ percent }), "0%");
        assert.equal(label({ percent }, 0, ""), "0");
    }
    assert.equal(label({ percent: "73.8%" }), "74%");
});

test("Grösse und freier Platz sind unabhängig vom Prozentwert", () => {
    const mount = { size: "20G", avail: "0G" };
    assert.equal(label({ avail: 0, size: "10G" }, 3), "0 / 10G");
    assert.equal(label({ avail: "", size: "?" }, 3), "– / –");
    assert.equal(label(mount, 1), "20G");
    assert.equal(label(mount, 2), "0G");
    assert.equal(label(mount, 3), "0G / 20G");
    assert.equal(label({ size: "20G" }, 3), "– / 20G");
    assert.equal(label({ percent: "0%", avail: "20G" }, 2), "20G");
});

test("Die Laufwerksansicht unterscheidet einen leeren Datenträger von fehlenden Angaben", () => {
    const ratio = percent => Drives.mountPercent([{ mount: "/", percent }], "/");
    for (const missing of ["", undefined, "0x", null, -1, [0]])
        assert.equal(ratio(missing), null);
    assert.equal(ratio("0 %"), 0);
    assert.equal(ratio("70.5%"), .705);
    assert.equal(ratio("105%"), 1);
    assert.equal(Format.diskPercent("105%"), 105);
});
