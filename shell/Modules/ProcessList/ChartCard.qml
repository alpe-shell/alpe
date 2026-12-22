pragma ComponentBehavior: Bound

import QtQuick
import qs.Common
import qs.Services
import qs.Alpe.Widgets

Rectangle {
    id: root

    property string label: ""
    property string valueText: ""
    property string secondaryLabel: ""
    property string secondaryValueText: ""
    property var values: []
    property var secondaryValues: []
    property real maximum: 0
    property string maximumText: ""
    property int historyLength: 0
    property real chartHeight: Theme.listItemHeight * 2
    property color cardColor: Theme.surfaceContainerLow
    property bool compact: false
    readonly property real padding: compact ? 0 : Theme.spacingL

    readonly property bool hasSecondary: secondaryLabel !== ""
    readonly property int spanSeconds: Math.round((historyLength > 0 ? historyLength : DgopService.historySize) * DgopService.updateInterval / 1000)

    implicitHeight: content.implicitHeight + padding * 2
    radius: Theme.cornerRadiusL
    color: cardColor

    Column {
        id: content
        x: root.padding
        y: root.padding
        width: Math.max(0, parent.width - root.padding * 2)
        spacing: Theme.spacingS

        Item {
            width: parent.width
            id: legend
            readonly property bool paired: second.visible && first.width + Theme.spacingL + second.width > width
            readonly property real used: second.visible ? (paired ? Math.max(first.width, second.width) : first.width + Theme.spacingL + second.width) : first.width
            readonly property bool split: cap.visible && used + Theme.spacingM + cap.width > width
            height: legendRow.implicitHeight + (split ? Theme.spacingXS + cap.height : 0)

            Grid {
                id: legendRow
                columns: legend.paired ? 1 : 2
                columnSpacing: Theme.spacingL
                rowSpacing: Theme.spacingXS

                LegendItem {
                    id: first
                    availableWidth: legend.width
                    text: root.label
                    value: root.compact ? "" : root.valueText
                    swatchColor: Theme.primary
                }

                LegendItem {
                    id: second
                    availableWidth: legend.width
                    visible: root.hasSecondary
                    text: root.secondaryLabel
                    value: root.compact ? "" : root.secondaryValueText
                    swatchColor: Theme.tertiary
                    dashed: true
                }
            }

            StyledText {
                id: cap
                anchors.right: parent.right
                y: legend.split ? legendRow.height + Theme.spacingXS : Math.max(0, Math.round((legendRow.height - height) / 2))
                width: Math.min(implicitWidth, legend.width)
                elide: Text.ElideNone
                wrapMode: Text.Wrap
                visible: !root.compact && root.maximumText !== ""
                text: I18n.tr("Max %1", "chart axis maximum, %1 is a value like 12 MB/s").arg(root.maximumText)
                font.pixelSize: Theme.fontSizeSmall
                font.features: {
                    "tnum": 1
                }
                color: Theme.surfaceVariantText
            }
        }

        MetricChart {
            width: parent.width
            height: root.chartHeight
            values: root.values
            secondaryValues: root.hasSecondary ? root.secondaryValues : []
            maximum: root.maximum
            historyLength: root.historyLength
        }

        Item {
            width: parent.width
            height: axisStart.implicitHeight
            visible: !root.compact

            StyledText {
                id: axisStart
                text: root.spanSeconds % 60 === 0 ? I18n.tr("%1 min").arg(root.spanSeconds / 60) : I18n.tr("%1 seconds").arg(root.spanSeconds)
                font.pixelSize: Theme.fontSizeSmall
                color: Theme.surfaceVariantText
            }

            StyledText {
                anchors.right: parent.right
                text: I18n.tr("now")
                font.pixelSize: Theme.fontSizeSmall
                color: Theme.surfaceVariantText
            }
        }
    }

    component LegendItem: Item {
        id: legendItem

        property string text: ""
        property string value: ""
        property color swatchColor: Theme.primary
        property bool dashed: false

        required property real availableWidth
        readonly property real offset: swatch.width + Theme.spacingXS
        readonly property bool split: number.visible && offset + nameLabel.implicitWidth + Theme.spacingXS + number.reservedWidth > availableWidth
        width: Math.min(availableWidth, offset + nameLabel.implicitWidth + (number.visible ? Theme.spacingXS + number.reservedWidth : 0))
        height: nameLabel.height + (split ? number.height : 0)

        Row {
            id: swatch
            anchors.verticalCenter: nameLabel.verticalCenter
            spacing: Theme.spacingXXS

            Repeater {
                model: legendItem.dashed ? 2 : 1

                Rectangle {
                    width: legendItem.dashed ? Theme.spacingS : Theme.spacingL
                    height: Theme.outlineWidthFocused
                    radius: height / 2
                    color: legendItem.swatchColor
                }
            }
        }

        StyledText {
            id: nameLabel
            x: legendItem.offset
            width: Math.min(implicitWidth, Math.max(0, legendItem.width - x))
            elide: Text.ElideNone
            wrapMode: Text.Wrap
            text: legendItem.text
            font.pixelSize: Theme.fontSizeSmall
            color: Theme.surfaceVariantText
        }

        NumericText {
            id: number
            visible: text !== ""
            x: legendItem.split ? 0 : nameLabel.x + nameLabel.width + Theme.spacingXS
            y: legendItem.split ? nameLabel.height : 0
            width: Math.min(reservedWidth, Math.max(0, legendItem.width - x))
            wrapMode: Text.Wrap
            elide: Text.ElideNone
            text: legendItem.value
            font.pixelSize: Theme.fontSizeSmall
            font.weight: Theme.fontWeightMedium
            color: Theme.surfaceText
        }
    }
}
