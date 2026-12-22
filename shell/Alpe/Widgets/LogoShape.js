.pragma library

// Code unter MIT. Für die Bildkontur der Dohle gilt der Hinweis in NOTICE.
// Exakte Pfaddaten aus assets/alpe-dohle.svg für die synchrone Materialform.
var viewBox = 84;
var pathData = "M1.914 28.648 C5.031 24.496 9.875 21.035 16.453 18.266 C21.125 7.363 30.988 0.613 43.969 0.613 C66.812 0.613 82.387 17.746 82.387 45.262 L82.387 83.16 L59.023 70.184 C52.273 78.488 42.41 82.645 29.949 82.645 C13.336 82.645 2.434 73.297 2.434 59.281 C2.434 48.379 10.742 40.07 24.758 35.918 L48.641 28.648 Z M60.062 36.438 L31.508 52.531 C27.008 54.953 24.758 57.375 24.758 59.801 C24.758 63.953 28.914 66.547 35.66 66.547 C49.16 66.547 60.062 54.609 60.062 36.438 Z M27.355 15.672 C27.355 18.824 29.91 21.383 33.066 21.383 C36.219 21.383 38.777 18.824 38.777 15.672 C38.777 12.516 36.219 9.961 33.066 9.961 C29.91 9.961 27.355 12.516 27.355 15.672 Z";

// Die Materialformen erwarten Kubiken im Einheitsquadrat. Die Kontrollpunkte
// der Kurven bleiben erhalten. Gerade Stücke und Schlüsse bleiben gerade.
var cubics = (function () {
    const result = [];
    const tokens = pathData.match(/[MCLZ]|[\d.]+/g);
    let i = 0;
    let x, y, startX, startY;
    const next = () => Number(tokens[i++]) / viewBox;
    while (i < tokens.length) {
        const command = tokens[i++];
        if (command === "M") {
            x = startX = next();
            y = startY = next();
        } else if (command === "C") {
            const curve = [x, y, next(), next(), next(), next(), next(), next()];
            result.push(curve);
            x = curve[6];
            y = curve[7];
        } else {
            const endX = command === "Z" ? startX : next();
            const endY = command === "Z" ? startY : next();
            if (x !== endX || y !== endY)
                result.push([x, y, x, y, endX, endY, endX, endY]);
            x = endX;
            y = endY;
        }
    }
    return result;
})();
