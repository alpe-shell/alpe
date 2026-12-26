import QtQuick
import qs.Common
import qs.Services
import qs.Modules.Plugins
import qs.Alpe.Dash
import "sport.js" as S

// Alpe: Hintergrunddienst des Sport-Plugins. Läuft, solange das Plugin an ist, auch bei
// geschlossenem Dashboard. Ruft «sport watch» auf: Das Hilfsprogramm kennt den Spielplan der
// Favoriten von heute, lädt nur Wettbewerbe nach, in denen ein Favorit gerade spielt oder bald
// beginnt, und schickt Mitteilungen bei Tor, Beginn und Schluss. Die Spiele landen in der
// globalen Variable «favoriteMatches» (für das Leisten-Element).
//
// Takt (SportPoll.qml): laufendes Spiel → Einstellung «Laufende Spiele nachladen» (Vorgabe 30 s);
// sonst nach dem Spielplan. Bei gesperrtem Bildschirm ruht der Dienst, wenn keine Mitteilungen gewünscht
// sind. Ohne Favoriten oder mit allem aus ruht er ganz.
PluginComponent {
    id: root

    readonly property var favorites: pluginData.favorites ?? []
    readonly property bool notifyGoals: pluginData.notifyGoals ?? true
    readonly property bool notifyStart: pluginData.notifyStart ?? true
    readonly property bool notifyEnd: pluginData.notifyEnd ?? true
    readonly property bool barLive: pluginData.barLive ?? true
    readonly property int liveSeconds: Math.max(15, Math.min(300, Number(pluginData.refreshLive) || 30))
    readonly property var kinds: [notifyGoals ? "goal" : "", notifyStart ? "start" : "", notifyEnd ? "end" : ""].filter(k => k !== "")
    readonly property bool wanted: favorites.length > 0 && (kinds.length > 0 || barLive)

    property var leagues: S.shared.leagues
    property var known: []
    property string knownAt: ""              // Zeitpunkt dieser Daten
    property string published: ""
    readonly property var enabledIds: S.ordered(S.usable(leagues, pluginData.espn), pluginData.order).filter(l => {
        const stored = DashRegistry.storedOptions ? DashRegistry.storedOptions("plugin_alpeSport") : {};
        const key = S.optionKey(l.id);
        return key in stored ? stored[key] === true || stored[key] === "true" : l["default"] !== false;
    }).map(l => l.id)

    // Nur Änderungen: jede Veröffentlichung lässt alle Leisten neu rechnen.
    function publish(matches) {
        const text = JSON.stringify(matches);
        if (text === published)
            return;
        published = text;
        PluginService.setGlobalVar("alpeSport", "favoriteMatches", matches);
    }

    function poll() {
        if (!wanted) {
            publish([]);
            return;
        }
        if (leagues.length === 0) {
            leaguesQuery.run(["leagues"]);
            return;
        }
        watchQuery.run(["watch", "--favorites", favorites.join(","), "--leagues", enabledIds.join(","), "--notify", kinds.join(",")]);
    }

    // Änderungen an Favoriten oder Schaltern gesammelt übernehmen. Als Text verglichen: Jedes Speichern
    // der Plugin-Daten liefert neue Listen, auch wenn sich an der Auswahl nichts ändert.
    readonly property string selection: [favorites.join(","), kinds.join(","), enabledIds.join(","), wanted].join("|")
    onSelectionChanged: settle.restart()
    Component.onCompleted: settle.restart()

    Timer {
        id: settle

        interval: 1500
        onTriggered: {
            if (root.wanted)
                pace.schedule(0);
            else
                root.publish([]);
        }
    }

    SportPoll {
        id: pace

        active: root.wanted
        whileLocked: root.kinds.length > 0
        liveSeconds: root.liveSeconds
        dueAt: Date.now() + 60000            // den ersten Abruf gibt «settle» frei
        onDue: root.poll()
    }

    SportQuery {
        id: leaguesQuery

        onResult: (answer, args) => {
            if ((answer?.leagues?.length ?? 0) > 0) {
                S.shared.leagues = answer.leagues;
                root.leagues = answer.leagues;
                settle.stop();
                root.poll();
            } else {
                pace.answered([], "source");
            }
        }
    }

    SportQuery {
        id: watchQuery

        timeoutMs: 60000

        onResult: (answer, args) => {
            const broken = !answer || !!answer.error;
            if (!broken) {
                root.known = Array.from(answer.matches ?? []);
                root.knownAt = answer.updated ?? "";
            } else {
                // Ohne Antwort läuft in der Leiste kein alter Livestand weiter.
                root.known = root.known.map(m => S.agedMatch(m, root.knownAt, Date.now()));
            }
            root.publish(root.wanted ? root.known : []);
            pace.answered(root.known, broken ? "source" : answer.failure, (answer?.errors?.length ?? 0) > 0, answer?.retry ?? 0);
        }
    }
}
