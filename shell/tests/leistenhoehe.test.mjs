import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";
import { loadScript } from "./qml-script.mjs";

// Höhe der Leiste: Vorgabe ohne eingespieltes Design, Wechsel der Dichte, gespeicherte Werte.
const presets = loadScript(new URL("../Common/settings/DensityPresets.js", import.meta.url));
const Spec = loadScript(new URL("../Common/settings/SettingsSpec.js", import.meta.url));
const store = loadScript(new URL("../Common/settings/SettingsStore.js", import.meta.url));
const plain = value => JSON.parse(JSON.stringify(value));
const levels = ["spacious", "comfortable", "compact", "dense"];

// Theme.barThickness und barWidgetThickness unverändert aus Theme.qml, mit barHeight 48.
const themeSource = readFileSync(new URL("../Common/Theme.qml", import.meta.url), "utf8");
const theme = vm.createContext({ barHeight: Number(themeSource.match(/property real barHeight: (\d+)/)[1]) });
for (const name of ["snapEven", "barWidgetThickness", "barThickness"]) {
    const found = themeSource.match(new RegExp(`^    function ${name}\\(([^)]*)\\) \\{\\n[\\s\\S]*?^    \\}`, "m"));
    assert.ok(found, name);
    vm.runInContext(found[0], theme);
}

test("ohne Design ergibt die Vorgabe (Dichte «comfortable») eine Leiste von 42 px", () => {
    assert.equal(Spec.SPEC.density.def, "comfortable");
    const root = { settingsConfigVersion: 999 };
    store.parse(root, { configVersion: 999 });
    const padding = root.barConfigs[0].innerPadding;
    assert.equal(padding, 6);
    assert.equal(theme.barThickness(padding, 1), 42);
    assert.equal(theme.barThickness(presets.value("bar", "innerPadding", "comfortable"), 1), 42);
    // Die beiden Höhen der Einstellung «Höhe» (Innenabstand 6 und 14).
    assert.deepEqual([theme.barThickness(6, 1), theme.barThickness(14, 1)], [42, 52]);
});

test("eine gewählte Höhe bleibt bei jedem Wechsel der Dichte stehen, eine ungewählte folgt der Dichte", () => {
    for (const from of levels) {
        for (const to of levels.filter(level => level !== from)) {
            const start = [
                Object.assign({ id: "kompakt", innerPadding: 6, heightPreset: "compact" }),
                Object.assign({ id: "hoch", innerPadding: 14, heightPreset: "tall" }),
                Object.assign({ id: "frei" }, plain(presets.values("bar", from)))
            ];
            const moved = plain(presets.transitionAll(start, "bar", from, to) ?? start);
            assert.equal(moved[0].innerPadding, 6, `${from} -> ${to}`);
            assert.equal(moved[1].innerPadding, 14, `${from} -> ${to}`);
            assert.equal(moved[2].innerPadding, presets.value("bar", "innerPadding", to), `${from} -> ${to}`);
            // Übrige Grössen der gewählten Leiste folgen weiter der Dichte, wenn sie unberührt sind.
            assert.equal(moved[0].heightPreset, "compact");
        }
    }
});

