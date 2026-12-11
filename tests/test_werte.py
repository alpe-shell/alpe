#!/usr/bin/env python3
"""Alpe: restliche Werte mit altem Namen (Plan 0.8 Nr. 38, D7.7a).

Kürzel-Kategorie eigener Aktionen heisst «Alpe» und wird einsortiert; Kategorien aus Kürzeln von 1.0
werden übergangsweise weiter erkannt. Prozessliste und doctor kennen den alten Namen nicht mehr.
"""
import os
import re
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHELL = os.environ.get("ALPE_SHELL_DIR") or os.path.join(REPO, "shell")
failures = 0


def check(cond, msg):
    global failures
    print(("ok    " if cond else "FEHLER ") + msg)
    failures += 0 if cond else 1


def read(*parts):
    with open(os.path.join(*parts), encoding="utf-8") as handle:
        return handle.read()


content = read(SHELL, "Modals", "KeybindsContent.qml")
service = read(SHELL, "Services", "KeybindsService.qml")
kategorie = re.search(r'isShellAction\(bind\.action\) \? "(\w+)"', service)
check(kategorie is not None and kategorie.group(1) == "Alpe", "eigene Kürzel stehen in der Kategorie «Alpe»")
prio = dict(re.findall(r'^\s+"([a-z -]+)": (\d+),?', content, re.M))
check(prio.get("alpe") == "7", "die Kategorie «Alpe» hat ihren Platz in der Reihenfolge (vorher 99)")
check(prio.get("dms") == prio.get("alpe"), "Kategorie aus Kürzeln von 1.0 wird übergangsweise gleich einsortiert")
check('lower === "alpe" || lower.includes("dms")' in content, "Symbol: alpe, übergangsweise auch dms")

actions = read(SHELL, "Modules", "ProcessList", "ProcessActions.qml")
check(not re.search(r"dms", actions, re.I), "Prozessliste ohne alten Namen")
check('return "shell";' in actions and 'case "shell":' in actions and "Proc.shellRestartCommand" in actions,
      "eigener Prozess: Neustart über die Art «shell»")

doctor = os.path.join(REPO, "core", "cmd", "alpe-dienst", "commands_doctor.go")
if os.path.exists(doctor):
    text = read(doctor)
    check("getShellVersion()" in text and "getDMSShellVersion" not in text, "doctor: getShellVersion")

# ---------------------------------------------------------------- D7.7a2: sichtbare Kennungen
# Layer-Namensräume heissen alpe:…; der Dienst schneidet denselben Vorsatz ab (Bildschirmfoto-Ziele).
alt, neu = [], 0
for ordner, _dirs, dateien in os.walk(SHELL):
    if any(teil in ordner for teil in ("/translations", "/tests")):
        continue
    for datei in dateien:
        if not datei.endswith((".qml", ".js")):
            continue
        text = read(ordner, datei)
        neu += len(re.findall(r'["^]alpe:[a-z]', text))
        if re.search(r'["^\'`]dms:[a-z.$"]', text):
            alt.append(os.path.relpath(os.path.join(ordner, datei), SHELL))
check(not alt and neu > 80, "Layer-Namensräume: %d mal alpe:…, keiner mehr mit dms: %s" % (neu, alt[:5]))
types = os.path.join(REPO, "core", "internal", "screenshot", "types.go")
if os.path.exists(types):
    check('strings.TrimPrefix(s.Name, "alpe:")' in read(types), "Dienst: Bildschirmfoto-Ziele ohne Vorsatz alpe:")
hypr = read(SHELL, "Services", "HyprlandService.qml")
check('"^alpe:.*$"' in hypr and '"^alpe:island$"' in hypr, "Hyprland-Regeln der Shell treffen alpe:…")
check('`app-alpe-${' in read(SHELL, "Common", "LaunchUnit.js"), "gestartete Programme laufen als app-alpe-…")
insel = read(SHELL, "Modules", "Island", "Island.qml")
check('"DOT" : "ISLAND"' in insel and "DANK" not in insel, "IPC-Antworten der Insel: ISLAND_…/DOT_…")

# ---------------------------------------------------------------- D7.7b4: «jedes Mal fragen»
# Die Standardprogramme bieten den Eintrag alpe-open an; die Desktop-Datei dazu liegt im Repo
# (Installation über make install seit E1, mimeapps.list: F1 – Plan 0.8 Nr. 50).
desktop = os.path.join(REPO, "packaging", "desktop", "alpe-open.desktop")
if os.path.isdir(os.path.join(REPO, "packaging")):
    eintrag = dict(zeile.split("=", 1) for zeile in read(desktop).splitlines() if "=" in zeile)
    tab = read(SHELL, "Modules", "Settings", "DefaultAppsTab.qml")
    kennung = re.search(r'shellChooserId: "([\w-]+)"', tab)
    check(kennung is not None and kennung.group(1) + ".desktop" == os.path.basename(desktop),
          "Desktop-Datei heisst wie der Auswahl-Eintrag der Standardprogramme")
    check(eintrag.get("Exec") == "alpe-dienst open %u" and eintrag.get("NoDisplay") == "true",
          "ruft alpe-dienst open, erscheint nicht im Starter")
    check("x-scheme-handler/http;" in eintrag.get("MimeType", "") and "dms" not in read(desktop).lower(),
          "meldet sich für Links an, kein Schema des Ursprungs")
    import shutil
    import subprocess
    if shutil.which("desktop-file-validate"):
        check(subprocess.run(["desktop-file-validate", desktop]).returncode == 0, "desktop-file-validate")

# D7.7h: Der Dienst trägt die alten Namen weder in Verzeichnissen noch in go.mod (ausser den
# fremden Modulen dux-go und dux-gop), und die Attrappen sind unverändert aus mockery erzeugt.
core = os.path.join(REPO, "core")
alt = re.compile(r"dms|dank|dux", re.IGNORECASE)
ordner = []
for wurzel, verzeichnisse, _dateien in os.walk(core):
    verzeichnisse[:] = [v for v in verzeichnisse if v not in (".git", "bin")]
    ordner += [os.path.relpath(os.path.join(wurzel, v), core) for v in verzeichnisse if alt.search(v)]
check(ordner == [], "kein Paketverzeichnis mit altem Namen" + (": " + ", ".join(ordner) if ordner else ""))
gomod = [z.strip() for z in read(core, "go.mod").splitlines() if alt.search(z)]
erlaubt = [z for z in gomod if re.match(r"github\.com/duxlabs-dev/dux-(go|gop) v", z)]
check(len(gomod) == 2 and gomod == erlaubt, "go.mod nennt alte Namen nur für die Module dux-go und dux-gop")
check(read(core, "go.mod").splitlines()[0] == "module github.com/alpe-shell/alpe/core", "Modulpfad des Dienstes")
attrappen = []
for wurzel, _verzeichnisse, dateien in os.walk(os.path.join(core, "internal", "mocks")):
    attrappen += [os.path.join(wurzel, d) for d in dateien if d.endswith(".go")]
check(len(attrappen) > 10 and all("// template: testify (core/.mockery/testify.templ)" in read(a) for a in attrappen),
      "alle Attrappen stammen aus der Vorlage core/.mockery/testify.templ")
check(not any(re.search(r"_Expecter\) (Unm|M)arshalJSON\(", read(a)) for a in attrappen),
      "keine Attrappe hat einen Expecter-Helfer für MarshalJSON (go vet, Plan 0.8 Nr. 62)")
check("file://.mockery/testify.templ" in read(core, ".mockery.yml"), ".mockery.yml benutzt die eigene Vorlage")
check("MOCKERY_VERSION = v3.9.1" in read(core, "Makefile") and "mockery v3.9.1" in read(REPO, "CLAUDE.md"),
      "mockery-Version steht im Makefile und in CLAUDE.md (Plan 0.8 Nr. 66)")
check(not os.path.exists(os.path.join(core, "internal", "netfetch", "release.go")) and not os.path.isdir(os.path.join(core, "internal", "mocks", "version"))
      and re.findall(r"^func (\w+)", read(core, "internal", "version", "version.go"), re.M) == ["CompareVersions"],
      "Aktualisierungsprüfung des Ursprungs ist weg, internal/version hat nur CompareVersions (Plan 0.8 Nr. 65)")
