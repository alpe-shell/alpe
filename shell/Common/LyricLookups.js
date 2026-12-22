.pragma library

// Merkt sich je Titel, ob die Anbieter schon gefragt wurden. Eine Frage verrät jedes Mal, was gerade
// läuft; darum gibt es sie pro Titel einmal und nach einem Fehler nur wenige Male in wachsendem Abstand.
var LIMIT = 200;
var MAX_TRIES = 3;
var RETRY_BASE_MS = 30000;
var RETRY_FACTOR = 4;

function create() {
    return new Map();
}

function songKey(query) {
    return JSON.stringify([
        (query.title || "").trim().toLowerCase(),
        (query.artist || "").trim().toLowerCase(),
        (query.album || "").trim().toLowerCase(),
        query.fileUrl || "",
        query.providers || []
    ]);
}

function mayAsk(memory, query, foundLocally, now) {
    if (!query || !(query.providers || []).length)
        return false;
    const entry = memory.get(songKey(query));
    if (!entry)
        return true;
    // Manche Player melden die Länge erst nach dem Titel; mit ihr ist die Suche eine andere.
    if (entry.duration === 0 && query.duration > 0)
        return true;
    if (entry.outcome === "found")
        return !foundLocally;
    if (entry.outcome === "none" || entry.tries >= MAX_TRIES)
        return false;
    if (entry.outcome === "error")
        return now >= entry.at + RETRY_BASE_MS * Math.pow(RETRY_FACTOR, entry.tries - 1);
    return true;
}

function begin(memory, query, now) {
    const key = songKey(query);
    const before = memory.get(key);
    const duration = query.duration || 0;
    const renewed = before && before.duration === 0 && duration > 0;
    memory.delete(key);
    memory.set(key, {
        outcome: "open",
        tries: before && !renewed ? before.tries + 1 : 1,
        duration: before && !renewed ? before.duration : duration,
        at: now
    });
    while (memory.size > LIMIT)
        memory.delete(memory.keys().next().value);
}

function finish(memory, query, outcome, now) {
    const entry = memory.get(songKey(query));
    if (!entry)
        return;
    entry.outcome = outcome;
    entry.at = now;
}

// Ohne Verbindung zum Dienst ging nichts hinaus; der Versuch zählt nicht.
function forget(memory, query) {
    memory.delete(songKey(query));
}

function failed(memory, query) {
    return memory.get(songKey(query))?.outcome === "error";
}
