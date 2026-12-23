import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";

const service = readFileSync(new URL("../Services/NotificationService.qml", import.meta.url), "utf8");
const german = JSON.parse(readFileSync(new URL("../translations/poexports/de.json", import.meta.url), "utf8"));
const body = service.match(/readonly property string timeStr: (\{[\s\S]*?\n        \})/)[1];

function timeText(minutesAgo) {
    const context = vm.createContext({
        root: {},
        time: new Date(Date.now() - minutesAgo * 60000 - 500),
        // QML kennt String.arg, Node nicht
        I18n: { tr: term => ({ toString: () => german[term][term], arg: value => german[term][term].replace("%1", value) }) },
        formatTime: () => "Uhrzeit"
    });
    return String(vm.runInContext(`(() => ${body})()`, context));
}

test("Das Alter einer Mitteilung ist übersetzt", () => {
    assert.equal(timeText(0), "jetzt");
    assert.equal(timeText(5), "Vor 5 Min.");
    assert.equal(timeText(59), "Vor 59 Min.");
});
