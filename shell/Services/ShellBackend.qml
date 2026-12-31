pragma Singleton
pragma ComponentBehavior: Bound

import QtQuick
import Quickshell
import Quickshell.Io
import qs.Common
import qs.Services
import qs.Alpe.Common as Alpe

Singleton {
    id: root
    readonly property var log: Log.scoped("ShellBackend")

    readonly property bool backendReachable: isConnected
    property var capabilities: []
    property int apiVersion: 0
    property string cliVersion: ""
    readonly property int expectedApiVersion: 1
    property var installedPlugins: []
    property bool isConnected: false
    readonly property bool isConnecting: requestSocket.connected && !requestSocket.linkUp
    property bool subscribeConnected: false
    property string mprisCommandLease: ""
    property bool matugenSmartSupported: false

    readonly property string socketPath: Quickshell.env("ALPE_SOCKET")

    property var pendingRequests: ({})
    property var requestTimeouts: ({})
    property var clipboardRequestIds: ({})
    property int requestIdCounter: 0
    property bool shownOutdatedError: false

    signal installedPluginsReceived(var plugins)
    signal operationSuccess(string message)
    signal operationError(string error)
    signal connectionStateChanged

    signal networkStateUpdate(var data)
    signal cupsStateUpdate(var data)
    signal loginctlStateUpdate(var data)
    signal capabilitiesReceived
    signal credentialsRequest(var data)
    signal bluetoothPairingRequest(var data)
    signal mprisCommandReceived(string command)
    signal brightnessStateUpdate(var data)
    signal brightnessDeviceUpdate(var device)
    signal wlrOutputStateUpdate(var data)
    signal evdevStateUpdate(var data)
    signal gammaStateUpdate(var data)
    signal themeAutoStateUpdate(var data)
    signal wallpaperCycleUpdate(var data)
    signal openUrlRequested(string url)
    signal appPickerRequested(var data)
    signal screensaverStateUpdate(var data)
    signal freedesktopStateUpdate(var data)
    signal clipboardStateUpdate(var data)
    signal locationStateUpdate(var data)
    signal sysupdateStateUpdate(var data)
    signal wellbeingStateUpdate(var data)
    signal filesEvent(var data)

    property bool capsLockState: false
    property bool numLockState: false
    property bool evdevStateInitialized: false
    property bool screensaverInhibited: false
    property var screensaverInhibitors: []

    property var activeSubscriptions: ["network", "network.credentials", "loginctl", "freedesktop", "freedesktop.screensaver", "gamma", "wallpaper", "bluetooth", "bluetooth.pairing", "brightness", "wlroutput", "evdev", "browser", "dbus"]
    property var connectionCapabilities: null

    Component.onCompleted: {
        if (!socketPath || socketPath.length === 0)
            return;
        requestSocket.connected = true;
    }

    Alpe.AlpeSocket {
        id: requestSocket
        path: root.socketPath
        connected: false

        onConnectionStateChanged: {
            if (linkUp) {
                root.isConnected = true;
                root.connectionStateChanged();
                subscribeSocket.connected = true;
                root.refreshMatugenStatus();
                return;
            }
            root.isConnected = false;
            root.apiVersion = 0;
            root.capabilities = [];
            root.failPendingRequests();
            root.connectionStateChanged();
        }

        parser: SplitParser {
            onRead: line => {
                if (!line || line.length === 0)
                    return;

                let response;
                try {
                    response = JSON.parse(line);
                } catch (e) {
                    log.warn("Failed to parse request response, length:", line.length);
                    return;
                }
                const isClipboard = clipboardRequestIds[response.id];
                if (isClipboard)
                    delete clipboardRequestIds[response.id];
                else {
                    // Auch Fehlermeldungen können private Ordner enthalten.
                    const error = typeof response.error === "string" && response.error.startsWith("history partially cleared: ") ? "history partially cleared" : response.error;
                    log.debug("Request socket << id=" + response.id, "length=" + line.length, error ? "error=" + error : "ok");
                }
                handleResponse(response);
            }
        }
    }

    Alpe.AlpeSocket {
        id: subscribeSocket
        path: root.socketPath
        connected: false

        onConnectionStateChanged: {
            root.subscribeConnected = linkUp;
            root.mprisCommandLease = "";
            if (!linkUp) {
                root.connectionCapabilities = null;
                return;
            }
            sendSubscribeRequest();
        }

        parser: SplitParser {
            onRead: line => {
                if (!line || line.length === 0)
                    return;

                let response;
                try {
                    response = JSON.parse(line);
                } catch (e) {
                    log.warn("Failed to parse subscription event, length:", line.length);
                    return;
                }
                // Nie der Inhalt: Ereignisse tragen Kopplungscodes, Webadressen, Netznamen und den Standort
                log.debug("Subscribe socket <<", response.result?.service ?? "", "length=" + line.length);
                handleSubscriptionEvent(response);
            }
        }
    }

    function refreshMatugenStatus() {
        sendRequest("matugen.status", null, response => {
            if (!response.error && response.result)
                matugenSmartSupported = response.result.smartSupported === true;
        });
    }

    function sendSubscribeRequest() {
        const request = {
            "method": "subscribe",
            "params": {
                "clientId": dbusClientId
            }
        };

        if (activeSubscriptions.length > 0) {
            request.params.services = activeSubscriptions;
            log.debug("Subscribing to services:", JSON.stringify(activeSubscriptions));
        } else {
            log.debug("Subscribing to all services");
        }

        subscribeSocket.send(request);
    }

    property bool _resubscribePending: false

    // Deferred so the socket is not torn down inside its own parser callback.
    // Qt.callLater collapses a same-tick capability burst into one re-dial.
    function _resubscribeNow() {
        if (!_resubscribePending)
            return;
        _resubscribePending = false;
        subscribe(activeSubscriptions);
    }

    function _capabilityNeeded(capability) {
        return activeSubscriptions.includes("all") || activeSubscriptions.includes(capability);
    }

    // Only a capability that was missing when this connection was made can be worth re-dialing for.
    function _hasNewNeededCapability(newCapabilities) {
        if (!connectionCapabilities)
            return false;
        return newCapabilities.some(c => !connectionCapabilities.includes(c) && _capabilityNeeded(c));
    }

    function subscribe(services) {
        if (!Array.isArray(services)) {
            services = [services];
        }

        _resubscribePending = false;
        activeSubscriptions = services;

        if (subscribeConnected) {
            subscribeSocket.connected = false;
            Qt.callLater(() => {
                subscribeSocket.connected = true;
            });
        }
    }

    function addSubscription(service) {
        if (activeSubscriptions.includes(service))
            return;
        if (activeSubscriptions.includes("all") && service !== "mpris.command")
            return;
        subscribe([...activeSubscriptions, service]);
    }

    function removeSubscription(service) {
        if (activeSubscriptions.includes("all") && service !== "mpris.command") {
            const allServices = ["network", "loginctl", "freedesktop", "gamma", "bluetooth", "brightness", "browser", "location"];
            const filtered = allServices.filter(s => s !== service);
            subscribe(filtered);
        } else {
            const filtered = activeSubscriptions.filter(s => s !== service);
            if (filtered.length === 0) {
                log.warn("Cannot remove last subscription");
                return;
            }
            subscribe(filtered);
        }
    }

    function handleSubscriptionEvent(response) {
        if (response.error) {
            if (response.error.includes("unknown method") && response.error.includes("subscribe")) {
                if (!shownOutdatedError) {
                    log.error("Server does not support subscribe method");
                    ToastService.showError(I18n.tr("Alpe out of date"), I18n.tr("Update Alpe with your package manager, then restart the shell.", "shown when the running shell is older than the installed alpe-dienst binary"));
                    shownOutdatedError = true;
                }
            }
            return;
        }

        if (!response.result) {
            return;
        }

        const service = response.result.service;
        const data = response.result.data;

        if (service === "server") {
            apiVersion = data.apiVersion || 0;
            cliVersion = data.cliVersion || "";
            capabilities = data.capabilities || [];

            log.info("Connected (API v" + apiVersion + ", CLI " + cliVersion + ") -", JSON.stringify(capabilities));

            if (apiVersion < expectedApiVersion) {
                ToastService.showError(I18n.tr("Alpe server is outdated (API v%1, expected v%2)", "error toast, %1 is current api version, %2 is required version").arg(apiVersion).arg(expectedApiVersion));
            }

            capabilitiesReceived();

            const needsResubscribe = _hasNewNeededCapability(capabilities);
            if (!connectionCapabilities)
                connectionCapabilities = capabilities;
            if (needsResubscribe && !_resubscribePending) {
                log.info("Subscribed capability appeared, resubscribing");
                _resubscribePending = true;
                Qt.callLater(root._resubscribeNow);
            }
        } else if (service === "network") {
            networkStateUpdate(data);
        } else if (service === "network.credentials") {
            credentialsRequest(data);
        } else if (service === "loginctl") {
            loginctlStateUpdate(data);
        } else if (service === "bluetooth.pairing") {
            bluetoothPairingRequest(data);
        } else if (service === "mpris.command") {
            if (data && typeof data.lease === "string")
                mprisCommandLease = data.lease;
            else if (data && typeof data.command === "string")
                mprisCommandReceived(data.command);
        } else if (service === "cups") {
            cupsStateUpdate(data);
        } else if (service === "brightness") {
            brightnessStateUpdate(data);
        } else if (service === "brightness.update") {
            if (data.device) {
                brightnessDeviceUpdate(data.device);
            }
        } else if (service === "wlroutput") {
            wlrOutputStateUpdate(data);
        } else if (service === "evdev") {
            if (data.capsLock !== undefined) {
                capsLockState = data.capsLock;
            }
            if (data.numLock !== undefined) {
                numLockState = data.numLock;
            }
            evdevStateInitialized = true;
            evdevStateUpdate(data);
        } else if (service === "gamma") {
            gammaStateUpdate(data);
        } else if (service === "theme.auto") {
            themeAutoStateUpdate(data);
        } else if (service === "wallpaper") {
            wallpaperCycleUpdate(data);
        } else if (service === "browser.open_requested") {
            if (data.target) {
                if (data.requestType === "url" || !data.requestType) {
                    openUrlRequested(data.target);
                } else {
                    appPickerRequested(data);
                }
            } else if (data.url) {
                openUrlRequested(data.url);
            }
        } else if (service === "freedesktop.screensaver") {
            screensaverInhibited = data.inhibited || false;
            screensaverInhibitors = data.inhibitors || [];
            screensaverStateUpdate(data);
        } else if (service === "freedesktop") {
            freedesktopStateUpdate(data);
        } else if (service === "dbus") {
            dbusSignalReceived(data.subscriptionId || "", data);
        } else if (service === "clipboard") {
            clipboardStateUpdate(data);
        } else if (service === "location") {
            locationStateUpdate(data);
        } else if (service === "sysupdate") {
            sysupdateStateUpdate(data);
        } else if (service === "wellbeing") {
            wellbeingStateUpdate(data);
        } else if (service === "files") {
            filesEvent(data);
        }
    }

    Component {
        id: requestTimeoutComponent
        Timer {
            property var requestId
            repeat: false
            onTriggered: root.handleResponse({
                id: requestId,
                error: "Request timed out; operation completion is uncertain"
            })
        }
    }

    function historyChangeConfirmed(response, counted) {
        const count = response?.result?.deleted;
        const confirmed = counted ? Number.isSafeInteger(count) && count >= 0 : response?.result?.success === true;
        if (!response?.error && confirmed)
            return true;

        const reason = typeof response?.error === "string" ? response.error : "";
        const partial = "history partially cleared";
        if (reason === partial || reason.startsWith(partial + ": ")) {
            const explanation = I18n.tr("Deletion was incomplete. Some files may still contain personal data.");
            const split = reason.indexOf(" in /");
            if (split > partial.length + 2) {
                const folder = reason.slice(split + 4);
                const files = reason.slice(partial.length + 2, split).replace("image copies", I18n.tr("image copies"));
                ToastService.showError(I18n.tr("Deletion incomplete. Check %1 in %2.").arg(files).arg(folder), explanation + "\n" + files + "\n" + folder);
            } else {
                ToastService.showError(explanation);
            }
        } else if (reason === "history not cleared")
            ToastService.showError(I18n.tr("Could not delete the data. Check write access and free space."));
        else
            ToastService.showError(I18n.tr("Could not confirm deletion. Check the history again."));
        return false;
    }

    function sendRequest(method, params, callback, timeoutMs) {
        if (!isConnected) {
            log.warn("ShellBackend.sendRequest: Not connected, method:", method);
            if (callback) {
                callback({
                    "error": "not connected to the service socket"
                });
            }
            return;
        }

        requestIdCounter++;
        const id = Date.now() + requestIdCounter;
        const request = {
            "id": id,
            "method": method
        };

        if (params) {
            request.params = params;
        }

        if (callback) {
            pendingRequests[id] = callback;
            if (timeoutMs > 0) {
                const timeout = requestTimeoutComponent.createObject(root, {
                    requestId: id,
                    interval: timeoutMs
                });
                requestTimeouts[id] = timeout;
                timeout.start();
            }
        }

        if (method.startsWith("clipboard")) {
            clipboardRequestIds[id] = true;
        } else {
            log.debug("ShellBackend.sendRequest: Sending request id=" + id + " method=" + method);
        }
        requestSocket.send(request);
        return id;
    }

    function cancelRequest(id) {
        const timeout = requestTimeouts[id];
        if (timeout) {
            timeout.stop();
            timeout.destroy();
            delete requestTimeouts[id];
        }
        delete pendingRequests[id];
    }

    function handleResponse(response) {
        const callback = pendingRequests[response.id];
        if (!callback)
            return;
        cancelRequest(response.id);
        callback(response);
    }

    function failPendingRequests() {
        const pending = pendingRequests;
        pendingRequests = {};
        clipboardRequestIds = {};
        for (const id in pending) {
            cancelRequest(id);
            pending[id]({
                "error": "not connected to the service socket"
            });
        }
    }

    // Alpe: Ohne Plugin-Register kennt der Dienst nur die lokal installierten Plugins.
    function listInstalled(callback) {
        sendRequest("plugins.listInstalled", null, response => {
            if (response.result) {
                installedPlugins = response.result;
                installedPluginsReceived(installedPlugins);
            }
            if (callback)
                callback(response);
        });
    }

    function uninstall(pluginName, callback) {
        sendRequest("plugins.uninstall", {
            "name": pluginName
        }, response => {
            if (callback)
                callback(response);
            if (!response.error)
                listInstalled();
        });
    }

    function lockSession(callback) {
        sendRequest("loginctl.lock", null, callback);
    }

    function unlockSession(callback) {
        sendRequest("loginctl.unlock", null, callback);
    }

    function setLockedHint(locked, callback) {
        sendRequest("loginctl.setLockedHint", {
            "locked": locked
        }, callback);
    }

    function bluetoothPair(devicePath, callback) {
        sendRequest("bluetooth.pair", {
            "device": devicePath
        }, callback);
    }

    function bluetoothRemove(devicePath, callback) {
        sendRequest("bluetooth.remove", {
            "device": devicePath
        }, callback);
    }

    function bluetoothSubmitPairing(token, secrets, accept, callback) {
        sendRequest("bluetooth.pairing.submit", {
            "token": token,
            "secrets": secrets,
            "accept": accept
        }, callback);
    }

    function bluetoothCancelPairing(token, callback) {
        sendRequest("bluetooth.pairing.cancel", {
            "token": token
        }, callback);
    }

    signal dbusSignalReceived(string subscriptionId, var data)

    readonly property string dbusClientId: "alpe-qml-" + Date.now() + "-" + Math.floor(Math.random() * 0xffffffff)
    property var dbusSubscriptions: ({})

    function dbusCall(bus, dest, path, iface, method, args, callback) {
        sendRequest("dbus.call", {
            "bus": bus,
            "dest": dest,
            "path": path,
            "interface": iface,
            "method": method,
            "args": args || []
        }, callback);
    }

    function dbusGetProperty(bus, dest, path, iface, property, callback) {
        sendRequest("dbus.getProperty", {
            "bus": bus,
            "dest": dest,
            "path": path,
            "interface": iface,
            "property": property
        }, callback);
    }

    function dbusSetProperty(bus, dest, path, iface, property, value, callback) {
        sendRequest("dbus.setProperty", {
            "bus": bus,
            "dest": dest,
            "path": path,
            "interface": iface,
            "property": property,
            "value": value
        }, callback);
    }

    function dbusGetAllProperties(bus, dest, path, iface, callback) {
        sendRequest("dbus.getAllProperties", {
            "bus": bus,
            "dest": dest,
            "path": path,
            "interface": iface
        }, callback);
    }

    function dbusIntrospect(bus, dest, path, callback) {
        sendRequest("dbus.introspect", {
            "bus": bus,
            "dest": dest,
            "path": path || "/"
        }, callback);
    }

    function dbusListNames(bus, callback) {
        sendRequest("dbus.listNames", {
            "bus": bus
        }, callback);
    }

    function dbusSubscribe(bus, sender, path, iface, member, callback) {
        sendRequest("dbus.subscribe", {
            "bus": bus,
            "sender": sender || "",
            "path": path || "",
            "interface": iface || "",
            "member": member || "",
            "clientId": dbusClientId
        }, response => {
            if (!response.error && response.result?.subscriptionId) {
                dbusSubscriptions[response.result.subscriptionId] = true;
            }
            if (callback)
                callback(response);
        });
    }

    function dbusUnsubscribe(subscriptionId, callback) {
        sendRequest("dbus.unsubscribe", {
            "subscriptionId": subscriptionId
        }, response => {
            if (!response.error) {
                delete dbusSubscriptions[subscriptionId];
            }
            if (callback)
                callback(response);
        });
    }

    function sysupdateGetState(callback) {
        sendRequest("sysupdate.getState", null, callback);
    }

    function sysupdateRefresh(force, callback, background) {
        sendRequest("sysupdate.refresh", {
            "force": force === true,
            "background": background === true
        }, callback);
    }

    function sysupdateUpgrade(opts, callback) {
        const params = opts || {};
        sendRequest("sysupdate.upgrade", params, callback);
    }

    function sysupdateCancel(callback) {
        sendRequest("sysupdate.cancel", null, callback);
    }

    function sysupdateSetInterval(seconds, callback) {
        sendRequest("sysupdate.setInterval", {
            "seconds": seconds
        }, callback);
    }

    function sysupdateAcquire(callback) {
        sendRequest("sysupdate.acquire", null, callback);
    }

    function sysupdateRelease(callback) {
        sendRequest("sysupdate.release", null, callback);
    }

    function notifySend(params, callback) {
        sendRequest("notify.send", params, callback);
    }
}
