import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";

const qml = readFileSync(new URL("../Alpe/Dash/DashPopout.qml", import.meta.url), "utf8");

// Dashboard mit den Registern Übersicht und Wetter; der Player ist nur als Einzelansicht erreichbar.
function dash() {
    const tabs = ["overview", "weather"];
    const context = vm.createContext({
        DashRegistry: { defaultTabId: "overview", resolveId: id => id, isSelectable: id => tabs.includes(id), hasTab: id => id === "media" },
        dashVisible: true, detailTabId: "", detailFromPage: false, currentTabId: "overview"
    });
    Object.defineProperty(context, "currentTabIndex", { get: () => tabs.indexOf(context.currentTabId) });
    const canReturn = qml.match(/readonly property bool canReturn: (.+)/)[1];
    Object.defineProperty(context, "canReturn", { get: () => vm.runInContext(canReturn, context) });
    for (const name of ["requestTab", "closeDetail"])
        vm.runInContext(qml.match(new RegExp(`^    function ${name}\\([^\\n]*\\n[\\s\\S]*?^    \\}`, "m"))[0], context);
    return context;
}

test("Esc schliesst den aus der Leiste geöffneten Player", () => {
    const d = dash();
    d.requestTab("media");
    d.closeDetail();
    assert.equal(d.dashVisible, false);
});

test("Esc führt aus einer Karte der Übersicht zurück zur Übersicht", () => {
    const d = dash();
    d.requestTab("media", true);
    d.closeDetail();
    assert.equal(d.dashVisible, true);
    assert.equal(d.detailTabId, "");
});

test("Nach der Leiste gilt der Rückweg einer früheren Karte nicht mehr", () => {
    const d = dash();
    d.requestTab("media", true);
    d.requestTab("media");
    d.closeDetail();
    assert.equal(d.dashVisible, false);
});
