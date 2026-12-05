import QtQuick
import Quickshell.Widgets
import qs.Common
import qs.Alpe.Widgets

Item {
    id: root

    property string source: ""
    property int glyphSize: Theme.iconSizeSmall
    property bool badgeVisible: true
    // Farbe der Symbole aus der Symbolschrift; Kacheln und Zeilen geben ihre Inhaltsfarbe weiter (Auftrag vom 29.11.2026, 2.1)
    property color glyphColor: Theme.surfaceVariantText

    readonly property var sourceAsset: ({
            "flatpak": "../../assets/package-sources/flatpak.svg",
            "nix": "../../assets/package-sources/nix.svg"
        })
    // Alpe (Entscheid vom 26.11.2026): AppImage ohne fremdes Zeichen, neutrales Symbol aus der mitgelieferten
    // Symbolschrift (Material Symbols Rounded); seit dem Auftrag vom 29.11.2026 (2.1) ebenso Snap
    readonly property var sourceGlyph: ({
            "appimage": "deployed_code",
            "snap": "package_2"
        })

    readonly property string assetPath: sourceAsset[source] || ""
    readonly property string glyphName: sourceGlyph[source] || ""

    visible: badgeVisible && SettingsData.launcherShowSourceBadges && (assetPath.length > 0 || glyphName.length > 0)
    implicitWidth: glyphSize
    implicitHeight: glyphSize

    AlpeIcon {
        anchors.centerIn: parent
        visible: root.glyphName.length > 0
        name: root.glyphName
        size: root.glyphSize
        color: root.glyphColor
    }

    IconImage {
        visible: root.assetPath.length > 0
        anchors.fill: parent
        source: root.assetPath ? Qt.resolvedUrl(root.assetPath) : ""
        implicitSize: root.glyphSize * 2
        backer.sourceSize: Qt.size(root.glyphSize * 2, root.glyphSize * 2)
        smooth: true
        mipmap: true
        asynchronous: true
    }
}
