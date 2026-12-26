// Namen von Klangthemen, Ordnern und Audiogeräten sind fremder Text: Sie dürfen weder als Befehl gelten noch eine
// erzeugte Datei ungültig machen. Die Skripte laufen wirklich (sh), in einem Temp-Ordner.
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import vm from "node:vm";

const source = readFileSync(new URL("../Services/AudioService.qml", import.meta.url), "utf8");
const NAMES = ["Ocean", "Zwei Wörter", "Peter's Klang", 'Der "Gute"', "a;touch FALLE;b", "a$(touch FALLE)b", "a`touch FALLE`b",
               "a & touch FALLE & b", "eins=zwei #3 100%", "a\\nb"];

function functionSource(name) {
    const found = source.match(new RegExp(`^    function ${name}\\([^)]*\\)(?:: \\w+)? \\{\\n[\\s\\S]*?^    \\}`, "m"));
    return found?.[0] ?? "";
}

function service(t, functions, extra = {}) {
    const dir = mkdtempSync(join(tmpdir(), "alpe-audio-args-"));
    t.after(() => rmSync(dir, { recursive: true, force: true }));
    const errors = [];
    const context = vm.createContext({
        freebsdAudio: false,
        deviceAliases: {},
        wireplumberConfigPath: join(dir, "config", "wireplumber/wireplumber.conf.d/51-alpe-audio-aliases.conf"),
        Paths: { strip: path => path },
        StandardPaths: { writableLocation: name => join(dir, name), ConfigLocation: "config", GenericDataLocation: "data" },
        SettingsData: { soundsEnabled: true, soundLogin: true },
        notificationsAudioMuted: false,
        loginSoundChecker: {},
        Quickshell: { env: () => undefined },
        Proc: {
            runCommand(id, command, callback) {
                const result = run(dir, command);
                callback(result.stdout, result.status);
            }
        },
        ToastService: { showError: (...args) => errors.push(args) },
        I18n: { tr: text => text },
        log: { debug() {}, warn() {}, error: (...args) => errors.push(args) },
        reloadWireplumberConfig() {},
        markSoundThemeResolved() {},
        ...extra
    });
    for (const name of functions)
        vm.runInContext(functionSource(name), context);
    return { dir, context, errors };
}

function run(dir, command) {
    return spawnSync(command[0], Array.from(command).slice(1), { cwd: dir, encoding: "utf8", env: { PATH: process.env.PATH, HOME: dir } });
}

const fileUrl = path => "file://" + path.split("/").map(encodeURIComponent).join("/");

test("sound themes are found and listed under any name and in any data directory", t => {
    for (const name of NAMES) {
        const { dir, context } = service(t, ["scanSoundThemes", "discoverSoundFiles", "fileUrl"]);
        for (const base of ["eins " + name, "zwei"]) {
            mkdirSync(join(dir, base, "sounds", name, "stereo"), { recursive: true });
            mkdirSync(join(dir, base, "sounds", "freedesktop", "stereo"), { recursive: true });
        }
        const themed = join(dir, "eins " + name, "sounds", name, "stereo");
        const fallback = join(dir, "zwei", "sounds", "freedesktop", "stereo");
        writeFileSync(join(themed, "power-plug.oga"), "");
        writeFileSync(join(dir, "zwei", "sounds", name, "stereo", "bell.wav"), "");
        writeFileSync(join(fallback, "power-plug.oga"), "");
        writeFileSync(join(fallback, "power-unplug.oga"), "");
        context.Quickshell.env = key => key === "XDG_DATA_DIRS" ? `${join(dir, "eins " + name)}::${join(dir, "zwei")}` : undefined;

        context.scanSoundThemes();
        assert.deepEqual(Array.from(context.availableSoundThemes).sort(), [name, "freedesktop"].sort(), name);

        context.discoverSoundFiles(name);
        assert.deepEqual({ ...context.soundFilePaths }, {
            "power-plug": fileUrl(join(themed, "power-plug.oga")),
            "power-unplug": fileUrl(join(fallback, "power-unplug.oga")),
            "message": fileUrl(join(dir, "zwei", "sounds", name, "stereo", "bell.wav"))
        }, name);
        assert.ok(!existsSync(join(dir, "FALLE")), name + " ran as a command");
    }
});

test("without XDG_DATA_DIRS the usual directories are searched, the freedesktop theme only once", t => {
    const { dir, context } = service(t, ["scanSoundThemes", "discoverSoundFiles", "fileUrl"]);
    const commands = [];
    context.Proc.runCommand = (id, command) => commands.push(Array.from(command));
    context.scanSoundThemes();
    context.discoverSoundFiles("freedesktop");
    assert.deepEqual(commands[0].slice(3), ["sh", "/usr/share/sounds", "/usr/local/share/sounds", join(dir, "data", "sounds")]);
    assert.deepEqual(commands[1].slice(3), ["sh", "freedesktop", "/usr/share", "/usr/local/share", join(dir, "data")]);
    assert.match(commands[1][2], /for theme in "\$main_theme" ; do/);
});

