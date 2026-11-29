import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { loadScript } from "./qml-script.mjs";

const store = loadScript(new URL("../Common/settings/SettingsStore.js", import.meta.url));

test("launcher logo globals land on every launcher button instance and are dropped", () => {
    const migrated = JSON.parse(JSON.stringify(store.migrateToVersion({
        configVersion: 28,
        launcherLogoMode: "os",
        launcherLogoColorOverride: "#ff0000",
        launcherLogoColorInvertOnMode: true,
        barConfigs: [{ id: "a", leftWidgets: ["launcherButton"], rightWidgets: [{ id: "launcherButton", enabled: false, launcherLogoMode: "compositor" }] }, { id: "b", centerWidgets: ["clock"] }]
    }, 29)));
    assert.equal(migrated.configVersion, 29);
    assert.deepEqual(migrated.barConfigs[0].leftWidgets, [{ id: "launcherButton", enabled: true, launcherLogoMode: "os", launcherLogoColorOverride: "#ff0000" }]);
    assert.deepEqual(migrated.barConfigs[0].rightWidgets, [{ id: "launcherButton", enabled: false, launcherLogoMode: "compositor", launcherLogoColorOverride: "#ff0000" }]);
    assert.deepEqual(migrated.barConfigs[1].centerWidgets, ["clock"]);
    assert.deepEqual(Object.keys(migrated).filter(key => key.startsWith("launcherLogo")), []);
});

// Auftrag vom 29.11.2026, 2.2: Die Regler Helligkeit und Kontrast des Logos erscheinen nur bei den Modi «os» und
// «custom» (und weiter nur mit eigener Farbe) – im Starter-Knopf der Leiste und im Dock gleich.
const MODES = ["apps", "os", "alpe", "compositor", "custom"];

function toneCase(file, property, colorProperty, modeExpression) {
    const qml = readFileSync(new URL("../Modules/Settings/BarWidgetOptions/" + file, import.meta.url), "utf8");
    const found = qml.match(new RegExp("readonly property bool " + property + ": (.+)$", "m"));
    assert.ok(found, file + ": " + property);
    const body = found[1].split(colorProperty).join("colorCustom").split(modeExpression).join("mode");
    const visible = new Function("colorCustom", "mode", "return (" + body + ");");
    const sliders = [...qml.matchAll(/SettingsSliderRow \{([\s\S]*?)\n        \}/g)].map(m => m[1])
        .filter(block => /I18n\.tr\("(Brightness|Contrast)"\)/.test(block));
    return { visible, sliders };
}

for (const [file, property, colorProperty, modeExpression] of [
    ["LauncherButtonOptions.qml", "toneSliders", "root.colorCustom", 'root.page.value("launcherLogoMode")'],
    ["AppsDockOptions.qml", "launcherLogoToneSliders", "root.launcherLogoColorCustom", 'root.apps.get("launcherLogoMode")']]) {
    test(file + ": brightness and contrast only for the modes os and custom, and only with an own colour", () => {
        const { visible, sliders } = toneCase(file, property, colorProperty, modeExpression);
        assert.equal(sliders.length, 2);
        for (const block of sliders)
            assert.match(block, new RegExp("visible: root\\." + property + "$", "m"));
        assert.deepEqual(MODES.filter(mode => visible(true, mode)), ["os", "custom"]);
        assert.deepEqual(MODES.filter(mode => visible(false, mode)), []);
    });
}