agenten = []
for wurzel, _verzeichnisse, dateien in os.walk(core):
    if os.sep + "mocks" in wurzel:
        continue
    for datei in dateien:
        if datei.endswith(".go") and not datei.endswith("_test.go"):
            agenten += [(os.path.relpath(os.path.join(wurzel, datei), core), m) for m in re.findall(r'"(Alpe[ /][^"]*)"', read(wurzel, datei))
                        if "github.com/alpe-shell" in m or re.match(r"Alpe/\d", m)]
check(agenten == [], "kein fest eingetragener User-Agent im Dienst, alle über brand.UserAgent() (Plan 0.8 Nr. 67): " + str(agenten))

# Layer-Namensräume (Plan 0.8 Nr. 68): ein Schema «alpe:<name>» in Oberfläche und Dienst; die Regel der
# eingebetteten Hyprland-Vorlage erfasst jeden davon.
vorlage = read(core, "internal", "config", "embedded", "hyprland.lua")
regeln = [re.compile(m) for m in re.findall(r'hl\.layer_rule\(\{ match = \{ namespace = "([^"]+)" \}, no_anim = true \}\)', vorlage)]
check(len(regeln) == 2, "Hyprland-Vorlage: zwei Regeln ohne Animation (quickshell, alpe:…)")
raeume = []
for wurzel, _verzeichnisse, dateien in os.walk(core):
    for datei in dateien:
        if datei.endswith(".go") and not datei.endswith("_test.go") and os.sep + "mocks" not in wurzel:
            raeume += [(datei, m) for m in re.findall(r'GetLayerSurface\(\s*[^,]+,\s*[^,]+,\s*[^,]+,\s*"([^"]*)"', read(wurzel, datei))]
check(len(raeume) >= 2, "Dienst: Layer-Flächen gefunden (%d)" % len(raeume))
# Plan 0.8 Nr. 75: Die Pipette des Dienstes heisst alpe:eyedropper, klar verschieden vom Modal alpe:color-picker.
check(sorted(r for _d, r in raeume) == ["alpe:eyedropper", "alpe:screenshot"], "Dienst: Layer alpe:eyedropper und alpe:screenshot: " + str(raeume))
check('layerNamespace: "alpe:color-picker"' in read(SHELL, "Modals", "ColorPickerModal.qml"), "Oberfläche: das Farbwähler-Modal behält alpe:color-picker")
for wurzel, _verzeichnisse, dateien in os.walk(SHELL):
    for datei in dateien:
        if datei.endswith(".qml"):
            # Jede Zeichenkette auf einer Zeile, die einen Namensraum setzt; «:anhang» hängt an einen Namensraum an.
            for zeile in re.findall(r'^\s*(?:WlrLayershell\.namespace|layerNamespace)\s*:(.*)$', read(wurzel, datei), re.M):
                raeume += [(datei, m) for m in re.findall(r'"([^"]+)"', zeile) if not m.startswith(":")]
ausserhalb = sorted(set((d, r) for d, r in raeume if not r.startswith("alpe:")))
check(len(raeume) > 60 and ausserhalb == [], "alle Layer-Namensräume folgen dem Schema alpe:<name> (%d geprüft): %s" % (len(raeume), ausserhalb))
check(all(any(regel.search(r) for regel in regeln) for _d, r in raeume), "die Regeln der Hyprland-Vorlage erfassen jeden Layer-Namensraum")

# Der Schriftzug in der Hilfe des Dienstes ist Blockgrafik – die Namensprüfung sieht ihn nicht.
schriftzug = read(core, "cmd", "alpe-dienst", "ui.go")
check("██████╗ ███╗   ███╗███████╗" not in schriftzug and " █████╗ ██╗     ██████╗ ███████╗" in schriftzug,
      "Hilfe des Dienstes zeigt den Schriftzug ALPE, nicht den des Ursprungs")

# D7.8: Hüllen und Weiterleitungen für fremde Plugins sind weg, die Namensprüfung ist streng.
reste = []
for ordner, _dirs, dateien in os.walk(SHELL):
    rel = os.path.relpath(ordner, SHELL)
    if rel.split(os.sep)[0] == "DCommon" or os.sep.join(rel.split(os.sep)[:2]) in ("Modules/DankBar", "Modules/DankDash"):
        reste.append(rel)
    reste += [os.path.join(rel, d) for d in dateien if re.match(r"Dank[A-Z]\w*\.qml$", d) or d == "Deprecation.qml"]
check(reste == [], "keine Dank*-Hüllen, kein DCommon, keine Weiterleitungen, kein Deprecation.qml (D7.8): " + str(reste[:5]))
check(not any("Deprecation." in read(ordner, d) for ordner, _dirs, dateien in os.walk(SHELL) for d in dateien if d.endswith((".qml", ".js"))),
      "nichts in der Oberfläche ruft Deprecation auf")
check("bash tools/namen-pruefen.sh --streng" in read(REPO, "tools", "test.sh"), "tools/test.sh ruft die Namensprüfung streng auf (D7.8)")

# Halt nach D7: Die Registrierung für die Einstellungssuche hängt als Eigenschaft an Zeile und Karte, nicht als
# Kind in `data` – sonst meldet Qt beim Abbau einer halb erzeugten Zeile sporadisch «Cannot find member data».
kinder, eigenschaften = [], 0
for ordner, _dirs, dateien in os.walk(SHELL):
    for d in dateien:
        if d.endswith(".qml"):
            for zeile in read(ordner, d).splitlines():
                if re.match(r"\s*SettingsSearchRegistration\s*\{", zeile):
                    kinder.append(d)
                eigenschaften += bool(re.match(r"\s*readonly property SettingsSearchRegistration \w+: SettingsSearchRegistration\s*\{", zeile))
check(kinder == [] and eigenschaften >= 3, "SettingsSearchRegistration nur als Eigenschaft (%d), nie als Kind: %s" % (eigenschaften, kinder))

# Halt nach D7: Jede Widget-Kennung im Bar-Layout des ausgelieferten Designs ist ein registriertes Widget der Leiste
# (WidgetModel.js) oder ein Plugin aus plugins/. Eine umbenannte Kennung, die das Design nicht mitmacht, fiele sonst
# nur als leere Stelle in der Leiste auf.
import json
registriert = set(re.findall(r'^\s*"([^"]+)"\s*:', re.search(r"componentNames\s*=\s*\{(.*?)\n\}", read(SHELL, "Modules", "Bar", "WidgetModel.js"), re.S).group(1), re.M))
plugin_ids = {json.loads(read(REPO, "plugins", name, "plugin.json"))["id"] for name in os.listdir(os.path.join(REPO, "plugins"))
              if os.path.isfile(os.path.join(REPO, "plugins", name, "plugin.json"))}
# Persönliches gehört nicht in ein ausgeliefertes Design (CLAUDE.md): keine Pfade in ein Home-Verzeichnis, keine
# Adressen, Geräte- oder Bildschirmkennungen, kein Wetterort, keine Rechner- oder Netznamen.
PERSOENLICH = [
    ("Pfad in ein Home-Verzeichnis", r"/home/|/Users/|file://~"),
    ("IP-Adresse", r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])"),
    ("MAC-Adresse", r"\b[0-9A-Fa-f]{2}(?:[:-][0-9A-Fa-f]{2}){5}\b"),
    ("PCI-/USB-Kennung", r"(?<![0-9A-Fa-f:])[0-9a-f]{4}:[0-9a-f]{4}(?![0-9A-Fa-f:])"),
    ("Bildschirmname", r"\b(?:eDP|DP|HDMI-A|HDMI|DVI-[DI]|VGA|LVDS|DSI)-\d+\b"),
    ("Koordinaten", r"\b\d{1,2}\.\d{3,}\s*,\s*\d{1,3}\.\d{3,}\b"),
    ("E-Mail-Adresse", r"[\w.+-]+@[\w-]+\.[\w.-]+"),
]
PERSOENLICHE_SCHLUESSEL = re.compile(r'"(weatherLocation|weatherCoordinates|pciId|hostname|hostName|serial|serialNumber|ssid|bssid|macAddress|'
                                     r'username|userName|latitude|longitude|lockPamPath|matugenTargetMonitor)"\s*:\s*(?="[^"]|\[\s*[^\]\s]|-?[1-9])')
