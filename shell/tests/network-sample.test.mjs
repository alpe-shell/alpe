import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";
import test from "node:test";
import { loadScript } from "./qml-script.mjs";

const { networkSample } = loadScript(new URL("../Services/SysmonDevices.js", import.meta.url));
const data = [{ rx: 40, tx: 70 }, { rx: 80, tx: 90 }];

function withoutRate(sample) {
    assert.ok(sample);
    assert.equal(sample.rxRate, undefined);
    assert.equal(sample.txRate, undefined);
}

test("Die erste Probe ist kein Messwert, gleiche Zähler danach bedeuten Stillstand", () => {
    const start = networkSample(data, null, 1000);
    withoutRate(start);
    const idle = networkSample(data, start, 2000);
    assert.equal(idle.rxRate, 0);
    assert.equal(idle.txRate, 0);
});

test("Empfang und Versand werden über alle Schnittstellen und die wirkliche Dauer berechnet", () => {
    const start = networkSample(data, null, 500);
    const next = networkSample([{ rx: 100, tx: 100 }, { rx: 110, tx: 120 }], start, 2000);
    assert.equal(next.rxRate, 60);
    assert.equal(next.txRate, 40);
});

test("Leere oder unvollständige Daten ergeben keine Nullprobe", () => {
    const start = networkSample(data, null, 2000);
    for (const invalid of [null, [], [null], [{}], [{ rx: 0 }], [{ rx: 1, tx: "2" }],
        [{ rx: -1, tx: 0 }], [{ rx: NaN, tx: 0 }], [data[0], { rx: 0, tx: Infinity }]]) {
        const gap = networkSample(invalid, start, 3000);
        assert.equal(gap, null);
        withoutRate(networkSample(data, gap, 4000));
    }
});

test("Zeit- und Zählersprünge sowie neue Schnittstellen beginnen ein neues Intervall", () => {
    const start = networkSample(data, null, 1000);
    withoutRate(networkSample(data, start, 1000));
    withoutRate(networkSample(data, start, 500));
    withoutRate(networkSample([...data, { rx: 300, tx: 200 }], start, 2000));
    const reset = networkSample([data[0], { rx: 0, tx: 91 }], start, 2000);
    withoutRate(reset);
    const next = networkSample([data[0], { rx: 40, tx: 191 }], reset, 2500);
    assert.equal(next.rxRate, 80);
    assert.equal(next.txRate, 200);
});

test("Ein Gerätetausch und ein einzelner zurückgesetzter Zähler beginnen ein neues Intervall", () => {
    const first = { interface: "probe0", rx: 40, tx: 70 };
    const other = { interface: "probe1", rx: 70, tx: 90 };
    const start = networkSample([first, other], null, 1000);
    const reordered = networkSample([other, first], start, 2000);
    assert.equal(reordered.rxRate, 0);
    assert.equal(reordered.txRate, 0);
    const swapped = networkSample([first, { ...other, interface: "probe2", rx: 800 }], start, 2000);
    withoutRate(swapped);
    const resumed = networkSample([{ ...other, interface: "probe2", rx: 900 }, first], swapped, 3000);
    assert.equal(resumed.rxRate, 100);
    assert.equal(resumed.txRate, 0);
    withoutRate(networkSample([{ ...first, tx: 0 }, { ...other, tx: 500 }], start, 2000));
    assert.equal(networkSample([first, first], start, 2000), null);
});

test("Eine geänderte Reihenfolge grosser Zähler erzeugt keinen Verkehr", () => {
    const interfaces = [2 ** 52, 2 ** 52, 1001, 1001].map((value, i) => ({ name: "eth" + i, rx: value, tx: value }));
    const first = networkSample(interfaces, null, 0);
    const reversed = networkSample([...interfaces].reverse(), first, 1000);
    const again = networkSample(interfaces, reversed, 2000);
    for (const sample of [reversed, again]) {
        assert.equal(sample.rxRate, 0);
        assert.equal(sample.txRate, 0);
    }
    interfaces[2].tx++;
    const sent = networkSample(interfaces, again, 3000);
    assert.equal(sent.txRate, 1);
    assert.equal(sent.rxRate, 0);
});