test("gespeicherte kompakte Leiste aus v44 bleibt über Komfortabel hinweg bei 42 px", () => {
    const source = readFileSync(new URL("../Common/SettingsData.qml", import.meta.url), "utf8");
    const version = Number(source.match(/settingsConfigVersion: (\d+)/)[1]);
    assert.equal(version, 44, "Die Höhenwahl erzwingt keine Neufassung der Profildatei");
    for (const density of [undefined, ...levels]) {
        const bars = [{innerPadding: 6}, {innerPadding: 14}, {innerPadding: 2}, {innerPadding: 6, heightPreset: "compact"}, {}];
        const file = {configVersion: 44, density, barConfigs: bars};
        const before = plain(file);
        const root = {settingsConfigVersion: version};
        store.parse(root, plain(file));
        const saved = store.toJson(root, new Set(["barConfigs", "density"]));
        assert.equal(saved.configVersion, version);
        assert.equal(store.migrateToVersion(saved, version), null);
        assert.equal(saved.barConfigs[0].heightPreset, density === "spacious" ? null : "compact");
        assert.deepEqual(plain(saved.barConfigs.slice(1)), bars.slice(1));
        const loaded = {settingsConfigVersion: version};
        store.parse(loaded, plain(saved));
        const first = presets.transitionAll(loaded.barConfigs, "bar", density ?? "comfortable", "comfortable") ?? loaded.barConfigs;
        const next = presets.transitionAll(first, "bar", "comfortable", "dense");
        assert.equal(next[0].innerPadding, density === "spacious" ? -4 : 6);
        assert.equal(next[1].innerPadding, 14);
        assert.equal(next[3].innerPadding, 6);
        assert.deepEqual(plain(file), before);
    }
    assert.equal(store.migrateToVersion({barConfigs: [{innerPadding: 6}]}, version), null);
});

test("Grössenreset und freier Regler lösen die Höhenwahl, andere Änderungen behalten sie", () => {
    const ctx = vm.createContext({
        barConfigs: [{id: "a", innerPadding: 14, heightPreset: "tall"}],
        selectedBarId: "a",
        islandDefaults: {},
        barConfigDefault: key => presets.value("bar", key, "comfortable"),
        _commitIslandOwner(configs) { ctx.barConfigs = configs; ctx.selectedBarConfig = configs[0]; }
    });
    ctx.SettingsData = ctx;
    for (const [path, names] of [
        ["../Common/SettingsData.qml", ["updateBarConfig"]],
        ["../Modules/Settings/Widgets/BarSelectionState.qml", ["defaultFor", "isDefault", "resetToDefault"]]
    ]) {
        const src = readFileSync(new URL(path, import.meta.url), "utf8");
        for (const name of names) {
            const fn = src.match(new RegExp("^    function " + name + "\\([^)]*\\) \\{\\n[\\s\\S]*?^    \\}", "m"));
            assert.ok(fn, name);
            vm.runInContext(fn[0], ctx);
        }
    }
    ctx.updateBarConfig("a", {widgetPadding: 5});
    assert.equal(ctx.selectedBarConfig.heightPreset, "tall");
    ctx.resetToDefault(["innerPadding"]);
    assert.equal(ctx.selectedBarConfig.innerPadding, 6);
    assert.equal(ctx.selectedBarConfig.heightPreset, null);
    assert.equal(ctx.isDefault(["innerPadding"]), true);
    assert.equal(presets.transition(ctx.selectedBarConfig, "bar", "comfortable", "dense").innerPadding, -4);
    ctx.updateBarConfig("a", {innerPadding: 6, heightPreset: "compact"});
    assert.equal(ctx.isDefault(["innerPadding"]), false);
    ctx.updateBarConfig("a", {innerPadding: 9});
    assert.equal(ctx.selectedBarConfig.heightPreset, null);
    assert.equal(ctx.selectedBarConfig.innerPadding, 9);
});

test("Zurückgesetzte und neu angelegte Leisten folgen der Dichte auch nach erneutem Laden", () => {
    for (const bar of [Spec.SPEC.barConfigs.def[0], {innerPadding: 6, heightPreset: null},
            {innerPadding: 6, heightPreset: "tall"}, {innerPadding: 2, heightPreset: "compact"}]) {
        const file = {configVersion: 44, density: "comfortable", barConfigs: [plain(bar)]};
        const before = plain(file);
        const root = {settingsConfigVersion: 44};
        store.parse(root, file);
        assert.deepEqual(file, before);
        assert.equal(root.barConfigs[0].heightPreset, null);
        const saved = plain(store.toJson(root, new Set(["barConfigs", "density"])));
        const again = {settingsConfigVersion: 44};
        store.parse(again, saved);
        assert.equal(again.barConfigs[0].heightPreset, null);
        if (bar.innerPadding === 6)
            assert.equal(presets.transition(again.barConfigs[0], "bar", "comfortable", "dense").innerPadding, -4);
    }
});

