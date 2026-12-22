import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";
import { loadScript } from "./qml-script.mjs";

const visuals = loadScript(new URL("../Alpe/Dash/Weather/WeatherVisuals.js", import.meta.url));
const date = new Date(2026, 11, 16, 12);
const today = { rawSunrise: "2026-12-16T08:10", rawSunset: "2026-12-16T16:41" };
const yesterday = { rawSunrise: "2026-12-15T08:09", rawSunset: "2026-12-15T16:40" };

test("Der Tageskopf behält Anbieter und Ort auch bei gekürzter Anzeige", () => {
    assert.equal(visuals.dailyTitle("Täglich", null), "Täglich");
    assert.equal(visuals.dailyTitle("Täglich", {place: "Beispielort"}), "Täglich");
    assert.equal(visuals.dailyTitle("Täglich", {name: "Quelle"}), "Täglich · Quelle");
    assert.equal(visuals.dailyTitle("Täglich", {name: "Quelle", place: "Beispielort"}), "Täglich · Quelle, Beispielort");
});

test("Die aktive Spalte gewinnt Rand, ohne der Kurve den Platz für die Punkte zu nehmen", () => {
    assert.equal(visuals.chartMargin(60, 3, 4, 12), 12);
    assert.equal(visuals.chartMargin(38, 3, 4, 12), 7);
    assert.equal(visuals.chartMargin(37, 3, 4, 12), 6);
    assert.equal(visuals.chartMargin(4, 3, 4, 12), 4);
    for (const radius of [2, 3, 4]) {
        for (let room = 8 + 8 * radius; room < 100; room += 0.5) {
            const margin = visuals.chartMargin(room, radius, 4, 12);
            assert.ok(margin >= 4 && margin <= 12);
            assert.ok(room - 2 * margin >= 8 * radius);
        }
    }
});

test("Der Sonnenbogen übernimmt das Zeitpaar der Hauptkarte für denselben Tag", () => {
    const times = visuals.sunTimesForDay({ available: true, ...today,
        forecast: [{ ...today, rawSunrise: "2026-12-16T07:00" }] }, date);
    assert.equal(times.sunrise.getTime(), new Date(2026, 11, 16, 8, 10).getTime());
    assert.equal(times.sunset.getTime(), new Date(2026, 11, 16, 16, 41).getTime());
});

test("Nach dem Tageswechsel zählt das Paar des neuen Tages", () => {
    const times = visuals.sunTimesForDay({ available: true, ...yesterday, forecast: [yesterday, today] }, date);
    assert.equal(times.sunrise.getTime(), new Date(today.rawSunrise).getTime());
    assert.equal(times.sunset.getTime(), new Date(today.rawSunset).getTime());
});

test("Die Anzeige behält die Ortszeit und der Bogen den richtigen Zeitpunkt", () => {
    const now = new Date("2026-12-15T23:30Z");
    const times = visuals.sunTimesForDay({ available: true, utcOffsetSeconds: 7200, ...today }, now);
    assert.equal(times.rawSunrise, today.rawSunrise);
    assert.equal(times.rawSunset, today.rawSunset);
    assert.equal(times.sunrise.toISOString(), "2026-12-16T06:10:00.000Z");
    assert.equal(times.sunset.toISOString(), "2026-12-16T14:41:00.000Z");
});

test("Fehlende, ungültige oder fremde Paare lassen die lokale Sonnenberechnung zu", () => {
    for (const entry of [yesterday, {}, { rawSunrise: today.rawSunrise },
        { ...today, rawSunset: "ungültig" }, { ...today, rawSunset: today.rawSunrise },
        { ...today, rawSunrise: 12 }, { ...today, rawSunrise: "2026-12-16T99:77" },
        { ...today, rawSunrise: yesterday.rawSunrise },
        { rawSunrise: today.rawSunset, rawSunset: today.rawSunrise }])
        assert.equal(visuals.sunTimesForDay({ available: true, ...entry }, date), null);
    assert.equal(visuals.sunTimesForDay({ available: false, ...today }, date), null);
    assert.equal(visuals.sunTimesForDay(null, date), null);
});

