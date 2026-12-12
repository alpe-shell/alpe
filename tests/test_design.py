#!/usr/bin/env python3
"""Prüft tools/design.py: Export lässt Persönliches weg, Einspielen ergibt dasselbe Aussehen.

    python3 tests/test_design.py        nimmt shell/ im Repository (oder ALPE_SHELL_DIR) für alpe-kwin.py
"""
import json
import os
import subprocess
import sys
import tempfile

# Nachtlauf vom 09.12.2026, Teil 2: alle Temp-Ordner dieses Tests liegen unter einem eigenen Ordner, der am Ende weggeht
# (vorher blieben sie je Lauf unter TMPDIR liegen; tests/test_temp_ordner.py prüft das)
import atexit  # noqa: E402
import shutil  # noqa: E402
tempfile.tempdir = tempfile.mkdtemp(prefix="alpe-test-design-")
atexit.register(shutil.rmtree, tempfile.tempdir, True)

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(os.path.dirname(HERE), "tools", "design.py")
STUB = os.path.join(HERE, "data", "kwinstub")
SHELL = os.environ.get("ALPE_SHELL_DIR") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "shell")
failures = 0


def check(cond, msg):
    global failures
    print(("ok    " if cond else "FEHLER ") + msg)
    if not cond:
        failures += 1


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text if isinstance(text, str) else json.dumps(text))


def home(name):
    h = os.path.join(tmp, name)
    os.makedirs(h)
    return h


def run(h, *args, stdin="", **extra):
    env = dict(os.environ, HOME=h, XDG_CONFIG_HOME=os.path.join(h, ".config"), XDG_STATE_HOME=os.path.join(h, ".local", "state"),
               XDG_DATA_HOME=os.path.join(h, ".local", "share"), XDG_DATA_DIRS=os.path.join(h, "sys"),
               ALPE_SHELL_DIR=SHELL, ALPE_DESIGN_DIR=design, ALPE_KWRITECONFIG=os.path.join(STUB, "kwriteconfig6"),
               ALPE_BUSCTL=os.path.join(STUB, "busctl"), ALPE_KWIN_VERSION="6.8.3", XDG_CURRENT_DESKTOP="KDE", ALPE_DESIGN_NO_SERVICE="1",
               **extra)
    return subprocess.run([sys.executable, TOOL] + list(args), env=env, input=stdin, capture_output=True, text=True)


tmp = tempfile.mkdtemp()
design = os.path.join(tmp, "repo-design")

# ---------------------------------------------------------------- Rechner des Autors
a = home("autor")
pics = os.path.join(a, "Bilder")
write(os.path.join(pics, "berg.jpg"), "JPEG")             # eigenes Foto
write(os.path.join(pics, "fremd.png"), "PNG")              # fremdes Foto
write(os.path.join(a, ".config", "alpe", "farben.json"), {"primary": "#ffffff"})
write(os.path.join(a, ".config", "alpe", "settings.json"), {
    "configVersion": 7,
    "currentThemeName": "custom",
    "customThemeFile": os.path.join(a, ".config", "alpe", "farben.json"),
    "fontFamily": "Inter Variable",
    "cornerRadius": 18,
    "barConfigs": [{"id": "default", "position": 0, "screenPreferences": ["DP-2"],
                    "leftWidgets": [{"id": "fremdesPlugin", "enabled": True}, "launcherButton",
                                    {"id": "gpuTemp", "enabled": True, "selectedGpuIndex": 0, "pciId": "1234:abcd"}],
                    "rightWidgets": ["nochEinFremdes", {"id": "alpeSport", "enabled": True}, "clock"]}],
    "dockConfigs": [{"id": "dock", "screenPreferences": [{"name": "DP-2"}]}],
    "dashTabs": ["overview", "weather", "plugin_alpeRadar", "plugin_alpeSport"],
    "screenPreferences": {"notifications": ["DP-2"]},
    "updaterCustomCommand": "update-all",
    "updaterUseCustomCommand": True,
    "useAutoLocation": False,
    "lockScreenVideoPath": os.path.join(a, "Videos", "berge.mp4"),
    "launcherLogoCustomPath": os.path.join(a, "Bilder", "logo.svg"),
})
write(os.path.join(a, ".local", "state", "alpe", "session.json"), {
    "isLightMode": False,
    "wallpaperPath": os.path.join(pics, "berg.jpg"),
    "wallpaperPathLight": os.path.join(pics, "alt-hell.png"),
    "perModeWallpaper": False,
    "weatherLocation": "Beispielhausen",
    "weatherCoordinates": "46.50,7.50",
    "latitude": 46.50,
    "deviceMaxVolumes": {"HyperX": 100},
    "vpnLastConnected": "ProtonVPN CH",
    "launcherQueryHistory": ["kontoauszug"],
    "dockPins": {"dock": ["kitty", "org.kde.dolphin", "gibtsnicht"]},
    "barPinnedApps": ["kitty"],
    "trayItemOrder": ["nm-applet"],
    "recentColors": ["#720a0a"],
    "locale": "de_CH",
    "islandFreePositions": {"DP-2:default": {"x": 0.5, "y": 0.1}},
    "desktopWidgetGridSettings": {"DP-2": {"size": 40}},
    "materialWallpapers": {"": {"shared": {"preset": "alpe", "seed": "#d52b1e"}}, "DP-2": {"shared": {"preset": "wellen", "seed": "#112233"}}},
    "materialWallpaperProfiles": {"gipfel": {"name": "Gipfel", "layers": [{"shape": "alpeLogo"}]}},
    "nightModeEnabled": True,
    "nightModeTemperature": 4200,
    "unbekannterSchluessel": 1,
})
write(os.path.join(a, ".config", "alpe", "plugin_settings.json"), {
    "alpeSport": {"favorites": ["hockey:900001"], "favoriteNames": {"hockey:900001": {"name": "EHC Beispiel"}},
                  "streams": {"nl": {"name": "MySports", "url": "https://x"}}, "order": ["nl", "nba"], "growDetail": True, "notifyGoals": False},
    "alpeMeteoSwiss": {"pointName": "Beispielhausen", "units": "metric", "showRain": True},
    "fremdesPlugin": {"x": 1},
})
cfg = os.path.join(a, ".config")
write(os.path.join(cfg, "kwinrc"), "[Plugins]\nbetter_blur_dxEnabled=true\nkwin4_effect_shapecornersEnabled=true\n\n[Round-Corners]\nSize=14\n\n"
      "[Effect-better-blur-dx]\nBlurStrength=9\nWindowClasses=dev.zed.Zed\\nwingdrive\n\n[Windows]\nPlacement=Centered\n")
write(os.path.join(cfg, "kdeglobals"), "[KDE]\nAnimationDurationFactor=0.5\n")
write(os.path.join(cfg, "kwinrulesrc"), "[General]\nOrder=titel,zed,brief,wing\n\n[titel]\nDescription=Alpe: ohne Titelleiste\ndecorationpolicy=none\ndecorationpolicyrule=2\ntypes=33\n\n"
      "[zed]\nDescription=Zed\nwmclass=dev.zed.Zed\nwmclassmatch=1\nopacityactive=86\nopacityactiverule=2\n\n"
      "[brief]\nDescription=Bewerbung\ntitle=Bewerbung_Meier.docx\ntitlematch=1\nabove=true\naboverule=2\n\n"
      "[wing]\nDescription=WingDrive (WingDrive)\nwmclass=wingdrive\nwmclassmatch=1\ntitle=WingDrive\ntitlematch=1\nopacityactive=90\nopacityactiverule=2\n")
layout = {"background": {"source": "image", "image": os.path.join(pics, "berg.jpg"), "path": os.path.join(pics, "berg.jpg"),
                         "fallback": os.path.join(a, ".cache", "alpe", "lock-standbild.jpg")},
          "reference": {"profile": os.path.join(a, ".config", "alpe", "lockprofil")},
          "widgets": [{"type": "image", "path": os.path.join(pics, "fremd.png")}, {"type": "image", "path": os.path.join(pics, "berg.jpg")},
                      {"type": "label", "text": "{date:%H}", "font": {"family": "AlfaSlabOne"}}]}
