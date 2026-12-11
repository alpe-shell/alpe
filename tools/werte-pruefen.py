#!/usr/bin/env python3
"""Alpe – persönliche Werte im Repository suchen (CLAUDE.md: «Persönliches gehört nie ins Repo»).

    python3 tools/werte-pruefen.py            das Repository, in dem das Skript liegt
    python3 tools/werte-pruefen.py ORDNER     ein anderer Ordner (etwa ein Temp-Worktree oder ein Plugin-Repo)
    Optionen: --ohne-ausnahmen   Ausnahmeliste nicht anwenden (alle Funde zeigen)
              --ausnahmen        Ausnahmeliste mit Frist, Grund und Zahl der Treffer zeigen

Durchsucht alle versionierten Textdateien (git ls-files; ohne Git alle Dateien ausser .git), gleich welcher
Endung, nach Pfaden in ein Home-Verzeichnis, Benutzer- und Rechnernamen, IP- und MAC-Adressen,
Gerätekennungen und Koordinaten eines Wetterorts (KOORDINATEN; Muster und Grenzen im Kommentar dort). In SVG-Dateien
zählen eine «IP-Adresse» und
Koordinaten innerhalb von Pfaddaten (Attribut d) nicht: Dort stehen
Zahlenfolgen wie «.39.22.78.44» (pfaddaten). Binärdateien (Schriften, Bilder, Klänge, Video, PDF, Shader) werden roh nach denselben Werten durchsucht:
als Bytefolge und ohne NUL-Bytes (UTF-16); kurze Namen, ungültige Adressen und Koordinaten dort nicht (siehe roh_funde).
Benutzer- und Rechnername stehen nicht hier (sie wären selbst ein persönlicher Wert), sondern kommen
vom Rechner, auf dem das Skript läuft; Allerweltsnamen und Namen aus einem Zeichen werden nicht gesucht. Als
Benutzername zählen der Name des Kontos und der Name des Home-Ordners, wenn er davon abweicht (oft der Vorname;
durchsuche); für Namen gibt es keine Ausnahme (LICENSE und NOTICE nennen nur das Pseudonym «alpemessi», Plan 0.8 Nr. 161 (11)).
Heisst der Rechner wie eine Distribution oder ein Produkt (MEHRDEUTIGE_NAMEN, etwa «Asahi») oder ist der Name
kürzer als vier Zeichen (als blosses Wort träfe er überall), wird er nur in eindeutigem Zusammenhang gemeldet:
nutzer@name, Hostname-Feld oder -Befehl, Pfad in ein Home, Rechnerfeld einer Journal-Zeile im Syslog-Format
(«Oct 11 22:14:15 name su[42]: …», auch mit ISO-Zeitstempel).

Ausnahmen stehen in tools/werte-ausnahmen.txt, gleich aufgebaut wie tools/namen-ausnahmen.txt:
PFAD-GLOB, ART, WERT-MUSTER, FRIST, GRUND. Eine Ausnahme gilt nur für genau den erwarteten Wert;
ein anderer Fund in derselben Datei schlägt an. Ergebnis: 0 = keine Funde, 1 = Funde, 2 = Aufruffehler.
"""
import fnmatch
import os
import pwd
import re
import socket
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUSNAHMEN_DATEI = os.path.join(REPO, "tools", "werte-ausnahmen.txt")

PLATZHALTER = {"u", "x", "me", "user", "nutzer", "test", "name", "benutzer"}          # /home/<Platzhalter>/… ist kein Fund
ALLERWELTSNAMEN = {"root", "user", "nutzer", "runner", "build", "builder", "mockbuild", "nobody", "claude", "localhost",
                   "archlinux", "fedora", "cachyos"}
# Rechner- oder Benutzernamen, die zugleich eine Distribution, ein Produkt oder ein Programm bezeichnen, von dem das
# Repository ohnehin spricht (der Mac heisst wie seine Distribution: 12 Funde in README.md, CLAUDE.md, osinfo …).
# Als blosses Wort sagt ein solcher Name nichts über einen Rechner; gemeldet wird er darum nur in eindeutigem
# Zusammenhang (NAME_IM_ZUSAMMENHANG: nutzer@name, name@rechner, Hostname-Feld oder -Befehl, Pfad in ein Home).
MEHRDEUTIGE_NAMEN = {"asahi", "arch", "debian", "ubuntu", "manjaro", "nixos", "gentoo", "opensuse", "endeavouros", "linux",
                     "macbook", "macbookair", "macbookpro", "thinkpad", "desktop", "laptop", "workstation",
                     "hyprland", "plasma", "kwin", "wayland", "quickshell", "alpe", "zugerberg"}
