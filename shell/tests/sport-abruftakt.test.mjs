// Abruftakt des Sport-Plugins mit künstlicher Uhr und erfundenem Spielplan (plugins/alpeSport/sport.js)
import assert from "node:assert/strict";
import test from "node:test";
import { loadScript } from "./qml-script.mjs";

const sport = loadScript(new URL("../../plugins/alpeSport/sport.js", import.meta.url));
const MINUTE = 60000;
const HOUR = 60 * MINUTE;
const at = (hour, minute = 0) => new Date(2026, 10, 18, hour, minute).getTime();
const match = (status, hour, minute = 0, extra = {}) => ({ status, start: new Date(at(hour, minute)).toISOString(), ...extra });

test("Lage eines Spiels", () => {
    const now = at(19);
    assert.equal(sport.phase(match("live", 18), now), "live");
    assert.equal(sport.phase(match("post", 15), now), "done");
    assert.equal(sport.phase(match("canceled", 20), now), "done");
    assert.equal(sport.phase(match("pre", 20), now), "later");
    assert.equal(sport.phase(match("pre", 19, 10), now), "due");
    assert.equal(sport.phase(match("pre", 18, 50), now), "due");
    assert.equal(sport.phase(match("postponed", 19, 5), now), "open");
    assert.equal(sport.phase(match("pre", 12, 0, { timeUnknown: true }), now), "open");
    assert.equal(sport.phase({ status: "pre", start: "" }, now), "open");
});

test("Der schnelle Takt gilt nur bei laufendem Spiel", () => {
    const now = at(19);
    assert.equal(sport.nextPoll([match("pre", 21), match("live", 18)], now, 30000), 30000);
    assert.equal(sport.nextPoll([match("live", 18)], now, 45000), 45000);
    for (const list of [[], [match("post", 15)], [match("pre", 19, 1)], [match("pre", 18, 59)], [match("postponed", 19)], [match("pre", 23)]])
        assert.ok(sport.nextPoll(list, now, 30000) >= MINUTE, JSON.stringify(list));
});

test("Vor dem Beginn wartet der Takt genau bis zum Beginn", () => {
    assert.equal(sport.nextPoll([match("pre", 20)], at(12), 30000), HOUR);
    assert.equal(sport.nextPoll([match("pre", 20)], at(19, 20), 30000), 30 * MINUTE);
    assert.equal(sport.nextPoll([match("pre", 20)], at(19, 52), 30000), 8 * MINUTE);
    assert.equal(sport.nextPoll([match("pre", 20)], at(20, 5), 30000), MINUTE);
    assert.equal(sport.nextPoll([match("pre", 20)], at(20, 45), 30000), 5 * MINUTE);
    assert.equal(sport.nextPoll([match("pre", 16)], at(20), 30000), 30 * MINUTE);
});

test("Ohne Spiel: drei Stunden, spätestens kurz nach Mitternacht", () => {
    assert.equal(sport.nextPoll([], at(9), 30000), 3 * HOUR);
    assert.equal(sport.nextPoll(null, at(9), 30000), 3 * HOUR);
    assert.equal(sport.nextPoll([match("post", 15)], at(23), 30000), HOUR + MINUTE);
    assert.equal(sport.nextPoll([match("postponed", 20)], at(9), 30000), 30 * MINUTE);
});

test("Ein Spiel ohne Anspielzeit wird ab Mittag alle fünf Minuten nachgesehen", () => {
    const list = [match("pre", 12, 0, { timeUnknown: true })];
    assert.equal(sport.nextPoll(list, at(9), 30000), 30 * MINUTE);
    assert.equal(sport.nextPoll(list, at(20), 30000), 5 * MINUTE);
});

test("Ein ganzer Spieltag braucht wenige Abfragen und verpasst den Beginn nicht", () => {
    const start = at(19, 30), end = at(21, 22);
    const polls = [];
    for (let now = at(0, 1); now < at(24);) {
        const status = now < start ? "pre" : now < end ? "live" : "post";
        polls.push({ now, status });
        now += sport.nextPoll([{ status, start: new Date(start).toISOString() }], now, 30000);
    }
    const count = status => polls.filter(p => p.status === status).length;
    assert.ok(count("pre") <= 25, "vor dem Spiel: " + count("pre"));
    assert.ok(Math.abs(count("live") - (end - start) / 30000) <= 1, "während des Spiels: " + count("live"));
    assert.ok(count("post") <= 3, "nach dem Spiel: " + count("post"));
    assert.ok(polls.find(p => p.status === "live").now - start <= 1000);
});

test("Ein Tag ohne Spiel braucht höchstens neun Abfragen", () => {
    let polls = 0;
    for (let now = at(0, 1); now < at(24); now += sport.nextPoll([], now, 30000))
        polls++;
    assert.ok(polls <= 9, String(polls));
});

test("Nach Fehlern wachsen die Abstände bis zur Obergrenze", () => {
    const row = (offline, live) => [1, 2, 3, 4, 5, 6, 50].map(n => sport.retryDelay(n, offline, live) / MINUTE);
    assert.deepEqual(row(true, false), [1, 2, 4, 8, 16, 30, 30]);
    assert.deepEqual(row(false, false), [2, 4, 8, 16, 30, 30, 30]);
    assert.deepEqual(row(true, true), [1, 2, 4, 5, 5, 5, 5]);
    assert.deepEqual(row(false, true), [2, 4, 5, 5, 5, 5, 5]);
});

test("Die Vorschau der Leiste kennt ihren nächsten Wechsel", () => {
    const list = [match("pre", 20), match("live", 18), match("pre", 12, 0, { timeUnknown: true })];
    assert.equal(sport.isUpcoming(list[0], at(16, 59)), false);
    assert.equal(sport.isUpcoming(list[0], at(17)), true);
    assert.equal(sport.isUpcoming(list[0], at(20, 29)), true);
    assert.equal(sport.isUpcoming(list[0], at(20, 30)), false);
    assert.equal(sport.isUpcoming(list[2], at(12)), false);
    assert.equal(sport.upcomingChange(list, at(12)), 5 * HOUR);
    assert.equal(sport.upcomingChange(list, at(17)), 3 * HOUR + 30 * MINUTE);
    assert.equal(sport.upcomingChange(list, at(21)), 0);
    assert.equal(sport.upcomingChange([], at(12)), 0);
});
