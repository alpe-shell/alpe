import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";
import test from "node:test";

const read = path => readFileSync(new URL(path, import.meta.url), "utf8");
const source = read("../Common/I18n.qml");

function service() {
    const context = vm.createContext({ Object, _termIndexes: {}, translations: {}, commonTranslations: {}, pluginTranslations: {}, translationsLoaded: true, commonTranslationsLoaded: true });
    for (const match of source.matchAll(/^    function (_compact|_entry|_termIndex|_lookup|tr|trFor|trContext)\([^\n]*\) \{\n[\s\S]*?^    \}/gm))
        vm.runInContext(match[0], context);
    return context;
}

// Die Suche im unveränderten Katalog: Kontext, gleichnamiger Kontext, erster nicht leerer Treffer.
function plainLookup(table) {
    const first = new Map();
    for (const bucket of Object.values(table)) {
        for (const [term, text] of Object.entries(bucket)) {
            if (text && !first.has(term))
                first.set(term, text);
        }
    }
    return (term, context) => (context && table[context]?.[term]) || table[term]?.[term] || first.get(term) || "";
}

for (const path of ["../translations/poexports/de.json", "../Alpe/translations/poexports/de.json"]) {
    test(`compact catalog gives every text of ${path}`, () => {
        const s = service();
        const plain = JSON.parse(read(path));
        const expected = plainLookup(plain);
        const compact = s._compact(JSON.parse(read(path)));
        const contexts = Object.keys(plain);
        let checked = 0;
        for (const context of contexts) {
            for (const term of Object.keys(plain[context])) {
                for (const asked of [context, term, undefined, "gibt es nicht", contexts[0]]) {
                    assert.equal(s._lookup("app", compact, term, asked), expected(term, asked), `${asked} / ${term}`);
                    checked++;
                }
            }
        }
        assert.ok(checked > 0);
        assert.equal(s._lookup("app", compact, "gibt es nicht", contexts[0]), "");
    });
}

test("contexts with only their own term are stored as text, all others stay", () => {
    const s = service();
    const table = s._compact({ Open: { Open: "Offen" }, state: { Open: "Geöffnet" }, Close: { Close: "Schliessen", Open: "Auf" }, Empty: { Empty: "" }, none: null });
    assert.equal(table.Open, "Offen");
    assert.equal(table.Empty, "");
    assert.equal(table.state.Open, "Geöffnet");
    assert.equal(table.Close.Open, "Auf");
    s.translations = table;
    assert.equal(s.tr("Open"), "Offen");
    assert.equal(s.tr("Open", "state"), "Geöffnet");
    assert.equal(s.tr("Open", "Close"), "Auf");
    assert.equal(s.tr("Empty"), "Empty");
    assert.equal(s.tr("length", "Open"), "length");
    assert.equal(s.trContext("Open", "Open"), "Offen");
    assert.equal(s.trContext("Open", "length"), "length");
    assert.equal(s.trContext("state", "Close"), "Close");
    const delivered = Object.values(s._compact(JSON.parse(read("../translations/poexports/de.json"))));
    assert.ok(delivered.filter(entry => typeof entry === "string").length > delivered.length * 0.9);
});

test("plugin tables and the test frame may still set plain catalogs", () => {
    const s = service();
    s.pluginTranslations = { probe: { state: { Open: "Offen (Plugin)" } } };
    s.translations = { Close: { Close: "Schliessen" } };
    assert.equal(s.trFor("probe", "Open"), "Offen (Plugin)");
    assert.equal(s.trFor("probe", "Close"), "Schliessen");
});
