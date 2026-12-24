// Freier Text (Dateinamen, Titel, Mitteilungen, Suchtext) darf nie als Option eines Befehls gelten.
import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import test from "node:test";
import vm from "node:vm";

const root = fileURLToPath(new URL("../../", import.meta.url));

function sources() {
    return ["shell", "plugins"].flatMap(dir => readdirSync(root + dir, { recursive: true })
        .filter(name => /\.(qml|js)$/.test(name))
        .map(name => dir + "/" + name));
}

test("every «cl copy» call ends the options before the text", () => {
    let calls = 0;
    const open = [];
    for (const file of sources()) {
        for (const match of readFileSync(root + file, "utf8").matchAll(/"(?:cl|clipboard)",\s*"copy"(,\s*"--",)?/g)) {
            calls++;
            if (!match[1])
                open.push(file);
        }
    }
    assert.ok(calls >= 18, `only ${calls} calls found`);
    assert.deepEqual(open, []);
});

test("a file search for text with a leading dash passes it after the options", () => {
    const source = readFileSync(root + "shell/Services/FileSearchService.qml", "utf8");
    const calls = [];
    const context = vm.createContext({
        ensureChecked() {},
        dsearchAvailable: true,
        Proc: { runCommand: (id, args) => calls.push(Array.from(args)) }
    });
    vm.runInContext(source.match(/^    function search\([^\n]*\{\n[\s\S]*?^    \}/m)[0], context);
    context.search("-v", { limit: 5, type: "file" }, null);
    context.search("--help", null, null);
    assert.deepEqual(calls, [
        ["dsearch", "search", "--json", "-n", "5", "-t", "file", "--", "-v"],
        ["dsearch", "search", "--json", "--", "--help"]
    ]);
});
