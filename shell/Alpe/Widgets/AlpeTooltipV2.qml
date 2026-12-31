import QtQuick
import QtQuick.Controls
import QtQuick.Window
import qs.Alpe.Common

Item {
    id: root

    property string text: ""
    property bool multiline: false
    property bool allowPaging: false
    property real lineLimit: 0
    property bool narrowPadding: false
    property bool breakWords: false
    property real pageHeight: 0
    property real pageOffset: 0
    // Während der Einblendung begrenzt Qt die Breite nicht immer von selbst.
    // Bei automatischem Umbruch hat die zuvor gemessene Zeilenbreite Vorrang.
    readonly property real textLimit: lineLimit || Math.min(Style.tooltipMaxWidth, Math.max(1, (sourceWindow?.width ?? tooltip.parent?.width ?? Infinity) - 2 * tooltip.margins - tooltip.leftPadding - tooltip.rightPadding))
    property alias delay: tooltip.delay
    property Item sourceItem: null
    readonly property var sourceWindow: sourceItem?.Window.window ?? null
    readonly property bool presenting: tooltip.visible

    signal positioning(Item windowItem, real width, real height)

    onSourceItemChanged: {
        if (!sourceItem)
            root.fadeOut();
    }

    function labelPageHeight(height, lines, available) {
        if (lines <= 0 || height <= 0 || available <= 0)
            return 0;
        const line = height / lines;
        return Math.min(lines, Math.floor(available / line)) * line;
    }

    // Auch bei sehr langen Gerätenamen die Schriftgrösse und den
    // Tastaturfokus der Kachel erhalten. Bild auf/ab blättert im Namen.
    function changePage(step) {
        if (!root.presenting || !root.pageHeight)
            return false;
        const height = root.pageHeight;
        const next = step > 0 ? root.pageOffset + height : (Math.ceil(root.pageOffset / height) - 1) * height;
        root.pageOffset = Math.max(0, Math.min(textContent.contentHeight - height, next));
        return true;
    }

    function show(text, item, offsetX, offsetY, preferredSide) {
        if (!item || !item.visible) {
            hide();
            return;
        }

        let windowContentItem = item.Window?.window?.contentItem;
        if (!windowContentItem) {
            let current = item;
            while (current) {
                if (current.Window?.window?.contentItem) {
                    windowContentItem = current.Window.window.contentItem;
                    break;
                }
                current = current.parent;
            }
        }
        if (!windowContentItem)
            return;

        tooltip.parent = windowContentItem;
        root.narrowPadding = false;
        root.breakWords = false;
        root.pageHeight = 0;
        root.pageOffset = 0;
        tooltip.text = text;
        // Lange Fokusbeschriftungen in flachen Fenstern dürfen die
        // freie Breite nutzen. Erst danach die Kachel in Sicht bringen.
        if (!preferredSide && root.multiline) {
            const available = Math.max(1, windowContentItem.width - tooltip.leftPadding - tooltip.rightPadding - 2 * tooltip.margins);
            root.lineLimit = Math.min(Style.tooltipMaxWidth, available);
            if (tooltip.implicitHeight + item.height + Style.spacingL + Style.spacingXL > windowContentItem.height)
                root.lineLimit = available;
            const space = windowContentItem.height - item.height - Style.spacingL - Style.spacingXS
                - tooltip.topPadding - tooltip.bottomPadding;
            if (textContent.contentHeight > space) {
                root.narrowPadding = true;
                root.lineLimit = Math.max(1, windowContentItem.width - tooltip.leftPadding - tooltip.rightPadding - 2 * tooltip.margins);
            }
            if (textContent.contentHeight > space)
                root.breakWords = true;
            if (root.allowPaging && textContent.contentHeight > space) {
                // Bei mehreren Seiten zahlt sich der Umbruch an Wortgrenzen aus.
                root.narrowPadding = false;
                root.lineLimit = available;
                root.breakWords = false;
                root.pageHeight = labelPageHeight(textContent.contentHeight, textContent.lineCount, space);
                if (!root.pageHeight) {
                    hide();
                    return;
                }
            }
            root.positioning(windowContentItem, tooltip.implicitWidth + Style.spacingL, tooltip.implicitHeight + Style.spacingL);
        } else {
            root.lineLimit = 0;
        }
        root.sourceItem = item;

        const itemPos = item.mapToItem(windowContentItem, 0, 0);
        const parentWidth = windowContentItem.width;
        const parentHeight = windowContentItem.height;
        const tooltipWidth = tooltip.implicitWidth;
        const tooltipHeight = tooltip.implicitHeight;
        const gap = Style.spacingS;

        const side = preferredSide || _determineBestSide(itemPos, item, parentWidth, parentHeight, tooltipWidth, tooltipHeight);

        let targetX = 0;
        let targetY = 0;

        switch (side) {
        case "left":
            targetX = itemPos.x - tooltipWidth - gap;
            targetY = itemPos.y + (item.height - tooltipHeight) / 2;
            break;
        case "right":
            targetX = itemPos.x + item.width + gap;
            targetY = itemPos.y + (item.height - tooltipHeight) / 2;
            break;
        case "top":
            targetX = itemPos.x + (item.width - tooltipWidth) / 2;
            targetY = itemPos.y - tooltipHeight - gap;
            break;
        case "bottom":
        default:
            targetX = itemPos.x + (item.width - tooltipWidth) / 2;
            targetY = itemPos.y + item.height + gap;
            break;
        }

        tooltip.x = Math.max(Style.spacingXS, Math.min(parentWidth - tooltipWidth - Style.spacingXS, targetX + (offsetX || 0)));
        tooltip.y = Math.max(Style.spacingXS, Math.min(parentHeight - tooltipHeight - Style.spacingXS, targetY + (offsetY || 0)));

        if (tooltip.visible) {
            root.reveal();
            return;
        }
        tooltip.open();
    }

    function _determineBestSide(itemPos, item, parentWidth, parentHeight, tooltipWidth, tooltipHeight) {
        const itemCenterX = itemPos.x + item.width / 2;
        const margin = Style.spacingL;

        const spaceLeft = itemPos.x;
        const spaceRight = parentWidth - (itemPos.x + item.width);
        const spaceTop = itemPos.y;
        const spaceBottom = parentHeight - (itemPos.y + item.height);

        if (spaceRight >= tooltipWidth + margin)
            return "right";
        if (spaceLeft >= tooltipWidth + margin)
            return "left";
        if (spaceBottom >= tooltipHeight + margin)
            return "bottom";
        if (spaceTop >= tooltipHeight + margin)
            return "top";
        if (itemCenterX > parentWidth / 2)
            return "left";
        return "right";
    }

    function hide(immediate = false) {
        if (immediate)
            tooltip.close();
        if (root.sourceItem)
            root.sourceItem = null;
        else
            root.fadeOut();
    }

    function reveal() {
        scaleMotion.retarget(1);
        fadeMotion.retarget(1);
    }

    function fadeOut() {
        if (!tooltip.visible) {
            tooltip.close();
            return;
        }
        scaleMotion.retarget(Style.tooltipEnterScale);
        fadeMotion.retarget(0);
        if (!fadeMotion.running)
            tooltip.close();
    }

    onVisibleChanged: {
        if (!visible)
            hide();
    }
    Component.onDestruction: tooltip.close()

    Connections {
        target: root.sourceItem
        function onVisibleChanged() {
            if (!root.sourceItem?.visible)
                root.hide();
        }
    }

    Connections {
        target: root.sourceWindow
        function onVisibleChanged() {
            if (!root.sourceWindow?.visible)
                root.hide();
        }
    }

    SpringMotion {
        id: scaleMotion
        value: 1
        enabled: !Style.springMotionDisabled
        stiffness: Style.springPreset("fastSpatial", Style.currentAnimationBaseDuration).stiffness
        damping: Style.springPreset("fastSpatial", Style.currentAnimationBaseDuration).damping
    }

    SpringMotion {
        id: fadeMotion
        value: 1
        enabled: !Style.springMotionDisabled
        stiffness: Style.springPreset("fastEffects", Style.currentAnimationBaseDuration).stiffness
        damping: Style.springPreset("fastEffects", Style.currentAnimationBaseDuration).damping
        onRunningChanged: {
            // Beim erneuten Öffnen setzt snapTo den noch laufenden Übergang zurück.
            if (!running && target === 0 && !root.sourceItem)
                tooltip.close();
        }
    }

    ToolTip {
        id: tooltip

        opacity: Math.max(0, Math.min(1, fadeMotion.value))
        scale: scaleMotion.value
        enter: null
        exit: null
        onAboutToShow: {
            scaleMotion.snapTo(Style.tooltipEnterScale);
            fadeMotion.snapTo(0);
            root.reveal();
        }

        implicitWidth: Math.min(textContent.implicitWidth, root.textLimit) + leftPadding + rightPadding
        leftPadding: root.narrowPadding ? Style.spacingXS : Style.spacingM
        rightPadding: leftPadding
        topPadding: Style.spacingS
        bottomPadding: Style.spacingS
        margins: Style.spacingXS
        closePolicy: Popup.NoAutoClose
        modal: false
        dim: false

        Binding {
            target: tooltip.contentItem?.parent ?? null
            property: "containmentMask"
            value: QtObject {
                function contains(position: point): bool {
                    return false;
                }
            }
        }

        background: Rectangle {
            color: Style.tooltipSurface
            radius: Style.cornerRadiusXS

            Rectangle {
                visible: root.pageHeight > 0
                readonly property real ratio: visible ? root.pageHeight / Math.max(1, textContent.contentHeight) : 0
                x: parent.width - width - Style.spacingXS
                y: tooltip.topPadding + ratio * root.pageOffset
                width: 2
                height: root.pageHeight * ratio
                radius: 1
                color: Style.tooltipText
            }
        }

        contentItem: Item {
            implicitWidth: Math.min(textContent.implicitWidth, root.textLimit)
            implicitHeight: root.pageHeight || textContent.implicitHeight
            clip: root.pageHeight > 0

            Text {
                id: textContent

                y: -root.pageOffset
                // Qt kann den Inhalt nach der Platzwahl noch verkleinern.
                // Nur die automatische Platzwahl misst vorab mit eigener Breite.
                width: root.lineLimit ? Math.min(implicitWidth, root.lineLimit) : parent.width
                text: tooltip.text
                font.pixelSize: Style.fontSizeSmall
                font.family: Style.fontFamily
                color: Style.tooltipText
                // Text aus fremder Quelle immer als reiner Text.
                textFormat: Text.PlainText
                wrapMode: !root.multiline ? Text.NoWrap : root.lineLimit && !root.breakWords ? Text.WrapAtWordBoundaryOrAnywhere : Text.WrapAnywhere
                maximumLineCount: root.multiline ? 2147483647 : 1
                elide: root.multiline ? Text.ElideNone : Text.ElideRight
                horizontalAlignment: Text.AlignHCenter
                verticalAlignment: Text.AlignVCenter
            }
        }
    }
}
