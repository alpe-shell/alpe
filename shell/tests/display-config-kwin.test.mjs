import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";

const qml = readFileSync(new URL("../Modules/Settings/DisplayConfig/DisplayConfigState.qml", import.meta.url), "utf8");
const expression = qml.match(/readonly property bool hasOutputBackend: (.+)/)[1];
const backend = (wlrOutputAvailable, isKwin) => vm.runInNewContext(expression, { WlrOutputService: { wlrOutputAvailable }, CompositorService: { isKwin } });

// Der Dienst meldet «wlroutput», sobald er mit Wayland verbunden ist, auch ohne das Protokoll im Compositor.
test("Unter KWin zeigt die Seite den Hinweis statt einer leeren Anordnung", () => {
    assert.equal(backend(true, true), false);
});

test("Unter Hyprland bleibt die Bildschirmkonfiguration verfügbar", () => {
    assert.equal(backend(true, false), true);
    assert.equal(backend(false, false), false);
});
