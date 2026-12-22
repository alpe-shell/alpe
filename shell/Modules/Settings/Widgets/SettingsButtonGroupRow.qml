import QtQuick
import qs.Alpe.Widgets

SettingsRow {
    id: root

    property string text: ""
    property string description: ""
    property alias model: buttonGroup.model
    property alias currentIndex: buttonGroup.currentIndex
    property alias initialSelection: buttonGroup.initialSelection
    property alias currentSelection: buttonGroup.currentSelection
    property alias selectionMode: buttonGroup.selectionMode
    property alias buttonHeight: buttonGroup.buttonHeight
    property alias minButtonWidth: buttonGroup.minButtonWidth
    property alias buttonPadding: buttonGroup.buttonPadding
    property alias checkIconSize: buttonGroup.checkIconSize
    property alias textSize: buttonGroup.textSize
    property alias checkEnabled: buttonGroup.checkEnabled

    readonly property bool compact: width - buttonGroup.naturalWidth - SettingsMetrics.rowPaddingH * 2 - SettingsMetrics.rowContentSpacing < SettingsMetrics.buttonGroupCompactThreshold

    // `values` is index-aligned with `model`.
    property var values: []
    property var value: undefined
    property var fallbackValue: undefined

    signal selectionChanged(int index, bool selected)
    signal valueSelected(var value)

    function indexOfValue(value) {
        const index = values.indexOf(value);
        return index >= 0 ? index : Math.max(0, values.indexOf(fallbackValue));
    }

    title: text
    subtitle: description

    Item {
        id: trailingHost
        width: root.compact ? 0 : buttonGroup.width
        height: root.compact ? 0 : buttonGroup.height
        visible: !root.compact
        anchors.verticalCenter: parent.verticalCenter
    }

    body: Item {
        id: bodyHost
        width: parent.width
        height: buttonGroup.height
        visible: root.compact
    }

    function revealPointerChoice(item) {
        if (item && item === root.activeItem && item.parent === buttonGroup && !root.activationVisible(item))
            root.revealForActivation(item);
    }

    function pointerChoiceReady(item, point) {
        if (!root.pointerStillOver(item, point))
            return false;
        // Ein Klick auf den sichtbaren Teil wählt schon beim ersten Mal.
        // Auch ohne Tastaturring kann der Haken die Taste nach unten schieben.
        Qt.callLater(root.revealPointerChoice, item);
        return true;
    }

    AlpeButtonGroup {
        id: buttonGroup
        arrowKeysSelect: false
        // Die Aktivierung per Tastatur kann noch bei gehaltener Maustaste eintreffen.
        segmentReady: item => item.releasePoint && !item.pointerDown ? root.pointerChoiceReady(item, item.releasePoint) : root.activationReady(item)

        // Erst der Haken kann den Umbruch auslösen. Der Fokus selbst ändert sich dabei nicht.
        function revealAfterWrap() {
            const item = root.activeItem;
            if (item?.parent === buttonGroup && (root.focusWithin || item.activeFocus) && !root.activationVisible(item))
                root.revealForActivation(item);
        }
        onHeightChanged: if (root.activeItem?.parent === buttonGroup) Qt.callLater(revealAfterWrap)
        onYChanged: if (root.activeItem?.parent === buttonGroup) Qt.callLater(revealAfterWrap)
        adaptToWidth: true
        buttonHeight: Math.max(44, Math.ceil(textSize * 1.5) + 4)
        // Beide Platzhalter bestimmen nur die Aufteilung. Beim Umhängen zwischen ihnen
        // würde Qt den Tastaturfokus verlieren, auch wenn dieselbe Taste aktiv bleibt.
        parent: root
        x: root.compact ? Math.round((root.width - width) / 2) : (root.mirrored ? root.paddingH : root.width - root.paddingH - width)
        y: root.compact ? root.height - root.paddingV - height : Math.round((root.height - height) / 2)
        selectionMode: "single"
        currentIndex: root.values.length > 0 ? root.indexOfValue(root.value) : 0
        enabled: root.enabled
        maximumWidth: root.compact ? Math.max(1, bodyHost.width) : -1
        onSelectionChanged: (index, selected) => {
            root.selectionChanged(index, selected);
            if (selected && index < root.values.length)
                root.valueSelected(root.values[index]);
        }
    }
}
