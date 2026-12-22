import QtQuick
import qs.Services
import "sport.js" as S

// Alpe: Taktgeber für eine Abfrage. Meldet «due», wenn sich eine Abfrage lohnt, und erfährt mit
// answered(), was sie ergeben hat; daraus folgt der nächste Zeitpunkt (sport.js, nextPoll).
// Ruht, solange niemand zusieht («active») oder der Bildschirm gesperrt ist. Danach fragt er
// sofort, wenn die Daten inzwischen alt sind, sonst zur vorgesehenen Zeit.
Item {
    id: root

    property bool active: false
    property int liveSeconds: 30
    property double maxWait: 3 * 3600000
    property int failures: 0
    property double dueAt: 0
    property bool whileLocked: false         // Mitteilungen kommen auch bei gesperrtem Bildschirm
    readonly property bool resting: !active || (!whileLocked && IdleService.sessionLocked === true)

    signal due

    visible: false

    function answered(matches, failure, partial) {
        failures = failure ? failures + 1 : 0;
        const list = matches ?? [];
        const now = Date.now();
        let wait = failures > 0 ? S.retryDelay(failures, failure === "offline", list.some(m => m.status === "live")) : S.nextPoll(list, now, liveSeconds * 1000);
        if (partial)
            wait = Math.min(wait, 1800000);
        schedule(Math.min(wait, maxWait));
    }

    function schedule(wait) {
        dueAt = Date.now() + wait;
        arm();
    }

    function arm() {
        timer.stop();
        if (resting)
            return;
        timer.interval = Math.max(0, Math.min(maxWait, dueAt - Date.now()));
        timer.start();
    }

    onRestingChanged: arm()
    Component.onCompleted: arm()

    Timer {
        id: timer

        onTriggered: {
            root.schedule(900000);           // falls keine Antwort kommt (Anfrage überholt)
            root.due();
        }
    }

    // Im Ruhezustand steht der Timer still; die Wanduhr sagt, was fällig ist.
    Connections {
        target: SessionService

        function onSessionResumed() {
            root.arm();
        }
    }

    Connections {
        target: NetworkService

        function onNetworkStatusChanged() {
            if (root.failures === 0 || NetworkService.networkStatus === "disconnected")
                return;
            root.failures = 0;
            root.schedule(2000);
        }
    }
}
