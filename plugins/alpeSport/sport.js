.pragma library

// Hilfen fuer den Sport-Tab: Datum, Anzeige und Favoriten. Ohne Theme, damit die Datei rein bleibt.

const WEEKDAYS = ["So", "Mo", "Di", "Mi", "Do", "Fr", "Sa"];
const WEEKDAYS_LONG = ["Sonntag", "Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag"];
const MONTHS = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"];

function pad(n) {
    return n < 10 ? "0" + n : String(n);
}

function midnight(d) {
    return new Date(d.getFullYear(), d.getMonth(), d.getDate());
}

function addDays(d, n) {
    return new Date(d.getFullYear(), d.getMonth(), d.getDate() + n);
}

function isoDate(d) {
    return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate());
}

function dayDiff(d, ref) {
    return Math.round((midnight(d).getTime() - midnight(ref).getTime()) / 86400000);
}

// "Heute", "Morgen", "Fr 21.11."
function dayLabel(d, ref) {
    const diff = dayDiff(d, ref || new Date());
    if (diff === 0)
        return "Heute";
    if (diff === -1)
        return "Gestern";
    if (diff === 1)
        return "Morgen";
    return WEEKDAYS[d.getDay()] + " " + pad(d.getDate()) + "." + pad(d.getMonth() + 1) + ".";
}

// "Mittwoch, 18. November"
function longDay(d, ref) {
    const diff = dayDiff(d, ref || new Date());
    const base = WEEKDAYS_LONG[d.getDay()] + ", " + d.getDate() + ". " + MONTHS[d.getMonth()];
    if (diff === 0)
        return "Heute · " + base;
    if (diff === 1)
        return "Morgen · " + base;
    if (diff === -1)
        return "Gestern · " + base;
    return base;
}

function clock(iso) {
    if (!iso)
        return "–";
    const d = new Date(iso);
    return pad(d.getHours()) + ":" + pad(d.getMinutes());
}

// Zeitpunkt eines Datenstands: heute nur die Uhrzeit, sonst mit Datum («21.12., 18:30»)
function stamp(iso, now) {
    const d = new Date(iso);
    if (!iso || isNaN(d.getTime()))
        return "";
    return (dayDiff(d, new Date(now)) === 0 ? "" : pad(d.getDate()) + "." + pad(d.getMonth() + 1) + "., ") + clock(iso);
}

function startDay(match) {
    return match && match.start ? midnight(new Date(match.start)) : null;
}

// ---------------------------------------------------------------- Abruftakt
// Alle Zeiten in Millisekunden; «now» kommt vom Aufrufer, damit Tests ihre eigene Uhr stellen.
const MINUTE = 60000;
const HOUR = 60 * MINUTE;

// Wettbewerbe des Hilfsprogramms. Sie stehen fest; ein Abruf reicht für Dienst, Karte und Tab.
const shared = {
    "leagues": []
};

// live · old (lief beim letzten Stand) · due (beginnt in zehn Minuten oder sollte laufen) · later
// · open (verschoben, ohne Zeit) · done
function phase(match, now) {
    if (match.status === "live" || match.status === "old")
        return match.status;
    if (match.status === "post" || match.status === "canceled")
        return "done";
    const start = match.status === "pre" && !match.timeUnknown ? Date.parse(match.start) : NaN;
    if (isNaN(start))
        return "open";
    return start - now > 10 * MINUTE ? "later" : "due";
}

// Wie lange bis zur nächsten Abfrage, nach der Lage dieser Spiele. Ohne laufendes Spiel nie im
// schnellen Takt; ohne Spiel erst wieder am nächsten Tag, spätestens nach drei Stunden.
function nextPoll(matches, now, liveMs) {
    let wait = Math.min(3 * HOUR, addDays(new Date(now), 1).getTime() + MINUTE - now);
    for (const match of matches || []) {
        const left = Date.parse(match.start) - now;
        switch (phase(match, now)) {
        case "live":
            return liveMs;
        case "old":
            wait = Math.min(wait, 5 * MINUTE);
            break;
        case "due":
            // Bis zum Beginn warten, danach jede Minute nachsehen; bleibt der Beginn aus, seltener.
            wait = Math.min(wait, left > 0 ? left : left > -30 * MINUTE ? MINUTE : left > -3 * HOUR ? 5 * MINUTE : 30 * MINUTE);
            break;
        case "later":
            wait = Math.min(wait, HOUR, left - 10 * MINUTE);
            break;
        case "open":
            // Ohne Anspielzeit steht der Beginn auf Mittag; ab dann kann jederzeit ein Resultat kommen.
            wait = Math.min(wait, match.status === "pre" && match.timeUnknown && left <= 0 ? 5 * MINUTE : 30 * MINUTE);
        }
    }
    return Math.max(MINUTE, wait);
}

