#!/usr/bin/env python3
"""Alpe: Prüfungen für die Doku (Nachtlauf vom 11.12.2026, Teil 4) – Verweise und Befehlsnamen gegen das CLI.

    python3 tests/test_doku.py

Für README.md, docs/plugins-anpassen.md, docs/nach-qt-update.md und (Plan 0.8 Nr. 160 (5)) docs/technik.md:
1. Verweise: jedes [Text](Ziel) ohne Schema (http:, https:, mailto:) und ohne reinen Anker zeigt auf eine Datei oder
   einen Ordner im Repository (relativ zur Datei, ein Anker «#…» wird abgeschnitten).
2. Befehle: in Code (`…` und Blöcke mit ```) nennt jedes «alpe WORT» – «alpe» als eigenes Wort, nicht alpe-dienst,
   alpe-shell oder Teil eines Pfads – einen Unterbefehl aus der obersten Fallunterscheidung von tools/alpe. Alles andere
   reichte tools/alpe an den Dienst weiter, dann gehört es in die Doku als «alpe-dienst …».
3. «alpe umzug …»: jede Option «--x» steht in tools/umzug.py als add_argument, ein Wort ohne «--» ist «aufraeumen».
4. Pfade: in Code genannte Pfade unter tools/, docs/, packaging/, shell/, plugins/, tests/ oder design/ gibt es (ohne
   Muster mit «*» oder «<…>»); ein Pfad des Pakets /usr/share/alpe/{shell,plugins,tools}/… (im ganzen Text) entspricht
   einem Pfad im Repository, und ein Werkzeug darunter steht in TOOLS im Makefile (Nachtlauf vom 13.12.2026, Teil 5.3).
5. docs/technik.md: Teile von 1.0 nur im letzten Abschnitt «## Bis 1.0» (Teil 5.3).
Jede Prüfung zählt ihren Fehler und läuft weiter; fehlt eine Datei, ist das ein Fehler, kein Abbruch.
"""
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Plan 0.8 Nr. 160 (5) (P6 (b)): dazu docs/technik.md
DATEIEN = ("README.md", os.path.join("docs", "plugins-anpassen.md"), os.path.join("docs", "nach-qt-update.md"),
           os.path.join("docs", "technik.md"))
failures = 0


def check(cond, msg, extra=None):
    global failures
    print(("ok    " if cond else "FEHLER ") + msg)
    if not cond and extra is not None:
        print("       " + str(extra)[:2000])
    failures += 0 if cond else 1


def lies(rel):
    try:
        with open(os.path.join(REPO, rel), encoding="utf-8") as handle:
            return handle.read()
    except OSError:
        return None


def unterbefehle():
    """Die Fälle der obersten Fallunterscheidung von tools/alpe (case "${1:-help}" in … esac, Zeilen ohne Einrückung)."""
    text = lies(os.path.join("tools", "alpe")) or ""
    namen, drin = set(), False
    for zeile in text.splitlines():
        if zeile.startswith('case "${1:-help}" in'):
            drin = True
            continue
        if drin and zeile.startswith("esac"):
            break
        m = re.match(r"^([a-z][a-z|-]*)\)", zeile) if drin else None
        if m:
            namen |= set(m.group(1).split("|"))
    return namen


def umzug_optionen():
    return set(re.findall(r'add_argument\(\s*"(--[a-z-]+)"', lies(os.path.join("tools", "umzug.py")) or ""))


def umzug_werte():
    """Nachtlauf vom 14.12.2026, Teil 3 (Textauflage 2 zu 1.5): die erlaubten Werte je Option mit «choices=[…]» in
    tools/umzug.py, etwa «--auskunft unlesbar»."""
    werte = {}
    for name, liste in re.findall(r'add_argument\(\s*"(--[a-z-]+)",\s*choices=\[([^\]]*)\]',
                                  lies(os.path.join("tools", "umzug.py")) or ""):
        werte[name] = set(re.findall(r'"([^"]+)"', liste))
    return werte


def code_teile(text):
    """Inhalt der Blöcke mit ``` (je Zeile) und der Stellen `…` ausserhalb davon."""
    teile, block, rest = [], False, []
    for zeile in text.splitlines():
        if zeile.lstrip().startswith("```"):
            block = not block
            continue
        if block:
            teile.append(zeile)
        else:
            rest.append(zeile)
    teile += re.findall(r"`([^`\n]+)`", "\n".join(rest))
    return teile