test("Nur gemessene Inaktivität darf die Netzleiste ausblenden", () => {
    const source = readFileSync(new URL("../Modules/Bar/Widgets/NetworkMonitor.qml", import.meta.url), "utf8");
    const line = source.split("\n").find(l => l.includes("property bool shouldHide:"));
    const rule = new vm.Script(line.slice(line.indexOf(": ") + 2));
    function hidden(available, rx, tx, hideWhenIdle = true) {
        return rule.runInNewContext({
            hideWhenIdle, widgetData: null,
            DgopService: { networkRateAvailable: available, networkRxRate: rx, networkTxRate: tx }
        });
    }
    assert.equal(hidden(false, 0, 0), false);
    assert.equal(hidden(true, 0, 0), true);
    assert.equal(hidden(true, 511, 1023), true);
    assert.equal(hidden(true, 1024, 0), false);
    assert.equal(hidden(true, 0, 1024), false);
    assert.equal(hidden(true, 0, 0, false), false);
});

function service() {
    const source = readFileSync(new URL("../Services/DgopService.qml", import.meta.url), "utf8");
    const replies = [];
    let now = 0;
    const context = vm.createContext({
        enabledModules: ["network", "net-rate"], refCount: 1, isModuleAvailable: () => true,
        dgopAvailable: true, pollingActive: true, isUpdating: false, pendingUpdate: false,
        subscriptionGeneration: 1, unlocked: false, unlockLoading: false, _rootSamples: 0, gpuPciIds: [],
        netRateCursor: "", netRates: [], networkInterfaces: [], lastNetworkStats: null,
        networkHistory: { rx: [], tx: [] }, historySize: 12, deviceHistory: {},
        Format: loadScript(new URL("../Common/Format.js", import.meta.url)),
        SysmonDevices: loadScript(new URL("../Services/SysmonDevices.js", import.meta.url)),
        Date: { now: () => now }, log: { warn() {} }, statsUpdated() {},
        diskMounts: [], diskMountsRequested: false,
        diskHistory: { read: [], write: [] }, diskDevices: [], lastDiskStats: null,
        ShellBackend: {
            sendRequest(method, params, callback, timeoutMs) {
                assert.equal(method, "dgop.meta");
                replies.push({ params, callback, timeoutMs });
            }
        }
    });
    const methods = ["request", "hasModule", "updateAllStats", "buildMetaParams", "parseData", "pushDeviceHistory", "updateDiskSample"];
    for (const match of source.matchAll(/^    function (\w+)\([^\n]*\)(?:: \w+)? \{\n[\s\S]*?^    \}/gm)) {
        if (methods.includes(match[1]))
            vm.runInContext(match[0], context);
    }
    for (const name of methods)
        assert.equal(typeof context[name], "function", name);
    for (const name of ["networkRateAvailable", "networkRxRate", "networkTxRate", "diskRateAvailable", "diskReadRate", "diskWriteRate"]) {
        const line = source.split("\n").find(s => s.includes(" " + name + ": "));
        assert.ok(line, name);
        const expression = new vm.Script(line.slice(line.indexOf(": ") + 2));
        Object.defineProperty(context, name, { get: () => expression.runInContext(context) });
    }

    function request() {
        now += 1000;
        context.updateAllStats();
        assert.equal(replies.length, 1);
        const response = replies.shift();
        assert.equal(response.params.netRateAllInterfaces, true);
        return response;
    }
    return { context, request };
}

test("Lesen und Schreiben brauchen zwei gültige Zählerstände derselben Laufwerke", () => {
    const { context: c, request } = service();
    c.enabledModules.push("disk");
    const a = { name: "vda", read: 7, write: 3 };
    const b = { name: "nvme0n1", read: 9, write: 2 };
    const p = { name: "nvme0n1p1", read: 100, write: 100 };
    const first = [a, b, p];
    const second = [{ ...b, write: 4 }, { ...a, read: 10 }];
    request().callback({ result: { disk: first } });
    assert.equal(c.diskHistory.read.length, 0);
    request().callback({ result: { disk: second } });
    assert.equal(c.diskReadRate, 3 * 512);
    assert.equal(c.diskWriteRate, 2 * 512);
    assert.equal(c.diskRateAvailable, true);
    assert.equal(c.diskHistory.read[0], 3 / 2048);
    assert.equal(c.diskHistory.write[0], 2 / 2048);
    request().callback({ result: { disk: second } });
    assert.equal(c.diskReadRate, 0);
    assert.equal(c.diskWriteRate, 0);
    assert.equal(c.diskRateAvailable, true);
    assert.equal(c.diskHistory.read.length, 2);
    c.parseData({ hardware: {} });
    assert.equal(c.diskRateAvailable, true);
    assert.equal(c.diskHistory.read.length, 2);
    const old = request();
    c.subscriptionGeneration++;
    old.callback({ result: {} });
    assert.equal(c.diskHistory.read.length, 2);
    request().callback({ result: {} });
    assert.equal(c.diskRateAvailable, false);
    assert.equal(c.diskHistory.read.length, 0);
    assert.equal(c.diskHistory.write.length, 0);
    request().callback({ result: { disk: second } });
    assert.equal(c.diskRateAvailable, false);
    request().callback({ result: { disk: second } });
    assert.equal(c.diskRateAvailable, true);
    assert.equal(c.diskHistory.read.length, 1);
    request().callback({ error: "keine Messung" });
    assert.equal(c.lastDiskStats, null);
    assert.equal(c.diskHistory.read.length, 0);
});

