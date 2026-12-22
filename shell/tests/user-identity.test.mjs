import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";

const qml = readFileSync(new URL("../Widgets/UserIdentity.qml", import.meta.url), "utf8");
const de = JSON.parse(readFileSync(new URL("../translations/poexports/de.json", import.meta.url), "utf8"));

String.prototype.arg = function (value) {
    return this.replace("%1", value);
};

function uptimeText(shortUptime) {
    const body = qml.match(/readonly property string uptimeText: (\{[\s\S]*?\n    \})/)[1];
    const I18n = { tr: (term, context) => de[context]?.[term] ?? de[term]?.[term] ?? term };
    return vm.runInThisContext(`((I18n, DgopService) => ${body})`)(I18n, { shortUptime });
}

test("Laufzeit steht mit Einheiten hinter «Seit»", () => {
    assert.equal(uptimeText("up 2h 49m"), "Seit 2 h 49 min");
    assert.equal(uptimeText("up 1d 4h 25m"), "Seit 1 d 4 h 25 min");
    assert.equal(uptimeText("up 1m"), "Seit 1 min");
});

test("In der ersten Minute steht kein angefangener Satz", () => {
    assert.equal(uptimeText("up"), "Eben gestartet");
});
