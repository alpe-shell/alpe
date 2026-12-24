// Jede Aktion der Kürzel-Auswahl, die über IPC läuft, muss es als Ziel und Funktion geben.
import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";
import test from "node:test";

const shell = new URL("../", import.meta.url);

function handlers() {
    const found = new Map();
    for (const path of readdirSync(shell, { recursive: true }).filter(name => name.endsWith(".qml"))) {
        const source = readFileSync(new URL(path, shell), "utf8");
        for (const [, indent, body] of source.matchAll(/^( *)IpcHandler \{\n([\s\S]*?)^\1\}$/gm)) {
            const target = body.match(new RegExp(`^${indent} {4}target: "([^"]+)"$`, "m"))?.[1];
            if (!target)
                continue;
            const names = found.get(target) ?? new Set();
            for (const [, name] of body.matchAll(new RegExp(`^${indent} {4}function (\\w+)\\(`, "gm")))
                names.add(name);
            found.set(target, names);
        }
    }
    return found;
}

test("every IPC action offered for key bindings exists", () => {
    const known = handlers();
    assert.ok(known.size > 40, String(known.size));
    const actions = [...readFileSync(new URL("Common/KeybindActions.js", shell), "utf8").matchAll(/ipc call ([\w-]+) ([\w-]+)/g)];
    assert.ok(actions.length > 50, String(actions.length));
    const missing = actions.filter(([, target, name]) => !known.get(target)?.has(name)).map(([, target, name]) => target + " " + name);
    assert.deepEqual([...new Set(missing)], []);
});
