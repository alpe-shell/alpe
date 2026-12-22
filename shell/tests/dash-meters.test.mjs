import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";
import { loadScript } from "./qml-script.mjs";

const source = name => readFileSync(new URL("../Alpe/Dash/Overview/" + name + "Card.qml", import.meta.url), "utf8");
const Format = loadScript(new URL("../Common/Format.js", import.meta.url));

// Wie im Rastertest die Methoden und Bindungen der Karten selbst auswerten.
function methods(card, scope, ...names) {
    const context = vm.createContext(scope);
    for (const name of names) {
        const match = source(card).match(new RegExp("^    function " + name + "\\([^\\n]*\\n[\\s\\S]*?^    }", "m"));
        assert.ok(match, card + "." + name);
        vm.runInContext(match[0], context);
    }
    return context;
}

function values(card, scope, ...names) {
    const qml = source(card);
    const context = vm.createContext({ Format, options: { trend: true, io: true, swap: true, temperature: true }, ...scope });
    for (const [, name, expression] of qml.matchAll(/^    readonly property bool (\w+): (.+)$/gm))
        Object.defineProperty(context, name, { get: () => vm.runInContext(expression, context) });
    return names.map(name => {
        const match = qml.match(new RegExp("^    (?:readonly property \\w+ )?" + name + ": (.+(?:\\n +&& .+)*)", "m"));
        assert.ok(match, card + "." + name);
        context[name] = vm.runInContext(match[1], context);
        return context[name];
    });
}

test("Bei 200 % halten auch eine einzelne Spalte und vier Messungen die Platzgrenze ein", () => {
    // Schriftmasse in px. Die normale Rasterfuge ist 8, bei «Weiträumig» 10.
    const { meterLayout } = methods("SystemMonitor", {
        Theme: { spacingXXS: 2, spacingXS: 4, spacingS: 8, spacingM: 12, fontSizeMedium: 28, fontSizeSmall: 24 },
        DashMetrics: { meterBarThickness: 12 },
        nameMetrics: { height: 36 }, valueMetrics: { height: 36 },
        columnMetrics: { height: 31, advanceWidth: 68 }, nameWidth: 83, valueWidth: 78,
        minimumSize: 10, minimumMetrics: { advanceWidth: () => 51 }
    }, "meterLayout");
    const narrow = meterLayout((480 - 5 * 8) / 6, 200, 3);
    assert.equal(narrow.columns, 1);
    assert.equal(narrow.rows, false);
    assert.ok((200 - 2 * narrow.pad - 2 * narrow.gap) / 3 >= 60);
    const minimum = meterLayout((480 - 7 * 10) / 8, 96, 4);
    assert.equal(minimum.rows, true);
    assert.equal(minimum.bars, false);
    assert.ok(51.25 - 2 * minimum.pad >= 51);
    assert.ok(minimum.inlineSize >= 10);
    const wide = meterLayout(418, 200, 4);
    assert.ok(wide.bars && wide.rows);
    assert.equal(meterLayout(319, 96, 4).columns, 4);
});

test("Eine abgemeldete oder lückenhafte Probe zeichnet keine alte Füllung", () => {
    const DgopService = { dgopAvailable: true, cpuSampleCount: 0, cpuUsage: 37, cpuTemperature: 51,
        totalMemoryKB: 1024, memoryUsage: 44, memoryInfo: null };
    const m = methods("SystemMonitor", { DgopService, gpu: {} }, "meterValue", "meterText");
    const keys = ["cpu", "gpu", "temp", "memory"];
    assert.deepEqual(keys.map(k => m.meterValue(k)), [-1, -1, -1, -1]);
    assert.deepEqual(keys.map(k => m.meterText(k)), ["–", "–", "–", "–"]);
    Object.assign(DgopService, { cpuSampleCount: 1, cpuUsage: 0, memoryInfo: {}, memoryUsage: 0 });
    m.gpu.usage = 0;
    assert.deepEqual(keys.map(k => m.meterText(k)), ["0\u00a0%", "0\u00a0%", "51°", "0\u00a0%"]);
    m.gpu.usage = NaN;
    assert.equal(m.meterText("gpu"), "–");
    DgopService.dgopAvailable = false;
    assert.deepEqual(keys.map(k => m.meterValue(k)), [-1, -1, -1, -1]);
});

