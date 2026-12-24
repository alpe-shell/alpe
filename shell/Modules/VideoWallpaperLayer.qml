import QtQuick
import QtMultimedia
import qs.Common
import qs.Services
import "../Common/WallpaperFormats.js" as WallpaperFormats

// Loaded by url so a missing QtMultimedia leaves the still frame underneath.
Item {
    id: root

    readonly property var log: Log.scoped("VideoWallpaperLayer")

    property string screenName: ""
    property string wantedSource: ""
    property string fillMode: ""
    // True once the still frame transition below is done, so the video plays out uncovered.
    property bool settled: false
    property bool shouldPlay: false

    // Switched only when settled.
    property string playingSource: ""
    readonly property bool current: playingSource !== "" && playingSource === wantedSource
    readonly property bool wantsPlay: shouldPlay && current
    readonly property bool shown: current && player.hasVideo && player.playbackState !== MediaPlayer.StoppedState
    readonly property bool rendering: player.playbackState === MediaPlayer.PlayingState || fadeAnimation.running

    function syncSource() {
        if (!settled || !WallpaperFormats.isVideo(wantedSource) || playingSource === wantedSource)
            return;
        useOneDecoderThread(true);
        // Beim Wechsel meldet Qt das bisherige Video nochmals als geladen; geprüft wird erst das neue.
        switching = true;
        playingSource = wantedSource;
        switching = false;
    }

    // FFmpeg hält Bilder und Tabellen je Dekodierfaden, bei 16 Kernen also sechzehnfach, die Tabellen auch dann, wenn die
    // Grafikkarte dekodiert: bei 3440×1440 rund 140 MB, ohne Grafikkarte 210 MB. Mit dieser Option genügt ihm ein Faden.
    // Sie gilt ab dem nächsten Öffnen der Datei. Qt vor 6.10 kennt sie nicht.
    property bool oneDecoderThread: false
    property bool reopening: false
    property bool switching: false

    function useOneDecoderThread(wanted) {
        if (player.playbackOptions === undefined || typeof PlaybackOptions === "undefined")
            return;
        oneDecoderThread = wanted;
        player.playbackOptions.playbackIntent = wanted ? PlaybackOptions.PlaybackIntent.LowLatencyStreaming : PlaybackOptions.PlaybackIntent.Playback;
    }

    // Codec, Grösse und Datenrate stehen erst nach dem Öffnen fest: Ein zu schweres Video öffnet nochmals mit allen Fäden,
    // bevor sein erstes Bild erscheint.
    function checkDecoderLoad() {
        if (!oneDecoderThread || switching)
            return;
        const data = player.metaData;
        const size = data.value(MediaMetaData.Resolution);
        const sortsFrames = [MediaFormat.VideoCodec.H264, MediaFormat.VideoCodec.H265, MediaFormat.VideoCodec.VP8, MediaFormat.VideoCodec.VP9, MediaFormat.VideoCodec.AV1].includes(data.value(MediaMetaData.VideoCodec));
        if (player.seekable && WallpaperFormats.fitsOneDecoderThread(sortsFrames, size?.width, size?.height, data.value(MediaMetaData.VideoFrameRate), data.value(MediaMetaData.VideoBitRate))) {
            // Mit dieser Option verwirft FFmpeg, was es beim Öffnen gelesen hat, samt dem ersten Schlüsselbild. Ohne den
            // Sprung an den Anfang bliebe das Video bis zum nächsten stehen, beim mitgelieferten einen ganzen Durchlauf.
            player.position = 0;
            return;
        }
        log.info("decoding on all threads for", screenName + ":", size?.width + "x" + size?.height, data.value(MediaMetaData.VideoFrameRate), "fps,", data.value(MediaMetaData.VideoBitRate), "bit/s");
        reopening = true;
        useOneDecoderThread(false);
        reopening = false;
    }

    function videoFillMode(mode) {
        switch (mode) {
        case "Stretch":
            return VideoOutput.Stretch;
        case "Fit":
        case "PreserveAspectFit":
            return VideoOutput.PreserveAspectFit;
        default:
            return VideoOutput.PreserveAspectCrop;
        }
    }

    opacity: shown ? 1 : 0
    onWantedSourceChanged: syncSource()
    onSettledChanged: syncSource()
    onWantsPlayChanged: wantsPlay ? player.play() : player.pause()
    Component.onCompleted: syncSource()

    Behavior on opacity {
        NumberAnimation {
            id: fadeAnimation
            duration: Theme.mediumDuration
            easing.type: Theme.standardEasing
        }
    }

    VideoOutput {
        id: videoOutput
        anchors.fill: parent
        fillMode: root.videoFillMode(root.fillMode)
    }

    MediaPlayer {
        id: player
        source: root.playingSource && !root.reopening ? "file://" + root.playingSource.split('/').map(s => encodeURIComponent(s)).join('/') : ""
        videoOutput: videoOutput
        loops: WallpaperCyclingService.advancesOnVideoEnd(root.screenName) ? 1 : MediaPlayer.Infinite

        onSourceChanged: {
            if (root.wantsPlay)
                play();
        }
        onMediaStatusChanged: {
            if (mediaStatus === MediaPlayer.LoadedMedia)
                root.checkDecoderLoad();
            if (mediaStatus !== MediaPlayer.EndOfMedia || !root.current)
                return;
            WallpaperCyclingService.handleVideoEnded(root.screenName);
            // Replays when cycling is off or picked the same file; a new pick replaces it.
            if (root.wantsPlay)
                play();
        }
        onErrorOccurred: (error, errorString) => root.log.warn("video wallpaper failed on", root.screenName + ":", errorString)
    }
}
