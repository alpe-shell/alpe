pragma ComponentBehavior: Bound
import "../Common/fzf.js" as Fzf
import "ScrollConstants.js" as Scroll
import QtQuick
import Quickshell
import Quickshell.Wayland
import qs.Alpe.Common

FocusScope {
    id: root

    LayoutMirroring.enabled: I18n.isRtl
    LayoutMirroring.childrenInherit: true

    property string text: ""
    property string description: ""
    property string currentValue: ""
    property var options: []
    // Parallel to options: when set, currentValue and valueChanged allow sharing a label.
    property var optionValues: []
    // Schalter und Ansage lesen aus einer einzigen Zuordnung, auch wenn
    // Schlüssel und Beschriftungen nacheinander im Menü eintreffen.
    property var optionLabels: null
    // Auch bei vorübergehend leerer Liste bleiben Kennung und Anzeigename getrennt.
    property bool requireValueLabel: Array.isArray(optionValues) && optionValues.length > 0
    property bool wrapCurrentLabel: false
    readonly property bool multilineTrigger: valueUnavailable || (wrapCurrentLabel && (currentValue !== "" || emptyText !== ""))
    property var optionIcons: []
    property var optionImages: []
    property bool enableFuzzySearch: false
    property var optionIconMap: ({})
    property var optionImageMap: ({})
    property var optionColorMap: ({})
    // Handlers can fire mid-initialisation before this has a value, so rebuild from it, not from its inputs
    readonly property var optionKeys: {
        if (Array.isArray(optionValues) && (optionValues.length > 0 || requireValueLabel))
            return optionValues;
        return Array.isArray(options) ? options : [];
    }

    readonly property bool valueUnavailable: {
        if (!requireValueLabel || currentValue === "")
            return false;
        if (optionLabels)
            return !optionLabels.get(currentValue);
        const index = optionKeys.indexOf(currentValue);
        return index < 0 || !Array.isArray(options) || !options[index];
    }

    function labelOf(key) {
        if (!requireValueLabel || key === "")
            return key;
        if (optionLabels)
            return optionLabels.get(key) || I18n.tr("Unavailable");
        const index = Array.isArray(optionValues) ? optionValues.indexOf(key) : -1;
        if (index < 0 || !Array.isArray(options) || !options[index])
            return I18n.tr("Unavailable");
        return options[index];
    }

    function rebuildIconMap() {
        const icons = {};
        const images = {};
        const keys = Array.isArray(optionKeys) ? optionKeys : [];
        const iconList = Array.isArray(optionIcons) ? optionIcons : [];
        const imageList = Array.isArray(optionImages) ? optionImages : [];
        for (let i = 0; i < keys.length; i++) {
            if (iconList.length > i)
                icons[keys[i]] = iconList[i];
            if (imageList.length > i && imageList[i])
                images[keys[i]] = imageList[i];
        }
        optionIconMap = icons;
        optionImageMap = images;
    }

    onOptionKeysChanged: {
        rebuildIconMap();
        closeEmptyMenu();
    }
    onOptionIconsChanged: rebuildIconMap()
    onOptionImagesChanged: rebuildIconMap()

    property int popupWidthOffset: 0
    property int maxPopupHeight: Style.menuMaxHeight
    property bool openUpwards: false
    property int popupWidth: 0
    property bool alignPopupRight: false
    property int dropdownWidth: 200
    property bool showLabel: true
    property bool compactMode: !showLabel || (text === "" && description === "")
    property bool showTrigger: true
    property Item popupAnchorItem: null
    property Item focusReturnTarget: null
    // Fokusregel der Auslösetaste. Eigener Name: Item.focusPolicy (ab Qt 6.7) würde sonst überschattet.
    property int triggerFocusPolicy: Qt.ClickFocus
    property bool addHorizontalPadding: false
    property string emptyText: ""
    property bool usePopupTransparency: !Style.isFloatingWindow(root)
    property color backgroundColor: Style.chipSurface
    property color hoverBackgroundColor: Style._blend(backgroundColor, Style.onSurface, Style.stateLayerHover)
    property color menuBackgroundColor: usePopupTransparency ? Style.floatingSurface : Style.floatingWindowSurface
    property color normalBorderColor: Style.outlineVariant
    property color focusedBorderColor: Style.primary
    property var transientSurfaceTracker: null
    // Hyprland drops a focus grab when a whitelisted popup takes its own xdg grab
    property bool popupGrabsFocus: !(Host.hyprlandFocusGrab && transientSurfaceTracker)
    property bool downKeyOpens: true
    property bool menuBlurEnabled: true

    signal valueChanged(string value)
    signal searchFlushRequested()

    property bool menuOpen: false
    property bool menuClosing: false
    readonly property bool menuVisible: menuLoader.popup?.visible ?? false

    property string searchQuery: ""
    readonly property bool filtering: enableFuzzySearch && searchQuery.length > 0
    readonly property var fzfFinder: filtering ? createFinder() : null
    readonly property var filteredOptions: fzfFinder ? fzfFinder.find(searchQuery).map(r => r.item) : optionKeys
    property int selectedIndex: -1
    property var selectedKey: null

    onSelectedIndexChanged: selectedKey = selectedIndex >= 0 ? filteredOptions[selectedIndex] : null

    // Während der Wahl eines Programms oder Geräts kann sich das Angebot ändern.
    onFilteredOptionsChanged: {
        if (selectedIndex < 0)
            return;
        if (filteredOptions[selectedIndex] !== selectedKey) {
            const next = filteredOptions.indexOf(selectedKey);
            // Bezeichnungen und Schlüssel können in beiden Reihenfolgen eintreffen.
            // Am alten Ort darf dabei kein fremder Schlüssel markiert erscheinen.
            if (next >= 0 || !root.optionKeys.includes(selectedKey))
                selectedIndex = next;
            else
                Qt.callLater(clearMissingMatch);
        }
        if (menuOpen)
            Qt.callLater(layoutOpenMenu);
    }

    function clearMissingMatch() {
        if (selectedIndex >= 0 && !filteredOptions.includes(selectedKey))
            selectedIndex = -1;
    }

    // Der Schalter kann bereits deaktiviert sein, wenn die Schlüssel wegfallen.
    onEnabledChanged: closeEmptyMenu()

    function closeEmptyMenu() {
        if (!enabled && requireValueLabel && menuOpen && optionKeys.length === 0)
            closeDropdownMenu();
    }

    onMenuOpenChanged: {
        if (!menuOpen)
            transientSurfaceTracker?.setActive(root, false, null);
    }

    property int triggerHeight: Style.iconButtonSize
    property real triggerRadius: Style.cornerRadiusXS
    readonly property int menuItemHeight: Style.menuRowHeight
    readonly property int menuPadding: Style.menuPadding
    readonly property real menuItemRadius: Math.max(0, Style.windowRadius - menuPadding)
    readonly property int menuSpacing: Style.spacingXXS

    property bool clampMenuWidth: false

    // Auch eine vorgegebene Menübreite muss ins Fenster passen.
    readonly property int hostWidth: menuOpen || menuClosing ? Math.floor(root.QsWindow.window?.width ?? 0) : 0
    readonly property int hostHeight: menuOpen || menuClosing ? Math.floor(root.QsWindow.window?.height ?? 0) : 0

    function fitToHost(preferred, available) {
        return available > 0 ? Math.min(preferred, available) : preferred;
    }

    readonly property int menuWidth: {
        if (root.popupWidth > 0)
            return fitToHost(root.popupWidth, hostWidth);
        const fieldWidth = root.showLabel ? Math.max(1, dropdown.width + root.popupWidthOffset) : root.dropdownWidth;
        const preferred = root.clampMenuWidth || (!root.menuOpen && !root.menuVisible) ? fieldWidth : Math.max(fieldWidth, widestOptionWidth());
        return fitToHost(preferred, hostWidth);
    }

    FontMetrics {
        id: optionMetrics
        font.family: Style.fontFor("ui")
        font.pixelSize: Style.fontSizeMedium
        font.weight: Style.fontWeightMedium
    }

    function widestOptionWidth() {
        let textWidth = 0;
        for (const key of root.optionKeys)
            textWidth = Math.max(textWidth, optionMetrics.advanceWidth(root.labelOf(key)));
        let leading = 0;
        if (Object.keys(root.optionColorMap ?? {}).length > 0)
            leading += Style.iconSizeSmall + Style.spacingS;
        if (Object.keys(root.optionIconMap).length > 0 || Object.keys(root.optionImageMap).length > 0)
            leading += Style.iconSizeMedium + Style.spacingS;
        // Rechts neben dem längsten Namen etwas Platz lassen.
        return Math.ceil(textWidth + leading + Style.spacingM * 3 + root.menuPadding * 2);
    }

    readonly property int menuHeight: {
        let h = root.enableFuzzySearch ? root.triggerHeight + Style.spacingXS : 0;
        if (root.optionKeys.length === 0 && root.emptyText !== "")
            h += menuItemHeight;
        else {
            const rows = Math.min(root.filteredOptions.length, 10) * (menuItemHeight + menuSpacing);
            // Bei ausgeschöpfter Höhe hängt der Ausschnitt bereits von
            // diesem Wert ab. Dann darf er die Höhe nicht zurückbestimmen.
            const limit = fitToHost(root.maxPopupHeight, hostHeight);
            if (h + rows + menuPadding * 2 >= limit)
                return limit;
            const measured = root.wrapCurrentLabel && rows > 0 ? Math.ceil(menuLoader.popup?.measuredHeight ?? 0) : 0;
            h += Math.max(rows, measured);
        }
        return fitToHost(Math.min(root.maxPopupHeight, h + menuPadding * 2), hostHeight);
    }

    function createFinder() {
        return new Fzf.Finder(root.optionKeys, {
            "selector": key => root.labelOf(key),
            "limit": 50,
            "casing": "case-insensitive",
            "sort": true,
            "tiebreakers": [(a, b, selector) => selector(a.item).length - selector(b.item).length]
        });
    }

    function scrollMenuTo(index, mode) {
        const menu = menuLoader.popup;
        if (!menu)
            return;
        menu.scrollTo(index, mode);
    }

    // Ein Pfeiltastendruck kann der verzögerten Prüfung einer Umbenennung zuvorkommen.
    function selectNext() {
        clearMissingMatch();
        if (filteredOptions.length === 0)
            return;
        selectedIndex = (selectedIndex + 1) % filteredOptions.length;
        scrollMenuTo(selectedIndex, ListView.Contain);
    }

    function selectPrevious() {
        clearMissingMatch();
        if (filteredOptions.length === 0)
            return;
        selectedIndex = selectedIndex <= 0 ? filteredOptions.length - 1 : selectedIndex - 1;
        scrollMenuTo(selectedIndex, ListView.Contain);
    }

    function applySearch(text) {
        if (root.searchQuery === text)
            return;
        root.selectedIndex = -1;
        root.searchQuery = text;
    }

    function selectCurrent() {
        if (selectedIndex < 0 || selectedIndex >= filteredOptions.length || filteredOptions[selectedIndex] !== selectedKey)
            return;
        root.choose(selectedKey);
    }

    function confirmPress(event, action) {
        event.accepted = true;
        if (!event.isAutoRepeat)
            action();
    }

    function releaseFits(row, list, key, position) {
        if (!row.visible || !row.enabled || !list.visible || !list.enabled)
            return false;
        // Die Bedienhilfe kann den Eintrag direkt und ohne Zeiger auslösen.
        if (position === null)
            return true;
        return row.modelData === key
            && row.contains(row.mapFromItem(null, position.x, position.y))
            && list.contains(list.mapFromItem(null, position.x, position.y));
    }

    function choose(key) {
        if (!root.menuOpen)
            return;
        if (root.enableFuzzySearch)
            root.searchFlushRequested();
        if (!root.filteredOptions.includes(key) || !root.optionKeys.includes(key))
            return;
        root.currentValue = key;
        root.valueChanged(key);
        root.closeDropdownMenu();
    }

    // Die Höhe einer anderen Einstellungszeile oder der Bildlauf kann
    // den Anker verschieben, ohne dass der Schalter selbst seine Grösse
    // ändert. Nur für das offene Menü die ganze Elternkette beobachten.
    function anchorBounds() {
        if (!root.menuOpen || !root.menuVisible)
            return Qt.rect(0, 0, 0, 0);
        const item = root.popupAnchorItem || dropdown;
        let x = 0;
        let y = 0;
        for (let p = item; p; p = p.parent) {
            x += p.x;
            y += p.y;
        }
        return Qt.rect(x, y, item.width, item.height);
    }

    readonly property rect menuAnchorBounds: anchorBounds()
    onMenuAnchorBoundsChanged: if (menuVisible) Qt.callLater(followAnchor)

    function followAnchor() {
        // Der Versatz allein ändert weder die Auswahl noch den Listenausschnitt.
        if (root.menuOpen && root.menuVisible)
            positionMenuInHost();
    }

    function positionMenuInHost() {
        const menu = menuLoader.item;
        const qsWin = root.QsWindow.window;
        const anchorItem = root.popupAnchorItem || dropdown;
        if (!menu || !qsWin || !anchorItem)
            return false;

        menu.anchor.window = qsWin;
        menu.anchor.rect.x = 0;
        menu.anchor.rect.y = 0;
        menu.anchor.edges = Edges.Top | Edges.Left;
        menu.anchor.gravity = Edges.Bottom | Edges.Right;
        menu.anchor.margins.top = 0;
        menu.anchor.margins.bottom = 0;
        menu.anchor.adjustment = PopupAdjustment.None;
        menu.implicitWidth = root.hostWidth;
        menu.implicitHeight = root.hostHeight;

        const pos = root.QsWindow.itemPosition(anchorItem);
        const menuW = root.menuWidth;
        const menuH = root.menuHeight;
        const gap = Style.spacingXS;
        let alignRight = root.alignPopupRight;
        if (!alignRight && pos.x + menuW > root.hostWidth)
            alignRight = true;
        if (alignRight && pos.x + anchorItem.width - menuW < 0)
            alignRight = false;
        let x = alignRight ? pos.x + anchorItem.width - menuW : pos.x;
        let goUp = root.openUpwards;
        if (!goUp && pos.y + anchorItem.height + menuH + gap > root.hostHeight)
            goUp = true;
        if (goUp && pos.y - menuH - gap < 0)
            goUp = false;
        let y = goUp ? pos.y - menuH - gap : pos.y + anchorItem.height + gap;
        menu.menuX = Math.max(0, Math.min(root.hostWidth - menuW, x));
        menu.menuY = Math.max(0, Math.min(root.hostHeight - menuH, y));
        menu.opensUpwards = goUp;
        menu.anchor.updateAnchor();
        return true;
    }

    function layoutOpenMenu() {
        if (!root.menuOpen || !root.menuVisible || !positionMenuInHost())
            return;
        if (root.selectedIndex >= 0 && root.selectedIndex < root.filteredOptions.length)
            root.scrollMenuTo(root.selectedIndex, ListView.Contain);
    }

    onHostWidthChanged: if (menuVisible) Qt.callLater(layoutOpenMenu)
    onHostHeightChanged: if (menuVisible) Qt.callLater(layoutOpenMenu)
    onMenuWidthChanged: if (menuVisible) Qt.callLater(layoutOpenMenu)
    onDisplayHeightChanged: if (menuVisible) Qt.callLater(layoutOpenMenu)
    onMenuHeightChanged: if (menuVisible) Qt.callLater(layoutOpenMenu)

    function closeDropdownMenu() {
        if (!root.menuOpen && !root.menuVisible)
            return;
        if (root.enableFuzzySearch)
            root.searchFlushRequested();
        root.menuClosing = true;
        root.menuOpen = false;
        closeTimer.restart();
    }

    function showDropdownMenu() {
        if (root.optionKeys.length === 0)
            return;
        if (root.menuOpen)
            return;
        if (!root.QsWindow.window)
            return;

        root.menuOpen = true;
        const menu = menuLoader.popup;
        if (!menu || !positionMenuInHost()) {
            root.menuOpen = false;
            return;
        }

        closeTimer.stop();
        root.menuClosing = false;
        menu.visible = true;
        root.selectedIndex = root.filteredOptions.indexOf(root.currentValue);
        if (root.filteredOptions.length > 0)
            scrollMenuTo(root.selectedIndex >= 0 ? root.selectedIndex : 0, ListView.Beginning);
        // Die letzte mehrzeilige Zeile erhält ihre wirkliche Höhe erst
        // nach dem Positionieren in der noch unvollständigen Liste.
        if (root.wrapCurrentLabel)
            Qt.callLater(root.layoutOpenMenu);
        transientSurfaceTracker?.setActive(root, true, menu);
    }

    function openDropdownMenu() {
        if (root.menuOpen) {
            closeDropdownMenu();
            return;
        }
        showDropdownMenu();
    }

    function resetSearch() {
        const menu = menuLoader.popup;
        if (menu)
            menu.clearSearch();
        root.searchQuery = "";
        root.selectedIndex = -1;
    }

    readonly property real labelFreeWidth: Style.spacingS * 2 + contentRow.implicitWidth + Style.spacingXS + Style.iconSize
    width: !showTrigger ? 0 : (!showLabel ? labelFreeWidth : compactMode ? dropdownWidth : parent.width)
    // Für eine fehlende Wahl gibt es keinen Menüeintrag. Der Hinweis darf am Schalter umbrechen.
    readonly property int displayHeight: multilineTrigger && showLabel ? Math.max(triggerHeight, Math.ceil(triggerLabel.implicitHeight) + Style.spacingS * 2) : triggerHeight
    implicitHeight: !showTrigger ? 0 : (compactMode ? displayHeight : Math.max(displayHeight, Style.listItemHeight + Style.spacingXS, labelColumn.implicitHeight + Style.spacingM))
    activeFocusOnTab: showTrigger && enabled && triggerFocusPolicy !== Qt.NoFocus
    readonly property Item focusTarget: dropdown
    readonly property var focusTargets: showTrigger ? [dropdown] : []

    Component.onDestruction: {
        transientSurfaceTracker?.unregister(root);
        const menu = menuLoader.popup;
        if (menu && (root.menuOpen || menu.visible))
            menu.visible = false;
    }

    Connections {
        target: root.transientSurfaceTracker
        ignoreUnknownSignals: true

        function onCloseRequested() {
            root.closeDropdownMenu();
        }
    }

    Timer {
        id: closeTimer

        interval: Style.reduceMotion ? 0 : Style.expressiveDurations.expressiveEffects
        onTriggered: {
            const menu = menuLoader.popup;
            if (menu)
                menu.visible = false;
            root.menuClosing = false;
        }
    }

    Column {
        id: labelColumn

        anchors.left: parent.left
        anchors.right: dropdown.left
        anchors.verticalCenter: parent.verticalCenter
        anchors.leftMargin: root.addHorizontalPadding ? Style.spacingM : 0
        anchors.rightMargin: Style.spacingL
        spacing: Style.spacingXS
        visible: !root.compactMode && root.showTrigger

        StyledText {
            text: root.text
            font.pixelSize: Style.fontSizeMedium
            color: Style.surfaceText
            font.weight: Style.fontWeightMedium
            width: parent.width
            horizontalAlignment: Text.AlignLeft
        }

        StyledText {
            text: root.description
            font.pixelSize: Style.fontSizeSmall
            color: Style.onSurfaceVariant
            visible: root.description.length > 0
            wrapMode: Text.WordWrap
            width: parent.width
            horizontalAlignment: Text.AlignLeft
        }
    }

    StyledButton {
        id: dropdown
        focus: true
        focusPolicy: root.triggerFocusPolicy
        Accessible.ignored: root.Accessible.ignored

        Accessible.role: Accessible.ComboBox
        Accessible.name: root.Accessible.name || root.text || root.labelOf(root.currentValue)
        Accessible.description: root.Accessible.description || root.description
        onClicked: root.openDropdownMenu()
        Keys.onDownPressed: event => {
            if (!root.downKeyOpens && !(event.modifiers & Qt.AltModifier)) {
                event.accepted = false;
                return;
            }
            root.showDropdownMenu();
        }

        readonly property bool active: root.menuVisible || visualFocus

        visible: root.showTrigger
        width: root.compactMode ? parent.width : (root.popupWidth === -1 ? undefined : (root.popupWidth > 0 ? root.popupWidth : root.dropdownWidth))
        height: root.displayHeight
        anchors.right: parent.right
        anchors.rightMargin: root.addHorizontalPadding && !root.compactMode ? Style.spacingM : 0
        anchors.verticalCenter: parent.verticalCenter
        radius: root.triggerRadius
        color: {
            const lit = dropdown.hovered || root.menuVisible;
            if (!root.showLabel)
                return root.enabled && lit ? Style.withAlpha(Style.onSurface, Style.stateLayerHover) : "transparent";
            if (!root.enabled)
                return Style.onSurface_12;
            return lit ? root.hoverBackgroundColor : Style.foregroundColor(root.backgroundColor, !root.usePopupTransparency);
        }
        border.color: !root.enabled || (!root.showLabel && !visualFocus) ? "transparent" : (active || dropdown.hovered ? root.focusedBorderColor : root.normalBorderColor)
        border.width: active ? Style.outlineWidthFocused : Style.outlineWidth

        Behavior on color {
            enabled: !Style.reduceMotion && Style.currentAnimationSpeed !== Style.AnimationSpeed.None
            AlpeColorAnim {
                duration: Style.expressiveDurations.expressiveEffects
                easing.bezierCurve: Style.expressiveCurves.expressiveEffects
            }
        }

        Behavior on border.color {
            enabled: !Style.reduceMotion && Style.currentAnimationSpeed !== Style.AnimationSpeed.None
            AlpeColorAnim {
                duration: Style.expressiveDurations.expressiveEffects
                easing.bezierCurve: Style.expressiveCurves.expressiveEffects
            }
        }

        StateLayer {
            control: dropdown
            disabled: !root.enabled
            stateColor: "transparent"
            enableRipple: false
        }

        Row {
            id: contentRow

            anchors.left: parent.left
            anchors.right: expandIcon.left
            anchors.verticalCenter: parent.verticalCenter
            anchors.leftMargin: root.showLabel ? Style.spacingL : Style.spacingS
            anchors.rightMargin: root.showLabel ? Style.spacingS : Style.spacingXS
            spacing: Style.spacingS

            AlpeColorSwatch {
                id: triggerSwatch

                width: Style.iconSizeSmall
                height: Style.iconSizeSmall
                anchors.verticalCenter: parent.verticalCenter
                visible: root.optionColorMap[root.currentValue] !== undefined
                swatchColor: visible ? root.optionColorMap[root.currentValue] : "transparent"
            }

            AlpeIcon {
                id: triggerIcon

                name: root.optionIconMap[root.currentValue] ?? ""
                size: Style.iconSizeMedium
                color: root.enabled ? Style.surfaceText : Style.onSurface_38
                anchors.verticalCenter: parent.verticalCenter
                visible: name !== ""
            }

            Loader {
                id: triggerImage

                readonly property string imageValue: root.optionImageMap[root.currentValue] ?? ""

                width: Style.iconSizeMedium
                height: Style.iconSizeMedium
                anchors.verticalCenter: parent.verticalCenter
                active: imageValue !== ""
                visible: active
                sourceComponent: AppIconRenderer {
                    iconValue: triggerImage.imageValue
                    iconSize: Style.iconSizeMedium
                    fallbackText: root.labelOf(root.currentValue).charAt(0).toUpperCase()
                }
            }

            StyledText {
                id: triggerLabel
                anchors.verticalCenter: parent.verticalCenter
                visible: root.showLabel
                text: root.currentValue !== "" ? root.labelOf(root.currentValue) : root.emptyText
                font.pixelSize: Style.fontSizeMedium
                color: root.valueUnavailable ? Style.onSurfaceVariant : !root.enabled ? Style.onSurface_38 : (root.currentValue !== "" ? Style.surfaceText : Style.onSurfaceVariant)
                width: contentRow.width - (triggerSwatch.visible ? triggerSwatch.width + contentRow.spacing : 0) - (triggerIcon.visible ? triggerIcon.width + contentRow.spacing : 0) - (triggerImage.visible ? triggerImage.width + contentRow.spacing : 0)
                elide: root.multilineTrigger ? Text.ElideNone : Text.ElideRight
                wrapMode: root.multilineTrigger ? Text.Wrap : Text.NoWrap
                horizontalAlignment: Text.AlignLeft
            }
        }

        AlpeIcon {
            id: expandIcon

            name: "arrow_drop_down"
            size: Style.iconSize
            color: root.enabled ? Style.onSurfaceVariant : Style.onSurface_38
            anchors.right: parent.right
            anchors.verticalCenter: parent.verticalCenter
            anchors.rightMargin: Style.spacingS
            rotation: root.menuVisible ? 180 : 0

            Behavior on rotation {
                enabled: !Style.reduceMotion && Style.currentAnimationSpeed !== Style.AnimationSpeed.None
                AlpeAnim {
                    duration: Style.expressiveDurations.expressiveFastSpatial
                    easing.bezierCurve: Style.expressiveCurves.expressiveDefaultSpatial
                }
            }
        }
    }

    Loader {
        id: menuLoader

        active: root.menuOpen || root.menuClosing

        readonly property ChoiceMenu popup: item as ChoiceMenu
        sourceComponent: ChoiceMenu {}

        component ChoiceMenu: PopupWindow {
            id: dropdownMenu
            // Auch bei weniger als zehn Zeilen hängt die sichtbare Liste
            // selbst von der Menühöhe ab. Erst nach dem Layout übernehmen.
            readonly property real entriesHeight: listView.contentHeight
            property real measuredHeight
            Binding on measuredHeight {
                value: dropdownMenu.entriesHeight
                delayed: true
            }

            grabFocus: root.popupGrabsFocus

            property real menuX: 0
            property real menuY: 0
            property bool opensUpwards: false

            function scrollTo(index, mode) {
                if (mode === ListView.Contain) {
                    listView.revealIndex(index);
                    return;
                }
                listView.positionViewAtIndex(index, mode);
            }

            function focusInput() {
                const field = searchLoader.item as AlpeTextField;
                if (root.enableFuzzySearch && field) {
                    field.forceActiveFocus();
                    return;
                }
                menuKeyHandler.forceActiveFocus();
            }

            function clearSearch() {
                const field = searchLoader.item as AlpeTextField;
                if (!field)
                    return;
                field.text = "";
            }

            color: "transparent"
            visible: false

            onVisibleChanged: {
                if (!visible && root.menuOpen)
                    root.closeDropdownMenu();
                if (!visible && root.enabled && (root.showTrigger || root.focusReturnTarget))
                    (root.focusReturnTarget ?? dropdown).forceActiveFocus(Qt.PopupFocusReason);
                if (visible)
                    Qt.callLater(focusInput);
            }

            BackgroundEffect.blurRegion: (visible && !root.menuClosing && root.menuBlurEnabled && Style.blurLayersActive) ? menuBlurRegion : null

            Region {
                id: menuBlurRegion
                x: menuContainer.x
                y: menuContainer.y
                width: menuContainer.width
                height: menuContainer.height
                radius: Style.windowRadius
            }

            MouseArea {
                anchors.fill: parent
                z: -1
                enabled: dropdownMenu.visible
                acceptedButtons: Qt.LeftButton | Qt.RightButton | Qt.MiddleButton
                onClicked: root.closeDropdownMenu()
            }

            FocusScope {
                id: menuKeyHandler
                anchors.fill: parent
                focus: dropdownMenu.visible
                z: 0

                Keys.onPressed: event => {
                    switch (event.key) {
                    case Qt.Key_Escape:
                        root.closeDropdownMenu();
                        event.accepted = true;
                        return;
                    case Qt.Key_Down:
                        root.selectNext();
                        event.accepted = true;
                        return;
                    case Qt.Key_Up:
                        root.selectPrevious();
                        event.accepted = true;
                        return;
                    case Qt.Key_Return:
                    case Qt.Key_Enter:
                        root.confirmPress(event, root.selectCurrent);
                        return;
                    }
                }
            }

            Item {
                id: menuContainer
                x: dropdownMenu.menuX
                y: dropdownMenu.menuY
                width: root.menuWidth
                height: root.menuHeight
                z: 1

                Rectangle {
                    id: contentSurface

                    readonly property bool shown: dropdownMenu.visible && !root.menuClosing

                    anchors.fill: parent
                    LayoutMirroring.enabled: I18n.isRtl
                    LayoutMirroring.childrenInherit: true
                    color: "transparent"
                    border.color: "transparent"
                    border.width: 0
                    radius: Style.windowRadius
                    opacity: shown ? 1 : 0
                    scale: shown ? 1 : Style.popupEnterScale
                    transformOrigin: dropdownMenu.opensUpwards ? Item.Bottom : Item.Top

                    Behavior on opacity {
                        enabled: !Style.reduceMotion && Style.currentAnimationSpeed !== Style.AnimationSpeed.None
                        AlpeAnim {
                            duration: Style.expressiveDurations.expressiveEffects
                            easing.bezierCurve: Style.expressiveCurves.expressiveEffects
                        }
                    }
                    Behavior on scale {
                        enabled: !Style.reduceMotion && Style.currentAnimationSpeed !== Style.AnimationSpeed.None
                        AlpeAnim {
                            duration: Style.expressiveDurations.expressiveFastSpatial
                            easing.bezierCurve: Style.expressiveCurves.expressiveDefaultSpatial
                        }
                    }

                    MouseArea {
                        anchors.fill: parent
                        z: -1
                        acceptedButtons: Qt.AllButtons
                        onPressed: mouse => mouse.accepted = true
                        onClicked: mouse => mouse.accepted = true
                    }

                    ElevationShadow {
                        id: shadowLayer
                        anchors.fill: parent
                        z: -1
                        level: Style.elevationLevel2
                        fallbackOffset: Style.spacingXS
                        targetRadius: contentSurface.radius
                        targetColor: root.menuBackgroundColor
                        borderColor: root.normalBorderColor
                        borderWidth: Style.outlineWidth
                        shadowEnabled: Style.elevationEnabled && Style.popoutElevationEnabled
                    }

                    Column {
                        anchors.fill: parent
                        anchors.margins: root.menuPadding

                        Rectangle {
                            id: searchContainer

                            width: parent.width
                            height: root.triggerHeight
                            visible: root.enableFuzzySearch
                            radius: root.menuItemRadius
                            color: "transparent"

                            Loader {
                                id: searchLoader

                                anchors.fill: parent
                                active: root.enableFuzzySearch

                                sourceComponent: AlpeTextField {
                                    id: searchField

                                    placeholderText: I18n.tr("Search...")
                                    cornerRadius: root.menuItemRadius
                                    backgroundColor: root.backgroundColor
                                    normalBorderColor: root.normalBorderColor
                                    focusedBorderColor: root.focusedBorderColor
                                    topPadding: Style.spacingS
                                    bottomPadding: Style.spacingS
                                    Component.onCompleted: text = root.searchQuery
                                    onTextChanged: searchDebounce.restart()
                                    // Klick oder Escape können der ausstehenden Suche zuvorkommen.
                                    Connections {
                                        target: root
                                        function onSearchFlushRequested() {
                                            searchDebounce.stop();
                                            root.applySearch(searchField.text);
                                        }
                                    }
                                    // Bei sofortigem Tastendruck zuerst die Suche abschliessen.
                                    function runSelection(action) {
                                        searchDebounce.stop();
                                        root.applySearch(searchField.text);
                                        action();
                                    }

                                    function confirmSearch() {
                                        runSelection(root.selectCurrent);
                                    }

                                    Keys.onDownPressed: runSelection(root.selectNext)
                                    Keys.onUpPressed: runSelection(root.selectPrevious)
                                    Keys.onReturnPressed: event => root.confirmPress(event, searchField.confirmSearch)
                                    Keys.onEnterPressed: event => root.confirmPress(event, searchField.confirmSearch)
                                    Keys.onEscapePressed: event => {
                                        root.closeDropdownMenu();
                                        event.accepted = true;
                                    }
                                    Keys.onPressed: event => {
                                        if (!(event.modifiers & Qt.ControlModifier))
                                            return;
                                        switch (event.key) {
                                        case Qt.Key_N:
                                        case Qt.Key_J:
                                            runSelection(root.selectNext);
                                            event.accepted = true;
                                            break;
                                        case Qt.Key_P:
                                        case Qt.Key_K:
                                            runSelection(root.selectPrevious);
                                            event.accepted = true;
                                            break;
                                        }
                                    }

                                    Timer {
                                        id: searchDebounce
                                        interval: 50
                                        onTriggered: root.applySearch(searchField.text)
                                    }
                                }
                            }
                        }

                        Item {
                            width: parent.width
                            height: Style.spacingXS
                            visible: root.enableFuzzySearch
                        }

                        Item {
                            width: parent.width
                            height: root.menuItemHeight
                            visible: root.optionKeys.length === 0 && root.emptyText !== ""

                            StyledText {
                                anchors.left: parent.left
                                anchors.right: parent.right
                                anchors.leftMargin: Style.spacingM
                                anchors.rightMargin: Style.spacingM
                                anchors.verticalCenter: parent.verticalCenter
                                text: root.emptyText
                                font.pixelSize: Style.fontSizeMedium
                                color: Style.onSurfaceVariant
                                horizontalAlignment: Text.AlignLeft
                            }
                        }

                        AlpeListView {
                            id: listView

                            width: parent.width
                            height: Math.max(0, parent.height - (root.enableFuzzySearch ? searchContainer.height + Style.spacingXS : 0) - (root.optionKeys.length === 0 && root.emptyText !== "" ? root.menuItemHeight : 0))
                            clip: true
                            visible: root.optionKeys.length > 0
                            model: ScriptModel {
                                values: root.filteredOptions
                            }
                            spacing: root.menuSpacing

                            interactive: true
                            flickDeceleration: Scroll.flickDeceleration
                            maximumFlickVelocity: Scroll.maximumFlickVelocity
                            boundsBehavior: Flickable.DragAndOvershootBounds
                            boundsMovement: Flickable.FollowBoundsBehavior
                            pressDelay: 0
                            flickableDirection: Flickable.VerticalFlick

                            delegate: StyledButton {
                                id: delegateRoot

                                focusPolicy: Qt.NoFocus
                                Accessible.role: Accessible.ListItem
                                Accessible.name: root.labelOf(modelData)
                                Accessible.selected: isCurrentValue
                                property var pressKey: null
                                property var releasePoint: null

                                function clearPointer() {
                                    if (!pointer.active) {
                                        pressKey = null;
                                        releasePoint = null;
                                    }
                                }

                                PointHandler {
                                    id: pointer
                                    acceptedButtons: Qt.LeftButton
                                    onPointChanged: if (active) delegateRoot.releasePoint = point.scenePosition
                                    onActiveChanged: {
                                        if (active)
                                            delegateRoot.pressKey = delegateRoot.modelData;
                                        delegateRoot.releasePoint = point.scenePosition;
                                        if (!active)
                                            Qt.callLater(delegateRoot.clearPointer);
                                    }
                                }

                                onClicked: {
                                    const valid = root.releaseFits(delegateRoot, listView, pressKey, releasePoint);
                                    clearPointer();
                                    if (valid)
                                        root.choose(modelData);
                                }

                                required property var modelData
                                required property int index

                                HoverHandler {
                                    cursorShape: Qt.PointingHandCursor
                                }

                                property bool isSelected: root.selectedIndex === index && root.selectedKey === modelData
                                property bool isCurrentValue: root.currentValue === modelData
                                property string iconName: root.optionIconMap[modelData] ?? ""
                                property string imageValue: root.optionImageMap[modelData] ?? ""
                                property var swatchColor: root.optionColorMap[modelData]
                                readonly property color contentColor: isCurrentValue ? Style.onSelectedContainer : Style.surfaceText

                                width: ListView.view.width
                                height: root.wrapCurrentLabel ? Math.max(root.menuItemHeight, Math.ceil(optionLabel.implicitHeight) + Style.spacingS * 2) : root.menuItemHeight
                                radius: root.menuItemRadius
                                color: {
                                    if (isCurrentValue)
                                        return Style.selectedContainer;
                                    if (isSelected)
                                        return Style.withAlpha(Style.onSurface, Style.stateLayerFocus);
                                    if (delegateRoot.hovered || delegateRoot.visualFocus)
                                        return Style.withAlpha(Style.onSurface, Style.stateLayerHover);
                                    return Style.withAlpha(Style.onSurface, 0);
                                }

                                Behavior on color {
                                    enabled: !Style.reduceMotion && Style.currentAnimationSpeed !== Style.AnimationSpeed.None
                                    AlpeColorAnim {
                                        duration: Style.expressiveDurations.expressiveEffects
                                        easing.bezierCurve: Style.expressiveCurves.expressiveEffects
                                    }
                                }

                                Row {
                                    anchors.left: parent.left
                                    anchors.right: parent.right
                                    anchors.leftMargin: Style.spacingM
                                    anchors.rightMargin: Style.spacingM
                                    anchors.verticalCenter: parent.verticalCenter
                                    spacing: Style.spacingS

                                    AlpeColorSwatch {
                                        id: optionSwatch

                                        width: Style.iconSizeSmall
                                        height: Style.iconSizeSmall
                                        anchors.verticalCenter: parent.verticalCenter
                                        visible: delegateRoot.swatchColor !== undefined
                                        swatchColor: visible ? delegateRoot.swatchColor : Style.withAlpha(delegateRoot.swatchColor, 0)
                                        ringColor: delegateRoot.isCurrentValue ? Style.primary : Style.outline
                                    }

                                    AlpeIcon {
                                        id: optionIcon
                                        name: delegateRoot.iconName
                                        size: Style.menuItemIconSize
                                        color: delegateRoot.contentColor
                                        visible: name !== ""
                                    }

                                    Loader {
                                        id: optionImage

                                        width: Style.menuItemIconSize
                                        height: Style.menuItemIconSize
                                        anchors.verticalCenter: parent.verticalCenter
                                        active: delegateRoot.imageValue !== ""
                                        visible: active
                                        sourceComponent: AppIconRenderer {
                                            iconValue: delegateRoot.imageValue
                                            iconSize: Style.menuItemIconSize
                                            iconColor: delegateRoot.contentColor
                                            fallbackText: root.labelOf(delegateRoot.modelData).charAt(0).toUpperCase()
                                        }
                                    }

                                    StyledText {
                                        id: optionLabel
                                        anchors.verticalCenter: parent.verticalCenter
                                        text: root.labelOf(delegateRoot.modelData)
                                        font.pixelSize: Style.fontSizeMedium
                                        color: delegateRoot.contentColor
                                        font.weight: delegateRoot.isCurrentValue ? Style.fontWeightMedium : Style.fontWeight
                                        width: Math.max(0, parent.width - (optionSwatch.visible ? optionSwatch.width + parent.spacing : 0)
                                            - (optionIcon.visible ? optionIcon.width + parent.spacing : 0)
                                            - (optionImage.visible ? optionImage.width + parent.spacing : 0))
                                        elide: root.wrapCurrentLabel ? Text.ElideNone : Text.ElideRight
                                        wrapMode: root.wrapCurrentLabel ? Text.Wrap : Text.NoWrap
                                        horizontalAlignment: Text.AlignLeft
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
