import QtQuick
import qs.Common
import qs.Services

MetricCard {
    entryId: "cpu"
    dgopModules: ["cpu"]
    label: I18n.tr("CPU")
    iconName: "memory"
    usage: DgopService.dgopAvailable && DgopService.cpuSampleCount > 0 && Number.isFinite(DgopService.cpuUsage) ? DgopService.cpuUsage / 100 : -1
    valueText: usage >= 0 ? Math.round(DgopService.cpuUsage) + "%" : "–"
    supportingText: DgopService.cpuModel
    badgeLabel: I18n.tr("CPU temperature")
    badgeText: options.temperature === true && DgopService.dgopAvailable && DgopService.cpuSampleCount > 0
               && DgopService.cpuTemperature > 0 && Number.isFinite(DgopService.cpuTemperature) ? Math.round(DgopService.cpuTemperature) + "°" : ""
    showTrend: options.trend === true && usage >= 0
    trend: DgopService.cpuHistory ?? []
}
