#!/usr/bin/env python3
"""Prüft scripts/alpe-kwin.py mit Attrappen für kwriteconfig6 und busctl.

    python3 tests/test_kwin.py          nimmt shell/ im Repository (oder ALPE_SHELL_DIR)
"""
import json
import os
import subprocess
import sys
import tempfile
import textwrap

# Nachtlauf vom 09.12.2026, Teil 2: alle Temp-Ordner dieses Tests liegen unter einem eigenen Ordner, der am Ende weggeht
# (vorher blieben sie je Lauf unter TMPDIR liegen; tests/test_temp_ordner.py prüft das)
import atexit  # noqa: E402
import shutil  # noqa: E402
tempfile.tempdir = tempfile.mkdtemp(prefix="alpe-test-kwin-")
atexit.register(shutil.rmtree, tempfile.tempdir, True)

SHELL = os.environ.get("ALPE_SHELL_DIR") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "shell")
SCRIPT = os.path.join(SHELL, "scripts", "alpe-kwin.py")
failures = 0


def check(cond, msg):
    global failures
    print(("ok    " if cond else "FEHLER ") + msg)
    if not cond:
        failures += 1


tmp = tempfile.mkdtemp()
cfg = os.path.join(tmp, "config")
os.makedirs(cfg)
log = os.path.join(tmp, "calls.log")

# kwriteconfig6-Attrappe: schreibt einfache KConfig-Dateien (Gruppen, Escapes \n) wie KDE.
kw = os.path.join(tmp, "kwriteconfig6")
with open(kw, "w") as f:
    f.write(textwrap.dedent(f'''\
        #!/usr/bin/env python3
        import sys, os
        a = sys.argv[1:]
        open({log!r}, "a").write("kwrite " + repr(a) + "\\n")
        file = groups = key = None; groups = []; value = None; delete = False
        i = 0
        while i < len(a):
            if a[i] == "--file": file = a[i+1]; i += 2
            elif a[i] == "--group": groups.append(a[i+1]); i += 2
            elif a[i] == "--key": key = a[i+1]; i += 2
            elif a[i] == "--delete": delete = True; i += 1
            elif a[i] == "--notify": i += 1
            else: value = a[i]; i += 1
        path = os.path.join({cfg!r}, file)
        head = "".join("[" + g + "]" for g in groups)
        lines = open(path).read().splitlines() if os.path.exists(path) else []
        out, cur, done = [], None, False
        def esc(v): return v.replace("\\\\", "\\\\\\\\").replace("\\n", "\\\\n")
        for ln in lines:
            if ln.startswith("["):
                if cur == head and not done and not delete:
                    out.append(key + "=" + esc(value)); done = True
                cur = ln.strip()
                out.append(ln); continue
            if cur == head and ln.split("=", 1)[0] == key:
                if not delete:
                    out.append(key + "=" + esc(value))
                done = True; continue
            out.append(ln)
        if not done and not delete:
            if cur != head:
                if head not in [l.strip() for l in out]:
                    out += ["", head]
                    out.append(key + "=" + esc(value))
                else:
                    idx = [l.strip() for l in out].index(head)
                    out.insert(idx + 1, key + "=" + esc(value))
            else:
                out.append(key + "=" + esc(value))
        open(path, "w").write("\\n".join(out) + "\\n")
        '''))
os.chmod(kw, 0o755)

# busctl-Attrappe: kglobalaccel mit zwei Komponenten, KWin-Effekte.
# alpe-namen-ausnahme: umzug-ende – Testdaten: Kürzel-Komponente und Unit der Einrichtung von 1.0 (bis Z. «chmod sc_», E4.18)
bc = os.path.join(tmp, "busctl")
with open(bc, "w") as f:
    f.write(textwrap.dedent(f'''\
        #!/usr/bin/env python3
        import sys, json
        a = sys.argv[1:]
        open({log!r}, "a").write("busctl " + repr(a) + "\\n")
        j = "--json=short" in a
        m = a[a.index("call") + 4] if "call" in a else ""
        if m == "allMainComponents":
            print(json.dumps({{"type": "aas", "data": [[["kwin", "KWin", "", ""], ["org.kde.konsole.desktop", "Konsole", "", ""], ["net.local.terminal.desktop", "Terminal", "", ""], ["dms", "Alpe", "", ""], ["kwin", "KWin", "", ""]]]}}))
        elif m == "getComponent":
            print(json.dumps({{"type": "o", "data": ["/component/" + a[-1]]}}))
        elif m == "allShortcutInfos":
            comp = a[a.index("call") + 2].split("/")[-1]
            rows = {{
                "kwin": [["Window Close", "Fenster schliessen", "kwin", "KWin", "default", "", [134217812 | 0], [134217812]],
                         ["Overview", "Übersicht", "kwin", "KWin", "default", "", [], [268435543]]],
                "dms": [["dms-launcher", "Alpe: Starter", "dms", "Alpe", "default", "", [[[268435488, 0, 0, 0]]], []]],
                "org.kde.konsole.desktop": [["NewWindow", "Neues Fenster", "org.kde.konsole.desktop", "Konsole", "default", "", [], []],
                                            ["_launch", "Konsole", "org.kde.konsole.desktop", "Konsole", "default", "", [201326676], [201326676]]],
                "net.local.terminal.desktop": [["_launch", "Starten", "net.local.terminal.desktop", "net.local.terminal", "default", "", [268435460], []]],
            }}[comp]
            print(json.dumps({{"type": "a(ssssssaiai)", "data": [rows]}}))
        elif m == "queryWindowInfo":
            print(json.dumps({{"type": "a{{sv}}", "data": [{{"resourceClass": {{"type": "s", "data": "org.gnome.Nautilus"}}, "caption": {{"type": "s", "data": "Downloads"}}, "x": {{"type": "d", "data": 1.0}}}}]}}))
        elif m == "isEffectLoaded":
            print(json.dumps({{"type": "b", "data": [a[-1] == "better_blur_dx"]}}))
        '''))
os.chmod(bc, 0o755)