NAME_IM_ZUSAMMENHANG = (r"(?i)(?:(?<=[\w.-]@)%(n)s(?![A-Za-z0-9])"                                   # nutzer@name
                        r"|(?<![A-Za-z0-9])%(n)s(?=@[\w-])"                                          # name@rechner
                        r"|(?<=/home/)%(n)s(?![A-Za-z0-9])|(?<=/Users/)%(n)s(?![A-Za-z0-9])"         # Pfad in ein Home
                        r"|(?:host_?name|rechnername)\w*[\"']?\s*[:=]?\s*[\"']?%(n)s(?![A-Za-z0-9])"  # Hostname-Feld
                        r"|(?<![\w-])(?:ssh|scp|hostnamectl(?:\s+set-hostname)?)\s+%(n)s(?![A-Za-z0-9])"
                        r"|(?<= )(?=%(n)s[. ])(?:SYSLOG_ZEIT)%(n)s(?=(?:\.[\w.-]+)? (?:[^\s:\[\]]+(?:\[\d+\])?:(?:\s|$)|\S+ (?:-|\d+) \S+ )))")   # Rechnerfeld im Syslog-Format
# Zeitstempel vor dem Rechnerfeld (journalctl -o short, short-precise, short-iso, short-iso-precise, short-full,
# with-unit; RFC 3164 und RFC 5424): Uhrzeit, wahlweise ein bis sechs Stellen Sekundenbruchteile, wahlweise Zeitzone
# (Z, ±hhmm, ±hh:mm, « ±hh» oder ein Kürzel aus drei bis fünf Grossbuchstaben wie « CET» – nur gross, trotz (?i)
# des ganzen Musters, sonst gälte jedes kurze Wort nach einer Uhrzeit als Zone), dann ein Leerzeichen. Als
# Rückblick, damit der Fund nur den Namen umfasst; Python verlangt dafür feste Breiten, darum eine Alternative je
# Schreibweise.
# Grenzen: Ausgaben ohne Uhrzeit vor dem Rechnerfeld (journalctl -o short-unix, short-monotonic, short-delta) werden
# nicht erkannt; bei RFC 5424 nur, wenn die PROCID «-» oder eine Zahl ist.
SYSLOG_ZEIT = "|".join(r"(?<=\d\d:\d\d:\d\d%s%s )" % (bruch, zone) for bruch in [""] + [r"\.\d{%d}" % n for n in range(1, 7)]
                       for zone in ["", "Z", r"[+-]\d{4}", r"[+-]\d\d:\d\d", r" [+-]\d\d"] + [" (?-i:[A-Z]{%d})" % n for n in (3, 4, 5)])
