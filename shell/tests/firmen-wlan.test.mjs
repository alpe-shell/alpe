// Firmen- und Hochschul-WLAN: Der Dialog verlangt die Domain des Anmeldeservers und reicht sie samt Zertifikat weiter.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";
import test from "node:test";

const read = path => readFileSync(new URL("../" + path, import.meta.url), "utf8");
const modal = read("Modals/WifiPasswordModal.qml");
const service = read("Services/BackendNetworkService.qml");

function property(name) {
    const line = modal.match(new RegExp(`readonly property bool ${name}: (.*)`));
    assert.ok(line, name);
    return line[1];
}

function method(source, name) {
    const start = source.indexOf(`    function ${name}(`);
    assert.ok(start >= 0, name);
    return source.slice(start, source.indexOf("\n    }", start) + 6);
}

function given(values) {
    const context = vm.createContext({ requiresEnterprise: true, isVpnPrompt: false, isPromptMode: false, eapMethodValue: "peap", wifiDomainInput: "", wifiCACertPath: "", ...values });
    context.showAnonField = vm.runInContext(property("showAnonField"), context);
    context.showServerCheck = vm.runInContext(property("showServerCheck"), context);
    context.domainPlausible = vm.runInContext(property("domainPlausible"), context);
    return vm.runInContext(property("serverCheckGiven"), context);
}

test("Ohne Domain bleibt «Verbinden» gesperrt, auch mit Zertifikat", () => {
    assert.equal(given({}), false);
    assert.equal(given({ wifiDomainInput: "   " }), false);
    assert.equal(given({ wifiDomainInput: "radius" }), false);
    assert.equal(given({ wifiDomainInput: "radius", wifiCACertPath: "/tmp/ca.pem" }), false);
    assert.equal(given({ wifiDomainInput: "radius.example.test" }), true);
    assert.equal(given({ wifiDomainInput: "a.example.test; b.example.test" }), true);
    assert.equal(given({ wifiCACertPath: "/tmp/ca.pem" }), false, "die Datei kann die einer öffentlichen Stelle sein");
    assert.equal(given({ wifiDomainInput: "radius.example.test", wifiCACertPath: "/tmp/ca.pem" }), true);
    for (const name of ["ttls", "tls"])
        assert.equal(given({ eapMethodValue: name }), false, name);
    assert.match(modal, /usernameInput\.text\.length > 0 && passwordInput\.text\.length > 0 && serverCheckGiven/);
});

test("Wo es kein Zertifikat gibt, verlangt der Dialog keines", () => {
    assert.equal(given({ requiresEnterprise: false }), true);
    assert.equal(given({ eapMethodValue: "pwd" }), true);
    assert.equal(given({ isPromptMode: true }), true);
    assert.equal(given({ isVpnPrompt: true }), true);
});

test("Domain, Zertifikat und «versteckt» kommen beim Dienst an", () => {
    const sent = [];
    const context = vm.createContext({
        networkAvailable: true, isConnecting: false, effectiveWifiDevice: "", wifiEnabled: true,
        ShellBackend: { apiVersion: 99, sendRequest: (name, params) => sent.push([name, params]) }
    });
    vm.runInContext(method(service, "connectToWifi"), context);
    context.connectToWifi("Firma", "geheim", "ich", "", "radius.example.test", false, "peap", "mschapv2", "/tmp/ca.pem");
    context.isConnecting = false;
    context.connectToWifi("Versteckt", "geheim", "", "", "", true);
    assert.equal(sent.length, 2);
    assert.equal(sent[0][1].domainSuffixMatch, "radius.example.test");
    assert.equal(sent[0][1].caCertPath, "/tmp/ca.pem");
    assert.equal("hidden" in sent[0][1], false);
    assert.equal(sent[1][1].hidden, true);
    assert.equal("caCertPath" in sent[1][1], false);
});

test("Jede Ablehnung des Dienstes hat ihren Satz", () => {
    const context = vm.createContext({ I18n: { tr: text => text } });
    vm.runInContext(method(service, "enterpriseWifiErrorText"), context);
    const errors = read("../core/internal/server/network/backend_networkmanager_wifi_server.go").match(/enterprise-wifi: [^"]+/g).filter(text => !text.includes("…"));
    assert.equal(errors.length, 7);
    const texts = errors.map(text => context.enterpriseWifiErrorText("connect: " + text));
    assert.equal(new Set(texts).size, 7);
    assert.ok(texts.every(text => text.length > 20));
    assert.equal(context.enterpriseWifiErrorText("bad credentials"), "");
    assert.equal(context.enterpriseWifiErrorText(undefined), "");
});

test("Eine abgelehnte Profiländerung beendet den Versuch mit einem Hinweis", () => {
    for (const [reason, expected] of [["server check not saved", "could not be saved"], ["saved profile is not 802.1X", "personal network"]]) {
        const notices = [];
        const context = vm.createContext({
            networkAvailable: true, isConnecting: false, effectiveWifiDevice: "",
            I18n: { tr: text => text.includes("%1") ? { arg: name => text.replace("%1", name) } : text },
            ShellBackend: { apiVersion: 99, sendRequest(name, params, done) {
                assert.equal(name, "network.wifi.connect");
                assert.equal(params.domainSuffixMatch, "radius.example.test");
                done({ error: "enterprise-wifi: " + reason });
            } },
            ToastService: { showError: (title, detail) => notices.push([title, detail]) }
        });
        vm.runInContext(method(service, "enterpriseWifiErrorText") + "\n" + method(service, "connectToWifi"), context);
        context.connectToWifi("Firma", "", "", "", "radius.example.test");
        assert.equal(context.connectionStatus, "failed");
        assert.equal(context.isConnecting, false);
        assert.equal(context.pendingConnectionSSID, "");
        assert.equal(notices.length, 1);
        assert.ok(notices[0][0].includes("Firma"));
        assert.ok(notices[0][1].includes(expected));
    }
});

test("Die Rückfrage nach dem Passwort verlangt nach einem versteckten Netz nicht nochmals den Namen", () => {
    const context = vm.createContext({ isHiddenNetwork: true, savePasswordCheckbox: {}, open() {}, Qt: { callLater() {} } });
    vm.runInContext(method(modal, "showFromPrompt"), context);
    context.showFromPrompt("t", "Versteckt", "802-11-wireless-security", ["psk"], [], "wrong-password", "802-11-wireless", "Versteckt", "", []);
    assert.equal(context.isHiddenNetwork, false);
    assert.equal(context.wifiPasswordSSID, "Versteckt");
});

test("Beim Schliessen vergisst der Dialog das gewählte Zertifikat", () => {
    const reset = modal.slice(modal.indexOf("onShouldBeVisibleChanged"));
    assert.match(reset.slice(0, reset.indexOf("\n    }")), /wifiCACertPath = "";/);
});
