// Namen von Symbol- und Zeigerthemen und Ordnernamen sind fremder Text: Sie dürfen weder als Befehl noch als Teil eines
// sed-Musters gelten. Die Skripte laufen wirklich (sh, sed), in einem Temp-Ordner; gsettings, dconf und xrdb sind Attrappen.
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { chmodSync, existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import vm from "node:vm";
import { loadScript } from "./qml-script.mjs";

const source = readFileSync(new URL("../Common/SettingsData.qml", import.meta.url), "utf8");
const GSettings = loadScript(new URL("../Common/GSettings.js", import.meta.url));
const NAMES = ["Papirus-Dark", "Zwei Wörter", "Peter's Zeiger", 'Der "Gute"', "a;touch FALLE;b", "a$(touch FALLE)b", "a`touch FALLE`b",
               "a & touch FALLE & b", "a/b", "a\\nb", "1:2", "a,b"];

function functionSource(name) {
    const found = source.match(new RegExp(`^    function ${name}\\([^)]*\\)(?:: \\w+)? \\{\\n[\\s\\S]*?^    \\}`, "m"));
    return found?.[0] ?? "";
}

// home: Name des Ordners, unter dem HOME, Einstellungen und Daten liegen
function settings(t, functions, home = "heim") {
    const dir = mkdtempSync(join(tmpdir(), "alpe-theme-name-"));
    t.after(() => rmSync(dir, { recursive: true, force: true }));
    const base = join(dir, home);
    mkdirSync(join(base, "config"), { recursive: true });
    mkdirSync(join(dir, "bin"));
    for (const tool of ["dconf", "gsettings", "xrdb"]) {
        writeFileSync(join(dir, "bin", tool), "#!/bin/sh\nexit 0\n");
        chmodSync(join(dir, "bin", tool), 0o755);
    }
    mkdirSync(join(dir, "leer"));
    const start = (command, environment = {}) => spawnSync(command[0], Array.from(command).slice(1),
        { cwd: dir, encoding: "utf8", env: { PATH: join(dir, "bin") + ":/usr/bin:/bin", HOME: join(dir, "leer"), ...environment } });
    const failures = [];
    const context = vm.createContext({
        GSettings,
        _configDir: join(base, "config"),
        _homeUrl: "file://" + base, // liest nur der Stand vor der Korrektur (Gegenprobe)
        systemDefaultCursorTheme: "",
        qtengineActive: false,
        Paths: { strip: path => path },
        StandardPaths: { writableLocation: name => name ? join(base, name) : base, HomeLocation: "", GenericDataLocation: "data" },
        SessionData: { saveSettings() {} },
        Quickshell: {
            env: () => undefined,
            execDetached(call) {
                const result = call.command ? start(call.command, call.environment) : start(call);
                if (result.stderr)
                    failures.push(result.stderr);
            }
        },
        Proc: {
            runCommand(id, command, callback) {
                const result = start(command);
                callback(result.stdout, result.status);
            }
        }
    });
    for (const name of [...functions, "_runIconThemeScript"])
        vm.runInContext(functionSource(name), context);
    return { dir, base, context, failures, trapped: () => existsSync(join(dir, "FALLE")) };
}

test(".Xresources gets the cursor theme literally and is left alone when nothing changed", t => {
    for (const name of NAMES) {
        const { base, context, failures, trapped } = settings(t, ["updateXResources"], name.replace("/", "_"));
        const file = join(base, ".Xresources");
        writeFileSync(file, "Xft.dpi: 96\nXcursor.theme: Alt\nXcursor.size: 24\n");
        context.cursorSettings = { theme: name, size: 32 };
        context.updateXResources();
        assert.equal(readFileSync(file, "utf8"), `Xft.dpi: 96\nXcursor.theme: ${name}\nXcursor.size: 32\n`, name);
        context.updateXResources();
        assert.equal(readdirSync(base).filter(entry => entry.startsWith(".Xresources.backup")).length, 1, name);
        assert.deepEqual(failures, [], name);
        assert.ok(!trapped(), name + " ran as a command");
    }
});

// Was Qt aus einer Zeile seiner INI-Datei liest: ohne Anführungszeichen endet der Wert bei «;», «,» trennt eine Liste
function qtValue(line) {
    const value = line.slice(line.indexOf("=") + 1);
    if (value.startsWith('"'))
        return JSON.parse(value);
    assert.doesNotMatch(value, /[;,"\\]/, "unquoted: " + value);
    return value;
}

test("qt5ct and qt6ct get the icon theme literally: replaced, added to the section, new section, new file", t => {
    const cases = ["[Appearance]\nicon_theme=Alt\nstyle=Fusion\n", "[Appearance]\nstyle=Fusion\n", "[Fonts]\nfixed=x\n", null];
    for (const name of NAMES) {
        for (const before of cases) {
            const { context, failures, trapped } = settings(t, ["qtIniValue", "updateQtIconTheme"]);
            const files = ["qt5ct", "qt6ct"].map(tool => join(context._configDir, tool, tool + ".conf"));
            for (const file of files) {
                mkdirSync(join(file, ".."), { recursive: true });
                if (before !== null)
                    writeFileSync(file, before);
            }
            context.updateQtIconTheme(name);
            for (const file of files) {
                const lines = readFileSync(file, "utf8").split("\n");
                const themes = lines.filter(line => line.startsWith("icon_theme="));
                assert.equal(themes.length, 1, name);
                assert.equal(qtValue(themes[0]), name);
                assert.deepEqual(lines.filter(line => !line.startsWith("icon_theme=") && line && line !== "[Appearance]"),
                                 (before ?? "").split("\n").filter(line => !line.startsWith("icon_theme=") && line && line !== "[Appearance]"), name);
            }
            assert.deepEqual(failures, [], name);
            assert.ok(!trapped(), name + " ran as a command");
        }
    }
});

test("ordinary icon theme names stay without quotes in the Qt files", t => {
    const { context } = settings(t, ["qtIniValue", "updateQtIconTheme"]);
    for (const name of ["Papirus-Dark", "Zwei Wörter", "Peter's", "a & b", "a/b"]) {
        context.updateQtIconTheme(name);
        assert.equal(readFileSync(join(context._configDir, "qt6ct/qt6ct.conf"), "utf8"), `[Appearance]\nicon_theme=${name}\n`);
    }
});

test("the icon theme reaches GTK and Qt below a config directory with any name", t => {
    for (const name of NAMES) {
        const { context, failures, trapped } = settings(t, ["_writeGtkIconTheme", "qtIniValue", "updateQtIconTheme"], name.replace("/", "_"));
        context._writeGtkIconTheme("Papirus");
        context.updateQtIconTheme("Papirus");
        for (const version of ["gtk-3.0", "gtk-4.0"])
            assert.equal(readFileSync(join(context._configDir, version, "settings.ini"), "utf8"), "[Settings]\ngtk-icon-theme-name=Papirus\n", name);
        for (const tool of ["qt5ct", "qt6ct"])
            assert.equal(readFileSync(join(context._configDir, tool, tool + ".conf"), "utf8"), "[Appearance]\nicon_theme=Papirus\n", name);
        assert.deepEqual(failures, [], name);
        assert.ok(!trapped(), name + " ran as a command");
    }
});

test("a login profile that changes the arguments does not get between the icon theme and its files", t => {
    const { dir, context, failures } = settings(t, ["_writeGtkIconTheme", "qtIniValue", "updateQtIconTheme"]);
    writeFileSync(join(dir, "leer", ".profile"), "set -- fremd falsch\n");
    context._writeGtkIconTheme("Papirus");
    context.updateQtIconTheme("Papirus");
    assert.equal(readFileSync(join(context._configDir, "gtk-4.0/settings.ini"), "utf8"), "[Settings]\ngtk-icon-theme-name=Papirus\n");
    assert.equal(readFileSync(join(context._configDir, "qt6ct/qt6ct.conf"), "utf8"), "[Appearance]\nicon_theme=Papirus\n");
    assert.deepEqual([failures, existsSync(join(dir, "fremd"))], [[], false]);
});

test("GTK gets the icon theme literally, also into an existing file", t => {
    for (const name of NAMES) {
        const { context, trapped } = settings(t, ["_writeGtkIconTheme"]);
        const file = join(context._configDir, "gtk-3.0", "settings.ini");
        mkdirSync(join(file, ".."), { recursive: true });
        writeFileSync(file, "[Settings]\ngtk-icon-theme-name=Alt\ngtk-font-name=x\n");
        context._writeGtkIconTheme(name);
        assert.equal(readFileSync(file, "utf8"), `[Settings]\ngtk-icon-theme-name=${name}\ngtk-font-name=x\n`);
        assert.ok(!trapped(), name);
    }
});

test("icon and cursor themes are listed from data directories with any name", t => {
    for (const name of NAMES.filter(entry => !entry.includes("/") && !entry.includes(":"))) {
        const { base, context, trapped } = settings(t, ["detectAvailableIconThemes", "detectAvailableCursorThemes"], name);
        const first = join(base, "eins " + name);
        mkdirSync(join(first, "icons", name), { recursive: true });
        mkdirSync(join(base, "data", "icons", "Zeiger " + name, "cursors"), { recursive: true });
        mkdirSync(join(base, ".icons", "Daheim", "cursors"), { recursive: true });
        context.Quickshell.env = key => key === "XDG_DATA_DIRS" ? `${first}::${join(base, "fehlt")}` : undefined;
        context.detectAvailableIconThemes();
        context.detectAvailableCursorThemes();
        assert.deepEqual(Array.from(context.availableIconThemes).slice(1).sort(), [name, "Daheim", "Zeiger " + name].sort(), name);
        assert.deepEqual(Array.from(context.availableCursorThemes).slice(1).sort(), ["Daheim", "Zeiger " + name].sort(), name);
        assert.ok(!trapped(), name + " ran as a command");
    }
});
