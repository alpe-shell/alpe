import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { loadScript } from "./qml-script.mjs";

const store = loadScript(new URL("../Common/settings/SettingsStore.js", import.meta.url));
const read = name => readFileSync(new URL(name, import.meta.url), "utf8");
const version = Number(read("../Common/SettingsData.qml").match(/settingsConfigVersion: (\d+)/)[1]);
const plain = value => JSON.parse(JSON.stringify(value));

test("Medien in v44 behalten die frühere Vorgabe auch nach einer Rückwahl ohne Schlüssel", () => {
    for (const media of [undefined, {}, { artStyle: "squircle" }, { playerStyle: "material" },
            { playerStyle: "bento" }, { playerStyle: "alpe" }, { playerStyle: "custom" }]) {
        const input = plain({ configVersion: 44, dashOptions: { sysmon: { gpu: false }, media } });
        const original = plain(input);
        const root = { settingsConfigVersion: version };
        store.parse(root, plain(input));
        const expected = { ...media, playerStyle: media?.playerStyle ?? "bento" };
        assert.deepEqual(plain(root.dashOptions), { sysmon: { gpu: false }, media: expected });
        const saved = store.toJson(root, new Set(Object.keys(input)));
        const again = { settingsConfigVersion: version };
        store.parse(again, saved);
        assert.deepEqual(plain(again.dashOptions.media), expected);
        assert.equal(store.migrateToVersion(saved, version), null);
        store.migrateToVersion(input, version);
        assert.deepEqual(input, original);
    }
    const empty = { configVersion: 44 };
    assert.equal(store.migrateToVersion(empty, version), null);
    const old = { settingsConfigVersion: version };
    store.parse(old, empty);
    assert.equal(old.dashOptions.media.playerStyle, "bento");
    assert.deepEqual(empty, { configVersion: 44 });
});

test("Neue Profile und das neue Design nutzen alpe, unversionierte Dateien bleiben unverändert", () => {
    const current = { configVersion: version };
    assert.equal(store.migrateToVersion(current, version), null);
    assert.equal(store.migrateToVersion({ dashOptions: {} }, version), null);
    assert.match(read("../Common/MediaOptions.qml"), /defaultPlayerStyle: "alpe"/);
    const fresh = { settingsConfigVersion: version };
    store.parse(fresh, {});
    for (const options of [fresh.dashOptions, { media: { waveProgress: false } }]) {
        fresh.dashOptions = options;
        const next = { settingsConfigVersion: version };
        const saved = store.toJson(fresh, new Set());
        store.parse(next, saved);
        assert.equal(next.dashOptions.media.playerStyle, "alpe");
        assert.equal(options.media?.playerStyle, undefined);
    }
    const design = JSON.parse(read("../../design/kde/settings.json"));
    const loaded = { settingsConfigVersion: version };
    store.parse(loaded, design);
    assert.equal(loaded.dashOptions.media.playerStyle, "alpe");
    assert.equal(loaded.dashOptions.media.waveProgress, false);
});
