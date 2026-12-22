import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";

// Die Abstände der simulierten Zeilen variieren wie bei einem Schriftwechsel.
// Die Entscheidungen über Nachführen, Position und Umbruch trifft das Produkt.
const pane = readFileSync(new URL("../Alpe/Dash/Media/AlpeLyricsPane.qml", import.meta.url), "utf8");
function view() {
    const rows = [{ index: 0, y: 300, height: 70 }, { index: 1, y: 380, height: 90 }];
    const transcript = {
        moving: false, width: 300, height: 200, spacing: 10, contentY: 275, originY: -16, contentHeight: 950,
        forceLayout() {},
        indexAt(x, y) { return rows.findIndex(row => y >= row.y && y < row.y + row.height); },
        itemAtIndex(i) { return rows[i]; },
        positionViewAtIndex(i, mode) {
            this.contentY = rows[i].y + (mode === 0 ? 0 : (rows[i].height - this.height) / 2);
        },
        positionViewAtBeginning() { this.contentY = this.originY; },
        positionViewAtEnd() { this.contentY = this.originY + this.contentHeight - this.height; }
    };
    const context = vm.createContext({
        currentRow: 1, readingRow: -1, readingOffset: 0, hasText: true, plainStartPending: false,
        synced: true, rows: ["Anfang", "Ende"], transcript, glide: { stop() {} }, ListView: { Beginning: 0, Center: 1 }
    });
    for (const name of ["rememberReading", "follow"]) {
        const block = pane.match(new RegExp("^    function " + name + "\\([^)]*\\) \\{[\\s\\S]*?^    \\}", "m"));
        assert.ok(block, name);
        vm.runInContext(block[0], context);
    }
    return { context, transcript, rows };
}

test("Zwischen zwei Zeilen bleibt die zuletzt gelesene beim Umbruch am selben Ort", () => {
    const { context, transcript, rows } = view();
    context.rememberReading();
    assert.equal(context.readingRow, 0);
    assert.equal(context.readingOffset, -40);
    rows[0].y = 510;
    rows[0].height = 114;
    transcript.height = 330;
    context.follow(false);
    assert.equal(transcript.contentY, 442);
    context.readingRow = -1;
    context.follow(false);
    assert.equal(transcript.contentY, 260);
});

test("Die Leseposition bleibt im verfügbaren Bereich, auch wenn dieser kleiner wird", () => {
    const { context, transcript, rows } = view();
    context.rememberReading();
    rows[0].y = 1610;
    context.follow(false);
    assert.equal(transcript.contentY, 734);
    transcript.contentHeight = 105;
    context.follow(false);
    assert.equal(transcript.contentY, -16);
});

test("Klartext beginnt einmal oben und lässt anschliessend manuelles Lesen zu", () => {
    const { context, transcript } = view();
    context.synced = false;
    context.plainStartPending = true;
    context.follow(false);
    assert.equal(transcript.contentY, -16);
    assert.equal(context.plainStartPending, false);
    transcript.contentY = 167;
    context.follow(false);
    assert.equal(transcript.contentY, 167);
    context.plainStartPending = true;
    context.rememberReading();
    context.follow(false);
    assert.equal(transcript.contentY, 167);
});

test("Ein laufender Wisch wird nicht durch eine neue Ausrichtung unterbrochen", () => {
    const { context, transcript } = view();
    transcript.moving = true;
    context.follow(false);
    assert.equal(transcript.contentY, 275);
});

test("Beim direkten Öffnen teilen sich Text und fokussierte Taste den freien Ausschnitt", () => {
    const chrome = readFileSync(new URL("../Alpe/Dash/Media/AlpeChrome.qml", import.meta.url), "utf8");
    const block = chrome.match(/function heightBesideButton\(view\) \{[\s\S]*?^    \}/m);
    assert.ok(block);
    for (const [height, stageHeight] of [[165, 157], [173, 165], [235, 220], [243, 220], [268, 220], [285, 237]]) {
        const viewport = { height, revealInsetTop: 4, revealInsetBottom: 4 };
        const context = vm.createContext({
            stageHeight, compact: true, controls: { spacing: 16 }, lyricsButton: { y: 0, height: 48 },
            DashMetrics: { mediaReferenceCompactStageHeight: 220 },
            Theme: { spacingS: 8, spacingXL: 24, minimumTouchTargetSize: 48 }
        });
        vm.runInContext(block[0], context);
        assert.equal(context.heightBesideButton(null), stageHeight);
        context.compact = false;
        assert.equal(context.heightBesideButton(viewport), stageHeight);
        context.compact = true;
        const available = context.heightBesideButton(viewport);
        if (height > 268) {
            assert.equal(available, stageHeight);
            continue;
        }
        assert.ok(available >= 72 + 2 * 8, "Zweizeiliger Hinweis mit Innenabstand");
        assert.equal(4 + available + 16 + 48 + 8, height);
        context.lyricsButton.y = 56;
        assert.equal(context.heightBesideButton(viewport), Math.max(48, available - 56));
    }
});

