import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";

const qml = readFileSync(new URL("../Modules/Lock/Lock.qml", import.meta.url), "utf8");
const block = head => qml.match(new RegExp(`^    ${head} \\{\\n([\\s\\S]*?)^    \\}`, "m"))[1];
const expression = name => qml.match(new RegExp(`readonly property bool ${name}: (.+)`))[1];

// Lock.qml ohne Oberfläche; `erkannt()` spielt die Reihenfolge von CompositorService._applyCompositor nach.
function lockModule({ signature = "", lockAtStartup = true, locked = false } = {}) {
    const calls = [];
    const context = vm.createContext({
        CompositorService: { isKwin: false, compositorDetected: false, hyprlandSignature: signature },
        SettingsData: { customPowerActionLock: "", lockAtStartup, loginctlLockIntegration: true },
        SessionService: { active: true, locked, lockedHint: locked, loginctlAvailable: true },
        IdleService: {}, sessionLock: { secure: false }, powerOffOnLock: false,
        shouldLock: false, pendingLock: false, lockInitiatedLocally: false, lockPowerOffArmed: false, customLockerSpawned: false,
        startPending: false, startDone: false,
        lockWithKde: () => calls.push("KDE sperrt"),
        lockAtLoginWithKde: () => calls.push("KDE beim Anmelden"),
        syncKdeLockOnStart: () => calls.push("KDE-Schlüssel"),
        notifyLoginctl: () => {}, resetLockRetry: () => {}, resetPowerOffFade: () => {}, confirmKdeLock: () => {}, handleLoginctlCustomLock: () => false
    });
    for (const name of ["kdeLock", "lockWayKnown"]) {
        const source = expression(name);
        Object.defineProperty(context, name, { get: () => vm.runInContext(source, context) });
    }
    for (const name of ["startWithKde", "applyStartLock", "followLoginctlLock", "lock", "forceReset"])
        vm.runInContext(`function ${name}() {${block(`function ${name}\\(\\)`)}}`, context);
    vm.runInContext(`function kdeLockChanged() {${block("onKdeLockChanged:")}}\nfunction completed() {${block("Component.onCompleted:")}}`, context);
    context.erkannt = name => {
        if (name === "kwin") {
            context.CompositorService.isKwin = true;
            context.kdeLockChanged();
        }
        context.CompositorService.compositorDetected = true;
        context.applyStartLock();
    };
    return { context, calls };
}

test("KWin nach dem Aufbau erkannt: keine eigene Sperre, KDE übernimmt genau einmal", () => {
    const { context, calls } = lockModule();
    context.completed();
    assert.equal(context.shouldLock, false);
    context.erkannt("kwin");
    assert.equal(context.shouldLock, false);
    assert.deepEqual(calls, ["KDE beim Anmelden"]);
});

test("KWin schon vor dem Aufbau erkannt: gleiches Ergebnis", () => {
    const { context, calls } = lockModule();
    context.erkannt("kwin");
    context.completed();
    assert.equal(context.shouldLock, false);
    assert.deepEqual(calls, ["KDE beim Anmelden"]);
});

test("Ohne Sperre beim Anmelden wird unter KWin nur der Schlüssel abgeglichen", () => {
    const { context, calls } = lockModule({ lockAtStartup: false, locked: true });
    context.completed();
    context.followLoginctlLock();
    context.erkannt("kwin");
    assert.equal(context.shouldLock, false);
    assert.deepEqual(calls, ["KDE-Schlüssel"]);
});

test("Veraltete Hyprland-Kennung unter KWin: die eigene Sperre wird zurückgenommen", () => {
    const { context, calls } = lockModule({ signature: "alt" });
    context.completed();
    context.erkannt("kwin");
    assert.equal(context.shouldLock, false);
    assert.deepEqual(calls, ["KDE beim Anmelden"]);
});

test("Eine Sperre von Hand vor der Erkennung geht unter KWin nicht verloren", () => {
    const { context, calls } = lockModule({ lockAtStartup: false });
    context.completed();
    context.lock();
    context.erkannt("kwin");
    assert.equal(context.shouldLock, false);
    assert.deepEqual(calls, ["KDE sperrt", "KDE-Schlüssel"]);
});

test("Hyprland sperrt beim Start sofort, ohne auf die Erkennung zu warten", () => {
    const { context, calls } = lockModule({ signature: "neu" });
    context.completed();
    assert.equal(context.shouldLock, true);
    context.erkannt("hyprland");
    assert.equal(context.shouldLock, true);
    assert.deepEqual(calls, []);
});

test("Ohne Kennung wird eine bestehende Sperre nach der Erkennung nachgeholt", () => {
    const { context } = lockModule({ lockAtStartup: false, locked: true });
    context.completed();
    context.followLoginctlLock();
    assert.equal(context.shouldLock, false);
    context.erkannt("hyprland");
    assert.equal(context.shouldLock, true);
});
