import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";
import { loadScript } from "./qml-script.mjs";

const group = readFileSync(new URL("../Alpe/Widgets/AlpeButtonGroup.qml", import.meta.url), "utf8");
const row = readFileSync(new URL("../Modules/Settings/Widgets/SettingsButtonGroupRow.qml", import.meta.url), "utf8");
const Contrast = loadScript(new URL("../Alpe/Common/Contrast.js", import.meta.url));

function expression(property, source = group) {
    const line = source.split("\n").map(s => s.trim()).find(s => s.startsWith(property + ": "));
    assert.ok(line, property);
    return line.slice(property.length + 2);
}

test("Einstellungen ordnen die Auswahl nur bei zu wenig Platz untereinander an", () => {
    const body = group.match(/function _measureSegments\([^)]*\): real \{([\s\S]*?)\n    \}/)?.[1];
    assert.ok(body);
    const widths = [98, 92, 106];
    const repeater = { count: 3, itemAt: i => ({ implicitWidth: widths[i] }) };
    const naturalWidth = vm.runInNewContext("(function() {" + body + "})()", { repeater, spacing: 4 });
    assert.equal(naturalWidth, 304);
    const layout = (maximumWidth, fillWidth = false, adaptToWidth = true) =>
        vm.runInNewContext(expression("readonly property bool stacked"), { naturalWidth, maximumWidth, fillWidth, adaptToWidth });
    assert.equal(layout(304), false);
    assert.equal(layout(303.5), true);
    assert.equal(layout(-1), false);
    assert.equal(layout(232, true), false);
    assert.equal(layout(232, false, false), false);
    assert.equal(expression("adaptToWidth", row), "true");
    assert.equal(expression("arrowKeysSelect", row), "false");
    assert.match(row, /\bparent: root\s*\n/);
    assert.match(group, /wrapMode: root\.stacked \? Text\.WrapAtWordBoundaryOrAnywhere : Text\.NoWrap/);
});

test("Pfeile verschieben den Fokus in der senkrechten Auswahl ohne Änderung der Einstellung", () => {
    const keys = group.match(/Keys\.onPressed: event => \{([\s\S]*?)\n    \}/)[1];
    const move = group.match(/    function focusSegment\(index\) \{([\s\S]*?)\n    \}/)[1];
    const Qt = { Key_Left: 1, Key_Right: 2, Key_Up: 3, Key_Down: 4, NoModifier: 0, KeypadModifier: 8, TabFocusReason: 7 };
    const actions = [], repeat = { itemAt(i) { return { forceActiveFocus(reason) { actions.push([i, reason]); } }; } };
    const env = vm.createContext({ Qt, I18n: { isRtl: false }, enabled: true, model: ["a", "b", "c"], root: { stacked: true },
        focusIndex: 0, repeater: repeat, multiSelect: false, arrowKeysSelect: false, selectItem() { assert.fail("unerwarteter Schreibzugriff"); } });
    const key = vm.runInContext("function focusSegment(index) {" + move + "} (event => {" + keys + "})", env);
    function send(k, modifiers = 0) {
        const event = { key: k, modifiers, accepted: false };
        key(event);
        env.focusIndex = env.focusedIndex;
        return event.accepted;
    }
    assert.equal(send(Qt.Key_Up), true);
    assert.equal(send(Qt.Key_Down), true);
    assert.equal(send(Qt.Key_Right), true);
    assert.equal(send(Qt.Key_Left, 2), false);
    env.root.stacked = false;
    assert.equal(send(Qt.Key_Down), false);
    env.I18n.isRtl = true;
    assert.equal(send(Qt.Key_Left), true);
    assert.deepEqual(actions, [[2, 7], [0, 7], [1, 7], [2, 7]]);
});