TEXT_ENDUNGEN = (".json", ".jsonc", ".conf", ".txt", ".md", ".lua", ".toml", ".ini", ".css", ".qml")
funde, gelesen = [], 0
for ordner, _dirs, dateien in os.walk(os.path.join(REPO, "design")):
    for d in dateien:
        if not d.endswith(TEXT_ENDUNGEN):
            continue
        gelesen += 1
        rel = os.path.relpath(os.path.join(ordner, d), REPO)
        for nummer, zeile in enumerate(read(ordner, d).splitlines(), 1):
            for art, muster in PERSOENLICH:
                if re.search(muster, zeile):
                    funde.append("%s:%d %s" % (rel, nummer, art))
            if PERSOENLICHE_SCHLUESSEL.search(zeile):
                funde.append("%s:%d Schlüssel %s" % (rel, nummer, PERSOENLICHE_SCHLUESSEL.search(zeile).group(1)))
check(gelesen >= 6 and funde == [], "ausgelieferte Designs ohne persönliche Werte (%d Dateien): %s" % (gelesen, funde[:8]))
for art, probe in (("Pfad in ein Home-Verzeichnis", "/home/x/bild.png"), ("IP-Adresse", "192.168.1.20"), ("MAC-Adresse", "aa:bb:cc:dd:ee:ff"),
                   ("PCI-/USB-Kennung", '"1234:abcd"'), ("Bildschirmname", '["DP-2"]'), ("Koordinaten", "47.123, 8.456"), ("E-Mail-Adresse", "a@b.ch")):
    check(any(a == art and re.search(m, probe) for a, m in PERSOENLICH), "Muster erkennt: " + art)
check(PERSOENLICHE_SCHLUESSEL.search('"weatherLocation": "Ort"') and not PERSOENLICHE_SCHLUESSEL.search('"weatherLocation": ""')
      and not re.search(PERSOENLICH[3][1], "aa:bb:cc:dd:ee:ff") and not re.search(PERSOENLICH[1][1], '"1.2.3"'),
      "Schlüssel mit Wert erkannt, leere Werte, Versionsnummern und Teile einer MAC-Adresse nicht")

# ---------------------------------------------------------------- persönliche Werte im ganzen Repo
# Nicht nur design/: Alle versionierten Textdateien werden auf Pfade in ein Home-Verzeichnis, Benutzer- und
# Rechnernamen, IP- und MAC-Adressen und Gerätekennungen durchsucht. Benutzer- und Rechnername stehen nicht hier
# im Test (sie wären selbst ein persönlicher Wert), sondern kommen vom Rechner, auf dem er läuft; Allerweltsnamen
# und Namen aus einem Zeichen werden dabei nicht gesucht, mehrdeutige und kurze Namen nur im Zusammenhang. Die strengeren Muster oben (Bildschirmnamen,
# E-Mail-Adressen, Schlüssel mit Wert) gelten weiterhin nur für design/; Koordinaten sucht seit dem 13.12.2026 auch
# tools/werte-pruefen.py im ganzen Repo (Art «Koordinaten», weiter unten).
# Suche und Muster stehen in tools/werte-pruefen.py (läuft auch gegen andere Ordner), die Ausnahmen in
# tools/werte-ausnahmen.txt: je Datei, Art und erwartetem Wert, mit Frist und Grund.
import importlib.util

_spec = importlib.util.spec_from_file_location("werte_pruefen", os.path.join(REPO, "tools", "werte-pruefen.py"))
wp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(wp)
ausnahmen = wp.lade_ausnahmen()
repo_zaehler = {}
repo_gelesen, repo_treffer = wp.durchsuche(REPO, ausnahmen, zaehler=repo_zaehler)
benutzer, rechner = wp.eigener_name(__import__("pwd").getpwuid(os.getuid()).pw_name), wp.eigener_name(__import__("socket").gethostname())
check(repo_gelesen > 1500 and repo_treffer == [],
      "ganzes Repo ohne persönliche Werte (%d Dateien; Benutzername %s, Rechnername %s): %s"
      % (repo_gelesen, "gesucht" if benutzer else "nicht gesucht", "gesucht" if rechner else "nicht gesucht", [wp.zeile(f) for f in repo_treffer[:12]]))
# Binärdateien (bis zum 24.11.2026 übersprungen: 61 Dateien) werden roh durchsucht; der Lauf oben schliesst sie ein.
# Seit dem 25.11.2026 (Nachtlauf vom 26.11.2026: desktop-login.oga/.wav entfernt, Plan 0.8 Nr. 116) sind es 60,
# seit dem Nachtlauf vom 27.11.2026 54 (die Kopien aus dem freedesktop-Klangthema entfernt, je .oga und .wav, Nr. 128).
roh_endungen = sorted({os.path.splitext(p)[1] for p in repo_zaehler["roh"]})
check(len(repo_zaehler["roh"]) >= 54 and {".ttf", ".png", ".jpg", ".mp4", ".pdf", ".qsb", ".wav"} <= set(roh_endungen)
      and not [f for f in repo_treffer if f[1] == wp.ROH],
      "Rohsuche: %d Binärdateien durchsucht (%s), kein Fund" % (len(repo_zaehler["roh"]), " ".join(roh_endungen)))
# Textdateien mit anderer Endung (bis zum 25.11.2026 nur gezählt: 52 Dateien) werden durchsucht wie alle anderen
# (seit dem Nachtlauf vom 26.11.2026 50: shell/assets/discord.svg und reddit.svg entfernt, Plan 0.8 Nr. 117;
# seit dem Nachtlauf vom 27.11.2026 49: package-sources/appimage.svg entfernt, Nr. 129;
# im Nachtlauf vom 28.11.2026 erst 50: packaging/fedora/alpe-shell.rpmlintrc aus E3 (Merge des Zweigs vom Mac),
# dann 49: shell/assets/hyprland.svg entfernt, Nr. 143)
# (Plan 0.8 Nr. 110); der Lauf oben schliesst sie ein und zählt sie mit.
andere_endungen = sorted({os.path.splitext(p)[1] or os.path.basename(p) for p in repo_zaehler["andere_endung"]})
check(len(repo_zaehler["andere_endung"]) >= 49 and {".svg", ".frag"} <= set(andere_endungen)
      and not [f for f in repo_treffer if f[0] in repo_zaehler["andere_endung"]],
      "Textdateien mit anderer Endung durchsucht: %d (%s), kein Fund" % (len(repo_zaehler["andere_endung"]), " ".join(andere_endungen)))
# SVG-Pfaddaten: Zahlenfolgen im Attribut d sehen wie IP-Adressen aus und zählen nicht (topography.svg; bis Nr. 143
# auch hyprland.svg).
# Nur dort: dieselbe Zahl in einem anderen Attribut, in Text oder in einer anderen Datei zählt, und jede andere Art
# zählt auch in Pfaddaten. Die Proben sind zusammengesetzt, damit sie in dieser Datei nicht als Fund stehen.
pfad_ip = "1.18.66." + "08"
svg_probe = ('<svg>\n<path fill="#000" d="m288.53,0c4.14,5.84-6.19.39.22.78.44,%s,1.77\n  l2,0 %s" />\n'
             '<path data-wert="%s" d=\'M0 0\' />\n<desc>%s</desc>\n</svg>\n') % (pfad_ip, pfad_ip, pfad_ip, pfad_ip)
check([f[1:] for f in wp.funde("x/muster.svg", svg_probe)] == [(4, "IP-Adresse", pfad_ip), (5, "IP-Adresse", pfad_ip)],
      "SVG: eine IP-Adresse in Pfaddaten (Attribut d, auch über zwei Zeilen) ist kein Fund, in einem anderen Attribut und im Text schon")
check([f[1] for f in wp.funde("x/muster.txt", svg_probe)] == [2, 3, 4, 5] and len(wp.funde("x/MUSTER.SVG", svg_probe)) == 2,
      "SVG: die Ausnahme der Pfaddaten gilt nur für Dateien mit Endung .svg (gross oder klein); in einer anderen Datei zählt jede Zeile")