test("gespeicherte Werte bleiben beim Laden und Speichern unverändert", () => {
    for (const density of levels) {
        for (const padding of [2, 6, 11, 14]) {
            const file = { configVersion: 999, density, barConfigs: [Object.assign(plain(Spec.SPEC.barConfigs.def[0]), { innerPadding: padding })] };
            const root = { settingsConfigVersion: 999 };
            store.parse(root, plain(file));
            assert.equal(root.barConfigs[0].innerPadding, padding, `${density} ${padding}`);
            const reloaded = { settingsConfigVersion: 999 };
            store.parse(reloaded, store.toJson(root, new Set(Object.keys(file))));
            assert.equal(reloaded.barConfigs[0].innerPadding, padding, `${density} ${padding} nach Speichern`);
        }
    }
});

// Echte Zusammenführung und Aufteilung der Dateien. Alle Profile bleiben im Speicher.
function profile(input, managed = {}) {
    const source = readFileSync(new URL("../Common/SettingsData.qml", import.meta.url), "utf8");
    const files = input.map(data => ({ settings: plain(data), getSettings() { return plain(this.settings); } }));
    const ctx = vm.createContext({
        Store: store, settingsConfigVersion: 44, DensityPresets: presets,
        _settingsFiles: new Map(files.entries()), _settingsFilesPaths: [...files.keys()],
        defaultSettingsFile: { filePath: 0 }, AdminPolicy: { lockSettings: plain(managed) }
    });
    ctx.root = ctx;
    for (const name of ["_getSettingsObjectFromFiles", "_getCurrentSettings", "_splitSettingsByFile", "isManaged", "applyDensityPresets"]) {
        const match = source.match(new RegExp("^    function " + name + "\\([^)]*\\) \\{\\n[\\s\\S]*?^    \\}", "m"));
        assert.ok(match, name);
        vm.runInContext(match[0], ctx);
    }
    store.parse(ctx, Object.assign(ctx._getSettingsObjectFromFiles(), managed));
    assert.deepEqual(files.map(f => f.settings), input);
    return {
        get bars() { return plain(ctx.barConfigs); },
        seconds() { ctx.showSeconds = true; return this; },
        update(fn) { ctx.barConfigs = fn(plain(ctx.barConfigs)); return this; },
        change(to) {
            const from = ctx.density;
            ctx.density = to;
            ctx.applyDensityPresets(ctx, "density", from);
            return this;
        },
        save() {
            const result = ctx._splitSettingsByFile(ctx._getCurrentSettings());
            assert.deepEqual(files.map(f => f.settings), input);
            return files.map((_, index) => plain(result[index]));
        }
    };
}

const older = [
    { id: "a", innerPadding: 6, widgetPadding: 8, extra: { behalten: 1 } },
    { id: "b", innerPadding: 14, heightPreset: "tall" },
    { id: "c", innerPadding: 6, heightPreset: null },
    { id: "d", innerPadding: 6, heightPreset: "compact" }
];
const overlay = { barConfigs: [{ id: "oben", innerPadding: 14, heightPreset: "tall", widgetPadding: 12 }] };

for (const policy of [false, true]) {
    const how = policy ? "Verwaltung" : "Zusatzdatei";
    for (const start of ["comfortable", "spacious"]) {
        test(how + " verdeckt alte Höhen beim mehrfachen Dichtewechsel ab " + start, () => {
            const first = { configVersion: 44, density: start, barConfigs: plain(older), currentThemeName: "purple" };
            const admin = policy ? overlay : {};
            let input = policy ? [first] : [first, overlay];
            const target = start === "comfortable" ? "spacious" : "comfortable";
            for (const next of [target, "dense", "compact", start, target]) {
                const view = profile(input, admin);
                assert.deepEqual(view.bars, overlay.barConfigs);
                input = view.change(next).save();
                assert.deepEqual(input[0].barConfigs, older);
                assert.equal(input[0].density, next);
                assert.equal(input[0].currentThemeName, first.currentThemeName);
                if (!policy)
                    assert.deepEqual(input[1], overlay);
            }
            const open = profile([input[0]]);
            const heights = ctx => ctx.bars.map(b => theme.barThickness(b.innerPadding, 1));
            assert.deepEqual(heights(open), [42, 52, 42, 42]);
            const compact = open.change("dense");
            assert.deepEqual(heights(compact), [start === "spacious" ? 32 : 42, 52, 32, 42]);
            const back = profile(compact.save()).change("comfortable");
            assert.deepEqual(heights(back), [42, 52, 42, 42]);
            assert.equal(back.bars[0].extra.behalten, 1);
        });
    }
}