with open(os.path.join(cfg, "kwinrulesrc"), "w") as f:
    f.write(textwrap.dedent('''\
        [$Version]
        update_info=kwinrules.upd:replace-placement-string-to-enum

        [3f1c]
        Description=Keine Titelleiste
        noborder=true
        noborderrule=2
        types=1
        wmclassmatch=0

        [7aa0]
        Description=kitty Lage
        position=812,240
        positionrule=4
        wmclass=kitty
        wmclassmatch=1

        [General]
        count=2
        rules=3f1c,7aa0
        '''))
with open(os.path.join(cfg, "kwinrc"), "w") as f:
    f.write(textwrap.dedent('''\
        [Effect-better-blur-dx]
        BlurStrength=12
        WindowClasses=app.zen_browser.zen\\norg.gnome.Nautilus

        [Plugins]
        better_blur_dxEnabled=true
        blurEnabled=false

        [Round-Corners]
        Size=14

        [Windows]
        Placement=Smart
        '''))

# systemctl-Attrappe
sc_ = os.path.join(tmp, "systemctl")
with open(sc_, "w") as f:
    f.write(textwrap.dedent(f'''\
        #!/usr/bin/env python3
        import sys
        a = sys.argv[1:]
        open({log!r}, "a").write("systemctl " + repr(a) + "\\n")
        if "list-units" in a:
            print("dms.service loaded active running Alpe"); print("pipewire.service loaded active running PipeWire")
        elif "list-unit-files" in a:
            print("dms.service enabled enabled"); print("alpe-sync.service disabled enabled"); print("foo@.service static -")
        elif "show" in a:
            for n in a[a.index("show") + 3:]:
                own = n in ("alpe-sync.service",)
                print(f"Id={{n}}\\nDescription=D {{n}}\\nActiveState={{'active' if n != 'alpe-sync.service' else 'inactive'}}\\nSubState=running\\nUnitFileState=enabled\\nFragmentPath={{'/home/x/.config/systemd/user/' + n if own else '/usr/lib/systemd/user/' + n}}\\nDropInPaths={{'/home/x/.config/systemd/user/dms.service.d/kwin.conf' if n == 'dms.service' else ''}}\\nActiveEnterTimestamp=Tue\\nMainPID=1\\n")
        '''))
os.chmod(sc_, 0o755)
# alpe-namen-ausnahme: umzug-ende

data_home = os.path.join(tmp, "data")
data_sys = os.path.join(tmp, "sys")
for d in (os.path.join(data_home, "applications"), os.path.join(data_sys, "applications", "kde")):
    os.makedirs(d)
def desktop(path, body):
    with open(path, "w") as f:
        f.write("[Desktop Entry]\n" + body + "\n[Desktop Action x]\nName=Falsch\n")
desktop(os.path.join(data_sys, "applications", "kitty.desktop"), "Type=Application\nName=kitty\nName[de]=Kitty-Terminal\nExec=kitty")
desktop(os.path.join(data_sys, "applications", "hidden.desktop"), "Type=Application\nName=Versteckt\nExec=x\nNoDisplay=true")
desktop(os.path.join(data_sys, "applications", "kde", "dolphin.desktop"), "Type=Application\nName=Dolphin\nExec=dolphin")
desktop(os.path.join(data_sys, "applications", "zed.desktop"), "Type=Application\nName=Zed (System)\nExec=zed")
desktop(os.path.join(data_home, "applications", "zed.desktop"), "Type=Application\nName=Zed\nExec=zed --eigen")
desktop(os.path.join(data_home, "applications", "net.local.terminal.desktop"), "Type=Application\nName=Terminal\nExec=kitty --single-instance\nNoDisplay=true")
env = dict(os.environ, XDG_CONFIG_HOME=cfg, ALPE_KWRITECONFIG=kw, ALPE_BUSCTL=bc, ALPE_SYSTEMCTL=sc_, HOME="/home/x", ALPE_KWIN_VERSION="6.7.5",
           XDG_DATA_HOME=data_home, XDG_DATA_DIRS=data_sys, LANG="de_CH.UTF-8", LC_MESSAGES="")


def run(*args):
    out = subprocess.run([sys.executable, "-I", SCRIPT] + list(args), env=env, capture_output=True, text=True)
    if out.returncode != 0:
        print(out.stderr)
    return json.loads(out.stdout or "{}")


s = run("state")
check([r["id"] for r in s["rules"]] == ["3f1c", "7aa0"], "Regeln in der Reihenfolge von [General] rules, [$Version] übersprungen")
check(s["rules"][1]["wmclass"] == "kitty" and s["rules"][1]["positionrule"] == "4", "Felder der kitty-Regel gelesen")
check(s["blurClasses"] == ["app.zen_browser.zen", "org.gnome.Nautilus"], "Better-Blur-Liste: zeilenweise, \\n entschlüsselt")
check(s["corners"]["Size"] == "14" and s["placement"] == "Smart" and s["animation"] == "1", "Ecken, Platzierung, Animation (Vorgabe 1)")
check(s["effects"]["blur"]["enabled"] is True and s["effects"]["blur"]["loaded"] is True and s["effects"]["corners"]["loaded"] is False, "Effekte: aktiviert/geladen")

r = run("rule-set", json.dumps({"id": "", "values": {"Description": "Zed", "wmclass": "dev.zed.Zed", "wmclassmatch": 1, "opacityactive": 86, "opacityactiverule": 2}, "blur": True}))
s = run("state")
new = [x for x in s["rules"] if x["id"] == r["id"]]
check(len(s["rules"]) == 3 and new and new[0]["opacityactive"] == "86", "neue Regel angehängt, Deckkraft 86")
check("dev.zed.Zed" in s["blurClasses"] and len(s["blurClasses"]) == 3, "Weichzeichnen: Klasse in Better-Blur-Liste")
rc = open(os.path.join(cfg, "kwinrulesrc")).read()
check("count=3" in rc and ("rules=3f1c,7aa0," + r["id"]) in rc, "[General] count und rules nachgeführt")