test("Die Prognose zeigt den gerundeten Wert der gewählten Einheit oder eine Lücke", () => {
    for (const key of ["temp", "tempMin", "tempMax", "feelsLike"]) {
        const entry = { [key]: 6, [key + "F"]: 44 };
        assert.equal(visuals.forecastTemperature(entry, key, false), "6°");
        assert.equal(visuals.forecastTemperature(entry, key, true), "44°");
        assert.equal(visuals.forecastTemperature({ [key]: 0 }, key, false), "0°");
        assert.equal(visuals.forecastTemperature({ [key + "F"]: 0 }, key, true), "0°");
        assert.equal(visuals.forecastTemperature({ [key]: null }, key, false), "--");
        assert.equal(visuals.forecastTemperature({}, key, true), "--");
    }
});

test("Um Mitternacht wechseln Stunde, Tag und Sonnenpaar gemeinsam nach Ortszeit", () => {
    const weather = {
        available: true, ...yesterday, currentHourIndex: 0,
        forecast: [{ rawDate: "2026-12-15", ...yesterday }, { rawDate: "2026-12-16", ...today }],
        hourlyForecast: [{ rawTime: "2026-12-15T23:00" }, { rawTime: "2026-12-16T00:00" }]
    };
    for (const offset of [0, 3600, 20700, -12600]) {
        weather.utcOffsetSeconds = offset;
        const midnight = Date.parse("2026-12-16T00:00Z") - offset * 1000;
        for (const [delta, index, pair] of [[-1, 0, yesterday], [0, 1, today]]) {
            const now = new Date(midnight + delta);
            assert.equal(visuals.forecastIndex(weather, now, true), index);
            assert.equal(visuals.forecastIndex(weather, now, false), index);
            const sun = visuals.sunTimesForDay(weather, now, () => assert.fail("Anbieterpaar vorhanden"));
            assert.equal(sun.rawSunrise, pair.rawSunrise);
            assert.equal(sun.rawSunset, pair.rawSunset);
        }
        assert.equal(visuals.forecastIndex(weather, new Date(midnight + 3600000), false), -1);
        assert.equal(visuals.forecastIndex(weather, new Date(midnight + 86400000), true), -1);
    }
});

test("Ein Ersatzpaar muss zum Ortstag gehören und behält die absoluten Zeitpunkte", () => {
    const weather = { available: true, utcOffsetSeconds: 20700, ...yesterday };
    const now = new Date("2026-12-15T18:15:00Z");
    const sunrise = new Date("2026-12-16T02:25:00Z");
    const sunset = new Date("2026-12-16T10:56:00Z");
    const times = visuals.sunTimesForDay(weather, now, noon => {
        assert.equal(noon.toISOString(), "2026-12-16T06:15:00.000Z");
        return { sunrise, sunset };
    });
    assert.equal(times.sunrise.getTime(), sunrise.getTime());
    assert.equal(times.sunset.getTime(), sunset.getTime());
    assert.equal(times.rawSunrise.slice(0, 16), today.rawSunrise);
    assert.equal(times.rawSunset.slice(0, 16), today.rawSunset);
    for (const invalid of [null, { sunrise }, { sunrise: sunset, sunset: sunrise },
        { sunrise: new Date(NaN), sunset }, { sunrise: new Date("2026-12-15T02:25Z"), sunset }])
        assert.equal(visuals.sunTimesForDay(weather, now, () => invalid), null);
});

test("In einer schmalen Wetterspalte bleibt das Symbol über der vollständigen Temperatur", () => {
    const grid = loadScript(new URL("../Common/GridLayout.js", import.meta.url));
    // Gemessene Höhe von Wert und Nebenzeilen bei 200 %, einschliesslich «Gefühlt» in zwei Reihen.
    for (const [h, details, expected] of [[1, 52, 24], [2, 147, 32], [2, 156, 24]]) {
        const cards = [{ id: "weather", col: 3, row: 0, w: 1, h }];
        for (let width = 480; width <= 521; ++width) {
            const cell = grid.packCards(cards, [0], 6, width, 8, 96, false).slots[0];
            const icon = visuals.stackedIcon(cell.w - 16, cell.h - 16, details, 4, 32);
            assert.equal(icon.size, expected);
            assert.equal(icon.box, icon.size);
            assert.ok(icon.box <= cell.w - 16);
            assert.ok(icon.box + 4 + details <= cell.h - 16);
        }
        assert.deepEqual(cards, [{ id: "weather", col: 3, row: 0, w: 1, h }]);
    }
    assert.equal(visuals.stackedIcon(16, 80, 40, 4, 32).size, 16);
    assert.equal(visuals.stackedIcon(70, 80, 80, 4, 32).size, 0);
    const wide = visuals.stackedIcon(120, 176, 80, 4, 0);
    assert.equal(wide.box, 60);
    assert.equal(wide.size, 33);
});

