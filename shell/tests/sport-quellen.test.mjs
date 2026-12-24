// Zustand der Quellen im Sport-Plugin: Hinweise je Anbieter und alte Livestände (plugins/alpeSport/sport.js)
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { loadScript } from "./qml-script.mjs";

const sport = loadScript(new URL("../../plugins/alpeSport/sport.js", import.meta.url));
const MINUTE = 60000;
const at = (day, hour, minute = 0) => new Date(2026, 10, day, hour, minute).getTime();
const iso = time => new Date(time).toISOString();
const plain = value => JSON.parse(JSON.stringify(value));
const match = (status, extra = {}) => ({ status, start: iso(at(18, 18)), label: "2. Drittel", home: { score: "2" }, away: { score: "1" }, ...extra });
const problem = (kind, extra = {}) => ({ provider: "ESPN", kind, text: "ESPN ist gestört.", since: "", lasting: false, ...extra });

test("Zeitpunkt der Daten: heute die Uhrzeit, sonst mit Datum", () => {
    assert.equal(sport.stamp(iso(at(18, 9, 5)), at(18, 20)), "09:05");
    assert.equal(sport.stamp(iso(at(17, 23, 55)), at(18, 0, 5)), "17.11., 23:55");
    assert.equal(sport.stamp("", at(18, 20)), "");
    assert.equal(sport.stamp("kaputt", at(18, 20)), "");
});

test("Ein alter Livestand läuft nicht weiter, das Resultat bleibt", () => {
    const now = at(18, 19);
    const live = match("live");
    assert.equal(sport.agedMatch(live, iso(now - 4 * MINUTE), now), live);
    const old = sport.agedMatch(live, iso(now - 6 * MINUTE), now);
    assert.deepEqual(plain([old.status, old.label, old.home.score]), ["old", "Stand 18:54", "2"]);
    assert.equal(sport.agedMatch(live, iso(at(17, 22)), now).label, "Stand 17.11.");
    assert.equal(sport.agedMatch(live, iso(now + 4 * MINUTE), now), live);
    assert.equal(sport.agedMatch(live, iso(now + 60 * MINUTE), now).status, "old", "Uhr zurückgestellt");
    assert.equal(live.status, "live");
    assert.equal(sport.centerText(old), "2 – 1");
    assert.equal(sport.shortLabel(old.label), "St. 18:54");
    for (const other of [match("post"), match("pre"), match("postponed")])
        assert.equal(sport.agedMatch(other, iso(at(17, 22)), now), other);
});

test("Alte Livestände in jeder Art von Antwort", () => {
    const now = at(18, 19);
    const updated = iso(now - 10 * MINUTE);
    assert.equal(sport.aged({ updated, leagues: [{ id: "nba", matches: [match("live"), match("post")] }] }, now).leagues[0].matches[0].status, "old");
    assert.equal(sport.aged({ updated, matches: [match("live")] }, now).matches[0].status, "old");
    assert.equal(sport.aged({ updated, match: match("live") }, now).match.status, "old");
    const settled = { updated, matches: [match("post")] };
    assert.equal(sport.aged(settled, now), settled);
    assert.equal(sport.aged(null, now), null);
    assert.equal(sport.aged(undefined, now), undefined);
});

test("Ein beim letzten Stand laufendes Spiel wird bald nachgefragt, aber nicht im schnellen Takt", () => {
    const now = at(18, 19);
    assert.equal(sport.phase(match("old"), now), "old");
    assert.equal(sport.nextPoll([match("old")], now, 30000), 5 * MINUTE);
});

test("Je Anbieter ein Satz, mit Stand nur bei alten Daten", () => {
    const now = at(18, 19);
    const closed = problem("refused", { provider: "Swiss Ice Hockey", text: "Der Verband hat geschlossen.", lasting: true });
    const data = { problems: [closed, problem("down", { since: iso(at(18, 18, 30)) })] };
    assert.equal(sport.problemText(data, now), "Der Verband hat geschlossen. ESPN ist gestört. Stand 18:30.");
    assert.equal(sport.problemText(data, now, true), "ESPN ist gestört. Stand 18:30.");
    assert.equal(sport.problemText({}, now), "");
    assert.equal(sport.problemText(null, now), "");
});

test("Der Kopf nennt keinen zweiten Zeitpunkt neben dem Hinweis", () => {
    const now = at(18, 19);
    const updated = iso(at(18, 18, 58));
    const old = problem("refused", { since: iso(at(17, 22, 36)) });
    const closed = problem("refused", { lasting: true, since: iso(at(1, 10)) });
    assert.equal(sport.headerStamp({ updated, problems: [] }, now), "Stand 18:58");
    assert.equal(sport.headerStamp({ updated }, now), "Stand 18:58");
    assert.equal(sport.headerStamp({ updated, problems: [problem("down")] }, now), "Stand 18:58", "frische Daten der übrigen Anbieter");
    assert.equal(sport.headerStamp({ updated, problems: [old] }, now), "");
    assert.equal(sport.headerStamp({ updated, problems: [problem("down", { since: iso(at(18, 9)) }), old] }, now, false, true), "Stand 17.11., 22:36", "ohne Hinweis der älteste");
    assert.equal(sport.headerStamp({ updated, problems: [] }, now, false, true), "Stand 18:58");
    assert.match(readFileSync(new URL("../../plugins/alpeSport/SportTab.qml", import.meta.url), "utf8"), /text: S\.headerStamp\(failureText\.shown, root\.today, failureText\.overview, failureText\.broken !== ""\)$/m);
    assert.equal(sport.headerStamp({ updated, problems: [closed] }, now, true),"Stand 18:58", "der Hinweis steht dort nicht");
    assert.equal(sport.headerStamp({ updated, problems: [closed] }, now), "");
    assert.equal(sport.headerStamp({ updated, refused: true, problems: [problem("refused")] }, now), "", "abgelehnt, nichts zu zeigen");
    for (const nothing of [null, undefined, {}, { updated: "kaputt" }])
        assert.equal(sport.headerStamp(nothing, now), "");
});

test("Nur eine reine Ablehnung bleibt ohne Fehlerfarbe", () => {
    assert.equal(sport.onlyRefused({ problems: [problem("refused")] }), true);
    assert.equal(sport.onlyRefused({ problems: [problem("refused"), problem("offline")] }), false);
    assert.equal(sport.onlyRefused({ problems: [] }), false);
    assert.equal(sport.onlyRefused({ problems: [problem("refused", { lasting: true }), problem("down")] }, true), false);
});