test("Getrennte Dichte und Höhe behalten ihren Bezug ohne Zusatz beim normalen Speichern", () => {
    for (const start of ["spacious", "comfortable"]) {
        const input = [{ configVersion: 44, density: start }, { barConfigs: plain(older) }, overlay];
        const unmodified = profile(input).save();
        assert.deepEqual(unmodified[1], input[1]);
        const covered = profile(input).change(start === "spacious" ? "comfortable" : "spacious").save();
        assert.deepEqual(covered[1].barConfigs, older);
        const visible = profile(covered.slice(0, 2));
        const result = visible.change("dense").save();
        assert.equal(result[1].barConfigs[0].innerPadding, start === "spacious" ? -4 : 6);
        assert.equal(Object.hasOwn(result[1], "barHeightSourceDensity"), false);
        assert.equal(result[1].barConfigs[0].extra.behalten, 1);
    }
});

test("Eine vorgegebene Dichte und eine fremde Leiste übernehmen keine Markierung aus anderen Dateien", () => {
    const profileA = { configVersion: 44, density: "comfortable", barConfigs: plain(older) };
    const withPolicy = profile([profileA], { ...overlay, density: "spacious" }).save();
    assert.equal(withPolicy[0].density, "comfortable");
    assert.equal(Object.hasOwn(withPolicy[0], "barHeightSourceDensity"), false);
    const covered = profile([profileA], overlay).change("spacious").save();
    const extra = { barConfigs: [{ id: "andere", innerPadding: 6 }] };
    assert.equal(profile([...covered, extra]).change("dense").bars[0].innerPadding, -4);
    assert.equal(profile(covered).change("dense").bars[0].innerPadding, 6);
});

for (const from of ["comfortable", "spacious"]) {
    const to = from === "comfortable" ? "spacious" : "comfortable";
    const original = { configVersion: 44, density: from, barConfigs: plain(older) };
    test("Eine zweite Datei mit eigener Dichte verändert die darunterliegende Wahl ab " + from + " nicht", () => {
        const covered = profile([original, { ...overlay, density: to }]).change("compact").save();
        assert.equal(covered[0].density, from);
        assert.equal(covered[0].barHeightSourceDensity, undefined);
        assert.deepEqual(covered[0].barConfigs, original.barConfigs);
        assert.equal(profile(covered.slice(0, 1)).change("dense").bars[0].innerPadding, from === "spacious" ? -4 : 6);
    });

    test("Die Herkunft gehört nur zu den betroffenen Leisten ab " + from, () => {
        const covered = profile([original, overlay]).change(to).save();
        const bars = covered[0].barConfigs;
        const fresh = { id: "neu", innerPadding: 6 };
        const changed = { ...covered[0], barConfigs: [fresh, bars[1], bars[0]] };
        const opened = profile([changed]).change("dense");
        assert.deepEqual(opened.bars.map(b => b.innerPadding), [to === "spacious" ? -4 : 6, 14, from === "spacious" ? -4 : 6]);
    });
}

test("Bei drei überlagerten Dateien wird die Dichte je Liste bestimmt", () => {
    const basis = { configVersion: 44, density: "comfortable", barConfigs: plain(older) };
    const second = { density: "spacious", barConfigs: [{ id: "mitte", innerPadding: 6 }] };
    const layers = profile([basis, second, overlay]).change("compact").save();
    assert.equal(profile(layers.slice(0, 2)).bars[0].innerPadding, -2);
    assert.equal(profile(layers.slice(0, 1)).change("dense").bars[0].innerPadding, 6);
    assert.deepEqual(layers[0].barConfigs, older);
    assert.deepEqual(layers[1].barConfigs, second.barConfigs);
});

