pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Templates as T
import qs.Common
import qs.Services
import qs.Alpe.Widgets

T.Control {
    id: root

    LayoutMirroring.enabled: I18n.isRtl
    LayoutMirroring.childrenInherit: true

    readonly property bool isSettingsRow: true
    property Item groupItem: root

    property string tab: ""
    property var tags: []
    property string settingKey: ""

    property string title: ""
    property bool singleLineTitle: false
    property bool breakLongTitle: false
    property bool allowWideSubtitle: false
    property string subtitle: ""
    property color subtitleColor: supportingContentColor
    property string iconName: ""
    property real leadingIconSize: iconBox ? Theme.iconSizeMedium : Theme.iconSize
    property bool iconBox: false
    property bool clickable: false
    property bool showChevron: false
    property string trailingBadge: ""
    property color trailingBadgeColor: supportingContentColor
    property bool paintBackground: _groupHost(parent) === null
    property real paddingH: SettingsMetrics.rowPaddingH
    property real paddingV: SettingsMetrics.rowPaddingV
    property color rowColor: SettingsMetrics.rowColor
    property bool active: false
    property color selectedRowColor: Theme.selectedContainer
    property color selectedContentColor: Theme.onSelectedContainer
    readonly property color contentColor: active ? selectedContentColor : Theme.surfaceText
    readonly property color supportingContentColor: active ? selectedContentColor : Theme.surfaceVariantText
    property color iconColor: active ? Theme.accentOnSelectedContainer : Theme.primary
    property color titleColor: contentColor

    property var resetStore: SettingsData
    property var resetKeys: settingKey !== "" && resetStore === SettingsData && SettingsData.hasSetting(settingKey) ? [settingKey] : []
    property bool modified: resetKeys.length > 0 && resetStore?.isDefault(resetKeys) === false
    property bool resetByKeys: true
    property bool resetInHeader: true

    default property alias trailing: trailingSlot.data
    property alias leading: leadingSlot.data
    property alias body: bodySlot.data

    readonly property bool hasBody: bodySlot.height > 0
    readonly property bool hasText: title !== "" || subtitle !== ""
    readonly property bool isHighlighted: settingKey !== "" && SettingsSearchService.highlightSection === settingKey
    property bool highlighted: isHighlighted
    property bool inGroup: _groupHost(groupItem.parent) !== null || _groupHost(groupItem.parent?.parent) !== null
    readonly property bool isFirstInGroup: _edge(true)
    readonly property bool isLastInGroup: _edge(false)
    property bool dividerBefore: inGroup && !isFirstInGroup
    property real topRadius: isFirstInGroup ? Theme.groupedListOuterRadius : SettingsMetrics.groupInnerRadius
    property real bottomRadius: isLastInGroup ? Theme.groupedListOuterRadius : SettingsMetrics.groupInnerRadius
    property real minHeight: subtitle !== "" ? SettingsMetrics.rowMinHeightTwoLine : SettingsMetrics.rowMinHeight
    // Keyboard focus on the row or any control inside it tints the row, so navigation reads without a focus ring
    readonly property Item activeItem: Window.activeFocusItem
    readonly property bool focusWithin: _contains(activeItem, true)
    readonly property real headerBand: paddingV * 2 + headerLine.height
    readonly property bool headerHovered: rowHover.hovered && (!hasBody || rowHover.point.position.y < headerBand)

    function titleWidth() {
        return Math.ceil(titleLabel.implicitWidth);
    }

    function _contains(item, keyboardOnly = false) {
        if (keyboardOnly && item?.visualFocus !== true)
            return false;
        for (let p = item; p; p = p.parent) {
            if (p === root)
                return true;
        }
        return false;
    }

    signal clicked(bool keyboard)
    signal resetRequested

    // Alpe: Gemeinsame Regel für Einstellungszeilen. Leertaste und Eingabe wirken nur auf eine sichtbare,
    // aktive Zeile, deren Bedienfläche im sichtbaren Ausschnitt liegt. Eine verdeckte oder angeschnittene
    // Zeile wird zuerst eingeblendet; erst der nächste Druck wirkt. Gehaltene Tasten wiederholen nichts.
    // Ein Mausklick zählt nur, wenn der Zeiger beim Loslassen noch über derselben Fläche liegt: Ohne
    // Zeigerbewegung kann der Inhalt unter der gedrückten Taste wegrollen. Die Aktion «Press» der
    // Bedienungshilfen bleibt unverändert. Steuerelemente in einer Zeile (etwa «Neu starten») nutzen
    // dieselbe Regel über activationReady() und pointerStillOver().
    property point _pointerScene: Qt.point(NaN, NaN)

    // Alpe: Quelle der laufenden Aktivierung, gültig während clicked (und toggled in SettingsToggleRow):
    // "tastatur", "zeiger" oder "zugang" (Aktion der Bedienungshilfen); sonst "". Aufrufer, die ein Ziel beim
    // Drücken festhalten, erkennen damit den Weg ohne Druck.
    property string activationSource: ""
    // Optional: function(source) → bool. Letzte Prüfung des Aufrufers vor jeder Aktivierung (etwa: Ziel noch
    // aktuell und eindeutig). Alles ausser true löst nichts aus.
    property var activationGuard: null

    function _activate(source, keyboard) {
        if (activationGuard && activationGuard(source) !== true)
            return false;
        activationSource = source;
        try {
            clicked(keyboard);
        } finally {
            activationSource = "";
        }
        return true;
    }

    // Zugänglicher Auslöseweg: dieselbe Prüfung wie bei der Tastatur (aktiv, sichtbar, Bedienfläche im
    // Ausschnitt). Eine verdeckte Zeile wird zuerst eingeblendet; gelingt das, wirkt die Aktion sofort, denn
    // die Bedienungshilfe nennt das Ziel eindeutig und kennt keinen Druck, der sich verschieben könnte.
    function accessibleActivate() {
        if (!clickable || !enabled || !_shown(pressSurface))
            return false;
        if (!activationVisible(pressSurface))
            revealForActivation(pressSurface);
        if (!activationVisible(pressSurface))
            return false;
        return _activate("zugang", true);
    }

    function _shown(item) {
        for (let p = item; p; p = p.parent) {
            if (!p.visible || p.opacity <= 0)
                return false;
        }
        return true;
    }

    function _scrollsVertically(f) {
        return typeof f.flick === "function" && f.horizontal !== true && f.orientation !== ListView.Horizontal;
    }

    // Bildlauf, den das Einblenden von [top, bottom] (Inhaltskoordinaten) bräuchte; wie AlpeFlickable.revealRange.
    function _revealTarget(f, top, bottom) {
        const insetTop = f.revealInsetTop ?? 0;
        const insetBottom = f.revealInsetBottom ?? 0;
        const minY = f.originY;
        const maxY = Math.max(minY, minY + f.contentHeight - f.height);
        let y = f.contentY;
        if (bottom > y + f.height - insetBottom)
            y = bottom - f.height + insetBottom;
        if (top < y + insetTop)
            y = top - insetTop;
        return Math.max(minY, Math.min(maxY, y));
    }

    // Sichtbares Band eines rollenden Vorfahren ohne die gerade gezeichneten Ausblendstreifen (wie AlpeEdgeFade).
    function _visibleBand(f) {
        let top = 0;
        let bottom = f.height;
        if (f.fadeEdges === true && f.contentHeight > f.height + 1) {
            const length = f.fadeLength ?? 0;
            const above = length > 0 ? Math.min(1, Math.max(0, (f.contentY - f.originY) / length)) : 0;
            const below = length > 0 ? Math.min(1, Math.max(0, (f.originY + f.contentHeight - f.height - f.contentY) / length)) : 0;
            top += (f.fadeTopInset ?? 0) + length * above;
            bottom -= (f.fadeBottomInset ?? 0) + length * below;
        }
        return { "top": top, "bottom": bottom };
    }

    // Wahr, wenn die Fläche in jedem rollenden Vorfahren im sichtbaren Band liegt, oder wenn ihn kein Bildlauf
    // weiter einblenden kann. Eine überhohe Fläche zählt mit ihrem oberen Teil (Titel und Bedienelement); für den
    // Rand, den die Tastaturnavigation über der Zeile lässt, bleibt unten Platz von zwei Abständen frei.
    function activationVisible(item) {
        if (!item || !item.enabled || !_shown(item))
            return false;
        for (let f = item.parent; f; f = f.parent) {
            if (!_scrollsVertically(f))
                continue;
            const band = _visibleBand(f);
            const y = item.mapToItem(f, 0, 0).y;
            const room = band.bottom - band.top;
            const need = item.height <= room ? item.height : Math.max(0, room - Theme.spacingL * 2);
            if (y >= band.top - 0.5 && y + need <= band.bottom + 0.5)
                continue;
            const top = item.mapToItem(f.contentItem, 0, 0).y;
            if (Math.abs(_revealTarget(f, top, top + item.height) - f.contentY) > 0.5)
                return false;
        }
        return true;
    }

    function revealForActivation(item) {
        for (let f = item?.parent; f; f = f.parent) {
            if (!_scrollsVertically(f))
                continue;
            const top = item.mapToItem(f.contentItem, 0, 0).y;
            const y = _revealTarget(f, top, top + item.height);
            if (Math.abs(y - f.contentY) > 0.5)
                f.contentY = y;
        }
    }

    // Für Tastatur: wahr, wenn die Fläche bedienbar zu sehen ist; sonst einblenden und nichts auslösen.
    function activationReady(item) {
        if (activationVisible(item))
            return true;
        if (item?.enabled && _shown(item))
            revealForActivation(item);
        return false;
    }

    // Direkt in der Zeile platzierte Gruppen können beim Loslassen
    // vom ursprünglichen Druckpunkt weggerollt sein.
    function directGroupReady(item) {
        if (item.releasePoint && !item.pointerDown)
            return pointerStillOver(item, item.releasePoint);
        return activationReady(item);
    }

    // Für Maus und Berührung: liegt der zuletzt gemeldete Zeigerpunkt (Szene) noch sichtbar über der Fläche?
    function pointerStillOver(item, scenePoint) {
        if (!item || isNaN(scenePoint.x) || isNaN(scenePoint.y) || !_shown(item))
            return false;
        const p = item.mapFromItem(null, scenePoint.x, scenePoint.y);
        // Auch an den Kanten muss das Ergebnis dem Treffer in Qt entsprechen.
        if (!item.contains(p))
            return false;
        for (let f = item.parent; f; f = f.parent) {
            if (!_scrollsVertically(f))
                continue;
            const q = f.mapFromItem(null, scenePoint.x, scenePoint.y);
            if (!f.contains(q))
                return false;
        }
        return true;
    }

    // Der Fokus bleibt beim Eintrag, bis Tab oder ein Pfeil den nächsten wählt.
    // Beim Blättern eine Textzeile zum Weiterlesen stehen lassen. Die erste
    // Bestätigung holt eine weggerollte Bedienfläche wie nach dem Mausrad zurück.
    function readDescription(forward) {
        if (activeItem !== root || !subtitle || !_shown(pressSurface))
            return false;
        for (let f = parent; f; f = f.parent) {
            if (_scrollsVertically(f) && _pageDescription(f, forward))
                return true;
        }
        return false;
    }

    function _pageDescription(f, forward) {
        const top = f.revealInsetTop ?? 0;
        const bottom = f.revealInsetBottom ?? 0;
        const room = f.height - top - bottom;
        if (room <= 0 || pressSurface.height <= room || f.contentHeight <= f.height)
            return false;
        const y = pressSurface.mapToItem(f.contentItem, 0, 0).y - top;
        const start = y - Theme.spacingL;
        const end = y + pressSurface.height - room;
        const step = room - Math.min(room / 3, Math.ceil(Theme.fontSizeSmall * 1.6));
        const target = Math.max(start, Math.min(end, f.contentY + (forward ? step : -step)));
        if (typeof f.stopMomentum === "function")
            f.stopMomentum();
        f.contentY = Math.max(f.originY, Math.min(f.originY + f.contentHeight - f.height, target));
        return true;
    }

    function resetFrom(button) {
        // Der Loader entfernt die Taste synchron, sobald der Standard gilt.
        // Deshalb die nächste erreichbare Taste noch vor dem Reset bestimmen.
        const next = button.visualFocus ? button.nextItemInFocusChain(true) : null;
        resetRequested();
        if (!resetButton.active && next?.visible && next.enabled && _contains(next) && Window.activeFocusItem === resetButton)
            next.forceActiveFocus(Qt.TabFocusReason);
    }

    onResetRequested: {
        if (resetByKeys)
            resetStore.resetToDefault(resetKeys);
    }

    focusPolicy: clickable ? Qt.StrongFocus : Qt.NoFocus
    Accessible.role: clickable ? Accessible.Button : Accessible.NoRole
    Accessible.name: title
    Accessible.description: subtitle
    Accessible.onPressAction: accessibleActivate()

    Keys.onPressed: event => {
        if (!clickable || !enabled)
            return;
        switch (event.key) {
        case Qt.Key_PageDown:
        case Qt.Key_PageUp:
            if ((event.modifiers & ~Qt.KeypadModifier) === Qt.NoModifier)
                event.accepted = root.readDescription(event.key === Qt.Key_PageDown);
            break;
        case Qt.Key_Space:
        case Qt.Key_Return:
        case Qt.Key_Enter:
            event.accepted = true;
            if (!event.isAutoRepeat && root.activationReady(pressSurface))
                root._activate("tastatur", true);
            break;
        }
    }

    // SettingsGroup und SettingsToggleCard stellen die Kanten an verschiedenen Trägern bereit.
    function _groupHost(item) {
        return item?.isSettingsGroupHost === true && typeof item.isEdge === "function" ? item : null;
    }

    function _edge(first) {
        const container = groupItem.parent;
        const direct = _groupHost(container);
        if (direct)
            return direct.isEdge(groupItem, first);
        const host = _groupHost(container?.parent);
        return !host || (host.isEdge(container, first) && _edgeInContainer(first));
    }

    function _edgeInContainer(first) {
        const siblings = groupItem.parent?.visibleChildren;
        if (!siblings)
            return true;
        let seen = null;
        for (let i = 0; i < siblings.length; i++) {
            const c = siblings[i];
            if (c.isSettingsRow !== true)
                continue;
            if (first)
                return c === groupItem;
            seen = c;
        }
        return seen === groupItem;
    }

    width: parent?.width ?? 0
    height: implicitHeight
    implicitHeight: paddingV * 2 + headerLine.height + (hasBody ? bodySlot.height + (headerLine.height > 0 ? Theme.spacingM : 0) : 0)

    // Als Eigenschaft statt als Kind: Ein Kind hängt Qt über die Liste `data` an die Zeile. Wird die
    // Zeile abgebaut, während ihre Erzeugung noch läuft (Seitenwechsel in den Einstellungen), findet
    // Qt `data` nicht mehr und meldet «Cannot find member data». Eine Eigenschaft braucht die Liste nicht.
    readonly property SettingsSearchRegistration searchRegistration: SettingsSearchRegistration {
        target: root
        settingKey: root.settingKey
    }

    Rectangle {
        anchors.fill: parent
        visible: root.paintBackground
        color: root.active ? root.selectedRowColor : root.highlighted ? Theme.blend(root.rowColor, Theme.primary, SettingsMetrics.highlightBlend) : root.rowColor
        border.width: root.inGroup ? SettingsMetrics.groupEdgeWidth : Theme.layerOutlineWidth
        border.color: Theme.outlineMedium

        Rectangle {
            x: root.paddingH
            width: parent.width - root.paddingH * 2
            height: Theme.dividerWidth
            visible: SettingsMetrics.continuousGroups && root.dividerBefore
            color: SettingsMetrics.groupDividerColor
        }
        topLeftRadius: root.topRadius
        topRightRadius: root.topRadius
        bottomLeftRadius: root.bottomRadius
        bottomRightRadius: root.bottomRadius
    }

    Rectangle {
        anchors.fill: parent
        visible: !root.paintBackground && (root.active || root.highlighted)
        color: root.active ? root.selectedRowColor : SettingsMetrics.rowHighlightColor
        topLeftRadius: root.topRadius
        topRightRadius: root.topRadius
        bottomLeftRadius: root.bottomRadius
        bottomRightRadius: root.bottomRadius
    }

    Rectangle {
        id: stateLayer
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        height: root.hasBody && !root.focusWithin ? root.headerBand : root.height
        visible: root.clickable || root.focusWithin
        color: root.contentColor
        opacity: !root.enabled ? 0 : (clickControl.down ? Theme.stateLayerPressed : root.focusWithin ? Theme.stateLayerFocus : (root.headerHovered ? Theme.stateLayerHover : 0))
        topLeftRadius: root.topRadius
        topRightRadius: root.topRadius
        bottomLeftRadius: height < root.height ? 0 : root.bottomRadius
        bottomRightRadius: bottomLeftRadius

        Behavior on opacity {
            enabled: Theme.currentAnimationSpeed !== SettingsData.AnimationSpeed.None
            NumberAnimation {
                duration: SettingsMetrics.fadeDuration
                easing.type: Easing.BezierSpline
                easing.bezierCurve: Theme.expressiveCurves.expressiveEffects
            }
        }
    }

    Item {
        id: pressSurface
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        height: root.hasBody ? root.headerBand : root.height

        AlpeRipple {
            id: ripple
            visible: root.clickable
            rippleColor: root.contentColor
            topLeftRadius: root.topRadius
            topRightRadius: root.topRadius
            bottomLeftRadius: root.hasBody ? 0 : root.bottomRadius
            bottomRightRadius: bottomLeftRadius
        }

        StyledButton {
            id: clickControl
            anchors.fill: parent
            enabled: root.clickable && root.enabled
            hoverEnabled: false
            focusPolicy: Qt.NoFocus
            background: null
            Accessible.ignored: true
            onPressedChanged: {
                if (pressed) {
                    root._pointerScene = mapToItem(null, pressX, pressY);
                    root.forceActiveFocus(Qt.MouseFocusReason);
                    ripple.trigger(pressX, pressY);
                }
            }
            // Nur echte Zeigerbewegungen ändern den gemerkten Punkt, nicht ein Bildlauf darunter.
            onPressXChanged: if (pressed) root._pointerScene = mapToItem(null, pressX, pressY)
            onPressYChanged: if (pressed) root._pointerScene = mapToItem(null, pressX, pressY)
            onClicked: {
                // Werte kopieren: Ein gelesener Punkt bleibt sonst mit der Eigenschaft verbunden.
                const pointer = Qt.point(root._pointerScene.x, root._pointerScene.y);
                root._pointerScene = Qt.point(NaN, NaN);
                if (root.pointerStillOver(pressSurface, pointer))
                    root._activate("zeiger", false);
            }
        }
    }

    Rectangle {
        anchors.fill: parent
        anchors.margins: Theme.focusRingWidth / 2
        topLeftRadius: Math.max(0, root.topRadius - Theme.focusRingWidth / 2)
        topRightRadius: topLeftRadius
        bottomLeftRadius: Math.max(0, root.bottomRadius - Theme.focusRingWidth / 2)
        bottomRightRadius: bottomLeftRadius
        color: "transparent"
        border.width: Theme.focusRingWidth
        border.color: Theme.focusRingColor
        visible: root.visualFocus && root.clickable
    }

    // Hover must live on the row itself: Qt skips siblings once a hover-enabled child is hovered
    HoverHandler {
        id: rowHover
        enabled: root.clickable
        cursorShape: root.headerHovered ? Qt.PointingHandCursor : Qt.ArrowCursor
    }

    Column {
        id: mainColumn
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.verticalCenter: parent.verticalCenter
        anchors.leftMargin: root.paddingH
        anchors.rightMargin: root.paddingH
        spacing: Theme.spacingM

        Item {
            id: headerLine
            visible: height > 0
            width: parent.width
            // Der Schalter gehört neben den Titel, auch wenn die Beschreibung höher als das Fenster ist.
            readonly property bool wideSubtitle: root.allowWideSubtitle && root.title !== "" && root.subtitle !== "" && textColumn.width < Theme.fontSizeSmall * 13
            readonly property real controlsHeight: Math.max(trailingArea.implicitHeight, leadingArea.visible ? leadingArea.implicitHeight : 0, resetButton.active ? resetButton.implicitHeight : 0)
            readonly property real controlOffset: wideSubtitle ? (titleLabel.height - textColumn.height) / 2 : 0
            implicitHeight: Math.max(textColumn.implicitHeight, trailingArea.implicitHeight, leadingArea.visible ? leadingArea.implicitHeight : 0)
            height: Math.max(implicitHeight, (root.hasText || trailingSlot.children.length > 0 ? root.minHeight : 0) - root.paddingV * 2)

            Row {
                id: leadingArea
                anchors.left: parent.left
                anchors.verticalCenter: parent.verticalCenter
                anchors.verticalCenterOffset: headerLine.controlOffset
                spacing: Theme.spacingL
                visible: leadingSlot.children.length > 0 || root.iconName !== ""
                opacity: root.enabled ? 1 : SettingsMetrics.disabledOpacity

                Row {
                    id: leadingSlot
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: Theme.spacingS
                    visible: children.length > 0
                }

                Rectangle {
                    id: leadingIcon
                    anchors.verticalCenter: parent.verticalCenter
                    width: root.iconBox ? SettingsMetrics.heroLeadingSize : Theme.iconSize
                    height: width
                    radius: Theme.fullRadius(width, height)
                    color: root.iconBox ? Theme.withAlpha(root.iconColor, Theme.tonalTintAlpha) : "transparent"
                    visible: root.iconName !== ""

                    AlpeIcon {
                        anchors.centerIn: parent
                        name: root.iconName
                        size: root.leadingIconSize
                        color: root.iconColor
                    }
                }
            }

            Column {
                id: textColumn
                anchors.left: leadingArea.visible ? leadingArea.right : parent.left
                anchors.leftMargin: leadingArea.visible ? Theme.spacingL : 0
                anchors.right: resetButton.active ? resetButton.left : (trailingArea.visible ? trailingArea.left : parent.right)
                anchors.rightMargin: resetButton.active || trailingArea.visible ? SettingsMetrics.rowContentSpacing : 0
                anchors.verticalCenter: parent.verticalCenter
                spacing: Theme.spacingXXS
                opacity: root.enabled ? 1 : SettingsMetrics.disabledOpacity
                visible: root.hasText

                StyledText {
                    id: titleLabel
                    width: parent.width
                    height: headerLine.wideSubtitle ? Math.max(implicitHeight, headerLine.controlsHeight) : implicitHeight
                    text: root.title
                    font.pixelSize: Theme.fontSizeMedium
                    font.weight: Theme.fontWeightMedium
                    color: root.titleColor
                    wrapMode: root.singleLineTitle ? Text.NoWrap : (root.breakLongTitle || headerLine.wideSubtitle ? Text.Wrap : Text.WordWrap)
                    elide: root.singleLineTitle ? Text.ElideRight : Text.ElideNone
                    visible: root.title !== ""
                    horizontalAlignment: Text.AlignLeft
                }

                StyledText {
                    width: headerLine.wideSubtitle ? headerLine.width - (leadingArea.visible ? leadingArea.width + Theme.spacingL : 0) : parent.width
                    text: root.subtitle
                    font.pixelSize: Theme.fontSizeSmall
                    color: root.subtitleColor
                    wrapMode: headerLine.wideSubtitle ? Text.Wrap : Text.WordWrap
                    visible: root.subtitle !== ""
                    horizontalAlignment: Text.AlignLeft
                }
            }

            Loader {
                id: resetButton
                anchors.right: trailingArea.visible ? trailingArea.left : parent.right
                anchors.rightMargin: trailingArea.visible ? Theme.spacingS : 0
                anchors.verticalCenter: parent.verticalCenter
                anchors.verticalCenterOffset: headerLine.controlOffset
                active: root.modified && root.resetInHeader
                visible: active

                sourceComponent: AlpeActionButton {
                    buttonSize: Theme.iconButtonSize
                    iconName: "restart_alt"
                    iconSize: Theme.iconSizeMedium
                    iconColor: Theme.surfaceVariantText
                    tooltipText: I18n.tr("Reset to default")
                    Accessible.name: I18n.tr("Reset to default")
                    enabled: root.enabled
                    onClicked: root.resetFrom(this)
                }
            }

            Row {
                id: trailingArea
                anchors.right: parent.right
                anchors.verticalCenter: parent.verticalCenter
                anchors.verticalCenterOffset: headerLine.controlOffset
                spacing: Theme.spacingS
                visible: trailingSlot.children.length > 0 || root.showChevron || root.trailingBadge !== ""

                Row {
                    id: trailingSlot
                    spacing: Theme.spacingS
                    anchors.verticalCenter: parent.verticalCenter
                }

                StyledText {
                    text: root.trailingBadge
                    font.pixelSize: Theme.fontSizeSmall
                    color: root.trailingBadgeColor
                    visible: root.trailingBadge !== ""
                    anchors.verticalCenter: parent.verticalCenter
                }

                AlpeIcon {
                    name: "chevron_right"
                    size: Theme.iconSize
                    color: root.supportingContentColor
                    rotation: I18n.isRtl ? 180 : 0
                    visible: root.showChevron
                    anchors.verticalCenter: parent.verticalCenter
                }
            }
        }

        Column {
            id: bodySlot
            width: parent.width
            spacing: Theme.spacingM
        }
    }
}
