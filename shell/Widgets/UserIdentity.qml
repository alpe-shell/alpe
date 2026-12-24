import QtQuick
import qs.Common
import qs.Services
import qs.Alpe.Widgets
import qs.Widgets

Item {
    id: root

    property bool live: Window.window?.visible ?? false
    property var options: ({})
    property real avatarSize: Theme.buttonHeightM
    property real textGap: Theme.spacingM
    property bool narrow: false
    property bool tall: false
    property bool stacked: false
    property color contentColor: Theme.surfaceText
    property color mutedColor: Theme.surfaceVariantText
    property color badgeColor: Theme.primaryContainer
    property color badgeContentColor: Theme.onPrimaryContainer
    property color ringColor: Theme.avatarRingColor
    // Titelgrösse und -stärke; 0 = wie bisher (XLarge gestapelt, sonst Large, mittel).
    property real titleSize: 0
    property int titleWeight: Theme.fontWeightMedium

    readonly property real avatarDiameter: Math.min(avatarSize, width, height)
    readonly property real badgeSize: Math.round(Math.max(Theme.iconSizeSmall + Theme.spacingXS, avatarDiameter / 3))
    readonly property real badgeOverhang: 0.15
    readonly property real badgeIconRatio: 0.6
    readonly property bool showHostname: options.hostname !== false && UserInfoService.hostname !== ""
    readonly property bool showCompositor: options.compositor !== false && compositorName !== ""
    readonly property bool showUptime: options.uptime !== false
    readonly property bool showBadge: options.badge !== false
    readonly property string compositorName: CompositorService.displayName
    readonly property string detailsText: [showHostname ? UserInfoService.hostname : "", showCompositor ? compositorName : ""].filter(text => text !== "").join(" · ")
    readonly property string uptimeText: {
        const prefix = I18n.tr("up", "uptime prefix, e.g. 'up 4h 2m'");
        const kurz = DgopService.shortUptime || "";
        // «up 1d 4h 25m» → «Seit 1 d 4 h 25 min» (Referenz 0.19 S. 2: «Seit 2 h 49 min»), Einheiten aus dem Katalog
        const zahl = einheit => {
            const treffer = new RegExp("(\\d+)" + einheit + "\\b").exec(kurz);
            return treffer ? Number(treffer[1]) : 0;
        };
        const teile = [];
        if (zahl("d") > 0)
            teile.push(I18n.tr("%1 d", "short uptime, days, %1 is a number", true).arg(zahl("d")));
        if (zahl("h") > 0)
            teile.push(I18n.tr("%1 h", "short uptime, hours, %1 is a number", true).arg(zahl("h")));
        if (zahl("m") > 0)
            teile.push(I18n.tr("%1 min", "short uptime, minutes, %1 is a number", true).arg(zahl("m")));
        // In der ersten Minute gibt es keine Einheit; «Seit» allein wäre ein halber Satz.
        return teile.length ? prefix + " " + teile.join(" ") : I18n.tr("just started", "uptime below one minute");
    }
    readonly property string avatarSource: PortalService.profileImageUrl
    // Kopf des Kontrollzentrums: ohne eigenes Profilbild Dohle und «alpe» (Referenz 0.19 S. 2–3).
    // Ein gesetztes Profilbild bleibt mit dem Benutzernamen sichtbar.
    property bool brandFallback: false
    readonly property bool showBrand: brandFallback && avatarSource === ""
    readonly property color brandCircleColor: Theme.surfaceContainerHighest

    Component.onCompleted: PortalService.lookForProfileImage()
    onLiveChanged: if (live)
        PortalService.lookForProfileImage()

    LayoutMirroring.enabled: I18n.isRtl
    LayoutMirroring.childrenInherit: true
    Accessible.role: Accessible.StaticText
    Accessible.name: [UserInfoService.username, detailsText, showUptime && DgopService.shortUptime !== "" ? uptimeText : ""].filter(text => text !== "").join(", ")

    Ref {
        service: DgopService
        modules: ["system"]
        active: root.live && root.showUptime
    }

    Item {
        id: avatarBox

        x: root.narrow ? (parent.width - width) / 2 : I18n.isRtl ? parent.width - width : 0
        anchors.verticalCenter: parent.verticalCenter
        width: root.avatarDiameter
        height: root.avatarDiameter

        AlpeCircularImage {
            anchors.fill: parent
            visible: !root.showBrand
            imageSource: root.avatarSource
            fallbackIcon: "material:person"
            ringWidth: Theme.avatarRingWidth
            ringColor: root.ringColor
        }

        Rectangle {
            anchors.fill: parent
            visible: root.showBrand
            radius: width / 2
            color: root.brandCircleColor

            Image {
                anchors.centerIn: parent
                width: Math.round(parent.width * 0.62)
                height: width
                sourceSize: Qt.size(Math.ceil(width * 2), Math.ceil(height * 2))
                fillMode: Image.PreserveAspectFit
                source: root.showBrand ? Brand.mark(root.brandCircleColor, false) : ""
            }
        }

        Rectangle {
            anchors.right: parent.right
            anchors.bottom: parent.bottom
            anchors.rightMargin: -root.badgeSize * root.badgeOverhang
            anchors.bottomMargin: -root.badgeSize * root.badgeOverhang
            width: root.badgeSize
            height: root.badgeSize
            radius: Theme.fullRadius(width, height)
            color: root.badgeColor
            border.width: Theme.avatarRingWidth
            border.color: root.ringColor
            visible: root.showBadge && !root.showBrand

            SystemLogo {
                anchors.centerIn: parent
                width: Math.round(parent.width * root.badgeIconRatio)
                height: width
                colorOverride: String(root.badgeContentColor)
            }
        }
    }

    Column {
        anchors.left: avatarBox.right
        anchors.leftMargin: root.textGap
        anchors.right: parent.right
        anchors.verticalCenter: parent.verticalCenter
        visible: !root.narrow
        spacing: root.stacked ? Theme.spacingXS : 0

        StyledText {
            width: parent.width
            text: root.showBrand ? Brand.name.toLowerCase() : (!root.stacked && root.showHostname ? UserInfoService.username + " @ " + UserInfoService.hostname : UserInfoService.username)
            font.pixelSize: root.titleSize > 0 ? root.titleSize : (root.stacked || root.tall ? Theme.fontSizeXLarge : Theme.fontSizeLarge)
            font.weight: root.titleWeight
            color: root.contentColor
            horizontalAlignment: Text.AlignLeft
            elide: Text.ElideRight
            maximumLineCount: 1
            Accessible.ignored: true
        }

        StyledText {
            width: parent.width
            visible: root.stacked && text !== ""
            text: root.detailsText
            font.pixelSize: Theme.fontSizeSmall
            color: root.mutedColor
            horizontalAlignment: Text.AlignLeft
            elide: Text.ElideRight
            Accessible.ignored: true
        }

        Flow {
            width: parent.width
            spacing: root.stacked ? 0 : Theme.spacingS

            Row {
                id: compositorDetails
                spacing: Theme.spacingXS
                visible: root.showCompositor && !root.stacked

                AlpeIcon {
                    anchors.verticalCenter: parent.verticalCenter
                    name: "select_window"
                    size: Theme.iconSizeSmall
                    color: root.mutedColor
                }

                StyledText {
                    anchors.verticalCenter: parent.verticalCenter
                    text: root.compositorName
                    font.pixelSize: Theme.fontSizeSmall
                    color: root.mutedColor
                    Accessible.ignored: true
                }
            }

            Row {
                readonly property real remaining: parent.width - (compositorDetails.visible ? compositorDetails.width + parent.spacing : 0)

                width: root.tall && !root.stacked ? Math.min(uptimeIcon.width + spacing + uptimeLabel.implicitWidth, parent.width) : Math.max(0, remaining)
                spacing: Theme.spacingXS
                visible: root.showUptime
                opacity: DgopService.shortUptime !== "" ? 1 : 0

                AlpeIcon {
                    id: uptimeIcon
                    anchors.verticalCenter: parent.verticalCenter
                    name: "schedule"
                    size: Theme.iconSizeSmall
                    color: root.mutedColor
                }

                StyledText {
                    id: uptimeLabel

                    anchors.verticalCenter: parent.verticalCenter
                    width: Math.max(0, parent.width - uptimeIcon.width - parent.spacing)
                    text: root.uptimeText
                    font.pixelSize: Theme.fontSizeSmall
                    color: root.mutedColor
                    wrapMode: Text.NoWrap
                    horizontalAlignment: Text.AlignLeft
                    elide: Text.ElideRight
                    Accessible.ignored: true
                }
            }
        }
    }
}
