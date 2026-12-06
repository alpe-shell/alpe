#!/usr/bin/env python3
"""Alpe: «requires_alpe» der Plugins im Repository gegen die Version in shell/Common/Brand.qml (Plan 0.8 Nr. 156 (11)).

    python3 tests/test_plugins_fassung.py

Jedes plugins/*/plugin.json nennt «requires_alpe» gleich ">=" + Brand.version – hebt eine Fassung die Version an, fällt
ein vergessenes Plugin hier auf. Liest nur Dateien; eine fehlende oder unlesbare Datei ist ein FEHLER dieser Prüfung,
kein Abbruch.

Die Prüfung nimmt den Wurzelordner als Parameter (pruefe(wurzel)). Plan 0.8 Nr. 157 (1): Den Fehlerweg «ungültiges UTF-8»
prüft der Test selbst an einem Baum in seinem Temp-Ordner, in dem er die Datei mit ungültigen Bytes anlegt – kein cp in
eine Temp-Kopie des Repositorys. Die Meldung nennt dann Datei und Grund, nicht den Inhalt (B2 der Prüfung vom 08.12.).
"""
import glob
import json
import os
import re
import shutil
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
failures = 0


def check(cond, msg, detail=""):
    global failures
    print(("ok    " if cond else "FEHLER ") + msg)
    if not cond and detail:
        print("       " + str(detail))
    failures += 0 if cond else 1


def lies(pfad):
    try:
        with open(pfad, encoding="utf-8") as handle:
            return handle.read()
    except (OSError, UnicodeDecodeError) as fehler:     # Prüfung zu 878160b: auch ungültiges UTF-8 ist ein FEHLER
        return fehler


def pruefe(wurzel):
    """(Version aus Brand.qml oder None, Grund, [Plugins], [(Datei, Wert oder Grund)]) für den Baum unter WURZEL."""
    brand_text = lies(os.path.join(wurzel, "shell", "Common", "Brand.qml"))
    m = re.search(r'readonly property string version:\s*"([^"]+)"', brand_text) if isinstance(brand_text, str) else None
    brand = m.group(1) if m else None
    plugins = sorted(glob.glob(os.path.join(glob.escape(wurzel), "plugins", "*", "plugin.json")))
    abweichend = []
    for p in plugins:
        name = os.path.relpath(p, wurzel)
        text = lies(p)
        try:
            daten = json.loads(text) if isinstance(text, str) else None
        except ValueError as fehler:
            daten, text = None, fehler
        wert = daten.get("requires_alpe") if isinstance(daten, dict) else None
        if brand is None or wert != ">=" + brand:
            # B2: der Grund als Text (str), nicht das Objekt – sonst stünde in der Meldung der ganze Inhalt als Bytes
            abweichend.append((name, wert if daten is not None else str(text)))
    return brand, ("" if isinstance(brand_text, str) else str(brand_text)), plugins, abweichend


# Nr. 157 (1): Selbstprobe an einem eigenen Baum im Temp-Ordner – ein gültiges Plugin, eines mit falscher Fassung und eines
# mit ungültigen Bytes (vom Test selbst geschrieben); die Prüfung meldet die zwei mit Datei und Grund und bricht nicht ab
tmp = tempfile.mkdtemp(prefix="alpe-test-plugins-")
try:
    os.makedirs(os.path.join(tmp, "shell", "Common"))
    with open(os.path.join(tmp, "shell", "Common", "Brand.qml"), "w", encoding="utf-8") as handle:
        handle.write('    readonly property string version: "9.9"\n')
    for name, inhalt in (("gut", b'{"id": "gut", "requires_alpe": ">=9.9"}\n'),
                         ("alt", b'{"id": "alt", "requires_alpe": ">=9.8"}\n'),
                         ("kaputt", b'\x89\xff\xfe MARKE-IM-INHALT \x80\n')):
        os.makedirs(os.path.join(tmp, "plugins", name))
        with open(os.path.join(tmp, "plugins", name, "plugin.json"), "wb") as handle:
            handle.write(inhalt)
    try:
        t_brand, _t_grund, t_plugins, t_abw = pruefe(tmp)
        ergebnis = None
    except Exception as fehler:     # auf einem Stand, dessen lies() ungültiges UTF-8 nicht abfängt
        t_brand, t_plugins, t_abw, ergebnis = None, [], [], "%s: %s" % (type(fehler).__name__, str(fehler)[:200])
    namen = sorted(n for n, _g in t_abw)
    check(ergebnis is None and t_brand == "9.9" and len(t_plugins) == 3
          and namen == ["plugins/alt/plugin.json", "plugins/kaputt/plugin.json"],
          "Selbstprobe (Baum im Temp-Ordner): falsche Fassung und ungültiges UTF-8 werden mit Datei genannt, kein Abbruch",
          ergebnis or t_abw)
    kaputt = [g for n, g in t_abw if n == "plugins/kaputt/plugin.json"]
    check(len(kaputt) == 1 and isinstance(kaputt[0], str) and "decode" in kaputt[0] and "MARKE-IM-INHALT" not in str(t_abw),
          "B2: bei ungültigem UTF-8 nennt die Meldung den Grund, nicht den Inhalt der Datei", t_abw)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

brand, brand_grund, plugins, abweichend = pruefe(REPO)
check(brand is not None, "Brand.qml nennt die Version (%s)" % brand, brand_grund)
check(len(plugins) >= 1, "es gibt Plugins unter plugins/ (%d)" % len(plugins))
check(brand is not None and abweichend == [],
      "Nr. 156 (11): «requires_alpe» jedes Plugins ist \">=\" + Brand.version (\">=%s\")" % brand, abweichend)

print("\nalle Prüfungen bestanden" if failures == 0 else "\n%d FEHLER" % failures)
raise SystemExit(1 if failures else 0)