# Nur das Attribut d selbst: Endet ein anderer Attributname auf «d» (id, data-d, xlink:d), zählt die Adresse darin;
# d mit einfachen Anführungszeichen ist Pfaddaten wie mit doppelten.
attribut_probe = ('<path id="%s" />\n<path data-d="%s" />\n<use xlink:d="%s" />\n<path d=\'M0 0 %s\' />\n'
                  % (pfad_ip, pfad_ip, pfad_ip, pfad_ip))
check([f[1:] for f in wp.funde("x/muster.svg", attribut_probe)] == [(1, "IP-Adresse", pfad_ip), (2, "IP-Adresse", pfad_ip), (3, "IP-Adresse", pfad_ip)],
      "SVG: eine IP-Adresse in id, data-d und xlink:d ist ein Fund (nur das Attribut d zählt als Pfaddaten), in d='…' keiner")
mac_probe = "aa:bb:cc:dd:ee:" + "02"
heim_probe = "/".join(("", "home", "erika"))
check([f[2:] for f in wp.funde("x/muster.svg", '<path d="M0 0 %s %s" />' % (mac_probe, heim_probe))]
      == [("Pfad in ein Home-Verzeichnis", heim_probe), ("MAC-Adresse", mac_probe)],
      "SVG: andere Arten (Pfad in ein Home, MAC-Adresse) zählen auch in Pfaddaten")
# Proben der Rohsuche: erfundene Werte in Bytes, wie sie in Metadaten stehen (ASCII, UTF-16 LE und BE), zwischen
# Fülldaten. Zusammengesetzt, damit die Werte in dieser Datei nicht als Fund stehen.
heim = "/".join(("", "home", "erika", "Bilder", "berg.png"))
fuell = bytes(range(256)) * 4
for lage, daten, art in (("Pfad in ein Home als ASCII", fuell + heim.encode("ascii") + b"\0" + fuell, "Pfad in ein Home-Verzeichnis"),
                         ("Pfad in ein Home als UTF-16 LE", fuell + heim.encode("utf-16-le") + fuell, "Pfad in ein Home-Verzeichnis"),
                         ("Pfad in ein Home als UTF-16 BE", b"\xfe\xff" + heim.encode("utf-16-be") + fuell, "Pfad in ein Home-Verzeichnis"),
                         ("Pfad in ein Home als Hex-Zeichenkette mit UTF-16 BE (so legt testpage.pdf Titel und Erzeuger ab)",
                          fuell + b"/Producer <FEFF" + heim.encode("utf-16-be").hex().upper().encode() + b">" + fuell, "Pfad in ein Home-Verzeichnis"),
                         ("Pfad in ein Home als Hex-Zeichenkette ohne Marke, mit Zeilenumbruch", fuell + b"/Producer <" + heim.encode().hex()[:20].encode()
                          + b"\n" + heim.encode().hex()[20:].encode() + b">" + fuell, "Pfad in ein Home-Verzeichnis"),
                         ("Benutzername im Autorfeld", fuell + b"/Author (Erika)" + fuell, "Benutzername"),
                         ("Rechnername als UTF-16", fuell + "Aufgenommen auf werkbank".encode("utf-16-le") + fuell, "Rechnername"),
                         ("MAC-Adresse", fuell + b"\x01" + ("aa:bb:cc:dd:ee:" + "01").encode() + b"\x02" + fuell, "MAC-Adresse"),
                         ("IP-Adresse", fuell + b"\x01" + ("192.168.1." + "21").encode() + b"\x02" + fuell, "IP-Adresse")):
    # Die Pfad-Proben laufen ohne Namenssuche, sonst wäre «erika» im Pfad ein zweiter Fund.
    namen_roh = ("", "") if art.startswith("Pfad") else ("erika", "werkbank")
    check(wp.ist_binaer(daten) and [f[1:3] for f in wp.roh_funde("x/probe.bin", daten, *namen_roh)] == [(wp.ROH, art)],
          "Rohsuche findet in einer Binärdatei: " + lage)
check(wp.roh_funde("x/probe.bin", fuell + ("002.202.202." + "20").encode() + b" 192.0.2.7 00:00:5E:00:53:4A /home/nutzer/x" + fuell, "erika", "werkbank") == [],
      "Rohsuche: Ziffernfolge mit führender Null, Dokumentationsbereiche und Platzhalter sind kein Fund")
kurz_roh = "p" + "x7"
check(wp.roh_funde("x/probe.bin", fuell + ("erika@" + kurz_roh + ":~$ ").encode() + fuell, "", kurz_roh) == []
      and wp.funde("x/probe.txt", "erika@" + kurz_roh + ":~$ ", "", kurz_roh) != [],
      "Rohsuche: ein Name unter vier Zeichen wird in Binärdaten nicht gesucht (bekannte Grenze, in komprimierten Daten träfe er zufällig)")
probe_roh_ausnahme = [{"glob": "x/*.bin", "art": "IP-Adresse", "muster": re.compile(r"10\.0\.0\.2"), "treffer": 0}]
check(wp.roh_funde("x/probe.bin", fuell + b" 10.0.0.2 " + fuell, ausnahmen=probe_roh_ausnahme) == [] and probe_roh_ausnahme[0]["treffer"] == 1
      and len(wp.roh_funde("y/probe.bin", fuell + b" 10.0.0.2 " + fuell, ausnahmen=probe_roh_ausnahme)) == 1,
      "Rohsuche: die Ausnahmeliste gilt auch für Binärdateien, nur für Datei, Art und Wert")
with tempfile.TemporaryDirectory(prefix="alpe-werte-roh-") as roh_ordner:
    with open(os.path.join(roh_ordner, "bild.png"), "wb") as handle:
        handle.write(b"\x89PNG\r\n\x1a\n" + fuell + b"tEXtComment\0" + heim.encode() + fuell)
    with open(os.path.join(roh_ordner, "muster.svg"), "w", encoding="utf-8") as handle:
        handle.write('<svg>\n<path d="M0,0 %s" />\n<desc>%s</desc>\n</svg>\n' % (pfad_ip, pfad_ip))
    # Textendung, aber mit NUL-Byte: gilt als binär und wird zusätzlich zeilenweise durchsucht. Der kurze Rechnername
    # steht im Rechnerfeld einer Journal-Zeile – roh wird er nicht gesucht, zeilenweise schon.
    with open(os.path.join(roh_ordner, "journal.txt"), "wb") as handle:
        handle.write(b"Kopf\0\n" + ("Oct 11 22:14:15 %s su[42]: Sitzung\n" % kurz_roh).encode())
    roh_zaehler = {}
    roh_gelesen, roh_treffer = wp.durchsuche(roh_ordner, [], benutzer="", rechner=kurz_roh, zaehler=roh_zaehler)
    check([wp.zeile(f) for f in roh_treffer] == ["bild.png (Binärdatei, Rohsuche) Pfad in ein Home-Verzeichnis «%s»" % "/".join(("", "home", "erika")),
                                               "journal.txt:2 Rechnername «%s»" % kurz_roh,
                                               "muster.svg:3 IP-Adresse «%s»" % pfad_ip]
          and roh_zaehler == {"roh": ["bild.png", "journal.txt"], "andere_endung": ["muster.svg"]} and roh_gelesen == 1,
          "Lauf über einen Ordner: Fund in einer Binärdatei wird gemeldet und benannt; eine Datei mit Textendung und "
          "NUL-Byte wird roh und zusätzlich zeilenweise durchsucht; eine Textdatei mit anderer Endung (.svg) wird gelesen und "
          "gezählt, ihr Fund ausserhalb der Pfaddaten gemeldet")
