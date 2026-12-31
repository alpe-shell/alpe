// Im Termin sind Web- und E-Mail-Adressen als Ziele vorgesehen. Andere Angaben bleiben Text.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";
import { loadScript } from "./qml-script.mjs";

const HtmlSanitize = loadScript(new URL("../Common/HtmlSanitize.js", import.meta.url));
const read = name => readFileSync(new URL("../Alpe/Dash/Overview/" + name, import.meta.url), "utf8");
const card = read("CalendarOverviewCard.qml");
const detail = read("CalendarEventDetail.qml");
const quickUrl = vm.runInNewContext("(function(isTask, modelData) {" + card.match(/readonly property string quickUrl: \{([\s\S]*?)\n        \}/)[1] + "})", { HtmlSanitize });
const locationUrl = eventData => vm.runInNewContext("(" + detail.match(/^    function _locationUrl\(\) \{[\s\S]*?^    \}/m)[0] + ")", { HtmlSanitize, eventData, encodeURIComponent })();

const foreign = ["urn:beispiel:termin", "tel:1234", "ftp://beispiel.invalid/x", "Sitzungszimmer 3"];

test("the link button of an event only opens web and mail addresses", () => {
    for (const url of foreign) {
        assert.equal(quickUrl(false, { url }), "", url);
        assert.equal(quickUrl(false, { meetingUrl: url }), "", url);
        assert.equal(quickUrl(false, { meetingUrl: url, url: "https://beispiel.invalid/a" }), "https://beispiel.invalid/a", url);
    }
    assert.equal(quickUrl(false, { meetingUrl: "https://a.invalid/1", location: "https://b.invalid/2", url: "https://c.invalid/3" }), "https://a.invalid/1");
    assert.equal(quickUrl(false, { location: " https://b.invalid/2 ", url: "https://c.invalid/3" }), "https://b.invalid/2");
    assert.equal(quickUrl(false, { location: "www.b.invalid/2" }), "https://www.b.invalid/2");
    assert.equal(quickUrl(false, { location: "Sitzungszimmer 3", url: "mailto:ada@beispiel.invalid" }), "mailto:ada@beispiel.invalid");
    assert.equal(quickUrl(false, { location: "Sitzungszimmer 3, https://b.invalid" }), "", "ein Ort mit Zusatz bleibt ein Ort");
    assert.equal(quickUrl(false, {}), "");
    assert.equal(quickUrl(false, null), "");
    assert.equal(quickUrl(true, { url: "https://c.invalid/3" }), "");
});

test("the place in the details opens the map instead of an unknown kind of address", () => {
    for (const meetingUrl of foreign)
        assert.equal(locationUrl({ location: "Sitzungszimmer 3", meetingUrl }), "geo:0,0?q=Sitzungszimmer%203", meetingUrl);
    assert.equal(locationUrl({ location: "Sitzungszimmer 3", meetingUrl: "https://a.invalid/1" }), "https://a.invalid/1");
    assert.equal(locationUrl({ location: "www.b.invalid" }), "https://www.b.invalid");
});

test("every address of an event is checked before it is opened", () => {
    for (const field of ["meetingUrl", "url"]) {
        const row = detail.match(new RegExp("    DetailRow \\{(?:(?!\\n    \\})[\\s\\S])*openUrlExternally\\(root\\.eventData\\." + field + "\\)"))[0];
        assert.match(row, new RegExp("link: HtmlSanitize\\.isSafeLink\\(root\\.eventData\\?\\." + field + "\\)"));
        assert.match(row, /if \(link\)/);
    }
});

test("the meeting row shows its destination and keeps an unsupported address as plain text", () => {
    const row = detail.match(/    DetailRow \{\n        iconName: "videocam"[\s\S]*?\n    \}/)[0];
    const evaluate = (field, meetingUrl) => vm.runInNewContext(row.match(new RegExp("\\n        " + field + ": (.*)"))[1], {
        root: { eventData: { meetingUrl } }, link: HtmlSanitize.isSafeLink(meetingUrl), I18n: { tr: s => s }
    });
    for (const target of ["https://a.invalid/1", "http://a.invalid/2", "mailto:team@beispiel.invalid", "urn:beispiel:termin"]) {
        assert.equal(evaluate("visible", target), true);
        assert.ok(evaluate("text", target).includes(target));
        assert.equal(evaluate("text", target).startsWith("Join video call"), HtmlSanitize.isSafeLink(target));
    }
    assert.equal(evaluate("visible", ""), false);
});

test("a labelled link also shows the destination before it is opened", () => {
    const style = vm.runInNewContext("(" + detail.match(/^    function _styleAnchors\(html\) \{[\s\S]*?^    \}/m)[0] + ")", { Theme: { primary: "blue" } });
    const visible = text => style(HtmlSanitize.sanitize(text)).replace(/<[^>]+>/g, "");
    const address = "https://a.invalid/plan?a=1&amp;b=2";
    const mail = "mailto:gruppe@beispiel.invalid";
    const text = visible('<a href="' + address + '"><b>Sitzungsunterlagen</b></a> und <a href="' + mail + '">Kontakt</a>');
    for (const part of ["Sitzungsunterlagen", address, "Kontakt", mail])
        assert.ok(text.includes(part), part);
    assert.equal(visible('<a href="' + address + '">' + address + '</a>'), address);
});

test("the place shows a separate meeting address and keeps the map label", () => {
    const row = detail.match(/    DetailRow \{\n        iconName: "place"[\s\S]*?\n    \}/)[0];
    const binding = row.match(/\n        text: ([\s\S]*?)\n        visible:/)[1];
    const show = eventData => {
        const root = { eventData, locationUrl: locationUrl(eventData) };
        return vm.runInNewContext("(() => " + binding + ")()", { root, link: !!root.locationUrl });
    };
    const meetingUrl = "https://a.invalid/1";
    assert.equal(show({ location: "Raum A", meetingUrl }), "Raum A · " + meetingUrl);
    assert.equal(show({ location: "Raum A" }), "Raum A");
    assert.equal(show({ location: meetingUrl }), meetingUrl);
    assert.equal(show({ location: "" }), "");
    assert.doesNotMatch(detail, /maximumLineCount: 2\b/);
});
