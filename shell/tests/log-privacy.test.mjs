import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

// Protokolle liegen im Journal und gehen oft in Fehlerberichte. Webadressen, Pfade, Kopplungscodes und Anmeldefragen
// stehen darum auf keiner Stufe darin. Geprüft wird das Verhalten des Verteilers, nicht nur der Text.

const read = path => readFileSync(new URL("../" + path, import.meta.url), "utf8");
const backend = read("Services/ShellBackend.qml");

// Der Körper von «onRead: line => { … }» der Verbindung `id`, über die Klammern gezählt.
function onRead(id) {
    const start = backend.indexOf("{", backend.indexOf("onRead: line =>", backend.indexOf(`id: ${id}`)));
    assert.ok(start > 0, id);
    let depth = 0;
    for (let i = start; i < backend.length; i++) {
        if (backend[i] === "{")
            depth++;
        else if (backend[i] === "}" && --depth === 0)
            return backend.slice(start + 1, i);
    }
    assert.fail(id);
}

const declared = backend.match(/readonly property var privateServices: (\[[^\]]*\])/);
const privateServices = declared ? JSON.parse(declared[1]) : [];

function deliver(id, line) {
    const logged = [];
    const handled = [];
    const log = Object.fromEntries(["debug", "info", "warn", "error"].map(level => [level, (...args) => logged.push(args.join(" "))]));
    new Function("line", "log", "root", "clipboardRequestIds", "handleResponse", "handleSubscriptionEvent", onRead(id))(line, log, { log, privateServices }, {}, r => handled.push(r), r => handled.push(r));
    return { logged: logged.join("\n"), handled };
}

const secret = "should-not-leak";

for (const [service, data] of [["bluetooth.pairing", { passkey: 739152, hints: [secret] }], ["network.credentials", { name: secret }], ["browser.open_requested", { target: "https://example.test/?token=" + secret }]]) {
    test(`${service} arrives in full, the log only names it`, () => {
        const event = { result: { service, data } };
        const { logged, handled } = deliver("subscribeSocket", JSON.stringify(event));
        assert.deepEqual(handled, [event]);
        assert.match(logged, new RegExp(service.replace(".", "\\.")));
        assert.ok(!logged.includes(secret) && !logged.includes("739152"), logged);
    });
}

test("other events stay readable in the debug log, the clipboard stays out", () => {
    assert.match(deliver("subscribeSocket", '{"result":{"service":"gamma","data":{"temperature":4200}}}').logged, /4200/);
    assert.equal(deliver("subscribeSocket", `{"result":{"service":"clipboard","data":"${secret}"}}`).logged, "");
    assert.equal(deliver("subscribeSocket", '{"error":"unknown method"}').handled.length, 1);
});

test("an answer arrives in full, the log names id, length and error only", () => {
    const answer = { id: 17, result: { ssid: "probe-netz", password: secret } };
    const { logged, handled } = deliver("requestSocket", JSON.stringify(answer));
    assert.deepEqual(handled, [answer]);
    assert.match(logged, /id=17 length=\d+ ok/);
    assert.ok(!logged.includes(secret), logged);
    assert.match(deliver("requestSocket", '{"id":18,"error":"unknown method"}').logged, /id=18 length=\d+ error=unknown method/);
});

test("the import of old settings does not log the place or its coordinates", () => {
    const lines = read("Common/settings/SessionStore.js").split("\n").filter(l => /\b(log|console)\.\w+\(/.test(l));
    assert.ok(lines.some(l => l.includes("Migrated weatherLocation")));
    for (const line of lines)
        assert.doesNotMatch(line, /settingsWeather|session\.weather/, line.trim());
});

test("an unreadable line is reported by its length only", () => {
    for (const id of ["requestSocket", "subscribeSocket"]) {
        const { logged, handled } = deliver(id, `{"broken ${secret}`);
        assert.equal(handled.length, 0);
        assert.match(logged, /length: \d+/);
        assert.ok(!logged.includes(secret), logged);
    }
});

test("the pickers and the pairing dialog do not log what they were asked to show", () => {
    for (const [path, forbidden] of [["Modals/BrowserPickerModal.qml", /\burl\b/], ["Modals/BluetoothPairingModal.qml", /stringify|passkey|token|pinInput/i], ["ShellMain.qml", /stringify|\bfilePath\b|\.target\b|\burl\b/]]) {
        const lines = read(path).split("\n").filter(l => /\b(log|console)\.\w+\(/.test(l));
        assert.ok(lines.length > 0, path);
        for (const line of lines)
            assert.doesNotMatch(line, forbidden, `${path}: ${line.trim()}`);
    }
});