run("rule-set", json.dumps({"id": r["id"], "values": {"wmclass": "dev.zed.Zed2"}, "blur": True}))
s = run("state")
check("dev.zed.Zed2" in s["blurClasses"] and "dev.zed.Zed" not in s["blurClasses"], "Klasse umbenannt: Liste folgt")
run("rule-set", json.dumps({"id": r["id"], "values": {}, "blur": False}))
check("dev.zed.Zed2" not in run("state")["blurClasses"], "Weichzeichnen aus: Klasse entfernt, andere bleiben")

t = run("rule-set", json.dumps({"id": "", "values": {"Description": "kitty (fish)", "wmclass": "kitty", "wmclassmatch": 1, "title": "fish ~", "titlematch": 1}}))
tr = [x for x in run("state")["rules"] if x["id"] == t["id"]][0]
check(tr.get("title") == "fish ~" and tr.get("titlematch") == "1" and "title" not in tr["other"], "Fenster anklicken: Titel als Kriterium gespeichert und gelesen")
run("rule-set", json.dumps({"id": t["id"], "values": {"title": None, "titlematch": None}}))
tr = [x for x in run("state")["rules"] if x["id"] == t["id"]][0]
check("title" not in tr and "titlematch" not in tr, "Titel egal: Schlüssel gelöscht")
run("rule-delete", t["id"])

run("rule-delete", "7aa0")
s = run("state")
check([x["id"] for x in s["rules"]] == ["3f1c", r["id"]], "Regel gelöscht, Reihenfolge der übrigen bleibt")
check("kitty" not in open(os.path.join(cfg, "kwinrulesrc")).read().split("[General]")[0].split("[" + r["id"] + "]")[0].split("[3f1c]")[1], "Schlüssel der gelöschten Regel entfernt")

run("apply", json.dumps([["kwinrc", "Round-Corners", "Size", 18], ["kdeglobals", "KDE", "AnimationDurationFactor", 0.5], ["/etc/passwd", "x", "y", "z"]]))
s = run("state")
check(s["corners"]["Size"] == "18" and s["animation"] == "0.5", "apply schreibt kwinrc und kdeglobals")
calls = open(log).read()
check("passwd" not in calls, "apply schreibt nur in kwinrc, kdeglobals, kwinrulesrc")
check("reconfigureEffect" in calls and "'reconfigure'" in calls, "danach KWin und Effekte neu eingelesen")

sc = run("shortcuts")
# alpe-namen-ausnahme: umzug-ende – Kürzel-Komponente von 1.0 in den Testdaten
names = [c["component"] for c in sc["components"]]
check(sc["available"] and names == ["kwin", "dms", "net.local.terminal.desktop", "org.kde.konsole.desktop"], "Kürzel: ohne Doppel; KWin, Alpe, eigene Befehle, Programme: " + str(names))
check(sc["components"][0]["actions"][0]["name"] == "Fenster schliessen" and sc["components"][0]["actions"][1]["defaults"] == [268435543], "Aktionen sortiert, Vorgaben dabei")
by = {c["component"]: c for c in sc["components"]}
check(by["dms"]["actions"][0]["keys"] == [268435488], "Tasten als (ai)-Struktur werden zur Zahl")
# alpe-namen-ausnahme: umzug-ende
check(by["org.kde.konsole.desktop"].get("launch") and not by["org.kde.konsole.desktop"].get("custom") and by["org.kde.konsole.desktop"]["actions"][0]["action"] == "_launch", "Programm erkannt, «Starten» zuerst")
t = by["net.local.terminal.desktop"]
check(t.get("custom") and t["name"] == "Terminal" and t["command"] == "kitty --single-instance", "eigener Befehl mit Name und Befehl aus der Desktop-Datei")

ap = run("apps")["apps"]
check([a["id"] for a in ap] == ["kde-dolphin.desktop", "kitty.desktop", "zed.desktop"], "Programme: Unterordner mit «-», ohne versteckte und eigene Befehle: " + str([a["id"] for a in ap]))
check([a["name"] for a in ap] == ["Dolphin", "Kitty-Terminal", "Zed"], "Name in der Landessprache, eigene Datei vor der des Systems: " + str([a["name"] for a in ap]))

open(log, "w").close()
nw = run("shortcut-new", json.dumps({"kind": "command", "name": "Notizen öffnen", "command": "kitty -e nvim ~/notizen.md\nrm -rf ~", "keys": [268435534]}))
path = os.path.join(data_home, "applications", "net.local.notizen-oeffnen.desktop")
check(nw["ok"] and nw["component"] == "net.local.notizen-oeffnen.desktop" and os.path.exists(path), "neuer Befehl: Desktop-Datei net.local.<name>.desktop angelegt")
body = open(path).read()
check("Exec=kitty -e nvim ~/notizen.md rm -rf ~\n" in body and "X-KDE-GlobalAccel-CommandShortcut=true" in body and body.count("\n") == 7, "Befehl einzeilig (kein Zeilenumbruch schmuggelt Schlüssel ein)")
call = open(log).read()
check("'doRegister', 'as', '4', 'net.local.notizen-oeffnen.desktop', '_launch'" in call, "bei kglobalaccel angemeldet (doRegister)")
check("'setForeignShortcutKeys', 'asa(ai)', '4', 'net.local.notizen-oeffnen.desktop', '_launch', 'Notizen öffnen', 'Notizen öffnen', '1', '4', '268435534'" in call, "Taste für «_launch» gesetzt")
nw2 = run("shortcut-new", json.dumps({"kind": "command", "name": "Notizen öffnen", "command": "x", "keys": [1]}))
check(nw2["component"] == "net.local.notizen-oeffnen-2.desktop", "gleicher Name: eigene Datei mit Nummer")
open(log, "w").close()
na = run("shortcut-new", json.dumps({"kind": "app", "id": "kitty.desktop", "name": "Kitty-Terminal", "keys": [268435460]}))
check(na["ok"] and "'setForeignShortcutKeys', 'asa(ai)', '4', 'kitty.desktop', '_launch'" in open(log).read(), "Programm: Komponente ist die Desktop-Datei")
bad = run("shortcut-new", json.dumps({"kind": "app", "id": "../../etc/passwd", "keys": [1]}))
check(not bad["ok"], "Programm ohne gültige Desktop-ID abgewiesen")
open(log, "w").close()
rm = run("shortcut-remove", json.dumps({"component": "net.local.notizen-oeffnen.desktop", "action": "_launch"}))
call = open(log).read()
check(rm["removed"] and not os.path.exists(path) and "'unregister', 'ss', 'net.local.notizen-oeffnen.desktop', '_launch'" in call, "eigenen Befehl entfernen: Taste leer, abgemeldet, Datei weg")
rm2 = run("shortcut-remove", json.dumps({"component": "zed.desktop", "action": "_launch"}))
check(not rm2["removed"] and os.path.exists(os.path.join(data_home, "applications", "zed.desktop")), "Programm entfernen lässt seine Desktop-Datei stehen")

