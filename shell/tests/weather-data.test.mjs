import assert from "node:assert/strict";
import test from "node:test";
import { readFileSync } from "node:fs";
import vm from "node:vm";
import { loadScript } from "./qml-script.mjs";

const weatherData = loadScript(new URL("../Common/WeatherData.js", import.meta.url));

const labels = {
    formatTime: iso => iso ? iso.slice(11, 16) : "--",
    formatDay: iso => iso,
    city: "Bern",
    country: "Switzerland"
};

function hours(day, count) {
    return Array.from({ length: count }, (_, h) => `${day}T${String(h).padStart(2, "0")}:00`);
}

function openMeteo() {
    return {
        utc_offset_seconds: 3600,
        current: { time: "2026-11-02T14:15", temperature_2m: 7.6, apparent_temperature: 5.2, relative_humidity_2m: 81, is_day: 1, weather_code: 3, surface_pressure: 961.4, wind_speed_10m: 10.4, wind_direction_10m: 40 },
        hourly: {
            time: hours("2026-11-02", 24).concat(hours("2026-11-03", 24)),
            temperature_2m: Array(48).fill(6),
            uv_index: Array(48).fill(null).fill(1.5, 14, 15)
        },
        daily: {
            time: ["2026-11-02", "2026-11-03"],
            sunrise: ["2026-11-02T07:10", "2026-11-03T07:12"],
            sunset: ["2026-11-02T17:07", "2026-11-03T17:05"],
            temperature_2m_max: [8.4, 9.6],
            temperature_2m_min: [3.6, 2.4],
            weather_code: [3, 61],
            precipitation_probability_max: [5, 70]
        }
    };
}

test("fromOpenMeteo rejects a response without current, hourly or daily data", () => {
    for (const key of ["current", "hourly", "daily"]) {
        const data = openMeteo();
        delete data[key];
        assert.throws(() => weatherData.fromOpenMeteo(data, labels));
    }
});

test("fromOpenMeteo reads the current hour's hourly-only values", () => {
    const weather = weatherData.fromOpenMeteo(openMeteo(), labels);
    assert.equal(weather.currentHourIndex, 14);
    assert.equal(weather.uv, 1.5);
    assert.equal(weather.dewPoint, null);
    assert.equal(weather.temp, 8);
    assert.equal(weather.tempF, 46);
});

test("fromOpenMeteo marks each hour as day or night by that day's sun times", () => {
    const hourly = weatherData.fromOpenMeteo(openMeteo(), labels).hourlyForecast;
    assert.deepEqual([6, 8, 17, 18, 31, 32].map(i => hourly[i].isDay), [false, true, true, false, false, true]);
});

test("fromOpenMeteo converts the daily range to both units", () => {
    const day = weatherData.fromOpenMeteo(openMeteo(), labels).forecast[1];
    assert.deepEqual([day.tempMin, day.tempMax, day.tempMinF, day.tempMaxF, day.wCode], [2, 10, 36, 49, 61]);
});

test("Gefühlte null Grad bleiben bei den aktuellen Werten und in der Stundenvorhersage erhalten", () => {
    const data = openMeteo();
    data.current.apparent_temperature = 0;
    data.hourly.apparent_temperature = [0, null];
    const weather = weatherData.fromOpenMeteo(data, labels);
    const [zero, missing, absent] = weather.hourlyForecast;
    assert.deepEqual([weather.feelsLike, weather.feelsLikeF, zero.feelsLike, zero.feelsLikeF], [0, 32, 0, 32]);
    assert.deepEqual([missing.feelsLike, missing.feelsLikeF, absent.feelsLike], [6, 43, 6]);

    data.current.apparent_temperature = null;
    const fallback = weatherData.fromOpenMeteo(data, labels);
    assert.equal(fallback.feelsLike, fallback.temp);
    assert.equal(fallback.feelsLikeF, fallback.tempF);
});

test("Eine Teilantwort behält die Messlücken und ihre übrigen Werte", () => {
    for (const value of [undefined, null, NaN, Infinity, "", false]) {
        const data = openMeteo();
        data.current = { time: data.current.time, temperature_2m: value, weather_code: value, wind_speed_10m: 0 };
        data.hourly.temperature_2m = [value];
        data.hourly.weather_code = [value];
        data.daily.temperature_2m_max = [value];
        data.daily.weather_code = [value];

        const weather = weatherData.fromOpenMeteo(data, labels);
        assert.equal(weather.available, true);
        assert.equal(weather.wind, 0);
        assert.equal(weather.uv, 1.5);
        for (const part of [weather, weather.hourlyForecast[0], weather.hourlyForecast[1]]) {
            assert.deepEqual([part.temp, part.tempF, part.feelsLike, part.feelsLikeF, part.wCode],
                [null, null, null, null, null]);
        }
        const day = weather.forecast[0];
        assert.deepEqual([day.tempMax, day.tempMaxF, day.wCode, day.tempMin, day.tempMinF], [null, null, null, 4, 38]);
    }
});

test("Temperatur, gefühlte Temperatur und Code dürfen einzeln fehlen oder null sein", () => {
    const data = openMeteo();
    data.current = { temperature_2m: 0, weather_code: 0 };
    data.hourly.temperature_2m = [null, 0, 6.4];
    data.hourly.apparent_temperature = [0, null, 5.4];
    data.hourly.weather_code = [0, null, 3];
    data.daily.temperature_2m_min = [0, null];
    data.daily.temperature_2m_max = [6.4, 0];
    data.daily.weather_code = [0, null];

    const weather = weatherData.fromOpenMeteo(data, labels);
    const [first, second, third] = weather.hourlyForecast;
    const [today, tomorrow] = weather.forecast;
    const values = part => [part.temp, part.tempF, part.feelsLike, part.feelsLikeF, part.wCode];
    assert.deepEqual(values(weather), [0, 32, 0, 32, 0]);
    assert.deepEqual(values(first), [null, null, 0, 32, 0]);
    assert.deepEqual(values(second), [0, 32, 0, 32, null]);
    assert.deepEqual(values(third), [6, 44, 5, 42, 3]);
    assert.deepEqual([today.tempMin, today.tempMinF, today.tempMaxF, today.wCode], [0, 32, 44, 0]);
    assert.deepEqual([tomorrow.tempMin, tomorrow.tempMinF, tomorrow.tempMaxF, tomorrow.wCode], [null, null, 32, null]);
});

