#!/usr/bin/env python3
"""Alpe: Lizenzangaben in NOTICE, LICENSES/ und Makefile passen zum Code (Entscheide des Maintainers vom 25.11.2026).

    python3 tests/test_lizenzen.py

go-udev (GPL-3.0-only) im Dienst: NOTICE nennt das Modul mit der Fassung aus core/go.mod und jede Datei, die es
einbindet; der Lizenztext liegt unter LICENSES/ und make install legt ihn nach /usr/share/licenses/alpe-shell.
golang/freetype (Alpe wählt die FTL): NOTICE nennt Fassung, Wahl, Nennung des FreeType-Teams und jede Datei, die
go-qrcode/writer/standard einbindet; make dist und make install legen licenses/ftl.txt ab (Inhalt: test_makefile.py).
yeqown/reedsolomon (MIT, am Ursprung belegt): NOTICE nennt Fassung, Lizenz mit Fundstelle und jede Datei, die
go-qrcode/v2 einbindet. Klänge (1.4): NOTICE beschreibt genau die ausgelieferten Dateien unter shell/assets/sounds/.
Zeichen Dritter und Code-Teile (1.5): NOTICE nennt genau die fremden SVG unter shell/assets/ (Flatpak CC BY 3.0,
Hyprland seit dem 28.11.2026 und Snapcraft seit dem Auftrag vom 29.11.2026 ohne Zeichen, je ein Symbol aus der Symbolschrift) und fzf.js, Hct.js, MaterialShapeData.js mit der Lizenz,
die im Kopf der Datei steht.
Logo und Zeichen von Alpe (Entscheid vom 28.11.2026, Plan 0.8 Nr. 142): NOTICE nennt CC BY-SA 4.0, «Alpe-Projekt», den
Satz zu Name und Zeichen und jede Logo-Datei; die frühere eigene Kennung steht in keinem Lizenzfeld, in NOTICE, LICENSES/
oder tests/.
Ohne Bau, ohne Netz.
"""
import os
import re
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
failures = 0


def check(cond, msg):
    global failures
    print(("ok    " if cond else "FEHLER ") + msg)
    failures += 0 if cond else 1


def lies(*teile):
    with open(os.path.join(REPO, *teile), encoding="utf-8") as handle:
        return handle.read()


notice = lies("NOTICE")
makefile = lies("Makefile")
gomod = lies("core", "go.mod")


def block(modul):
    """Der Eintrag eines Go-Moduls in NOTICE: Kopfzeile mit dem Modulpfad, dann eingerückte Zeilen."""
    treffer = re.search(r"^%s\n((?:  .*\n)+)" % re.escape(modul), notice, re.M)
    return treffer.group(1) if treffer else ""


def go_dateien_mit_import(paket):
    """Go-Dateien unter core/ (ohne Tests und vendor/), die das Paket einbinden."""
    funde = []
    for wurzel, ordner, dateien in os.walk(os.path.join(REPO, "core")):
        ordner[:] = [o for o in ordner if o != "vendor"]
        for datei in dateien:
            if datei.endswith(".go") and not datei.endswith("_test.go"):
                pfad = os.path.join(wurzel, datei)
                with open(pfad, encoding="utf-8") as handle:
                    if '"%s' % paket in handle.read():
                        funde.append(os.path.relpath(pfad, REPO))
    return sorted(funde)


# --- go-udev (Entscheid 1.1) ---
modul = "github.com/pilebones/go-udev"
fassung = re.search(r"^\s*%s (v\S+)" % re.escape(modul), gomod, re.M)
check(fassung is not None, "core/go.mod führt %s" % modul)
eintrag = block(modul)
check(eintrag != "", "NOTICE hat einen eigenen Eintrag für %s" % modul)
if fassung and eintrag:
    check(re.search(r"Fassung:\s+%s\b" % re.escape(fassung.group(1)), eintrag) is not None,
          "NOTICE nennt die Fassung aus core/go.mod (%s)" % fassung.group(1))
    check("GPL-3.0-only" in eintrag and "LICENSES/GPL-3.0-only.txt" in eintrag
          and "/usr/share/licenses/alpe-shell/GPL-3.0-only.txt" in eintrag,
          "NOTICE: Lizenz GPL-3.0-only, Lizenztext im Repository und im Paket")
    check("MIT" in eintrag and "alpe-dienst als Ganzes" in eintrag,
          "NOTICE: Quelltext MIT, das Programm alpe-dienst als Ganzes unter den Bedingungen der GPL-3.0")
    benutzt = go_dateien_mit_import(modul)
    genannt = sorted(re.findall(r"core/\S+\.go", eintrag))
    check(benutzt and benutzt == genannt, "NOTICE nennt jede Datei, die %s einbindet (Code: %s; NOTICE: %s)" % (modul, benutzt, genannt))

