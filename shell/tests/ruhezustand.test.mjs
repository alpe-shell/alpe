// Was nur der Anzeige dient, ruht hinter der Sperre und bei ausgeschaltetem Bildschirm und holt danach nach.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";
import test from "node:test";

const read = path => readFileSync(new URL("../../" + path, import.meta.url), "utf8");

// Ausdruck einer Eigenschaft oder Funktionen aus der QML-Datei in einem Ersatzobjekt auswerten
function expression(source, name) {
    const line = source.split("\n").find(l => new RegExp(`(property \\w+ |^\\s*)${name}: `).test(l));
    assert.ok(line, name);
    return new vm.Script("(" + line.slice(line.indexOf(name + ": ") + name.length + 2) + ")");
}

function functions(source, names, context) {
    for (const name of names) {
        const found = source.match(new RegExp(`^( *)function ${name}\\([^\\n]*\\) \\{\\n[\\s\\S]*?^\\1\\}`, "m"));
        assert.ok(found, name);
        vm.runInContext(found[0], context);
    }
}

test("Der Schreibtisch gilt als verborgen, wenn gesperrt oder der Bildschirm aus ist", () => {
    const hidden = expression(read("shell/Services/IdleService.qml"), "desktopHidden");
    for (const [sessionLocked, monitorsOff, want] of [[false, false, false], [true, false, true], [false, true, true], [true, true, true]])
        assert.equal(hidden.runInNewContext({ sessionLocked, monitorsOff }), want);
});

test("Die Uhr des Sperrbildschirms steht erst bei ausgeschaltetem Bildschirm, die des Schreibtischs schon hinter der Sperre", () => {
    const ticking = expression(read("shell/Modules/BuiltinDesktopPlugins/DesktopClockWidget.qml"), "ticking");
    const value = (lockScreen, locked, off) => ticking.runInNewContext({ lockScreen, IdleService: { desktopHidden: locked || off, monitorsOff: off } });
    assert.deepEqual([value(true, true, false), value(true, true, true)], [true, false]);
    assert.deepEqual([value(false, false, false), value(false, true, false), value(false, false, true)], [true, false, false]);
});

test("Die Helligkeit wird nach der Sperre sofort nachgelesen", () => {
    const source = read("shell/Services/BrightnessService.qml");
    const polling = expression(source, "_kdePolling");
    const value = desktopHidden => polling.runInNewContext({ kdeMode: true, kdeDevices: [1], IdleService: { desktopHidden } });
    assert.deepEqual([value(false), value(true)], [true, false]);
    let read_ = 0;
    const root = { _kdePolling: false, refreshKde: () => read_++ };
    const context = vm.createContext({ root });
    functions(source, ["onDesktopHiddenChanged"], context);
    context.onDesktopHiddenChanged();
    assert.equal(read_, 0);
    root._kdePolling = true;
    context.onDesktopHiddenChanged();
    assert.equal(read_, 1);
});

// Zwei Leisten, ein PluginService
function usageWidgets() {
    const source = read("plugins/claudeCodeUsage/ClaudeCodeUsageWidget.qml");
    const clock = { now: 1000000 };
    let shared = null;
    const service = { getGlobalVar: () => shared, setGlobalVar: (id, name, value) => shared = value };
    const widget = () => {
        const context = vm.createContext({
            Date: { now: () => clock.now }, PluginService: service, usageKey: "a", runKey: "", refreshInterval: 120000,
            usageProcess: { running: false }, usageAt: 0, isLoading: true, refreshEpoch: 0, lines: [], usageLines: []
        });
        context.parseLine = line => context.lines.push(line);
        functions(source, ["refreshUsage", "adoptUsage"], context);
        return context;
    };
    const finish = w => {
        w.usageProcess.running = false;
        w.usageAt = clock.now;
        shared = { key: w.runKey, at: clock.now, lines: ["X=1"] };
    };
    return { one: widget(), two: widget(), clock, finish, shared: () => shared };
}

test("Zwei Leisten fragen den Claude-Verbrauch nur einmal ab", () => {
    const { one, two, clock, finish, shared } = usageWidgets();
    one.refreshUsage();
    two.refreshUsage();
    assert.deepEqual([one.usageProcess.running, two.usageProcess.running], [true, false]);
    clock.now += 3000;
    finish(one);
    two.adoptUsage(shared());
    two.adoptUsage(shared());
    assert.deepEqual([...two.lines], ["X=1"]);
    assert.deepEqual([two.isLoading, two.refreshEpoch], [false, 1]);
    clock.now += 117000;
    two.refreshUsage();
    one.refreshUsage();
    assert.deepEqual([one.usageProcess.running, two.usageProcess.running], [false, true]);
});

test("Nach der Sperre fragt der Claude-Verbrauch nur bei altem Stand, bei neuem Profil sofort", () => {
    const { one, two, clock, finish } = usageWidgets();
    one.refreshUsage();
    finish(one);
    clock.now += 20000;
    one.refreshUsage();
    assert.equal(one.usageProcess.running, false);
    two.usageKey = "b";
    two.refreshUsage();
    assert.equal(two.usageProcess.running, true);
    clock.now += 3600000;
    one.refreshUsage();
    assert.equal(one.usageProcess.running, true);
});

test("Eine hängende Abfrage sperrt die anderen Leisten nicht dauerhaft", () => {
    const { one, two, clock } = usageWidgets();
    one.refreshUsage();
    clock.now += 126000;
    two.refreshUsage();
    assert.equal(two.usageProcess.running, true);
});