BEFEHL = re.compile(r"(?<![\w/.~-])alpe[ \t]+([a-z][\w-]*)((?:[ \t]+[^\s`|;]+)*)")
PFAD = re.compile(r"(?<![\w/.~-])((?:tools|docs|packaging|shell|plugins|tests|design)/[\w./-]+)")
PAKET = re.compile(r"/usr/share/alpe/((?:shell|plugins|tools)/[\w./-]+)")


def tools_im_paket():
    """Die Namen aus «TOOLS := …» im Makefile (mit Fortsetzungszeilen)."""
    text = lies("Makefile") or ""
    m = re.search(r"^TOOLS[ \t]*:=((?:.*\\\n)*.*)$", text, re.M)
    return set(m.group(1).replace("\\\n", " ").split()) if m else set()


TOOLS = tools_im_paket()

UNTER = unterbefehle()
OPTIONEN = umzug_optionen()
WERTE = umzug_werte()
check("unlesbar" in WERTE.get("--auskunft", ()), "tools/umzug.py: Werte von --auskunft gelesen (%d)"
      % len(WERTE.get("--auskunft", ())), WERTE)
check(len(UNTER) >= 15 and {"umzug", "doctor", "restart", "log", "version"} <= UNTER and len(OPTIONEN) >= 8,
      "tools/alpe: %d Unterbefehle gelesen, tools/umzug.py: %d Optionen" % (len(UNTER), len(OPTIONEN)),
      (sorted(UNTER), sorted(OPTIONEN)))

for rel in DATEIEN:
    text = lies(rel)
    if text is None:
        check(False, "%s: Datei fehlt" % rel)
        continue
    ordner = os.path.dirname(os.path.join(REPO, rel))
    # 1. Verweise
    falsch = []
    for ziel in re.findall(r"\]\(([^)\s]+)\)", text):
        if re.match(r"^(https?:|mailto:|#)", ziel):
            continue
        pfad = os.path.normpath(os.path.join(ordner, ziel.split("#", 1)[0]))
        if not (pfad + os.sep).startswith(REPO + os.sep) or not os.path.exists(pfad):
            falsch.append(ziel)
    check(not falsch, "%s: alle Verweise auf Dateien im Repository gibt es" % rel, falsch)
    # 2./3. Befehle
    unbekannt, optionen = [], []
    for teil in code_teile(text):
        for m in BEFEHL.finditer(teil):
            wort, rest = m.group(1), m.group(2)
            if wort not in UNTER:
                unbekannt.append(m.group(0).strip())
            if wort == "umzug":
                vorige = None
                for w in rest.split():
                    if w.startswith("--"):
                        if w.split("=", 1)[0] not in OPTIONEN:
                            optionen.append(m.group(0).strip())
                    elif w in WERTE.get(vorige, ()):
                        pass                              # Wert einer Option mit choices (Teil 3, Textauflage 2 zu 1.5)
                    elif w != "aufraeumen" and not w.startswith(("<", "~", "/")):
                        optionen.append(m.group(0).strip())
                    vorige = w
    check(not unbekannt, "%s: jedes «alpe WORT» in Code nennt einen Unterbefehl von tools/alpe" % rel, unbekannt)
    check(not optionen, "%s: jedes «alpe umzug …» in Code nennt nur Optionen aus tools/umzug.py" % rel, optionen)
    # 4. Pfade
    fehlende = sorted({p.rstrip(".") for teil in code_teile(text) for p in PFAD.findall(teil)
                       if "*" not in p and "<" not in p and not os.path.exists(os.path.join(REPO, p.rstrip(".")))})
    check(not fehlende, "%s: jeder in Code genannte Pfad im Repository besteht" % rel, fehlende)
    # Pfade des Pakets (Prüfung zu 5.3, Befund 3): /usr/share/alpe/X → X im Repository; tools/… muss in TOOLS stehen.
    # Im ganzen Text, nicht nur in Code: so auch in eingerückten Blöcken, die code_teile nicht liest
    falsch_paket = []
    for teil in [text]:
        for p in PAKET.findall(teil):
            p = p.rstrip(".")
            if "*" in p or "<" in p:
                continue
            if not os.path.exists(os.path.join(REPO, p)):
                falsch_paket.append((p, "fehlt im Repository"))
            elif p.startswith("tools/") and p.split("/")[1] not in TOOLS:
                falsch_paket.append((p, "nicht in TOOLS (nicht im Paket)"))
    check(not falsch_paket, "%s: jeder Pfad unter /usr/share/alpe entspricht dem Repository und dem Paket" % rel,
          falsch_paket)