open(log, "w").close()
run("shortcut-set", json.dumps({"component": "kwin", "action": "Overview", "componentName": "KWin", "actionName": "Übersicht", "keys": [268435543, 0]}))
call = open(log).read()
check("'setForeignShortcutKeys', 'asa(ai)', '4', 'kwin', 'Overview', 'KWin', 'Übersicht', '1', '4', '268435543', '0', '0', '0'" in call, "Kürzel setzen: as + a(ai), Nullen weggelassen")
open(log, "w").close()
run("shortcut-set", json.dumps({"component": "kwin", "action": "Overview", "keys": []}))
check("'Overview', 'kwin', 'Overview', '0'" in open(log).read(), "Kürzel entfernen: leere Liste")

z = run("rule-set", json.dumps({"id": "", "values": {"Description": "x", "wmclass": "zz.App", "wmclassmatch": 1}, "blur": True}))["id"]
run("rule-set", json.dumps({"id": z, "values": {"wmclass": None, "wmclassmatch": 0}, "blur": False}))
s = run("state")
check("zz.App" not in s["blurClasses"] and not [x for x in s["rules"] if x["id"] == z][0].get("wmclass"), "auf «Alle Programme» umgestellt: Klasse gelöscht, aus der Blur-Liste")
run("effect", "kwin4_effect_shapecorners", "on")
s = run("state")
check(s["effects"]["corners"]["enabled"] is True, "Effekt eingeschaltet (Plugins …Enabled=true)")

pk = run("pick")
check(pk == {"resourceClass": "org.gnome.Nautilus", "caption": "Downloads"}, "Fenster anklicken: Klasse und Titel aus queryWindowInfo " + str(pk))
sv = run("services")
# alpe-namen-ausnahme: umzug-ende – Unit von 1.0 in den Testdaten
ids = [x["Id"] for x in sv["services"]]
check(ids == ["alpe-sync.service", "dms.service", "pipewire.service"], "Dienste: aus Units und Unit-Dateien, ohne Vorlagen: " + str(ids))
own = {x["Id"]: x["own"] for x in sv["services"]}
check(own["alpe-sync.service"] and not own["dms.service"], "eigene Dienste erkannt (~/.config/systemd/user)")
check([x for x in sv["services"] if x["Id"] == "dms.service"][0]["dropins"] == ["/home/x/.config/systemd/user/dms.service.d/kwin.conf"], "Drop-ins gelesen")
# alpe-namen-ausnahme: umzug-ende
open(log, "w").close()
run("service", "enable", "alpe-sync.service")
check("'enable', '--now', 'alpe-sync.service'" in open(log).read(), "Autostart an: enable --now")
bad = subprocess.run([sys.executable, "-I", SCRIPT, "service", "start", "x; rm -rf ~"], env=env, capture_output=True, text=True)
check(bad.returncode != 0, "ungültiger Unit-Name abgewiesen")

# ---- kuerzel-uebernehmen (Plan 7.2 Schritt 6 d, Stück F1.6b): gemerkte Tasten des Umzugs auf die alpe-*-Aktionen
# alpe-namen-ausnahme: umzug-ende – Testdaten: Kennungen von 1.0 im Protokoll des Umzugs (bis zum Ende dieses Abschnitts)
cfg2 = os.path.join(tmp, "config2")
umzug = os.path.join(cfg2, "alpe", "umzug-1.1")
zustand = os.path.join(tmp, "kglobalaccel.json")
bc2 = os.path.join(tmp, "busctl2")
with open(bc2, "w") as f:
    f.write(textwrap.dedent(f'''\
        #!/usr/bin/env python3
        import sys, json
        a = sys.argv[1:]
        open({log!r}, "a").write("busctl " + repr(a) + "\\n")
        z = json.load(open({zustand!r}))
        i = a.index("call")
        m = a[i + 4]
        def sichern():
            json.dump(z, open({zustand!r}, "w"))
        # wie kglobalaccel: Signaturen nach org.kde.KGlobalAccel.xml; eine andere Signatur scheitert (UnknownMethod)
        if m == "allShortcutInfos" and a[i + 2] == "/component/kwin":
            rows = [[n, "Name " + n, "kwin", "KWin", "default", "", [], []] for n in z["aktionen"]]
            print(json.dumps({{"type": "a(ssssssaiai)", "data": [rows]}}))
        elif m == "globalShortcutsByKey":
            if z.get("bykey_stumm") or a[i + 5] != "(ai)(i)" or a[i + 6:] != ["4", a[i + 7], "0", "0", "0", "0"]:
                sys.exit(1)
            rows = [[h[1], h[1], h[0], h[0], "default", "", [], []] for h in z["halter"].get(a[i + 7], [])]
            print(json.dumps({{"type": "a(ssssssaiai)", "data": [rows]}}))
        elif m == "unregister":
            if a[i + 7] in z.get("unregister_scheitert", []):
                sys.exit(1)
            z["aktionen"] = [n for n in z["aktionen"] if n != a[i + 7]]
            z["halter"] = {{k: [h for h in v if h != [a[i + 6], a[i + 7]]] for k, v in z["halter"].items()}}
            sichern()
        elif m == "setForeignShortcutKeys":
            if a[i + 8] in z.get("setzen_scheitert", []):
                sys.exit(1)
            ziel = [a[i + 7], a[i + 8]]
            codes = [a[i + 12 + 5 * n + 1] for n in range(int(a[i + 11]))]
            z["halter"] = {{k: [h for h in v if h != ziel] for k, v in z["halter"].items()}}
            for c in codes:
                z["halter"].setdefault(c, []).append(ziel)
            sichern()
        '''))