// Nach Fehlern wachsende Abstände bis 30 Minuten: ohne Verbindung ab 1, bei gestörter Quelle ab
// 2 Minuten; läuft ein Spiel, das wir zeigen, höchstens 5 Minuten.
function retryDelay(failures, offline, live) {
    const wait = (offline ? 1 : 2) * MINUTE * Math.pow(2, Math.min(10, Math.max(0, failures - 1)));
    return Math.min(wait, live ? 5 * MINUTE : 30 * MINUTE);
}

// ---------------------------------------------------------------- Zustand der Quellen
// Wie LIVE_KEEP im Hilfsprogramm: Danach gilt ein Livestand nicht mehr als laufend.
const LIVE_KEEP = 5 * MINUTE;

// Das Hilfsprogramm beschriftet alte Livestände selbst. Bleibt seine Antwort aus, übernimmt das die
// Oberfläche: Resultat ja, aber mit seinem Zeitpunkt und nicht mehr als laufend.
function agedMatch(match, updated, now) {
    // Ein Stand aus der Zukunft (Uhr zurückgestellt) sagt ebenso wenig über das laufende Spiel.
    if (!match || match.status !== "live" || !(Math.abs(now - Date.parse(updated)) > LIVE_KEEP))
        return match;
    const text = stamp(updated, now);
    return Object.assign({}, match, {
        "status": "old",
        "label": "Stand " + (text.indexOf(",") > 0 ? text.split(",")[0] : text)
    });
}

// Dasselbe für eine ganze Antwort (Tag, Wettbewerb oder Spieldetail); ohne Änderung dasselbe Objekt.
function aged(data, now) {
    if (!data || !data.updated)
        return data;
    let changed = false;
    const one = match => {
        const next = agedMatch(match, data.updated, now);
        changed = changed || next !== match;
        return next;
    };
    const out = Object.assign({}, data);
    if (data.match)
        out.match = one(data.match);
    if (data.matches)
        out.matches = Array.from(data.matches).map(one);
    if (data.leagues)
        out.leagues = Array.from(data.leagues).map(league => Object.assign({}, league, {
                "matches": Array.from(league.matches || []).map(one)
            }));
    return changed ? out : data;
}

// Was zu den Quellen zu sagen ist. «lasting»: Der Anbieter hat den Zugang geschlossen; das steht beim
// Wettbewerb und in einer leeren Tagesansicht, nicht jeden Tag über den Spielen der anderen (overview).
function sourceProblems(data, overview) {
    const list = Array.from((data && data.problems) || []);
    return overview ? list.filter(p => !p.lasting) : list;
}

// Ein Satz je Anbieter, dazu der Zeitpunkt der gezeigten Daten, wenn sie von früher sind.
function problemText(data, now, overview) {
    return sourceProblems(data, overview).map(p => p.text + (p.since ? " Stand " + stamp(p.since, now) + "." : "")).join(" ");
}

// «Stand» im Kopf der Seite. Ohne Daten oder wenn problemText schon den Zeitpunkt älterer Daten nennt, bleibt er
// weg: «updated» wäre dann nur der Zeitpunkt der letzten Abfrage. Fehlt der Hinweis, weil das Hilfsprogramm selbst nicht
// antwortet (unexplained), steht hier der älteste Zeitpunkt.
function headerStamp(data, now, overview, unexplained) {
    if (!data || data.refused)
        return "";
    const old = sourceProblems(data, overview).map(p => p.since).filter(since => since).sort();
    if (old.length > 0 && !unexplained)
        return "";
    const text = stamp(old[0] ?? data.updated, now);
    return text ? "Stand " + text : "";
}

// Eine Ablehnung ist kein Fehler von alpe und steht deshalb nicht in der Fehlerfarbe.
function onlyRefused(data, overview) {
    const list = sourceProblems(data, overview);
    return list.length > 0 && list.every(p => p.kind === "refused");
}

// Vorschau in der Leiste: ab drei Stunden vor Beginn bis 30 Minuten danach
function isUpcoming(match, now) {
    if (match.status !== "pre" || !match.start || match.timeUnknown)
        return false;
    const left = Date.parse(match.start) - now;
    return left <= 3 * HOUR && left > -30 * MINUTE;
}

// Wann sich die Vorschau das nächste Mal ändert; 0, wenn keine Änderung ansteht
function upcomingChange(matches, now) {
    let wait = 0;
    for (const match of matches || []) {
        if (match.status !== "pre" || !match.start || match.timeUnknown)
            continue;
        const start = Date.parse(match.start);
        for (const at of [start - 3 * HOUR, start + 30 * MINUTE]) {
            if (at > now && (wait === 0 || at - now < wait))
                wait = at - now;
        }
    }
    return wait;
}

