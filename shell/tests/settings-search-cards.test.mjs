import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";
import test from "node:test";

const source = readFileSync(new URL("../Services/SettingsSearchService.qml", import.meta.url), "utf8");

function service() {
    const context = vm.createContext({ Object, registeredCards: {}, targetSection: "" });
    context.root = context;
    for (const match of source.matchAll(/^    function (registerCard|unregisterCard)\([^\n]*\) \{\n[\s\S]*?^    \}/gm))
        vm.runInContext(match[0], context);
    return context;
}

test("unregister with the registered card removes it", () => {
    const s = service();
    const card = { name: "a" };
    s.registerCard("key", card, null, null);
    s.unregisterCard("key", card);
    assert.equal(s.registeredCards.key, undefined);
});

test("unregister from a stale card keeps the newer card", () => {
    const s = service();
    s.registerCard("key", { name: "new" }, null, null);
    s.unregisterCard("key", { name: "old" });
    assert.equal(s.registeredCards.key.item.name, "new");
});

// Qt has already nulled `target` when a card is torn down.
test("unregister without item keeps a live card of the same key", () => {
    const s = service();
    s.registerCard("key", { name: "new" }, null, null);
    s.unregisterCard("key", null);
    assert.equal(s.registeredCards.key.item.name, "new");
});

test("unregister without item removes an entry whose card is gone", () => {
    const s = service();
    s.registerCard("key", null, null, null);
    s.unregisterCard("key", null);
    assert.equal(s.registeredCards.key, undefined);
});

