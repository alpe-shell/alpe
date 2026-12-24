// Was nichts anzeigt, soll auch keinen Speicher halten: grosse Verzeichnisse und Inhalte, die noch niemand geöffnet hat.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";
import test from "node:test";

const read = path => readFileSync(new URL("../../" + path, import.meta.url), "utf8");

function functionSource(source, name) {
    const found = source.match(new RegExp(`^( *)function ${name}\\([^\\n]*\\) \\{\\n[\\s\\S]*?^\\1\\}`, "m"));
    assert.ok(found, name);
    return found[0];
}

test("Dialoge bauen ihren Inhalt beim ersten Öffnen und halten ihn danach, wenn sie das verlangen", () => {
    const source = read("shell/Modals/Common/AlpeModalHost.qml");
    const line = source.match(/id: contentLoader\n[\s\S]*?\n\s*active: ([^\n]+)/);
    assert.ok(line);
    const active = new vm.Script("(" + line[1] + ")");
    const calls = [];
    const context = vm.createContext({
        _contentRequested: false,
        contentWindow: { visible: false },
        Theme: { isFluidEffect: false },
        closeTimer: { stop() {} },
        connected: false,
        _openStandalone: () => calls.push(context._contentRequested)
    });
    vm.runInContext(functionSource(source, "open"), context);
    const value = (keepContentLoaded, shouldBeVisible, visible) => active.runInNewContext({
        root: { directContent: null, keepContentLoaded, shouldBeVisible, _contentRequested: context._contentRequested },
        contentWindow: { visible }
    });
    assert.deepEqual([value(true, false, false), value(false, false, false)], [false, false]);
    context.open();
    // Der Inhalt steht, bevor die Grösse des Fensters berechnet wird.
    assert.deepEqual(calls, [true]);
    assert.deepEqual([value(true, false, false), value(false, false, false)], [true, false]);
    assert.deepEqual([value(false, true, false), value(false, false, true)], [true, true]);
});
