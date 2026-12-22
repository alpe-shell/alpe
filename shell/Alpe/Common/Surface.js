.pragma library

function foregroundAlpha(enabled, opacity) {
    if (!enabled)
        return 0;
    if (typeof opacity !== "number" || !isFinite(opacity))
        return 1;
    return Math.max(0, Math.min(1, opacity));
}

// Ohne wirksame Unschärfe dürfen Fenster dahinter nicht lesbar werden.
// Die Begrenzung gilt nur beim Zeichnen. Sie verändert keine Einstellung.
function materialOpacity(blur, requested, minimum) {
    if (!blur || !Number.isFinite(requested) || !Number.isFinite(minimum))
        return 1;
    return Math.min(1, Math.max(0, minimum, requested));
}

function isFloatingWindow(item) {
    for (let current = item; current; current = current.parent) {
        if (typeof current.isFloatingWindowSurface === "boolean")
            return current.isFloatingWindowSurface;
        if (current.disablePopupTransparency === true)
            return true;
    }
    return false;
}
