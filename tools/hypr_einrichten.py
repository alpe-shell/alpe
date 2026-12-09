#!/usr/bin/env python3
"""Alpe – Hyprland einrichten (Plan 7.12, Nachtlauf vom 09.12.2026, Teil 4; Stücke D4.1–D4.3).

    hypr_einrichten.py --check            Probelauf: was unter ~/.config/hypr angelegt bzw. eingebunden würde; ändert nichts
    hypr_einrichten.py                    anlegen – nur an einem Terminal, nach Rückfrage; setzt einen Abbruch fort
    hypr_einrichten.py --zurueck [--check]  Rückweg: erst die Zeilen mit der Marke, dann die eigenen, unveränderten Dateien,
                                          die keine aktive Zeile mehr lädt; Protokoll ~/.config/alpe/hypr-einrichten.json
    hypr_einrichten.py --inhalt NAME      der geplante Inhalt einer Datei unter hypr/alpe/ (nur lesend)
    hypr_einrichten.py --auskunft offen   0 es gäbe etwas anzulegen, 7 nichts zu tun, 2 angehalten, 4 keine Konfiguration,
                                          6 Fehler (nur lesend; für «alpe einrichten» ohne Terminal, D4.5, K29)

Rückgabewerte des Anlegens: 0 eingerichtet bzw. nichts zu tun, 3 am Terminal abgelehnt, 4 keine Konfiguration von
Hyprland (Hyprland einmal starten), 5 angehalten bzw. ohne Terminal nichts geschrieben, 1 Fehler (Vorlagen fehlen,
Absturz).

Legt unter ~/.config/hypr/alpe/ an, was der Deployer von 1.0 (core/internal/config) dort anlegte – die acht Dateien
binds, binds-user, colors, layout, outputs, cursor, input, windowrules –, dazu start.lua (der Startblock der Vorlage
hyprland.lua: hyprland-session.target starten) und regeln.lua (die Fenster- und Ebenenregeln der Vorlage), und bindet sie mit
aktiven Zeilen samt Marke «-- alpe-einrichten» in ~/.config/hypr/hyprland.lua ein. Eine vorhandene Datei unter hypr/alpe/
wird nie überschrieben. Die Vorlagen liegen im Paket unter ../hypr (make install), im Repository unter
../core/internal/config/embedded (eine Quelle).

Nichts anlegen (nur sagen): nach einem Umzug von 1.0 (Protokoll des Umzugs), bei Alpe 1.0 vor dem Umzug, bei der Shell der
Vorlage mit deren eigener Einrichtung (Frage H5), wenn es nur hyprland.conf gibt (Frage H1), wenn keine Konfiguration von
Hyprland da ist, und wenn ~/.config/hypr, hypr/alpe oder hyprland.lua ein Verweis ist oder ausserhalb von ~/.config/hypr
liegt (C1), und wenn einer dieser Orte oder der Ordner des Protokolls (~/.config/alpe) – Verweise aufgelöst – in einer
Sicherung liegt (A2 im Nachtlauf vom 11.12.2026; die Schutzliste aus tools/umzug.py); dann hält auch der Rückweg an.

Nie gegen das echte HOME in Tests: mit ALPE_HYPR_NUR_TEMP=1 bricht das Werkzeug ab, wenn HOME nicht unter dem Temp-Ordner
liegt – mit dem eigenen Rückgabewert RC_TEMP_SPERRE (8; Teil 3.3 des Nachtlaufs vom 10.12.2026, vorher 2 wie «angehalten»).
Fremde Programme nur über ALPE_*-Variablen (ALPE_UMZUG: tools/umzug.py).
"""
import hashlib
import importlib.util
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.realpath(__file__))
HOME = os.path.expanduser("~")
# Nachtlauf vom 11.12.2026, Teil 3 (A3): ein relatives XDG_CONFIG_HOME gilt nicht (XDG Base Directory: «If an implementation
# encounters a relative path in any of these variables it should consider the path invalid and ignore it»; so auch
# tools/umzug.py, xdg()) – vorher suchte und schrieb das Werkzeug dann relativ zum Arbeitsordner
_XDG_KONF = os.environ.get("XDG_CONFIG_HOME", "")
KONF = _XDG_KONF if os.path.isabs(_XDG_KONF) else os.path.join(HOME, ".config")
HYPR = os.path.join(KONF, "hypr")
ZIEL = os.path.join(HYPR, "alpe")
LUA = os.path.join(HYPR, "hyprland.lua")
CONF = os.path.join(HYPR, "hyprland.conf")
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


# K20/K22 der Prüfung zu D4.2: die erste Angabe von hl.bind(…) lesen – Text in "…", '…' oder [[…]], Namen aus
# «local NAME = "…"» bzw. «NAME = "…"» derselben Datei und Verkettungen mit «..»; auch «local x = hl.bind(…)»
RE_TEXT = r'"(?:[^"\\\n]|\\.)*"|\'(?:[^\'\\\n]|\\.)*\'|\[\[.*?\]\]'
RE_ZUWEISUNG = re.compile(r'^\s*(?:local\s+)?([A-Za-z_]\w*)\s*=\s*(' + RE_TEXT + r')\s*(?:--.*)?$')
RE_BIND_IRGENDWO = re.compile(r'(?:^|[^\w.])hl\.bind\(')
# K22: Namen derselben Modifikatoren auf eine Form – die Lua-Doku von Hyprland nennt keine Liste (nur Beispiele mit SUPER,
# SHIFT; «Binding modkeys only»: «Usually it is a MOD key, suffixed with _L or _R»); die Aliase sind aus der Fassung mit .conf
# bekannt. Zu viel gleichsetzen kommentiert höchstens eine Taste von Alpe mehr aus – die Bindung des Nutzers gilt dann
ALIASE = {"WIN": "SUPER", "LOGO": "SUPER", "MOD4": "SUPER", "CONTROL": "CTRL", "MOD1": "ALT"}


def _text_wert(lit):
    return lit[2:-2] if lit.startswith("[[") else lit[1:-1]


def _erstes_argument(zeile, start):
    """Der Ausdruck der ersten Angabe nach «hl.bind(» ab START – bis zum ersten Komma bzw. zur schliessenden Klammer auf
    oberster Ebene, Texte übersprungen; None, wenn die Zeile vorher endet."""
    i, tiefe = start, 0
    while i < len(zeile):
        m = re.match(RE_TEXT, zeile[i:])
        if m:
            i += m.end()
            continue
        c = zeile[i]
        if c in "([{":
            tiefe += 1
        elif c in ")]}":
            if tiefe == 0:
                return zeile[start:i]
            tiefe -= 1
        elif c == "," and tiefe == 0:
            return zeile[start:i]
        i += 1
    return None


def _ausdruck_wert(ausdruck, namen):
    """Wert eines Ausdrucks aus Texten und bekannten Namen, verkettet mit «..»; None, wenn ein Teil nicht bestimmbar ist."""
    teile, rest = [], ausdruck.strip()
    while rest:
        m = re.match(r"\s*(" + RE_TEXT + r"|[A-Za-z_]\w*)\s*", rest)
        if not m:
            return None
        tok = m.group(1)
        if tok[0] in "\"'[":
            teile.append(_text_wert(tok))
        elif tok in namen:
            teile.append(namen[tok])
        else:
            return None
        rest = rest[m.end():]
        if rest.startswith(".."):
            rest = rest[2:]
        elif rest:
            return None
    return "".join(teile) if teile else None


def bindungen(text):
    """[(Zeilennummer, Kombination oder None, Zeile)] – je aktive Zeile mit hl.bind( die erste Angabe als Text (None: nicht
    bestimmbar, etwa über eine Schleifenvariable). Namen gelten ab ihrer Zuweisung in derselben Datei. Grenzen (T42 der Prüfung
    zu D4.2N): ein Name trägt den zuletzt gelesenen Text – wird er danach anders gesetzt (os.getenv, Funktion), gilt weiter der
    alte; Gültigkeitsbereiche (local in einer Funktion) kennt die Erkennung nicht; Text nur einzeilig."""
    namen, aus = {}, []
    for nr, z in enumerate((text or "").splitlines(), 1):
        if z.lstrip().startswith("--"):
            continue
        m = RE_ZUWEISUNG.match(z)
        if m:
            namen[m.group(1)] = _text_wert(m.group(2))
            continue
        b = RE_BIND_IRGENDWO.search(z)
        if b:
            ausdruck = _erstes_argument(z, b.end())
            aus.append((nr, _ausdruck_wert(ausdruck, namen) if ausdruck is not None else None, z))
    return aus