test("Ohne UTC-Versatz gilt die Beobachtung am Ort, auch wenn diese Prognosestunde fehlt", () => {
    const now = new Date("2027-01-01T01:15:00Z");
    const weather = {
        available: true, rawCurrentTime: "2026-12-31T17:15", utcOffsetSeconds: null,
        forecast: [{ rawDate: "2026-12-31", precipitationProbability: 85 }, { rawDate: "2027-01-01", precipitationProbability: 0 }],
        hourlyForecast: ["2026-12-31T16:00", "2026-12-31T18:00", "2027-01-01T01:00"].map(rawTime => ({ rawTime }))
    };
    assert.equal(visuals.forecastIndex(weather, now, true), 0);
    assert.equal(visuals.forecastIndex(weather, now, false), -1);
    assert.equal(visuals.dayPrecipitation(weather, now), 85);
    weather.utcOffsetSeconds = 0;
    assert.equal(visuals.forecastIndex(weather, now, true), 1);
    assert.equal(visuals.forecastIndex(weather, now, false), 2);
    assert.equal(visuals.dayPrecipitation(weather, now), 0);
    assert.equal(visuals.dayPrecipitation(weather, new Date("2027-01-02T00:00Z")), null);
    weather.utcOffsetSeconds = null;
    weather.rawCurrentTime = "";
    assert.equal(visuals.forecastIndex(weather, now, true), -1);
    assert.equal(visuals.forecastIndex({ ...weather, currentHourIndex: 1 }, now, false), 1);
});

test("Eine Lücke hält den Ausschnitt bei der Nachbarstunde, ohne sie als aktuell zu markieren", () => {
    const times = ["00", "12", "13", "15", "16"].map(hour => ({ rawTime: "2026-12-31T" + hour + ":00" }));
    const weather = { available: true, hourlyForecast: times, utcOffsetSeconds: -12600 };
    const instant = new Date("2026-12-31T17:30:00Z");
    const key = visuals.forecastKey(weather, instant, false);
    assert.equal(key, "2026-12-31T14");
    assert.equal(visuals.forecastIndex(weather, instant, false), -1);
    assert.equal(visuals.pageFor(times, false, key), 2);
    assert.equal(visuals.pageFor(times, false, "2026-12-31T15"), 3);
    assert.equal(visuals.pageFor(times.slice(2), false, "2026-12-31T15"), 1);
    assert.equal(visuals.pageFor([], false, key), 0);
});

test("Zeitangaben zur Sommerumstellung bleiben in der gelieferten Ortszeit", () => {
    for (const [time, h, m] of [["02:00", 2, 0], ["02:45", 2, 45], ["00:00", 0, 0], ["23:59", 23, 59]]) {
        const local = visuals.clockTime("2027-03-28T" + time);
        assert.equal(local.getHours(), h);
        assert.equal(local.getMinutes(), m);
    }
    for (const invalid of ["", "2027-03-28T27:00", "2027-03-28T22:60"])
        assert.equal(visuals.clockTime(invalid), null);
});

test("Die zweite Ortsstunde im Herbst bleibt nach frischen Daten erreichbar", () => {
    const hours = [0, 1, 2, 2, 3].map(h => ({ rawTime: "2026-10-25T0" + h + ":00" }));
    const page = visuals.rememberPage(hours, false, 3);
    assert.equal(page.occurrence, 1);
    assert.equal(visuals.pageFor(hours, false, page.key, page.occurrence), 3);
    assert.equal(visuals.pageFor(hours.slice(1), false, page.key, page.occurrence), 2);
    assert.equal(visuals.pageFor(hours.slice(3), false, page.key, page.occurrence), 0);
});

test("Die Kurve verwendet die gerundeten Werte der Anzeige in der gewählten Einheit", () => {
    const entries = [5.6, 6.4, null, 0].map(t => ({
        temp: t == null ? null : Math.round(t), tempF: t == null ? null : Math.round(t * 1.8 + 32),
        tempMin: t == null ? null : 0, tempMinF: t == null ? null : Math.round((t - 6) * 1.8 + 32)
    }));
    for (const key of ["temp", "tempMin"]) {
        for (const fahrenheit of [false, true]) {
            const values = entries.map(entry => visuals.forecastValue(entry, key, fahrenheit));
            values.forEach((v, i) => assert.equal(visuals.forecastTemperature(entries[i], key, fahrenheit),
                v == null ? "--" : v + "°"));
            assert.equal(values[2], null);
            assert.equal(values[0] !== values[1], fahrenheit);
        }
    }
});

