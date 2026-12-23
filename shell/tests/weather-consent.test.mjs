import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";
import { loadScript } from "./qml-script.mjs";

const qml = readFileSync(new URL("../Services/WeatherService.qml", import.meta.url), "utf8");
const store = loadScript(new URL("../Common/settings/SettingsStore.js", import.meta.url));
const sessionSpec = loadScript(new URL("../Alpe/Common/settings/SharedSessionSpec.js", import.meta.url));

function body(name) {
    const match = qml.match(new RegExp("^    function " + name + "\\([\\s\\S]*?^    \\}", "m"));
    assert.ok(match, name);
    return match[0];
}

function binding(name) {
    const match = qml.match(new RegExp("^    readonly property \\w+ " + name + ": (.+)", "m"));
    assert.ok(match, name);
    return match[1];
}

// Dienst mit gestellter Uhr, ohne Netz: jede Anfrage landet in sent, ips oder cities.
function service(settings = {}) {
    const sent = [];
    const timer = () => ({ running: false, interval: 0, restart() { this.running = true; }, stop() { this.running = false; } });
    const context = vm.createContext({
        Math, isNaN, parseFloat, encodeURIComponent, JSON, Object,
        Date: { now: () => context.now }, now: 1e12,
        SettingsData: { weatherEnabled: true, useAutoLocation: false, weatherIpLocation: false, weatherCoordinates: "", weatherLocation: "", ...settings },
        LocationService: { valid: false, latitude: 0, longitude: 0 },
        ShellBackend: { sendRequest(method, params, callback) { sent.push({ params, callback }); return sent.length; }, cancelRequest() {} },
        WeatherData: { fromOpenMeteo: () => ({ available: true, forecast: [] }), applyExtras() {} },
        I18n: { tr: text => text }, log: { warn() {}, info() {}, debug() {} }, Qt: { callLater(f) { f(); } },
        refCount: 1, location: null, weather: { available: false }, failures: 0, retryDelay: 30000, maxRetryDelay: 1800000,
        lastFetchTime: 0, minFetchInterval: 30000, updateInterval: 900000, lastUpdated: 0, locateTimedOut: false, _locationFromIp: false,
        enabledProviders: ["openmeteo"], primaryProvider: "openmeteo", providerCatalog: [], _backendReady: true, _requestTimeout: 1,
        _weatherSerial: 0, _weatherRequestId: null, _weatherCoords: null, _displayedCoords: null, lastFetchError: "", refreshFailed: false,
        retryTimer: timer(), ipLocationFetcher: { running: false }, cityGeocodeFetcher: { running: false }, lowPriorityCmd: [], fetchCmd: [],
        formatTime() {}, formatForecastDay() {}, readExtras() {}, resolveCityName() {}
    });
    context.root = context;
    for (const name of ["ipLocationAllowed", "placeChosen", "needsLocation", "needsProvider", "hasWeatherForLocation"])
        vm.runInContext(`Object.defineProperty(this, "${name}", { get() { return ${binding(name)}; } })`, context);
    for (const name of ["emptyWeather", "clearWeather", "setLocation", "updateLocation", "hasCoordinates", "matchesLocation", "movedFrom",
        "getLocationFromCoords", "getLocationFromCity", "getGeocodingUrl", "getLocationFromService", "getLocationFromIP", "acceptIpLocation",
        "locationLookupFailed", "restartForPlace", "fetchWeather", "receiveWeather", "cancelFetch", "forceRefresh", "refreshIfDue",
        "handleWeatherSuccess", "retryDelayFor", "handleWeatherFailure"])
        vm.runInContext(body(name), context);
    return { context, sent };
}

const place = { weatherCoordinates: "47,8", weatherLocation: "Beispielort" };

test("Ein neues Profil hat keinen Ort und fragt weder Standort noch Wetter ab", () => {
    assert.equal(sessionSpec.SPEC.weatherLocation.def, "");
    assert.equal(sessionSpec.SPEC.weatherCoordinates.def, "");
    const root = { settingsConfigVersion: 44 };
    store.parse(root, { configVersion: 44 });
    assert.equal(root.useAutoLocation, false);
    assert.equal(root.weatherIpLocation, false);

    const { context, sent } = service();
    context.forceRefresh();
    assert.equal(context.needsLocation, true);
    assert.deepEqual([sent.length, context.ipLocationFetcher.running, context.cityGeocodeFetcher.running, context.failures], [0, false, false, 0]);
});

test("Auch mit dem ausgelieferten Design ist nichts eingeschaltet, was Ort oder Musikangaben hinausgibt", () => {
    const root = { settingsConfigVersion: 44 };
    store.parse(root, JSON.parse(readFileSync(new URL("../../design/kde/settings.json", import.meta.url), "utf8")));
    assert.deepEqual([root.useAutoLocation, root.weatherIpLocation, root.mediaLyricsOnline], [false, false, false]);
    assert.ok(root.mediaLyricsProviders.every(provider => !provider.enabled));
    const { context, sent } = service({ useAutoLocation: root.useAutoLocation, weatherIpLocation: root.weatherIpLocation });
    context.enabledProviders = root.weatherProviders.filter(provider => provider.enabled).map(provider => provider.id);
    assert.equal(context.enabledProviders.length, 2);
    context.forceRefresh();
    assert.deepEqual([sent.length, context.ipLocationFetcher.running, context.cityGeocodeFetcher.running], [0, false, false]);
});

