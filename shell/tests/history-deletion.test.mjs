import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";

const read = path => readFileSync(new URL("../" + path, import.meta.url), "utf8");
const backend = read("Services/ShellBackend.qml");
const clipboard = read("Services/ClipboardService.qml");
const wellbeing = read("Services/WellbeingService.qml");
const modal = read("Modals/Clipboard/ClipboardHistoryContent.qml");
const settings = read("Modules/Settings/DigitalWellbeingTab.qml");

// Die Funktionen aus dem ausgelieferten QML gegen einen Dienst ausführen,
// dessen Antwort der jeweilige Test selbst auslöst.
function install(context, source, names) {
    for (const match of source.matchAll(/^    function (\w+)\([^\n]*\) \{\n[\s\S]*?^    \}/gm)) {
        if (names.includes(match[1]))
            vm.runInContext(match[0], context);
    }
}

function panel() {
    const requests = [], errors = [], info = [];
    const state = vm.createContext({
        ShellBackend: {
            sendRequest: (method, params, done, timeout) => requests.push({ method, params, done, timeout })
        },
        requests, info, errors,
        log: { warn() {} },
        details: [], ToastService: { showError: (message, details = "") => { errors.push(message); state.details.push(details); }, showInfo: message => info.push(message) },
        I18n: { tr: value => value },
        available: true, clearing: false, summaryDays: 7, revision: 1, today: { active: 12 },
        _pendingDeletes: 0, _deferredState: null, _launcherSearchSeq: 4, _launcherCacheValid: true,
        _launcherCachedEntries: [{ id: 4 }], _pinnedSeq: 0, _unpinnedSeq: 0, _allPinnedSeq: 0,
        unpinnedEntries: [{ id: 4 }], unpinnedTotal: 1, allPinnedEntries: [{ id: 6 }], pinnedEntries: [{ id: 6 }],
        pinnedCount: 1, historyCount: 1, refCount: 1, activeTab: "recents", selectedIndex: 0,
        refresh() { state.refreshes++; }, refreshes: 0,
        entryQuery: () => ({ query: "Gelb", type: "text" }),
        historyCleared() { state.cleared++; }, cleared: 0,
        hidden: false, hide() { state.hidden = true; },
        canClear: true, clearsFilteredOnly: false, clearConfirmDialog: { show: (_a, _b, yes) => yes() }
    });
    state.root = state;
    vm.runInContext("String.prototype.arg = function(value) { return this.replace(/%[1-9]/, () => String(value)); };", state);
    install(state, backend, ["historyChangeConfirmed"]);
    state.ShellBackend.historyChangeConfirmed = state.historyChangeConfirmed;
    install(state, clipboard, ["changeHistory", "deleteEntry", "deletePinnedEntry", "removeLocalEntry", "clampSelection", "clearAll", "clearFiltered", "invalidateLauncherSearchCache", "applyClipboardState", "editEntry", "unpinEntry"]);
    install(state, wellbeing, ["summary", "clearHistory", "handleStateUpdate"]);
    return state;
}

const scenarios = [
    ["clipboard.clearHistory", s => s.clearAll(() => s.hide())],
    ["clipboard.deleteEntry", s => s.deleteEntry({ id: 4 })],
    ["clipboard.deleteEntry", s => s.deletePinnedEntry({ id: 6 }, s.clearConfirmDialog)],
    ["clipboard.deleteMatching", s => s.clearFiltered()],
    ["wellbeing.clear", s => s.clearHistory()]
];

