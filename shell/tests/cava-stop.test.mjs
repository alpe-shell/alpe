import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";

// cava 1.0 endet mit PipeWire nicht auf SIGTERM: blieb es stehen, wartete jeder Neustart der Shell 10 s darauf.
test("a cava that ignores SIGTERM is gone shortly after it", async () => {
    const source = readFileSync(new URL("../Services/CavaService.qml", import.meta.url), "utf8");
    const found = source.match(/command: \["sh", "-c", `(cat <<'CAVACONF'[^`]*)`\]/);
    assert.ok(found, "command of cavaProcess");
    const dir = mkdtempSync(join(tmpdir(), "alpe-cava-test-"));
    try {
        const conf = join(dir, "cava.conf");
        writeFileSync(join(dir, "cava"), '#!/bin/sh\ntrap "" TERM\n[ "$1" = -p ] && [ -s "$2" ] || exit 7\necho "$$"\nwhile :; do sleep 0.1; done\n', { mode: 0o755 });
        const child = spawn("sh", ["-c", found[1].replaceAll("${root._confPath}", conf)], { env: { ...process.env, PATH: `${dir}:${process.env.PATH}` } });
        const cava = Number(await new Promise((resolve, reject) => {
            child.stdout.once("data", data => resolve(String(data)));
            child.once("exit", code => reject(new Error("ended early: " + code)));
        }));
        const ended = new Promise(resolve => child.removeAllListeners("exit").once("exit", () => resolve(true)));
        child.kill("SIGTERM");
        const inTime = await Promise.race([ended, new Promise(resolve => setTimeout(() => resolve(false), 3000))]);
        // timeout beendet mit SIGKILL auch sich selbst. cava ist dann tot, steht aber als Zombie da, bis der erste Prozess es
        // abholt; process.kill(cava, 0) hielt es so lange für laufend.
        const alive = () => {
            try {
                return !/\) [ZX]/.test(readFileSync(`/proc/${cava}/stat`, "utf8"));
            } catch {
                return false;
            }
        };
        for (const until = Date.now() + 1000; alive() && Date.now() < until;)
            await new Promise(resolve => setTimeout(resolve, 20));
        const running = alive();
        if (running)
            process.kill(cava, "SIGKILL");
        assert.ok(inTime && !running, "cava still runs");
    } finally {
        rmSync(dir, { recursive: true, force: true });
    }
});