test("Ohne gültige Laufwerke und bei fehlenden oder doppelten Zählern gibt es keine Rate", () => {
    const { diskSample } = loadScript(new URL("../Services/SysmonDevices.js", import.meta.url));
    const a = { name: "sda", read: 0, write: 0 };
    const p = { name: "sda1", read: 30000, write: 40000 };
    const base = diskSample([a], null, 1000);
    for (const disk of [undefined, false, {}, [], [p], [a, a], [null], [{ read: 1, write: 1 }], [a, null],
        [{ ...a, read: null }], [{ ...a, read: undefined }], [{ ...a, read: "1" }], [{ ...a, write: -1 }],
        [{ ...a, write: 1.5 }], [{ ...a, write: Infinity }], [{ ...a, write: Number.MAX_SAFE_INTEGER + 1 }]])
        assert.equal(diskSample(disk, base, 2000), null);
    assert.equal(diskSample([a], base, NaN), null);
    assert.equal(diskSample([{ device: "sda", read: 1, write: 3 }], base, 1500).readRate, 1024);
});

test("Wechsellaufwerk, Zählerrücksprung und stillstehende Uhr beginnen je ein neues Intervall", () => {
    const { diskSample } = loadScript(new URL("../Services/SysmonDevices.js", import.meta.url));
    const a = { name: "sda", read: 5, write: 0 };
    const b = { name: "vda", read: 90, write: 4 };
    const old = diskSample([a, b], null, 1000);
    for (const [data, time] of [[[a, b], 1000], [[a, b], 900], [[b], 2000], [[a, b, { ...a, name: "sdb" }], 2000],
        [[{ ...a, name: "xvda" }, b], 2000], [[{ ...a, read: 4 }, { ...b, read: 100 }], 2000], [[a, { ...b, write: 2 }], 2000]]) {
        const sample = diskSample(data, old, time);
        assert.equal(sample.readRate, undefined);
        assert.equal(sample.writeRate, undefined);
        const next = diskSample(data, sample, time + 2000);
        assert.equal(next.readRate, 0);
        assert.equal(next.writeRate, 0);
    }
});

test("Bestellte Einhängepunkte veralten bei Lücken, unabhängige Antworten lassen sie bestehen", () => {
    const { context: c, request } = service();
    c.enabledModules.push("diskmounts");
    const mounts = [{ mount: "/", percent: "0%" }];
    for (const response of [{ result: {} }, { error: "Request timed out" }, { result: { diskmounts: {} } }]) {
        request().callback({ result: { diskmounts: mounts } });
        c.parseData({ hardware: {} });
        assert.equal(c.diskMounts, mounts);
        request().callback(response);
        assert.ok(Array.isArray(c.diskMounts));
        assert.equal(c.diskMounts.length, 0);
    }
    c.diskMounts = mounts;
    c.enabledModules = ["network", "net-rate"];
    request().callback({ result: {} });
    assert.equal(c.diskMounts, mounts);
});

test("Eine ausbleibende Antwort blockiert den normalen Messkanal nur befristet", () => {
    const { context: c, request } = service();
    const call = request();
    assert.ok(call.timeoutMs > 0 && call.timeoutMs <= 30000);
    call.callback({ error: "Request timed out" });
    assert.equal(c.isUpdating, false);
    assert.equal(c.networkRateAvailable, false);
    assert.equal(request().params.netRateCursor, undefined);
});

function report(cursor, rx = 60, tx = 30, iface = "probe0") {
    return { result: {
        network: [{ name: iface, rx, tx }],
        netrate: { cursor, interfaces: [{ interface: iface, rxtotal: rx, txtotal: tx, rxrate: 0, txrate: 0 }] }
    } };
}

