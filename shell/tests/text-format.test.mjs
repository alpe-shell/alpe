// Text aus fremder Quelle immer als reiner Text.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { allSources, withoutComments } from "./quelltext.mjs";

// Datei: Anzahl Stellen mit HTML. Eine neue Stelle gehört erst hierher, wenn alles Fremde darin vorher durch
// Format.escapeHtml, escapeMarkup oder HtmlSanitize läuft.
const markup = {
    "shell/Alpe/Dash/Overview/CalendarEventDetail.qml": 1,
    "shell/Alpe/FileBrowser/FileRow.qml": 1,
    "shell/Alpe/FileBrowser/FileTile.qml": 1,
    "shell/Alpe/FileBrowser/PathSuggestions.qml": 2,
    "shell/Modals/Launcher/Components/LauncherRow.qml": 2,
    "shell/Modals/Launcher/Components/LauncherTile.qml": 1,
    "shell/Modals/Launcher/TileItem.qml": 1,
    "shell/Modules/Lock/Alpe/HyprlockView.qml": 2,
    "shell/Modules/Notifications/NotificationCard.qml": 1,
    "shell/Modules/ProcessList/PartitionStrip.qml": 1,
    "shell/Modules/Settings/AboutTab.qml": 2,
    "shell/Modules/Settings/ThemeAppsTab.qml": 1,
    "shell/Modules/SystemUpdate/UpgradeLogText.qml": 1,
    "shell/Modules/Toast.qml": 1
};
const sources = allSources().filter(file => file.path.endsWith(".qml")).map(file => ({ path: file.path, text: withoutComments(file.text) }));

// Die Eigenschaften jedes Elements «name {», ohne die seiner Kinder
function ownBlocks(text, name) {
    const found = [];
    for (const match of text.matchAll(new RegExp(`(?<![\\w.])${name} \\{`, "g"))) {
        let depth = 1;
        let own = "";
        for (let i = match.index + match[0].length; i < text.length && depth > 0; i++) {
            if (text[i] === "{")
                depth++;
            else if (text[i] === "}")
                depth--;
            else if (depth === 1)
                own += text[i];
        }
        found.push(own);
    }
    return found;
}

test("StyledText gibt reinen Text vor", () => {
    const base = sources.find(file => file.path === "shell/Alpe/Widgets/StyledText.qml");
    assert.match(base.text, /^ {4}textFormat: Text\.PlainText$/m);
});

const lock = readFileSync(new URL("../../lockscreen/org.alpe.desktop/contents/lockscreen/LockScreen.qml", import.meta.url), "utf8");
for (const [name, pattern] of [["Benutzername", /\btext:\s*root\.userName\s*$/m], ["Anmeldemeldung", /\btext:\s*\[root\.message,/]]) {
    test("KDE-Sperrbild zeigt reinen Text für " + name, () => {
        const fields = ownBlocks(withoutComments(lock), "Text").filter(field => pattern.test(field));
        assert.equal(fields.length, 1);
        assert.match(fields[0], /\btextFormat:\s*Text\.PlainText\b/);
    });
}

test("nirgends rät Qt, ob ein Text HTML ist", () => {
    assert.deepEqual(sources.filter(file => /\bText\.(AutoText|MarkdownText)\b|\bTextEdit\.(AutoText|MarkdownText)\b/.test(file.text)).map(file => file.path), []);
});

test("jedes rohe Text-Element nennt sein Format", () => {
    let seen = 0;
    for (const { path, text } of sources) {
        for (const own of ownBlocks(text, "Text")) {
            seen++;
            assert.match(own, /\btextFormat:/, `${path}: Text ohne textFormat (oder StyledText verwenden)`);
        }
    }
    assert.ok(seen >= 6, `nur ${seen} Elemente gefunden, die Suche greift nicht mehr`);
});

test("HTML zeigen nur die bekannten Stellen", () => {
    const found = {};
    for (const { path, text } of sources) {
        const count = (text.match(/textFormat:[^\n]*\bText\.(RichText|StyledText)\b/g) ?? []).length;
        if (count)
            found[path] = count;
    }
    assert.deepEqual(found, markup);
});
