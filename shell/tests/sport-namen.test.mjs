// Bezeichnungen der Mannschaften auf der Sportkarte: Reihenfolge, Eindeutigkeit, keine Kürzung.
//     node --test shell/tests/sport-namen.test.mjs
import assert from "node:assert/strict";
import test from "node:test";
import { loadScript } from "./qml-script.mjs";

const S = loadScript(new URL("../../plugins/alpeSport/sport.js", import.meta.url));
const team = (id, name, short, abbr) => ({ id: String(id), name, short, abbr });
const game = (home, away, sport = "hockey") => ({ sport, home, away });
const plain = value => JSON.parse(JSON.stringify(value));

test("Name, Kurzname und Kürzel in dieser Reihenfolge, ohne leere und doppelte", () => {
    assert.deepEqual(plain(S.teamLabels(team(1, "EV Seeberg", "EV Seeberg", "EVS"))), ["EV Seeberg", "EVS"]);
    assert.deepEqual(plain(S.teamLabels(team(2, "Seewilerwald Wolke", "Wolke", "SWW"))), ["Seewilerwald Wolke", "Wolke", "SWW"]);
    assert.deepEqual(plain(S.teamLabels(team(3, "", "", ""))), []);
    assert.deepEqual(plain(S.teamLabels(null)), []);
});

test("Unicode-Schreibweisen und Grossschreibung gelten als gleich", () => {
    assert.equal(S.nameKey("Süd"), S.nameKey("SÜD"));
    assert.equal(S.nameKey("  FC   See "), "fc see");
});

test("gleiche Kurznamen und Kürzel fallen weg, unterscheidende Namen bleiben", () => {
    const [labels] = S.distinctLabels([game(team(11, "Seedorf Nord", "Seedorf", "SEE"), team(12, "Seedorf Süd", "Seedorf", "SEE"))]);
    assert.deepEqual(plain(labels), { home: ["Seedorf Nord"], away: ["Seedorf Süd"] });
    const [mixed] = S.distinctLabels([game(team(351, "Vereinigung Süd Oberdorf", "Süd", "VS"),
                                           team(214, "Vereinigung Süd Unterdorf", "Süd", "VS"))]);
    assert.deepEqual(plain(mixed), { home: ["Vereinigung Süd Oberdorf"], away: ["Vereinigung Süd Unterdorf"] });
});

test("ein Kürzel des Gegners wird nie verwendet", () => {
    const [labels] = S.distinctLabels([game(team(71, "EHC Obersee", "Obersee", ""), team(72, "EHC Untersee", "Untersee", "EHC"))]);
    assert.deepEqual(plain(labels), { home: ["EHC Obersee", "Obersee"], away: ["EHC Untersee", "Untersee", "EHC"] });
    const [own] = S.distinctLabels([game(team(73, "EHC", "EHC", ""), team(74, "EHC Untersee", "Untersee", "EHC"))]);
    assert.deepEqual(plain(own), { home: [], away: ["EHC Untersee", "Untersee"] });
});

test("über die Karte hinweg eindeutig, dieselbe Mannschaft in zwei Spielen bleibt erkennbar", () => {
    const zug = team(900144, "EV Seeberg", "EV Seeberg", "EVS");
    const labels = S.distinctLabels([
        game(team(11, "Seedorf Nord", "Seedorf", "SEE"), zug),
        game(team(12, "Seedorf Süd", "Seedorf", "SEE"), team(900151, "HC Bergtal", "HC Bergtal", "HCB")),
        game(zug, team(900139, "SC Falkenried", "SC Falkenried", "SCF"))
    ]);
    assert.deepEqual(plain(labels[0].home), ["Seedorf Nord"]);
    assert.deepEqual(plain(labels[1].home), ["Seedorf Süd"]);
    assert.deepEqual(plain(labels[0].away), ["EV Seeberg", "EVS"]);
    assert.deepEqual(plain(labels[2].home), ["EV Seeberg", "EVS"]);
});

test("gleiche Kennung in verschiedenen Sportarten sind verschiedene Mannschaften", () => {
    const labels = S.distinctLabels([
        game(team(5, "Zug", "Zug", "ZUG"), team(6, "Bern", "Bern", "BER"), "hockey"),
        game(team(5, "Zug United", "Zug", "ZUG"), team(7, "Basel", "Basel", "BAS"), "soccer")
    ]);
    assert.deepEqual(plain(labels[0].home), []);
    assert.deepEqual(plain(labels[1].home), ["Zug United"]);
});

test("datengleiche Mannschaften haben keine eindeutige Bezeichnung", () => {
    const [labels] = S.distinctLabels([game(team(91, "TC Bärenwil", "Bärenwil", "TCB"), team(92, "TC Bärenwil", "Bärenwil", "TCB"))]);
    assert.deepEqual(plain(labels), { home: [], away: [] });
});

test("die erste passende Bezeichnung gewinnt, nichts wird gekürzt", () => {
    const width = text => text.length * 7;
    assert.equal(S.fittingLabel(["Seewilerwald Wolke", "Wolke", "SWW"], 64, width), "Wolke");
    assert.equal(S.fittingLabel(["Seewilerwald Wolke", "Wolke", "SWW"], 200, width), "Seewilerwald Wolke");
    assert.equal(S.fittingLabel(["Seewilerwald Wolke", "Wolke", "SWW"], 20, width), "");
    assert.equal(S.fittingLabel([], 200, width), "");
});

test("bei Platznot bleibt der unterscheidende Teil ganzer Wörter", () => {
    assert.equal(S.distinctTail("Vereinigung Süd Oberdorf", "Vereinigung Süd Unterdorf"), "Oberdorf");
    assert.equal(S.distinctTail("Seedorf Nord", "Seedorf Süd"), "Nord");
    assert.equal(S.distinctTail("FC See A", "FC See B"), "A");
    assert.equal(S.distinctTail("Nazionale Alpina", "Selezione Montana"), "");
    assert.equal(S.distinctTail("TC Bärenwil", "TC Bärenwil"), "Bärenwil");
});

test("Live-Farbe nur bei ausreichendem Kontrast", () => {
    const rgb = hex => ({ r: parseInt(hex.slice(1, 3), 16) / 255, g: parseInt(hex.slice(3, 5), 16) / 255, b: parseInt(hex.slice(5, 7), 16) / 255 });
    const green = rgb("#4caf50");
    const dark = rgb("#1b1b1b");
    const light = rgb("#f5f5f5");
    assert.ok(S.contrast(green, light) < 4.5);
    assert.equal(S.readableOn(light, [green, dark]), dark);
    assert.equal(S.readableOn(dark, [green, light]), green);
    assert.ok(Math.abs(S.contrast(rgb("#ffffff"), rgb("#000000")) - 21) < 1e-9);
});
