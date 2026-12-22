import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import test from "node:test";
import { loadScript } from "./qml-script.mjs";

const DesktopExec = loadScript(new URL("../Common/DesktopExec.js", import.meta.url));
const special = "https://x.test/?q='$(echo a)`echo b`\"; echo c; '";

const argv = (exec, positions, ...args) => execFileSync("sh", ["-c", DesktopExec.shellScript(exec, positions), "sh", ...args], { encoding: "utf8" }).trim().split("\n");

test("the url reaches the program as one argument however the Exec line quotes its field code", () => {
    const url = { u: 1, U: 1, f: 1, F: 1 };
    for (const [exec, expected] of [
        ["printf '[%%s]\\n' %u", [`[${special}]`]],
        ["printf '[%%s]\\n' '%u'", [`[${special}]`]],
        ["printf '[%%s]\\n' \"%U\"", [`[${special}]`]],
        ["printf '[%%s]\\n' --new-window '--url=%f' %i %c", ["[--new-window]", `[--url=${special}]`]],
        ["printf '[%%s]\\n' \"--url=%u\" %k", [`[--url=${special}]`]],
        ["printf '[%%s]\\n' --new-tab", ["[--new-tab]", `[${special}]`]],
        ["printf '[%%s]\\n' \"$@\" $1 %u", [`[${special}]`]]
    ])
        assert.deepEqual(argv(exec, url, special), expected, exec);
});

test("files and uris read their own positional parameters", () => {
    const positions = { f: 1, F: 1, u: 2, U: 2 };
    assert.deepEqual(argv("printf '[%%s]\\n' %F '%u'", positions, "/x/a 'b'.txt", "file:///x/a 'b'.txt"), ["[/x/a 'b'.txt]", "[file:///x/a 'b'.txt]"]);
    assert.deepEqual(argv("printf '[%%s]\\n'", positions, "/x/$(y).txt", "file:///x/$(y).txt"), ["[/x/$(y).txt]"]);
});
