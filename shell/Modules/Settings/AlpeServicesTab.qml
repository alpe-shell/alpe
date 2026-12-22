pragma ComponentBehavior: Bound

import QtQuick
import Quickshell
import qs.Common
import qs.Services
import qs.Alpe.Widgets
import qs.Modules.Settings.Widgets

// alpe · Dienste und Autostart. Die Shell selbst (alpe.service mit ihren Drop-ins), eigene
// systemd-Benutzerdienste (~/.config/systemd/user) mit Start, Stopp und Autostart, die übrigen
// Benutzerdienste zum Ansehen und Neustarten. Autostart-Programme hat die eigene Seite.
Item {
    id: root

    property var parentModal: null

    property var info: null
    property bool loading: false
    property real previousHeight: 0
    property bool showAll: false
    property string notice: ""
    property var failures: new Map()
    readonly property string message: [notice, ...failures.values()].filter(Boolean).join("\n")
    property bool stale: false
    property bool listValid: false
    property bool partial: false
    property int request: 0
    // Jede Antwort zählt, auch wenn im nächsten Bild nur die letzte erscheint.
    property double generation: 0
    property var continuous: null
    // Dienste, deren Anzeige eine nicht angezeigte Antwort widerlegt hat ({all, units};
    // null = keine). Die Startreihenfolge der Abfragen sagt nichts über den Zeitpunkt
    // der Erhebung: Jeder Widerspruch zählt, gleich ob die Antwort älter oder neuer ist.
    // Solange gilt das Ziel dieser Dienste als ungeklärt.
    // claims: Id → {record, seen}: was die widersprechende Antwort sagt (record: JSON,
    // "" = fehlt, null = mehrere Antworten widersprechen sich) und der Stand des
    // Anfragezählers bei ihrem Eintreffen. Eine angezeigte Antwort klärt eine Id, wenn
    // ihre Anfrage danach gestellt wurde (ticket > seen) oder wenn sie dasselbe sagt.
    property int shownTicket: 0
    property var outdated: null
    property var claims: ({})
    property bool confirming: false
    property var pending: null
    readonly property bool unpublished: pending !== null || continuous !== null
    property var pendingFailures: null
    readonly property bool scrolling: page.moving || page.isMomentumActive
    readonly property bool busy: contact.active || keys.down !== 0 || scrolling || quiet.running
    readonly property bool presented: exposed(root) && !!Window.window?.visible && Window.window.opacity === 1
    readonly property var operations: new Map()
    property var duplicateNames: new Set()
    property var all: []
    property var shell: null
    property var own: []
    property var masked: []
    property var others: []

    AlpeKwinBackend {
        id: backend
    }

    function readList(result) {
        if (result?.available !== true || !Array.isArray(result.services) || !result.services.length)
            return null;
        const entries = new Map();
        for (const s of result.services) {
            if (typeof s?.Id !== "string" || !/^(?:[\w@.:-]|\\x[\da-fA-F]{2})+\.service$/.test(s.Id)
                    || typeof s.own !== "boolean"
                    || !["Description", "ActiveState", "UnitFileState", "ActiveEnterTimestamp", "FragmentPath"].every(k => s[k] == null || typeof s[k] === "string")
                    || (s.dropins != null && (!Array.isArray(s.dropins) || !s.dropins.every(p => typeof p === "string"))))
                return null;
            // Eine identische Auskunft unter derselben ID ergibt nur eine Zeile.
            // Bei widersprüchlichen Antworten gäbe es kein eindeutiges Ziel.
            if (entries.has(s.Id) && JSON.stringify(entries.get(s.Id)) !== JSON.stringify(s))
                return null;
            entries.set(s.Id, s);
        }
        return Array.from(entries.values());
    }

    function isMasked(s) {
        return s.UnitFileState === "masked" || s.UnitFileState === "masked-runtime";
    }

    function missingUnit(s) {
        return s.ActiveState === "inactive" && !s.FragmentPath && !s.UnitFileState;
    }

    function knownFile(s) {
        return ["enabled", "disabled", "enabled-runtime", "static", "linked", "linked-runtime",
            "alias", "indirect", "generated", "transient"].includes(s.UnitFileState);
    }

    function writable(s) {
        return !info?.ambiguous && (!info?.incomplete || !!s.FragmentPath?.startsWith("/"))
            && /^[\w@.:-]+\.service$/.test(s.Id) && knownFile(s)
            && ["active", "inactive", "failed"].includes(s.ActiveState);
    }

    // Nur eine Antwort vorhalten. Auch ein kurzzeitig verschwundenes Ziel
    // bleibt entwertet, wenn vor dem nächsten Bild schon die neue Liste da ist.
    function publish() {
        if (busy || !pending)
            return;
        const apply = pending;
        pending = null;
        apply();
    }

    function reading() {
        if (pendingFailures) {
            failures = pendingFailures;
            pendingFailures = null;
        }
        if (!loading)
            previousHeight = status.height;
        loading = true;
    }

    // Vor dem Druck darf die Wahl nur bei lückenlos gleicher Auskunft
    // erhalten bleiben. Nach dem Druck zählt ausschliesslich die Generation.
    function observe(result, services) {
        generation++;
        pointer.invalidate();
        const previous = continuous ?? new Map(all.map(s => [s.Id, JSON.stringify(s)]));
        const kept = new Map();
        if (services && !result.ambiguous && !info?.ambiguous && listValid) {
            for (const s of services) {
                const record = previous.get(s.Id);
                if (record && record === JSON.stringify(s))
                    kept.set(s.Id, record);
            }
        }
        continuous = kept;
    }

    function checkContinuity() {
        const focus = findTarget(item => item.activeFocus)
            || findTarget(item => item.isSettingsRow && item._contains?.(root.Window.window?.activeFocusItem));
        const old = pointer.before;
        if (old) {
            if (old.unit && !continuous.has(old.unit))
                old.changed = true;
            if (!old.changed)
                old.generation = generation;
        }
        // Vor der ersten Liste hat nur das feste Shell-Protokoll den
        // Anfangsfokus. Es gibt noch keine frühere Zeile zu ersetzen.
        if (focus?.unit && info && !continuous.has(focus.unit)) {
            focus.locked = true;
            focusLock.target = focus.item;
        }
        continuous = null;
        return focus;
    }

    // Welche angezeigten Dienste eine Antwort widerlegt. Ohne lesbare Liste ist
    // jedes Ziel ungeklärt.
    function contradicted(result, services) {
        if (!services || result?.ambiguous)
            return {all: true, units: []};
        const records = new Map(services.map(s => [s.Id, JSON.stringify(s)]));
        const units = all.filter(s => records.get(s.Id) !== JSON.stringify(s)).map(s => s.Id);
        return units.length ? {all: false, units} : null;
    }

    // Eine nicht angezeigte Antwort widerspricht der Anzeige: betroffene Ids sperren
    // und festhalten, was sie sagt. Ist keine Abfrage mehr offen, die das klären
    // könnte, wird eine neue gestellt.
    function markOutdated(found, services) {
        if (!found)
            return;
        const units = new Set([...(outdated?.units ?? []), ...found.units]);
        outdated = {all: !!outdated?.all || found.all, units: Array.from(units)};
        if (services) {
            const records = new Map(services.map(s => [s.Id, JSON.stringify(s)]));
            const next = Object.assign({}, claims);
            for (const unit of found.units) {
                const record = records.get(unit) ?? "";
                const known = next[unit];
                next[unit] = {record: known && known.record !== record ? null : record, seen: request};
            }
            claims = next;
        }
        if (request === shownTicket && !pending)
            confirm();
    }

    // Beim Anzeigen einer Liste: Ids, deren Widerspruch nach dem Start dieser Anfrage
    // eintraf und die diese Liste nicht bestätigt, bleiben gesperrt; dann wird einmal
    // nachgefragt. Eine unlesbare Antwort (all) sagt nichts über einzelne Ziele aus und
    // wird durch jede angezeigte Liste erledigt.
    function settleOutdated(ticket, services) {
        if (!outdated) {
            claims = ({});
            return;
        }
        const records = new Map((services ?? []).map(s => [s.Id, JSON.stringify(s)]));
        const open = outdated.units.filter(unit => {
            const claim = claims[unit];
            if (!claim || ticket > claim.seen)
                return false;
            return !services || claim.record === null || (records.get(unit) ?? "") !== claim.record;
        });
        if (!open.length) {
            outdated = null;
            claims = ({});
            return;
        }
        outdated = {all: false, units: open};
        const next = {};
        for (const unit of open)
            next[unit] = claims[unit];
        claims = next;
        confirm();
    }

    // Höchstens eine Nachfrage zugleich; gestellt erst nach dem laufenden Aufbau.
    function confirm() {
        if (confirming)
            return;
        confirming = true;
        Qt.callLater(root.confirmNow);
    }

    function confirmNow() {
        confirming = false;
        if (outdated)
            refresh();
    }

    function isOutdated(unit) {
        return !!outdated && !!unit && unit !== Proc.shellUnit && (outdated.all || outdated.units.includes(unit));
    }

    function refresh() {
        const ticket = ++request;
        pointer.invalidate();
        pending = reading;
        publish();
        backend.run(["services"], (result, code) => {
            const services = code === 0 ? readList(result) : null;
            // Jede nicht angezeigte Antwort, die der Anzeige widerspricht (auch eine,
            // die älter ist als die angezeigte), macht die betroffenen Ziele ungeklärt.
            if (ticket !== request)
                markOutdated(contradicted(result, services), services);
            observe(result, services);
            if (ticket !== request) {
                // Eine überholte Antwort darf keine Zeile ersetzen. Sie kann
                // aber einen Wechsel belegen, der die alte Wahl entwertet.
                // Weicht sie von der Anzeige ab, bleibt jede neue Wahl dieser
                // Dienste gesperrt, bis eine angezeigte Liste sie bestätigt oder
                // danach angefordert wurde (outdated, claims, settleOutdated).
                if (!pending)
                    checkContinuity();
                return;
            }
            pending = () => applyList(result, services, ticket);
            publish();
        });
    }

    function applyList(result, services, ticket) {
        reading();
        shownTicket = ticket;
        settleOutdated(ticket, services);
        const focus = checkContinuity();
        listValid = services !== null;
        stale = !listValid && info !== null;
        if (listValid) {
            info = result;
            all = services;
            shell = all.find(s => s.Id === Proc.shellUnit) || null;
            masked = all.filter(isMasked);
            const entries = all.filter(s => s.Id !== Proc.shellUnit && !isMasked(s));
            const names = new Set();
            const duplicates = new Set();
            for (const s of entries) {
                const name = pretty(s.Id);
                if (names.has(name))
                    duplicates.add(name);
                names.add(name);
            }
            duplicateNames = duplicates;
            // Bei unverändertem Inhalt bleiben Delegaten, Fokus und Geometrie bestehen.
            const personal = entries.filter(s => s.own);
            const packaged = entries.filter(s => !s.own && (!result.incomplete || s.FragmentPath?.startsWith("/"))
                && !launchedApp(s.Id) && (s.ActiveState === "active" || s.ActiveState === "failed"));
            if (!sameRows(own, personal))
                own = personal;
            if (!sameRows(others, packaged))
                others = packaged;
            // Nicht gefundene, inaktive Units ohne Datei sind keine Lücke (wie missing_unit im Leser).
            partial = !!result.incomplete || !shell?.dropins
                || all.some(s => !isMasked(s) && !missingUnit(s) && (!knownFile(s) || !stateLabel(s)));
        }
        loading = false;
        const old = pointer.before;
        if (old?.key && !old.changed) {
            const next = findTarget((item, unit, action) => unit === old.unit && action === old.action);
            if (next?.key !== old.key)
                old.changed = true;
        }
        restoreFocus(focus);
        requestPlacement();
    }

    function sameRows(previous, next) {
        const fields = ["Id", "Description", "FragmentPath", "ActiveState", "ActiveEnterTimestamp", "UnitFileState"];
        return previous.length === next.length && previous.every((s, i) => fields.every(k => s[k] === next[i][k]));
    }

    Component.onCompleted: refresh()

    function act(action, unit) {
        const item = all.find(s => s.Id === unit);
        if (isOutdated(unit)) {
            refuse(unit);
            return;
        }
        if (!listValid || !item || !writable(item) || unit === Proc.shellUnit
                || !["start", "stop", "restart", "enable", "disable"].includes(action)
                || (!item.own && (action !== "restart" || !showAll || !others.some(s => s.Id === unit)))
                || (item.own && action === "restart" && item.ActiveState !== "active")
                || (action === "enable" && item.UnitFileState !== "disabled")
                || (action === "disable" && item.UnitFileState !== "enabled")
                || (action === "start" && item.ActiveState === "active")
                || (action === "stop" && item.ActiveState !== "active")) {
            feedback(I18n.tr("Service action unavailable"));
            return;
        }
        // Gleichzeitige Antworten werden ausschliesslich innerhalb derselben ID abgelöst.
        const ticket = {};
        operations.set(unit, ticket);
        backend.run(["service", action, unit], (result, code) => {
            if (operations.get(unit) === ticket) {
                operations.delete(unit);
                const errors = new Map(pendingFailures ?? failures);
                if (code !== 0 || result?.ok !== true) {
                    const labels = { start: I18n.tr("Start"), stop: I18n.tr("Stop"), restart: I18n.tr("Restart"),
                        enable: I18n.tr("Enable autostart"), disable: I18n.tr("Disable autostart") };
                    // Die Ursache aus der Antwort des Dienstes mit anzeigen.
                    const cause = typeof result?.error === "string" && result.error ? " · " + result.error : "";
                    errors.set(unit, I18n.tr("Service %1 · %2 failed").arg(unit).arg(labels[action]) + cause);
                } else {
                    errors.delete(unit);
                }
                pendingFailures = errors;
            }
            refresh();
        });
    }

    function stateLabel(s) {
        const map = { "active": "läuft", "inactive": "gestoppt", "failed": "fehlgeschlagen", "activating": "startet", "deactivating": "stoppt" };
        return s && Object.prototype.hasOwnProperty.call(map, s.ActiveState) ? map[s.ActiveState] : "";
    }

    function stateText(s) {
        if (!s)
            return "";
        const label = stateLabel(s);
        if (!label)
            return I18n.tr("Service status unknown");
        return label + (s.ActiveState === "active" && s.ActiveEnterTimestamp ? " seit " + s.ActiveEnterTimestamp.replace(/^\w+ /, "") : "");
    }

    // Über scripts/alpe-update.sh open: sucht ein vorhandenes Terminal (kitty, ghostty, foot …).
    function journal(unit) {
        Quickshell.execDetached(["bash", Quickshell.shellDir + "/scripts/alpe-update.sh", "open", SessionData.resolveTerminal(), "Protokoll: " + unit, "journalctl", "--user", "-u", unit, "-n", "200", "-f"]);
    }

    // systemd schreibt Sonderzeichen als \x2d usw.; Autostart-Einträge heissen app-NAME@autostart.
    function pretty(id) {
        let name = String(id).replace(/\.service$/, "").replace(/\\x([0-9a-fA-F]{2})/g, (m, h) => String.fromCharCode(parseInt(h, 16)));
        if (/[\/\\<>&\x00-\x1f\x7f]/.test(name))
            return id;
        const auto = name.match(/^app-(.+)@autostart$/);
        return auto ? "Autostart: " + auto[1] : name;
    }

    // Von systemd gestartete Programmfenster (app-kitty@<Kennung>) sind keine Dienste im eigentlichen Sinn.
    function launchedApp(id) {
        return /^app-.+@[0-9a-f]{16,}\.service$/.test(String(id));
    }

    function displayName(id) {
        const name = pretty(id);
        return duplicateNames.has(name) ? id : name;
    }

    // Ein Ziel ist ein Dienst samt konkreter Aktion. Bezeichnung und Zeilennummer
    // sind dafür nicht eindeutig. Die Knöpfe haben Vorrang vor der Schaltzeile.
    function findTarget(matches) {
        function visit(item, unit, action, controls = null) {
            if (!item?.visible || !matches(item, unit, action))
                return null;
            // Ein Dienst, dessen Anzeige widerlegt ist, ist kein gültiges Ziel.
            const available = item.enabled && (item.actionAvailable ?? true) && !isOutdated(unit);
            const key = action + "/" + unit + (available ? "" : "/locked");
            return {item, unit, action, controls, key, available, locked: focusLock.target === item, keyboard: item.visualFocus};
        }
        for (const group of [ownRows, otherRows]) {
            for (let i = 0; i < group.count; ++i) {
                const row = group.itemAt(i);
                const hit = row?.target(visit);
                if (hit)
                    return hit;
            }
        }
        return visit(shellLog, Proc.shellUnit, "journal") || visit(shellRestart, Proc.shellUnit, "shell")
            || visit(packages, "", showAll ? "hide" : "show") || visit(apps, "", "apps");
    }

    function targetAt(pos) {
        if (!page.contains(page.mapFromItem(root, pos.x, pos.y)))
            return null;
        return findTarget(item => {
            const local = item.mapFromItem(root, pos.x, pos.y);
            // Auch eine gesperrte Taste verdeckt den Schalter in der Zeile dahinter.
            return item.contains(local) && (!item.hasBody || local.y < item.headerBand);
        });
    }

    function actionAt(pos) {
        return targetAt(pos)?.key ?? "";
    }

    function feedback(text) {
        notice = text;
    }

    function cancelled() {
        if (outdated)
            feedback(I18n.tr("Services changed meanwhile · Action cancelled"));
        else
            feedback(I18n.tr("Selection changed. Move away and back or use the arrow keys."));
    }

    // Sichtbarer Abbruch: bei ungeklärtem Ziel ein eigener Hinweis.
    function refuse(unit) {
        if (isOutdated(unit))
            feedback(I18n.tr("Services changed meanwhile · Action cancelled"));
        else
            feedback(I18n.tr("Service action unavailable"));
    }

    function selectAt(p) {
        const hit = targetAt(p);
        function bounds(item) {
            if (!item)
                return null;
            const origin = item.mapToGlobal(0, 0);
            return Qt.rect(origin.x, origin.y, item.width, item.hasBody ? item.headerBand : item.height);
        }
        const at = mapToGlobal(p.x, p.y);
        pointer.before = {
            x: at.x, y: at.y, key: hit?.key ?? "", unit: hit?.unit, action: hit?.action, changed: false,
            generation, retry: -1, record: hit?.unit ? JSON.stringify(all.find(s => s.Id === hit.unit)) : "",
            area: bounds(hit?.action === "gap" ? null : hit?.item),
            buttons: bounds(hit?.controls)
        };
    }

    function checkSelection() {
        const old = pointer.before;
        if (old && !old.changed && actionAt(mapFromGlobal(old.x, old.y)) !== old.key)
            old.changed = true;
    }

    // Die Bindung beobachtet auch kurzzeitige Änderungen zwischen zwei
    // Bildern. Ein Rücksprung an den alten Ort macht die Eingabe nicht gültig.
    function geometry(item) {
        const win = Window.window;
        if (!item || !win)
            return "";
        const values = [win.x, win.y, win.width, win.height, presented, page.contentY, page.contentHeight];
        for (let node = item; node; node = node.parent) {
            values.push(node.x, node.y, node.width, node.height, node.scale, node.rotation, node.visible, node.enabled, node.opacity);
            if (node.isSettingsRow)
                values.push(node.headerBand);
        }
        const origin = item.mapToGlobal(0, 0);
        values.push(origin.x, origin.y);
        return values.join("/");
    }

    // Einmalige Ruhefrist nach dem letzten Impuls oder Loslassen. Keine
    // Abfrage im Leerlauf. Änderungen der Liste währenddessen zusammenfassen.
    Timer {
        id: quiet
        // Wie velocitySampleWindowMs in ScrollConstants.js, auch ohne Animationen.
        interval: 100
        onTriggered: Qt.callLater(root.publish)
    }
    onScrollingChanged: {
        pointer.invalidate();
        if (!scrolling)
            quiet.restart();
    }
    onMessageChanged: pointer.invalidate()
    onOwnChanged: pointer.invalidate()
    onOthersChanged: pointer.invalidate()
    onPresentedChanged: {
        if (!presented)
            pointer.invalidate();
        else
            Qt.callLater(initialFocus);
    }
    function initialFocus() {
        // Der Seitenlader kann den Fokus während der Einblendung zunächst
        // hier abstellen. Nur diesen eigenen Fokus weiterreichen.
        if (presented && activeFocus && shellLog.enabled)
            shellLog.forceActiveFocus(Qt.TabFocusReason);
    }
    onActiveFocusChanged: if (activeFocus) Qt.callLater(initialFocus)

    // Nur die Eingabe bestimmt das Ziel. Layout, Schrift, Fokus und Antworten
    // dürfen die Wahl entwerten, aber nie einen neuen Dienst auswählen.
    HoverHandler {
        id: pointer
        margin: Math.max(root.Window.window?.width ?? 0, root.Window.window?.height ?? 0)
        property var before: null
        property string pressKey: ""
        property double pressGeneration: -1
        property Item pressedItem: null
        property point origin
        property string snapshot: ""
        readonly property string current: root.geometry(pressedItem)
        onCurrentChanged: {
            if (pressKey && current !== snapshot)
                invalidate();
        }
        function invalidate() {
            if (pressKey && pressKey !== "cancelled") {
                pressKey = "cancelled";
                root.cancelled();
            }
        }
        function begin(hit) {
            pressKey = "";
            pressedItem = hit.item;
            pressGeneration = root.generation;
            snapshot = current;
            pressKey = hit.key;
        }
        onHoveredChanged: {
            if (hovered)
                aim();
        }
        onPointChanged: aim()
        function aim() {
            // Lokale Koordinaten ändern sich auch bei einer Layoutbewegung.
            // Verlassen, Wiedereintritt und Radnachlauf sind keine neue Wahl.
            const p = root.mapToGlobal(point.position.x, point.position.y);
            if (pressKey || !hovered || (before && p.x === before.x && p.y === before.y))
                return;
            function inside(r) {
                return r && p.x >= r.x && p.x < r.x + r.width && p.y >= r.y && p.y < r.y + r.height;
            }
            if (before && inside(before.area) && !inside(before.buttons)) {
                // Nach einem abgewiesenen Versuch genügt am nachweislich
                // gleichen Ziel schon eine neue Bewegung innerhalb der Taste.
                if (before.retry === root.generation && !root.busy && !root.unpublished
                        && root.actionAt(point.position) === before.key) {
                    root.selectAt(point.position);
                    return;
                }
                before.x = p.x;
                before.y = p.y;
                return;
            }
            root.selectAt(point.position);
        }
        function release() {
            if (contact.active || keys.down)
                return;
            pressKey = "";
            pressedItem = null;
            pressGeneration = -1;
            snapshot = "";
        }
    }
    MouseArea {
        anchors.fill: parent
        z: 1
        PointHandler {
            id: contact
            onActiveChanged: {
                if (!active) {
                    if (pointer.pressKey && root.actionAt(point.position) !== pointer.pressKey)
                        pointer.invalidate();
                    quiet.restart();
                    Qt.callLater(pointer.release);
                }
            }
        }
        onWheel: event => {
            pointer.invalidate();
            quiet.restart();
            event.accepted = false;
        }
        onPressed: event => {
            const hit = root.targetAt(event);
            const key = hit?.key ?? "";
            const old = pointer.before;
            const changed = keys.down || root.unpublished || root.scrolling
                || (old ? old.changed || old.generation !== root.generation || old.key !== key : !!hit);
            event.accepted = changed || hit?.action === "gap" || hit?.available === false;
            if (changed) {
                pointer.invalidate();
                if (old?.unit && hit?.available && old.key === key && !keys.down && !root.unpublished && !root.scrolling
                        && old.record === JSON.stringify(root.all.find(s => s.Id === hit.unit)))
                    old.retry = root.generation;
                root.cancelled();
                return;
            }
            if (event.accepted) {
                if (!hit.available)
                    root.refuse(hit.unit);
                return;
            }
            if (!hit)
                return;
            pointer.origin = Qt.point(event.x, event.y);
            pointer.begin(hit);
            focusLock.target = null;
        }
    }

    // Dieselbe Prüfung für Zeilen und Tasten. Eine Wiederholung beginnt
    // keine neue Auswahl, auch wenn der Fokus inzwischen gewechselt hat.
    Item {
        id: keys
        property int down: 0
        function reset() {
            down = 0;
            pointer.release();
            if (root.pending)
                quiet.restart();
        }
        function handle(event, release) {
            if (![Qt.Key_Return, Qt.Key_Enter, Qt.Key_Space].includes(event.key))
                return;
            event.accepted = true;
            if (event.isAutoRepeat)
                return;
            if (release) {
                if (!down || down !== event.key)
                    return;
                const item = pointer.pressedItem;
                if (!item?.activeFocus || pointer.pressKey === "cancelled")
                    root.cancelled();
                else if (item.isSettingsRow)
                    item.clicked(true);
                else
                    item.click();
                reset();
                return;
            }
            const hit = root.findTarget(item => item.activeFocus);
            if (down || contact.active || root.unpublished || root.scrolling || !hit?.available) {
                pointer.invalidate();
                root.refuse(hit?.unit);
                return;
            }
            // Ohne sichtbaren Fokusrahmen (etwa nach einem Fensterwechsel, der
            // den Fokus ohne Tastaturgrund zurückgibt) wird das Ziel zuerst
            // gezeigt und gesperrt, nicht ausgelöst.
            if (hit.locked || !hit.keyboard || !root.inView(hit.item)) {
                root.revealChoice(hit.item);
                return;
            }
            down = event.key;
            pointer.begin(hit);
        }
        Keys.onPressed: event => handle(event, false)
        Keys.onReleased: event => handle(event, true)
        Connections {
            target: keys.down ? root.Window.window : null
            function onActiveFocusItemChanged() {
                if (keys.down && !pointer.pressedItem?.activeFocus) {
                    pointer.invalidate();
                    keys.reset();
                }
            }
        }
    }

    component ActionButton: AlpeButton {
        id: actionButton
        property bool available: true
        enabled: available && !root.info?.ambiguous && root.exposed(actionButton)
        Keys.forwardTo: [keys]
        variant: "text"
        textColor: Theme.surfaceText
    }

    // Ein Fensterwechsel nimmt dem gesperrten Element den Fokus nur vorübergehend.
    // Die Sperre endet erst, wenn im aktiven Fenster ein anderes Element den
    // Fokus erhält (Pfeiltasten, Tab, Zeiger), nicht schon beim Fokusverlust.
    Connections {
        id: focusLock
        target: null
        function onActiveFocusChanged() {
            if (!target?.activeFocus)
                Qt.callLater(focusLock.release);
        }
        function release() {
            const win = root.Window.window;
            if (target && !target.activeFocus && win?.active && win.activeFocusItem && win.activeFocusItem !== target)
                target = null;
        }
    }

    function chosen(item, unit, action) {
        const key = action + "/" + unit;
        const current = findTarget(candidate => candidate === item);
        if (!current || !current.available || current.key !== key) {
            refuse(unit);
            return false;
        }
        if (pressless(item))
            return chosenAccessible(item);
        if (root.unpublished || scrolling || pointer.pressGeneration !== generation
                || pointer.pressedItem !== item || pointer.pressKey !== key
                || geometry(item) !== pointer.snapshot || (!keys.down && (actionAt(pointer.origin) !== key
                    || actionAt(contact.point.position) !== key))) {
            cancelled();
            return false;
        }
        if (focusLock.target === item || !inView(item)) {
            revealChoice(item);
            return false;
        }
        pointer.pressKey = "";
        feedback("");
        return true;
    }

    // Quelle der laufenden Aktivierung, falls die Zeile sie meldet (SettingsRow:
    // "tastatur", "zeiger", "zugang"); sonst "".
    function activationOf(item) {
        const source = item?.activationSource;
        return typeof source === "string" ? source : "";
    }

    // Zugänglichkeitsaktion (Bedienungshilfen: Zeile clicked(true), Taste click()):
    // kein Tasten- oder Zeigerdruck läuft. Meldet die Zeile dabei Tastatur oder Zeiger,
    // ist es kein solcher Weg und die Druckprüfung bleibt massgebend.
    function pressless(item) {
        const source = activationOf(item);
        return !pointer.pressKey && !pointer.pressedItem && !keys.down && !contact.active
            && (source === "" || source === "zugang");
    }

    // Dieselbe Zielprüfung wie chosen() ohne die Druckbedingungen: Ziel aktuell und
    // eindeutig (in chosen() geprüft, auch «ungeklärt»), Liste veröffentlicht, nichts
    // rollt, Auskunft eindeutig, keine Fokussperre, vollständig sichtbar.
    function chosenAccessible(item) {
        if (root.unpublished || scrolling || info?.ambiguous || focusLock.target === item || !inView(item)) {
            cancelled();
            return false;
        }
        feedback("");
        return true;
    }

    function revealChoice(item) {
        cancelled();
        if (presented && item.enabled && item.activeFocus) {
            if (!item.visualFocus)
                root.forceActiveFocus(Qt.OtherFocusReason);
            item.forceActiveFocus(Qt.TabFocusReason);
            focusLock.target = item;
            requestPlacement();
        }
    }

    function exposed(item) {
        for (let node = item; node; node = node.parent) {
            if (!node.visible || node.opacity !== 1 || node.scale !== 1 || node.rotation !== 0)
                return false;
        }
        return true;
    }

    function inView(item) {
        if (!presented || !exposed(item) || !item.enabled || !item.width || !item.height)
            return false;
        const windowContent = Window.window.contentItem;
        for (let node = item.parent; node; node = node.parent) {
            if (!node.clip && node !== page && node !== windowContent)
                continue;
            const r = item.mapToItem(node, 0, 0, item.width, item.hasBody ? item.headerBand : item.height);
            if (!(r.width >= 1 && r.height >= 1 && r.x >= 0 && r.y >= 0
                    && r.x + r.width <= node.width && r.y + r.height <= node.height))
                return false;
        }
        return true;
    }

    function restoreFocus(old) {
        if (!old)
            return;
        const same = findTarget((item, unit, action) => item.enabled && unit === old.unit && action === old.action);
        const opposite = {start: "stop", stop: "start", enable: "disable", disable: "enable"};
        const next = same?.item || findTarget((item, unit, action) => item.enabled && unit === old.unit
            && action === opposite[old.action])?.item
            || findTarget((item, unit, action) => item.enabled && unit === old.unit && action === "journal")?.item || packages;
        if (!next.activeFocus)
            next.forceActiveFocus(old.keyboard ? Qt.TabFocusReason : Qt.MouseFocusReason);
        if (!same || old.locked) {
            focusLock.target = next;
            if (old.keyboard && !message)
                cancelled();
        }
    }

    function requestPlacement() {
        placement.target = root.Window.window;
    }

    // Zeilenhöhen und Umbruch sind erst nach dem Layout bekannt.
    Connections {
        id: placement
        target: null
        function onFrameSwapped() {
            target = null;
            const current = root.findTarget(item => item.visualFocus)?.item;
            if (current && page.contentItem) {
                const y = current.mapToItem(page.contentItem, 0, 0).y;
                page.revealRange(y, y + current.height);
            }
            root.checkSelection();
        }
    }

    onWidthChanged: requestPlacement()
    onHeightChanged: requestPlacement()

    // Dieselben Tasten bleiben erhalten. Schmal stehen sie unter dem Namen,
    // breit im vorhandenen Bereich neben dem Text.
    component Actions: Flow {
        property Item below

        function arrange(side, row) {
            if (!below || !side)
                return;
            const buttons = Array.from(children).filter(c => c.visible);
            const needed = buttons.reduce((sum, c) => sum + c.implicitWidth + spacing, -spacing);
            // Auch neben einer einzelnen Taste muss der Dienstname noch Platz haben.
            const limit = buttons.length === 1
                ? 2 * (row.paddingH ?? 0) + Theme.iconSize + Theme.spacingL + SettingsMetrics.rowContentSpacing + SettingsMetrics.previewTileMinWidth + needed
                : needed <= SettingsMetrics.buttonGroupCompactThreshold ? SettingsMetrics.windowMinWidth : SettingsMetrics.compactBreakpoint;
            const slot = row.width >= limit ? side : below;
            width = slot === below ? Math.max(0, row.width - 2 * (row.paddingH ?? 0)) : undefined;
            if (slot === parent)
                return;
            const focused = buttons.find(c => c.visualFocus);
            const locked = focused && focusLock.target === focused;
            if (focused)
                root.forceActiveFocus(Qt.OtherFocusReason);
            parent = slot;
            if (focused) {
                focused.forceActiveFocus(Qt.TabFocusReason);
                placement.target = root.Window.window;
            }
            if (locked)
                focusLock.target = focused;
        }
    }

    SettingsNoteRow {
        id: status
        width: Math.min(parent.width, SettingsMetrics.contentMaxWidth)
        anchors.horizontalCenter: parent.horizontalCenter
        maxHeight: Math.max(Theme.buttonHeightS, root.height / 2)
        monospace: root.failures.size > 0
        noteIconName: root.message || root.outdated || (!root.loading && (!root.listValid || root.partial)) ? "warning" : "info"
        // Fehlgeschlagene Dienstaktionen behalten die Warnfarbe.
        tint: root.failures.size > 0 ? Theme.warning : Theme.surfaceVariantText
        tintBackground: root.failures.size > 0 ? Theme.warningHover : SettingsMetrics.controlSurface
        text: {
            let state = "";
            if (root.outdated)
                state = I18n.tr("Services changed meanwhile · Waiting for the current list");
            else if (root.loading)
                state = root.info ? I18n.tr("Refreshing services…") : I18n.tr("Reading services…");
            else if (root.stale)
                state = I18n.tr("Last known state · Refresh failed");
            else if (!root.listValid)
                state = I18n.tr("Service list unavailable");
            else if (root.partial)
                state = I18n.tr("Service list incomplete");
            return [state, root.message].filter(Boolean).join("\n") || I18n.tr("Autostart also starts or stops the service immediately.");
        }
    }

    SettingsPage {
        id: page
        enabled: root.presented && opacity === 1 && scale === 1
        anchors.topMargin: root.loading ? Math.max(status.height, root.previousHeight) : status.height
        onHeightChanged: root.requestPlacement()
        onContentHeightChanged: root.requestPlacement()
        onContentYChanged: {
            pointer.invalidate();
            root.checkSelection();
        }
        SettingsCard {
            iconName: "deployed_code"
            title: "Shell"
            settingKey: "alpeServiceShell"
            tags: ["dienste", "services", "systemd", "alpe.service", "neustart"]

            SettingsRow {
                id: shellState
                title: "alpe (alpe.service)"
                subtitle: root.stateText(root.shell) || I18n.tr("Service status unknown")
                iconName: root.shell?.ActiveState === "active" ? "check_circle" : "info"
                iconColor: root.shell?.ActiveState === "active" ? Theme.primary : Theme.surfaceVariantText

                onWidthChanged: logActions?.arrange(logSide, shellState)
                Row {
                    id: logSide
                    anchors.verticalCenter: parent ? parent.verticalCenter : undefined
                }
                body: Actions {
                    id: logActions
                    Component.onCompleted: {
                        below = parent;
                        arrange(logSide, shellState);
                    }
                    ActionButton {
                        id: shellLog
                        text: "Protokoll"
                        iconName: "receipt_long"
                        variant: "text"
                        onClicked: if (root.chosen(shellLog, Proc.shellUnit, "journal")) root.journal(Proc.shellUnit)
                    }
                }
            }

            SettingsRow {
                visible: !!root.shell?.dropins?.length
                title: "Ergänzungen (Drop-ins)"
                subtitle: root.shell?.dropins?.map(p => p.split("/").pop()).join(" · ") ?? ""
                iconName: "tune"
            }

            SettingsRow {
                id: restartRow
                title: "Shell neu starten"
                subtitle: "Startet Leiste, Dock und diese Einstellungen neu; offene Fenster bleiben."
                iconName: "restart_alt"

                onWidthChanged: restartActions?.arrange(restartSide, restartRow)
                Row {
                    id: restartSide
                    anchors.verticalCenter: parent ? parent.verticalCenter : undefined
                }
                body: Actions {
                    id: restartActions
                    Component.onCompleted: {
                        below = parent;
                        arrange(restartSide, restartRow);
                    }
                    AlpeButton {
                        id: shellRestart
                        Keys.forwardTo: [keys]
                        // Bewusst nicht an die Diensteliste gebunden: Der Neustart muss
                        // gerade dann gehen, wenn die Dienstesteuerung nicht antwortet.
                        // Der Befehl ist fest, die Wahl prüft chosen().
                        enabled: root.exposed(shellRestart)
                        text: "Neu starten"
                        variant: "tonal"
                        onClicked: {
                            if (root.chosen(shellRestart, Proc.shellUnit, "shell"))
                                Quickshell.execDetached(Proc.shellRestartCommand);
                        }
                    }
                }
            }
        }

        SettingsCard {
            iconName: "settings_applications"
            title: "Eigene Dienste"
            settingKey: "alpeServiceOwn"

            SettingsNoteRow {
                visible: root.listValid && !root.partial && root.own.length === 0 && root.masked.length === 0
                noteIconName: "info"
                tint: Theme.surfaceVariantText
                tintBackground: SettingsMetrics.controlSurface
                text: I18n.tr("No personal services reported.")
            }

            SettingsRow {
                visible: root.masked.length > 0
                title: "Bewusst abgeschaltet (maskiert)"
                subtitle: root.masked.map(s => root.pretty(s.Id)).join(" · ") + " – zurück mit «systemctl --user unmask NAME»"
                iconName: "block"
            }

            Repeater {
                id: ownRows
                model: root.own

                SettingsToggleRow {
                    id: svc
                    enabled: root.exposed(svc)
                    required property var modelData
                    readonly property bool canWrite: root.listValid && root.writable(modelData)
                    // Schalterzustand und Verfügbarkeit lokal; SettingsToggleRow selbst bleibt unverändert.
                    // Ein gesperrter oder unbekannter Schalter löst über chosen() nichts aus.
                    readonly property bool switchKnown: checked || modelData.UnitFileState === "disabled"
                    readonly property bool actionAvailable: canWrite && switchKnown
                    Keys.forwardTo: [keys]
                    checked: modelData.UnitFileState === "enabled"

                    function target(visit) {
                        const unit = modelData.Id;
                        return visit(start, unit, modelData.ActiveState === "active" ? "stop" : "start")
                            || visit(restart, unit, "restart") || visit(log, unit, "journal")
                            || visit(controls, unit, "gap")
                            || visit(svc, unit, checked ? "disable" : "enable", controls);
                    }

                    text: root.displayName(modelData.Id)
                    description: (modelData.Description && modelData.Description !== modelData.Id ? modelData.Description + " · " : "")
                        + root.stateText(modelData) + " · " + (switchKnown
                            ? "Autostart " + (checked ? "an" : "aus") : I18n.tr("Autostart unknown"))
                    onToggled: value => {
                        const action = value ? "enable" : "disable";
                        if (root.chosen(svc, modelData.Id, action))
                            root.act(action, modelData.Id);
                    }

                    onWidthChanged: controls?.arrange(side, svc)
                    accessory: Row { id: side }
                    body: Actions {
                        id: controls
                        spacing: Theme.spacingXS
                        Component.onCompleted: {
                            below = parent;
                            arrange(side, svc);
                        }
                        ActionButton {
                            id: start
                            available: svc.canWrite
                            text: svc.modelData.ActiveState === "active" ? "Stoppen" : "Starten"
                            variant: "text"
                            onClicked: {
                                const action = svc.modelData.ActiveState === "active" ? "stop" : "start";
                                if (root.chosen(start, svc.modelData.Id, action))
                                    root.act(action, svc.modelData.Id);
                            }
                        }
                        ActionButton {
                            id: restart
                            available: svc.canWrite
                            text: "Neu starten"
                            variant: "text"
                            visible: svc.modelData.ActiveState === "active"
                            onClicked: if (root.chosen(restart, svc.modelData.Id, "restart")) root.act("restart", svc.modelData.Id)
                        }
                        ActionButton {
                            id: log
                            text: "Protokoll"
                            variant: "text"
                            onClicked: if (root.chosen(log, svc.modelData.Id, "journal")) root.journal(svc.modelData.Id)
                        }
                    }
                }
            }
        }

        SettingsCard {
            iconName: "list"
            title: "Weitere Benutzerdienste"
            settingKey: "alpeServiceOthers"

            SettingsToggleRow {
                id: packages
                Keys.forwardTo: [keys]
                enabled: root.exposed(packages) && !!root.info
                text: "Laufende Dienste des Systems zeigen"
                description: I18n.tr("Package services") + (root.info && !root.partial ? " · " + root.others.length : "")
                    + " (PipeWire, Schlüsselbund …). Nur ansehen und neu starten; an- und abschalten lieber nicht."
                checked: root.showAll
                onToggled: value => {
                    if (!root.chosen(packages, "", value ? "show" : "hide"))
                        return;
                    root.showAll = value;
                    root.requestPlacement();
                }
            }

            Repeater {
                id: otherRows
                model: root.showAll ? root.others : []

                SettingsRow {
                    id: other
                    required property var modelData

                    function target(visit) {
                        return visit(otherRestart, modelData.Id, "restart") || visit(otherLog, modelData.Id, "journal");
                    }

                    title: root.displayName(modelData.Id)
                    subtitle: (modelData.Description ? modelData.Description + " · " : "") + root.stateText(modelData)
                    iconName: modelData.ActiveState === "failed" ? "error_outline" : "radio_button_checked"
                    iconColor: modelData.ActiveState === "failed" ? Theme.error : Theme.primary

                    onWidthChanged: otherControls?.arrange(otherSide, other)
                    Row {
                        id: otherSide
                        anchors.verticalCenter: parent ? parent.verticalCenter : undefined
                    }
                    body: Actions {
                        id: otherControls
                        spacing: Theme.spacingXS
                        Component.onCompleted: {
                            below = parent;
                            arrange(otherSide, other);
                        }
                        ActionButton {
                            id: otherRestart
                            available: root.listValid && root.writable(other.modelData)
                            text: "Neu starten"
                            variant: "text"
                            onClicked: if (root.chosen(otherRestart, other.modelData.Id, "restart")) root.act("restart", other.modelData.Id)
                        }
                        ActionButton {
                            id: otherLog
                            text: "Protokoll"
                            variant: "text"
                            onClicked: if (root.chosen(otherLog, other.modelData.Id, "journal")) root.journal(other.modelData.Id)
                        }
                    }
                }
            }
        }

        SettingsCard {
            iconName: "line_start"
            title: "Autostart"
            settingKey: "alpeServiceAutostart"

            SettingsNavRow {
                id: apps
                enabled: root.exposed(apps)
                Keys.forwardTo: [keys]
                title: I18n.tr("Autostart apps")
                hint: "Programme und Befehle, die mit der Sitzung starten (~/.config/autostart)"
                iconName: "line_start"
                onClicked: keyboard => {
                    if (root.chosen(apps, "", "apps"))
                        root.parentModal?.navigateTo("autostart", keyboard);
                }
            }
        }
    }
}