def tasten_schluessel(kombi):
    """«SUPER + SHIFT + Q» → (frozenset der Modifikatoren, Taste), ohne Gross-/Kleinschreibung, Aliase vereinheitlicht (K22);
    None ohne Taste."""
    teile = [t.strip() for t in kombi.split("+") if t.strip()]
    if not teile:
        return None
    return frozenset(ALIASE.get(t.upper(), t.upper()) for t in teile[:-1]), teile[-1].upper()


def nutzer_tasten_und_offene(text):
    """D4.2 (4.3): die Tasten, die die Konfiguration des Nutzers schon belegt – {Schlüssel: "Datei:Zeile"} – aus aktiven
    Zeilen mit hl.bind( in hyprland.lua und in den Dateien, die sie direkt mit require lädt (ohne die Teile von Alpe,
    alpe.*), dazu die Bindungen, deren Taste nicht bestimmbar ist (K21: ["Datei:Zeile – Zeile"]). Gelesen werden Texte und
    Namen mit festem Text samt Verkettung (K20). Grenzen (T35): nur eine Stufe require tief; Tasten aus Schleifenvariablen,
    Funktionsaufrufen oder weiter verschachtelten Dateien sind «nicht bestimmbar» bzw. nicht gesehen."""
    belegt, offen = {}, []

    def lesen(pfad, inhalt_text):
        for nr, kombi, z in bindungen(inhalt_text):
            wo = "%s:%d" % (zeige(pfad), nr)
            k = tasten_schluessel(kombi) if kombi is not None else None
            if k is None:
                offen.append("%s – %s" % (wo, z.strip()))
            elif k not in belegt:
                belegt[k] = wo
    lesen(LUA, text or "")
    for _nr, modul, _z in requires(text):
        if modul.startswith("alpe."):
            continue
        p = os.path.join(HYPR, modul.replace(".", "/") + ".lua")
        t = lies(p)
        if t:
            lesen(p, t)
    return belegt, offen


def nutzer_tasten(text):
    return nutzer_tasten_und_offene(text)[0]


def _fundstelle_schluessel(paar):
    """Teil 3.3: Sortierschlüssel für (Kombination, «Datei:Zeile») – Datei, dann Zeilennummer als Zahl."""
    datei, _, nr = paar[1].rpartition(":")
    return (datei, int(nr) if nr.isdigit() else 0, paar[0])


def belegte_alpe_tasten(vorlage_binds, belegt):
    """[(Kombination wie in der Vorlage, Fundstelle beim Nutzer)] – die Tasten von Alpe, die der Nutzer schon belegt."""
    aus = []
    for _nr, kombi, _z in bindungen(vorlage_binds):
        k = tasten_schluessel(kombi) if kombi is not None else None
        if k and k in belegt:
            aus.append((kombi, belegt[k]))
    return aus


def terminal():
    """P2: $TERMINAL, wenn gesetzt und im PATH; sonst das erste vorhandene von kitty, ghostty, alacritty; sonst None."""
    t = os.environ.get("TERMINAL", "").strip()
    if t and shutil.which(t.split()[0]):
        return t
    return next((n for n in TERMINALS if shutil.which(n)), None)


def inhalt(name, vorlage_name, ordner, term, belegt=None):
    """Der geplante Inhalt einer Datei unter hypr/alpe/ (Text) oder None, wenn die Vorlage fehlt. BELEGT (D4.2): die Tasten
    des Nutzers – deren Bindungen stehen in binds.lua auskommentiert mit Marke (H3 entschieden: Hyprland führt mehrere
    Bindungen einer Taste alle aus)."""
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
    if name == "binds" and belegt:
        neu = []
        for z in text.split("\n"):
            b = bindungen(z)                              # die Vorlage schreibt jede Taste als Text in einer Zeile
            k = tasten_schluessel(b[0][1]) if b and b[0][1] is not None else None
            neu.append("%s: belegt in %s – %s" % (MARKE, belegt[k], z) if k in belegt else z)
        text = "\n".join(neu)
    return kopf + text


