// Den ganzen Quelltext der Oberfläche und der mitgelieferten Plugins durchsuchen: So fällt auch eine Datei auf, die ein
// Test nicht beim Namen kennt.
import { readdirSync, readFileSync } from "node:fs";
import { join, relative, sep } from "node:path";
import { fileURLToPath } from "node:url";

const base = fileURLToPath(new URL("../../", import.meta.url));

// [{ path, text }] aller .qml- und .js-Dateien; path ab dem Wurzelordner, etwa «shell/ShellMain.qml»
export function allSources() {
    const found = [];
    for (const top of ["shell", "plugins"]) {
        for (const entry of readdirSync(join(base, top), { recursive: true, withFileTypes: true })) {
            const full = join(entry.parentPath, entry.name);
            const path = relative(base, full).split(sep).join("/");
            if (entry.isFile() && /\.(qml|js)$/.test(entry.name) && !path.startsWith("shell/tests/"))
                found.push({ path, text: readFileSync(full, "utf8") });
        }
    }
    return found;
}

// Ohne Kommentare; Zeichenketten bleiben, damit ein «//» in einer Adresse nichts abschneidet
export function withoutComments(text) {
    return text.replace(/("(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*'|`(?:[^`\\]|\\[\s\S])*`)|\/\*[\s\S]*?\*\/|\/\/.*/g, (all, string) => string ?? "");
}

// Der Text zwischen den Klammern jedes Aufrufs «name(…)»; Klammern in Zeichenketten zählen nicht
export function callArguments(text, name) {
    const found = [];
    for (let at = text.indexOf(name + "("); at >= 0; at = text.indexOf(name + "(", at + 1)) {
        const start = at + name.length + 1;
        let depth = 1;
        let quote = "";
        let i = start;
        for (; i < text.length && depth > 0; i++) {
            const c = text[i];
            if (quote) {
                if (c === "\\")
                    i++;
                else if (c === quote)
                    quote = "";
            } else if (c === '"' || c === "'" || c === "`") {
                quote = c;
            } else if ("([{".includes(c)) {
                depth++;
            } else if (")]}".includes(c)) {
                depth--;
            }
        }
        found.push(text.slice(start, i - 1).trim());
    }
    return found;
}