test("CPU und Speicher unterscheiden fehlende Proben von gemessenen Nullwerten", () => {
    const DgopService = { dgopAvailable: true, cpuSampleCount: 0, cpuUsage: 37, cpuTemperature: 51,
        memoryInfo: null, memoryUsage: 44, totalMemoryKB: 1024, totalSwapKB: 100, usedSwapKB: 13 };
    const cpu = () => values("Cpu", { DgopService }, "usage", "valueText", "showTrend", "badgeText");
    const ram = () => values("Memory", { DgopService }, "usage", "valueText", "showTrend", "badgeText");
    assert.deepEqual(cpu(), [-1, "–", false, ""]);
    assert.deepEqual(ram(), [-1, "–", false, ""]);
    Object.assign(DgopService, { cpuSampleCount: 1, cpuUsage: 0, memoryInfo: {}, memoryUsage: 0 });
    assert.deepEqual(cpu(), [0, "0%", true, "51°"]);
    assert.deepEqual(ram(), [0, "0%", true, "13%"]);
    DgopService.dgopAvailable = false;
    assert.deepEqual(cpu(), [-1, "–", false, ""]);
    assert.deepEqual(ram(), [-1, "–", false, ""]);
});

test("Die Leserate fehlt bis zum ersten Zeitintervall und darf danach null sein", () => {
    const DgopService = { dgopAvailable: true, diskReadRate: 0, diskHistory: { read: [] } };
    const rate = () => values("Disk", { DgopService }, "trend", "badgeText", "showTrend").slice(1);
    assert.deepEqual(rate(), ["–", false]);
    DgopService.diskHistory.read.push(0);
    assert.deepEqual(rate(), ["0 B/s", true]);
    DgopService.diskReadRate = NaN;
    assert.deepEqual(rate(), ["–", false]);
});

test("Die Netzwerkkarte behält die Einheit und blendet den Verlauf bei Ausfall aus", () => {
    const DgopService = { networkRateAvailable: false, networkRxRate: 1048550, networkTxRate: 1073741780 };
    const network = () => values("Network", { DgopService }, "valueText", "badgeText", "showTrend");
    assert.deepEqual(network(), ["–", "–", false]);
    DgopService.networkRateAvailable = true;
    assert.deepEqual(network(), ["1024.0 KB/s", "1024.0 MB/s", true]);
    const { rateText } = methods("Metric", { Theme: { fontSizeMedium: 28 } }, "rateText");
    const metrics = { advanceWidth: 150, height: 36, font: { pixelSize: 28 } };
    assert.equal(rateText(network()[1], metrics, 49, 72), "1024.0\nMB/s");
    assert.equal(rateText(network()[1], metrics, 130, 36), "1024.0 MB/s");
    assert.equal(rateText("100%", metrics, 49, 72), "100%");
});

test("Beim Breitenwechsel lässt sich die Verlaufshöhe vor der Position berechnen", () => {
    const chart = source("Metric").match(/^    AlpeSparkline \{\n[\s\S]*?^    }/m);
    assert.ok(chart);
    const height = chart[0].match(/^        height: (.+)$/m);
    assert.ok(height);
    const root = { wide: true, height: 200, pad: 12 };
    const reading = { y: 140, topInset: 18 };
    const scope = vm.createContext({ root, reading, topEdge: 70, parent: { height: 176 },
        Theme: { spacingXS: 4 }, DashMetrics: { tileTrendRatio: 0.45 } });
    const measure = () => vm.runInContext(height[1], scope);
    assert.equal(measure(), 90);
    root.wide = false;
    assert.equal(measure(), 48);
    reading.y = 84;
    assert.equal(measure(), 0);
    root.wide = true;
    scope.topEdge = 160;
    assert.equal(measure(), 28);
});

