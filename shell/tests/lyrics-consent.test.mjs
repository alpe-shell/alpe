import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";
import { loadScript } from "./qml-script.mjs";

const read = path => readFileSync(new URL(path, import.meta.url), "utf8");
const store = loadScript(new URL("../Common/settings/SettingsStore.js", import.meta.url));
const SPEC = loadScript(new URL("../Common/settings/SettingsSpec.js", import.meta.url)).SPEC;
const lookups = loadScript(new URL("../Common/LyricLookups.js", import.meta.url));

const VERSION = 44;
const plain = value => JSON.parse(JSON.stringify(value));

function load(json) {
    const root = { settingsConfigVersion: VERSION };
    store.parse(root, Object.assign({ configVersion: VERSION }, json));
    return root;
}

function save(root, before = {}) {
    return plain(store.toJson(root, new Set(Object.keys(before))));
}

const chosen = (...ids) => plain(SPEC.mediaLyricsProviders.def).map(({ id }) => ({ id, enabled: ids.includes(id) }));

test("Ein neues Profil fragt keinen einzigen Anbieter", () => {
    const root = load({});
    assert.equal(root.mediaLyricsOnline, false);
    assert.equal(root.mediaLyricsProviders.length, 6);
    assert.ok(root.mediaLyricsProviders.every(provider => provider.enabled === false));
    assert.equal(root.weatherIpLocation, false);
});

test("Eine früher gespeicherte Anbieterwahl gilt weiter und bleibt nach dem Speichern erhalten", () => {
    const file = { mediaLyricsProviders: chosen("lrclib") };
    const root = load(file);
    assert.equal(root.mediaLyricsOnline, true);
    assert.deepEqual(plain(root.mediaLyricsProviders), file.mediaLyricsProviders);
    const saved = save(root, file);
    assert.equal(saved.mediaLyricsOnline, true);
    assert.equal(load(saved).mediaLyricsOnline, true);
});

test("Eine gespeicherte Liste ohne Anbieter ist keine Zustimmung", () => {
    assert.equal(load({ mediaLyricsProviders: chosen() }).mediaLyricsOnline, false);
});

test("Ein ausgeschalteter Hauptschalter bleibt aus, auch wenn darunter Anbieter gewählt sind", () => {
    const file = { mediaLyricsProviders: chosen("lrclib", "kugou") };
    const root = load(file);
    root.mediaLyricsOnline = false;
    const saved = save(root, file);
    assert.equal(saved.mediaLyricsOnline, false);
    assert.equal(load(saved).mediaLyricsOnline, false);

    // Ohne vorherige Datei: Anbieter wählen, ohne die Suche einzuschalten.
    const fresh = load({});
    fresh.mediaLyricsProviders = chosen("unison");
    assert.equal(load(save(fresh)).mediaLyricsOnline, false);
});

test("Hauptschalter aus übersteuert die Anbieterwahl", () => {
    const source = read("../Common/MediaOptions.qml");
    const expression = source.match(/readonly property var enabledLyricsProviders: (.+)/)[1];
    const value = lyricsOnline => plain(vm.runInNewContext(expression, { lyricsOnline, chosenLyricsProviders: ["lrclib"] }));
    assert.deepEqual(value(false), []);
    assert.deepEqual(value(true), ["lrclib"]);
});

test("Pro Titel eine Frage, nach Fehlern wenige in wachsendem Abstand", () => {
    const memory = lookups.create();
    const query = { title: "Probe", artist: "Beispiel", album: "", fileUrl: "", duration: 100, providers: ["lrclib"] };
    assert.equal(lookups.mayAsk(memory, { ...query, providers: [] }, false, 0), false);
    assert.equal(lookups.mayAsk(memory, query, false, 0), true);
    lookups.begin(memory, query, 0);
    lookups.finish(memory, query, "none", 0);
    assert.equal(lookups.mayAsk(memory, query, false, 1e12), false);
    assert.equal(lookups.mayAsk(memory, { ...query, duration: 101 }, false, 1e12), false, "Eine schwankende Länge ist kein neuer Titel");

    const failing = { ...query, title: "Fehler" };
    const asked = [];
    for (let now = 0; now < 3600e3; now += 1000) {
        if (!lookups.mayAsk(memory, failing, false, now))
            continue;
        asked.push(now);
        lookups.begin(memory, failing, now);
        lookups.finish(memory, failing, "error", now);
    }
    assert.deepEqual(asked, [0, 30000, 150000]);
    lookups.forget(memory, failing);
    assert.equal(lookups.mayAsk(memory, failing, false, 0), true);
});

