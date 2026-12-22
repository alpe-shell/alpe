import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";

const qml = path => readFileSync(new URL("../" + path + ".qml", import.meta.url), "utf8");
const page = qml("Modals/Settings/SettingsContent");
const row = qml("Modules/Settings/Widgets/SettingsRow");
const toggle = qml("Modules/Settings/Widgets/SettingsToggleRow");

test("Der Seitenkopf folgt der angepassten Schrift und erhält die Berührungsfläche", () => {
    const header = page.slice(page.indexOf("id: pageHeader"), page.indexOf("id: loader", page.indexOf("id: pageHeader")));
    assert.match(header, /height: Math.max\(SettingsMetrics.pageHeaderHeight, pageHeading.contentHeight/);
    assert.match(header, /Math.max\(Theme.iconButtonSize, Theme.minimumTouchTargetSize\)/);
    assert.match(header, /fontSizeMode: Text.HorizontalFit/);
    assert.match(header, /minimumPixelSize: Theme.fontSizeMedium/);
    assert.match(header, /font.pixelSize: Theme.fontSizeXXLarge/);
    assert.match(header, /elide: Text.ElideNone/);
    assert.match(header, /wrapMode: Text.Wrap/);
});

test("Das Einblenden eines Tastaturziels spart zuerst beim Abstand", () => {
    const body = page.match(/function _reveal\(item\) \{([\s\S]*?)\n    \}/)[1];
    const reveal = vm.runInNewContext("(item => {" + body + "})", { Theme: { spacingL: 16 } });
    function check(height, expected) {
        let result;
        const view = {
            flick() {}, contentHeight: 900, height: 210, revealInsetTop: 24, revealInsetBottom: 24,
            revealRange(top, bottom) { result = [top, bottom]; }
        };
        reveal({ parent: view, height, mapToItem: () => ({ y: 180 }) });
        assert.deepEqual(result, expected);
    }
    check(44, [164, 240]);
    check(153, [175.5, 337.5]);  // Von 162 nutzbaren Pixeln bleiben nur neun frei.
    check(162, [180, 342]);
    check(200, [164, 396]);
});

test("Neben dem Schalter steht der Titel, darunter bleibt die ganze Breite frei", () => {
    const wide = row.match(/readonly property bool wideSubtitle: (.*)/)?.[1];
    const offset = row.match(/readonly property real controlOffset: (.*)/)?.[1];
    assert.ok(wide && offset);
    assert.match(toggle, /allowWideSubtitle: true/);
    assert.match(row, /property bool allowWideSubtitle: false/);
    const env = { root: { allowWideSubtitle: true, title: "Goth-Ecken", subtitle: "Details" },
        Theme: { fontSizeSmall: 24 }, titleLabel: { height: 72 }, textColumn: { height: 229, width: 124 } };
    function measure() {
        env.wideSubtitle = vm.runInNewContext(wide, env);
        return vm.runInNewContext(offset, env);
    }
    assert.equal(measure(), -78.5);
    env.textColumn.width = 420;
    assert.equal(measure(), 0);
    env.textColumn.width = 124;
    env.root.allowWideSubtitle = false;
    assert.equal(measure(), 0);
    assert.equal(row.match(/anchors.verticalCenterOffset: headerLine.controlOffset/g)?.length, 3);
    assert.match(row, /width: headerLine.wideSubtitle \? headerLine.width - .* : parent.width/);
});

test("Die Zeilen erkennen beide Gruppen und erhalten den Rückweg nach dem Zurücksetzen", () => {
    const method = name => row.match(new RegExp("function " + name + "\\([^)]*\\) \\{[\\s\\S]*?\\n    \\}"))?.[0];
    const methods = ["_groupHost", "_edge", "_contains"].map(method);
    assert.ok(methods.every(Boolean));
    const host = { isSettingsGroupHost: true, isEdge: (_item, first) => first };
    const root = { parent: host };
    const env = { groupItem: root, root, _edgeInContainer: () => true };
    const pair = vm.runInNewContext(methods.join("\n") + "\n[_edge, _contains]", env);
    const [edge, contains] = pair;
    for (const parent of [host, { parent: host }]) {
        root.parent = parent;
        assert.ok(edge(true));
        assert.equal(edge(false), false);
    }
    root.parent = { parent: null };
    assert.ok(edge(true) && edge(false));
    const child = { parent: root, visualFocus: false };
    assert.equal(contains(child), true);
    assert.equal(contains(child, true), false);
    child.visualFocus = true;
    assert.ok(contains(child, true));
    assert.equal(contains({ parent: host, visualFocus: true }, true), false);
});

function paging() {
    const body = row.match(/function _pageDescription\(f, forward\) \{([\s\S]*?)\n    \}/)[1];
    const pressSurface = { height: 720, mapToItem: () => ({ y: 178 }) };
    const f = {
        height: 288, contentHeight: 1220, originY: 20, contentY: 138,
        revealInsetTop: 24, revealInsetBottom: 24, stops: 0,
        stopMomentum() { this.stops++; }
    };
    const move = forward => vm.runInNewContext("(function() {" + body + "})()", {
        f, forward, pressSurface, Theme: { spacingL: 16, fontSizeSmall: 24 }
    });
    return { f, pressSurface, move };
}

test("Bild ab und Bild auf lassen einen gemeinsamen Textstreifen und halten am Zeilenende", () => {
    const { f, move } = paging();
    const offsets = [f.contentY];
    for (let i = 0; i < 4; ++i) {
        assert.equal(move(true), true);
        offsets.push(f.contentY);
    }
    assert.deepEqual(offsets, [138, 339, 540, 634, 634]);
    assert.equal(f.contentY + f.height - f.revealInsetBottom, 178 + 720);
    for (let i = 0; i < 4; ++i) {
        const previous = f.contentY;
        assert.equal(move(false), true);
        assert.ok(previous - f.contentY <= 201);
    }
    assert.equal(f.contentY, 138);
    assert.equal(f.stops, 8);
});

test("Kurze Hilfen, fremder Fokus und Tasten mit Zusätzen behalten ihr Verhalten", () => {
    const { f, pressSurface, move } = paging();
    pressSurface.height = 240;
    assert.equal(move(true), false);
    assert.equal(f.contentY, 138);
    assert.equal(f.stops, 0);
    const keys = row.match(/Keys\.onPressed: event => \{([\s\S]*?)\n    \}/)[1];
    const Qt = { Key_PageDown: 1, Key_PageUp: 2, NoModifier: 0, KeypadModifier: 4 };
    const calls = [];
    const root = { readDescription: forward => (calls.push(forward), true) };
    for (const [key, modifiers, accepted] of [[1, 0, true], [2, 4, true], [1, 8, false]]) {
        const event = { key, modifiers, accepted: false };
        vm.runInNewContext("(function() {" + keys + "})()", { Qt, event, root, clickable: true, enabled: true });
        assert.equal(event.accepted, accepted);
    }
    assert.deepEqual(calls, [true, false]);
    assert.match(row, /if \(activeItem !== root \|\| !subtitle \|\| !_shown\(pressSurface\)\)/);
    assert.match(keys, /!event\.isAutoRepeat && root\.activationReady\(pressSurface\)/);
});

test("Loslassen an der Unter- oder Rechtskante zählt weder für die Taste noch für den Ausschnitt", () => {
    const body = row.match(/function pointerStillOver\(item, scenePoint\) \{([\s\S]*?)\n    \}/)[1];
    const hit = vm.runInNewContext("((item, scenePoint) => {" + body + "})",
        { _shown: item => item.visible, _scrollsVertically: item => item.isViewport });
    const rect = (x0, y0, width, height) => ({
        width, height, visible: true,
        mapFromItem: (_, x, y) => ({ x: x - x0, y: y - y0 }),
        contains: p => p.x >= 0 && p.y >= 0 && p.x < width && p.y < height
    });
    const frame = { ...rect(10, 100, 480, 288), isViewport: true };
    const button = { ...rect(100, 352, 300, 46), parent: frame };
    assert.ok(hit(button, { x: 100, y: 352 }));
    assert.ok(hit(button, { x: 250, y: 387.75 }));
    assert.equal(hit(button, { x: 250, y: 388 }), false);
    assert.equal(hit(button, { x: 400, y: 375 }), false);
    const moved = { ...rect(100, 338, 300, 46), parent: frame };
    assert.ok(hit(moved, { x: 250, y: 383.75 }));
    assert.equal(hit(moved, { x: 250, y: 384 }), false);
    frame.parent = { ...rect(0, 100, 250, 300), isViewport: true };
    assert.equal(hit(moved, { x: 250, y: 365 }), false);
    assert.ok(hit(moved, { x: 249.75, y: 365 }));
});

test("Nach dem Leeren folgt der Fokus der Suchzeile, sofern er noch auf Löschen steht", () => {
    assert.match(qml("Alpe/Widgets/AlpeSearchField"),/showClearButton: true/);
    const text = qml("Alpe/Widgets/AlpeTextField");
    const clear = text.slice(text.indexOf('objectName: "clearButton"')).split("sourceComponent:")[0];
    const handler = clear.match(/onVisibleChanged: \{([\s\S]*?)\n                \}/);
    assert.ok(handler, "Löschen übergibt den Tastaturfokus vor der nächsten Eingabe");
    let focusCount = 0;
    const root = {text:"", visible:true, readOnly:false, enabled:true,
        forceActiveFocus:()=>focusCount++};
    function update(visible,activeFocus,options={}) {
        vm.runInNewContext(handler[1], {visible,activeFocus,root:{...root,...options}});
    }
    update(false,true);
    assert.equal(focusCount,1);
    update(true,true);
    update(false,false);
    update(false,true,{text:"berg"});
    update(false,true,{visible:false});
    update(false,true,{enabled:false});
    update(false,true,{readOnly:true});
    assert.equal(focusCount,1,"Kein Fokuswechsel in verdeckten oder fremden Feldern");
    assert.match(clear,/root\.cleared\(\);\s*root\.clear\(\);/);
});

test("Ein gedrücktes Löschen bestätigt weder die leere Suche noch einen weitergeleiteten Treffer", () => {
    const text = qml("Alpe/Widgets/AlpeTextField");
    const clear = text.slice(text.indexOf('objectName: "clearButton"')).split("sourceComponent:")[0];
    assert.match(clear, /Keys\.onReturnPressed: event => clearOnPress\(event\)/);
    assert.match(clear, /Keys\.onEnterPressed: event => clearOnPress\(event\)/);
    assert.match(clear, /Keys\.onSpacePressed: event => \{\s*event\.accepted = event\.isAutoRepeat/);
    assert.match(clear, /event\.key === Qt\.Key_Space && event\.isAutoRepeat/);
    assert.match(text, /Keys\.forwardTo: root\.showClearButton \? \[clearPress\]\.concat\(root\.keyForwardTargets\) : root\.keyForwardTargets/);
    const mark = clear.match(/(function clearOnPress\(event\) \{[^]*?\n                \})/);
    const control = text.match(/(function consume\(event, release\) \{[^]*?\n        \})/);
    assert.ok(mark && control);
    for (const key of [16777220,16777221]) {
        let count = 0;
        const clearPress = {heldKeys:new Set()};
        const start = vm.runInNewContext("(" + mark[1] + ")", {clearPress, click:()=>count++});
        const check = vm.runInNewContext("(" + control[1] + ")", {clearPress});
        const event = (isAutoRepeat, code=key) => ({key:code, isAutoRepeat, accepted:false});
        start(event(false));
        start(event(true));
        assert.equal(count,1);
        assert.ok(clearPress.heldKeys.has(key));
        for (const release of [true,false,false]) {
            const repeated = event(true);
            check(repeated,release);
            assert.equal(repeated.accepted,true);
            assert.ok(clearPress.heldKeys.has(key));
        }
        const other = event(false,16777237);
        check(other,false);
        assert.equal(other.accepted,false);
        const up = event(false);
        check(up,true);
        assert.equal(up.accepted,true);
        assert.equal(clearPress.heldKeys.size,0);
        const fresh = event(false);
        check(fresh,false);
        assert.equal(fresh.accepted,false);
        // Auch ein verlorenes Loslassen sperrt keinen neuen Tastendruck.
        start(event(false));
        check(fresh,false);
        assert.equal(fresh.accepted,false);
        assert.equal(clearPress.heldKeys.size,0);
    }
});

test("Der Dateifilter behält beim Leeren sein Eingabefeld", () => {
    const launcher = qml("Modals/Launcher/LauncherContent");
    const from = launcher.indexOf("id: extFilterField");
    assert.ok(from > 0);
    const filter = launcher.slice(from, launcher.indexOf("onTextChanged:",from));
    const field = qml("Alpe/Widgets/AlpeTextField");
    const enabled = filter.match(/showClearButton: (.+)/)[1];
    const state = field.match(/active: (root\.showClearButton[^\n]+)\s+visible: (active[^\n]+)/);
    assert.ok(state);
    for (const text of ["berg", "", "z"]) {
        const root = {text, readOnly:false, showClearButton:vm.runInNewContext(enabled,{text})};
        const active = vm.runInNewContext(state[1],{root});
        assert.equal(active,true);
        assert.equal(vm.runInNewContext(state[2],{root,active}),text.length > 0);
    }
});

test("Bei Rückkehr ins Suchfeld zählt die gehaltene Eingabe weiter als ein einziger Druck", () => {
    const text = qml("Alpe/Widgets/AlpeTextField");
    const focus = text.match(/onInputFocusedChanged: (\{[^]*?\n    \})/);
    const body = text.match(/(function consume\(event, release\) \{[^]*?\n        \})/);
    assert.ok(focus && body);
    for (const key of [16777220, 16777221]) {
        const clearPress = {heldKeys:new Set([key])};
        const changes = [];
        const props = {clearPress, strokeMotion:{retarget(){}}, focusStateChanged:value=>changes.push(value)};
        for (const inputFocused of [false,true])
            vm.runInNewContext(focus[1],{...props,inputFocused});
        assert.deepEqual(changes,[false,true]);
        const consume = vm.runInNewContext("(" + body[1] + ")",{clearPress});
        for (const [release,isAutoRepeat,expected] of [[true,true,true],[false,true,true],[true,false,true],[false,false,false]]) {
            const event = {key,isAutoRepeat,accepted:false};
            consume(event,release);
            assert.equal(event.accepted,expected);
        }
    }
});

test("Eine externe Leerung während der Leertaste fügt keine automatische Eingabe ein", () => {
    const text = qml("Alpe/Widgets/AlpeTextField");
    const clear = text.slice(text.indexOf('objectName: "clearButton"')).split("sourceComponent:")[0];
    const press = clear.match(/Keys\.onSpacePressed: (event => \{[^]*?\n                \})/);
    const release = clear.match(/Keys\.onReleased: (event => \{[^]*?\n                \})/);
    const consume = text.match(/(function consume\(event, release\) \{[^]*?\n        \})/);
    assert.ok(press && release && consume);
    const key = 32;
    const clearPress = {heldKeys:new Set()};
    const event = isAutoRepeat => ({key,isAutoRepeat,accepted:false});
    const handler = match => vm.runInNewContext("(" + match[1] + ")", {clearPress, Qt:{Key_Space:key}});
    const down = handler(press);
    const up = handler(release);
    const field = handler(consume);
    for (const moveFocus of [true,false]) {
        const first = event(false);
        down(first);
        assert.equal(first.accepted,false, "Qt übernimmt den normalen Druck");
        for (const end of [true,false,true,false]) {
            const repeat = event(true);
            if (moveFocus)
                field(repeat,end);
            else
                (end ? up : down)(repeat);
            assert.equal(repeat.accepted,true);
            assert.ok(clearPress.heldKeys.has(key));
        }
        const last = event(false);
        if (moveFocus)
            field(last,true);
        else
            up(last);
        assert.equal(last.accepted,moveFocus,"Nur die noch sichtbare Taste nutzt das Loslassen");
        assert.equal(clearPress.heldKeys.size,0);
        const fresh = event(false);
        field(fresh,false);
        assert.equal(fresh.accepted,false);
    }
});

test("Zwei nacheinander benutzte Löschtasten haben unabhängige Druckfolgen", () => {
    const text = qml("Alpe/Widgets/AlpeTextField");
    const clear = text.slice(text.indexOf('objectName: "clearButton"')).split("sourceComponent:")[0];
    const start = clear.match(/(function clearOnPress\(event\) \{[^]*?\n                \})/);
    const space = clear.match(/Keys\.onSpacePressed: (event => \{[^]*?\n                \})/);
    const end = clear.match(/Keys\.onReleased: (event => \{[^]*?\n                \})/);
    const control = text.match(/(function consume\(event, release\) \{[^]*?\n        \})/);
    assert.ok(start && space && end && control);
    const event = (key,isAutoRepeat=false) => ({key,isAutoRepeat,accepted:false});
    for (const [first,second] of [[16777220,32],[16777221,32],[16777220,16777221],[16777221,16777220]]) {
        let clicks = 0;
        const clearPress = {heldKeys:new Set()};
        const handler = match => vm.runInNewContext("(" + match[1] + ")", {
            clearPress, Qt:{Key_Space:32}, click:()=>clicks++
        });
        const down = handler(start);
        const check = handler(control);
        down(event(first));
        if (second === 32) {
            handler(space)(event(second));
            const last = event(second);
            handler(end)(last);
            assert.equal(last.accepted,false);
        } else {
            down(event(second));
            const last = event(second);
            check(last,true);
            assert.equal(last.accepted,true);
        }
        for (const [release,repeat] of [[true,true],[false,true],[true,false]]) {
            const held = event(first,repeat);
            check(held,release);
            assert.equal(held.accepted,true,"Keine Weitergabe an den Vorschlag unter dem Feld");
        }
        assert.equal(clicks,second === 32 ? 1 : 2);
        for (const key of [first,second]) {
            const fresh = event(key);
            check(fresh,false);
            assert.equal(fresh.accepted,false);
        }
    }
});
