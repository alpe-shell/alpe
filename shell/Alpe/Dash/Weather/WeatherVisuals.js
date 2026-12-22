// Die Datenhilfe rundet Celsius und Fahrenheit getrennt aus dem Rohwert.
function forecastValue(entry, key, fahrenheit) {
    const value = entry?.[fahrenheit ? key + "F" : key];
    return Number.isFinite(value) ? value : null;
}

function forecastTemperature(entry, key, fahrenheit) {
    const value = forecastValue(entry, key, fahrenheit);
    return value == null ? "--" : value + "°";
}

function dailyTitle(period, source) {
    if (!source?.name)
        return period;
    return period + " · " + source.name + (source.place ? ", " + source.place : "");
}

// Zwischen den beiden Punkträndern bleiben zwei Durchmesser frei,
// solange die Karte das zulässt. Den übrigen Platz bekommen Kopf und Fuss.
function chartMargin(room, radius, minimum, maximum) {
    return Math.max(minimum, Math.min(maximum, Math.floor((room - radius * 8) / 2)));
}

// Ohne farbige Form kann das Symbol die volle Breite seines Felds nutzen.
function stackedIcon(width, height, detailsHeight, gap, freeLimit) {
    const room = Math.max(0, height - detailsHeight - gap);
    if (freeLimit > 0) {
        const size = Math.max(0, Math.min(width, freeLimit, room));
        return {box: size, size};
    }
    const box = Math.max(0, Math.min(width * 0.5, height * 0.42, room));
    return {box, size: box * 0.55};
}

function directionIndex(degrees) {
    if (!Number.isFinite(degrees))
        return -1;
    return Math.round(((degrees % 360) + 360) % 360 / 45) % 8;
}

// Die Zeitstempel des Anbieters sind Ortszeiten ohne Zonenkennung.
function localHour(weather, date) {
    if (!weather?.available || !date)
        return null;
    const offset = (weather.utcOffsetSeconds ?? -date.getTimezoneOffset() * 60) * 1000;
    const localDate = new Date(date.getTime() + offset);
    if (!Number.isFinite(localDate.getTime()))
        return null;
    return {hour: localDate.toISOString().slice(0, 13), offset};
}

// Ohne Versatz ist nur die zuletzt gemeldete Ortszeit bekannt. Bei einer
// Lücke die benachbarte Stunde zeigen und die Hervorhebung auslassen.
function forecastKey(weather, date, daily) {
    if (!weather?.available)
        return "";
    const local = Number.isFinite(weather.utcOffsetSeconds) ? localHour(weather, date)?.hour
        : weather.rawCurrentTime || weather.hourlyForecast?.[weather.currentHourIndex]?.rawTime;
    return typeof local === "string" ? local.slice(0, daily ? 10 : 13) : "";
}

function entryKey(entry, daily) {
    return (daily ? entry?.rawDate : entry?.rawTime?.slice(0, 13)) ?? "";
}

function forecastIndex(weather, date, daily) {
    const key = forecastKey(weather, date, daily);
    const entries = daily ? weather?.forecast : weather?.hourlyForecast;
    return indexForKey(entries, daily, key);
}

function indexForKey(entries, daily, key) {
    return key && entries ? entries.findIndex(entry => entryKey(entry, daily) === key) : -1;
}

// Ohne Umrechnung in die Rechnerzone den Abstand gelieferter Ortszeiten zählen.
function periodNumber(entry, daily) {
    const key = entryKey(entry, daily);
    if (!key)
        return null;
    const time = Date.parse(key + (daily ? "T00:00:00Z" : ":00:00Z"));
    return Number.isFinite(time) ? time / (daily ? 86400000 : 3600000) : null;
}

// Die doppelte Ortsstunde im Herbst hat zwei verschiedene Messreihen.
function rememberPage(entries, daily, index) {
    const key = entryKey(entries[index], daily);
    let first = index;
    while (first > 0 && entryKey(entries[first - 1], daily) === key)
        --first;
    return {key, occurrence: index - first};
}

function pageFor(entries, daily, key, occurrence = 0) {
    if (!key)
        return 0;
    const index = entries.findIndex(entry => entryKey(entry, daily) >= key);
    if (index < 0)
        return Math.max(0, entries.length - 1);
    if (entryKey(entries[index], daily) !== key)
        return Math.max(0, index - 1);
    return occurrence > 0 && entryKey(entries[index + occurrence], daily) === key ? index + occurrence : index;
}

function dayPrecipitation(weather, date) {
    if (!weather?.forecast?.length)
        return weather?.precipitationProbability ?? null;
    const index = forecastIndex(weather, date, true);
    return weather.forecast[index]?.precipitationProbability ?? null;
}

// Die Anzeige braucht nur die Uhrzeit. Ein fester Januartag vermeidet
// die Umrechnung einer gültigen Ortsstunde am Umstellungstag des Rechners.
function clockTime(raw) {
    const time = /T([01][0-9]|2[0-3]):([0-5][0-9])/.exec(raw);
    return time ? new Date(2000, 0, 15, Number(time[1]), Number(time[2])) : null;
}

