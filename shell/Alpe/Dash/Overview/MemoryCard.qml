import QtQuick
import qs.Common
import qs.Services
import qs.Alpe.Dash

MetricCard {
    // Beim Abmelden löscht der Dienst die Probe, behält aber die letzten Zahlen.
    readonly property bool hasSample: DgopService.dgopAvailable && DgopService.memoryInfo !== null

    entryId: "memory"
    dgopModules: ["memory"]
    label: I18n.tr("Memory")
    shortLabel: "RAM"
    iconName: "developer_board"
    usage: hasSample && DgopService.totalMemoryKB > 0 && Number.isFinite(DgopService.memoryUsage) ? DgopService.memoryUsage / 100 : -1
    warnUsage: DashMetrics.memoryWarnPercent / 100
    criticalUsage: DashMetrics.memoryCriticalPercent / 100
    valueText: usage >= 0 ? Math.round(DgopService.memoryUsage) + "%" : "–"
    supportingText: usage >= 0 ? DgopService.formatSystemMemory(DgopService.usedMemoryKB) + " / " + DgopService.formatSystemMemory(DgopService.totalMemoryKB) : ""
    badgeLabel: I18n.tr("Swap")
    badgeText: options.swap === true && hasSample && DgopService.totalSwapKB > 0 ? Math.round(DgopService.usedSwapKB / DgopService.totalSwapKB * 100) + "%" : ""
    badgeIcon: "swap_horiz"
    showTrend: options.trend === true && usage >= 0
    trend: DgopService.memoryHistory ?? []
}
