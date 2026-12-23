import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";
import test from "node:test";

const model = vm.createContext({});
vm.runInContext(readFileSync(new URL("../Modules/SurfaceWidgets/ApplicationModel.js", import.meta.url), "utf8").replace(/^\.pragma.*$/m, ""), model);
const plain = value => JSON.parse(JSON.stringify(value));

test("overflow boundary and empty lists preserve entries and metadata", () => {
    const items = [0, 1, 2].map(index => ({ uniqueKey: String(index), type: "pinned", isPinned: true, payload: index }));
    assert.equal(model.overflow([], 1, 1).count, 0);
    assert.equal(model.overflow(items, 3, 1).count, 0);
    assert.equal(model.overflow(items, 2, 1).count, 1);
    assert.equal(model.overflow(items, 2, 1).items.find(item => item.uniqueKey === "2").payload, 2);
    assert.equal(items.some(item => item.isInOverflow), false);
});

test("pin reorder uses actual items around launcher and overflow boundaries", () => {
    const pins = ["a", "b", "c"];
    const items = [{ type: "pinned", isPinned: true }, { type: "launcher", isPinned: true },
        { type: "pinned", isPinned: true }, { type: "pinned", isPinned: true }, { type: "overflow-toggle" }, { type: "separator" }];
    assert.deepEqual(plain(model.movePin(pins, items, 0, 3)), ["b", "c", "a"]);
    assert.deepEqual(plain(model.movePin(pins, items, 3, 0)), ["c", "a", "b"]);
    assert.deepEqual(plain(model.movePin(pins, items, 3, 1)), ["a", "c", "b"]);
    for (const [from, to] of [[0, 4], [0, 5], [1, 2], [-1, 0], [0, 0]])
        assert.equal(model.movePin(pins, items, from, to), pins);
});

test("own windows take their dock icon from the icon theme and fall back to their own icon", () => {
    const app = { icon: "svg+corner:dohle|settings", themeIcons: ["preferences-system", "systemsettings"] };
    assert.equal(model.themedCoreIcon(app, name => `/theme/${name}.svg`), "/theme/preferences-system.svg");
    assert.equal(model.themedCoreIcon(app, name => name === "systemsettings" ? "/theme/b.svg" : ""), "/theme/b.svg");
    assert.equal(model.themedCoreIcon(app, () => ""), "");
    assert.equal(model.themedCoreIcon({ icon: "x" }, () => "/y"), "");
    assert.equal(model.themedCoreIcon(null, () => "/y"), "");

    const service = readFileSync(new URL("../Services/AppSearchService.qml", import.meta.url), "utf8");
    for (const [id, name] of [["alpe_settings", "preferences-system"], ["alpe_notepad", "accessories-text-editor"], ["alpe_sysmon", "utilities-system-monitor"]])
        assert.match(service, new RegExp(`id: "${id}",[^}]*themeIcons: \\["${name}"`));
    assert.match(service, /themeIcons: plugin\.themeIcons/);
    const button = readFileSync(new URL("../Modules/Dock/DockAppButton.qml", import.meta.url), "utf8");
    assert.match(button, /coreAppData && root\.coreThemeIcon === "" \?/);
    assert.match(button, /return root\.coreThemeIcon;/);
});

test("compositor window identity survives reorder and rejects null", () => {
    const service = readFileSync(new URL("../Services/CompositorService.qml", import.meta.url), "utf8");
    const code = service.slice(service.indexOf("    function windowKey("), service.indexOf("    function getFocusedScreenName("));
    const live = [];
    const context = vm.createContext({ _windowKeys: [], _windowSerial: 0, Toplevels: { toplevels: { values: live } } });
    vm.runInContext(code, context);
    const first = {}, second = {};
    live.push(first, second);
    const key = context.windowKey(first);
    const other = context.windowKey(second);
    assert.notEqual(other, key);
    live.reverse();
    assert.equal(context.windowKey(first), key);
    assert.equal(context.windowKey(second), other);
    assert.equal(context.windowKey(null), "");
    live.splice(live.indexOf(first), 1);
    context.windowKey({});
    assert.equal(context._windowKeys.some(entry => entry.toplevel === first), false);
    assert.equal(context._windowKeys.some(entry => entry.toplevel === second), true);
});

function onPressed(file, scope) {
    const qml = readFileSync(new URL("../Modules/SurfaceWidgets/" + file, import.meta.url), "utf8");
    const handler = qml.match(/^( +)Keys\.onPressed: (event => \{[\s\S]*?^\1\})/m);
    assert.ok(handler, file);
    return vm.runInNewContext("(" + handler[2] + ")", scope);
}

const Qt = { Key_Space: 32, Key_Return: 13, Key_Enter: 10, Key_Right: 39, Key_Left: 37, Key_Up: 38, Key_Down: 40 };