test("Der innere Ring hebt sich in beiden alpe-Farbpaletten von der gewählten Taste ab", () => {
    const binding = expression("border.color", group.slice(group.indexOf("FocusRing {")));
    const grey = v => ({ r: v / 255, g: v / 255, b: v / 255, a: 1 });
    for (const [color, contentColor] of [[grey(226), grey(19)], [grey(22), grey(255)]]) {
        const chosen = vm.runInNewContext(binding, { root: { focusRingColor: color }, segment: { color, contentColor },
            Style: { contrastDark: grey(0), contrastLight: grey(255) }, Contrast });
        assert.ok(Contrast.ratio(chosen, color) >= 3);
    }
});

test("Gekürzte Tasten und reine Symbole behalten Name und Hinweis", () => {
    const tooltip = expression("tooltipText");
    const hint = (showsLabel, truncated, modelData = "Favorit") =>
        vm.runInNewContext(tooltip, { segment: { showsLabel, modelData }, buttonText: { truncated, text: "Favorit" } });
    assert.equal(hint(true, false), "");
    assert.equal(hint(true, true), "Favorit");
    assert.equal(hint(false, false), "Favorit");
    assert.equal(hint(false, true, { tooltip: "Auswahl anheften" }), "Auswahl anheften");
    assert.equal(expression("Accessible.name"), "buttonText.text");
});

test("Eine aus dem Bild gerollte Wahl wird vor dem ersten Ändern zurückgeholt", () => {
    const handler = group.match(/onClicked: \{([\s\S]*?)\n            \}/)[1];
    const segment = { y: 422, height: 46 };
    const selected = [];
    const root = {
        activationReady(item) {
            assert.equal(item, segment);
            if (item.y + item.height <= 364)
                return true;
            item.y = 364 - item.height;
            return false;
        },
        selectItem: index => selected.push(index)
    };
    const click = () => vm.runInNewContext(handler, { root, segment, index: 1 });
    root.segmentReady = vm.runInNewContext(expression("segmentReady", row), { root });
    click();
    assert.deepEqual(selected, []);
    assert.equal(segment.y, 318);
    click();
    assert.deepEqual(selected, [1]);
    root.segmentReady = null;
    segment.y = 422;
    click();
    assert.deepEqual(selected, [1, 1], "Andere Gruppen behalten das bisherige Verhalten");
});

test("Nach dem Umbruch durch den Haken folgt der Bildlauf der aktiven Tastaturwahl", () => {
    const body = row.match(/function revealAfterWrap\(\) \{([\s\S]*?)\n        \}/)[1];
    const buttonGroup = {};
    const button = { parent: buttonGroup, y: 302, height: 46 };
    let moves = 0;
    const root = {
        activeItem: button, focusWithin: true,
        activationVisible: item => item.y + item.height <= 364,
        revealForActivation(item) { item.y = 364 - item.height; ++moves; }
    };
    const reveal = () => vm.runInNewContext("(function() {" + body + "})()", { root, buttonGroup });
    assert.match(row, /onHeightChanged:.*Qt\.callLater\(revealAfterWrap\)/);
    assert.match(row, /onYChanged:.*Qt\.callLater\(revealAfterWrap\)/);
    reveal();
    assert.equal(moves, 0);
    button.y += 50;
    reveal();
    reveal();
    assert.equal(button.y, 318);
    root.focusWithin = false;
    button.y = 352;
    reveal();
    root.activeItem = { y: 352, height: 46 };
    root.focusWithin = true;
    reveal();
    assert.equal(moves, 1);
});