gpl = os.path.join(REPO, "LICENSES", "GPL-3.0-only.txt")
check(os.path.isfile(gpl) and lies("LICENSES", "GPL-3.0-only.txt").lstrip().startswith("GNU GENERAL PUBLIC LICENSE\n                       Version 3, 29 June 2007"),
      "LICENSES/GPL-3.0-only.txt ist der Text der GPL, Version 3")
check(re.search(r"^\tinstall -Dm644 LICENSES/GPL-3\.0-only\.txt \$\(DESTDIR\)\$\(PREFIX\)/share/licenses/alpe-shell/GPL-3\.0-only\.txt$",
                makefile, re.M) is not None,
      "make install legt den Text der GPL-3.0 nach /usr/share/licenses/alpe-shell")
# --- golang/freetype: Alpe wählt die FTL (Entscheid 1.2) ---
modul = "github.com/golang/freetype"
fassung = re.search(r"^\s*%s (v\S+)" % re.escape(modul), gomod, re.M)
eintrag = block(modul)
check(fassung is not None and eintrag != "", "NOTICE hat einen eigenen Eintrag für %s (in core/go.mod)" % modul)
if fassung and eintrag:
    check(re.search(r"Fassung:\s+%s\b" % re.escape(fassung.group(1)), eintrag) is not None,
          "NOTICE nennt die Fassung aus core/go.mod (%s)" % fassung.group(1))
    check("Alpe wählt die FreeType" in eintrag and "core/vendor/github.com/golang/freetype/licenses/ftl.txt" in eintrag
          and "/usr/share/licenses/alpe-shell/FTL.txt" in eintrag and "FreeType-Teams" in eintrag,
          "NOTICE: Wahl der FTL, Orte des Lizenztexts, Nennung des FreeType-Teams")
    # freetype kommt über fogleman/gg aus go-qrcode/writer/standard ins Programm; jede einbindende Datei steht im Eintrag.
    benutzt = go_dateien_mit_import("github.com/yeqown/go-qrcode/writer/standard")
    genannt = sorted(re.findall(r"core/\S+\.go", eintrag))
    check(benutzt and benutzt == genannt,
          "NOTICE nennt jede Datei, die go-qrcode/writer/standard (und damit freetype) einbindet (Code: %s; NOTICE: %s)" % (benutzt, genannt))
check(re.search(r"^FTL_VENDOR := core/vendor/\$\(FREETYPE\)/licenses/ftl\.txt$", makefile, re.M) is not None
      and re.search(r"^FREETYPE := github\.com/golang/freetype$", makefile, re.M) is not None
      and "install -Dm644 \"$$dir/licenses/ftl.txt\" $(BUILD_ABS)/dist/$(DIST_NAME)/$(FTL_VENDOR)" in makefile
      and "install -Dm644 \"$$src\" $(DESTDIR)$(PREFIX)/share/licenses/alpe-shell/FTL.txt" in makefile,
      "make dist legt licenses/ftl.txt in den vendor-Baum, make install nach /usr/share/licenses/alpe-shell/FTL.txt")

