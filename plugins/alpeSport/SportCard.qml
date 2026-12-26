import QtQuick
import qs.Common
import qs.Alpe.Widgets
import qs.Modules.Plugins
import "sport.js" as S

// Karte fuer die Übersicht: heute zuerst die Spiele der Favoriten, dann laufende, dann die naechsten.
// Ein Klick oeffnet den Sport-Tab.
DashCardComponent {
    id: root

    property var dayData: null
    property string daySelection: ""
    property bool loadFailed: false
    readonly property bool waiting: !picks.length && daySelection !== enabledIds.join(",")
    readonly property string notice: {
        if (!leagues.length)
            return loadFailed ? I18n.trFor(pluginId, "Ligen nicht verfügbar") : "";
        if (!enabledIds.length || waiting)
            return "";
        const outdated = loadFailed || dayData?.stale || picks.some(m => m.status === "old");
        if (outdated && picks.length)
            return I18n.trFor(pluginId, "Letzter Stand · Aktualisierung fehlgeschlagen");
        if (outdated || (dayData?.sourceErrors && !picks.length))
            return I18n.trFor(pluginId, "Spieldaten nicht verfügbar");
        return dayData?.sourceErrors || dayData?.missingGroups ? I18n.trFor(pluginId, "Spieldaten unvollständig") : "";
    }
    readonly property var favorites: pluginData.favorites ?? []
    property var leagues: S.shared.leagues
    readonly property var enabledIds: S.ordered(S.usable(leagues, pluginData.espn), pluginData.order).filter(l => {
        const value = options[S.optionKey(l.id)];
        return value === undefined ? l["default"] !== false : value === true || value === "true";
    }).map(l => l.id)
    readonly property var picks: {
        const all = [];
        const requested = daySelection.split(",");
        for (const league of dayData?.leagues ?? []) {
            if (!enabledIds.includes(league.id) || !requested.includes(league.id))
                continue;
            for (const m of league.matches)
                all.push(m);
        }
        const rank = m => (S.isFavoriteMatch(m, favorites) ? 0 : 3) + (m.status === "live" || m.status === "old" ? 0 : m.status === "pre" ? 1 : 2);
        return all.sort((a, b) => rank(a) - rank(b) || (a.start < b.start ? -1 : 1));
    }
    readonly property int rowLimit: Math.max(1, Math.floor((height - 2 * pad - 30) / 30))
    readonly property string unknownTeam: I18n.trFor(pluginId, "Unbekannt")
    // Alpe: Bezeichnung je Mannschaft und Zeilenform. Einzeilig nur, wenn für beide Seiten eine
    // eindeutige Bezeichnung (Name, Kurzname, Kürzel) ungekürzt Platz hat; sonst zwei Zeilen mit
    // dem Ergebnis neben jeder Mannschaft und, wo nötig, dem umbrochenen vollen Namen.
    readonly property var layouts: {
        // Neu berechnen bei jedem Schriftwechsel, auch wenn die Zeilenhöhe gleich bleibt:
        // Die Schriften werden hier gelesen, damit die Bindung von ihnen abhängt.
        const fonts = [nameMetrics.font, scoreMetrics.font, minuteMetrics.font];
        const shown = fonts.length ? picks.slice(0, rowLimit) : [];
        const unique = S.distinctLabels(shown);
        const gap = Theme.spacingXS;
        const width = games.width;
        // Ein Pixel Reserve gegen Rundung und Kantenglättung.
        const measure = text => nameMetrics.advanceWidth(text) + 1;
        const measureSmall = text => nameMetrics.advanceWidth(text) * nameProbe.minimumPixelSize / nameProbe.font.pixelSize + 1;
        const maxScoreWidth = Math.max(0, (width - crestSize - 2 * gap) / 2);
        const nameLine = Math.ceil(nameMetrics.lineSpacing);
        const scoreLine = Math.ceil(scoreMetrics.height);
        // Höchstens verfügbare Höhe für ein Spiel: ohne Hinweis ohne Titelzeile (sie kann entfallen),
        // mit Hinweis nach Titel und zwei Zeilen Hinweis.
        const room = height - 2 * pad - (hint.visible ? head.normalHeight + 2 * Math.ceil(metrics.height) : 0);
        // Bei zwei Spielen soll auch mit einer eigenen Statuszeile für beide Platz bleiben.
        const perGame = shown.length > 1 ? Math.floor((height - 2 * pad - head.normalHeight - gap) / 2)
                                        : height - 2 * pad - (notice ? Math.ceil(metrics.height) : 0);
        return shown.map((game, i) => {
            const live = game.status === "live" && !notice;
            const center = S.centerText(game);
            const minute = live ? S.shortLabel(game.label) : "";
            const labels = side => S.teamLabels(game[side]).length ? unique[i][side] : [unknownTeam];
            const centerWidth = Math.max(58, Math.ceil(scoreMetrics.advanceWidth(center)), Math.ceil(minuteMetrics.advanceWidth(minute))) + 1;
            const single = (width - centerWidth) / 2 - crestSize - 2 * gap;
            const home = S.fittingLabel(labels("home"), single, measure);
            const away = S.fittingLabel(labels("away"), single, measure);
            if (home && away)
                return {
                    "stacked": false,
                    "home": home,
                    "away": away,
                    "height": Math.max(notice ? 24 : 30, scoreLine + (minute ? Math.ceil(minuteMetrics.boundingRect(minute).height) : 0))
                };
            const scored = S.hasScore(game);
            const scoreWidth = scored ? Math.min(maxScoreWidth,
                Math.ceil(Math.max(scoreMetrics.advanceWidth(game.home.score), scoreMetrics.advanceWidth(game.away.score))) + 1) : 0;
            const status = scored ? minute : center;
            const statusMetrics = scored ? minuteMetrics : scoreMetrics;
            const statusWidth = status ? Math.ceil(statusMetrics.advanceWidth(status)) + 1 : 0;
            const besideScore = width - crestSize - gap - (scoreWidth ? gap + scoreWidth : 0);
            const besideStatus = besideScore - (statusWidth ? gap + statusWidth : 0);
            // Fehlt selbst für ein eindeutiges Kürzel der Platz, gehört die Phase unter beide Teams.
            const below = status && ["home", "away"].some(key => !S.fittingLabel(labels(key), besideStatus, measure));
            const nameWidth = below ? besideScore : besideStatus;
            const statusHeight = below ? Math.min(Math.ceil(statusMetrics.height), Math.max(crestSize, Math.floor(perGame / 4))) : 0;
            const teamHeight = below || notice ? Math.max(crestSize, Math.floor((perGame - statusHeight - Theme.spacingXXS) / 2)) : Infinity;
            // Umbruch auf zwei Zeilen nur an Wortgrenzen. Reicht die Höhe nicht, bleibt eine Zeile;
            // beginnen beide Namen gleich, steht dann der Rest ab dem unterscheidenden Wort.
            const full = key => S.teamLabels(game[key])[0] || unknownTeam;
            const side = (key, wrap) => {
                const fitting = S.fittingLabel(labels(key), nameWidth, measure);
                let text = fitting || full(key);
                const wraps = !fitting && wrap && 2 * nameLine <= teamHeight && measure(text) > nameWidth && measure(text) <= 1.8 * nameWidth
                    && text.split(" ").every(word => measure(word) <= nameWidth);
                if (!fitting && !wraps && measure(text) > nameWidth) {
                    const tail = S.distinctTail(text, full(key === "home" ? "away" : "home"));
                    // Ohne Platz für «… » steht der unterscheidende Rest allein, nie nur «…».
                    if (tail)
                        text = measure("… " + tail) <= nameWidth ? "… " + tail : tail;
                    else
                        text = S.fittingLabel(labels(key), nameWidth, measureSmall) || text;
                }
                const lines = wraps ? 2 : 1;
                return {
                    "text": text,
                    "lines": lines,
                    "height": Math.min(teamHeight, Math.max(crestSize, lines * nameLine, scoreLine))
                };
            };
            let h = side("home", true);
            let a = side("away", true);
            if (h.height + a.height + Theme.spacingXXS + statusHeight > room) {
                h = side("home", false);
                a = side("away", false);
            }
            return {
                "stacked": true,
                "home": h.text,
                "away": a.text,
                "homeLines": h.lines,
                "awayLines": a.lines,
                "homeHeight": h.height,
                "awayHeight": a.height,
                "status": status,
                "scored": scored,
                "scoreWidth": scoreWidth,
                "statusWidth": below ? 0 : statusWidth,
                "statusHeight": statusHeight,
                "height": h.height + a.height + Theme.spacingXXS + statusHeight
            };
        });
    }
    readonly property int crestSize: 18
    // Passt das erste Spiel nur ohne die Titelzeile in die Karte, entfällt der Titel.
    // Ein Hinweis hat dabei Vorrang vor dem Titel.
    readonly property bool compactHead: layouts.length > 0
        && height - 2 * pad - head.normalHeight - (hint.visible ? hint.maxHeight : Theme.spacingXS) < layouts[0].height
    readonly property int rows: {
        // Ganze Spiele zählen. Bei einzeiligen Ergebnissen kann der Hinweis die Ränder mitnutzen.
        let room = height - head.height - (notice && !layouts.some(l => l.stacked)
            ? Math.ceil(metrics.height) + Theme.spacingXXS : 2 * pad + (hint.visible ? hint.maxHeight : Theme.spacingXS));
        for (let i = 0; i < layouts.length; ++i) {
            room -= layouts[i].height;
            if (room < 0)
                return Math.max(1, i);
        }
        return rowLimit;
    }

    function gameSpacing(room, count, liveBreaks, cap) {
        if (count < 2)
            return null;
        const gap = Math.floor(room / count);
        if (gap >= 12)
            return {regular: Math.min(gap, cap), extra: 0};
        // Reicht es nur für die Live-Stände, bleiben die übrigen
        // Ergebnisse beieinander. Nie ein Spiel für eine Linie opfern.
        if (liveBreaks > 0 && room >= liveBreaks * 12)
            return {regular: 0, extra: 12};
        return null;
    }

    // Live-Farbe nur bei einem Kontrast von mindestens 4,5 zu 1.
    readonly property color liveColor: S.readableOn(root.color, [Theme.success, root.contentColor])

    clickable: true

    // Vorlesbare Zeile: volle Namen mit ihrem Ergebnis und dem Spielstand.
    function describe(game) {
        const scored = S.hasScore(game);
        const team = side => (S.teamLabels(game[side])[0] || unknownTeam) + (scored ? " " + game[side].score : "");
        const status = scored ? S.shortLabel(game.label) : S.centerText(game);
        return team("home") + ", " + team("away") + (status ? ", " + status : "");
    }

    component TeamRow: Item {
        id: teamRow

        property string side: ""
        property var team: null
        property string label: ""
        property int lines: 1
        property string score: ""
        property real scoreWidth: 0
        property real statusWidth: 0
        property real crestSize: 18
        property color textColor
        property color scoreColor

        Crest {
            id: rowCrest

            anchors.left: parent.left
            anchors.verticalCenter: parent.verticalCenter
            team: teamRow.team
            size: teamRow.crestSize
        }

        StyledText {
            objectName: "name-" + teamRow.side
            anchors.left: rowCrest.right
            anchors.leftMargin: Theme.spacingXS
            anchors.right: parent.right
            anchors.rightMargin: (teamRow.scoreWidth ? teamRow.scoreWidth + Theme.spacingXS : 0) + (teamRow.statusWidth ? teamRow.statusWidth + Theme.spacingXS : 0)
            anchors.verticalCenter: parent.verticalCenter
            height: teamRow.height
            fontSizeMode: teamRow.lines > 1 ? Text.FixedSize : Text.Fit
            wrapMode: teamRow.lines > 1 ? Text.WordWrap : Text.NoWrap
            maximumLineCount: teamRow.lines
            elide: Text.ElideRight
            text: teamRow.label
            font.pixelSize: Theme.fontSizeSmall + 1
            color: teamRow.textColor
        }

        StyledText {
            anchors.right: parent.right
            anchors.verticalCenter: parent.verticalCenter
            width: teamRow.scoreWidth
            height: teamRow.height
            fontSizeMode: Text.Fit
            wrapMode: Text.NoWrap
            visible: teamRow.score !== ""
            horizontalAlignment: Text.AlignRight
            text: teamRow.score
            font.pixelSize: Theme.fontSizeSmall + 1
            font.weight: Font.Bold
            font.features: {
                "tnum": 1
            }
            color: teamRow.scoreColor
        }
    }

    function load() {
        if (leagues.length === 0)
            query.run(["leagues"]);
        else
            query.run(["day", "--leagues", enabledIds.join(",")]);
    }

    // Als Text verglichen: Jedes Speichern der Plugin-Daten liefert eine neue Liste.
    readonly property string selection: leagues.length > 0 ? enabledIds.join(",") + ";" : ""
    onSelectionChanged: {
        if (selection !== "")
            pace.schedule(0);
    }

    // Den Takt bestimmen nur Spiele, die die Karte zeigt, und solche der Favoriten.
    SportPoll {
        id: pace

        active: root.live
        maxWait: 900000
        onDue: root.load()
    }

    function planNext(data) {
        if (loadFailed)
            dayData = S.aged(dayData, Date.now());
        pace.answered(picks.filter((m, i) => i < rows || S.isFavoriteMatch(m, favorites)), loadFailed ? "source" : data?.failure, !!data?.errors?.length, data?.retry ?? 0);
    }

    SportQuery {
        id: query

        onResult: (data, args) => {
            const catalog = args[0] === "leagues";
            const list = data?.leagues;
            root.loadFailed = !!data?.error || !Array.isArray(list) || (catalog && !list.length)
                || list.some(l => typeof l?.id !== "string" || !l.id || (!catalog && !Array.isArray(l.matches)));
            if (catalog) {
                if (root.loadFailed) {
                    root.planNext(data);
                } else {
                    S.shared.leagues = list;
                    root.leagues = list;            // löst den Abruf der Spiele aus
                }
                return;
            }
            root.daySelection = args[2];
            // Ein Fehler betrifft die angefragte Auswahl und lässt den letzten gültigen Stand bestehen.
            if (root.loadFailed) {
                root.planNext(data);
                return;
            }
            const ids = args[2].split(",");
            // Bei leerer Auswahl liefert der Helfer die Standardligen. Diese gehören nicht in die Anzeige.
            // Ein dauerhaft geschlossener Anbieter zählt nur, wenn er der einzige ist: sonst stünde der Hinweis jeden Tag da.
            const problems = S.sourceProblems(data, true);
            root.dayData = args[2] ? {
                leagues: list.filter(l => ids.includes(l.id)),
                updated: data.updated,
                stale: data.stale || problems.some(p => !!p.since),
                sourceErrors: !!data.errors?.length || problems.length > 0 || data.refused === true,
                missingGroups: ids.some(id => !list.some(l => l.id === id))
            } : null;
            root.planNext(data);
        }
    }

    Item {
        anchors.fill: parent

        Row {
            id: head

            readonly property int normalHeight: Math.max(24, Math.ceil(fullTitle.height), sportIcon.height)
            readonly property real titleSpace: width - (badge.visible ? badge.width + spacing : 0)

            y: hint.visible && root.picks.length ? Math.min(0, Math.floor((parent.height - height - hint.height - games.height) / 2)) : 0
            width: parent.width
            visible: !root.compactHead
            height: root.compactHead ? 0 : normalHeight
            spacing: Theme.spacingS

            AlpeIcon {
                id: sportIcon

                anchors.verticalCenter: parent.verticalCenter
                visible: head.titleSpace >= width + head.spacing + shortTitle.advanceWidth
                name: root.notice ? "warning" : (root.waiting || !root.enabledIds.length) ? "info" : "sports_soccer"
                // Gleiche Grösse mit und ohne Hinweis; wächst mit der Schrift, nie unter 18 px.
                size: Math.max(18, Theme.fontSizeLarge)
                color: hint.visible ? hint.color : root.accentColor
            }

            StyledText {
                id: heading

                readonly property real space: head.titleSpace - (sportIcon.visible ? sportIcon.width + head.spacing : 0)

                anchors.verticalCenter: parent.verticalCenter
                text: fullTitle.advanceWidth <= space ? fullTitle.text : shortTitle.text
                width: Math.max(0, Math.min(implicitWidth, space))
                fontSizeMode: Text.HorizontalFit
                wrapMode: Text.NoWrap
                font.pixelSize: Theme.fontSizeMedium
                font.weight: Font.DemiBold
                color: root.contentColor

                TextMetrics {
                    id: fullTitle

                    font: heading.font
                    text: "Sport heute"
                }

                TextMetrics {
                    id: shortTitle

                    font: heading.font
                    text: I18n.trFor(pluginId, "Sport")
                }
            }

            Rectangle {
                id: badge

                readonly property int count: root.picks.filter(m => m.status === "live").length

                anchors.verticalCenter: parent.verticalCenter
                visible: count > 0 && !root.notice
                width: Math.max(0, Math.min(liveLabel.implicitWidth + 12, (head.width - head.spacing) / 2))
                height: Math.max(18, liveLabel.implicitHeight + 4)
                radius: height / 2
                color: Theme.success

                StyledText {
                    id: liveLabel

                    anchors.centerIn: parent
                    width: Math.max(0, parent.width - 12)
                    wrapMode: Text.NoWrap
                    fontSizeMode: Text.HorizontalFit
                    minimumPixelSize: 9
                    text: badge.count + " live"
                    font.pixelSize: Theme.fontSizeSmall - 1
                    font.weight: Font.Bold
                    color: S.readableOn(badge.color, [Theme.surface, root.contentColor])
                }
            }
        }

        // Messvorlagen für die Wahl der Bezeichnung; gleiche Schrift wie die sichtbaren Felder.
        StyledText {
            id: nameProbe

            visible: false
            font.pixelSize: Theme.fontSizeSmall + 1
        }

        StyledText {
            id: scoreProbe

            visible: false
            font.pixelSize: Theme.fontSizeSmall + 1
            font.weight: Font.Bold
            font.features: {
                "tnum": 1
            }
        }

        StyledText {
            id: minuteProbe

            visible: false
            font.pixelSize: Theme.fontSizeSmall - 3
        }

        FontMetrics {
            id: nameMetrics

            font: nameProbe.font
        }

        FontMetrics {
            id: scoreMetrics

            font: scoreProbe.font
        }

        FontMetrics {
            id: minuteMetrics

            font: minuteProbe.font
        }

        // Text.Fit passt den Hinweis an seine Höhe an. Den Platzbedarf vorher
        // bei gleicher Breite und ohne Höhenvorgabe messen.
        StyledText {
            id: hintProbe

            visible: false
            width: hint.width
            text: hint.text
            font: hint.font
            lineHeight: hint.lineHeight
        }

        StyledText {
            id: hint

            readonly property real maxHeight: 2 * head.normalHeight

            anchors.top: head.bottom
            anchors.topMargin: root.picks.length ? 0 : Theme.spacingXS
            visible: !!root.notice || !root.picks.length
            width: parent.width
            height: {
                const inset = root.compactHead ? Theme.spacingXS : Theme.spacingXXS;
                const space = root.picks.length ? root.height - games.height - inset : parent.height - anchors.topMargin;
                const wanted = Math.ceil(hintProbe.implicitHeight) + 2 * (root.picks.length ? Theme.spacingXS : Theme.spacingS);
                return Math.max(0, Math.min(wanted, maxHeight, space - head.height));
            }
            text: {
                if (root.notice)
                    return root.notice;
                if (!root.leagues.length)
                    return I18n.trFor(pluginId, "Lade Ligen …");
                if (!root.enabledIds.length)
                    return I18n.trFor(pluginId, "Keine Liga ausgewählt");
                return root.waiting ? I18n.trFor(pluginId, "Lade Spieldaten …") : I18n.trFor(pluginId, "Heute keine Spiele");
            }
            font.pixelSize: Theme.fontSizeSmall
            fontSizeMode: Text.Fit
            minimumPixelSize: root.compactHead ? 9 : 12
            lineHeight: root.compactHead ? 1 : Math.min(1, font.pixelSize / metrics.height)
            color: root.notice ? root.contentColor : Theme.surfaceVariantText

            FontMetrics {
                id: metrics

                font: hint.font
            }
        }

        Column {
            id: games

            // Ohne Live-Minute dürfen die Zeilen bei Platzmangel etwas zusammenrücken.
            readonly property real availablePerRow: Math.floor((root.height - head.height - hint.maxHeight) / root.rows)

            anchors.top: hint.visible ? hint.bottom : head.bottom
            anchors.topMargin: hint.visible || root.compactHead ? 0 : Theme.spacingXS + Math.floor(spacing / 2)
            width: parent.width
            // Nur freien Raum verteilen. Die Anzahl ganzer Spiele und der Platz für
            // einen Hinweis sind bereits bestimmt und dürfen davon nicht abhängen.
            spacing: breaks?.regular ?? 0
            readonly property var breaks: {
                if (hint.visible || root.compactHead || results.count < 2)
                    return null;
                let liveBreaks = 0;
                let room = parent.height - head.height - Theme.spacingXS;
                for (let i = 0; i < results.count; ++i) {
                    const game = results.itemAt(i);
                    if (!game)
                        return null;
                    room -= game.naturalHeight;
                    if (game.live && i + 1 < results.count)
                        liveBreaks++;
                }
                return root.gameSpacing(room, results.count, liveBreaks, 2 * head.normalHeight);
            }

            Repeater {
                id: results

                model: root.picks.slice(0, root.rows)

                Item {
                    id: line

                    required property var modelData
                    required property int index
                    readonly property var layout: root.layouts[index] ?? null
                    readonly property bool stacked: layout?.stacked ?? false
                    readonly property bool live: modelData.status === "live" && !root.notice

                    width: parent.width
                    readonly property real naturalHeight: stacked ? layout.height : root.notice ? Math.max(24, score.height, Math.min(30, games.availablePerRow)) : Math.max(30, score.height)
                    readonly property real afterLive: live && index + 1 < results.count ? (games.breaks?.extra ?? 0) : 0
                    height: naturalHeight + afterLive
                    Accessible.role: Accessible.StaticText
                    Accessible.name: root.describe(modelData)

                    Rectangle {
                        visible: line.live && line.index + 1 < results.count && (games.spacing > 0 || line.afterLive > 0)
                        width: parent.width
                        y: line.naturalHeight + Math.floor((games.spacing + line.afterLive) / 2)
                        height: 1
                        color: root.contentColor
                        opacity: 0.14
                    }

                    Item {
                        anchors.fill: parent
                        anchors.bottomMargin: line.afterLive
                        visible: !line.stacked

                        Crest {
                            id: homeCrest

                            anchors.left: parent.left
                            anchors.verticalCenter: parent.verticalCenter
                            team: line.modelData.home
                            size: root.crestSize
                        }

                        StyledText {
                            objectName: "name-home"
                            anchors.left: homeCrest.right
                            anchors.leftMargin: Theme.spacingXS
                            anchors.right: score.left
                            anchors.rightMargin: Theme.spacingXS
                            anchors.verticalCenter: parent.verticalCenter
                            wrapMode: Text.NoWrap
                            maximumLineCount: 1
                            elide: Text.ElideRight
                            text: line.layout?.home ?? ""
                            font.pixelSize: Theme.fontSizeSmall + 1
                            color: root.contentColor
                        }

                        Column {
                            id: score

                            anchors.centerIn: parent
                            width: Math.max(58, implicitWidth)

                            StyledText {
                                anchors.horizontalCenter: parent.horizontalCenter
                                text: S.centerText(line.modelData)
                                font.pixelSize: Theme.fontSizeSmall + 1
                                font.weight: S.hasScore(line.modelData) ? Font.Bold : Font.Normal
                                font.features: {
                                    "tnum": 1
                                }
                                color: line.live ? root.liveColor : root.contentColor
                            }

                            StyledText {
                                anchors.horizontalCenter: parent.horizontalCenter
                                visible: line.live
                                text: S.shortLabel(line.modelData.label)
                                font.pixelSize: Theme.fontSizeSmall - 3
                                color: root.liveColor
                            }
                        }

                        StyledText {
                            objectName: "name-away"
                            anchors.left: score.right
                            anchors.leftMargin: Theme.spacingXS
                            anchors.right: awayCrest.left
                            anchors.rightMargin: Theme.spacingXS
                            anchors.verticalCenter: parent.verticalCenter
                            horizontalAlignment: Text.AlignRight
                            wrapMode: Text.NoWrap
                            maximumLineCount: 1
                            elide: Text.ElideRight
                            text: line.layout?.away ?? ""
                            font.pixelSize: Theme.fontSizeSmall + 1
                            color: root.contentColor
                        }

                        Crest {
                            id: awayCrest

                            anchors.right: parent.right
                            anchors.verticalCenter: parent.verticalCenter
                            team: line.modelData.away
                            size: root.crestSize
                        }
                    }

                    // Zweizeilig: Heim oben, Gast unten, das Ergebnis steht neben der Mannschaft.
                    Item {
                        anchors.fill: parent
                        anchors.bottomMargin: line.afterLive
                        visible: line.stacked

                        TeamRow {
                            id: homeRow

                            width: parent.width
                            height: line.layout?.homeHeight ?? 0
                            side: "home"
                            team: line.modelData.home
                            label: line.layout?.home ?? ""
                            lines: line.layout?.homeLines ?? 1
                            score: line.layout?.scored ? line.modelData.home.score : ""
                            scoreWidth: line.layout?.scoreWidth ?? 0
                            statusWidth: line.layout?.statusWidth ?? 0
                            crestSize: root.crestSize
                            textColor: root.contentColor
                            scoreColor: line.live ? root.liveColor : root.contentColor
                        }

                        TeamRow {
                            y: homeRow.height + Theme.spacingXXS
                            width: parent.width
                            height: line.layout?.awayHeight ?? 0
                            side: "away"
                            team: line.modelData.away
                            label: line.layout?.away ?? ""
                            lines: line.layout?.awayLines ?? 1
                            score: line.layout?.scored ? line.modelData.away.score : ""
                            scoreWidth: line.layout?.scoreWidth ?? 0
                            statusWidth: line.layout?.statusWidth ?? 0
                            crestSize: root.crestSize
                            textColor: root.contentColor
                            scoreColor: line.live ? root.liveColor : root.contentColor
                        }

                        StyledText {
                            anchors.right: parent.right
                            anchors.rightMargin: line.layout?.statusWidth && line.layout?.scoreWidth ? line.layout.scoreWidth + Theme.spacingXS : 0
                            anchors.bottom: parent.bottom
                            width: line.layout?.statusHeight ? parent.width : line.layout?.statusWidth ?? 0
                            height: line.layout?.statusHeight || parent.height
                            horizontalAlignment: line.layout?.statusHeight ? Text.AlignHCenter : Text.AlignRight
                            fontSizeMode: Text.Fit
                            wrapMode: Text.NoWrap
                            visible: !!line.layout?.status
                            text: line.layout?.status ?? ""
                            font.pixelSize: line.layout?.scored ? Theme.fontSizeSmall - 3 : Theme.fontSizeSmall + 1
                            color: line.live ? root.liveColor : root.contentColor
                        }
                    }
                }
            }
        }
    }
}
