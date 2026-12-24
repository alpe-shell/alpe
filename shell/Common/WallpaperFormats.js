.pragma library

var IMAGE_EXTENSIONS = ["jpg", "jpeg", "png", "bmp", "gif", "webp", "jxl", "avif", "heif", "exr", "svg"];
var VIDEO_EXTENSIONS = ["mp4", "webm", "mkv", "mov", "m4v", "avi"];

function extension(path) {
    const clean = (path || "").split(/[?#]/)[0];
    const dot = clean.lastIndexOf(".");
    if (dot <= clean.lastIndexOf("/"))
        return "";
    return clean.substring(dot + 1).toLowerCase();
}

function isVideo(path) {
    return VIDEO_EXTENSIONS.indexOf(extension(path)) >= 0;
}

// Ob ein einzelner Dekodierfaden für ein Video sicher reicht, auch ohne Grafikkarte. Die Schätzung folgt HEVC, dem teuersten
// Codec, gemessen auf einem Desktop-Prozessor mit acht Kernen; bei H.264 ist es rund ein Drittel weniger. Höchstens 45 % Last
// lassen einem halb so schnellen Prozessor noch Luft.
// sortsFrames: der Codec bringt die Bilder auch ohne Vorlauf in die richtige Reihenfolge (MPEG-1, -2 und -4 nicht).
// Fehlt eine Angabe, gilt das Video als zu schwer.
function fitsOneDecoderThread(sortsFrames, width, height, frameRate, bitRate) {
    if (!sortsFrames || !(width > 0 && height > 0 && frameRate > 0 && bitRate > 0))
        return false;
    return width * height * frameRate * 1.2e-9 + bitRate * 2e-8 <= 0.45;
}

function extensions(withVideo) {
    return withVideo ? IMAGE_EXTENSIONS.concat(VIDEO_EXTENSIONS) : IMAGE_EXTENSIONS;
}

function nameFilters(withVideo) {
    return extensions(withVideo).map(ext => "*." + ext);
}