function hasScore(match) {
    return match && (match.status === "live" || match.status === "old" || match.status === "post") &&match.home.score !== "" && match.away.score !== "";
}

// Mittelteil einer Zeile: Spielstand oder Anstosszeit
function centerText(match) {
    if (hasScore(match))
        return match.home.score + " – " + match.away.score;
    if (match.status === "postponed")
        return "Versch.";
    if (match.status === "canceled")
        return "Abges.";
    if (match.timeUnknown)
        return "–:–";
    return clock(match.start);
}

// Kurztext links in der Zeile (FotMob: Minute, «HZ», «Ende»)
function statusText(match) {
    if (match.status === "live")
        return match.label || "Live";
    if (match.status === "post")
        return match.label || "Ende";
    if (match.status === "pre")
        return clock(match.start);
    return match.label || "";
}

// Kurzform fuer die schmale Statusspalte
function shortLabel(label) {
    return (label || "").replace(/(\d)\. Drittel/, "$1. Dr.").replace("Verlängerung", "Verl.").replace("Penaltyschiessen", "Pen.").replace("Unterbrochen", "Unterbr.").replace(/^Stand /, "St. ");
}

function penaltiesText(match) {
    if (match.home && match.home.penalties !== undefined && match.away && match.away.penalties !== undefined)
        return "n.P. " + match.home.penalties + ":" + match.away.penalties;
    return "";
}

function favKey(match, side) {
    const team = match[side];
    return match.sport + ":" + team.id;
}

function teamKey(sport, team) {
    return sport + ":" + (team ? team.id : "");
}

function isFavoriteMatch(match, favorites) {
    if (!favorites || favorites.length === 0)
        return false;
    return favorites.indexOf(favKey(match, "home")) >= 0 || favorites.indexOf(favKey(match, "away")) >= 0;
}

function toggled(list, key) {
    const out = (list || []).slice();
    const at = out.indexOf(key);
    if (at >= 0)
        out.splice(at, 1);
    else
        out.push(key);
    return out;
}

// Spiele eines Wettbewerbs nach Tagen gruppieren: [{day: Date, matches: [...]}]
function groupByDay(matches) {
    const groups = [];
    let current = null;
    for (const m of matches || []) {
        const day = startDay(m);
        if (!day)
            continue;
        if (!current || current.day.getTime() !== day.getTime()) {
            current = {
                "day": day,
                "matches": []
            };
            groups.push(current);
        }
        current.matches.push(m);
    }
    return groups;
}

// Gruppe, an die die Liste beim Oeffnen springt: Live, sonst heute oder der naechste Spieltag
function focusGroup(groups, ref) {
    const today = midnight(ref || new Date()).getTime();
    for (let i = 0; i < groups.length; i++) {
        if (groups[i].matches.some(m => m.status === "live"))
            return i;
    }
    for (let i = 0; i < groups.length; i++) {
        if (groups[i].day.getTime() >= today)
            return i;
    }
    return Math.max(0, groups.length - 1);
}

function optionKey(leagueId) {
    return "liga_" + leagueId.replace(/\./g, "_");
}

function eventIcon(type, sport) {
    switch (type) {
    case "goal":
    case "penalty":
        return sport === "hockey" ? "sports_hockey" : sport === "basketball" ? "sports_basketball" : "sports_soccer";
    case "owngoal":
        return "sports_soccer";
    case "penmiss":
        return "block";
    case "sub":
        return "swap_vert";
    case "penaltymin":
        return "timer";
    case "var":
        return "videocam";
    }
    return "";
}

function formatAttendance(n) {
    if (!n)
        return "";
    return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, "’");
}

// Alpe: Reihenfolge der Wettbewerbe aus den Sport-Einstellungen (Liste von Kennungen).
// Unbekannte oder neue Wettbewerbe folgen in der Reihenfolge des Hilfsprogramms.
// ESPN ist ab Werk ausgeschaltet (Schlüssel «espn» der Plugin-Daten): Dann fallen seine Wettbewerbe überall weg.
// Auswahl, Reihenfolge und Favoriten bleiben gespeichert und gelten nach dem Einschalten wieder.
function usable(leagues, espn) {
    return Array.from(leagues || []).filter(l => espn === true || l.provider !== "ESPN");
}

function ordered(leagues, order) {
    const list = (leagues || []).slice();
    if (!order || !order.length)
        return list;
    const rank = id => {
        const at = order.indexOf(id);
        return at < 0 ? 1000 + list.findIndex(l => l.id === id) : at;
    };
    return list.sort((a, b) => rank(a.id) - rank(b.id));
}