test("Ein fehlender Akkustand erscheint als Strich", () => {
    const BatteryService = { hasBatteryReading: false, displayBatteryLevel: 0 };
    const level = () => values("Battery", { BatteryService }, "levelText")[0];
    assert.equal(level(), "–");
    Object.assign(BatteryService, { hasBatteryReading: true, displayBatteryLevel: 99.9 });
    assert.equal(level(), "100%");
});

test("In einer Achtelspalte mit fetter Schrift bleiben auch Temperatur und Prozentzeichen ganz", () => {
    const { meterLayout } = methods("SystemMonitor", {
        Theme: { spacingXXS: 2, spacingXS: 4, spacingS: 8, spacingM: 12, fontSizeMedium: 28, fontSizeSmall: 24 },
        DashMetrics: { meterBarThickness: 12 },
        nameMetrics: { height: 36 }, valueMetrics: { height: 36 },
        columnMetrics: { height: 31, advanceWidth: 69.75 }, nameWidth: 88, valueWidth: 82,
        minimumSize: 10, minimumMetrics: { advanceWidth: text => text.startsWith("RAM") ? 53.25 : 55.16 }
    }, "meterLayout");
    for (const w of [51.25, 53, 61, 73.33]) {
        const m = meterLayout(w, 96, 4);
        const available = w - m.pad * 2;
        if (m.rows) {
            assert.ok(!m.bars && m.inlineSize >= 10 && m.tracking >= -0.5 && m.tracking <= 0);
            assert.ok(53.25 + 8 * m.tracking <= available);
            assert.ok(55.16 + 10 * m.tracking <= available);
        } else {
            assert.ok((available - (m.columns - 1) * m.gap) / m.columns >= 31.27);
        }
    }
});

test("Die Empfangsrichtung bleibt auch ohne Versandwert sichtbar und dessen Breite bleibt reserviert", () => {
    const form = source("Metric");
    const visible = form.match(/id: direction\s+visible: (.+)/)[1];
    for (const hasBadge of [true, false]) {
        for (const ring of [true, false]) {
            const root = { hasBadge, valueLabel: "Herunterladen" };
            const gauge = { visible: ring };
            assert.equal(vm.runInNewContext(visible, { root, gauge }), !ring);
            root.valueLabel = "";
            assert.equal(vm.runInNewContext(visible, { root, gauge }), false);
        }
    }
    const width = badge => values("Metric", {
        valueLabel: "Herunterladen", rateMetrics: { advanceWidth: 76.9 }, badgeMetrics: { advanceWidth: badge }
    }, "badgeWidth")[0];
    assert.equal(width(32), 77);
    assert.equal(width(63), 77);
    assert.equal(width(76.9), 77);
});

test("Bei besonders breiten Schriften passen Bezeichnung und Wert als Paar untereinander", () => {
    const { meterLayout } = methods("SystemMonitor", {
        Theme: { spacingXXS: 2, spacingXS: 4, spacingS: 8, spacingM: 12, fontSizeMedium: 21, fontSizeSmall: 18 },
        DashMetrics: { meterBarThickness: 12 },
        nameMetrics: { height: 28 }, valueMetrics: { height: 28 },
        columnMetrics: { height: 24, advanceWidth: 69 }, nameWidth: 69, valueWidth: 80,
        minimumSize: 10, minimumMetrics: { advanceWidth: text => text.startsWith("RAM") ? 65.19 : 66.42 }
    }, "meterLayout");
    for (const w of [51.25, 53, 61, 73.33]) {
        const m = meterLayout(w, 96, 4);
        assert.ok(m.rows && !m.bars && m.inlineSize >= 10);
        const cell = (96 - 2 * m.pad - 3 * m.gap) / 4;
        if (w < 62) {
            assert.ok(m.paired);
            assert.ok(2 * m.inlineSize <= cell);
        } else {
            assert.ok(!m.paired);
            assert.ok(w - 2 * m.pad >= 67.42);
        }
    }
});

