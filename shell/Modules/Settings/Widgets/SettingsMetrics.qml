pragma Singleton

import QtQuick
import Quickshell
import qs.Common
import "../../../Alpe/Common/Contrast.js" as Contrast

Singleton {
    readonly property real sidebarWidth: 336
    readonly property real compactBreakpoint: 700
    readonly property real contentMaxWidth: 920
    readonly property real paneMaxWidth: contentMaxWidth + panePadding * 2
    readonly property real mediaMaxWidth: 720
    readonly property real windowWidth: 1100
    readonly property real windowHeight: 940
    readonly property real windowMinWidth: 500
    readonly property real windowMinHeight: 400
    readonly property real formDialogWidth: 640
    readonly property real pagePaddingH: Theme.spacingXL + Theme.spacingL
    // Comfortable page padding, for sizes that must not follow density
    readonly property real basePagePaddingV: Theme.spacingXL + Theme.spacingS
    readonly property real pagePaddingV: basePagePaddingV + Theme.densityStepM
    readonly property real paneMargin: Theme.windowInset
    readonly property real panePadding: Theme.spacingXL
    // Scroll containers clip at their bounds, so pages grow by this and inset their content to let focus rings bleed
    readonly property real focusGutter: Theme.focusRingOffset + Theme.focusRingWidth
    readonly property real paneRadius: Theme.cornerRadiusL
    readonly property real pageHeaderHeight: Theme.fontSizeXXLarge + Theme.spacingXL + Theme.spacingM
    readonly property real rowPaddingH: Theme.spacingL + Theme.spacingXS + Theme.densityStepS
    readonly property real rowPaddingV: Theme.spacingL + Theme.densityStepS
    readonly property real rowMinHeight: Math.max(Theme.listItemHeight + Theme.densityStepM, Theme.buttonHeightS + Theme.spacingXS)
    readonly property real rowMinHeightTwoLine: Theme.listItemTwoLineHeight + Theme.densityStepM
    readonly property real cardGap: Theme.spacingL + Theme.densityStepS
    readonly property real rowContentSpacing: Theme.spacingL
    readonly property real heroPadding: rowPaddingV
    readonly property real heroLeadingSize: Theme.avatarSize
    readonly property real sectionLabelTopGap: Math.max(Theme.spacingXS, Theme.spacingS + Theme.densityStepS)
    readonly property real sectionLabelBottomGap: Theme.spacingM
    readonly property real navIconSize: Theme.avatarSize
    // Visuelle Referenz 0.19, S. 15: Symbole der Seitennavigation stehen frei, ohne farbige Plakette.
    readonly property bool navIconBadges: false
    // Visuelle Referenz 0.19, S. 21: Die Zeilen einer Gruppe teilen eine Fläche und sind durch feine Linien getrennt,
    // in jedem Oberflächenstil.
    readonly property bool continuousGroups: true
    readonly property real groupGap: continuousGroups ? 0 : Theme.groupedListGap
    readonly property real groupInnerRadius: continuousGroups ? 0 : Theme.groupedListInnerRadius
    // Rows share one frame in a continuous group so Layer outline never doubles up between them
    readonly property real groupEdgeWidth: continuousGroups ? 0 : Theme.layerOutlineWidth
    readonly property real groupFrameWidth: continuousGroups ? Theme.layerOutlineWidth : 0
    readonly property color groupDividerColor: Theme.withAlpha(Theme.outline, SettingsData.sectionDividerOpacity)
    readonly property real navItemMinHeight: rowMinHeight
    // Visuelle Referenz 0.19, S. 14/15: Eng verwandte Ziele der Seitennavigation teilen eine Fläche (ohne Fugen),
    // 8 px trennen die Gruppen; die Zeile misst rund 49 px und wächst mit der Schrift. Bewusst fest, unabhängig vom
    // Oberflächenstil; anders als die Seitengruppen ohne Trennlinien zwischen den Zeilen (S. 15).
    readonly property bool navContinuousGroups: true
    readonly property real navGroupGap: navContinuousGroups ? 0 : groupGap
    readonly property real navGroupInnerRadius: navContinuousGroups ? 0 : groupInnerRadius
    readonly property real navGroupEdgeWidth: navContinuousGroups ? 0 : groupEdgeWidth
    readonly property real navGroupFrameWidth: navContinuousGroups ? Theme.layerOutlineWidth : 0
    readonly property real navRowMinHeight: Math.max(Theme.minimumTouchTargetSize, Theme.minimumTouchTargetSize + Theme.densityStepS)
    readonly property real navRowPaddingV: Theme.spacingXS + Theme.spacingXXS
    readonly property real sidebarGroupGap: Theme.spacingS
    readonly property real searchBarGap: Theme.spacingM
    readonly property real avatarSize: 64
    readonly property real splitDividerHeight: Theme.iconSize
    readonly property real buttonGroupCompactThreshold: 200
    readonly property real choiceCardPreviewRatio: 10 / 16
    readonly property real positionPickerMaxWidth: 360
    readonly property real wallpaperThumbRatio: 10 / 16
    readonly property int wallpaperThumbCache: 1024
    readonly property real wallpaperHeroStackWidth: 520
    readonly property real wallpaperHeroSplit: 0.5
    readonly property real disabledOpacity: 0.38
    readonly property real highlightBlend: 0.2
    readonly property real bannerTextMinWidth: 100
    readonly property real fontMenuExtraWidth: 100
    readonly property real swatchTileMinWidth: 96
    readonly property real previewTileMinWidth: 140
    readonly property real emptyStateHeight: 100
    readonly property real noteMaxHeight: 160
    readonly property color paneColor: Theme.floatingWindowNestedSurface
    readonly property color sidebarRowColor: Theme.floatingWindowNestedSurface
    readonly property color rowColor: Theme.foregroundColor(Theme.chipSurface, true)
    readonly property color controlSurface: Theme.chipSurfaceNested
    readonly property color controlColor: Theme.foregroundColor(controlSurface, true)
    readonly property color rowHighlightColor: Theme.withAlpha(Theme.primary, highlightBlend)
    // Offene Seite der Navigation: wie die gewählte Option (Visuelle Referenz 0.19, S. 5) helle Fläche mit
    // dunkler Schrift, im Hellmodus dunkle Fläche mit heller Schrift; deutlich gegen die Nachbarzeilen.
    readonly property color selectedRowColor: Theme.inverseSurface
    readonly property color selectedRowTextColor: Contrast.readableOn(selectedRowColor,[Theme.inverseOnSurface, Theme.surface, Theme.surfaceText, Theme.contrastDark, Theme.contrastLight])
    readonly property int transitionDuration: Theme.expressiveDurations.expressiveFastSpatial
    readonly property int fadeDuration: Theme.expressiveDurations.expressiveEffects
    readonly property int exitDuration: Theme.expressiveDurations.expressiveFastEffects
    readonly property int pageSettleFrames: 2
    readonly property int pageSettleDeadline: 250
    readonly property int pageSpinnerDelay: 500
}