write(os.path.join(cfg, "kscreenlockerrc"), "[Greeter][LnF][General]\nStyle=hyprlock\nLayout=" + json.dumps(layout) + "\n")

# Antworten: berg.jpg ja, fremd.png nein (in dieser Reihenfolge gefragt: Hintergrund zuerst)
out = run(a, "export", "--bilder", "fragen", stdin="j\nn\n")
check(out.returncode == 0, "Export läuft durch\n" + out.stdout + out.stderr)
d = os.path.join(design, "kde")
s = json.load(open(os.path.join(d, "settings.json")))
check(s["fontFamily"] == "Inter Variable" and s["cornerRadius"] == 18 and s["dashTabs"][-1] == "plugin_alpeSport", "Aussehen übernommen (Schrift, Ecken, Dash-Tabs)")
check(s["barConfigs"][0]["screenPreferences"] == ["all"] and s["dockConfigs"][0]["screenPreferences"] == ["all"], "Leiste und Dock auf allen Bildschirmen statt DP-2")
check("screenPreferences" not in s and "updaterCustomCommand" not in s and "updaterUseCustomCommand" not in s, "Bildschirm-Zuordnung und eigener Aktualisierungsbefehl weg")
check(s["useAutoLocation"] is True, "Wetter folgt beim neuen Nutzer dem Standort")
check("lockScreenVideoPath" not in s and "launcherLogoCustomPath" not in s, "Pfade in den eigenen Ordner weggelassen")
check(s["barConfigs"][0]["leftWidgets"] == ["launcherButton", {"id": "gpuTemp", "enabled": True, "selectedGpuIndex": 0}],
      "Kennung der Grafikkarte (pciId) im Widget gpuTemp weggelassen, das Widget bleibt; Widget eines fremden Plugins weg")
check(s["barConfigs"][0]["rightWidgets"] == [{"id": "alpeSport", "enabled": True}, "clock"],
      "Bar-Layout: fremdes Plugin weg, mitgeliefertes Plugin und eingebautes Widget bleiben")
check(s["customThemeFile"] == "@DESIGN@/farben.json" and os.path.isfile(os.path.join(d, "farben.json")), "eigenes Farbschema kommt mit")
se = json.load(open(os.path.join(d, "session.json")))
check(se["wallpaperPath"] == "@DESIGN@/bilder/berg.jpg" and os.path.isfile(os.path.join(d, "bilder", "berg.jpg")), "bestätigtes eigenes Hintergrundbild kommt mit")
check(not {"weatherLocation", "weatherCoordinates", "latitude", "deviceMaxVolumes", "vpnLastConnected", "launcherQueryHistory"} & set(se), "Wetterort, Geräte, VPN, Suchverlauf weg")
check(set(se) == {"isLightMode", "wallpaperPath", "perModeWallpaper", "materialWallpapers", "materialWallpaperProfiles", "nightModeEnabled", "nightModeTemperature"},
      "Session: nur Schlüssel der Gestaltung – keine Anheftungen, Tray-Reihenfolge, Farbverlauf, Sprache, Bildschirm-Positionen, nichts Unbekanntes\n%s" % sorted(se))
check(se["materialWallpapers"] == {"": {"shared": {"preset": "alpe", "seed": "#d52b1e"}}} and se["materialWallpaperProfiles"] == {"gipfel": {"name": "Gipfel", "layers": [{"shape": "alpeLogo"}]}},
      "Material-Vorlage und eigene Form kommen mit, der Eintrag je Bildschirm nicht")
check("DP-2" not in open(os.path.join(d, "session.json")).read() and "Material-Vorlage je Bildschirm" in out.stdout + open(os.path.join(d, "manifest.json")).read(),
      "kein Bildschirmname in der Session, Hinweis dazu")
p = json.load(open(os.path.join(d, "plugins.json")))
check(p["alpeSport"] == {"order": ["nl", "nba"], "growDetail": True, "notifyGoals": False}, "Sport: Reihenfolge und Schalter, keine Favoriten und Streams")
check(p["alpeMeteoSwiss"] == {"units": "metric", "showRain": True} and "fremdesPlugin" not in p, "MeteoSchweiz ohne Ort; fremde Plugins nicht")
k = json.load(open(os.path.join(d, "kwin.json")))
keys = {(e[0], e[1], e[2]) for e in k["einstellungen"]}
check(("kwinrc", "Round-Corners", "Size") in keys and ("kdeglobals", "KDE", "AnimationDurationFactor") in keys and ("kwinrc", "Windows", "Placement") not in keys, "KWin: Ecken, Unschärfe, Animation – nicht das Verhalten")
check([r["Description"] for r in k["regeln"]] == ["Alpe: ohne Titelleiste", "Zed", "WingDrive"], "Fensterregeln: nur-Titel-Regel weg, «Fenster anklicken»-Regel ohne Titel behalten " + str([r["Description"] for r in k["regeln"]]))
wing = [r for r in k["regeln"] if r["Description"] == "WingDrive"][0]
check("title" not in wing and wing["wmclass"] == "wingdrive" and wing["opacityactive"] == "90", "WingDrive: Klasse und Deckkraft bleiben, Titel weg")
check("wallpaperPathLight" not in se and not os.path.exists(os.path.join(d, "bilder", "alt-hell.png")), "ungenutztes Hell-Bild nicht gefragt und nicht übernommen")
lay = json.loads(k["sperrbildschirm"]["Layout"])
check("fallback" not in lay["background"] and "profile" not in lay.get("reference", {}), "Sperrbildschirm: unbekannte Felder mit Pfad entfernt")
check([w.get("path") for w in lay["widgets"] if w["type"] == "image"] == ["@DESIGN@/bilder/berg.jpg"], "Sperrbildschirm: fremdes Bild entfernt, eigenes umgeschrieben")
check(lay["background"]["image"] == "@DESIGN@/bilder/berg.jpg" and not os.path.exists(os.path.join(d, "bilder", "fremd.png")), "fremdes Foto nicht im Repository")
everything = "".join(open(os.path.join(d, f)).read() for f in os.listdir(d) if f.endswith(".json"))
check(a not in everything and "Beispielhausen" not in everything and "EHC Beispiel" not in everything and "Bewerbung" not in everything, "kein Pfad, Ort, Favorit oder Dateiname im Design")
m = json.load(open(os.path.join(d, "manifest.json")))
check("AlfaSlabOne" in m["schriften"] and "Inter Variable" in m["schriften"] and m["bilder"] == ["berg.jpg"], "Manifest: Schriften und Bilder")

# ---------------------------------------------------------------- neuer Nutzer
b = home("neu")
# Ein Design aus einem älteren Export kann noch Zustand tragen (Anheftungen, Farbverlauf, Sprache); der heutige
# Export schreibt keinen mehr, und das Einspielen übernimmt ihn nicht (Plan 0.8 Nr. 83).
aelter = json.load(open(os.path.join(d, "session.json")))
aelter.update({"dockPins": {"dock": ["kitty", "org.kde.dolphin", "gibtsnicht"]}, "barPinnedApps": ["kitty"], "recentColors": ["#123456"],
               "locale": "fr_CH", "trayItemOrder": ["fremd"], "unbekannterSchluessel": 1})
write(os.path.join(d, "session.json"), aelter)
for app in ("kitty.desktop", "org.kde.dolphin.desktop"):
    write(os.path.join(b, "sys", "applications", app), "[Desktop Entry]\nName=x\nExec=x\n")
write(os.path.join(b, ".config", "alpe", "settings.json"), {"fontFamily": "Noto Sans", "eigenerSchluessel": 1, "useAutoLocation": False,
                                                         "dankLauncherV2ShowFooter": False, "alpeLockStyle": "dms",
                                                         "matugenSpec": "dms", "eigeneListe": ["dms_power", "dms_powerx"],
                                                         "eigeneWidgets": [{"id": "launcherButton", "launcherLogoMode": "dank"}]})
