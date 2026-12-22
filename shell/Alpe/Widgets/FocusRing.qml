import QtQuick
import qs.Alpe.Common
import "../Common/Contrast.js" as Contrast

Rectangle {
    // Ein Ring innerhalb der Fläche (Rand ≥ 0) liegt auf deren Füllung. Ist die gefüllte Fläche so hell oder
    // dunkel wie die Fokusfarbe (etwa die weisse aktive Auswahl in Obsidian), nimmt der Ring die lesbare
    // Gegenfarbe; ausserhalb liegende Ringe behalten die Fokusfarbe.
    readonly property color fill: (parent as Rectangle)?.color ?? "transparent"
    readonly property bool blendsWithFill: anchors.margins >= 0 && fill.a > 0 && Contrast.ratio(Style.focusRingColor, fill) < 3

    anchors.fill: parent
    anchors.margins: -Style.focusRingOffset
    radius: Math.min(Style.fullRadius(width, height), parent.radius + Style.focusRingOffset)
    color: "transparent"
    border.width: Style.focusRingWidth
    border.color: blendsWithFill ? Contrast.readableOn(fill, [Style.surfaceText, Style.surface, Style.contrastDark, Style.contrastLight], 3) : Style.focusRingColor
    visible: parent.activeFocus
}
