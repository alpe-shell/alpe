#!/usr/bin/env python3
"""Alpe-Tastenkürzel unter KDE (kglobalaccel): die Vorgaben von Alpe setzen.

    kuerzel.py status      zeigt, wie die Vorgaben gerade belegt sind
    kuerzel.py vorgaben    setzt sie; wer die Taste bisher hatte, verliert nur diese Taste
    kuerzel.py zurueck     nimmt die Tasten der Vorgaben wieder weg und gibt sie der Aktion von KDE zurück, deren
                           Vorgabe sie sind; mit --abmelden (für «alpe entfernen») verschwinden alle Kürzel von Alpe
                           aus KDE, auch selbst belegte

Vorgaben:
  Meta+Q   Fenster schliessen (KWin, zusätzlich zu Alt+F4)
  Meta+M   Alpe-Systemmonitor (Aktion «alpe-processlist» des KWin-Skripts der Shell)

Das KWin-Skript meldet seine Aktionen erst an, wenn die Shell läuft. Fehlt eine Aktion noch,
wartet «vorgaben» bis zu --warten Sekunden (Vorgabe 15) und meldet sonst, was offen blieb.
"""
import importlib.util
import os
import sys
import time

SHELL = os.environ.get("ALPE_SHELL_DIR") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "shell")

# (Komponente, Aktion, Tasten) – die Tasten kommen zu den vorhandenen dazu
VORGABEN = [
    ("kwin", "Window Close", ["Meta+Q"]),
    ("kwin", "alpe-processlist", ["Meta+M"]),
]

MODS = {"meta": 0x10000000, "ctrl": 0x04000000, "alt": 0x08000000, "shift": 0x02000000}
NAMED = {"space": 0x20, "comma": 0x2C, ",": 0x2C, "return": 0x01000004, "enter": 0x01000005,
         "esc": 0x01000000, "escape": 0x01000000, "tab": 0x01000001, "print": 0x01000009}


def key_code(text):
    """«Meta+Q» → Qt-Tastencode (Modifikatoren | Taste)."""
    *mods, key = text.split("+") if text != "+" else ["+"]
    code = 0
    for mod in mods:
        code |= MODS[mod.strip().lower()]
    low = key.strip().lower()
    if low in NAMED:
        return code | NAMED[low]
    if len(low) > 1 and low[0] == "f" and low[1:].isdigit():
        return code | (0x01000030 + int(low[1:]) - 1)
    if len(key.strip()) == 1:
        return code | ord(key.strip().upper())
    raise ValueError("unbekannte Taste: %s" % text)


def key_text(code):
    parts = [name.capitalize() for name, bit in (("meta", MODS["meta"]), ("ctrl", MODS["ctrl"]),
                                                  ("alt", MODS["alt"]), ("shift", MODS["shift"])) if code & bit]
    key = code & 0x01FFFFFF
    if 0x01000030 <= key <= 0x01000052:
        name = "F%d" % (key - 0x01000030 + 1)
    else:
        name = next((n.capitalize() for n, c in NAMED.items() if c == key and len(n) > 1), None) or (chr(key) if key < 0x110000 else hex(key))
    return "+".join(parts + [name])