write(os.path.join(b, ".local", "state", "alpe", "session.json"), {"weatherLocation": "Bern", "dockPins": {"dock": ["firefox"]}, "recentColors": ["#abcdef"], "locale": "de_CH",
                                                                 "materialWallpapers": {"": {"shared": {"preset": "dank", "seed": "#d0bcff"}}},
                                                                 "materialWallpaperProfiles": {"eigen": {"name": "dank", "layers": [{"shape": "dankLogo"}]}}})
write(os.path.join(b, ".config", "kwinrulesrc"), "[General]\nOrder=eigen\n\n[eigen]\nDescription=Firefox\nwmclass=firefox\n")
out = run(b, "apply", "--ja")
check(out.returncode == 0 and "eingespielt" in out.stdout, "Einspielen läuft durch\n" + out.stdout + out.stderr)
base = os.path.join(b, ".local", "share", "alpe", "design")
s2 = json.load(open(os.path.join(b, ".config", "alpe", "settings.json")))
check(s2["fontFamily"] == "Inter Variable" and s2["eigenerSchluessel"] == 1, "Design gewinnt, eigene andere Einstellungen bleiben")
check(s2.get("launcherShowFooter") is False and "dankLauncherV2ShowFooter" not in s2 and s2.get("alpeLockStyle") == "standard", "Schlüssel und Werte aus 1.0 unter den neuen Namen")
check(s2["customThemeFile"] == os.path.join(base, "farben.json") and os.path.isfile(s2["customThemeFile"]), "Farbschema an Ort und Stelle")
check(s2["matugenSpec"] == "alpe" and s2["eigeneListe"] == ["alpe_power", "dms_powerx"] and s2["eigeneWidgets"][0]["launcherLogoMode"] == "alpe",
      "Kennungen der Version 44: matugen-Spec, Starter-Einträge, Logo-Modus")
check(not any(key.startswith("dms_") for key in s2.get("builtInPluginSettings", {})), "Starter-Einträge des Designs heissen alpe_*")
se2 = json.load(open(os.path.join(b, ".local", "state", "alpe", "session.json")))
check(se2["materialWallpapers"][""]["shared"]["preset"] == "alpe" and se2["materialWallpaperProfiles"]["eigen"] == {"name": "dank", "layers": [{"shape": "alpeLogo"}]},
      "Session: Material-Vorlage «Alpe» und Form alpeLogo, eigene Namen bleiben")
check(se2["materialWallpaperProfiles"].get("gipfel") == {"name": "Gipfel", "layers": [{"shape": "alpeLogo"}]} and len(se2["materialWallpaperProfiles"]) == 2,
      "Session: die Form des Designs kommt dazu, die eigene Form des Nutzers bleibt")
check(se2["wallpaperPath"] == os.path.join(base, "bilder", "berg.jpg") and os.path.isfile(se2["wallpaperPath"]), "Hintergrund eingespielt")
check(se2["weatherLocation"] == "Bern" and s2["useAutoLocation"] is False, "eigener Wetterort bleibt (kein Umschalten auf Standort)")
c = home("leer")
run(c, "apply", "--ja")
check(json.load(open(os.path.join(c, ".config", "alpe", "settings.json")))["useAutoLocation"] is True, "frischer Nutzer: Wetter nach Standort")
check(se2["dockPins"] == {"dock": ["firefox"]} and se2["recentColors"] == ["#abcdef"] and se2["locale"] == "de_CH",
      "Einspielen: Anheftungen, Farbverlauf und Sprache des Nutzers bleiben, auch wenn ein älteres Design eigene mitbringt")
check(not {"barPinnedApps", "trayItemOrder", "unbekannterSchluessel"} & set(se2), "Einspielen: Zustand und Unbekanntes aus dem Design kommen nicht in die Session")
check("nicht übernommen, weil Zustand" in out.stdout and "dockPins" in out.stdout, "Einspielen nennt, was es aus der Session des Designs weglässt")
werkzeug_text = open(TOOL, encoding="utf-8").read()
check("installed_pins" not in werkzeug_text and "for key in SESSION_GESTALTUNG" not in werkzeug_text.split("def write_design")[1].split("\ndef ")[0] and "if key in SESSION_GESTALTUNG" in werkzeug_text.split("def write_design")[1].split("\ndef ")[0],
      "Einspielen filtert die Session über SESSION_GESTALTUNG; der alte Pin-Filter ist weg")
rules = open(os.path.join(b, ".config", "kwinrulesrc")).read()
check("Description=Firefox" in rules and "Description=Zed" in rules and "Description=Alpe: ohne Titelleiste" in rules and "rules=" not in rules, "Fensterregeln dazu, eigene bleiben, Format KWin 6.8")
lock = open(os.path.join(b, ".config", "kscreenlockerrc")).read()
check(base + "/bilder/berg.jpg" in lock and "@DESIGN@" not in lock, "Sperrbildschirm mit dem eingespielten Bild")
check(os.path.isdir(os.path.join(b, ".config", "alpe", "design-sicherung")), "bisherige Dateien gesichert")
out = run(b, "apply", "--ja")
check(open(os.path.join(b, ".config", "kwinrulesrc")).read().count("Description=Zed") == 1, "zweites Einspielen legt Regeln nicht doppelt an")
check("Eingespielt: kde" in run(b, "status").stdout, "status nennt das eingespielte Design")

# ---------------------------------------------------------------- KDE ohne gestaltetes Layout, mit eigener Vorlage
e = home("autor2")
write(os.path.join(e, "Bilder", "logo.png"), "PNG")
write(os.path.join(e, "Bilder", "fremd.png"), "PNG")
write(os.path.join(e, ".config", "alpe", "settings.json"), {"fontFamily": "Inter"})
write(os.path.join(e, ".config", "alpe", "hyprlock.conf"),
      "background {\n    path = %s/Bilder/fremd.png\n    blur_passes = 3\n}\n\nimage {\n    path = %s/Bilder/logo.png\n    size = 300\n}\n\n"
      "image {\n    path = %s/Bilder/fremd.png\n    size = 200\n}\n\nlabel {\n    text = $TIME\n    font_family = AlfaSlabOne\n}\n" % (e, e, e))
out = run(e, "export", "--bilder", "fragen", stdin="n\nj\n")
conf = open(os.path.join(design, "kde", "hyprlock.conf")).read()
check("@DESIGN@/bilder/logo.png" in conf and "fremd" not in conf and conf.count("image {") == 1 and "blur_passes = 3" in conf and "label {" in conf,
      "eigene hyprlock-Vorlage: fremdes Bild samt Block weg, Hintergrund ohne Bild bleibt, eigenes umgeschrieben\n" + conf)
# N6 (Auflage zu E4.8c-3/E4.17): apply wertet den Rückgabewert von «lockscreen.sh hyprlock» aus. Gelingt es, «gestaltet»;
# kann lockscreen.sh die nötige Sicherung nicht anlegen (~/.local/state/alpe schreibgeschützt, E4.8c-3), endet es mit 1
# und apply meldet «nicht gestaltet» statt «gestaltet». Ausgelöst über eine unlesbare Sicherung am alten Ort (Cache):
# die Übernahme nach ~/.local/state/alpe scheitert (E4.8c-3), design.py selbst schreibt dort weiter. kreadconfig6 als
# Attrappe über ALPE_KREADCONFIG (lockscreen.sh liest das bisherige Layout; leer = keines), nie das echte Programm.
kread = os.path.join(tmp, "kreadconfig6-leer")
write(kread, "#!/bin/sh\nexit 0\n")
os.chmod(kread, 0o755)
h_ok = home("sperre-ok")
out = run(h_ok, "apply", "--ja", ALPE_KREADCONFIG=kread)
check(out.returncode == 0 and "Sperrbildschirm gestaltet" in out.stdout and "nicht gestaltet" not in out.stdout,
      "N6: lockscreen.sh hyprlock gelingt: «Sperrbildschirm gestaltet»\n" + out.stdout[-600:] + out.stderr[-400:])
