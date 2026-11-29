import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import test from "node:test";

// Nachtlauf vom 27.11.2026, Punkt 1.2 (Entscheid vom 26.11.2026): Das Herkunftsabzeichen für AppImage zeigt kein
// fremdes Zeichen mehr (appimage.svg, Herkunft unbelegt, ist entfernt), sondern das Symbol «deployed_code» aus der
// mitgelieferten Symbolschrift. Flatpak und Nix behalten ihre Zeichen (mit Nennung in NOTICE). Auftrag vom 29.11.2026,
// 2.1: Snap ebenso neutral («package_2», snap.svg entfernt); die Farbe der Symbole ist eine Eigenschaft (Vorgabe
// surfaceVariantText), Kachel und Zeile geben ihre Inhaltsfarbe weiter.

const badge = readFileSync(new URL("../Modals/Launcher/SourceBadge.qml", import.meta.url), "utf8");

function map(name) {
    const found = badge.match(new RegExp(`readonly property var ${name}: \\(\\{([\\s\\S]*?)\\}\\)`));
    assert.ok(found, name);
    return Object.fromEntries([...found[1].matchAll(/"([\w-]+)": "([^"]+)"/g)].map(m => [m[1], m[2]]));
}

test("AppImage and Snap get neutral glyphs from the bundled symbol font, no file", () => {
    assert.deepEqual(map("sourceGlyph"), { appimage: "deployed_code", snap: "package_2" });
    for (const name of ["appimage", "snap"]) {
        assert.ok(!(name in map("sourceAsset")), name);
        assert.ok(!badge.includes(name + ".svg"), name);
        assert.ok(!existsSync(new URL("../assets/package-sources/" + name + ".svg", import.meta.url)), name);
    }
});

test("the glyph colour is a property, default surfaceVariantText; tile and row pass their content colour", () => {
    assert.match(badge, /^    property color glyphColor: Theme\.surfaceVariantText$/m);
    const icon = badge.match(/^    AlpeIcon \{\n([\s\S]*?)^    \}/m);
    assert.match(icon[1], /color: root\.glyphColor/);
    const tile = readFileSync(new URL("../Modals/Launcher/Components/LauncherTile.qml", import.meta.url), "utf8");
    const row = readFileSync(new URL("../Modals/Launcher/Components/LauncherRow.qml", import.meta.url), "utf8");
    assert.match(tile.match(/SourceBadge \{[\s\S]*?\n        \}/)[0], /glyphColor: root\.contentColor/);
    assert.match(row.match(/SourceBadge \{[\s\S]*?\n        \}/)[0], /glyphColor: root\.supportingContentColor/);
});

test("the other sources keep their files, and every named file exists", () => {
    const assets = map("sourceAsset");
    assert.deepEqual(Object.keys(assets).sort(), ["flatpak", "nix"]);
    for (const path of Object.values(assets))
        assert.ok(existsSync(new URL("../Modals/Launcher/" + path, import.meta.url)), path);
});

test("the badge shows for a glyph as for a file, through AlpeIcon", () => {
    assert.match(badge, /^import qs\.Alpe\.Widgets$/m);
    assert.match(badge, /^    visible: badgeVisible && SettingsData\.launcherShowSourceBadges && \(assetPath\.length > 0 \|\| glyphName\.length > 0\)$/m);
    const icon = badge.match(/^    AlpeIcon \{\n([\s\S]*?)^    \}/m);
    assert.ok(icon);
    assert.match(icon[1], /name: root\.glyphName/);
    assert.match(icon[1], /visible: root\.glyphName\.length > 0/);
    const image = badge.match(/^    IconImage \{\n([\s\S]*?)^    \}/m);
    assert.match(image[1], /visible: root\.assetPath\.length > 0/);
});

test("deployed_code and package_2 are glyphs the shell already uses from the same font", () => {
    const tabs = readFileSync(new URL("../Common/SettingsTabs.qml", import.meta.url), "utf8");
    assert.match(tabs, /"icon": "deployed_code"/);
    const updates = readFileSync(new URL("../Modules/Settings/SoftwareUpdatesTab.qml", import.meta.url), "utf8");
    assert.match(updates, /"package_2"/);
});
