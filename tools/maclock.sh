#!/usr/bin/env bash
# Alpe – Hyprland von hyprlock auf den Alpe-Sperrbildschirm der Shell umstellen. WAHLWEISE:
# Seit Alpe 1.0 bleibt unter Hyprland hyprlock die Vorgabe und wird in den Einstellungen gestaltet;
# dieses Werkzeug ist nur für den Fall, dass die Shell selbst sperren soll.
#
#   bash maclock.sh            zeigen, was geändert würde (nichts wird geschrieben)
#   bash maclock.sh apply      umstellen; jede geänderte Datei bekommt eine Sicherung *.vor-alpe
#   bash maclock.sh undo       Sicherungen zurückkopieren, nur bei Dateien, die seit «apply» unverändert sind
#                              (die Sicherungen bleiben liegen)
#
# Was geändert wird:
#   - hypridle: lock_cmd = alpe-dienst ipc call lock lock
#   - Aufrufe von hyprlock (Tastenkürzel usw.), auch «pidof hyprlock || hyprlock»: alpe-dienst ipc call lock lock
#   - Sperren beim Start (exec-once … hyprlock): Zeile auskommentiert; stattdessen sperrt die Shell
#     selbst nach der Anmeldung (Einstellung lockAtStartup in ~/.config/alpe/settings.json)
# hyprlock.conf und das Paket hyprlock bleiben unberührt, auch eine hyprlock.conf.vor-alpe (die legt die Gestaltung
# in den Einstellungen an). «undo» spielt eine Datei nur zurück, wenn ihr heutiger Inhalt genau dem entspricht, was
# «apply» aus der Sicherung erzeugen würde; sonst nennt es die Datei und lässt sie stehen (Plan 0.8 Nr. 148 (1)) –
# so überschreibt es weder spätere Änderungen noch Dateien, deren *.vor-alpe ein anderes Werkzeug angelegt hat
# (etwa bootstrap.sh für hyprland.conf). Es betrachtet nur Dateien, die «apply» bearbeitet (*.conf, *.lua).
# Sicherungsordner (.alpe-backups, .dms-backups) werden nie angefasst (Plan 0.8 Nr. 57). Das Ergebnis von maclock.sh aus
# Alpe 1.0 (Sperraufruf über den Befehl von 1.0) erkennt «undo» nicht; es endet trotzdem mit 0 und nennt die Dateien, die
# bleiben (Plan 0.8 Nr. 149 (2)) – zurück geht es dort nur von Hand aus der *.vor-alpe.
set -euo pipefail
HYPR="${XDG_CONFIG_HOME:-$HOME/.config}/hypr"
SETTINGS="${XDG_CONFIG_HOME:-$HOME/.config}/alpe/settings.json"
MODE="${1:-check}"

[ -d "$HYPR" ] || { echo "kein $HYPR – läuft hier Hyprland?"; exit 1; }

python3 -I - "$HYPR" "$SETTINGS" "$MODE" "$(readlink -f "${BASH_SOURCE[0]}")" <<'PY'
import json, os, re, shutil, sys

hypr, settings, mode = sys.argv[1:4]
skript = sys.argv[4]
LOCK = "alpe-dienst ipc call lock lock"
# Sicherungen bleiben, wie sie sind: Ordner des Dienstes (auch der aus 1.0) werden übersprungen.
BACKUP_DIRS = {".alpe-backups", ".dms-backups"}
# hyprlock als Befehl, nicht hyprlock.conf, hyprlock-Pfade oder -Optionen anderer Programme
TOKEN = re.compile(r"(?<![\w./-])hyprlock(?:\s+--immediate(?:-render)?)?(?![\w.-])")
PIDOF = re.compile(r"pidof\s+hyprlock\s*\|\|\s*")
SUFFIX = ".vor-alpe"
changes, boot = [], False


def bearbeitet(name):
    """Dateien, die «apply» bearbeitet: *.conf und *.lua ausser hyprlock.conf."""
    return name.endswith((".conf", ".lua")) and name != "hyprlock.conf"


def lesen(path):
    return open(path, encoding="utf-8", errors="replace").read()


def umstellen(text, lua):
    """Was «apply» aus einem Text macht: (neuer Text, [(alte Zeile, neue Zeile)], Sperren beim Start gefunden)."""
    out, geaendert, start = [], [], False
    for line in text.splitlines(keepends=True):
        stripped = line.lstrip()
        comment = stripped.startswith("--") if lua else stripped.startswith("#")
        if comment or "hyprlock" not in line or not TOKEN.search(line):
            out.append(line)
            continue
        if re.search(r"exec[-_]once", line):
            prefix = "-- " if lua else "# "
            new = line[: len(line) - len(stripped)] + prefix + "Alpe: sperrt jetzt die Shell selbst (lockAtStartup) – " + stripped
            start = True
        elif re.match(r"\s*lock_cmd\s*=", line):
            new = re.sub(r"=.*", "= " + LOCK, line.rstrip("\n")) + "\n"
        else:
            new = TOKEN.sub(LOCK, PIDOF.sub("", line))
        if new != line:
            geaendert.append((line.rstrip(), new.rstrip()))
        out.append(new)
    return "".join(out), geaendert, start


