import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";
import test from "node:test";

const source = readFileSync(new URL("../Services/AppSearchService.qml", import.meta.url), "utf8");
const body = source.match(/^    function getPluginPasteArgs\([^\n]*\{\n[\s\S]*?^    \}/m)[0];

function pasteArgs(instance) {
    const context = vm.createContext({
        PluginService: { ensureLauncherInstance: () => instance },
        Proc: { backendBin: "backend" }
    });
    vm.runInContext(body, context);
    const args = context.getPluginPasteArgs("fixture", {});
    return args === null ? null : Array.from(args);
}

test("text from a plugin is never read as an option of the copy command", () => {
    assert.deepEqual(pasteArgs({ getPasteText: () => "-7" }), ["backend", "cl", "copy", "--", "-7"]);
    assert.deepEqual(pasteArgs({ getPasteText: () => "42" }), ["backend", "cl", "copy", "--", "42"]);
    assert.equal(pasteArgs({ getPasteText: () => "" }), null);
    assert.deepEqual(pasteArgs({ getPasteArgs: () => ["own", "command"] }), ["own", "command"]);
    assert.equal(pasteArgs(null), null);
});
