import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";
import test from "node:test";
import { loadScript } from "./qml-script.mjs";

const read = path => readFileSync(new URL("../" + path, import.meta.url), "utf8");
const source = read("Services/SessionService.qml");
const functions = ["parseEnvVars", "restoreWrapperEnv", "launchDesktopEntry"].map(name => source.match(new RegExp(`^ {4}function ${name}\\([\\s\\S]*?^ {4}\\}$`, "m"))[0]);

function session(env, envVars = "") {
    const launched = [];
    const context = vm.createContext({
        nvidiaCommand: "",
        LaunchUnit: loadScript(new URL("../Common/LaunchUnit.js", import.meta.url)),
        Quickshell: { env: name => env[name] ?? null, execDetached: call => launched.push(call) },
        SessionData: { getAppOverride: () => (envVars ? { envVars } : null) },
        SettingsData: { launchPrefix: "", getCursorEnvironment: () => ({ XCURSOR_SIZE: "24" }) }
    });
    for (const body of functions)
        vm.runInContext(body, context);
    context.launchDesktopEntry({ id: "probe", command: ["probe"] }, false);
    assert.equal(launched.length, 1);
    return { ...launched[0].environment };
}

const own = { HOME: "/srv/probe", ALPE_SHELL_ARENA: "1", ALPE_SHELL_CUDA: "1", ALPE_SHELL_MALLOC: "1" };

test("launched programs do not inherit what alpe sets for itself", () => {
    assert.deepEqual(session(own), {
        XCURSOR_SIZE: "24",
        MALLOC_ARENA_MAX: null, ALPE_SHELL_ARENA: null,
        CUDA_DEVICE_MAX_CONNECTIONS: null, ALPE_SHELL_CUDA: null,
        MALLOC_CONF: null, ALPE_SHELL_MALLOC: null
    });
    assert.deepEqual(session({ HOME: "/srv/probe" }), { XCURSOR_SIZE: "24" }, "Werte aus der Sitzung bleiben unangetastet");
});

test("a value the user sets for a program wins over that", () => {
    const env = session(own, "MALLOC_CONF=narenas:1 CUDA_DEVICE_MAX_CONNECTIONS=4 XCURSOR_SIZE=48");
    assert.equal(env.MALLOC_CONF, "narenas:1");
    assert.equal(env.CUDA_DEVICE_MAX_CONNECTIONS, "4");
    assert.equal(env.XCURSOR_SIZE, "48");
    assert.equal(env.ALPE_SHELL_MALLOC, null);
});

test("programs, terminals and commands started elsewhere get the same clean environment", () => {
    const cases = [
        ["Modals/BrowserPickerModal.qml", 'command: ["sh", "-c", script, "sh", url]'],
        ["Modals/Launcher/Controller.qml", "command: [terminal]"],
        ["ShellMain.qml", 'command: ["sh", "-c", script, "sh", filePath, "file://" + filePath]'],
        ["Services/KeybindsService.qml", 'command: ["sh", "-c", cmd]'],
        ["Services/MuxService.qml", "_terminalPrefix().concat(argv)"]
    ];
    for (const [path, command] of cases) {
        const text = read(path);
        const at = text.indexOf(command);
        assert.ok(at > 0, path);
        const call = text.slice(text.lastIndexOf("execDetached(", at), text.indexOf("});", at));
        assert.match(call, /environment: SessionService\.restoreWrapperEnv\(\{\}\)/, path);
    }
});
