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
    property bool blocked: false             // ein Anbieter lehnt ab oder bittet um eine Pause
    property double dueAt: 0
    property bool whileLocked: false         // Mitteilungen kommen auch bei gesperrtem Bildschirm
    readonly property bool resting: !active || (!whileLocked && IdleService.sessionLocked === true)

    signal due

    visible: false

    // retry: Sekunden, bis ein Anbieter wieder gefragt werden darf, der ablehnt oder um eine Pause bittet (sonst 0)
    function answered(matches, failure, partial, retry) {
        failures = failure ? failures + 1 : 0;
        blocked = retry > 0;
        const list = matches ?? [];
        const now = Date.now();
        let wait = failures > 0 ? S.retryDelay(failures, failure === "offline", list.some(m => m.status === "live" || m.status === "old")) : S.nextPoll(list, now, liveSeconds * 1000);
        if (partial)
            wait = Math.min(wait, 1800000);
        if (blocked)
            wait = Math.min(wait, Math.max(60000, retry * 1000));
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

    // Nach einem Netzwechsel einmal neu fragen. Ob ein ablehnender Anbieter dabei wirklich noch einmal
    // gefragt wird, entscheidet das Hilfsprogramm: höchstens einmal je Netz.
    function networkChanged(wait) {
        if ((failures === 0 && !blocked) || NetworkService.networkStatus === "disconnected")
            return;
        failures = 0;
        blocked = false;
        schedule(wait);
    }

    Connections {
        target: NetworkService

        function onNetworkStatusChanged() {
            root.networkChanged(2000);
        }

        // Ein VPN ändert den Weg erst kurz nach der Meldung.
        function onVpnActiveUuidChanged() {
            root.networkChanged(5000);
        }
    }
}
