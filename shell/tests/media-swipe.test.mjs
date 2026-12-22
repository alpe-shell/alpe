import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";

const chrome = readFileSync(new URL("../Alpe/Dash/Media/AlpeChrome.qml", import.meta.url), "utf8");
const input = readFileSync(new URL("../Alpe/Common/WheelInput.js", import.meta.url), "utf8");
const Qt = { NoModifier: 0, NoScrollPhase: 0, ScrollBegin: 1, ScrollUpdate: 2, ScrollEnd: 3, ScrollMomentum: 4 };

function probe() {
    const moves = [];
    const context = vm.createContext({
        Qt, stage: { threshold: 53, switchView(dx) { moves.push(dx); } },
        distance: 0, switched: false, phased: false,
        swipeTimeout: { pending: false, restart() { this.pending = true; }, stop() { this.pending = false; } }
    });
    context.WheelInput = vm.runInContext(input.replace(/^\.pragma library/, "") + "\n;({isTouchpad})", context);
    const source = chrome.slice(chrome.indexOf("id: horizontalScroll"));
    const reset = source.match(/function resetSwipe\(\) \{[^}]*\}/);
    const handler = source.match(/onWheel: (event => \{[\s\S]*?^            \})/m);
    assert.ok(reset && handler);
    vm.runInContext(reset[0], context);
    const wheel = vm.runInContext(handler[1], context);
    function send(x, y, phase = Qt.ScrollUpdate, modifiers = 0, angle = x * 8) {
        const event = { phase, modifiers, angleDelta: { x: angle, y: y * 8 }, pixelDelta: { x, y } };
        wheel(event);
        return event.accepted;
    }
    function pause() {
        if (context.swipeTimeout.pending) {
            context.swipeTimeout.stop();
            context.resetSwipe();
        }
    }
    return { send, moves, pause };
}

test("Ein Wisch wechselt die Ansicht erst nach genügend Weg und nur einmal", () => {
    const { send, moves } = probe();
    send(-20, 2, Qt.ScrollBegin);
    send(-20, 1);
    assert.deepEqual(moves, []);
    send(-20, 2);
    send(140, 2);
    send(140, 0, Qt.ScrollMomentum);
    send(60, 0, Qt.ScrollEnd);
    assert.deepEqual(moves, [-60]);
    send(33, 0, Qt.ScrollBegin);
    send(21, 0);
    assert.deepEqual(moves, [-60, 54]);
});

test("Senkrechtes Lesen, Tastenkombinationen und Nachlauf lösen keinen Wechsel aus", () => {
    const { send, moves } = probe();
    assert.equal(send(-12, 130, Qt.ScrollBegin), false);
    assert.equal(send(55, -55), false);
    assert.equal(send(100, 0, Qt.ScrollUpdate, 1), false);
    send(160, 0, Qt.ScrollMomentum);
    send(140, 0, Qt.ScrollEnd);
    assert.deepEqual(moves, []);
});

test("Bei reinen Pixelereignissen bleiben auch die nächsten Schritte für Qt sichtbar", () => {
    const { send, moves } = probe();
    assert.equal(send(-33, 0, Qt.ScrollBegin, 0, 0), false);
    assert.equal(send(-34, 0, Qt.ScrollUpdate, 0, 0), false);
    assert.deepEqual(moves, [-67]);
});

test("Ein waagrechter Radschritt nutzt den Winkel, auch wenn Qt Pixel mitliefert", () => {
    const { send, moves } = probe();
    assert.equal(send(8, 0, Qt.NoScrollPhase, 0, 120), true);
    assert.deepEqual(moves, [120]);
});

test("Eine Scrollphase bleibt über eine Pause hinweg derselbe Wisch", () => {
    const { send, moves, pause } = probe();
    send(-27, 0, Qt.ScrollBegin);
    send(-27, 0);
    pause();
    send(27, 0);
    send(27, 0);
    send(0, 0, Qt.ScrollEnd);
    assert.deepEqual(moves, [-54]);
    send(54, 0, Qt.ScrollBegin);
    send(0, 0, Qt.ScrollEnd);
    assert.deepEqual(moves, [-54, 54]);
});