test("Beim Aufdecken gilt die verwaltete Dichte auch für die zurückgesetzte Höhe", () => {
    const basis = { configVersion: 44, density: "spacious", barConfigs: plain(older) };
    const covered = profile([basis, overlay]).change("dense").save().slice(0, 1);
    assert.deepEqual(profile(covered).bars.map(b => b.innerPadding), [-4, 14, -4, 6]);
    const admin = profile(covered, { density: "spacious" });
    assert.deepEqual(admin.bars.map(b => b.innerPadding), [6, 14, 6, 6]);
    const persisted = admin.save();
    assert.equal(persisted[0].density, "dense");
    assert.deepEqual(profile(persisted).bars.map(b => b.innerPadding), [-4, 14, -4, 6]);
    assert.deepEqual(profile(persisted, { density: "spacious" }).bars.map(b => b.innerPadding), [6, 14, 6, 6]);
});

test("Ein freier Wert mit gelöschtem Kürzel folgt keiner fremden Dichte", () => {
    const basis = { configVersion: 44, density: "dense", barConfigs: [
        { id: "a", heightPreset: null, innerPadding: 6 },
        { id: "b", heightPreset: null, innerPadding: -4 },
        { id: "c", heightPreset: null, innerPadding: 9 },
        { id: "d", heightPreset: "tall", innerPadding: 14 }
    ] };
    const hidden = profile([basis, overlay]).change("compact").save();
    assert.deepEqual(hidden[0].barConfigs, basis.barConfigs);
    const open = profile(hidden.slice(0, 1));
    assert.deepEqual(open.bars.map(b => b.innerPadding), [6, -2, 9, 14]);
    assert.deepEqual(open.change("dense").bars.map(b => b.innerPadding), [6, -4, 9, 14]);
});

for (const start of ["spacious", "comfortable", "compact", "dense"]) {
    test("Nur die Uhrsekunden speichern unter verwalteter Dichte ab " + start, () => {
        const padding = presets.value("bar", "innerPadding", start);
        const automatic = { id: "auto", innerPadding: padding, heightPreset: null };
        const bars = [...plain(older), automatic];
        const basis = { configVersion: 44, density: start, barConfigs: bars };
        const original = profile([basis]).change("dense").bars;
        for (const density of levels) {
            const managed = { density };
            for (const data of [[basis], [basis, { ...overlay, density: start }], [basis, overlay]]) {
                const files = data.length === 1 ? data : profile(data).save().slice(0, 1);
                const temporary = profile(files, managed);
                const saved = temporary.seconds().save();
                assert.equal(saved[0].showSeconds, true);
                assert.equal(saved[0].density, start);
                assert.deepEqual(saved[0].barConfigs, bars, "Unbeteiligte Änderung ab " + start + " unter " + density);
                assert.deepEqual(profile(saved, managed).bars, temporary.bars);
                assert.deepEqual(profile(saved).change("dense").bars, original);
            }
        }
    });
}