def kwin():
    path = os.path.join(SHELL, "scripts", "alpe-kwin.py")
    spec = importlib.util.spec_from_file_location("alpe_kwin", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def table(k):
    """{(Komponente, Aktion): {"keys": [...], "name": ..., "cname": ...}}"""
    data = k.shortcuts()
    out = {}
    for comp in data.get("components", []):
        for act in comp.get("actions", []):
            out[(comp["component"], act["action"])] = {"keys": act["keys"], "name": act["name"], "cname": comp["name"],
                                                       "defaults": act.get("defaults", [])}
    return out, bool(data.get("available"))


def status(k):
    rows, available = table(k)
    if not available:
        print("kglobalaccel nicht erreichbar (keine KDE-Sitzung?)")
        return 1
    for comp, action, keys in VORGABEN:
        row = rows.get((comp, action))
        if row is None:
            print("  ? %s – Aktion fehlt (läuft die Shell?)" % action)
            continue
        have = row["keys"]
        missing = [k_ for k_ in keys if key_code(k_) not in have]
        mark = "✓" if not missing else "!"
        print("  %s %-28s %s" % (mark, row["name"], ", ".join(key_text(c) for c in have) or "keine Taste"))
    return 0


def vorgaben(k, wait):
    deadline = time.time() + wait
    while True:
        rows, available = table(k)
        if not available:
            print("   Tastenkürzel: kglobalaccel nicht erreichbar – übersprungen")
            return 1
        if all((c, a) in rows for c, a, _ in VORGABEN) or time.time() >= deadline:
            break
        time.sleep(1)
    open_items = 0
    # lehnt kglobalaccel eine Änderung ab (set_keys liefert False), endet vorgaben mit 1 –
    # «alpe einrichten» legt seine Marke nur nach Erfolg an
    for comp, action, keys in VORGABEN:
        row = rows.get((comp, action))
        if row is None:
            print("   Tastenkürzel: «%s» noch nicht angemeldet – später: alpe kuerzel vorgaben" % action)
            open_items += 1
            continue
        wanted = [key_code(x) for x in keys]
        for code in wanted:
            if code in row["keys"]:
                continue
            # Wer die Taste schon hat, gibt nur sie ab
            for (oc, oa), other in rows.items():
                if (oc, oa) != (comp, action) and code in other["keys"]:
                    rest = [c for c in other["keys"] if c != code]
                    if k.set_keys(oc, oa, other["cname"], other["name"], rest) is False:
                        print("   Tastenkürzel: kglobalaccel lehnt ab (%s bei «%s») – später: alpe kuerzel vorgaben"
                              % (key_text(code), other["name"]))
                        open_items += 1
                        continue
                    other["keys"] = rest
                    print("   %s: von «%s» (%s) übernommen" % (key_text(code), other["name"], other["cname"]))
        new = row["keys"] + [c for c in wanted if c not in row["keys"]]
        if new != row["keys"] and k.set_keys(comp, action, row["cname"], row["name"], new) is False:
            print("   Tastenkürzel: kglobalaccel lehnt «%s» ab – später: alpe kuerzel vorgaben" % row["name"])
            open_items += 1
            continue
        print("   %s: %s" % (row["name"], ", ".join(key_text(c) for c in new)))
    return 1 if open_items else 0


def zurueck(k, abmelden=False):
    rows, available = table(k)
    if not available:
        print("   Tastenkürzel: kglobalaccel nicht erreichbar – nichts zurückgenommen")
        return 1
    fehler = 0
    for comp, action, keys in VORGABEN:
        row = rows.get((comp, action))
        if row is None:
            continue
        weg = [c for c in row["keys"] if c in [key_code(x) for x in keys]]
        if not weg:
            continue
        rest = [c for c in row["keys"] if c not in weg]
        if k.set_keys(comp, action, row["cname"], row["name"], rest) is False:
            print("   Tastenkürzel: kglobalaccel lehnt «%s» ab" % row["name"])
            fehler += 1
            continue
        row["keys"] = rest
        print("   %s: %s" % (row["name"], ", ".join(key_text(c) for c in rest) or "keine Taste"))
        # «vorgaben» nahm die Taste dem bisherigen Besitzer – zurück an die Aktion, deren Vorgabe sie ist
        for code in weg:
            if any(code in r["keys"] for r in rows.values()):
                continue
            for (oc, oa), other in rows.items():
                if code in other["defaults"] and (oc, oa) != (comp, action):
                    if k.set_keys(oc, oa, other["cname"], other["name"], other["keys"] + [code]) is not False:
                        other["keys"] = other["keys"] + [code]
                        print("   %s: zurück an «%s» (%s)" % (key_text(code), other["name"], other["cname"]))
                    break
    if not abmelden:
        return 0
    # Nur beim Entfernen: Die Aktionen des KWin-Skripts blieben sonst in kglobalshortcutsrc, sie hielten ihre Tasten
    # (Meta+Leertaste …), und KRunner böte sie weiter an. Startet Alpe wieder, meldet das Skript sie neu an.
    eigene = [(c, a) for c, a in rows if c == "kwin" and a.startswith("alpe-")]
    weg = [a for c, a in eigene if k.unregister(c, a) not in (None, False)]
    if weg:
        print("   Tastenkürzel von Alpe bei KDE abgemeldet: %d" % len(weg))
    if len(weg) < len(eigene):
        print("   Tastenkürzel von Alpe nicht abgemeldet: %d" % (len(eigene) - len(weg)))
    if fehler or len(weg) < len(eigene):
        return 1
    # Marke von «alpe einrichten» («schon eingerichtet»): eine neue Einrichtung setzt die Vorgaben wieder
    try:
        os.remove(os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "alpe", "kuerzel-eingerichtet"))
    except FileNotFoundError:
        pass
    return 0


def main(argv):
    cmd = argv[0] if argv else "status"
    wait = 15
    if "--warten" in argv:
        wait = int(argv[argv.index("--warten") + 1])
    if cmd not in ("status", "vorgaben", "zurueck"):
        print(__doc__.strip())
        return 2
    k = kwin()
    return {"status": status, "zurueck": lambda m: zurueck(m, "--abmelden" in argv)}.get(cmd, lambda m: vorgaben(m, wait))(k)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
