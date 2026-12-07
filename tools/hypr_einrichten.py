#!/usr/bin/env python3
"""Alpe – Hyprland einrichten (Plan 7.12, Nachtlauf vom 09.12.2026, Teil 4; Stück D4.1: Vorlagen und Probelauf).

    hypr_einrichten.py --check    Probelauf: was unter ~/.config/hypr angelegt bzw. eingebunden würde; ändert nichts

Legt (ab D4.3) unter ~/.config/hypr/alpe/ an, was der Deployer von 1.0 (core/internal/config) dort anlegte – die acht Dateien
binds, binds-user, colors, layout, outputs, cursor, input, windowrules –, dazu start.lua (der Startblock der Vorlage
hyprland.lua: hyprland-session.target starten) und regeln.lua (die Fenster- und Ebenenregeln der Vorlage), und bindet sie mit
aktiven Zeilen samt Marke «-- alpe-einrichten» in ~/.config/hypr/hyprland.lua ein. Eine vorhandene Datei unter hypr/alpe/
wird nie überschrieben. Die Vorlagen liegen im Paket unter ../hypr (make install), im Repository unter
../core/internal/config/embedded (eine Quelle).

Nichts anlegen (nur sagen): nach einem Umzug von 1.0 (Protokoll des Umzugs), bei Alpe 1.0 vor dem Umzug, bei der Shell der
Vorlage mit deren eigener Einrichtung (Frage H5), wenn es nur hyprland.conf gibt (Frage H1), wenn keine Konfiguration von
Hyprland da ist, und wenn ~/.config/hypr, hypr/alpe oder hyprland.lua ein Verweis ist oder ausserhalb von ~/.config/hypr
liegt (C1).

Nie gegen das echte HOME in Tests: mit ALPE_HYPR_NUR_TEMP=1 bricht das Werkzeug ab, wenn HOME nicht unter dem Temp-Ordner
liegt. Fremde Programme nur über ALPE_*-Variablen (ALPE_UMZUG: tools/umzug.py).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.realpath(__file__))
HOME = os.path.expanduser("~")
KONF = os.environ.get("XDG_CONFIG_HOME") or os.path.join(HOME, ".config")
HYPR = os.path.join(KONF, "hypr")
ZIEL = os.path.join(HYPR, "alpe")
LUA = os.path.join(HYPR, "hyprland.lua")
CONF = os.path.join(HYPR, "hyprland.conf")
UMZUG_ORDNER = os.path.join(KONF, "alpe", "umzug-1.1")
UMZUG = os.environ.get("ALPE_UMZUG") or os.path.join(HIER, "umzug.py")
MARKE = "-- alpe-einrichten"
# T27 der Prüfung zur Aufteilung: «nach Umzug» erkennt das Werkzeug nur am Protokoll des Umzugs – require-Zeilen, die die
# Shell selbst anhängt (shell/Common/ConfigIncludeResolve.js, buildRepairScript, Kopf «Alpe: eingebundene Dateien»), zählen
# dafür nicht; als schon geladen gelten sie aber (keine Zeile doppelt, P6)

# Dateien unter hypr/alpe/ in der Reihenfolge der Ausgabe: Name → Vorlage (None: aus der Vorlage hyprland.lua gebildet)
DATEIEN = (("start", None), ("regeln", None), ("binds", "hypr-binds.lua"), ("binds-user", "hypr-binds-user.lua"),
           ("colors", "hypr-colors.lua"), ("layout", "hypr-layout.lua"), ("outputs", "hypr-outputs.lua"),
           ("cursor", "hypr-cursor.lua"), ("input", "hypr-input.lua"), ("windowrules", "hypr-windowrules.lua"))
# P6: Platz der eingefügten Zeilen – oben (nach einem Startblock bzw. am Dateianfang), vor der ersten Bindung des Nutzers,
# am Ende (wie in der Vorlage, damit die Einstellungen der Shell gewinnen)
OBEN = ("start", "regeln")
VOR_BINDUNG = ("binds", "binds-user")
ENDE = ("colors", "outputs", "layout", "cursor", "input", "windowrules")
TERMINALS = ("kitty", "ghostty", "alacritty")          # P2: wie der Deployer, kitty zuerst (empfohlene Pakete von get.sh)
PLATZHALTER = "{{TERMINAL_COMMAND}}"


def heim_im_temp():
    temp = os.path.realpath(tempfile.gettempdir())
    return os.path.realpath(HOME).startswith(temp + os.sep)


def zeige(pfad):
    return "~/" + os.path.relpath(pfad, HOME) if (pfad + os.sep).startswith(HOME + os.sep) else pfad


def lies(pfad):
    try:
        with open(pfad, encoding="utf-8", errors="replace") as handle:
            return handle.read()
    except OSError:
        return None


def vorlagen_ordner():
    """Paket: ../hypr neben tools/; Repository: ../core/internal/config/embedded; ALPE_HYPR_VORLAGEN geht vor."""
    for o in (os.environ.get("ALPE_HYPR_VORLAGEN"), os.path.join(HIER, "..", "hypr"),
              os.path.join(HIER, "..", "core", "internal", "config", "embedded")):
        if o and os.path.isfile(os.path.join(o, "hyprland.lua")):
            return os.path.realpath(o)
    return None


def aktive_zeilen(text):
    return [z for z in (text or "").splitlines() if z.strip() and not z.lstrip().startswith("--")]


RE_REQUIRE = re.compile(r'require\(\s*["\']([^"\']+)["\']\s*\)')


def requires(text):
    """Module, die aktive Zeilen laden (Zeilennummer, Modul, Zeile)."""
    aus = []
    for nr, z in enumerate((text or "").splitlines(), 1):
        if z.strip() and not z.lstrip().startswith("--"):
            for m in RE_REQUIRE.finditer(z):
                aus.append((nr, m.group(1).replace("/", "."), z))
    return aus


def startblock(vorlage):
    a, e = vorlage.find("-- ALPE_STARTUP_BEGIN"), vorlage.find("-- ALPE_STARTUP_END")
    if a == -1 or e < a:
        return None
    return vorlage[a:e + len("-- ALPE_STARTUP_END")] + "\n"


def regelblock(vorlage):
    """Die Fenster- und Ebenenregeln der Vorlage (P1): von der ersten hl.window_rule bis vor die require-Zeilen."""
    zeilen = vorlage.splitlines()
    a = next((i for i, z in enumerate(zeilen) if z.startswith("hl.window_rule")), None)
    e = next((i for i, z in enumerate(zeilen) if z.startswith("require(")), len(zeilen))
    if a is None:
        return None
    return "\n".join(zeilen[a:e]).rstrip() + "\n"


def terminal():
    """P2: $TERMINAL, wenn gesetzt und im PATH; sonst das erste vorhandene von kitty, ghostty, alacritty; sonst None."""
    t = os.environ.get("TERMINAL", "").strip()
    if t and shutil.which(t.split()[0]):
        return t
    return next((n for n in TERMINALS if shutil.which(n)), None)


def inhalt(name, vorlage_name, ordner, term):
    """Der geplante Inhalt einer Datei unter hypr/alpe/ (Text) oder None, wenn die Vorlage fehlt."""
    haupt = lies(os.path.join(ordner, "hyprland.lua")) or ""
    kopf = "-- Alpe: %s (angelegt von «alpe einrichten», Vorlage %s)\n" % (
        name, vorlage_name or "hyprland.lua")
    if name == "start":
        block = startblock(haupt)
        return kopf + block if block else None
    if name == "regeln":
        block = regelblock(haupt)
        return kopf + block if block else None
    text = lies(os.path.join(ordner, vorlage_name))
    if text is None:
        return None
    if PLATZHALTER in text:
        if term:
            text = text.replace(PLATZHALTER, term)
        else:
            text = "\n".join("%s: kein Terminal gefunden – %s" % (MARKE, z) if PLATZHALTER in z else z
                             for z in text.split("\n"))
    return kopf + text


def umzug_auskunft(was):
    """Rückgabewert und Ausgabe von «umzug.py --auskunft WAS» (nur lesend); (None, "") ohne Werkzeug."""
    if not os.path.isfile(UMZUG):
        return None, ""
    try:
        p = subprocess.run([sys.executable, "-I", UMZUG, "--auskunft", was], capture_output=True, text=True, timeout=60,
                           stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        return None, ""
    return p.returncode, p.stdout.strip()


def umzug_generation():
    """T27: gibt es eine Generation des Umzugs, die fertig ist oder läuft (nicht zurückgenommen)? (Status oder None)"""
    if not os.path.isdir(UMZUG_ORDNER):
        return None
    kandidaten = [UMZUG_ORDNER] + sorted(os.path.join(UMZUG_ORDNER, n) for n in os.listdir(UMZUG_ORDNER)
                                         if os.path.isfile(os.path.join(UMZUG_ORDNER, n, "protokoll.json")))
    status = None
    for o in kandidaten:
        p = os.path.join(o, "protokoll.json")
        if os.path.isfile(p):
            try:
                status = json.loads(lies(p) or "{}").get("status")
            except ValueError:
                status = "unlesbar"
    return status if status and status != "zurueckgenommen" else None


def verweis_auf_weg():
    """C1: ein Verweis auf dem Weg (hypr, hypr/alpe, hyprland.lua) oder ein Ziel ausserhalb von ~/.config/hypr."""
    for p in (HYPR, ZIEL, LUA):
        if os.path.islink(p):
            return "%s ist ein Verweis (auf %s)" % (zeige(p), os.readlink(p))
    wurzel = os.path.realpath(HYPR)
    for p in (ZIEL, LUA):
        if os.path.lexists(p) and not os.path.realpath(p).startswith(wurzel + os.sep):
            return "%s liegt ausserhalb von ~/.config/hypr" % zeige(p)
    return None


def nicht_anlegen():
    """Der Grund, warum nichts angelegt wird (Text), oder None."""
    v = verweis_auf_weg()
    if v:
        return "hielte an – %s; dort schreibt «alpe einrichten» nichts (wie get.sh, C1)." % v
    if not os.path.isfile(LUA):
        if os.path.isfile(CONF):
            return ("hielte an – es gibt nur ~/.config/hypr/hyprland.conf; Alpe braucht Hyprland 0.55 oder neuer mit "
                    "hyprland.lua (Frage H1, bis zum Entscheid: nichts anlegen).")
        return ("hielte an – keine Konfiguration von Hyprland (~/.config/hypr/hyprland.lua) gefunden; Hyprland einmal "
                "starten, es legt eine Beispieldatei an, dann nochmals «alpe einrichten».")
    text = lies(LUA) or ""
    gen = umzug_generation()
    if gen:
        return ("nichts zu tun – nach einem Umzug von Alpe 1.0 (Protokoll des Umzugs: %s) liegen die Dateien unter "
                "~/.config/hypr/alpe schon, eingebunden vom Umzug." % gen)
    rc_art, art = umzug_auskunft("art")
    # alpe-namen-ausnahme: umzug-ende – Zeilen von 1.0 bzw. von «dms setup»
    dms_zeilen = [r for r in requires(text) if r[1].startswith("dms.") or r[1] == "dms"]
    if (rc_art == 0 and art == "1.0") or (dms_zeilen and art != "dms"):
        return ("nichts zu tun – Alpe 1.0 ist eingerichtet und noch nicht umgezogen; der Weg ist «alpe umzug» (er zieht die "
                "Dateien unter ~/.config/hypr mit um).")
    if dms_zeilen and art == "dms":
        return ("nichts zu tun – DMS ist mit «dms setup» eingerichtet (require(\"dms.…\") in hyprland.lua); die Einstellungen "
                "von DMS übernimmt auf Wunsch «alpe umzug --von-dms» (Frage H5, bis zum Entscheid: nichts anlegen).")
    # alpe-namen-ausnahme: umzug-ende
    return None


def erste_bindung(zeilen):
    """T29: Index der ersten hl.bind-Zeile oder des ersten require auf eine Datei des Nutzers mit Bindungen (sonst None)."""
    for i, z in enumerate(zeilen):
        s = z.strip()
        if not s or s.startswith("--"):
            continue
        if s.startswith("hl.bind"):
            return i
        for m in RE_REQUIRE.finditer(z):
            modul = m.group(1)
            if modul.startswith("alpe.") or modul.startswith("alpe/"):
                continue
            datei = os.path.join(HYPR, modul.replace(".", "/") + ".lua")
            if "hl.bind" in "\n".join(aktive_zeilen(lies(datei))):
                return i
    return None


def startblock_ende(zeilen):
    for i, z in enumerate(zeilen):
        if z.strip() in ("-- ALPE_STARTUP_END",) or z.strip().endswith("_STARTUP_END"):
            return i + 1
    return 0


def plan_zeilen(text):
    """P6: die einzufügenden Zeilen mit ihrem Platz – [(Modul, Zeile, Platzangabe)]; schon aktiv geladene Module fehlen."""
    zeilen = text.splitlines()
    geladen = {r[1] for r in requires(text)}
    plan = []
    oben = startblock_ende(zeilen)
    bindung = erste_bindung(zeilen)
    for gruppe, platz in ((OBEN, "oben (nach Zeile %d)" % oben if oben else "am Dateianfang"),
                          (VOR_BINDUNG, ("vor Zeile %d (erste Bindung des Nutzers)" % (bindung + 1)) if bindung is not None
                           else "am Ende (keine Bindung des Nutzers gefunden)"),
                          (ENDE, "am Ende")):
        for modul in gruppe:
            if "alpe." + modul in geladen:
                continue
            plan.append((modul, 'require("alpe.%s") %s' % (modul, MARKE), platz))
    return plan


def probelauf():
    print("Hyprland einrichten – Probelauf (ändert nichts)")
    grund = nicht_anlegen()
    if grund:
        print("  " + grund)
        return 0
    ordner = vorlagen_ordner()
    if ordner is None:
        print("  hielte an – Vorlagen nicht gefunden (share/alpe/hypr bzw. core/internal/config/embedded).")
        return 0
    term = terminal()
    print("  Vorlagen: %s" % ordner)
    print("  Terminal für die Tasten: %s" % (term or "keines gefunden (kitty, ghostty, alacritty) – die zwei Zeilen mit dem "
                                             "Terminal stehen auskommentiert"))
    print("Dateien unter %s/:" % zeige(ZIEL))
    for name, vorlage_name in DATEIEN:
        p = os.path.join(ZIEL, name + ".lua")
        if os.path.lexists(p) and os.path.isfile(p) and os.path.getsize(p) == 0:
            print("  %s.lua: liegt leer da (etwa von der Reparatur der Shell) – bleibt, wird nicht gefüllt (Frage H7, bis zum "
                  "Entscheid)" % name)
        elif os.path.lexists(p):
            print("  %s.lua: gibt es schon – bleibt, wird nie überschrieben" % name)
        else:
            text = inhalt(name, vorlage_name, ordner, term)
            if text is None:
                print("  %s.lua: Vorlage fehlt – würde nicht angelegt" % name)
            else:
                print("  %s.lua: würde angelegt (%d Zeilen, aus %s)" % (name, len(text.splitlines()),
                                                                       vorlage_name or "hyprland.lua"))
    text = lies(LUA) or ""
    plan = plan_zeilen(text)
    stempel = time.strftime("%Y%m%d-%H%M%S")
    print("Zeilen in %s:" % zeige(LUA))
    if not plan:
        print("  keine – alle Teile sind schon aktiv eingebunden")
    for _modul, zeile, platz in plan:
        print("  %s – %s" % (zeile, platz))
    if plan:
        print("  vorher gesichert als %s.vor-alpe-einrichten-%s (exklusiv)" % (zeige(LUA), stempel))
    print("Ohne --check fragt «alpe einrichten» am Terminal, bevor es etwas schreibt (ab D4.3; heute nur der Probelauf).")
    return 0


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if os.environ.get("ALPE_HYPR_NUR_TEMP") and not heim_im_temp():
        print("hypr_einrichten: ABBRUCH – HOME=%s liegt nicht unter dem Temp-Ordner (ALPE_HYPR_NUR_TEMP)" % HOME)
        return 2
    if args == ["--check"]:
        return probelauf()
    print("Aufruf: hypr_einrichten.py --check  (Probelauf; das Anlegen kommt mit Stück D4.3)")
    return 2


if __name__ == "__main__":
    sys.exit(main())
