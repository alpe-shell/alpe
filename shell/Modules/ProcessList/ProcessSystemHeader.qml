import QtQuick
import QtQuick.Layouts
import qs.Common
import qs.Services
import qs.Alpe.Widgets

// Alpe: ohne Logo der Distribution.
RowLayout {
    spacing: Theme.spacingS

    StyledText {
        Layout.fillWidth: true
        text: (DgopService.hostname || "localhost") + " · " + (DgopService.distribution || "Linux") + " · " + I18n.tr("Uptime") + ": " + (DgopService.shortUptime ? DgopService.shortUptime.slice(2).trim() || I18n.tr("just started", "uptime below one minute") : "--") + " · " + I18n.tr("%1 procs", "short for processes, %1 is a count").arg(DgopService.processCount)
        font.pixelSize: Theme.fontSizeSmall
        color: Theme.onSurfaceVariant
        elide: Text.ElideRight
    }

    Repeater {
        model: DgopService.availableGpus.filter(gpu => (SessionData.enabledGpuPciIds || []).includes(gpu.pciId) && gpu.temperature > 0)
        NumericText {
            required property var modelData
            text: I18n.tr("GPU %1", "%1 is a temperature").arg(modelData.temperature.toFixed(0) + "°C")
            reserveText: I18n.tr("GPU %1", "%1 is a temperature").arg("100°C")
            font.pixelSize: Theme.fontSizeSmall
            color: modelData.temperature > 85 ? Theme.error : Theme.onSurfaceVariant
        }
    }
}
