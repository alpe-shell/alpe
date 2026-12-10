#!/usr/bin/env python3
# alpe-namen-ausnahme: umzug-ende – der ganze Test: Unit und Ordner von DMS («DMS erkannt», Plan 7.11, 0.8 Nr. 158 (3))
"""Alpe: Zustand vor «alpe kde ein» festhalten und wiederherstellen (Plan 0.8 Nr. 158 (3), 7.11).

    python3 tests/test_kde_vorher.py

«alpe kde ein» (tools/kde-sitzung.sh) hält vor der ersten Änderung fest, ob dms.service eingeschaltet und
plasma-plasmashell.service maskiert war (~/.config/alpe/kde-vorher). «alpe kde aus» und «alpe entfernen» stellen diesen
Zustand bei «DMS erkannt» wieder her; bei «Alpe 1.0» bleibt es wie bisher. Die Datei übersteht «alpe entfernen --alles»,
bis sie wiederhergestellt ist.

Alles in Temp-HOMEs, nie gegen das laufende System: eigenes HOME und XDG_*, ohne Session-Bus und Display. systemctl ist
eine Attrappe mit Zustand (eingeschaltet, maskiert je Unit als Datei in einem Temp-Ordner), dazu Attrappen für
kreadconfig6, systemd-run (führt den Befehl aus), kwriteconfig6, qdbus6, pacman, rpm und sudo über die ALPE_*-Variablen;
vorne im PATH Fallen unter den echten Namen. Geprüft nach Punkt 2.2 vom 04.12.2026: die Sicherungen des Baums vor und
nach jedem Schritt mit sha256, Inode und Änderungszeit; der Probelauf von «alpe entfernen» lässt den ganzen Baum samt
Zeiten unverändert; die Datei entsteht über eine Temp-Datei im Zielordner und eine Verknüpfung (nie überschreibend);
ein erzwungener Abbruch an jeder Stelle von «ein» und «aus» lässt sich fortsetzen; der Rückweg («aus») im selben Stück.
"""
import os
import shutil
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "tests"))
import umzug_baeume as baeume  # noqa: E402

failures = 0


def check(cond, msg, extra=None):
    global failures
    print(("ok    " if cond else "FEHLER ") + msg)
    if not cond and extra is not None:
        print("       " + str(extra)[-2500:])
    failures += 0 if cond else 1