# --- yeqown/reedsolomon: MIT, am Ursprung belegt (1.3); die Fassung im Modul hat keine Lizenzdatei ---
modul = "github.com/yeqown/reedsolomon"
fassung = re.search(r"^\s*%s (v\S+)" % re.escape(modul), gomod, re.M)
eintrag = block(modul)
check(fassung is not None and eintrag != "", "NOTICE hat einen eigenen Eintrag für %s (in core/go.mod)" % modul)
if fassung and eintrag:
    check(re.search(r"Fassung:\s+%s\b" % re.escape(fassung.group(1)), eintrag) is not None,
          "NOTICE nennt die Fassung aus core/go.mod (%s)" % fassung.group(1))
    check(re.search(r"^  Lizenz:\s+MIT\b", eintrag, re.M) is not None and "c5f4bc9af094852b52e593a5f964647c43028c51" in eintrag
          and "https://github.com/yeqown/reedsolomon/blob/master/LICENSE" in eintrag,
          "NOTICE: Lizenz MIT mit Fundstelle (Commit und Adresse der LICENSE am Ursprung)")
    benutzt = go_dateien_mit_import("github.com/yeqown/go-qrcode/v2")
    genannt = sorted(re.findall(r"core/\S+\.go", eintrag))
    check(benutzt and benutzt == genannt,
          "NOTICE nennt jede Datei, die go-qrcode/v2 (und damit reedsolomon) einbindet (Code: %s; NOTICE: %s)" % (benutzt, genannt))

# --- sergi/go-diff (Plan 0.8 Nr. 145): MIT, dazu der Apache-Text des Originals, den make dist und make install ablegen ---
modul = "github.com/sergi/go-diff"
fassung = re.search(r"^\s*%s (v\S+)" % re.escape(modul), gomod, re.M)
eintrag = block(modul)
check(fassung is not None and eintrag != "", "NOTICE hat einen eigenen Eintrag für %s (in core/go.mod)" % modul)
if fassung and eintrag:
    eintrag_text = " ".join(eintrag.split())
    check(re.search(r"Fassung:\s+%s\b" % re.escape(fassung.group(1)), eintrag) is not None,
          "NOTICE nennt die Fassung aus core/go.mod (%s)" % fassung.group(1))
    check(re.search(r"^  Lizenz:\s+MIT\b", eintrag, re.M) is not None and "Apache License 2.0" in eintrag_text
          and "core/vendor/github.com/sergi/go-diff/APACHE-LICENSE-2.0" in eintrag_text
          and "/usr/share/licenses/alpe-shell/vendor/github.com/sergi/go-diff/APACHE-LICENSE-2.0" in eintrag_text,
          "NOTICE: go-diff unter MIT, Apache-2.0 des Originals mit Ort im Quellarchiv und im Paket")
    benutzt = go_dateien_mit_import("github.com/go-git/go-git/v6")
    genannt = sorted(re.findall(r"core/\S+\.go", eintrag))
    check(benutzt and benutzt == genannt,
          "NOTICE nennt jede Datei, die go-git (und damit go-diff) einbindet (Code: %s; NOTICE: %s)" % (benutzt, genannt))
check("$(GODIFF_VENDOR)" in makefile and "GODIFF := github.com/sergi/go-diff" in makefile
      and "-path './$(GODIFF)/APACHE-LICENSE-2.0'" in makefile,
      "Makefile: make dist legt APACHE-LICENSE-2.0 von go-diff in den vendor-Baum, make install nimmt sie mit")

# --- Klänge (1.4): NOTICE nennt genau die Klangdateien, die im Repository liegen (und damit ausgeliefert werden) ---
klaenge = re.search(r"^Klänge \(shell/assets/sounds/\)\n((?:  .*\n)+)", notice, re.M)
check(klaenge is not None, "NOTICE hat den Abschnitt «Klänge (shell/assets/sounds/)»")
if klaenge:
    genannt = set()
    ordner = None
    for zeile in klaenge.group(1).splitlines():
        kopf = re.match(r"^  (\w+)/\s", zeile)
        if kopf:
            ordner = kopf.group(1)
        for name, endungen in re.findall(r"([\w-]+)\.((?:oga|ogg|wav)(?:/\.(?:oga|ogg|wav))*)\b", zeile):
            for endung in endungen.split("/."):
                genannt.add("%s/%s.%s" % (ordner, name, endung))
    klang_ordner = os.path.join(REPO, "shell", "assets", "sounds")
    vorhanden = {os.path.relpath(os.path.join(d, f), klang_ordner) for d, _, fs in os.walk(klang_ordner)
                 for f in fs if f.endswith((".oga", ".ogg", ".wav"))}
    check(vorhanden and genannt == vorhanden,
          "NOTICE nennt genau die Klangdateien im Repository (nur in NOTICE: %s; nicht in NOTICE: %s)"
          % (sorted(genannt - vorhanden), sorted(vorhanden - genannt)))
    check("desktop-login" not in klaenge.group(1), "desktop-login steht nicht mehr unter den Klängen (entfernt, 1.4)")
    # Entscheid vom 26.11.2026: die freedesktop-Klänge kommen aus dem installierten Klangthema, keine Kopien, kein CREDITS
    check(not os.path.exists(os.path.join(klang_ordner, "freedesktop")) and not genannt & {"freedesktop/" + n for n in (
          "audio-volume-change.oga", "message.oga", "message-new-instant.oga")}
          and "sound-theme-freedesktop" in klaenge.group(1),
          "Klänge: keine Kopien aus dem freedesktop-Klangthema (auch kein CREDITS), NOTICE verweist auf sound-theme-freedesktop")