NAME_IM_ZUSAMMENHANG = NAME_IM_ZUSAMMENHANG.replace("SYSLOG_ZEIT", SYSLOG_ZEIT)
KURZ = 4   # kürzere Namen gelten wie die mehrdeutigen: nur im Zusammenhang
# Dokumentationsbereiche sind kein Fund: MAC 00:00:5E:00:53:00/24 (RFC 7042), IP 192.0.2.0/24, 198.51.100.0/24 und
# 203.0.113.0/24 (RFC 5737). Neue eigene Testdaten verwenden nur solche Werte (CLAUDE.md, «Projektregeln»).
DOKUMENTATION = {
    "MAC-Adresse": re.compile(r"(?i)00[:-]00[:-]5e[:-]00[:-]53[:-][0-9a-f]{2}"),
    "IP-Adresse": re.compile(r"(?:192\.0\.2|198\.51\.100|203\.0\.113)\.(?:25[0-5]|2[0-4]\d|1?\d?\d)"),
}
HOME = "Pfad in ein Home-Verzeichnis"
HOME_PFAD = re.compile(r"(?<![\w.-])/(?:home|Users)/([^/\s\"'<>$*{}\\)|`,;:]+)")
MUSTER = [
    ("IP-Adresse", re.compile(r"(?<![\d.\w])(?!127\.|0\.0\.0\.0|255\.)(?:\d{1,3}\.){3}\d{1,3}(?![\d.\w])")),
    ("MAC-Adresse", re.compile(r"(?<![0-9A-Fa-f:.-])[0-9A-Fa-f]{2}(?:[:-][0-9A-Fa-f]{2}){5}(?![0-9A-Fa-f:-])")),
    ("Gerätekennung", re.compile(r"(?<![0-9A-Fa-f:\w])[0-9a-f]{4}:[0-9a-f]{4}(?![0-9A-Fa-f:\w])")),
]
RECHNERABHAENGIG = ("Benutzername", "Rechnername")   # der gesuchte Wert kommt vom Rechner, auf dem die Prüfung läuft
# Ein Wetterort mit Koordinaten (Plan 0.8 Nr. 161 (12), Nachtlauf vom 13.12.2026, Teil 2.2): ein Paar Breite/Länge im Raum
# der Schweiz und der Nachbarn (Breite 45–47.x, Länge 5–10.x, je mit mindestens zwei Nachkommastellen, getrennt durch
# Komma, Strichpunkt, Schrägstrich oder Leerzeichen) oder eine Breite in einem Feld «lat»/«latitude». Gilt in jeder
# Textdatei, auch in Testdaten; erfundene Orte (etwa «Beispielhausen», Breite 46.50 und Länge 7.50) und die zehn Städte als Sprungziele des Radars
# stehen mit Grund in der Ausnahmeliste. Nicht in Binärdateien (dort stünden solche Ziffernfolgen zufällig) und nicht in
# den Pfaddaten einer SVG-Datei.
KOORDINATEN = "Koordinaten"
# Dazu (Prüfung zu Teil 2, Befunde 1 und 6): Länge vor Breite (wie in GeoJSON) und Landeskoordinaten LV95 als Paar
# (Ost 24xxxxx–28xxxxx, Nord 10xxxxx–13xxxxx). Grenzen: LV03 (sechsstellig), LV95 mit Tausendertrennern («2'600'000»)
# oder Leerzeichen in der Zahl, Nord vor Ost, Ost und Nord in getrennten Feldern oder Zeilen, Grad und Minuten, eine
# einzige Nachkommastelle, ein Feld lon/lng allein und Postleitzahlen werden nicht erkannt; jedes Paar siebenstelliger
# Zahlen im Bereich trifft (etwa zwei Bytegrössen) – dann eine Ausnahme mit Grund.
KOORDINATEN_MUSTER = [
    re.compile(r"(?<![\w.])4[5-7]\.\d{2,}\s*[,;/ ]\s*(?:[5-9]|10)\.\d{2,}(?![\w.])"),
    re.compile(r"(?i)(?<![a-z])lat(?:itude)?[\"']?\s*[:=]\s*4[5-7]\.\d{2,}(?![\d.])"),
    re.compile(r"(?<![\w.])(?:[5-9]|10)\.\d{2,}\s*[,;/ ]\s*4[5-7]\.\d{2,}(?![\w.])"),
    re.compile(r"(?<![\w.])2[4-8]\d{5}(?:\.\d+)?\s*[,;/ ]\s*1[0-3]\d{5}(?:\.\d+)?(?![\w.])"),
]
ARTEN = [HOME, *RECHNERABHAENGIG] + [art for art, _muster in MUSTER] + [KOORDINATEN]
# Textendungen: Eine Datei mit einer dieser Endungen (oder ohne Endung), die doch ein NUL-Byte enthält oder kein UTF-8
# ist, wird roh und zusätzlich zeilenweise durchsucht. Jede andere Textdatei wird seit dem 25.11.2026 ebenfalls
# zeilenweise durchsucht (vorher nur gezählt: 52 Dateien, .svg, .frag, .colors …; Plan 0.8 Nr. 110).
ENDUNGEN = (".json", ".jsonc", ".conf", ".txt", ".md", ".lua", ".toml", ".ini", ".css", ".qml", ".py", ".sh", ".js", ".mjs",
            ".go", ".tsv", ".yml", ".yaml", ".xml", ".desktop", ".service", ".spec", ".fish", ".templ", ".mod", ".kvconfig",
            ".theme", ".html", ".patch", ".diff")
