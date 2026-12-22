pragma ComponentBehavior: Bound

import QtQuick
import qs.Common
import qs.Services
import qs.Alpe.Widgets
import qs.Alpe.Dash

// The lyrics side of the alpe player: a note on top, the current line large, bold and in the
// player accent, the lines around it plain and readable. Synced lyrics follow the controller's
// active line; plain lyrics scroll by hand. With reduced motion the view jumps instead of gliding.
FocusScope {
    id: root

    property var player: null
    property var lyrics: null
    property real radius: DashMetrics.mediaInnerRadius
    readonly property Item textViewport: transcript
    // The player keeps the subscription while lyrics are wanted, also while it shows the cover instead.
    property bool subscribed: visible

    readonly property var controller: root.lyrics ?? LyricsService.controller
    readonly property string lyricsState: controller?.state ?? "idle"
    readonly property bool ready: lyricsState === "ready"
    readonly property bool synced: ready && !!controller.synced
    readonly property bool loading: !!controller?.pending
    readonly property var rows: {
        if (!ready)
            return [];
        if (synced)
            return (controller.lines ?? []).map(line => (line.x ?? "").trim());
        return (controller.plainLines ?? []).filter(line => line.trim() !== "");
    }
    readonly property int currentRow: synced ? Math.max(-1, Math.min(rows.length - 1, controller.activeIndex ?? -1)) : -1
    // The pane has text to show; without it the player keeps the cover up (see AlpeChrome).
    readonly property bool hasText: rows.some(line => line !== "")
    readonly property bool animationsEnabled: !SettingsData.reduceMotion && Theme.currentAnimationSpeed !== SettingsData.AnimationSpeed.None
    // The single-column player gives the pane less height, so the current line stays smaller there.
    property bool compact: false
    readonly property real currentFontSize: compact ? Theme.fontSizeXLarge : Math.round(Math.max(Theme.fontSizeXLarge, Math.min(Theme.fontSizeXXLarge * 1.25, width / 13)))

    // In niedrigen Karten hat der Liedtext Vorrang vor dem Innenrand.
    readonly property real verticalInset: compact && (Theme.fontScale > 1.5 || height < DashMetrics.mediaReferenceCompactStageHeight + Theme.spacingXL)
                                          ? Theme.spacingM : Theme.spacingXL

    activeFocusOnTab: true
    Accessible.role: Accessible.Pane
    Accessible.name: I18n.tr("Lyrics", "Media player mode showing the lyrics", true)

    LyricsSubscription {
        active: root.subscribed && !root.lyrics
    }

    Binding {
        target: root.player
        when: root.player !== null
        property: "lyricsFocusTarget"
        value: root
        restoreMode: Binding.RestoreBindingOrValue
    }

    // Bei einem Umbruch die gerade gelesene Zeile am selben Ort im
    // Ausschnitt halten. Eine neue Zeitmarke übernimmt wieder die Führung.
    property int readingRow: -1
    property real readingOffset: 0
    property bool plainStartPending: false

    function rememberReading() {
        plainStartPending = false;
        transcript.plainAtEnd = !synced && transcript.atYEnd && !transcript.atYBeginning;
        if (!synced && (transcript.plainAtEnd || transcript.atYBeginning)) {
            readingRow = -1;
            return;
        }
        // Klartext an der Oberkante merken. Eine grössere Liste kann am
        // Ende nach oben rutschen, auch ohne dass jemand weitergelesen hat.
        const anchor = transcript.contentY + (synced ? transcript.height / 2 : 0);
        const x = transcript.width / 2;
        let index = transcript.indexAt(x, anchor);
        if (index < 0)
            index = transcript.indexAt(x, anchor - transcript.spacing);
        const row = index >= 0 ? transcript.itemAtIndex(index) : null;
        if (!row)
            return;
        readingRow = index;
        readingOffset = row.y + (synced ? row.height / 2 : 0) - anchor;
    }

    // Beim Zeilenwechsel ändern sich Schrift, Umbruch und Höhe beider Zeilen.
    onVisibleChanged: {
        if (visible)
            Qt.callLater(follow, false);
    }
    onCurrentRowChanged: {
        readingRow = -1;
        Qt.callLater(follow, root.animationsEnabled);
    }
    onRowsChanged: {
        readingRow = -1;
        transcript.plainAtEnd = false;
        plainStartPending = rows.length > 0 && !synced;
        Qt.callLater(follow, false);
    }
    onCurrentFontSizeChanged: Qt.callLater(follow, false)
    onWidthChanged: Qt.callLater(follow, false)
    onHeightChanged: Qt.callLater(follow, false)

    function follow(animate) {
        glide.stop();
        if (!synced) {
            if (plainStartPending && hasText) {
                transcript.forceLayout();
                transcript.positionViewAtBeginning();
                plainStartPending = false;
                return;
            }
            if (transcript.plainAtEnd && !transcript.moving) {
                // Auch im kürzeren Ausschnitt neben der Taste bleibt das Ende sichtbar.
                transcript.forceLayout();
                transcript.positionViewAtEnd();
                return;
            }
            if (readingRow < 0)
                return;
        }
        if (transcript.moving)
            return;
        transcript.forceLayout();
        if (readingRow >= 0) {
            if (!transcript.itemAtIndex(readingRow)) {
                transcript.positionViewAtIndex(readingRow, ListView.Center);
                transcript.forceLayout();
            }
            const row = transcript.itemAtIndex(readingRow);
            if (row) {
                const start = transcript.originY;
                const end = start + Math.max(0, transcript.contentHeight - transcript.height);
                const at = row.y + (synced ? (row.height - transcript.height) / 2 : 0) - readingOffset;
                transcript.contentY = Math.max(start, Math.min(at, end));
            }
            return;
        }
        if (!hasText)
            return;
        // Leere Zeitmarken behalten ihren Index. Nur den Ausschnitt zur
        // nächsten lesbaren Zeile führen, am Schluss zur letzten.
        let index = Math.max(0, currentRow);
        while (index < rows.length && !rows[index])
            ++index;
        while (index > 0 && !rows[index])
            --index;
        // Bei einem Sprung kennt die Liste die Höhe entfernter Zeilen erst nach dem Laden.
        if (!transcript.itemAtIndex(index)) {
            transcript.positionViewAtIndex(index, ListView.Center);
            transcript.forceLayout();
        }
        const from = transcript.contentY;
        // Bei einer überhohen Strophe zuerst ihren Anfang zeigen.
        const current = transcript.itemAtIndex(index);
        transcript.positionViewAtIndex(index, current && current.height > transcript.height ? ListView.Beginning : ListView.Center);
        const to = transcript.contentY;
        if (!animate || Math.abs(to - from) < 1)
            return;
        transcript.contentY = from;
        glide.to = to;
        glide.start();
    }

    Keys.onPressed: event => {
        const down = event.key === Qt.Key_Down || event.key === Qt.Key_J;
        if (!down && event.key !== Qt.Key_Up && event.key !== Qt.Key_K)
            return;
        glide.stop();
        // Bei unterschiedlich hohen Zeilen verschiebt die Liste ihren Ursprung.
        const top = transcript.originY;
        const bottom = top + Math.max(0, transcript.contentHeight - transcript.height);
        const step = Theme.fontSizeLarge * 2;
        transcript.contentY = Math.max(top, Math.min(bottom, transcript.contentY + (down ? step : -step)));
        rememberReading();
        // Erst eine ausdrückliche Lesetaste darf den äusseren Ausschnitt
        // nach einer manuellen Bewegung wieder zum Klartext führen.
        if (!synced && hasText && player)
            player.revealFocus();
        event.accepted = true;
    }

    Rectangle {
        anchors.fill: parent
        radius: root.radius
        color: root.activeFocus ? Theme.surfaceContainerHighest : DashMetrics.mediaReferencePane
    }

    // Bei grosser Schrift zuerst das Schmuckzeichen weglassen, damit
    // auch eine vierzeilige Strophe Platz hat.
    FontMetrics {
        id: currentMetrics
        font.family: Theme.fontFamily
        font.pixelSize: root.currentFontSize
        font.weight: Theme.fontWeightBold
    }

    // Die effektive Sichtbarkeit ändert sich auch hinter dem Cover.
    // Platz für die Note hängt nur vom Text und von den Massen ab.
    readonly property real statusWithNote: status.implicitHeight + 2 * (verticalInset + note.height + Theme.spacingXS)
    readonly property bool roomForNote: height >= (hasText ? currentMetrics.height * 4 + verticalInset * 2 + note.height + Theme.spacingL : statusWithNote)
    // Ohne Note die erste Zeile unter dem oberen Verlauf halten, bei
    // wenig Platz stattdessen so viele ganze Zeilen wie möglich zeigen.
    readonly property bool shortText: compact && height <= DashMetrics.mediaReferenceCompactStageHeight
    readonly property real textInset: {
        if (!compact)
            return Math.min(Theme.spacingXL, verticalInset * 2);
        if (!shortText)
            return Theme.spacingXL + Theme.spacingXS;
        if (!synced)
            return Theme.spacingXS;
        const line = Math.max(1, Math.ceil(currentMetrics.height));
        const count = Math.max(1, Math.floor((height - Theme.spacingXS) / line));
        return Math.max(0, Math.floor((height - count * line) / 2));
    }

    AlpeIcon {
        id: note
        visible: root.roomForNote

        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: parent.top
        anchors.topMargin: root.verticalInset
        name: "music_note"
        size: Theme.iconSize
        color: DashMetrics.mediaReferenceInk
    }

    // Ein grosser Radschritt kann die Liste bis zum Rand bewegen und
    // danach noch die Seite verschieben. Nur den Rest dahinter abfangen.
    MouseArea {
        anchors.fill: transcript
        enabled: root.compact && transcript.visible && transcript.contentHeight > transcript.height
        acceptedButtons: Qt.NoButton
        onWheel: event => {
            const delta = event.pixelDelta.y !== 0 ? event.pixelDelta : event.angleDelta;
            event.accepted = transcript.moving && event.modifiers === Qt.NoModifier && Math.abs(delta.y) > Math.abs(delta.x);
        }
    }

    ListView {
        id: transcript
        property bool plainAtEnd: false

        anchors.top: root.roomForNote ? note.bottom : parent.top
        anchors.topMargin: root.roomForNote ? Theme.spacingL : root.textInset
        anchors.bottom: parent.bottom
        anchors.bottomMargin: root.roomForNote ? root.verticalInset : root.shortText ? root.textInset : root.compact ? Theme.spacingXS : Theme.spacingS
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.leftMargin: root.compact ? Theme.spacingL : Theme.spacingXL
        anchors.rightMargin: anchors.leftMargin
        clip: true
        visible: root.hasText
        // Also with time marks: larger text may not fit, and the next line change centres it again.
        interactive: true
        onMovementStarted: glide.stop()
        onMovementEnded: root.rememberReading()
        boundsBehavior: Flickable.StopAtBounds
        spacing: Theme.spacingM
        model: root.rows
        // Auch bei nur einer Textzeile muss ihr Mittelpunkt die Mitte der Liste erreichen.
        readonly property real edgeSpace: root.synced ? Math.max(0, (height - root.currentFontSize) / 2) : 0
        header: Item {
            width: 1
            height: transcript.edgeSpace
        }
        footer: Item {
            width: 1
            height: transcript.edgeSpace
        }

        delegate: StyledText {
            required property int index
            required property string modelData
            readonly property bool current: index === root.currentRow

            width: ListView.view.width
            text: modelData
            wrapMode: Text.WrapAtWordBoundaryOrAnywhere
            elide: Text.ElideNone
            horizontalAlignment: Text.AlignHCenter
            color: current ? DashMetrics.mediaReferenceInk : Theme.onSurfaceVariant
            font.pixelSize: current ? root.currentFontSize : Theme.fontSizeLarge
            font.weight: current ? Theme.fontWeightBold : Font.Normal
        }

        NumberAnimation {
            id: glide
            target: transcript
            property: "contentY"
            duration: Theme.expressiveDurations.expressiveDefaultSpatial
            easing.type: Easing.OutCubic
        }
    }

    StyledText {
        id: status
        anchors.centerIn: parent
        width: parent.width - Theme.spacingXL * 2
        visible: !root.hasText
        horizontalAlignment: Text.AlignHCenter
        wrapMode: Text.WordWrap
        color: Theme.onSurfaceVariant
        font.pixelSize: Theme.fontSizeLarge
        text: {
            if (root.lyricsState === "instrumental")
                return I18n.tr("Instrumental", "Track has no lyrics because it is instrumental");
            if (root.loading || root.lyricsState === "idle" || root.lyricsState === "loading")
                return I18n.tr("Loading...");
            return I18n.tr("No lyrics available", "Media player message when a track has no lyrics");
        }
    }
}