test("Eine nachgereichte Länge erlaubt genau eine zweite Frage", () => {
    const memory = lookups.create();
    const query = { title: "Probe", artist: "Beispiel", duration: 0, providers: ["lrclib"] };
    lookups.begin(memory, query, 0);
    lookups.finish(memory, query, "none", 0);
    assert.equal(lookups.mayAsk(memory, query, false, 1), false);
    const known = { ...query, duration: 180 };
    assert.equal(lookups.mayAsk(memory, known, false, 1), true);
    lookups.begin(memory, known, 1);
    lookups.finish(memory, known, "none", 1);
    assert.equal(lookups.mayAsk(memory, known, false, 2), false);
});

test("Das Gedächtnis bleibt begrenzt", () => {
    const memory = lookups.create();
    for (let i = 0; i < 500; i++)
        lookups.begin(memory, { title: "t" + i, providers: ["lrclib"] }, i);
    assert.equal(memory.size, 200);
});

function controller(providers) {
    const source = read("../Services/LyricsController.qml");
    const sent = [];
    const context = vm.createContext({
        LyricLookups: lookups, Date, Object, JSON,
        asked: lookups.create(), serial: 0, enabled: true, requestId: null, shownResult: "", state: "loading", requestedSong: "",
        MediaOptions: { enabledLyricsProviders: providers }, DashMetrics: { mediaLyricsRequestTimeout: 1000 },
        backend: { isConnected: true, sendRequest(method, params, callback) { sent.push({ params: plain(params), callback }); return sent.length; } },
        useEmbeddedText(fallback) { context.state = fallback; }, clearContent() {}, prepareLines: lines => lines, reanchor() {}
    });
    context.root = context;
    for (const name of ["lookup", "noteAnswer", "receive"])
        vm.runInContext(source.match(new RegExp("^    function " + name + "\\([\\s\\S]*?^    \\}", "m"))[0], context);
    const ask = (title = "Probe") => context.lookup({ title, artist: "Beispiel", album: "", duration: 100, fileUrl: "", providers }, false, false);
    const answer = response => sent.at(-1).callback(response);
    return { context, sent, ask, answer };
}

const nothing = { result: { found: false } };

test("Ohne Anbieter bleibt es bei der lokalen Suche", () => {
    const { context, sent, ask, answer } = controller([]);
    ask();
    answer(nothing);
    assert.deepEqual(sent.map(entry => entry.params.allowNetwork), [false]);
    assert.equal(context.state, "none");
});

test("Wiederholtes Öffnen derselben Ansicht fragt die Anbieter nicht erneut", () => {
    const { context, sent, ask, answer } = controller(["lrclib"]);
    ask();
    answer(nothing);
    answer(nothing);
    ask();
    answer(nothing);
    assert.deepEqual(sent.map(entry => entry.params.allowNetwork), [false, true, false]);
    assert.equal(context.state, "none");
    ask("Nächster Titel");
    answer(nothing);
    assert.equal(sent.at(-1).params.allowNetwork, true);
});

test("Ein gemerkter Fehler bleibt als Fehler sichtbar; ohne Dienst zählt der Versuch nicht", () => {
    const { context, sent, ask, answer } = controller(["lrclib"]);
    ask();
    answer(nothing);
    answer({ error: "timeout" });
    assert.equal(context.state, "error");
    ask();
    answer(nothing);
    assert.equal(sent.length, 3);
    assert.equal(context.state, "error");

    const offline = controller(["lrclib"]);
    offline.ask();
    offline.answer(nothing);
    offline.context.backend.isConnected = false;
    offline.answer({ error: "not connected" });
    offline.context.backend.isConnected = true;
    offline.ask();
    offline.answer(nothing);
    assert.equal(offline.sent.at(-1).params.allowNetwork, true);
});

test("Nur ein Leistenelement mit Platz für Text abonniert", () => {
    const bar = read("../Modules/Bar/Widgets/Media.qml").match(/LyricsSubscription \{\s*active: (.+)/)[1];
    const base = { lyricsEnabled: true, playerAvailable: true, visible: true, isVerticalOrientation: false, maxTextWidth: 120 };
    const active = change => vm.runInNewContext(bar, { root: { ...base, ...change } });
    assert.equal(active({}), true);
    for (const change of [{ visible: false }, { isVerticalOrientation: true }, { maxTextWidth: 0 }, { playerAvailable: false }, { lyricsEnabled: false }])
        assert.equal(active(change), false);
});
