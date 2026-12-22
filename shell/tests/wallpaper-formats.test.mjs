import assert from "node:assert/strict";
import test from "node:test";
import { loadScript } from "./qml-script.mjs";

const formats = loadScript(new URL("../Common/WallpaperFormats.js", import.meta.url));

test("isVideo reads the file extension only", () => {
    const cases = [["/fixtures/me/Videos/rain.MP4", true], ["/fixtures/me/clip.webm", true], ["file:///fixtures/me/a b/loop.mkv", true], ["/fixtures/me/sea.png", false], ["/fixtures/me/movie.mp4.d/still", false], ["/fixtures/me/noext", false], ["#1e1e2e", false], ["", false]];
    for (const [path, expected] of cases)
        assert.equal(formats.isVideo(path), expected, path);
});
