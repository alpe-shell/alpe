import QtQuick
import qs.Common
import qs.Services
import qs.Alpe.Widgets
import "../Alpe/Common/Contrast.js" as Contrast

AlpeHeroCard {
    id: hero

    // Wortmarke mit Dohle (freigegebene Datei, Geometrie unverändert) statt der Kachel «Al» + «pe»; die Farbvariante
    // folgt der Fläche der Karte (hell #EBEEF5 oder dunkel #0E1116, je nach schwächstem Kontrast über alle Tönungen).
    // Version und Codename stehen im Abzeichen.
    brand: Brand.version
    accent: Brand.codename
    caption: Brand.name
    mark: Qt.resolvedUrl("../assets/alpe-dohle-wortmarke" + (Contrast.worstRatio(Brand.darkInk, hero.surfaces) > Contrast.worstRatio(Brand.lightInk, hero.surfaces) ? "-dunkel" : "") + ".svg")
    markAspect: 104 / 35
}
