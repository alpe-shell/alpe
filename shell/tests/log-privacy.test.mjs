import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

// Protokolle liegen im Journal und gehen oft in Fehlerberichte. Webadressen, Pfade, Kopplungscodes, Anmeldefragen und
// eigene Befehle stehen darum auf keiner Stufe darin. Geprüft wird das Verhalten, nicht nur der Text.

const read = path => readFileSync(new URL("../" + path, import.meta.url), "utf8");
const backend = read("Services/ShellBackend.qml");
const secret = "should-not-leak";

// Der Block, der mit der ersten Klammer nach `start` beginnt, ohne die Klammern
function block(source, start) {
    assert.ok(start >= 0);
    const open = source.indexOf("{", start);
    let depth = 0;
    for (let i = open; i < source.length; i++) {
        if (source[i] === "{")
            depth++;
        else if (source[i] === "}" && --depth === 0)
            return source.slice(open + 1, i);
    }
    assert.fail("Klammer fehlt");
}

function recorder() {
    const lines = [];
    const text = value => typeof value === "string" ? value : value instanceof Error ? String(value) : JSON.stringify(value) ?? String(value);
    const log = Object.fromEntries(["debug", "info", "warn", "error"].map(level => [level, (...args) => lines.push(args.map(text).join(" "))]));
    return { log, lines };
}

function deliver(id, line) {
    const { log, lines } = recorder();
    const handled = [];
    const body = block(backend, backend.indexOf("onRead: line =>", backend.indexOf(`id: ${id}`)));
    new Function("line", "log", "root", "clipboardRequestIds", "handleResponse", "handleSubscriptionEvent", body)(line, log, { log }, {}, r => handled.push(r), r => handled.push(r));
    return { logged: lines.join("\n"), handled };
}

for (const [service, data] of [["bluetooth.pairing", { passkey: 739152, hints: [secret] }], ["network.credentials", { name: secret }], ["network", { wifiSSID: secret }], ["gamma", { config: { latitude: 73.9152 } }], ["clipboard", { text: secret }], ["browser.open_requested", { target: "https://example.test/?token=" + secret }]]) {
    test(`${service} arrives in full, the log only names it`, () => {
        const event = { result: { service, data } };
        const { logged, handled } = deliver("subscribeSocket", JSON.stringify(event));
        assert.deepEqual(handled, [event]);
        assert.match(logged, new RegExp(service.replace(".", "\\.") + " length=\\d+$"));
        assert.ok(!logged.includes(secret) && !/739152|73\.9152/.test(logged), logged);
    });
}

test("an event without a service still arrives", () => {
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

test("Der Ordner mit verbliebenen Sicherungen geht nur an die Anzeige", () => {
    const answer = { id: 19, error: "history partially cleared: db.corrupt* in /" + secret + "/wellbeing" };
    const { logged, handled } = deliver("requestSocket", JSON.stringify(answer));
    assert.deepEqual(handled, [answer]);
    assert.match(logged, /id=19 length=\d+ error=history partially cleared/);
    assert.ok(!logged.includes(secret), logged);
});

test("settings set takes the value and keeps it out of the log, also when it fails", () => {
    const body = block(read("ShellIpc.qml"), read("ShellIpc.qml").indexOf("function set(key: string, value: string): string"));
    const set = (key, value, change) => {
        const { log, lines } = recorder();
        const SettingsData = { command: "", zahl: 1, schalter: false, liste: [], isManaged: () => false, hasSetting: name => name in SettingsData, set: change ?? ((name, v) => { SettingsData[name] = v; return true; }) };
        const answer = new Function("key", "value", "SettingsData", "AdminPolicy", "log", body)(key, value, SettingsData, {}, log);
        assert.ok(lines.length > 0, "die Aufzeichnung muss greifen");
        assert.ok(!lines.join("\n").includes(secret), lines.join("\n"));
        return [answer, SettingsData.command, lines.join("\n")];
    };
    const value = `curl -H "Authorization: Bearer ${secret}" https://example.test`;
    const [answer, stored, logged] = set("command", value);
    assert.deepEqual([answer, stored], ["SETTINGS_SET_SUCCESS", value]);
    assert.match(logged, /command/);
    for (const key of ["zahl", "schalter", "liste"])
        assert.equal(set(key, value)[0], "SETTINGS_SET_FAILURE", key);
    assert.equal(set("command", value, () => false)[0], "SETTINGS_SET_FAILURE");
    assert.equal(set("command", value, () => { throw new SyntaxError(`Invalid regular expression: /${secret}/`); })[0], "SETTINGS_SET_FAILURE");
    assert.equal(set(value, "command")[0], "SETTINGS_INVALID_KEY");
});

test("a keybind runs its command, the log only says that one ran", () => {
    const source = read("Services/KeybindsService.qml");
    const body = block(source, source.indexOf("function executeAction(action, luaAction)"));
    for (const [action, command] of [[`spawn curl -u me:${secret}`, `curl -u me:${secret}`], [`exec sh -c "${secret}"`, `sh -c "${secret}"`]]) {
        const { log, lines } = recorder();
        const started = [];
        new Function("action", "luaAction", "log", "Quickshell", "SessionService", body)(action, "", log, { execDetached: call => started.push(call.command) }, { restoreWrapperEnv: env => env });
        assert.deepEqual(started, [["sh", "-c", command]]);
        assert.equal(lines.length, 1);
        assert.ok(!lines[0].includes(secret), lines[0]);
    }
});

test("log lines about commands and networks leave out arguments and names", () => {
    for (const [path, marker, forbidden] of [["Alpe/Common/Proc.qml", "callback error", /\.command\b(?!\[0\])/], ["Services/BackendNetworkService.qml", "Successfully connected", /SSID/]]) {
        const lines = read(path).split("\n").filter(l => l.includes("log.") && l.includes(marker));
        assert.equal(lines.length, 1, path);
        assert.doesNotMatch(lines[0], forbidden, lines[0].trim());
    }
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