os.chmod(bc2, 0o755)
cg_alpe = os.path.join(tmp, "cgroup-alpe")
cg_fremd = os.path.join(tmp, "cgroup-fremd")
with open(cg_alpe, "w") as f:
    f.write("0::/user.slice/user-1000.slice/user@1000.service/app.slice/alpe.service\n")
with open(cg_fremd, "w") as f:
    f.write("0::/user.slice/user-1000.slice/user@1000.service/app.slice/alpe-ladepruefung-1.scope\n")
ZIELE = ["alpe-launcher", "alpe-clipboard", "alpe-processlist", "alpe-settings", "alpe-notifications",
         "alpe-control-center", "alpe-dash", "alpe-powermenu", "alpe-notepad"]
META, SHIFT = 0x10000000, 0x02000000


def protokoll_neu(status="fertig", tasten=None):
    os.makedirs(umzug, exist_ok=True)
    tasten = tasten or {
        "dms-dash": ["Meta+D", "Meta+Shift+D"], "dms-settings": ["Meta+,"], "dms-notepad": ["Meta+\\"],
        "dms-launcher": ["Meta+Space"], "dms-powermenu": ["Meta+X"], "dms-clipboard": ["Hyper+Q"]}
    p = {"version": 1, "schritte": {"kuerzel": {"status": status, "plan": {"system": "kde", "tasten": {
        k: {"tasten": v, "vorgabe": [], "name": "Alpe: " + k, "ziel": "alpe-" + k[4:]} for k, v in tasten.items()}}},
        "dienste": {"status": "fertig"}}}
    with open(os.path.join(umzug, "protokoll.json"), "w") as f:
        json.dump(p, f, indent=2)
    os.chmod(os.path.join(umzug, "protokoll.json"), 0o600)
    if not os.path.exists(os.path.join(umzug, "sperre")):
        open(os.path.join(umzug, "sperre"), "w").close()


def kglobalaccel(aktionen=None, halter=None, stumm=False, **weiter):
    with open(zustand, "w") as f:
        json.dump(dict({"aktionen": aktionen if aktionen is not None else ZIELE + ["dms-dash", "Foo"],
                        "halter": halter if halter is not None else {
                            str(META | ord("X")): [["kwin", "Foo"]], str(META | ord("D")): [["kwin", "dms-dash"]],
                            str(META | 0x20): [["kwin", "alpe-launcher"]]}, "bykey_stumm": stumm}, **weiter), f)


def halter_jetzt():
    return json.load(open(zustand))["halter"]


# L3 (Punkt 2.2): der Fallenordner vorne im PATH, auch hier – ein Aufruf eines echten Programms (busctl, systemctl, …)
# statt der Attrappe endet mit 97 und wird festgehalten
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import umzug_baeume
fallen = os.path.join(tmp, "fallen")
fallen_protokoll = os.path.join(tmp, "fallen.log")
umzug_baeume.fallen_anlegen(fallen, fallen_protokoll)


def uebernehmen(cgroup=cg_alpe, extra=None):
    e = dict(env, XDG_CONFIG_HOME=cfg2, ALPE_BUSCTL=bc2, ALPE_CGROUP=cgroup, **(extra or {}))
    e["PATH"] = fallen + os.pathsep + env.get("PATH", "")
    open(log, "w").close()
    out = subprocess.run([sys.executable, "-I", SCRIPT, "kuerzel-uebernehmen"], env=e, capture_output=True, text=True)
    try:
        r = json.loads(out.stdout)
    except ValueError:
        r = {"stdout": out.stdout, "stderr": out.stderr}
    return r, open(log).read(), out.returncode


def vermerk():
    return json.load(open(os.path.join(umzug, "protokoll.json")))["schritte"]["kuerzel"].get("shell")


kglobalaccel()
r, calls, rc = uebernehmen()
check(rc == 0 and r.get("skip") == "kein Protokoll des Umzugs" and calls == "", "F1.6b: ohne Protokoll nichts getan " + str(r))
protokoll_neu()
vorher = open(os.path.join(umzug, "protokoll.json")).read()
r, calls, rc = uebernehmen(cg_fremd)
check(rc == 0 and r.get("skip") == "nicht als alpe.service gestartet" and calls == ""
      and open(os.path.join(umzug, "protokoll.json")).read() == vorher,
      "F1.6b: nicht als alpe.service gestartet (etwa Ladeprüfung, Shell von Hand) – nichts getan, Protokoll unverändert")
protokoll_neu(status="zurueckgenommen")
r, calls, rc = uebernehmen()
check(r.get("skip") == "Schritt «Kürzel» nicht fertig" and calls == "" and vermerk() is None,
      "F1.6b: Schritt «Kürzel» nicht fertig (etwa nach dem Rückweg) – nichts getan")
protokoll_neu()
kglobalaccel(aktionen=[z for z in ZIELE if z != "alpe-dash"] + ["dms-dash"])
r, calls, rc = uebernehmen()
check(r.get("ok") is False and "setForeignShortcutKeys" not in calls and "unregister" not in calls and vermerk() is None,
      "F1.6b: eine alpe-*-Aktion noch nicht angemeldet – nichts gesetzt, kein Vermerk (beim nächsten Start) " + str(r))
kglobalaccel()
sperre = os.open(os.path.join(umzug, "sperre"), os.O_RDWR)
import fcntl
fcntl.flock(sperre, fcntl.LOCK_EX)
r, calls, rc = uebernehmen()
os.close(sperre)
check(r.get("skip", "").startswith("der Umzug läuft gerade") and calls == "" and vermerk() is None,
      "F1.6b: hält der Umzug die Sperre, wird nichts gesetzt und nichts vermerkt")
kglobalaccel(stumm=True)
r, calls, rc = uebernehmen()
check(r.get("ok") is False and not r.get("gesetzt", {}).get("alpe-dash") and vermerk() is None
      and "alpe-dash: Taste «Meta+D» nicht prüfbar (kglobalaccel)" in r.get("fehler", []),
      "F1.6b: antwortet kglobalaccel nicht auf globalShortcutsByKey, wird keine Taste gesetzt (nie doppelt) und nichts "
      "vermerkt – beim nächsten Start wiederholt (Befund 2) " + str(r))