ueberholt = ["%s %s %s" % (a["glob"], a["art"], a["text"]) for a in wp.ueberholte(ausnahmen, repo_treffer, benutzer, rechner)]
check(ueberholt == [], "jede Ausnahme trifft mindestens einen Fund (sonst ist sie überholt): %s" % ueberholt)
# Überholt darf eine Ausnahme nur heissen, wenn ihre Art in diesem Lauf gesucht wurde. Benutzer- und Rechnername
# kommen vom Rechner; nachgestellt werden die Lagen, in denen der Lauf über solche Ausnahmen nichts weiss.
# Die erfundenen Namen sind zusammengesetzt, damit sie in dieser Datei nicht als Wort stehen.
namens_ausnahmen = [a for a in ausnahmen if a["art"] in wp.RECHNERABHAENGIG]
for lage, b, r in (("CI: Allerweltsname, Rechnername aus einem Zeichen – beide Arten nicht gesucht", wp.eigener_name("runner"), wp.eigener_name("c")),
                   ("CI: Allerweltsname, kurzer Rechnername – nur im Zusammenhang gesucht, kommt nirgends vor", wp.eigener_name("runner"), wp.eigener_name("ci")),
                   ("CI: Rechnername gesucht, kommt nirgends vor", wp.eigener_name("runner"), wp.eigener_name("fv-" + "az1234-567")),
                   ("anderer Rechner: Benutzername gesucht, kommt nirgends vor", wp.eigener_name("wen" + "delin"), "")):
    lage_ausnahmen = wp.lade_ausnahmen()
    _gelesen, lage_treffer = wp.durchsuche(REPO, lage_ausnahmen, benutzer=b, rechner=r)
    check(lage_treffer == [] and wp.ueberholte(lage_ausnahmen, lage_treffer, b, r) == []
          and (not namens_ausnahmen or any(a["treffer"] == 0 for a in lage_ausnahmen if a["art"] in wp.RECHNERABHAENGIG)),
          "überholte Ausnahmen – %s: keine Ausnahme gilt als überholt, auch keine Namens-Ausnahme ohne Treffer (seit dem "
          "13.12.2026 enthält die Liste keine; den Fall prüfen die erfundenen Ausnahmen weiter unten)" % lage)


# Drucker-Testseite: Die eingebettete PDF-Datei nannte den Ursprung im Titel und auf der Seite; die Namensprüfung
# sah das nicht (sie überspringt Binärdateien). Die Datei wird jetzt erzeugt, unkomprimiert und ohne Datum.
import subprocess
import zlib

erzeuger = subprocess.run([sys.executable, os.path.join(REPO, "entwicklung", "testseite", "erzeugen.py"), "--pruefen"], capture_output=True, text=True)
with open(os.path.join(REPO, "core", "internal", "config", "embedded", "testpage.pdf"), "rb") as handle:
    testseite = handle.read()
sichtbar = testseite + testseite.decode("latin-1").replace("\x00", "").encode("latin-1")
for strom in re.findall(rb"stream\r?\n(.*?)endstream", testseite, re.S):
    try:
        sichtbar += zlib.decompress(strom)
    except zlib.error:
        pass
titel = re.search(rb"/Title <FEFF([0-9A-F]+)>", testseite)
check(erzeuger.returncode == 0, "testpage.pdf ist die Ausgabe von entwicklung/testseite/erzeugen.py: " + erzeuger.stdout.strip())
check("Alpe – Drucker-Testseite" in wp.hex_ketten(testseite).splitlines() and "entwicklung/testseite/erzeugen.py" in wp.hex_ketten(testseite).splitlines(),
      "Rohsuche liest die hex-kodierten Metadaten von testpage.pdf (Titel, Erzeuger) im Klartext mit")
check(titel is not None and bytes.fromhex(titel.group(1).decode()).decode("utf-16-be") == "Alpe – Drucker-Testseite"
      and b"/Filter" not in testseite and b"CreationDate" not in testseite,
      "testpage.pdf: eigener Titel, Inhalt unkomprimiert (für jede Suche lesbar), kein Datum")
check(not re.search(rb"(?i)dank|dms|dux", sichtbar) and b"github.com/alpe-shell/alpe" in testseite,
      "testpage.pdf nennt den Ursprung nicht mehr (Titel, Metadaten, Seitentext), Fusszeile verweist auf Alpe")

# Rechner, der wie seine Distribution heisst (Mac-Test vom 23.11.2026: 12 Funde, alles Erwähnungen der
# Distribution). Ein solcher Name wird gesucht, aber nur in eindeutigem Zusammenhang gemeldet.
distro = "Asa" + "hi"
check(wp.eigener_name(distro) == distro and distro.lower() in wp.MEHRDEUTIGE_NAMEN,
      "Rechner «%s»: der Name wird gesucht (kein Allerweltsname), gilt aber als mehrdeutig" % distro)
distro_ausnahmen = wp.lade_ausnahmen()
_gelesen, distro_treffer = wp.durchsuche(REPO, distro_ausnahmen, benutzer="", rechner=wp.eigener_name(distro))
erwaehnungen = sum(len(re.findall(r"(?i)(?<![A-Za-z0-9])%s(?![A-Za-z0-9])" % distro, read(REPO, datei)))
                   for datei in ("README.md", "CLAUDE.md"))
check(distro_treffer == [] and erwaehnungen >= 2,
      "Rechner «%s»: die %d Erwähnungen der Distribution in README.md und CLAUDE.md (und alle anderen im Repo) sind kein Fund: %s"
      % (distro, erwaehnungen, [wp.zeile(f) for f in distro_treffer[:12]]))
check(wp.ueberholte(distro_ausnahmen, distro_treffer, "", wp.eigener_name(distro)) == [],
      "Rechner «%s»: keine Ausnahme gilt deshalb als überholt" % distro)
for probe in ("Fedora %s Remix" % distro, "| MacBook Air M2 | Fedora %s Remix | Hyprland |" % distro, 'case "%s":' % distro.lower(),
              "ID=fedora-%s-remix" % distro.lower(), "die %s-Treiber" % distro, "https://%slinux.org/%s" % (distro.lower(), distro.lower())):
    check(wp.funde("x/probe.txt", probe, "", distro) == [], "Rechner «%s»: blosse Erwähnung ist kein Fund: %s" % (distro, probe))
for probe in ("erika@%s:~$ ls" % distro.lower(), "ssh %s" % distro.lower(), '"hostname": "%s"' % distro, "Hostname: %s" % distro,
              "hostnamectl set-hostname %s" % distro.lower(), "HOSTNAME=%s" % distro.lower(), "/".join(("", "home", distro.lower(), "bild.png"))):
    check(any(f[2] == "Rechnername" for f in wp.funde("x/probe.txt", probe, "", distro)),
          "Rechner «%s»: im eindeutigen Zusammenhang weiterhin ein Fund: %s" % (distro, probe))
check(any(f[2] == "Rechnername" for f in wp.funde("x/probe.txt", "Bild von der Werkbank", "", "werkbank")),
      "ein Rechnername, der nichts anderes bezeichnet, wird weiterhin als blosses Wort gemeldet")
# Rechnerfeld von Journal-Zeilen im Syslog-Format, und kurze Rechnernamen (Namen unter vier Zeichen wurden bis zum
# 24.11.2026 gar nicht gesucht). Die Zeilen sind die Beispiele aus RFC 3164 (5.4) und RFC 5424
# (6.5), dazu die Schreibweisen von journalctl; an der Stelle von «mymachine» steht der gesuchte Name.
SYSLOG = ("<34>Oct 11 22:14:15 %s su: 'su root' failed for lonvick on /dev/pts/8",
          "<34>1 2003-10-11T22:14:15.003Z %s.example.com su - ID47 - BOM'su root' failed for lonvick on /dev/pts/8",
          "Oct 11 22:14:15 %s su[42]: 'su root' failed for lonvick on /dev/pts/8",
          "Oct 11 22:14:15.003000 %s kernel: usb 1-1: new device",
          "2003-10-11T22:14:15+0100 %s systemd[1]: Started su.",
          "2003-10-11T22:14:15.003000+01:00 %s su[42]: von 192.0.2.7",
          "Sat 2003-10-11 22:14:15 CET %s systemd[1]: Started su.",          # journalctl -o short-full, with-unit
          "Sat 2003-10-11 22:14:15 AEST %s su[42]: 'su root' failed",
          "Sat 2003-10-11 22:14:15 +04 %s su[42]: Zone ohne Buchstabenkürzel",
          "<34>1 2003-10-11T22:14:15.5Z %s su 42 ID47 - 'su root' failed")    # RFC 5424: ein bis sechs Stellen Bruchteile