function searchIndex(vertical) {
    const entries = JSON.parse(readFileSync(new URL("../translations/settings_search_index.json", import.meta.url), "utf8"));
    const dict = { Height: "Höhe", Width: "Breite", Size: "Grösse", Bar: "Leiste" };
    const data = vm.createContext({
        settingsIndex: entries.filter(i => ["barLengthMode", "barHeightPreset", "barSize"].includes(i.section)), searchBarVertical: vertical, searchBarHasSize: true, searchBarLength: "full",
        I18n: {tr: s => dict[s] ?? s},
        SettingsTabs: {pageForTabIndex: id => String(id), isSearchable: () => true, page: () => ({text: "Bereich"})},
        UsersService: {}, conditionMap: {}, _runtimeSearchEntries: () => [],
        _cacheDirty: true, _translatedCache: [],
    });
    for (const match of source.matchAll(/^    function \w+\([^\n]*\) \{\n[\s\S]*?^    \}/gm)) {
        if (!match[0].includes("function _runtimeSearchEntries("))
            vm.runInContext(match[0], data);
    }
    for (const match of source.matchAll(/^    readonly property var (labelScores|squashScores|wordBreak): ([^\n]+(?:\n\s+"[^\n]+)*\n? *\}\)|\/[^\n]+)$/gm))
        vm.runInContext("var " + match[1] + " = " + match[2], data);
    return data;
}

test("bar measurement titles follow the edited edge and preserve the delivered index", () => {
    const data = searchIndex(false);
    const original = JSON.stringify(data.settingsIndex);
    const titles = () => data._translatedCache.filter(i => ["barHeightPreset", "barLengthMode"].includes(i.section));
    data._rebuildTranslationCache();
    assert.equal(titles().find(i => i.section === "barLengthMode").label, "Breite");
    assert.equal(titles().find(i => i.section === "barHeightPreset").label, "Höhe");
    data.searchBarVertical = true;
    data._rebuildTranslationCache();
    assert.deepEqual(Array.from(titles(), i => [i.section, i.label]), [["barLengthMode", "Höhe"]]);
    data.searchBarVertical = false;
    data._rebuildTranslationCache();
    assert.equal(titles().length, 2);
    assert.equal(JSON.stringify(data.settingsIndex), original);
});

test("bar searches in German lead to the matching control without changing plugin entries", () => {
    const data = searchIndex(false);
    const index = data.settingsIndex;
    const plugin = {section: "barHeightPreset", tabIndex: 6, runtimeType: "plugin", label: "Plugin"};
    data._runtimeSearchEntries = () => [plugin];
    const rows = q => Array.from(data._searchEntries(q, 15), i => i.section);
    for (const query of ["Leistenhöhe", "Leistenhoehe", "42 px", "52 px", "Hoch"])
        assert.equal(rows(query)[0], "barHeightPreset", query);
    assert.equal(rows("Leistenbreite")[0], "barLengthMode");
    assert.equal(rows("Leistengrösse")[0], "barSize");
    assert.equal(rows("Leistengroesse")[0], "barSize");
    assert.equal(rows("Leistengröße")[0], "barSize");
    assert.ok(rows("bar height").includes("barHeightPreset"));
    data.searchBarVertical = true;
    data._cacheDirty = true;
    assert.equal(rows("Leistenhöhe")[0], "barLengthMode");
    assert.ok(!rows("42 px").includes("barHeightPreset"));
    assert.equal(data._translatedCache.filter(i => i.section === "barHeightPreset")[0].label, "Plugin");
    assert.equal(data.settingsIndex, index);
});

test("a hidden group and inapplicable length controls are not offered", () => {
    const data = searchIndex(false);
    const control = section => ({ section, tabIndex: 6 });
    data.searchBarHasSize = false;
    data.searchBarLength = "";
    for (const section of ["barHeightPreset", "barSize", "barLengthMode", "barLengthPercent", "barLengthPadding"])
        assert.equal(data.checkCondition(control(section)), false, section);
    assert.equal(data.checkCondition({ ...control("barSize"), runtimeType: "plugin" }), true);
    assert.equal(data._searchEntries("Leistenhöhe", 15).length, 0);
    data.searchBarHasSize = true;
    assert.equal(data._searchEntries("Leistenhöhe", 15).length, 1);
    assert.equal(data._searchEntries("Leistenbreite", 15).length, 0);
    data.searchBarLength = "full";
    assert.equal(data.checkCondition(control("barLengthPadding")), true);
    assert.equal(data.checkCondition(control("barLengthPercent")), false);
    data.searchBarLength = "percent";
    assert.equal(data.checkCondition(control("barLengthPadding")), false);
    assert.equal(data.checkCondition(control("barLengthPercent")), true);
    data.searchBarVertical = true;
    data._cacheDirty = true;
    assert.ok(!data._searchEntries("bar width", 15).some(e => e.section === "barLengthMode"));
    assert.equal(data._searchEntries("bar height", 15)[0].section, "barLengthMode");
});

test("keywords are squashed once per word and give the same search fields", () => {
    const data = searchIndex(false);
    const delivered = JSON.parse(readFileSync(new URL("../translations/settings_search_index.json", import.meta.url), "utf8"));
    vm.runInContext("String.prototype.arg = function (value) { return this.replace(/%\\d+/, value); }", data);
    const before = JSON.stringify(delivered);
    data.settingsIndex = data._shareKeywords(delivered);
    assert.equal(JSON.stringify(data.settingsIndex), before);
    const squash = data._squash;
    let calls = 0;
    data._squash = value => {
        calls++;
        return squash(value);
    };
    data._squashKeywords(["Night Light", "Night Light", "", "42 px", "–"], {});
    assert.equal(calls, 3);
    data._squash = squash;
    data._rebuildTranslationCache();
    assert.ok(data._translatedCache.length > 800);
    for (const entry of data._translatedCache)
        assert.deepEqual(Array.from(entry.keywordsSquash), Array.from(data._squashVariants(entry.keywords)), entry.section);
    const clean = ["wallpaper", "theme"];
    assert.equal(data._squashKeywords(clean, {}), clean);
    assert.deepEqual(Array.from(data._squashKeywords(["constructor", "wi-fi", "wifi"], Object.create(null))), ["constructor", "wifi"]);
});

test("a bar result keeps its control when the previous row disappears", () => {
    const sidebar = readFileSync(new URL("../Modals/Settings/SettingsSidebar.qml", import.meta.url), "utf8");
    const code = sidebar.match(/^    function resultIndexAfterChange\([^\n]*\) \{\n[\s\S]*?^    \}/m);
    assert.ok(code);
    const keep = vm.runInNewContext("(" + code[0] + ")");
    const size = { section: "barSize", tabIndex: 6 };
    const preset = { section: "barHeightPreset", tabIndex: 6 };
    const length = { section: "barLengthMode", tabIndex: 6 };
    const other = { ...size, tabIndex: 5 };
    const plugin = { ...size, runtimeType: "plugin" };
    assert.equal(keep([preset, size], [size, length], 1), 0);
    assert.equal(keep([preset, size], [length, other, plugin, size], 1), 3);
    assert.equal(keep([preset, size], [length, other, plugin], 1), 0);
    assert.equal(keep([preset, size], [], 1), 0);
    assert.equal(keep([size, other], [other, size], 1), 1);
});