h_rot = home("sperre-rot")
alt_ort = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.join(h_rot, ".cache"), "alpe", "layout.vorher.json")
alt_da = os.path.lexists(alt_ort)
if not alt_da:
    write(alt_ort, "{}\n")
    os.chmod(alt_ort, 0o000)
try:
    out = run(h_rot, "apply", "--ja", ALPE_KREADCONFIG=kread)
finally:
    if not alt_da:
        os.chmod(alt_ort, 0o644)
        os.remove(alt_ort)
check("Sperrbildschirm nicht gestaltet (siehe Meldung oben)" in out.stdout and "Sperrbildschirm gestaltet" not in out.stdout
      and "FEHLER" in out.stdout + out.stderr,
      "N6: lockscreen.sh hyprlock endet mit 1 (keine Sicherung möglich): «nicht gestaltet», FEHLER-Zeile davor\n"
      + out.stdout[-800:] + out.stderr[-400:])

# ---------------------------------------------------------------- kitty und fastfetch
f = home("autor3")
write(os.path.join(f, ".config", "alpe", "settings.json"), {"fontFamily": "Inter"})
write(os.path.join(f, ".config", "kitty", "kitty.conf"),
      "font_family JetBrains Mono\ninclude themes/alpe.conf\nbackground_image %s/Bilder/x.png\nremote_control_password geheim\n# password-Kommentar bleibt\n" % f)
write(os.path.join(f, ".config", "kitty", "themes", "alpe.conf"), "background #13212C\n")
write(os.path.join(f, ".config", "kitty", "kitty.conf.vor-alpe"), "alt\n")
write(os.path.join(f, ".config", "fastfetch", "config.jsonc"),
      json.dumps({"logo": {"type": "file", "source": f + "/.config/fastfetch/alpe-logo.txt"}, "modules": ["title", "separator", "kernel"]}))
write(os.path.join(f, ".config", "fastfetch", "alpe-logo.txt"), "LOGO")
out = run(f, "export", "--bilder", "nein")
pk = os.path.join(design, "kde", "programme")
kconf = open(os.path.join(pk, "kitty", "kitty.conf")).read()
check(os.path.isfile(os.path.join(pk, "kitty", "themes", "alpe.conf")) and "~/Bilder/x.png" in kconf and "geheim" not in kconf
      and "password-Kommentar" in kconf and not os.path.exists(os.path.join(pk, "kitty", "kitty.conf.vor-alpe"))
      and not os.path.exists(os.path.join(pk, "fastfetch", "alpe-logo.txt")) and f not in open(os.path.join(pk, "fastfetch", "config.jsonc")).read(),
      "kitty und fastfetch exportiert: Pfade als ~, Passwortzeile und Sicherungen weg\n" + out.stdout)
g = home("neu3")
write(os.path.join(g, ".config", "kitty", "kitty.conf"), "font_size 9\n")
out = run(g, "apply", "--ja")
ff = open(os.path.join(g, ".config", "fastfetch", "config.jsonc")).read()
saved = [d for d in os.listdir(os.path.join(g, ".config", "alpe", "design-sicherung"))]
check("JetBrains Mono" in open(os.path.join(g, ".config", "kitty", "kitty.conf")).read()
      and os.path.isfile(os.path.join(g, ".config", "kitty", "themes", "alpe.conf"))
      and any(os.path.isfile(os.path.join(g, ".config", "alpe", "design-sicherung", d, "programme", "kitty", "kitty.conf")) for d in saved)
      and os.path.join(g, ".config", "fastfetch", "alpe-logo.txt") in ff and "alpe version --short" in ff,
      "kitty und fastfetch eingespielt, bisherige kitty.conf gesichert, fastfetch mit Logo und Version\n" + out.stdout + out.stderr)

# ---------------------------------------------------------------- Tabellen der Version 44
# design.py und die Migration der Shell (Namen44.js) führen dieselben Paare alt → neu.
import importlib.util
import re
spec = importlib.util.spec_from_file_location("alpe_design", TOOL)
werkzeug = importlib.util.module_from_spec(spec)
spec.loader.exec_module(werkzeug)
quelle = open(os.path.join(SHELL, "Common", "settings", "Namen44.js"), encoding="utf-8").read()
paare_shell = set(re.findall(r'"(\w+)": "(\w+)"', quelle))
paare_werkzeug = set(werkzeug.STARTER_IDS.items()) | {("dms", "alpe")} | set(werkzeug.PAGE_IDS.items())
for tabelle in (werkzeug.VALUES_BY_KEY, werkzeug.MATERIAL_VALUES):
    for werte in tabelle.values():
        paare_werkzeug |= set(werte.items())
check(paare_shell == paare_werkzeug and len(paare_shell) == 18, "design.py und Namen44.js führen dieselben Kennungen\n%s" % sorted(paare_shell ^ paare_werkzeug))
check(werkzeug.RENAMED_VALUES["matugenSpec"] == {"dms": "alpe"} and all(key in quelle for key in list(werkzeug.VALUES_BY_KEY) + list(werkzeug.PAGE_LIST_KEYS) + list(werkzeug.MATERIAL_KEYS) + list(werkzeug.MATERIAL_VALUES)),
      "dieselben Schlüssel in beiden Tabellen")

# ---------------------------------------------------------------- Session: Gestaltung oder Zustand (Plan 0.8 Nr. 79)
# Jeder Schlüssel der Session ist eingeordnet; exportiert wird nur die Gestaltung.
schluessel = set()
for datei in (os.path.join(SHELL, "Common", "settings", "SessionSpec.js"), os.path.join(SHELL, "Alpe", "Common", "settings", "SharedSessionSpec.js")):
    schluessel |= set(re.findall(r'^    "?(\w+)"?: \{', open(datei, encoding="utf-8").read(), re.M))
gestaltung, zustand = set(werkzeug.SESSION_GESTALTUNG), set(werkzeug.SESSION_ZUSTAND)
check(len(schluessel) >= 100 and {"dockPins", "materialWallpapers", "wallpaperPathDark"} <= schluessel, "Schlüssel der Session aus beiden Spec-Dateien gelesen (%d)" % len(schluessel))
check(not gestaltung & zustand and len(gestaltung) == len(werkzeug.SESSION_GESTALTUNG) and len(zustand) == len(werkzeug.SESSION_ZUSTAND),
      "kein Schlüssel doppelt oder in beiden Listen\n%s" % sorted(gestaltung & zustand))
check(schluessel == gestaltung | zustand, "jeder Schlüssel der Session ist als Gestaltung oder Zustand eingeordnet, keiner ist erfunden\n%s" % sorted(schluessel ^ (gestaltung | zustand)))
check(not gestaltung & {"dockPins", "barPinnedApps", "trayItemOrder", "recentColors", "locale", "weatherLocation", "islandFreePositions", "desktopWidgetGridSettings"},
      "Anheftungen, Verläufe, Ort, Sprache und Bildschirm-Positionen sind Zustand")
check(set(werkzeug.MATERIAL_KEYS) <= gestaltung, "Material-Vorlage und Formen sind Gestaltung")
for variante in sorted(os.listdir(os.path.join(os.path.dirname(HERE), "design"))):
    pfad = os.path.join(os.path.dirname(HERE), "design", variante, "session.json")
    if os.path.isfile(pfad):
        fremd = set(json.load(open(pfad, encoding="utf-8"))) - gestaltung
        check(not fremd, "design/%s/session.json enthält nur Gestaltung\n%s" % (variante, sorted(fremd)))

seiten = werkzeug.renamed({"settingsHiddenPages": ["auto", "dank_dash", "dankbar_dot", "dash", "printers"], "anderes": ["dank_dash"]})
check(seiten == {"settingsHiddenPages": ["auto", "dash", "bar_dot", "printers"], "anderes": ["dank_dash"]},
      "ausgeblendete Seiten tragen die neuen Seiten-IDs, ohne Doppel; andere Listen bleiben\n%s" % seiten)