# 5. Nachtlauf vom 13.12.2026, Teil 5.3 (Plan 0.8 Nr. 161 (7)): docs/technik.md beschreibt 1.1; was nur Geschichte ist,
# steht im Abschnitt «## Bis 1.0». Vor ihm nennt der Text keine Teile von 1.0 mehr – den Quellbaum des Ursprungs im
# Home, die Schichten, BASE, den eigenen Bau des Dienstes (backend.sh build/use), die alte KWin-Brücke, Pfade unter
# quickshell/ oder den Einstellungsordner des Ursprungs als Ort von Alpe (rot vor Teil 5.3: der Hinweis «beschreiben
# noch den Weg von 1.0» und diese Stellen). tools/backend.sh selbst darf vorn stehen: bootstrap.sh --undo ruft es in
# einer Einrichtung von 1.0 noch auf. Die alten Namen sind zusammengesetzt, damit diese Datei selbst keine Fundstelle der
# Namensprüfung wird.
technik = lies(os.path.join("docs", "technik.md")) or ""
vorn, trenner, hinten = technik.partition("\n## Bis 1.0\n")
_u, _m = "d" + "ux", "d" + "ms"
alt_1_0 = ["~/%s-shell" % _u, "schichten/", "`BASE`", "backend.sh build", "backend.sh use", "%s-bridge.js" % _m,
           "`quickshell/", "~/.config/%s/settings" % _m, "~/.config/%s/plugins" % _m, "beschreiben noch den Weg von 1.0",
           "upstream.sh", "rerere/", "IgnorePkg", "zz-alpe-backend.conf", "bash ~/alpe/tools/"]
# 3.1N2 (Urteil zu Teil 3, Befund 7): Der Abschnitt «Neue Version des Ursprungsprojekts» nennt den Ordner der Oberfläche
# im Ursprung (`quickshell/`) – dort ist er der Ort des Ursprungs, nicht von Alpe. Nur für diesen einen Namen und nur in
# diesem Abschnitt ausgenommen; alles andere aus alt_1_0 gilt auch dort.
_kopf, _ab, _rest = vorn.partition("\n## Neue Version des Ursprungsprojekts\n")
vorn_ohne_ursprung = _kopf + ("\n## " + _rest.partition("\n## ")[2] if _ab else "")
reste = [(w, vorn[:vorn.find(w)].count("\n") + 1) for w in alt_1_0
         if (w in vorn_ohne_ursprung if w == "`quickshell/" else w in vorn)]
# Prüfung zu 5.3, Befund 3: «Bis 1.0» ist der letzte Abschnitt (sonst entginge ein späterer der Prüfung)
check(trenner != "" and "backend.sh" in hinten and "`BASE`" in hinten and "\n## " not in hinten and not reste,
      "docs/technik.md: Teile von 1.0 nur unter «## Bis 1.0» (Teil 5.3)", [bool(trenner), reste])

# 0.8 Nr. 162 (10), B-12 (a): der letzte Abschnitt des README (zu den Lizenzen) nennt neben der MIT-Lizenz, dass
# alpe-dienst als Ganzes unter der GPL-3.0 weitergegeben wird (go-udev, NOTICE) – und NOTICE sagt das wirklich. Die
# Überschrift zusammengesetzt, damit sie hier nicht Fundstelle der Namensprüfung wird (wie oben bei den alten Namen).
readme_flach = " ".join((lies("README.md") or "").split())
lizenzteil = readme_flach.partition("## " + "Da" + "nk und Lizenz")[2]
notice_flach = " ".join((lies("NOTICE") or "").split())
check("[MIT-Lizenz](LICENSE); der gebaute Hintergrunddienst `alpe-dienst` enthält ein Modul unter der GPL-3.0 und wird "
      "darum als Ganzes unter deren Bedingungen weitergegeben (siehe [NOTICE](NOTICE))" in lizenzteil
      and "alpe-dienst als Ganzes enthält go-udev und wird deshalb unter den Bedingungen der GPL-3.0 weitergegeben"
      in notice_flach,
      "README, Abschnitt zu den Lizenzen: alpe-dienst unter der GPL-3.0 mit Verweis auf NOTICE (0.8 Nr. 162 (10))",
      lizenzteil[:400])