test("Bei 248 × 360 bleibt auch das erste Wort des Ausfallhinweises über der Taste", () => {
    const chrome = readFileSync(new URL("../Alpe/Dash/Media/AlpeChrome.qml", import.meta.url), "utf8");
    const [box, label] = chrome.slice(chrome.indexOf("id: missingNotice"), chrome.indexOf("AlpeLyricsPane {")).split("StyledText {");
    const root = { lowView: true, besideHeight: 165 - 4 - 16 - 48 - 8 };
    const Text = { Fit: 1, FixedSize: 0, ElideNone: 2, ElideRight: 3 };
    const Theme = { spacingXS: 4, spacingS: 8, spacingL: 16 };
    const context = vm.createContext({ root, Text, Theme, implicitWidth: 294.484375 });
    const value = (qml, key, fallback) => {
        const expression = qml.match(new RegExp("^ +" + key + ": (.+)", "m"))?.[1];
        return vm.runInContext(expression ?? fallback, context);
    };
    // Qt bei 200 % und Fensterbreiten 248, 218 und 288. Die letzte Karte passt schon ohne Anpassung.
    for (const [width, extra, implicitHeight, paintedWidth, paintedHeight] of [
        [160, 8, 108, 151.609375, 66], [130, 8, 108, 116.640625, 52], [200, 4, 72, 163.265625, 72]
    ]) {
        const missingText = { implicitWidth: context.implicitWidth, implicitHeight, paintedHeight };
        Object.assign(context, { implicitHeight, missingText, stage: { width }, parent: { width }, modeRow: { extra } });
        missingText.height = value(label, "height", "implicitHeight");
        const height = value(box, "height");
        assert.ok(height <= root.besideHeight, "Der Hintergrund verdrängt die erste Zeile");
        assert.ok(height >= missingText.height + 2 * Theme.spacingS && missingText.height >= paintedHeight);
        context.inset = value(box, "readonly property real inset");
        context.narrow = value(box, "readonly property bool narrow", "false");
        context.parent = context.missingNotice = { width: value(box, "width"), inset: context.inset, narrow: context.narrow };
        assert.ok(value(label, "width") >= paintedWidth, "Beide Zeilen passen in die Karte");
    }
    assert.equal(value(label, "fontSizeMode"), Text.Fit);
    assert.equal(value(label, "elide"), Text.ElideNone);
    root.lowView = false;
    context.implicitHeight = 108;
    assert.equal(value(label, "height"), 108);
    assert.equal(value(label, "fontSizeMode"), Text.FixedSize);
});

test("Überhohe Strophen beginnen oben, passende bleiben zentriert", () => {
    const { context, transcript, rows } = view();
    rows[1].height = 204;
    for (const height of [51, 153, 204, 260]) {
        transcript.height = height;
        context.follow(false);
        assert.equal(rows[1].y - transcript.contentY, Math.max(0, (height - 204) / 2));
    }
    transcript.height = 153;
    transcript.contentY = rows[1].y + 30;
    context.rememberReading();
    context.follow(false);
    assert.equal(transcript.contentY, rows[1].y + 30);
});

test("Das manuell erreichte Klartextende bleibt auch im kürzeren Ausschnitt lesbar", () => {
    const { context, transcript } = view();
    context.synced = false;
    transcript.atYBeginning = false;
    transcript.atYEnd = true;
    transcript.positionViewAtEnd();
    context.rememberReading();
    transcript.height = 81;
    transcript.atYEnd = false;
    context.follow(false);
    assert.equal(transcript.contentY, transcript.originY + transcript.contentHeight - 81);
    transcript.contentY -= 50;
    context.rememberReading();
    transcript.height = 140;
    context.follow(false);
    assert.equal(transcript.contentY, transcript.originY + transcript.contentHeight - 131);
});

