.pragma library

// Beide Einheiten aus dem Rohwert runden. Fehlend ist weder 0 °C noch 32 °F.
function fahrenheitOrNull(celsius) {
    return Number.isFinite(celsius) ? Math.round(celsius * 9 / 5 + 32) : null;
}

function roundOrNull(value) {
    return Number.isFinite(value) ? Math.round(value) : null;
}

function codeOrNull(value) {
    return Number.isInteger(value) ? value : null;
}

// Die drei Ortszeiten derselben Prognose auf einer gemeinsamen Skala
// vergleichen, ohne Sommerzeitregeln des Rechners einzurechnen.
function forecastTime(value) {
    if (typeof value !== "string")
        return NaN;
    return Date.parse(/T[\d:.]+$/.test(value) ? value + "Z" : value);
}

// data is an Open-Meteo forecast response. labels carries the formatters and
// location names, which depend on QML singletons.
function fromOpenMeteo(data, labels) {
    if (!data?.current || !data.daily || !data.hourly)
        throw new Error("Required weather data fields missing");

    const hourly = data.hourly;
    const daily = data.daily;
    const current = data.current;

    // Days with a DST change have 23 or 25 hours, so match hours to days by date.
    const dayIndex = {};
    (daily.time ?? []).forEach((day, i) => dayIndex[day] = i);

    const hourlyForecast = [];
    for (let i = 0; i < (hourly.time?.length ?? 0); i++) {
        const tempC = hourly.temperature_2m?.[i];
        const apparent = hourly.apparent_temperature?.[i];
        const feelsLikeC = Number.isFinite(apparent) ? apparent : tempC;
        const day = dayIndex[hourly.time[i].slice(0, 10)];
        const sunrise = forecastTime(daily.sunrise?.[day]);
        const sunset = forecastTime(daily.sunset?.[day]);
        const time = forecastTime(hourly.time[i]);

        hourlyForecast.push({
            "time": labels.formatTime(hourly.time[i]),
            "rawTime": hourly.time[i],
            "temp": roundOrNull(tempC),
            "tempF": fahrenheitOrNull(tempC),
            "feelsLike": roundOrNull(feelsLikeC),
            "feelsLikeF": fahrenheitOrNull(feelsLikeC),
            "wCode": codeOrNull(hourly.weather_code?.[i]),
            "humidity": roundOrNull(hourly.relative_humidity_2m?.[i]),
            "wind": roundOrNull(hourly.wind_speed_10m?.[i]),
            "pressure": roundOrNull(hourly.surface_pressure?.[i]),
            "precipitationProbability": roundOrNull(hourly.precipitation_probability?.[i]),
            "visibility": roundOrNull(hourly.visibility?.[i]),
            "isDay": hourly.is_day?.[i] != null ? Boolean(hourly.is_day[i]) : sunrise <= time && time < sunset
        });
    }

    const forecast = [];
    for (let i = 0; i < (daily.time?.length ?? 0); i++) {
        const tempMinC = daily.temperature_2m_min?.[i];
        const tempMaxC = daily.temperature_2m_max?.[i];

        forecast.push({
            "rawDate": daily.time[i],
            "day": labels.formatDay(daily.time[i], i),
            "wCode": codeOrNull(daily.weather_code?.[i]),
            "tempMin": roundOrNull(tempMinC),
            "tempMax": roundOrNull(tempMaxC),
            "tempMinF": fahrenheitOrNull(tempMinC),
            "tempMaxF": fahrenheitOrNull(tempMaxC),
            "precipitationProbability": roundOrNull(daily.precipitation_probability_max?.[i]),
            "sunrise": daily.sunrise?.[i] ? labels.formatTime(daily.sunrise[i]) : "",
            "sunset": daily.sunset?.[i] ? labels.formatTime(daily.sunset[i]) : "",
            "rawSunrise": daily.sunrise?.[i] || "",
            "rawSunset": daily.sunset?.[i] || ""
        });
    }

    const tempC = current.temperature_2m;
    const feelsLikeC = Number.isFinite(current.apparent_temperature) ? current.apparent_temperature : tempC;
    const currentHour = hourly.time?.findIndex(time => time.slice(0, 13) === current.time?.slice(0, 13)) ?? -1;
    const hourlyValue = key => {
        const value = hourly[key]?.[currentHour];
        return Number.isFinite(value) ? value : null;
    };

    return {
        "available": true,
        "loading": false,
        "temp": roundOrNull(tempC),
        "tempF": fahrenheitOrNull(tempC),
        "feelsLike": roundOrNull(feelsLikeC),
        "feelsLikeF": fahrenheitOrNull(feelsLikeC),
        "city": labels.city,
        "country": labels.country,
        "wCode": codeOrNull(current.weather_code),
        "humidity": roundOrNull(current.relative_humidity_2m),
        "wind": roundOrNull(current.wind_speed_10m),
        "sunrise": labels.formatTime(daily.sunrise?.[0]) || "06:00",
        "sunset": labels.formatTime(daily.sunset?.[0]) || "18:00",
        "rawSunrise": daily.sunrise?.[0] || "",
        "rawSunset": daily.sunset?.[0] || "",
        "moonrise": daily.moonrise?.[0] ?? "",
        "moonset": daily.moonset?.[0] ?? "",
        "rawCurrentTime": current.time ?? "",
        "utcOffsetSeconds": Number.isFinite(data.utc_offset_seconds) ? data.utc_offset_seconds : null,
        "currentHourIndex": currentHour >= 0 ? currentHour : null,
        "uv": hourlyValue("uv_index"),
        "visibility": hourlyValue("visibility"),
        "dewPoint": hourlyValue("dew_point_2m"),
        "windDirection": Number.isFinite(current.wind_direction_10m) ? current.wind_direction_10m : null,
        "pressure": roundOrNull(current.surface_pressure),
        "precipitationProbability": roundOrNull(daily.precipitation_probability_max?.[0]),
        "isDay": Boolean(current.is_day),
        "forecast": forecast,
        "hourlyForecast": hourlyForecast
    };
}

// Alpe: extras ist die Zusatzdatei eines Wetter-Plugins, null wenn es keine gibt.
// days ist nach Datum geordnet: { precip_min, precip_max, text }.
function applyExtras(weather, extras) {
    weather.source = null;
    if (!extras)
        return;
    weather.source = {
        "name": extras.name ?? "",
        "place": extras.point?.name ?? "",
        "run": extras.run ?? ""
    };
    for (const day of weather.forecast) {
        const extra = extras.days[day.rawDate];
        if (!extra)
            continue;
        day.precipMin = Number.isFinite(extra.precip_min) ? extra.precip_min : null;
        day.precipMax = Number.isFinite(extra.precip_max) ? extra.precip_max : null;
        day.summary = extra.text ?? "";
    }
}
