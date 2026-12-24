import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";
import test from "node:test";
import { loadScript } from "./qml-script.mjs";

const source = readFileSync(new URL("../Common/TrayMenuManager.qml", import.meta.url), "utf8");
const functions = ["iconRequest", "resolveIconFallback"].map(name => source.match(new RegExp(`^ {4}function ${name}\\([\\s\\S]*?^ {4}\\}$`, "m"))[0]);

// Programme melden ihr Symbol oft als Name mit eigenem Ordner; liegt es dort in Unterordnern oder nur im Symbolsatz, sucht
// alpe selbst. Das Verzeichnis dafür ist dasselbe wie für den Symbolsatz (IconThemeIndex.js).
function tray(files, themed = {}) {
    const searches = [];
    const context = vm.createContext({
        _iconFallbacks: {},
        _iconFallbackWaiters: {},
        IconIndex: loadScript(new URL("../Services/IconThemeIndex.js", import.meta.url)),
        Paths: { toFileUrl: path => "file://" + path, themedIconPath: name => themed[name] ?? "" },
        Proc: {
            runCommand(id, argv, callback) {
                searches.push(argv);
                callback(files.join("\n") + "\n", 0);
            }
        }
    });
    for (const body of functions)
        vm.runInContext(body, context);
    const resolve = icon => {
        const urls = [];
        context.resolveIconFallback(icon, url => urls.push(url));
        assert.equal(urls.length, 1, "genau eine Antwort");
        return urls[0];
    };
    return { resolve, searches };
}

const icon = "image://icon/probe-tray?path=/opt/probe/icons";

test("a tray icon in a subfolder of the program's own icon folder is found", () => {
    const { resolve, searches } = tray(["/opt/probe/icons/hicolor/22x22/apps/probe-tray.png", "/opt/probe/icons/hicolor/scalable/apps/probe-tray.svg"]);
    assert.equal(resolve(icon), "file:///opt/probe/icons/hicolor/scalable/apps/probe-tray.svg");
    assert.equal(resolve(icon), "file:///opt/probe/icons/hicolor/scalable/apps/probe-tray.svg");
    assert.equal(searches.length, 1, "das zweite Mal ohne neue Suche");
});

test("a tray icon that only the icon theme has comes from there, a missing one stays empty", () => {
    assert.equal(tray([], { "probe-tray": "file:///usr/share/icons/probe.svg" }).resolve(icon), "file:///usr/share/icons/probe.svg");
    assert.equal(tray([]).resolve(icon), "");
    assert.equal(tray([]).resolve("image://icon/ohne-ordner"), "");
});

test("every user of the icon index goes through its functions", () => {
    // Das Verzeichnis ist kein Objekt mehr mit einem Pfad je Name; ein Zugriff wie index.paths[…] ergäbe still kein Symbol
    for (const path of ["../Common/TrayMenuManager.qml", "../Services/IconThemeService.qml"]) {
        const text = readFileSync(new URL(path, import.meta.url), "utf8");
        assert.match(text, /IconThemeIndex\.js" as IconIndex/, path);
        assert.doesNotMatch(text, /[iI]ndex\.paths|_iconPaths\[/, path);
    }
});