// Nach Mitternacht kann das richtige Zeitpaar bereits in der Vorhersage stehen.
function sunTimesForDay(weather, date, calculate) {
    if (!weather?.available || !date)
        return null;
    // WeatherData meldet einen unbekannten Versatz als null. Dann sind die
    // Uhrzeiten am Beobachtungsort bekannt, seine Position zur Rechnerzeit
    // aber nicht. Reine lokale Zeitpaare ohne Ortsangabe bleiben lokal.
    const observed = !Number.isFinite(weather.utcOffsetSeconds)
        && (weather.utcOffsetSeconds !== undefined || weather.rawCurrentTime !== undefined || weather.hourlyForecast);
    const local = observed ? null : localHour(weather, date);
    const key = observed ? forecastKey(weather, date, true) : local?.hour.slice(0, 10);
    if (!key || key.length !== 10)
        return null;
    const day = key + "T";
    const offset = local?.offset ?? 0;
    for (const entry of [weather, ...(weather.forecast ?? [])]) {
        const {rawSunrise, rawSunset} = entry ?? {};
        if (typeof rawSunrise !== "string" || typeof rawSunset !== "string"
                || !rawSunrise.startsWith(day) || !rawSunset.startsWith(day))
            continue;
        const sunrise = new Date(Date.parse(rawSunrise + "Z") - offset);
        const sunset = new Date(Date.parse(rawSunset + "Z") - offset);
        if (sunrise < sunset) {
            if (observed)
                return {sunrise: null, sunset: null, rawSunrise, rawSunset};
            return {sunrise, sunset, rawSunrise, rawSunset};
        }
    }
    if (observed || !calculate)
        return null;
    // Am Ortsmittag berechnen, damit die Nacht zum richtigen Sonnentag zählt.
    const times = calculate(new Date(Date.parse(day + "12:00Z") - offset));
    const rise = times?.sunrise?.getTime();
    const set = times?.sunset?.getTime();
    if (!Number.isFinite(rise) || !Number.isFinite(set) || rise >= set)
        return null;
    const rawSunrise = new Date(rise + offset).toISOString().slice(0, 19);
    const rawSunset = new Date(set + offset).toISOString().slice(0, 19);
    return rawSunrise.startsWith(day) && rawSunset.startsWith(day)
        ? {sunrise: times.sunrise, sunset: times.sunset, rawSunrise, rawSunset} : null;
}

function sunDisplay(weather, date, service) {
    const times = sunTimesForDay(weather, date, noon => service.getSunTimes(noon));
    if (!times)
        return null;
    return {sunrise: times.sunrise, sunset: times.sunset,
        riseText: service.formatTime(times.rawSunrise), setText: service.formatTime(times.rawSunset)};
}

function relativeLevel(value, values, zeroBased) {
    if (!Number.isFinite(value))
        return 0;
    const finite = values.filter(v => Number.isFinite(v));
    if (finite.length === 0)
        return 0;
    const minimum = zeroBased ? 0 : Math.min(...finite);
    const maximum = Math.max(...finite);
    if (maximum <= minimum)
        return zeroBased ? (value > 0 ? 1 : 0) : 0.5;
    return Math.max(0, Math.min(1, (value - minimum) / (maximum - minimum)));
}

function levelPath(width, height, radius, progress, amplitude) {
    const r = Math.min(radius, width / 2, height / 2);
    const y = Math.max(r, height * (1 - Math.max(0, Math.min(1, progress))));
    const cornerDistance = Math.max(y - (height - r), 0);
    const inset = r > 0 ? r - Math.sqrt(Math.max(0, r * r - cornerDistance * cornerDistance)) : 0;
    const wave = cornerDistance > 0 ? 0 : Math.min(amplitude, y / 2, (height - y) / 2);
    const span = width - inset * 2;
    let path = `M ${inset} ${y}`;
    for (let i = 0; i < 4; i++) {
        const x = inset + span * i / 4;
        path += ` C ${x + span / 12} ${y - wave} ${x + span / 6} ${y + wave} ${x + span / 4} ${y}`;
    }
    if (y <= height - r)
        path += ` L ${width} ${height - r}`;
    path += r > 0 ? ` A ${r} ${r} 0 0 1 ${width - r} ${height}` : ` L ${width} ${height}`;
    path += ` L ${r} ${height}`;
    if (y > height - r)
        return path + ` A ${r} ${r} 0 0 1 ${inset} ${y} Z`;
    path += r > 0 ? ` A ${r} ${r} 0 0 1 0 ${height - r}` : ` L 0 ${height}`;
    return path + " Z";
}

function pressurePath(size, inset, progress, square) {
    const fraction = Math.max(0, Math.min(1, progress));
    const radius = Math.max(0, size / 2 - inset);
    if (!square) {
        const start = Math.PI * 3 / 4;
        const end = start + Math.PI * 3 / 2 * fraction;
        const center = size / 2;
        return `M ${center + radius * Math.cos(start)} ${center + radius * Math.sin(start)} A ${radius} ${radius} 0 ${fraction > 2 / 3 ? 1 : 0} 1 ${center + radius * Math.cos(end)} ${center + radius * Math.sin(end)}`;
    }
    const points = [[inset, size - inset], [inset, inset], [size - inset, inset], [size - inset, size - inset]];
    let path = `M ${points[0][0]} ${points[0][1]}`;
    for (let i = 0; i < 3; i++) {
        const amount = Math.max(0, Math.min(1, fraction * 3 - i));
        if (amount === 0)
            break;
        path += ` L ${points[i][0] + (points[i + 1][0] - points[i][0]) * amount} ${points[i][1] + (points[i + 1][1] - points[i][1]) * amount}`;
    }
    return path;
}

function conditionShape(code, isDay) {
    switch (code) {
    case 0:
    case 1:
        return isDay ? "sunny" : "cookie9";
    case 2:
    case 3:
        return "puffy";
    case 45:
    case 48:
        return "pill";
    case 71:
    case 73:
    case 75:
    case 77:
    case 85:
    case 86:
        return "cookie12";
    case 95:
    case 96:
    case 99:
        return "burst";
    default:
        return "clover4";
    }
}

function uvCategory(value) {
    if (!Number.isFinite(value) || value < 0)
        return -1;
    if (value < 3)
        return 0;
    if (value < 6)
        return 1;
    if (value < 8)
        return 2;
    if (value < 11)
        return 3;
    return 4;
}
