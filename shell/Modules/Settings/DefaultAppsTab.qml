pragma ComponentBehavior: Bound

import QtQuick
import Quickshell
import Quickshell.Io
import qs.Common
import qs.Services
import qs.Modules.Settings.Widgets

Item {
    id: root
    readonly property var log: Log.scoped("DefaultAppsTab")

    readonly property var appCategory: ({
            WebBrowser: 0,
            FileManager: 1,
            TextEditor: 2,
            ImageViewer: 3,
            VideoPlayer: 4,
            MusicPlayer: 5,
            PDFReader: 6,
            Mail: 7,
            Terminal: 8,
            Calendar: 9,
            Maps: 10,
            WordProcessor: 11,
            Spreadsheet: 12,
            Presentation: 13,
            ArchiveManager: 14
        })

    property int readGroup: 0

    // Pro Kategorie die gewählte Desktop-Kennung und die Einträge mit Name, Wert und Symbol.
    property var currentIds: ({})
    property var categoryModels: ({})

    // First MIME type of each category is read; all of them are written on pick.
    readonly property var mimeMapping: ({
            [root.appCategory.WebBrowser]: ["x-scheme-handler/https", "x-scheme-handler/http", "text/html", "application/xhtml+xml"],
            [root.appCategory.FileManager]: ["inode/directory", "x-scheme-handler/file", "x-scheme-handler/sftp"],
            [root.appCategory.TextEditor]: ["text/plain", "text/markdown", "application/x-zerosize", "text/x-c++src", "text/x-csrc", "text/x-python", "text/x-shellscript", "application/json"],
            [root.appCategory.ImageViewer]: ["image/png", "image/jpeg", "image/gif", "image/bmp", "image/webp", "image/avif", "image/svg+xml", "image/tiff", "image/heic", "image/heif", "image/jxl"],
            [root.appCategory.VideoPlayer]: ["video/mp4", "video/x-matroska", "video/webm", "video/avi", "video/mpeg", "video/quicktime", "video/x-msvideo"],
            [root.appCategory.MusicPlayer]: ["audio/mpeg", "audio/x-flac", "audio/wav", "audio/ogg", "audio/aac", "audio/webm"],
            [root.appCategory.PDFReader]: ["application/pdf", "application/x-ext-pdf", "application/x-bzpdf", "application/x-gzpdf", "application/vnd.comicbook-rar", "application/vnd.comicbook+zip"],
            [root.appCategory.Mail]: ["x-scheme-handler/mailto"],
            [root.appCategory.Calendar]: ["text/calendar", "x-scheme-handler/calendar", "x-scheme-handler/webcal", "x-scheme-handler/webcals"],
            [root.appCategory.Maps]: ["x-scheme-handler/geo"],
            [root.appCategory.WordProcessor]: ["application/vnd.openxmlformats-officedocument.wordprocessingml.document", "application/msword", "application/vnd.oasis.opendocument.text", "application/rtf"],
            [root.appCategory.Spreadsheet]: ["application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "application/vnd.ms-excel", "application/vnd.oasis.opendocument.spreadsheet", "text/csv"],
            [root.appCategory.Presentation]: ["application/vnd.openxmlformats-officedocument.presentationml.presentation", "application/vnd.ms-powerpoint", "application/vnd.oasis.opendocument.presentation"],
            [root.appCategory.ArchiveManager]: ["application/zip", "application/x-tar", "application/x-7z-compressed", "application/x-rar", "application/gzip", "application/x-bzip2", "application/x-xz"],
            [root.appCategory.Terminal]: ["terminal"] // Special
        })

    readonly property string shellChooserId: "alpe-open"
    readonly property string shellChooserLabel: I18n.tr("Alpe chooser")
    readonly property string terminalsListPath: (Quickshell.env("XDG_CONFIG_HOME") || (Quickshell.env("HOME") + "/.config")) + "/xdg-terminals.list"

    function stripDesktopSuffix(id) {
        return (id || "").replace(/\.desktop$/, "");
    }

    function lookupEntry(appId) {
        const bare = stripDesktopSuffix(appId);
        return DesktopEntries.byId(bare) || DesktopEntries.heuristicLookup(appId) || DesktopEntries.heuristicLookup(bare);
    }

    // NoDisplay handlers stay hidden like in the launcher, except the shell's own (notepad)
    function isShellOwn(appId) {
        return stripDesktopSuffix(appId).startsWith(Brand.appId.toLowerCase() + ".");
    }

    function getAppDisplayName(appId) {
        if (stripDesktopSuffix(appId) === root.shellChooserId) {
            return root.shellChooserLabel;
        }
        const bare = stripDesktopSuffix(appId);
        const name = lookupEntry(appId)?.name?.trim();
        if (name && stripDesktopSuffix(name) !== bare)
            return name;
        // Fehlt der Programmname, steht der kennzeichnende Teil der Kennung vor der Herkunft.
        const parts = /^([^\s./]+(?:\.[^\s./]+)+)\.([^\s./]+)$/.exec(bare);
        return parts ? parts[2] + " (" + parts[1] + ")" : bare;
    }

    function getAppIcon(appId) {
        return lookupEntry(appId)?.icon || "";
    }

    function entryFor(id, name, icon) {
        const value = stripDesktopSuffix(id);
        const title = name?.trim();
        const fromId = !title || stripDesktopSuffix(title) === value;
        return {
            name: fromId ? getAppDisplayName(id) : title,
            fromId: fromId,
            value: value,
            icon: icon || getAppIcon(id)
        };
    }

    function withShellChooser(entries) {
        const filtered = (entries || []).filter(e => e.value !== root.shellChooserId);
        return [
            {
                name: root.shellChooserLabel,
                value: root.shellChooserId,
                icon: "material:apps"
            }
        ].concat(filtered);
    }

    function setModel(category, entries) {
        // Die Kennung liegt bereits ohne .desktop vor. Doppelte Einträge
        // können daher schon aus der ersten Menüliste stammen.
        const merged = [];
        const positions = new Map();
        for (const entry of entries) {
            if (!positions.has(entry.value)) {
                positions.set(entry.value, merged.length);
                merged.push(entry);
                continue;
            }
            const index = positions.get(entry.value);
            const old = merged[index];
            // Ein Treffer aus dem Startmenü behält seinen Namen. Für eine blosse
            // Kennung kann die Antwort des Dienstes den Namen noch nachliefern.
            if (old.fromId && !entry.fromId)
                merged[index] = Object.assign({}, entry, {icon: entry.icon || old.icon});
        }
        const models = Object.assign({}, root.categoryModels);
        models[category] = category === root.appCategory.Terminal ? merged : withShellChooser(merged);
        root.categoryModels = models;
    }

    function mergeEntries(category, entries) {
        const existing = root.categoryModels[category] || [];
        if (existing.length || entries.length)
            setModel(category, existing.concat(entries));
    }

    function setCurrentId(category, id) {
        const ids = Object.assign({}, root.currentIds);
        ids[category] = stripDesktopSuffix(id);
        root.currentIds = ids;
    }

    function readId(category) {
        return category + ":" + root.readGroup;
    }

    function ownsReply(mimeType, callbackId) {
        const category = parseInt(callbackId, 10);
        return root.readGroup !== 0 && callbackId === root.readId(category) && root.mimeMapping[category]?.[0] === mimeType;
    }

    function applyInitialDefault(category, id) {
        // Pro Seite gibt es genau eine Leseanfrage je Kategorie.
        if (!root.currentIds[category])
            setCurrentId(category, id);
    }

    function chooseApplication(category, id) {
        setCurrentId(category, id);
        DesktopService.setDefaultAppForMimes(root.mimeMapping[category], id, category.toString());
    }

    function categoryEntries(categoryName) {
        const apps = AppSearchService.getVisibleApplications() || [];
        return apps.filter(app => (app.categories || []).includes(categoryName) && (app.id || app.execString))
            .map(app => entryFor(app.id || app.execString, app.name));
    }

    function displayNames(entries) {
        const seen = new Set();
        const duplicates = new Set();
        for (const entry of entries) {
            if (seen.has(entry.name))
                duplicates.add(entry.name);
            seen.add(entry.name);
        }
        return entries.map(entry => {
            if (!duplicates.has(entry.name))
                return entry.name;
            // Auch der zusammengesetzte Name kann bereits ein echter Programmname sein.
            let label = entry.name + " (" + entry.value + ")";
            if (seen.has(label)) {
                const alternative = entry.name + " · " + entry.value;
                label = alternative;
                for (let number = 2; seen.has(label); ++number)
                    label = alternative + " (" + number + ")";
            }
            seen.add(label);
            return label;
        });
    }

    function namedChoices(entries) {
        const names = displayNames(entries);
        return {names: names, byId: new Map(entries.map((entry, i) => [entry.value, names[i]]))};
    }

    Component.onCompleted: {
        root.readGroup = DesktopService.nextMimeReadGroup();
        Object.values(root.appCategory).forEach(category => {
            switch (category) {
            case root.appCategory.Terminal:
                // Terminals have no MIME type; xdg-terminal-exec reads xdg-terminals.list instead
                setModel(category, categoryEntries("TerminalEmulator"));
                return;
            case root.appCategory.WebBrowser:
                // Menu category only: anything that registers an https handler would otherwise qualify
                setModel(category, categoryEntries("WebBrowser"));
                DesktopService.getDefaultApp(root.mimeMapping[category][0], root.readId(category));
                return;
            case root.appCategory.FileManager:
                // Seed from the menu category so Kate does not lead just because it opens folders
                setModel(category, categoryEntries("FileManager"));
                break;
            }
            DesktopService.getDefaultApp(root.mimeMapping[category][0], root.readId(category));
            DesktopService.getHandlersForMimeType(root.mimeMapping[category][0], root.readId(category));
            DesktopService.getAppsForMimeType(root.mimeMapping[category][0], root.readId(category));
        });
    }

    function setDefaultTerminal(terminalId) {
        const id = stripDesktopSuffix(terminalId) + ".desktop";
        const rest = terminalsList.text().split("\n").map(l => l.trim()).filter(l => l && l !== id);
        terminalsList.setText([id].concat(rest).join("\n") + "\n");
        setCurrentId(root.appCategory.Terminal, id);
    }

    FileView {
        id: terminalsList
        path: root.terminalsListPath
        printErrors: false
        atomicWrites: true
        onLoaded: {
            const first = text().split("\n").map(l => l.trim()).find(l => l && !l.startsWith("#"));
            if (first) {
                root.setCurrentId(root.appCategory.Terminal, first);
            }
        }
        onLoadFailed: error => {
            if (error !== FileViewError.FileNotFound) {
                root.log.warn("Failed to read xdg-terminals.list:", error);
            }
        }
        onSaveFailed: error => root.log.error("Failed to write xdg-terminals.list:", error)
    }

    Connections {
        target: DesktopService

        function onGetHandlersForMimeResult(mimeType, apps, callbackId) {
            if (!root.ownsReply(mimeType, callbackId))
                return;
            root.mergeEntries(parseInt(callbackId), (apps || []).filter(app => app.id).map(app => root.entryFor(app.id, app.name, app.icon)));
        }

        function onGetAppsForMimeResult(mimeType, appIds, callbackId) {
            if (!root.ownsReply(mimeType, callbackId))
                return;
            root.mergeEntries(parseInt(callbackId), (appIds || []).filter(id => root.isShellOwn(id)).map(id => root.entryFor(id)));
        }

        function onGetDefaultAppResult(mimeType, desktopFileId, callbackId) {
            if (!root.ownsReply(mimeType, callbackId))
                return;
            if (!desktopFileId) {
                root.log.info("No default app found for MIME type:", mimeType);
                return;
            }
            root.applyInitialDefault(parseInt(callbackId), desktopFileId);
        }
    }

    component AppSelector: SettingsDropdownRow {
        property int category: -1
        readonly property var entries: root.categoryModels[category] || []
        readonly property var programNames: root.namedChoices(entries)
        options: programNames.names
        optionLabels: programNames.byId
        requireValueLabel: true
        wrapCurrentLabel: true
        optionValues: entries.map(opt => opt.value)
        optionImages: entries.map(opt => opt.icon || "")
        enabled: options.length > 0
        emptyText: options.length > 0 ? I18n.tr("Unset", "Unset") : ""
        currentValue: root.currentIds[category] || ""
        onValueChanged: id => {
            if (!id) {
                return;
            }
            if (category === root.appCategory.Terminal) {
                root.setDefaultTerminal(id);
                return;
            }
            root.chooseApplication(category, id);
        }
    }

    SettingsPage {
        id: mainColumn

        SettingsCard {
            settingKey: "defaultAppsInternet"
            tags: ["browser", "mail", "email", "web"]
            title: I18n.tr("Internet", "Internet")
            iconName: "public"

            AppSelector {
                text: I18n.tr("Web browser")
                tags: ["web", "browser", "internet", "links", "html"]
                category: root.appCategory.WebBrowser
            }

            AppSelector {
                text: I18n.tr("Mail", "Mail")
                category: root.appCategory.Mail
                tags: ["mail", "email", "mailto"]
            }

            AppSelector {
                text: I18n.tr("Maps", "Maps")
                category: root.appCategory.Maps
                tags: ["maps", "geo", "location"]
            }
        }

        SettingsCard {
            settingKey: "defaultAppsUtilities"
            tags: ["file", "manager", "terminal", "editor", "archive", "zip"]
            title: I18n.tr("Utilities", "Utilities")
            iconName: "terminal"

            AppSelector {
                text: I18n.tr("File manager")
                tags: ["file", "manager", "directory", "sftp"]
                category: root.appCategory.FileManager
            }
            AppSelector {
                text: I18n.tr("Terminal", "Terminal")
                category: root.appCategory.Terminal
                tags: ["terminal", "console", "xdg-terminal-exec"]
            }
            AppSelector {
                text: I18n.tr("Calendar", "Calendar")
                category: root.appCategory.Calendar
                tags: ["calendar", "events"]
            }
            AppSelector {
                text: I18n.tr("Archive manager", "default app selector label for archive manager program for zip and tar files")
                category: root.appCategory.ArchiveManager
                tags: ["archive", "zip", "tar", "compress"]
            }
        }

        SettingsCard {
            settingKey: "defaultAppsDocuments"
            tags: ["pdf", "text", "reader", "office", "word", "spreadsheet", "presentation"]
            title: I18n.tr("Documents", "Documents")
            iconName: "edit_document"

            AppSelector {
                text: I18n.tr("Text editor")
                category: root.appCategory.TextEditor
                tags: ["text", "editor"]
            }
            AppSelector {
                text: I18n.tr("PDF reader")
                category: root.appCategory.PDFReader
                tags: ["pdf", "reader"]
            }
            AppSelector {
                text: I18n.tr("Word processor", "default app selector label for word processor program")
                category: root.appCategory.WordProcessor
                tags: ["word", "document", "docs", "office", "writer"]
            }
            AppSelector {
                text: I18n.tr("Spreadsheet", "default app selector label for spreadsheet program")
                category: root.appCategory.Spreadsheet
                tags: ["spreadsheet", "excel", "calc", "csv", "office"]
            }
            AppSelector {
                text: I18n.tr("Presentation", "default app selector label for slide presentation program, not presentation mode")
                category: root.appCategory.Presentation
                tags: ["presentation", "powerpoint", "ppt", "slides", "office"]
            }
        }

        SettingsCard {
            settingKey: "defaultAppsMultimedia"
            tags: ["image", "video", "music", "viewer", "player"]
            title: I18n.tr("Multimedia", "Multimedia")
            iconName: "movie"
            AppSelector {
                text: I18n.tr("Image viewer")
                category: root.appCategory.ImageViewer
                tags: ["image", "viewer"]
            }
            AppSelector {
                text: I18n.tr("Video player")
                category: root.appCategory.VideoPlayer
                tags: ["video", "player"]
            }
            AppSelector {
                text: I18n.tr("Music player")
                category: root.appCategory.MusicPlayer
                tags: ["music", "player", "audio"]
            }
        }
    }
}