kurz = "p" + "x7"   # erfundener kurzer Rechnername, zusammengesetzt
check(wp.eigener_name(kurz) == kurz and wp.eigener_name("x") == "" and wp.eigener_name("runner") == "" and wp.eigener_name("werkbank.lan") == "werkbank",
      "kurze Namen ab zwei Zeichen werden gesucht (nur im Zusammenhang), ein einzelnes Zeichen und Allerweltsnamen nicht")
for name in (distro.lower(), kurz, "mymachine"):
    for probe in SYSLOG:
        treffer = wp.funde("x/probe.txt", probe % name, "", name)
        check([(f[2], f[3]) for f in treffer] == [("Rechnername", name)],
              "Rechner «%s»: Rechnerfeld im Syslog-Format ist ein Fund (genau der Name): %s" % (name, probe % name))
for probe in ("erika@%s:~$ ls" % kurz, "ssh %s" % kurz, "HOSTNAME=%s" % kurz, "/".join(("", "home", kurz, "bild.png"))):
    check(any(f[2] == "Rechnername" for f in wp.funde("x/probe.txt", probe, "", kurz)), "kurzer Rechnername «%s»: im eindeutigen Zusammenhang ein Fund: %s" % (kurz, probe))
for name in (distro.lower(), kurz):
    for probe in ("um 22:14:15 %s gestartet" % name, "Oct 11 22:14:15 mymachine %s[42]: läuft" % name, "Oct 11 22:14:15 mymachine su: %s: nicht gefunden" % name,
                  "um 22:14:15 lief %s su: ein kleingeschriebenes Wort nach der Uhrzeit ist keine Zeitzone" % name,
                  "Oct 11 22:14:15 host %s su[42]: Rechner mit vier Buchstaben vor dem Namen" % name,
                  "die Taste %s und der Wert %s7" % (name, name), "22:14:15 %s" % name, "22:14:15%s" % name, "x%s y-%s %s.conf" % (name, name, name),
                  "1065910455.003000 %s su[42]: Ausgabe ohne Uhrzeit (short-unix) – bekannte Grenze" % name):
        check(wp.funde("x/probe.txt", probe, "", name) == [], "Rechner «%s»: kein Fund ausserhalb des Rechnerfelds: %s" % (name, probe))


def probe_ueberholt(art, treffer=0):
    return {"glob": "x", "art": art, "muster": re.compile("x"), "text": "x", "treffer": treffer}


fest, name_a, name_b = probe_ueberholt("IP-Adresse"), probe_ueberholt("Benutzername"), probe_ueberholt("Benutzername", 2)
check(wp.ueberholte([fest, name_a], [], "", "") == [fest] and wp.ueberholte([fest, name_a], [], "erika", "") == [fest],
      "überholte Ausnahmen: eine immer gesuchte Art ohne Treffer ist überholt; ein Name, der nicht gesucht wird oder nirgends vorkommt, sagt nichts")
check(wp.ueberholte([name_a, name_b], [], "erika", "") == [name_a] and wp.ueberholte([name_a, name_b], [], "", "") == []
      and wp.ueberholte([name_a], [("y", 1, "Benutzername", "erika")], "erika", "") == [name_a]
      and wp.ueberholte([name_a], [("y", 1, "Rechnername", "werkbank")], "erika", "werkbank") == [],
      "überholte Ausnahmen: kommt der gesuchte Name im Repo vor (Treffer oder Fund derselben Art), ist eine Namens-Ausnahme ohne Treffer überholt")
check(len(ausnahmen) <= 30 and all(a["frist"] and len(a["grund"]) >= 15 for a in ausnahmen),
      "Ausnahmeliste kurz (%d Einträge), jede mit Frist und Begründung" % len(ausnahmen))
for art, probe in (("Pfad in ein Home-Verzeichnis", "source = /home/erika/bild.png"), ("IP-Adresse", "host 192.168.1.20"), ("MAC-Adresse", "aa:bb:cc:dd:ee:ff"),
                   ("Gerätekennung", '"1234:abcd"'), ("Benutzername", "Ordner von Erika."), ("Rechnername", "ssh werkbank")):
    check(any(f[2] == art for f in wp.funde("x/probe.txt", probe, "erika", "werkbank")), "Repo-Muster erkennt: " + art)
check(wp.funde("x/probe.txt", "/home/nutzer/a ~/b $HOME/c 127.0.0.1 0.0.0.0 v1.2.3 12:34:56 erikas instances/home/projekt", "erika", "werkbank") == [],
      "Repo-Muster: Platzhalter, Loopback, Versionen, Uhrzeiten und Wortteile sind kein Fund")
probe_ausnahme = [{"glob": "a/*_test.go", "art": "IP-Adresse", "muster": re.compile(r"10\.0\.0\.2"), "treffer": 0}]
check(wp.funde("a/b_test.go", "10.0.0.2", ausnahmen=probe_ausnahme) == [] and probe_ausnahme[0]["treffer"] == 1
      and [f[3] for f in wp.funde("a/b_test.go", "10.0.0.2 10.0.0.3 /home/erika/x", ausnahmen=probe_ausnahme)] == ["/home/erika", "10.0.0.3"]
      and len(wp.funde("a/c.go", "10.0.0.2", ausnahmen=probe_ausnahme)) == 1,
      "Ausnahme gilt nur für Datei, Art und genau den erwarteten Wert – ein neuer Fund in derselben Datei schlägt an")
# Nachbarn der Dokumentationsbereiche, zusammengesetzt, damit sie in dieser Datei nicht selbst als Fund stehen.
NACHBARN = ["192.0.3." + "7", "198.51.101." + "1", "203.0.114." + "9", "192.0.2." + "256", "00:00:5E:00:54:" + "4A", "00:00:5F:00:53:" + "01"]
check(wp.funde("x/probe.txt", "00:00:5E:00:53:4A 00-00-5e-00-53-ff 192.0.2.7 198.51.100.255 203.0.113.0") == []
      and [f[3] for f in wp.funde("x/probe.txt", " ".join(NACHBARN))] == NACHBARN,
      "Repo-Muster: Dokumentationsbereiche (RFC 7042, RFC 5737) sind kein Fund, Nachbarbereiche schon")
check(not [a["text"] for a in ausnahmen if a["frist"] == "Phase B" and a["art"] == "MAC-Adresse"],
      "keine MAC-Adresse mehr mit Frist Phase B: die Testdaten des Ursprungs tragen Adressen aus dem Dokumentationsbereich")

# Kein fremdes Plugin im Bar-Layout: sathiAi stand bis zum Halt nach D7 im ausgelieferten Design.
FREMD_IM_DESIGN = set()
for variante in sorted(os.listdir(os.path.join(REPO, "design"))):
    datei = os.path.join(REPO, "design", variante, "settings.json")
    if not os.path.isfile(datei):
        continue
    kennungen = [(w["id"] if isinstance(w, dict) else w) for leiste in json.loads(read(datei)).get("barConfigs", [])
                 for seite in ("leftWidgets", "centerWidgets", "rightWidgets") for w in leiste.get(seite, [])]
    unbekannt = sorted(set(kennungen) - registriert - plugin_ids)
    check(len(registriert) >= 25 and len(kennungen) >= 5 and set(unbekannt) <= FREMD_IM_DESIGN,
          "design/%s: alle %d Widget-Kennungen der Leiste sind registriert oder Repo-Plugins (fremd: %s)" % (variante, len(kennungen), unbekannt))

# ---------------------------------------------------------------- Dienst: Systembus nur über internal/systembus
# godbus hält in dbus.SystemBus() eine paketweite Sperre über den Verbindungsaufbau ohne Zeitgrenze; ein Bus,
# der nicht antwortet, hielt so den Start des ganzen Dienstes auf (docs/plan/dienst-systembus.md). Die eine
# Verbindung baut internal/systembus mit Zeitgrenze auf; sonst ruft im Dienst nichts diese Funktionen auf.
eigene_verbindungen = []
for ordner, _, dateien in os.walk(os.path.join(REPO, "core")):
    if os.path.join("core", "internal", "systembus") in ordner or os.path.join("core", "internal", "mocks") in ordner:
        continue
    for datei in dateien:
        if not datei.endswith(".go"):
            continue
        pfad = os.path.join(ordner, datei)
        for nummer, zeile in enumerate(open(pfad, encoding="utf-8"), 1):
            code = zeile.split("//")[0]
            if re.search(r"\bdbus\.(SystemBus|ConnectSystemBus|SystemBusPrivate|SystemBusPrivateHandler)\(", code):
                eigene_verbindungen.append("%s:%d" % (os.path.relpath(pfad, REPO), nummer))