test("Ortsstunden und Tage behalten ihre Abstände unabhängig von der Rechnerzone", () => {
    const positions = ["2027-03-28T01:00", "2027-03-28T02:00", "2027-03-28T04:00"]
        .map(rawTime => visuals.periodNumber({ rawTime }, false));
    assert.equal(positions[1] - positions[0], 1);
    assert.equal(positions[2] - positions[1], 2);
    const day = rawDate => visuals.periodNumber({ rawDate }, true);
    assert.equal(day("2027-01-01") - day("2026-12-31"), 1);
    assert.equal(day("2027-01-05") - day("2027-01-03"), 2);
    assert.equal(visuals.periodNumber({}, false), null);
    assert.equal(visuals.periodNumber({ rawDate: "?" }, true), null);
});

test("Bei fehlendem Versatz gilt der Sonnentag der Beobachtung ohne erfundene UTC-Zeit", () => {
    const now = new Date("2027-01-01T01:15Z");
    const weather = { available: true, rawCurrentTime: "2026-12-31T17:15", utcOffsetSeconds: null, forecast: [
        { rawSunrise: "2026-12-31T08:00", rawSunset: "2026-12-31T16:13" },
        { rawSunrise: "2027-01-01T08:04", rawSunset: "2027-01-01T16:19" }
    ] };
    const noEstimate = () => assert.fail("Kein lokaler Ersatz ohne bekannten Versatz");
    const times = visuals.sunTimesForDay(weather, now, noEstimate);
    assert.equal(times.rawSunrise, weather.forecast[0].rawSunrise);
    assert.equal(times.rawSunset, weather.forecast[0].rawSunset);
    assert.equal(times.sunrise, null);
    assert.equal(times.sunset, null);
    weather.utcOffsetSeconds = 0;
    const next = visuals.sunTimesForDay(weather, now, noEstimate);
    assert.equal(next.sunrise.toISOString(), "2027-01-01T08:04:00.000Z");
    weather.utcOffsetSeconds = null;
    delete weather.utcOffsetSeconds;
    assert.equal(visuals.sunTimesForDay(weather, now, noEstimate).rawSunrise, weather.forecast[0].rawSunrise);
    weather.hourlyForecast = [{ rawTime: "2026-12-31T17:00" }];
    weather.currentHourIndex = 0;
    weather.rawCurrentTime = "";
    assert.equal(visuals.sunTimesForDay(weather, now, noEstimate).rawSunrise, weather.forecast[0].rawSunrise);
    weather.hourlyForecast = [];
    weather.utcOffsetSeconds = null;
    weather.rawCurrentTime = "2026-12-31T17:15";
    weather.forecast[0].rawSunset = "";
    assert.equal(visuals.sunTimesForDay(weather, now, noEstimate), null);
    weather.rawCurrentTime = "";
    assert.equal(visuals.sunTimesForDay(weather, now, noEstimate), null);
});

test("Ohne sichtbaren Stundenschlüssel bleibt die Messreihe ungelesen", () => {
    let reads = 0;
    const entries = [{ get rawTime() { ++reads; return "2026-12-31T17:00"; } }];
    assert.equal(visuals.indexForKey(entries, false, ""), -1);
    assert.equal(reads, 0);
    assert.equal(visuals.indexForKey(entries, false, "2026-12-31T17"), 0);
    assert.equal(reads, 1);
    assert.equal(visuals.indexForKey(entries, false, "2026-12-31T18"), -1);
});

test("Eine pausierte Prognose behält beim Blättern und bei Heute die gewählte Seite", () => {
    const qml = readFileSync(new URL("../Alpe/Dash/Weather/WeatherForecastWidget.qml", import.meta.url), "utf8");
    const methods = qml.match(/^    function (?:step|resetPage)\(\w*\) \{.*?^    \}/gms);
    const clicks = [...qml.matchAll(/^\s*onClicked:\s*(root\.(?:step|resetPage)\(.*?\))/gm)].map(m => m[1]);
    assert.equal(clicks.length, 3);
    const forecasts = Array.from({ length: 12 }, (_, hour) => ({
        rawTime: "2027-07-22T" + String(hour).padStart(2, "0") + ":00"
    }));
    const state = { Visuals: visuals, forecastLoader: { active: true }, forecasts, daily: false,
        enabled: true, start: 5, maxStart: 9, manualPage: null };
    state.root = state;
    vm.createContext(state);
    vm.runInContext(methods.join("\n"), state);
    const choose = i => vm.runInContext(clicks[i], state);
    choose(0);
    assert.equal(state.manualPage.key, "2027-07-22T04");
    choose(2);
    assert.equal(state.manualPage.key, "2027-07-22T06");
    choose(1);
    assert.equal(state.manualPage, null);
    const page = visuals.rememberPage(forecasts, false, 5);
    state.manualPage = page;
    state.forecasts = new Proxy(forecasts, { get: () => assert.fail("Verdeckte Zeitreihe gelesen") });
    for (const [active, enabled] of [[false, true], [true, false], [false, false]]) {
        state.forecastLoader.active = active;
        state.enabled = enabled;
        for (const start of [0, 5]) {
            state.start = start;
            for (const index of [2, 0, 1]) {
                choose(index);
                assert.equal(state.manualPage, page);
            }
        }
    }
});

