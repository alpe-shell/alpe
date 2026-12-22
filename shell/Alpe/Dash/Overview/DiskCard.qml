import QtQuick
import qs.Common
import qs.Services
import qs.Alpe.Dash
import "../../../Common/Format.js" as Format

MetricCard {
    id: root

    readonly property var mount: {
        if (!DgopService.dgopAvailable)
            return null;
        const mounts = DgopService.diskMounts || [];
        return mounts.find(m => m.mount === "/") ?? mounts[0] ?? null;
    }
    readonly property real percent: Format.diskPercent(mount?.percent)
    // Erst aus zwei Proben berechnet der Dienst eine Leserate und füllt den Verlauf.
    readonly property bool hasReadRate: DgopService.dgopAvailable && trend.length > 0 && Number.isFinite(DgopService.diskReadRate) && DgopService.diskReadRate >= 0

    entryId: "disk"
    dgopModules: ["disk", "diskmounts"]
    label: I18n.tr("Disk")
    shortLabel: "Disk"
    iconName: "hard_drive"
    usage: percent >= 0 ? percent / 100 : -1
    warnUsage: DashMetrics.diskWarnPercent / 100
    criticalUsage: DashMetrics.diskCriticalPercent / 100
    valueText: percent >= 0 ? Math.round(percent) + "%" : "–"
    supportingText: mount ? (mount.used != null || mount.size != null ? Format.diskSize(mount.used) + " / " + Format.diskSize(mount.size) : mount.mount) : ""
    badgeLabel: I18n.tr("Disk read")
    badgeText: options.io === true ? (hasReadRate ? Format.formatRate(DgopService.diskReadRate) : "–") : ""
    badgeIcon: "swap_vert"
    trendMaximum: 0
    showTrend: options.trend === true && hasReadRate
    trend: DgopService.diskHistory?.read ?? []
    secondaryTrend: DgopService.diskHistory?.write ?? []
}