tmp = baeume.neues_heim("alpe-test-kde-vorher-")
heime = []
try:
    liste = os.path.join(tmp, "aufrufe.txt")
    stubs = os.path.join(tmp, "stubs")
    fallen = os.path.join(tmp, "fallen")
    os.makedirs(stubs)
    os.makedirs(fallen)

    def skript(pfad, rumpf):
        with open(pfad, "w", encoding="utf-8") as handle:
            handle.write("#!/bin/bash\n" + rumpf)
        os.chmod(pfad, 0o755)

    # systemctl mit Zustand: $ATTRAPPE_ZUSTAND/an-<Unit> = eingeschaltet, maske-<Unit> = maskiert. ATTRAPPE_SCHEITERT
    # («enable dms.service» o. ä.) lässt genau diesen Aufruf scheitern
    skript(os.path.join(stubs, "systemctl"),
           'echo "systemctl $*" >> "%s"\n'
           'z="$ATTRAPPE_ZUSTAND"\n'
           '[ "$1" = --user ] && shift\n'
           'befehl="$1"; shift\n'
           '[ "${1:-}" = --quiet ] && shift\n'
           'unit="${1:-}"\n'
           '[ -n "${ATTRAPPE_SCHEITERT:-}" ] && [ "$befehl $unit" = "$ATTRAPPE_SCHEITERT" ] && exit 1\n'
           'case "$befehl" in\n'
           '  is-enabled) if [ -e "$z/maske-$unit" ]; then echo masked; exit 1; fi\n'
           '              if [ -e "$z/an-$unit" ]; then echo enabled; exit 0; fi; echo disabled; exit 1 ;;\n'
           '  enable) touch "$z/an-$unit" ;;\n'
           '  disable) rm -f "$z/an-$unit" ;;\n'
           '  mask) touch "$z/maske-$unit" ;;\n'
           '  unmask) rm -f "$z/maske-$unit" ;;\n'
           '  is-active) exit 3 ;;\n'
           '  show) echo "LoadState=loaded"; echo "ActiveState=inactive" ;;\n'
           'esac\nexit 0\n' % liste)
    skript(os.path.join(stubs, "kreadconfig6"), 'echo "kreadconfig6 $*" >> "%s"\necho ""\n' % liste)
    skript(os.path.join(stubs, "systemd-run"),
           'echo "systemd-run $*" >> "%s"\nwhile [ $# -gt 0 ] && [ "${1#-}" != "$1" ]; do shift; done\nexec "$@"\n' % liste)
    for name in ("kwriteconfig6", "qdbus6", "pacman", "rpm", "sudo"):
        skript(os.path.join(stubs, name), 'echo "%s $*" >> "%s"\nexit 0\n' % (name, liste))
    for name in ("systemctl", "kreadconfig6", "kwriteconfig6", "systemd-run", "plasmashell", "busctl", "qdbus6",
                 "loginctl", "pacman", "rpm", "sudo", "dnf", "hyprctl", "paru", "yay"):
        skript(os.path.join(fallen, name), 'echo "FALLE %s $*" >> "%s"\nexit 97\n' % (name, liste))
    wurzel_leer = os.path.join(tmp, "wurzel-leer")
    os.makedirs(wurzel_leer)
    paket_leer = os.path.join(tmp, "paket-leer")
    os.makedirs(paket_leer)
    # Kopie von entfernen.sh samt den Unterskripten, die es aufruft (ohne lockscreen.sh, kuerzel.py, titelleisten.py: die
    # ruft es nur, wenn sie da sind) – vom Test selbst in seinem Temp-Ordner angelegt
    baum = os.path.join(tmp, "baum")
    os.makedirs(os.path.join(baum, "tools"))
    for n in ("entfernen.sh", "kde-sitzung.sh", "umzug.py"):
        shutil.copy2(os.path.join(REPO, "tools", n), os.path.join(baum, "tools", n))

    VORHER = ".config/alpe/kde-vorher"
    KDE_CONF = ".config/systemd/user/alpe.service.d/kde.conf"

    def baum_neu(name, plasma_maskiert=False, dms_an=True, merkmal=False):
        """Rechner mit reinem DMS unter KDE (baeume.baue_dms) samt Sicherungen; ZUSTAND der Attrappe von systemctl."""
        h = baeume.neues_heim("alpe-test-kde-vorher-%s-" % name)
        heime.append(h)
        sich = baeume.baue_dms(h, "kde")
        baeume.datei(h, ".config/alpe/design-sicherung/20261201-120000/settings.json", "{}\n")
        baeume.datei(h, ".config/kitty/kitty.conf.vor-alpe", "# vor Alpe (Testbaum)\n")
        baeume.datei(h, ".config/alpe/settings.json.bak", "{}\n")
        sich += [".config/alpe/design-sicherung", ".config/kitty/kitty.conf.vor-alpe", ".config/alpe/settings.json.bak"]
        if merkmal:
            baeume.merkmal_setzen(h, "repo-dux-shell")
            # Alpe 1.0 umgezogen: eigene Einstellungen von Alpe da (sonst hält «ein» vor dem Umzug an)
            baeume.datei(h, ".config/alpe/settings.json", "{}\n")
        zustand = os.path.join(h, "attrappe-zustand")
        os.makedirs(zustand)
        open(os.path.join(zustand, "an-alpe.service.vorhanden"), "w").close()
        if dms_an:
            open(os.path.join(zustand, "an-dms.service"), "w").close()
        if plasma_maskiert:
            open(os.path.join(zustand, "maske-plasma-plasmashell.service"), "w").close()
        return h, sich, zustand

    def umgebung(h, zustand, desktop="KDE", **extra):
        env = {k: v for k, v in os.environ.items()
               if k not in ("DBUS_SESSION_BUS_ADDRESS", "WAYLAND_DISPLAY", "DISPLAY", "ALPE_SHELL_DIR")
               and not k.startswith("ALPE_")}
        env.update(HOME=h, XDG_CONFIG_HOME=h + "/.config", XDG_DATA_HOME=h + "/.local/share",
                   XDG_STATE_HOME=h + "/.local/state", XDG_CACHE_HOME=h + "/.cache", XDG_RUNTIME_DIR=h + "/run",
                   XDG_CURRENT_DESKTOP=desktop, PATH=fallen + ":" + os.environ.get("PATH", ""),
                   ATTRAPPE_ZUSTAND=zustand, ALPE_UMZUG_WURZEL=wurzel_leer, ALPE_UMZUG_NUR_TEMP="1",
                   ALPE_SYSTEMD_PAKETORDNER=paket_leer)
        for name, variable in (("systemctl", "ALPE_SYSTEMCTL"), ("kreadconfig6", "ALPE_KREADCONFIG"),
                               ("systemd-run", "ALPE_SYSTEMD_RUN"), ("kwriteconfig6", "ALPE_KWRITECONFIG"),
                               ("qdbus6", "ALPE_QDBUS"), ("pacman", "ALPE_PACMAN"), ("rpm", "ALPE_RPM"),
                               ("sudo", "ALPE_SUDO")):
            env[variable] = os.path.join(stubs, name)
        env.update(extra)
        return env

    def lauf(skript_pfad, h, zustand, *args, desktop="KDE", **extra):
        if os.path.exists(liste):
            os.remove(liste)
        aus = subprocess.run(["bash", skript_pfad, *args], capture_output=True, text=True,
                             env=umgebung(h, zustand, desktop, **extra), timeout=120, stdin=subprocess.DEVNULL,
                             start_new_session=True)
        aufrufe = open(liste, encoding="utf-8").read().splitlines() if os.path.exists(liste) else []
        aufrufe = [a.replace(os.path.join(stubs, "systemctl"), "systemctl") for a in aufrufe]
        return aus.returncode, aus.stdout + aus.stderr, aufrufe

    def kde(h, zustand, *args, **extra):
        return lauf(os.path.join(REPO, "tools", "kde-sitzung.sh"), h, zustand, *args, **extra)

    def entfernen(h, zustand, *args, **extra):
        return lauf(os.path.join(baum, "tools", "entfernen.sh"), h, zustand, *args, **extra)

    def zustand_von(zustand):
        return sorted(n for n in os.listdir(zustand) if not n.endswith(".vorhanden"))

    def vorher_text(h):
        p = os.path.join(h, VORHER)
        return open(p, encoding="utf-8").read() if os.path.isfile(p) else None

    def reste(h):
        d = os.path.join(h, ".config/alpe")
        return [n for n in os.listdir(d) if n.startswith("kde-vorher.") and n.endswith(".neu")] if os.path.isdir(d) else []

    def fallen_von(aufrufe):
        return [a for a in aufrufe if a.startswith("FALLE ")]

    # ==== A: DMS erkannt, dms.service an, plasmashell zugelassen – ein, nochmals ein, aus =================================
    h, sich, z = baum_neu("a")
    s0 = baeume.stand(h, sich)
    rc, aus, auf = kde(h, z, "ein")
    text = vorher_text(h)
    check(rc == 0 and text is not None and "dms.service=an\n" in text and "plasmashell=zugelassen\n" in text
          and zustand_von(z) == ["an-alpe.service", "maske-plasma-plasmashell.service"] and reste(h) == []
          and "«alpe kde aus» und «alpe entfernen» schalten es wieder ein" in aus and not fallen_von(auf),
          "A: «ein» bei DMS erkannt hält den Zustand vorher fest (dms.service an, plasmashell zugelassen), schaltet um, keine "
          "Temp-Reste (rot vor Nr. 158 (3): keine Datei)", [rc, text, zustand_von(z), reste(h), aus[-800:], fallen_von(auf)])
    erste = [a for a in auf if " mask " in a or " disable " in a or " enable " in a]
    check(auf and any("is-enabled --quiet dms.service" in a for a in auf)
          and auf.index(next(a for a in auf if "is-enabled --quiet dms.service" in a)) < auf.index(erste[0]),
          "A: der Zustand wird vor der ersten Änderung gelesen", auf)
    datei_vor = baeume.stand(h, [VORHER])
    rc2, aus2, _auf2 = kde(h, z, "ein")
    check(rc2 == 0 and baeume.unterschiede(datei_vor, baeume.stand(h, [VORHER])) == [],
          "A: ein weiteres «ein» lässt die Datei unverändert (Inhalt, Inode, Änderungszeit – nie überschreibend)",
          [rc2, baeume.unterschiede(datei_vor, baeume.stand(h, [VORHER])), aus2[-400:]])
    rc, aus, auf = kde(h, z, "aus")
    check(rc == 0 and zustand_von(z) == ["an-dms.service"] and vorher_text(h) is None
          and [a for a in auf if "enable dms.service" in a and "is-enabled" not in a] == ["systemctl --user enable dms.service"]
          and "dms.service wieder eingeschaltet (nach [Install] der Unit)" in aus and "wie vor «alpe kde ein»" not in aus
          and not fallen_von(auf),
          "A: «aus» schaltet dms.service wieder ein, weil es eingeschaltet war (genau einmal, nach [Install] der Unit – Nr. "
          "159 (5)), plasmashell bleibt zugelassen, und "
          "entfernt die Datei erst danach (rot vor Nr. 158 (3)); die Meldung sagt «nach [Install] der Unit», nicht «wie "
          "vor «alpe kde ein»» (Nr. 159 (5), rot vorher)", [rc, zustand_von(z), vorher_text(h), auf, aus[-800:]])
    check(baeume.unterschiede(s0, baeume.stand(h, sich)) == [],
          "A: alle Sicherungen nach ein, ein und aus unverändert (sha256, Inode, Änderungszeit)",
          baeume.unterschiede(s0, baeume.stand(h, sich)))

    # ==== B: DMS war die Oberfläche unter KDE (plasmashell schon maskiert) – aus --jetzt startet DMS ====================
    h, sich, z = baum_neu("b", plasma_maskiert=True)
    rc, aus, auf = kde(h, z, "ein")
    check(rc == 0 and "plasmashell=maskiert\n" in (vorher_text(h) or ""),
          "B: «ein» hält «plasmashell maskiert» fest", [rc, vorher_text(h), aus[-500:]])
    rc, aus, auf = kde(h, z, "aus", "--jetzt")
    lauf_b = [a for a in auf if a.startswith("systemd-run ")]
    check(rc == 0 and zustand_von(z) == ["an-dms.service", "maske-plasma-plasmashell.service"]
          and not [a for a in auf if " unmask " in a] and "plasmashell bleibt maskiert" in aus
          and len(lauf_b) == 1 and "systemctl --user stop alpe.service" in auf
          and "systemctl --user start dms.service" in auf and "systemctl --user stop alpe.service dms.service" not in auf
          and not [a for a in auf if "start plasma-plasmashell.service" in a] and vorher_text(h) is None,
          "B: «aus --jetzt» lässt plasmashell maskiert, schaltet dms.service wieder ein und startet statt Plasma DMS (über "
          "systemd-run, hält dms.service nicht an)", [rc, zustand_von(z), auf, aus[-800:]])

    # ==== C: Alpe 1.0 (Merkmal) – wie bisher: die Unit von 1.0 bleibt aus ================================================
    h, sich, z = baum_neu("c", merkmal=True)
    rc, aus, auf = kde(h, z, "ein")
    rc_a, aus_a, auf_a = kde(h, z, "aus")
    check(rc == 0 and rc_a == 0 and zustand_von(z) == [] and vorher_text(h) is None
          and not [a for a in auf_a if a.endswith("enable dms.service") and "is-enabled" not in a],
          "C: bei Alpe 1.0 schaltet «aus» die Unit von 1.0 nicht wieder ein; die Datei geht trotzdem weg",
          [rc, rc_a, zustand_von(z), vorher_text(h), auf_a, aus_a[-600:]])

    # ==== D: Abbruch an jeder Stelle von «ein» – fortsetzen, dann «aus» ==================================================
    for stelle in ("ein-nach-temp", "ein-nach-festhalten", "ein-nach-mask", "ein-nach-dms", "ein-dropin-temp",
                   "ein-nach-dropin"):
        h, sich, z = baum_neu("d-" + stelle)
        s0 = baeume.stand(h, sich)
        rc1, aus1, _ = kde(h, z, "ein", ALPE_KDE_ABBRUCH=stelle)
        rc2, aus2, auf2 = kde(h, z, "ein")
        text = vorher_text(h) or ""
        dropin_reste = [n for n in os.listdir(os.path.dirname(os.path.join(h, KDE_CONF))) if n.endswith(".neu")] \
            if os.path.isdir(os.path.dirname(os.path.join(h, KDE_CONF))) else []
        ok_ein = (rc1 == 9 and rc2 == 0 and "dms.service=an\n" in text and "plasmashell=zugelassen\n" in text
                  and zustand_von(z) == ["an-alpe.service", "maske-plasma-plasmashell.service"] and reste(h) == []
                  and os.path.isfile(os.path.join(h, KDE_CONF)) and dropin_reste == []
                  and "Environment=QT_QPA_PLATFORMTHEME=kde" in open(os.path.join(h, KDE_CONF), encoding="utf-8").read())
        rc3, aus3, auf3 = kde(h, z, "aus")
        ok_aus = rc3 == 0 and zustand_von(z) == ["an-dms.service"] and vorher_text(h) is None
        check(ok_ein and ok_aus and baeume.unterschiede(s0, baeume.stand(h, sich)) == []
              and not fallen_von(auf2 + auf3),
              "D: Abbruch in «ein» %s – das nächste «ein» setzt fort, die Datei hält den Zustand vor dem ersten «ein», "
              "keine Temp-Reste; «aus» stellt ihn wieder her; Sicherungen unverändert" % stelle,
              [rc1, rc2, rc3, text, zustand_von(z), reste(h), aus1[-300:], aus2[-300:], aus3[-400:]])

    # ==== E: Abbruch an jeder Stelle von «aus» – fortsetzen ==============================================================
    for stelle in ("aus-nach-plasma", "aus-nach-alpe", "aus-nach-dms", "aus-nach-dropin"):
        for maskiert in (False, True):
            h, sich, z = baum_neu("e-%s-%d" % (stelle, maskiert), plasma_maskiert=maskiert)
            s0 = baeume.stand(h, sich)
            kde(h, z, "ein")
            rc1, aus1, _ = kde(h, z, "aus", ALPE_KDE_ABBRUCH=stelle)
            noch_da = vorher_text(h) is not None
            rc2, aus2, auf2 = kde(h, z, "aus")
            erwartet = ["an-dms.service"] + (["maske-plasma-plasmashell.service"] if maskiert else [])
            check(rc1 == 9 and noch_da and rc2 == 0 and zustand_von(z) == erwartet and vorher_text(h) is None
                  and baeume.unterschiede(s0, baeume.stand(h, sich)) == [] and not fallen_von(auf2),
                  "E: Abbruch in «aus» %s (plasmashell vorher %s) – die Datei bleibt bis zum Ende, das nächste «aus» "
                  "stellt den Zustand wieder her" % (stelle, "maskiert" if maskiert else "zugelassen"),
                  [rc1, noch_da, rc2, zustand_von(z), aus1[-300:], aus2[-500:]])

    # ==== F: Wiedereinschalten scheitert – die Datei bleibt, Rückgabewert 1; danach gelingt es ===========================
    h, sich, z = baum_neu("f")
    kde(h, z, "ein")
    rc1, aus1, _ = kde(h, z, "aus", ATTRAPPE_SCHEITERT="enable dms.service")
    da1 = vorher_text(h) is not None
    rc2, aus2, _ = kde(h, z, "aus")
    check(rc1 == 1 and da1 and "liess sich nicht wieder einschalten" in aus1 and rc2 == 0
          and zustand_von(z) == ["an-dms.service"] and vorher_text(h) is None,
          "F: scheitert «enable dms.service», bleibt die Datei und «aus» endet mit 1; der nächste Lauf stellt wieder her",
          [rc1, da1, rc2, zustand_von(z), aus1[-500:], aus2[-400:]])

    # ==== G: «alpe entfernen --check» – Probelauf nennt den Zustand, ändert nichts (ganzer Baum samt Zeiten) =============
    h, sich, z = baum_neu("g")
    kde(h, z, "ein")
    ganz = baeume.stand(h)
    rc, aus, auf = entfernen(h, z, "--alles", "--check")
    check(rc == 0 and baeume.unterschiede(ganz, baeume.stand(h)) == []
          and "Zustand vor «alpe kde ein» (~/.config/alpe/kde-vorher): dms.service=an plasmashell=zugelassen" in aus
          and not fallen_von(auf),
          "G: «alpe entfernen --alles --check» nennt den Zustand vor «alpe kde ein» und lässt den ganzen Baum samt Zeiten und "
          "die Attrappe unverändert", [rc, baeume.unterschiede(ganz, baeume.stand(h))[:8], aus[-1200:], fallen_von(auf)])

    # ==== H: «alpe entfernen --alles --ja» unter KDE – stellt wieder her, die Datei geht erst danach ====================
    for maskiert in (False, True):
        h, sich, z = baum_neu("h-%d" % maskiert, plasma_maskiert=maskiert)
        kde(h, z, "ein")
        s0 = baeume.stand(h, sich)
        dms_vor = baeume.stand(h, [".config/dms", ".local/state/dms", ".cache/dms"])
        rc, aus, auf = entfernen(h, z, "--alles", "--ja")
        erwartet = ["an-dms.service"] + (["maske-plasma-plasmashell.service"] if maskiert else [])
        start = "systemctl --user start %s" % ("dms.service" if maskiert else "plasma-plasmashell.service")
        # Plan 7.11 (D3.5, neu gefasst mit Nr. 158 (3)): mit «vorher an» genau ein «enable dms.service», sonst kein Aufruf,
        # der dms.service ändert oder anhält
        dms_aendern = [a for a in auf if "dms.service" in a and " is-enabled " not in a and " is-active " not in a
                       and not a.startswith("systemd-run ") and not a.endswith("start dms.service")]
        check(zustand_von(z) == erwartet and vorher_text(h) is None and start in auf
              and dms_aendern == ["systemctl --user enable dms.service"]
              and baeume.unterschiede(s0, baeume.stand(h, sich)) == []
              and baeume.unterschiede(dms_vor, baeume.stand(h, [".config/dms", ".local/state/dms", ".cache/dms"])) == []
              and not fallen_von(auf),
              "H: «alpe entfernen --alles» unter KDE bei DMS erkannt (plasmashell vorher %s) – dms.service wieder ein, "
              "plasmashell wie vorher, am Schluss startet %s; Datei weg, Sicherungen und Ordner von DMS unverändert"
              % ("maskiert" if maskiert else "zugelassen", "DMS" if maskiert else "Plasma"),
              [rc, zustand_von(z), vorher_text(h), auf[-10:], aus[-1500:], baeume.unterschiede(s0, baeume.stand(h, sich))])

    # ==== I: «alpe entfernen --alles» ausserhalb von KDE – nichts stellt wieder her, die Datei bleibt ===================
    h, sich, z = baum_neu("i")
    kde(h, z, "ein")
    datei_vor = baeume.stand(h, [VORHER])
    rc, aus, auf = entfernen(h, z, "--alles", "--ja", desktop="Hyprland")
    check(baeume.unterschiede(datei_vor, baeume.stand(h, [VORHER])) == []
          and "bleibt: ~/.config/alpe/kde-vorher" in aus and not fallen_von(auf),
          "I: «alpe entfernen --alles» unter Hyprland – ~/.config/alpe/kde-vorher bleibt unverändert und wird genannt",
          [rc, baeume.unterschiede(datei_vor, baeume.stand(h, [VORHER])), aus[-1200:]])

    # ==== K (Nachbesserung, Befund 1a): «ein» wirkt schon (Stand vor der Datei) – Zustand «unbekannt», «aus» wie bisher ====
    h, sich, z = baum_neu("k", plasma_maskiert=True, dms_an=False)
    open(os.path.join(z, "an-alpe.service"), "w").close()
    rc, aus, auf = kde(h, z, "ein")
    text = vorher_text(h) or ""
    rc_a, aus_a, auf_a = kde(h, z, "aus")
    check(rc == 0 and "plasmashell=unbekannt\n" in text and "dms.service=unbekannt\n" in text
          and "wirkt schon" in aus and rc_a == 0 and "systemctl --user unmask plasma-plasmashell.service" in auf_a
          and not [a for a in auf_a if a.endswith("enable dms.service") and "is-enabled" not in a]
          and zustand_von(z) == [] and vorher_text(h) is None,
          "K: wirkt «ein» schon (plasmashell maskiert, alpe.service an), hält «ein» «unbekannt» fest – «aus» lässt "
          "plasmashell wieder zu und schaltet dms.service nicht ein (rot auf aea064c: «maskiert» festgehalten, nach «aus» "
          "ohne Oberfläche)", [rc, text, aus[-400:], rc_a, auf_a, zustand_von(z)])

    # ==== L (Befund 1b): bei «ein» Alpe 1.0 (Merkmal), bei «aus» nicht mehr – nichts wiederhergestellt ===================
    h, sich, z = baum_neu("l", plasma_maskiert=True, merkmal=True)
    rc, aus, auf = kde(h, z, "ein")
    text = vorher_text(h) or ""
    shutil.rmtree(os.path.join(h, "dux-shell"))
    rc_a, aus_a, auf_a = kde(h, z, "aus")
    check(rc == 0 and "zu10=ja\n" in text and rc_a == 0 and "systemctl --user unmask plasma-plasmashell.service" in auf_a
          and not [a for a in auf_a if a.endswith("enable dms.service") and "is-enabled" not in a]
          and zustand_von(z) == [] and vorher_text(h) is None,
          "L: gehörte dms.service bei «ein» zu Alpe 1.0 (zu10=ja), stellt «aus» nichts wieder her, auch wenn das Merkmal "
          "inzwischen fehlt – plasmashell wieder zugelassen, die Unit von 1.0 bleibt aus (rot auf aea064c)",
          [rc, text, rc_a, auf_a, zustand_von(z), aus_a[-500:]])

    # ==== M (Befund 2): plasmashell bleibt maskiert, keine andere Oberfläche eingeschaltet – Alpe nicht anhalten =========
    for name_m, extra in (("dms.service vorher aus", {}), ("enable scheitert", {"ATTRAPPE_SCHEITERT": "enable dms.service"})):
        h, sich, z = baum_neu("m%d" % len(name_m), plasma_maskiert=True, dms_an=(name_m != "dms.service vorher aus"))
        kde(h, z, "ein")
        rc, aus, auf = kde(h, z, "aus", "--jetzt", **extra)
        rc_p, aus_p, auf_p = kde(h, z, "plasma-jetzt")
        angehalten = [a for a in auf + auf_p if a.startswith("systemd-run ") or " stop " in a or " start " in a]
        check(not angehalten and "Alpe läuft bis zum Abmelden weiter" in aus and rc_p == 1
              and rc == (1 if extra else 0)
              and "Alpe läuft bis" in aus_p and "maske-plasma-plasmashell.service" in zustand_von(z),
              "M (%s): bleibt plasmashell maskiert und ist keine andere Oberfläche eingeschaltet, halten «aus --jetzt» und "
              "«plasma-jetzt» Alpe nicht an (rot auf aea064c: Alpe angehalten, plasmashell maskiert – keine Oberfläche)"
              % name_m, [rc, aus[-500:], rc_p, aus_p[-300:], angehalten])

    # ==== N (Auflagen der Prüfung zu b6fac9a) ============================================================================
    # Befund 3: eine fremde kde.conf (anderer Inhalt) heisst nicht «ein wirkt schon»; die eigene allein (etwa von «alpe
    # umzug») schon
    inhalt_eigen = ("# Angelegt von «alpe kde ein», entfernt von «alpe kde aus» (Alpe, Plan 2.2)\n[Service]\n"
                    "Environment=QT_QPA_PLATFORMTHEME=kde\n")
    for name_n, inhalt, erwartet in (("fremd", "[Service]\nEnvironment=QT_QPA_PLATFORMTHEME=kde\n", "zugelassen"),
                                     ("eigen", inhalt_eigen, "unbekannt")):
        h, sich, z = baum_neu("n-" + name_n)
        baeume.datei(h, KDE_CONF, inhalt)
        rc, aus, auf = kde(h, z, "ein")
        check(rc == 0 and ("plasmashell=%s\n" % erwartet) in (vorher_text(h) or ""),
              "N: eine %s kde.conf vor «ein» – plasmashell «%s» festgehalten" % (
                  "fremde (anderer Inhalt)" if name_n == "fremd" else "eigene (Inhalt wie «alpe kde ein»)", erwartet),
              [rc, vorher_text(h), aus[-400:]])
    # Befund 4: nach einem Abbruch in dropin_anlegen räumt auch «aus» den Temp-Rest weg
    h, sich, z = baum_neu("n-rest")
    rc1, _, _ = kde(h, z, "ein", ALPE_KDE_ABBRUCH="ein-dropin-temp")
    rc2, aus2, _ = kde(h, z, "aus")
    d = os.path.dirname(os.path.join(h, KDE_CONF))
    check(rc1 == 9 and rc2 == 0 and not os.path.exists(d),
          "N: Abbruch in dropin_anlegen, danach «aus» – kein kde.conf.<PID>.neu bleibt, der leere Ordner geht weg",
          [rc1, rc2, os.listdir(d) if os.path.isdir(d) else None, aus2[-300:]])
    # Befund 2: der Probelauf von «alpe entfernen» verspricht bei zu10=ja keine Wiederherstellung
    h, sich, z = baum_neu("n-check", merkmal=True)
    kde(h, z, "ein")
    shutil.rmtree(os.path.join(h, "dux-shell"))
    rc, aus, auf = entfernen(h, z, "--alles", "--check")
    check("gehört bei «ein» oder jetzt zu Alpe 1.0, nicht wiederhergestellt" in aus and "stellt wieder her" not in aus,
          "N: «alpe entfernen --check» nennt bei zu10=ja keine Wiederherstellung", aus[-1200:])

    # ==== J: Schutzlisten – alpe backup und alpe restore lassen die Datei aus, entfernen.sh führt sie als Sicherung ======
    alpe_text = open(os.path.join(REPO, "tools", "alpe"), encoding="utf-8").read()
    ent_text = open(os.path.join(REPO, "tools", "entfernen.sh"), encoding="utf-8").read()

    def bash_liste(text, name):
        import re
        import shlex
        m = re.search(r"^%s=\((.*?)\)" % name, text, re.M | re.S)
        return shlex.split(m.group(1)) if m else []
    check(".config/alpe/kde-vorher" in bash_liste(alpe_text, "BACKUP_SKIP")
          and ".config/alpe/kde-vorher" in bash_liste(alpe_text, "RESTORE_SKIP")
          and "kde-vorher" in bash_liste(ent_text, "SICHERUNGEN"),
          "J: kde-vorher in BACKUP_SKIP und RESTORE_SKIP (tools/alpe) und in SICHERUNGEN (tools/entfernen.sh)",
          [bash_liste(alpe_text, "BACKUP_SKIP"), bash_liste(alpe_text, "RESTORE_SKIP")])
finally:
    for h in heime:
        shutil.rmtree(h, ignore_errors=True)
    shutil.rmtree(tmp, ignore_errors=True)

print("%s: %d Fehler" % (os.path.basename(__file__), failures))
sys.exit(1 if failures else 0)
# alpe-namen-ausnahme: umzug-ende
