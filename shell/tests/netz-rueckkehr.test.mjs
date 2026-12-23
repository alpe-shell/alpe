// Fehlschläge im Netz: sichtbar melden, nach der Rückkehr der Verbindung nachholen, ohne Not nicht erneut fragen.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";
import test from "node:test";

const read = path => readFileSync(new URL("../../" + path, import.meta.url), "utf8");

function block(source, head) {
    const start = source.indexOf(head);
    assert.ok(start >= 0, head);
    const open = source.indexOf("{", start + head.length - 1);
    for (let at = open, depth = 0; at < source.length; at++) {
        depth += source[at] === "{" ? 1 : source[at] === "}" ? -1 : 0;
        if (depth === 0)
            return source.slice(open, at + 1);
    }
    assert.fail(head);
}

test("Die Ortssuche unterscheidet «nichts gefunden» von «keine Verbindung»", () => {
    const source = read("shell/Alpe/Widgets/AlpeLocationSearch.qml");
    const calls = [];
    const context = vm.createContext({
        encodeURIComponent, JSON, Math,
        root: { canSearch: () => true, isLoading: false, searchFailed: false },
        locationInput: { text: "Bern" },
        searchResultsModel: { count: 0, clear() { this.count = 0; }, append() { this.count++; } },
        // Wie Common/Proc.qml: Bei gleicher Kennung geht jede Antwort an den zuletzt gesetzten Rückruf.
        Proc: {
            backendBin: "", entries: {}, runCommand(id, command, callback) {
                const entry = id ? this.entries[id] ??= {} : {};
                entry.callback = callback;
                calls.push((output, code) => entry.callback(output, code));
            }
        }
    });
    const search = () => vm.runInContext(`(() => ${block(source, "onTriggered: {\n            if (root.canSearch")})()`, context);
    const visible = source.match(/visible: (\(locationInput\.getActiveFocus.*)/)[1];
    const dropdown = () => vm.runInContext(visible, Object.assign(context, { searchResultsList: { activeFocus: true }, locationInput: Object.assign(context.locationInput, { getActiveFocus: () => true }) }));

    search();
    calls[0]("[]", 0);
    assert.deepEqual([context.root.isLoading, context.root.searchFailed], [false, false]);
    search();
    calls[1]("", 1);
    assert.deepEqual([context.root.isLoading, context.root.searchFailed, dropdown()], [false, true, true]);
    search();
    assert.equal(context.root.searchFailed, false);

    // Die Antwort auf «Bern» kommt, während schon «Berneck» gesucht wird.
    context.locationInput.text = "Berneck";
    search();
    calls[2]("", 1);
    assert.deepEqual([context.root.isLoading, context.root.searchFailed], [true, false]);
    calls[3](JSON.stringify([{ display_name: "Berneck, Schweiz", lat: "47.4", lon: "9.6" }]), 0);
    assert.deepEqual([context.root.isLoading, context.searchResultsModel.count], [false, 1]);
});

// Echte Handler samt retry() und LyricLookups; ersetzt ist nur die Anfrage selbst. answer ist, was der Anbieter meldet.
function lyrics(answer, status = "wifi") {
    const source = read("shell/Services/LyricsController.qml");
    const timer = source.slice(source.indexOf("property Timer reconnected"));
    const lookups = vm.createContext({});
    vm.runInContext(read("shell/Common/LyricLookups.js").replace(".pragma library", ""), lookups);
    const context = vm.createContext({
        Date: { now: () => 1e12 }, LyricLookups: lookups, asked: lookups.create(), MediaOptions: { enabledLyricsProviders: ["a"] }, fileUrl: "",
        NetworkService: { networkStatus: status }, track: { title: "Lied 1", artist: "Band", album: "" }, enabled: true, state: "idle", requests: 0, answer,
        networkLost: false, askedAgain: false, reconnected: { running: false, restart() { this.running = true; }, stop() { this.running = false; } },
        cancel() {}, restart() {}, holdsSong: () => false, resume: () => context.request(),
        request() { context.requests++; context.state = context.NetworkService.networkStatus === "disconnected" ? "error" : context.answer; }
    });
    context.root = context;
    vm.runInContext(`function retry() ${block(source, "function retry() {")}`, context);
    const run = (text, head) => vm.runInContext(`(() => ${block(text, head)})()`, context);
    return {
        context,
        title(name) { context.track = { ...context.track, title: name }; run(source, "onTrackKeyChanged: {"); },
        // Statuswechsel, danach läuft ein gestarteter Zeitgeber ab
        network(...states) {
            for (const state of states) {
                context.NetworkService.networkStatus = state;
                run(source, "function onNetworkStatusChanged() {");
            }
            if (!context.reconnected.running)
                return;
            context.reconnected.running = false;
            run(timer, "onTriggered: {");
        }
    };
}

test("Ein fehlgeschlagener Liedtext wird nach der Rückkehr des Netzes einmal nachgeholt, ein gefundener nicht", () => {
    const { context, title, network } = lyrics("ready");
    title("Lied 2");
    assert.equal(context.requests, 1);
    network("disconnected", "wifi");
    assert.equal(context.requests, 1, "Der Text ist schon da");
    network("disconnected");
    title("Lied 3");
    assert.deepEqual([context.requests, context.state], [2, "error"]);
    network("wifi");
    assert.deepEqual([context.requests, context.state], [3, "ready"], "Der Ausfall begann vor dem Titel");
});

test("Bei einem Fehler des Anbieters schickt ein Netzwechsel den Titel nicht erneut, ein Ausfall höchstens einmal je Titel", () => {
    const { context, title, network } = lyrics("error");
    title("Lied 2");
    for (let i = 0; i < 4; i++)
        network("vpn", "wifi");
    assert.equal(context.requests, 1, "WLAN → VPN");
    network("disconnected", "wifi", "vpn");
    assert.equal(context.requests, 2);
    network("disconnected", "wifi");
    network("disconnected", "wifi");
    assert.equal(context.requests, 2, "höchstens einmal je Titel");
    title("Lied 3");
    network("disconnected", "wifi");
    assert.equal(context.requests, 4, "neuer Titel, neuer Versuch");
});

test("Bricht das Netz vor dem Nachholen wieder ab, bleibt der eine Versuch übrig", () => {
    const { context, title, network } = lyrics("ready", "disconnected");
    title("Lied 2");
    network("wifi", "disconnected");
    assert.equal(context.requests, 1);
    network("wifi");
    assert.deepEqual([context.requests, context.state], [2, "ready"]);
});

test("Das Radar fragt beim Wiederöffnen nur, wenn der Stand alt oder fehlgeschlagen ist, und nach der Rückkehr des Netzes von selbst", () => {
    const source = read("plugins/alpeRadar/RadarTab.qml");
    let requests = 0;
    const context = vm.createContext({
        Math, Date: { now: () => context.now }, now: 1e12, nowMs: 0, live: true, failure: "", lastSuccess: 0,
        refresh: () => requests++, NetworkService: { networkStatus: "wifi" }, reconnected: { restarts: 0, restart() { this.restarts++; } }
    });
    context.root = context;
    const run = head => vm.runInContext(`(() => ${block(source, head)})()`, context);

    run("onLiveChanged: {");
    assert.equal(requests, 1);
    context.lastSuccess = context.now;
    context.now += 20000;
    run("onLiveChanged: {");
    assert.equal(requests, 1);
    context.failure = "Abruf fehlgeschlagen";
    run("onLiveChanged: {");
    assert.equal(requests, 2);
    context.failure = "";
    context.now += 60000;
    run("onLiveChanged: {");
    assert.equal(requests, 3);

    context.NetworkService.networkStatus = "disconnected";
    run("function onNetworkStatusChanged() {");
    assert.equal(context.reconnected.restarts, 0);
    context.NetworkService.networkStatus = "ethernet";
    run("function onNetworkStatusChanged() {");
    assert.equal(context.reconnected.restarts, 1);
    assert.match(source, /enabled: root\.live && root\.failure !== ""/);
});

test("Geänderte Bilderzahl oder Hochrechnung wirkt beim Wiederöffnen des Radars sofort", () => {
    const source = read("plugins/alpeRadar/RadarTab.qml");
    let requests = 0;
    const context = vm.createContext({ Math, Date: { now: () => 1e12 }, nowMs: 0, live: false, failure: "", lastSuccess: 0, refresh: () => requests++ });
    context.root = context;
    const run = head => vm.runInContext(`(() => ${block(source, head)})()`, context);
    for (const option of ["onFrameCountChanged: {", "onAheadMinutesChanged: {"]) {
        requests = 0;
        Object.assign(context, { live: false, lastSuccess: 1e12 - 20000 });
        run(option);
        assert.equal(requests, 0, "geschlossen keine Abfrage");
        context.live = true;
        run("onLiveChanged: {");
        assert.equal(requests, 1, option);
    }
});