test("Unter vorgegebener Dichte bleiben Änderungen je Kennung und Rückkehr erhalten", () => {
    for (const start of levels) {
        const own = presets.value("bar", "innerPadding", start);
        for (const managed of levels) {
            const padding = presets.value("bar", "innerPadding", managed);
            const initial = { configVersion: 44, density: start, barConfigs: [
                { id: "original", innerPadding: 6 }, { id: "reset", innerPadding: 14, heightPreset: "tall" },
                { id: "frei", innerPadding: 6, heightPreset: null }, { id: "wahl", innerPadding: own, heightPreset: null }
            ] };
            const changed = profile([initial], { density: managed }).update(bars => [
                { ...bars[2], innerPadding: 9, heightPreset: null },
                { ...bars[3], innerPadding: 6, heightPreset: "compact" },
                { ...bars[1], innerPadding: padding, heightPreset: null },
                { ...bars[0], name: "Hauptleiste" }
            ]).save();
            const next = profile(changed);
            assert.deepEqual(next.bars.map(bar => bar.innerPadding), [9, 6, own, 6], start + " nach " + managed);
            assert.deepEqual(profile(changed, { density: managed }).bars.slice(0, 3).map(b => b.innerPadding), [9, 6, padding]);
            assert.deepEqual(next.change("dense").bars.map(b => b.innerPadding), [9, 6, -4, start === "spacious" ? -4 : 6]);
            assert.deepEqual(changed[0].barConfigs[3], { id: "original", innerPadding: 6, name: "Hauptleiste" });
        }
    }
});

test("Eine aufgedeckte alte Wahl lässt sich auch unter Verwaltung zurücksetzen", () => {
    const start = { configVersion: 44, density: "comfortable", barConfigs: [{ id: "a", innerPadding: 6 }] };
    const own = profile([start, overlay]).change("dense").save().slice(0, 1);
    assert.equal(own[0].barHeightSourceDensity[0].fixed, true);
    const shown = profile(own, { density: "compact" });
    assert.equal(shown.bars[0].heightPreset, "compact");
    const reset = shown.update(([bar]) => [{ ...bar, innerPadding: -2, heightPreset: null }]).save();
    assert.deepEqual(profile(reset).bars, [{ id: "a", innerPadding: -4, heightPreset: null }]);
    assert.equal(profile(reset, { density: "compact" }).bars[0].innerPadding, -2);
});

for (const own of levels) {
    test("Erste gespeicherte Leiste erhält die eigene Dichte " + own, () => {
        for (const density of levels) {
            const basis = { configVersion: 44, density: own };
            const view = profile([basis], { density });
            const saved = view.update(([bar]) => [{ ...bar, surfaceColor: "sc" }]).save();
            assert.equal(profile(saved, { density }).bars[0].innerPadding, presets.value("bar", "innerPadding", density));
            const free = profile(saved);
            assert.equal(free.bars[0].surfaceColor, "sc");
            assert.equal(free.bars[0].innerPadding, presets.value("bar", "innerPadding", own));
            assert.equal(free.change("compact").bars[0].innerPadding, -2);
        }
    });

    test("Regler und Reset bleiben unter einer anderen Dichte unterscheidbar ab " + own, () => {
        for (const density of levels) {
            const padding = presets.value("bar", "innerPadding", own);
            const active = presets.value("bar", "innerPadding", density);
            const basis = { configVersion: 44, density: own, barConfigs: [{ id: "a", innerPadding: 14, heightPreset: "tall" }] };
            const change = (view, value) => view.update(([bar]) => [{ ...bar, innerPadding: value, heightPreset: null }]).save();
            const manual = change(profile([basis], { density }), padding);
            const read = profile(manual, { density });
            assert.equal(read.bars[0].innerPadding, padding);
            assert.equal(read.bars[0].heightPreset, null);
            const saved = read.seconds().save();
            assert.equal(profile(saved, { density }).bars[0].innerPadding, padding);
            assert.equal(profile(saved).bars[0].innerPadding, padding);
            const reset = change(profile(saved, { density }), active);
            assert.equal(profile(reset, { density }).bars[0].innerPadding, active);
            assert.equal(profile(reset).bars[0].innerPadding, padding);
            assert.equal(profile(reset).change("dense").bars[0].innerPadding, -4);
            assert.equal(reset[0].barHeightSourceDensity, undefined);
        }
    });
}

test("Bei erneut verwendeter Kennung zählen Abstand und Art der Auswahl", () => {
    for (const density of ["compact", "comfortable", "spacious"]) {
        const value = presets.value("bar", "innerPadding", density);
        const basis = { configVersion: 44, density: "dense",
            barConfigs: [{ id: "a", innerPadding: value, heightPreset: null }],
            barHeightSourceDensity: [{ id: "a", padding: 6, reset: false, fixed: false }] };
        const saved = profile([basis], { density }).seconds().save();
        assert.deepEqual(saved[0].barConfigs, basis.barConfigs);
        assert.equal(profile(saved).bars[0].innerPadding, value);
        assert.equal(saved[0].barHeightSourceDensity, undefined);
    }
});

