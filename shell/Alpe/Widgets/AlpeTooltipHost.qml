pragma ComponentBehavior: Bound

import QtQuick
import qs.Alpe.Common

Item {
    id: root

    property var text: null
    property bool multiline: false
    property bool allowPaging: false
    property Item target: null
    property MouseArea hoverArea: null
    property string side: "bottom"
    property bool shown: false
    readonly property bool presenting: tooltipLoader?.tip?.presenting ?? false

    readonly property bool hoverAreaHovered: hoverArea ? hoverArea.containsMouse : false

    signal positioning(Item windowItem, real width, real height)

    function changePage(step) {
        const tooltip = tooltipLoader.tip;
        return shown && !!tooltip?.changePage(step);
    }

    function schedule() {
        present(Style.tooltipDelay);
    }

    function showNow() {
        present(0);
    }

    function refresh() {
        if (shown)
            showNow();
    }

    // a cancelled async incubation deletes tooltipLoader but keeps this root alive until deleteLater
    function dismiss(immediate = false) {
        tooltipLoader?.tip?.hide(immediate);
        shown = false;
    }

    function present(delay) {
        const tooltip = tooltipLoader?.tip;
        if (!tooltip || !enabled || !visible || !text || !target?.visible)
            return;
        tooltip.delay = delay;
        tooltip.show(text, target, 0, 0, side);
        shown = true;
    }

    onTextChanged: text ? refresh() : dismiss()
    onTargetChanged: target ? refresh() : dismiss()
    onHoverAreaHoveredChanged: hoverAreaHovered ? schedule() : dismiss()

    onEnabledChanged: {
        if (!enabled)
            dismiss();
    }

    onVisibleChanged: {
        if (!visible)
            dismiss();
    }

    Loader {
        id: tooltipLoader
        readonly property AlpeTooltipV2 tip: item as AlpeTooltipV2
        active: !!root.text
        sourceComponent: AlpeTooltipV2 {
            multiline: root.multiline
            allowPaging: root.allowPaging
            onPositioning: (windowItem, width, height) => root.positioning(windowItem, width, height)
        }
    }
}