# 0.8 Nr. 162 (7): B-16 (b) – die Ausnahme für docs/plugins-anpassen.md gilt, solange die Anbindung besteht (die Anleitung
# gilt auch für Plugins der Shell, auf der Alpe gründet); B-8 (c) und B-15 (a) – je ein Vermerk in
# docs/plan/offene-faelle.md
ausnahmen = [z.split("\t") for z in (lies(os.path.join("tools", "namen-ausnahmen.txt")) or "").splitlines()
             if z and not z.startswith("#")]
anpassen = [z for z in ausnahmen if z and z[0] == "docs/plugins-anpassen.md"]
offene = lies(os.path.join("docs", "plan", "offene-faelle.md")) or ""
check(len(anpassen) == 1 and len(anpassen[0]) >= 3 and anpassen[0][2] == "solange die Anbindung besteht"
      and "## Namensprüfung: Ausnahme nur für den getroffenen Teil der Zeile (Phase B, 0.8 Nr. 162 (7), B-8 (c))" in offene
      and "(bei Umzug-Ende entscheiden, 0.8 Nr. 162 (7), B-15 (a))" in offene,
      "Namensprüfung: Frist für docs/plugins-anpassen.md «solange die Anbindung besteht»; Vermerke B-8 und B-15 in "
      "offene-faelle.md (0.8 Nr. 162 (7))", anpassen)

# 6. Nachtlauf vom 14.12.2026, Teil 3 (Plan 8 und Risiken «Keine Ursprungs-Korrekturen mehr»): docs/technik.md hat die
# Tabelle «alt – neu» für eigene Skripte gegen die IPC von 1.0, jede Zeile am Code belegt, und den Abschnitt, wie man
# einzelne Commits des Ursprungs prüft. Die alten Namen liest der Test aus der Doku und aus tools/umzug.py, damit diese
# Datei selbst keine Fundstelle der Namensprüfung wird.
import ast  # noqa: E402


def umzug_konstante(name):
    """Den Wert einer Konstanten aus tools/umzug.py (ohne das Modul zu laden)."""
    try:
        baum = ast.parse(lies(os.path.join("tools", "umzug.py")) or "")
    except SyntaxError:
        return None
    for knoten in baum.body:
        if isinstance(knoten, ast.Assign) and any(getattr(z, "id", None) == name for z in knoten.targets):
            try:
                return ast.literal_eval(knoten.value)
            except ValueError:                            # kein Literal mehr: Fehler der Prüfung, kein Abbruch
                return None
    return None


def tabelle_ipc(text):
    """Die Zeilen der Tabelle unter «## Eigene Skripte gegen die IPC von 1.0» als Listen von drei Zellen."""
    teil = text.partition("\n## Eigene Skripte gegen die IPC von 1.0\n")[2].partition("\n## ")[0]
    zeilen = []
    for zeile in teil.splitlines():
        if zeile.startswith("| ") and not zeile.startswith(("| In 1.0 |", "|---")):
            zellen = [z.strip() for z in zeile.strip().strip("|").split(" | ")]
            zeilen.append(zellen)
    return zeilen


def texte_unter(pfad):
    """Inhalt der Datei PFAD, bei einem Ordner aller Dateien darunter (QML, JS, Go, Python) aneinander; None, wenn es ihn
    nicht gibt."""
    voll = os.path.join(REPO, pfad)
    if os.path.isdir(voll):
        teile = []
        for wurzel, _ordner, dateien in os.walk(voll):
            for name in sorted(dateien):
                if name.endswith((".qml", ".js", ".go", ".py")):
                    teile.append(lies(os.path.relpath(os.path.join(wurzel, name), REPO)) or "")
        return "\n".join(teile)
    return lies(pfad)


