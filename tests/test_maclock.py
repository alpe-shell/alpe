#!/usr/bin/env python3
"""Prüft tools/maclock.sh (Hyprland: hyprlock -> Sperre der Shell) an Musterdateien.

Abgeschottet: eigenes HOME, eigenes XDG_RUNTIME_DIR, ohne Session-Bus und Display; vorne im PATH Fallen unter den
Namen von Programmen, die das Werkzeug nie aufrufen darf (systemctl, hyprctl, loginctl, sudo, qdbus6, alpe-dienst,
hyprlock, hypridle, pidof) – erreicht ein Aufruf eine Falle, ist der Test rot. E4.8b: «undo» kopiert zurück, die
Sicherungen *.vor-alpe bleiben bytegleich liegen, und die Sicherungsordner des Dienstes (.alpe-backups, .dms-backups)
werden nicht durchsucht (Plan 0.8 Nr. 57). E4.8b-2 (Plan 0.8 Nr. 148 (1)): «undo» spielt eine Datei nur zurück, wenn
sie genau dem Ergebnis von «apply» aus der Sicherung gleicht – Fälle «Änderung nach undo», «apply nach Änderung»,
fremde hyprlock.conf.vor-alpe, hyprland.conf.vor-alpe von bootstrap.sh, fehlendes Original, Verweise.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "tools", "maclock.sh")
failures = 0


def check(cond, msg, extra=None):
    global failures
    print(("ok    " if cond else "FEHLER ") + msg)
    if not cond and extra is not None:
        print("       " + str(extra)[-1500:])
    failures += 0 if cond else 1


cfg = tempfile.mkdtemp()
hypr = os.path.join(cfg, "hypr")
os.makedirs(os.path.join(hypr, "user"))
os.makedirs(os.path.join(cfg, "alpe"))
files = {
    "hypridle.conf": "general {\n    lock_cmd = pidof hyprlock || hyprlock\n    before_sleep_cmd = loginctl lock-session\n}\n",
    "hyprland.conf": "exec-once = dms run\nexec-once = sleep 1 && hyprlock --immediate\nbind = SUPER, L, exec, hyprlock\n# hyprlock im Kommentar\nsource = ~/.config/hypr/hyprlock.conf\n",
    "user/binds.lua": 'hl.bind("SUPER", "L", hl.exec("pidof hyprlock || hyprlock"))\nhl.exec_once("hyprlock --immediate")\n-- hyprlock im Kommentar\n',
    "hyprlock.conf": "label {\n  text = hyprlock\n}\n",
}
for name, body in files.items():
    open(os.path.join(hypr, name), "w").write(body)
open(os.path.join(cfg, "alpe", "settings.json"), "w").write('{"x": 1}')
# Sicherungen (Plan 0.8 Nr. 57): Ordner des Dienstes, auch der aus Alpe 1.0, bleiben unberührt.
backups = {
    ".dms-backups/2026-03-01_12-00-00/hyprland.lua": 'hl.bind("SUPER", "L", hl.exec("hyprlock"))\nhl.exec_once("hyprlock --immediate")\n',
    ".alpe-backups/2026-11-22_09-00-00/alpe/binds.lua": 'hl.bind("SUPER", "L", hl.exec("pidof hyprlock || hyprlock"))\n',
}
for name, body in backups.items():
    os.makedirs(os.path.dirname(os.path.join(hypr, name)), exist_ok=True)
    open(os.path.join(hypr, name), "w").write(body)
heim = tempfile.mkdtemp()
lauf = os.path.join(heim, "run")
os.makedirs(lauf, mode=0o700)
fallen = os.path.join(heim, "fallen")
os.makedirs(fallen)
aufrufe = os.path.join(heim, "aufrufe.txt")
for name in ("systemctl", "hyprctl", "loginctl", "sudo", "qdbus6", "alpe-dienst", "hyprlock", "hypridle", "pidof"):
    with open(os.path.join(fallen, name), "w") as handle:
        handle.write('#!/bin/bash\necho "FALLE %s $*" >> "%s"\nexit 1\n' % (name, aufrufe))
    os.chmod(os.path.join(fallen, name), 0o755)
env = {k: v for k, v in os.environ.items() if k not in ("DBUS_SESSION_BUS_ADDRESS", "WAYLAND_DISPLAY", "DISPLAY")}
env.update(HOME=heim, XDG_CONFIG_HOME=cfg, XDG_DATA_HOME=heim + "/.local/share", XDG_STATE_HOME=heim + "/.local/state",
           XDG_CACHE_HOME=heim + "/.cache", XDG_RUNTIME_DIR=lauf, PATH=fallen + ":" + os.environ.get("PATH", ""))


def run(*args):
    aus = subprocess.run(["bash", SCRIPT] + list(args), env=env, capture_output=True, text=True)
    erreicht = open(aufrufe).read().splitlines() if os.path.exists(aufrufe) else []
    check(not erreicht, "maclock.sh %s: kein Aufruf erreicht ein Programm ohne Attrappe %s" % (" ".join(args) or "(Probe)", erreicht))
    return aus


def summe(pfad):
    return hashlib.sha256(open(pfad, "rb").read()).hexdigest()


def read(name):
    return open(os.path.join(hypr, name)).read()


out = run()
check(out.returncode == 0 and "apply" in out.stdout, "Probe zeigt Änderungen und den Befehl zum Umstellen")
check(read("hyprland.conf") == files["hyprland.conf"], "Probe schreibt nichts")

run("apply")
idle, conf, lua = read("hypridle.conf"), read("hyprland.conf"), read("user/binds.lua")
check("lock_cmd = alpe-dienst ipc call lock lock" in idle and "loginctl lock-session" in idle, "hypridle: lock_cmd ersetzt, before_sleep bleibt")
check("bind = SUPER, L, exec, alpe-dienst ipc call lock lock" in conf, "Tastenkürzel ruft die Sperre der Shell")
check("# Alpe:" in conf and "exec-once = dms run" in conf, "Sperren beim Start auskommentiert, dms run bleibt")
check("source = ~/.config/hypr/hyprlock.conf" in conf and "# hyprlock im Kommentar" in conf, "hyprlock.conf-Verweis und Kommentare unberührt")
check('hl.exec("alpe-dienst ipc call lock lock")' in lua and "-- Alpe:" in lua, "Lua: Aufruf ersetzt, exec_once auskommentiert")
check(read("hyprlock.conf") == files["hyprlock.conf"], "hyprlock.conf selbst unberührt")
check(json.load(open(os.path.join(cfg, "alpe", "settings.json"))).get("lockAtStartup") is True, "lockAtStartup eingeschaltet, übrige Einstellungen bleiben")
check(os.path.exists(os.path.join(hypr, "hyprland.conf.vor-alpe")), "Sicherung angelegt")
check(all(read(name) == body for name, body in backups.items()), "Sicherungsordner (.dms-backups, .alpe-backups) unverändert")
check(not any(os.path.exists(os.path.join(hypr, name + ".vor-alpe")) for name in backups), "in den Sicherungsordnern entsteht nichts")
check(".dms-backups" not in out.stdout and ".alpe-backups" not in out.stdout, "die Probe nennt keine Datei aus einer Sicherung")

second = run("apply")
check("nichts zu tun" in second.stdout, "zweiter Lauf: nichts mehr zu tun")

# Vor «undo»: Prüfsummen aller Sicherungen *.vor-alpe; dazu je eine *.vor-alpe in den Sicherungsordnern des Dienstes,
# die «undo» nicht anfassen darf (ihr Original dort entsteht nicht)
im_ordner = [".dms-backups/2026-03-01_12-00-00/hyprland.lua.vor-alpe", ".alpe-backups/2026-11-22_09-00-00/alpe/binds.lua.vor-alpe"]
for name in im_ordner:
    open(os.path.join(hypr, name), "w").write("alt\n")
vorher = {}
for base, _dirs, names in os.walk(hypr):
    for name in names:
        if name.endswith(".vor-alpe"):
            vorher[os.path.join(base, name)] = summe(os.path.join(base, name))
check(len(vorher) == 5, "vor undo: drei Sicherungen von apply und zwei in den Sicherungsordnern", sorted(vorher))
backup_vorher = {name: read(name) for name in backups}

aus = run("undo")
check(aus.returncode == 0, "undo endet mit 0")
# F1.13b (Plan 0.8 Nr. 149 (9)): ohne Umzug von 1.0 kein Hinweis auf den Rückweg des Umzugs
check("alpe umzug --zurueck" not in aus.stdout, "undo ohne Umzug von 1.0: kein Hinweis auf den Rückweg des Umzugs",
      aus.stdout)
os.makedirs(os.path.join(cfg, "alpe", "umzug-1.1"))
aus_u = run("undo")
check(aus_u.returncode == 0 and "Nach dem Umzug von Alpe 1.0: «undo» nimmt nur zurück, was maclock.sh von 1.1 umgestellt "
      "hat" in aus_u.stdout and "«alpe umzug --zurueck»" in aus_u.stdout,
      "F1.13b: undo nach einem Umzug von 1.0 nennt, was es nicht zurücknimmt (apply von 1.0, vom Umzug umgeschriebene "
      "Dateien), und den Rückweg des Umzugs (Plan 0.8 Nr. 149 (9))", aus_u.stdout)
shutil.rmtree(os.path.join(cfg, "alpe", "umzug-1.1"))
check(read("hyprland.conf") == files["hyprland.conf"] and read("user/binds.lua") == files["user/binds.lua"]
      and read("hypridle.conf") == files["hypridle.conf"], "undo stellt die Dateien wieder her")
check(all(os.path.isfile(p) and summe(p) == s for p, s in vorher.items()),
      "undo: jede Sicherung *.vor-alpe bleibt liegen und ist bytegleich (zurückkopieren statt verschieben)")
check(all(read(name) == body for name, body in backup_vorher.items()), "undo: Dateien in den Sicherungsordnern unverändert")
check(".dms-backups" not in aus.stdout and ".alpe-backups" not in aus.stdout,
      "undo nennt und kopiert nichts aus den Sicherungsordnern", aus.stdout)
check(read(".alpe-backups/2026-11-22_09-00-00/alpe/binds.lua") != "alt\n" and read(".dms-backups/2026-03-01_12-00-00/hyprland.lua") != "alt\n",
      "die Originale in den Sicherungsordnern tragen nicht den Inhalt der dortigen *.vor-alpe")

# Zweites «undo»: dasselbe Ergebnis, die Sicherungen bleiben weiter bytegleich
aus = run("undo")
check(all(os.path.isfile(p) and summe(p) == s for p, s in vorher.items()), "zweites undo: Sicherungen weiter bytegleich")
check(aus.returncode == 0 and "zurück:" not in aus.stdout and "schon im Stand der Sicherung: hyprland.conf" in aus.stdout,
      "zweites undo: nichts mehr zurückgespielt, die Dateien stehen schon im Stand der Sicherung", aus.stdout)


def gleich_wie_vorher():
    return all(os.path.isfile(p) and summe(p) == s for p, s in vorher.items())


# E4.8b-2, «Änderung nach undo»: Der Nutzer ändert hyprland.conf nach dem undo; ein weiteres undo lässt sie stehen und
# nennt sie (vorher: still mit der Sicherung überschrieben).
eigen = read("hyprland.conf") + "bind = SUPER, T, exec, kitty\n"
open(os.path.join(hypr, "hyprland.conf"), "w").write(eigen)
aus = run("undo")
check(read("hyprland.conf") == eigen, "Änderung nach undo: undo lässt die geänderte hyprland.conf stehen")
check("bleibt stehen: hyprland.conf" in aus.stdout and "zurück: hyprland.conf" not in aus.stdout,
      "Änderung nach undo: undo nennt die Datei, die stehen bleibt", aus.stdout)
check(aus.returncode == 0 and gleich_wie_vorher(), "Änderung nach undo: rc 0, alle Sicherungen bytegleich")

# «apply nach Änderung»: apply legt keine neue Sicherung an (die alte liegt noch); undo darf die Änderung nicht mit der
# Sicherung von damals überschreiben – die übrigen, seit apply unveränderten Dateien spielt es aber zurück.
run("apply")
nach_apply = read("hyprland.conf")
check("bind = SUPER, T, exec, kitty" in nach_apply and "alpe-dienst ipc call lock lock" in nach_apply,
      "apply nach Änderung: Änderung bleibt, hyprlock umgestellt")
check(gleich_wie_vorher(), "apply nach Änderung: keine Sicherung überschrieben")
aus = run("undo")
check(read("hyprland.conf") == nach_apply, "apply nach Änderung: undo lässt hyprland.conf stehen", aus.stdout)
check("bleibt stehen: hyprland.conf" in aus.stdout, "apply nach Änderung: undo nennt hyprland.conf", aus.stdout)
check(read("hypridle.conf") == files["hypridle.conf"] and read("user/binds.lua") == files["user/binds.lua"]
      and "zurück: hypridle.conf" in aus.stdout and "zurück: user/binds.lua" in aus.stdout,
      "apply nach Änderung: die unveränderten Dateien spielt undo zurück", aus.stdout)
check(gleich_wie_vorher(), "apply nach Änderung: nach undo alle Sicherungen bytegleich")

# Fremde hyprlock.conf.vor-alpe (legt die Gestaltung in den Einstellungen an, alpe-hyprlock.py): undo spielt sie nie
# zurück, auch nicht, wenn hyprlock.conf seither geändert ist.
fremd = os.path.join(hypr, "hyprlock.conf.vor-alpe")
open(fremd, "w").write("label {\n  text = erste Fassung\n}\n")
fremd_summe = summe(fremd)
aus = run("undo")
check(read("hyprlock.conf") == files["hyprlock.conf"], "fremde hyprlock.conf.vor-alpe: hyprlock.conf bleibt", aus.stdout)
check("hyprlock.conf" not in aus.stdout, "fremde hyprlock.conf.vor-alpe: undo nennt hyprlock.conf nicht", aus.stdout)
check(summe(fremd) == fremd_summe and gleich_wie_vorher(), "fremde hyprlock.conf.vor-alpe: Sicherungen bytegleich")

# Fehlendes Original: undo legt die Datei nicht aus der Sicherung neu an, sondern nennt sie
os.remove(os.path.join(hypr, "user", "binds.lua"))
aus = run("undo")
check(not os.path.exists(os.path.join(hypr, "user", "binds.lua")) and "bleibt stehen: user/binds.lua" in aus.stdout,
      "fehlendes Original: undo legt es nicht an und nennt es", aus.stdout)
check(gleich_wie_vorher(), "fehlendes Original: Sicherungen bytegleich")

# hyprland.conf.vor-alpe von bootstrap.sh (Stand vor dem Verweis auf alpe.conf): apply legt keine eigene Sicherung an,
# undo darf den Stand vor bootstrap.sh nicht zurückspielen. Dazu Verweise: ein Original als Verweis wird durch den
# Verweis hindurch zurückgeschrieben (der Verweis bleibt), eine Sicherung als Verweis wird nicht benutzt.
cfg2 = tempfile.mkdtemp()
hypr2 = os.path.join(cfg2, "hypr")
os.makedirs(hypr2)
vor_bootstrap = "bind = SUPER, L, exec, hyprlock\n"
open(os.path.join(hypr2, "hyprland.conf"), "w").write("source = ~/.config/hypr/alpe.conf\n" + vor_bootstrap)
open(os.path.join(hypr2, "hyprland.conf.vor-alpe"), "w").write(vor_bootstrap)
ziel = os.path.join(cfg2, "ziel-idle.conf")
open(ziel, "w").write(files["hypridle.conf"])
os.symlink(ziel, os.path.join(hypr2, "hypridle.conf"))
open(os.path.join(hypr2, "binds.lua"), "w").write('hl.bind("SUPER", "L", hl.exec("hyprlock"))\n')
open(os.path.join(cfg2, "fremd.lua"), "w").write("-- fremd\n")
env_vorher = env["XDG_CONFIG_HOME"]
env["XDG_CONFIG_HOME"] = cfg2
run("apply")
bootstrap_summe = summe(os.path.join(hypr2, "hyprland.conf.vor-alpe"))
check(open(os.path.join(hypr2, "hyprland.conf.vor-alpe")).read() == vor_bootstrap,
      "bootstrap.sh: apply überschreibt die vorhandene hyprland.conf.vor-alpe nicht")
umgestellt = open(os.path.join(hypr2, "hyprland.conf")).read()
os.remove(os.path.join(hypr2, "binds.lua.vor-alpe"))
os.symlink(os.path.join(cfg2, "fremd.lua"), os.path.join(hypr2, "binds.lua.vor-alpe"))
binds_umgestellt = open(os.path.join(hypr2, "binds.lua")).read()
aus = run("undo")
env["XDG_CONFIG_HOME"] = env_vorher
check(open(os.path.join(hypr2, "hyprland.conf")).read() == umgestellt and "bleibt stehen: hyprland.conf" in aus.stdout,
      "bootstrap.sh: undo spielt den Stand vor bootstrap.sh nicht zurück und nennt hyprland.conf", aus.stdout)
check(summe(os.path.join(hypr2, "hyprland.conf.vor-alpe")) == bootstrap_summe, "bootstrap.sh: Sicherung bytegleich")
check(os.path.islink(os.path.join(hypr2, "hypridle.conf")) and open(ziel).read() == files["hypridle.conf"]
      and "zurück: hypridle.conf" in aus.stdout, "Original als Verweis: zurück durch den Verweis, der Verweis bleibt", aus.stdout)
check(open(os.path.join(hypr2, "binds.lua")).read() == binds_umgestellt and "zurück: binds.lua" not in aus.stdout
      and open(os.path.join(cfg2, "fremd.lua")).read() == "-- fremd\n"
      and os.path.islink(os.path.join(hypr2, "binds.lua.vor-alpe")), "Sicherung als Verweis: nicht benutzt", aus.stdout)
# N6 (Auflage zu E4.17): die Sicherung als Verweis wird genannt, nicht still übergangen
check("Sicherung ist ein Verweis – nicht benutzt: binds.lua.vor-alpe" in aus.stdout and aus.returncode == 0,
      "N6: Sicherung als Verweis: undo nennt sie («nicht benutzt»), rc 0", aus.stdout)

shutil.rmtree(cfg2, ignore_errors=True)
shutil.rmtree(cfg, ignore_errors=True)
shutil.rmtree(heim, ignore_errors=True)
print("\nalle Prüfungen bestanden" if failures == 0 else f"\n{failures} FEHLER")
sys.exit(1 if failures else 0)