for (const [index, [method, start]] of scenarios.entries()) {
    test(method + " #" + index + " wartet und unterscheidet Fehler, Teilerfolg und fehlende Bestätigung", () => {
        for (const [response, expected] of [
            [{ error: "history not cleared" }, /write access/],
            [{ error: "history partially cleared", result: { success: true } }, /personal data/],
            [{ error: "history clear outcome unknown" }, /confirm/],
            [{ error: "not connected to the service socket" }, /confirm/],
            [{ error: "Request timed out; operation completion is uncertain" }, /confirm/],
            [{ result: { success: false } }, /confirm/],
            [{ result: { success: "true", deleted: "3" } }, /confirm/],
            [{ result: { deleted: -1 } }, /confirm/],
            [{}, /confirm/]
        ]) {
            const s = panel();
            start(s);
            const request = s.requests.shift();
            assert.equal(request.method, method);
            assert.equal(s.hidden, false);
            assert.equal(s.unpinnedEntries.length + s.pinnedEntries.length, 2);
            assert.equal(s.cleared, 0);
            assert.equal(s.revision, 1);
            assert.equal(typeof request.done, "function");
            request.done(response);
            assert.equal(s.errors.length, 1);
            assert.match(s.errors[0], expected);
            assert.equal(s.info.length, 0);
            assert.equal(s.hidden, false);
            assert.equal(s.cleared, 0);
            assert.equal(s.unpinnedEntries.length + s.pinnedEntries.length, 2);
            assert.equal(s.today.active, 12);
            assert.equal(s.clearing, false);
            assert.ok(request.timeout > 0);
            if (response.error === "history partially cleared") {
                if (method === "wellbeing.clear")
                    assert.ok(s.revision > 1);
                else
                    assert.ok(s.refreshes > 0 && !s._launcherCacheValid);
            }
        }
    });

    test(method + " #" + index + " wertet nur das bestätigte Ergebnis aus", () => {
        const s = panel();
        start(s);
        const request = s.requests.shift();
        request.done({ result: method === "clipboard.deleteMatching" ? { deleted: 1 } : { success: true } });
        assert.deepEqual(s.errors, []);
        if (method === "wellbeing.clear") {
            assert.ok(s.revision > 1);
            assert.equal(s.clearing, false);
            return;
        }
        assert.equal(s._launcherCacheValid, false);
        assert.equal(s._launcherCachedEntries.length, 0);
        assert.ok(s._launcherSearchSeq > 4);
        if (method === "clipboard.deleteEntry") {
            assert.equal(s.pinnedEntries.length + s.unpinnedEntries.length, 1);
            assert.equal(s.allPinnedEntries.length, s.pinnedEntries.length);
        } else {
            assert.ok(s.refreshes > 0);
            assert.equal(s.cleared, 1);
            assert.equal(s.hidden, method === "clipboard.clearHistory");
        }
    });
}

test("Ordner und Dateiarten sind auch bei kombiniertem Teilerfolg sichtbar", () => {
    for (const [method, start] of scenarios) {
        const s = panel();
        start(s);
        const folder = method === "wellbeing.clear" ? "/Daten A/alpe/wellbeing" : "/Daten A/alpe/clipboard";
        const files = method === "wellbeing.clear" ? "db.corrupt*" : "db.corrupt*, .compact-*, image copies";
        s.requests.shift().done({ error: "history partially cleared: " + files + " in " + folder });
        assert.equal(s.errors.length, 1);
        assert.ok(s.errors[0].includes(folder) && s.errors[0].includes(files), s.errors[0]);
        assert.ok(s.details[0].includes(files) && s.details[0].includes(folder));
        assert.match(s.details[0], /personal data/);
        assert.equal(s.cleared, 0);
        assert.equal(s.hidden, false);
        assert.equal(s.info.length, 0);
        assert.equal(s.requests.length > 0 || s.refreshes > 0, true);
    }
});

test("Verfrühte Zustandsmeldungen greifen auch zwei offenen Löschaufträgen nicht vor", () => {
    const s = panel();
    s.deleteEntry({ id: 4 });
    s.clearAll();
    s.applyClipboardState({ pinnedCount: 2, historyCount: 0 });
    assert.equal(s.historyCount, 1);
    assert.equal(s.pinnedCount, 1);
    const first = s.requests.shift();
    s.requests.shift().done({ error: "history not cleared" });
    assert.equal(s._pendingDeletes, 1);
    assert.equal(s.historyCount, 1);
    assert.equal(s.cleared, 0);
    first.done({ result: { success: true } });
    assert.equal(s._pendingDeletes, 0);
    assert.equal(s.historyCount, 0);
    assert.equal(s.pinnedCount, 2);
    assert.equal(s._deferredState, null);
    assert.equal(s.errors.length, 1);
    assert.equal(s.info.length, 0);
});