# ---------------------------------------------------------------- matugen-Vorlagen fremder Programme
# Das ausgelieferte Design schaltet die Vorlagen für Firefox, Neovim, Zen und Zed nicht ein. Der Export schreibt
# sie immer aus; eingespielt werden sie nur ohne bestehende Einstellungen.
vier = ["matugenTemplateFirefox", "matugenTemplateNeovim", "matugenTemplateZenBrowser", "matugenTemplateZed"]
check(sorted(werkzeug.SETTINGS_NUR_NEU) == sorted(vier) and not any(werkzeug.SETTINGS_NUR_NEU.values()), "SETTINGS_NUR_NEU: genau die vier Vorlagen, alle aus")
for variante in sorted(os.listdir(os.path.join(os.path.dirname(HERE), "design"))):
    pfad = os.path.join(os.path.dirname(HERE), "design", variante, "settings.json")
    if os.path.isfile(pfad):
        geliefert = json.load(open(pfad, encoding="utf-8"))
        check(all(geliefert.get(key) is False for key in vier), "design/%s: Vorlagen für Firefox, Neovim, Zen und Zed sind aus" % variante)
m1 = home("matugen-autor")
write(os.path.join(m1, ".config", "alpe", "settings.json"), dict({"configVersion": 44, "cornerRadius": 9}, **{key: True for key in vier}))
out = run(m1, "export", "--bilder", "nein")
exportiert = json.load(open(os.path.join(design, "kde", "settings.json"), encoding="utf-8"))
check(out.returncode == 0 and all(exportiert.get(key) is False for key in vier) and exportiert.get("cornerRadius") == 9,
      "Export: hat der Exportierende die vier Vorlagen an, stehen sie im Design trotzdem aus\n%s" % out.stdout[-300:])
m2 = home("matugen-frisch")
out = run(m2, "apply", "--ja")
frisch = json.load(open(os.path.join(m2, ".config", "alpe", "settings.json"), encoding="utf-8"))
check(out.returncode == 0 and all(frisch.get(key) is False for key in vier), "Einspielen ohne bestehende Einstellungen: die vier Vorlagen sind aus")
m3 = home("matugen-bestand")
bestand = {"configVersion": 44, "cornerRadius": 3, "matugenTemplateFirefox": True, "matugenTemplateNeovim": False}   # Zen und Zed fehlen: Vorgabe der Shell
write(os.path.join(m3, ".config", "alpe", "settings.json"), bestand)
out = run(m3, "apply", "--ja")
danach = json.load(open(os.path.join(m3, ".config", "alpe", "settings.json"), encoding="utf-8"))
check(out.returncode == 0 and danach.get("cornerRadius") == 9 and {key: danach.get(key, "fehlt") for key in vier}
      == {"matugenTemplateFirefox": True, "matugenTemplateNeovim": False, "matugenTemplateZenBrowser": "fehlt", "matugenTemplateZed": "fehlt"},
      "Einspielen mit bestehenden Einstellungen: die vier Vorlagen bleiben, wie sie waren (auch fehlende Schlüssel), der Rest kommt vom Design\n%s"
      % {key: danach.get(key, "fehlt") for key in vier})

# ---------------------------------------------------------------- E4.12a: service() hält alpe.service an und startet es
# Bisher lief jeder Fall mit ALPE_DESIGN_NO_SERVICE=1; hier service() allein, systemctl als Attrappe über ALPE_SYSTEMCTL
# (schreibt jeden Aufruf in eine Liste, «is-active» antwortet nach ATTRAPPE_AKTIV), nie das echte systemctl.
liste = os.path.join(tmp, "systemctl-aufrufe.txt")
attrappe = os.path.join(tmp, "systemctl-attrappe")
write(attrappe, '#!/bin/bash\necho "$*" >> "%s"\ncase "$*" in *is-active*) exit "${ATTRAPPE_AKTIV:-3}" ;; esac\nexit 0\n' % liste)
os.chmod(attrappe, 0o755)
# Falle unter dem echten Namen vorne im PATH: ein Aufruf am Weg über ALPE_SYSTEMCTL vorbei erreicht nie das echte
# systemctl (so lief die Gegenprobe gegen den alten Stand ins Leere statt an den Benutzerdienst)
fallen = os.path.join(tmp, "fallen")
write(os.path.join(fallen, "systemctl"), '#!/bin/bash\necho "FALLE systemctl $*" >> "%s"\nexit 1\n' % liste)
os.chmod(os.path.join(fallen, "systemctl"), 0o755)


def service_lauf(aktion, **extra):
    if os.path.exists(liste):
        os.remove(liste)
    h = os.path.join(tmp, "service-heim")
    os.makedirs(h, exist_ok=True)
    env = {k: v for k, v in os.environ.items() if k != "ALPE_DESIGN_NO_SERVICE"}
    env.update(HOME=h, XDG_CONFIG_HOME=os.path.join(h, ".config"), ALPE_SYSTEMCTL=attrappe,
               PATH=fallen + ":" + os.environ.get("PATH", ""), XDG_RUNTIME_DIR=os.path.join(h, "run"), **extra)
    env.pop("DBUS_SESSION_BUS_ADDRESS", None)
    code = ("import importlib.util, sys\nspec = importlib.util.spec_from_file_location('design', %r)\n"
            "m = importlib.util.module_from_spec(spec)\nspec.loader.exec_module(m)\nprint(m.service(%r))\n" % (TOOL, aktion))
    out = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True)
    aufrufe = open(liste, encoding="utf-8").read().splitlines() if os.path.exists(liste) else []
    return out.stdout.strip(), aufrufe


ergebnis, aufrufe = service_lauf("stop", ATTRAPPE_AKTIV="0")
check(not [a for a in aufrufe if a.startswith("FALLE ")], "E4.12a: service() erreicht nie das echte systemctl\n%s" % aufrufe)
check(ergebnis == "True" and aufrufe == ["--user is-active --quiet alpe.service", "--user stop alpe.service"],
      "E4.12a: service('stop') hält ein laufendes alpe.service an (über ALPE_SYSTEMCTL)\n%s %s" % (ergebnis, aufrufe))
ergebnis, aufrufe = service_lauf("stop")
check(ergebnis == "False" and aufrufe == ["--user is-active --quiet alpe.service"],
      "E4.12a: service('stop') ohne laufende Shell: nur die Abfrage, kein stop\n%s %s" % (ergebnis, aufrufe))
ergebnis, aufrufe = service_lauf("start")
check(ergebnis == "True" and aufrufe == ["--user start alpe.service"], "E4.12a: service('start') startet alpe.service\n%s" % aufrufe)
ergebnis, aufrufe = service_lauf("stop", ATTRAPPE_AKTIV="0", ALPE_DESIGN_NO_SERVICE="1")
check(ergebnis == "False" and aufrufe == [], "E4.12a: mit ALPE_DESIGN_NO_SERVICE kein Aufruf von systemctl\n%s" % aufrufe)
quelle = open(TOOL, encoding="utf-8").read()
rumpf = quelle.split("def service(", 1)[1].split("\ndef ", 1)[0]
# alpe-namen-ausnahme: umzug-ende – Name der Unit von 1.0, der nicht mehr vorkommen darf
check("dms.service" not in rumpf and "alpe.service" in rumpf, "E4.12a: service() kennt nur alpe.service")
# alpe-namen-ausnahme: umzug-ende