test("Die Beobachtungszeit bleibt bei einer Lücke und fehlendem UTC-Versatz erhalten", () => {
    const data = openMeteo();
    delete data.utc_offset_seconds;
    data.hourly.time.splice(14, 1);
    const result = weatherData.fromOpenMeteo(data, labels);
    assert.equal(result.currentHourIndex, null);
    assert.equal(result.rawCurrentTime, data.current.time);
    assert.equal(result.utcOffsetSeconds, null);
    data.utc_offset_seconds = 0;
    assert.equal(weatherData.fromOpenMeteo(data, labels).utcOffsetSeconds, 0);
});

test("Eine am Rechner übersprungene Stunde bleibt am Wetterort erhalten", () => {
    const data = openMeteo();
    const stamp = time => "2027-03-28T" + time;
    data.daily = { time: ["2027-03-28"], sunrise: [stamp("02:37")], sunset: [stamp("14:48")] };
    data.hourly.time = ["01:45", "02:36", "02:37", "02:59", "03:00", "14:47", "14:48"].map(stamp);
    const result = weatherData.fromOpenMeteo(data, labels);
    assert.deepEqual(Array.from(result.hourlyForecast, row => row.isDay),
        [false, false, true, true, true, true, false]);
    data.hourly.is_day = [1, 0, 0];
    assert.deepEqual(Array.from(weatherData.fromOpenMeteo(data, labels).hourlyForecast, row => row.isDay),
        [true, false, false, true, true, true, false]);
    data.daily.sunrise = [];
    assert.ok(weatherData.fromOpenMeteo(data, labels).hourlyForecast.slice(3).every(row => !row.isDay));
});

test("Sonnenzeit und Stundenbeschriftung verwenden die gelieferte Ortsuhr", () => {
    const qml = readFileSync(new URL("../Services/WeatherService.qml", import.meta.url), "utf8");
    const method = qml.match(/^    function formatTime\(isoString\) \{[\s\S]*?^    }/m);
    assert.ok(method);
    const context = vm.createContext({ SettingsData: { use24HourClock: true }, Qt: { locale: () => "de-CH" } });
    // Nur die Qt-Ausgabe ersetzen. Die Datumsrechnung selbst läuft in der jeweiligen Rechnerzone.
    vm.runInContext("Date.prototype.toLocaleTimeString = function(locale, format) {"
        + "return [this.getHours(), this.getMinutes(), format]; };" + method[0], context);
    for (const time of ["00:00", "01:59", "02:00", "02:37", "02:59", "03:01", "14:48", "23:59"]) {
        const hm = time.split(":").map(Number);
        for (const end of ["", ":02", ":02.003"])
            assert.deepEqual([...context.formatTime("2027-03-28T" + time + end)], [...hm, "HH:mm"]);
    }
    context.SettingsData.use24HourClock = false;
    assert.deepEqual([...context.formatTime("2027-03-28T02:37")], [2, 37, "h:mm AP"]);
    for (const iso of ["2027-03-28T02:37:00Z", "2027-03-28T02:37-05:30"]) {
        const instant = new Date(iso);
        assert.deepEqual([...context.formatTime(iso)], [instant.getHours(), instant.getMinutes(), "h:mm AP"]);
    }
    assert.equal(context.formatTime(null), "--");
});

test("Die Wetterleiste unterscheidet den leeren Start vom gemeldeten Klarwetter", () => {
    const qml = readFileSync(new URL("../Services/WeatherService.qml", import.meta.url), "utf8");
    const method = name => {
        const start = qml.indexOf("    function " + name + "(");
        const end = qml.indexOf("\n    }", start);
        assert.ok(start > 0 && end > start, name);
        return qml.slice(start, end + 6);
    };
    const icons = qml.match(/^    property var weatherIcons: (.*?^        \}\))/ms);
    const night = qml.match(/^    readonly property var nightWeatherIcons: (.*?^    \}\))/ms);
    assert.ok(icons && night);
    const context = vm.createContext({ SettingsData: { useFahrenheit: false } });
    vm.runInContext([
        "const weatherIcons = " + icons[1] + ";",
        "const nightWeatherIcons = " + night[1] + ";",
        ...["emptyWeather", "clearWeather", "getWeatherIcon", "currentTempText"].map(method),
        "const root = this; weather = emptyWeather();"
    ].join("\n"), context);
    const shown = () => [context.getWeatherIcon(context.weather.wCode), context.currentTempText()];
    assert.deepEqual(shown(), ["cloud_off", "--°"]);
    const data = openMeteo();
    for (const [code, day, symbol] of [[0, 1, "clear_day"], [0, 0, "clear_night"], [null, 1, "cloud_off"]]) {
        Object.assign(data.current, { weather_code: code, is_day: day, temperature_2m: 0 });
        context.weather = weatherData.fromOpenMeteo(data, labels);
        assert.deepEqual(shown(), [symbol, "0°"]);
        context.clearWeather();
        assert.deepEqual(shown(), ["cloud_off", "--°"]);
    }
});