# Pfaddaten einer SVG-Datei: der Wert des Attributs d (auch über mehrere Zeilen). Davor steht kein Teil eines anderen
# Attributnamens (etwa «data-d» oder «xlink:d»).
SVG_PFADDATEN = re.compile(r"""(?<![\w:.-])d\s*=\s*(?:"[^"]*"|'[^']*')""")


def lade_ausnahmen(datei=AUSNAHMEN_DATEI):
    """Zeilen PFAD-GLOB<Tab>ART<Tab>WERT-MUSTER<Tab>FRIST<Tab>GRUND; alle fünf Felder sind Pflicht."""
    eintraege = []
    with open(datei, encoding="utf-8") as handle:
        for nummer, zeile in enumerate(handle.read().splitlines(), 1):
            if not zeile.strip() or zeile.startswith("#"):
                continue
            teile = [teil.strip() for teil in zeile.split("\t")]
            if len(teile) != 5 or not all(teile) or teile[1] not in ARTEN:
                raise ValueError("%s:%d: erwartet PFAD-GLOB, ART (%s), WERT-MUSTER, FRIST, GRUND" % (datei, nummer, ", ".join(ARTEN)))
            eintraege.append({"glob": teile[0], "art": teile[1], "muster": re.compile(teile[2]), "text": teile[2],
                              "frist": teile[3], "grund": teile[4], "zeile": nummer, "treffer": 0})
    return eintraege


def eigener_name(name):
    name = (name or "").split(".")[0]
    return name if len(name) >= 2 and name.lower() not in ALLERWELTSNAMEN | PLATZHALTER else ""


def namens_muster(name):
    """Muster für einen Benutzer- oder Rechnernamen: als ganzes Wort; ein mehrdeutiger oder kurzer Name nur im Zusammenhang."""
    if name.lower() in MEHRDEUTIGE_NAMEN or len(name) < KURZ:
        return re.compile(NAME_IM_ZUSAMMENHANG % {"n": re.escape(name)})
    return re.compile(r"(?i)(?<![A-Za-z0-9])%s(?![A-Za-z0-9])" % re.escape(name))


def pfaddaten(pfad, text):
    """Bereiche (Anfang, Ende) der Pfaddaten (Attribut d) im ganzen Text, nur für eine Datei mit Endung .svg.

    Pfaddaten sind Folgen von Koordinaten («…,6.19.39.22.78.44,…»); was darin wie eine IP-Adresse aussieht,
    ist keine. Ausgenommen werden dort nur die Arten «IP-Adresse» und «Koordinaten», jede andere Art zählt auch in
    Pfaddaten.
    """
    if not pfad.lower().endswith(".svg"):
        return []
    return [m.span() for m in SVG_PFADDATEN.finditer(text)]


def funde(pfad, text, benutzer="", rechner="", ausnahmen=()):
    """Persönliche Werte in einem Text: Liste (pfad, zeile, art, wert). Ausgenommen ist nur der erwartete Wert."""
    # Namensmuster (teuer, vor allem im Zusammenhang) nur auf Zeilen anwenden, in denen der Name überhaupt steht.
    klein = text.lower()
    namen = [(art, namens_muster(n), n.lower()) for art, n in (("Benutzername", benutzer), ("Rechnername", rechner)) if n and n.lower() in klein]
    bereiche = pfaddaten(pfad, text)
    ergebnis = []
    anfang = 0   # Stelle des Zeilenanfangs im ganzen Text (für die Pfaddaten, die über Zeilen reichen können)
    for nummer, teil in enumerate(text.splitlines(keepends=True), 1):
        zeile = teil.splitlines()[0]
        werte = [(HOME, m.group(0)) for m in HOME_PFAD.finditer(zeile) if m.group(1) not in PLATZHALTER]
        werte += [(art, m.group(0)) for art, muster in MUSTER for m in muster.finditer(zeile)
                  if not (art == "IP-Adresse" and any(a <= anfang + m.start() < e for a, e in bereiche))]
        werte += [(KOORDINATEN, m.group(0)) for muster in KOORDINATEN_MUSTER for m in muster.finditer(zeile)
                  if not any(a <= anfang + m.start() < e for a, e in bereiche)]
        anfang += len(teil)
        if namen:
            zeile_klein = zeile.lower()
            werte += [(art, m.group(0)) for art, muster, name in namen if name in zeile_klein for m in muster.finditer(zeile)]
        for art, wert in werte:
            if art in DOKUMENTATION and DOKUMENTATION[art].fullmatch(wert):
                continue
            erlaubt = [a for a in ausnahmen if a["art"] == art and fnmatch.fnmatch(pfad, a["glob"]) and a["muster"].fullmatch(wert)]
            if erlaubt:
                erlaubt[0]["treffer"] += 1
            else:
                ergebnis.append((pfad, nummer, art, wert))
    return ergebnis


