import assert from "node:assert/strict";
import test from "node:test";
import vm from "node:vm";
import { loadScript } from "./qml-script.mjs";

const store = loadScript(new URL("../Common/settings/SettingsStore.js", import.meta.url));
const SPEC = loadScript(new URL("../Common/settings/SettingsSpec.js", import.meta.url)).SPEC;
const themes = vm.runInContext("({ StockThemes, getThemeByName })", loadScript(new URL("../Common/StockThemes.js", import.meta.url)));
const Contrast = loadScript(new URL("../Alpe/Common/Contrast.js", import.meta.url));
const color = hex => ({ ...hex.slice(1).match(/../g).map(c => parseInt(c, 16) / 255).reduce((o, v, i) => ({ ...o, ["rgb"[i]]: v }), {}), a: 1 });
Contrast.Qt = { color, rgba: (r, g, b, a = 1) => ({ r, g, b, a }) };

const CONFIG_VERSION = 26;
const ALPE = ["alpe", "obsidian", "graphit"];

function loaded(json) {
    const root = { settingsConfigVersion: CONFIG_VERSION };
    store.parse(root, Object.assign({ configVersion: CONFIG_VERSION }, json));
    return root;
}

test("ein Profil ohne gespeicherte Farbwahl erhält das Standardtheme «alpe»", () => {
    assert.equal(loaded({}).currentThemeName, "alpe");
});

test("das Standardtheme folgt den fünf Flächen der Referenz 0.19 (S. 4/5)", () => {
    const flaechen = d => [d.background, d.surfaceContainer, d.secondaryContainer, d.surfaceContainerHighest, d.inverseSurface];
    assert.deepEqual(flaechen(themes.getThemeByName("alpe", false)), ["#131313", "#212121", "#2b2b2b", "#363636", "#e2e2e2"]);
    assert.deepEqual(flaechen(themes.getThemeByName("alpe", true)), ["#e0e4ea", "#f4f6f9", "#e8ecf1", "#ffffff", "#161b22"]);
});

test("eine gespeicherte Wahl bleibt erhalten und wird wieder geschrieben", () => {
    for (const name of ["purple", "blue", "obsidian", "graphit"]) {
        const root = loaded({ currentThemeName: name });
        assert.equal(root.currentThemeName, name);
        assert.equal(store.toJson(root, new Set()).currentThemeName, name);
    }
    assert.equal("currentThemeName" in store.toJson(loaded({}), new Set()), false);
});

test("Purple bleibt als wählbares Schema bestehen", () => {
    assert.equal(themes.getThemeByName("purple", false).name, "Purple");
    assert.equal(themes.getThemeByName("purple", true).name, "Purple Light");
});

test("ein unbekannter Name fällt auf «alpe» zurück, nicht auf Blau", () => {
    assert.equal(themes.getThemeByName("gibt-es-nicht", false), themes.StockThemes.DARK.alpe);
    assert.equal(themes.getThemeByName("gibt-es-nicht", true), themes.StockThemes.LIGHT.alpe);
});

test("die dunklen alpe-Themes und Obsidian/Graphit hell tragen keinen Farbton", () => {
    const saetze = [["DARK", "alpe"], ["DARK", "obsidian"], ["DARK", "graphit"], ["LIGHT", "obsidian"], ["LIGHT", "graphit"]];
    for (const [mode, name] of saetze) {
        {
            const data = themes.StockThemes[mode][name];
            for (const [key, value] of Object.entries(data)) {
                if (typeof value !== "string" || !value.startsWith("#"))
                    continue;
                const { r, g, b } = color(value);
                assert.ok(r === g && g === b, `${mode}.${name}.${key} ${value}`);
            }
            assert.equal(data.neutralAccents, true);
        }
    }
});

test("Text, Auswahl und Ränder halten die Prüfziele auf ihren Flächen", () => {
    const pairs = [
        ["surfaceText", "surface", 4.5], ["surfaceText", "surfaceContainer", 4.5],
        ["surfaceText", "surfaceContainerHigh", 4.5], ["surfaceText", "surfaceContainerHighest", 4.5],
        ["surfaceVariantText", "surfaceContainer", 4.5], ["surfaceVariantText", "surfaceContainerHigh", 4.5],
        ["primaryText", "primary", 4.5], ["onSelectedContainer", "selectedContainer", 4.5],
        ["info", "surfaceContainer", 4.5], ["inverseOnSurface", "inverseSurface", 4.5],
        ["onSelectedContainer", "selectedContainer", 4.5],
        ["primary", "surfaceContainer", 3], ["outline", "surfaceContainer", 3], ["outline", "surfaceContainerHigh", 3],
        ["outline", "surfaceContainerHighest", 3]
    ];
    for (const mode of [false, true]) {
        for (const name of ALPE) {
            const data = themes.getThemeByName(name, mode);
            for (const [fg, bg, min] of pairs) {
                const ratio = Contrast.ratio(color(data[fg]), color(data[bg]));
                assert.ok(ratio >= min, `${data.name} ${fg}/${bg} ${ratio.toFixed(2)} < ${min}`);
            }
        }
    }
});