if mode == "undo":
    # E4.8b (0.8 Nr. 57): zurückkopieren statt verschieben, die Sicherung bleibt bytegleich liegen. E4.8b-2 (0.8 Nr.
    # 148 (1)): nur zurück, wenn die Datei heute genau dem Ergebnis von «apply» aus der Sicherung gleicht – sonst hat
    # der Nutzer sie seither geändert, oder die *.vor-alpe stammt nicht von hier; dann bleibt sie stehen und wird genannt.
    found, bleibt, verweise = False, [], []
    for base, dirs, files in os.walk(hypr):
        dirs[:] = sorted(d for d in dirs if d not in BACKUP_DIRS)
        for name in sorted(files):
            backup = os.path.join(base, name)
            # N6 (Auflage zu E4.17): eine Sicherung, die ein Verweis ist, wird nicht benutzt – aber genannt, statt still
            # übergangen (wie vorher «find -type f»: zurückkopiert wird nur aus echten Dateien)
            if name.endswith(SUFFIX) and os.path.islink(backup) and bearbeitet(name[: -len(SUFFIX)]):
                verweise.append(os.path.relpath(backup, hypr))
                continue
            if not name.endswith(SUFFIX) or os.path.islink(backup) or not os.path.isfile(backup):
                continue
            path = backup[: -len(SUFFIX)]
            rel = os.path.relpath(path, hypr)
            if not bearbeitet(os.path.basename(path)):
                continue
            found = True
            gesichert = open(backup, "rb").read()
            erwartet = umstellen(lesen(backup), path.endswith(".lua"))[0].encode("utf-8")
            try:
                heute = open(path, "rb").read()
            except OSError:
                heute = None
            if heute == gesichert:
                print("   schon im Stand der Sicherung: " + rel)
            elif heute == erwartet:
                shutil.copy2(backup, path)
                print("   zurück: " + rel)
            else:
                bleibt.append(rel)
    for rel in bleibt:
        print("   bleibt stehen: " + rel + " – weicht vom Ergebnis von «apply» aus " + os.path.basename(rel) + SUFFIX
              + " ab (seither geändert oder nicht von maclock.sh umgestellt); die Sicherung liegt daneben")
    for rel in verweise:
        print("   Sicherung ist ein Verweis – nicht benutzt: " + rel + " (zurück nur von Hand)")
    if not found and not verweise:
        print("   keine Sicherungen gefunden")
    print("   lockAtStartup bleibt, wie es ist (Einstellungen → Sicherheit).")
    # F1.13b (Plan 0.8 Nr. 149 (9)): nach einem Umzug von 1.0 nimmt «undo» weder ein «apply» von 1.0 noch die vom Umzug
    # umgeschriebenen Dateien zurück – das tut nur der Rückweg des Umzugs
    if os.path.isdir(os.path.join(os.path.dirname(settings), "umzug-1.1")):
        print("   Nach dem Umzug von Alpe 1.0: «undo» nimmt nur zurück, was maclock.sh von 1.1 umgestellt hat – nicht ein "
              "«apply» von 1.0 und nicht die vom Umzug umgeschriebenen Dateien (*.vor-alpe-1.1); zurück zu 1.0: "
              "«alpe umzug --zurueck».")
    sys.exit(0)

for base, dirs, files in os.walk(hypr):
    dirs[:] = [d for d in dirs if d not in BACKUP_DIRS]
    for name in sorted(files):
        if not bearbeitet(name):
            continue
        path = os.path.join(base, name)
        text = lesen(path)
        neu, geaendert, start = umstellen(text, name.endswith(".lua"))
        boot = boot or start
        changes.extend((path, alt, neu_zeile) for alt, neu_zeile in geaendert)
        if geaendert and mode == "apply":
            backup = path + SUFFIX
            if not os.path.exists(backup):
                open(backup, "w", encoding="utf-8").write(text)
            open(path, "w", encoding="utf-8").write(neu)

if not changes:
    print("   nichts zu tun: kein hyprlock-Aufruf in " + hypr)
for path, old, new in changes:
    print("   " + os.path.relpath(path, hypr))
    print("     - " + old.strip())
    print("     + " + new.strip())

if boot:
    if mode == "apply":
        try:
            data = json.load(open(settings, encoding="utf-8"))
        except (OSError, ValueError):
            data = {}
        data["lockAtStartup"] = True
        os.makedirs(os.path.dirname(settings), exist_ok=True)
        json.dump(data, open(settings, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        print("   lockAtStartup eingeschaltet: Die Shell sperrt nach der Anmeldung.")
    else:
        print("   + lockAtStartup in " + settings + " (die Shell sperrt nach der Anmeldung)")

if changes and mode != "apply":
    print("\n   Umstellen mit:  bash " + skript + " apply")
elif changes:
    print("\n   Fertig. Wirkt nach «hyprctl reload» bzw. für hypridle nach einem Neustart:  systemctl --user restart hypridle  (oder ab- und anmelden)")
PY