# ---------------------------------------------------------------- E4.12b: Symbolthema und Export nur im Repository
def modul_lauf(code, h, **extra):
    env = {k: v for k, v in os.environ.items() if k not in ("ALPE_DESIGN_DIR", "DBUS_SESSION_BUS_ADDRESS")}
    env.update(HOME=h, XDG_CONFIG_HOME=os.path.join(h, ".config"), XDG_DATA_HOME=os.path.join(h, ".local", "share"),
               XDG_DATA_DIRS=os.path.join(h, "sys"), PATH=fallen + ":" + os.environ.get("PATH", ""), **extra)
    vorspann = ("import importlib.util, sys\nspec = importlib.util.spec_from_file_location('design', %r)\n"
                "m = importlib.util.module_from_spec(spec)\nspec.loader.exec_module(m)\n" % TOOL)
    return subprocess.run([sys.executable, "-c", vorspann + code], env=env, capture_output=True, text=True)


ih = home("symbole")
quelle_sym = os.path.join(ih, "design")
write(os.path.join(quelle_sym, "settings.json"), {"iconThemeDark": "kora", "iconTheme": "System Default"})
out = modul_lauf("print(m.missing_icon_themes(%r))" % quelle_sym, ih)
check(out.stdout.strip() == "['kora']", "E4.12b: kora fehlt – genannt\n%s %s" % (out.stdout, out.stderr[-300:]))
write(os.path.join(ih, "sys", "icons", "kora", "index.theme"), "[Icon Theme]\nName=kora\nInherits=breeze,hicolor\n")
out = modul_lauf("print(m.missing_icon_themes(%r))" % quelle_sym, ih)
check(out.stdout.strip() == "['breeze']", "E4.12b: kora da, aber breeze (Inherits) fehlt – breeze genannt, hicolor nie\n%s" % out.stdout)
write(os.path.join(ih, ".local", "share", "icons", "breeze", "index.theme"), "[Icon Theme]\nName=Breeze\n")
out = modul_lauf("print(m.missing_icon_themes(%r))" % quelle_sym, ih)
check(out.stdout.strip() == "[]", "E4.12b: kora und breeze da (auch unter XDG_DATA_HOME) – nichts genannt\n%s" % out.stdout)
os.remove(os.path.join(ih, ".local", "share", "icons", "breeze", "index.theme"))
out = modul_lauf("m.icon_theme_hints(%r)" % quelle_sym, ih)
check("Symbolthema «breeze» ist hier nicht installiert" in out.stdout and "breeze-icon-theme (Fedora)" in out.stdout,
      "E4.12b: Hinweis mit Paketname\n%s" % out.stdout)
check("icon_theme_hints(source)" in quelle.split("\ndef apply(", 1)[1].split("\ndef ", 1)[0],
      "E4.12b: apply gibt den Hinweis nach dem Einspielen")

# Export nur im Repository: Kopie von design.py in einem Baum ohne .git, ohne ALPE_DESIGN_DIR – Abbruch, nichts geschrieben
paket = os.path.join(tmp, "paket", "share", "alpe")
os.makedirs(os.path.join(paket, "tools"))
with open(TOOL, encoding="utf-8") as handle:
    write(os.path.join(paket, "tools", "design.py"), handle.read())
ph = home("paket-heim")
# Auflage zu E4.12b: mit Einstellungen im Temp-HOME, damit beide Läufe bis zum Schreiben kämen (vorher brachen beide
# an «Keine Einstellungen» ab, und der Test trennte nicht)
write(os.path.join(ph, ".config", "alpe", "settings.json"), {"cornerRadius": 9})
env = {k: v for k, v in os.environ.items() if k not in ("ALPE_DESIGN_DIR", "DBUS_SESSION_BUS_ADDRESS")}
env.update(HOME=ph, XDG_CONFIG_HOME=os.path.join(ph, ".config"), XDG_STATE_HOME=os.path.join(ph, ".local", "state"),
           XDG_DATA_HOME=os.path.join(ph, ".local", "share"), ALPE_SHELL_DIR=SHELL,
           ALPE_KWRITECONFIG=os.path.join(STUB, "kwriteconfig6"), ALPE_BUSCTL=os.path.join(STUB, "busctl"),
           ALPE_KWIN_VERSION="6.8.3", XDG_CURRENT_DESKTOP="KDE", ALPE_DESIGN_NO_SERVICE="1",
           PATH=fallen + ":" + os.environ.get("PATH", ""))
out = subprocess.run([sys.executable, os.path.join(paket, "tools", "design.py"), "export", "--bilder", "nein"],
                     env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL)
check(out.returncode == 1 and "nur im Repository" in out.stdout and not os.path.exists(os.path.join(paket, "design")),
      "E4.12b: export ausserhalb des Repositorys: Abbruch, rc 1, nichts geschrieben\n%s" % out.stdout)
os.makedirs(os.path.join(paket, ".git"))
out = subprocess.run([sys.executable, os.path.join(paket, "tools", "design.py"), "export", "--bilder", "nein"],
                     env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL)
check(out.returncode == 0 and "nur im Repository" not in out.stdout
      and os.path.isfile(os.path.join(paket, "design", "kde", "settings.json")),
      "E4.12b: export im Repository (mit .git) schreibt design/kde\n%s %s" % (out.stdout[-300:], out.stderr[-300:]))

# ---------------------------------------------------------------- E4.12d: apply nicht aus alpe.service heraus
# /proc/self/cgroup als eigene Datei über ALPE_PROC_CGROUP; systemctl nur als Attrappe (Liste), Falle vorne im PATH
cg = os.path.join(tmp, "cgroup")
dh = home("dienst-heim")
write(os.path.join(dh, ".config", "alpe", "settings.json"), {"cornerRadius": 18})
env_d = {k: v for k, v in os.environ.items() if k not in ("ALPE_DESIGN_NO_SERVICE", "DBUS_SESSION_BUS_ADDRESS")}
env_d.update(HOME=dh, XDG_CONFIG_HOME=os.path.join(dh, ".config"), XDG_STATE_HOME=os.path.join(dh, ".local", "state"),
             XDG_DATA_HOME=os.path.join(dh, ".local", "share"), XDG_DATA_DIRS=os.path.join(dh, "sys"),
             ALPE_SHELL_DIR=SHELL, ALPE_DESIGN_DIR=design, ALPE_KWRITECONFIG=os.path.join(STUB, "kwriteconfig6"),
             ALPE_BUSCTL=os.path.join(STUB, "busctl"), ALPE_KWIN_VERSION="6.8.3", XDG_CURRENT_DESKTOP="Hyprland",
             ALPE_SYSTEMCTL=attrappe, ALPE_PROC_CGROUP=cg, PATH=fallen + ":" + os.environ.get("PATH", ""),
             XDG_RUNTIME_DIR=os.path.join(dh, "run"))
vorher_d = open(os.path.join(dh, ".config", "alpe", "settings.json"), encoding="utf-8").read()
for zeile in ("0::/user.slice/user-1000.slice/user@1000.service/app.slice/alpe.service\n",
              "0::/user.slice/user-1000.slice/user@1000.service/app.slice/alpe.service/unter\n"):
    write(cg, zeile)
    if os.path.exists(liste):
        os.remove(liste)
    out = subprocess.run([sys.executable, TOOL, "apply", "--ja"], env=env_d, capture_output=True, text=True,
                         stdin=subprocess.DEVNULL)
    aufrufe = open(liste, encoding="utf-8").read().splitlines() if os.path.exists(liste) else []
    check(out.returncode == 1 and "läuft in alpe.service" in out.stdout and aufrufe == []
          and open(os.path.join(dh, ".config", "alpe", "settings.json"), encoding="utf-8").read() == vorher_d,
          "E4.12d: apply in alpe.service (%s): Abbruch mit Meldung, rc 1, kein systemctl, nichts geschrieben\n%s %s"
          % (zeile.strip().rsplit("/", 2)[-2:], out.stdout[-400:], aufrufe))