const surface = loadScript(new URL("../Alpe/Common/Surface.js", import.meta.url));
test("Material wird bei fehlender Unschärfe oder ungültigen Werten deckend", () => {
    for (const value of [0, .32, .78, .95, 1]) {
        assert.equal(surface.materialOpacity(false, value, .78), 1);
        assert.equal(surface.materialOpacity(true, value, 0), value);
    }
    for (const value of [NaN, null, Infinity, undefined, "80"]) {
        assert.equal(surface.materialOpacity(true, value, .78), 1);
        assert.equal(surface.materialOpacity(true, .78, value), 1);
    }
    assert.equal(surface.materialOpacity(true, 1.2, .78), 1);
    assert.equal(surface.materialOpacity(true, -.2, .78), .78);
    assert.equal(surface.materialOpacity(true, .94, .78), .94);
});

test("Primär- und Sekundärtext bleiben auf den hellsten und dunkelsten alpe-Flächen lesbar", () => {
    for (const light of [false, true]) {
        const palette = themes.getThemeByName("alpe", light);
        for (const background of ["#ffffff", "#000000", "#a8d2fb", "#202327"]) {
            for (const value of [.32, .78, .80, .97, 1]) {
                const alpha = surface.materialOpacity(true, value, palette.materialOpacity);
                const base = Contrast.mix(color(background), color(palette.materialTint), alpha);
                for (const channel of ["r", "g", "b"])
                    base[channel] = Math.round(base[channel] * 255) / 255;
                for (const fg of [palette.surfaceText, palette.surfaceVariantText]) {
                    const ratio = Contrast.ratio(color(fg), base);
                    assert.ok(ratio >= 4.5, [fg, background, value, ratio].join(" "));
                }
            }
        }
    }
});

test("Deckende Darstellung verändert die gewählte Deckkraft im Profil nicht", () => {
    const original = { blurEnabled: false, popupTransparency: .62, floatingWindowSyncGlobal: false, floatingWindowTransparency: .85 };
    const root = loaded(original);
    for (const blur of [false, true, false]) {
        assert.equal(surface.materialOpacity(blur, root.popupTransparency, .78), blur ? .78 : 1);
        assert.equal(surface.materialOpacity(blur, root.floatingWindowTransparency, .78), blur ? .85 : 1);
        const saved = store.toJson(root, new Set());
        assert.equal(saved.popupTransparency, original.popupTransparency);
        assert.equal(saved.floatingWindowTransparency, original.floatingWindowTransparency);
    }
});

test("Eine gewählte Grundfarbe hat denselben Kontrastschutz wie die gleichfarbige Vorgabe", () => {
    for (const light of [true, false]) {
        const data = themes.getThemeByName("alpe", light);
        const tint = color(data.materialTint);
        const normal = color(data.surfaceText);
        const detail = color(data.surfaceVariantText);
        for (const key of ["surface", "surfaceContainer", "secondaryContainer", "inverseSurface", "outline"]) {
            const candidate = Object.freeze(color(data[key]));
            for (const value of [.62, .8, .9, .95, 1]) {
                const alpha = surface.materialOpacity(true, value, data.materialOpacity);
                const result = Contrast.materialForText(candidate, tint, alpha, normal, detail);
                if (key === "surface")
                    assert.deepEqual(result, { ...tint, a: alpha });
                if (key === "inverseSurface")
                    assert.deepEqual(result, { ...tint, a: alpha });
                for (const wall of ["#000000", "#ffffff", "#f3b12a", "#123456"]) {
                    const rendered = Contrast.mix(color(wall), result, result.a);
                    for (const ink of [normal, detail])
                        assert.ok(Contrast.ratio(ink, rendered) >= 4.5, key + " auf " + wall);
                }
            }
        }
    }
});

test("Eigene Tönung bleibt, wenn möglich auch die Transparenz", () => {
    const tint = color("#131313");
    const ink = color("#ffffff");
    const detail = color("#c8c8c8");
    const own = Object.freeze(color("#314259"));
    assert.deepEqual(Contrast.materialForText(own, tint, .95, ink, detail), { ...own, a: .95 });
    assert.deepEqual(Contrast.materialForText(own, tint, .78, ink, detail), { ...own, a: 1 });
    assert.deepEqual(Contrast.materialForText(ink, tint, 1, ink, detail), tint);
    assert.deepEqual(own, color("#314259"));
});

test("Auch bei einer inversen Trägerfarbe bleiben beide Textstufen in allen gelieferten Farbwelten lesbar", () => {
    for (const light of [false, true]) {
        for (const [name, data] of Object.entries(themes.StockThemes[light ? "LIGHT" : "DARK"])) {
            const tint = color(data.materialTint || data.surface);
            const normal = color(data.surfaceText);
            const detail = color(data.surfaceVariantText);
            for (const candidate of [normal, color(data.surface), color(data.inverseSurface || data.surfaceText), color("#314259")]) {
                for (const alpha of [.32, .62, .8, .94, 1]) {
                    const result = Contrast.materialForText(candidate, tint, alpha, normal, detail);
                    assert.ok([alpha, 1].includes(result.a));
                    if ([normal, detail].every(ink => Contrast.ratio(ink, candidate) >= 4.6))
                        assert.deepEqual(result, { ...candidate, a: result.a });
                    for (const wall of ["#000000", "#ffffff", "#f3b12a", "#123456"]) {
                        const rendered = Contrast.mix(color(wall), result, result.a);
                        for (const ink of [normal, detail])
                            assert.ok(Contrast.ratio(ink, rendered) >= 4.5, name + " auf " + wall);
                    }
                }
            }
        }
    }
});
