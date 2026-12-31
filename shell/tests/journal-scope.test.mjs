import assert from "node:assert/strict";
import { execFile, execFileSync, spawn } from "node:child_process";
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";
import test from "node:test";
import vm from "node:vm";
import { loadScript } from "./qml-script.mjs";
import { allSources } from "./quelltext.mjs";

// systemd schreibt jede Unit beim Start mit ihrer Beschreibung ins Journal. Ohne --description ist das die ganze Befehlszeile.
// Der Ersatz unten hält genau das fest.
const secret = "should-not-leak";
const read = path => readFileSync(new URL("../" + path, import.meta.url), "utf8");
const session = read("Services/SessionService.qml");
const customActionCommand = vm.runInNewContext(`(function (cmd) {
${session.match(/^ {4}function customActionCommand\(cmd\) \{\n([\s\S]*?)^ {4}\}/m)[1]}})`, { userManagerAvailable: true });

async function withJournal(run) {
    const folder = mkdtempSync(join(tmpdir(), "alpe-test-journal-"));
    const journal = join(folder, "journal");
    try {
        writeFileSync(join(folder, "systemd-run"), `#!/bin/bash
alles="$*"; text=
while [ "\${1#-}" != "$1" ]; do
    case "$1" in --description=*) text="\${1#*=}" ;; --unit) shift ;; --) shift; break ;; esac
    shift
done
echo "Started \${text:-[systemd-run] $alles}." >> "${journal}"
exec "$@"
`, { mode: 0o755 });
        return await run({ folder, env: { PATH: folder + ":/usr/bin:/bin", HOME: folder, LANG: "C.UTF-8" }, lines: () => existsSync(journal) ? readFileSync(journal, "utf8") : "" });
    } finally {
        rmSync(folder, { recursive: true });
    }
}

test("Eigene Befehle für Abmelden und Ausschalten stehen nicht im Journal", () => withJournal(({ env, lines }) => {
    const argv = customActionCommand(`echo ${secret}`);
    assert.equal(execFileSync(argv[0], argv.slice(1), { env, encoding: "utf8" }), secret + "\n");
    assert.match(lines(), /Started alpe-command\./);
    assert.ok(!lines().includes(secret), lines());
}));

test("Ein eigener Updatebefehl steht nicht im Journal", () => withJournal(({ folder, env, lines }) => {
    writeFileSync(join(folder, "kitty"), "#!/bin/sh\necho \"$*\"\n", { mode: 0o755 });
    const shown = execFileSync("bash", [fileURLToPath(new URL("../scripts/alpe-update.sh", import.meta.url)), "launch", "kitty", `echo ${secret}`], { env, encoding: "utf8" });
    assert.ok(shown.includes(secret), "Das Terminal bekommt den Befehl");
    assert.match(lines(), /Started alpe-update\./);
    assert.ok(!lines().includes(secret), lines());
}));

test("Ein neu gestartetes Programm verrät dem Journal weder Umgebung noch Befehlszeile", () => withJournal(async ({ folder, env, lines }) => {
    const script = read("Modules/ProcessList/ProcessActions.qml").match(/restartScript: '(.*)'$/m)[1].replace(/\\(.)/g, "$1");
    const old = spawn("sleep", ["7391"], { env: { PATH: "/usr/bin:/bin", ALPE_PROBE: secret }, stdio: "ignore", detached: true });
    try {
        // Der Ersatz für env merkt sich nur, was ankam
        writeFileSync(join(folder, "env"), `#!/bin/bash\nprintf '%s\\n' "$@" > "${folder}/angekommen"\n`, { mode: 0o755 });
        writeFileSync(join(folder, "setsid"), "#!/bin/bash\nshift\nexec \"$@\"\n", { mode: 0o755 });
        // Nicht synchron: Erst node räumt den beendeten Prozess ab, und darauf wartet das Skript
        await promisify(execFile)("sh", ["-c", script, "sh", String(old.pid), "", "", ""], { env });
        const arrived = readFileSync(join(folder, "angekommen"), "utf8");
        assert.ok(arrived.includes(secret) && arrived.includes("7391"), arrived);
        assert.match(lines(), /Started alpe-restart\./);
        assert.ok(!lines().includes(secret) && !lines().includes("7391"), lines());
    } finally {
        old.kill();
    }
}));

test("Auch ein eigenes Startpräfix mit systemd-run bekommt eine Beschreibung", () => {
    const unit = loadScript(new URL("../Common/LaunchUnit.js", import.meta.url));
    const described = unit.withDescription("systemd-run --user --scope");
    assert.equal(described, "systemd-run --description=alpe-launch --user --scope");
    assert.deepEqual([...unit.prefixArgs(described, "probe", "x")], ["systemd-run", "--unit=app-alpe-probe-x", "--description=alpe-launch", "--user", "--scope"]);
    for (const same of ["", "uwsm app --", "systemd-run --description=mein --scope", "mein-systemd-run --scope"])
        assert.equal(unit.withDescription(same), same);
    assert.equal(session.match(/LaunchUnit\.withDescription\(/g).length, session.match(/userPrefix\.length > 0 \?/g).length);
});

test("Das Muster einer ungültigen Mitteilungsregel steht nur mit seiner Länge im Protokoll", () => {
    const lines = read("Services/NotificationService.qml").split("\n").filter(line => line.includes("invalid notification rule regex"));
    assert.equal(lines.length, 1);
    assert.doesNotMatch(lines[0], /pattern(?!\.length)/);
});

test("Kein Aufruf von systemd-run in der Oberfläche ohne Beschreibung", () => {
    const sources = [...allSources().map(({ path, text }) => [path, text]), ["scripts/alpe-update.sh", read("scripts/alpe-update.sh")]];
    const calls = sources.flatMap(([path, text]) => [...text.matchAll(/systemd-run (?=-)[^"\n]*|"systemd-run", "-[^\]\n]*/g)].map(match => [path, match[0]]));
    assert.ok(calls.length >= 3, "Die Suche muss greifen");
    for (const [path, call] of calls)
        assert.match(call, /--description/, `${path}: ${call}`);
});
