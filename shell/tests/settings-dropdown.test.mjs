import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";

const source = path => readFileSync(new URL("../" + path + ".qml", import.meta.url), "utf8");
const menu = source("Alpe/Widgets/AlpeDropdown");
const row = source("Modules/Settings/Widgets/SettingsDropdownRow");

function body(pattern) {
    const match = pattern.exec(menu);
    assert.ok(match, pattern.toString());
    return match[1];
}

function method(name) {
    return body(new RegExp("    (function " + name + "\\([^]*?\\n    \\})"));
}

function size(name, values) {
    const code = body(new RegExp("readonly property int " + name + ": \\{([^]*?)\\n    \\}"));
    const root = {
        showLabel: true, menuOpen: true, popupWidth: 0, popupWidthOffset: 0,
        optionKeys: ["a"], filteredOptions: Array(12).fill("a"), maxPopupHeight: 400, ...values,
    };
    return vm.runInNewContext(method("fitToHost") + "\n(function() {" + code + "})()", {
        root, dropdown: {width: 200}, widestOptionWidth: () => 385, hostWidth: root.hostWidth,
        hostHeight: root.hostHeight, menuPadding: 8, menuSpacing: 2, menuItemHeight: 40,
        menuLoader: {popup:{
            get entriesHeight() {
                root.onLiveMeasure?.();
                root.onMeasure?.();
                return root.entriesHeight ?? 0;
            },
            get measuredHeight() {
                root.onMeasure?.();
                return root.entriesHeight ?? 0;
            }
        }}, Style: {spacingXS: 4}
    });
}

test("Auch eine feste Menübreite oder ein breiter Anker bleibt im Fenster", () => {
    assert.equal(size("menuWidth", {hostWidth: 640}), 385);
    assert.equal(size("menuWidth", {hostWidth: 288, popupWidth: 395}), 288);
    assert.equal(size("menuWidth", {hostWidth: 640, popupWidth: 300}), 300);
    assert.equal(size("menuWidth", {hostWidth: 175, clampMenuWidth: true}), 175);
    assert.equal(size("menuWidth", {hostWidth: 288, clampMenuWidth: true}), 200);
    assert.equal(size("menuWidth", {hostWidth: 0, menuOpen: false}), 200);
    assert.match(menu, /optionIcon\.visible \? optionIcon\.width \+ parent\.spacing/);
    assert.doesNotMatch(menu, /root\.popupWidth > 0 \? Text\.ElideNone/);
});

test("Höhe und vorhandene Obergrenze gelten auch mit Suchfeld und wenigen Ergebnissen", () => {
    assert.equal(size("menuHeight", {hostHeight: 360}), 360);
    assert.equal(size("menuHeight", {hostHeight: 720}), 400);
    assert.equal(size("menuHeight", {hostHeight: 720, maxPopupHeight: 240}), 240);
    assert.equal(size("menuHeight", {hostHeight: 270, enableFuzzySearch: true, triggerHeight: 40}), 270);
    assert.equal(size("menuHeight", {hostHeight: 270, filteredOptions: ["a","b"]}), 100);
    assert.equal(size("menuHeight", {hostHeight: 270, optionKeys: [], emptyText: "Leer"}), 56);
});

test("Das offene Menü folgt dem Fenster und holt die markierte Zeile zurück", () => {
    for (const prop of ["HostHeight", "HostWidth", "MenuHeight", "MenuWidth"])
        assert.match(menu, new RegExp("on" + prop + "Changed: if \\(menuVisible\\) Qt.callLater\\(layoutOpenMenu\\)"));
    const calls = [];
    const root = {menuOpen: true, menuVisible: true, selectedIndex: 11, filteredOptions: Array(12), scrollMenuTo: (...a) => calls.push(a)};
    const fn = vm.runInNewContext("(" + method("layoutOpenMenu") + ")", {
        root, ListView: {Contain: 4}, positionMenuInHost() { calls.push("anordnen"); return true; }
    });
    fn();
    root.selectedIndex = -1;
    fn();
    root.menuOpen = false;
    fn();
    assert.deepEqual(calls, ["anordnen", [11, 4], "anordnen"]);
});

test("Die Einstellungszeile nennt die lesbare Auswahl und keine interne Programmkennung", () => {
    const expr = row.match(/readonly property string selectedLabel: (.+)/)?.[1];
    assert.ok(expr);
    const given = {optionLabels:null,currentValue: "wiese.desktop", optionKeys: ["wiese.desktop"], labelOf: () => "Wiese"};
    assert.equal(vm.runInNewContext(expr, given), "Wiese");
    assert.equal(vm.runInNewContext(expr, {...given, optionKeys: []}), "");
    assert.match(row, /Accessible\.description: [^\n]+ \+ selectedLabel/);
});