def belege_falsch(zelle):
    """Prüft die Spalte «im Code»: Teile mit «;» getrennt, in jedem zuletzt `PFAD`, davor je `KENNUNG`; jede Kennung steht
    wörtlich in der Datei – oder, wenn der Teil «fehlt» sagt (weggefallene Namen), in keiner Datei unter PFAD. Ergebnis:
    Liste der Mängel."""
    maengel, kennungen = [], 0
    for teil in zelle.split(";"):
        code = re.findall(r"`([^`]+)`", teil)
        if len(code) < 2:
            maengel.append(("Teil ohne Kennung und Pfad", teil.strip()))
            continue
        pfad, namen = code[-1], code[:-1]
        inhalt = texte_unter(pfad)
        if inhalt is None:
            maengel.append(("Datei fehlt", pfad))
            continue
        fehlt = " fehlt " in teil
        for name in namen:
            kennungen += 1
            if fehlt and name in inhalt:
                maengel.append(("sollte fehlen, steht aber unter", name, pfad))
            elif not fehlt and name not in inhalt:
                maengel.append(("nicht in der Datei", name, pfad))
    if not kennungen:
        maengel.append(("keine Kennung", zelle))
    return maengel


vor_bis = technik.partition("\n## Bis 1.0\n")[0]
ipc = tabelle_ipc(vor_bis)
falsch_ipc = [(z[0][:60], m) for z in ipc for m in (belege_falsch(z[2]) if len(z) == 3 else [("nicht drei Spalten",)])]
check(len(ipc) >= 10 and not falsch_ipc,
      "docs/technik.md: Tabelle der alten Namen für eigene Skripte (%d Zeilen), jede Zeile am Code belegt (Teil 3)"
      % len(ipc), falsch_ipc)
# dieselbe Zuordnung wie im Umzug: Seiten-IDs (SEITEN_IDS) und Umgebung (EBENEN_ENV) aus tools/umzug.py
seiten = [z for z in ipc if z[0].startswith("Seiten-IDs")]
umgebung = [z for z in ipc if z[0].startswith("Umgebung")]
paare_seiten = (dict(zip([w for w in re.findall(r"`([^`]+)`", seiten[0][0]) if " " not in w],
                         re.findall(r"`([^`]+)`", seiten[0][1]))) if len(seiten) == 1 else None)
paare_umgebung = (tuple(zip(re.findall(r"`([^`]+)`", umgebung[0][0]), re.findall(r"`([^`]+)`", umgebung[0][1])))
                  if len(umgebung) == 1 else None)
check(paare_seiten is not None and paare_seiten == umzug_konstante("SEITEN_IDS")
      and paare_umgebung is not None and paare_umgebung == umzug_konstante("EBENEN_ENV"),
      "docs/technik.md: Seiten-IDs und Umgebung in der Tabelle wie SEITEN_IDS und EBENEN_ENV in tools/umzug.py (Teil 3)",
      (paare_seiten, paare_umgebung))
# 3.1N2 (Urteil zu Teil 3, N6): die alten Namen der Spalte «In 1.0» kennt der Umzug (tools/umzug.py) – ausser in den
# Zeilen, die er nicht umschreibt (Antworten der IPC, weggefallenes Ziel). Ein Befehl mit Leerzeichen zählt mit dem Teil
# nach dem ersten Wort, ohne Platzhalter in Grossbuchstaben und «…»; alte Namen am zusammengesetzten Muster erkannt.
umzug_text = lies(os.path.join("tools", "umzug.py")) or ""
alter_name = re.compile("|".join(("d" + "ms", "d" + "ank")), re.IGNORECASE)
alte_fehlen = []
for zeile in ipc:
    if zeile[0].startswith(("Antworten", "`ipc call welcome")):
        continue
    for wort in re.findall(r"`([^`]+)`", zeile[0]):
        if " " in wort:
            wort = " ".join(w for w in wort.split()[1:] if w != "…" and not re.fullmatch(r"[A-Z]+", w))
        wort = wort.replace("…", "")
        if wort and alter_name.search(wort) and wort not in umzug_text:
            alte_fehlen.append(wort)
