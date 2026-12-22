.pragma library

function breaksRun(entry, state) {
    if (state === false)
        return true;
    const id = entry?.widgetId ?? "";
    return id === "spacer" || id === "separator";
}

// Referenz 0.19 S. 24: WLAN, Bluetooth und Akku teilen sich eine Fläche. Steht der Systemtray direkt neben der
// Statusanzeige, bilden beide auch im Stil «pills» eine gemeinsame Kapsel; alle anderen Elemente bleiben einzeln.
var statusGroup = ["systemTray", "controlCenterButton"];

function resolveStatusGroup(entries, participating) {
    const count = entries?.length ?? 0;
    const roles = new Array(count).fill("solo");
    let previous = -1;
    for (let i = 0; i < count; i++) {
        const state = participating?.[i];
        if (state === null || state === undefined)
            continue;
        if (previous >= 0 && state === true && participating[previous] === true) {
            const pair = [entries[previous]?.widgetId ?? "", entries[i]?.widgetId ?? ""];
            if (pair[0] !== pair[1] && statusGroup.indexOf(pair[0]) >= 0 && statusGroup.indexOf(pair[1]) >= 0
                    && roles[previous] === "solo") {
                roles[previous] = "first";
                roles[i] = "last";
            }
        }
        previous = i;
    }
    return roles;
}

function resolve(entries, participating) {
    const count = entries?.length ?? 0;
    const roles = new Array(count).fill("solo");
    let run = [];
    const close = () => {
        if (run.length > 1) {
            roles[run[0]] = "first";
            roles[run[run.length - 1]] = "last";
            for (let i = 1; i < run.length - 1; i++)
                roles[run[i]] = "middle";
        }
        run = [];
    };
    for (let i = 0; i < count; i++) {
        const state = participating?.[i];
        if (state === null || state === undefined)
            continue;
        if (breaksRun(entries[i], state)) {
            close();
            continue;
        }
        run.push(i);
    }
    close();
    return roles;
}
