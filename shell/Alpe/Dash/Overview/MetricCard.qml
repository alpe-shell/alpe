import QtQuick
import qs.Common
import qs.Services
import qs.Alpe.Widgets
import qs.Alpe.Dash

Card {
    id: root

    clipContent: true

    property bool live: Window.window?.visible ?? false
    property var dgopModules: []
    property bool dgopRefHeld: false
    property string label: ""
    property string shortLabel: label
    property string valueLabel: ""
    property string iconName: "monitoring"
    property string valueText: "--"
    property string supportingText: ""
    property string badgeText: ""
    property string badgeLabel: ""
    property string badgeIcon: "device_thermostat"
    property real usage: -1
    property real warnUsage: DashMetrics.cpuWarnPercent / 100
    property real criticalUsage: DashMetrics.cpuCriticalPercent / 100
    property var trend: []
    property var secondaryTrend: []
    property real trendMaximum: 100
    property bool showTrend: true

    readonly property bool wide: width >= DashMetrics.gridRowUnit * 2
    readonly property bool tall: height >= DashMetrics.gridRowUnit * 2
    readonly property bool hero: wide && tall
    readonly property bool compact: !wide && !tall
    readonly property bool trendVisible: showTrend && trend.length > 1 && !compact
    readonly property bool hasBadge: badgeText !== "" && !compact
    readonly property real gaugeSize: hero ? DashMetrics.gaugeSizeHero : DashMetrics.gaugeSize
    readonly property real gaugeIconSize: hero ? Theme.iconSize : (compact ? Theme.iconSizeSmall : Theme.iconSizeMedium)
    readonly property color levelColor: {
        if (usage >= criticalUsage)
            return Theme.error;
        if (usage >= warnUsage)
            return Theme.warning;
        return accentColor;
    }

    tone: options.tone ?? ""
    pad: {
        let inset = Theme.spacingM;
        if (width < DashMetrics.gridRowUnit)
            inset = width < 2 * DashMetrics.gaugeSize ? Theme.spacingXXS : Theme.spacingXS;
        else if (!tall && valueMetrics.height + gaugeSize + Theme.spacingXS > height - 2 * Theme.spacingM)
            inset = Theme.spacingS;
        if (valueLabel === "")
            return inset;
        if (width < labelMinimum)
            return Theme.spacingXXS;
        const row = wide && !tall ? rateMinimum + Theme.iconSizeSmall + Theme.spacingXXS + Theme.spacingS : 0;
        return Math.min(inset, Math.max(0, Math.floor((width - labelMinimum - row) / 2)));
    }
    Accessible.role: Accessible.StaticText
    Accessible.name: [label, valueLabel, valueText === "–" ? I18n.tr("Not available") : valueText].filter(Boolean).join(" ")
    Accessible.description: [supportingText, badgeText ? badgeLabel + " " + (badgeText === "–" ? I18n.tr("Not available") : badgeText) : ""].filter(Boolean).join(", ")

    function syncDgopRef(wanted) {
        if (wanted === dgopRefHeld || dgopModules.length === 0)
            return;
        dgopRefHeld = wanted;
        if (wanted) {
            DgopService.addRef(dgopModules);
            return;
        }
        DgopService.removeRef(dgopModules);
    }

    onLiveChanged: syncDgopRef(live)
    Component.onCompleted: syncDgopRef(live)
    Component.onDestruction: syncDgopRef(false)

    // Erst unter der normalen Textgrösse darf die Einheit auf die zweite
    // Zeile rücken, falls das eine grössere Zahl ermöglicht.
    function rateText(text, metrics, w, h) {
        if (!text.includes(" ") || metrics.advanceWidth <= w)
            return text;
        const twoLines = Math.min(Theme.fontSizeMedium / metrics.font.pixelSize, h / (2 * metrics.height));
        return w / metrics.advanceWidth < twoLines ? text.replace(" ", "\n") : text;
    }

    TextMetrics {
        id: labelMetrics
        font: heading.font
        text: root.label
    }

    TextMetrics {
        id: badgeMetrics
        font: badgeValue.font
        text: root.badgeText
    }

    // Der Empfang und sein Verlauf dürfen nicht springen, wenn die
    // zweite Rate von B/s auf KB/s wechselt. Platz für eine lange
    // Ratenangabe einschliesslich Rundung reservieren.
    TextMetrics {
        id: rateMetrics
        font: badgeValue.font
        text: "1024.0 MB/s"
    }

    TextMetrics {
        id: captionMetrics
        font: caption.font
        text: root.badgeLabel
    }

    TextMetrics {
        id: valueMetrics
        font: reading.font
        text: root.valueText
    }

    TextMetrics {
        id: supportMetrics
        font: support.font
        text: root.supportingText
    }

    TextMetrics {
        id: minimumMetrics
        text: root.label
        font.family: heading.font.family
        font.pixelSize: heading.minimumPixelSize
        font.weight: heading.font.weight
    }

    TextMetrics {
        id: minimumRate
        text: rateMetrics.text
        font: minimumMetrics.font
    }

    readonly property real labelMinimum: valueLabel !== "" ? Math.ceil(Math.max(minimumMetrics.width, minimumMetrics.advanceWidth)) + 2 : 0
    readonly property real rateMinimum: valueLabel !== "" ? Math.ceil(minimumRate.advanceWidth) + 3 : 0
    readonly property real labelSpace: Math.max(labelMinimum, Math.ceil(labelMetrics.advanceWidth * Theme.fontSizeSmall / heading.font.pixelSize))
    readonly property real badgeWidth: Math.ceil(valueLabel !== "" ? rateMetrics.advanceWidth : badgeMetrics.advanceWidth)
    readonly property real headerBottom: badge.below ? badge.y + badge.height : header.height
    readonly property real readingTop: (support.visible ? support.y + support.height : headerBottom) + Theme.spacingXS

    // Die zweite Rate darf den Verlauf auch bei grosser Schrift nicht
    // verdrängen. Platz für beide Zahlen und Einheiten vorab aufteilen.
    readonly property bool narrowTrend: valueLabel !== "" && trendVisible && tall && !wide
    function numberRoom(total, lineHeight, preferredTrend) {
        const reserved = Math.min(preferredTrend, Math.max(0, total - 4 * Math.ceil(lineHeight)));
        return Math.max(0, total - reserved);
    }

    readonly property real rateRoom: {
        if (!narrowTrend)
            return 0;
        const arrows = badge.stacked ? 2 * (icon.height + Theme.spacingXXS) : 0;
        const available = height - 2 * pad - header.height - 4 * Theme.spacingXS - arrows;
        return numberRoom(available, minimumMetrics.height, Math.min(height * 0.22, 52));
    }
    readonly property real uploadRoom: Math.floor(rateRoom / 2)

    // Quer bleibt der Verlauf mindestens zwei Abstände breit, soweit der
    // vollständige Wert Platz hat. Alle weitere Breite geht zuerst an ihn.
    function readingWidth(available, requested) {
        if (!wide)
            return available;
        const reserve = Theme.spacingM * 3;
        const withTrend = trendVisible && valueLabel !== "" && available >= rateMinimum + reserve;
        return Math.min(requested, withTrend ? available - reserve : available);
    }

    Item {
        id: header

        anchors.left: parent.left
        anchors.top: parent.top
        width: Math.max(0, parent.width - (root.hasBadge && !badge.below ? badge.width + Theme.spacingS : 0))
        readonly property real naturalHeight: Math.max(gauge.visible ? gauge.height : 0, Math.ceil(labelMetrics.height))
        height: root.wide && !root.tall && root.valueLabel !== "" ? root.gaugeSize : naturalHeight

        MetricGauge {
            id: gauge

            visible: parent.width >= width + Theme.spacingS + root.labelSpace
            anchors.left: parent.left
            anchors.verticalCenter: parent.verticalCenter
            width: root.gaugeSize
            height: root.gaugeSize
            usage: root.usage
            iconName: root.iconName
            iconSize: root.gaugeIconSize
            iconColor: root.accentColor
            ringColor: root.levelColor
            trackColor: Theme.withAlpha(root.contentColor, Theme.stateLayerFocus)
            discColor: root.chipColor
        }

        StyledText {
            id: heading
            anchors.fill: parent
            anchors.leftMargin: gauge.visible ? gauge.width + Theme.spacingS : direction.inHeader ? direction.width + Theme.spacingXXS : 0
            text: width < (root.valueLabel !== "" ? root.labelMinimum : root.labelSpace * 0.85) ? root.shortLabel : root.label
            font.pixelSize: root.hero ? Theme.fontSizeLarge : Theme.fontSizeMedium
            font.weight: Theme.fontWeightMedium
            color: root.contentColor
            horizontalAlignment: !gauge.visible && !root.wide ? Text.AlignHCenter : Text.AlignLeft
            wrapMode: Text.NoWrap
            fontSizeMode: Text.Fit
            minimumPixelSize: 10
            Accessible.ignored: true
        }
    }

    Item {
        id: badge
        readonly property real arrowSpace: icon.width + Theme.spacingXXS
        readonly property real naturalWidth: arrowSpace + Math.max(root.rateMinimum, root.badgeWidth)
        readonly property real minimumWidth: root.rateMinimum ? root.rateMinimum + arrowSpace : 0
        readonly property bool below: root.hasBadge && root.tall && (!root.wide || parent.width < naturalWidth + Theme.spacingS + root.labelSpace)
        readonly property bool stacked: below && width < DashMetrics.gridRowUnit && naturalWidth > width
        readonly property bool named: below && root.valueLabel === "" && root.badgeLabel !== ""
                                      && caption.width + Theme.spacingXS + Math.ceil(badgeMetrics.advanceWidth) <= width
        visible: root.hasBadge
        anchors.right: parent.right
        y: below ? header.height + Theme.spacingXS : 0
        readonly property real headingSpace: root.valueLabel !== "" && root.wide ? Math.max(root.labelSpace, root.labelMinimum + arrowSpace) : root.labelSpace
        width: below ? parent.width : Math.min(naturalWidth, Math.max(parent.width / 2, minimumWidth, parent.width - headingSpace - Theme.spacingS))
        readonly property real linesHeight: Math.ceil(badgeMetrics.height) * (stacked && (root.valueLabel !== "" || root.badgeText.includes(" ")) ? 2 : 1)
        height: !below ? header.height : (root.narrowTrend ? Math.min(linesHeight, root.uploadRoom) : linesHeight) + (stacked ? icon.height + Theme.spacingXXS : 0)

        AlpeIcon {
            id: icon
            visible: !badge.named
            anchors.left: parent.left
            anchors.leftMargin: badge.stacked ? (parent.width - width) / 2 : 0
            y: badge.stacked ? 0 : (parent.height - height) / 2
            name: root.badgeIcon
            size: Theme.iconSizeSmall
            color: root.mutedColor
        }

        StyledText {
            id: caption
            visible: badge.named
            width: Math.ceil(captionMetrics.advanceWidth)
            height: parent.height
            text: root.badgeLabel
            font.pixelSize: Theme.fontSizeMedium
            color: root.mutedColor
            wrapMode: Text.NoWrap
            Accessible.ignored: true
        }

        StyledText {
            id: badgeValue
            anchors.fill: parent
            anchors.leftMargin: badge.stacked ? 0 : badge.named ? caption.width + Theme.spacingXS : icon.width + Theme.spacingXXS
            anchors.topMargin: badge.stacked ? icon.height + Theme.spacingXXS : 0
            text: root.rateText(root.badgeText, badgeMetrics, width, height)
            horizontalAlignment: badge.stacked ? Text.AlignHCenter : Text.AlignLeft
            font.pixelSize: Theme.fontSizeMedium
            font.weight: Theme.fontWeightMedium
            wrapMode: Text.NoWrap
            fontSizeMode: Text.Fit
            minimumPixelSize: 10
            color: root.contentColor
            Accessible.ignored: true
        }
    }

    StyledText {
        id: support
        anchors.left: parent.left
        anchors.right: parent.right
        y: root.headerBottom + Theme.spacingXS
        text: root.supportingText
        font.pixelSize: Theme.fontSizeSmall
        color: root.mutedColor
        readonly property real space: Math.max(0, parent.height - y - Theme.spacingXS - Theme.fontSizeXXLarge)
        readonly property bool twoLines: supportMetrics.advanceWidth > width && space >= 2 * Theme.fontSizeMedium
        height: Math.min(space, (twoLines ? 2 : 1) * Math.ceil(supportMetrics.height))
        wrapMode: twoLines ? Text.Wrap : Text.NoWrap
        verticalAlignment: Text.AlignTop
        fontSizeMode: Text.Fit
        minimumPixelSize: 12
        elide: Text.ElideRight
        visible: root.hero && text !== ""
        Accessible.ignored: true
    }

    // Auch ohne Platz für den Ring bleibt der Empfang vom Versand unterscheidbar.
    AlpeIcon {
        id: direction
        visible: root.valueLabel !== "" && !gauge.visible
        readonly property bool stacked: badge.stacked || (root.compact && parent.width < DashMetrics.gridRowUnit && parent.width < badge.naturalWidth)
        readonly property bool inHeader: visible && root.wide && header.width >= width + Theme.spacingXXS + root.labelMinimum
        name: root.iconName
        size: Theme.iconSizeSmall
        color: root.mutedColor
        anchors.left: parent.left
        anchors.leftMargin: stacked ? (parent.width - width) / 2 : 0
        y: inHeader ? (header.height - height) / 2 : stacked ? reading.y - reading.topInset : reading.y + (reading.height - height) / 2
    }

    StyledText {
        id: reading
        readonly property real topInset: direction.visible && direction.stacked ? direction.height + Theme.spacingXXS : 0
        readonly property real room: root.narrowTrend ? root.rateRoom - Math.min(badge.linesHeight, root.uploadRoom) : Math.max(0, parent.height - root.readingTop - topInset)

        anchors.left: parent.left
        anchors.leftMargin: direction.visible && !direction.stacked && !direction.inHeader ? direction.width + Theme.spacingXXS : 0
        anchors.bottom: parent.bottom
        readonly property real available: Math.max(0, parent.width - anchors.leftMargin)
        width: root.readingWidth(available, Math.ceil(valueMetrics.advanceWidth))
        height: Math.min(Math.ceil(valueMetrics.height) * (text.includes("\n") ? 2 : 1), room)
        text: root.rateText(root.valueText, valueMetrics, width, room)
        horizontalAlignment: !gauge.visible && !root.wide && !anchors.leftMargin ? Text.AlignHCenter : Text.AlignLeft
        wrapMode: Text.NoWrap
        fontSizeMode: Text.Fit
        minimumPixelSize: 10
        font.pixelSize: root.hero ? Theme.fontSizeDisplay : (root.compact ? DashMetrics.tileValueSizeCompact : Theme.fontSizeXXLarge)
        font.weight: Theme.fontWeightMedium
        color: root.contentColor
        Accessible.ignored: true
    }

    // Das Diagramm bekommt nur den freien Rest. Die Höhe darf beim Wechsel
    // zwischen beiden Anordnungen nie von der eigenen y-Position abhängen.
    AlpeSparkline {
        readonly property real topEdge: root.readingTop + Theme.spacingXS
        anchors.right: parent.right
        anchors.rightMargin: root.wide ? 0 : -root.pad
        width: root.wide ? Math.max(0, parent.width - reading.anchors.leftMargin - reading.width - Theme.spacingM) : parent.width + 2 * root.pad
        y: root.wide ? parent.height + root.pad - height : topEdge
        height: Math.max(0, root.wide ? Math.min(root.height * DashMetrics.tileTrendRatio, parent.height + root.pad - topEdge) : reading.y - reading.topInset - Theme.spacingXS - topEdge)
        visible: root.trendVisible && width >= Theme.spacingM * 2 && height >= insetBottom + Theme.spacingS
        values: root.trend
        secondaryValues: root.secondaryTrend
        maximum: root.trendMaximum
        insetBottom: root.wide ? root.pad : lineWidth
        lineColor: root.accentColor
        secondaryLineColor: root.tinted ? root.mutedColor : Theme.tertiary
        lineWidth: Theme.outlineWidthFocused
        fillOpacity: DashMetrics.tileTrendFillAlpha
    }
}