test("Leere Zeitmarken verschieben nur den Ausschnitt, nie die Auszeichnung", () => {
    const { context, transcript, rows } = view();
    for (const [mark, text, displayed] of [[-1, ["", "Ende"], 1], [0, ["", "Ende"], 1], [1, ["Anfang", ""], 0]]) {
        context.rows = text;
        context.currentRow = mark;
        context.follow(false);
        const row = rows[displayed];
        assert.equal(transcript.contentY, row.y + (row.height - transcript.height) / 2);
        assert.equal(context.currentRow, mark);
    }
});

test("Bei wenig Breite teilen Cover und Liedtext die erste Zeile nach Beschriftung", () => {
    const chrome = readFileSync(new URL("../Alpe/Dash/Media/AlpeChrome.qml", import.meta.url), "utf8");
    const block = chrome.match(/function widthFor\(button\) \{[\s\S]*?^                \}/m);
    assert.ok(block);
    const coverButton = { labelWidth: 78 }, lyricsButton = { labelWidth: 106 }, outputButton = { labelWidth: 115 };
    const context = vm.createContext({
        tight: true, spacing: 8, coverButton, lyricsButton, outputButton,
        Theme: { spacingXS: 4, minimumTouchTargetSize: 48 }
    });
    vm.runInContext(block[0], context);
    for (const width of [200, 207, 208, 212, 232, 264, 287]) {
        context.width = width;
        context.buttonWidth = (width - 16) / 3;
        context.spare = context.buttonWidth - (78 + 106 + 115) / 3;
        const cover = context.widthFor(coverButton);
        const lyrics = context.widthFor(lyricsButton);
        assert.equal(cover + 8 + lyrics, width);
        assert.ok(lyrics >= 114, "Liedtext bleibt ausgeschrieben");
        assert.ok(cover >= 86 || (width < 208 && cover === 48), "Platz für Cover oder Bildzeichen");
        assert.equal(context.widthFor(outputButton), width);
    }
});

test("Klartext knapp vor dem Ende findet nach dem Lesefokus die alte Oberkante wieder", () => {
    const { context, transcript, rows } = view();
    context.synced = false;
    Object.assign(transcript, { originY: 0, contentHeight: 1260, height: 81, contentY: 1143 });
    Object.assign(rows[0], { y: 1113, height: 41 });
    Object.assign(rows[1], { y: 1166, height: 41 });
    transcript.atYBeginning = transcript.atYEnd = false;
    context.rememberReading();
    // Qt begrenzt beim Vergrössern der Liste die Position ohne Eingabe.
    Object.assign(transcript, { height: 149, contentY: 1111, atYEnd: true });
    context.follow(false);
    assert.equal(transcript.contentY, 1111);
    Object.assign(transcript, { height: 81, atYEnd: false });
    context.follow(false);
    assert.equal(transcript.contentY, 1143);
    rows[0].y -= 50;
    context.follow(false);
    assert.equal(transcript.contentY, 1093);
    transcript.atYBeginning = true;
    transcript.contentY = 0;
    context.rememberReading();
    context.follow(false);
    assert.equal(transcript.contentY, 0);
});

test("Der Hinweis zur Cover-Taste folgt der Scrollposition und schliesst ausser Sicht", () => {
    const chrome = readFileSync(new URL("../Alpe/Dash/Media/AlpeChrome.qml", import.meta.url), "utf8");
    const block = chrome.match(/function follow\(\) \{[\s\S]*?^                \}/m);
    assert.ok(block);
    const view = { height: 180 };
    const button = { visualFocus: true, height: 48, mapToItem: target => {
        assert.equal(target, view);
        return { y: button.top };
    } };
    const results = [];
    const context = vm.createContext({
        stage: { viewport: view }, modeButton: button,
        hintAnchor: { alignHint: () => false },
        showNow: () => results.push(context.side),
        schedule: () => results.push("hover"),
        dismiss: () => results.push("dismiss")
    });
    vm.runInContext(block[0], context);
    for (const top of [180, 116, 12, -48]) {
        button.top = top;
        context.follow();
    }
    Object.assign(button, { top: 116, visualFocus: false, hovered: true });
    context.follow();
    assert.equal(context.side, "top");
    button.hovered = false;
    context.follow();
    assert.deepEqual(results, ["dismiss", "top", "bottom", "dismiss", "hover", "dismiss"]);
    context.hintAnchor.alignHint = () => true;
    Object.assign(button, { top: 12, visualFocus: true });
    context.follow();
    assert.equal(results.at(-1), "top", "Auch die untere Tastenreihe schützen");
});

