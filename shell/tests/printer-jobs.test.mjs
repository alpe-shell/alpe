import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";

const service = readFileSync(new URL("../Services/CupsService.qml", import.meta.url), "utf8");

test("Neue Aufträge kommen als neues Druckerobjekt an", () => {
    // QML vergleicht die Referenz. Beim selben Objekt zeichnet die offene Druckerseite weder Auftrag noch «Alle löschen».
    const fetchJobs = service.match(/^    function fetchJobsForPrinter\([^)]+\) \{[\s\S]*?^    \}/m)[0];
    const vorher = { name: "Büro", state: "stopped", jobs: [] };
    const anderer = { name: "Flur", state: "idle", jobs: [] };
    const context = vm.createContext({
        printers: { Büro: vorher, Flur: anderer },
        ShellBackend: { sendRequest: (m, p, antwort) => antwort({ result: [{ id: 17 }] }) },
    });
    vm.runInContext(`${fetchJobs}; fetchJobsForPrinter("Büro")`, context);
    assert.notEqual(context.printers.Büro, vorher);
    assert.deepEqual({ ...context.printers.Büro }, { name: "Büro", state: "stopped", jobs: [{ id: 17 }] });
    assert.deepEqual(vorher.jobs, []);
    assert.equal(context.printers.Flur, anderer);
});
