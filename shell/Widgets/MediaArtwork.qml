pragma ComponentBehavior: Bound

import QtQuick
import Quickshell.Widgets
import qs.Common
import qs.Alpe.Widgets

Item {
    id: root

    property string artUrl: ""
    property real placeholderIconSize: Math.min(width, height) * 0.46
    property real placeholderTopInset: 0
    property real placeholderBottomInset: 0
    property real cornerRadius: Math.min(width, height) * 0.22
    readonly property real renderScale: Window.window?.devicePixelRatio ?? Screen.devicePixelRatio
    readonly property int artPixelSize: Math.max(1, Math.round(Math.max(width, height) * renderScale))

    ClippingRectangle {
        anchors.fill: parent
        radius: root.cornerRadius
        color: Theme.primaryContainer
        antialiasing: true

        AlpeIcon {
            anchors.centerIn: parent
            anchors.verticalCenterOffset: (root.placeholderTopInset - root.placeholderBottomInset) / 2
            name: "music_note"
            size: root.placeholderIconSize
            color: Theme.accentOnPrimaryContainer
            visible: artwork.status !== Image.Ready && height <= parent.height - root.placeholderTopInset - root.placeholderBottomInset
        }

        Image {
            id: artwork

            anchors.fill: parent
            source: root.visible && root.width > 0 ? root.artUrl : ""
            asynchronous: true
            retainWhileLoading: true
            cache: true
            fillMode: Image.PreserveAspectCrop
            sourceSize: Qt.size(root.artPixelSize, root.artPixelSize)
        }
    }
}