test("Einzelne Radschritte brauchen keine Wartezeit und sammeln nur gleichgerichtete Teilwinkel", () => {
    const { send, moves, pause } = probe();
    const wheel = dx => send(0, 0, Qt.NoScrollPhase, 0, dx);
    wheel(-120);
    wheel(120);
    assert.deepEqual(moves, [-120, 120]);
    wheel(60);
    pause();
    wheel(60);
    assert.deepEqual(moves, [-120, 120]);
    wheel(-60);
    wheel(-60);
    assert.deepEqual(moves, [-120, 120, -120]);
    wheel(60);
    send(59, 0, Qt.ScrollBegin);
    send(0, 0, Qt.ScrollEnd);
    wheel(60);
    assert.deepEqual(moves, [-120, 120, -120, 59]);
});

test("Beim Öffnen bleibt der Liedtext neben seiner Taste im Blick, auch wenn Ausgabe umbricht", () => {
    const block = chrome.match(/function revealLyrics\(\) \{[\s\S]*?^    \}/m);
    assert.ok(block);
    const view = { contentY: 920, height: 285, contentHeight: 1205, originY: 0, revealInsetBottom: 4 };
    const placed = (y, height) => ({
        height,
        mapToItem(_item, _x, offset) { return { y: y + offset }; }
    });
    const lyricsButton = { ...placed(1043, 48), activeFocus: true, visible: true, pressed: false };
    const context = vm.createContext({
        compact: true, lyricsWanted: true, player: { contentViewport: view },
        stage: placed(790, 237), controls: { forceLayout() {} },
        lyricsButton, modeRow: placed(1043, 104), Theme: { spacingS: 8, focusRingOffset: 3 }
    });
    vm.runInContext(block[0].replace(" as AlpeFlickable", ""), context);
    context.revealLyrics();
    assert.ok(814 >= view.contentY, "Erste Textzeile oben abgeschnitten");
    assert.ok(1091 + 3 <= view.contentY + view.height - view.revealInsetBottom, "Taste im Verlauf");
    for (const state of [{ pressed: true }, { activeFocus: false }, { visible: false }]) {
        Object.assign(lyricsButton, { pressed: false, activeFocus: true, visible: true }, state);
        view.contentY = 540;
        context.revealLyrics();
        assert.equal(view.contentY, 540);
    }
});

test("Am Klartextende behält die Liste auch hinter dem Cover ihre Höhe und Ränder", () => {
    const pane = readFileSync(new URL("../Alpe/Dash/Media/AlpeLyricsPane.qml", import.meta.url), "utf8");
    const item = chrome.match(/AlpeLyricsPane \{([^}]+)\}/)[1];
    const list = pane.match(/ListView \{\s*id: transcript([\s\S]+?)anchors.left:/)[1];
    const value = (source, key, scope) => {
        const line = source.split("\n").find(row => row.trim().startsWith(key + ": "));
        assert.ok(line, key);
        return vm.runInNewContext(line.slice(line.indexOf(":") + 1), scope);
    };
    function height(lyricsWanted, compact) {
        const viewport = { height: 293, revealInsetTop: 24, revealInsetBottom: 24 };
        const root = { compact, lyricsWanted, stageHeight: compact ? 245 : 843, hasText: true, verticalInset: 24 };
        const stage = { root, viewport };
        for (const [key, type] of [["tall", "bool"], ["followPage", "bool"], ["textHeight", "real"]])
            stage[key] = value(chrome, "readonly property " + type + " " + key, stage);
        stage.height = stage.followPage ? stage.textHeight : root.stageHeight;
        const frame = { root, stage, parent: stage, visible: lyricsWanted };
        const note = { height: 24, bottom: 48, visible: lyricsWanted };
        const Theme = { spacingS: 8, spacingL: 16, spacingXL: 24 };
        root.height = value(item, "height", frame);
        root.roomForNote = value(pane, "readonly property bool roomForNote", {
            ...root, Theme, note, currentMetrics: { height: 38 }
        });
        const layout = { root, Theme, note, parent: { top: 0 } };
        const prop = name => value(list, "anchors." + name, layout);
        return root.height - prop("top") - prop("topMargin") - prop("bottomMargin");
    }
    for (const compact of [false, true]) {
        assert.equal(height(true, compact), 157);
        assert.equal(height(false, compact), height(true, compact));
    }
});
