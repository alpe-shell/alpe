import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { loadScript } from "./qml-script.mjs";

const formats = loadScript(new URL("../Common/WallpaperFormats.js", import.meta.url));

test("one decoder thread only for videos it surely keeps up with", () => {
    const cases = [
        // sortsFrames, Breite, Höhe, Bilder je Sekunde, Bit je Sekunde
        [[true, 3440, 1440, 30, 1646539], true, "das ausgelieferte Video"],
        [[true, 1920, 1080, 60, 10000000], true, "Full HD mit 60 Bildern"],
        [[true, 3840, 2160, 30, 6500000], true, "4K mit 30 Bildern und mässiger Datenrate"],
        [[true, 3840, 2160, 60, 3000000], false, "zu viele Bildpunkte"],
        [[true, 3840, 2160, 30, 20000000], false, "zu hohe Datenrate"],
        [[false, 1280, 720, 30, 1000000], false, "MPEG-4 vertauscht so die Bilder"],
        [[true, 1920, 1080, 30, 0], false, "Datenrate unbekannt, etwa bei mkv"],
        [[true, 1920, 1080, undefined, 2000000], false, "Bildrate unbekannt"],
        [[true, undefined, undefined, 30, 2000000], false, "Grösse unbekannt"],
    ];
    for (const [args, expected, name] of cases)
        assert.equal(formats.fitsOneDecoderThread(...args), expected, name);
});

test("a video with one decoder thread starts at its first frame, a heavy one reopens with all threads", () => {
    // Ohne den Sprung an den Anfang blieb das ausgelieferte Video im ersten Durchlauf stehen
    const source = readFileSync(new URL("../Modules/VideoWallpaperLayer.qml", import.meta.url), "utf8");
    const body = source.match(/\n    function checkDecoderLoad\(\) \{\n([\s\S]*?)\n    \}\n/)[1];
    const check = (width, height, seekable, switching = false) => {
        const steps = [];
        const values = { size: { width, height }, codec: "h264", rate: 30, bits: 2000000 };
        const player = { seekable, metaData: { value: key => values[key] }, set position(value) { steps.push(`position ${value}`); } };
        const scope = {
            oneDecoderThread: true, switching, screenName: "", player, WallpaperFormats: formats, log: { info() {} },
            set reopening(value) { steps.push(`reopening ${value}`); },
            useOneDecoderThread(wanted) { steps.push(`one thread ${wanted}`); },
            MediaMetaData: { Resolution: "size", VideoCodec: "codec", VideoFrameRate: "rate", VideoBitRate: "bits" },
            MediaFormat: { VideoCodec: { H264: "h264", H265: "", VP8: "", VP9: "", AV1: "" } },
        };
        new Function("scope", `with (scope) {\n${body}\n}`)(scope);
        return steps;
    };
    const reopened = ["reopening true", "one thread false", "reopening false"];
    assert.deepEqual(check(3440, 1440, true), ["position 0"]);
    assert.deepEqual(check(3440, 1440, false), reopened, "ohne Sprung fehlte der Anfang");
    assert.deepEqual(check(7680, 4320, true), reopened);
    assert.deepEqual(check(7680, 4320, true, true), [], "beim Wechsel zählen die Angaben des bisherigen Videos nicht");
});

test("after a heavy video the next one starts with one decoder thread again", () => {
    // Beim Setzen der Quelle meldet Qt das bisherige Video nochmals als geladen; dessen Prüfung nähme den einen Faden zurück
    const source = readFileSync(new URL("../Modules/VideoWallpaperLayer.qml", import.meta.url), "utf8");
    const body = source.match(/\n    function syncSource\(\) \{\n([\s\S]*?)\n    \}\n/)[1];
    const steps = [];
    let playing = "/srv/probe/schwer.mp4";
    const scope = {
        settled: true, switching: false, wantedSource: "/srv/probe/leicht.mp4", WallpaperFormats: formats,
        useOneDecoderThread(wanted) { steps.push(`one thread ${wanted}`); },
        get playingSource() { return playing; },
        set playingSource(value) { playing = value; steps.push(`source, switching ${scope.switching}`); }
    };
    new Function("scope", `with (scope) {\n${body}\n}`)(scope);
    assert.deepEqual(steps, ["one thread true", "source, switching true"]);
    assert.equal(scope.switching, false);
    assert.equal(playing, "/srv/probe/leicht.mp4");
});

test("isVideo reads the file extension only", () => {
    const cases = [["/fixtures/me/Videos/rain.MP4", true], ["/fixtures/me/clip.webm", true], ["file:///fixtures/me/a b/loop.mkv", true], ["/fixtures/me/sea.png", false], ["/fixtures/me/movie.mp4.d/still", false], ["/fixtures/me/noext", false], ["#1e1e2e", false], ["", false]];
    for (const [path, expected] of cases)
        assert.equal(formats.isVideo(path), expected, path);
});