test("Beim Loslassen zählt das Feld unter dem Zeiger, auch wenn die Liste darunter gerollt hat", () => {
    const handler = group.match(/onClicked: \{([\s\S]*?)\n            \}/)[1];
    const body = row.match(/function pointerChoiceReady\(item, point\) \{([\s\S]*?)\n    \}/)[1];
    const segment = { top: 302, height: 46 };
    const chosen = [], deferred = [];
    const root = {
        activationReady() { return false; },
        pointerStillOver(item, point) {
            return point.y >= item.top && point.y < item.top + item.height && point.y < 388;
        },
        selectItem(index) { chosen.push(index); },
        revealPointerChoice(item) { assert.equal(item, segment); }
    };
    const bindings = { root, segment, index: 1, Qt: { callLater: (f, item) => deferred.push(() => f(item)) } };
    root.pointerChoiceReady = vm.runInNewContext("(function(item, point) {" + body + "})", bindings);
    root.segmentReady = vm.runInNewContext(expression("segmentReady", row), bindings);
    const click = () => vm.runInNewContext("(function() {" + handler + "})()", bindings);
    segment.releasePoint = { y: 325 };
    segment.top -= 60;
    click();
    assert.equal(segment.releasePoint, null);
    assert.deepEqual(chosen, []);
    assert.equal(deferred.length, 0);
    segment.top = 352;
    segment.releasePoint = { y: 358 };
    click();
    assert.deepEqual(chosen, [1], "Sichtbaren Teil direkt wählen");
    assert.equal(deferred.length, 1);
    deferred[0]();
    click();
    assert.deepEqual(chosen, [1], "Der Zeigerpunkt gilt nur für diesen einen Klick");
    assert.match(group, /PointHandler\s*\{[^{}]*onPointChanged: if \(active\) segment\.releasePoint = point\.scenePosition/);
    assert.match(group, /onCanceled: releasePoint = null/);
});

test("Auch ohne Tastaturring bleibt die neue, umgebrochene Wahl im Bild", () => {
    const body = row.match(/function revealAfterWrap\(\) \{([\s\S]*?)\n        \}/)[1];
    const buttonGroup = {};
    const item = { parent: buttonGroup, activeFocus: true, selected: true, y: 352, height: 46 };
    const root = { activeItem: item, focusWithin: false,
        activationVisible: button => button.y + button.height <= 364,
        revealForActivation(button) { button.y = 364 - button.height; } };
    const reveal = () => vm.runInNewContext("(function() {" + body + "})()", { root, buttonGroup });
    reveal();
    assert.equal(item.y, 318);
    item.activeFocus = false;
    item.y = 352;
    reveal();
    assert.equal(item.y, 352);
});

test("Die gemeldete Endposition einer Berührung ersetzt den Zwischenpunkt vor der Nullstellung", () => {
    const point = group.slice(group.indexOf("PointHandler {"), group.indexOf("onCanceled: releasePoint"));
    const code = point.match(/onActiveChanged: \{([^]*?)\n                \}/)[1];
    const segment = { clearPointer: () => { segment.releasePoint = null; } };
    const todo = [];
    const Qt = { callLater: func => todo.push(func) };
    const active = (down, y) => vm.runInNewContext(code, { active:down, segment, point:{ scenePosition:{ x:250,y } }, Qt });
    for (const [move, end] of [[385,389],[389,387],[386,389],[385,388]]) {
        active(true,385);
        assert.deepEqual(segment.releasePoint,{x:250,y:385});
        segment.releasePoint = {x:250,y:move};
        active(false,end);
        assert.deepEqual(segment.releasePoint,{x:250,y:end});
        assert.equal(todo.length,1);
        todo.shift()();
        assert.equal(segment.releasePoint,null);
    }
});

test("Ein Tastendruck bei gehaltener Maus verwendet die Sichtbarkeitsregel der Tastatur", () => {
    const root = {
        activationReady: item => item.whole,
        pointerChoiceReady: (item, p) => p.over
    };
    const ready = vm.runInNewContext(expression("segmentReady",row), {root});
    for (const whole of [false,true])
        for (const over of [false,true]) {
            assert.equal(ready({whole, pointerDown:true, releasePoint:{over}}),whole);
            assert.equal(ready({whole, pointerDown:false, releasePoint:{over}}),over);
            assert.equal(ready({whole, pointerDown:false, releasePoint:null}),whole);
        }
    assert.match(group, /readonly property bool pointerDown: pointer\.active/);
});

test("Direkte Gruppen in Leistenwahl und Aktionsart prüfen das wirkliche Ziel", () => {
    const read = file => readFileSync(new URL("../Modules/Settings/" + file + ".qml", import.meta.url), "utf8");
    const settings = read("Widgets/SettingsRow");
    const fn = settings.match(/    (function directGroupReady\(item\) \{[\s\S]*?\n    \})/);
    assert.ok(fn);
    const calls = [];
    const check = vm.runInNewContext("(" + fn[1] + ")", {
        activationReady(item) {
            calls.push("Tastatur");
            return item.visible;
        },
        pointerStillOver(item, point) {
            calls.push("Zeiger");
            return point.y >= item.y && point.y < item.y + item.height;
        }
    });
    for (const [file, id] of [["WidgetsTab","barSelectorRow"],["KeybindEditorDialog","actionTypeRow"]]) {
        const qml = read(file);
        const rowStart = qml.lastIndexOf("SettingsRow {", qml.indexOf("body: AlpeButtonGroup {"));
        const source = qml.slice(rowStart, qml.indexOf("model:", rowStart));
        assert.ok(source.includes("id: " + id));
        assert.ok(source.includes("body: AlpeButtonGroup {"));
        const ready = vm.runInNewContext(expression("segmentReady",source), {[id]:{directGroupReady:check}});
        const pressed = {y:203,height:40,visible:true,pointerDown:false,releasePoint:{x:213,y:223}};
        assert.ok(ready(pressed));
        assert.ok(!ready({...pressed,y:143}));
        assert.ok(!ready({...pressed,y:183}));
        assert.ok(ready({...pressed,y:223}));
        assert.ok(!ready({...pressed,pointerDown:true,visible:false}));
        assert.ok(!ready({...pressed,releasePoint:null,visible:false}));
        assert.ok(ready({...pressed,releasePoint:null}));
        assert.deepEqual(calls.splice(0), ["Zeiger","Zeiger","Zeiger","Zeiger","Tastatur","Tastatur","Tastatur"]);
    }
});

test("Lange Leisten bleiben bei 200 Prozent in der Zeile und die neue Taste im Blick", () => {
    const page = readFileSync(new URL("../Modules/Settings/WidgetsTab.qml", import.meta.url),"utf8");
    const source = page.slice(page.indexOf("id: barSelectorRow"), page.indexOf("onSelectionChanged:",page.indexOf("id: barSelectorRow")));
    assert.equal(expression("arrowKeysSelect",source),"false");
    const adaptToWidth = vm.runInNewContext(expression("adaptToWidth",source));
    const widths = [255.2,267.1,109.82];
    for (const width of [440,880]) {
        const maximumWidth = vm.runInNewContext(expression("maximumWidth",source),{width});
        const stacked = vm.runInNewContext(expression("readonly property bool stacked"),{
            maximumWidth, adaptToWidth, fillWidth:false, naturalWidth:widths.reduce((a,b)=>a+b)+8
        });
        assert.equal(stacked,width===440);
        const sizes = widths.map(natural=>stacked ? maximumWidth : natural);
        assert.ok(stacked ? Math.max(...sizes)<=width : sizes.reduce((a,b)=>a+b)+8<=width);
    }
    const reveal = source.match(/function revealBarChoice\(\) \{([\s\S]*?)\n                \}/);
    assert.ok(reveal);
    const barSelectorGroup = {};
    const moves = [];
    const row = {
        activeItem:{parent:barSelectorGroup}, focusWithin:true,
        activationVisible: item=>!!item.visibleInList, revealForActivation: item=>moves.push(item)
    };
    const run = vm.runInNewContext("(function() {"+reveal[1]+"})",{barSelectorGroup,barSelectorRow:row});
    run();
    assert.deepEqual(moves.splice(0),[row.activeItem]);
    row.activeItem.visibleInList=true;
    run();
    row.activeItem={parent:{}};
    run();
    row.activeItem={parent:barSelectorGroup};
    row.focusWithin=false;
    run();
    row.activeItem=null;
    run();
    assert.deepEqual(moves,[]);
    assert.match(source,/onActiveItemChanged: .*revealBarChoice/);
    assert.match(source,/onHeightChanged: .*revealBarChoice/);
});

test("Eine bestätigte Wahl bei gehaltener Maus übersteht eine weitere Zeigerbewegung", () => {
    const clickBody = group.match(/onClicked: \{([\s\S]*?)\n            \}/)[1];
    const activeBody = group.slice(group.indexOf("PointHandler {")).match(/onActiveChanged: \{([\s\S]*?)\n                \}/)[1];
    const point = { scenePosition: { x: 250, y: 196 } };
    const deferred = [];
    const Qt = { callLater: fn => deferred.push(fn) };
    const segment = {
        pointerDown: false, releasePoint: null, pressConsumed: false,
        clearPointer() { segment.releasePoint = null; segment.pressConsumed = false; }
    };
    const signals = [];
    const root = {
        segmentReady: () => true,
        selectItem: index => signals.push(index)
    };
    const edge = active => {
        segment.pointerDown = active;
        vm.runInNewContext(activeBody, { active, segment, Qt, point });
    };
    const click = () => vm.runInNewContext(clickBody, { root, index: 1, segment });
    const finish = () => deferred.splice(0).forEach(fn => fn());

    edge(true);
    click(); // Bewusste Bestätigung über die Tastatur.
    assert.deepEqual(signals, [1]);
    point.scenePosition = { x: 251, y: 196 };
    segment.releasePoint = point.scenePosition;
    edge(false);
    click(); // Qt meldet nach einer Bewegung ein weiteres clicked beim Loslassen.
    assert.deepEqual(signals, [1]);
    assert.equal(segment.releasePoint, null);
    finish();

    // Weder ein späterer Mausdruck noch ein bewusster zweiter Tastendruck geht verloren.
    edge(true);
    edge(false);
    click();
    finish();
    assert.deepEqual(signals, [1, 1]);
    edge(true);
    click();
    click();
    edge(false);
    click();
    finish();
    assert.deepEqual(signals, [1, 1, 1, 1]);

    // Auch wenn der erste Druck die Gruppe nur einblendet, braucht die Wahl einen neuen Druck.
    edge(true);
    root.segmentReady = () => false;
    click();
    root.segmentReady = () => true;
    edge(false);
    click();
    finish();
    assert.equal(signals.length, 4);
    click();
    assert.equal(signals.length, 5);
});

test("Eine weitere Eingabe nach TouchEnd gilt auch vor dem nächsten Rückruf", () => {
    const code = id => group.slice(group.indexOf(id + ": {") + id.length + 3).split("\n            }")[0];
    const clickBody = code("onClicked");
    const changeBody = code("onPressedChanged");
    const fach = { pointerDown: false, releasePoint: { x: 251, y: 196 }, pressConsumed: true };
    const signals = [];
    const root = {
        segmentReady: segment => segment.releasePoint === null,
        selectItem: index => signals.push(index)
    };
    function clearPointer() {
        if (!fach.pointerDown) {
            fach.releasePoint = null;
            fach.pressConsumed = false;
        }
    }
    function edge(pressed) {
        vm.runInNewContext(changeBody, { root, pressed, clearPointer, ...fach });
    }
    const click = () => vm.runInNewContext(clickBody, { root, index: 1, segment: fach });
    edge(false);
    assert.equal(fach.pressConsumed, true);
    edge(true);
    edge(false);
    click();
    assert.deepEqual(signals, [1]);

    // Ein Bewegungspunkt bei weiterhin gehaltener Maustaste ist kein neuer Druck.
    Object.assign(fach, { pointerDown: true, releasePoint: { x: 251, y: 196 }, pressConsumed: true });
    edge(true);
    assert.equal(fach.pressConsumed, true);
    fach.pointerDown = false;
    edge(false);
    root.segmentReady = () => true;
    click();
    assert.deepEqual(signals, [1]);
});