kglobalaccel()
r, calls, rc = uebernehmen()
check(r.get("ok") is True and (vermerk() or {}).get("gesetzt", {}).get("alpe-dash") == ["Meta+D", "Meta+Shift+D"]
      and " '(ai)(i)', '4', '%d', '0', '0', '0', '0']" % (META | ord("D")) in calls,
      "F1.6b: globalShortcutsByKey mit der Signatur «(ai)(i)» (MatchType als Struktur); der nächste Start holt nach "
      + str(r))
protokoll_neu()
kglobalaccel()
r, calls, rc = uebernehmen()
zeilen = calls.splitlines()
setzen = [z for z in zeilen if "setForeignShortcutKeys" in z]
unreg = [n for n, z in enumerate(zeilen) if "'unregister'" in z]
erst_setzen = min([n for n, z in enumerate(zeilen) if "setForeignShortcutKeys" in z] or [0])


def gesetzt_mit(ziel, *codes):
    # Aufruf wie set_keys: as (kwin, Aktion, Komponente, Name) + a(ai) mit je vier Zahlen; die Zeile endet damit
    ende = ", ".join(repr(x) for x in ["kwin", ziel, "KWin", "Name " + ziel, str(len(codes))]
                     + sum([["4", str(c), "0", "0", "0"] for c in codes], [])) + "]"
    return any(z.endswith(ende) for z in setzen)


v = vermerk() or {}
check(rc == 0 and r.get("ok") and unreg and len(unreg) == 1 and "'kwin', 'dms-dash'" in zeilen[unreg[0]] and unreg[0] < erst_setzen,
      "F1.6b: erst die noch angemeldete Aktion von 1.0 abgemeldet (nur dms-dash, nur die gemerkten), dann gesetzt " + str(zeilen[:4]))
check(gesetzt_mit("alpe-dash", META | ord("D"), META | SHIFT | ord("D")) and gesetzt_mit("alpe-settings", META | ord(","))
      and gesetzt_mit("alpe-notepad", META | ord("\\")) and gesetzt_mit("alpe-launcher", META | 0x20),
      "F1.6b: eigene Tasten gesetzt (zwei Tasten, «Meta+,», «Meta+\\», die eigene Vorgabe Meta+Space) " + str(setzen))
check(not [z for z in setzen if "'alpe-powermenu'" in z or "'alpe-clipboard'" in z]
      and "alpe-powermenu: Taste «Meta+X» hält schon kwin/Foo – nicht gesetzt" in r.get("genannt", [])
      and "alpe-clipboard: Taste «Hyper+Q» nicht erkannt – nicht gesetzt" in r.get("genannt", []),
      "F1.6b: eine Taste, die schon eine andere Aktion hält, wird nicht gesetzt, sondern genannt; unbekannte ebenso "
      + str(r.get("genannt")))
check(v.get("gesetzt", {}).get("alpe-dash") == ["Meta+D", "Meta+Shift+D"] and v.get("abgemeldet") == ["dms-dash"]
      and len(v.get("genannt", [])) == 2 and oct(os.stat(os.path.join(umzug, "protokoll.json")).st_mode & 0o777) == "0o600"
      and not [n for n in os.listdir(umzug) if n.endswith(".neu")]
      and json.load(open(os.path.join(umzug, "protokoll.json")))["schritte"]["dienste"] == {"status": "fertig"},
      "F1.6b: Vermerk der Shell im Protokoll (0600, atomar, Rest des Protokolls unverändert) " + str(v))
r, calls, rc = uebernehmen()
check(r.get("skip") == "schon übernommen" and "setForeignShortcutKeys" not in calls and "unregister" not in calls,
      "F1.6b: nur einmal – mit Vermerk tut ein weiterer Start nichts")

# 0.8 Nr. 154 (7), B3: vor dem Setzen vermerkt die Shell den bisherigen Stand jedes alpe-*-Eintrags, den sie setzen könnte,
# so wie er in kglobalshortcutsrc steht (Maskierung der Datei und der Liste bleiben); fehlt ein Eintrag: None. Ein
# Wiederholen nach einem Fehler behält den ersten Vermerk.
KGS_ROH = {"alpe-dash": "Meta+Q,Meta+Q,Dash öffnen", "alpe-settings": "Meta+\\\\\\,,Meta+\\\\\\,,Einstellungen \\s"}
with open(os.path.join(cfg2, "kglobalshortcutsrc"), "w", encoding="utf-8") as f:
    f.write("[ActivityManager]\nalpe-dash=Falsche Gruppe\n\n[kwin]\n_k_friendly_name=KWin\n"
            + "".join("%s=%s\n" % kv for kv in KGS_ROH.items()) + "Foo=Meta+X,none,Foo\n")
protokoll_neu()
kglobalaccel(setzen_scheitert=["alpe-settings"])
r, calls, rc = uebernehmen()
p1 = json.load(open(os.path.join(umzug, "protokoll.json")))["schritte"]["kuerzel"]
erwartet_vorher = {z: {"roh": KGS_ROH.get(z)} for z in ("alpe-clipboard", "alpe-dash", "alpe-launcher", "alpe-notepad",
                                                       "alpe-powermenu", "alpe-settings")}
with open(os.path.join(cfg2, "kglobalshortcutsrc"), "a", encoding="utf-8") as f:
    f.write("alpe-launcher=Meta+D,Meta+Space,Starter (inzwischen gesetzt)\n")
z = json.load(open(zustand))
z["setzen_scheitert"] = []
json.dump(z, open(zustand, "w"))
r2, calls, rc = uebernehmen()
p2 = json.load(open(os.path.join(umzug, "protokoll.json")))["schritte"]["kuerzel"]
check(r.get("ok") is False and p1.get("shell_vorher") == erwartet_vorher and p1.get("shell") is None
      and r2.get("ok") and p2.get("shell_vorher") == erwartet_vorher and p2.get("shell"),
      "Nr. 154 (7), B3: Stand vor dem Setzen vermerkt (Wert wie in der Datei, None ohne Eintrag, nur Gruppe [kwin]); "
      "ein Wiederholen nach einem Fehler behält den ersten Vermerk " + str(p1.get("shell_vorher")) + str(p2.get("shell_vorher")))