# --- Zeichen Dritter und Code-Teile (1.5) ---
zeichen = re.search(r"^Zeichen Dritter \(shell/assets/\), nur zur Bezeichnung\n((?:  .*\n)+)", notice, re.M)
check(zeichen is not None, "NOTICE hat den Abschnitt «Zeichen Dritter (shell/assets/), nur zur Bezeichnung»")
if zeichen:
    assets = os.path.join(REPO, "shell", "assets")
    fremd = {os.path.relpath(os.path.join(d, f), assets) for d, _, fs in os.walk(assets) for f in fs
             if f.endswith(".svg") and not f.startswith("alpe-zeichen")}
    genannt = set(re.findall(r"^  ([\w/.-]+\.svg)\s", zeichen.group(1), re.M))
    check(fremd and fremd == genannt, "NOTICE nennt genau die Zeichen Dritter unter shell/assets/ (nur in NOTICE: %s; fehlt: %s)"
          % (sorted(genannt - fremd), sorted(fremd - genannt)))
    check("nur, um das jeweilige Programm oder" in zeichen.group(1), "NOTICE: Zeichen nur zur Bezeichnung")
    # Simple Icons ist CC0, die Zeichen darin nicht (Nachbesserung zu 1.5): Flatpak CC BY 3.0. Snapcraft seit dem Auftrag
    # vom 29.11.2026 (2.1) ohne Zeichen.
    eintraege = re.split(r"\n(?=  [\w/.-]+\.svg\s)", zeichen.group(1))
    def eintrag_zu(name):
        return next((e for e in eintraege if e.lstrip().startswith(name)), "")
    def lizenz_des_zeichens(name):
        """Text nach «Lizenz des Zeichens» bis zum Satzende «.» vor einer Klammer oder dem Eintragsende."""
        teil = eintrag_zu(name).split("Lizenz des Zeichens", 1)
        return teil[1].split("(Simple Icons selbst", 1)[0] if len(teil) == 2 else ""
    check("(CC BY 3.0)" in lizenz_des_zeichens("package-sources/flatpak.svg") and "CC0" not in lizenz_des_zeichens("package-sources/flatpak.svg"),
          "NOTICE: flatpak.svg unter CC BY 3.0 (nicht CC0)")
    # Auftrag vom 29.11.2026, 2.1: Snapcraft neutral wie AppImage – Datei und Eintrag weg, Symbol aus der Symbolschrift
    check(not os.path.exists(os.path.join(assets, "package-sources", "snap.svg")) and "snap.svg" not in zeichen.group(1)
          and "für Snap ebenso das Symbol «package_2»" in " ".join(zeichen.group(1).split()),
          "2.1: kein Zeichen von Snapcraft mehr (Datei und NOTICE-Eintrag weg), NOTICE nennt das Symbol «package_2»")
    # Entscheid vom 28.11.2026 (Plan 0.8 Nr. 143): Hyprland ohne fremdes Zeichen, Symbol aus der Symbolschrift
    check(not os.path.exists(os.path.join(assets, "hyprland.svg")) and "hyprland.svg" not in zeichen.group(1)
          and "«team_dashboard» aus derselben Schrift" in " ".join(zeichen.group(1).split()),
          "Hyprland: kein Zeichen mehr (hyprland.svg entfernt), NOTICE nennt das Symbol aus der Symbolschrift")
    # Entscheid vom 26.11.2026: AppImage ohne fremdes Zeichen, Symbol aus der mitgelieferten Symbolschrift
    check(not os.path.exists(os.path.join(assets, "package-sources", "appimage.svg")) and "appimage.svg" not in zeichen.group(1)
          and "«deployed_code» aus Material" in zeichen.group(1),
          "AppImage: kein Zeichen mehr (appimage.svg entfernt), NOTICE nennt das Symbol aus der Symbolschrift")
