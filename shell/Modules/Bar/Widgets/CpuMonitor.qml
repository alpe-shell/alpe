import qs.Common
import qs.Services

MonitorPill {
    id: root

    signal cpuClicked

    readonly property real usage: DgopService.cpuUsage
    // Ein Messwert liegt erst nach der ersten Probe vor. Ohne Wert steht ein Strich,
    // damit «kein Wert» nicht wie 0 % aussieht (Referenz 0.19 S. 24).
    readonly property bool measured: DgopService.dgopAvailable && DgopService.cpuSampleCount > 0

    widgetType: "cpuUsage"
    dgopModules: ["cpu"]
    iconName: "memory"
    level: measured ? usage : 0
    warnLevel: 60
    dangerLevel: 80
    ringValue: measured ? usage / 100 : 0
    horizontalLabel: I18n.tr("CPU")
    verticalText: measured ? usage.toFixed(0) : "–"
    horizontalText: measured ? usage.toFixed(0) + " %" : "–"
    reserveText: "100 %"
    sortKey: "cpu"
    onActivated: cpuClicked()
}