test("Ein leerer Verlauf erlaubt die Bereinigung alter Kopien, ein leerer Filter nie", () => {
    const expression = modal.match(/readonly property bool canClear: (.+)/)[1];
    const state = { ClipboardService: { historyCount: 0, clipboardAvailable: true, deletionPending: false }, clearsFilteredOnly: false, unpinnedTotal: 0 };
    const enabled = () => vm.runInNewContext(expression, state);
    assert.equal(enabled(), true);
    state.clearsFilteredOnly = true;
    assert.equal(enabled(), false);
    state.unpinnedTotal = 3;
    assert.equal(enabled(), true);
    state.ClipboardService.deletionPending = true;
    assert.equal(enabled(), false);
    state.clearsFilteredOnly = false;
    assert.equal(enabled(), false);
    state.ClipboardService.deletionPending = false;
    state.ClipboardService.clipboardAvailable = false;
    assert.equal(enabled(), false);
});

test("Das Fenster schliesst erst nach bestätigtem Leeren", () => {
    for (const ok of [false, true]) {
        const s = panel();
        s.ClipboardService = { clearAll: s.clearAll };
        install(s, modal, ["clearAll", "confirmClearAll"]);
        s.confirmClearAll();
        assert.equal(s.hidden, false);
        s.requests.shift().done({ result: { success: ok } });
        assert.equal(s.hidden, ok);
    }
});

test("Die Bildschirmzeit behält bestätigte Tage bei Lesefehlern und verwirft verspätete Antworten", () => {
    const s = panel();
    let days = [17];
    const update = result => days = result;
    s.summary(update);
    s.requests.shift().done({ error: "Verbindung getrennt" });
    assert.deepEqual(days, [17]);
    s.summary(update);
    const old = s.requests.shift();
    s.clearHistory();
    s.handleStateUpdate({ today: { active: 0 } });
    assert.equal(s.today.active, 12);
    assert.equal(s.revision, 1);
    s.requests.shift().done({ result: { success: true } });
    old.done({ result: { days: [16] } });
    assert.deepEqual(days, [17]);
    s.requests.length = 0;
    s.summary(update);
    s.requests.shift().done({ result: { days: [0] } });
    assert.deepEqual(days, [0]);
    s.available = false;
    s.summary(update);
    s.clearHistory();
    assert.deepEqual(days, [0]);
    assert.equal(s.errors.length, 1);
    assert.doesNotMatch(settings, /root\.days\s*=\s*\[\]/);
});

test("Die Texte für Fehler, Teilerfolg und Ungewissheit liegen auf Deutsch und Englisch vor", () => {
    const de = JSON.parse(read("translations/poexports/de.json"));
    const en = JSON.parse(read("translations/en.json"));
    const texts = new Set();
    for (const error of ["history not cleared", "history partially cleared", "history clear outcome unknown"]) {
        const s = panel();
        s.clearAll();
        s.requests.shift().done({ error });
        const text = s.errors[0];
        assert.ok(de[text]?.[text]);
        assert.ok(en.some(entry => entry.term === text));
        texts.add(text);
    }
    assert.equal(texts.size, 3);
});

test("Die Teilmeldung nennt auch auf Deutsch den Ordner und alle verbliebenen Dateiarten", () => {
    const de = JSON.parse(read("translations/poexports/de.json"));
    const en = JSON.parse(read("translations/en.json"));
    const s = panel();
    s.I18n.tr = term => {
        assert.ok(en.some(entry => entry.term === term));
        assert.ok(de[term]?.[term]);
        return de[term][term];
    };
    const ordner = "/Zwischenablage in /Eigene Ablage/alpe/clipboard";
    s.clearAll();
    s.requests.shift().done({ error: "history partially cleared: db.corrupt*, image copies in " + ordner });
    assert.equal(s.errors[0], "Nur teilweise gelöscht. Prüfe db.corrupt*, Bildkopien in " + ordner + ".");
    assert.match(s.details[0], /persönliche Daten/);
    assert.ok(s.details[0].includes(ordner));
});