check(not eigene_verbindungen, "kein eigener Verbindungsaufbau zum Systembus ausserhalb von core/internal/systembus\n%s" % "\n".join(eigene_verbindungen))
systembus_go = read(REPO, "core", "internal", "systembus", "systembus.go")
check("dbus.ConnectSystemBus(dbus.WithContext(" in systembus_go and "time.AfterFunc(" in systembus_go and "context.WithTimeout" not in systembus_go.split("func Verbinden")[1].split("\nfunc ")[0].replace("Ein context.WithTimeout", ""),
      "systembus.Verbinden: Zeitgrenze über Timer und abbrechbaren Context, nicht über WithTimeout (das schlösse die Verbindung auch nach Erfolg)")

# Nachtlauf vom 12.12.2026, Teil 5.2: der Name des Home-Ordners (oft der Vorname) zählt wie der Kontoname, auch wenn er
# davon abweicht – zur Laufzeit gelesen, ohne Klartext im Repository (rot vorher: nur der Kontoname wurde gesucht). Die
# erfundenen Namen sind zusammengesetzt; getpwuid wird nur für diesen Aufruf ersetzt.
heim_name, konto_name = "Gun" + "dolfine", "konto" + "zwei"
class _Konto:
    pw_name, pw_dir = konto_name, "/" + "/".join(("home", heim_name))
with tempfile.TemporaryDirectory(prefix="alpe-test-werte-heim-") as heim_ordner:
    with open(os.path.join(heim_ordner, "liesmich.md"), "w", encoding="utf-8") as handle:
        handle.write("Notiz von %s.\nUnd ein Wort mit %s darin: %sweg.\n" % (heim_name, heim_name.upper(), heim_name.lower()))
    alt_getpwuid = wp.pwd.getpwuid
    wp.pwd.getpwuid = lambda _uid: _Konto
    try:
        _g, heim_treffer = wp.durchsuche(heim_ordner, [], rechner="")
    finally:
        wp.pwd.getpwuid = alt_getpwuid
check([(f[1], f[2], f[3]) for f in heim_treffer] == [(1, "Benutzername", heim_name), (2, "Benutzername", heim_name.upper())],
      "Teil 5.2: der Name des Home-Ordners wird wie der Kontoname gesucht (ganzes Wort, ohne Rücksicht auf Gross/klein), "
      "auch wenn er vom Kontonamen abweicht: %r" % [(f[1], f[3]) for f in heim_treffer])

# Nachtlauf vom 13.12.2026, Teil 2.1 (Plan 0.8 Nr. 161 (11)): LICENSE und NOTICE nennen als Urheber nur das Pseudonym,
# und die Ausnahmeliste kennt keinen Benutzernamen mehr – die Werteprüfung lehnt den Namen damit überall ab (am PC über
# den Namen des Home-Ordners; in der CI heisst das Konto «runner», darum diese Prüfungen am Text, die überall greifen).
# Rot vorher: LICENSE Z. 3 und NOTICE nannten zusätzlich einen Namen vor dem Pseudonym, zwei Ausnahmen «Benutzername».
URHEBER = "Copyright (c) 2026 alpemessi"
# Die Meldungen nennen nur Zeilennummern, nie den Inhalt: sonst stünde ein Name, den diese Prüfung findet, im
# öffentlichen Protokoll der CI.
lizenz_zeilen = read(REPO, "LICENSE").splitlines()
check(len(lizenz_zeilen) > 2 and lizenz_zeilen[2] == URHEBER,
      "LICENSE Z. 3 lautet genau «%s» (Inhalt hier nicht ausgegeben)" % URHEBER)
notice_zeilen = read(REPO, "NOTICE").splitlines()
notice_urheber = [n for n, z in enumerate(notice_zeilen, 1) if "alpemessi" in z]
notice_falsch = [n for n in notice_urheber if ("%s," % URHEBER) not in notice_zeilen[n - 1]
                 or re.search(r"\d{4} \S+ \(alpemessi\)", notice_zeilen[n - 1])]
check(notice_urheber != [] and notice_falsch == [],
      "NOTICE nennt als Urheber von Alpe nur «%s», ohne Namen davor (abweichende Zeilen: %s)" % (URHEBER, notice_falsch))
benutzer_ausnahmen = [a["glob"] for a in ausnahmen if a["art"] == "Benutzername"]
check(benutzer_ausnahmen == [], "tools/werte-ausnahmen.txt ohne Ausnahme der Art «Benutzername»: %r" % benutzer_ausnahmen)

# Nachtlauf vom 13.12.2026, Teil 2.2 (Plan 0.8 Nr. 161 (12)): ein Wetterort mit Koordinaten zählt im ganzen Repo, auch in
# Testdaten; erfundene Orte nur über die Ausnahmeliste. Rot vorher: die Werteprüfung kannte die Art nicht. Die Proben
# sind zusammengesetzt, damit sie hier nicht selbst als Fund stehen.
k_art = getattr(wp, "KOORDINATEN", None)
k_breite, k_laenge = "46." + "93", "8." + "61"
k_ost, k_nord = "2701" + "000", "1180" + "000"
k_probe = ("mod.build(%s, %s)\n\"latitude\": %s,\nPLZ 9997; Höhe 612.0; Version 47.1; Nummer 2701000\nnur %s allein\n"
           "Punkte %s;%s und %s/%s\nLV95 %s;%s\nGeoJSON [%s, %s]\n") % (
    k_breite, k_laenge, k_breite, k_breite, k_breite, k_laenge, k_breite, k_laenge, k_ost, k_nord, k_laenge, k_breite)
k_funde = [(f[1], f[2]) for f in wp.funde("tests/test_beispiel.py", k_probe)]
check(k_art == "Koordinaten" and k_funde == [(1, k_art), (2, k_art), (5, k_art), (5, k_art), (6, k_art), (7, k_art)],
      "Teil 2.2: Koordinaten in Testdaten werden gemeldet (Paar mit Komma, Strichpunkt oder Schrägstrich, Feld latitude, "
      "Landeskoordinaten LV95, Länge vor Breite), eine einzelne Zahl, Versionen, Höhen und Postleitzahlen nicht: %r" % k_funde)
k_svg = '<svg><path d="M %s,%s l1,1" /><desc>%s, %s</desc></svg>\n' % (k_breite, k_laenge, k_breite, k_laenge)
check(k_art is not None and [(f[1], f[2]) for f in wp.funde("x/karte.svg", k_svg)] == [(1, k_art)]
      and len([f for f in wp.funde("x/karte.txt", k_svg) if f[2] == k_art]) == 2,
      "Teil 2.2: in den Pfaddaten einer SVG-Datei zählen Koordinaten nicht, im Text daneben schon")
check(k_art is not None and wp.roh_funde("x/video.mp4", ("%s, %s" % (k_breite, k_laenge)).encode() + b"\0") == [],
      "Teil 2.2: in Binärdateien werden keine Koordinaten gesucht (zufällige Ziffernfolgen)")
k_ausnahme = [a for a in ausnahmen if a["art"] == "Koordinaten" and a["glob"] == "tests/test_fetch.py"]
check(k_ausnahme != [] and [f for f in wp.funde("tests/test_fetch.py", "build(%s, %s)\n" % ("46." + "50", "7." + "50"), ausnahmen=k_ausnahme)] == []
      and len(wp.funde("tests/test_fetch.py", "build(%s, %s)\n" % (k_breite, k_laenge), ausnahmen=k_ausnahme)) == 1,
      "Teil 2.2: der erfundene Ort in test_fetch.py ist ausgenommen, ein anderer Ort in derselben Datei nicht")