test("Die Netzwerkkarte reserviert für den Verlauf Platz nach den vier notwendigen Textzeilen", () => {
    const { numberRoom } = methods("Metric", {}, "numberRoom");
    // 96 × 200, je ein Pfeil über der Rate, 13 px Mindesthöhe pro Zeile.
    assert.equal(numberRoom(106, 13, 44), 62);
    assert.equal(numberRoom(71, 13, 44), 52);
    assert.equal(numberRoom(36, 13, 44), 36);
    assert.equal(numberRoom(-1, 13, 44), 0);
    const measure = (advance, ink) => values("Metric", {
        valueLabel: "Download", minimumMetrics: { advanceWidth: advance, width: ink },
        labelMetrics: { advanceWidth: 45.14 }, Theme: { fontSizeSmall: 9 }, heading: { font: { pixelSize: 11 } }
    }, "labelMinimum", "labelSpace");
    assert.deepEqual(measure(42.5, 44.04), [47, 47]);
    assert.deepEqual(measure(74.3, 72), [77, 77]);
});

test("Der Rand des Gradzeichens zählt schon beim Wechsel zur zweizeiligen Karte", () => {
    const { meterLayout } = methods("SystemMonitor", {
        Theme: { spacingXXS: 2, spacingXS: 4, spacingS: 8, spacingM: 12, fontSizeMedium: 21, fontSizeSmall: 18 },
        DashMetrics: { meterBarThickness: 12 },
        nameMetrics: { height: 28 }, valueMetrics: { height: 28 },
        columnMetrics: { height: 24, advanceWidth: 69 }, nameWidth: 69, valueWidth: 80,
        minimumSize: 10,
        minimumMetrics: { advanceWidth: text => text.startsWith("RAM") ? 65.19 : text.includes("55") ? 66.42 : 65.55 }
    }, "meterLayout");
    for (const w of [61.25, 61.375, 61.5, 62]) {
        const m = meterLayout(w, 96, 4);
        assert.ok(m.paired, "Auch breitere Ziffern und der rechte Rand müssen hineinpassen");
    }
    assert.ok(!meterLayout(74, 96, 4).paired);
});

test("Quer behält die Rate ihre Schrift bis zur Mindestbreite des Verlaufs", () => {
    const g = methods("Metric", {
        wide: true, valueLabel: "Download", rateMinimum: 61, Theme: { spacingM: 12 }, trendVisible: true
    }, "readingWidth");
    assert.equal(g.readingWidth(200, 153), 153);
    assert.equal(g.readingWidth(200, 231), 164);
    assert.equal(g.readingWidth(97, 104), 61);
    assert.equal(g.readingWidth(96, 104), 96);
    g.trendVisible = false;
    assert.equal(g.readingWidth(200, 211), 200);
    g.trendVisible = true;
    g.valueLabel = "";
    assert.equal(g.readingWidth(200, 211), 200);
    g.wide = false;
    assert.equal(g.readingWidth(200, 104), 200);
});

test("Bei mehr Platz passt eine einzeilige Messung durchgehend samt rechtem Rand", () => {
    const { meterLayout } = methods("SystemMonitor", {
        Theme: { spacingXXS: 2, spacingXS: 4, spacingS: 8, spacingM: 12, fontSizeMedium: 21, fontSizeSmall: 18 },
        DashMetrics: { meterBarThickness: 12 },
        nameMetrics: { height: 28 }, valueMetrics: { height: 28 },
        columnMetrics: { height: 24, advanceWidth: 69 }, nameWidth: 69, valueWidth: 80,
        minimumSize: 10,
        minimumMetrics: { advanceWidth: text => text.startsWith("RAM") ? 61.1875 : 68.453125 }
    }, "meterLayout");
    let previous = null;
    for (let eighths = 480; eighths <= 616; ++eighths) {
        const w = eighths / 8;
        const m = meterLayout(w, 96, 4);
        if (m.paired) {
            assert.equal(previous, null, "bei mehr Platz kein Rücksprung auf zwei Zeilen");
            continue;
        }
        assert.ok(m.tracking >= -0.5 && m.tracking <= 0);
        assert.ok(previous === null || m.tracking >= previous);
        previous = m.tracking;
        const width = w - 2 * m.pad;
        assert.ok(61.1875 + 8 * m.tracking + 1 <= width);
        assert.ok(68.453125 + 10 * m.tracking + 1 <= width);
    }
    assert.equal(previous, 0);
});
