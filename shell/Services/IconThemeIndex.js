.pragma library

// Ein Symbolsatz bringt schnell 20 000 Namen und über 100 000 Dateien mit. Beim Sammeln steht darum je Name nur eine Zahl
// (Ordner und Endung), kein Pfad. Fertig ist das Verzeichnis Text in Eimern statt ein Objekt je Name: Qt führt für jede
// weitere Eigenschaft eines Objekts eine eigene Form, das kostete ein Mehrfaches der Namen selbst.
const SUFFIXES = [".svg", ".png", ".xpm"];
const BUCKETS = 256;

function create() {
    return {
        codes: Object.create(null),
        directoryIds: Object.create(null),
        directories: [],
        scores: []
    };
}

function add(index, path, searchDirs, looseDirs) {
    const separator = path.lastIndexOf("/") + 1;
    const suffix = SUFFIXES.indexOf(path.slice(-4));
    if (suffix < 0)
        return;
    const name = path.slice(separator, -4);
    if (!/^[\w.+-]+$/.test(name))
        return;
    const directory = path.substring(0, separator);
    let id = index.directoryIds[directory];
    if (id === undefined) {
        id = index.directories.length;
        index.directoryIds[directory] = id;
        index.directories.push(directory);
        index.scores.push(score(directory, searchDirs, looseDirs));
    }
    const candidate = id * SUFFIXES.length + suffix;
    const current = index.codes[name];
    if (current !== undefined && codeScore(index, candidate) <= codeScore(index, current))
        return;
    index.codes[name] = candidate;
}

function codeScore(index, code) {
    return index.scores[Math.floor(code / SUFFIXES.length)] + (code % SUFFIXES.length === 0 ? 100000 : 0);
}

function bucketOf(name) {
    let hash = 0;
    for (let i = 0; i < name.length; i++)
        hash = (hash * 31 + name.charCodeAt(i)) % 65521;
    return hash % BUCKETS;
}

// Fertiges Verzeichnis zum Nachschlagen; fallback füllt nur Namen, die in index fehlen.
function pack(index, fallback) {
    const parts = [];
    for (let i = 0; i < BUCKETS; i++)
        parts.push([""]);
    for (const name in index.codes)
        parts[bucketOf(name)].push(name + "/" + index.codes[name]);
    const offset = index.directories.length * SUFFIXES.length;
    if (fallback) {
        for (const name in fallback.codes) {
            if (index.codes[name] === undefined)
                parts[bucketOf(name)].push(name + "/" + (offset + fallback.codes[name]));
        }
    }
    return {
        directories: fallback ? index.directories.concat(fallback.directories) : index.directories,
        buckets: parts.map(entries => entries.length > 1 ? entries.join("\n") + "\n" : "")
    };
}

function find(packed, name) {
    const bucket = packed.buckets[bucketOf(name)];
    const key = "\n" + name + "/";
    const at = bucket.indexOf(key);
    if (at < 0)
        return "";
    const start = at + key.length;
    const code = parseInt(bucket.substring(start, bucket.indexOf("\n", start)));
    return packed.directories[Math.floor(code / SUFFIXES.length)] + name + SUFFIXES[code % SUFFIXES.length];
}

function chainIndex(path, searchDirs, looseDirs) {
    for (let i = 0; i < searchDirs.length; i++) {
        if (path.startsWith(searchDirs[i] + "/"))
            return i;
    }
    for (let i = 0; i < looseDirs.length; i++) {
        if (path.startsWith(looseDirs[i] + "/"))
            return searchDirs.length + i;
    }
    return searchDirs.length + looseDirs.length;
}

const LARGEST_PREFERRED_RASTER = 256;

function rasterScore(size) {
    if (size <= LARGEST_PREFERRED_RASTER)
        return LARGEST_PREFERRED_RASTER + size;
    return Math.max(0, LARGEST_PREFERRED_RASTER - size / 8);
}

function score(path, searchDirs, looseDirs) {
    let s = 0;
    if (path.includes("/apps/"))
        s += 3000000000;
    else if (path.includes("/categories/"))
        s += 1000000000;
    else if (path.includes("/places/") || path.includes("/devices/") || path.includes("/mimetypes/") || path.includes("/status/") || path.includes("/actions/"))
        s += 100000000;

    s += Math.min(99, Math.max(0, searchDirs.length + looseDirs.length - chainIndex(path, searchDirs, looseDirs))) * 1000000;

    if (path.endsWith(".svg"))
        s += 100000;

    if (path.includes("/scalable/")) {
        s += 1000;
    } else {
        const m = path.match(/\/(\d+)(?:x\d+)?(?:@\d+x)?\//);
        if (m)
            s += rasterScore(parseInt(m[1]));
    }
    return s;
}