function controller() {
    const calls = [];
    const pending = [];
    const context = {
        root: {
            optionKeys: ["a","b","c"], menuOpen: true, currentValue: "b", searchQuery: "",
            valueChanged(key) { calls.push(key); },
            closeDropdownMenu() { this.menuOpen = false; },
        },
        ListView: {Contain: 1}, scrollMenuTo() {},
        Qt: {callLater(fn) { pending.push(fn); }}, layoutOpenMenu() {}, selectedKey: "b", filteredOptions: ["a","b","c"],
        clearMissingMatch() { vm.runInNewContext("(" + method("clearMissingMatch") + ")()", context); },
    };
    const root = context.root;
    let index = 1;
    const changed = body(/onSelectedIndexChanged: (.+)/);
    Object.defineProperty(context, "selectedIndex", {
        get() { return index; },
        set(value) {
            if (index === value)
                return;
            index = value;
            vm.runInNewContext(changed, context);
        }
    });
    for (const prop of ["selectedIndex", "selectedKey", "filteredOptions"])
        Object.defineProperty(root, prop, {get() { return context[prop]; }, set(v) { context[prop] = v; }});
    Object.defineProperty(context, "menuOpen", {get() { return root.menuOpen; }});
    for (const name of ["choose", "selectCurrent", "applySearch", "selectPrevious", "selectNext"])
        root[name] = vm.runInNewContext("(" + method(name) + ")", context);
    const update = body(/onFilteredOptionsChanged: \{([^]*?)\n    \}/);
    return {root, calls, settle() { for (const fn of pending.splice(0)) fn(); }, items(keys, all = keys) {
        context.filteredOptions = keys;
        root.optionKeys = all;
        vm.runInNewContext("(function() {" + update + "})()", context);
    }};
}

test("Eine Umordnung folgt dem Schlüssel statt dem Listenplatz", () => {
    const {root, items, calls} = controller();
    items(["c","a","b"]);
    assert.equal(root.selectedIndex, 2);
    root.selectCurrent();
    root.selectCurrent();
    assert.deepEqual(calls, ["b"]);
});

