import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";

const qml = readFileSync(new URL("../Modules/Bar/BarMetrics.qml", import.meta.url), "utf8");

// Kleine Fugenradien wie Theme.innerRadius("s") und ("xs") bei Rundungsstärke 50.
function metrics(theme, inner = 8, pressedInner = 4) {
    const context = vm.createContext({ Theme: theme, segmentInnerRadius: inner, segmentPressedInnerRadius: pressedInner });
    for (const name of ["pillRadius", "cornerRadius"]) {
        const fn = qml.match(new RegExp("^    function " + name + "\\([^)]*\\) \\{\\n[\\s\\S]*?^    \\}", "m"));
        assert.ok(fn, name);
        vm.runInContext(fn[0], context);
    }
    return context;
}

const themes = [
    { shapeMorph: true, pillControls: true },
    { shapeMorph: false, pillControls: false },
];

test("Freie Kapselenden sind halbkreisförmig bei jeder Dicke und jedem Stil ausser «flat»", () => {
    for (const theme of themes) {
        const m = metrics(theme);
        for (const thickness of [16, 20, 24, 26, 28, 30, 34, 40, 48, 60, 72]) {
            for (const style of ["pills", "segments", undefined]) {
                assert.equal(m.pillRadius(thickness, style), thickness / 2);
                for (const press of [0, 0.5, 1])
                    assert.equal(m.cornerRadius(thickness, style, false, press), thickness / 2);
            }
        }
    }
});

test("Fugen und der Stil «flat» behalten ihre kleinen Ecken", () => {
    const m = metrics({ shapeMorph: true, pillControls: true });
    assert.equal(m.cornerRadius(30, "segments", true, 0), 8);
    assert.equal(m.cornerRadius(30, "segments", true, 1), 4);
    assert.equal(m.pillRadius(30, "flat"), 8);
    assert.equal(m.cornerRadius(30, "flat", false, 1), 4);
    assert.equal(m.pillRadius(10, "flat"), 5);
    const still = metrics({ shapeMorph: false, pillControls: false });
    assert.equal(still.cornerRadius(30, "segments", true, 1), 8);
});