test("In schmalen Karten geht der Rand vor der Schrift und dem Bildzeichen zurück", () => {
    const chrome = readFileSync(new URL("../Alpe/Dash/Media/AlpeChrome.qml", import.meta.url), "utf8");
    const value = (name, context) => {
        const expression = chrome.match(new RegExp("readonly property (?:real|bool) " + name + ": (.+)"))[1];
        return vm.runInNewContext(expression, context);
    };
    const Theme = { minimumTouchTargetSize: 48, spacingS: 8, spacingXS: 4, spacingXXS: 2, fontSizeXSmall: 20, fontSizeSmall: 24 };
    const coverButton = { normalWidth: 78, regularLabelSize: 28 };
    const lyricsButton = { normalWidth: 106 };
    const root = { compact: true, padding: 16 };
    const context = vm.createContext({ Theme, root, coverButton, lyricsButton,
        outputButton: {}, tight: true, spacing: 8, spare: -10 });
    context.requiredPair = value("requiredPair", context);
    vm.runInContext(chrome.match(/function widthFor\(button\) \{[\s\S]*?^                \}/m)[0], context);
    const limit = chrome.match(/property real labelLimit: (\{[\s\S]*?^                \})/m)[1];
    for (const [width, extra, cover, lyrics] of [[232, 0, 78, 106], [200, 4, 78, 106], [160, 8, 67, 91]]) {
        context.parent = { width };
        assert.equal(value("extra", context), extra);
        context.width = width + 2 * extra;
        const narrowLabel = value("smallLabels", context);
        assert.equal(narrowLabel, width === 160);
        if (narrowLabel)
            assert.equal(vm.runInContext("(() => " + limit + ")()", context), 24);
        Object.assign(coverButton, { labelWidth: cover, narrowLabel });
        Object.assign(lyricsButton, { labelWidth: lyrics, narrowLabel });
        const first = context.widthFor(coverButton);
        const second = context.widthFor(lyricsButton);
        assert.ok(first >= cover + (narrowLabel ? 4 : 8));
        assert.ok(second >= lyrics + (narrowLabel ? 4 : 8));
        assert.equal(first + second + 8, context.width);
    }
    root.compact = false;
    assert.equal(value("extra", context), 0);
});

test("Vor dem Wechsel zum Cover-Symbol reichen bei 218 und 219 px kleinere Abstände", () => {
    const chrome = readFileSync(new URL("../Alpe/Dash/Media/AlpeChrome.qml", import.meta.url), "utf8");
    const row = chrome.slice(chrome.indexOf("id: modeRow"));
    const spacing = row.match(/^ +spacing: (\{[\s\S]*?^                \}|.+)$/m)[1];
    const coverButton = { labelWidth: 56, narrowLabel: true };
    const lyricsButton = { labelWidth: 76, narrowLabel: true };
    const context = vm.createContext({ tight: true, smallLabels: true, spare: -10, coverButton, lyricsButton,
        outputButton: {}, Theme: { spacingXXS: 2, spacingXS: 4, spacingS: 8, minimumTouchTargetSize: 48 } });
    vm.runInContext(row.match(/function widthFor\(button\) \{[\s\S]*?^                \}/m)[0], context);
    for (const width of [146, 147, 148, 154]) {
        context.width = width;
        context.spacing = vm.runInContext("(() => " + spacing + ")()", context);
        const first = context.widthFor(coverButton);
        const second = context.widthFor(lyricsButton);
        assert.ok(first >= 60 && second >= 80, "Beide Namen sichtbar, kein zusätzlicher Hinweis");
        assert.equal(first + context.spacing + second, width);
        assert.equal(context.spacing, Math.min(8, width - 140));
    }
});