# B4 (b): die Mitteilung kommt nur mit dem Vermerk und nur, wenn eine gemerkte Taste nicht gesetzt wurde
check(r.get("anzahl_nicht_gesetzt") is None and r2.get("nicht_gesetzt") == ["alpe-clipboard: Taste «Hyper+Q» nicht erkannt – nicht "
                                                                           "gesetzt", "alpe-powermenu: Taste «Meta+X» hält schon "
                                                                           "kwin/Foo – nicht gesetzt"]
      and r2.get("anzahl_nicht_gesetzt") == 2 and "mitteilung" not in r2,
      "Nr. 154 (7), B4 (b), Nr. 155 (6): Zahl und Zeilen nur mit dem Vermerk, wenn gemerkte Tasten nicht gesetzt wurden "
      "(2); das Skript liefert keinen Text " + str(r2))
os.remove(os.path.join(cfg2, "kglobalshortcutsrc"))
qml = open(os.path.join(os.path.dirname(SCRIPT), "..", "Services", "KwinService.qml"), encoding="utf-8").read()
de_katalog = json.load(open(os.path.join(os.path.dirname(SCRIPT), "..", "translations", "poexports", "de.json"),
                            encoding="utf-8"))
QUELLTEXT = ("Alpe 1.1: %1 shortcut(s) of Alpe 1.0 not taken over (the key is taken or unknown) – System Settings → "
             "Keyboard → Shortcuts; details in the journal of alpe.service")
check("if (r.anzahl_nicht_gesetzt > 0)\n                    ToastService.showWarning(I18n.tr(\"%s\"" % QUELLTEXT in qml
      and ".arg(r.anzahl_nicht_gesetzt)" in qml
      and "%1 Tastenkürzel von Alpe 1.0 nicht übernommen" in de_katalog.get(QUELLTEXT, {}).get(QUELLTEXT, ""),
      "Nr. 154 (7), B4 (b), Nr. 155 (6): KwinService.qml zeigt die Mitteilung nur bei Zahl > 0, englischer Quelltext über "
      "I18n.tr mit der Zahl als %1, deutsche Übersetzung im Katalog")


def nie_doppelt():
    return all(len(v) <= 1 for v in halter_jetzt().values())


# Befund 3: Tausch zweier Tasten in 1.0 – unabhängig von der Reihenfolge übernommen
for tausch in ({"dms-launcher": ["Meta+D"], "dms-dash": ["Meta+Space"]}, {"dms-dash": ["Meta+Space"], "dms-launcher": ["Meta+D"]}):
    protokoll_neu(tasten=tausch)
    kglobalaccel(halter={str(META | 0x20): [["kwin", "alpe-launcher"]], str(META | ord("D")): [["kwin", "alpe-dash"]]})
    r, calls, rc = uebernehmen()
    h = halter_jetzt()
    check(r.get("ok") and r.get("gesetzt") == {"alpe-launcher": ["Meta+D"], "alpe-dash": ["Meta+Space"]} and not r.get("genannt")
          and r.get("anzahl_nicht_gesetzt") == 0 and r.get("nicht_gesetzt") == []
          and h.get(str(META | ord("D"))) == [["kwin", "alpe-launcher"]] and h.get(str(META | 0x20)) == [["kwin", "alpe-dash"]],
          "F1.6b, Befund 3: Tausch zweier Tasten übernommen, keine doppelt (Reihenfolge im Protokoll: %s) " % list(tausch) + str(r))
# Befund 4: scheitert unregister, hält die alte Aktion ihre Taste – sie wird nicht zusätzlich vergeben, kein Vermerk
protokoll_neu()
kglobalaccel(unregister_scheitert=["dms-dash"])
r, calls, rc = uebernehmen()
check(r.get("ok") is False and "dms-dash liess sich nicht abmelden" in r.get("fehler", []) and vermerk() is None
      and r.get("gesetzt", {}).get("alpe-dash") == ["Meta+Shift+D"] and nie_doppelt()
      and "alpe-dash: Taste «Meta+D» hält schon kwin/dms-dash – nicht gesetzt" in r.get("genannt", []),
      "F1.6b, Befund 4: unregister scheitert → Meta+D bleibt bei der alten Aktion, nicht doppelt, kein Vermerk " + str(r))
# setForeignShortcutKeys scheitert → kein Vermerk; der nächste Start holt es nach
protokoll_neu()
kglobalaccel(setzen_scheitert=["alpe-settings"])
r, calls, rc = uebernehmen()
r2 = None
if r.get("ok") is False and vermerk() is None:
    z = json.load(open(zustand))
    z["setzen_scheitert"] = []
    json.dump(z, open(zustand, "w"))
    r2, calls, rc = uebernehmen()
check(r.get("ok") is False and "alpe-settings: setForeignShortcutKeys scheiterte" in r.get("fehler", [])
      and r2 is not None and r2.get("ok") and (vermerk() or {}).get("gesetzt", {}).get("alpe-settings") == ["Meta+,"]
      and nie_doppelt(),
      "F1.6b, Befund 2: setForeignShortcutKeys scheitert → kein Vermerk, der nächste Start setzt und vermerkt " + str(r) + str(r2))
# B1 (a): in 1.0 ohne Taste → auch die neue Aktion ohne Taste, genannt
protokoll_neu(tasten={"dms-notepad": []})
kglobalaccel()
r, calls, rc = uebernehmen()
check(r.get("ok") and r.get("gesetzt") == {"alpe-notepad": []}
      and "alpe-notepad: in 1.0 ohne Taste – auch hier keine (Vorgabe von 1.1 entfernt)" in r.get("genannt", [])
      and "'alpe-notepad', 'KWin', 'Name alpe-notepad', '0']" in calls,
      "F1.6b, B1 (a): leere gemerkte Liste wird gesetzt und genannt " + str(r))