test("Bei den Anwendungen schaltet ein langer Tastendruck nur einmal", () => {
    for (const key of [Qt.Key_Space, Qt.Key_Return, Qt.Key_Enter]) {
        for (const mixed of [false, true]) {
            let count = 0;
            const button = { activate() { count++; } };
            const scope = { Qt, I18n: { isRtl: false }, strip: { renderItems: !mixed },
                activate: button.activate, dockButton: button, slot: { widgetItem: button },
                root: { vertical: false }, appLoader: { active: true } };
            const press = onPressed(mixed ? "SurfaceStrip.qml" : "ApplicationItem.qml", scope);
            for (const isAutoRepeat of [false, true, true]) {
                const event = { key, isAutoRepeat, accepted: false };
                press(event);
                assert.ok(event.accepted);
                assert.equal(count, 1);
            }
            press({ key, isAutoRepeat: false });
            assert.equal(count, 2);
        }
    }
});

test("Pfeile überspringen Trenner und bewegen sich weiter, auch beim Halten", () => {
    for (const vertical of [false, true]) {
        for (const isRtl of [false, true]) {
            let reached = -1;
            const strip = {
                isVertical: vertical, renderItems: true, renderedCount: 4,
                itemAt: i => ({ activeFocusOnTab: i !== 1 && i !== 2, forceActiveFocus() { reached = i; } })
            };
            for (const [index, expected, key] of [
                [0, 3, vertical ? Qt.Key_Down : (isRtl ? Qt.Key_Left : Qt.Key_Right)],
                [3, 0, vertical ? Qt.Key_Up : (isRtl ? Qt.Key_Right : Qt.Key_Left)]
            ]) {
                const press = onPressed("ApplicationItem.qml", { Qt, I18n: { isRtl }, strip, index });
                const event = { key, isAutoRepeat: true, accepted: false };
                press(event);
                assert.ok(event.accepted);
                assert.equal(reached, expected);
            }
        }
    }
});

function stripFunctions(file, names, properties) {
    const qml = readFileSync(new URL("../Modules/SurfaceWidgets/" + file, import.meta.url), "utf8");
    const context = vm.createContext(properties);
    for (const name of names) {
        const source = qml.match(new RegExp("^    function " + name + "\\([^\\n]*\\) \\{[\\s\\S]*?^    \\}", "m"));
        assert.ok(source, name);
        vm.runInContext(source[0], context);
    }
    return context;
}

test("Beim Einklappen wandert nur ein verschwindender Fokus zur Aufklapptaste", () => {
    for (const dock of [false, true]) {
        for (const focused of [-1, 0, 1, 2]) {
            const items = [{}, { isInOverflow: true }, { type: "overflow-toggle" }];
            let target = null;
            const fields = items.map((_, index) => ({
                modelData: { widgetId: "application", appIndex: index },
                activeFocus: focused === index,
                forceActiveFocus(reason) { target = [index, reason]; }
            }));
            const repeater = { count: 3, itemAt: i => fields[i] };
            const keys = { TabFocusReason: 1 };
            const mixedStrip = dock ? stripFunctions("SurfaceStrip.qml", ["focusBeforeCollapse"], {
                activeFocus: focused >= 0, applicationStrip: { items }, Qt: keys,
                appSlot: i => i, repeater
            }) : null;
            const strip = stripFunctions("ApplicationStrip.qml", ["toggleOverflow"], {
                items, mixedStrip, Qt: keys, repeater, overflowExpanded: false
            });
            strip.toggleOverflow(2);
            assert.ok(strip.overflowExpanded);
            assert.equal(target, null);
            strip.toggleOverflow(2);
            assert.equal(strip.overflowExpanded, false);
            assert.deepEqual(target, focused === 1 ? [2, keys.TabFocusReason] : null);
        }
    }
});

test("Das Dock hält den fokussierten Schalter nach der Grössenänderung im Ausschnitt", () => {
    for (const vertical of [false, true]) {
        const scroll = { contentX: 0, contentY: 0, contentItem: {} };
        const field = {
            width: 38, height: 38, activeFocus: true, activeFocusOnTab: true,
            mapToItem: () => ({ x: 426, y: 426 })
        };
        const scope = stripFunctions("SurfaceStrip.qml", ["revealItem", "revealFocusedItem"], {
            activeFocus: true, vertical, availableSize: 420, contentLength: 522, scroll,
            visible: true, dragActive: false, repeater: { count: 1, itemAt: () => field }
        });
        const along = vertical ? "contentY" : "contentX";
        scope.revealFocusedItem();
        assert.equal(scroll[along], 44);
        scope.availableSize = 128;
        scope.revealFocusedItem();
        assert.equal(scroll[along], 336);
        for (const [key, value] of [["dragActive", true], ["activeFocus", false], ["visible", false]]) {
            const saved = scope[key];
            scope[key] = value;
            scroll[along] = 0;
            scope.revealFocusedItem();
            assert.equal(scroll[along], 0);
            scope[key] = saved;
        }
    }
});