# Nachtlauf vom 13.12.2026, Teil 2.2b (Plan 0.8 Nr. 161 (12)), als allgemeine Regel ohne Namen (Prüfung zu Teil 2,
# Befund 4): (1) Favoriten des Sport-Plugins («Sportart:Kennung» in Einstellungen, Harness, Attrappen und Tests) tragen
# nur erfundene Kennungen ab 900000; (2) ausgelieferte Oberfläche und Doku nennen keine Mannschaft aus der Tabelle
# HOCKEY_TEAMS des Plugins (etwa in der Testmitteilung des Sport-Tabs). Die Tabellen selbst zählen alle Mannschaften
# der Liga auf und bleiben. Rot vorher: Testmitteilung, Beispiel in docs/technik.md, Favoriten im Harness, in den
# Attrappen und in tests/test_sport.py. Ausgenommen bis zum Entscheid über die Musterdaten des Generators: der
# Fixture-Generator, dessen Ausgabe nur er selbst erzeugen darf. Regel (2) gilt für alles Ausgelieferte und die Doku:
# shell/, plugins/ (ohne die Tabellen im Plugin selbst), design/, docs/, README.md und CHANGELOG.md.
FAVORIT_KENNUNG = re.compile(r"(?<![\w-])(?:hockey|soccer|basketball|football):(\d+)(?!\d)")
FAVORIT_OFFEN = {"entwicklung/sportharness/make_fixtures.py"}
sport_quelle = read(REPO, "plugins", "alpeSport", "sport")
sport_namen = sorted(set(re.findall(r'^\s+\d{6}: \("[^"]+", "([^"]+)"', sport_quelle, re.M)))
favorit_funde, name_funde = [], []
for rel in wp.dateien(REPO):
    if rel in FAVORIT_OFFEN:
        continue
    try:
        inhalt = read(REPO, rel)
    except (UnicodeDecodeError, IsADirectoryError, FileNotFoundError):
        continue
    for nummer, zeile in enumerate(inhalt.splitlines(), 1):
        if any(int(k) < 900000 for k in FAVORIT_KENNUNG.findall(zeile)):
            favorit_funde.append("%s:%d" % (rel, nummer))
        if ((rel.startswith(("shell/", "plugins/", "design/", "docs/")) or rel in ("README.md", "CHANGELOG.md"))
                and rel != "plugins/alpeSport/sport" and any(n in zeile for n in sport_namen)):
            name_funde.append("%s:%d" % (rel, nummer))
check(len(sport_namen) >= 10, "Teil 2.2b: Tabelle HOCKEY_TEAMS des Sport-Plugins gelesen (%d Namen)" % len(sport_namen))
check(favorit_funde == [], "Teil 2.2b: Favoriten nur mit erfundenen Kennungen ab 900000: %s" % favorit_funde)
check(name_funde == [], "Teil 2.2b: Ausgeliefertes und Doku nennen keine Mannschaft der Tabelle des Sport-Plugins: %s" % name_funde)

# Nachtlauf vom 13.12.2026, Teil 2.4: die Doku der Prüfung (Docstring von tools/werte-pruefen.py und der Abschnitt in
# docs/technik.md) nennt den Namen des Home-Ordners, die Koordinaten und dass es für Namen keine Ausnahme mehr gibt.
# Rot vorher: beide nannten nur Konto- und Rechnernamen.
def _abschnitt(text, titel):
    teil = text.split(titel, 1)[1] if titel in text else ""
    return re.split(r"\n#{1,3} ", teil, maxsplit=1)[0]
doku_werte = {"Docstring": wp.__doc__ or "",
              "docs/technik.md": _abschnitt(read(REPO, "docs", "technik.md"), "### Prüfung auf persönliche Werte")}
for wo, text in doku_werte.items():
    einzeilig = " ".join(text.split())
    fehlt = [w for w in ("Home-Ordners", "Koordinaten", "keine Ausnahme", "alpemessi") if w not in einzeilig]
    check(fehlt == [], "Teil 2.4: %s nennt Namen des Home-Ordners, Koordinaten und «keine Ausnahme» für Namen (fehlt: %s)" % (wo, fehlt))

# Plan 0.8 Nr. 161 (13) (Q14 (c), Q15 (a); Nachtlauf vom 13.12.2026, Teil 4): dgop, dcal, dfiles und fail/dankfiles
# stehen mit Frist und Grund auf der Ausnahmeliste der Namensprüfung – je eine Zeile, wie sie im Repository bzw. zur
# Laufzeit vorkommt, ist dort erlaubt, mit Frist «Phase B» bzw. «solange die Anbindung besteht»; eine Zeile mit einem
# alten Namen ohne diese Namen bleibt verboten (rot vor Teil 4: keiner der Einträge da). Die alten Namen in den Testzeilen
# sind zusammengesetzt, damit diese Datei selbst keine Fundstelle der Namensprüfung wird.
_alt_u, _alt_m = "d" + "ux", "d" + "ms"
import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location("namen_pruefen", os.path.join(REPO, "tools", "namen-pruefen.py"))
_np = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_np)
_regeln = _np.ausnahmen()
_faelle = [("core/internal/server/dgop/handlers.go", 'func HandleRequest(conn net.Conn, req models.Request, dgopClient *dgop.Client) {'),
           ("shell/Modules/Bar/Widgets/CpuMonitor.qml", "        DgopService.addRef([\"cpu\"]);"),
           ("shell/Common/settings/SettingsSpec.js", "    matugenTemplateDgop: { def: true },"),
           ("core/cmd/alpe-dienst/commands_doctor.go", '\t\t{"%s-calendar", "dcal", "Calendar app", false},' % _alt_u),
           ("core/cmd/alpe-dienst/commands_doctor.go", '\t\tname: "dfiles",'),
           ("core/internal/thumbnails/x.go", 'fail := filepath.Join(cache, "thumbnails", "fail/dankfiles")')]
_fehlt = [f for f in _faelle if not _np.erlaubt(f[0], f[1], _regeln)]
check(_fehlt == [], "Nr. 161 (13): dgop, dcal, dfiles und fail/dankfiles stehen auf der Ausnahmeliste der Namensprüfung: "
      + str(_fehlt))
_fristen = {}
for _glob, _pat, _frist in _regeln:
    # dgop: die Einträge der eigenen Schnittstelle, ausgewählt nach dem Ort (shell/, core/, Grundlinie von qmllint) –
    # seit Teil 6 nennt auch der Eintrag zu den Paketen von 1.0 in get.sh «dgop» (Frist Umzug-Ende), der zählt hier
    # nicht (Prüfung zu Teil 6, Befund 3: nach Glob, nicht nach dem Wortlaut des Musters)
    if _pat is not None and "gop" in _pat.pattern and _glob in ("shell/*", "core/*", "entwicklung/qmllint/grundlinie.txt"):
        _fristen.setdefault("gop", set()).add(_frist)
    for _name in ("dcal", "fail/dankfiles"):
        if _pat is not None and _name in _pat.pattern:
            _fristen.setdefault(_name, set()).add(_frist)
check(_fristen.get("gop") == {"Phase B"} and _fristen.get("fail/dankfiles") == {"Phase B"}
      and _fristen.get("dcal") == {"solange die Anbindung besteht"},
      "Nr. 161 (13): Fristen – dgop und fail/dankfiles «Phase B», dcal/dfiles «solange die Anbindung besteht»: "
      + str(_fristen))
check(not _np.erlaubt("shell/Modules/Bar/Widgets/CpuMonitor.qml", "    property string %sWert: \"\"" % _alt_m, _regeln),
      "Nr. 161 (13): die neuen Einträge erlauben keine Zeile mit einem alten Namen ohne ihre Namen")
# Prüfung zu Teil 6, Befund 2: get.sh und docs/technik.md haben Einträge mit Mustern je Begriff, keine für die ganze
# Datei – ein neuer alter Name dort (hier der Zustandsordner von 1.0) fällt weiter auf
_neu_alt = [("get.sh", 'x="$HOME/.local/state/%s"' % _alt_m),
            ("docs/technik.md", "Der Zustand liegt unter `~/.local/state/%s`." % _alt_m)]
check(not [p for p, z in _neu_alt if _np.erlaubt(p, z, _regeln)],
      "Nr. 161 (10): in get.sh und docs/technik.md fällt ein neuer alter Name weiter auf (Muster je Begriff)")

print("\nalle Prüfungen bestanden" if failures == 0 else f"\n{failures} FEHLER")
sys.exit(1 if failures else 0)
