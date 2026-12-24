import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";
import test from "node:test";

const read = path => readFileSync(new URL(path, import.meta.url), "utf8");
const source = read("../Services/PortalService.qml");
const functions = ["getSystemProfileImage", "lookForProfileImage"].map(name => source.match(new RegExp(`^ {4}function ${name}\\([\\s\\S]*?^ {4}\\}$`, "m"))[0]);

function portal(state = {}) {
    const service = { icon: "", requests: 0 };
    const context = vm.createContext({
        freedeskAvailable: true,
        accountsServiceAvailable: true,
        profileImage: "",
        systemProfileImage: "",
        pendingProfileImage: "",
        Quickshell: { env: () => "alpe" },
        ShellBackend: {
            sendRequest(method, params, callback) {
                service.requests++;
                callback({ result: { success: true, value: service.icon } });
            }
        },
        ...state
    });
    for (const body of functions)
        vm.runInContext(body, context);
    return { context, service };
}

test("an account image that appears later is found when a view opens", () => {
    const { context, service } = portal();
    context.lookForProfileImage();
    assert.equal(context.profileImage, "");
    service.icon = "/srv/probe/.face";
    context.lookForProfileImage();
    assert.equal(context.profileImage, "/srv/probe/.face");
    context.lookForProfileImage();
    assert.equal(service.requests, 2, "ein vorhandenes Bild wird nicht nochmals erfragt");
});

test("nothing is asked without the service or while an image is being set", () => {
    for (const state of [{ freedeskAvailable: false }, { accountsServiceAvailable: false },{ pendingProfileImage: "/srv/probe/neu.png" }]) {
        const { context, service } = portal(state);
        context.lookForProfileImage();
        assert.equal(service.requests, 0, JSON.stringify(state));
    }
});

test("every view with the account image asks when it opens", () => {
    for (const path of ["../Widgets/UserIdentity.qml", "../Modules/Lock/Widgets/LockAuthWidget.qml", "../Modals/Settings/SettingsSidebar.qml"])
        assert.match(read(path), /^ {4}Component\.onCompleted: PortalService\.lookForProfileImage\(\)$/m, path);
    assert.match(read("../Widgets/UserIdentity.qml"), /^ {4}onLiveChanged: if \(live\)\n {8}PortalService\.lookForProfileImage\(\)$/m);
});