// Zeichenkette in SPA-JSON: in Anführungszeichen, «"» und «\» maskiert
const TEXT = '"((?:[^"\\\\\\n]|\\\\["\\\\/bfnrt]|\\\\u[0-9a-fA-F]{4})*)"';

test("device names keep the WirePlumber file valid and come back unchanged", t => {
    const { dir, context, errors } = service(t, ["writeWireplumberConfig", "generateWireplumberConfig", "wireplumberText", "loadDeviceAliases"]);
    const aliases = {};
    for (const [index, name] of [...NAMES, "a\\", "\\\"", "C:\\Temp", "a/b"].entries())
        aliases[["alsa_output.", "bluez_output.", "raop."][index % 3] + index + (index > 5 ? ' "x"' : "")] = name;
    context.deviceAliases = aliases;
    context.writeWireplumberConfig();
    assert.deepEqual(errors, []);

    const lines = readFileSync(context.wireplumberConfigPath, "utf8").split("\n");
    const strings = lines.filter(line => /"(node|device)\.\w+" = /.test(line));
    const count = Object.keys(aliases).length;
    assert.equal(strings.length, 2 * count + 2 * Object.keys(aliases).filter(name => name.startsWith("raop")).length);
    for (const line of strings)
        assert.match(line, new RegExp(`"(node|device)\\.\\w+" = ${TEXT}( \\}.*)?$`));

    context.deviceAliases = {};
    context.loadDeviceAliases();
    assert.deepEqual({ ...context.deviceAliases }, aliases);
    assert.ok(!existsSync(join(dir, "FALLE")));
});

test("ordinary device names are written as before, files up to 1.1.0 are still read", t => {
    const { context } = service(t, ["writeWireplumberConfig", "generateWireplumberConfig", "wireplumberText", "loadDeviceAliases"]);
    context.deviceAliases = { "alsa_output.usb": "Küche & Büro", "raop.x": "Bühne" };
    context.writeWireplumberConfig();
    const text = readFileSync(context.wireplumberConfigPath, "utf8");
    assert.equal(text.split("\n").slice(4).join("\n"), `monitor.alsa.rules = [
  {
    matches = [ { "node.name" = "alsa_output.usb" } ]
    actions = { update-props = { "node.description" = "Küche & Büro" } }
  }
]

# Other device aliases (RAOP, USB, and other devices)
wireplumber.rules = [
  {
    matches = [
      { "node.name" = "raop.x" }
    ]
    actions = {
      update-props = {
        "node.description" = "Bühne"
        "node.nick" = "Bühne"
        "device.description" = "Bühne"
      }
    }
  }
]

`);
    writeFileSync(context.wireplumberConfigPath, 'matches = [ { "node.name" = "alsa_a" } ]\nactions = { update-props = { "node.description" = "C:\\Musik" } }\n');
    context.loadDeviceAliases();
    assert.deepEqual({ ...context.deviceAliases }, { alsa_a: "C:\\Musik" });
});

test("the WirePlumber file is written below a config directory with any name", t => {
    for (const name of NAMES) {
        const { dir, context, errors } = service(t, ["writeWireplumberConfig", "generateWireplumberConfig"]);
        context.StandardPaths.ConfigLocation = name;
        context.wireplumberConfigPath = join(dir, name, "wireplumber/wireplumber.conf.d/x.conf");
        context.writeWireplumberConfig();
        assert.deepEqual(errors, [], name);
        assert.match(readFileSync(context.wireplumberConfigPath, "utf8"), /# No device aliases configured\n\n$/, name);
        assert.ok(!existsSync(join(dir, "FALLE")), name);
    }
});

test("the login sound marker is created once, below a runtime directory with any name", t => {
    for (const name of NAMES) {
        const { dir, context } = service(t, ["playLoginSoundIfApplicable"]);
        const runtime = join(dir, name);
        mkdirSync(runtime);
        context.Quickshell.env = key => ({ XDG_RUNTIME_DIR: runtime, XDG_SESSION_ID: "3" })[key];
        context.playLoginSoundIfApplicable();
        assert.equal(run(dir, context.loginSoundChecker.command).status, 0, name);
        assert.ok(existsSync(join(runtime, "alpe.login-3")), name);
        assert.equal(run(dir, context.loginSoundChecker.command).status, 1, name);
        assert.ok(!existsSync(join(dir, "FALLE")), name);
    }
});
