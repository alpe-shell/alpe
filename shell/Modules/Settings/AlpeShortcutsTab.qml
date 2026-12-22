pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Controls as Controls
import Quickshell
import Quickshell.Wayland
import qs.Common
import qs.Services
import qs.Alpe.Widgets
import qs.Modules.Settings.Widgets

// Alpe: Tastenkürzel unter KWin. Alle globalen Kürzel aus kglobalaccel (KWin, Alpe, Plasma,
// Programme) an einem Ort; ändern wie in KDEs Dialog über setForeignShortcutKeys. Ersetzt unter
// KWin die Seite des Ursprungsprojekts, die nur Niri und Hyprland kennt.
//
// Alpe: Die Liste ist eine ListView (nur sichtbare Zeilen entstehen). Vorher stand jede der
// über 300 Aktionen als SettingsRow in einer SettingsGroup; die legt bei jeder neuen Zeile alle
// Zeilen neu aus und baut ihre Hintergründe neu – bei jedem Tastendruck in der Suche, was die
// Shell minutenlang festhielt. Die Suche wartet jetzt 150 ms. Während der Aufnahme hält ein
// ShortcutInhibitor (keyboard-shortcuts-inhibit, von KWin unterstützt) KWins Kürzel an, sonst
// löste Meta+… die bestehende Aktion aus, statt hier anzukommen. Neu: Kürzel für Programme und
// eigene Befehle anlegen, wie «Neu hinzufügen» in KDEs Systemeinstellungen.
Item {
    id: root
    clip: true

    property var parentModal: null

    property var info: null
    property bool loading: false
    property string filter: ""
    property string filterText: ""
    property string group: ""
    // Aufnahme: Zeile {component, action, componentName, actionName, keys} oder neues Kürzel {isNew, spec}
    property var capture: null
    // Kombination, die schon belegt ist: {combo, owner, seen, target, restore, revision, state, changed}.
    // state: pruefen (frische Liste ausstehend) | bereit | frei | weg | unklar (Liste nicht lesbar)
    property var conflict: null
    property string message: ""

    // Alpe: Stand der Belegungsliste. Jede gelesene Liste erhöht listRevision. Ein offener Konflikt gilt nur
    // für den Stand, für den er bewertet wurde, und wird bei jeder neuen Liste neu bewertet (entwerten statt
    // übernehmen). Übernehmen geht erst, wenn nach dem Konflikt eine Liste ohne laufende Schreibaufträge
    // gelesen wurde. Eigentümer, Kombination und Ziel kommen beim Übernehmen aus dieser Liste.
    property int listRevision: 0
    property int readSerial: 0
    property int writesPending: 0
    property bool listCurrent: false
    // Nur eine Antwort mit available: true ist eine Belegungsliste. Meldet der Dienst einen Fehler
    // (available: false, leere Liste), ist die Belegung unbekannt, nicht frei.
    readonly property bool listKnown: info !== null && info.available === true

    // Neues Kürzel
    property string newKind: "app"           // app | command
    property var apps: []                    // [{id, name}]
    property string appsState: "loading"      // loading | ready | failed
    property string newApp: ""               // Desktop-Datei-ID
    property string newName: ""
    property string newCommand: ""

    // Angezeigte Zeilen (von rebuild() gefüllt, nicht als Bindung: sonst rechnet jede Taste alles neu)
    property var shown: []
    property int total: 0

    readonly property string groupCustom: "Eigene Befehle"
    readonly property string groupApps: "Programme starten"

    AlpeKwinBackend {
        id: backend
    }

    readonly property bool inhibiting: inhibitor.active

    ShortcutInhibitor {
        id: inhibitor
        window: root.parentModal
        enabled: root.capture !== null
    }

    Timer {
        id: filterDelay
        interval: 150
        onTriggered: root.filter = root.filterText
    }

    // Wer während der Aufnahme weggeht, soll KDEs Kürzel nicht dauerhaft angehalten zurücklassen.
    Timer {
        id: captureTimeout
        interval: 20000
        onTriggered: {
            root.endCapture();
            root.message = "Aufnahme beendet (keine Taste gedrückt).";
        }
    }

    function refresh() {
        readSerial += 1;
        const serial = readSerial;
        loading = true;
        listCurrent = false;
        backend.run(["shortcuts"], result => {
            // Nur die jüngste Leseanfrage zählt; eine ältere Antwort kann einen überholten Stand tragen.
            if (serial !== root.readSerial)
                return;
            root.loading = false;
            if (result) {
                root.info = result;
                if (result.available === true) {
                    root.listRevision += 1;
                    root.listCurrent = root.writesPending === 0;
                }
            }
            root.reviewConflict();
        }, true);
    }

    function loadApps() {
        appsState = "loading";
        backend.run(["apps"], (result, exitCode) => {
            const valid = a => typeof a?.id === "string" && a.id.trim() !== ""
                            && typeof a.name === "string" && a.name.trim() !== "";
            if (exitCode !== 0 || !Array.isArray(result?.apps) || !result.apps.every(valid)) {
                appsState = "failed";
                return;
            }
            apps = result.apps;
            appsState = "ready";
        });
    }

    Component.onCompleted: {
        refresh();
        loadApps();
    }
    Component.onDestruction: {
        if (capture !== null)
            backend.run(["block", "off"]);
    }

    onComponentsChanged: rebuild(true)
    onFilterChanged: rebuild(false)
    onGroupChanged: rebuild(false)

    readonly property var components: info ? info.components : []
    readonly property var groupNames: {
        const out = [];
        for (const c of components)
            if (out.indexOf(groupOf(c)) < 0)
                out.push(groupOf(c));
        return out;
    }

    function groupOf(c) {
        return c.custom ? groupCustom : c.launch ? groupApps : c.name;
    }

    function rebuild(keepScroll) {
        const y = list.contentY - list.originY;
        const out = [];
        const needle = filter.trim().toLowerCase();
        let count = 0;
        let last = null;
        for (const c of components) {
            const g = groupOf(c);
            if (group !== "" && g !== group)
                continue;
            for (const a of c.actions) {
                count += 1;
                const keys = a.keys.map(k => keyText(k)).join(", ");
                // Bei Programmen heisst die Aktion «Starten»: der Name des Programms ist der Titel.
                const title = c.launch && a.action === "_launch" ? c.name : a.name;
                if (needle !== "" && (title + " " + a.name + " " + c.name + " " + keys).toLowerCase().indexOf(needle) < 0)
                    continue;
                const changed = JSON.stringify(a.keys) !== JSON.stringify(a.defaults);
                const row = {
                    "uid": c.component + "\u0001" + a.action,
                    "group": g,
                    "component": c.component,
                    "componentName": c.name,
                    "action": a.action,
                    "actionName": title,
                    "keys": a.keys,
                    "defaults": a.defaults,
                    "keyLabel": keys !== "" ? keys : "–",
                    "changed": changed && !c.launch,
                    "removable": c.launch === true,
                    "custom": c.custom === true,
                    "command": c.command ?? "",
                    "first": last === null || last.group !== g,
                    "last": true
                };
                if (last !== null && last.group === g)
                    last.last = false;
                out.push(row);
                last = row;
            }
        }
        total = count;
        shown = out;
        // Ein neues Modell macht die erste Zeile zur aktuellen (die Bindung -1 geht dabei verloren),
        // und die aktuelle Zeile bekäme den Fokus.
        list.currentIndex = -1;
        if (keepScroll)
            Qt.callLater(() => list.contentY = Math.min(list.originY + y, list.maximumContentY));
    }

    function subtitleOf(row) {
        const parts = [];
        if (row.group !== row.componentName && !row.custom && row.action !== "_launch")
            parts.push(row.componentName);
        if (row.custom && row.command !== "")
            parts.push(row.command);
        if (row.changed && row.defaults.length > 0)
            parts.push("Vorgabe: " + row.defaults.map(k => keyText(k)).join(", "));
        return parts.join(" · ");
    }

    // ---------------------------------------------------------------- Tasten

    readonly property int modMask: Qt.ShiftModifier | Qt.ControlModifier | Qt.AltModifier | Qt.MetaModifier
    readonly property var names: ({
            [Qt.Key_Escape]: "Esc", [Qt.Key_Tab]: "Tab", [Qt.Key_Backtab]: "Tab", [Qt.Key_Backspace]: "Rücktaste",
            [Qt.Key_Return]: "Eingabe", [Qt.Key_Enter]: "Eingabe", [Qt.Key_Insert]: "Einfg", [Qt.Key_Delete]: "Entf",
            [Qt.Key_Pause]: "Pause", [Qt.Key_Print]: "Druck", [Qt.Key_Home]: "Pos1", [Qt.Key_End]: "Ende",
            [Qt.Key_Left]: "←", [Qt.Key_Up]: "↑", [Qt.Key_Right]: "→", [Qt.Key_Down]: "↓",
            [Qt.Key_PageUp]: "Bild↑", [Qt.Key_PageDown]: "Bild↓", [Qt.Key_Space]: "Leertaste",
            [Qt.Key_VolumeDown]: "Leiser", [Qt.Key_VolumeUp]: "Lauter", [Qt.Key_VolumeMute]: "Stumm",
            [Qt.Key_MediaPlay]: "Wiedergabe", [Qt.Key_MediaTogglePlayPause]: "Wiedergabe/Pause", [Qt.Key_MediaStop]: "Stopp",
            [Qt.Key_MediaPrevious]: "Zurück", [Qt.Key_MediaNext]: "Weiter", [Qt.Key_MonBrightnessUp]: "Heller",
            [Qt.Key_MonBrightnessDown]: "Dunkler", [Qt.Key_Calculator]: "Rechner", [Qt.Key_Launch0]: "Start 0",
            [Qt.Key_MicMute]: "Mikrofon aus", [Qt.Key_PowerOff]: "Ein/Aus", [Qt.Key_Sleep]: "Ruhezustand"
        })

    function keyText(combo) {
        combo = combo | 0;
        if (combo === 0)
            return "";
        const parts = [];
        if (combo & Qt.MetaModifier)
            parts.push("Meta");
        if (combo & Qt.ControlModifier)
            parts.push("Strg");
        if (combo & Qt.AltModifier)
            parts.push("Alt");
        if (combo & Qt.ShiftModifier)
            parts.push("Umschalt");
        const key = combo & ~(modMask | Qt.KeypadModifier);
        let name = names[key];
        if (name === undefined) {
            if (key >= Qt.Key_F1 && key <= Qt.Key_F35)
                name = "F" + (key - Qt.Key_F1 + 1);
            else if (key >= 0x20 && key < 0x7f)
                name = String.fromCharCode(key).toUpperCase();
            else if (key >= 0xa0 && key <= 0xff)
                name = String.fromCharCode(key).toUpperCase();
            else
                name = "0x" + key.toString(16);
        }
        parts.push(name);
        return parts.join("+");
    }

    function owner(combo, except) {
        for (const c of components)
            for (const a of c.actions)
                if (a.keys.indexOf(combo) >= 0 && !(c.component === except.component && a.action === except.action))
                    return {
                        "component": c.component,
                        "componentName": c.name,
                        "action": a.action,
                        "actionName": c.launch && a.action === "_launch" ? c.name : a.name,
                        "keys": a.keys
                    };
        return null;
    }

    // Aktion mit ihren Tasten aus der zuletzt gelesenen Liste, oder null.
    function currentAction(ref) {
        for (const c of components)
            for (const a of c.actions)
                if (c.component === ref.component && a.action === ref.action)
                    return {
                        "component": c.component,
                        "componentName": c.name,
                        "action": a.action,
                        "actionName": c.launch && a.action === "_launch" ? c.name : a.name,
                        "keys": a.keys,
                        "defaults": a.defaults ?? []
                    };
        return null;
    }

    // Schreibaufträge zählen; die Rückmeldung (ok) erreicht then, sonst wird die Liste neu gelesen.
    function setKeys(target, keys, then) {
        writesPending += 1;
        listCurrent = false;
        backend.run(["shortcut-set", JSON.stringify({
                "component": target.component,
                "action": target.action,
                "componentName": target.componentName,
                "actionName": target.actionName,
                "keys": keys
            })], result => {
            root.writesPending -= 1;
            if (then)
                then(result?.ok === true);
            else
                root.refresh();
        });
    }

    // Kombination einer Zeile oder einem neuen Kürzel geben. Die Meldung folgt der Rückmeldung.
    function assign(target, combo, then) {
        if (target.isNew) {
            writesPending += 1;
            listCurrent = false;
            backend.run(["shortcut-new", JSON.stringify(Object.assign({}, target.spec, {
                    "keys": [combo]
                }))], result => {
                root.writesPending -= 1;
                const ok = result?.ok === true;
                if (ok) {
                    root.newName = "";
                    root.newCommand = "";
                }
                if (then)
                    then(ok);
                else
                    root.message = ok ? "«" + target.actionName + "» startet jetzt mit " + root.keyText(combo) + "."
                                      : "Konnte das Kürzel nicht anlegen" + (result?.error ? ": " + result.error : ".");
                root.refresh();
            });
            return;
        }
        // Neue Kombination ersetzt die erste; eine zweite bleibt. Massgebend ist die zuletzt gelesene Liste.
        const current = currentAction(target) ?? target;
        const rest = current.keys.filter((k, i) => i > 0 && k !== combo);
        setKeys(current, [combo].concat(rest), ok => {
            if (then)
                then(ok);
            else
                root.message = ok ? current.actionName + ": " + root.keyText(combo)
                                  : "Konnte das Kürzel für «" + current.actionName + "» nicht setzen.";
            root.refresh();
        });
    }

    function remove(row) {
        writesPending += 1;
        listCurrent = false;
        backend.run(["shortcut-remove", JSON.stringify({
                "component": row.component,
                "action": row.action
            })], result => {
            root.writesPending -= 1;
            if (result?.ok !== true)
                root.message = "Konnte «" + row.actionName + "» nicht entfernen.";
            else
                root.message = row.custom ? "«" + row.actionName + "» entfernt." : row.actionName + ": kein Kürzel mehr";
            root.refresh();
        });
    }

    // Vorgabe wiederherstellen. Gehört eine Taste der Vorgabe inzwischen einer anderen Aktion, entscheidest
    // du das wie bei einer Aufnahme; ohne Zustimmung bleibt die fremde Belegung.
    function restoreDefaults(row) {
        const current = currentAction(row);
        if (!current)
            return;
        for (const k of current.defaults) {
            const other = owner(k, current);
            if (other) {
                openConflict(k, other, current, true);
                return;
            }
        }
        setKeys(current, current.defaults, ok => {
            root.message = ok ? current.actionName + ": wieder " + (current.defaults.map(k => root.keyText(k)).join(", ") || "ohne Kürzel")
                              : "Konnte die Vorgabe für «" + current.actionName + "» nicht setzen.";
            root.refresh();
        });
    }

    // Vorgabe ohne Tasten, die weiterhin anderen Aktionen gehören.
    function restoreKeys(target, combo) {
        const current = currentAction(target) ?? target;
        return (current.defaults ?? []).filter(k => k === combo || !owner(k, current));
    }

    // Aktionen in Listenzeilen (Vorgabe, Entfernen) wirken nur auf eine ganz sichtbare Taste. Eine verdeckte
    // oder angeschnittene wird eingeblendet; erst der nächste Druck wirkt. Ein Klick zählt nur, wenn der
    // Zeiger beim Loslassen noch über der Taste liegt (der Inhalt kann darunter wegrollen).
    function listActionReady(item, at) {
        // Druckpunkt (Maus, bei der Leertaste die Tastenmitte) muss noch auf der Taste liegen.
        if (!isNaN(at.x)) {
            const p = item.mapFromItem(null, at.x, at.y);
            if (p.x < 0 || p.y < 0 || p.x > item.width || p.y > item.height)
                return false;
        }
        const top = item.mapToItem(list.contentItem, 0, 0).y;
        const bottom = top + item.height;
        const minY = list.originY;
        const maxY = Math.max(minY, minY + list.contentHeight - list.height);
        let y = list.contentY;
        if (bottom > y + list.height - (list.revealInsetBottom ?? 0))
            y = bottom - list.height + (list.revealInsetBottom ?? 0);
        if (top < y + (list.revealInsetTop ?? 0))
            y = top - (list.revealInsetTop ?? 0);
        y = Math.max(minY, Math.min(maxY, y));
        if (Math.abs(y - list.contentY) <= 0.5)
            return true;
        list.contentY = y;
        return false;
    }

    function beginCapture(row) {
        conflict = null;
        message = "";
        capture = row;
        backend.run(["block", "on"]);
        captureTimeout.restart();
        catcher.forceActiveFocus();
    }

    function endCapture() {
        captureTimeout.stop();
        if (capture !== null)
            backend.run(["block", "off"]);
        capture = null;
    }

    function captured(combo) {
        const target = capture;
        endCapture();
        // Ohne lesbare Belegung kein stilles Zuweisen: erst eine erneute Prüfung entscheidet (Eigentümer unbekannt).
        if (!listKnown) {
            openConflict(combo, null, target, false);
            return;
        }
        const other = owner(combo, target);
        if (other) {
            openConflict(combo, other, target, false);
            return;
        }
        assign(target, combo);
    }

    // Der Entscheid gilt erst für eine frisch gelesene Liste. Der Fokus geht sichtbar auf «Abbrechen».
    function openConflict(combo, other, target, restore) {
        conflict = {
            "combo": combo,
            "owner": other,
            "seen": other,
            "target": target,
            "restore": restore === true,
            "revision": listRevision,
            "state": "pruefen",
            "changed": false
        };
        refresh();
        Qt.callLater(focusConflict);
    }

    // Bei jeder neuen Liste: Eigentümer, Kombination und Ziel neu bestimmen. Ein neuer Stand bekommt eine
    // neue Nummer; eine Zustimmung zum vorigen Stand gilt nicht mehr.
    function reviewConflict() {
        const c = conflict;
        if (!c)
            return;
        const next = Object.assign({}, c, {
            "revision": listRevision
        });
        if (!listCurrent) {
            next.state = loading || writesPending > 0 ? "pruefen" : "unklar";
        } else {
            const target = c.target.isNew ? c.target : currentAction(c.target);
            const other = target ? owner(c.combo, target) : null;
            if (!target) {
                next.state = "weg";
            } else if (!other) {
                next.state = "frei";
                next.target = target;
            } else {
                next.state = "bereit";
                next.owner = other;
                next.target = target;
                next.changed = c.changed || !c.seen || other.component !== c.seen.component || other.action !== c.seen.action;
            }
        }
        conflict = next;
    }

    function focusConflict() {
        if (conflict !== null && conflictCancel.visible)
            conflictCancel.forceActiveFocus(Qt.TabFocusReason);
    }

    // Ziel, das nach dem Entscheid sichtbar bleiben soll, bis Leiste und Liste ihre Höhe nachgeführt haben.
    // Eigenes Rollen oder ein Fokuswechsel beendet das.
    property Item revealTarget: null

    function keepRevealed() {
        const target = revealTarget;
        if (!target)
            return;
        let holds = false;
        for (let p = Window.activeFocusItem; p; p = p.parent)
            holds = holds || p === target;
        if (!holds || list.moving || list.isUserScrolling || list.isMomentumActive) {
            revealTarget = null;
            return;
        }
        listActionReady(target, Qt.point(NaN, NaN));
    }

    // Nach dem Entscheid zurück zur Aufnahme bzw. zur Zeile, sichtbar fokussiert.
    function focusAfterConflict(target) {
        Qt.callLater(() => {
            if (root.conflict !== null || root.capture !== null)
                return;
            if (target.isNew) {
                list.headerItem?.focusRecordButton();
                return;
            }
            for (let i = 0; i < root.shown.length; i++) {
                if (root.shown[i].component !== target.component || root.shown[i].action !== target.action)
                    continue;
                // Die Leiste schrumpft ohne Konfliktzeile; erst danach stimmt die Höhe der Liste.
                toolbar.forceLayout();
                list.forceLayout();
                list.positionViewAtIndex(i, ListView.Contain);
                const item = list.itemAtIndex(i);
                if (item) {
                    item.focusRow();
                    root.revealTarget = item;
                    root.listActionReady(item, Qt.point(NaN, NaN));
                }
                return;
            }
        });
    }

    // take: Zustimmung zum gezeigten Stand revision. Nur der aktuelle, frisch gelesene Stand zählt.
    function resolveConflict(take, revision) {
        const c = conflict;
        if (!c)
            return;
        if (!take || c.state === "weg") {
            conflict = null;
            focusAfterConflict(c.target);
            return;
        }
        if (revision !== c.revision || c.state === "pruefen")
            return;
        if (c.state === "unklar") {
            conflict = Object.assign({}, c, {
                "state": "pruefen"
            });
            refresh();
            return;
        }
        conflict = null;
        focusAfterConflict(c.target);
        if (c.state === "frei") {
            if (c.restore)
                setKeys(c.target, restoreKeys(c.target, c.combo), ok => {
                    root.message = ok ? c.target.actionName + ": Vorgabe wiederhergestellt" : "Konnte die Vorgabe für «" + c.target.actionName + "» nicht setzen.";
                    root.refresh();
                });
            else
                assign(c.target, c.combo);
            return;
        }
        // Eigentümer, seine Tasten und das Ziel stammen aus der Liste, für die du zugestimmt hast.
        const other = c.owner;
        message = "Übernehme " + keyText(c.combo) + " …";
        setKeys(other, other.keys.filter(k => k !== c.combo), ok => {
            if (!ok) {
                root.message = "«" + other.actionName + "» liess sich nicht ändern. " + root.keyText(c.combo) + " bleibt dort.";
                root.refresh();
                return;
            }
            const done = assigned => {
                root.message = assigned ? root.keyText(c.combo) + " gehört jetzt zu «" + c.target.actionName + "», nicht mehr zu «" + other.actionName + "»."
                                        : root.keyText(c.combo) + " ist bei «" + other.actionName + "» entfernt, «" + c.target.actionName + "» liess sich aber nicht setzen.";
            };
            if (c.restore)
                root.setKeys(c.target, root.restoreKeys(c.target, c.combo), restored => {
                    done(restored);
                    root.refresh();
                });
            else
                root.assign(c.target, c.combo, done);
        });
    }

    readonly property string conflictText: {
        const c = conflict;
        if (!c)
            return "";
        const at = c.owner ? "an «" + c.owner.actionName + "» (" + c.owner.componentName + ")" : "Belegung unbekannt";
        switch (c.state) {
        case "pruefen":
            return at + ". Die aktuelle Belegung wird geprüft …";
        case "unklar":
            return at + ". Die aktuelle Belegung liess sich nicht lesen; übernehmen geht erst nach einer erneuten Prüfung.";
        case "frei":
            return (c.seen ? "Die Belegung hat sich geändert. " : "") + "«Zuweisen» gibt die Taste «" + c.target.actionName + "».";
        case "weg":
            return "Die Belegung hat sich geändert. Nimm die Taste bei Bedarf neu auf.";
        }
        // Ein erstmals lesbarer Eintrag belegt keinen Wechsel der Belegung.
        if (c.changed && c.seen)
            return at + ". Die Belegung hat sich geändert. Entscheide neu.";
        return at + (c.restore ? ". «Trotzdem übernehmen» stellt die Vorgabe von «" + c.target.actionName + "» wieder her." : "");
    }

    readonly property var newApplication: apps.find(a => a.id === newApp) ?? null
    readonly property bool newReady: newKind === "app" ? newApplication !== null : newName.trim() !== "" && newCommand.trim() !== ""

    function captureNew() {
        if (!newReady)
            return;
        if (newKind === "app")
            beginCapture({
                "isNew": true,
                "component": newApplication.id,
                "action": "_launch",
                "componentName": newApplication.name,
                "actionName": newApplication.name,
                "keys": [],
                "spec": {
                    "kind": "app",
                    "id": newApplication.id,
                    "name": newApplication.name
                }
            });
        else
            beginCapture({
                "isNew": true,
                "component": "",
                "action": "_launch",
                "componentName": newName.trim(),
                "actionName": newName.trim(),
                "keys": [],
                "spec": {
                    "kind": "command",
                    "name": newName.trim(),
                    "command": newCommand.trim()
                }
            });
    }

    // Unsichtbarer Fänger für die Aufnahme
    Item {
        id: catcher
        focus: root.capture !== null
        Keys.onPressed: event => {
            event.accepted = true;
            const k = event.key;
            if (k === Qt.Key_Shift || k === Qt.Key_Control || k === Qt.Key_Alt || k === Qt.Key_Meta || k === Qt.Key_Super_L || k === Qt.Key_Super_R || k === Qt.Key_AltGr || k === Qt.Key_unknown)
                return;
            const mods = event.modifiers & root.modMask;
            if (k === Qt.Key_Escape && mods === 0) {
                root.endCapture();
                return;
            }
            if ((k === Qt.Key_Backspace || k === Qt.Key_Delete) && mods === 0) {
                const target = root.capture;
                root.endCapture();
                if (target.isNew)
                    return;
                root.setKeys(target, [], ok => {
                    root.message = ok ? target.actionName + ": kein Kürzel mehr" : "Konnte das Kürzel von «" + target.actionName + "» nicht entfernen.";
                    root.refresh();
                });
                return;
            }
            // Buchstaben als Grossbuchstaben-Code wie Qt; Umschalt+Tab kommt als Backtab.
            const key = k === Qt.Key_Backtab ? Qt.Key_Tab : k;
            root.captured(mods | key);
        }
        onActiveFocusChanged: if (!activeFocus && root.capture !== null) root.endCapture()
    }

    // Suche und Bereich bleiben ausserhalb des Fokusbereichs der Liste. Sonst nähme jede
    // Modelländerung beim Tippen der Suche den Fokus. Nur bei Platzmangel scrollt die Leiste mit.
    Column {
        id: toolbar

        width: list.columnWidth
        anchors.horizontalCenter: parent.horizontalCenter
        topPadding: Theme.spacingXS + SettingsMetrics.focusGutter
        bottomPadding: SettingsMetrics.cardGap
        y: height > list.y ? Math.max(list.y - height, Math.min(0, list.originY - list.contentY)) : 0
        z: 1

        // Nur im niedrigen Fenster liegen auch die Filter im verschiebbaren Bereich.
        function revealField() {
            if (list.y !== 0 || list.isUserScrolling || list.isMomentumActive || list.moving)
                return;
            const field = Window.activeFocusItem;
            if (field?.focusReason === Qt.MouseFocusReason)
                return;
            for (let p = field; p; p = p.parent) {
                if (p !== toolbar)
                    continue;
                const y = list.originY + field.mapToItem(toolbar, 0, 0).y;
                list.revealRange(y - Theme.spacingL, y + field.height + Theme.spacingL);
                return;
            }
        }

        Window.onActiveFocusItemChanged: revealField()

        SettingsCard {
            width: parent.width
            iconName: "keyboard"
            title: "Tastenkürzel"
            settingKey: "alpeShortcuts"
            tags: ["tastenkürzel", "shortcuts", "keybinds", "kwin", "kglobalaccel"]

            SettingsNoteRow {
                visible: root.info !== null && !root.info.available
                neutralNote: true
                text: "Der Dienst für globale Kürzel (kglobalaccel) antwortet nicht."
            }

            SettingsTextFieldRow {
                text: "Suchen"
                placeholderText: "Aktion, Bereich oder Taste, etwa «Meta+S»"
                value: root.filterText
                onValueEdited: value => {
                    root.filterText = value;
                    filterDelay.restart();
                }
            }

            SettingsDropdownRow {
                text: "Bereich"
                enableFuzzySearch: true
                options: ["Alle Bereiche"].concat(root.groupNames)
                currentValue: root.group === "" ? "Alle Bereiche" : root.group
                onValueChanged: value => root.group = value === "Alle Bereiche" ? "" : value
            }

            SettingsRow {
                visible: root.capture !== null
                title: root.capture ? "Taste drücken für «" + root.capture.actionName + "»" : ""
                subtitle: "Esc bricht ab" + (root.capture && !root.capture.isNew ? ", Rücktaste entfernt das Kürzel" : "") + ". KDEs Kürzel ruhen so lange."
                iconName: "keyboard_alt"
                active: true
            }

            SettingsRow {
                visible: root.conflict !== null
                title: {
                    const c = root.conflict;
                    if (!c)
                        return "";
                    if (c.state === "frei")
                        return root.keyText(c.combo) + (c.seen ? " ist inzwischen frei" : " ist frei");
                    if (c.state === "weg")
                        return "«" + c.target.actionName + "» gibt es nicht mehr";
                    if (!c.owner)
                        return "Ob " + root.keyText(c.combo) + " frei ist, ist unbekannt";
                    return root.keyText(c.combo) + " ist schon vergeben";
                }
                subtitle: root.conflictText
                iconName: "warning"
                leadingIconSize: Theme.fontSizeLarge
                iconColor: Theme.surfaceText

                body: Flow {
                    width: parent.width
                    spacing: Theme.spacingS
                    AlpeButton {
                        id: conflictTake
                        // Stand beim Drücken (Leertaste, Maus). Eingabe löst schon beim Drücken aus.
                        property int pressRevision: -1
                        visible: root.conflict !== null && root.conflict.state !== "weg"
                        enabled: root.conflict !== null && root.conflict.state !== "pruefen"
                        busy: root.conflict !== null && root.conflict.state === "pruefen"
                        text: {
                            const state = root.conflict?.state ?? "";
                            return state === "frei" ? "Zuweisen" : state === "unklar" ? "Erneut prüfen" : "Trotzdem übernehmen";
                        }
                        onPressedChanged: if (pressed) pressRevision = root.conflict?.revision ?? -1
                        onEnabledChanged: if (!enabled) pressRevision = -1
                        onClicked: {
                            const revision = pressRevision >= 0 ? pressRevision : (root.conflict?.revision ?? -1);
                            pressRevision = -1;
                            root.resolveConflict(true, revision);
                        }
                    }
                    AlpeButton {
                        id: conflictCancel
                        text: root.conflict?.state === "weg" ? "Schliessen" : "Abbrechen"
                        variant: "text"
                        onClicked: root.resolveConflict(false, -1)
                    }
                }
            }

            SettingsNoteRow {
                visible: root.message !== ""
                neutralNote: true
                text: root.message
            }

            SettingsNoteRow {
                visible: root.loading && root.info === null
                noteIconName: "info"
                neutralNote: true
                text: I18n.tr("Loading shortcuts…")
            }
        }
    }

    AlpeListView {
        id: list

        readonly property real columnWidth: Math.min(SettingsMetrics.contentMaxWidth, width - SettingsMetrics.focusGutter * 2)

        // Wenn zwischen den Ausblendungen kein Platz für die Taste und einen Radschritt
        // bleibt, scrollt die Leiste zusammen mit dem Listenkopf.
        height: {
            const free = parent.height - toolbar.height;
            if (root.capture || root.conflict)
                return Math.max(0, free);
            const room = Theme.buttonHeightS + Math.max(Theme.spacingL * 2, list.mouseWheelSpeed ?? 0)
                + (list.revealInsetTop ?? 0) + (list.revealInsetBottom ?? 0);
            return free >= room ? free : parent.height;
        }
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        clip: true
        keyNavigationEnabled: false
        // Sonst gibt die ListView jeder neuen Zeile den Fokus und nimmt ihn dem Suchfeld.
        currentIndex: -1
        spacing: SettingsMetrics.groupGap
        model: root.shown

        onHeightChanged: {
            headerItem?.revealAfterResize();
            Qt.callLater(root.keepRevealed);
        }
        onContentYChanged: {
            // Am oberen Rand zwischen dem gezogenen Schieber und der automatischen
            // Korrektur des Listenanfangs beim Umbruch unterscheiden.
            if (contentY > originY || list.isUserScrolling || list.isMomentumActive || list.moving || list.Controls.ScrollBar.vertical?.pressed)
                headerItem?.rememberRecordVisibility();
        }

        header: Item {
            id: newShortcutHeader
            property bool followRecordFocus

            width: list.width
            height: headerColumn.height + SettingsMetrics.cardGap

            // Wer die Taste bewusst aus dem Blick scrollt, soll dort weiterlesen können.
            function rememberRecordVisibility() {
                if (!recordButton.visualFocus)
                    return;
                const y = recordButton.mapToItem(list, 0, 0).y;
                followRecordFocus = y >= 0 && y + recordButton.height <= list.height;
            }

            // Bei einem Umbruch bleibt der Fokus gleich. Die Navigation blendet die Taste daher nicht erneut ein.
            function revealRecordButton() {
                if (!followRecordFocus || !recordButton.visualFocus || list.isUserScrolling || list.isMomentumActive || list.moving)
                    return;
                const y = recordButton.mapToItem(list.contentItem, 0, 0).y;
                list.revealRange(y - Theme.spacingL, y + recordButton.height + Theme.spacingL);
            }

            function focusRecordButton() {
                if (!recordButton.enabled)
                    return;
                recordButton.forceActiveFocus(Qt.TabFocusReason);
                toolbar.forceLayout();
                root.revealTarget = recordButton;
                root.listActionReady(recordButton, Qt.point(NaN, NaN));
            }

            function revealAfterResize() {
                revealRecordButton();
                // Ohne Treffer setzt die Liste den Bildlauf am Ende der Anordnung nochmals zurück.
                if (list.count === 0 && followRecordFocus && recordButton.visualFocus)
                    Qt.callLater(revealRecordButton);
            }

            onWidthChanged: {
                rememberRecordVisibility();
                if (list.count === 0)
                    revealAfterResize();
            }
            onHeightChanged: {
                revealAfterResize();
                toolbar.revealField();
            }

            Column {
                id: headerColumn
                width: list.columnWidth
                anchors.horizontalCenter: parent.horizontalCenter
                topPadding: SettingsMetrics.focusGutter + Math.max(0, toolbar.height - list.y)
                spacing: SettingsMetrics.cardGap

                SettingsCard {
                    width: parent.width
                    iconName: "add"
                    title: "Neues Kürzel"
                    settingKey: "alpeShortcutNew"
                    tags: ["neu", "befehl", "programm", "starten", "eigenes kürzel"]

                    SettingsDropdownRow {
                        text: "Art"
                        options: ["Programm starten", "Befehl ausführen"]
                        currentValue: root.newKind === "app" ? "Programm starten" : "Befehl ausführen"
                        onValueChanged: value => root.newKind = value === "Programm starten" ? "app" : "command"
                    }

                    SettingsNoteRow {
                        id: programNote
                        visible: root.newKind === "app" && text !== ""
                        noteIconName: root.appsState === "failed" ? "warning" : "info"
                        neutralNote: true
                        text: {
                            if (root.appsState === "failed")
                                return root.apps.length ? I18n.tr("Last known data · Refresh failed") : I18n.tr("Application list unavailable");
                            if (root.apps.length)
                                return "";
                            return root.appsState === "loading" ? I18n.tr("Loading applications…") : I18n.tr("No launchable applications found");
                        }
                    }

                    SettingsDropdownRow {
                        visible: root.newKind === "app"
                        enabled: root.apps.length > 0
                        text: "Programm"
                        singleLineTitle: true
                        // Die Beschreibung erreicht auch das Auswahlfeld. Sichtbar ist der Hinweis bereits darüber.
                        description: programNote.text || (currentValue ? "" : emptyText)
                        subtitle: ""
                        enableFuzzySearch: true
                        emptyText: "Programm wählen"
                        options: root.apps.map(a => a.name)
                        currentValue: root.newApplication ? root.newApplication.name : ""
                        onValueChanged: value => {
                            const hit = root.apps.find(a => a.name === value);
                            root.newApp = hit ? hit.id : "";
                        }

                        body: StyledText {
                            visible: !root.apps.length && root.appsState !== "loading"
                            width: parent.width
                            text: "Unter «Art» kannst du «Befehl ausführen» wählen."
                            font.pixelSize: Theme.fontSizeSmall
                            color: Theme.surfaceVariantText
                            wrapMode: Text.Wrap
                        }
                    }

                    SettingsTextFieldRow {
                        visible: root.newKind === "command"
                        text: "Name"
                        placeholderText: "etwa «Terminal»"
                        value: root.newName
                        onValueEdited: value => root.newName = value
                    }

                    SettingsTextFieldRow {
                        visible: root.newKind === "command"
                        text: "Befehl"
                        placeholderText: "etwa «kitty --single-instance»"
                        value: root.newCommand
                        onValueEdited: value => root.newCommand = value
                    }

                    SettingsRow {
                        id: recordRow
                        readonly property bool stacked: root.width < Theme.smallBreakpoint

                        title: "Taste festlegen"
                        subtitle: {
                            if (root.newReady)
                                return "Danach die gewünschte Kombination drücken.";
                            if (root.newKind === "command")
                                return "Zuerst Name und Befehl eingeben.";
                            return root.apps.length ? "Zuerst ein Programm wählen." : "";
                        }
                        iconName: "keyboard_alt"

                        // Nur der Platz wechselt. Die Taste behält beim Umbruch ihren Fokus und Tastendruck.
                        Item {
                            visible: !recordRow.stacked
                            width: recordButton.width
                            height: recordButton.height
                        }
                        body: Item {
                            width: parent.width
                            height: recordRow.stacked ? recordButton.height : 0
                        }
                        AlpeButton {
                            id: recordButton
                            parent: recordRow
                            anchors.right: parent.right
                            anchors.rightMargin: recordRow.paddingH ?? 0
                            y: recordRow.stacked ? recordRow.height - recordRow.paddingV - height : Math.round((recordRow.height - height) / 2)
                            text: "Aufnehmen"
                            iconName: "radio_button_checked"
                            variant: "tonal"
                            enabled: root.newReady && root.capture === null
                            onActiveFocusChanged: newShortcutHeader.followRecordFocus = activeFocus
                            onClicked: root.captureNew()
                        }
                    }
                }

                SettingsSectionLabel {
                    width: parent.width
                    text: root.shown.length === root.total ? root.total + " Aktionen" : root.shown.length + " von " + root.total + " Aktionen"
                }
            }
        }

        delegate: Item {
            id: entry

            required property var modelData
            required property int index

            width: list.width
            height: entryColumn.height

            function focusRow() {
                row.forceActiveFocus(Qt.TabFocusReason);
            }

            Column {
                id: entryColumn
                width: list.columnWidth
                anchors.horizontalCenter: parent.horizontalCenter

                // Bereichsname über der ersten Zeile eines Bereichs
                SettingsSectionLabel {
                    width: parent.width
                    visible: entry.modelData.first && root.group === ""
                    text: entry.modelData.group
                }

                SettingsRow {
                    id: row
                    width: parent.width
                    inGroup: true
                    topRadius: entry.modelData.first ? Theme.groupedListOuterRadius : SettingsMetrics.groupInnerRadius
                    bottomRadius: entry.modelData.last ? Theme.groupedListOuterRadius : SettingsMetrics.groupInnerRadius
                    dividerBefore: !entry.modelData.first
                    title: entry.modelData.actionName
                    singleLineTitle: true
                    subtitle: root.subtitleOf(entry.modelData)
                    trailingBadge: entry.modelData.keyLabel
                    clickable: true
                    active: root.capture !== null && root.capture.action === entry.modelData.action && root.capture.component === entry.modelData.component
                    onClicked: root.beginCapture(entry.modelData)

                    AlpeButton {
                        id: restoreButton
                        property point pointer: Qt.point(NaN, NaN)
                        visible: entry.modelData.changed
                        anchors.verticalCenter: parent ? parent.verticalCenter : undefined
                        text: "Vorgabe"
                        iconName: "restart_alt"
                        variant: "text"
                        Accessible.name: "Vorgabe für «" + entry.modelData.actionName + "» wiederherstellen"
                        onPressedChanged: if (pressed) pointer = mapToItem(null, pressX, pressY)
                        onPressXChanged: if (pressed) pointer = mapToItem(null, pressX, pressY)
                        onPressYChanged: if (pressed) pointer = mapToItem(null, pressX, pressY)
                        onClicked: {
                            const at = Qt.point(pointer.x, pointer.y);
                            pointer = Qt.point(NaN, NaN);
                            if (root.listActionReady(restoreButton, at))
                                root.restoreDefaults(entry.modelData);
                        }
                    }

                    AlpeActionButton {
                        id: removeButton
                        property point pointer: Qt.point(NaN, NaN)
                        visible: entry.modelData.removable
                        anchors.verticalCenter: parent ? parent.verticalCenter : undefined
                        iconName: "delete"
                        iconColor: Theme.surfaceVariantText
                        tooltipText: entry.modelData.custom ? "Befehl und Kürzel entfernen" : "Kürzel entfernen"
                        onPressedChanged: if (pressed) pointer = mapToItem(null, pressX, pressY)
                        onPressXChanged: if (pressed) pointer = mapToItem(null, pressX, pressY)
                        onPressYChanged: if (pressed) pointer = mapToItem(null, pressX, pressY)
                        onClicked: {
                            const at = Qt.point(pointer.x, pointer.y);
                            pointer = Qt.point(NaN, NaN);
                            if (root.listActionReady(removeButton, at))
                                root.remove(entry.modelData);
                        }
                    }
                }
            }
        }

        footer: Item {
            width: list.width
            height: SettingsMetrics.pagePaddingV
        }
    }
}
