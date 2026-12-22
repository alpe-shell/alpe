import QtQuick
import qs.Common
import qs.Alpe.Widgets

SettingsRow {
    id: root

    property string text: ""
    property string description: ""
    property color descriptionColor: Theme.surfaceVariantText
    property bool checked: false
    property bool toggling: false
    property alias accessory: accessorySlot.data

    signal toggled(bool checked)

    title: text
    subtitle: description
    subtitleColor: descriptionColor
    clickable: true
    allowWideSubtitle: true
    resetKeys: []
    Accessible.role: Accessible.CheckBox
    Accessible.checkable: true
    Accessible.checked: checked
    // Alpe: Umschalten über die Bedienungshilfen läuft über den geprüften Zugangsweg (siehe SettingsRow).
    Accessible.onToggleAction: root.accessibleActivate()
    onClicked: {
        if (!enabled || toggling)
            return;
        toggled(!checked);
    }

    Row {
        id: accessorySlot
        spacing: Theme.spacingS
        visible: children.length > 0
        anchors.verticalCenter: parent.verticalCenter
    }

    // Alpe: Der Schalter nimmt keinen eigenen Fokus. Ein Klick darauf fokussiert die Zeile, damit Leertaste
    // und Eingabe immer der Regel der Zeile folgen (siehe SettingsRow). Ein Klick zählt nur, wenn der
    // Zeiger beim Loslassen noch über dem Schalter liegt.
    property point _togglePointer: Qt.point(NaN, NaN)
    // Innerer Knopf des Schalters (StyledButton); bewusst ohne Typ, AlpeToggle reicht ihn als Item heraus.
    readonly property var _toggleInput: toggleControl.focusTarget

    AlpeToggle {
        id: toggleControl
        anchors.verticalCenter: parent.verticalCenter
        hideText: true
        text: root.text
        description: root.description
        activeFocusOnTab: false
        Accessible.ignored: true
        checked: root.checked
        enabled: root.enabled
        toggling: root.toggling
        Component.onCompleted: focusTarget.focusPolicy = Qt.NoFocus
        onToggled: value => {
            const pointer = Qt.point(root._togglePointer.x, root._togglePointer.y);
            root._togglePointer = Qt.point(NaN, NaN);
            if (!root.pointerStillOver(root._toggleInput, pointer))
                return;
            if (root.activationGuard && root.activationGuard("zeiger") !== true)
                return;
            root.activationSource = "zeiger";
            try {
                root.toggled(value);
            } finally {
                root.activationSource = "";
            }
        }
    }

    Connections {
        target: root._toggleInput
        function onPressedChanged() {
            const input = root._toggleInput;
            if (!input.pressed)
                return;
            root._togglePointer = input.mapToItem(null, input.pressX, input.pressY);
            root.forceActiveFocus(Qt.MouseFocusReason);
        }
        function onPressXChanged() {
            const input = root._toggleInput;
            if (input.pressed)
                root._togglePointer = input.mapToItem(null, input.pressX, input.pressY);
        }
        function onPressYChanged() {
            const input = root._toggleInput;
            if (input.pressed)
                root._togglePointer = input.mapToItem(null, input.pressX, input.pressY);
        }
    }
}
