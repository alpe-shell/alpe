pragma Singleton

import QtQuick
import Quickshell
import qs.Common
import qs.Alpe.Common as Alpe
import "../../Alpe/Common/Contrast.js" as Contrast

Singleton {
    readonly property real segmentInnerRadius: Theme.innerRadius("s")
    readonly property real segmentPressedInnerRadius: Theme.innerRadius("xs")
    readonly property real segmentGap: Theme.groupedListGap
    // Referenz 0.19 S. 24: getrennte Kapseln mit deutlicher Fuge.
    readonly property real pillGap: Theme.spacingS
    readonly property real bareGap: Theme.spacingXXS
    readonly property real iconSlot: Theme.iconSizeSmall + Theme.spacingXXS
    readonly property real indicatorDot: Theme.spacingS - Theme.spacingXXS
    readonly property real badgeSize: Theme.spacingS
    readonly property real badgeInset: Theme.spacingXS
    readonly property real mediaControlSize: Theme.iconSizeMedium
    readonly property real menuRowHeight: Alpe.Style.menuRowHeight
    readonly property real menuPadding: Alpe.Style.menuPadding
    readonly property real menuItemRadius: Theme.cornerRadiusS
    readonly property real popoutRowHeight: Math.max(Theme.listItemHeight + Theme.densityStepM, Theme.buttonHeightS + Theme.spacingXS)
    readonly property real popoutRowTwoLineHeight: Theme.listItemTwoLineHeight + Theme.densityStepM
    readonly property var elevationLevel: Theme.elevationLevel2

    // Freie Enden einer Leistenkapsel sind immer halbkreisförmig: Radius = halbe
    // gerenderte Dicke, unabhängig von Rundungsstärke, festem Radius, Stil
    // «klassisch» und Leistendicke. Nur der ausdrücklich gewählte Stil «flat»
    // behält kleine Ecken.
    function pillRadius(thickness, style) {
        if (style === "flat")
            return Math.min(segmentInnerRadius, thickness / 2);
        return Math.max(0, thickness / 2);
    }

    function cornerRadius(thickness, style, joined, pressProgress) {
        const resting = joined ? Math.min(segmentInnerRadius, thickness / 2) : pillRadius(thickness, style);
        // Beim Drücken verformen sich nur Fugen und «flat»; freie Kapselenden bleiben rund.
        if (!Theme.shapeMorph || (!joined && style !== "flat"))
            return resting;
        const pressed = Math.min(resting, segmentPressedInnerRadius);
        return Math.max(0, resting + (pressed - resting) * Math.max(0, Math.min(1, pressProgress)));
    }

    function widgetStyle(barConfig) {
        return barConfig?.widgetStyle ?? "pills";
    }

    // workspace indicator extents as fractions of the widget thickness: along the bar (compact/active) and across it (slim/activeSlim)
    readonly property var indicatorRatios: ({
            "pills": {
                "compact": 0.7,
                "active": 1.05,
                "slim": 0.5,
                "activeSlim": 0.5
            },
            "dots": {
                "compact": 0.5,
                "active": 0.6,
                "slim": 0.5,
                "activeSlim": 0.6
            },
            "lines": {
                "compact": 0.7,
                "active": 1.6,
                "slim": 0.12,
                "activeSlim": 0.2
            },
            "cards": {
                "compact": 0.75,
                "active": 0.9,
                "slim": 0.5,
                "activeSlim": 0.6
            }
        })

    readonly property real indicatorCompactScale: 0.7
    readonly property real indicatorLabelRatio: 0.65
    readonly property real indicatorLabelScale: 1.3
    readonly property real indicatorLabelMin: Math.round(Theme.fontSizeSmall * 0.75)

    function indicatorRatio(style, key, compact) {
        return (indicatorRatios[style] ?? indicatorRatios.pills)[key] * (compact ? indicatorCompactScale : 1);
    }

    // roundness 0..100 is the corner as a share of the half thickness; below 0 follows the theme
    function indicatorRadius(style, thickness, roundness) {
        if (roundness >= 0)
            return thickness / 2 * Math.min(100, roundness) / 100;
        if (style === "cards")
            return Math.min(Theme.cornerRadiusXS, thickness / 2);
        return -1;
    }

    // islandBandFit is the inverse of compactFaceThickness; both read these.
    readonly property real islandFaceBloomSmall: 2
    readonly property real islandFaceBloomLarge: 4
    readonly property real islandLargeFaceCompact: 40
    readonly property real islandMinFace: 16
    readonly property real islandMinBandFace: 20

    function gothRadius(barConfig) {
        if (barConfig?.gothCornerRadiusOverride ?? false)
            return Math.max(0, barConfig.gothCornerRadiusValue ?? SettingsData.barConfigDefault("gothCornerRadiusValue"));
        return Theme.windowRadius;
    }

    // Referenz 0.19 S. 24/25: Die Kapseln der Leiste bleiben auch über hellem Himmel dunkel. Im Hellmodus tragen sie
    // deshalb die dunkle Gegenfläche des Themes, solange keine eigene Kapsel- oder Kartenfarbe gewählt ist; die Tinte
    // richtet sich über surfaceLayers nach dieser Fläche.
    readonly property bool darkPillsInLight: Theme.isLightMode && (SettingsData.widgetBackgroundColor ?? "default") === "default" && (SettingsData.cardSurfaceColor ?? "default") === "default"

    function widgetFill(barConfig) {
        const transparency = SettingsData.barWidgetTransparency(barConfig);
        if (darkPillsInLight)
            return Theme.withAlpha(Theme.inverseSurface, transparency);
        return Theme.widgetBackgroundHasAlpha ? Theme.blendAlpha(Theme.widgetBaseBackgroundColor, transparency) : Theme.withAlpha(Theme.widgetBaseBackgroundColor, transparency);
    }

    // Pro Kapsel entscheiden. Zwei Leisten können dieselbe Palette, aber
    // unterschiedliche Flächen, Deckungen und Bildschirme haben.
    function surfaceLayers(config, host, screen, fill, dock) {
        const mode = SettingsData.widgetBackgroundColor ?? "default";
        const cardRole = mode === "default" ? SettingsData.cardSurfaceColor : mode;
        const barRole = config?.surfaceColor ?? "default";
        const hostRole = dock || barRole === "default" ? SettingsData.hostSurfaceColor : barRole;
        const special = role => role === "inverseSurface" || role === "custom";
        const base = host?._bgColor ?? host?.surfaceColor ?? Theme.withAlpha(dock ? Theme.hostSurface : SettingsData.barSurfaceColor(config), SettingsData.barTransparency(config));
        // Das Dock bleibt im Hellmodus dunkel (DockBody.darkMaterial); seine Tinte richtet sich dann nach der Fläche.
        const darkDock = !!dock && Theme.isLightMode && (host?.darkMaterial ?? false);
        // Dunkle Kapseln im Hellmodus (widgetFill): die Tinte richtet sich nach der gerenderten Kapsel.
        const darkPills = Theme.isLightMode && mode === "default" && (SettingsData.cardSurfaceColor ?? "default") === "default";
        const adjust = (fill.a > 0 && (special(cardRole) || darkPills)) || (fill.a < 1 && base.a > 0 && (special(hostRole) || darkDock));
        const alpha = fill.a + base.a * (1 - fill.a);
        const path = alpha < 1 ? SessionData.getMonitorWallpaper(screen?.name ?? "") : "";
        // Nur eine explizite Vollfarbe ist als Unterlage bekannt. Keine Bildabfrage.
        const solid = /^#[0-9a-f]{6}$/i.test(path) ? Qt.color(path) : null;
        return {fill, base, solid, adjust, opaque: alpha >= 1, darkDock: darkDock && !host?.usesConnectedFrameChrome};
    }

    function composite(layers, underlay) {
        const host = Contrast.mix(underlay, layers.base, layers.base.a);
        return Contrast.mix(host, layers.fill, layers.fill.a);
    }

    function surfaceInk(layers, normal, target = 4.5, semantic = false, inner = null) {
        if (!layers.adjust)
            return normal;
        const onLayer = underlay => {
            const card = composite(layers, underlay);
            return inner ? Contrast.mix(card, inner, inner.a) : card;
        };
        const visible = ground => normal.a < 1 ? Contrast.mix(ground, normal, normal.a) : normal;
        if (!layers.opaque && !layers.solid) {
            // Bei unbekannter Unterlage sind die Extremwerte der möglichen
            // Flächen durch den Auftrag auf Schwarz und Weiss begrenzt.
            const low = onLayer(Theme.contrastDark);
            const high = onLayer(Theme.contrastLight);
            if ((Contrast.relativeLuminance(normal) <= Contrast.relativeLuminance(low) && Contrast.ratio(visible(low), low) >= target)
                    || (Contrast.relativeLuminance(normal) >= Contrast.relativeLuminance(high) && Contrast.ratio(visible(high), high) >= target))
                return normal;
            return Contrast.ratio(Theme.contrastDark, low) > Contrast.ratio(Theme.contrastLight, high) ? Theme.contrastDark : Theme.contrastLight;
        }
        const ground = onLayer(layers.solid ?? Theme.surface);
        if (Contrast.ratio(visible(ground), ground) >= target)
            return normal;
        // Erst die Deckkraft anheben. Bei Zustandsfarben möglichst viel
        // vom Farbton behalten, auch wenn die Palette nur einen Ton liefert.
        const solid = Qt.rgba(normal.r, normal.g, normal.b, 1);
        if (normal.a < 1 && Contrast.ratio(solid, ground) >= target)
            return solid;
        if (semantic) {
            const edge = Contrast.ratio(Theme.contrastDark, ground) > Contrast.ratio(Theme.contrastLight, ground) ? Theme.contrastDark : Theme.contrastLight;
            // Eine Kanalstufe Spielraum für das Runden beim Mischen der
            // Kapsel mit der Leiste. Nur bereits unlesbare Töne ändern.
            const towardEdge = v => Math.max(0, Math.min(1, v + (edge.r === 0 ? -1 : 1) / 255));
            const limit = Qt.rgba(towardEdge(ground.r), towardEdge(ground.g), towardEdge(ground.b), 1);
            const tint = Contrast.subtleTint(edge, solid, limit, 1, target);
            // Nach der Rundung auf die acht Bits der Ausgabe nochmals prüfen.
            const channel = v => (edge.r === 0 ? Math.floor(v * 255) : Math.ceil(v * 255)) / 255;
            const ink = Qt.rgba(channel(tint.r), channel(tint.g), channel(tint.b), 1);
            if (Contrast.ratio(ink, ground) >= target)
                return ink;
            return edge;
        }
        return Contrast.readableOn(ground, [Theme.inverseOnSurface, Theme.surfaceText, Theme.contrastLight, Theme.contrastDark], target);
    }

    function applicationLayers(strip) {
        const context = strip.surfaceContext;
        const config = context.config;
        const dock = context.kind === "dock";
        const fill = dock || config?.noBackground ? Theme.withAlpha(Theme.cardSurface, 0) : widgetFill(config);
        return surfaceLayers(config, context.host, context.screen, strip.pillFill ?? fill, dock);
    }

    function applicationFallbackSurface(layers) {
        const normal = Theme.surfaceLight;
        if (!layers.darkDock || layers.opaque || layers.solid)
            return normal;
        // Über einem hellen Foto kann die helle Kachel selbst für weisse Buchstaben
        // zu hell sein. Nur dann bei gleicher Deckkraft dunkel tönen. Etwas Spielraum
        // für die Rundung der beiden Schichten auf acht Bit lassen.
        const high = composite(layers, Theme.contrastLight);
        const tile = Contrast.mix(high, normal, normal.a);
        return Contrast.ratio(Theme.contrastLight, tile) >= 4.6 ? normal : Theme.withAlpha(Theme.contrastDark, normal.a);
    }

    // Beim Anheben bleibt die Tinte gleich, solange dieselbe Fläche hinter
    // dem ganzen Zeichen liegt. Am Rand beide bekannten Unterlagen prüfen.
    function raisedInk(layers, screen, normal) {
        const path = SessionData.getMonitorWallpaper(screen?.name ?? "");
        if (!/^#[0-9a-f]{6}$/i.test(path))
            return normal;
        const outside = Qt.color(path);
        return Contrast.readableOnAll([composite(layers, outside), outside],
            [normal, Theme.inverseOnSurface, Theme.surfaceText, Theme.contrastLight, Theme.contrastDark], 3);
    }

    function compactFaceThickness(compact) {
        return compact + (compact < islandLargeFaceCompact ? islandFaceBloomSmall : islandFaceBloomLarge);
    }

    function islandBandFit(bandThickness, gap) {
        const fittedGap = Math.max(1, Math.min(gap, Math.floor((bandThickness - islandMinBandFace) / 2)));
        const face = Math.max(islandMinFace, Math.round(bandThickness) - fittedGap * 2);
        const large = face - islandFaceBloomLarge;
        return {
            "gap": fittedGap,
            "compact": large >= islandLargeFaceCompact ? large : Math.min(islandLargeFaceCompact - 1, face - islandFaceBloomSmall)
        };
    }
}