# Punkt 2.2: Abbruch an jeder Stelle, dann Fortsetzen beim nächsten Start
stellen = 0
for n in range(1, 60):
    protokoll_neu()
    kglobalaccel()
    r, calls, rc = uebernehmen(extra={"ALPE_KWIN_ABBRUCH": str(n), "ALPE_UMZUG_NUR_TEMP": "1"})
    if rc == 0:
        break
    stellen += 1
    r2, calls, rc2 = uebernehmen()
    v = vermerk() or {}
    check(rc == 99 and rc2 == 0 and r2.get("ok") and v.get("gesetzt", {}).get("alpe-dash") == ["Meta+D", "Meta+Shift+D"]
          and nie_doppelt() and not [x for x in os.listdir(umzug) if x.endswith(".neu")]
          and oct(os.stat(os.path.join(umzug, "protokoll.json")).st_mode & 0o777) == "0o600",
          "F1.6b: Abbruch an Stelle %d (%s), dann nächster Start: fortgesetzt, Vermerk, nie doppelt, keine Temp-Reste"
          % (n, r.get("wo")) + str(r2))
# 1× nach dem Abmelden, vor dem Umbenennen des Protokolls mit dem Stand vor dem Setzen (Nr. 154 (7)), 4× nach dem Setzen
# (dash, launcher, notepad, settings), vor dem Vermerk, vor dem Umbenennen
check(stellen == 8, "F1.6b: Abbruchstellen erzwungen: %d (erwartet 8)" % stellen)
# L1 (Fall des Prüfers): zwei Aktionen von 1.0 hatten dieselbe Taste Meta+K – alpe-clipboard (in sortierter Reihenfolge
# zuerst) behält sie; alpe-dash geht leer aus und behält seine Vorgabe Meta+Q, die alpe-settings will → nicht doppelt
K, Q = META | ord("K"), META | ord("Q")
protokoll_neu(tasten={"dms-clipboard": ["Meta+K"], "dms-dash": ["Meta+K"], "dms-settings": ["Meta+Q"]})
kglobalaccel(aktionen=ZIELE, halter={str(Q): [["kwin", "alpe-dash"]]})
r, calls, rc = uebernehmen()
check(r.get("ok") and r.get("gesetzt") == {"alpe-clipboard": ["Meta+K"]} and nie_doppelt()
      and halter_jetzt().get(str(Q)) == [["kwin", "alpe-dash"]]
      and "alpe-dash: Taste «Meta+K» war in 1.0 auch bei alpe-clipboard – bleibt dort, hier nicht gesetzt" in r.get("genannt", [])
      and "alpe-settings: Taste «Meta+Q» hält schon kwin/alpe-dash – nicht gesetzt" in r.get("genannt", []),
      "F1.6b, L1: dieselbe Taste bei zwei Aktionen von 1.0 – das erste Ziel behält sie, das andere behält seine Vorgabe, "
      "die darum nicht ein drittes Ziel bekommt (nie doppelt) " + str(r) + str(halter_jetzt()))
# L6: Abbruch mitten im Tausch, dann Fortsetzen – danach nie doppelt
tausch_stellen = 0
for n in range(1, 20):
    protokoll_neu(tasten={"dms-launcher": ["Meta+D"], "dms-dash": ["Meta+Space"]})
    kglobalaccel(aktionen=ZIELE, halter={str(META | 0x20): [["kwin", "alpe-launcher"]],
                                         str(META | ord("D")): [["kwin", "alpe-dash"]]})
    r, calls, rc = uebernehmen(extra={"ALPE_KWIN_ABBRUCH": str(n), "ALPE_UMZUG_NUR_TEMP": "1"})
    if rc == 0:
        break
    tausch_stellen += 1
    r2, calls, rc2 = uebernehmen()
    h = halter_jetzt()
    check(rc == 99 and r2.get("ok") and nie_doppelt() and h.get(str(META | ord("D"))) == [["kwin", "alpe-launcher"]]
          and h.get(str(META | 0x20)) == [["kwin", "alpe-dash"]] and vermerk() is not None,
          "F1.6b, L6: Abbruch an Stelle %d (%s) im Tausch, dann nächster Start: getauscht, nie doppelt" % (n, r.get("wo"))
          + str(r2) + str(h))
check(tausch_stellen == 5, "F1.6b, L6: Abbruchstellen im Tausch erzwungen: %d (erwartet 5, mit dem Stand vor dem "
      "Setzen)" % tausch_stellen)
protokoll_neu()
kglobalaccel()
r, calls, rc = uebernehmen(extra={"ALPE_KWIN_ABBRUCH": "1"})
check(rc == 0, "F1.6b: der Abbruchhaken wirkt nur mit ALPE_UMZUG_NUR_TEMP")
import importlib.util
spec = importlib.util.spec_from_file_location("alpe_kwin", SCRIPT)
modul = importlib.util.module_from_spec(spec)
spec.loader.exec_module(modul)
proben = {"Meta++": META | 0x2b, "Print": 0x01000009, "Ctrl+Alt+F12": 0x0C000000 | 0x0100003B, "Meta+ä": META | 0xC4,
          "Meta+Shift+Return": META | SHIFT | 0x01000004, "Meta+Foo": None, "Meta+": None, "Meta+" + chr(0xDF): META | 0xDF}   # Sz-Ligatur: bleibt wie in Qt (L7)
def qt_key(k):
    try:
        return getattr(modul, "qt_key", lambda _k: "fehlt")(k)
    except Exception as fehler:                       # ein Absturz zählt als Fehler (Befund 6: Sz-Ligatur)
        return "Absturz: %r" % fehler


check({k: qt_key(k) for k in proben} == proben,
      "F1.6b: Tastennamen von KDE → Qt-Tastencodes (Meta++, Print, F12, Umlaut, Return, Sz-Ligatur); unbekannte → None")
check(not os.path.exists(fallen_protokoll), "F1.6b, L3: kuerzel-uebernehmen rief kein echtes Programm auf (Fallen vorne im "
      "PATH) " + (open(fallen_protokoll).read() if os.path.exists(fallen_protokoll) else ""))
# alpe-namen-ausnahme: umzug-ende

print("\nalle Prüfungen bestanden" if failures == 0 else f"\n{failures} FEHLER")
sys.exit(1 if failures else 0)