test("Ein unabhängiger Nachtrag erhält die Netzprobe, eine ausgebliebene Antwort unterbricht sie", () => {
    const { context: c, request } = service();
    const first = request();
    assert.equal(first.params.netRateCursor, undefined);
    first.callback(report("a"));
    assert.equal(c.networkRateAvailable, false);
    assert.equal(c.netRates[0].txRate, null);
    const second = request();
    assert.equal(second.params.netRateCursor, "a");
    second.callback(report("b"));
    assert.equal(c.networkRateAvailable, true);
    assert.equal(c.netRates[0].txRate, 0);
    c.parseData({});
    assert.equal(c.networkRateAvailable, true);
    assert.equal(c.netRateCursor, "b");
    for (const response of [{ result: {} }, { error: "keine Antwort" }]) {
        request().callback(response);
        assert.equal(c.networkRateAvailable, false);
        assert.equal(c.netRateCursor, "");
        assert.equal(c.netRates.length, 0);
        request().callback(report("c", 300, 80));
        assert.equal(c.networkRateAvailable, false);
        assert.equal(c.netRates[0].rxRate, null);
        request().callback(report("d", 300, 80));
        assert.equal(c.networkRateAvailable, true);
        assert.equal(c.netRates[0].rxRate, 0);
    }
    assert.deepEqual(Array.from(c.networkHistory.rx), [0, 0, 0]);
    assert.deepEqual(Array.from(c.deviceHistory["net:probe0"].a), [0, 0, 0]);
});

test("Vertauschte Antworten und ein Wechsel des Gerätenamens erzeugen keinen Ausschlag", () => {
    const { context: c, request } = service();
    request().callback(report("a"));
    const stale = request();
    c.subscriptionGeneration++;
    stale.callback(report("alt", 800, 900));
    assert.equal(c.netRateCursor, "a");
    assert.equal(c.networkRateAvailable, false);
    request().callback(report("b", 400, 400, "probe1"));
    assert.equal(c.networkRateAvailable, false);
    assert.equal(c.netRates[0].rxRate, null);
    request().callback(report("c", 400, 400, "probe1"));
    assert.equal(c.networkRateAvailable, true);
    assert.equal(c.netRates[0].rxRate, 0);
    assert.deepEqual(Array.from(c.networkHistory.rx), [0]);
});

test("Ein Zählerrücksprung verwirft die Rate der betroffenen Richtung bis zur nächsten Probe", () => {
    const { context: c, request } = service();
    request().callback(report("a"));
    request().callback(report("b"));
    const reset = report("c", 2, 35);
    Object.assign(reset.result.netrate.interfaces[0], { rxrate: 1.84e19, txrate: 5 });
    request().callback(reset);
    assert.equal(c.networkRateAvailable, false);
    assert.equal(c.netRates[0].rxRate, null);
    assert.equal(c.netRates[0].txRate, 5);
    assert.deepEqual(Array.from(c.deviceHistory["net:probe0"].a), [0]);
    const resumed = report("d", 6, 35);
    resumed.result.netrate.interfaces[0].rxrate = 4;
    request().callback(resumed);
    assert.equal(c.networkRxRate, 4);
    assert.equal(c.netRates[0].rxRate, 4);
    assert.equal(c.netRates[0].txRate, 0);
    assert.deepEqual(Array.from(c.deviceHistory["net:probe0"].a), [0, 4]);
    const other = report("e", 6, 0);
    other.result.netrate.interfaces[0].txrate = 1.84e19;
    request().callback(other);
    assert.equal(c.netRates[0].txRate, null);
    assert.equal(c.netRates[0].rxRate, 0);
});

