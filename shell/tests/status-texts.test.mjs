import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";
import test from "node:test";
import { loadScript } from "./qml-script.mjs";

const read = path => readFileSync(new URL(path, import.meta.url), "utf8");

// Der Block in geschweiften Klammern nach START (Funktion oder Bindung) aus einer QML-Datei
function block(source, start) {
    const from = source.indexOf(start);
    assert.notEqual(from, -1, start);
    const open = source.indexOf("{", from);
    let depth = 0;
    for (let i = open; i < source.length; i++) {
        if (source[i] === "{")
            depth++;
        else if (source[i] === "}" && --depth === 0)
            return source.slice(open, i + 1);
    }
    throw new Error("unbalanced: " + start);
}

test("fallback texts that have a translation go through it", () => {
    const I18n = { tr: text => "de:" + text };
    const signal = block(read("../Services/BluetoothService.qml"), "function getSignalStrength(device)");
    const strength = device => vm.runInNewContext(`(function(device) ${signal})`, { I18n })(device);
    assert.equal(strength({ signalStrength: 0 }), "de:Unknown");
    assert.equal(strength(null), "de:Unknown");
    const battery = read("../Modules/Settings/BatteryTab.qml");
    const body = battery.slice(battery.lastIndexOf("text: {", battery.indexOf("BatteryService.formatTimeRemaining()")));
    const remaining = (time, estimated) => vm.runInNewContext(`(function() ${block(body, "text:")})()`,
        { I18n, BatteryService: { formatTimeRemaining: () => time, formatEstimatedTime: () => estimated } });
    assert.equal(remaining("Unknown", ""), "de:Unknown");
    assert.equal(remaining("1 h 20 min", "14:30"), "1 h 20 min (14:30)");
    assert.doesNotMatch(read("../Modules/Notepad/NotepadTabs.qml"), /\|\| "Untitled"/);
});

test("an untitled note is saved as note.txt in every language", () => {
    const body = block(read("../Modules/Notepad/Notepad.qml"), "defaultName: {");
    const name = currentTab => vm.runInNewContext(`(function() ${body})()`, { currentTab, I18n: { tr: text => text === "Untitled" ? "Unbetitelt" : text } });
    assert.equal(name({ title: "Unbetitelt", isTemporary: true }), "note.txt");
    assert.equal(name({ title: "Untitled", isTemporary: true }), "note.txt");
    assert.equal(name({ title: "Einkauf", isTemporary: true }), "Einkauf");
    assert.equal(name({ title: "Unbetitelt", isTemporary: false, filePath: "/a/b.md" }), "b.md");
});

test("dates put the day first where the language does", () => {
    const body = block(read("../Common/I18n.qml"), "function dayMonthFormat()");
    const format = short => vm.runInNewContext(`(function() ${body})()`, { Locale: { ShortFormat: 1 }, locale: () => ({ dateFormat: () => short }) });
    assert.equal(format("dd.MM.yy"), "d. MMM");
    assert.equal(format("dd/MM/yyyy"), "d MMM");
    assert.equal(format("M/d/yy"), "MMM d");
    for (const file of ["ClockCard", "CalendarOverviewCard", "CalendarEventDetail", "CalendarEventEditor"]) {
        const source = read(`../Alpe/Dash/Overview/${file}.qml`);
        assert.match(source, /I18n\.dayMonthFormat\(\)/, file);
        assert.doesNotMatch(source, /Qt\.formatDate\([^)]*MMM/, file);
    }
});

test("the uptime is a translated duration without an English prefix", () => {
    const body = block(read("../Services/DgopService.qml"), "function updateUptime()");
    const run = ago => {
        const context = vm.createContext({ bootTime: new Date(Date.now() - ago * 1000).toISOString(), uptime: "", shortUptime: "", I18n: { duration: seconds => `<${seconds}>` } });
        vm.runInContext(`(function() ${body})()`, context);
        return context.uptime;
    };
    assert.equal(run(14 * 60 + 25), "<840>");
    assert.match(run(20), /^<(19|20|21)>$/);
    for (const file of ["CpuPane", "SystemView"])
        assert.doesNotMatch(read(`../Modules/ProcessList/${file}.qml`), /uptime\.slice/, file);
});

test("lyric colours never read a backdrop that is not there yet", () => {
    const source = read("../Services/MediaAccentService.qml");
    const color = (r, g, b) => ({ r, g, b, a: 1 });
    const context = vm.createContext({
        Hct: loadScript(new URL("../Alpe/Common/Hct.js", import.meta.url)),
        Contrast: loadScript(new URL("../Alpe/Common/Contrast.js", import.meta.url)),
        Theme: { isLightMode: false },
        // die Reihenfolge der Bindungen beim Öffnen der Liedtexte: diese Liste ist noch leer
        lyricsBackgrounds: [],
        backdropColors: [color(0.1, 0.1, 0.12)],
        lyricsChromaMin: 36,
        lyricsContrast: 4.5
    });
    context.Hct.Qt = context.Contrast.Qt = { rgba: (r, g, b, a) => ({ r, g, b, a }) };
    vm.runInContext(`function _readableColor(color, backgrounds) ${block(source, "function _readableColor(")}
        function _readableLyricColor(color) ${block(source, "function _readableLyricColor(")}`, context);
    const result = context._readableLyricColor(color(0.2, 0.3, 0.6));
    assert.ok(context.Contrast.ratio(result, context.backdropColors[0]) >= 4.5);
});

test("the network tile shows nothing switched on without a Wi-Fi device", () => {
    const source = read("../Modules/ControlCenter/Widgets/NetworkTile.qml");
    const tile = service => {
        const context = vm.createContext({
            NetworkService: Object.assign({ networkAvailable: true, networkStatus: "disconnected", wifiEnabled: true, wifiDevices: [], wifiToggling: false }, service),
            I18n: { tr: text => text },
            wifiConnecting: false
        });
        context.status = context.NetworkService.networkStatus;
        context.noWifiDevice = vm.runInContext(/noWifiDevice: (.*)/.exec(source)[1], context);
        const value = name => vm.runInContext(`(function() ${block(source, `\n    ${name}: {`)})()`, context);
        return [value("active"), value("title"), value("subtitle")];
    };
    assert.deepEqual(tile({}), [false, "Not connected", "Wi-Fi not available"]);
    assert.deepEqual(tile({ wifiDevices: [{ name: "wlan0" }] }), [true, "Not connected", "Select network"]);
    assert.deepEqual(tile({ wifiDevices: [{ name: "wlan0" }], wifiEnabled: false }), [false, "WiFi is off", ""]);
    assert.deepEqual(tile({ networkStatus: "ethernet" }), [true, "Ethernet", "Connected"]);
});