# Rohsuche in Binärdateien: Als Adresse zählt dort nur, was auch eine sein kann (jede Stelle 0–255, keine führende
# Null) – in Schriften und Videos stehen Ziffernfolgen mit führenden Nullen, die keine Adressen sind.
# Alles ausser druckbarem ASCII gilt dort als Trenner: Sonst zählte ein beliebiges Byte ab 0x80 vor oder nach einem
# Wert als Buchstabe, und die Wortgrenzen der Muster griffen nicht.
# (Trenner ist das Leerzeichen, nicht der Zeilenumbruch: Sonst zerfiele ein Video in Millionen Zeilen.)
NUR_ASCII = bytes(b if 0x20 <= b < 0x7F or b == 0x0A else 0x20 for b in range(256))
IP_STRENG = re.compile(r"(?:(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)\.){3}(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)")
ROH = 0   # Zeilennummer der Funde aus der Rohsuche (eine Binärdatei hat keine Zeilen)


def ist_binaer(roh):
    """Binär ist, was ein NUL-Byte enthält oder kein UTF-8 ist."""
    if b"\0" in roh:
        return True
    try:
        roh.decode("utf-8")
    except UnicodeDecodeError:
        return True
    return False


HEX_KETTE = re.compile(rb"<([0-9A-Fa-f\s]{8,})>")


def hex_ketten(roh):
    """Inhalt der Hex-Zeichenketten einer Binärdatei als Text, je Kette eine Zeile.

    PDF schreibt Titel, Autor, Programm und Erzeuger oft so: «/Title <FEFF0041006C…>» (UTF-16 BE mit Marke) oder
    ohne Marke als Bytes. In den rohen Bytes steht der Wert dann nirgends lesbar.
    """
    zeilen = []
    for treffer in HEX_KETTE.finditer(roh):
        ziffern = b"".join(treffer.group(1).split())
        inhalt = bytes.fromhex((ziffern + b"0" * (len(ziffern) % 2)).decode("ascii"))
        zeilen.append(inhalt[2:].decode("utf-16-be", "replace") if inhalt.startswith(b"\xfe\xff") else inhalt.decode("latin-1"))
    return "\n".join(zeilen)