test("Nach einem Verbindungsverlust wartet die Leserate auf zwei neue Messungen", () => {
    const source = readFileSync(new URL("../Services/DgopService.qml", import.meta.url), "utf8");
    const card = readFileSync(new URL("../Alpe/Dash/Overview/DiskCard.qml", import.meta.url), "utf8");
    const changed = source.match(/^    onDgopAvailableChanged: \{([\s\S]+?)^    \}/m);
    assert.ok(changed);
    function expression(text, name) {
        const line = text.split("\n").find(s => s.trimStart().startsWith(name + ": "));
        assert.ok(line, name);
        return new vm.Script(line.slice(line.indexOf(": ") + 2));
    }
    const visible = expression(card, "readonly property bool hasReadRate");
    const history = expression(card, "trend");
    const badge = expression(card, "badgeText");
    const show = expression(card, "showTrend");
    for (const inFlight of [false, true]) {
        const { context: c, request } = service();
        c.enabledModules.push("disk");
        c._metaWanted = false;
        c.sessionGpuIdsSeeded = true;
        let starts = 0;
        c.initializeDiskMounts = () => starts++;
        for (const prop of ["dgopAvailable", "pollingActive"]) {
            const value = expression(source, "readonly property bool " + prop);
            Object.defineProperty(c, prop, { get: () => value.runInContext(c) });
        }
        const notify = vm.runInContext("(function() {" + changed[1] + "\n})", c);
        function connection(online) {
            c.ShellBackend.isConnected = online;
            c.ShellBackend.capabilities = online ? ["dgop"] : [];
            assert.equal(c.dgopAvailable, online);
            assert.equal(c.pollingActive, online);
            notify();
        }
        function check(text, points) {
            const ui = vm.createContext({ DgopService: c, Format: c.Format, options: { io: true, trend: true } });
            ui.trend = history.runInContext(ui);
            ui.hasReadRate = visible.runInContext(ui);
            assert.equal(badge.runInContext(ui), text);
            assert.equal(show.runInContext(ui), points > 0);
            assert.equal(c.diskRateAvailable, points > 0);
            assert.equal(ui.trend.length, points);
            assert.equal(c.diskHistory.write.length, points);
        }
        const result = n => ({ result: { disk: [{ name: "vda", read: n, write: n }] } });
        connection(true);
        request().callback(result(2));
        check("–", 0);
        request().callback(result(4));
        check("1.0 KB/s", 1);
        const outstanding = inFlight ? request() : null;
        connection(false);
        check("–", 0);
        assert.equal(c.lastDiskStats, null);
        connection(true);
        assert.equal(starts, 2);
        check("–", 0);

        // Bewusst direkt zugestellt. Der normale Anfrageweg kann den Rückruf bereits entfernt haben.
        if (outstanding) {
            outstanding.callback(result(90));
            assert.equal(c.lastDiskStats, null);
            assert.equal(c.isUpdating, false);
            check("–", 0);
        }
        request().callback(result(90));
        check("–", 0);
        request().callback(result(90));
        check("0 B/s", 1);
        request().callback(result(94));
        check("2.0 KB/s", 2);
    }
});

test("Die Ladeanzeige zählt verworfene Antworten des Hilfswegs nicht als Messung", () => {
    const source = readFileSync(new URL("../Services/DgopService.qml", import.meta.url), "utf8");
    const changed = source.match(/^    onDgopAvailableChanged: \{([\s\S]+?)^    \}/m);
    assert.ok(changed);

    // Nur die künstliche Antwortliste. Es gibt keinen Prozess und keinen echten Kanal.
    for (const mode of ["durchgehend", "Verlust", "zweite ausstehend", "Modulwechsel", "Fehler"]) {
        const { context: c } = service();
        const pending = [];
        c.helper = { write(line) { pending.push(JSON.parse(line)); } };
        c._helperCallbacks = {};
        c._helperNextId = 1;
        c.unlocked = true;
        c.unlockLoading = true;
        c._rootSamples = 0;
        c._metaWanted = false;
        c.sessionGpuIdsSeeded = true;
        c.initializeDiskMounts = () => {};
        const notify = vm.runInContext("(function() {" + changed[1] + "\n})", c);
        const next = () => {
            c.updateAllStats();
            assert.equal(pending.length, 1);
            const { id, method } = pending.shift();
            assert.equal(method, "dgop.meta");
            return reply => {
                const callback = c._helperCallbacks[id];
                delete c._helperCallbacks[id];
                callback(reply);
                assert.equal(c.isUpdating, false);
            };
        };
        if (mode === "zweite ausstehend") {
            next()(report("alt"));
            assert.equal(c._rootSamples, 1);
        }
        if (mode !== "durchgehend") {
            const old = next();
            if (mode === "Modulwechsel") {
                c.subscriptionGeneration++;
            } else if (mode !== "Fehler") {
                c.dgopAvailable = c.pollingActive = false;
                notify();
                c.dgopAvailable = c.pollingActive = true;
                notify();
            }
            old(mode === "Fehler" ? { error: "keine Daten" } : report("spät"));
            assert.equal(c._rootSamples, 0, mode);
            assert.equal(c.unlockLoading, true, mode);
        }
        next()(report("neu1"));
        assert.equal(c._rootSamples, 1, mode);
        assert.equal(c.unlockLoading, true, mode);
        next()(report("neu2"));
        assert.equal(c._rootSamples, 2, mode);
        assert.equal(c.unlockLoading, false, mode);
        assert.equal(Object.keys(c._helperCallbacks).length, 0);
    }
});