test("Ein gewählter Ort genügt ohne jede Ortung", () => {
    const { context, sent } = service(place);
    context.forceRefresh();
    assert.equal(context.needsLocation, false);
    assert.equal(sent.length, 1);
    assert.deepEqual([sent[0].params.latitude, sent[0].params.longitude], [47, 8]);
    assert.equal(context.ipLocationFetcher.running, false);
});

test("Ohne Zustimmung keine IP-Ortung, auch wenn das System keinen Standort liefert", () => {
    const { context, sent } = service({ useAutoLocation: true });
    context.forceRefresh();
    assert.equal(context.needsLocation, false, "Erst dem Standortdienst Zeit lassen");
    context.locateTimedOut = true;
    context.updateLocation();
    assert.equal(context.ipLocationFetcher.running, false);
    assert.equal(context.needsLocation, true);

    context.SettingsData.weatherIpLocation = true;
    context.updateLocation();
    assert.equal(context.ipLocationFetcher.running, true);
    context.acceptIpLocation(JSON.stringify({ status: "success", lat: 47, lon: 8, city: "Beispielort" }));
    assert.equal(sent.length, 1);
});

test("IP-Ortung zählt nur mit eingeschaltetem automatischem Standort und nur bis zum Widerruf", () => {
    const { context, sent } = service({ ...place, weatherIpLocation: true });
    context.locateTimedOut = true;
    context.getLocationFromIP();
    assert.equal(context.ipLocationFetcher.running, false);
    context.SettingsData.useAutoLocation = true;
    context.SettingsData.weatherIpLocation = false;
    context.acceptIpLocation(JSON.stringify({ lat: 47, lon: 8, city: "Beispielort" }));
    assert.equal(context.location, null);
    assert.equal(sent.length, 0);
});

test("Ohne eingeschalteten Anbieter geht nichts hinaus", () => {
    const { context, sent } = service(place);
    context.enabledProviders = [];
    context.forceRefresh();
    assert.equal(sent.length, 0);
    assert.equal(context.needsProvider, true);
});

test("Keine doppelten Abrufe, und ein frischer Stand bleibt stehen", () => {
    const { context, sent } = service(place);
    context.refreshIfDue();
    context.refreshIfDue();
    context.forceRefresh();
    assert.equal(sent.length, 1);
    sent[0].callback({ result: { forecast: {} } });
    assert.equal(context.lastUpdated, context.now);
    context.now += 5 * 60000;
    context.refreshIfDue();
    assert.equal(sent.length, 1);
    context.now += 10 * 60000;
    context.refreshIfDue();
    assert.equal(sent.length, 2);
});

test("Nach Fehlern wachsen die Abstände bis zur Obergrenze, und der letzte Stand bleibt", () => {
    const { context, sent } = service(place);
    context.forceRefresh();
    sent.at(-1).callback({ result: { forecast: {} } });
    const shown = context.weather;
    const waits = [];
    for (let i = 0; i < 9; i++) {
        context.now += 3600e3;
        context.fetchWeather();
        sent.at(-1).callback({ error: "timeout" });
        waits.push(context.retryTimer.interval / 1000);
        const before = sent.length;
        context.refreshIfDue();
        assert.equal(sent.length, before, "Der selbsttätige Abruf umgeht den Abstand nicht");
    }
    assert.deepEqual(waits, [30, 60, 120, 240, 480, 960, 1800, 1800, 1800]);
    assert.equal(context.weather, shown);
    assert.equal(context.refreshFailed, true);
    context.forceRefresh();
    sent.at(-1).callback({ result: { forecast: {} } });
    assert.deepEqual([context.failures, context.refreshFailed, context.retryTimer.running], [0, false, false]);
});

test("Kommt das Netz kurz nach einem Fehlschlag zurück, wird der Abruf aufgeschoben statt vergessen", () => {
    const { context, sent } = service(place);
    context.forceRefresh();
    sent.at(-1).callback({ error: "timeout" });
    // Rückkehr des Netzes nach 13 s: Der Zeitgeber läuft 5 s später ab, noch innerhalb der Mindestpause.
    context.now += 18000;
    context.retryTimer.stop();
    context.fetchWeather();
    assert.equal(sent.length, 1);
    assert.deepEqual([context.retryTimer.running, context.retryTimer.interval], [true, 12000]);
    context.now += context.retryTimer.interval;
    context.retryTimer.stop();
    context.fetchWeather();
    assert.equal(sent.length, 2);
    sent.at(-1).callback({ result: { forecast: {} } });
    context.now += 1000;
    context.fetchWeather();
    assert.deepEqual([sent.length, context.retryTimer.running], [2, false], "Ohne Fehlschlag wird nichts aufgeschoben");
});

test("Eine gescheiterte Ortung zählt einmal", () => {
    const { context } = service({ useAutoLocation: true, weatherIpLocation: true });
    context.acceptIpLocation("");
    context.locationLookupFailed();
    assert.equal(context.failures, 1);
});

test("Leere Wetterdaten enthalten keine erfundenen Werte", () => {
    const { context } = service();
    const empty = context.emptyWeather();
    for (const key of ["temp", "tempF", "feelsLike", "feelsLikeF", "wCode", "humidity", "wind", "uv", "pressure", "precipitationProbability"])
        assert.equal(empty[key], null, key);
});