def umzug_auskunft(was):
    """Rückgabewert und Ausgabe von «umzug.py --auskunft WAS» (nur lesend); (None, "") ohne Werkzeug."""
    if not os.path.isfile(UMZUG):
        return None, ""
    try:
        p = subprocess.run([sys.executable, "-I", UMZUG, "--auskunft", was], capture_output=True, text=True, timeout=60,
                           stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        return 3, ""                                       # T38 der Prüfung zu D4.2: gescheitert heisst «nicht lesbar»
    return p.returncode, p.stdout.strip()


def umzug_generation():
    """T27, K17 der Prüfung zu D4.1: Stand der jüngsten Generation des Umzugs, wenn sie nicht zurückgenommen ist – (Status,
    Quelle, Satz von --offen bei nicht abgeschlossenem Umzug, T43) – über «umzug.py --auskunft umgezogen» (dieselbe Zählung
    der Generationen wie im Umzug, keine eigene Kopie); sonst None. Ist der Stand nicht lesbar (Rückgabewert 3), gilt
    vorsichtig «Umzug läuft» mit Status «unlesbar»."""
    rc, aus = umzug_auskunft("umgezogen")
    if rc == 0 and aus:
        teile = aus.split(None, 2)
        return teile[0], (teile[1] if len(teile) > 1 else "1.0"), (teile[2] if len(teile) > 2 else "")
    if rc not in (0, 1, None):
        return "unlesbar", "?", ""
    return None


_SCHUTZ = None                                             # umzug.py als Modul, einmal je Prozess (in_sicherung)


def in_sicherung():
    """Nachtlauf vom 11.12.2026, Teil 3 (A2), nur lesend: liegt ~/.config/hypr, hypr/alpe, hyprland.lua oder der Ordner des
    Protokolls (~/.config/alpe) – Verweise aufgelöst – in einer Sicherung? Etwa ~/.config als Verweis auf
    ~/.config.vor-phase-a, ~/.config/alpe als Verweis in .alpe-backups/ oder XDG_CONFIG_HOME auf eine Sicherung. Die
    Schutzliste ist die eine aus tools/umzug.py (SCHUTZ_NAMEN, ist_geschuetzt; Punkt 2.2 vom 04.12.2026: an einer Stelle),
    als Modul geladen; lässt sie sich nicht laden, gilt das als Halt. Text des Grunds oder None.
    Auflage C2 der Prüfung zu A2: je Prozess einmal geladen (_SCHUTZ), ohne Bytecode neben das Werkzeug zu schreiben
    (sys.dont_write_bytecode während des Ladens) – sonst entstünde etwa bei «get.sh --aus-quelle» tools/__pycache__."""
    global _SCHUTZ
    if _SCHUTZ is None:
        vorher = sys.dont_write_bytecode
        sys.dont_write_bytecode = True
        try:
            spec = importlib.util.spec_from_file_location("alpe_umzug_schutzliste", os.path.join(HIER, "umzug.py"))
            modul = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(modul)
            _SCHUTZ = modul
        except Exception as fehler:                        # ohne Schutzliste nichts schreiben
            return "die Schutzliste (tools/umzug.py) ist nicht lesbar (%s)" % fehler
        finally:
            sys.dont_write_bytecode = vorher
    schutz = _SCHUTZ
    heim = os.path.realpath(HOME)
    for p in (HYPR, ZIEL, LUA, os.path.dirname(PROTOKOLL)):
        r = os.path.realpath(p)
        r_rel = os.path.relpath(r, heim) if (r + os.sep).startswith(heim + os.sep) else r
        if schutz.ist_geschuetzt(p) or schutz.ist_geschuetzt(r_rel):
            return "%s liegt in einer Sicherung (%s)" % (zeige(p), zeige(r))
    return None


def verweis_auf_weg():
    """C1: ein Verweis auf dem Weg (hypr, hypr/alpe, hyprland.lua) oder ein Ziel ausserhalb von ~/.config/hypr. A2: oder
    einer dieser Orte bzw. der Ordner des Protokolls liegt aufgelöst in einer Sicherung (in_sicherung)."""
    gesichert = in_sicherung()
    if gesichert:
        return gesichert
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
    try:
        (lies_bytes(LUA) or b"").decode("utf-8")
    except UnicodeDecodeError as fehler:
        # K25 der Prüfung zu D4.3: die Zeilen würden in eine Datei eingefügt, die nicht als Text lesbar ist
        return ("hielte an – ~/.config/hypr/hyprland.lua ist kein gültiges UTF-8 (Byte %d); dort fügt «alpe einrichten» "
                "nichts ein." % fehler.start)
    text = lies(LUA) or ""
    gen = umzug_generation()
    # alpe-namen-ausnahme: umzug-ende – Umzug von 1.0 bzw. von DMS, Zeilen von «dms setup»
    if gen:
        status, quelle, satz = gen
        von = "von DMS" if quelle == "dms" else "von Alpe 1.0"
        if status == "fertig":
            return ("nichts zu tun – nach dem Umzug %s liegen die Dateien unter ~/.config/hypr/alpe schon, eingebunden vom "
                    "Umzug." % von)
        if quelle == "?":
            return ("nichts angelegt – der Stand des Umzugs ist nicht lesbar; zuerst «alpe umzug --offen» und «alpe doctor» "
                    "ansehen.")
        # T39 der Prüfung zu D4.2, T43 zu D4.2N: der Satz des Umzugs (Schritt und Stand wie «alpe umzug --offen»)
        if satz:
            return ("nichts angelegt – %s; zuerst «alpe umzug» zu Ende bringen (er legt die Dateien unter ~/.config/hypr/alpe "
                    "an)." % satz)
        stand = {"laeuft": "läuft", "wartet": "wartet", "fehler": "angehalten"}.get(status, status)
        return ("nichts angelegt – ein Umzug %s ist nicht abgeschlossen (Stand: %s); zuerst «alpe umzug» zu Ende bringen "
                "(er legt die Dateien unter ~/.config/hypr/alpe an)." % (von, stand))
    rc_art, art = umzug_auskunft("art")
    dms_zeilen = [r for r in requires(text) if r[1].startswith("dms.") or r[1] == "dms"]
    if rc_art == 0 and art == "1.0":
        return ("nichts zu tun – Alpe 1.0 ist eingerichtet und noch nicht umgezogen; der Weg ist «alpe umzug» (er zieht die "
                "Dateien unter ~/.config/hypr mit um).")
    if dms_zeilen and art == "dms":
        return ("nichts zu tun – DMS ist mit «dms setup» eingerichtet (require(\"dms.…\") in hyprland.lua); die Einstellungen "
                "von DMS übernimmt auf Wunsch «alpe umzug --von-dms» (Frage H5, bis zum Entscheid: nichts anlegen).")
    if dms_zeilen:
        # K18 der Prüfung zu D4.1: Zeilen von «dms setup», aber keine Spuren (die Art ist nicht 1.0 und nicht dms, oder
        # nicht zu bestimmen) – weder «alpe umzug» noch «--von-dms» helfen dort
        return ("nichts angelegt – Zeilen von «dms setup» in hyprland.lua gefunden (require(\"dms.…\")), aber weder Alpe 1.0 "
                "noch eine Einrichtung von DMS erkannt; diese Zeilen zuerst von Hand prüfen (Frage H5).")
    # alpe-namen-ausnahme: umzug-ende
    return None


def erste_bindung(zeilen):
    """T29: Index der ersten hl.bind-Zeile oder des ersten require auf eine Datei des Nutzers mit Bindungen (sonst None).
    Grenzen (T35 der Prüfung zu D4.1): nur Zeilen ohne Einrückung mit hl.bind( (auch «local x = hl.bind(…)», K20) – eine
    eingerückte Bindung steht in einem Block (Schleife, Funktion), davor eingefügt stünde die Zeile im Block –, und nur eine
    Stufe require tief. Folge (T41 der Prüfung zu D4.2N): steht die erste Bindung einer Datei nur in einem Block, findet die
    Funktion keine, und binds/binds-user kommen ans Ende – hinter die Bindungen im Block; für 4.3 ohne Folge (belegte Tasten
    stehen in binds.lua auskommentiert, nicht bestimmbare werden genannt). Lua verlangt keine Einrückung; ein nicht
    eingerückter Block mit Bindung zählt hier wie eine Zeile mit Bindung."""
    for i, z in enumerate(zeilen):
        s = z.strip()
        if not s or s.startswith("--"):
            continue
        if not z[:1].isspace() and RE_BIND_IRGENDWO.search(z):
            return i
        for m in RE_REQUIRE.finditer(z):
            modul = m.group(1)
            if modul.startswith("alpe.") or modul.startswith("alpe/"):
                continue
            datei = os.path.join(HYPR, modul.replace(".", "/") + ".lua")
            if bindungen(lies(datei)):
                return i
    return None


def startblock_ende(zeilen):
    for i, z in enumerate(zeilen):
        if z.strip() in ("-- ALPE_STARTUP_END",) or z.strip().endswith("_STARTUP_END"):
            return i + 1
    return 0


def zeilen_mit_ende(text):
    """Die Zeilen von TEXT samt ihren Enden, getrennt nur an «\\n» (T47 der Prüfung zu D4.3N, T50 zu D4.4)."""
    return [z for z in re.split(r"(?<=\n)", text) if z]


def plan_zeilen(text):
    """P6: die einzufügenden Zeilen mit ihrem Platz – [(Modul, Zeile, Platzangabe)]; schon aktiv geladene Module fehlen.
    Die Zeilennummern zählen wie neuer_text() (T50 der Prüfung zu D4.4)."""
    zeilen = [z.rstrip("\r\n") for z in zeilen_mit_ende(text)]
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


def neuer_text(text, plan, auskommentieren=()):
    """P6: TEXT mit den Zeilen des PLANS – OBEN nach dem Startblock bzw. am Anfang, VOR_BINDUNG vor der ersten Bindung des
    Nutzers (sonst am Ende), der Rest am Ende. K25 der Prüfung zu D4.3: die Zeilen des Nutzers bleiben samt ihren Enden, wie
    sie sind; die eigenen Zeilen bekommen das Zeilenende der Datei (CRLF, wenn eine Zeile es hat, sonst LF). Nur wenn am Ende
    eingefügt wird und die letzte Zeile kein Ende hat, bekommt sie eines (der Rückweg stellt die Datei, solange sie seit dem
    Einrichten unverändert ist, aus der Sicherung bytegleich her). T47 der Prüfung zu D4.3N: getrennt wird nur an «\\n» –
    str.splitlines() trennte auch an \\x0b, \\x0c, \\x1c–\\x1e, \\x85, U+2028/U+2029 und einem einzelnen \\r, die eigene Zeile
    könnte so mitten in eine Zeile des Nutzers rutschen."""
    zeilen = zeilen_mit_ende(text)
    ende = "\r\n" if any(z.endswith("\r\n") for z in zeilen) else "\n"
    nackt = [z.rstrip("\r\n") for z in zeilen]
    oben = startblock_ende(nackt)
    bindung = erste_bindung(nackt)
    for i in auskommentieren:                              # D4.6 (H4 (b)): Bindungen der Beispieldatei mit Marke aus
        zeilen[i] = auskommentiert(zeilen[i])
    einfuegen = {}
    for modul, zeile, _platz in plan:
        if modul in OBEN:
            i = oben
        elif modul in VOR_BINDUNG:
            i = bindung if bindung is not None else len(zeilen)
        else:
            i = len(zeilen)
        einfuegen.setdefault(i, []).append(zeile + ende)
    if einfuegen.get(len(zeilen)) and zeilen and not zeilen[-1].endswith(("\n", "\r")):
        zeilen[-1] += ende
    aus = []
    for i in range(len(zeilen) + 1):
        aus += einfuegen.get(i, [])
        if i < len(zeilen):
            aus.append(zeilen[i])
    return "".join(aus)


# --- D4.6: Beispieldatei von Hyprland (H4 (b)) ----------------------------------------------------------------------------
# Fortsetzung des Nachtlaufs vom 09.12.2026, Entscheid 2: Ist hyprland.lua byteweise gleich der Beispieldatei, die das
# installierte Hyprland mitliefert, kommentiert «alpe einrichten» deren Bindungen mit Marke aus (nach derselben Rückfrage,
# mit Sicherung und Rückweg); weicht die Datei ab, gewinnen weiter die Tasten des Nutzers. Ort der Beispieldatei belegt an der
# Dateiliste des Pakets (pacman -Ql hyprland 0.57.2: /usr/share/hypr/hyprland.lua); ALPE_HYPR_WURZEL ist die Paketwurzel,
# ohne sie die des Umzugs (ALPE_UMZUG_WURZEL, ein Testhaken), sonst «/» – so lesen Tests nie die Datei des Rechners.
WURZEL_HYPR = (os.environ.get("ALPE_HYPR_WURZEL") or os.environ.get("ALPE_UMZUG_WURZEL")
               or (None if os.environ.get("ALPE_HYPR_NUR_TEMP") else "/"))   # Vorschlag zu Frage 3: Tests nie «/»
BEISPIEL_PFADE = ("usr/share/hypr/hyprland.lua",)
MARKE_AUS = "-- alpe-einrichten-aus: "
RE_AUS_B = re.compile(rb"^([ \t]*)" + re.escape(MARKE_AUS.encode("utf-8")) + rb"(.*)$", re.S)


def beispiel_des_pakets(text_b):
    """Der Pfad der Beispieldatei des Pakets, wenn TEXT_B (die Bytes von hyprland.lua) ihr byteweise gleicht, sonst None."""
    if not text_b or WURZEL_HYPR is None:
        return None
    for rel in BEISPIEL_PFADE:
        p = os.path.join(WURZEL_HYPR, rel)
        if lies_bytes(p) == text_b:
            return p
    return None


def bindungs_zeilen(text):
    """Die Indizes (wie zeilen_mit_ende) der aktiven Zeilen mit hl.bind( – auch eingerückte in einer Schleife und
    «local x = hl.bind(…)»; in der Beispieldatei sind das alle ihre Bindungen."""
    aus = []
    for i, z in enumerate(zeilen_mit_ende(text)):
        nackt = z.rstrip("\r\n")
        if not nackt.lstrip().startswith("--") and RE_BIND_IRGENDWO.search(nackt):
            aus.append(i)
    return aus


RE_LOCAL_BIND = re.compile(r"^\s*local\s+([A-Za-z_]\w*)\s*=\s*hl\.bind\s*\(")
# Teil 3.3 (K32, Grenze 1): Zuweisung ohne «local», auch an ein Feld («t.x = hl.bind(…)»)
RE_ZUWEISUNG_BIND = re.compile(r"^\s*([A-Za-z_][\w.]*)\s*=\s*hl\.bind\s*\(")
RE_TEXTE = re.compile(r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'|\[\[.*?\]\]')


def _klammern_zu(zeile):
    """Schliesst die Zeile ihre runden Klammern selbst (Texte und ein Kommentar am Ende zählen nicht)?"""
    ohne = RE_TEXTE.sub('""', zeile)
    ohne = ohne.split("--", 1)[0]
    return ohne.count("(") == ohne.count(")")


def beispiel_nicht_auskommentierbar(text):
    """K32 der Prüfung zu D4.6: der Grund, warum die Bindungen der Beispieldatei nicht sicher einzeln auskommentiert werden
    können, sonst None – (1) eine Bindung schliesst ihre Klammern nicht in derselben Zeile (mehrzeiliger Aufruf, etwa
    «hl.bind(…, function()» … «end)»): das Auskommentieren liesse ungültiges Lua zurück; (2) ein Name aus
    «local NAME = hl.bind(…)» wird in einer anderen aktiven Zeile benutzt: er wäre danach nil. Für 0.57.2 trifft keins zu
    (30 einzeilige Bindungen, closeWindowBind nur in einem Kommentar)."""
    alle = zeilen_mit_ende(text)
    nackt = [z.rstrip("\r\n") for z in alle]
    idx = bindungs_zeilen(text)
    for i in idx:
        if not _klammern_zu(nackt[i]):
            return "Zeile %d schliesst ihren Aufruf nicht in derselben Zeile" % (i + 1)
    # Teil 3.3 des Nachtlaufs vom 10.12.2026 – die drei Grenzen von K32 (T64 der Prüfung zu 49b18ae) jetzt im Code: (3) ein
    # Blockkommentar «--[[» bzw. «--[=[» in einer Bindungszeile (nach dem Auskommentieren würden die folgenden Zeilen
    # aktiv); (4) eine Zeile, die mit einem Methodenaufruf oder einer Fortsetzung beginnt («:», «.», etwa
    # «:set_enabled(false)») direkt nach einer Bindung; (5) eine Zuweisung ohne «local» («x = hl.bind(…)», «t.x = …»),
    # deren Name eine andere aktive Zeile benutzt – wie (2)
    for i in idx:
        if re.search(r"--\[=*\[", RE_TEXTE.sub('""', nackt[i])):
            return "Zeile %d öffnet einen Blockkommentar («--[[»)" % (i + 1)
        for j in range(i + 1, len(nackt)):
            folge = nackt[j].strip()
            if not folge:
                continue
            if folge[0] in ":.":
                return "Zeile %d setzt die Bindung aus Zeile %d fort («%s»)" % (j + 1, i + 1, folge[:30])
            break
    for i in idx:
        m = RE_LOCAL_BIND.match(nackt[i]) or RE_ZUWEISUNG_BIND.match(nackt[i])
        if not m:
            continue
        name = re.compile(r"(?<![\w.])%s(?!\w)" % re.escape(m.group(1)))
        for j, z in enumerate(nackt):
            if j == i or z.lstrip().startswith("--"):
                continue
            if name.search(RE_TEXTE.sub('""', z).split("--", 1)[0]):
                return "Zeile %d benutzt «%s» aus Zeile %d (… = hl.bind)" % (j + 1, m.group(1), i + 1)
    return None


def beispiel_im_plan(text_b):
    """(Pfad der Beispieldatei oder None, Grund oder None): ausgelegt wird nur, wenn sie gleich ist und kein Grund dagegen
    spricht (K32) – sonst gilt (a), die Tasten des Nutzers gewinnen."""
    pfad = beispiel_des_pakets(text_b)
    if not pfad:
        return None, None
    grund = beispiel_nicht_auskommentierbar(text_b.decode("utf-8", "replace"))
    return (None, grund) if grund else (pfad, None)


def auskommentiert(zeile):
    """Die Zeile (samt Ende) mit der Marke MARKE_AUS hinter der Einrückung – der Rückweg nimmt genau diese Marke weg."""
    nackt = zeile.rstrip("\r\n")
    rest = nackt.lstrip(" \t")
    return nackt[:len(nackt) - len(rest)] + MARKE_AUS + rest + zeile[len(nackt):]


def wieder_aktiv(zeile_b):
    """Rückweg (Bytes, samt Ende): eine mit MARKE_AUS auskommentierte Zeile wieder wie vorher, jede andere unverändert."""
    m = RE_AUS_B.match(zeile_b)
    return m.group(1) + m.group(2) if m else zeile_b


def belegt_im_plan(text_b):
    """Die belegten Tasten, gegen die binds.lua geplant wird: bei der unveränderten Beispieldatei keine (ihre Bindungen
    werden auskommentiert, die Tasten von Alpe gelten), sonst die des Nutzers (D4.2)."""
    if beispiel_im_plan(text_b)[0]:
        return {}
    return nutzer_tasten(text_b.decode("utf-8", "replace"))


def leerer_teil(pfad):
    """D4.6 (H7 (b), Entscheid 3): eine gewöhnliche Datei mit 0 Byte (kein Verweis) – etwa von der Reparatur der Shell –
    gilt als fehlend und wird gefüllt; der Rückweg leert sie wieder."""
    try:
        st = os.lstat(pfad)
    except OSError:
        return False
    return stat.S_ISREG(st.st_mode) and st.st_size == 0


# --- Anlegen und Rückweg (D4.3; Punkt 2.2 vom 04.12.2026) ---------------------------------------------------------------

PROTOKOLL = os.path.join(KONF, "alpe", "hypr-einrichten.json")
_abbruch = {"n": 0}


def abbruchstelle(wo):
    """Testhaken: mit ALPE_HYPR_ABBRUCH=N endet der Prozess an der N-ten Stelle hart (nur mit ALPE_HYPR_NUR_TEMP und einem
    HOME unter dem Temp-Ordner – eine liegengebliebene Variable bricht nie einen echten Lauf ab)."""
    _abbruch["n"] += 1
    ziel = os.environ.get("ALPE_HYPR_ABBRUCH", "")
    if ziel.isdigit() and int(ziel) == _abbruch["n"] and os.environ.get("ALPE_HYPR_NUR_TEMP") and heim_im_temp():
        print("ABBRUCH (erzwungen) an Stelle %d: %s" % (_abbruch["n"], wo))
        sys.stdout.flush()
        os._exit(99)


def sha256(daten):
    return hashlib.sha256(daten).hexdigest()


def lies_bytes(pfad):
    try:
        with open(pfad, "rb") as handle:
            return handle.read()
    except OSError:
        return None


def neue_rechte():
    """K24 der Prüfung zu D4.3: die Rechte einer neuen Datei wie bei open() – 0666 ohne die umask (meist 0644)."""
    alt = os.umask(0)
    os.umask(alt)
    return 0o666 & ~alt


def rechte_von(pfad):
    """Die Rechte einer vorhandenen Datei (ohne Verweise zu folgen), sonst die einer neuen."""
    try:
        st = os.lstat(pfad)
    except OSError:
        return neue_rechte()
    return stat.S_IMODE(st.st_mode) if stat.S_ISREG(st.st_mode) else neue_rechte()


def _temp_im_ordner(pfad, daten, rechte):
    """Temp-Datei im Zielordner; mkstemp legt sie mit 0600 an – K24: vor dem Schreiben auf RECHTE gesetzt."""
    ordner = os.path.dirname(pfad)
    fd, tmp = tempfile.mkstemp(prefix="." + os.path.basename(pfad) + ".", suffix=".neu", dir=ordner)
    os.fchmod(fd, rechte)
    with os.fdopen(fd, "wb") as handle:
        handle.write(daten)
        handle.flush()
        os.fsync(handle.fileno())
    return tmp


def schreibe_atomar(pfad, daten):
    """Über eine Temp-Datei im Zielordner und Umbenennen (ersetzt eine vorhandene Datei; deren Rechte bleiben, K24)."""
    tmp = _temp_im_ordner(pfad, daten, rechte_von(pfad))
    os.replace(tmp, pfad)


def lege_exklusiv_an(pfad, daten, rechte=None):
    """Über eine Temp-Datei und einen harten Verweis: legt PFAD nur an, wenn es ihn nicht gibt (True), sonst False. RECHTE:
    die der neuen Datei (sonst wie bei open(), K24)."""
    tmp = _temp_im_ordner(pfad, daten, neue_rechte() if rechte is None else rechte)
    try:
        os.link(tmp, pfad)
        return True
    except FileExistsError:
        return False
    finally:
        os.unlink(tmp)


def reste_entfernen():
    """Eigene Temp-Dateien eines Abbruchs (.<Name>.<zufällig>.neu) unter hypr, hypr/alpe und ~/.config/alpe – nur zu den
    Namen dieses Werkzeugs."""
    namen = {n + ".lua" for n, _v in DATEIEN} | {"hyprland.lua", "hypr-einrichten.json"}
    for ordner in (HYPR, ZIEL, os.path.dirname(PROTOKOLL)):
        if not os.path.isdir(ordner) or os.path.islink(ordner):
            continue
        for n in os.listdir(ordner):
            m = re.match(r"^\.(.+)\.[A-Za-z0-9_]+\.neu$", n)
            if m and (m.group(1) in namen or m.group(1).startswith("hyprland.lua.vor-alpe-einrichten-")):
                os.unlink(os.path.join(ordner, n))


def lies_protokoll():
    text = lies(PROTOKOLL)
    if text is None:
        return None
    return json.loads(text)


def schreibe_protokoll(p):
    os.makedirs(os.path.dirname(PROTOKOLL), exist_ok=True)
    schreibe_atomar(PROTOKOLL, (json.dumps(p, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))


def ist_sicherung(rel):
    teile = rel.split(os.sep)
    # alpe-namen-ausnahme: umzug-ende – Sicherungsordner von 1.0 (wie SICHERUNGEN in tools/entfernen.sh)
    return any(t in (".dms-backups", ".alpe-backups") or ".vor-" in t for t in teile)
    # alpe-namen-ausnahme: umzug-ende


def noch_geladen(modul, ohne=frozenset()):
    """P3/T28: lädt eine aktive Zeile irgendeiner Datei unter ~/.config/hypr (ohne Sicherungen) das Modul alpe.MODUL? Zeilen
    in OHNE (die eigenen mit Marke, die der Rückweg entfernt) zählen nur in hyprland.lua nicht (T44 der Prüfung zu D4.3: eine
    solche Zeile, die der Nutzer in eine eigene Datei übernommen hat, lädt dort weiter). Gibt die Dateien zurück."""
    if not os.path.isdir(HYPR):
        return []
    funde = []
    for ort, ordner, dateien in os.walk(HYPR):
        ordner[:] = [o for o in ordner if not ist_sicherung(o)]
        for n in dateien:
            p = os.path.join(ort, n)
            if ist_sicherung(os.path.relpath(p, HYPR)) or not n.endswith((".lua", ".conf")):
                continue
            weg = ohne if os.path.abspath(p) == os.path.abspath(LUA) else frozenset()
            text = "\n".join(z for z in (lies(p) or "").splitlines() if z.strip() not in weg)
            if any(r[1] == "alpe." + modul for r in requires(text)):
                funde.append(zeige(p))
    return funde


def keine_konfiguration():
    """H9: weder hyprland.lua noch hyprland.conf (und kein Verweis auf dem Weg) – Hyprland lief noch nie."""
    return not verweis_auf_weg() and not os.path.lexists(LUA) and not os.path.lexists(CONF)


AUSKUNFT_NICHTS = 7       # K29 der Prüfung zu b67fc63: «nichts zu tun» – nicht 1, das hiesse auch ein Absturz von Python
AUSKUNFT_FEHLER = 6       # K29: Fehler (Protokoll nicht lesbar, Vorlagen fehlen, Ausnahme) – «alpe einrichten» macht 1 daraus
RC_TEMP_SPERRE = 8        # Teil 3.3 (Vorschlag der Prüfung zu 159cd9f): Temp-Sperre der Tests, nicht 2 wie «angehalten»


def auskunft_offen():
    """D4.5 (T46), K29: ohne zu schreiben – 0 das Anlegen schriebe etwas (oder ein angefangener Lauf steht an),
    AUSKUNFT_NICHTS (7) nichts zu tun, 2 angehalten (Grund in der Ausgabe), 4 keine Konfiguration von Hyprland,
    AUSKUNFT_FEHLER (6) Fehler. Jeder andere Wert (etwa 1 nach einem Absturz beim Laden) gilt dem Aufrufer als Fehler.
    Für «alpe einrichten» ohne Terminal."""
    try:
        p = lies_protokoll()
    except ValueError:
        print("Protokoll %s nicht lesbar" % zeige(PROTOKOLL))
        return AUSKUNFT_FEHLER
    if p and p.get("status") == "laeuft":
        print("ein angefangener Lauf steht an (%s)" % zeige(PROTOKOLL))
        return 0
    if p and p.get("status") == "fertig":
        return AUSKUNFT_NICHTS
    grund = nicht_anlegen()
    if grund:
        print(grund)
        if grund.startswith("nichts zu tun"):
            return AUSKUNFT_NICHTS
        return 4 if keine_konfiguration() else 2
    ordner = vorlagen_ordner()
    if ordner is None:
        print("Vorlagen nicht gefunden")
        return AUSKUNFT_FEHLER
    plan = plan_anlegen(ordner)
    return 0 if plan["dateien"] or plan["zeilen"] or plan["aus"] else AUSKUNFT_NICHTS


def plan_anlegen(ordner):
    """Der Plan eines neuen Laufs: Dateien (Name, Inhalt, sha256), Zeilen, Sicherung, Stand von hyprland.lua vorher."""
    term = terminal()
    text_b = lies_bytes(LUA) or b""
    text = text_b.decode("utf-8", "replace")
    belegt = belegt_im_plan(text_b)
    dateien = []
    for name, vorlage_name in DATEIEN:
        pfad = os.path.join(ZIEL, name + ".lua")
        leer = leerer_teil(pfad)
        if os.path.lexists(pfad) and not leer:
            continue                                       # gibt es schon – bleibt; leer (H7 (b)): wird gefüllt
        geplant = inhalt(name, vorlage_name, ordner, term, belegt)
        if geplant is not None:
            daten = geplant.encode("utf-8")
            dateien.append({"name": name, "inhalt": geplant, "sha256": sha256(daten), "status": "geplant",
                            "vorher_leer": leer})
    zeilen = [{"modul": m, "zeile": z, "platz": p, "status": "geplant"} for m, z, p in plan_zeilen(text)]
    beispiel = beispiel_im_plan(text_b)[0]
    alle = zeilen_mit_ende(text)
    aus = [{"index": i, "zeile": alle[i].rstrip("\r\n")} for i in bindungs_zeilen(text)] if beispiel else []
    return {"format": 1, "status": "laeuft", "begonnen": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "ziel_neu": not os.path.lexists(ZIEL), "dateien": dateien, "zeilen": zeilen,
            "beispiel": beispiel, "aus": aus, "aus_status": "geplant" if aus else None,
            "lua_vorher": sha256(text_b), "lua_nachher": None,
            "sicherung": ("hyprland.lua.vor-alpe-einrichten-%s" % time.strftime("%Y%m%d-%H%M%S"))
                         if zeilen or aus else None}


def frage(text):
    print("%s [j/N] " % text, end="")
    sys.stdout.flush()
    try:
        return sys.stdin.readline().strip().lower() in ("j", "ja", "y")
    except KeyboardInterrupt:                              # Ctrl+C bei der Frage: wie «n», vor jedem Schreiben
        print()
        return False


def anlegen():
    """D4.3: nur an einem Terminal und nach Rückfrage; Protokoll vor dem Schreiben, dann die Dateien (exklusiv), dann die
    Sicherung von hyprland.lua (exklusiv), dann die Zeilen (P3); ein Abbruch an jeder Stelle setzt beim nächsten Aufruf
    fort (nur an einem Terminal, T46). Rückgabewerte: 0 eingerichtet bzw. nichts zu tun, 3 am Terminal abgelehnt, 4 keine
    Konfiguration von Hyprland (H9: Hyprland einmal starten), 5 angehalten bzw. ohne Terminal nichts geschrieben (Grund in
    der Ausgabe), 1 Fehler (Vorlagen fehlen, Absturz) – D4.5, K28 der Prüfung zu D4.5N."""
    try:
        p = lies_protokoll()
    except ValueError:
        # Frage 1 der Prüfung zu b67fc63: ein Fehler (1), kein Halt mit nächstem Schritt
        print("Hyprland einrichten: FEHLER – Protokoll %s nicht lesbar; nichts geschrieben. Die Datei von Hand ansehen."
              % zeige(PROTOKOLL))
        return 1
    if p and p.get("status") == "fertig":
        print("Hyprland einrichten: schon eingerichtet (%s) – nichts zu tun." % zeige(PROTOKOLL))
        return 0
    if p and p.get("status") == "laeuft":
        # T46 der Prüfung zu D4.3 (D4.5): ein angefangener Lauf setzt ohne Rückfrage fort – darum nie ohne Terminal
        if not sys.stdin.isatty():
            print("Hyprland einrichten: ein angefangener Lauf (%s) wird nur an einem Terminal fortgesetzt – nichts "
                  "geschrieben." % zeige(PROTOKOLL))
            return 5
        # T45 der Prüfung zu D4.3: nicht_anlegen() ganz zu wiederholen hiesse, die eigenen Dateien des angefangenen Laufs als
        # «nach Umzug» zu lesen; geprüft wird darum nur, was dazwischen neu sein kann – ein begonnener Umzug (er schreibt
        # dieselben Dateien) – und weiter unten die Verweise (C1) und der Stand von hyprland.lua
        if umzug_generation():
            print("Hyprland einrichten: angehalten – seit dem Beginn dieses Laufs ist ein Umzug da («alpe umzug --offen»); "
                  "nichts weiter geschrieben. Zurücknehmen mit «%s --zurueck»." % os.path.basename(__file__))
            return 5
        print("Hyprland einrichten: ein angefangener Lauf wird fortgesetzt (%s)." % zeige(PROTOKOLL))
    else:
        grund = nicht_anlegen()
        if grund:
            print("Hyprland einrichten: " + grund)
            if grund.startswith("nichts zu tun"):
                return 0
            return 4 if keine_konfiguration() else 5
        ordner = vorlagen_ordner()
        if ordner is None:
            print("Hyprland einrichten: Vorlagen nicht gefunden – nichts geschrieben.")
            return 1                                       # K28: ein Fehler (das Paket ist unvollständig), kein Halt
        probelauf()
        if not sys.stdin.isatty():
            print("Hyprland einrichten: kein Terminal – nichts geschrieben (am Terminal fragt «alpe einrichten» vorher).")
            return 5
        if not frage("Hyprland so für Alpe einrichten?"):
            print("Nichts geschrieben.")
            return 3                                       # D4.5: abgelehnt – «alpe einrichten» und get.sh nennen es offen
        p = plan_anlegen(ordner)
        schreibe_protokoll(p)
        abbruchstelle("nach dem Protokoll")
    v = verweis_auf_weg()
    if v:
        print("Hyprland einrichten: angehalten – %s; nichts weiter geschrieben." % v)
        return 5
    reste_entfernen()
    # 1. die Dateien unter hypr/alpe/ (P3: vor den Zeilen, die sie laden)
    if not os.path.isdir(ZIEL):
        os.makedirs(ZIEL)
        abbruchstelle("nach dem Ordner hypr/alpe")
    for d in p["dateien"]:
        if d["status"] != "geplant":
            continue
        pfad = os.path.join(ZIEL, d["name"] + ".lua")
        daten = d["inhalt"].encode("utf-8")
        if d.get("vorher_leer") and leerer_teil(pfad):
            # D4.6 (H7 (b)): ein leerer Teil (Reparatur der Shell) wird über Temp-Datei gefüllt, seine Rechte bleiben
            schreibe_atomar(pfad, daten)
            d["status"] = "angelegt"
            print("  gefüllt (war leer): %s" % zeige(pfad))
        elif lege_exklusiv_an(pfad, daten) or sha256(lies_bytes(pfad) or b"") == d["sha256"]:
            d["status"] = "angelegt"
            print("  %s %s" % ("gefüllt (war leer):" if d.get("vorher_leer") else "angelegt:", zeige(pfad)))
        else:
            d["status"] = "vorhanden"                     # entstand zwischen Planen und Anlegen – bleibt, nie überschrieben
            print("  %s gibt es inzwischen – bleibt, nicht überschrieben" % zeige(pfad))
        abbruchstelle("nach %s.lua" % d["name"])
        schreibe_protokoll(p)
        abbruchstelle("nach dem Protokoll zu %s.lua" % d["name"])
    # 2. die Zeilen in hyprland.lua, vorher gesichert; D4.6 (H4 (b)): dazu die Bindungen der Beispieldatei mit Marke aus
    geplant = [z for z in p["zeilen"] if z["status"] == "geplant"]
    aus_offen = p.get("aus_status") == "geplant"
    if geplant or aus_offen:
        jetzt_b = lies_bytes(LUA) or b""
        if p.get("lua_nachher") and sha256(jetzt_b) == p["lua_nachher"]:
            pass                                          # schon geschrieben (Abbruch danach)
        elif sha256(jetzt_b) == p["lua_vorher"]:
            sich = os.path.join(HYPR, p["sicherung"])
            if not lege_exklusiv_an(sich, jetzt_b, rechte_von(LUA)) and sha256(lies_bytes(sich) or b"") != p["lua_vorher"]:
                print("Hyprland einrichten: angehalten – %s gibt es schon mit anderem Inhalt; nichts eingefügt." % zeige(sich))
                return 5
            abbruchstelle("nach der Sicherung")
            neu = neuer_text(jetzt_b.decode("utf-8"), [(z["modul"], z["zeile"], z["platz"]) for z in geplant],
                             [a["index"] for a in p.get("aus") or []] if aus_offen else ()).encode("utf-8")
            p["lua_nachher"] = sha256(neu)
            schreibe_protokoll(p)
            abbruchstelle("vor dem Schreiben von hyprland.lua")
            schreibe_atomar(LUA, neu)
            abbruchstelle("nach dem Schreiben von hyprland.lua")
        else:
            # T45 der Prüfung zu D4.3: mit dem nächsten Schritt
            print("Hyprland einrichten: angehalten – %s hat sich seit dem Planen geändert; keine Zeile eingefügt. Weiter so: "
                  "«%s --zurueck» (bzw. «alpe entfernen») nimmt die Dateien unter %s zurück, danach plant ein neues «alpe "
                  "einrichten» mit dem neuen Stand." % (zeige(LUA), os.path.basename(__file__), zeige(ZIEL)))
            return 5
        for z in geplant:
            z["status"] = "eingefuegt"
            print("  eingefügt: %s – %s" % (z["zeile"], z["platz"]))
        if aus_offen:
            p["aus_status"] = "eingefuegt"
            for a in p["aus"]:
                print("  auskommentiert (Beispieldatei): Zeile %d: %s" % (a["index"] + 1, a["zeile"].strip()))
        print("  gesichert: %s" % zeige(os.path.join(HYPR, p["sicherung"])))
    p["status"] = "fertig"
    p["fertig"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    schreibe_protokoll(p)
    print("Hyprland eingerichtet. Hyprland lädt die Konfiguration selbst neu; Alpe startet beim nächsten Anmelden über "
          "hyprland-session.target (alpe.service). Zurück: «alpe entfernen» bzw. «%s --zurueck»."
          % os.path.basename(__file__))
    return 0


def zurueck(nur_zeigen):
    """D4.3 (P3, P4): erst die Zeilen mit der Marke aus hyprland.lua (ist die Datei seit dem Einrichten unverändert,
    bytegleich aus der Sicherung, K25), dann nur die Dateien, deren sha256 dem Protokoll entspricht – auch die eines
    abgebrochenen Laufs im Stand «geplant» (K23) – und die keine aktive Zeile unter ~/.config/hypr mehr lädt; die Sicherung
    bleibt. Die Rechte von hyprland.lua bleiben (K24). Fortsetzbar."""
    try:
        p = lies_protokoll()
    except ValueError:
        print("Hyprland einrichten, Rückweg: Protokoll %s nicht lesbar – nichts geändert." % zeige(PROTOKOLL))
        return 1
    kopf = "Hyprland einrichten, Rückweg%s" % (" – Probelauf (ändert nichts)" if nur_zeigen else "")
    if not p or p.get("status") == "zurueckgenommen":
        print("%s: nichts eingerichtet – nichts zurückzunehmen." % kopf)
        return 0
    v = verweis_auf_weg()
    if v:
        print("%s: angehalten – %s; nichts geändert." % (kopf, v))
        return 1
    print(kopf + ":")
    if not nur_zeigen:
        reste_entfernen()
    eigene = {z["zeile"] for z in p["zeilen"] if z["status"] in ("eingefuegt", "geplant")}
    aus_aktiv = p.get("aus_status") in ("eingefuegt", "geplant")      # D4.6 (H4 (b))
    text_b = lies_bytes(LUA)
    if text_b is not None and (eigene or aus_aktiv):
        # K25 der Prüfung zu D4.3: auf Bytes, je Zeile mit ihrem Ende – kein Neuschreiben der Zeilenenden, kein Abbruch an
        # ungültigem UTF-8
        zeilen = text_b.splitlines(keepends=True)
        weg = [z for z in zeilen if z.decode("utf-8", "replace").strip() in eigene]
        wieder = [z for z in zeilen if aus_aktiv and RE_AUS_B.match(z)]
        if weg or wieder:
            for z in weg:
                print("  %s Zeile: %s" % ("würde entfernen –" if nur_zeigen else "entfernt –",
                                          z.decode("utf-8", "replace").strip()))
            for z in wieder:
                m = RE_AUS_B.match(z)
                print("  %s Zeile der Beispieldatei: %s" % ("würde wieder einsetzen –" if nur_zeigen else "wieder eingesetzt –",
                                                           (m.group(1) + m.group(2)).decode("utf-8", "replace").strip()))
            sich_b = lies_bytes(os.path.join(HYPR, p["sicherung"])) if p.get("sicherung") else None
            if (p.get("lua_nachher") and sha256(text_b) == p["lua_nachher"] and sich_b is not None
                    and sha256(sich_b) == p["lua_vorher"]):
                neu = sich_b                              # seit dem Einrichten unverändert: bytegleich aus der Sicherung
                print("  %s %s wie vor dem Einrichten (aus der Sicherung, seither unverändert)"
                      % ("würde herstellen:" if nur_zeigen else "hergestellt:", zeige(LUA)))
            else:
                neu = b"".join(wieder_aktiv(z) if aus_aktiv else z
                               for z in zeilen if z.decode("utf-8", "replace").strip() not in eigene)
            if not nur_zeigen:
                schreibe_atomar(LUA, neu)
                abbruchstelle("nach den Zeilen")
    for d in p["dateien"]:
        if d["status"] not in ("angelegt", "geplant"):
            continue
        pfad = os.path.join(ZIEL, d["name"] + ".lua")
        if not os.path.lexists(pfad):
            continue
        if d.get("vorher_leer") and leerer_teil(pfad):
            # T62 der Prüfung zu D4.6: schon wieder leer (etwa nach einem Abbruch hinter dem Leeren) – kein «geändert»
            print("  bleibt leer (wie vor dem Einrichten): %s" % zeige(pfad))
            continue
        if os.path.islink(pfad) or sha256(lies_bytes(pfad) or b"") != d["sha256"]:
            # K23 der Prüfung zu D4.3: «geplant» heisst, ein Abbruch kam vor dem Protokoll – die Datei ist nur dann die
            # eigene, wenn sie genau den geplanten Inhalt hat (geplant wird nur, was es beim Planen nicht gab)
            print("  bleibt (%s): %s" % ("seit dem Anlegen geändert" if d["status"] == "angelegt"
                                         else "nicht die geplante Datei", zeige(pfad)))
            continue
        if d.get("vorher_leer"):
            # D4.6 (H7 (b)): war der Teil vorher leer (Reparatur der Shell), wird er wieder leer – nicht entfernt, eine Zeile
            # der Shell lädt ihn womöglich weiter (wie vor dem Einrichten); Rechte bleiben
            print("  %s %s" % ("würde leeren (war vorher leer):" if nur_zeigen else "geleert (war vorher leer):", zeige(pfad)))
            if not nur_zeigen:
                schreibe_atomar(pfad, b"")
                abbruchstelle("nach dem Leeren von %s.lua" % d["name"])
            continue
        laden = noch_geladen(d["name"], eigene)
        if laden:
            print("  bleibt (noch geladen von %s): %s" % (", ".join(laden), zeige(pfad)))
            continue
        print("  %s %s" % ("würde entfernen:" if nur_zeigen else "entfernt:", zeige(pfad)))
        if not nur_zeigen:
            os.unlink(pfad)
            abbruchstelle("nach dem Entfernen von %s.lua" % d["name"])
    if p.get("ziel_neu") and os.path.isdir(ZIEL) and not os.path.islink(ZIEL) and not nur_zeigen:
        try:
            os.rmdir(ZIEL)
            print("  entfernt (leer): %s" % zeige(ZIEL))
        except OSError:
            print("  bleibt (nicht leer): %s" % zeige(ZIEL))
    if p.get("sicherung"):
        print("  bleibt (Sicherung): %s" % zeige(os.path.join(HYPR, p["sicherung"])))
    if not nur_zeigen:
        p["status"] = "zurueckgenommen"
        schreibe_protokoll(p)
    return 0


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
    text_b = lies_bytes(LUA) or b""
    text = text_b.decode("utf-8", "replace")
    beispiel, nicht_aus = beispiel_im_plan(text_b)
    # D4.6 (H4 (b)): bei der unveränderten Beispieldatei werden ihre Bindungen auskommentiert – keine Taste ist belegt
    belegt, offen = ({}, []) if beispiel else nutzer_tasten_und_offene(text)
    if nicht_aus:
        # K32 der Prüfung zu D4.6: gleich, aber nicht sicher auszukommentieren – wie (a), mit Grund
        print("  Beispieldatei von Hyprland unverändert, ihre Bindungen werden aber nicht auskommentiert (%s) – deine "
              "Tasten gewinnen wie bei einer eigenen Konfiguration." % nicht_aus)
    print("  Vorlagen: %s" % ordner)
    print("  Terminal für die Tasten: %s" % (term or "keines gefunden (kitty, ghostty, alacritty) – die zwei Zeilen mit dem "
                                             "Terminal stehen auskommentiert"))
    print("Dateien unter %s/:" % zeige(ZIEL))
    for name, vorlage_name in DATEIEN:
        p = os.path.join(ZIEL, name + ".lua")
        if leerer_teil(p):
            geplant = inhalt(name, vorlage_name, ordner, term, belegt)
            print("  %s.lua: liegt leer da (etwa von der Reparatur der Shell) – würde gefüllt (%d Zeilen; H7 (b)); der "
                  "Rückweg leert ihn wieder" % (name, len((geplant or "").splitlines())))
        elif os.path.lexists(p):
            print("  %s.lua: gibt es schon – bleibt, wird nie überschrieben" % name)
        else:
            geplant = inhalt(name, vorlage_name, ordner, term, belegt)
            if geplant is None:
                print("  %s.lua: Vorlage fehlt – würde nicht angelegt" % name)
            else:
                print("  %s.lua: würde angelegt (%d Zeilen, aus %s)" % (name, len(geplant.splitlines()),
                                                                       vorlage_name or "hyprland.lua"))
    if beispiel:
        # D4.6 (H4 (b)): der Probelauf nennt jede Zeile
        print("Beispieldatei von Hyprland unverändert (byteweise gleich %s): ihre Bindungen würden mit Marke "
              "auskommentiert, die Tasten von Alpe gelten (der Rückweg setzt sie wieder ein):" % beispiel)
        alle = zeilen_mit_ende(text)
        for i in bindungs_zeilen(text):
            print("  würde auskommentieren – Zeile %d: %s" % (i + 1, alle[i].strip()))
        # T61 der Prüfung zu D4.6: ein Name aus «local x = hl.bind(…)» ist danach nil
        if any(RE_LOCAL_BIND.match(alle[i]) for i in bindungs_zeilen(text)):
            print("  Hinweis: Namen aus «local … = hl.bind(…)» (etwa closeWindowBind) sind danach nil – wer sie später in "
                  "Betrieb nimmt, setzt zuerst die Bindung wieder ein.")
    # D4.2 (4.3): jede Taste von Alpe, die der Nutzer schon belegt – in binds.lua auskommentiert mit Marke
    doppelt = belegte_alpe_tasten(lies(os.path.join(ordner, "hypr-binds.lua")), belegt)
    if os.path.lexists(os.path.join(ZIEL, "binds.lua")):
        # T40 der Prüfung zu D4.2
        print("Tasten: binds.lua gibt es schon – sie bleibt, wie sie ist; ihre Tasten werden nicht gegen deine geprüft")
    elif doppelt:
        print("Tasten von Alpe, die deine Konfiguration schon belegt – in binds.lua auskommentiert (deine Bindung gilt):")
        # Teil 3.3: nach Datei und Zeilennummer sortiert (vorher in der Reihenfolge der Vorlage: :10, :20, :7 …)
        for kombi, wo in sorted(doppelt, key=_fundstelle_schluessel):
            print("  %s – belegt in %s" % (kombi, wo))
    else:
        print("Tasten von Alpe, die deine Konfiguration schon belegt: keine")
    if offen:
        # K21 der Prüfung zu D4.2: was das Werkzeug nicht lesen kann, sagt es – dort kann eine Taste doppelt belegt sein
        print("Bindungen deiner Konfiguration, deren Taste nicht bestimmbar ist (nicht geprüft):")
        for o in offen:
            print("  nicht geprüft: %s" % o)
    plan = plan_zeilen(text)
    stempel = time.strftime("%Y%m%d-%H%M%S")
    print("Zeilen in %s:" % zeige(LUA))
    if not plan:
        print("  keine – alle Teile sind schon aktiv eingebunden")
    for _modul, zeile, platz in plan:
        print("  %s – %s" % (zeile, platz))
    if plan or beispiel:
        print("  vorher gesichert als %s.vor-alpe-einrichten-%s (exklusiv)" % (zeige(LUA), stempel))
    print("Ohne --check fragt das Werkzeug am Terminal, bevor es etwas schreibt; ohne Terminal schreibt es nichts.")
    return 0


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if os.environ.get("ALPE_HYPR_NUR_TEMP") and not heim_im_temp():
        print("hypr_einrichten: ABBRUCH – HOME=%s liegt nicht unter dem Temp-Ordner (ALPE_HYPR_NUR_TEMP)" % HOME)
        return RC_TEMP_SPERRE
    if args == ["--check"]:
        return probelauf()
    if args == []:
        return anlegen()                                   # D4.3: nur am Terminal, nach Rückfrage
    if args in (["--zurueck"], ["--zurueck", "--check"]):
        return zurueck(nur_zeigen="--check" in args)
    if args == ["--auskunft", "offen"]:
        # D4.5: für «alpe einrichten» ohne Terminal (T46); K29: eine Ausnahme ergibt AUSKUNFT_FEHLER, nie «nichts zu tun»
        try:
            return auskunft_offen()
        except Exception as fehler:                       # noqa: BLE001 – jede Ausnahme ist hier ein Fehler der Auskunft
            print("hypr_einrichten.py --auskunft offen: Fehler – %s: %s" % (type(fehler).__name__, fehler))
            return AUSKUNFT_FEHLER
    if len(args) == 2 and args[0] == "--inhalt":
        # K19 der Prüfung zu D4.1: der geplante Inhalt einer Datei unter hypr/alpe/ (nur lesend), wie ihn das Anlegen schriebe
        namen = dict(DATEIEN)
        ordner = vorlagen_ordner()
        if args[1] not in namen or ordner is None:
            print("hypr_einrichten.py --inhalt: unbekannte Datei bzw. keine Vorlagen (%s)" % ", ".join(namen))
            return 2
        geplant = inhalt(args[1], namen[args[1]], ordner, terminal(), belegt_im_plan(lies_bytes(LUA) or b""))
        if geplant is None:
            return 1
        sys.stdout.write(geplant)
        return 0
    print("Aufruf: hypr_einrichten.py [--check] | --zurueck [--check] | --inhalt NAME | --auskunft offen")
    return 2


if __name__ == "__main__":
    sys.exit(main())