# Ausserhalb (eigener Scope mit ähnlichem Namen, die Unit von 1.0, cgroup v1, keine Datei): kein Abbruch. Über die
# Funktion selbst – ein ganzes apply ohne ALPE_DESIGN_NO_SERVICE stiesse unter KDE kuerzel.py an.
for zeilen, soll in (("0::/user.slice/user-1000.slice/user@1000.service/app.slice/app-kitty-alpe.service.scope\n", False),
                     # alpe-namen-ausnahme: umzug-ende – Unit von 1.0 in den Testdaten
                     ("0::/user.slice/user-1000.slice/user@1000.service/app.slice/dms.service\n", False),
                     # alpe-namen-ausnahme: umzug-ende
                     ("12:pids:/user.slice/user-1000.slice/user@1000.service/app.slice/alpe.service\n1:name=systemd:/\n", True),
                     (None, False)):
    if zeilen is None:
        os.remove(cg)
    else:
        write(cg, zeilen)
    out = modul_lauf("print(m.in_alpe_service())", dh, ALPE_PROC_CGROUP=cg)
    check(out.stdout.strip() == str(soll), "E4.12d: in_alpe_service() = %s für %r\n%s" % (soll, zeilen, out.stderr[-300:]))
# Mit ALPE_DESIGN_NO_SERVICE wird nichts angehalten – dann auch kein Abbruch
write(cg, "0::/user.slice/user-1000.slice/user@1000.service/app.slice/alpe.service\n")
out = subprocess.run([sys.executable, TOOL, "apply", "--ja"], env=dict(env_d, ALPE_DESIGN_NO_SERVICE="1"),
                     capture_output=True, text=True, stdin=subprocess.DEVNULL)
check("läuft in alpe.service" not in out.stdout, "E4.12d: mit ALPE_DESIGN_NO_SERVICE kein Abbruch\n%s" % out.stdout[-300:])
check("in_alpe_service()" in open(TOOL, encoding="utf-8").read().split("\ndef apply(", 1)[1].split("\n    choices", 1)[0],
      "E4.12d: apply prüft vor allem anderen")

# ---------------------------------------------------------------- B-11: Marke der Sicherung (Plan 0.8 Nr. 162 (1))
# Prüfung zu Teil 1 vom 14.12.2026, Frage 2 und Einwand 4: Jede neue Sicherung von «apply» liegt in einem exklusiv
# angelegten Ordner und trägt zuletzt herkunft.json mit der sha256 jeder Datei; «design.py herkunft» nennt «1.1» nur
# dafür, sonst «unklar». Robust für die Gegenprobe gegen den Stand vor B-11: fehlende Dateien und Ordner ergeben FEHLER.
import hashlib  # noqa: E402