def roh_funde(pfad, roh, benutzer="", rechner="", ausnahmen=()):
    """Rohsuche nach denselben Werten in den Bytes einer Binärdatei: Liste (pfad, ROH, art, wert), je Wert einmal.

    Gesucht wird in zwei Fassungen: die Bytes, wie sie sind (trifft ASCII in Metadaten), und dieselben ohne
    NUL-Bytes (trifft UTF-16, wie es PDF-, Schrift- und Bilddateien für Titel und Namen verwenden); in beiden gilt
    jedes Byte ausserhalb des druckbaren ASCII als Trenner (ein Name mit Umlaut wird also nicht gefunden). Dritte
    Fassung: der Inhalt der Hex-Zeichenketten (hex_ketten; so legt PDF Titel und Erzeuger ab). Nicht dekodiert
    wird Base64. Weitere Grenzen, weil
    komprimierte Daten jede kurze Bytefolge irgendwo enthalten: Namen unter KURZ Zeichen werden hier nicht gesucht
    (ihr «Zusammenhang» ist drei, vier Bytes lang), und eine IP-Adresse muss streng gültig sein (IP_STRENG).
    Komprimierte Ströme (PNG-Textblöcke mit zlib, PDF mit /Filter) werden nicht entpackt.
    """
    fassungen = [f.translate(NUR_ASCII).decode("ascii") for f in [roh] + ([roh.replace(b"\0", b"")] if b"\0" in roh else [])]
    ketten = hex_ketten(roh)
    if ketten:
        fassungen.append(ketten.encode("latin-1", "replace").translate(NUR_ASCII).decode("ascii"))
    benutzer, rechner = (n if len(n) >= KURZ else "" for n in (benutzer, rechner))
    gesehen, ergebnis = set(), []
    for fassung in fassungen:
        for _pfad, _zeile, art, wert in funde(pfad, fassung, benutzer, rechner):
            if (art, wert) in gesehen or (art == "IP-Adresse" and not IP_STRENG.fullmatch(wert)) or art == KOORDINATEN:
                continue
            gesehen.add((art, wert))
            erlaubt = [a for a in ausnahmen if a["art"] == art and fnmatch.fnmatch(pfad, a["glob"]) and a["muster"].fullmatch(wert)]
            if erlaubt:
                erlaubt[0]["treffer"] += 1
            else:
                ergebnis.append((pfad, ROH, art, wert))
    return ergebnis


def dateien(wurzel):
    liste = subprocess.run(["git", "-C", wurzel, "ls-files", "-z"], capture_output=True)
    if liste.returncode == 0 and liste.stdout:
        return sorted(p for p in liste.stdout.decode("utf-8", "replace").split("\0") if p)
    return sorted(os.path.relpath(os.path.join(ordner, d), wurzel) for ordner, _dirs, ds in os.walk(wurzel)
                  for d in ds if ".git" not in ordner.split(os.sep))


def durchsuche(wurzel, ausnahmen=(), benutzer=None, rechner=None, zaehler=None):
    """Alle versionierten Dateien unter wurzel: (Zahl gelesener Textdateien, Funde).

    Textdateien (UTF-8 ohne NUL-Byte) werden zeilenweise durchsucht, gleich welcher Endung; Binärdateien roh
    (roh_funde). zaehler (ein dict) bekommt die Listen «roh» (roh durchsuchte Binärdateien) und «andere_endung»
    (Textdateien, deren Endung nicht in ENDUNGEN steht, etwa .svg oder .frag – durchsucht wie alle anderen).
    """
    # Nachtlauf vom 12.12.2026, Teil 5.2: dazu der Name des Home-Ordners (oft der Vorname) – zur Laufzeit gelesen, nicht im
    # Repository; nur gesucht, wenn er vom Kontonamen abweicht (sonst sucht ihn schon «benutzer»). Kein Klartext und keine
    # Prüfsumme: Eine Prüfsumme eines kurzen Vornamens liesse sich mit einer Namensliste in Sekunden zurückrechnen.
    konto = pwd.getpwuid(os.getuid()) if benutzer is None else None
    heim = eigener_name(os.path.basename(konto.pw_dir.rstrip("/"))) if konto is not None else ""
    benutzer = eigener_name(konto.pw_name) if konto is not None else benutzer
    zweiter = heim if heim and heim.lower() != benutzer.lower() else ""
    rechner = eigener_name(socket.gethostname()) if rechner is None else rechner
    zaehler = {} if zaehler is None else zaehler
    zaehler.update(roh=[], andere_endung=[])
    gelesen, ergebnis = 0, []
    for pfad in dateien(wurzel):
        voll = os.path.join(wurzel, pfad)
        # Bewusste Regel: Die Ausnahmeliste wird als ganze Datei nicht durchsucht. Sie muss die ausgenommenen Werte
        # nennen (Spalte WERT-MUSTER) und wäre sonst selbst ein Fund. Ausgenommen ist nur die Liste, die dieser Lauf
        # anwendet (tools/werte-ausnahmen.txt neben diesem Skript, verglichen über den absoluten Pfad) – keine
        # gleichnamige Datei in einem anderen durchsuchten Ordner. Folge: Kommentare und Begründungen in der Liste
        # prüft niemand; persönliche Werte gehören dort so wenig hin wie anderswo (docs/technik.md, «Tests»).
        if os.path.abspath(voll) == AUSNAHMEN_DATEI:
            continue
        if not os.path.isfile(voll) or os.path.islink(voll):
            continue
        try:
            with open(voll, "rb") as handle:
                roh = handle.read()
        except OSError:
            continue
        gelistet = pfad.endswith(ENDUNGEN) or "." not in os.path.basename(pfad)
        if ist_binaer(roh):
            zaehler["roh"].append(pfad)
            ergebnis += roh_funde(pfad, roh, benutzer, rechner, ausnahmen)
            if zweiter:
                ergebnis += [f for f in roh_funde(pfad, roh, zweiter, "", ausnahmen) if f[2] == "Benutzername"]
            if gelistet:   # Textendung, aber NUL-Byte oder kein UTF-8: zusätzlich zeilenweise, so gut es geht
                ergebnis += funde(pfad, roh.decode("utf-8", "replace"), benutzer, rechner, ausnahmen)
        else:
            gelesen += 1
            if not gelistet:
                zaehler["andere_endung"].append(pfad)
            ergebnis += funde(pfad, roh.decode("utf-8"), benutzer, rechner, ausnahmen)
            if zweiter:
                ergebnis += [f for f in funde(pfad, roh.decode("utf-8"), zweiter, "", ausnahmen) if f[2] == "Benutzername"]
    return gelesen, ergebnis


