pragma ComponentBehavior: Bound

import QtQuick
import qs.Common
import qs.Services
import qs.Widgets
import qs.Alpe.Widgets
import "../../Services/SysmonDevices.js" as Devices
import "../../Common/Format.js" as Format

DevicePane {
    id: root

    readonly property var info: DgopService.cpuInfo
    readonly property var cache: info?.cache ?? null
    readonly property var freqs: info?.coreFrequencies ?? []
    // MHz; offline CPUs report 0
    readonly property real meanMHz: {
        const online = freqs.filter(f => f > 0);
        return online.length > 0 ? online.reduce((a, b) => a + b, 0) / online.length : 0;
    }
    readonly property real clockMHz: meanMHz > 0 ? meanMHz : DgopService.cpuFrequency
    readonly property int threads: info?.count ?? 0
    property var threadHistory: []
    readonly property bool perThread: ProcessListMetrics.cpuPerThread && DgopService.perCoreCpuUsage.length > 0

    function threadColumns(available, minimum, gap, count) {
        return Math.max(1, Math.min(8, count, Math.floor((available + gap) / (minimum + gap))));
    }

    function ghz(mhz) {
        return mhz > 0 ? (mhz / 1000).toFixed(2) + " GHz" : null;
    }

    function size(bytes) {
        return bytes > 0 ? Format.formatBytes(bytes, true) : null;
    }

    function count(n) {
        return n > 0 ? n.toLocaleString(Qt.locale(), "f", 0) : null;
    }

    loaded: info !== null
    title: I18n.tr("CPU", "processor label in system monitor")
    subtitle: DgopService.cpuModel
    subtitle2: info?.physicalCores > 0 && threads > 0 ? I18n.tr("%1 cores, %2 threads", "CPU core and thread count").arg(info.physicalCores).arg(threads) : ""
    showChart: !perThread
    chartLabel: I18n.tr("Usage", "chart legend: CPU or GPU utilization")
    chartValue: DgopService.cpuSampleCount === 0 ? "—" : DgopService.cpuUsage.toFixed(0) + "%"
    maximum: 100
    maximumText: "100%"

    headerActions: FocusScope {
        id: modes
        // Umschalten darf weder den Tastaturfokus verlieren noch einen Namen kürzen.
        readonly property bool stacked: buttons.naturalWidth > root.width
        visible: DgopService.perCoreCpuUsage.length > 0
        onVisibleChanged: root.releaseChoice(modes)
        width: stacked ? root.width : buttons.implicitWidth
        height: stacked ? alternatives.implicitHeight : buttons.implicitHeight

        function focusChoice() {
            if (!activeFocus || !visible)
                return;
            if (stacked)
                choices.itemAt(buttons.currentIndex)?.forceActiveFocus(Qt.TabFocusReason);
            else
                buttons.requestFocus(false, Qt.TabFocusReason);
            root.revealControl();
        }

        onStackedChanged: Qt.callLater(focusChoice)

        AlpeButtonGroup {
            id: buttons
            visible: !modes.stacked
            size: "small"
            buttonHeight: Math.max(44, Math.ceil(textSize * 1.75))
            checkEnabled: false
            model: [I18n.tr("Overall", "CPU chart: usage of all threads together"), I18n.tr("Per thread", "CPU chart mode: one graph per thread")]
            currentIndex: ProcessListMetrics.cpuPerThread ? 1 : 0
            onSelectionChanged: (index, selected) => {
                if (selected)
                    ProcessListMetrics.cpuPerThread = index === 1;
            }
        }

        Column {
            id: alternatives
            visible: modes.stacked
            width: modes.width
            spacing: Theme.spacingXS

            Repeater {
                id: choices
                model: buttons.model
                AlpeButton {
                    required property int index
                    required property string modelData
                    width: alternatives.width
                    maximumWidth: width
                    maximumLabelSize: Theme.fontSizeSmall
                    buttonHeight: buttons.buttonHeight
                    wrapText: true
                    text: modelData
                    variant: checked ? "filled" : "tonal"
                    Accessible.role: Accessible.RadioButton
                    checkable: true
                    checked: buttons.currentIndex === index
                    focusPolicy: checked || activeFocus ? Qt.StrongFocus : Qt.ClickFocus
                    onClicked: buttons.selectItem(index)
                    Keys.onPressed: event => {
                        if ((event.modifiers & ~Qt.KeypadModifier) !== Qt.NoModifier)
                            return;
                        if ([Qt.Key_Up, Qt.Key_Down, Qt.Key_Left, Qt.Key_Right].includes(event.key)) {
                            buttons.selectItem(1 - index);
                            modes.focusChoice();
                            event.accepted = true;
                        }
                    }
                }
            }
        }
    }

    leftStats: [
        {
            label: I18n.tr("Clock", "system monitor", true),
            value: root.ghz(root.clockMHz),
            tooltip: info?.governor ? I18n.tr("Governor", "CPU frequency scaling governor") + ": " + info.governor : ""
        },
        {
            label: I18n.tr("Max clock", "highest clock speed of a CPU or GPU"),
            value: root.ghz(info?.maxFrequency ?? 0)
        },
        {
            label: I18n.tr("Temperature"),
            value: DgopService.cpuTemperature > 0 ? Devices.formatTemp(DgopService.cpuTemperature) : null
        },
        {
            advanced: true,
            label: I18n.tr("Base clock", "CPU nominal frequency"),
            value: root.ghz(info?.baseFrequency ?? 0)
        },
        {
            advanced: true,
            label: I18n.tr("Virtualization", "CPU hardware virtualization, e.g. AMD-V"),
            value: info?.virtualization || null
        },
        {
            advanced: true,
            label: I18n.tr("L3 cache", "CPU cache level"),
            value: root.size(cache?.l3 ?? 0),
            tooltip: [[I18n.tr("L1 cache", "CPU cache level"), root.size((cache?.l1d ?? 0) + (cache?.l1i ?? 0))], [I18n.tr("L2 cache", "CPU cache level"), root.size(cache?.l2 ?? 0)]].filter(p => p[1] !== null).map(p => p[0] + ": " + p[1]).join("\n")
        }
    ]

    rightStats: [
        {
            label: I18n.tr("Processes"),
            value: root.count(DgopService.processCount)
        },
        {
            label: I18n.tr("Threads", "number of threads, CPU or process"),
            value: root.count(DgopService.threadCount)
        },
        {
            label: I18n.tr("Uptime"),
            value: DgopService.uptime ? DgopService.uptime.slice(3) : null
        },
        {
            advanced: true,
            label: I18n.tr("Load Average", "system info label"),
            value: DgopService.loadAverage || null
        },
        {
            advanced: true,
            label: I18n.tr("Open files", "system-wide open file handles"),
            value: root.count(DgopService.openFileCount ?? 0)
        },
        {
            advanced: true,
            label: I18n.tr("Sockets", "CPU sockets on the motherboard"),
            value: root.count(info?.sockets ?? 0)
        }
    ]

    Rectangle {
        visible: root.perThread
        width: parent.width
        height: Math.max(root.chartCardHeight, threadGrid.implicitHeight + Theme.spacingL * 2)
        radius: Theme.cornerRadiusL
        color: Theme.surfaceContainerLow

        Grid {
            id: threadGrid

            readonly property int rowCount: Math.max(1, Math.ceil(DgopService.perCoreCpuUsage.length / columns))
            readonly property real cellWidth: Math.max(0, (width - spacing * (columns - 1)) / columns)
            readonly property real minimumCellWidth: Math.ceil(threadText.implicitWidth) + Theme.spacingS * 3

            NumericText {
                id: threadText
                visible: false
                font.pixelSize: Theme.fontSizeSmall
                text: "8".repeat(String(Math.max(0, DgopService.perCoreCpuUsage.length - 1)).length) + "100%"
            }
            // Fills the overall chart's height so the stats below stay put; many rows get a floor instead.
            readonly property real cellHeight: Math.max(Theme.listItemHeight, threadText.height + Theme.spacingXL + Theme.spacingS, (root.chartCardHeight - Theme.spacingL * 2 - spacing * (rowCount - 1)) / rowCount)

            x: Theme.spacingL
            y: Theme.spacingL
            width: Math.max(0, parent.width - Theme.spacingL * 2)
            columns: root.threadColumns(width, minimumCellWidth, spacing, DgopService.perCoreCpuUsage.length)
            spacing: Theme.spacingS

            Repeater {
                model: root.perThread ? DgopService.perCoreCpuUsage.length : 0

                Rectangle {
                    id: thread

                    required property int index
                    readonly property real usage: DgopService.perCoreCpuUsage[index] ?? 0
                    readonly property real mhz: root.freqs[index] ?? 0

                    width: threadGrid.cellWidth
                    height: threadGrid.cellHeight
                    radius: Theme.cornerRadiusS
                    color: Theme.surfaceContainer
                    clip: true

                    MetricChart {
                        anchors.fill: parent
                        anchors.topMargin: threadLabel.height
                        compact: true
                        values: root.threadHistory[thread.index] ?? []
                        maximum: 100
                        historyLength: DgopService.historySize
                    }

                    StyledText {
                        id: threadLabel
                        x: Theme.spacingS
                        topPadding: Theme.spacingXS
                        text: String(thread.index)
                        font.pixelSize: Theme.fontSizeSmall
                        color: Theme.surfaceVariantText
                    }

                    NumericText {
                        anchors.right: parent.right
                        anchors.rightMargin: Theme.spacingS
                        topPadding: Theme.spacingXS
                        text: Math.round(thread.usage) + "%"
                        font.pixelSize: Theme.fontSizeSmall
                        color: Theme.surfaceText
                    }

                    MouseArea {
                        id: threadHover
                        anchors.fill: parent
                        hoverEnabled: true
                        acceptedButtons: Qt.NoButton
                    }

                    AlpeTooltipHost {
                        text: thread.mhz > 0 ? root.ghz(thread.mhz) : ""
                        target: thread
                        hoverArea: threadHover
                    }
                }
            }
        }
    }
}
