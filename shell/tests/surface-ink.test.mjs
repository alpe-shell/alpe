import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";
import { loadScript } from "./qml-script.mjs";

const qml = readFileSync(new URL("../Modules/Bar/BarMetrics.qml", import.meta.url), "utf8");
const Contrast = loadScript(new URL("../Alpe/Common/Contrast.js", import.meta.url));
const rgba = (r, g, b, a = 1) => ({ r, g, b, a });
const color = hex => rgba(...hex.slice(1).match(/../g).map(c => parseInt(c, 16) / 255));
const Qt = { color, rgba };
Contrast.Qt = Qt;
const dark = color("#1d1b20");
const light = color("#fef7ff");
const clear = rgba(0, 0, 0, 0);
const Theme = { surfaceText: dark, surface: light, inverseOnSurface: light,
    contrastDark: color("#000000"), contrastLight: color("#ffffff"), isLightMode: true };

function metrics(settings, path = "") {
    const context = vm.createContext({ Qt, Theme, Contrast, SettingsData: settings,
        SessionData: { getMonitorWallpaper: () => path } });
    for (const name of ["surfaceLayers", "composite", "surfaceInk", "raisedInk"]) {
        const fn = qml.match(new RegExp("^    function " + name + "\\([^)]*\\) \\{\\n[\\s\\S]*?^    \\}", "m"));
        assert.ok(fn, name);
        vm.runInContext(fn[0], context);
    }
    return context;
}

test("Nur die sichtbare Rolle der jeweiligen Leiste zählt", () => {
    const m = metrics({ hostSurfaceColor: "inverseSurface", cardSurfaceColor: "default" });
    const host = { _bgColor: dark };
    const normal = color("#6750a4");
    assert.equal(m.surfaceInk(m.surfaceLayers({}, host, null, light, false), normal), normal);
    assert.equal(m.surfaceInk(m.surfaceLayers({surfaceColor:"s"}, host, null, clear, false), normal), normal);
    assert.equal(m.surfaceInk(m.surfaceLayers({}, host, null, clear, false), dark), light);
    assert.equal(m.surfaceInk(m.surfaceLayers({surfaceColor:"custom"}, host, null, clear, false), dark), light);
    const hidden = m.surfaceLayers({}, { _bgColor: clear }, null, clear, false);
    assert.equal(m.surfaceInk(hidden, normal), normal);
});

test("Inverse Karte, eigener Widgetgrund und Dock folgen der gerenderten Fläche", () => {
    const m = metrics({ cardSurfaceColor: "inverseSurface", hostSurfaceColor: "custom" });
    assert.equal(m.surfaceInk(m.surfaceLayers({}, { _bgColor: light }, null, dark, false), dark), light);
    m.SettingsData.widgetBackgroundColor = "custom";
    for (let i = 0; i < 256; i++) {
        const grey = rgba(i / 255, i / 255, i / 255);
        for (const dock of [true, false]) {
            const layers = m.surfaceLayers({}, {surfaceColor: dock ? grey : light}, null, dock ? clear : grey, dock);
            for (const target of [3, 4.5])
                assert.ok(Contrast.ratio(m.surfaceInk(layers, dark, target), grey) >= target);
        }
    }
});

test("Zustandsfarben behalten lesbare Töne und berücksichtigen Deckkraft und Unterkarte", () => {
    const m = metrics({cardSurfaceColor: "inverseSurface"});
    const red = color("#b3261e");
    const faint = {...dark, a: 0.3};
    for (let i = 0; i < 256; i++) {
        const ground = rgba(i / 255, i / 255, i / 255);
        const layers = m.surfaceLayers({}, {_bgColor: light}, null, dark, false);
        for (const normal of [red, faint]) {
            for (const target of [3, 4.5]) {
                const ink = m.surfaceInk(layers, normal, target, true, ground);
                const visible = c => Contrast.mix(ground, c, c.a);
                assert.ok(Contrast.ratio(visible(ink), ground) >= target);
                if (Contrast.ratio(visible(normal), ground) >= target)
                    assert.equal(ink, normal);
                assert.equal(m.surfaceInk({...layers, adjust:false}, normal, target, true), normal);
            }
        }
    }
});

test("Netzpfeil auf halber Eigenfarbe bleibt auch auf dem gerundeten Raster lesbar", () => {
    const m = metrics({widgetBackgroundColor: "custom"});
    const layers = m.surfaceLayers({}, {_bgColor: color("#141218")}, null, color("#493c69"), false);
    const arrow = m.surfaceInk(layers, color("#2196f3"), 4.5, true);
    assert.ok(Contrast.ratio(arrow, color("#493d6a")) >= 4.5);
});

test("Unterlage nur bei bekannter Farbe verrechnen", () => {
    const host = {surfaceColor: rgba(0, 0, 0, 0.25)};
    for (const path of ["#ffffff", "#000000", "foto.jpg"]) {
        const m = metrics({hostSurfaceColor: "custom"}, path);
        const layers = m.surfaceLayers({}, host, null, clear, true);
        const ink = m.surfaceInk(layers, dark);
        if (path.startsWith("#"))
            assert.equal(ink, path === "#ffffff" ? dark : light);
        else
            assert.equal(layers.solid, null);
    }
});

test("Dockkante und Foto verwenden ausschliesslich bekannte Schichten", () => {
    const m = metrics({ hostSurfaceColor: "inverseSurface" }, "#949494");
    const layers = m.surfaceLayers({}, {surfaceColor: dark}, null, clear, true);
    assert.ok(Contrast.ratio(light, color("#949494")) < 3);
    const raised = m.raisedInk(layers, null, light);
    assert.equal(raised, Theme.contrastLight);
    assert.ok(Contrast.worstRatio(raised, [dark, color("#949494")]) >= 3);
    m.SessionData.getMonitorWallpaper = () => "foto.jpg";
    assert.equal(m.raisedInk(layers, null, light), light);
    m.SettingsData.hostSurfaceColor = "default";
    const photo = m.surfaceLayers({}, {surfaceColor: {...dark, a: 0.2}}, null, clear, true);
    assert.equal(m.surfaceInk(photo, light), light);
    assert.equal(m.raisedInk(photo, null, light), light);
    assert.equal(m.surfaceInk(photo, Theme.surfaceText), Theme.surfaceText);
    assert.equal(m.surfaceInk(photo, Theme.surfaceText, 3, true), Theme.surfaceText);
});