for (const own of levels) {
    test("Erste Farbwahl lässt den Widget-Abstand von der eigenen Dichte abhängen, ab " + own, () => {
        const basis = own === "comfortable" ? { configVersion: 44 } : { configVersion: 44, density: own };
        const padding = (view, density) => view.bars[0].widgetPadding ?? presets.value("bar", "widgetPadding", density);
        for (const density of levels) {
            const view = profile([basis], { density });
            const managed = presets.value("bar", "widgetPadding", density);
            const saved = view.update(([bar]) => [{ ...bar, surfaceColor: "sc" }]).save();
            const bar = saved[0].barConfigs[0];
            assert.equal(bar.surfaceColor, "sc");
            assert.equal(Object.hasOwn(bar, "widgetPadding"), false);
            const reload = profile(saved, { density });
            assert.equal(padding(reload, density), managed);
            const again = reload.seconds().save();
            assert.equal(Object.hasOwn(again[0].barConfigs[0], "widgetPadding"), false);
            const free = profile(again);
            assert.equal(padding(free, own), presets.value("bar", "widgetPadding", own));
            for (const next of levels)
                assert.equal(padding(free.change(next), next), presets.value("bar", "widgetPadding", next));

            // Eine vorhandene Zahl bleibt auch dann erhalten, wenn sie einer
            // späteren Verwaltungsvorgabe entspricht. Null ist ein gültiger Wert.
            for (const value of [0, managed, 17]) {
                const before = { ...basis, barConfigs: [{ id: "a", widgetPadding: value, innerPadding: 10 }] };
                const changed = profile([before], { density }).update(([b]) => [{ ...b, surfaceColor: "sc" }]).save();
                assert.equal(changed[0].barConfigs[0].widgetPadding, value);
            }
            const selected = profile([basis], { density }).update(([b]) => [{ ...b, widgetPadding: 13 }]).save();
            assert.equal(selected[0].barConfigs[0].widgetPadding, 13);
        }
    });
}

test("Kopien behalten den ausdrücklich gespeicherten Widget-Abstand auch unter vorübergehender Verwaltung", () => {
    const copy = ([bar]) => [bar, { ...bar, id: "zweite", position: 1 }];
    for (const own of levels) {
        for (const density of levels) {
            const managed = presets.value("bar", "widgetPadding", density);
            const empty = { configVersion: 44, density: own };
            // Ohne gespeicherte Leiste stammt auch die Kopie aus den Vorgaben.
            const defaults = profile([empty], { density }).update(copy).save();
            assert.deepEqual(defaults[0].barConfigs.map(b => Object.hasOwn(b, "widgetPadding")), [false, false]);
            const bare = { id: "default", innerPadding: 14, surfaceColor: "sc" };
            const implicit = profile([{ ...empty, barConfigs: [bare] }], { density }).update(copy).save();
            assert.deepEqual(implicit[0].barConfigs, copy([bare]));
            for (const gap of [0, managed, 17]) {
                const main = { ...bare, widgetPadding: gap };
                const input = [{ ...empty, barConfigs: [main] }];
                const saved = profile(input, { density }).update(copy).save();
                assert.deepEqual(saved[0].barConfigs, copy([main]));
                const reloaded = profile(saved, { density }).seconds().save();
                const free = profile(reloaded);
                assert.deepEqual(free.bars, copy([main]));
                // Erst eine echte Dichteänderung darf die bestehende
                // Vorgabenlogik auslösen, für beide Leisten gleich.
                for (const step of levels) {
                    const [first, second] = free.change(step).bars;
                    assert.equal(first.widgetPadding, second.widgetPadding);
                    assert.equal(second.innerPadding, 14);
                }
            }
        }
    }
});