test("Eine entfernte Zeile darf weder Return noch ein alter Mausklick bestätigen", () => {
    const {root, items, calls} = controller();
    items(["a","c"]);
    assert.equal(root.selectedIndex, -1);
    root.selectCurrent();
    root.choose("b");
    root.filteredOptions = ["b"];
    root.choose("b");
    assert.deepEqual(calls, []);
    assert.equal(root.menuOpen, true);
    assert.match(menu, /onClicked: \{\s*const valid = root\.releaseFits\(delegateRoot, listView, pressKey, releasePoint\);[^]*?if \(valid\)\s*root\.choose\(modelData\);/);
});

test("Der Suchindex folgt den Bezeichnungen und die neue Eingabe gilt vor der Bestätigung", () => {
    const {root, calls} = controller();
    assert.match(menu, /readonly property var fzfFinder: filtering \? createFinder\(\) : null/);
    assert.match(method("createFinder"), /key => root\.labelOf\(key\)/);
    const run = body(/(function runSelection\(action\) \{[^]*?\n +\})/);
    const invoke = vm.runInNewContext("(" + run + ")", {
        root, searchField: {text: "Wald"}, searchDebounce: {stop() {}}
    });
    invoke(root.selectCurrent);
    assert.equal(root.searchQuery, "Wald");
    assert.equal(root.selectedIndex, -1);
    assert.deepEqual(calls, []);
    root.selectedIndex = 1;
    invoke(root.selectCurrent);
    assert.deepEqual(calls, ["b"]);
    for (const key of ["Down","Up"])
        assert.match(menu, new RegExp("Keys.on" + key + "Pressed: runSelection"));
    for (const key of ["Return","Enter"])
        assert.ok(menu.includes("Keys.on" + key + "Pressed: event => root.confirmPress(event, searchField.confirmSearch)"));
    assert.match(menu, /function confirmSearch\(\) \{\s*runSelection\(root\.selectCurrent\);/);
});

test("Eine vorübergehende Lücke zwischen neuen Namen und Schlüsseln verwirft keinen Treffer", () => {
    const {root, items, calls, settle} = controller();
    items(["b"], ["a", "b", "c"]);
    assert.equal(root.selectedIndex, 0);
    items(["a"], ["a", "b", "c"]);
    root.selectCurrent();
    assert.deepEqual(calls, []);
    items(["b"], ["b", "c", "a"]);
    settle();
    assert.equal(root.selectedIndex, 0);
    root.selectCurrent();
    assert.deepEqual(calls, ["b"]);
    assert.match(menu, /root\.selectedIndex === index && root\.selectedKey === modelData/);
});

test("Ein endgültig aus dem Filter gefallener Eintrag bleibt auch nach Rückkehr unmarkiert", () => {
    const {root, items, calls, settle} = controller();
    const all = ["a", "b", "c"];
    items(["c"], all);
    settle();
    assert.equal(root.selectedIndex, -1);
    assert.equal(root.selectedKey, null);
    items(["b"], all);
    settle();
    root.selectCurrent();
    assert.deepEqual(calls, []);
    assert.match(menu, /Qt\.callLater\(clearMissingMatch\)/);
});

test("Vor Klick und Abbruch gilt die jüngste Eingabe auch bei reduzierter Bewegung", () => {
    for (const matches of [[], ["b"]]) {
        const {root, calls} = controller();
        root.enableFuzzySearch = true;
        root.searchFlushRequested = () => {
            root.applySearch("Wald");
            root.filteredOptions = matches;
        };
        root.choose("b");
        assert.deepEqual(calls, matches);
        assert.equal(root.menuOpen, matches.length === 0);
        assert.equal(root.searchQuery, "Wald");
    }
    const flush = body(/function onSearchFlushRequested\(\) \{([^]*?)\n +\}/);
    assert.match(flush, /searchDebounce\.stop\(\);\s*root\.applySearch\(searchField\.text\)/);
    assert.match(method("closeDropdownMenu"), /root\.searchFlushRequested\(\)[^]*root\.menuOpen = false/);
});

test("Leere Zuordnung und fehlender Programmname geben keine interne Kennung aus", () => {
    const id = "idee-abend.desktop";
    const label = (optionValues, options, requireValueLabel = true) => {
        const context = { optionLabels:null, optionValues, options, requireValueLabel, I18n: {
            tr(key) { assert.equal(key, "Unavailable"); return "Nicht verfügbar"; }
        }};
        return vm.runInNewContext("(" + method("labelOf") + ")", context);
    };
    assert.equal(label([], [])(id), "Nicht verfügbar");
    assert.equal(label([id], [])(id), "Nicht verfügbar");
    assert.equal(label([id], [""])(id), "Nicht verfügbar");
    assert.equal(label(["morgen"], ["Morgen"])(id), "Nicht verfügbar");
    assert.equal(label([id], ["Abend"])(id), "Abend");
    assert.equal(label([], [])(""), "");
    assert.equal(label([], [], false)("Eigene Vorgabe"), "Eigene Vorgabe");
});

test("Die Programmwahl unterscheidet eine leere Schlüsselliste von einer Wahl ohne Schlüssel", () => {
    const apps = source("Modules/Settings/DefaultAppsTab");
    assert.match(apps, /component AppSelector: SettingsDropdownRow \{[^}]*requireValueLabel: true/);
    assert.match(row, /property alias requireValueLabel: dropdown\.requireValueLabel/);
    const getKeys = body(/readonly property var optionKeys: \{([^]*?)\n    \}/);
    const options = ["Anzeige"];
    const optionValues = [];
    for (const requireValueLabel of [true, false]) {
        const keys = vm.runInNewContext("(function() {" + getKeys + "})()", { options, optionValues, requireValueLabel });
        assert.equal(keys, requireValueLabel ? optionValues : options);
    }
});

test("Pfeile nach geänderten Namen arbeiten mit den sichtbaren Treffern, auch vor dem nächsten Bild", () => {
    for (const keys of [["c"], ["a", "c"], ["a", "c", "d"]]) {
        for (const pause of [false, true]) {
            for (const forward of [true, false]) {
                const c = controller();
                c.items(["b"], ["a", "b", "c", "d"]);
                assert.equal(c.root.selectedIndex, 0);
                assert.equal(c.root.selectedKey, "b");
                c.items(keys, ["a", "b", "c", "d"]);
                if (pause) c.settle();
                c.root.selectCurrent();
                assert.deepEqual(c.calls, []);
                if (forward) c.root.selectNext();
                else c.root.selectPrevious();
                c.settle();
                const want = forward ? keys[0] : keys.at(-1);
                assert.equal(c.root.selectedKey, want);
                c.root.selectCurrent();
                assert.deepEqual(c.calls, [want]);
            }
        }
    }
});

test("Auch eine fehlende Programmwahl wird vollständig und als Beschreibung angeboten", () => {
    const unavailable = body(/readonly property bool valueUnavailable: \{([^]*?)\n    \}/);
    const missing = row.match(/readonly property string missingLabel: (.+)/)[1];
    const summary = row.match(/Accessible\.description: (.+)/)[1];
    const height = menu.match(/readonly property int displayHeight: (.+)/)[1];
    const multiline = menu.match(/readonly property bool multilineTrigger: (.+)/)[1];
    const run = (currentValue, requireValueLabel, selectedLabel, description = "Programm", wrapCurrentLabel = false, emptyText = "") => {
        const ctx = { optionLabels:null, currentValue, requireValueLabel, selectedLabel, root: { description }, optionKeys: ["a"], options: ["Name"],
            showLabel: true, triggerHeight: 40, triggerLabel: { implicitHeight: 71.5 }, Style: { spacingS: 8 },
            labelOf: () => "Nicht verfügbar" };
        ctx.valueUnavailable = vm.runInNewContext("(function() {" + unavailable + "})()", ctx);
        ctx.multilineTrigger = vm.runInNewContext(multiline, {...ctx, wrapCurrentLabel, emptyText});
        ctx.missingLabel = vm.runInNewContext(missing, ctx);
        return [vm.runInNewContext(summary, ctx), vm.runInNewContext(height, ctx)];
    };
    assert.deepEqual(run("ab", true, ""), ["Programm · Nicht verfügbar", 88]);
    assert.deepEqual(run("ab", true, "", ""), ["Nicht verfügbar", 88]);
    assert.deepEqual(run("ab", false, ""), ["Programm", 40]);
    assert.deepEqual(run("", true, ""), ["Programm", 40]);
    assert.deepEqual(run("a", true, "Name"), ["Programm · Name", 40]);
    assert.deepEqual(run("a", true, "Name", "", true), ["Name", 88]);
    assert.deepEqual(run("", true, "", "", true), ["", 40]);
    assert.deepEqual(run("", true, "", "", true, "Nicht gesetzt"), ["", 88]);
    assert.match(menu, /wrapMode: root\.multilineTrigger \? Text\.Wrap : Text\.NoWrap/);
    assert.match(menu, /elide: root\.multilineTrigger \? Text\.ElideNone : Text\.ElideRight/);
    assert.match(menu, /height: root\.displayHeight/);
});

test("Ein deaktiviertes Menü ohne Angebot schliesst ohne Bestätigung", () => {
    const change = method("closeEmptyMenu") + "\ncloseEmptyMenu();";
    assert.match(menu, /onEnabledChanged: closeEmptyMenu\(\)/);
    assert.match(menu, /onOptionKeysChanged: \{\s*rebuildIconMap\(\);\s*closeEmptyMenu\(\);/);
    const closes = [];
    const ctx = { enabled: false, requireValueLabel: true, menuOpen: true, optionKeys: [], closeDropdownMenu: () => closes.push(true) };
    for (const update of [{enabled:true}, {optionKeys:["a"]}, {menuOpen:false}, {requireValueLabel:false}])
        vm.runInNewContext(change, {...ctx, ...update});
    assert.deepEqual(closes, []);
    vm.runInNewContext(change, ctx);
    assert.deepEqual(closes, [true]);

    // Beide Reihenfolgen sind bei Änderungen des Angebots möglich.
    for (const updates of [[{enabled:false},{optionKeys:[]}],[{optionKeys:[]},{enabled:false}]]) {
        let calls = 0;
        const view = { ...ctx, enabled:true, optionKeys:["eins"], closeDropdownMenu: () => {
            calls++;
            view.menuOpen = false;
        }};
        for (const update of updates)
            vm.runInNewContext(change, Object.assign(view,update));
        assert.equal(calls,1);
        vm.runInNewContext(change, Object.assign(view,{optionKeys:["zwei"],enabled:true}));
        assert.equal(calls,1);
        assert.equal(view.menuOpen,false);
    }
});

test("Programmwahl zeigt vorhandene Namen, kennzeichnet gleichnamige Programme und erhält deren Kennungen", () => {
    const apps = source("Modules/Settings/DefaultAppsTab");
    const methods = ["stripDesktopSuffix", "lookupEntry", "getAppDisplayName", "getAppIcon", "entryFor", "categoryEntries", "displayNames"];
    const ctx = { root: { shellChooserId: "alpe-open", shellChooserLabel: "Programmauswahl" },
        DesktopEntries: { byId: id => id === "vorhanden" ? { name: "Editor" } : null, heuristicLookup: () => null },
        AppSearchService: { getVisibleApplications: () => [{id:"ch.f.Mond.desktop",name:"Mondschein",categories:["WebBrowser"]},
            {id:"ch.f.Regler",name:"Musik",categories:["Audio"]}, {id:"app-z",categories:["WebBrowser"]},
            {execString:"app-e",name:"Eigene Wahl",categories:["WebBrowser"]}, {categories:["WebBrowser"]}] } };
    for (const name of methods) {
        const method = apps.match(new RegExp("    (function " + name + "\\([^]*?\\n    \\})"));
        assert.ok(method, name);
        vm.runInNewContext(method[1], ctx);
    }
    const web = ctx.categoryEntries("WebBrowser");
    assert.deepEqual(Array.from(web, opt => [opt.value,opt.name]), [
        ["ch.f.Mond","Mondschein"], ["app-z","app-z"], ["app-e","Eigene Wahl"]
    ]);
    assert.equal(ctx.getAppDisplayName("vorhanden.desktop"), "Editor");
    assert.equal(ctx.getAppDisplayName("alpe-open.desktop"), "Programmauswahl");
    assert.equal(ctx.entryFor("ch.beispiel.Mond.desktop", " ").name, "Mond (ch.beispiel)");
    assert.equal(ctx.entryFor("ch.beispiel.Mond.desktop", "ch.beispiel.Mond").name, "Mond (ch.beispiel)");
    const same = Object.freeze(["ch.beispiel.Duett", "org.beispiel.Blad"].map(id => Object.freeze(ctx.entryFor(id, "Musik"))));
    assert.deepEqual(Array.from(ctx.displayNames(same)), ["Musik (ch.beispiel.Duett)", "Musik (org.beispiel.Blad)"]);
    assert.deepEqual(Array.from(ctx.displayNames(same.slice(1))), ["Musik"]);
    assert.match(apps,/wrapCurrentLabel: true/);
    assert.match(apps,/programNames: root\.namedChoices\(entries\)/);
    assert.match(apps,/options: programNames\.names/);
    assert.match(apps,/optionLabels: programNames\.byId/);
    assert.match(apps,/const names = displayNames\(entries\);/);
    assert.match(apps,/optionValues: entries\.map\(opt => opt\.value\)/);
});

test("Schmale Programmzeilen behalten beim Umbruch genau denselben Wahlschalter", () => {
    const condition = row.match(/readonly property bool belowTitle: ([^]*?)\n    body: Item/)[1];
    const when = (width, fontSizeMedium, wrapCurrentLabel = true, natural = 173) => vm.runInNewContext(condition, {
        text: "Webbrowser", titleWidth: () => natural, width, paddingH: 20, dropdownWidth: 200, Theme: {fontSizeMedium},
        SettingsMetrics: {rowContentSpacing: 16}, wrapCurrentLabel,
    });
    assert.equal(when(350, 28), true);
    assert.equal(when(492, 28), true);
    assert.equal(when(508, 28), false);
    assert.equal(when(508, 28, true, 373.078125), true);
    assert.equal(when(629, 28, true, 373.078125), true);
    assert.equal(when(630, 28, true, 373.078125), false);
    assert.equal(when(508, 28, false, 373), false);
    const settings = source("Modules/Settings/Widgets/SettingsRow");
    assert.match(settings, /function titleWidth\(\) \{\s*return Math\.ceil\(titleLabel\.implicitWidth\);/);
    assert.match(settings, /root\.breakLongTitle \|\| headerLine\.wideSubtitle \? Text\.Wrap : Text\.WordWrap/);
    assert.match(row,/breakLongTitle: wrapCurrentLabel/);
    assert.equal(when(350, 28, false), false);
    assert.equal(when(492, 14), false);
    assert.equal((row.match(/AlpeDropdown \{/g) || []).length, 1);
    assert.match(row,/parent: root\.belowTitle \? below : beside/);
});

test("Ein echter Programmname darf auch wie der Zusatz eines anderen Programms aussehen", () => {
    const apps = source("Modules/Settings/DefaultAppsTab");
    const show = vm.runInNewContext("(" + apps.match(/    (function displayNames\([^]*?\n    \})/)[1] + ")");
    const entries = [
        {name:"Musik", value:"ch.beispiel.Duett"},
        {name:"Musik", value:"org.beispiel.Blad"},
        {name:"Musik (ch.beispiel.Duett)", value:"ch.probe.Drei"},
        {name:"Musik · ch.beispiel.Duett", value:"ch.probe.Vier"}
    ];
    const names = Array.from(show(entries));
    assert.equal(new Set(names).size, entries.length);
    assert.ok(names[0].includes(entries[0].value));
    assert.ok(names[1].includes(entries[1].value));
    assert.deepEqual(names.slice(2), entries.slice(2).map(a => a.name));
    assert.deepEqual(Array.from(show(entries.slice().reverse())).reverse(), names);
    assert.deepEqual(Array.from(show(entries.slice(0,2))), ["Musik (ch.beispiel.Duett)", "Musik (org.beispiel.Blad)"]);
});

test("Lesbare Programmnamen und vollständige Einträge auch bei engem Menü und Titelwechsel", () => {
    const fields = {hostHeight:540, wrapCurrentLabel:true, filteredOptions:["a","b"]};
    assert.equal(size("menuHeight", {...fields,entriesHeight:182}),198);
    assert.equal(size("menuHeight", {...fields,entriesHeight:82}),100);
    assert.equal(size("menuHeight", {...fields,entriesHeight:552}),400);
    assert.equal(size("menuHeight", {...fields,entriesHeight:552,hostHeight:245}),245);
    assert.equal(size("menuHeight", {...fields,entriesHeight:552,wrapCurrentLabel:false}),100);
    const row = menu.slice(menu.indexOf("id: delegateRoot"));
    const height = row.match(/\n\s*height: (.+)/)[1];
    const measure = (wrapCurrentLabel, implicitHeight) => vm.runInNewContext(height, {
        root:{wrapCurrentLabel, menuItemHeight:40}, optionLabel:{implicitHeight}, Style:{spacingS:8}
    });
    assert.equal(measure(true,19),40);
    assert.equal(measure(true,71.25),88);
    assert.equal(measure(false,71.25),40);
    assert.match(row,/id: optionLabel[^]*?elide: root\.wrapCurrentLabel \? Text\.ElideNone : Text\.ElideRight/);
    assert.match(row,/wrapMode: root\.wrapCurrentLabel \? Text\.Wrap : Text\.NoWrap/);
    assert.match(menu,/readonly property real entriesHeight: listView\.contentHeight/);
    assert.match(menu,/onDisplayHeightChanged: if \(menuVisible\) Qt\.callLater\(layoutOpenMenu\)/);
});

test("Die Loslassposition muss in derselben Zeile und innerhalb des sichtbaren Ausschnitts liegen", () => {
    const releaseFits = vm.runInNewContext("(" + method("releaseFits") + ")");
    const item = (x,y,w,h) => ({
        visible:true, enabled:true,
        mapFromItem(other, a, b) {
            assert.equal(other, null);
            return {x:a-x,y:b-y};
        },
        contains(p) { return p.x>=0 && p.y>=0 && p.x<w && p.y<h; }
    });
    const row = {...item(120,200,220,48),modelData:"Musik"};
    const list = item(118,170,224,70);
    assert.ok(releaseFits(row,list,null,null));
    assert.ok(releaseFits(row,list,"Musik",{x:120,y:200}));
    assert.ok(releaseFits(row,list,"Musik",{x:339.9,y:239.9}));
    for (const [x,y] of [[119,220],[340,220],[140,199],[140,240],[140,248],[0,0]])
        assert.ok(!releaseFits(row,list,"Musik",{x,y}), String([x,y]));
    const spot = {x:225,y:210};
    assert.ok(!releaseFits(row,list,"Notiz",spot));
    assert.ok(!releaseFits({...row,visible:false},list,"Musik",spot));
    assert.ok(!releaseFits(row,{...list,enabled:false},"Musik",spot));
    assert.match(menu, /onActiveChanged: \{\s*if \(active\)\s*delegateRoot\.pressKey = delegateRoot\.modelData;\s*delegateRoot\.releasePoint = point\.scenePosition;/);
});

test("Gehaltene Eingabe darf auch nach dem Öffnen des Menüs keine Wahl bestätigen", () => {
    const confirmPress = vm.runInNewContext("(" + method("confirmPress") + ")");
    let count = 0;
    for (const isAutoRepeat of [true,true,true,false,true]) {
        const e = {isAutoRepeat, accepted:false};
        const previous = count;
        confirmPress(e, () => count++);
        assert.equal(count,previous+(isAutoRepeat?0:1));
        assert.ok(e.accepted);
    }
    assert.equal(count,1);
    assert.match(menu,/case Qt\.Key_Return:\s*case Qt\.Key_Enter:\s*root\.confirmPress\(event, root\.selectCurrent\);/);
});

function applicationController() {
    const apps = source("Modules/Settings/DefaultAppsTab");
    const sent = [];
    const root = { currentIds:{}, categoryModels:{}, appCategory:{Terminal:8}, mimeMapping:{1:["Verzeichnis","Ordner","Datei"]}, shellChooserId:"alpe-open",shellChooserLabel:"Alpe-Auswahl" };
    const context = vm.createContext({
        root,
        DesktopEntries:{byId:()=>null,heuristicLookup:()=>null},
        DesktopService:{setDefaultAppForMimes(...args){sent.push(args);}}
    });
    for (const name of ["stripDesktopSuffix","lookupEntry","getAppDisplayName","getAppIcon","entryFor","withShellChooser","setModel","mergeEntries","displayNames","namedChoices","setCurrentId","applyInitialDefault","chooseApplication"]) {
        const found = apps.match(new RegExp("    (function " + name + "\\([^]*?\\n    \\})"));
        assert.ok(found, name);
        context[name] = root[name] = vm.runInContext("(" + found[1] + ")", context);
    }
    return {apps, root, sent};
}

test("Die erste Leseantwort darf eine bewusste Wahl derselben Kategorie nicht verdrängen", () => {
    for (const answerFirst of [false,true]) {
        const {apps, root, sent} = applicationController();
        assert.match(apps,/onGetDefaultAppResult[^]*?root\.applyInitialDefault\(parseInt\(callbackId\), desktopFileId\);/);
        assert.match(apps,/onValueChanged: id => [^]*?root\.chooseApplication\(category, id\);/);
        if (answerFirst) {
            root.applyInitialDefault(1,"alt.desktop");
            assert.equal(root.currentIds[1],"alt");
        }
        root.chooseApplication(1,"neu");
        if (!answerFirst)
            root.applyInitialDefault(1,"alt.desktop");
        root.applyInitialDefault(2,"schreiben.desktop");
        assert.equal(root.currentIds[1],"neu");
        assert.equal(root.currentIds[2],"schreiben");
        assert.deepEqual(sent,[[root.mimeMapping[1],"neu","1"]]);
    }
});

test("Ein nachgereichter Programmname ergänzt den Platzhalter ohne Umordnung oder Doppelung", () => {
    const {root,sent} = applicationController();
    const original = root.entryFor("ch.probe.Ohne.desktop");
    assert.equal(original.name,"Ohne (ch.probe)");
    const first = [original,root.entryFor("bleibt","Erde")];
    root.setModel(1,Object.freeze(first));
    const newer = root.entryFor("ch.probe.Ohne","Ordneransicht","ordner");
    const extra = root.entryFor("drei","Verzeichnis");
    root.mergeEntries(1,[newer,extra,root.entryFor("bleibt","Erde neu"),extra]);
    root.mergeEntries(1,[original,root.entryFor("drei")]);
    assert.deepEqual(Array.from(root.categoryModels[1], a=>[a.name,a.value]),[
        ["Alpe-Auswahl","alpe-open"],["Ordneransicht","ch.probe.Ohne"],["Erde","bleibt"],["Verzeichnis","drei"]
    ]);
    assert.equal(root.categoryModels[1][1].icon,"ordner");
    assert.equal(original.name,"Ohne (ch.probe)");
    assert.deepEqual(sent,[]);
});

test("Auch zwischen der Aktualisierung beider Listen stammt der angezeigte Name vom richtigen Schlüssel", () => {
    const {root} = applicationController();
    const entries = [{value:"anders",name:"Fremde Zeile"},{value:"eins",name:"Neuer Name"}];
    const {names,byId} = root.namedChoices(entries);
    const data = {
        optionValues:["eins","anders"], optionKeys:["eins","anders"], options:names, requireValueLabel:true,
        optionLabels:byId, currentValue:"eins", emptyText:"Nicht gesetzt", I18n:{tr:()=> "Nicht verfügbar"}
    };
    data.labelOf = vm.runInNewContext("(" + method("labelOf") + ")", data);
    const selected = row.match(/readonly property string selectedLabel: (.+)/)[1];
    assert.equal(data.labelOf("eins"),"Neuer Name");
    assert.equal(vm.runInNewContext(selected,data),"Neuer Name");
    data.currentValue = "weg";
    assert.equal(vm.runInNewContext(selected,data),"Nicht verfügbar");
    data.currentValue = "";
    assert.equal(vm.runInNewContext(selected,data),"Nicht gesetzt");
    assert.match(row,/property alias optionLabels: dropdown\.optionLabels/);
});

test("Zwei offene Aufrufe der Programmwahl empfangen nur ihre eigenen MIME-Antworten", () => {
    const service = source("Services/DesktopService");
    const {apps} = applicationController();
    const nextId = service.match(/    (function nextMimeReadGroup\(\) \{[^]*?\n    \})/);
    assert.ok(nextId);
    const next = vm.runInNewContext("(" + nextId[1] + ")", {root:{_mimeReadSerial:0}});
    function open() {
        const {root, sent} = applicationController();
        root.readGroup = next();
        root.mimeMapping[2] = ["Text"];
        for (const name of ["readId","ownsReply"]) {
            const fn = apps.match(new RegExp("    (function " + name + "\\([^]*?\\n    \\})"));
            assert.ok(fn,name);
            root[name] = vm.runInNewContext("(" + fn[1] + ")", {root});
        }
        const result = apps.match(/        (function onGetDefaultAppResult\([^]*?\n        \})/);
        return {root, sent, answer:vm.runInNewContext("(" + result[1] + ")",{root})};
    }
    const a = open();
    a.root.chooseApplication(1,"neu");
    const b = open();
    const key = a.root.readId(1);
    const current = b.root.readId(1);
    assert.notEqual(key,current);
    for (const page of [a,b]) {
        page.answer("Verzeichnis","früher.desktop",key);
        page.answer("Text","falsche-gruppe.desktop",current);
        page.answer("Verzeichnis","ohne-gruppe.desktop","1");
        page.answer("Verzeichnis","falsche-kennung.desktop",current + "0");
    }
    assert.deepEqual(b.root.currentIds,{});
    b.answer("Verzeichnis","jetzt.desktop",current);
    a.answer("Verzeichnis","jetzt.desktop",current);
    assert.equal(b.root.currentIds[1],"jetzt");
    assert.equal(a.root.currentIds[1],"neu");
    for (const page of [a,b]) {
        page.answer("Text","seite-b.desktop",b.root.readId(2));
        page.answer("Text","seite-a.desktop",a.root.readId(2));
    }
    assert.equal(a.root.currentIds[2],"seite-a");
    assert.equal(b.root.currentIds[2],"seite-b");
    assert.deepEqual(a.sent,[[a.root.mimeMapping[1],"neu","1"]]);
    assert.deepEqual(b.sent,[]);
    assert.match(apps,/root\.readGroup = DesktopService\.nextMimeReadGroup\(\)/);
    for (const [name,count] of [["getDefaultApp",2],["getHandlersForMimeType",1],["getAppsForMimeType",1]]) {
        const calls = apps.split("\n").filter(line=>line.includes("DesktopService." + name + "("));
        assert.equal(calls.length,count);
        for (const call of calls)
            assert.match(call,/root\.readId\(category\)\);$/);
    }
    for (const name of ["GetDefaultApp","GetHandlersForMime","GetAppsForMime"]) {
        const result = apps.match(new RegExp("function on" + name + "Result\\([^]*?\\n        \\}"));
        assert.match(result[0],/\{\s*if \(!root\.ownsReply\(mimeType, callbackId\)\)\s*return;/);
    }
});

test("Das offene Menü folgt seinem Schalter, wenn eine andere Zeile wächst oder der Inhalt rollt", () => {
    const page = {x:14,y:94,parent:null};
    const content = {x:0,y:-60,parent:page};
    const row = {x:0,y:502,parent:content};
    const button = {x:586,y:0,width:200,height:43,parent:row};
    const root = {popupAnchorItem:null,menuOpen:true,menuVisible:true};
    const Qt = {rect:(x,y,w,h)=>[x,y,w,h]};
    const bounds = vm.runInNewContext("(" + method("anchorBounds") + ")",{root,dropdown:button,Qt});
    assert.deepEqual(bounds(), [600,536,200,43]);
    row.y += 54;
    assert.deepEqual(bounds(), [600,590,200,43]);
    content.y -= 55;
    assert.deepEqual(bounds(), [600,535,200,43]);
    root.popupAnchorItem={x:9,y:6,width:150,height:85,parent:page};
    assert.deepEqual(bounds(), [23,100,150,85]);
    root.menuOpen=false;
    assert.deepEqual(bounds(), [0,0,0,0]);
    root.menuVisible=false;
    root.menuOpen=true;
    assert.deepEqual(bounds(), [0,0,0,0]);
    assert.match(menu,/readonly property rect menuAnchorBounds: anchorBounds\(\)/);
    assert.match(menu,/onMenuAnchorBoundsChanged: if \(menuVisible\) Qt\.callLater\(followAnchor\)/);
    let moves=0;
    const follow=vm.runInNewContext("(" + method("followAnchor") + ")", {
        root,positionMenuInHost(){moves++;}
    });
    follow();
    assert.equal(moves,0);
    root.menuVisible=true;
    follow();
    assert.equal(moves,1);
    root.menuOpen=false;
    follow();
    assert.equal(moves,1);
    assert.match(method("positionMenuInHost"),/root\.QsWindow\.itemPosition\(anchorItem\)/);
});

test("Bereits ausgefüllte Menüs lesen bei der Höhenberechnung keine abhängige Listenhöhe", () => {
    let reads=0;
    const values = {hostHeight:530, wrapCurrentLabel:true, entriesHeight:558, onMeasure(){reads++;}};
    assert.equal(size("menuHeight",values),400);
    assert.equal(reads,0);
    assert.equal(size("menuHeight",{...values, filteredOptions:["a","b","c"], hostHeight:142}),142);
    assert.equal(reads,0);
    assert.equal(size("menuHeight",{...values, filteredOptions:["a","b"], hostHeight:144, enableFuzzySearch:true, triggerHeight:40}),144);
    assert.equal(reads,0);
    assert.equal(size("menuHeight",{...values, filteredOptions:["a","b"], entriesHeight:146}),162);
    assert.equal(reads,1);
    assert.equal(size("menuHeight",{...values, filteredOptions:["a","b"], entriesHeight:134, hostHeight:0}),150);
    assert.equal(reads,2);
});

test("Bei neun verschieden hohen Einträgen geht erst die abgeschlossene Messung in den Umbruch ein", () => {
    const fields = {
        hostHeight:530, wrapCurrentLabel:true, filteredOptions:Array(9).fill("a"),
        onLiveMeasure() { assert.fail("Direkte Rückbindung an die noch aufzuteilende Liste"); }
    };
    assert.equal(size("menuHeight",fields),394);
    assert.equal(size("menuHeight",{...fields,entriesHeight:646}),400);
    assert.equal(size("menuHeight",{...fields,hostHeight:310,entriesHeight:1024}),310);
    assert.equal(size("menuHeight",{...fields,filteredOptions:["a","b","c"],entriesHeight:178}),194);
    assert.match(menu,/Binding on measuredHeight\s*\{\s*value: dropdownMenu\.entriesHeight\s*delayed: true/);
    assert.match(menu,/if \(root\.wrapCurrentLabel\)\s*Qt\.callLater\(root\.layoutOpenMenu\)/);
});

test("Auch das vorbefüllte Programmangebot enthält jede normalisierte Kennung genau einmal", () => {
    for (const category of [0,1,8]) {
        for (const knownFirst of [true,false]) {
            const {root,sent} = applicationController();
            const key = "ch.ordner.Karte";
            const known = Object.freeze(root.entryFor(key,"Ablage"));
            const bare = Object.freeze(root.entryFor(key+".desktop",key));
            const other = Object.freeze(root.entryFor("zweite","Zweite Wahl"));
            const initial = Object.freeze([knownFirst ? known : bare, other, knownFirst ? bare : known, other]);
            root.setModel(category, initial);
            const keys = category === 8 ? [key,"zweite"] : ["alpe-open",key,"zweite"];
            for (let phase = 0; phase < 2; ++phase) {
                const entries = root.categoryModels[category];
                assert.deepEqual(Array.from(entries, entry=>entry.value),keys);
                assert.equal(root.namedChoices(entries).byId.get(key),"Ablage");
                if (phase === 0)
                    root.mergeEntries(category,[root.entryFor(key,"Archiv"),bare]);
            }
            assert.equal(bare.name,"Karte (ch.ordner)");
            assert.equal(known.name,"Ablage");
            assert.deepEqual(sent,[]);
        }
    }
});

test("Zwei gleiche Programmnamen bleiben bei unterschiedlicher Kennung unterscheidbar", () => {
    const {root} = applicationController();
    const left = root.entryFor("app-a","Ablage");
    const right = root.entryFor("app-b","Ablage");
    root.setModel(0, [left, right, root.entryFor("app-a.desktop")]);
    assert.deepEqual(Array.from(root.namedChoices(root.categoryModels[0]).names),
        ["Alpe-Auswahl","Ablage (app-a)","Ablage (app-b)"]);
    root.setModel(0,[]);
    root.setModel(8,[]);
    assert.deepEqual(Array.from(root.categoryModels[0],a=>a.value),["alpe-open"]);
    assert.equal(root.categoryModels[8].length,0);
});