check(not os.path.exists(os.path.join(REPO, "shell", "assets", "discord.svg"))
      and not os.path.exists(os.path.join(REPO, "shell", "assets", "reddit.svg")), "discord.svg und reddit.svg sind entfernt (1.5)")
for datei, lizenz, im_kopf in (("shell/Alpe/Common/fzf.js", "BSD-3-Clause", "BSD 3-Clause License"),
                               ("shell/Alpe/Common/Hct.js", "Apache License 2.0", "Apache-2.0"),
                               ("shell/Alpe/Widgets/MaterialShapeData.js", "Apache License 2.0", "Apache-2.0")):
    zeile = re.search(r"^  %s\s*\n?\s+(.*)$" % re.escape(datei), notice, re.M)
    kopf = "".join(open(os.path.join(REPO, datei), encoding="utf-8").readlines()[:12]) if os.path.isfile(os.path.join(REPO, datei)) else ""
    check(im_kopf in kopf and zeile is not None and zeile.group(1).startswith(lizenz),
          "NOTICE nennt %s mit %s, wie im Kopf der Datei («%s»)" % (datei, lizenz, im_kopf))

# --- Logo und Zeichen von Alpe unter CC-BY-SA-4.0 (Entscheid vom 28.11.2026, Plan 0.8 Nr. 142) ---
alte_kennung = "LicenseRef-" + "Alpe-Logo"  # zusammengesetzt, damit diese Datei die Kennung selbst nicht enthält
logo = re.search(r"^Logo und Name \(assets/logo/logo/\)\n((?:  .*\n)+)", notice, re.M)
check(logo is not None, "NOTICE hat den Abschnitt «Logo und Name (assets/logo/logo/)»")
logo_text = " ".join(logo.group(1).split()) if logo else ""
check("Urheber: Alpe-Projekt" in logo_text, "NOTICE, Logo: Urheberangabe «Alpe-Projekt»")
check("(CC BY-SA 4.0)" in logo_text and "https://creativecommons.org/licenses/by-sa/4.0/" in logo_text,
      "NOTICE, Logo: Lizenz CC BY-SA 4.0 mit Adresse")
check("Name und Zeichen kennzeichnen dieses Projekt; wer eine veränderte Fassung verbreitet, wird gebeten, sie nicht "
      "als Alpe auszugeben." in logo_text, "NOTICE, Logo: Satz zu Name und Zeichen im Wortlaut des Entscheids")
check("beim Maintainer" not in logo_text and "Erlaubt:" not in logo_text and "nicht unter CC0" not in logo_text,
      "NOTICE, Logo: der Text der eigenen Bedingungen ist entfernt")
# Jede Datei unter assets/logo/logo/ ist im Abschnitt genannt (Name ohne Endung bzw. erzeugen.py), ebenso die
# erzeugten Zeichen der Oberfläche
logo_dir = os.path.join(REPO, "assets", "logo", "logo")
logo_namen = sorted({os.path.splitext(f)[0] if f != "erzeugen.py" else f for f in os.listdir(logo_dir)}) if os.path.isdir(logo_dir) else []
check(logo_namen and all(n in logo_text for n in logo_namen),
      "NOTICE, Logo: alle Dateien unter assets/logo/logo/ genannt (fehlt: %s)" % [n for n in logo_namen if n not in logo_text])
for pfad in ("shell/Alpe/Widgets/LogoShape.js", "shell/assets/alpe-zeichen.svg", "shell/assets/alpe-zeichen-akzent.svg"):
    check(os.path.isfile(os.path.join(REPO, pfad)) and pfad in logo_text, "NOTICE, Logo: %s genannt" % pfad)
