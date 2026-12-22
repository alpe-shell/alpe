import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";
import { loadScript } from "./qml-script.mjs";

const HtmlSanitize = loadScript(new URL("../Common/HtmlSanitize.js", import.meta.url));

test("sanitize keeps the formatting tags and drops everything else", () => {
    assert.equal(HtmlSanitize.sanitize("<b>a</b><i>b</i><br><ul><li>c</li></ul>"), "<b>a</b><i>b</i><br/><ul><li>c</li></ul>");
    assert.equal(HtmlSanitize.sanitize("x<img src=\"https://x.test/p.png\">y"), "xy");
    assert.equal(HtmlSanitize.sanitize("a<script>b</script>c<style>d</style>e<!-- f -->g"), "aceg");
    assert.equal(HtmlSanitize.sanitize("<span style=\"color:red\" onclick=\"x\">t</span>"), "<span>t</span>");
    assert.equal(HtmlSanitize.sanitize("1 < 2"), "1 &lt; 2");
    assert.equal(HtmlSanitize.sanitize(""), "");
});

test("sanitize keeps http, https and mailto links and drops other schemes", () => {
    assert.equal(HtmlSanitize.sanitize("<a href=\"https://x.test/a?b=1&amp;c=2\">l</a>"), "<a href=\"https://x.test/a?b=1&amp;c=2\">l</a>");
    assert.equal(HtmlSanitize.sanitize("<a href='mailto:a@x.test'>m</a>"), "<a href=\"mailto:a@x.test\">m</a>");
    for (const href of ["file:///etc/hostname", "javascript:void(0)", "java&#x09;script:x", "//x.test/a", "data:text/html,x", "https:\\\\x.test"])
        assert.equal(HtmlSanitize.sanitize(`<a href="${href}">l</a>`), "<a>l</a>", href);
});

test("isSafeLink accepts only web and mail links", () => {
    for (const link of ["https://x.test/", "http://x.test/a", "mailto:a@x.test"])
        assert.equal(HtmlSanitize.isSafeLink(link), true, link);
    for (const link of ["file:///home", "x-scheme:abc", "", " ", "https:///x", undefined])
        assert.equal(HtmlSanitize.isSafeLink(link), false, String(link));
});

test("only cached notification images inside the cache folder are deleted", () => {
    const source = readFileSync(new URL("../Services/NotificationService.qml", import.meta.url), "utf8");
    const fn = source.match(/^    function _deleteCachedImage\(imagePath\) \{\n[\s\S]*?^    \}/m)[0].replace(/^    function /, "function ");
    const removed = [];
    const context = vm.createContext({ imageCacheDir: "/c/alpe/notification_images", Quickshell: { execDetached: cmd => removed.push(cmd[2]) } });
    vm.runInContext(fn, context);
    const cases = [
        ["file:///c/alpe/notification_images/notif_1700000000000_12.png", true],
        ["file:///c/alpe/notification_images/../settings.json", false],
        ["file:///c/alpe/notification_images/notif_1_2.png/../../x", false],
        ["file:///c/alpe/notification_images_other/notif_1_2.png", false],
        ["file:///c/alpe/notification_images/sub/notif_1_2.png", false],
        ["/c/alpe/notification_images/notif_1_2.png", false],
        ["", false]
    ];
    for (const [path, expected] of cases) {
        removed.length = 0;
        context._deleteCachedImage(path);
        assert.equal(removed.length === 1, expected, path);
    }
});
