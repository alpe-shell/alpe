import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";

const read = path => readFileSync(new URL(path, import.meta.url), "utf8");
const metricsQml = read("../Modals/Launcher/Components/LauncherMetrics.qml");
const resultsQml = read("../Modals/Launcher/ResultsList.qml");

// Schrift mit 1,3-facher Zeilenhöhe; Dichte wie in Theme.qml von -2 (dicht) bis 1 (luftig).
function metrics(fontScale, density) {
    const context = vm.createContext({
        Theme: { listItemHeight: 56, buttonHeightS: 40, spacingXS: 4, spacingXXS: 2, densityStepM: density * 8 },
        rowTitleMetrics: { height: Math.round(16 * fontScale) * 1.3 },
        rowSubtitleMetrics: { height: Math.round(12 * fontScale) * 1.3 }
    });
    for (const name of ["rowHeight", "listRowHeight"])
        context[name] = vm.runInContext(metricsQml.match(new RegExp(`readonly property real ${name}: (.+)`))[1], context);
    return context;
}

const textHeight = m => m.rowTitleMetrics.height + 2 + m.rowSubtitleMetrics.height;

test("Bei normaler Schrift bleibt die Zeilenhöhe in jeder Dichte gleich", () => {
    for (const density of [-2, -1, 0, 1])
        assert.equal(metrics(1, density).listRowHeight, metrics(1, density).rowHeight);
});

test("Bei 200 % Schrift fasst eine Zeile Titel und Untertitel", () => {
    for (const density of [-2, -1, 0, 1]) {
        const m = metrics(2, density);
        assert.ok(m.listRowHeight >= textHeight(m), `Dichte ${density}`);
    }
});

test("Die Trefferliste setzt ihre Zeilen im Abstand der Texthöhe", () => {
    const m = metrics(2, 0);
    const items = ["a", "b", "c"].map(id => ({ id, type: "app" }));
    const root = {
        controller: { sections: [{ id: "apps", items, flatStartIndex: 0 }], getSectionViewMode: () => "list" },
        _bottomSectionHeaderActive: false
    };
    const context = vm.createContext({
        root,
        LauncherMetrics: { rowHeight: m.rowHeight, listRowHeight: m.listRowHeight, rowGap: 2, sectionBand: 36, resultsGap: 4 }
    });
    vm.runInContext(resultsQml.match(/^    function _rebuildVisualModel\(\) \{[\s\S]*?^    \}/m)[0], context);
    context._rebuildVisualModel();
    const starts = root._visualModel.heights.slice(1);
    assert.equal(starts.length, 3);
    for (let i = 1; i < starts.length; i++)
        assert.ok(starts[i] - starts[i - 1] >= textHeight(m));
});
