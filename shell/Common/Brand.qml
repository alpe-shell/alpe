pragma Singleton

import QtQuick
import Quickshell
import "../Alpe/Common/Contrast.js" as Contrast

// Source of the version used by the interface and the Go service.
Singleton {
    readonly property string name: "Alpe"
    // App-ID, Desktop-Datei und Wayland-app_id.
    readonly property string appId: "io.github.alpe_shell.Alpe"
    readonly property string version: "1.1.0-rc.3"
    readonly property string codename: "Zugerberg"

    // Freigestelltes Zeichen auf der tatsächlichen Fläche, unabhängig vom globalen Modus.
    readonly property color lightInk: "#EBEEF5"
    readonly property color darkInk: "#0E1116"
    function mark(background: color, withName: bool): string {
        // Bei durchscheinenden Karten ist der Untergrund nicht bekannt.
        if (!withName && background.a < 1)
            return Qt.resolvedUrl("../assets/alpe-dohle-kachel.svg").toString();
        const dark = Contrast.ratio(darkInk, background) > Contrast.ratio(lightInk, background);
        const name = withName ? "alpe-dohle-wortmarke" : "alpe-dohle";
        return Qt.resolvedUrl("../assets/" + name + (dark ? "-dunkel.svg" : ".svg")).toString();
    }

    // Öffentliches Repository (Installation, Fehler melden)
    readonly property string url: "https://github.com/alpe-shell/alpe"
    readonly property string upstreamName: "Dux Modular Shell"
    // Stand des Ursprungsprojekts, auf dem Alpe aufbaut (Herkunft; Plugins beziehen sich mit «requires_alpe» auf «version»).
    readonly property string upstreamVersion: "2.1.2"
    readonly property string upstreamUrl: "https://github.com/duxlabs-dev/dux-shell"

    // Wartungsbefehl für die Systemaktualisierung; gibt es ihn, ersetzt er den Weg über den Dienst.
    readonly property string updateCommand: "update-all"
    // Die Systemprüfung des Ursprungsprojekts kennt KWin nicht und meldet dort Fehler, die keine sind.
    readonly property bool systemCheck: false
}
