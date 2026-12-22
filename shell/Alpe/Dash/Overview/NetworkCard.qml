import QtQuick
import qs.Common
import qs.Services
import "../../../Common/Format.js" as Format

MetricCard {
    entryId: "network"
    dgopModules: ["network"]
    label: I18n.tr("Network")
    shortLabel: I18n.tr("Rate")
    valueLabel: I18n.tr("Download")
    iconName: "download"
    valueText: DgopService.networkRateAvailable ? Format.formatRate(DgopService.networkRxRate) : "–"
    supportingText: NetworkService.primaryConnection
    badgeLabel: I18n.tr("Upload")
    badgeText: DgopService.networkRateAvailable ? Format.formatRate(DgopService.networkTxRate) : "–"
    badgeIcon: "upload"
    trendMaximum: 0
    showTrend: options.trend === true && DgopService.networkRateAvailable === true
    trend: DgopService.networkHistory?.rx ?? []
    secondaryTrend: DgopService.networkHistory?.tx ?? []
}