check(len(ipc) >= 13 and not alte_fehlen,
      "docs/technik.md: jeder alte Name der Tabelle steht in tools/umzug.py, der ihn umschreibt (3.1N2)", alte_fehlen)
# 3.1N2 (Urteil zu Teil 3, Befund 1): Eine Zeile mit neuem Namen belegt ihn im Code von 1.1, nicht nur im Text des
# Umzugs – nur «entfällt»/«entfallen» darf sich allein auf tools/umzug.py stützen (rot vor 3.1N2: die Zeile zum Beenden
# der Shell mit «keine Entsprechung» und dem Hinweistext des Umzugs als Beleg)
nur_umzug = [z[0][:50] for z in ipc if len(z) == 3 and not z[1].startswith("entf")
             and {p for p in re.findall(r"`([^`]+)`(?=\s*(?:;|$))", z[2])} <= {"tools/umzug.py"}]
check(not nur_umzug, "docs/technik.md: jeder neue Name der Tabelle ist im Code von 1.1 belegt, nicht nur im Umzug (3.1N2)",
      nur_umzug)
# der Abschnitt zum Ursprung: beschrieben (nicht mehr «noch nicht beschrieben»), mit Push-Sperre und Prüfung ohne
# Änderung; jeder genannte Pfad unter core/ besteht (die übrigen prüft 4.)
ursprung = vor_bis.partition("\n## Neue Version des Ursprungsprojekts\n")[2].partition("\n## ")[0]
# (3.1N2: ein Pfad nach «dort unter» ist einer des Ursprungs und muss hier nicht bestehen)
core_fehlt = sorted({p.rstrip(".") for p in re.findall(r"(?<!dort unter )`(core/[\w./-]+)`", vor_bis)
                     if not os.path.exists(os.path.join(REPO, p.rstrip(".")))})
check("noch nicht beschrieben" not in ursprung and "git remote set-url --push ursprung nicht-pushen" in ursprung
      and "git apply --check" in ursprung and "`shell/Modules/Lock/`" in ursprung and "`core/internal/pam/`" in ursprung
      and not core_fehlt
      # 3.1N2 (Urteil zu Teil 3, Befund 3): keine Tags des Ursprungs unter den eigenen (--no-tags, kein «--tags»; der
      # Stand v2.1.2 als ursprung/v2.1.2)
      and "git remote add --no-tags ursprung " in ursprung and "git fetch ursprung --tags" not in ursprung
      and "refs/tags/v2.1.2:refs/remotes/ursprung/v2.1.2" in ursprung,
      "docs/technik.md: Abschnitt, wie man einzelne Commits des Ursprungs prüft – Push-Sperre, keine fremden Tags, "
      "Prüfung ohne Änderung, beobachtete Bereiche; Pfade unter core/ bestehen (Teil 3)", (ursprung[:300], core_fehlt))

# Teil 3, Textauflage 2 zu 1.5: der Ausweg bei unlesbarem Stand des Umzugs heisst wie im Code von tools/entfernen.sh
# «--auskunft unlesbar» («--offen» sieht nur die jüngste Generation); die allgemeine Regel zum Repository bei «--alles»
technik_flach = " ".join(vor_bis.split())
entfernen_sh = lies(os.path.join("tools", "entfernen.sh")) or ""
check("(`alpe umzug --auskunft unlesbar` und `alpe doctor` zeigen, was nicht lesbar ist" in technik_flach
      and "`alpe umzug --offen` und `alpe doctor` zeigen" not in technik_flach
      and "«alpe umzug --auskunft unlesbar» und «alpe doctor» nennen, was nicht lesbar ist" in entfernen_sh
      and "entfernt das Repository, aus dem es läuft, nur wenn das ein Klon ist" in technik_flach
      and "aus einer Installation (Paket unter `/usr/share/alpe`, `get.sh --aus-quelle` unter `~/.local/share/alpe`) "
          "nie" in technik_flach,
      "docs/technik.md: Ausweg «--auskunft unlesbar» wie tools/entfernen.sh; Regel zum Repository bei --alles "
      "(Teil 3, Textauflage 2 zu 1.5)")

print()
print("%d FEHLER" % failures if failures else "alle Prüfungen bestanden")
sys.exit(1 if failures else 0)