test("Niederschlagsmengen bleiben pro Tag zusammen und passen sich auch ohne neue Wetterdaten der Schrift an", () => {
    const qml = readFileSync(new URL("../Alpe/Dash/Weather/WeatherForecastChart.qml", import.meta.url), "utf8");
    const width = qml.match(/property real amountWidth: (.+)/)[1];
    const rows = qml.match(/property int amountRows: (\{.*?\n    \})/s)[1];
    const label = qml.match(/text: (root\.amountRows .+)/)[1];
    let weight = 400;
    let tracked = false;
    const metrics = {
        get font() { tracked = true; return { weight }; },
        advanceWidth(t) {
            if (t === "200–400 mm")
                return 80.17;
            return weight === 900 ? 88.06 : 76;
        }
    };
    function layout(columnWidth, amounts) {
        const state = vm.createContext({ columnWidth, amounts, hasAmounts: amounts.some(v => v !== null),
            Theme: { spacingXXS: 2, spacingXS: 4 }, minimumMetrics: metrics });
        state.amountWidth = vm.runInContext(width, state);
        return vm.runInContext("(() => " + rows + ")()", state);
    }
    assert.equal(layout(88, [null, null]), 0);
    assert.equal(layout(88, ["200–400 mm", null]), 1);
    assert.equal(layout(88, [null, "200–1000 mm"]), 1);
    assert.ok(tracked);
    weight = 900;
    assert.equal(layout(88, ["200–400 mm", "200–1000 mm"]), 2);
    assert.equal(layout(96, ["200–1000 mm"]), 1);
    const lines = (amountRows, rangeText) => vm.runInNewContext(label, { root: { amountRows }, rangeText });
    assert.equal(lines(2, "200–1000 mm"), "200–1000\nmm");
    assert.equal(lines(2, ""), "");
    assert.equal(lines(1, "0 mm"), "0 mm");
    // Die deutsche Anzeige benötigt 23 bzw. 31 px für eine volle Zeile.
    // Das gilt auch beim Abstand zwischen Tiefstwert und Niederschlag.
    const full = qml.match(/property real fullRowHeight: (.+)/)[1];
    for (const [size, height] of [[18, 23], [24, 31]]) {
        const Theme = { fontSizeSmall: size, spacingXS: 4 };
        assert.ok(vm.runInNewContext(full, { Theme }) >= height);
    }
});

test("Der Regenumbruch rechnet mit vier Zeilen, bevor er eine zusätzliche anfordert", () => {
    const qml = readFileSync(new URL("../Alpe/Dash/Weather/WeatherForecastChart.qml", import.meta.url), "utf8");
    const compact = qml.match(/function needsCompactLayout\(rows\) \{[\s\S]*?\n    \}/)[0];
    const size = qml.match(/id: minimumMetrics[\s\S]*?font\.pixelSize: (.+)/)[1];
    const Theme = { spacingM: 12, iconSize: 24, fontSizeSmall: 11 };
    const root = vm.createContext({ Theme, fullRowHeight: 15, height: 150 });
    vm.runInContext(compact, root);
    const minimum = () => vm.runInNewContext(size, { root, Theme });
    assert.equal(root.needsCompactLayout(4), false);
    assert.equal(root.needsCompactLayout(5), true);
    assert.equal(minimum(), 11);
    root.height = 147;
    assert.equal(minimum(), 12);
    root.height = 304;
    Theme.fontSizeSmall = 9;
    assert.equal(minimum(), 9);
    Theme.fontSizeSmall = 24;
    assert.equal(minimum(), 12);
});