def summe(p):
    with open(p, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def lies_json(p):
    try:
        with open(p, encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return None


def stand_von(ordner):
    """{rel: (sha256, Inode, Änderungszeit)} aller Dateien unter ORDNER."""
    aus = {}
    for wurzel, _o, namen in os.walk(ordner):
        for n in namen:
            p = os.path.join(wurzel, n)
            st = os.lstat(p)
            aus[os.path.relpath(p, ordner)] = (summe(p), st.st_ino, st.st_mtime_ns)
    return aus


# Nachbesserung zu 1.2a (Urteil T12a, Befund 3 (d)): die Läufe zu B-11 mit eigenem Fallenordner vorne im PATH (jeder
# Aufruf unter einem dieser Namen wird festgehalten und endet mit 97) und mit dem ausgelieferten Design, das programme/
# (kitty, fastfetch) mitbringt (Befund 1 und 2 zeigen sich nur damit)
DESIGN_REPO = os.path.join(os.path.dirname(HERE), "design")
fallen_b11 = os.path.join(tmp, "fallen-b11")
protokoll_b11 = os.path.join(tmp, "fallen-b11.txt")
for name in ("systemctl", "systemd-run", "kwriteconfig6", "kreadconfig6", "qdbus6", "busctl", "hyprctl", "loginctl"):
    write(os.path.join(fallen_b11, name), '#!/bin/bash\necho "FALLE %s $*" >> "%s"\nexit 97\n' % (name, protokoll_b11))
    os.chmod(os.path.join(fallen_b11, name), 0o755)


def run_b11(h, *args, **extra):
    env = dict(os.environ)
    env.update(HOME=h, XDG_CONFIG_HOME=os.path.join(h, ".config"), XDG_STATE_HOME=os.path.join(h, ".local", "state"),
               XDG_DATA_HOME=os.path.join(h, ".local", "share"), XDG_DATA_DIRS=os.path.join(h, "sys"), ALPE_SHELL_DIR=SHELL,
               ALPE_DESIGN_DIR=DESIGN_REPO, ALPE_KWRITECONFIG=os.path.join(STUB, "kwriteconfig6"),
               ALPE_BUSCTL=os.path.join(STUB, "busctl"), ALPE_KWIN_VERSION="6.8.3", XDG_CURRENT_DESKTOP="KDE",
               ALPE_DESIGN_NO_SERVICE="1", PATH=fallen_b11 + os.pathsep + os.environ.get("PATH", ""))
    env.update(extra)
    return subprocess.run([sys.executable, TOOL] + list(args), env=env, capture_output=True, text=True,
                          stdin=subprocess.DEVNULL)


def herkunft_zeilen(h):
    out = run_b11(h, "herkunft")
    zeilen = [z.split("\t") for z in out.stdout.splitlines() if z.strip()]
    return out, {os.path.basename(z[1]): z[0] for z in zeilen if len(z) == 3}, zeilen


def gruende(zeilen):
    return {os.path.basename(z[1]): z[2] for z in zeilen if len(z) == 3}


hb = home("b11-herkunft")
write(os.path.join(hb, ".config", "alpe", "settings.json"), {"fontFamily": "Vorher"})
write(os.path.join(hb, ".config", "alpe", "plugin_settings.json"), {"alpeSport": {"enabled": False}})
write(os.path.join(hb, ".local", "state", "alpe", "session.json"), {"wallpaperPath": ""})
write(os.path.join(hb, ".config", "kwinrc"), "[Plugins]\nvorher=true\n")
# Befund 1: bisherige Einstellungen von kitty und fastfetch – die Sicherung bekommt programme/ (Unterordner)
write(os.path.join(hb, ".config", "kitty", "kitty.conf"), "font_size 9\n")
write(os.path.join(hb, ".config", "fastfetch", "config.jsonc"), '{"logo": "vorher"}\n')
out = run_b11(hb, "apply", "--ja")
sb = os.path.join(hb, ".config", "alpe", "design-sicherung")
ordner_b = sorted(os.listdir(sb)) if os.path.isdir(sb) else []
marke = lies_json(os.path.join(sb, ordner_b[0], "herkunft.json")) if len(ordner_b) == 1 else None
dateien_b = sorted(stand_von(os.path.join(sb, ordner_b[0]))) if len(ordner_b) == 1 else []
check(out.returncode == 0 and len(ordner_b) == 1 and isinstance(marke, dict),
      "B-11: apply legt genau eine Sicherung mit der Marke herkunft.json an\n%s %s" % (ordner_b, out.stdout[-300:]))
marke = marke if isinstance(marke, dict) else {}
check(marke.get("programm") == "alpe design apply" and marke.get("einstellungen_aus") == "alpe"
      and marke.get("dateien") == {rel: summe(os.path.join(sb, ordner_b[0], rel)) for rel in dateien_b if rel != "herkunft.json"}
      and {"settings.json", "plugin_settings.json", "session.json", "kwinrc", "programme/kitty/kitty.conf",
           "programme/fastfetch/config.jsonc"} <= set(marke.get("dateien", {})),
      "B-11: die Marke nennt jede gesicherte Datei mit ihrer sha256 (ohne sich selbst), auch unter programme/\n%s" % marke)
check(marke.get("quellen", {}).get("settings.json") == "~/.config/alpe/settings.json"
      and marke.get("quellen", {}).get("session.json") == "~/.local/state/alpe/session.json",
      "B-11: die Marke nennt die Herkunft der Einstellungen (~/.config/alpe, ~/.local/state/alpe)\n%s" % marke.get("quellen"))
out_h, arten, zeilen_h = herkunft_zeilen(hb)
check(out_h.returncode == 0 and len(ordner_b) == 1 and arten == {ordner_b[0]: "1.1"},
      "B-11: «design.py herkunft» nennt die Sicherung mit Marke «1.1», auch mit programme/ (Befund 1 zu 1.2a)\n%s %s"
      % (zeilen_h, out_h.stderr[-300:]))

# Unklar: ohne Marke (wie 1.0), Datei geändert, zusätzliche Datei, Marke kaputt, Marke eines anderen Programms
gut = marke.get("dateien", {}).get("settings.json", "")
faelle_h = {
    "20200101-000000": ({"settings.json": '{"dms": 1}\n'}, None),
    "20200101-000001": ({"settings.json": '{"a": 1}\n'}, {"programm": "alpe design apply", "einstellungen_aus": "alpe",
                                                          "dateien": {"settings.json": "0" * 64}}),
    "20200101-000002": ({"settings.json": '{"a": 1}\n', "fremd.txt": "x\n"},
                        {"programm": "alpe design apply", "einstellungen_aus": "alpe",
                         "dateien": {"settings.json": hashlib.sha256(b'{"a": 1}\n').hexdigest()}}),
    "20200101-000003": ({"settings.json": '{"a": 1}\n'}, "{kaputt"),
    "20200101-000004": ({"settings.json": '{"a": 1}\n'}, {"programm": "anderes", "einstellungen_aus": "alpe",
                                                          "dateien": {"settings.json": hashlib.sha256(b'{"a": 1}\n').hexdigest()}}),
}
for name, (inhalt, m) in faelle_h.items():
    for rel, text in inhalt.items():
        write(os.path.join(sb, name, rel), text)
    if m is not None:
        write(os.path.join(sb, name, "herkunft.json"), m)
vorher_h = {n: stand_von(os.path.join(sb, n)) for n in os.listdir(sb)}
out_h, arten, zeilen_h = herkunft_zeilen(hb)
check(out_h.returncode == 0 and all(arten.get(n) == "unklar" for n in faelle_h) and len(ordner_b) == 1
      and arten.get(ordner_b[0]) == "1.1" and [os.path.basename(z[1]) for z in zeilen_h if len(z) == 3] == sorted(arten),
      "B-11: ohne Marke, mit geänderter oder zusätzlicher Datei, kaputter oder fremder Marke «unklar»; älteste zuerst\n%s"
      % zeilen_h)
check({n: stand_von(os.path.join(sb, n)) for n in os.listdir(sb)} == vorher_h,
      "B-11: «design.py herkunft» liest nur – alle Sicherungen gleich nach sha256, Inode und Zeit")
# Befund 3 (c): ein weiteres apply lässt alle bestehenden Sicherungen gleich und legt eine neue mit Marke an
out = run_b11(hb, "apply", "--ja")
nachher_h = {n: stand_von(os.path.join(sb, n)) for n in vorher_h}
_o, arten2, zeilen2 = herkunft_zeilen(hb)
neu_h = sorted(set(arten2) - set(vorher_h))
check(out.returncode == 0 and nachher_h == vorher_h and len(neu_h) == 1 and arten2.get(neu_h[0]) == "1.1",
      "B-11: ein weiteres apply – alle bisherigen Sicherungen gleich nach sha256, Inode und Zeit, eine neue mit Marke\n%s"
      % zeilen2)
check(not os.path.exists(protokoll_b11),
      "B-11: kein Lauf erreicht ein Programm aus dem Fallenordner\n%s"
      % (open(protokoll_b11, encoding="utf-8").read() if os.path.exists(protokoll_b11) else ""))

# Zwei Sicherungen in derselben Sekunde: zwei Ordner, die erste unverändert (vorher dieselbe Sicherung überschrieben)
hs = home("b11-sekunde")
out = modul_lauf("import datetime as d, os\n"
                 "class F(d.datetime):\n    @classmethod\n    def now(cls, tz=None):\n        return cls(2026, 12, 12, 1, 2, 3)\n"
                 "m.datetime = type('N', (), {'datetime': F})\n"
                 "a = m.backup_folder(); b = m.backup_folder()\n"
                 "print(os.path.basename(a)); print(os.path.basename(b)); print(os.path.isdir(a), os.path.isdir(b))", hs)
check(out.stdout.split() == ["20261212-010203", "20261212-010203-2", "True", "True"],
      "B-11: zwei Sicherungsordner in derselben Sekunde – exklusiv angelegt, der zweite mit «-2»\n%s %s"
      % (out.stdout, out.stderr[-300:]))

# Abbruch an jeder Stelle (Punkt 2.2; Nachbesserung zu 1.2a, Befund 3 (b) und 4): nach dem Anlegen des Ordners, nach
# der Sicherung, nach den Programmen, vor dem Umbenennen der Marke. Die angebrochene Sicherung bleibt unverändert und
# «unklar» (leer oder mit der Temp-Datei der Marke: Grund «angebrochen»), der nächste Lauf legt eine neue mit Marke an.
for stelle, angebrochen in (("ordner", True), ("gesichert", False), ("programme", False), ("herkunft", True)):
    ha = home("b11-abbruch-" + stelle)
    write(os.path.join(ha, ".config", "alpe", "settings.json"), {"fontFamily": "Vorher"})
    write(os.path.join(ha, ".config", "kitty", "kitty.conf"), "font_size 9\n")
    out = run_b11(ha, "apply", "--ja", ALPE_DESIGN_ABBRUCH=stelle)
    sa = os.path.join(ha, ".config", "alpe", "design-sicherung")
    erste = sorted(os.listdir(sa)) if os.path.isdir(sa) else []
    reste = sorted(os.listdir(os.path.join(sa, erste[0]))) if len(erste) == 1 else []
    check(out.returncode == 9 and len(erste) == 1 and "herkunft.json" not in reste
          and (stelle != "herkunft" or any(n.startswith(".herkunft.") for n in reste))
          and (stelle != "ordner" or reste == []),
          "B-11: Abbruch «%s» – Rückgabewert 9, eine Sicherung ohne Marke\n%s %s" % (stelle, out.returncode, reste))
    stand_erste = stand_von(os.path.join(sa, erste[0])) if len(erste) == 1 else None
    out2 = run_b11(ha, "apply", "--ja")
    _o, arten_a, zeilen_a = herkunft_zeilen(ha)
    grund_a = gruende(zeilen_a).get(erste[0], "") if len(erste) == 1 else ""
    check(out2.returncode == 0 and len(erste) == 1 and arten_a.get(erste[0]) == "unklar"
          and sorted(arten_a.values()) == ["1.1", "unklar"] and stand_von(os.path.join(sa, erste[0])) == stand_erste
          and ("angebrochen" in grund_a) == angebrochen,
          "B-11: nach dem Abbruch «%s» – die angebrochene Sicherung bleibt unverändert und «unklar»%s, der nächste Lauf "
          "legt eine neue mit Marke an\n%s" % (stelle, " (Grund «angebrochen»)" if angebrochen else "", zeilen_a))
# Nichts zu sichern, aber das Design bringt programme/ mit (Befund 2): kein (leerer) Sicherungsordner und keine Meldung
# «Bisherige Dateien gesichert»
hl = home("b11-leer")
out = run_b11(hl, "apply", "--ja")
check(out.returncode == 0 and not os.path.exists(os.path.join(hl, ".config", "alpe", "design-sicherung"))
      and "Bisherige Dateien gesichert" not in out.stdout and "kitty: Einstellungen eingespielt" in out.stdout,
      "B-11: ohne bisherige Dateien kein Sicherungsordner (auch kein leerer) und keine Meldung über eine Sicherung, auch "
      "wenn das Design programme/ mitbringt\n%s" % out.stdout[-400:])
check(not os.path.exists(protokoll_b11), "B-11: auch die Abbruchläufe erreichen kein Programm aus dem Fallenordner")

print("\nalle Prüfungen bestanden" if failures == 0 else f"\n{failures} FEHLER")
sys.exit(1 if failures else 0)