def ueberholte(ausnahmen, ergebnis, benutzer, rechner):
    """Ausnahmen ohne Treffer – aber nur solche, über die dieser Lauf etwas aussagen kann.

    Eine Ausnahme gilt nur als überholt, wenn ihre Art in diesem Lauf gesucht wurde. Benutzer- und Rechnername
    kommen vom Rechner: In der CI (Allerweltsname) wird die Art gar nicht gesucht; auf einem Rechner mit einem
    anderen Namen wird zwar gesucht, aber nach einem Wert, der im Repository nirgends steht – auch dieser Lauf
    weiss nichts über die Ausnahme. Für diese beiden Arten zählt darum zusätzlich, dass der gesuchte Name im
    Repository überhaupt vorkommt (als Fund oder als ausgenommener Treffer).
    """
    gesucht = dict(zip(RECHNERABHAENGIG, (benutzer, rechner)))
    liste = []
    for a in ausnahmen:
        if a["treffer"]:
            continue
        if a["art"] in gesucht:
            vorkommen = sum(b["treffer"] for b in ausnahmen if b["art"] == a["art"]) + sum(1 for f in ergebnis if f[2] == a["art"])
            if not gesucht[a["art"]] or not vorkommen:
                continue
        liste.append(a)
    return liste


def zeile(fund):
    if fund[1] == ROH:
        return "%s (Binärdatei, Rohsuche) %s «%s»" % (fund[0], fund[2], fund[3])
    return "%s:%d %s «%s»" % fund


def main(argv):
    optionen = [a for a in argv[1:] if a.startswith("--")]
    ordner = [a for a in argv[1:] if not a.startswith("--")]
    if len(ordner) > 1 or set(optionen) - {"--ohne-ausnahmen", "--ausnahmen"}:
        print(__doc__, file=sys.stderr)
        return 2
    wurzel = os.path.abspath(ordner[0]) if ordner else REPO
    ausnahmen = [] if "--ohne-ausnahmen" in optionen else lade_ausnahmen()
    zaehler = {}
    gelesen, ergebnis = durchsuche(wurzel, ausnahmen, zaehler=zaehler)
    for fund in ergebnis:
        print(zeile(fund))
    if "--ausnahmen" in optionen:
        for a in ausnahmen:
            print("Ausnahme %s | %s | %s | Frist: %s | %s | %d Treffer" % (a["glob"], a["art"], a["text"], a["frist"], a["grund"], a["treffer"]))
    print("%d Textdateien gelesen (davon %d mit anderer Endung), %d Binärdateien roh durchsucht; %d Funde in %d Dateien"
          % (gelesen, len(zaehler["andere_endung"]), len(zaehler["roh"]), len(ergebnis), len({f[0] for f in ergebnis})))
    return 1 if ergebnis else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
