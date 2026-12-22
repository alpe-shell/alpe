pragma ComponentBehavior: Bound

import QtQuick
import qs.Common
import qs.Services
import qs.Alpe.Widgets
import qs.Widgets
import qs.Alpe.Dash
import "../../../Common/Format.js" as Format
import "../../Common/Contrast.js" as Contrast
import "../../Common/WheelInput.js" as WheelInput
import "../../../Alpe/Common/FocusNavigation.js" as FocusNavigation

// The alpe player. Left: the cover, or the lyrics in its place. Right: source, title, artist and
// album, the seekbar, the transport and the cover, lyrics and output controls.
// In one column, keep the lyrics next to their switch even when the page scrolls.
// Der Wechsel vom Ladehinweis zum Text verschiebt weder Titel noch Schalter.
MediaChromeBase {
    id: root

    readonly property real contentWidth: Math.max(0, width - (padding + Theme.layerOutlineWidth) * 2)
    readonly property bool compact: width < DashMetrics.mediaReferenceCompactWidth * Math.max(1, Theme.fontScale)
    readonly property real columnGap: Theme.spacingXL
    // Whole pixels: the stage draws text over the artwork.
    readonly property real stageWidth: compact ? contentWidth : Math.round(Math.min(artSize, (contentWidth - columnGap * 2 - Theme.dividerWidth) * DashMetrics.mediaReferenceStageRatio))
    readonly property real stageHeight: {
        if (!compact)
            return Math.max(stageWidth, deck.height);
        const normal = DashMetrics.mediaReferenceCompactStageHeight;
        const view = player.contentViewport as AlpeFlickable;
        // Den Fokusring auf niedrigen Bildschirmen innerhalb der Verläufe zeigen.
        let space = contentWidth;
        if (view?.height > 0) {
            const available = Math.max(1, view.height - view.revealInsetTop - view.revealInsetBottom);
            space = Math.min(available, Math.max(normal, view.height - Theme.spacingXL * 2));
        }
        return Math.round(Math.min(contentWidth, normal * Math.min(1.5, Math.max(1, Theme.fontScale)), space));
    }
    readonly property real deckWidth: compact ? contentWidth : contentWidth - stageWidth - columnGap * 2 - Theme.dividerWidth
    readonly property var lyricsController: LyricsService.controller
    readonly property bool lyricsWanted: root.player.lyricsOpen && root.player.live && root.player.lyricsEnabled
    // Without any text the cover stays up and says so; see the reference «Ohne Zeitmarken».
    // Only a settled answer counts as missing, so the cover does not flash a message before the first lookup.
    readonly property bool lyricsMissing: lyricsWanted && (lyricsController.state === "none" || lyricsController.state === "error" || (lyricsController.state === "ready" && !lyricsPane.hasText))
    readonly property bool lyricsShown: lyricsWanted && !lyricsMissing
    readonly property bool outputOpen: root.player.panel === "devices"
    // Beim direkten Öffnen bleibt der Fokus auf der Taste. Erst beim
    // Lesen auf der Karte steht ihr der ganze Ausschnitt zur Verfügung.
    property bool besideButton: false
    readonly property bool lowView: compact && !!stage.viewport && stage.viewport.height < DashMetrics.mediaReferenceCompactStageHeight + Theme.spacingXL * 4
    // Auch das gewählte Cover liegt sonst oberhalb des Ausschnitts.
    readonly property bool shortCover: lowView && !lyricsWanted && player.live && player.lyricsEnabled && player.lyricsOpener === coverButton
    readonly property bool atButtons: lyricsWanted || shortCover
    readonly property real besideHeight: heightBesideButton(stage.viewport)
    // Der Hinweis darf selbst bei gestapelten Tasten nicht aus seiner Karte ragen.
    readonly property real sharedHeight: Math.min(stageHeight, Math.max(besideHeight, missingNotice.height))

    function heightBesideButton(view) {
        // Sobald die normale Karte samt beiden Rändern Platz hat, bleibt
        // ihre Texthöhe auch beim Wechsel des Fokus unverändert.
        if (!compact || !view || view.height > DashMetrics.mediaReferenceCompactStageHeight + Theme.spacingXL * 2)
            return stageHeight;
        const bottom = Math.max(Theme.spacingS, view.revealInsetBottom);
        const row = controls.spacing + lyricsButton.y + lyricsButton.height;
        const available = view.height - view.revealInsetTop - row - bottom;
        return Math.min(stageHeight, Math.max(Theme.minimumTouchTargetSize, available));
    }

    // Bei wenig Höhe teilen sich Schalter und Strophe den Ausschnitt. Nur
    // hier die beiden Verläufe kürzen, solange der Player sichtbar ist.
    Binding {
        target: stage.viewport
        property: "fadeLength"
        value: Theme.spacingXS
        when: root.visible && root.lowView
    }

    function revealNotice() {
        if (!lyricsButton.showNotice)
            return;
        // Eine späte Antwort darf eine bereits lesbare Stelle nicht verschieben.
        const view = stage.viewport;
        if (view && missingNotice.opacity > 0) {
            const top = missingText.mapToItem(view, 0, 0).y;
            const ring = Theme.focusRingWidth > 0 ? Theme.focusRingOffset : 0;
            const bottom = lyricsButton.mapToItem(view, 0, lyricsButton.height).y + ring;
            if (top >= view.revealInsetTop && bottom <= view.height - Math.max(Theme.spacingXS, view.revealInsetBottom))
                return;
        }
        revealLyrics();
    }

    function revealLyrics() {
        const view = player.contentViewport as AlpeFlickable;
        const button = lyricsWanted ? lyricsButton : coverButton;
        if (!view || !compact || (!lyricsWanted && !shortCover) || !button.activeFocus || !button.visible || button.pressed)
            return;
        controls.forceLayout();
        const top = stage.mapToItem(view.contentItem, 0, 0).y;
        // Bei mehreren Tastenreihen zählt nur die gewählte Taste.
        const bottom = button.mapToItem(view.contentItem, 0, button.height).y;
        const margin = Math.max(Theme.spacingS, view.revealInsetBottom);
        const limit = view.originY + view.contentHeight - view.height;
        const target = Math.max(Math.min(view.contentY, top - margin), bottom + margin - view.height);
        view.contentY = Math.max(view.originY, Math.min(target, limit));
    }

    baseHeight: Math.max(DashMetrics.tabMinHeight, padding * 2 + (compact ? deck.height : Math.max(stageHeight, deck.height)))
    focusTargets: [sourceButton].concat(searchOffer.visible ? [searchOffer] : [], seekbar.canSeek && root.hasSeekbar ? [seekbar] : [],[previousButton, playButton, nextButton, coverButton, lyricsButton, outputButton])
    panelButtons: [sourceButton, outputButton]
    inlinePanel: playbackSheet

    FocusScope {
        id: stage
        // Fällt ein angeforderter Text erst nach dem Öffnen aus, bleibt
        // der Lesefokus auf der Karte für Cover und Hinweis.
        onActiveFocusChanged: {
            if (activeFocus && root.lyricsWanted)
                root.besideButton = false;
            if (activeFocus && root.lyricsMissing)
                Qt.callLater(revealStage);
        }

        x: root.compact || !I18n.isRtl ? 0 : parent.width - width
        // In zwei Spalten kann der Titel rechts höher als das ganze Fenster
        // werden. Den Text und den Hinweis im sichtbaren Teil links halten.
        readonly property AlpeFlickable viewport: root.player.contentViewport as AlpeFlickable
        // Die verdeckte Textliste behält ihren Ausschnitt. Sonst wächst sie
        // beim Wechsel zum Cover und Qt begrenzt die Leseposition am Textende.
        readonly property bool tall: !root.compact && !!viewport && viewport.height > 0 && root.stageHeight > viewport.height
        readonly property bool followPage: tall && root.lyricsWanted
        readonly property real textHeight: tall ? Math.max(1, viewport.height - viewport.revealInsetTop - viewport.revealInsetBottom) : root.besideButton ? root.sharedHeight : root.stageHeight
        y: {
            if (root.compact)
                return (root.atButtons ? textSlot.y : stageSlot.y) + deck.y;
            if (!followPage)
                return Math.round((parent.height - height) / 2);
            const top = parent.mapToItem(viewport.contentItem, 0, 0).y;
            const offset = Math.round(viewport.contentY + viewport.revealInsetTop - top);
            return Math.max(0, Math.min(parent.height - height, offset));
        }
        width: root.stageWidth
        height: {
            if (root.lyricsWanted)
                return textHeight;
            return root.shortCover && !activeFocus ? root.sharedHeight : root.stageHeight;
        }

        readonly property bool canSwipe: !!root.presentation && root.player.live && root.player.lyricsEnabled && !root.player.blocksTabNavigation && !root.player.isSeeking
        readonly property real threshold: Math.min(64, Math.max(40, width * 0.18))

        function revealStage() {
            const view = root.player.contentViewport as AlpeFlickable;
            if (!view || !root.compact)
                return;
            const y = stage.mapToItem(view.contentItem, 0, 0).y;
            view.revealRange(y, y + Math.min(stage.height, view.height));
        }

        // Zum Text nach links, zurück zum Cover nach rechts. Die Anzeige
        // wechselt unabhängig von Wiedergabe, Titel und Zeitposition.
        function switchView(distance) {
            const showText = I18n.isRtl ? distance > 0 : distance < 0;
            if (!canSwipe || showText === root.lyricsWanted)
                return;
            const follow = root.compact && root.player.ownsFocus();
            const restore = lyricsPane.activeFocus || coverButton.activeFocus || lyricsButton.activeFocus;
            const button = showText ? lyricsButton : coverButton;
            if (showText)
                root.besideButton = false;
            root.player.toggleLyrics(button);
            controls.forceLayout();
            // Bei einer einzigen Spalte können die Tasten nach dem Wechsel
            // ausserhalb liegen. Den Fokus dort auf die sichtbare Karte setzen.
            if (follow) {
                const card = root.lyricsShown ? lyricsPane : stage;
                card.forceActiveFocus(Qt.OtherFocusReason);
                Qt.callLater(root.player.revealFocus);
            } else {
                if (restore)
                    button.forceActiveFocus(Qt.OtherFocusReason);
                Qt.callLater(revealStage);
            }
        }

        DragHandler {
            enabled: stage.canSwipe
            acceptedDevices: PointerDevice.TouchScreen
            target: null
            yAxis.enabled: false
            property bool switched: false
            onActiveChanged: switched = false
            onActiveTranslationChanged: {
                if (!active || switched || Math.abs(activeTranslation.x) < stage.threshold)
                    return;
                switched = true;
                stage.switchView(activeTranslation.x);
            }
        }

        Accessible.role: Accessible.Graphic
        Accessible.name: root.title
        Accessible.ignored: root.lyricsShown

        FocusRing {
            z: 1
            visible: stage.activeFocus
            // Am Verlauf den Ring innerhalb der Karte zeichnen.
            anchors.margins: {
                const view = stage.viewport;
                const room = view ? view.height - view.revealInsetTop - view.revealInsetBottom : Infinity;
                return stage.followPage || (root.compact && stage.height + Theme.focusRingOffset * 2 > room) ? 0 : -Theme.focusRingOffset;
            }
            radius: DashMetrics.mediaInnerRadius - anchors.margins
        }

        MediaArtwork {
            id: artwork

            anchors.fill: parent
            visible: !root.lyricsShown
            cornerRadius: DashMetrics.mediaInnerRadius
            placeholderIconSize: DashMetrics.mediaArtPlaceholderIcon
            placeholderTopInset: !root.lyricsMissing ? 0 : searchOffer.visible ? searchOffer.y + searchOffer.height : missingNotice.y + missingNotice.height
            placeholderBottomInset: root.lyricsMissing && caption.visible ? caption.labelHeight : 0
            artUrl: TrackArtService.loading && TrackArtService.resolvedArtUrl === "" ? "" : root.artUrl
        }

        // Der dunkle Verlauf muss bereits hinter der ersten Zeile decken.
        // Bei wenig Platz steht das Album weiterhin neben dem Cover.
        Rectangle {
            id: caption

            readonly property real room: artwork.height - artwork.placeholderTopInset - Theme.spacingXL - Theme.spacingS
            readonly property real labelHeight: details.implicitHeight + Theme.spacingXL
            readonly property real solidFrom: Math.max(0, (height - labelHeight - Theme.spacingXS) / Math.max(1, height))

            anchors.left: artwork.left
            anchors.right: artwork.right
            anchors.bottom: artwork.bottom
            height: Math.min(artwork.height, Math.max(Math.round(artwork.height * 0.42), labelHeight + Theme.spacingXL * 2))
            visible: artwork.visible && !root.compact && room >= artistLabel.implicitHeight
            radius: DashMetrics.mediaInnerRadius
            gradient: Gradient {
                GradientStop {
                    position: 0
                    color: "transparent"
                }
                GradientStop {
                    position: caption.solidFrom
                    color: Theme.withAlpha(Theme.contrastDark, 0.68)
                }
                GradientStop {
                    position: 1
                    color: Theme.withAlpha(Theme.contrastDark, 0.76)
                }
            }

            Column {
                id: details

                anchors.left: parent.left
                anchors.right: parent.right
                anchors.bottom: parent.bottom
                anchors.margins: Theme.spacingXL
                spacing: Theme.spacingXS

                StyledText {
                    id: artistLabel

                    width: parent.width
                    text: root.artist
                    color: Theme.contrastLight
                    font.pixelSize: Theme.fontSizeXXLarge
                    font.weight: Theme.fontWeightBold
                    wrapMode: Text.NoWrap
                    elide: Text.ElideRight
                }

                StyledText {
                    width: parent.width
                    visible: root.album !== "" && artistLabel.implicitHeight + Theme.spacingXS + implicitHeight <= caption.room
                    text: root.album.toUpperCase()
                    color: Theme.withAlpha(Theme.contrastLight, 0.86)
                    font.family: Theme.monoFontFamily
                    font.pixelSize: Theme.fontSizeSmall
                    font.letterSpacing: Theme.fontSizeSmall * 0.25
                    wrapMode: Text.NoWrap
                    elide: Text.ElideRight
                }
            }
        }

        Rectangle {
            id: missingNotice

            anchors.horizontalCenter: parent.horizontalCenter
            anchors.top: parent.top
            anchors.topMargin: {
                const view = stage.viewport;
                if (!visible || !view || !root.compact)
                    return Theme.spacingL;
                if (stage.height < height + Theme.spacingL * 2)
                    return Math.max(0, Math.floor((stage.height - height) / 2));
                const top = stage.mapToItem(view.contentItem, 0, 0).y;
                const offset = view.contentY + Math.max(Theme.spacingL, view.revealInsetTop) - top;
                return Math.max(Theme.spacingL, Math.min(stage.height - height - Theme.spacingL, offset));
            }
            readonly property real inset: root.lowView && stage.width < missingText.implicitWidth + Theme.spacingL * 4 ? Theme.spacingS : Theme.spacingL
            // Wenn die Tasten bereits in den Rand reichen, die ganze Breite des Covers nutzen.
            readonly property bool narrow: root.lowView && modeRow.extra > Theme.spacingXS
            width: narrow ? parent.width : Math.min(parent.width - inset * 2, missingText.implicitWidth + inset * 2)
            height: Math.max(missingText.height, missingText.paintedHeight) + Theme.spacingS * 2
            radius: narrow || missingText.height < missingText.implicitHeight ? DashMetrics.mediaInnerRadius : height / 2
            visible: root.lyricsMissing
            // Beim Weiterrollen zur Ausgabe darf «verfügbar» nicht allein stehen bleiben.
            opacity: {
                const view = stage.viewport;
                if (!visible || !root.lowView || !root.besideButton || height > root.besideHeight)
                    return 1;
                const top = stage.mapToItem(view.contentItem, 0, y + missingText.y).y;
                return top < view.contentY + view.revealInsetTop ? 0 : 1;
            }
            color: Theme.withAlpha(Theme.contrastDark, 0.72)

            StyledText {
                id: missingText
                anchors.centerIn: parent
                width: Math.min(implicitWidth, parent.width - (missingNotice.narrow ? Theme.spacingXS : missingNotice.inset) * 2)
                // Die erste Zeile muss neben der gewählten Taste vollständig sichtbar bleiben.
                height: root.lowView ? Math.min(implicitHeight, Math.max(1, root.besideHeight - Theme.spacingS * 2)) : implicitHeight
                horizontalAlignment: Text.AlignHCenter
                text: I18n.tr("No lyrics available", "Media player message when a track has no lyrics")
                color: Theme.contrastLight
                font.pixelSize: Theme.fontSizeMedium
                fontSizeMode: root.lowView ? Text.Fit : Text.FixedSize
                minimumPixelSize: Theme.fontSizeXSmall
                elide: root.lowView ? Text.ElideNone : Text.ElideRight
            }
        }

        // Ohne Onlinesuche ist «kein Liedtext» meist nur die Vorgabe; der Weg zur Wahl steht daneben.
        AlpeButton {
            id: searchOffer

            anchors.horizontalCenter: parent.horizontalCenter
            anchors.top: missingNotice.bottom
            anchors.topMargin: Theme.spacingS
            visible: root.lyricsMissing && !MediaOptions.searchesOnline && !root.lowView && stage.height >= missingNotice.y + missingNotice.height + height + Theme.spacingS * 2
            maximumWidth: parent.width - Theme.spacingL * 2
            variant: "tonal"
            iconName: "travel_explore"
            text: I18n.tr("Search online…", "Button in the media player that opens the setting for the online lyrics search")
            focusRingColor: MediaAccentService.focusRing
            onClicked: PopoutService.openSettingsSection("media_player", "mediaLyricsOnline")
        }

        AlpeLyricsPane {
            id: lyricsPane

            width: stage.width
            height: stage.textHeight
            // Kept alive while wanted so the controller stays subscribed and the state is known.
            visible: root.lyricsShown
            subscribed: root.lyricsWanted
            compact: root.compact
            enabled: root.lyricsShown
            player: root.lyricsShown ? root.player : null
        }

        // Die Textliste nimmt sonst auch einen seitlichen Wisch mit geringer
        // vertikaler Komponente an. Reines Lesen bleibt bei der Liste.
        MouseArea {
            id: horizontalScroll
            anchors.fill: parent
            enabled: stage.canSwipe
            acceptedButtons: Qt.NoButton
            property real distance: 0
            property bool switched: false
            property bool phased: false

            function resetSwipe() {
                swipeTimeout.stop();
                distance = 0;
                switched = false;
                phased = false;
            }
            onEnabledChanged: resetSwipe()
            onWheel: event => {
                const phase = event.phase !== Qt.NoScrollPhase;
                if (event.phase === Qt.ScrollBegin || phased !== phase)
                    resetSwipe();
                phased = phase;
                if (event.phase === Qt.ScrollEnd)
                    resetSwipe();
                const pixels = WheelInput.isTouchpad(event);
                const delta = pixels ? event.pixelDelta : event.angleDelta;
                if (event.modifiers !== Qt.NoModifier || Math.abs(delta.x) <= Math.abs(delta.y)) {
                    event.accepted = false;
                    return;
                }
                // Nur Pixel ohne Winkel weiterreichen. Qt überspringt sonst im
                // selben Wisch die nächsten Ereignisse mit leerem Winkel.
                event.accepted = !pixels || event.angleDelta.x !== 0 || event.angleDelta.y !== 0;
                if (switched || event.phase === Qt.ScrollMomentum || event.phase === Qt.ScrollEnd)
                    return;
                // Eine angefangene Fingerbewegung endet erst mit ScrollEnd.
                // Die kurze Frist begrenzt nur Teilwinkel eines Mausrads.
                if (!phase) {
                    if (distance * delta.x < 0)
                        distance = 0;
                    swipeTimeout.restart();
                }
                distance += delta.x;
                if (Math.abs(distance) >= (pixels ? stage.threshold : 120)) {
                    const amount = distance;
                    if (phase)
                        switched = true;
                    else
                        resetSwipe();
                    stage.switchView(amount);
                }
            }

            Timer {
                id: swipeTimeout
                interval: 220
                onTriggered: horizontalScroll.resetSwipe()
            }
        }
    }

    Rectangle {
        x: I18n.isRtl ? parent.width - root.stageWidth - root.columnGap - width : root.stageWidth + root.columnGap
        y: Math.round((parent.height - height) / 2)
        width: Theme.dividerWidth
        height: Math.max(0, Math.min(parent.height, root.stageHeight) - Theme.spacingXL * 2)
        visible: !root.compact
        color: Theme.outlineVariant
    }

    Item {
        id: deck

        x: root.compact || I18n.isRtl ? 0 : parent.width - width
        y: root.compact ? 0 : Math.round((parent.height - height) / 2)
        width: root.deckWidth
        height: controls.height

        Column {
            id: controls

            width: parent.width
            spacing: Theme.spacingL
            opacity: playbackSheet.controlsOpacity
            visible: opacity > 0 || !playbackSheet.opened
            enabled: !playbackSheet.opened
            transform: Translate {
                x: playbackSheet.controlsShift
            }

            Column {
                id: titleBlock

                width: parent.width
                spacing: Theme.spacingXS

                // The source opens the player picker; it reads as a quiet label like the reference.
                AlpeButton {
                    id: sourceButton

                    readonly property string panelId: "players"

                    anchors.horizontalCenter: parent.horizontalCenter
                    maximumWidth: parent.width
                    variant: "text"
                    buttonHeight: Theme.minimumTouchTargetSize
                    horizontalPadding: Theme.spacingM
                    text: root.presentation?.identity ?? ""
                    textColor: Theme.onSurfaceVariant
                    tooltipText: I18n.tr("Players", "Media player selection")
                    Accessible.name: tooltipText + ": " + text
                    onClicked: root.player.togglePanel(panelId, sourceButton)
                }

                // Die volle Titelhöhe fliesst in die Höhe des Players ein.
                StyledText {
                    width: parent.width
                    text: root.title
                    color: Theme.surfaceText
                    font.pixelSize: root.compact ? Theme.fontSizeXLarge : Theme.fontSizeXXLarge * 1.25
                    font.weight: Theme.fontWeightBold
                    horizontalAlignment: Text.AlignHCenter
                    wrapMode: Text.WrapAtWordBoundaryOrAnywhere
                    elide: Text.ElideNone
                }

                StyledText {
                    width: parent.width
                    text: [root.artist, root.album].filter(Boolean).join("  ·  ")
                    color: Theme.surfaceText
                    font.pixelSize: root.compact ? Theme.fontSizeMedium : Theme.fontSizeLarge
                    horizontalAlignment: Text.AlignHCenter
                    wrapMode: Text.WrapAtWordBoundaryOrAnywhere
                    maximumLineCount: 2
                    elide: Text.ElideRight
                }
            }

            // Room for the stage in the single column.
            Item {
                id: stageSlot
                width: parent.width
                height: root.compact ? root.stageHeight : 0
                visible: root.compact && !root.atButtons
            }

            Column {
                id: seekBlock

                width: parent.width
                spacing: Theme.spacingXS
                visible: root.seekbarEnabled && !!root.presentation
                LayoutMirroring.enabled: false
                LayoutMirroring.childrenInherit: true

                MediaSeekbar {
                    id: seekbar
                    focusGroup: seekBlock
                    width: parent.width
                    opacity: root.hasSeekbar ? 1 : 0
                    height: Math.max(Theme.minimumTouchTargetSize, DashMetrics.mediaSeekbarExpressiveHeight)
                    player: root.player
                    accentColor: DashMetrics.mediaReferenceInk
                    accentTrackColor: DashMetrics.mediaReferenceRail
                    accentSubtleColor: Theme.withAlpha(DashMetrics.mediaReferenceInk, 0.55)
                    focusRingColor: Theme.focusRingColor
                    waveLineWidth: DashMetrics.mediaSeekbarExpressiveLineWidth
                    showHandle: true
                    handleSize: DashMetrics.mediaSeekbarHandleSize
                    handleDragWidth: DashMetrics.mediaSeekbarHandleDragWidth
                    handleDragHeight: DashMetrics.mediaSeekbarHandleDragHeight
                    handleGap: 0
                }

                Item {
                    width: parent.width
                    height: elapsed.implicitHeight
                    opacity: root.hasSeekbar ? 1 : 0

                    MediaTimeLabel {
                        id: elapsed
                        anchors.left: parent.left
                        text: Format.formatDuration(seekbar.value * (root.presentation?.length ?? 0))
                        reserveText: duration.text
                    }

                    MediaTimeLabel {
                        id: duration
                        anchors.right: parent.right
                        horizontalAlignment: Text.AlignRight
                        text: Format.formatDuration(root.presentation?.length ?? 0)
                    }
                }
            }

            Row {
                id: transport

                readonly property var buttons: [previousButton, playButton, nextButton]
                readonly property real sideWidth: Math.round((width - spacing * 2) * DashMetrics.mediaReferenceSideShare)

                width: parent.width
                height: root.compact ? Theme.buttonHeightM : DashMetrics.mediaReferenceTransportHeight
                spacing: Theme.spacingM
                visible: !!root.presentation
                LayoutMirroring.enabled: false
                LayoutMirroring.childrenInherit: true

                Keys.onPressed: event => event.accepted = FocusNavigation.handleHorizontalKey(event, buttons, false)

                TransportButton {
                    id: previousButton
                    mediaAction: "previous"
                    width: transport.sideWidth
                }

                TransportButton {
                    id: playButton
                    mediaAction: "play"
                    width: transport.width - transport.sideWidth * 2 - transport.spacing * 2
                    containerColor: DashMetrics.mediaReferencePlay
                    contentColor: DashMetrics.mediaReferenceOnPlay
                }

                TransportButton {
                    id: nextButton
                    mediaAction: "next"
                    width: transport.sideWidth
                }
            }

            Item {
                id: textSlot
                width: parent.width
                height: root.compact ? stage.height : 0
                visible: root.compact && root.atButtons
            }

            Flow {
                id: modeRow

                // Ein kürzerer Titel kann den offenen Liedtext nach dem Umbruch aus dem Bild schieben.
                onYChanged: {
                    if ((root.lyricsWanted && lyricsButton.activeFocus) || (root.shortCover && coverButton.activeFocus))
                        Qt.callLater(root.revealLyrics);
                }

                readonly property var buttons: [coverButton, lyricsButton, outputButton]
                readonly property real buttonWidth: (width - spacing * 2) / 3
                readonly property real widestLabel: Math.max(coverButton.labelWidth, lyricsButton.labelWidth, outputButton.labelWidth)
                // Zuerst entfallen die Symbole. Reicht das nicht, teilen die Texte den Platz nach ihrer Breite.
                readonly property bool tight: width < (widestLabel + Theme.spacingS * 2) * 3 + Theme.spacingM * 2
                readonly property real spare: buttonWidth - (coverButton.labelWidth + lyricsButton.labelWidth + outputButton.labelWidth) / 3
                readonly property bool showIcons: buttonWidth >= widestLabel + coverButton.iconSize + Theme.spacingS * 3
                readonly property real controlHeight: Math.max(Theme.minimumTouchTargetSize, Theme.buttonHeightS + Theme.spacingS)

                // Die gewählte Ansicht bleibt direkt neben dem Text. Im engen
                // Zweierfeld bekommt der längere Name den Platz der kürzeren Taste.
                function widthFor(button) {
                    if (!tight)
                        return buttonWidth;
                    if (spare >= Theme.spacingXS * 2)
                        return button.labelWidth + spare;
                    const pair = width - spacing;
                    if (button === outputButton || pair < Theme.minimumTouchTargetSize * 2)
                        return width;
                    const inset = (button.narrowLabel ? Theme.spacingXXS : Theme.spacingXS) * 2;
                    const cover = coverButton.labelWidth + inset;
                    const lyrics = lyricsButton.labelWidth + inset;
                    // Falls nötig genügt das Bildzeichen für das Cover.
                    const first = pair >= cover + lyrics ? Math.floor((pair + cover - lyrics) / 2) : Theme.minimumTouchTargetSize;
                    return button === coverButton ? first : pair - first;
                }

                // Am schmalen Kartenrand zuerst die äusseren Abstände kürzen.
                // Erst wenn das nicht reicht, die kleinere skalierte Schrift nehmen.
                readonly property real requiredPair: coverButton.normalWidth + lyricsButton.normalWidth + Theme.spacingS + 4 * Theme.spacingXS
                readonly property real extra: root.compact ? Math.max(0, Math.min(root.padding - Theme.spacingS, Math.ceil((requiredPair - parent.width) / 2))) : 0
                readonly property bool smallLabels: root.compact && requiredPair > width
                readonly property real labelLimit: {
                    const room = width - Theme.spacingS - 4 * Theme.spacingXXS - 2;
                    const scale = room / (coverButton.normalWidth + lyricsButton.normalWidth);
                    return Math.max(Theme.fontSizeXSmall, Math.min(Theme.fontSizeSmall, Math.floor(scale * coverButton.regularLabelSize)));
                }
                x: -extra
                width: parent.width + extra * 2
                spacing: {
                    if (!tight)
                        return Theme.spacingM;
                    // Vor dem Wechsel zum Symbol noch den Zwischenraum nutzen.
                    const gap = width - coverButton.labelWidth - lyricsButton.labelWidth - Theme.spacingXXS * 4;
                    return smallLabels && gap >= Theme.spacingXS ? Math.min(Theme.spacingS, gap) : Theme.spacingS;
                }
                LayoutMirroring.enabled: false
                LayoutMirroring.childrenInherit: true

                Keys.onPressed: event => event.accepted = FocusNavigation.handleHorizontalKey(event, buttons, false)

                ModeButton {
                    id: coverButton
                    symbol: "image"
                    modeLabel: I18n.tr("Cover", "Media player mode showing the album art")
                    selected: !root.player.lyricsOpen && !root.outputOpen
                    enabled: !!root.presentation
                    onClicked: {
                        if (root.player.lyricsOpen)
                            root.player.toggleLyrics(coverButton);
                        if (root.shortCover)
                            Qt.callLater(root.revealLyrics);
                    }
                }

                ModeButton {
                    id: lyricsButton
                    symbol: "lyrics"
                    modeLabel: I18n.tr("Lyrics", "Media player mode showing the lyrics", true)
                    selected: root.player.lyricsOpen && !root.outputOpen
                    enabled: !!root.presentation && root.player.lyricsEnabled
                    tooltipText: root.player.lyricsEnabled ? null : I18n.tr("No lyrics available", "Media player message when a track has no lyrics")
                    // Nach Umschalt+Tab von der Ausgabe ist sonst nur die letzte Zeile zu sehen.
                    readonly property bool showNotice: visualFocus && root.lowView && root.besideButton && root.lyricsMissing
                    onShowNoticeChanged: {
                        if (showNotice)
                            Qt.callLater(root.revealNotice);
                    }
                    onPressedChanged: {
                        if (!pressed && root.lyricsWanted)
                            Qt.callLater(root.revealLyrics);
                    }
                    onClicked: {
                        root.besideButton = true;
                        if (!root.player.lyricsOpen) {
                            root.player.toggleLyrics(lyricsButton);
                            Qt.callLater(root.revealLyrics);
                        }
                    }
                }

                ModeButton {
                    id: outputButton

                    readonly property string panelId: "devices"

                    symbol: "speaker"
                    modeLabel: I18n.tr("Output")
                    selected: root.outputOpen
                    tooltipText: I18n.tr("Devices", "Media player output device picker") + ": " + AudioService.displayName(AudioService.sink)
                    onVisualFocusChanged: {
                        if (!visualFocus || !root.lowView || y === 0)
                            return;
                        // Am unteren Fensterrand liegt der Gerätehinweis sonst auf dem Fokusring.
                        const view = stage.viewport;
                        const top = mapToItem(view.contentItem, 0, 0).y;
                        const ring = Theme.focusRingWidth > 0 ? Theme.focusRingOffset : 0;
                        view.revealRange(top, top + height + Theme.spacingM + ring);
                    }
                    onClicked: root.player.togglePanel(panelId, outputButton)
                }
            }
        }

        // Takes the controls' place, so opening it never moves the stage.
        MediaPlaybackSheet {
            id: playbackSheet
            anchors.fill: parent
            player: root.player
            returnFocusItem: root.buttonForPanel(shownPanel)
        }
    }

    component TransportButton: MediaTransportButton {
        player: root.player
        keepNavigation: true
        round: false
        height: transport.height
        buttonSize: transport.height
        iconSize: Theme.iconSizeLarge
        iconFilled: true
        radius: DashMetrics.mediaReferenceButtonRadius
        variant: "tonal"
        focusRingColor: Contrast.ratio(Theme.focusRingColor, containerColor) >= 3 ? Theme.focusRingColor : contentColor
        containerColor: DashMetrics.mediaReferenceTonal
        contentColor: Theme.surfaceText
    }

    component ModeButton: AlpeButton {
        id: modeButton

        property bool selected: false
        required property string modeLabel
        property string symbol: ""
        readonly property bool narrowLabel: modeRow.smallLabels && modeButton !== outputButton
        readonly property bool symbolOnly: width < labelWidth + horizontalPadding * 2
        readonly property real normalWidth: Math.max(Theme.minimumTouchTargetSize, Math.ceil(fullLabel.advanceWidth))
        maximumLabelSize: narrowLabel ? modeRow.labelLimit : Infinity
        readonly property real labelWidth: Math.max(Theme.minimumTouchTargetSize, Math.ceil(label.advanceWidth))

        text: symbolOnly ? "" : modeLabel
        iconName: symbolOnly || modeRow.showIcons ? symbol : ""
        Accessible.name: modeLabel
        // Beim Tabben bewegt sich die Taste erst in den sichtbaren Bereich.
        // Den Hinweis erst nach dieser Bewegung an der freien Seite zeigen.
        Item {
            id: hintAnchor
            // Den freien Rand auch nach Umbruch und Scrollen neu bestimmen.
            // Über dem Ausfallhinweis bleibt die Meldung selbst lesbar.
            width: modeButton.width
            height: modeButton.height
            function alignHint() {
                const missing = root.lyricsMissing && root.compact && missingNotice.visible;
                y = missing ? Math.min(0, missingNotice.mapToItem(modeButton, 0, 0).y) : 0;
                return y < 0 || modeButton.y + modeButton.height < modeRow.height;
            }

            AlpeTooltipHost {
                id: symbolHint
                target: hintAnchor
                readonly property bool requested: modeButton.symbolOnly && !modeButton.tooltipText && modeButton.visible && modeButton.enabled && (modeButton.visualFocus || modeButton.hovered)
                text: requested ? modeButton.modeLabel : null
                function follow() {
                    const view = stage.viewport;
                    if (view) {
                        const y = modeButton.mapToItem(view, 0, 0).y;
                        if (y + modeButton.height <= 0 || y >= view.height) {
                            dismiss();
                            return;
                        }
                        side = !hintAnchor.alignHint() && y < view.height / 2 ? "bottom" : "top";
                    }
                    if (modeButton.visualFocus)
                        showNow();
                    else if (modeButton.hovered)
                        schedule();
                    else
                        dismiss();
                }

                onRequestedChanged: {
                    if (requested)
                        Qt.callLater(follow);
                }
                Connections {
                    enabled: symbolHint.requested
                    target: missingNotice
                    function onVisibleChanged() {
                        Qt.callLater(symbolHint.follow);
                    }
                    function onHeightChanged() {
                        Qt.callLater(symbolHint.follow);
                    }
                }
                Connections {
                    enabled: symbolHint.requested
                    target: stage.viewport
                    function onContentYChanged() {
                        Qt.callLater(symbolHint.follow);
                    }
                    function onHeightChanged() {
                        Qt.callLater(symbolHint.follow);
                    }
                    function onWidthChanged() {
                        Qt.callLater(symbolHint.follow);
                    }
                }
            }
        }

        width: modeRow.widthFor(modeButton)
        maximumWidth: width
        minimumWidth: 0
        buttonHeight: modeRow.controlHeight
        horizontalPadding: narrowLabel ? Theme.spacingXXS : modeRow.tight ? Theme.spacingXS : Theme.spacingS
        variant: "tonal"
        backgroundColor: selected ? DashMetrics.mediaReferenceAccent : DashMetrics.mediaReferenceTonal
        textColor: selected ? DashMetrics.mediaReferenceOnAccent : Theme.surfaceText
        Accessible.checkable: true
        Accessible.checked: selected

        StyledTextMetrics {
            id: fullLabel
            text: modeButton.modeLabel
            font.pixelSize: modeButton.regularLabelSize
            font.weight: Theme.fontWeightMedium
        }

        StyledTextMetrics {
            id: label
            text: modeButton.modeLabel
            font.pixelSize: modeButton.labelSize
            font.weight: Theme.fontWeightMedium
        }
    }
}