# Auftrag vom 29.11.2026, 2.4: NOTICE vermerkt die Herkunft von packaging/fedora/quickshell.spec (abgeleitet von der
# Fedora-Spec aus dist-git, MIT nach dem Fedora Project Contributor Agreement); der Kopf der Spec sagt dasselbe.
qs_abschnitt = re.search(r"^Paketbeschreibung für Quickshell \(packaging/fedora/quickshell\.spec\)\n((?:  .*\n?)+)", notice, re.M)
qs_text = " ".join(qs_abschnitt.group(1).split()) if qs_abschnitt else ""
qs_kopf = " ".join(open(os.path.join(REPO, "packaging", "fedora", "quickshell.spec"), encoding="utf-8").read()[:1200].split())
check(qs_abschnitt and "https://src.fedoraproject.org/rpms/quickshell" in qs_text and "Lizenz: MIT" in qs_text
      and "Fedora Project Contributor Agreement" in qs_text and "Fedora Project Contributor Agreement" in qs_kopf
      and "https://src.fedoraproject.org/rpms/quickshell" in qs_kopf,
      "2.4: NOTICE vermerkt die Herkunft von quickshell.spec (dist-git, MIT nach dem Fedora Project Contributor Agreement)")
# Auftrag vom 29.11.2026, 2.3: der Code des Logos (erzeugen.py, LogoShape.js) steht unter MIT wie der übrige Code; CC BY-SA
# 4.0 gilt nur für die Bilddateien. In NOTICE stehen die beiden in der Zeile «Code:», nicht unter «Dateien:», und ihr Kopf
# sagt dasselbe.
zeilen_logo = {}
if logo:
    for teil in re.split(r"\n(?=  \w+:)", logo.group(1)):
        k, _, rest = teil.strip().partition(":")
        zeilen_logo[k] = " ".join(rest.split())
code_zeile, dateien_zeile = zeilen_logo.get("Code", ""), zeilen_logo.get("Dateien", "")
check("assets/logo/logo/erzeugen.py" in code_zeile and "shell/Alpe/Widgets/LogoShape.js" in code_zeile
      and "unter MIT" in code_zeile and "CC BY-SA 4.0 gilt nur für die Bilddateien" in code_zeile
      and "erzeugen.py" not in dateien_zeile and "LogoShape.js" not in dateien_zeile,
      "2.3: NOTICE, Logo: erzeugen.py und LogoShape.js unter MIT (Zeile «Code:»), nicht unter den Dateien mit CC BY-SA 4.0")
for pfad in ("assets/logo/logo/erzeugen.py", "shell/Alpe/Widgets/LogoShape.js"):
    kopf = " ".join(open(os.path.join(REPO, pfad), encoding="utf-8").read()[:1500].split())
    check("Lizenz: MIT wie der übrige Code von Alpe" in kopf and "CC BY-SA 4.0" in kopf,
          "2.3: Kopf von %s nennt MIT für den Code und CC BY-SA 4.0 für die Bilddateien" % pfad)
# Die alte Kennung steht nirgends mehr in Lizenzfeldern, NOTICE, LICENSES/ und den Tests
orte = [os.path.join("packaging", "arch", "PKGBUILD"), os.path.join("packaging", "fedora", "alpe-shell.spec"), "NOTICE"]
for ordner in ("LICENSES", "tests"):
    for wurzel, _, dateien in os.walk(os.path.join(REPO, ordner)):
        orte += [os.path.relpath(os.path.join(wurzel, d), REPO) for d in dateien if not d.endswith(".pyc")]
mit_kennung = []
for ort in orte:
    try:
        with open(os.path.join(REPO, ort), encoding="utf-8", errors="replace") as handle:
            if alte_kennung in handle.read():
                mit_kennung.append(ort)
    except OSError:
        pass
check(not mit_kennung, "keine eigene Logo-Kennung mehr in PKGBUILD, Spec, NOTICE, LICENSES/, tests/ (%s)" % mit_kennung)
check(not any("logo" in f.lower() for f in os.listdir(os.path.join(REPO, "LICENSES"))),
      "LICENSES/ ohne eigenen Text einer Logo-Lizenz")

# Im Quellarchiv (git archive HEAD) ist nur, was versioniert ist.
if subprocess.run(["git", "-C", REPO, "rev-parse", "--git-dir"], capture_output=True).returncode == 0:
    versioniert = subprocess.run(["git", "-C", REPO, "ls-files", "--error-unmatch", "LICENSES/GPL-3.0-only.txt"],
                                 capture_output=True).returncode == 0
    check(versioniert, "LICENSES/GPL-3.0-only.txt ist versioniert (kommt damit ins Quellarchiv)")

