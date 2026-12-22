import QtQuick
import qs.Alpe.Widgets
import qs.Common

SettingsRow {
    id: root

    property string text: ""
    property string description: ""
    property string currentValue: ""
    property alias options: dropdown.options
    property alias optionValues: dropdown.optionValues
    property alias optionLabels: dropdown.optionLabels
    property alias requireValueLabel: dropdown.requireValueLabel
    property alias wrapCurrentLabel: dropdown.wrapCurrentLabel
    property alias optionIcons: dropdown.optionIcons
    property alias optionImages: dropdown.optionImages
    property alias optionIconMap: dropdown.optionIconMap
    property alias optionColorMap: dropdown.optionColorMap
    property alias enableFuzzySearch: dropdown.enableFuzzySearch
    property alias popupWidthOffset: dropdown.popupWidthOffset
    property alias maxPopupHeight: dropdown.maxPopupHeight
    property alias openUpwards: dropdown.openUpwards
    property alias popupWidth: dropdown.popupWidth
    property alias alignPopupRight: dropdown.alignPopupRight
    property alias dropdownWidth: dropdown.dropdownWidth
    property alias emptyText: dropdown.emptyText
    property alias menuBlurEnabled: dropdown.menuBlurEnabled
    property alias transientSurfaceTracker: dropdown.transientSurfaceTracker
    property alias menuOpen: dropdown.menuOpen
    property bool addHorizontalPadding: true

    signal valueChanged(string value)

    function openDropdownMenu() {
        dropdown.openDropdownMenu();
    }

    function closeDropdownMenu() {
        dropdown.closeDropdownMenu();
    }

    title: text
    breakLongTitle: wrapCurrentLabel
    subtitle: description
    onCurrentValueChanged: dropdown.currentValue = currentValue

    // Denselben Schalter samt Fokus bei Grössenänderungen behalten. Brauchen
    // Programmname und Titel mehr Platz, steht der Schalter unter dem Titel.
    readonly property bool belowTitle: wrapCurrentLabel && text !== "" &&
        width - 2 * paddingH - dropdownWidth - SettingsMetrics.rowContentSpacing < Math.max(9 * Theme.fontSizeMedium, titleWidth())
    body: Item {
        id: below
        visible: root.belowTitle
        width: parent.width
        height: root.belowTitle ? dropdown.height : 0
    }

    Item {
        id: beside
        visible: !root.belowTitle
        width: root.belowTitle ? 0 : dropdown.width
        height: root.belowTitle ? 0 : dropdown.height
    }

    AlpeDropdown {
        id: dropdown
        parent: root.belowTitle ? below : beside
        downKeyOpens: false
        backgroundColor: SettingsMetrics.controlSurface
        enabled: root.enabled
        Accessible.name: root.text
        readonly property string selectedLabel: optionLabels ? (currentValue ? labelOf(currentValue) : emptyText) : currentValue && optionKeys.includes(currentValue) ? labelOf(currentValue) : ""
        readonly property string missingLabel: !optionLabels && valueUnavailable && !selectedLabel ? labelOf(currentValue) : ""
        Accessible.description: root.description + (root.description && (selectedLabel || missingLabel) ? " · " : "") + selectedLabel + missingLabel
        width: root.belowTitle ? below.width : Math.min(dropdownWidth, root.width - SettingsMetrics.rowPaddingH * 2)
        Component.onCompleted: currentValue = root.currentValue
        onValueChanged: value => root.valueChanged(value)
    }
}