// Streaming-Link je Wettbewerb: nur http(s) gilt
function streamFor(streams, leagueId) {
    const s = (streams || {})[leagueId];
    return s && /^https?:\/\//.test(s.url || "") ? s : null;
}

// Alpe: Bezeichnungen der Mannschaften für knappe Zeilen. Verbindliche Reihenfolge: voller Name,
// Kurzname, Kürzel – jeweils nur so, wie die Daten sie liefern, nie gekürzt oder erfunden.
// Verglichen wird nach Unicode-NFC ohne Gross-/Kleinschreibung: «Süd» als ein Zeichen und als
// «u» mit Trema gilt als dieselbe Bezeichnung.
function nameKey(text) {
    return String(text || "").normalize("NFC").toLowerCase().replace(/\s+/g, " ").trim();
}

function teamIdentity(sport, team) {
    if (team && team.id)
        return (sport || "") + ":" + team.id;
    return "name:" + nameKey(team ? team.name || team.short || team.abbr : "");
}

// Name, Kurzname und Kürzel in dieser Reihenfolge, ohne leere und doppelte Einträge.
function teamLabels(team) {
    const out = [];
    const keys = [];
    for (const text of [team ? team.name : "", team ? team.short : "", team ? team.abbr : ""]) {
        const label = String(text || "").replace(/\s+/g, " ").trim();
        const key = nameKey(label);
        if (key && keys.indexOf(key) < 0) {
            out.push(label);
            keys.push(key);
        }
    }
    return out;
}

// Je Spiel {home: [...], away: [...]}: die Bezeichnungen, die keine andere Mannschaft der Karte
// als Name, Kurzname oder Kürzel trägt. Der Gegner zählt immer als andere Mannschaft, eine
// Mannschaft in zwei Spielen derselben Karte nicht.
function distinctLabels(matches) {
    const entries = (matches || []).map(match => ({
        "home": {
            "id": teamIdentity(match.sport, match.home),
            "labels": teamLabels(match.home)
        },
        "away": {
            "id": teamIdentity(match.sport, match.away),
            "labels": teamLabels(match.away)
        }
    }));
    const taken = (own, opponent) => {
        const keys = [];
        for (const entry of entries) {
            for (const other of [entry.home, entry.away]) {
                if (other === own || (other !== opponent && other.id === own.id))
                    continue;
                for (const label of other.labels)
                    keys.push(nameKey(label));
            }
        }
        return keys;
    };
    return entries.map(entry => {
        const homeTaken = taken(entry.home, entry.away);
        const awayTaken = taken(entry.away, entry.home);
        return {
            "home": entry.home.labels.filter(label => homeTaken.indexOf(nameKey(label)) < 0),
            "away": entry.away.labels.filter(label => awayTaken.indexOf(nameKey(label)) < 0)
        };
    });
}

// Erste Bezeichnung, die in die Breite passt; measure(text) liefert die Textbreite in Pixeln.
function fittingLabel(labels, width, measure) {
    for (const label of labels || []) {
        if (measure(label) <= width)
            return label;
    }
    return "";
}

// Muss ein Name doch gekürzt werden, dann vorne, wenn beide Namen gleich beginnen: der Rest ab
// dem ersten unterscheidenden ganzen Wort («Vereinigung Süd Oberdorf» → «Oberdorf»); sonst leer.
function distinctTail(name, other) {
    const words = String(name || "").replace(/\s+/g, " ").trim().split(" ");
    const others = String(other || "").replace(/\s+/g, " ").trim().split(" ");
    let i = 0;
    while (i < words.length - 1 && i < others.length && nameKey(words[i]) === nameKey(others[i]))
        ++i;
    return i > 0 ? words.slice(i).join(" ") : "";
}

// Relativer Kontrast zweier Farben (sRGB, Zuschlag 0,05) und die erste ausreichend lesbare
// Farbe aus einer Liste von Theme-Rollen; sonst die lesbarste.
function luminance(c) {
    const linear = v => v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
    return c ? 0.2126 * linear(c.r) + 0.7152 * linear(c.g) + 0.0722 * linear(c.b) : 0;
}

function contrast(a, b) {
    const la = luminance(a);
    const lb = luminance(b);
    return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05);
}

function readableOn(background, candidates, target) {
    let best = candidates[0];
    for (const candidate of candidates) {
        if (contrast(candidate, background) >= (target || 4.5))
            return candidate;
        if (contrast(candidate, background) > contrast(best, background))
            best = candidate;
    }
    return best;
}