test("Nur waagrecht zu lange Registernamen dürfen bis zur kleinen Schriftstufe schrumpfen", () => {
    const bar = readFileSync(new URL("../Alpe/Widgets/AlpeNavigationBar.qml", import.meta.url), "utf8");
    const size = bar.match(/id: label\s+[^{}]*?font\.pixelSize:\s+(.+(?:\n[ \t]+[?:].+)*)/);
    assert.ok(size);
    const scaled = new vm.Script(size[1]);
    function nameSize(width, advanceWidth, vertical = false, small = 24, minimum = 20) {
        return scaled.runInNewContext({
            root: { vertical }, width, labelSize: { advanceWidth },
            Style: { fontSizeSmall: small, fontSizeXSmall: minimum }
        });
    }
    assert.equal(nameSize(97, 89), 24);
    assert.equal(nameSize(155, 155), 24);
    assert.equal(nameSize(155, 265), 20);
    assert.equal(nameSize(155, 265, true), 24);
    assert.equal(nameSize(155, 265, false, 18, 15), 15);
    assert.equal(nameSize(155, 0), 24);
    const sizes = Array.from({ length: 241 }, (_, i) => nameSize(80 + i, 265));
    assert.equal(sizes.at(-1), 24);
    assert.ok(sizes.every((px, i) => px >= 20 && px <= 24 && (!i || sizes[i - 1] <= px)));
});

test("Eine späte Antwort lässt einen lesbaren Hinweis samt Tastaturfokus an Ort und Stelle", () => {
    const chrome = readFileSync(new URL("../Alpe/Dash/Media/AlpeChrome.qml", import.meta.url), "utf8");
    const block = chrome.match(/function revealNotice\(\) \{[\s\S]*?^    \}/m);
    assert.ok(block);
    assert.match(chrome, /onShowNoticeChanged:[^}]*Qt\.callLater\(root\.revealNotice\)/);
    for (const [top, bottom, opacity, active, scroll, border = 0] of [
        [24, 195, 1, true, false], [4, 259, 1, true, false],
        [-52, 105, 0, true, true], [3, 131, 1, true, true],
        [12, 260, 1, true, true], [23, 152, 0, true, true],
        [0, 284, 0, false, false],
        [4, 256, 1, true, false, 3], [4, 256.5, 1, true, true, 3],
        [4, 258.5, 1, true, true, 3], [4, 259, 1, true, false, 0]
    ]) {
        const view = { height: 263, revealInsetTop: 4, revealInsetBottom: 4 };
        const mapped = y => (parent, x, dy) => {
            assert.equal(parent, view);
            return { y: y + dy };
        };
        let count = 0;
        const context = vm.createContext({
            stage: { viewport: view }, Theme: { spacingXS: 4, focusRingOffset: 3, focusRingWidth: border ? 2 : 0 },
            missingNotice: { opacity }, missingText: { mapToItem: mapped(top) },
            lyricsButton: { showNotice: active, height: 48, mapToItem: mapped(bottom - 48) },
            revealLyrics() { count++; }
        });
        vm.runInContext(block[0], context);
        context.revealNotice();
        assert.equal(count, scroll ? 1 : 0);
    }
});

test("Beim Gerätehinweis bleibt unterhalb der zweiten Tastenreihe Platz für den Fokusrand", () => {
    const chrome = readFileSync(new URL("../Alpe/Dash/Media/AlpeChrome.qml", import.meta.url), "utf8");
    const body = chrome.match(/id: outputButton\b[\s\S]+?onVisualFocusChanged: \{([\s\S]+?)^                    \}/m);
    assert.ok(body);
    const targets = [];
    const view = { contentItem: {}, revealRange(top, bottom) { targets.push([top, bottom]); } };
    const context = vm.createContext({
        Theme: { spacingM: 12, focusRingOffset: 3, focusRingWidth: 2 }, visualFocus: true,
        root: { lowView: true }, y: 56, stage: { viewport: view }, height: 48,
        mapToItem(parent) { assert.equal(parent, view.contentItem); return { y: 128 }; }
    });
    const reveal = () => vm.runInContext("(function () {" + body[1] + "})()", context);
    reveal();
    assert.equal(targets.length, 1);
    assert.equal(targets[0][0], 128);
    assert.ok(targets[0][1] >= 128 + 48 + 12 + 3);
    for (const args of [{ y: 0 }, { y: 56, visualFocus: false }, { visualFocus: true, root: { lowView: false } }]) {
        Object.assign(context, args);
        reveal();
    }
    assert.equal(targets.length, 1);
});