# Nachtlauf vom 08.12.2026, 1.2 (Befund vom Mac): highlight (MIT) und ipp (Apache-2.0) – NOTICE nennt den Lizenztext im
# Ordner und den Ort im Paket; das Makefile legt genau diese Dateien ab, und sie sind versioniert
im_ordner = re.search(r"^LIZENZ_IM_ORDNER := (.*)$", makefile, re.M)
im_ordner = im_ordner.group(1).split() if im_ordner else []
notice_flach = re.sub(r"\s+", " ", notice).replace("core/internal/ highlight/", "core/internal/highlight/")
for rel, lizenz in (("core/internal/highlight/COPYING", "MIT"), ("core/pkg/ipp/LICENSE", "Apache License 2.0")):
    ordner, name = rel.rsplit("/", 1)
    # der Eintrag: von «<Ordner>/ » bis zum nächsten Eintrag unter core/ (oder 300 Zeichen)
    anfang = notice_flach.find(ordner + "/ ")
    rest = notice_flach[anfang + len(ordner) + 2:] if anfang >= 0 else ""
    eintrag = rest[:min([i for i in (rest.find(" core/"), 300) if i >= 0])]
    check(rel in im_ordner and os.path.isfile(os.path.join(REPO, rel))
          and anfang >= 0 and lizenz in eintrag and (name + " im Ordner") in eintrag
          and ("/usr/share/licenses/alpe-shell/" + rel) in eintrag,
          "%s: NOTICE nennt %s, «%s im Ordner» und den Ort im Paket; Makefile legt die Datei ab (LIZENZ_IM_ORDNER)"
          % (rel, lizenz, name))
    if subprocess.run(["git", "-C", REPO, "rev-parse", "--git-dir"], capture_output=True).returncode == 0:
        check(subprocess.run(["git", "-C", REPO, "ls-files", "--error-unmatch", rel], capture_output=True).returncode == 0,
              "%s ist versioniert (kommt damit ins Quellarchiv)" % rel)
check(re.search(r"for f in \$\(LIZENZ_IM_ORDNER\); do", makefile) is not None
      and "share/licenses/alpe-shell/$$f" in makefile,
      "Makefile: install legt LIZENZ_IM_ORDNER unter licenses/alpe-shell/<Pfad im Quellbaum> ab")

# Plan 0.8 Nr. 157 (5), Frage 2 zu 1.2: core/pkg/ipp/CREDITS.MD nennt MIT-Code aus korylprince/printer-manager-cups für
# den Socket-Adapter von go-ipp. Am Quelltext geklärt (gegen go-ipp v1.6.1): adapter-socket.go ist nicht übernommen. NOTICE
# sagt das; der Baum hat keinen Socket-Adapter – kommt er zurück, gilt der MIT-Hinweis und NOTICE muss ihn nennen.
ipp_eintrag = re.sub(r"\s+", " ", notice[notice.find("core/pkg/ipp/"):notice.find("core/.mockery/")])
check(all(s in ipp_eintrag for s in ("go-ipp v1.6.1", "adapter-socket.go", "CREDITS.MD", "korylprince/printer-manager-cups",
                                     "nicht übernommen")),
      "Nr. 157 (5): NOTICE nennt zu core/pkg/ipp/ die Herkunft (go-ipp v1.6.1), CREDITS.MD und dass der Socket-Adapter "
      "(MIT, korylprince) nicht übernommen ist")
ipp_dateien = sorted(os.listdir(os.path.join(REPO, "core", "pkg", "ipp"))) if os.path.isdir(os.path.join(REPO, "core", "pkg", "ipp")) else []
socket_stellen = []
for name in ipp_dateien:
    if name.endswith(".go"):
        text_go = lies("core", "pkg", "ipp", name)
        if re.search(r"(?i)\bunix\b|socket|korylprince", text_go) or "socket" in name:
            socket_stellen.append(name)
check("CREDITS.MD" in ipp_dateien and ipp_dateien and socket_stellen == [],
      "Nr. 157 (5): core/pkg/ipp/ hat CREDITS.MD, aber keinen Socket-Adapter (kein «socket», «unix», «korylprince» im Code)%s"
      % ("" if not socket_stellen else " – " + ", ".join(socket_stellen)))

print("\n%s" % ("alle Prüfungen bestanden" if not failures else "%d FEHLER" % failures))
sys.exit(1 if failures else 0)
