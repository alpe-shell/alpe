# Phase A – Plan zur Umsetzung (Alpe 1.1 «Zugerberg»)

Stand: 21. November 2026, Branch `phase-a`. **Freigegeben am 21.11.2026** mit den Entscheiden in 0.4. Grundlage: `docs/plan/phase-a.md`, `CLAUDE.md`,
`KONTEXT.md`, Erkundung von `~/alpe` (Commit c988364) und `~/dux-shell` (Branch `alpe` =
v2.1.2 + 2 Schichten). Umgesetzt bis D6 (Halt), siehe «Stand»; Entscheide nach D3 in 0.7, nach D6 in 0.8 (D7 wieder
aufgenommen, Abschnitt 2.3); offene Einzelfälle in
`docs/plan/offene-faelle.md`.

---

## Stand (12.12.2026: letzter Halt auf `840419b` bestanden (am 12.12.2026 gepusht, CI ganz grün, Lauf 48896908490); Nachtlauf vom 14.12.2026 begonnen: Entscheide 0.8 Nr. 162 eingetragen, B-11 als Nächstes; davor Halt auf `1b39d13` bestanden (am 10.12.2026 gepusht, CI ganz grün, Lauf 48610808274); Nachtlauf vom 13.12.2026: `phase-a-mac` (`1c64fdf`, CHANGELOG 1.1) zusammengeführt (`a31822e`), Entscheide 0.8 Nr. 161 umgesetzt (Teile 0–6 abgenommen, Spitze vor diesem Plan-Commit `860dadf`, nicht gepusht; Release-Blocker B-11 zu `alpe entfernen` im lokalen Bericht geparkt), Haltprüfung im lokalen Bericht; davor Halt auf `a5643c9` bestanden und auf `f930468` bestanden (am 08.12.2026 gepusht) und auf `59fe68a` bestanden (am 08.12.2026 gepusht); Nachtlauf vom 12.12.2026: `phase-a-mac` zusammengeführt (`ff36c92`), Entscheide 0.8 Nr. 160 umgesetzt, CI-Ursache behoben (`b6d6538`, `/var/empty` fehlt auf Ubuntu), Abspaltungsnachweis und Erhebung der persönlichen Werte im lokalen Bericht, Werteprüfung um den Namen des Home-Ordners ergänzt, Spitze vor diesem Plan-Commit `834563f` (nicht gepusht), Haltprüfung auf der Spitze im lokalen Bericht; Nachtlauf vom 11.12.2026 (PC): Paket 1.1 für die KDE-VM gebaut, `tools/release-pruefen.sh`, Umzug bei Basisordnern in einer Sicherung, Doku «Plugins anpassen» und «Nach einem Qt-Update», kleine Punkte; Nachtlauf am Mac vom 11.12.2026 auf `phase-a-mac`: Entscheide 0.8 Nr. 159 im Plan und im Code, Falle der Ladegrenze in `alpe doctor` behoben, CI des Pushs von `f930468` gelesen (Job «tests» rot, für den PC geparkt), `alpe-shell` 1.1 in mock gebaut, Haltprüfung in der Mac-Form im lokalen Bericht; Nachtlauf vom 10.12.2026: Entscheide zu den geparkten Fragen in 0.8 Nr. 158 umgesetzt, CI des Pushs (Temp-HOME für die Tests von «alpe einrichten» unter Hyprland in `tools/test.sh`), Reste aus «Offen notiert» (Texte nach einem Umzug von DMS, Reste ohne Protokoll, Probelauf Hyprland), Haltprüfung auf der Spitze im lokalen Bericht; Nachtlauf vom 09.12.2026 samt Fortsetzung: Entscheide zu den geparkten Fragen in 0.8 Nr. 157 umgesetzt (samt Nachtrag (11)–(13)), CI, kleine Entscheide im Code, **reines DMS von Alpe 1.0 unterscheiden (7.11, D3.1–D3.7) und frisches Hyprland einrichten (7.12, D4.1–D4.6) fertig**, Halt auf `59fe68a` bestanden; Nachtlauf vom 08.12.2026: Entscheide zu den geparkten Fragen in 0.8 Nr. 156, 6.4 und Abschnitt 7 danach berichtigt, Mac-Stand aufgenommen, CI-Ursachen behoben, **F2.5 und F2.6 fertig**, Entscheide Nr. 156 im Code umgesetzt, Erhebungen zu reinem DMS und frischem Hyprland, Halt auf `147cb51` bestanden; Nachtlauf vom 07.12.2026: Entscheide zu den geparkten Fragen in 0.8 Nr. 155, Abschnitt 7 danach berichtigt, Nachträge zu F1, Testzeit verkürzt, **F2 umgesetzt** (F2.0–F2.4 abgenommen, F2.5 und F2.6 nach zwei Runden mit offenen Punkten im lokalen Bericht), **CI-Job «fedora»** und **Versionssprung auf 1.1** (`636ec6d`) abgenommen, Halt auf `142027d` bestanden; Nachtlauf vom 06.12.2026: Entscheide zu den geparkten Fragen in 0.8 Nr. 154, Abschnitt 7 und 0.6 Nr. 1 danach berichtigt, F1.9c bis F1.13 abgenommen – **F1 fertig**, Halt auf `2e24835` bestanden; Nachtlauf vom 05.12.2026: Entscheide zu den geparkten Fragen in 0.8 Nr. 153, F1.4–F1.9 abgenommen, Halt auf `3030bf1` bestanden; Nachtlauf vom 04.12.2026: Entscheide zu F1 in 0.8 Nr. 152, Bestandsliste und Aufteilung von F1 in 7.9 und 7.10, Fedora-Dateien nachgeführt, F1.0–F1.3b abgenommen, Halt auf `929489a` bestanden; Nachtlauf vom 03.12.2026: Nachträge zu E4 (N1–N6) und Lizenzpunkte 2.1–2.4 erledigt, Halt auf `ac84018` bestanden, F1 aufgeteilt; E1–E2 umgesetzt, E3 am Mac, E4: E4.1, E4.4–E4.6, E4.18a, E4.1b, E4.8a–E4.8d, E4.8b-2, E4.11-0, E4.15-0, E4.15a, E4.15b, E4.15c, E4.15a-2, E4.8a-2, V2, E4.2, E4.3, E4.3b, E4.7, E4.12a, E4.12b, E4.14a, E4.14b, E4.3c, E4.8a-3, E4.14c, E4.12c, E4.12d, E4.11, E4.8c-2, E4.8d-2, E4.16, E4.9, E4.13, E4.10, E4.8c-3, E4.17, E4.18 erledigt – **E4 fertig** (Nachtlauf vom 02.12.2026), Halt nach E4 auf `35ee317` bestanden; die geparkten Fragen dazu entschieden in 0.8 Nr. 151)

### Erledigt

| Commit | Inhalt | Prüfung |
|---|---|---|
| A0, A1, B1–B3 | Plan, CI, Einverleiben (vor dieser Sitzung) | – |
| `19fc86b` | Plan 6.8 (`alpe-dienst` startet keine systemd-Units), `CLAUDE.md`: kein `pkill` | – |
| `ee40068` | Ladeprüfung der ganzen Shell (`entwicklung/ladepruefung/`) | – |
| `012a459` | **C1** Ursprungs-Infrastruktur entfernt (Installer `duxinstall`, Installationsassistent in `internal/tui`, Pre-Commit, Beispiel-Plugins, Entwicklerskripte), `go.mod` bereinigt | test.sh grün, Ladeprüfung KWin/Hyprland ohne Neues |
| `5caf121` | Grundlinien der Ladeprüfung: KWin 30, Hyprland 39 Einträge (je 3 Läufe) | – |
| `eb97e37` | **C2** niri entfernt (Shell und Dienst) | test.sh grün |
| `e175ce4` | **C3** mango, sway, scroll, miracle, labwc, umbriel, river entfernt; nur noch Hyprland und KWin; `doctor` kennt KWin | test.sh grün |
| `2c92ce4` | Ladeprüfung vergleicht ohne Zeilennummern | Endstand: test.sh grün; Ladeprüfung KWin 30/30, Hyprland 39/39, nichts neu |
| `f6b06c7` | Plan 0.5 (Entscheide nach C3), C5, offene Fälle | – |
| `9c008a6` | **C4** Greeter | je Commit: test.sh grün, go/Node-Tests mit denselben bekannten Fehlschlägen, Ladeprüfung KWin + Hyprland ohne Neues |
| `f1b6842` | **C4** Aktualisierungs-/Versionshinweise, Willkommen | dito |
| `7043bb7` | **C4** Version allein aus `Brand.qml` (Makefile per ldflags, `tests/test_version.py`) | dito |
| `95744af` | **C4** Plugin- und Theme-Browser samt Registern | dito (KWin im 2. Lauf, siehe offene Fälle) |
| `4580f06` | **C4** Tailscale (go.mod −17 Module) | dito; Grundlinien KWin 29, Hyprland 38 |
| `10c0e1b` | **C4** `internal/distros`, `update`/`migrate`/`setup`/`switch`; neu `internal/osinfo` | dito |
| `bb67ffe` | **C4** Übersetzungen nur de (+ en als Quelltexte) | dito |
| `f631f56` | **C4** VS-Code-Farbschema (vsix) | dito |
| `c88c3f3` | **C4** Community-Links und Assets des Ursprungs | dito |
| `ae2a925` | **C5** Fensterregel-Editor ohne niri/Mango | dito, zusätzlich qmllint |
| `8cb116f` | **C5** Tastenkürzel-Editor ohne niri/Mango | dito |
| `e6c7d59` | **C5** Arbeitsflächen-Umschalter: Zieh-Pfad, Übersichts-Pille | dito |
| `5a3e441` | Plan 0.6 (Mac-Test): `alpe.service` auch unter Hyprland, Umzug 7.4 | – |
| `4c43cdb` | Einstellungssuche: abgebaute Karten (SettingsSearchRegistration) | test.sh grün, Node-Test neu, Ladeprüfung KWin + Hyprland ohne Neues |
| `ca4fadc` … `918a7d7` | **C6** leere Übersichts-Funktionen, `fullscreenAutoHide`, `_bindsStale`, `duxinstall`-Logger, tote Entwicklerwerkzeuge (5 Commits) | je Commit test.sh grün, Go/Node wie bekannt, Ladeprüfung (siehe Halt-Meldung) |
| `51f6c6a` | **D1** Go-Modulpfad `github.com/alpe-shell/alpe/core` | dito |
| `d6d0408` | **D1** `alpe-dienst`, Socket `alpe-<pid>.sock`, `ALPE_*`, Kürzel-Aktionen `alpe-dienst ipc …` (alte gelten beim Einlesen weiter) | dito, Node-Test neu |
| `0b6325a` | **D1** Plan 6.8: kein Start/Stopp/Neustart von Units; Neustart über `alpe restart` | dito, Go-Tests neu |
| `1c1602c` | **D2** versteckte DMS-1.x-Ordnermigration entfernt | dito |
| `9cdc770` | **D2** `~/.config|state|cache/alpe` (Dienst, Oberfläche, Werkzeuge, die Shell-Dateien schreiben) | dito; Grundlinien: nur Pfade umbenannt |
| `1094e90` | **D2** System-Plugins `/usr/share/alpe/plugins` | dito |
| `95ce578` | **D2** `hypr/alpe/`, `require("alpe.…")`; versteckte ICC-Migration entfernt | dito |
| `bca3795` | **D3** App-ID `io.github.alpe_shell.Alpe`, D-Bus `….NMAgent`, `….KwinBridge` | dito |
| `d3343e9` | **D3** unbenutzte DMS-Logos im Dienst entfernt | dito |
| `0da9b8a` | **D4** KWin-Brücke `alpe-bridge.js`, Pfad `/AlpeBridge`, Kürzel `alpe-*`, `alpe-cmd-*` | ab hier je Commit test.sh grün (0.7 Nr. 6) |
| `dd31ebf` | **D5** Einstellungen: `dankLauncherV2*` → `launcher*`, `runMatugenTemplates`, `shellWindowsFloatingSeeded`, Werte `"dms"` → `"standard"`; Migration v43, `settings.v<alt>.json`; `design.py` benennt mit um | Test `tests/test_einstellungen.mjs` (1.0-Datei) |
| `f2a34f7` | **D6** Übersetzungen: 393 Begriffe entfernter Seiten weg (DCommon jetzt ausdrücklich ausgelassen) | dito |
| `204aaa7` | **D6** Übersetzungen: ss statt ß (79 Einträge) | dito |
| `bbb57be` | **D6** `Brand.apply` weg, «Alpe» direkt in Quelltexten und `de.json` | dito |
| `0515150` | **Fehler aus D2:** eigene Hyprland-Fensterregeln galten als fremd (`dms/windowrules`) | Test `tests/test_pfade.py` |
| `eab4f12` | **D6** Suchindex: Skript nachgerüstet, Index neu erzeugt | dito |
| `15b2072` | Reste aus D1: `ALPE_LOG_*` im Dienst, `alpe-dienst auth sync`, Rückfall `brand.Binary` | Go wie bekannt |
| `b7c73d8` | **D6** Dienst: Hilfe, Meldungen, Mitteilungs-Absender, Terminaltitel | Go wie bekannt (Tests angepasst) |
| `7be57f9` | **D6** Alpe-Zeichen unter eigenem Dateinamen, `dank.svg` weg | dito |
| `b53ecd3` | **D6** Über-Seite: Beschreibung, Herkunft, Lizenz | dito |
| `713749c`, `17a5f36` | **D6** übrige Oberflächentexte (Kürzelkategorie, `dms setup`-Hinweise, Plugin-Basisversion, Kopfzeilen, Testmitteilungen) | dito; Node-Tests config-include, plugin-reload, settings-search-cards neu in test.sh |
| `459a476` | Ladeprüfung auf dem Endstand: KWin 29/29, Hyprland 38/38, nur die 2 geänderten Meldungen; Grundlinien nachgeführt | – |
| | **D7** (Entscheide 0.8 Nr. 20–24, Commits nach 2.3.5; Hash siehe `git log`) | |
| D7.G | `tools/neue-dateien-pruefen.sh` in test.sh: rot bei neuen Dateien > 1 MB oder ELF gegenüber `origin/phase-a` (auch vorgemerkt und unversioniert-nicht-ignoriert) | Test `tests/test_neue_dateien.py` |
| D7.N | Alle Node-Tests der Oberfläche in test.sh (`tools/node-tests.py`), feste Liste der 10 bekannten Fehlschläge `tests/data/node-bekannte-fehlschlaege.txt`; neuer Fehlschlag = rot | Test `tests/test_node_tests.py` |
| D7.0 | Werkzeug `entwicklung/umbenennen/umbenennen.py` (Tabellen je Bereich, Probelauf, `--liste`, Kollisionsprüfung gegen Repo, Qt, Quickshell); `tools/namen-pruefen.sh` mit Ausnahmeliste `tools/namen-ausnahmen.txt` (Fristen), in test.sh nur meldend. Ausgangswert: 4048 Fundstellen in 596 Dateien | Test `tests/test_umbenennen.py` |
| D7.1 | Plugin-Beschreibung: `requires_alpe` (gegen `Brand.version`, Hinweis statt Ladesperre), `requires_dms` nicht mehr gelesen; alpeSport `bar-widget`; Alpe-Plugins `requires_alpe: >=1.0` (G1 hebt auf 1.1); Tabelle `d7-1-plugins.tsv` | plugin-reload-Test angepasst |
| D7.2a | Module nur per `git mv` (463 Dateien, inhaltlich unverändert): `DCommon/` → `Alpe/`, `Modules/DDash/` → `Alpe/Dash/`, `DBar` → `Bar`, `DIsland` → `Island`, `Modals/DLauncherV2` → `Modals/Launcher`, Harness-Ordner; Symlinks unter den alten Pfaden (Tabelle `d7-2a-module.tsv`) | test.sh grün |
| D7.2b | Alle Importe auf `qs.Alpe.*`, `qs.Modules.Bar`/`Island`, `qs.Modals.Launcher` samt relativer Pfade (Shell, Plugins, Harnesse, Tests, Makefile, doctor, Grundlinien); Symlinks weg; 115 `D*`-Typen (124 Dateien): 95 Bibliothek → `Alpe*`, 18 intern ohne «D», `DToplevels` → `Toplevels`, `DSearchService` → `FileSearchService` (`DMS*` bleibt für D7.4/D7.5); Importname `DCommon` → `Alpe`; 88 Übergangs-Hüllen `shell/DCommon/Widgets/` (erzeugt von `d7-2b-huellen.py`, Ausnahmeliste Frist D7.8); `namen-pruefen` meldet auch Importe über `qs.DCommon` (Tabelle `d7-2b-importe.tsv`) | test.sh grün; Namensprüfung 4042 Fundstellen, kein `qs.DCommon` ausserhalb der Hüllen; Ladeprüfung KWin auf diesem Stand: 29/29, nichts neu, nichts weg (0.8 Nr. 28) |
| D7.3a | claudeCodeUsage 1.3.6 (MIT, Nicolas Bellamy) nach `plugins/claudeCodeUsage/`: `Dank*` → `Alpe*` aus `qs.Alpe.Widgets`, `bar-widget`, `requires_alpe: >=1.0`, README mit Herkunft, NOTICE; ohne `.git`, `.github` und Bildschirmfoto; nicht automatisch eingeschaltet; eigene Tests in test.sh | test.sh grün (QML der Plugin-Seiten nicht geladen) |
| D7.3b | `docs/plugins-anpassen.md` für hueManager und sathiAi; ausserhalb des Repos: `~/alpe-plugins` (lokal, Branch `main`, Commit `88b4806`, kein Remote) mit calculator 0.3.5 (AGPL-3.0 unverändert, `CHANGES.md`, Kopfvermerk; `alpe-dienst cl copy`, `requires_alpe`) | test.sh grün; Node-Tests des calculator grün |
| D7.N2 | `namen-pruefen` meldet die 115 alten `D*`-Typnamen (`tools/namen-verboten.txt`, ganze Bezeichner, auch in Dateinamen); Hüllen unter `shell/DCommon/Widgets/` bis D7.8 ausgenommen (0.8 Nr. 34) | Test in `tests/test_umbenennen.py`; kein Fund ausserhalb der Ausnahmen |
| D7.4 | Schnittstelle Dienst ↔ Oberfläche: `ShellBackend`, `BackendNetworkService` (Dateien), `backendBin`, `checkBackendCapabilities`, `backendReachable`; JSON `fragmentStatus`, `bindsAfterFragment`/`rulesAfterFragment`, `bindsFragmentIncluded`/`rulesFragmentIncluded` samt Go-Typen (`FragmentStatus`, `BindsFragmentStatus` …); Kürzel-Quelle `"shell"`/`"shell-default"`, `isShellManaged` (Tabelle `d7-4-schnittstelle.tsv`, 823 Ersetzungen in 128 Dateien) | test.sh grün; Go-Tests keybinds, windowrules, configfrag, cmd grün |
| D7.5a | Oberfläche: `ShellMain.qml`/`ShellIpc.qml`; 64 Bezeichner `dankBar…`/`dankDash…`/`dankIsland…`/`dankLauncherV2…`/`DankDot` ohne Marke (alte Einstellungsschlüssel der Migration bleiben); Kürzel-Aktionen `isShellAction`, `SHELL_ACTION_ARGS` …, Aktionsart **`"shell-action"`** statt des geplanten `"shell"` (schon vergeben für `spawn_shell`; Kollision von 2.3.2 übersehen); `DLogoShape.js` → `LogoShape.js` (0.8 Nr. 35) (Tabelle `d7-5-oberflaeche.tsv`, 530 Ersetzungen in 46 Dateien) | test.sh grün |
| D7.5b | Notizblock: Anbindung an `dankNotepadModule` samt nur davon gespeister Vorschau weg (`SESSION_BACKED_PLUGIN_IDS` in `SettingsStore.js` bleibt für Altdaten); «Create»-Knopf (Wallpaper creator), `dms://wallpaper/install/` in Shell und `alpe-dienst open`, Installations-Nutzlast in `MaterialWallpaper.js`; Doku-Links (`Site.qml`, Go-Paket `internal/site`, doctor-URLs, Hilfetexte, Autostart-Hinweis, Themen-Fehlermeldung); adw-gtk3-Link auf die Projektseite | test.sh grün |
| – | Plan: Entscheide nach D7.5 (0.8 Nr. 36–40), `offene-faelle.md` (Markdown-Vorschau vor G1, Hinweis bei veralteter Benutzerkopie), `CLAUDE.md` (Go-Modul-Cache) | – |
| D7.6 | Gespeicherte Kennungen: Starter-Einträge `alpe_*`, Seiten-IDs `bar…`/`dash` (Selbst-Aliasse und Aliasse `dank_island`/`dankdot` weg), Logo-Modus `"alpe"`, Material-Vorlage «Alpe» mit Form `alpeLogo`, matugen-Spec `"alpe"` (`SpecAlpe`), IPC-Ziel `dankdash` weg (Tabelle `d7-6-kennungen.tsv`, 142 Ersetzungen in 30 Dateien). **Migration v44** (Einstellungen) und **Session v8** über `Common/settings/Namen44.js`; Sicherung `settings.v<alt>.json` wie in D5, neu auch `session.v<alt>.json`; `design.py` führt dieselben Tabellen, `design/kde` auf v44. **Alpe-Zeichen:** `Alpe/Widgets/LogoShape.js` ist die einzige Quelle der Pfaddaten (Vielecke); daraus die Form `alpeLogo` (Material-Vorlage), der Logo-Modus (zeichnet die Form statt die SVG-Datei zu laden) und die beiden SVG-Dateien (byte-gleich, vom Test geprüft). Übersetzungsbegriff «Dank» weg, Suchindex neu erzeugt | Tests `tests/test_einstellungen.mjs` (Datei aus 1.0 und auf v43, Session), `tests/test_logoform.mjs`, `tests/test_design.py`; test.sh grün; Go `internal/matugen` wie bekannt; Namensprüfung 2665 |
| D7.6 (Nachtrag) | Session-Migration v8 mit Dateitest (`session.json` aus 1.0, Sicherung `session.v7.json`, zweiter Lauf), migrierter Stand wird gleich geschrieben; v44 zieht die Seiten-IDs in `settingsHiddenPages` mit; Prüfung aller in D7 umbenannten Kennungen auf gespeicherte Vorkommen (0.8 Nr. 41–42) | test.sh grün; Go: die drei bekannten Fehlschläge (0.8 Nr. 43) |
| D7.7a | Restliche `"dms"`-Werte (0.8 Nr. 38): Kürzel-Kategorie «Alpe» bekommt ihren Platz in der Reihenfolge (stand vorher unter `"dms"` und fiel damit ans Ende), `"dms"` bleibt übergangsweise erkannt (Ausnahmeliste, Umzug-Ende); Prozessliste `isShell`, Neustart-Art `"shell"`; doctor `getShellVersion` (Tabelle `d7-7a-werte.tsv`, 27 Ersetzungen in 3 Dateien). Die übrigen Bezeichner der Oberfläche folgen als D7.7a2 | Test `tests/test_werte.py`; test.sh grün; go build/vet wie Ausgangsstand, Go-Tests `cmd` grün; Namensprüfung 2650 | D7.7a2 |
| D7.7a2 | Übrige Bezeichner der Oberfläche: 60 Bezeichner `dms…`/`Dms…` → `shell…`/`backend…`, Kalender `dank…` → `dux…` (`CalendarDuxBackend.qml`), **Layer-Namensräume `dms:…` → `alpe:…`** (`dms:dankisland` → `alpe:island`; Dienst schneidet `alpe:` ab), `app-alpe-…`, IPC-Antworten `ISLAND_…`/`DOT_…`, `ALPE_BAR_LAYER`/`ALPE_ISLAND_LAYER`, `alpe-open`, Kommentare (Tabelle `d7-7a2-oberflaeche.tsv`, 402 Ersetzungen in 138 Dateien). Ausnahmeliste: PAM in `shell/` (E1), Lesen von 1.0-Kürzeln und -Anzeigeprofilen (Umzug-Ende), Scheintreffer `…dMs`. Folgen für F1/E3 in 2.3.5 | `tests/test_werte.py` erweitert; test.sh grün; go build/vet wie Ausgangsstand, Go-Tests `screenshot` grün; Namensprüfung 2231. QML-Laufzeit prüft die Ladeprüfung am Zwischenhalt | D7.7b |
| D7.6/D7.7 (Auflagen) | Go-Tests lesen die Oberfläche unter `shell/` statt am Ursprungspfad `quickshell/`: die drei bekannten Fehlschläge sind grün, der Katalogtest der Hyprland-Kürzel läuft jetzt mit (0.8 Nr. 49). `i18nsync.py`/`i18nsync_plugins.py` entfernt (kein Aufrufer in test.sh, Skripten oder CI); **Übersetzungen werden ab jetzt nur im Repo gepflegt** (`shell/translations/poexports/de.json`, Quelltexte `en.json`) | test.sh grün; Go-Tests ohne bekannte Fehlschläge; qmllint (Qt 6.12) über `shell/`: vor D7.7a wie danach dieselben Meldungen, keine neue (Zahl: 0.8 Nr. 63) |
| D7.7b1 | Cache `colors.json`/`typography.json`; matugen-Vorlagen `alpe.json`, `alpe-zed.json`, `alpe-emacs.el`, Abschnitte `[templates.alpe…]`; Vorlagen-Variablen `palette16`/`palette16term` (589 Stellen), **`dank16`/`dank16term` werden bis F1 zusätzlich mit denselben Werten eingespeist** (`withLegacyPaletteNames`, Ausnahmeliste Frist F1) (Tabelle `d7-7b1-vorlagen.tsv`, 654 Ersetzungen in 38 Dateien) | Go-Test `altnamen_test.go` (beide Namen identisch, eigene Palette gewinnt); test.sh grün; go build/vet wie Ausgangsstand; Go-Tests matugen, screenshot, cmd grün |
| D7.7b2 | Ausgabedateien für Fremdprogramme heissen `alpe*` (kitty, GTK, Alacritty, WezTerm, Ghostty, foot, Discord-Clients, pywalfox, fcitx5, KDE-Farbschema `AlpeMatugen*`, Zed «Alpe …», Emacs `alpe-emacs`), `design/kde` mit; `Theme.palette16`. **Übergang bis F1** (`altnamen.go`): alte Namen bleiben als Symlink bzw. zweite Fassung aktuell, solange es sie gibt; GTK- und KDE-Erkennung gelten auch für Einbindungen aus 1.0; `gtk.sh` erkennt Marken und Sicherungen aus 1.0. Neovim unverändert (Frage). Tabelle je Programm in 0.8 Nr. 48 (`d7-7b2-ausgaben.tsv`, 245 Ersetzungen in 36 Dateien, dazu `gtk.sh` und Dienst von Hand) | Go-Tests `altnamen_test.go` (kein alter Name → nichts; Link; zweite Fassung mit alten Namen; Erkennung); test.sh grün; go build/vet wie Ausgangsstand; Go-Tests matugen, config, cmd grün; Namensprüfung 1297 |
| D7.7b3 | Fensterregeln: Marke `-- ALPE-RULE:`, IDs `alpe-floating-windows`, `alpe-window-opaque`, automatische IDs `alpe_rule_N`. Dateien aus 1.0 (`-- DMS-RULE:`, alte IDs) werden gelesen und beim nächsten Schreiben ersetzt, ohne zweiten Eintrag (`windowrules.CurrentRuleID`; Ausnahmeliste Umzug-Ende) | Go-Test `providers/altnamen_test.go`; test.sh grün; go build/vet wie Ausgangsstand; Go-Tests windowrules, cmd grün |
| D7.7b4 | `packaging/alpe-open.desktop` (`Exec=alpe-dienst open %u`, ohne das Schema `dms://`) für die Auswahl «jedes Mal fragen» der Standardprogramme; Installation in E3, `mimeapps.list` in F1 (0.8 Nr. 50) | `tests/test_werte.py` (Name = Auswahl-Eintrag, `desktop-file-validate`); test.sh grün |
| – | Plan: Entscheide nach D7.7b (0.8 Nr. 57–63), F1-Tabellen 7.6/7.7, `offene-faelle.md` (Vencord), `CLAUDE.md` (qmllint in der Haltprüfung) | – |
| D7.7b5 | **Sicherungen aus 1.0 bleiben unverändert** (0.8 Nr. 57): `gtk-theme.dms-backup`, `icon-theme.dms-backup` werden nicht mehr umbenannt; gelesen wird der neue Name, sonst der alte, das Symbolthema einmal kopiert (Marke im Zustandsordner). Skripte in `shell/Common/settings/Sicherungen.js`; Ausnahmeliste: Sicherungen und Marken in `gtk.sh` mit Frist Umzug-Ende | Test `tests/test_sicherungen.mjs` (alte Sicherung nach jedem Zugriff unverändert: Inhalt, Zeit, Inode); test.sh grün |
| – | `shell/translations/WORKFLOW.md` entfernt, README des Übersetzungsordners: nur `de` und `en`, nur im Repo, kein externer Abgleich (0.8 Nr. 61); Ausnahmeliste: alte Ausgabenamen und GTK-Import mit Frist Umzug-Ende (0.8 Nr. 59), Neovim ohne offene Frage (0.8 Nr. 60) | test.sh grün |
| D7.7c | **Hotspot:** neu «Alpe Hotspot» (Kennung `alpe-hotspot`); die Verbindung aus 1.0 («DankMaterialShell Hotspot», `dms-hotspot`) wird erkannt und unter ihrem Namen weiter benutzt, es entsteht kein zweites Profil; gibt es beide, gewinnt die Alpe-Verbindung. **CUPS:** Besitzername der Abonnements = Benutzer des Prozesses (`os/user`, Rückfall `alpe`); beim ersten Abonnieren einmal `Get-Subscriptions`, gekündigt werden nur Abonnements des Besitzers `dms` mit den Ereignissen und dem Zustellweg (`ippget`, `dbus:`) des Dienstes, danach Marke `~/.local/state/alpe/cups-abos-1.0-gekuendigt`; bei Fehler keine Marke, nächster Start versucht es wieder. `pkg/ipp`: Request-Decoder liest die Abonnement-Gruppe, Attribut `notify-subscriber-user-name` (Tabelle `d7-7c-hotspot.tsv`) | Go-Tests mit **IPP-Attrappe** (HTTP-Server mit echtem Drahtformat, kündigen darf nur der Besitzer): `cups/legacy_subscriptions_test.go` (nur passende Abonnements, zweiter Lauf ohne Anfrage, Fehler → keine Marke, neue Abonnements gehören dem Benutzer), `network/…hotspot_altnamen_test.go`; test.sh grün; go build ohne Meldung, go vet wie Ausgangsstand (nur `internal/mocks`); Namensprüfung 1183 |
| D7.7d | Dienst: Paket `internal/dank16` → `internal/palette16` (Dateien per `git mv`), Befehl `alpe-dienst palette16` (Tabelle `d7-7d-palette16.tsv`, 43 Ersetzungen in 7 Dateien). Die alten Vorlagen-Namen `dank16`/`dank16term` in `internal/matugen` bleiben bis F1 | test.sh grün; go build ohne Meldung, go vet nur `internal/mocks`; Go-Tests palette16, matugen, cmd grün (abgeschottet) |
| D7.7e | Dienst intern: `internal/config`, `configfrag`, `luaconfig`, `keybinds`, `windowrules` – 50 Bezeichner ohne Marke (`appDir`, `LoadShellRules`, `ParseHyprlandKeysWithShell`, `ShellSeen`, `BindsLuaConfig` …; `dms.go` → `shellconfig.go`, `LocateShellConfig` sucht unter `quickshell/alpe` statt `quickshell/dms`), Tabelle `d7-7e-konfiguration.tsv` (243 Ersetzungen in 22 Dateien); Texte, Kommentare und Testdaten auf den gemeldeten Zeilen mit `texte-ersetzen.py` + `d7-7e-texte.tsv` (113 Zeilen). **Marken `-- ALPE_STARTUP_BEGIN/END`** (alte werden gelesen, geschrieben werden nur die neuen; heute liest sie nur die eigene Vorlage, in Dateien der Nutzer bleiben die alten als Kommentar stehen). **Sicherungsordner `.alpe-backups`**; `.dms-backups` wird weder umbenannt noch beschrieben (0.8 Nr. 57). **Drei übersehene alte Namen in den eingebetteten Hyprland-Vorlagen behoben:** `SUPER + D` und die Helligkeitstasten riefen noch `dms ipc call …`, die Vorlage sendete `dms:geometry` (die Shell hört seit D7.7a2 auf `alpe:geometry`), die Layer-Regel traf `^dms:.*` statt `^alpe:.*`; der Start ohne systemd rief `dms run` statt `alpe-dienst run`. Der Deployer hat weiterhin keinen Aufrufer (`offene-faelle.md`) | Go-Tests `config/altnamen_test.go` (alte Marken, Vorlagen ohne alte Namen, `.dms-backups` unverändert), `keybinds/providers/altnamen_test.go`; test.sh grün; go build ohne Meldung, go vet nur `internal/mocks`; Go-Tests der fünf Pakete und `cmd` grün; Namensprüfung 805 |
| D7.7f | Dienst intern: `internal/matugen` (Rest) – `paletteJSON`, `generatePaletteVariants`, `isGTKColorsActive` (auch der Verweis in `gtk.sh`), `cssUsesShellColors`, `newAlpeScheme`; Kommentare (Tabellen `d7-7f-matugen.tsv`, 42 Ersetzungen in 8 Dateien, und `d7-7f-texte.tsv`, 23 Zeilen). Alte Vorlagen-Namen und `altnamen.go` bleiben (Ausnahmeliste) | test.sh grün; go build ohne Meldung, go vet nur `internal/mocks`; Go-Tests matugen grün |
| D7.7g | Dienst intern: `cmd/alpe-dienst`, `internal/version`, `internal/log` (`duxlog`), Pakete unter `internal/server` – 29 Bezeichner (Tabelle `d7-7g-dienst.tsv`, 129 Ersetzungen in 11 Dateien), Texte/Testdaten `d7-7g-texte.tsv` (106 Zeilen). **Nach aussen sichtbar:** D-Bus-Objektpfade `/io/github/alpe_shell/Alpe/…` (BlueZ-Agent, MPRIS-Spieler, iwd-Agent; vorher `/com/danklinux/…`), logind-Sperren unter dem Namen «Alpe», User-Agent `Alpe/1 (+https://github.com/alpe-shell/alpe)` für Liedtexte und Wetter, Temp-Namen `alpe-*`, Archivname `alpe-backup-<Zeit>.tar.gz`, Hilfetexte (`alpe-dienst qr`, `--spec alpe`). Richtlinien-Befehle werden gegen `alpe-dienst …` statt `dms …` normalisiert (Pfade der Richtlinien folgen in E1). `internal/version`: `GetInstalledShellVersion` … (nur `CompareVersions` hat Aufrufer – Frage zum Halt). **Unverändert bis E4:** Paketnamen des Ursprungs in `sysupdate` (Ausnahmeliste). Ausnahmeliste neu: `dux-calendar`/`dux-files` in doctor (optionale fremde Programme), Sockets/Einheit eines daneben laufenden DMS, `…dMsg`. `internal/mocks/version` folgt mit der Neuerzeugung in D7.7h | test.sh grün; go build ohne Meldung, go vet nur `internal/mocks`; Go-Tests cmd, version, log, server/**, backup grün (24 Pakete, abgeschottet) |
| D7.7h | Dienst intern: übrige Pakete (`duxerrdefs`, `RequiresAlpe`/`requires_alpe`, Zwischenablage `/var/tmp/alpe/clipboard`, Sperr- und Temp-Namen `alpe-*`, **Layer-Namensräume `alpe-colorpicker`, `alpe-screenshot`** (F1: 7.4 Schritt 6), `netfetch`: User-Agent `Alpe/1.0`, Release-Adressen des eigenen Repos), `core/README.md`, Tabellen `d7-7h-uebrige.tsv`, `d7-7h-texte.tsv`. **Attrappen neu erzeugt** mit mockery 3.9.1 über die eigene Vorlage `core/.mockery/testify.templ` (0.8 Nr. 62; NOTICE). Ausnahmeliste: `.dankrev` (Dateiname von dux-go vorgegeben, Phase B), fremde Lexer-Definitionen, `%dms`. **Im Dienst bleibt kein Fund ausserhalb der Ausnahmeliste.** | **`go vet ./...` ohne Meldung**, go build ohne Meldung, `go test ./...` abgeschottet: 54 Pakete grün, kein Fehlschlag; `tests/test_werte.py` (kein Paketverzeichnis mit altem Namen, go.mod nur dux-go/dux-gop, Attrappen aus der Vorlage und ohne Expecter für MarshalJSON); test.sh grün |
| D7.7i | Werkzeuge (0.8 Nr. 52): `tools/alpe` (Dienst `alpe-dienst` zuerst gesucht und erkannt), `backend.sh` (Befehl `alpe-dienst`; ein neuer Bau muss sich als `alpe-dienst <Version>` melden), `maclock.sh` (**`alpe-dienst ipc call lock lock`**), `entfernen.sh`. Verweise auf die Einrichtung von 1.0 (`dms.service`, `~/.local/bin/dms`, Ordner von DMS, `dms run`) bleiben mit Kommentar am Ort und je einem Eintrag auf der Ausnahmeliste (Frist Umzug-Ende; keine Ausnahme für ganze Dateien). **`maclock.sh` überspringt Sicherungsordner** (`.dms-backups`, `.alpe-backups`; 0.8 Nr. 57) – vorher hätte es `hyprlock`-Aufrufe auch in Sicherungen umgeschrieben. Ausnahmeliste: Tests, die alte Namen als Testdaten oder zur Gegenprobe führen | `tests/test_maclock.py` (neuer Aufruf, Sicherungsordner unverändert); test.sh grün |
| – | **Ladeprüfung mit allen Repo-Plugins** (0.8 Nr. 33): Im Temp-HOME werden alle Plugins unter `plugins/` eingeschaltet (heute vier, auch claudeCodeUsage). Neu `--plugins ORDNER[,…]` (Kopien fremder Plugins, 0.8 Nr. 29) und `--probe-zeichen` (Starter-Knopf mit Logo-Modus `"alpe"`, Session aus 1.0 mit Material-Vorlage und einfarbigem Hintergrund; nach dem Lauf wird geprüft, dass die Shell die Session auf Version 8 umgezogen, `session.v7.json` geschrieben und `alpeLogo` eingesetzt hat; 0.8 Nr. 41, 45). **qmllint-Haltprüfung** `entwicklung/qmllint/qmllint-pruefung.py` mit `grundlinie.txt` (4902 Meldungen, Befund in 0.8 Nr. 63); `mklint.py` nimmt ein Ziel; `CLAUDE.md` nachgeführt | `tests/test_ladepruefung.py`; test.sh grün; Ladeprüfung auf diesem Stand: KWin 29/29, Hyprland 38/38, nichts neu, nichts weg (Grundlinien unverändert) |
| – | **Zwischenhalt nach D7.7** (22.11.2026). Ladeprüfung mit den vier Repo-Plugins, den angepassten Kopien von hueManager, calculator, sathiAi und `--probe-zeichen`, je KWin und Hyprland, auf dem Stand D7.7 und mit einer nicht committeten Probekopie von D7.8 (180 Dateien weg: `Dank*`-Hüllen, `DCommon/Widgets`, `Modules/DankBar`, `Modules/DankDash`, `Deprecation.qml`): **beide Stände gleich**, alle sieben Plugins laden. Neu gegenüber der Grundlinie nur: zwei Meldungen aus dem eigenen Code der fremden Plugins (hueManager `Color.js` «used before its declaration», sathiAi `Sathi.qml` «Unable to assign [undefined] to bool»), unter Hyprland dazu die Farbmeldungen des einfarbigen Probe-Hintergrunds und eine Qt-Meldung `textinput … disableSurface`. Probe: Session aus 1.0 auf Version 8 umgezogen und zurückgeschrieben (`session.v7.json`), Vorlage `alpe`, Form `alpeLogo`, Starter-Knopf mit Logo-Modus `alpe`. Die Probe vervollständigt das eigene Profil der Testdaten (sonst verwirft die Shell es beim Laden). qmllint: D7.7 4902/4902, D7.8-Probe 4900, keine neue. matugen echt gerendert (Sandbox, dunkel und hell): alle Vorlagen, kein offener Platzhalter, alte Namen nur bei Neovim; mit Dateien aus 1.0 entstehen Links bzw. zweite Fassungen. `Theme.dank16`: in keinem fremden Plugin. **Offen vor D7.8:** 166 Fundstellen der Namensprüfung ausserhalb der Dateien, die D7.8 entfernt (66 in `SettingsStore.js`, Übersetzungen, Harness-Kopien) | test.sh grün |
| – | **Nachprüfungen zum Zwischenhalt** (22.11.2026, vor D7.8a). **1. `tools/test.sh` auf `d981ca2`** nachgeholt (Temp-Worktree, eigenes HOME/XDG, Go-Caches übernommen): grün, 31 Schritte, nichts übersprungen. **2. CUPS-Tests und der echte cupsd:** `go test ./internal/server/cups ./pkg/ipp` spricht nur die IPP-Attrappe an (`pkg/ipp` hat keine Tests). Belege: (a) im Quelltext entsteht jeder Client der Tests aus `httptest` (`127.0.0.1:<Zufallsport>`), `NewManager`, `NewPkHelper` und der System-Bus werden von keinem Test erreicht; (b) das Testprogramm läuft in einem eigenen Netz- und Mount-Namensraum, in dem `/run/cups` und `/run/dbus` verdeckt sind, vollständig durch (107 bestanden, 0 fehlgeschlagen, 0 übersprungen), und ein Lauscher auf `127.0.0.1:631`/`[::1]:631` zählt dabei 0 Verbindungen (Selbstprobe des Lauschers: 1); (c) `access_log` von cupsd seit 01:38: zwei `Create-Printer-Subscriptions` – 11:55:01 (Nr. 198, Anmeldung; Auftragsereignisse, 3600 s, nicht die Ereignisliste des Dienstes) und 14:30:56 (Nr. 199, laut Journal vom laufenden 1.0-Dienst für die laufende Shell angelegt und um 14:31:13 von ihm gekündigt); (d) lesend über IPP (`Get-Subscriptions`) besteht nur Nr. 198; in `~/.local/state/alpe` liegt keine Marke der Kündigung. Kein neues Abonnement. Der genaue Zeitpunkt des damaligen Laufs mit echtem HOME lässt sich nicht rekonstruieren; belegt ist, dass jedes `Create` im Protokoll einen anderen Urheber hat. **3. Gegenprobe zu den Meldungen des Zwischenhalts** (sechs Läufe, je KWin und Hyprland): unveränderte Originale von hueManager (`4492939`) und sathiAi (`e6dfc24`) auf `ba4ddbc` (vor D7.2a); Endstand nur mit `--probe-zeichen`; Endstand nur mit den angepassten Kopien. Zuordnung jeder Meldung: hueManager `Color.js` «used before its declaration» und sathiAi `Sathi.qml` «Unable to assign [undefined] to bool» – **eigener Code der Plugins**, erscheinen mit den Originalen vor D7.2 unter beiden Compositors genauso und ohne Probe mit den angepassten Kopien; **nicht von der Anpassung**, die Anleitung bleibt darin unverändert. `CachingImage … Cannot open …imagecache` weg (KWin, Hyprland) – **Probe** (einfarbiger Hintergrund statt Bild; fehlt auch im Lauf nur mit Probe, nicht im Lauf nur mit Plugins). Hyprland `Theme worker: Building theme: hex #1d2a33` und `Using dynamic theme from hex` neu, `Building theme: image …`, `Seed color: …` und `Using dynamic theme from image …` weg – **Probe** (Farbe statt Bild als Quelle des Themas). Hyprland `qt.qpa.wayland.textinput … disableSurface` neu – **tritt nur mit der Probe auf** (bis zum Halt in 6 von 7 Läufen mit Probe, in keinem von 4 ohne; unabhängig von den Plugins, und auch auf `ba4ddbc` vor D7.2 mit derselben Probe – also nicht aus D7); welcher Teil der Probe sie auslöst, ist nicht eingegrenzt. Damit ist KWin +2/−1 und Hyprland +5/−4 vollständig zugeordnet; keine Meldung stammt aus D7. Nebenbefund: Die nach Anleitung erzeugten Fassungen sind bytegleich mit den geladenen Kopien (hueManager bis auf eine doppelte Importzeile in der geladenen Kopie, sathiAi bis auf die lokalen Änderungen des Maintainers, calculator bis auf den Änderungsvermerk). **4. qmllint:** eingechecktes Skript über `shell/` von `6305cb1`: 4902 Meldungen – das ist die Grundlinie (0.8 Nr. 63). Entscheide 0.8 Nr. 64–69 | – |
| D7.8a | **Vorstufe (0.8 Nr. 64–68).** *Namensprüfung:* Marken `alpe-namen-ausnahme: umzug-ende` (Anfang und Ende) nehmen einen Bereich aus; `--bereiche` listet sie; ein Zeilenmuster der Ausnahmeliste gilt auch für den Dateinamen. *Dienst:* User-Agent `brand.UserAgent()` = `Alpe/<Version dreistellig> (+Repo)` für Liedtexte, Wetter und `netfetch` (Version über das Makefile aus `Brand.qml`, sonst `Alpe/dev`; `alpe-dienst dl --help` nennt ihn); Layer-Namensräume `alpe:colorpicker`, `alpe:screenshot`; `internal/version` nur noch `CompareVersions`, `netfetch/release.go` und die Attrappe `mocks/version` weg; `make -C core mocks` mit mockery v3.9.1. *Oberfläche:* **167 Fundstellen einzeln eingeordnet** (`entwicklung/umbenennen/d7-8a-fundstellen.tsv`): 69 Migration (8 Bereiche mit Marke in `SettingsStore.js`, `AudioService.qml`, `alpe-bridge.js`, `alpe-perf.py`; der Zeileneintrag für v43 in der Ausnahmeliste entfällt dafür), 55 umbenannt (`d7-8a-texte.tsv`: Kontexte für Übersetzende in QML, `en.json`, `template.json`; Kommentare, Meldungen, Testdaten; drei veraltete Kopien unter `entwicklung/pageharness/qs/` durch den Stand aus `shell/` ersetzt; `settings_search_index.json` neu erzeugt), **3 behoben, weil der alte Name wirkte:** Notizblock «In die Zwischenablage» rief `dms clipboard copy` (jetzt `alpe-dienst`), die Meldung zum Terminal-Rückfall nannte `dms auth sync`, die Auswahl des Punkt-Symbols zeigte «Dux» für den Modus `alpe`; 40 auf der Ausnahmeliste (15 neue Einträge, je mit Frist). Nicht umbenannt und als Frage in `offene-faelle.md`: WirePlumber-Datei `51-dms-audio-aliases.conf` (F1), Übersetzungsskripte des Ursprungs (G1). Testdaten der Einrichtung von 1.0 in den Harness-Szenen (`component: "dms"`, `dms.service`) bleiben wie in `tests/test_kwin.py` bis E4. **Ausserhalb der Dateien, die D7.8 entfernt, meldet die Namensprüfung nichts mehr** | `tests/test_umbenennen.py` (Marken, Dateiname), `tests/test_werte.py` (User-Agent, Layer-Schema und Regeln der Hyprland-Vorlage, toter Code weg, mockery-Version), `tests/test_version.py` (User-Agent des gebauten Dienstes), Go-Test `internal/brand`; go build und `go vet ./...` ohne Meldung; test.sh grün |
| D7.8 | **Hüllen und Weiterleitungen weg** (180 Dateien, dieselbe Liste wie in der Probe zum Zwischenhalt): 44 `Dank*`-Hüllen (`shell/Widgets`, `shell/Common`, `shell/Modals/Common`), 88 Dateien `shell/DCommon/Widgets/`, `shell/Modules/DankBar/` (33), `shell/Modules/DankDash/` (14), `shell/Common/Deprecation.qml`. Ein unangepasstes fremdes Plugin lädt damit nicht mehr (`docs/plugins-anpassen.md`). **Die Namensprüfung ist streng:** `tools/test.sh` ruft `namen-pruefen.sh --streng`; 0 Fundstellen ausserhalb der Ausnahmeliste (101 Einträge, 8 Bereiche mit Marke). Der Eintrag für `shell/DCommon/Widgets/*` ist von der Ausnahmeliste gestrichen | `tests/test_werte.py` (keine Hülle, kein Aufruf von `Deprecation`, test.sh streng); test.sh grün |
| – | **Halt nach D7** (22.11.2026, Endstand nach D7.8). **Ladeprüfung** mit allen vier Repo-Plugins: KWin 29/29, Hyprland 38/38, nichts neu, nichts weg – die Grundlinien bleiben unverändert. **qmllint:** 4900 Meldungen über 1013 Dateien gegen die Grundlinie 4902: keine neue, zwei weg (`Modules/Lock/Lock.qml`, `missing-property` und `redundant-optional-chaining` zu `QuickshellScreenInfo`); die Grundlinie bleibt bei 4902. **Namensprüfung** streng und grün (0 Fundstellen). **`go vet ./...`** ohne Meldung, `go test ./...` abgeschottet: 55 Pakete grün (mit kurzem Temp-HOME; mit einem langen Pfad scheitern `dmenuipc` und ein Test in `server/network` an der Länge des Socket-Pfads). **Nebenbefund behoben:** Die Hilfe des Dienstes zeigte den Schriftzug des Ursprungs als Blockgrafik (für die Namensprüfung unsichtbar) – jetzt «ALPE», mit Test. **Bildschirmfoto im verschachtelten Hyprland** (neu `--bild DATEI`; **grim ist am PC nicht installiert**, das Bild stammt darum von `alpe-dienst screenshot full` – mit grim wird es benutzt, sobald es da ist): Starter-Knopf oben links mit dem Alpe-Zeichen (Logo-Modus `alpe`), als Hintergrund die Material-Vorlage «Alpe» mit der Form `alpeLogo` (zwei Gipfel) rechts. **Zwei Fehler der Probe selbst dabei gefunden und behoben:** (1) Das ausgelieferte Design sperrt beim Start (`lockAtStartup`), das erste Bild zeigte nur den Sperrbildschirm – jede Ladeprüfung läuft also hinter der Sperre; für `--bild` wird sie im Temp-HOME ausgeschaltet, die Vergleichsläufe bleiben wie bisher. (2) `--probe-zeichen` setzte eine Hintergrundfarbe; die Shell zeichnet die Material-Vorlage aber nur ohne Bild und ohne Farbe. **Die Form war darum am Zwischenhalt nie zu sehen** – geprüft war dort nur der Umzug der Session-Datei. Die Probe lässt den Hintergrund jetzt leer. **Offen, nicht eingeordnet:** Mit sichtbarer Material-Vorlage meldet die Shell neu `QML SettingsSearchRegistration at @Modules/Settings/Widgets/SettingsRow.qml: Cannot find member data` (1 Lauf, Hyprland). Auf `ba4ddbc` (vor D7.2) erscheint sie mit derselben Probe nicht – sie ist also zwischen D7.2a und D7.8 entstanden oder hängt an etwas, das die Probe dort anders trifft; der Commit ist noch nicht eingegrenzt, unter KWin nicht geprüft. Bis das geklärt ist, gilt der Halt in diesem Punkt als nicht abgeschlossen. Mac-Test-Anleitung für den D7-Stand in `offene-faelle.md` | `tests/test_ladepruefung.py`, `tests/test_werte.py`; test.sh grün |
| – | **Abschluss des Halts nach D7, Zwischenstand** (22.11.2026, abends; **noch nicht abgeschlossen**). **Commits:** `5a8c5ec` Ladeprüfung in den Varianten «gesperrt»/«offen», Bild nur mit `alpe-dienst screenshot full`; `261c454` Layer `alpe:eyedropper`; `a3aa8ff` Übersetzungsskripte; `7b1c670` WirePlumber bei F1; `c84edb6` Einstellungssuche; `2c9de8c` sporadische Meldungen in Grundlinien; `d19788e` Lauf ohne Hyprland-IPC gilt als gescheitert; danach die Abdeckungs-Zusätze der Variante «offen» (0.8 Nr. 77). **`tools/test.sh` auf dem Commit selbst im Temp-Worktree** (0.8 Nr. 72): `a364d81`, `46941e1`, `c29f610`, `5a8c5ec`, `261c454` grün mit 31 Schritten; `a3aa8ff`, `7b1c670`, `c84edb6`, `2c9de8c`, `d19788e` grün mit 32 Schritten (neu `tests/test_uebersetzung.py`), nichts übersprungen. **Übersetzungsskripte eingeordnet (0.8 Nr. 74):** entfernt `check_term_freeze.py` (Textsperre vor dem Abgleich), `replace_qstr.py` (einmaliges Umschreiben auf das Schlüsselschema des Übersetzungsdienstes), `template.json` (Importvorlage); behalten und angepasst `extract_translations.py` (liest jetzt auch `Alpe/` – seit D7.2 lagen dort Dash und Dateiwähler, `en.json` war darum unvollständig: 81 Einträge fehlten, 5 waren überzählig; schreibt ohne Zeilennummern; `--pruefen`), `check_term_variants.py` (Prüfung der Quelltexte), `extract_settings_index.py` (erzeugt den Suchindex, unverändert). 42 Texte ohne deutsche Übersetzung stehen in `tests/data/uebersetzung-bekannte-luecken.txt`. **`Cannot find member data` (SettingsRow):** kein Fehler aus D7 – in `offene-faelle.md` schon auf `d3343e9` (29 Commits vor `ba4ddbc`) geführt; kein Bisect (0.8 Nr. 76). Behoben in `c84edb6` als eigener Commit (Registrierung als Eigenschaft statt als Kind in `data`). **Belegt ist die Behebung durch den Strukturtest in `tests/test_werte.py`; die Messläufe stützen sie nur**, weil bei einer Rate um ein Drittel wenige Läufe allein nichts beweisen. Gültige Messung unter KWin, Variante «offen» (noch ohne Zusätze): `ba4ddbc` 1 von 3 Läufen mit der Meldung, mit Behebung 0 von 3. **Ungültig: die Hyprland-Raten dieser Sitzung** (Endstand 1 von 3, `ba4ddbc` 0 von 3, mit Behebung 0 von 4) – diese Läufe liefen ohne Hyprland-IPC; die Hyprland-Rate wird mit der Neumessung auf gültigen Läufen erhoben. **Hyprland-IPC:** Mit `ALPE_LP_TMP=/tmp/claude-1000/h7/lp` (in dieser Sitzung gesetzt) wurde der Pfad von `.socket2.sock` 111 Zeichen lang; Hyprland startete ohne IPC («path is too long»), die Shell meldete sechs Zeilen `ServerNotFoundError`. `HYPRLAND_INSTANCE_SIGNATURE` und `XDG_RUNTIME_DIR` kamen an; `b28b002` hat an der Startreihenfolge nichts geändert. **Gültig** (mit IPC, 38 Meldungen, belegt durch das Fehlen dieser Zeilen im Vergleich): die Hyprland-Läufe von 01:31, 14:49 (Zwischenhalt nach D7.7, 38/38), 15:02, 16:17, 16:39 (Halt nach D7, 38/38) und 20:19; 17:08 (`ba4ddbc`, Probe) ohne Vergleichszeile, nicht belegt. **Ungültig und zu wiederholen:** alle Hyprland-Läufe von 17:53 bis 20:07 (19 Läufe, beide Varianten, Endstand und `ba4ddbc`) samt der daraus geschriebenen Grundlinie «offen». KWin ist nicht betroffen: «gesperrt» 29/29 ohne Neues. **Vergleich «offen»/Hyprland Endstand gegen `ba4ddbc`** (aus den ungültigen Läufen, nur als Anhalt): fünf Zeilen unterscheiden sich nur in umbenannten Namen (`alpe-floating-windows`, `FileSearchService`, `palette16`, `BarTab.qml`, `colors.json`), dazu die sporadische SettingsRow-Meldung. **qmllint** 4900 gegen 4902, keine neue, dieselben zwei weg; **`go vet`** ohne Meldung; **Namensprüfung** streng und grün (100 Einträge der Ausnahmeliste). **Bilder «offen»/Hyprland mit Zusätzen und IPC:** `ba4ddbc` und Endstand zeigen oben links die Arbeitsflächen-Pille und den Starter-Knopf mit dem Alpe-Zeichen, in der Mitte Uhr und Wetter («--°C»), rechts Lautsprecher (stumm) und Mikrofon; als Material-Vorlage auf `ba4ddbc` das Zeichen des Ursprungs, auf dem Endstand das Alpe-Zeichen mit zwei Gipfeln (`alpeLogo`). **Offen und vor der Abnahme zu entscheiden** (`offene-faelle.md`, «Ladeprüfung»): Unter dem verschachtelten Hyprland verbindet sich die Oberfläche nie mit dem Dienst (er bleibt bei `Attempting to initialize Wayland gamma control...` stehen) – darum sind `cpuTemp`, `gpuTemp`, `cpuUsage` links unsichtbar; gleich auf `ba4ddbc`, also kein Fehler aus D7, aber eine Lücke der Hyprland-Prüfung seit jeher. **Noch ausstehend:** Grundlinien «offen» (KWin, Hyprland) und «gesperrt» (Hyprland) mit Zusätzen und IPC auf `ba4ddbc` und Endstand neu messen, SettingsRow-Rate unter Hyprland daraus, Grundlinien committen, Halt abschliessen. | `tests/test_ladepruefung.py`, `tests/test_werte.py`, `tests/test_uebersetzung.py` |
| – | **Runde nach dem Mac-Test** (24.11.2026; Mac-Test auf `b04b1bf` am 23.11.2026 **in Ordnung**, Ergebnis, Plattform-Fall Nachtlicht und Zwischenfall in `offene-faelle.md`, «Mac-Test»). **Commits:** `a95f6a1` Ergebnis; `24d3d26` `docs/plugins-anpassen.md` (absolute Pfade, kein `cd`, Rechner und Prüfbefehl je Block, Import-Prüfung ohne Pipe, Hinweis zum Verlauf des calculator; Tabellenkopf und «### calculator» standen nicht doppelt); `5d4eabc` Mac-Test-Anleitung; `7e55586` Codec-Test überspringt sich ohne `lua`; `4ac9a6c` Werteprüfung mit Rechnernamen wie «Asahi»; `09021df` CUPS-Ausfall einmal melden, dann Rückzug 5 s bis 1 min; `6b2bb9c` SVG-Prüfung; `899fefc` `hyprlock.conf` ohne `eDP-1`; `19a16c4` Design ohne vier matugen-Vorlagen; `d3602df` Bild unter KWin (Weg A) und `--bild-sperre`; `5f1a4e9` Drucker-Testseite neu; `8be2e75` `NOTICE`; `54bb5c0` qmllint-Grundlinie 4900, `CLAUDE.md`. Befunde und Auflagen: 0.8 Nr. 96–106, 6.2–6.4, Abschnitt 10 (E2–E4, F1). **«Connected» im Protokoll:** keine Verbindungsabbrüche – die Oberfläche schreibt die Zeile bei jedem `server`-Ereignis: nach jedem neuen Aufbau der Abonnement-Verbindung (`ShellBackend.subscribe`, ausgelöst durch jedes `addSubscription`/`removeSubscription`, etwa `cups`, und durch neu erschienene Fähigkeiten) und bei jeder Meldung geänderter Fähigkeiten des Dienstes; die Anfrage-Verbindung bleibt stehen. Im Lauf mit stummem Systembus steht die Zeile in zwei Minuten zehnmal. `git worktree prune` hat den verwaisten Eintrag `wt-alt` entfernt. **Haltprüfung auf `54bb5c0`:** Ladeprüfung KWin «gesperrt» 39/39, KWin «offen» 38/38, Hyprland «gesperrt» 39/39, je nichts neu, nichts weg; **Hyprland «offen»: in vier Läufen drei Meldungen ausserhalb der Grundlinie, je in einem Lauf** (Notizblock-Paar, `DeferredAction` «stop of null», `ShaderEffect` «source»), auf `b04b1bf` in drei Läufen keine – **nicht eingeordnet, Grundlinie unverändert** (seither entschieden, 0.8 Nr. 107: nicht in die Grundlinie; mit zwölf ruhigen Läufen ohne fremde Meldung gilt die Haltprüfung auf `54bb5c0` für Hyprland «offen» als bestanden), Fall in `offene-faelle.md` («Ladeprüfung», Nachtrag vom 24.11.2026). Gegenprobe mit stummem Systembus (KWin): bestanden. qmllint 4900/4900. `go vet ./...` ohne Meldung, `go test ./...` abgeschottet: 57 Pakete grün. **Bilder:** Hyprland «offen» – Arbeitsflächen-Pille, Starter-Knopf mit Alpe-Zeichen, Temperatur- und CPU-Anzeigen mit Werten, Uhr, Wetter, rechts Lautsprecher (stumm) und Mikrofon, Material-Vorlage mit dem Alpe-Zeichen (zwei Gipfel), Dock nur mit Papierkorb; KWin «offen» über Weg A dasselbe in 1920 × 1080; Hyprland Sperre – Stunden und Minuten gross übereinander, Datum, Passwortfeld auf unscharfem Bergbild. **Unter KWin gibt es kein Bild der Sperre:** `--bild-sperre` zeigt dort den Schreibtisch, weil die Test-Instanz mit `--no-lockscreen` läuft und unter KWin KDE sperrt (`offene-faelle.md`). **Offen beim Maintainer:** Pragmas in `shell.qml` (Nr. 97), Standbild der Sperre (Nr. 106), sporadische Meldungen, Bild der KDE-Sperre, Ergänzung von `CHANGES.md` in `~/alpe-plugins` (Vorschlag in der Haltmeldung) – *seither am 24.11.2026 entschieden: Pragmas entfernt (Nr. 97), Standbild angenommen (Nr. 106), sporadische Meldungen nicht in die Grundlinie (Nr. 107); siehe die Zeile «Nachtlauf» unten* | je Commit `tools/test.sh` im Temp-Worktree grün (32, ab `6b2bb9c` 33 Schritte) |
| – | **Nachtlauf vom 24.11.2026** (Nachrunde zum Halt vor E1; Bericht lokal in `docs/plan/nachtlauf-2026-11-24.md`, nicht im Repository). `e0f4a99` 2.1: `kwinbild.py` bricht bei `NoAuthorized` ab, Test je Abbruchbedingung durch `main()`, 0.8 Nr. 103 berichtigt (ScreenShot2 ohne Berechtigungsprüfung am Quelltext von KWin belegt); Nachbesserung nach dem Urteil des Prüfers im Folgecommit (auch «Adresse nicht eindeutig» und der Sitzungsbus ohne `--fremd` durch `main()` geprüft). `14618ae` 2.2: Werteprüfung meldet einen mehrdeutigen oder kurzen Rechnernamen auch im Rechnerfeld von Journal-Zeilen im Syslog-Format; Namen unter vier Zeichen werden nicht mehr übergangen, sondern wie mehrdeutige nur im Zusammenhang gesucht (Nachbesserung `dc72cf6`). 2.3 (dieser Commit): Werteprüfung durchsucht die 61 Binärdateien roh (Bytes und ohne NUL-Bytes für UTF-16) nach denselben Werten – kein Fund; 52 Textdateien mit anderer Endung (`.svg`, `.frag` …) bleiben undurchsucht und werden gezählt (`caab717`; Nachbesserung im Folgecommit: auch der Inhalt von Hex-Zeichenketten, wie PDF sie für Titel und Erzeuger schreibt, wird durchsucht). 2.4: `CLAUDE.md`, neuer Abschnitt «Dateien ändern» – nur mit Edit; geht Edit nicht, anhalten und den Grund nennen (Anlass: fünf Dateien waren am 23./24.11.2026 per `sed` oder Skript geändert worden, ohne dass Edit je gescheitert wäre; `d5c2a9d`). 2.5 (dieser Commit): `tools/test-commit.sh` – `tools/test.sh` auf einem Commit oder als Sammellauf, nur mit vollen Hashes (`HEAD`, Branch-Namen, gekürzte Hashes abgelehnt), Ausgabe und Protokoll nennen den geprüften Hash; `--gruen <Hash>` als Schranke vor der Haltprüfung (`CLAUDE.md`; `6f77e24`). `ef30b93`: Auflage aus der Gegenprüfung zu 2.3 (Testfall «Textendung mit NUL-Byte»). 2.6 (dieser Commit): `ladepruefung.py kwin --bild-sperre` bricht mit einer Meldung ab (Rückgabewert 2, kein Bau, kein Lauf), statt den Schreibtisch zu liefern (`73ab9c5`). 2.7 (dieser Commit): Haltbilder heissen `halt-<compositor>-<variante>.png` (`CLAUDE.md`); Bild der Variante «gesperrt» unter Hyprland auf `73ab9c5` aufgenommen (Ladeprüfung dabei 39/39, nichts neu); Bildsatz des Halts künftig Hyprland «offen», Hyprland «gesperrt», KWin «offen» (`70e7e73`). 2.8 (dieser Commit): `CLAUDE.md` – Ladeprüfungen nur in Ruhe, nie neben Tests, Builds oder anderen Läufen; Wiederholungsregel für die drei bekannten sporadischen Meldungen (bis zu zwei Wiederholungen in Ruhe, Zählung aller Läufe in den Bericht, jede andere fremde Meldung bleibt ein Fehler; `3b93621`). 3.1 (dieser Commit): sporadische Meldungen unter Hyprland «offen» nicht in der Grundlinie, sondern mit Zählungen in `offene-faelle.md`; Haltprüfung auf `54bb5c0` für Hyprland «offen» gilt als bestanden (0.8 Nr. 107; `9026a04`). 3.2 (dieser Commit): Pragmas `RenderControl` und `DiskCache` aus `shell/shell.qml` entfernt, die vier Grundlinien der Ladeprüfung um genau die zwei Warnungen «Unrecognized pragma» bereinigt (0.8 Nr. 97; `8e053b4`). 3.3 (dieser Commit): Nr. 106 angenommen, Standbild der Sperre als erster Schritt von E1 eingetragen (nichts gebaut; `712e34b`). 3.4 (dieser Commit): `NOTICE` nennt je CC-BY-Quelle (Hero Patterns, Musterdatei von MeteoSchweiz) Urheber, Lizenzverweis und ob die Datei verändert wurde (Radardatei: Prüfsumme gleich der im Katalog von MeteoSchweiz); Lizenzfeld der Pakete MIT, CC-BY-4.0 und CC0-1.0 in 6.2, 6.3 und Abschnitt 10 (`09b1012`). 3.5 (dieser Commit): dnf in 0.8 Nr. 99 berichtigt – bei gleicher Priorität gewinnt die höhere Version, `cost` entscheidet nur zwischen Repos mit demselben Paket in derselben Version; die Folgerung für die Spec bleibt (`459b8e0`). Nachbesserung zu 3.4 (dieser Commit, dazu Auflagen aus den Gegenprüfungen zu 3.1 bis 3.3, die schon `09b1012` teils einlöste): `NOTICE` zu Hero Patterns nach dem Vergleich mit den Download-Dateien der Website (unverändert bis auf einen Zeilenumbruch am Dateiende bei sechs von sieben); offene Frage zum Lizenzfeld der Pakete in `offene-faelle.md` (`d6411d0`). 3.6 (dieser Commit): `wireplumber` bleibt harte Abhängigkeit, Begründung in 0.8 Nr. 96; der Zweig mit `pkill -x wireplumber` in `AudioService.qml` als Aufgabe für E in `offene-faelle.md` (nicht geändert; `19b5f88`). Nachbesserung zu 3.5 (dieser Commit): in 0.8 Nr. 99 steht jetzt, worauf sich die Aussage zu `cost` stützt (Handbuch wörtlich anders; Entscheid des Maintainers, gestützt durch libsolv; ein Schritt nicht nachgeschlagen); dazu der Verweis auf die offene Lizenzfrage in 6.2 und bei E2 (`87b58fc`). 3.7 (dieser Commit): Aufgabe «Bild der KDE-Sperre über `kscreenlocker_greet --testing` im Test-Scope» mit Aufwand eingetragen (0.8 Nr. 108; Alpe liefert das Paket `lockscreen/org.alpe.desktop/` aus), nichts gebaut (`41434f0`). 3.8 (dieser Commit): Liste für den nächsten Mac-Test in `offene-faelle.md` ergänzt (hyprlock ohne `eDP-1`, matugen-Vorlagen aus, CUPS-Rückzug, Passwortfeld und Streifen im Bild der Sperre); dazu Auflagen aus den Gegenprüfungen zu 3.5 (dnf5-Quelle in Nr. 99) und 3.6 (genaue Bedingung des `pkill`-Zweigs). `CHANGES.md` im Plugin-Repo ausserhalb dieses Repos folgt getrennt (`508d768`; im lokalen Repo `alpe-plugins` danach Commit `7c2e349` auf `main`, nicht gepusht: `calculator/CHANGES.md` nennt den Vermerk am Anfang von `README.md`). Nachbesserung zu 3.7 (dieser Commit): in 0.8 Nr. 108 die Art des Fensters der KDE-Sperre im Testmodus berichtigt (Layer-Shell-Fläche, nach dem Quelltext von kscreenlocker), Bildname als Vorschlag gekennzeichnet. Die Nachbesserung zu 3.8 (Mac-Liste: welche `hyprlock.conf` geprüft wird, Ort und Wortlaut der CUPS-Warnung, matugen-Punkt am Mac nicht prüfbar) folgt als eigener Commit (`a9071f5`, `bed3349`). **Abschluss-Commit des Nachtlaufs (dieser Commit):** Auflage aus der zweiten Gegenprüfung zu 3.8 (die Shell-Sperre liest keine `hyprlock.conf`, sondern `alpeLockLayout` bzw. `layout.js`) und diese «Stand»-Zeile. Alle Punkte 2.1 bis 3.8 sind vom Prüfer als bestanden beurteilt; die geparkten Fragen an den Maintainer stehen im lokalen Bericht. Die Haltprüfung auf der Spitze folgt nach diesem Commit; ihr Ergebnis steht im lokalen Bericht und wird hier erst mit dem nächsten Plan-Commit nachgetragen | je Commit `tools/test.sh` auf dem vollen Hash im Temp-Worktree: `e0f4a992399e5f24ac5a34051158215c99b0ad2c` grün (33 Schritte), `14618aed5f3c0f3ccb4731812967ae4d150c44af` grün (33 Schritte), `2fab65b32cd1b9f37b5d26760e7ad70c791372b2` (Nachbesserung 2.1) grün (33 Schritte), `dc72cf684516e584d58ff68a3da5cca1b77752ef` (Nachbesserung 2.2: `journalctl -o short-full`, Grenzen genannt) grün (33 Schritte), `caab7179f210d164c046bac4cd1a281d37705cca` (2.3) grün (33 Schritte), `d5c2a9dd52022d6d1699e098b3f6bcd1739a2c0d` (2.4) grün (33 Schritte), `0eeaaf4522cef5b604d556c2357d8e12381c6b9f` (Nachbesserung 2.3) grün (33 Schritte), `6f77e24767dd0d4ecd66f1228410f64ab5cb9a28` (2.5, geprüft mit `tools/test-commit.sh` selbst) grün (34 Schritte, neu `tests/test_testcommit.py`), `ef30b932b44ce6facb4a17728a10544914f0ef08` und `73ab9c523a636512e79197cddc4ffa85c5c5bf61` (2.6) im Sammellauf grün (je 34 Schritte), `70e7e73190084e166eb3a4a1819353b1f18c6b72` (2.7) grün (34 Schritte), `3b936215c2014f74e49c3b0bdfdbb56b8c7aa389` (2.8) grün (34 Schritte), `9026a04121acd452ffecab75575bf6f0d05a4589` (3.1) grün (34 Schritte), `50d17e6da2ddd7694576484d4588cbe5421a6e0e` (Nachbesserung 3.1) grün (34 Schritte), `8e053b451e4e7e777dd1ada178137b2d4a15b757` (3.2) grün (34 Schritte; davor Ladeprüfung KWin «gesperrt» auf dem Arbeitsbaum 37/37, nichts neu), `712e34ba0d5dcca41baf6084fc28aa837d29fcdb` (3.3) grün (34 Schritte), `09b1012278c5652b513bd805d7eef5ba02376a15` (3.4) grün (34 Schritte), `459b8e08118c166519f3ef469aeebdc33af5c2a4` (3.5) grün (34 Schritte), `d6411d00655acfd0dfdc656e46a680c7ec0105b7` (Nachbesserung 3.4) grün (34 Schritte), `19b5f88cb8c34ec7115b158894d4963de57e0dec` (3.6) grün (34 Schritte), `87b58fce99eab9cfbb7ee5a8b7c3e5d5c2cc67c1` (Nachbesserung 3.5) grün (34 Schritte), `41434f0ba20436a3d273b86fee505ebdfe0458d9` (3.7) grün (34 Schritte), `508d768388d5a19a5b803bf2f6bb5ffdeb464a34` (3.8) grün (34 Schritte), `a9071f520d38c0158a439fce951b4897b29e24a7` (Nachbesserung 3.7) grün (34 Schritte), `bed33492b960614a1b00ee11a4c3dc001297715b` (Nachbesserung 3.8) grün (34 Schritte) |
| – | **Nachtrag zum Nachtlauf vom 24.11.2026: Test und Haltprüfung auf `4d71036`** (Bericht lokal in `docs/plan/nachtlauf-2026-11-24.md`, «Haltprüfung auf der neuen Spitze»). `4d71036` ist am **25.11.2026 vom Maintainer gepusht** (`origin/phase-a` = `4d71036414d23fcbbaba379ebd59044ed44df1ef`). **Haltprüfung auf `4d71036`** (25.11.2026, 00:06–00:23 Uhr, alle Läufe einzeln nacheinander, Schranke `--gruen` vorher 0): Ladeprüfung KWin «gesperrt» 37/37, KWin «offen» mit Bild 36/36, Hyprland «gesperrt» mit Bild der Sperre 37/37 (sporadisch 0 von 2), Hyprland «offen» mit Bild 37/37 (sporadisch 0 von 1), je 0 neu, 0 weg, je ein Lauf ohne fremde Meldung, keine Wiederholung; Gegenprobe stummer Systembus (KWin «gesperrt») bestanden; qmllint 4900/4900, neu 0, weg 0; `go vet ./...` ohne Meldung; `go test ./...` abgeschottet 57 Pakete grün. Drei Haltbilder: Hyprland «offen», KWin «offen» (über `kwinbild.py`, 1920 × 1080), Hyprland «gesperrt» (Sperre der Shell). Vom Prüfer als bestanden beurteilt. **Die Belege lagen unter `/tmp/claude-1000/nachtlauf/` und haben den Neustart des PCs nicht überlebt** (Protokolle, Haltbilder, Testprotokoll); erhalten sind nur der lokale Bericht und die Wortlaute der Urteile darin. Ab dem Nachtlauf vom 25.11.2026 liegen Belege ausserhalb von `/tmp`. `git worktree prune` am 25.11.2026: die Einträge der Mess-Worktrees `m/alt` und `m/neu` entfernt | `4d71036414d23fcbbaba379ebd59044ed44df1ef` grün (`tools/test-commit.sh`, Rückgabewert 0, 25.11.2026, 00:03:18–00:05:58; Schrittzahl im Bericht nicht genannt, Protokoll verloren) |
| – | **Nachtlauf vom 25.11.2026** (Teil 0, Teil 1 = Entscheide des Maintainers vom 25.11.2026, Teil 2 = E1; Bericht lokal in `docs/plan/nachtlauf-2026-11-25.md`, Belege ausserhalb von `/tmp`). `14a9c37` 0.2: Nachtrag zu `4d71036` (Zeile oben). `0dfe14f` 1.1: Entscheide zu den geparkten Fragen in 0.8 Nr. 109 (Nr. 107 «offen» damit geschlossen). `b2b02ab` 1.2: Werteprüfung durchsucht jede Textdatei, IP-Adressen in SVG-Pfaddaten zählen nicht (0.8 Nr. 110). `4a60f07` Nachbesserung zu 1.2: Proben für `id`, `data-d`, `xlink:d` (Fund) und `d='…'` (kein Fund), Grenze «ohne XML-Parser» in `docs/technik.md`. `865f6ed` 1.3: `CLAUDE.md` «Dateien ändern» gilt für alle Dateien, Werkzeug-Ausnahme nur noch Attrappen und gemessene Grundlinien; Suchindex und Massenumbenennung offen (0.8 Nr. 111); dazu Auflagen des Prüfers zu 0.2 und 1.1 (Zeit des Testlaufs auf `4d71036`, Fundstelle in Nr. 109 (2)). `ee3e185` 1.4: `ladepruefung.py kwin --bild-schreibtisch` (0.8 Nr. 112; Lauf in Ruhe auf `ee3e185`: KWin «gesperrt» 37/37, nichts neu, nichts weg, Bild 1920 × 1080 zeigt das ausgelieferte Design ohne Zusätze). `c8c6ce5` 1.5: vier Haltbilder Pflicht, `CLAUDE.md` und 0.8 Nr. 71; Nachtrag in `offene-faelle.md` («Ladeprüfung», Weg A). `ce6b6f7` 1.6: Mac-Liste in `offene-faelle.md` – Punkt 1 mit `hyprlock --config` in der echten Sitzung, Rückweg über eine zweite Anmeldung, `hyprlock --help`; Punkte 4 und 5 erst nach F1; neu 6 (drei sporadische Meldungen), 7 (kein «Unrecognized pragma»), 8 (kurzer Benutzername in der Werteprüfung), 9 (`dnf repolist -v`); «Offen» zu `SPORADISCH` in `offene-faelle.md` geschlossen (Nr. 109 (6)); Nachbesserung `2eab128`: Rückweg bei hängender hyprlock-Sperre (Sitzung bleibt gesperrt, Befehle des roten Bildschirms), dnf5 ohne `-v` (`dnf repoinfo` ergänzt), Suchbefehle genauer. `8045b79` 1.7: 0.8 Nr. 108 – Bildname `halt-kwin-kdesperre.png`, Etappe E1, nicht in einem unbeaufsichtigten Lauf; Lizenzfeld vollständig aus der Dateiliste von `make install`, festgelegt am Ende von E1 (6.2, 6.3, Abschnitt 10, `offene-faelle.md`); dazu Auflagen des Prüfers zu 1.4 und 1.5 (Schluss von Nr. 108, 0.7 Nr. 6 nachgeführt, `CLAUDE.md`: jedes Haltbild ansehen und beschreiben). 1.8: nur lesend, kein Commit (Befund im lokalen Bericht: die zwei dunklen Bogen unten rechts in den «offen»-Bildern sind Täler der Form `softBurst` der Material-Vorlage, 1–2 px über dem Bildrand). `f2bbe5a` Auflagen-Commit: Herkunft der Regel «Bildlauf = Lauf seiner Variante» und Halbsatz in `CLAUDE.md`, F1-Zeile (Passwortfeld und Streifen der Sperre), Quellenvermerke in der Mac-Liste. **E1** `c20f69a` 2.1: Standbild der Sperre (0.8 Nr. 106) – `design/kde/bilder/jagged-peaks-wolkenzug.jpg` über `tools/standbild.py`, Auswahl in der Shell nur für Videos des eingespielten Designs, `design.py export` erhält es, `NOTICE`; dazu freiwillige Hinweise aus der Prüfung des Auflagen-Commits (6.3, F1-Zeile «am Mac»); Lauf in Ruhe KWin «gesperrt» 37/37, kein Cache-Bild mehr (Gegenprobe auf `f2bbe5a`: ffmpeg erzeugt es). `3447fb6` Nachbesserung zu 2.1: Video des Designs ohne `.jpg` und ohne ffmpeg wartet nicht ewig (Nr. 106), Node-Test des Ablaufs, ganzer ffmpeg-Aufruf und Ersatzqualität getestet, Ordner in Shell und `design.py` gleich abgegrenzt, F1-Zeile; Lauf in Ruhe KWin «gesperrt» 37/37. `48b4aaf` 2.2: Makefile in der Wurzel (`build`, `install`, `test`, `dist`; 6.1). `766d53f` Nachbesserung zu 2.2: Logo für fastfetch im Paket, `install` ohne Neubau, `dist` reproduzierbar (feste Modi, Version und Commit aus `HEAD`), `-buildvcs=false`, `EXTRA_LDFLAGS`; Stellen, die noch `~/alpe` erwarten, in `offene-faelle.md` für E4. `c79e95e` 2.3: Sperrpaket `org.alpe.desktop` beim Bau zusammengesetzt (`make sperrpaket`, Teil von `build`), Version aus `Brand.qml` (0.8 Nr. 86), installiert unter `/usr/share/plasma/shells/`; dazu Auflagen der Prüfung zu 2.2 (6.1-Block, 6.4 `make build install`, `dist` mit leerer Version bricht ab, Test mit umask 022 im ersten Lauf). `acb8c32` 2.4: `packaging/systemd/alpe.service` nach 6.1, Desktop-Dateien unter `packaging/desktop/` (`alpe-open.desktop` dorthin verschoben; `.Open` überholt), Symbol aus dem Alpe-Zeichen, Vervollständigungen für `alpe-dienst`; Sperrpaket erst unter `.neu` zusammengesetzt; Vermerke für E4. `fc6004b` Auflagen-Commit zu 2.4: `offene-faelle.md` – zwei Units mit demselben Busnamen (`alpe.service`/`dms.service`, in der VM zu messen), `Exec` der Desktop-Datei bei E4; Pfad von `alpe-open.desktop` in den Folgen für E3. `cc82f2d` 2.5: PAM-Dienste `alpe`/`alpe-u2f`, Blockmarke «ALPE LOCKSCREEN AUTH», Richtlinien unter `/usr/share/alpe` und `/etc/alpe`; Dienste aus 1.0 erkannt, nicht verändert; Einträge der Ausnahmeliste mit Frist E1 weg (2.3.3); qmllint-Grundlinie gemessen (eine Meldung neu benannt, 4900); Lauf in Ruhe Hyprland «gesperrt» 37/37. `8a849d8` Nachbesserung zu 2.5: QML-Test der Sperre auch ohne Richtlinie (Weg am Mac, vier Fälle), alter Dienst vor jeder Sperre neu gelesen, statische Prüfung «Pfade von 1.0 nur lesen» verschärft; `offene-faelle.md` berichtigt (Mac statt VM, Umfang des Tests) und um zwei offene Folgen ergänzt (eigene `dankshell` wird durch `auth sync` abgelöst; Richtlinie `/etc/dms` aus 1.0 nicht mehr gelesen). `8899bd4` 2.6: `alpe-dienst doctor` findet die Oberfläche im installierten Baum `<Datenordner>/alpe/shell` (Paket: `/usr/share/alpe/shell`), Go-Test `internal/config/shellconfig_test.go`. `5482555` Auflagen der Prüfung zu 2.6: Kommentar zur Reihenfolge berichtigt; `offene-faelle.md` nennt, wann die Suche greift, und «Install Type» für den Weg ohne Paket als Aufgabe für E4. `4dd171f` 2.7: `AudioService.qml` ohne den Zweig mit `pkill -x wireplumber` – ohne das Programm `systemctl` kein Neustart, sondern ein Hinweis; Test `shell/tests/wireplumber-restart.test.mjs`, zwei neue Texte mit Deutsch. `c85998c` 2.8: Prüfung von E1 – `tests/test_makefile.py` vergleicht die ganze Dateiliste von `make install` mit dem Codeblock in 6.1 und mit dem Paket `dux-shell` (keine gemeinsame Datei); Vorschlag für das vollständige Lizenzfeld mit offenen Punkten (u. a. `go-udev` GPL-3.0 im Dienst, Klänge, drei Code-Teile und Zeichen Dritter ohne `NOTICE`-Eintrag) in `offene-faelle.md`, «Lizenzfeld der Pakete». `65a65a2` Auflagen der Prüfung zu 2.8: Herkunft der Klänge berichtigt (drei bytegleich mit dem freedesktop-Klangthema, `desktop-login` gehört nicht dazu, `message-new-instant` ungeklärt) | je Commit `tools/test-commit.sh` auf dem vollen Hash: `14a9c373b1f89921f19d0e235fef0f0c19a0a913` grün (34 Schritte), `0dfe14f918cdaf8751012dd425eb2308a7f49aed` grün (34 Schritte), `b2b02abb29fd6071fa91515285f60bdefe9c5120` grün (34 Schritte), `4a60f079ecf8695c2704e57762f1ed42ab6c3968` grün (34 Schritte), `865f6ed34962ccf36ba732dfcfb994628208f372` grün (34 Schritte), `ee3e185c0ce93c43678929b6680c8af13f68f6b1` grün (34 Schritte), `c8c6ce5de7c3e77e9a1ef7d7f0efb686e6bb166c` grün (34 Schritte), `ce6b6f7ca987cf36e2405b09a8f219c4bcd12d7d` grün (34 Schritte), `8045b7968a68f9ef5f43d66eeabca7a1386062d5` grün (34 Schritte), `2eab128b96b81bfd10bcd70a4a2f7e0e2d92d5c0` grün (34 Schritte), `f2bbe5ac35877b1c18df6b4331643eb9d4d049e7` grün (34 Schritte), `c20f69aea2f4fdad4f6a3e39500e99366e434bd2` grün (35 Schritte, neu `tests/test_standbild.py`), `3447fb623ff77f9999353c77ee55ce994b2afbdc` grün (35 Schritte), `48b4aafc7d3dd89d002bcf8368c7f8ac09e06068` grün (36 Schritte, neu `tests/test_makefile.py`), `766d53f8aa1539e53caf49d7a9813d210e59d27f` grün (36 Schritte), `c79e95e3255e1b634124fac47c8c682f889300a3` grün (36 Schritte), `acb8c32fc19005e863feb33205a3fd5e40a2a7e7` grün (37 Schritte, neu `tests/test_paketdateien.py`), `fc6004b6a8a30ae17754c2c6ca9ddd588d745875` grün (37 Schritte), `cc82f2d291153f0c5135256231b1fd61d2e7c054` grün (38 Schritte, neu `tests/test_pam_dienste.py`), `8a849d8ad1742cc1ffe7dfa2cc97652677de3ddc` grün (38 Schritte), `8899bd4f2c0b436da4982c625310afcd46957e4a` grün (38 Schritte), `5482555e7cbacefeb4a285b1fc672f4774f611e6` grün (38 Schritte), `4dd171f99e6653c6bbc0eb80fb35adb7120cd3f6` grün (38 Schritte), `c85998c65fc048e835d925257dcd44e9a0594e85` grün (38 Schritte), `65a65a216c751ad62950cad5f94f2befd5976719` grün (38 Schritte; 25.11.2026, 22:19) |
| – | **Haltprüfung auf `65a65a2`** (25.11.2026, 22:19–22:37 nach dem Ende von `tools/test.sh` um 22:19, Ladeprüfungen ab 22:20, in Ruhe; Bericht lokal in `docs/plan/nachtlauf-2026-11-25.md`, «Haltprüfung»). Ladeprüfung gegen die Grundlinien: KWin «gesperrt» mit `--bild-schreibtisch` 37/37, KWin «offen» 36/36, Hyprland «gesperrt» mit `--bild-sperre` 37/37, Hyprland «offen» 37/37 – je nichts neu, nichts weg, jeder Lauf mit `Connected`, Wiederholungsregel nicht gebraucht. Gegenprobe mit stummem Ersatz-Systembus (KWin «gesperrt») bestanden. qmllint 4900, neu 0, weg 0. `go vet ./...` ohne Meldung, `go test ./...` (abgeschottet) 57 Pakete ohne Fehlschlag. Archiv von `make dist`: `LICENSE` von `go-udev` enthalten, von `golang/freetype` nur `LICENSE` (nicht `licenses/ftl.txt`/`gpl.txt`), `yeqown/reedsolomon` ohne Lizenzdatei. Vier Pflichtbilder angesehen und beschrieben; im Bild Hyprland «offen» liegen die zwei dunklen Bogen der Form `softBurst` in der letzten Bildzeile an den in 1.8 gerechneten Stellen. **Halt bestanden.** `65a65a2` ist **am 25.11.2026 gepusht** (vom Maintainer; `origin/phase-a` = `65a65a216c751ad62950cad5f94f2befd5976719`). | Tor `tools/test-commit.sh --gruen 65a65a216c751ad62950cad5f94f2befd5976719`: Rückgabewert 0 |
| – | **Nachtlauf vom 26.11.2026** (Teil 0, Teil 1 = Entscheide des Maintainers vom 25.11.2026, Teil 2 = E2; Bericht lokal in `docs/plan/nachtlauf-2026-11-26.md`). `575ac1a` 0.1: Testvermerk und Haltprüfung zu `65a65a2` (Zeile oben), Klänge in `offene-faelle.md` nach dem Befund aus 2.8. `a5b0c35` 1.1: `go-udev` (GPL-3.0-only) in `NOTICE`, `LICENSES/GPL-3.0-only.txt` ins Paket (0.8 Nr. 113), dazu Auflagen der Prüfung zu 0.1. `208df3c` 1.2: `golang/freetype` unter der FTL, `licenses/ftl.txt` unverändert in Quellarchiv und Paket (0.8 Nr. 114), dazu Auflage der Prüfung zu 1.1 (GPL-3.0-only in 6.3 und Abschnitt 10). `bfbd06b` Auflagen der Prüfung zu 1.2: jede Einbindung von freetype in `NOTICE` (auch WLAN-QR), FTL im Lizenzfeld des Plans, verständlicher Abbruch ohne Modul-Cache. `b7034df` 1.3: `yeqown/reedsolomon` MIT, am Ursprung belegt (0.8 Nr. 115), `go list -mod=readonly`. `fbc70a5` 1.4: `desktop-login` entfernt (Herkunft inzwischen belegt, Rückfrage im Bericht), Anmeldeklang fällt ohne Systemthema still weg, `NOTICE` nennt genau die ausgelieferten Klänge (0.8 Nr. 116); dazu Auflagen der Prüfung zu 1.3. `d5ce994` 1.5: Zeichen Dritter und `fzf.js`, `Hct.js`, `MaterialShapeData.js` in `NOTICE`, `discord.svg`/`reddit.svg` entfernt (0.8 Nr. 117), dazu Auflagen der Prüfung zu 1.4. `3afadff` Nachbesserung zu 1.5: Flatpak CC BY 3.0, Snapcraft CC BY-SA 3.0 (nicht CC0), Hyprland-Zeichen ARR nach der Markenrichtlinie. `8847ea6` 1.6: eigene `dankshell` ohne `alpe` – `auth sync` schreibt `alpe` nicht und meldet es (0.8 Nr. 118). `890510c` 1.7: `/etc/dms/cli-policy.json` als Rückfall mit Meldung (0.8 Nr. 119), dazu Auflagen der Prüfung zu 1.6. `fea436a` Auflagen der Prüfung zu 1.7: nicht lesbare Richtlinie aus 1.0 fällt nicht still weg. `41fad2f` 1.8: `alpe.service` ohne `BusName=` (0.8 Nr. 120), Liste für den Installationstest in der VM. `61bb9ff` 1.9: Material-Vorlage «alpe», `softBurst` und `alpeLogo` auf 0,453 (0.8 Nr. 121). `f9fe797` 1.10: `CLAUDE.md` – Programmausgaben nicht unter «Dateien ändern», Standbild entschieden (0.8 Nr. 122). `dd1c101` 1.11: Ablehnungstests der Ladeprüfung mit `--dienst` ohne Datei und PATH ohne `kwin_wayland` (0.8 Nr. 123). `cd0d0ea` 1.12: CI ruft `tests/test_makefile.py` im Go-Schritt ohne `ALPE_SKIP_GO` auf (0.8 Nr. 124). `c7fb2ec` 1.13: Mac-Liste in `offene-faelle.md` (Punkte 8, 10–13). `72db61c` 1.14: Entscheide zu geparkten Fragen aus E1 vermerkt (0.8 Nr. 125). **E2** `c8ba754` 2.1: `packaging/arch/PKGBUILD` nach 6.2 (0.8 Nr. 126), Lizenzfeld festgelegt; dazu Auflagen der Prüfungen zu 1.13 und 1.14. `392bc56` 2.2: `pkgver` gegen `Brand.version` offen (6.2), Auflagen der Prüfung zu 2.1 (`-trimpath`, Verweise). 2.3 ohne Commit: `makepkg` (ohne `-s`/`-i`) bricht ab, weil am PC `wtype` fehlt, `namcap` ist nicht installiert – Probe geparkt; ersatzweise `make build` und `go test ./...` im entpackten Archiv ohne Modul-Download grün (keine Probe). `9fb2972` 2.4: CI-Job `arch-paket` (0.8 Nr. 127). `10d48a1` Auflagen der Prüfung zu 2.4: Token nur lesend und nicht im Arbeitsbaum, Zeitgrenze, Prüfung auf `-d` genauer | je Commit `tools/test-commit.sh` auf dem vollen Hash: `575ac1a8c3988e6d046929aafc4fa1bfdd742387` grün (38 Schritte), `a5b0c355510849586ace9a193b762fe7298d27c4` grün (39 Schritte, neu `tests/test_lizenzen.py`), `208df3c59da60a30c0be126a0b41886abbddce71` grün (39 Schritte), `bfbd06b1261ef128b7ed0b276ea363d81be1f130` grün (39 Schritte), `b7034dfe7cc5145c44e69011dd2a8ecb8ff5867f` grün (39 Schritte), `fbc70a5a2cc3c8e1658f104ea9910ca976c3a507` grün (39 Schritte; die erste Fassung `326259e` war rot – `tests/test_werte.py` verlangte mindestens 61 Binärdateien –, nur lokal, mit `--amend` neu aufgebaut), `d5ce994c7767fc73920dadcffa02de3a1e3be6cc` grün (39 Schritte), `3afadff5ea058882bf30dcbbdcd2be4fed5049ba` grün (39 Schritte), `8847ea609e6f83dee6188663945a46f884837c38` grün (39 Schritte; erste Fassung `201d11d` rot – statische Prüfung in `tests/test_pam_dienste.py` –, nur lokal, mit `--amend` neu aufgebaut; `go test ./internal/pam/` abgeschottet grün), `890510c5411ff0216a4d5bd001f083797654f541` grün (39 Schritte; `go test` von `internal/clipolicy` und `cmd/alpe-dienst` abgeschottet grün), `fea436aa630e70f8dbb1b6121bfcac2e5c293d36` grün (39 Schritte; dieselben Go-Pakete abgeschottet grün), `41fad2f8e99a418b37311170ec115e34cff79a30` grün (39 Schritte), `61bb9ff39c60f6e647500a0492eff3511aa1e5b2` grün (39 Schritte, 69 Node-Testdateien), `f9fe797f178087a16df596f6a4abdbe8e99c3f0f` grün (39 Schritte), `dd1c101268f9b89e61c81cb52ea3faae2330cd49` grün (39 Schritte), `cd0d0eaafa86ed4518b09d735a295661fa597b93` grün (39 Schritte), `c7fb2eccfa8f39074f5aee5be41478ddc756c8ac` grün (39 Schritte), `72db61ccad716b07c91bb7eaa6e97123fc5a9a1f` grün (39 Schritte), `c8ba7547e1e1cf548173cb1348078cc15470cc42` grün (40 Schritte, neu `tests/test_pkgbuild.py`), `392bc5641e1004356d71185c9c180f1a5169ab09` grün (40 Schritte), `9fb29729ab638e31893868983d2830bbaed56889` grün (40 Schritte), `10d48a19e940afa8b6ecc5c810da985e7ac4b1b2` grün (40 Schritte); Stand-Commit `346312b` (diese Zeile, nachgetragen im Nachtlauf vom 27.11.2026): `346312b6e6165a3c38e2c838e8a754bb34d2c0a6` grün (40 Schritte, 26.11.2026 02:31–02:33; Protokoll `test-346312b6e6165a3c38e2c838e8a754bb34d2c0a6.log` im lokalen Belegordner des Nachtlaufs vom 26.11.2026) |
| – | **Haltprüfung auf `346312b`** (26.11.2026, 02:34–02:51, in Ruhe; Bericht lokal in `docs/plan/nachtlauf-2026-11-26.md`, «Haltprüfung»). Ladeprüfung gegen die Grundlinien: KWin «gesperrt» mit `--bild-schreibtisch` 37/37, KWin «offen» 36/36, Hyprland «gesperrt» mit `--bild-sperre` 37/37 (sporadisch 0 von 2), Hyprland «offen» 37/37 (sporadisch 0 von 1) – je nichts neu, nichts weg, jeder Lauf mit `Connected`, Wiederholungsregel nicht gebraucht. Gegenprobe mit stummem Ersatz-Systembus (KWin «gesperrt») bestanden. qmllint 4900, neu 0, weg 0. `go vet ./...` ohne Meldung, `go test -count=1 ./...` (abgeschottet) 57 Pakete ohne Fehlschlag. Archiv von `make dist`: `LICENSES/GPL-3.0-only.txt`, `NOTICE`, `LICENSE` von `go-udev` und `golang/freetype`, `licenses/ftl.txt` (bytegleich mit dem Modul) und `packaging/arch/PKGBUILD` enthalten, `yeqown/reedsolomon` ohne Lizenzdatei (MIT in `NOTICE` belegt). Vier Pflichtbilder angesehen und beschrieben; in den Bildern «offen» liegen unten rechts keine dunklen Bogen mehr (1.9 am Bild bestätigt, gemessen). **Halt bestanden.** `346312b` ist **am 26.11.2026 gepusht** (vom Maintainer; `origin/phase-a` = `346312b6e6165a3c38e2c838e8a754bb34d2c0a6`). | Tor `tools/test-commit.sh --gruen 346312b6e6165a3c38e2c838e8a754bb34d2c0a6`: Rückgabewert 0 |
| – | **Nachtlauf vom 27.11.2026** (Teil 0, Teil 1 = Entscheide des Maintainers vom 26.11.2026, Teil 2 = Probe des PKGBUILD, Teil 3 = E4; Bericht lokal in `docs/plan/nachtlauf-2026-11-27.md`). `6d0f37d` 0.1: Testvermerk und Haltprüfung zu `346312b` (zwei Zeilen oben). `d359844` 1.1: Klänge für Lautstärke und Mitteilungen aus dem installierten freedesktop-Klangthema, Kopien entfernt, `sound-theme-freedesktop` in `depends` (0.8 Nr. 128). `493c4f9` 1.2: AppImage mit dem Symbol `deployed_code` statt `appimage.svg` (0.8 Nr. 129), dazu Auflage der Prüfung zu 1.1. 1.3 (Hyprland-Zeichen) geparkt, ohne Commit (Frage im lokalen Bericht). `8517c8f` 1.4: Entscheide zu Flatpak/Snap, FTL, reedsolomon, Hochformat vermerkt (0.8 Nr. 130). `d5bee49` 1.5: `make install` legt die Lizenztexte der vendorten Go-Module unter `licenses/alpe-shell/vendor/<Modul>/` ab (0.8 Nr. 131), dazu Auflagen der Prüfung zu 1.4. `2775ad9` 1.6: Archiv von `make dist` heisst `alpe-shell-<Version>.tar.gz` (0.8 Nr. 132), dazu Auflagen der Prüfung zu 1.5. `8e7c0d7` 1.7: `wtype` nur noch optional (0.8 Nr. 133), dazu Auflagen der Prüfung zu 1.6. `888b53a` 1.8: `pkgver` bleibt `Brand.version`, Versionssprung auf 1.1 als eigener Commit nach F2 (0.8 Nr. 134). `e3c6672` 1.9: eigene `dankshell-u2f` ohne `alpe-u2f` wird nicht abgelöst (0.8 Nr. 135), dazu Auflagen der Prüfung zu 1.8. `98c679e` 1.10: `tools/test.sh` mit abgeschottetem Schritt für `internal/pam` und `internal/clipolicy` (0.8 Nr. 136), dazu Auflagen der Prüfung zu 1.9. `2fe1a6a` 1.11: CI – Token lesend auf Workflow-Ebene, `test_version.py` im Go-Schritt, `ALPE_GO_PFLICHT`, kora auf AUR-Commit `3c8eea0` (0.8 Nr. 137), dazu Auflagen der Prüfung zu 1.10. `2dc2cd1` Auflagen der Prüfung zu 1.11 (Pflicht-Probe ohne `go`/`make`/`git`, Doku). `69a267f` 1.12: `CLAUDE.md`, «Dateien ändern» – drei Arten von Ausnahmen, Inhalt der Sitzung bleibt unter der Regel (0.8 Nr. 138). `9476a0a` 1.13: Entscheide für E4 und den CI-Job vermerkt (0.8 Nr. 139). **Teil 2** (Probe des PKGBUILD mit `makepkg` und `namcap`, 0.8 Nr. 140): `9bc1fad` `plasma-workspace` als `optdepends` (namcap «E:»), dazu Auflagen der Prüfungen zu 1.12 und 1.13. **Teil 3 = E4** (Aufteilung E4.1–E4.18 im lokalen Bericht, mehrere Stücke an geparkten Fragen blockiert): `8bf7f08` E4.1: `alpe` findet `alpe-dienst` ohne den Dienst von 1.0, `restart`/`log`/`lock` über `alpe.service` und `ALPE_*`-Variablen. | je Commit `tools/test-commit.sh` auf dem vollen Hash: `6d0f37deeb945074209c8b56adb0aa50ec5e0c0e` grün (40 Schritte), `d3598445f879aca28fc6880e89fc53020d0c2508` grün (40 Schritte), `493c4f9539093ea79d0342d1faec1e2c0e1548b8` grün (40 Schritte), `8517c8f5b6ae2ae6949d1937f5839c197c7b5bbe` grün (40 Schritte), `d5bee4964bf3e295093b5bc2bf8f455efb7f5982` grün (40 Schritte), `2775ad92db58b5d11020ee0d318659b49b869be4` grün (40 Schritte), `8e7c0d77440f1cb46fe0b81626075c98bfdf6445` grün (40 Schritte), `888b53ac24d17b3a04530e27fd049b90116f1885` grün (40 Schritte), `e3c6672dff75db38f05a73f84780ea4cd7891860` grün (40 Schritte; `go test ./internal/pam/` abgeschottet grün), `98c679eb7ff50d59c9d035f42849938ca9ca1959` grün (42 Schritte, neu `tests/test_testsh.py` und der Schritt «Dienst: PAM und Richtlinie»), `2fe1a6a776757c2c3e83e187d3e8cf3a6ac9f560` grün (42 Schritte), `2dc2cd1844cfc114620df4124dd4e93e1f10e94b` grün (42 Schritte), `69a267fa5b0123d20825149227573e0e3866f520` grün (42 Schritte), `9476a0a87f0903b3b4a49de3ef36684485a2fe5b` grün (42 Schritte), `9bc1fad44a25a230f9605713c4bed390fdae92b1` grün (42 Schritte), `8bf7f081ae52e14b498074b5130d6148e5778297` grün (43 Schritte, neu `tests/test_alpe_befehl.py`; 26.11.2026 23:48–23:51, Protokoll `test-8bf7f081ae52e14b498074b5130d6148e5778297.log` im lokalen Belegordner des Nachtlaufs vom 27.11.2026) |
| – | **Haltprüfung auf `8bf7f08`** (26./27.11.2026, 23:57–00:20, in Ruhe; Bericht lokal in `docs/plan/nachtlauf-2026-11-27.md`, «Haltprüfung»). Ladeprüfung gegen die Grundlinien: KWin «gesperrt» mit `--bild-schreibtisch` 37/37, KWin «offen» 36/36, Hyprland «gesperrt» mit `--bild-sperre` 37/37 (sporadisch 0 von 2), Hyprland «offen» 37/37 (sporadisch 0 von 1) – je nichts neu, nichts weg, jeder Lauf mit `Connected`, Wiederholungsregel nicht gebraucht. Der erste Versuch KWin «gesperrt» über die Abschottung der Sitzung scheiterte sofort (rc 2 nach 0 s; gefolgert: ohne Session-Bus erreicht `systemd-run --user --scope` den Benutzer-Manager nicht), danach wie an den Vortagen mit der eigenen Abschottung des Werkzeugs im Scope. Gegenprobe mit stummem Ersatz-Systembus (KWin «gesperrt») bestanden. qmllint 4900, neu 0, weg 0. `go vet ./...` ohne Meldung, `go test -count=1 ./...` (abgeschottet) 57 Pakete ohne Fehlschlag. Vier Pflichtbilder angesehen und beschrieben (die zwei KWin-Bilder gleich wie am 26.11.). Die Zeitspanne nennt der Bericht; der letzte Beleg (`go test`) endet um 00:14. **Halt bestanden.** `8bf7f08` ist **am 28.11.2026 gepusht** (vom Maintainer; `origin/phase-a` = `8bf7f081ae52e14b498074b5130d6148e5778297`). | Tor `tools/test-commit.sh --gruen 8bf7f081ae52e14b498074b5130d6148e5778297`: Rückgabewert 0 |
| – | **Nachtlauf vom 28.11.2026** (Teil 0, Teil 1 = Zweig `phase-a-e3` vom Mac, Teil 2 = Entscheide des Maintainers vom 28.11.2026 zu Lizenzen und Paket, Teil 3 = E4 ab E4.4; Bericht lokal in `docs/plan/nachtlauf-2026-11-28.md`). `1fb7982` 0.1/0.2: Testvermerk und Haltprüfung zu `8bf7f08` (zwei Zeilen oben), Überschrift von «Stand», Entscheide vom 28.11.2026 und Befunde vom Mac vermerkt (0.8 Nr. 141). `de89cf8` 1.1: Merge von `origin/phase-a-e3` (`3fca71c`, E3 vom Mac: `packaging/fedora/` mit `alpe-shell.spec`, `kora-icon-theme.spec`, `alpe-shell.rpmlintrc`, `LIESMICH.md`; `tests/test_spec.py`, `tests/test_spec_kora.py`). `8e07b98` 1.2: Spec an den Stand des PCs angepasst – Archiv `%{name}-%{version}` wie `make dist`, `%license %{lizenzdir}/vendor/`, `Suggests` entschieden (6.3); dazu die Auflagen der Prüfungen zu 0.1/0.2 und 1.1. `fdb9798` 2.1: Logo und Zeichen von Alpe unter CC-BY-SA-4.0, eigene Kennung aus den Lizenzfeldern (0.8 Nr. 142), Zweck-Text von `plasma-workspace`. `56f26a2` 2.2: Hyprland mit dem neutralen Symbol `team_dashboard` statt `hyprland.svg` (0.8 Nr. 143), dazu Textauflagen der Prüfung zu 2.1. 2.3 (Snapcraft-Zeichen) ohne Commit, geparkt (lokaler Bericht). `e426460` Auflagen der Prüfung zu 2.2 (Untergrenze der Werteprüfung 49, Texte zu Hyprland). `ec64fcc` 2.4: `matugen >= 4.1` in PKGBUILD und Spec (0.8 Nr. 144). `859e7e2` 2.5: Lizenztexte der Go-Module mit allen neun Präfixen, `APACHE-LICENSE-2.0` von go-diff in Archiv und Paket (0.8 Nr. 145), dazu Textauflagen der Prüfung zu 2.4. `65dfd11` Auflagen der Prüfung zu 2.5 (Schreibweise der Präfixe nach der Quelle von go begründet, Test mit künstlichen Dateien `License.txt`/`license.go`, Nr. 145 berichtigt). `312de5b` 2.6: Zweck-Text von `wtype` «nur Hyprland» (0.8 Nr. 146), dazu Hinweise der Prüfung zu 2.4 in den Tests. Teil 3: Aufteilung von E4 nach den Entscheiden vom 28.11.2026 nachgeführt und abgenommen (29 Stücke, keines blockiert; Tabelle und Reihenfolge im lokalen Bericht, «3.2»), kein E4-Stück umgesetzt. | je Commit `tools/test-commit.sh` auf dem vollen Hash: `1fb7982466e36f4f8b460b034a78a289a4fe3d13` grün (43 Schritte, 12:33–12:36), `de89cf899b6e9c22a00fe81ee35e2a5d242fd886` grün (45 Schritte, 12:40–12:43, neu `tests/test_spec.py` und `tests/test_spec_kora.py`), `8e07b982513a9b4c0d330720b8c755a15a428b39` grün (45 Schritte, 12:58–13:00), `fdb97982368fb3f65479471ac83fe35f3ec52ad7` grün (45 Schritte, 13:13–13:16), `56f26a216df85b2a3200cb4f7ea54036b6664ce1` grün (45 Schritte, 71 Node-Testdateien, 13:39–13:42), `e426460644a44137605948fa76ed58b60b312000` grün (45 Schritte, 13:53–13:56), `ec64fccae78e4778d6d287b9c4c9fcd10edfa67b` grün (45 Schritte, 14:03–14:06), `859e7e2f8a94ada98c62118cc2a27a3f90e5a537` grün (45 Schritte, 94 Lizenzdateien unter `vendor/`, 14:19–14:22), `65dfd11f7bab27c8fb8069f1c2a95b0f1884e111` grün (45 Schritte, 14:37–14:40), `312de5b10f424a1d26d25df770f9b49c2bcc24a5` grün (45 Schritte, 14:47–14:50; Protokoll `test-312de5b10f424a1d26d25df770f9b49c2bcc24a5.log` im lokalen Belegordner des Nachtlaufs vom 28.11.2026) |
| – | **Haltprüfung auf `312de5b`** (28.11.2026, 14:59–15:16, in Ruhe; Bericht lokal in `docs/plan/nachtlauf-2026-11-28.md`, «Haltprüfung»). Ladeprüfung gegen die Grundlinien: KWin «gesperrt» mit `--bild-schreibtisch` 37/37, KWin «offen» mit `--bild` 36/36, Hyprland «gesperrt» mit `--bild-sperre` 37/37 (sporadisch 0 von 2), Hyprland «offen» mit `--bild` 37/37 (sporadisch 0 von 1) – je nichts neu, nichts weg, jeder Lauf mit `Connected`, Wiederholungsregel nicht gebraucht. Gegenprobe mit stummem Ersatz-Systembus (KWin «gesperrt») bestanden. qmllint 4900, neu 0, weg 0. `go vet ./...` ohne Meldung, `go test -count=1 ./...` (abgeschottet) 57 Pakete ohne Fehlschlag. Vier Pflichtbilder angesehen und beschrieben (die zwei KWin-Bilder gleich wie am 27.11.); das neue Symbol `team_dashboard` (Nr. 143) zeigt keines der Bilder (Variante «offen» nutzt den Logo-Modus «alpe»; Prüfung am Mac, Nr. 147 (3)). **Halt bestanden.** `312de5b` ist **am 28.11.2026 gepusht** (vom Maintainer; `origin/phase-a` = `312de5b10f424a1d26d25df770f9b49c2bcc24a5`). | Tor `tools/test-commit.sh --gruen 312de5b10f424a1d26d25df770f9b49c2bcc24a5`: Rückgabewert 0 |
| – | **Nachtlauf vom 29.11.2026** (Teil 0 = Abschluss und Zusammenführen, Teil 1 = E4 ab E4.4; Bericht lokal in `docs/plan/nachtlauf-2026-11-29.md`; Zeiten nach der Uhr des PCs, die beim Beginn 28.11.2026 17:10 zeigte). `dda6002` 0.1: Testvermerk und Haltprüfung zu `312de5b` (zwei Zeilen oben), Entscheide vom 28.11.2026 abends (0.8 Nr. 147), Merge-Weg in Nr. 72 und `CLAUDE.md`. `5b5cbe7` 0.2: Merge von `origin/phase-a-e3` (`efef96d`, E3 vom Mac: `packaging/fedora/quickshell.spec`, `matugen.spec`, `LIESMICH.md`; `tests/test_spec_quickshell.py`, `tests/test_spec_matugen.py`). **Teil 1 = E4:** `0392fa7` E4.4: `alpe test` meldet im Paket «nur im Repository», Rückgabewert 1 (0.8 Nr. 125 (2), 6.6). `625386f` V1: `kuerzel_last.py` mit `QT_LOGGING_RULES` «js.debug=true;qml.debug=true» (Fedoras `qtlogging.ini` schaltet `console.log` ab; `offene-faelle.md`), `tools/test.sh` wertet im Schritt den Rückgabewert aus, dazu Textauflagen der Prüfung zu Teil 0 (Nr. 147). `a942076` E4.5: Rückfall auf die Richtlinie von 1.0 einmal je Prozess gemeldet, Zeile `cli-policy.json` in `alpe-dienst doctor` (0.8 Nr. 139 (1)). `8e4245c` E4.6: `Brand.heldPackages` entfernt, samt Filter und Zeile zum Festhalten auf der Wartungsseite; bekannte Node-Fehlschläge 10 → 8 (0.8 Nr. 17). `e9ff015` E4.18a: `sysupdate` nimmt ohne bekannten Besitzer nur `alpe-shell` als Paket der Shell (6.6). `536b1aa` E4.1b: `alpe restart` startet die Unit auch bei «failed» neu und bricht neben laufendem Alpe 1.0 ab (6.6), dazu Textauflagen der Prüfung zu E4.4–E4.6. `63175cb` E4.8b: `maclock.sh undo` kopiert die Sicherungen zurück statt sie zu verschieben und lässt die Sicherungsordner aus (Nr. 57). `908b834` Plan: Textauflagen der Prüfung zu E4.18a/E4.1b (6.6). | je Commit `tools/test-commit.sh` auf dem vollen Hash: `dda6002f54e8f1e6eeec55c64f8deaf96ee7a052` grün (45 Schritte, 17:14–17:17), `5b5cbe71f13a5fe607f8d578e9f8378b038f6594` grün (47 Schritte, 17:21–17:24, neu `tests/test_spec_matugen.py` und `tests/test_spec_quickshell.py`), `0392fa75d9ad0799d7ea8e04ae5921ae4a1e692a` grün (47 Schritte, 17:30–17:33), `625386f84847b129976aac69039465053df15904` grün (48 Schritte, neu `tests/test_kuerzel_last.py`, 17:39–17:42), `a9420760c106f3f2ad3a26f7009e5728f89c764c` grün (48 Schritte, 17:48–17:51; dazu `go test`/`go vet` von `./internal/clipolicy` und `./cmd/alpe-dienst` auf dem Commit, abgeschottet), `8e4245c3d7dbc9ad8a4b0c70febcd8849d5c08b6` grün (48 Schritte, 71 Node-Testdateien mit 8 bekannten Fehlschlägen, 17:58–18:01), `e9ff015ab29df44199a469b899fa7279c41f63f5` grün (48 Schritte, 18:05–18:08; dazu `go test`/`go vet` von `./internal/server/sysupdate` auf dem Commit, abgeschottet), `536b1aa24103337be93aac48ab8ff1179081542c` grün (48 Schritte, 18:15–18:18), `63175cb3c04650f91f9de8a8b2eb35d79de479ff` grün (48 Schritte, 18:23–18:26), `908b83425815b082b0b4ca8a36c493d437cb64bd` grün (48 Schritte, 18:35–18:38) |
| – | **Haltprüfung auf `908b834`** (Nachtlauf vom 29.11.2026, nach der Uhr des PCs 28.11.2026, 18:38–18:55, in Ruhe; Bericht lokal in `docs/plan/nachtlauf-2026-11-29.md`, «Haltprüfung»). Ladeprüfung gegen die Grundlinien: KWin «gesperrt» mit `--bild-schreibtisch` 37/37, KWin «offen» mit `--bild` 36/36, Hyprland «gesperrt» mit `--bild-sperre` 37/37 (sporadisch 0 von 2), Hyprland «offen» mit `--bild` 37/37 (sporadisch 0 von 1) – je nichts neu, nichts weg, jeder Lauf mit `Connected`, Wiederholungsregel nicht gebraucht. Gegenprobe mit stummem Ersatz-Systembus (KWin «gesperrt») bestanden. qmllint 4900, neu 0, weg 0. `go vet ./...` ohne Meldung, `go test -count=1 ./...` (abgeschottet) 57 Pakete ohne Fehlschlag. Die QML-Änderungen aus E4.6 (Wartungsseite, `SystemUpdateService`, `Brand`) erzeugen keine neue Meldung und lassen keine verschwinden. Vier Pflichtbilder angesehen und beschrieben (die zwei KWin-Bilder gleich wie an den Vortagen; `team_dashboard` nicht zu sehen, Modus «alpe»). **Halt bestanden.** `908b834` ist **am 28.11.2026 gepusht** (vom Maintainer; `origin/phase-a` = `908b83425815b082b0b4ca8a36c493d437cb64bd`). | Tor `tools/test-commit.sh --gruen 908b83425815b082b0b4ca8a36c493d437cb64bd`: Rückgabewert 0 |
| – | **Nachtlauf vom 30.11.2026** (Teil 0 = Abschluss und Zusammenführen, Teil 1 = E4 ab E4.8b-2; Bericht lokal in `docs/plan/nachtlauf-2026-11-30.md`; Zeiten nach der Uhr des PCs, die beim Beginn 28.11.2026 20:32 zeigte). `c3a151b` 0.1: Testvermerk und Haltprüfung zu `908b834` (zwei Zeilen oben), Entscheide vom 28.11.2026 abends (0.8 Nr. 148), 6.1, 6.3, 6.6 und F1 nachgeführt. `50c02f8` 0.2: Merge von `origin/phase-a-e3` (`ebf6ff2`, E3 vom Mac: `packaging/fedora/` – `alpe-shell.spec` mit `%check` im kurzen Laufzeitordner, `%dir %{lizenzdir}`, `(plasma-workspace if kwin)`; `matugen.spec` ohne Netz, `matugen-vendor.sh`; `rpmlintrc` je Paket; `LIESMICH.md` – und die vier `tests/test_spec*.py`). **Teil 1 = E4:** `1c259fe` E4.8b-2: `maclock.sh undo` spielt eine Datei nur zurück, wenn sie genau dem Ergebnis von `apply` aus der Sicherung gleicht, sonst nennt es sie (0.8 Nr. 148 (1)); Kopf berichtigt; dazu Textauflagen der Prüfung zu Teil 0 (6.3, Nr. 147 (6)). `b8125a1` E4.8d: `alpe restore` entpackt nie über `~/.config/alpe/design-sicherung/` und `umzug-1.1/` und nennt sie (6.6, Nr. 57); dazu Textauflagen der Prüfung zu E4.8b-2 (Nr. 57, F1). `a52e3c3` E4.11-0: `lockscreen.sh` nimmt `kreadconfig6`, `kwriteconfig6` und den Greeter über `ALPE_KREADCONFIG`, `ALPE_KWRITECONFIG`, `ALPE_GREETER` (ohne Verhaltensänderung), neuer Test `tests/test_lockscreen.py`; dazu Textauflagen der Prüfung zu E4.8d (Kommentar in `tools/alpe`, F1). `7b22a1f` E4.15-0: `entfernen.sh` nimmt `systemctl`, `kwriteconfig6`, `qdbus6`, `pacman`, `rpm`, `sudo` über `ALPE_*`-Variablen (ohne Verhaltensänderung), neuer Test `tests/test_entfernen.py`. `e181ccc` E4.8c: `lockscreen.sh hyprlock` legt `layout.vorher.json` nur an, wenn sie fehlt (Nr. 57); statische Prüfung von `greeter()` im Test. `58c033a` E4.8a: `alpe entfernen` kopiert `fastfetch/config.json*.vor-alpe` und `~/.local/bin/alpe.vorher` zurück statt sie zu verschieben (Nr. 57); dazu Textauflagen der Prüfung zu E4.8c. `b7e6b6f` E4.15a: `alpe entfernen` schaltet `alpe.service` unter KDE und Hyprland aus (`disable --now`) statt die Unit von 1.0 anzuhalten (6.6); Test auch mit den Unterskripten im Temp-Baum. `1dc5e9d` E4.15a, Nachbesserung 1: früh nur `disable`, `stop alpe.service` als letzter Schritt (Programme aus dem Starter liegen in der Kontrollgruppe der Unit). `0e581fc` E4.15a, Nachbesserung 2: beides nur, wenn es `alpe.service` gibt (`LoadState`), Rückgabewert 0. `75fe433` E4.15b: `alpe entfernen --alles` zeigt die Pakete nur an und nennt den Befehl, führt `sudo pacman -Rns` nie aus (6.6); Meldung zu `exec-once` nur, wenn die Zeile aus 1.0 da ist. `d6b354e` Plan: Stand bis E4.15b. | je Commit `tools/test-commit.sh` auf dem vollen Hash: `c3a151b0e71fcb174d0321f22eed2f9038af12ab` grün (48 Schritte, 20:41–20:44), `50c02f8e73ec78d733a50bfe289a637aa74806b5` grün (48 Schritte, 20:47–20:50), `1c259fec1586c6cc1ed331f374f62322a58720cd` grün (48 Schritte, 21:01–21:04), `b8125a15b44fe1626f6bc64621e3b2211b00b030` grün (48 Schritte, 21:16–21:19), `a52e3c3f082f65e08c2f89613d2c4fa4372b97cd` grün (49 Schritte, neu `tests/test_lockscreen.py`, 21:33–21:36), `7b22a1f5ffaee52a97a288f0412f2fe2a8c1e978` grün (50 Schritte, neu `tests/test_entfernen.py`, 21:40–21:43), `e181ccc27d3a531594219a9c31cfae502dba8389` grün (50 Schritte, 21:55–21:58), `58c033a88a4266c40a7815df7686d16c46a9fa58` grün (50 Schritte, 22:08–22:11), `b7e6b6f721aa5c0dd6eef306922f2f83fbecfbdf` grün (50 Schritte, 22:23–22:26), `1dc5e9d9a25821ebe08ff3cc5950c1969b471678` grün (50 Schritte, 22:37–22:40), `0e581fce250e823f1bd5cb9d7722273fe489d2a0` grün (50 Schritte, 22:50–22:53), `75fe433558e84d1bda7f4f28e3a2b3429a179738` grün (50 Schritte, 23:05–23:08), `d6b354e25c7ccf7ad605237b404b256f19ad5828` grün (50 Schritte, 23:17–23:20) |
| – | **Haltprüfung auf `d6b354e`** (Nachtlauf vom 30.11.2026, nach der Uhr des PCs 28.11.2026, 23:20–23:37, in Ruhe; Bericht lokal in `docs/plan/nachtlauf-2026-11-30.md`, «Haltprüfung»). Ladeprüfung gegen die Grundlinien: KWin «gesperrt» mit `--bild-schreibtisch` 37/37, KWin «offen» mit `--bild` 36/36, Hyprland «gesperrt» mit `--bild-sperre` 37/37 (sporadisch 0 von 2), Hyprland «offen» mit `--bild` 37/37 (sporadisch 0 von 1) – je nichts neu, nichts weg, jeder Lauf mit `Connected`, Wiederholungsregel nicht gebraucht. Gegenprobe mit stummem Ersatz-Systembus (KWin «gesperrt») bestanden. qmllint 4900, neu 0, weg 0. `go vet ./...` ohne Meldung, `go test -count=1 ./...` (abgeschottet) 57 Pakete ohne Fehlschlag. Der Nachtlauf änderte kein QML und keinen Go-Code. Vier Pflichtbilder angesehen und beschrieben (gleich wie an den Vortagen). **Halt bestanden.** `d6b354e` ist **am 28.11.2026 gepusht** (vom Maintainer; `origin/phase-a` = `d6b354e25c7ccf7ad605237b404b256f19ad5828`). | Tor `tools/test-commit.sh --gruen d6b354e25c7ccf7ad605237b404b256f19ad5828`: Rückgabewert 0 |
| – | **Nachtlauf vom 01.12.2026** (Teil 0 = Abschluss und Zusammenführen, Teil 1 = E4 ab E4.15c; Bericht lokal in `docs/plan/nachtlauf-2026-12-01.md`; Zeiten nach der Uhr des PCs, die beim Beginn 28.11.2026 23:41 zeigte). `d9000bc` 0.1: Testvermerk und Haltprüfung zu `d6b354e` (zwei Zeilen oben), Entscheide vom 28.11.2026 spät abends (0.8 Nr. 149), 6.3 und F1 nachgeführt. `b5c5af2` 0.2: Merge von `origin/phase-a-e3` (`2c3d1c9`, E3 vom Mac: Crate-Archiv von `matugen` mit `cargo vendor-filterer` für x86_64 und aarch64; `packaging/fedora/matugen-vendor.sh`, `matugen.spec`, `LIESMICH.md`, `tests/test_spec_matugen.py`). **Teil 1 = E4:** `3310bd9` E4.15c: `alpe entfernen --alles` lässt alle Sicherungen stehen und nennt sie, zeigt `alpe-shell`, spielt fastfetch vor dem Leeren zurück, `~/.config/hypr/alpe` nur ohne Einbindung; Zustand der Unit aus `LoadState`/`ActiveState`, `hyprland-session.target` des Dienstes, Startzeilen von 1.0 nach `bootstrap.sh`, ganze Hilfe (6.6); dazu Textauflagen der Prüfung zu Teil 0. `516e0b1` E4.15c, Nachbesserung 1: `hyprland-session.target` nur, wenn Hyprland eines mitliefert oder nichts es mehr startet; Suchen unter `~/.config/hypr` mit `grep -R` (Verweise), ohne Sicherungen und Kommentare. `4d50271` E4.15a-2: unter Hyprland auch die Unit von 1.0 am Schluss anhalten, nur wenn sie läuft, im selben `stop`; Rückfrage «Enter drücken» ohne `--ja` mit Terminal (Nr. 149 (5)). `ab7eabd` E4.8a-2: fastfetch aus der `.vor-alpe` nur, solange `alpe-logo.txt` da ist, und vor `programme/fastfetch` der Sicherung; `programme/<app>` ohne Sicherungen anzufassen (Nr. 149 (6)); dazu Textauflagen zu E4.15a-2. `dcfb159` V2: `tools/test.sh` ruft `bash -n` je Datei auf (vorher prüfte der Schritt nur `get.sh`), dazu `packaging/*/*.sh` (Nr. 149 (1)); neuer Test `tests/test_testsh_skripte.py`. `693968f` E4.2: `resolveShellPath` für `doctor` und den neuen Unterbefehl `alpe-dienst shell-path`, Stufe der Suche (`LocateShellConfigStage`), kein stiller Rückfall bei ungültigem `-c`/`ALPE_SHELL_DIR`, «Install Type» nach der Stufe (6.6, Nr. 125 (1)). `8210729` E4.3: `alpe start` – Pfad über `shell-path`, `exec` in `alpe-dienst -c … run`, Haken für die Einstellungen von 1.0 mit Rückgabewert 78, `RestartPreventExitStatus=78` (6.1, Nr. 100); Go-Test des Befehls `shell-path` (Auflage zu E4.2). `8e99ce3` E4.3b: Desktop-Datei `Exec=alpe start` (Nr. 125 (1)); dazu Textauflagen zu E4.3. `8bafef8` E4.7: Marke `alpe-sperrpaket` von `make sperrpaket`; `make install` bricht bei einem Sperrpaket ohne Marke unter `PREFIX` ab, `ALT_SPERRPAKET=ueberschreiben` ersetzt es (Nr. 139 (2)). `2b6d432` E4.12a: `kde-sitzung.sh` mit `alpe.service`, `kde ein` schaltet die Unit von 1.0 ab und prüft den Haken, `aus --jetzt`/`plasma-jetzt` halten Alpe an und starten erst danach plasmashell (über `systemd-run`); `entfernen.sh` schaltet unter KDE erst am Schluss um; `design.py service()` mit `alpe.service` (6.2, 6.6); neuer Test `tests/test_kde_sitzung.py`; dazu Textauflagen zu E4.7. `ed5802c` E4.12a, Nachbesserung 1: `kde aus` schaltet auch die Unit von 1.0 ab, `plasma-jetzt` bricht bei maskiertem plasmashell ab, Meldung vor der Rückfrage unter KDE. `d7f13d6` E4.12b: `design.py apply` nennt fehlende Symbolthemen (kora, breeze, samt `Inherits`), `export` nur im Repository (Nr. 91, 105). `4da8c1a` E4.14a: `alpe doctor`, Teil «Dienst» (`alpe doctor dienst`): `alpe.service`, Dienst = Oberfläche über `shell-path`, Alpe 1.0, Entwicklungsmodus, Nutzerkopie des Sperrpakets; Hilfe mit dem ganzen Kopf (6.6, Nr. 125 (3)); dazu Textauflagen zu E4.12a und der Plan zu E4.12b. `a54c9f8` E4.14a, Nachbesserung 1: Muster `alpe-dienst … run` für die Shell ausserhalb der Unit, Pakete von 1.0 nach 7.2 Schritt 9 (Arch und Fedora, nur zeigen), `cmd_ram` ohne `install.sh`; Plan 6.5. `c1c2dc4` E4.14b: `alpe doctor`, Teil «Pakete» (`alpe doctor pakete`): kora und breeze da und woher (Arch `pacman -Qm`, Fedora dnf5 `%{from_repo}`, fremdes COPR genannt; Nr. 91, 99, 105). `130c7d1` Plan: Stand bis E4.14b. | je Commit `tools/test-commit.sh` auf dem vollen Hash: `d9000bc46ed7e7422daf91edd7e806896dcbee04` grün (50 Schritte, 23:47–23:50), `b5c5af2c178737b01a5c36365d9c8eb220817f60` grün (50 Schritte, 23:54–23:57), `3310bd96d93558997d6c2fa899b36e4820ac3ed1` grün (50 Schritte, 00:13–00:16), `516e0b1025c966bbdab38bdf984a9db96b0377bc` grün (50 Schritte, 00:26–00:29), `4d50271f2d9c80582e62e233b64760b116282a71` grün (50 Schritte, 00:44–00:47), `ab7eabd4b3b7fdb98d52295c07f6c4a36ecb87a8` grün (50 Schritte, 00:55–00:58), `dcfb1592ff22207579635aeda26ed0f90f0fc5e9` grün (51 Schritte, neu `tests/test_testsh_skripte.py`, 01:03–01:06), `693968f5c9528fffb7e0b518e7e5ee8ea5e485b9` grün (51 Schritte, 01:09–01:12; dazu `go vet`/`go test` von `./internal/config` und `./cmd/alpe-dienst` auf dem Commit, abgeschottet), `821072944d232d54587463a37a396c69d89edb17` grün (51 Schritte, 01:23–01:26; dazu `go vet`/`go test` von `./cmd/alpe-dienst` auf dem Commit), `8e99ce33ce2e5315cb9f967ecfd9e366c2d4a5c7` grün (51 Schritte, 01:39–01:42), `8bafef896d405f44b85552da9c3bbff626e60e02` grün (51 Schritte, 01:51–01:54), `2b6d432ea5afe5b978d4fc44d2951a4f0041aed8` grün (52 Schritte, neu `tests/test_kde_sitzung.py`, 02:10–02:13), `ed5802cc8531af0e7c56fd1469b5f33a3bd4c091` grün (52 Schritte, 02:25–02:28), `d7f13d61f2891ac26e5f37083910447dc82ea92b` grün (52 Schritte, 02:36–02:39), `4da8c1aa3f707c4a17e84c2ecffb65997ca03cca` grün (52 Schritte, 02:42–02:45), `a54c9f87bfec5b82888adf066d33ed4497a79b27` grün (52 Schritte, 02:54–02:57), `c1c2dc4376d933d2f1e1d50281085060f9c2b2e4` grün (52 Schritte, 03:03–03:06), `130c7d17f38bdb5df0989680bfc22b673d59ba78` grün (52 Schritte, 03:12–03:15) |
| – | **Haltprüfung auf `130c7d1`** (Nachtlauf vom 01.12.2026, nach der Uhr des PCs 29.11.2026, 03:15–03:32, in Ruhe; Bericht lokal in `docs/plan/nachtlauf-2026-12-01.md`, «Haltprüfung»). Ladeprüfung gegen die Grundlinien: KWin «gesperrt» mit `--bild-schreibtisch` 37/37, KWin «offen» mit `--bild` 36/36, Hyprland «gesperrt» mit `--bild-sperre` 37/37 (sporadisch 0 von 2), Hyprland «offen» mit `--bild` 37/37 (sporadisch 0 von 1) – je nichts neu, nichts weg, jeder Lauf mit `Connected`, Wiederholungsregel nicht gebraucht. Gegenprobe mit stummem Ersatz-Systembus (KWin «gesperrt») bestanden. qmllint 4900, neu 0, weg 0. `go vet ./...` ohne Meldung, `go test -count=1 ./...` (abgeschottet) 57 Pakete ohne Fehlschlag. Der Nachtlauf änderte kein QML; Go nur in `core/cmd/alpe-dienst` und `core/internal/config` (E4.2, E4.3). Vier Pflichtbilder angesehen und beschrieben (gleich wie an den Vortagen). **Halt bestanden.** `130c7d1` ist **am 29.11.2026 gepusht** (vom Maintainer; `origin/phase-a` = `130c7d17f38bdb5df0989680bfc22b673d59ba78`). | Tor `tools/test-commit.sh --gruen 130c7d17f38bdb5df0989680bfc22b673d59ba78`: Rückgabewert 0 |
| – | **Nachtlauf vom 02.12.2026** (Teil 0 = Abschluss und Vermerke, Teil 1 = E4 abschliessen ab E4.3c; Bericht lokal in `docs/plan/nachtlauf-2026-12-02.md`; Zeiten nach der Uhr des PCs, die beim Beginn 29.11.2026 10:51 zeigte; Gegenproben mit einem Fallenordner vorne im `PATH`). `0169bc9` 0.1: Testvermerk und Haltprüfung zu `130c7d1` (zwei Zeilen oben), Entscheide vom 29.11.2026 (0.8 Nr. 150), F1 und Hinweis für die echten Tests. **Teil 1 = E4:** `29bd8a2` E4.3c: Desktop-Datei `Exec=/usr/bin/alpe start`, Makefile schreibt `/usr/bin/` auf `PREFIX/bin/` um (Nr. 150 (3)); dazu Textauflagen der Prüfung zu Teil 0. `7e18710` E4.8a-3: `alpe entfernen`: fastfetch ohne Einstellung von vor Alpe – `programme/fastfetch` übergangen, `config.jsonc` von Alpe weg (Nr. 150 (6)); mit `--alles` nennt es bei bleibendem `~/.config/hypr/alpe` die älteste `hyprland.lua` aus `.alpe-backups` (Nr. 150 (1)); `summe()` im Test ohne Abbruch; dazu Textauflagen zu E4.3c. `019b0db` E4.14c: `alpe-dienst doctor`: Hinweis bei matugen unter 4.1 (Quellwahl des Designs), Warnung bei fehlenden Klängen von `sound-theme-freedesktop` (Nr. 147 (5)); dazu Textauflage zu E4.8a-3 (6.6). `70df4bb` E4.12c: `alpe kde ein` legt `alpe.service.d/kde.conf` mit `QT_QPA_PLATFORMTHEME=kde` an, `kde aus` entfernt ihn (Nr. 150 (7)). `2923512` E4.12d: `alpe design apply` bricht in `alpe.service` ab (`/proc/self/cgroup`, Nr. 150 (5)); Export-Test trennt (Auflage zu E4.12b). `e4d3c96` E4.11: Sperrbildschirm nach Variante A: `lockscreen.sh` kopiert nichts mehr ins Home, Systempaket über `XDG_DATA_DIRS`, Einstellungsseiten ohne `~/alpe/tools`; `make install` legt unter `share/alpe/lockscreen` nur `hyprlock.conf` ab, löscht ein Sperrpaket ohne Marke erst direkt vor dem neuen, `ALT_SPERRPAKET` nur von der Befehlszeile (Nr. 86, Auflagen zu E4.7); dazu Textauflagen zu Gruppe 1. `a580ed7` E4.11, Nachtrag: der Fall «Abbruch vor dem Sperrpaket» in `tests/test_makefile.py` trennt. `dd57e76` E4.11, Nachbesserung 1: `AlpeLockTab.qml` trennt die Suchpfade erst nach dem Zusammensetzen (vorher verschmolz `XDG_DATA_HOME` mit dem ersten Eintrag von `XDG_DATA_DIRS`), Test der Erkennung; dazu Textauflagen. `1674dd7` E4.8c-2: `lockscreen.sh hyprlock`: Sicherung unter `~/.local/state/alpe`, einmal aus `~/.cache/alpe` kopiert, abweichendes Layout in `layout.vorher-<Zeitstempel>.json` (Nr. 149 (4)); `alpe entfernen` schützt `layout.vorher*.json` und nennt die älteste `hyprland.lua` neutral, samt Hinweis, wenn sie selbst `alpe` einbindet (Auflage zu E4.8a-3). `44ba3ba` E4.8d-2: `alpe restore` lässt auch `plugins.beiseite/` und die Namensmuster aus 7.4 Schritt 6 aus (Nr. 149 (3)); `doctor pakete` vergleicht das COPR genau (Auflage zu E4.14b); Test: fehlende Funktion als Fehler; dazu Textauflagen zu E4.8c-2. `6ed92e8` E4.16: `alpe backup`: Orte von 1.1 dazu, die von 1.0 bleiben bis Umzug-Ende, die Sicherungsordner unter `~/.config/alpe` nicht im Archiv und genannt; dazu Textauflagen zu E4.8d-2. `730f178` E4.9: `alpe entwicklung ein [PFAD]|aus`: Bau in einen neuen Ordner, Drop-in nur mit `Environment=`, Nutzerkopie des Sperrpakets nur über `make sperrpaket` (6.5); dazu Textauflagen zu E4.16. `3360dbc` E4.13: `alpe einrichten` (`tools/einrichten.sh`): Haken wie `alpe start` vor allem anderen, Plugins, Sperrbildschirm, Titelleisten, `alpe.service` (KDE: `kde ein`, Hyprland: `systemd enable`), nichts ins Home kopiert (6.1); neuer Test `tests/test_einrichten.py`. `2c72739` E4.10: `alpe update`: Entwicklungsmodus (anhalten, `git pull`, Neubau, wieder starten), Paket (`paru`/`sudo dnf`, dann `alpe einrichten`), Weg ohne Paket Abbruch bis F2, Archiv-Weg entfällt (6.6, Nr. 101); dazu Textauflagen zu E4.13 (6.1). `6699548` E4.8c-3: `lockscreen.sh hyprlock`: Abbruch vor dem Überschreiben, wenn eine nötige Sicherung nicht entsteht (Auflage zu E4.8c-2). `fae74a4` E4.17: Texte: `alpe entfernen` zeigt Pakete nur (README, `tools/alpe`, `get.sh`), `docs/technik.md` (Sperre unter KDE, `maclock.sh undo`, `bash -n`), `maclock.sh` (Kopf, Pfad in der Meldung), Hinweise zu breeze und kora, `AlpePerformanceTab.qml` ohne `install.sh`/`backend.sh`; dazu Auflagen zu E4.10 (`update` im Repository unter `~`), E4.13 (Test unter KDE) und `design.py` (rc von `lockscreen.sh`). `80d412e` E4.17, Auflage A1: Texte zu den Speicher-Arenen (`alpe restart` startet bei «inactive» die eigene Instanz), Weg ohne Paket wieder jedes Werkzeug unter `~`, `docs/technik.md` (Stand 1.0 in einzelnen Abschnitten, `lockscreen.sh install`). `P1` Plan: Stand bis E4.18, Textauflagen zu E4.18 (Sicherungsnamen bleiben nach Umzug-Ende, 6.6 nachgeführt, Gründe in `namen-ausnahmen.txt`). `94a3833` E4.18: Marken «umzug-ende» statt der fünf Ausnahmen mit Frist «E4» in `tools/namen-ausnahmen.txt` (Auftrag 1.4; Nr. 148 (2), 149 (5)): `tools/alpe` (doctor dienst, `restart`, `BACKUP_PATHS`), `entfernen.sh`, `kde-sitzung.sh`, `backend.sh` (ganz), `alpe-kwin.py`, `tests/test_kwin.py`, Harness-Testdaten, `sysupdate`-Test der Pakete von 1.0; Beispielausgaben und Parsertests in `sysupdate` auf `alpe-shell`/`alpe-dienst`. | je Commit `tools/test-commit.sh` auf dem vollen Hash: `0169bc97eb4337d0b32791bf1462f7c25426caee` grün (52 Schritte, 10:59–11:02), `29bd8a2ba7c14f7419db70c56b13426476047b47` grün (52 Schritte, 11:11–11:14), `7e1871073ee65141a6f6cfa76706111e7cd7df05` grün (52 Schritte, 11:23–11:26), `019b0dba8c585b265dcb3bd460c5b4f107d864ee` grün (52 Schritte, 11:38–11:41; dazu `go vet`/`go test` von `./cmd/alpe-dienst` und `./internal/matugen` auf dem Commit, abgeschottet), `70df4bb8196d82211b565402de12da3ceac678e0` grün (52 Schritte, 11:46–11:49), `29235126e2b531fa68c80860d7e770e111ddaba4` grün (52 Schritte, 11:55–11:58), `e4d3c960c1e3c95fd1bc5b0c287ed2ff54a0732c` grün (52 Schritte, 12:09–12:12), `a580ed768dc523ded43223ff9bb0929bfb18097a` grün (52 Schritte, 12:16–12:19), `dd57e76cb0e7b02afeffb4918176f399959e4dd2` grün (52 Schritte, 12:31–12:35), `1674dd7bf1b22f79d77bf6ca22e7c7816b7bc649` grün (52 Schritte, 12:42–12:45), `44ba3baa3afbf4f2275bd8a19823d7ef73263d4f` grün (52 Schritte, 12:57–13:00), `6ed92e8eb8af6e29f6b0a469ab741d58d4136dce` grün (52 Schritte, 13:10–13:13), `730f1783be4a6667cc7de49b7409b4ffa272a8f1` grün (52 Schritte, 13:24–13:27), `3360dbcdb651757af06b0997642dad6f8a3960ec` grün (53 Schritte, neu `tests/test_einrichten.py`, 13:41–13:44), `2c727399dc3d7e3d9cdb9f99271fefc6c39bd8da` grün (53 Schritte, 13:56–13:59), `66995483a4f444a02e12afe0aa686cbb60b10c13` grün (53 Schritte, 14:10–14:13), `fae74a4ebb1a32397c513e4ac52acfed4b1c69c2` grün (53 Schritte, 14:24–14:27), `80d412e5eb751bfc8c47545590d8bb15b52d7ce4` grün (53 Schritte, 14:36–14:39), `94a3833340e0529e5dcc61bbbcf6f40fff7ff86b` grün (53 Schritte, 14:48–14:51; dazu `go vet`/`go test` von `./internal/server/sysupdate` auf dem Commit), `35ee3177be5795425ba1ca6421b75974170766e3` grün (53 Schritte, 15:03–15:06) |
| – | **Haltprüfung auf `35ee317`** (Nachtlauf vom 02.12.2026, nach der Uhr des PCs 29.11.2026, 15:06–15:26, in Ruhe; Bericht lokal in `docs/plan/nachtlauf-2026-12-02.md`, «Haltprüfung»). Ladeprüfung gegen die Grundlinien: KWin «gesperrt» mit `--bild-schreibtisch` 37/37, KWin «offen» mit `--bild` 36/36, Hyprland «gesperrt» mit `--bild-sperre` 37/37 (sporadisch 0 von 2), Hyprland «offen» mit `--bild` 37/37 (sporadisch 0 von 1) – je nichts neu, nichts weg, jeder Lauf mit `Connected`, Wiederholungsregel nicht gebraucht. Gegenprobe mit stummem Ersatz-Systembus (KWin «gesperrt») bestanden. qmllint 4900, neu 0, weg 0. `go vet ./...` ohne Meldung, `go test -count=1 ./...` (abgeschottet) 57 Pakete ohne Fehlschlag. Der Nachtlauf änderte QML nur in `AlpeLockTab.qml`, `AlpeLockDesignTab.qml`, `AlpePerformanceTab.qml` und in Kommentaren der Harnesse; Go in `cmd/alpe-dienst`, `internal/matugen`, `internal/server/sysupdate`. Vier Pflichtbilder angesehen und beschrieben (gleich wie an den Vortagen). **Halt bestanden.** `35ee317` ist **am 29.11.2026 gepusht** (vom Maintainer; `origin/phase-a` = `35ee3177be5795425ba1ca6421b75974170766e3`). | Tor `tools/test-commit.sh --gruen 35ee3177be5795425ba1ca6421b75974170766e3`: Rückgabewert 0 |
| – | **Stand des Systems vor dem Nachtlauf vom 03.12.2026** (Punkt 0.1; nach der Uhr des PCs 29.11.2026, 15:33–15:54; Bericht lokal in `docs/plan/nachtlauf-2026-12-03.md`, «0.1»). Fassungen (`pacman -Q`): qt6-base 6.12.0-5.1, qt6-declarative 6.12.0-4.1, pyside6 6.12.0-3.1, python 3.14.10-2, kwin 6.8.3-1.1, hyprland 0.57.2-1.1, quickshell 0.3.2-1.1, linux-cachyos 7.3.4-1. `/var/log/pacman.log` (nur gelesen): seit 29.11.2026 15:30 kein Eintrag, die zwei `pacman -Su` vom 29.11.2026 (13:01, 15:28) ohne Transaktion, letzte Paketänderung am 26.11.2026 – **kein Systemupdate seit dem Halt auf `35ee317`**. Prüfung auf `35ee317` wie eine Haltprüfung, ohne Änderung im Repository: Ladeprüfung KWin «gesperrt» 37/37, KWin «offen» 36/36, Hyprland «gesperrt» 37/37 (sporadisch 0 von 2), Hyprland «offen» 37/37 (sporadisch 0 von 1), je nichts neu, nichts weg, mit `Connected`; Gegenprobe mit stummem Ersatz-Systembus bestanden; qmllint 4900, neu 0, weg 0; `go vet` ohne Meldung; `go test -count=1 ./...` 57 Pakete ohne Fehlschlag; vier Bilder angesehen, gleich wie am 02.12. **Alles wie am 02.12.** | `tools/test-commit.sh 35ee3177be5795425ba1ca6421b75974170766e3` grün (53 Schritte, 15:33–15:36) |
| – | **Nachtlauf vom 03.12.2026** (Teil 0 = Stand des Systems und Abschluss, Teil 1 = Nachträge zu E4 (N1–N6), Teil 2 = Lizenzpunkte, Teil 3 = Aufteilung von F1 nur im lokalen Bericht; Bericht lokal in `docs/plan/nachtlauf-2026-12-03.md`; Zeiten nach der Uhr des PCs, die beim Beginn 29.11.2026 15:29 zeigte; Gegenproben mit dem Fallenordner vorne im `PATH`). `360ae88` 0.3: Testvermerk und Haltprüfung zu `35ee317`, Stand des Systems (zwei Zeilen oben), Entscheide (0.8 Nr. 151), F1. **Teil 1:** `d4219e6` N1: `alpe backup` packt `alpe.service.d/entwicklung.conf` und `layout.vorher*.json` nicht ein, `alpe restore` entpackt nie darüber und ruft danach `daemon-reload` (Nr. 151 (3), 6.6). `bc9d4de` N2: `alpe einrichten` schaltet die Sitzung nie um (kein `kde ein`, kein `systemd enable`), zeigt Zustand und Befehl; Kürzel einmal mit Marke `kuerzel-eingerichtet` nach Erfolg (Nr. 151 (1), 6.1, 6.6). `97740f4` N2, Nachbesserung 1: `kuerzel.py vorgaben` endet mit 1, wenn kglobalaccel eine Änderung ablehnt (keine Marke); Test auch für KDE «schon umgeschaltet»; 6.4 Schritt 4 «nach Rückfrage». `1a9de9b` N4: `alpe entfernen` nimmt `entwicklung.conf` mit der Kopfzeile von `alpe entwicklung ein` zurück, dann `daemon-reload`; `alpe doctor dienst` meldet Drop-ins mit fehlendem `ALPE_DIENST`/`ALPE_SHELL_DIR` (Nr. 151 (4), 6.6). `022a1c3` N3: `alpe.service` mit `ALPE_DISABLE_HOT_RELOAD=1`, `entwicklung.conf` setzt `0`, `alpe update` nennt im Paketweg «alpe restart» (Nr. 151 (2), 6.1, 6.5, 6.6); dazu Hinweis je Drop-in in `doctor dienst` (Befund zu N4). `365f020` N5: Sicherungsnamen in `SICHERUNGEN`/`RESTORE_SKIP_NAMEN` mit Einträgen «dauerhaft» statt Marken, Gründe der Zeilen-Ausnahmen berichtigt, Zeile für `backend.sh` gestrichen (Nr. 151 (5), 2.3.3); Test in `tests/test_umbenennen.py`. `8e59830` N6: offene Code-Auflagen vom 02.12.: `maclock.sh undo` nennt eine Sicherung, die ein Verweis ist («nicht benutzt»); `design.py` unterscheidet bei scheiterndem `lockscreen.sh hyprlock` «nicht gestaltet» und «Layout eingetragen, hyprlock.conf nicht übernommen», Test des Rückgabewerts; `make install` entfernt eine liegengebliebene Marke `alpe-entwicklung` im Ziel; Test «keine Frist E4 mehr». **Teil 2:** `22aab03` 2.1: Snapcraft-Zeichen neutral: `snap.svg` und sein `NOTICE`-Eintrag weg, Symbol `package_2`, Farbe der Symbole als Eigenschaft von `SourceBadge.qml` (Kachel: `contentColor`, Zeile: `supportingContentColor`); `CC-BY-SA-3.0` bleibt bis zur Spec im Feld (4, 6.2). `a53e1b0` 2.2: Regler Helligkeit und Kontrast des Logos nur bei den Modi «os» und «custom» (`LauncherButtonOptions.qml`, `AppsDockOptions.qml`), Test in `shell/tests/settings-launcher-logo.test.mjs`. `016d157` 2.3: Logo-Code (`erzeugen.py`, `LogoShape.js`) unter MIT, Bilddateien weiter CC BY-SA 4.0; `NOTICE`, Köpfe, Nr. 142. `4a4a8e9` 2.4: `NOTICE`: Herkunft von `packaging/fedora/quickshell.spec`; PKGBUILD `check()`: `XDG_RUNTIME_DIR` in einem kurzen Ordner aus `mktemp -d /tmp/alpe-check.XXXXXX`, `trap` in einer Subshell räumt ihn weg (wie `%check` der Spec); Textauflagen zu 2.1. `ac84018` P1: Plan: Stand bis 2.4, Textauflagen zu 2.3/2.4 (6.3). | je Commit `tools/test-commit.sh` auf dem vollen Hash: `360ae88734cd5613ff8db93e47a6699b67f7cf6e` grün (53 Schritte, 15:58–16:01), `d4219e68fd9833733af6a4e00bdca8cb1aa589f6` grün (53 Schritte, 16:08–16:11), `bc9d4de5da1fffcddb80c4041344591b65d362a2` grün (53 Schritte, 16:19–16:22), `97740f4a28b569c85f4c527e29148912bebe53ec` grün (53 Schritte, 16:32–16:35), `1a9de9b1fc1623a018992813adbf12536fb26d33` grün (53 Schritte, 16:41–16:44), `022a1c3c9ded4e8898f3196a796d53f8587ff356` grün (53 Schritte, 16:53–16:56), `365f020a163ff1989cb196fed3ba1fbc19b7f1d7` grün (53 Schritte, 17:00–17:04), `8e59830f2b0c33d351667e1477166ae2ca0b7473` grün (53 Schritte, 17:10–17:13), `22aab03429da871e9413a426cebe3632919a7e4a` grün (53 Schritte, 17:27–17:30), `a53e1b0f73ca984a908e1aaa286fc9cf4d6228e1` grün (53 Schritte, 17:34–17:37), `016d157773132c9a8a82c15f79e48ca8922a36bd` grün (53 Schritte, 17:41–17:45), `4a4a8e9d072b3089826faa600b6cdbf116ff9835` grün (53 Schritte, 17:49–17:53), `ac840181d2348e496f23649272ceb18805db6084` grün (53 Schritte, 18:00–18:03) |
| – | **Haltprüfung auf `ac84018`** (Nachtlauf vom 03.12.2026, nach der Uhr des PCs 29.11.2026, 18:03–18:20, in Ruhe; Bericht lokal in `docs/plan/nachtlauf-2026-12-03.md`, «Haltprüfung»). Ruheprüfung ohne fremden Lauf, `/var/log/pacman.log` ohne Eintrag nach 29.11.2026 15:28 (kein Systemupdate während des Laufs). Ladeprüfung gegen die Grundlinien: KWin «gesperrt» mit `--bild-schreibtisch` 37/37, KWin «offen» mit `--bild` 36/36, Hyprland «gesperrt» mit `--bild-sperre` 37/37 (die zwei als sporadisch geführten Notizblock-Meldungen der Grundlinie traten diesmal beide auf, 2 von 2 gesehen – weder neu noch fremd), Hyprland «offen» mit `--bild` 37/37 (sporadisch 0 von 1) – je nichts neu, nichts weg, jeder Lauf mit `Connected`, Wiederholungsregel nicht gebraucht. Gegenprobe mit stummem Ersatz-Systembus (KWin «gesperrt») bestanden. qmllint 4900, neu 0, weg 0. `go vet ./...` ohne Meldung, `go test -count=1 ./...` (abgeschottet) 57 Pakete ohne Fehlschlag. Der Nachtlauf änderte QML in `SourceBadge.qml`, `LauncherTile.qml`, `LauncherRow.qml`, `LauncherButtonOptions.qml`, `AppsDockOptions.qml` und `LogoShape.js` (Kommentar); Go nicht. Vier Pflichtbilder angesehen und beschrieben (gleich wie an den Vortagen). **Halt bestanden.** `ac84018` ist **am 29.11.2026 gepusht** (vom Maintainer; `origin/phase-a` = `ac840181d2348e496f23649272ceb18805db6084`). | Tor `tools/test-commit.sh --gruen ac840181d2348e496f23649272ceb18805db6084`: Rückgabewert 0 |
| – | **Nachtlauf vom 04.12.2026** (Teil 0 = Abschluss und Entscheide zu F1, Teil 1 = Fedora-Dateien nachführen, Teil 2 = F1.0–F1.5; Bericht lokal in `docs/plan/nachtlauf-2026-12-04.md`; Zeiten nach der Uhr des PCs, die beim Beginn 29.11.2026 18:36 zeigte; Gegenproben und Tests des Umzugs mit dem Fallenordner vorne im `PATH`). `bca71a8` 0.1: Testvermerk und Haltprüfung zu `ac84018` (zwei Zeilen oben), Entscheide zu den Fragen 1–14 vor F1 (0.8 Nr. 152), Bestandsliste (7.9) und Aufteilung von F1 (7.10), 7.1/7.2/7.5 danach berichtigt. **Teil 1:** `0f94bb3` 1.1: `CC-BY-SA-3.0` aus `License:` der Spec, `license=()` des PKGBUILD und 6.2; Texte der Spec und von `packaging/fedora/LIESMICH.md` nach N2 und 2.3, Test in `tests/test_spec.py`; dazu Textauflagen der Prüfung zu 0.1 (7.2, 7.5, 7.7, 7.10). **Teil 2 (F1):** `0c275a8` F1.0: Testgerüst – `tests/umzug_baeume.py` baut erfundene Bäume wie nach 1.0 (KDE, Hyprland mit Lua) im Temp-HOME, Stand und Vergleich (sha256, Inode, mtime), Fallen; `tests/test_umzug.py`. `f018adc` F1.0, Nachbesserung 1: der Test prüft als Erstes sein HOME (rc 2), `tools/test.sh` gibt ihm ein Temp-HOME; Sicherungen im Aufbau von `deployer.go`, Drop-ins wie 1.0, `kwinrulesrc` im Format von KWin 6.8, fehlende Orte aus 7.9, Attrappen über `ALPE_*`. `3ad8928` F1.1: `tools/umzug.py` (Schritt 1 «Prüfen», Protokoll, eine Sperre, Fortsetzen, Generationen, Schutzliste), `alpe umzug`, `TOOLS`; dazu Textauflagen zu 1.1 und F1.0. F1.1, Nachbesserung 1: Ausnahmen der Schutzliste vollständig (`neuer_ordner_beiseite`, `sicherung_anlegen` exklusiv), Rückweg liest unter der Sperre, weitere Generation entsteht in einem Aufbau-Ordner, Abbrüche im Rückweg und beim Anlegen einer Generation getestet, Testhaken nur mit `ALPE_UMZUG_NUR_TEMP`, `--jetzt` bis F1.7 nicht verfügbar (`76bf998`). F1.2: Schritt 2 «Sichern» – `umzug-1.1/sicherung.tar.gz` ohne Sicherungen und ohne Bilder aus `hypr/`, Verweise als Verweise, über Temp-Datei mit `fsync`; ein vollständiges bleibt; `aus_archiv()` für die Rückwege; Platzschätzung über die Archivliste (`2b18c5a`). F1.2b: Schritt 3 «Paket» – installiert nichts, prüft nur die Dateien des Pakets, zeigt sonst den Befehl (`paru -S alpe-shell` bzw. COPR und `sudo dnf install alpe-shell` nach os-release) und hält mit «wartet auf Paket» an (Rückgabewert 4, fortsetzbar; `e2502e4`). Nachtrag zu F1.2/F1.2b: Archiv mit allen Ausgabedateien unter den alten Namen (`altnamen.go`) und den übrigen Einbindungen aus 7.6; os-release nach os-release(5); Abbrüche im Weg «wartet» (`ea1ec6e`). F1.3a: Schritt 4 «Dateien» – `~/.config/dms` (ohne `plugins/`, F1.3b), `~/.local/state/dms`, Zwischenablage und Mitteilungen nach `…/alpe`, nie überschreibend (Temp-Datei und `os.link`), Kollision ins Protokoll, Layout-Sicherung einmal Cache → State; geplante Dateien und Ordner vor dem Kopieren im Protokoll; Rückweg entfernt nur unveränderte Kopien und setzt die Ordnerzeiten zurück; `--nur-dateien` (nur `settings.json`, `plugin_settings.json`, `session.json`, Status «nur Dateien», wartet bis 5 s auf die Sperre); dazu C2/C3 zu F1.2 (`2946f77`). F1.3a, Nachbesserung 1: `--nur-dateien` nicht mit `--check`/`--zurueck`, setzt einen vollen Schritt 4 nur für die drei Dateien fort, ehrliche Meldung bei «fertig», `alpe start` mit Zeitgrenze, leerem stdin und Nachprüfung, Fehler in Schritt 4 halten an statt abzustürzen, Zwischenablage gegen die Schutzliste, Ordner-Verweise genannt (`1034a53`). F1.3b: Plugins – Nutzerkopien mitgelieferter Plugins unter `~/.config/alpe/plugins` über einen Aufbau-Ordner nach `plugins.beiseite/<Zeit>/` (auch mit `--nur-dateien`), fremde und angepasste bleiben, Meldungen für Plugins, die unter 1.1 nicht laden; Rückweg kopiert zurück; dazu Auflagen zu F1.3a (`timeout -k 5`, eigene Meldung bei Zeitüberschreitung, Grenze höchstens 80 s, Ausweg in der Meldung zu F5, stdin-Test; `21bec90`). P1: Plan: Stand bis F1.3b, Textauflagen zu F1.3b (7.2, 7.7, 7.10, Kopf von `tools/umzug.py`; `929489a`). | je Commit `tools/test-commit.sh` auf dem vollen Hash: `bca71a834fbf3b8249dbbb554bc7b4a294510fac` grün (53 Schritte, 18:45–18:48), `0f94bb3898d00bd428cc22b70019e5cfe2263f9e` grün (53 Schritte, 19:00–19:03), `0c275a8dfb19c12074aa97a1708e9e1df0d4042f` grün (54 Schritte, neu `tests/test_umzug.py`, 19:09–19:12), `f018adc0d669a6e4b6dc98c1b5853f4f5de5f111` grün (54 Schritte, 19:31–19:34), `3ad892826bf84a23e03f67697121ac8c3517ec19` grün (54 Schritte, 19:53–19:57), `76bf9989ab27a1ca74d0062baf6925bcd4fb6e97` grün (54 Schritte, 20:12–20:15), `2b18c5a655ceef9c6d76c37a7e44496d2b459666` grün (54 Schritte, 20:32–20:36), `e2502e49c44d08b5143d3a61aaa24093e66ea047` grün (54 Schritte, bis 20:53:48), `ea1ec6ef1417132658f8d7f538e303055e59eed1` grün (54 Schritte, bis 21:09:59), `2946f773e79defcaa936e9d0aa4e997331ba4acb` grün (54 Schritte, bis 21:36:51), `1034a53b69b29b3a3c2966b2e295c5d9da0de67b` grün (54 Schritte, bis 22:01:01), `21bec90530f1e9fffb626c2c623e81c124b25d52` grün (54 Schritte, bis 22:22:14), `929489ab743fb3a4b2c11d614ba9111847e421c2` grün (54 Schritte, bis 22:40:40; Protokoll `test-929489ab….log` im Belegordner des Nachtlaufs vom 04.12.2026) |
| – | **Haltprüfung auf `929489a`** (Nachtlauf vom 04.12.2026, nach der Uhr des PCs 29.11.2026, 22:41–22:58, in Ruhe; Bericht lokal in `docs/plan/nachtlauf-2026-12-04.md`, «Haltprüfung»). Ruheprüfung ohne fremden Lauf, `/var/log/pacman.log` ohne Eintrag nach 29.11.2026 18:00 (kein Systemupdate während des Laufs). Tor `tools/test-commit.sh --gruen 929489a…` rc 0. Ladeprüfung gegen die Grundlinien: KWin «gesperrt» mit `--bild-schreibtisch` 37/37, KWin «offen» mit `--bild` 36/36, Hyprland «gesperrt» mit `--bild-sperre` 37/37 (sporadisch 0 von 2), Hyprland «offen» mit `--bild` 37/37 (sporadisch 0 von 1) – je nichts neu, nichts weg, jeder Lauf mit `Connected`, Wiederholungsregel nicht gebraucht. Gegenprobe mit stummem Ersatz-Systembus (KWin «gesperrt») bestanden. qmllint 6.12.0, 1013 Dateien, 4900, neu 0, weg 0. `go vet ./...` ohne Meldung, `go test -count=1 ./...` (abgeschottet) 57 Pakete ok. Haltbilder (alle vier angesehen): KWin «gesperrt» Schreibtisch im ausgelieferten Design, KWin «offen» Material-Vorlage «alpe» mit Starter-Knopf, Hyprland «gesperrt» Sperre der Shell (schwache Streifen oben, bekannter F1-Punkt), Hyprland «offen» wie KWin «offen». **Halt bestanden.** `929489a` ist **am 30.11.2026 gepusht** (vom Maintainer; `origin/phase-a` = `929489ab743fb3a4b2c11d614ba9111847e421c2`). | Tor `tools/test-commit.sh --gruen 929489ab743fb3a4b2c11d614ba9111847e421c2`: Rückgabewert 0 |
| – | **Nachtlauf vom 05.12.2026** (Teil 0 = Abschluss, Entscheide zu den geparkten Fragen, Auflagen im Bestand; Teil 1 = F1.4, F1.5, F1.7, F1.6, F1.8, F1.9; Bericht lokal in `docs/plan/nachtlauf-2026-12-05.md`; Zeiten nach der Uhr des PCs, die beim Beginn 30.11.2026 19:01 zeigte; Gegenproben in einem eigenen Scope mit dem Fallenordner vorne im `PATH`). 0.1: Testvermerk und Haltprüfung zu `929489a` (zwei Zeilen oben), Entscheide zu den geparkten Fragen (0.8 Nr. 153), Abschnitt 7 danach berichtigt; ältere Widersprüche (Pakete von 1.0 unter Fedora in 6.6, Einschalten unter KDE in 6.1 und im Kopf von `packaging/systemd/alpe.service`, `CC-BY-SA-3.0` in Nr. 130 (1) und `offene-faelle.md`), Absatz «Lizenzen» in `packaging/fedora/LIESMICH.md` (`8989b9e`). **0.2 (Auflagen und Entscheide im Bestand):** `0658f25` 0.2a: Plugins an der ID erkannt, alte Namen auch in `requires` und D*-Typen, Aufbau-Ordner exklusiv über `beiseite_aufbau`, Anleitung mit Adresse, Rückweg nennt Übersprungenes (C-a bis C-f); Verweisziele im Archiv, Halt mit «wartet» an Ordner-Verweisen, Rechte 0600/0700, «Umzug schon erfolgt», Ordnerzeiten nur in `…/alpe`, Kennungen von 1.0 im Testbaum (Nr. 153 (3), (5)–(9)). `8a869d1` 0.2b: `alpe start` mit Zeitgrenze 30 s (1–45 s) und Start nach «Umzug schon erfolgt», `alpe doctor` ohne `dms-shell`, `alpe doctor sport` (Plugin des Pakets). `3916a9a` 0.2c: `tools/umzug.py` 755, Test jedes Skripts in `TOOLS` gegen die rpmlintrc, Gegenprüfung über Satzgrenzen in `tests/test_spec.py`. `4a062dc` K1–K3 (Auflagen der Prüfung zu 0.2): Rückweg hält an Ordner-Verweisen auf seinen Wegen, der Text «Umzug schon erfolgt» an einer Stelle geprüft, Aufbau-Ordner beim ersten Lauf exklusiv. **Teil 1 (F1):** `4e62d54` F1.4: WirePlumber – `51-dms-audio-aliases.conf` → `51-alpe-audio-aliases.conf` im vollen Schritt 4, Rückweg im aktuellen Stand, `AudioService.qml` nur noch mit dem neuen Namen, Ausnahme (Frist F1) entfernt; Ladeprüfung KWin «gesperrt» 37/37. `3528367` A1–A3 (Auflagen der Prüfung zu F1.4): Weg über `*.vor-umzug` getestet, Rückweg auch im Fall «keine», eine alte Datei als Verweis über das Archiv, Umbenennen nie überschreibend. `017d1bb` F1.5: Schritt 5 – Nutzerkopie des Sperrpakets ohne Marke ins Archiv und weg, `lockscreen.sh install` aus dem Paket, Standbild neben das Video des eingespielten Designs, Rückweg; F1.5, Nachbesserung 1 (`37b1c35`): Probe mit dem Systempaket vor dem Entfernen der Kopie, auch bei `ShellPackage=org.alpe.desktop`, Beginn von `install` im Protokoll, `ShellPackage` im Rückweg nur, wenn das Paket auffindbar ist, Abbrüche beim Standbild; C1–C3 (Auflagen der Prüfung dazu, `e140b7c`): die Probe schreibt nichts, Archivprüfung davor, Tests zu Rückweg und Fehlern von `lockscreen.sh`. `defec16` F1.7: Schritt «Dienste» – `wants`-Verweise auf `alpe.service`, Drop-ins von 1.0 ins Archiv und weg, `kde.conf` unter KDE, ohne `--jetzt` kein `systemctl`; F1.7, Nachbesserung 1 (`9035746`): `--jetzt` nur `daemon-reload` und `start alpe.service`, keine Temp-Reste nach Abbrüchen, vorhandener Verweis bleibt, jede Zeile genannt, Hinweis «Neustart»; D1–D2 (Auflagen der Prüfung dazu, `30fe959`): Meldung bei gescheitertem Start mit möglichem Stand und Ausweg, Hinweis bei schon eingeschaltetem `alpe.service`. `379462b` F1.6, Teil im Umzug: Schritt «Kürzel» – Tasten der neun Aktionen von 1.0 merken, Brücke von 1.0 entladen und ihre Aktionen abmelden, Befehle in eigenen Befehlskürzeln nach Tabelle 7.4, WindowClasses; F1.6a, Nachbesserung 1: Tasten nach dem Dateiformat von KConfig gelesen und zurückgeschrieben, `kwinrulesrc`, Befehle mit Pfad, Zeilen mit `dms://` bleiben ganz, Sicherung vorher im Protokoll, Rückweg nach Abbrüchen getestet (`5df2248`). K-a bis K-c (Auflagen der Prüfung dazu): Rückweg schreibt die Tasten aller gemerkten Aktionen, sobald die Brücke entladen ist; `\,`/`\;` wie in KConfig; Tests für `kwinrulesrc` (Probelauf, Sicherungen, Abbruch, Gegenfall) (`1ebcb86`). `928cc13` F1.6b, Teil in der Shell: `alpe-kwin.py kuerzel-uebernehmen` aus `KwinService.qml` – gemerkte Tasten auf die `alpe-*`-Aktionen, nie doppelt, Vermerk im Protokoll; F1.6b, Nachbesserung 1: Signatur `(ai)(i)`, kein Vermerk bei Fehlern an kglobalaccel, Tausch unabhängig von der Reihenfolge, `unregister` ausgewertet, Abbrüche mit Fortsetzen, Rückweg nennt die gesetzten Tasten (`6860a7a`; F1.6 abgenommen). L1–L7 (Auflagen der Prüfung dazu): dieselbe Taste bei zwei Aktionen von 1.0 vor dem Fixpunkt aufgelöst, Rückweg-Hinweis auch ohne Vermerk der Shell, Fallen in `tests/test_kwin.py`, Abbruch im Tausch, Sz-Ligatur wie Qt (`a5ef737`). `70129d8` F1.8a: Schritt «Hyprland», Aufbau – `hypr/dms/` → `hypr/alpe/` mit Kollisionen, Verweise in `.lua`/`.conf`, die `source`-Zeile der Umlenkung auskommentiert, `hypr/alpe.conf` entfernt, älteste `hyprland.lua` im Protokoll; F1.8a, Nachbesserung 1 (`64e7448`): die Startzeile von 1.0 (`hl.exec_cmd("dms run")` im Startblock) auskommentiert bzw. ohne systemd-Start zu `alpe start`, Verweise nur mit Ziel in `hypr/alpe/`, Konfigurationsdateien als Verweis genannt, Byte für Byte, Ordner-Verweise genannt bzw. «wartet», Hinweise in Probelauf und Ausgabe (F1.8a abgenommen). M1–M4 (Auflagen der Prüfung dazu): ein schon eingeschaltetes `alpe.service` zählt als systemd-Start, «Dienste» rät nach `alpe start` nicht zu einem zweiten Startweg, `hypr/dms` ohne Schrägstrich nur mit Ordner, `alpe.conf` bleibt bei nicht umschreibbarer Datei, alle Hinweise aus den Kopien (`d4d3a78`). `565d0a5` F1.8b: Befehle, IPC-Ziele, Layer, Ebenen-Variablen und eigene Regeln nach der Tabelle 7.4 in den Kopien, in `hypr/*.lua|*.conf` und `environment.d`; Rückweg der Regeln im aktuellen Stand (7.7) (F1.8 abgenommen). P1–P6 (Auflagen der Prüfung dazu): `dms:geometry`, Ordner-Verweise auf den Wegen des Rückwegs, Warten an `environment.d` nur bei Bedarf, Abbruchschleife wieder über alle Schritte am Hyprland-Baum, Lua-Verkettung mit Pfad bleibt, Hinweis zum Startweg nur unter Hyprland und mit den Kopien (`c6677b6`). F1.9a: Schritt «Einbindungen» – Verweise auf die Ausgabedateien (GTK, kitty, Alacritty, foot, Ghostty, WezTerm, Discord-Clients) und `mimeapps.list` auf `alpe*`, fehlende neue Ausgabedateien als Kopie der alten, Rückweg im aktuellen Stand (`b7ca478`); F1.9a, Nachbesserung 1 (`34cecb6`): Schritt nach «Dienste», alte Namen nie ins Leere, GTK-Verweis neben dem wirklichen Ziel; Pa, Pb (F1.8 abgenommen, F1.9a abgenommen). Qa–Qc (Auflagen der Prüfung dazu): eine inzwischen von 1.1 geschriebene neue Datei übernehmen, Abbruchstelle im Rückweg getestet, stehengebliebene Startzeile auch bei eingeschaltetem `alpe.service` genannt (`93bcf8a`). F1.9b: Einbindungen mit Namen (KDE-Farbschema, qt5ct/qt6ct, Zed, Emacs, fcitx5; Kopien mit dem Namen im Inhalt wie `altnamen.go`), eigene matugen-Vorlagen (`dank16` → `palette16`, Nr. 47), Autostart-Abhängigkeiten `dms.service` → `alpe.service` (`b09d7bd`; F1.9 abgenommen). R1–R4 (Auflagen der Prüfung dazu): Rückweg der Einträge mit Namen auch nach einem Wechsel hell/dunkel durch 1.1, Neulesen bei fremder Änderung, `~/.emacs.el`; dazu jede Datei, die der Schritt umschreiben kann und die beim Sichern schon da ist, im Archiv (`1b71cc1`, bestanden). **Ende des Laufs: F1.4, F1.5, F1.7, F1.6, F1.8 und F1.9 abgenommen (Umfang des Auftrags erreicht); danach Plan-Commit und Haltprüfung.** Plan-Commit `3030bf1` («Stand», Textauflagen zu R). Die geparkten Fragen sind seit dem 02.12.2026 entschieden (0.8 Nr. 154). | je Commit `tools/test-commit.sh` auf dem vollen Hash: `8989b9ee3f47a0272b7608c4deb5faabe7daa09f` grün (54 Schritte, 19:13:36–19:17:33), `0658f25aaff259e829ea4e2f55d41166b506fdf3` grün (54 Schritte, bis 19:40:37), `8a869d1ed7e3b70906d738eec5ab35e1c79520cb` grün (54 Schritte, bis 19:46:44), `3916a9a0319defcc8e0d8d26ef3d2129fcdf3ceb` grün (54 Schritte, bis 19:51:32), `4a062dc507d6a8959475d1178e50e0a61c9ba8cd` grün (54 Schritte, bis 20:14:20), `4e62d54d5bdf6890a69da963493b9ff244137909` grün (54 Schritte, bis 20:27:11), `3528367e1b83ac8811d45c812e76f235c0d120ff` grün (54 Schritte, bis 20:51:23), `017d1bb02cd52687c3af1e4ea87cf6f006f50c13` grün (54 Schritte, bis 21:17:29), `37b1c3503350d8d4c75e7fedb08f02cb646b2e98` grün (54 Schritte, bis 21:47:49), `e140b7cf432aae4ac7fc93b84930b7f94e23eb4f` grün (54 Schritte, bis 22:12:58), `defec16efe2f30e16874d0ebbd7cc3d67e17d643` grün (54 Schritte, bis 22:50:41), `90357460b2f47784ec624815df82b9c150894706` grün (54 Schritte, bis 23:27:45), `30fe9591cc8c11d5a8ab9ec0f58f5beab06ea54c` grün (54 Schritte, bis 23:56:24), `379462bf8113bf5fdc8a1c3126cdc2a01a6c0bec` grün (54 Schritte, bis 00:51:36), `5df2248c0fb3db8e651b6a971f9e03ee31008686` grün (54 Schritte, bis 01:54:59), `1ebcb863e44a94fdb3793da8b93dbc6db4865e45` grün (54 Schritte, bis 02:48:41), `928cc133bd0483e2bd32cde6353dc954ecf969b4` grün (54 Schritte, bis 03:28:24; Ladeprüfung KWin «gesperrt» 37 gleich, 0 neu), `6860a7ad5dc1d81ad732d1070ba6bdfb306cf199` grün (54 Schritte, bis 04:31:33; Ladeprüfung KWin «gesperrt» 37 gleich, 0 neu), `a5ef737d5cd03100e1c00022cf49df7305e4c55a` grün (54 Schritte, bis 05:30:17), `70129d8f56120b52f335c8a3222f21bea0491817` grün (54 Schritte, bis 06:23:02), `64e744852b138ecb8d88b86a9f52e6e381a2ed65` grün (54 Schritte, bis 07:43:06), `d4d3a78fdccde4b59f2c1e414d20bbb9f9d9d573` grün (54 Schritte, bis 08:45:56), `565d0a54d12ca88e2941354f2023a90b7aff1630` grün (54 Schritte, bis 09:44:20), `c6677b616168e8f5e838a5ced000cc08f90b9270` grün (54 Schritte, bis 11:06:15), `b7ca4784ba495e39d2dfc0c839f93357c336b107` grün (54 Schritte, bis 12:41:20), `34cecb609d85acc37acf9eb6b6c0964ac5c16b5d` grün (54 Schritte, bis 14:27:37), `93bcf8ae39551c3bd776a38f7fafd187fa87815e` grün (54 Schritte, bis 16:13:01), `b09d7bd934d3795a4ad4710bc312175a24627527` grün (54 Schritte, bis 18:16:51), `1b71cc1878bd75b571d7999ca7eb0727da53f771` grün (54 Schritte, bis 22:49:28), `3030bf1101de41cbd36878f9f06a7af9792a16fd` grün (54 Schritte, 01.12.2026 23:26:18 bis 02.12.2026 00:02:08) |
| – | **Haltprüfung auf `3030bf1`** (Nachtlauf vom 05.12.2026, nach der Uhr des PCs 02.12.2026, 00:04–00:21, in Ruhe; Bericht lokal in `docs/plan/nachtlauf-2026-12-05.md`, «Haltprüfung»). Ruheprüfung ohne fremden Lauf, `/var/log/pacman.log` ohne Eintrag ab 30.11.2026 19:00 (kein Systemupdate während des Laufs). Ladeprüfung gegen die Grundlinien: KWin «gesperrt» mit `--bild-schreibtisch` 37/37, KWin «offen» mit `--bild` 36/36, Hyprland «gesperrt» mit `--bild-sperre` 37/37 (sporadisch 0 von 2), Hyprland «offen» mit `--bild` 37/37 (sporadisch 0 von 1) – je nichts neu, nichts weg, jeder Lauf mit `Connected`, Wiederholungsregel nicht gebraucht. Gegenprobe mit stummem Ersatz-Systembus (KWin «gesperrt») bestanden. qmllint 6.12.0, 1013 Dateien, 4900, neu 0, weg 0. `go vet ./...` ohne Meldung, `go test -count=1 ./...` (abgeschottet) 57 Pakete ok. Der Nachtlauf änderte QML und Python der Shell nur in F1.6b (`KwinService.qml`, `alpe-kwin.py`); Go nicht. Haltbilder (alle vier angesehen): KWin «gesperrt» Schreibtisch im ausgelieferten Design, KWin «offen» Material-Vorlage «alpe» mit Starter-Knopf, Hyprland «gesperrt» Sperre der Shell (schwache Streifen oben, bekannter F1-Punkt), Hyprland «offen» wie KWin «offen». **Halt bestanden.** `3030bf1` ist **am 02.12.2026 gepusht** (vom Maintainer; `origin/phase-a` = `3030bf1101de41cbd36878f9f06a7af9792a16fd`). | Tor `tools/test-commit.sh --gruen 3030bf1101de41cbd36878f9f06a7af9792a16fd`: Rückgabewert 0 |
| – | **Nachtlauf vom 06.12.2026** (Teil 0 = Abschluss, Entscheide zu den geparkten Fragen, Auflagen im Bestand; Teil 1 = F1.9c, F1.10, F1.11, F1.12, F1.13; Bericht lokal in `docs/plan/nachtlauf-2026-12-06.md`; Zeiten nach der Uhr des PCs, die beim Beginn 02.12.2026 20:30 zeigte; Gegenproben in einem eigenen Scope mit dem Fallenordner vorne im `PATH`). 0.1: Testvermerk und Haltprüfung zu `3030bf1` (zwei Zeilen oben), Entscheide zu den geparkten Fragen (0.8 Nr. 154), Abschnitt 7 und 0.6 Nr. 1 danach berichtigt (`ce4d2d9`). **0.2 (Entscheide Nr. 154 im Bestand):** `06c20c6` 0.2a: Basisordner zählen nicht als Ordner-Verweis, WirePlumber auch mit `--nur-dateien` (Fall «nur alt»), `gtk.css` in einen fremden Ordner nur genannt, nie in einen Git-Arbeitsbaum von 1.0, Rückweg der Einbindungen und Schritt Hyprland werten `_ersetze_bytes` aus; dazu Textauflagen zu 0.1. `3e4d52b` 0.2b: `docs/plugins-anpassen.md` als Doku im Paket (Makefile, Spec; 6.1), Anleitung einmal je Lauf mit lokalem Pfad und Adresse auf den Tag. `41627df` 0.2c: die Shell vermerkt den Stand der `alpe-*`-Einträge vor dem Setzen, der Rückweg setzt sie im aktuellen Stand zurück; Mitteilung, wenn eine gemerkte Taste nicht gesetzt wurde (Ladeprüfung KWin «gesperrt» 37/37). `f4bb864` K: Auflagen K1–K5 zu 0.2 (Git-Bäume von 1.0 einmal je Lauf, in Schritt 1 ins Protokoll; Befehlskürzel werten `_ersetze_atomar` aus; Rückweg hält bei `RuntimeError`/`OSError` an; Meldungen ohne Plan-Nummern; Tests). **Teil 1:** `4c386ff` F1.9c: eigene matugen-Konfigurationen unter `matugen/dms/configs` als Kopie nach `matugen/alpe/configs`, ihre Vorlagen umgeschrieben (7.6). `81cd1f4` C: Auflagen C1–C4 zu F1.9c (Test für den Weg der Git-Bäume über das Protokoll, matugen relativ zu `XDG_CONFIG_HOME`, Meldungen ohne Plan-Verweise, geänderte Konfigurationskopie im Rückweg). `d712c8e` F1.10a: Schritt 10 «Aufräumen» (Bau, Verweise und Desktop-Datei von 1.0 unter `~/.local` nur unverändert gegenüber dem Archiv entfernt, Pakete von 1.0 nur gezeigt) und Marke `fertig`; C und F1.10a bestanden mit Auflagen (CA1, CA2; Zeitpunkt des Entfernens geparkt). D (`459a921`): Auflagen CA1 (Ordner-Verweise im Rückweg und beim Fortsetzen von Schritt 10) und CA2 (Test unlesbarer Protokolle), geprüft mit F1.10b. F1.10b: `alpe umzug aufraeumen [--check]` (volle Liste, Terminal und Rückfrage; Bau von 1.0 nach Option (c), umgezogene Quellen, Kopien mitgelieferter Plugins, `hypr/dms/` nach der Suche nach Restverweisen, Zeilen mit der Marke, leere Ordner; eigener Rückweg; `b6254f7`); D bestanden, F1.10b bestanden mit Auflagen CB1–CB6 (Commit E vor F1.11, mitgeprüft mit F1.11), B3 (Neustart vor `aufraeumen`) geparkt, bis zum Entscheid Weg (b). E: Auflagen CB1–CB6 (Halt bei einem Verweis auf `umzug-1.1`; nur nach abgeschlossenem Umzug ohne begonnenen Rückweg; Liste mit dem heutigen Vergleich mit dem Archiv; Tests für die angehaltenen Wege; `require("dms")`; verwaiste Verweise genannt) und B3 (b); `fb5d0ed`. F1.11: ganzer Rückweg – `--zurueck` und `--check` enden mit der Liste 7.7 je System; Test über Hin- und Rückweg beider Bäume mit der Liste erlaubter Abweichungen `ERLAUBT_RUECKWEG` (je mit Grund), auch mit `aufraeumen` und mit Änderungen nach dem Umzug, danach zweite Generation; jeder Eintrag der Liste von `alpe restore` ist auch für den Umzug geschützt, ausser dem Drop-in `entwicklung.conf`; `b2653af`. G: Auflagen CC1 und CC2 zu F1.11 (erlaubte neue Inodes nur für Einträge, die der Hinweg bzw. `aufraeumen` entfernt oder ersetzt hat; auslösende Zeilen am Ende der Ausgabe); `1fcd209`. F1.12: schlankes `install.sh` als Übergang (7.1) – fragt `alpe umzug --offen`, übergibt an `alpe update --ohne-pull` (Paket nach Rückfrage über `alpe umzug --paket`, dann der Umzug), sonst nur der Hinweis; `alpe update` im Repository von 1.0 ebenso nach `git pull`; Hinweise in `einrichten`, `kde ein`, `doctor` (auch eine eingeschaltete Unit von 1.0); `make install` mit `PREFIX` im Home bricht bei fremdem `bin/alpe` ab (`ALT_ALPE=ueberschreiben`); Tests mit Attrappen für paru, sudo, dnf und git, `git` neu im Fallenordner; `f9bef56`. H: Auflagen CD1 und CD2 zu F1.12 (aus `bootstrap.sh` heraus löst `install.sh` keinen Umzug aus; Test für einen unlesbaren Stand); `c4eb1f0`. F1.13a: Ausgabe und Abschluss (Auftrag 1.5 a–e: Meldungen unter der Schrittzeile, «Nächste Handgriffe», Drop-ins von 1.0 als «Startbefehl von 1.0», Farbdatei-Hinweise nur bei genannter Datei, Plugin-IDs einmal je Liste, `lockscreen.sh`-Ausgabe eingerückt), CC3 zu F1.11 (`rueckweg_liste` nach 7.7), T7 zu F1.12; `cf6da8b`. I: Auflagen CE1–CE3 zu F1.13a (Anleitung einmal am Ende, wenn der Lauf ohne Handgriffe endet; Tests für die Ausgabe im Rückweg und in den Haltewegen; `rueckweg_liste` mit den von der Shell gesetzten Tasten, `kde.conf` nur unter KDE); `79cd02e`. F1.13b: Texte und Plan – `alpe umzug --auskunft` (nur lesend) für `doctor` (Erinnerung an `aufraeumen`) und `alpe entfernen --alles` (älteste `hyprland.lua` aus dem Protokoll, Nr. 152 (10)), Hinweis in `maclock.sh undo` (Nr. 149 (9)), `docs/technik.md` «Umzug von 1.0 auf 1.1» mit Hinweisen zu Anmeldeklang (Nr. 116) und Standbild (Nr. 106), Plan 7.2, 7.6, 7.10; `1a2bf01`. J: Auflagen CF1–CF4 zu I und F1.13b (Tests der Ausgabe in Haltewegen mit schon gesammelter Meldung; `--auskunft aufraeumen` nach einem angehaltenen Rückweg; `doctor` und `entfernen --alles` nennen einen unlesbaren Stand; `docs/technik.md` berichtigt); `f6a454b`. Plan-Commit nach Auftrag 1.6: Textauflagen zu J (Abschnitt 10, Zeile F1: Erledigt-Vermerke zu Nr. 148 (5), 150 (4)/(8), 151 (7); `docs/technik.md` Anmeldeklang), Testvermerk für `f6a454b`. | je Commit `tools/test-commit.sh` auf dem vollen Hash: `ce4d2d9bc1e45e0b1a187b8eff4dbe86fd5f4bfb` grün (54 Schritte, 21:13:55–21:50:27), `06c20c604974f5ff780be7b854751460445cfebe` grün (54 Schritte, bis 00:09:02), `3e4d52b75f9dceb798a31103eda6bf307b9b5805` grün (54 Schritte, bis 02:28:16), `41627df3056f9647998420604ca4638d1d54f529` grün (54 Schritte, bis 04:48:10), `f4bb8647c618090b87e6b008afa3dd4b22f47094` grün (54 Schritte, bis 07:54:40), `4c386ff8cc630676a09d65ce7d791e67896a66ee` grün (54 Schritte, bis 10:20:31), `81cd1f40f838fce5c1180fc558a612d68f30adc3` grün (54 Schritte, 12:53:38–13:31:48), `d712c8ebeca466a0f25a4521f30debeb28f864b4` grün (54 Schritte, 16:19:38–17:03:31), `459a921173b68620fe8520390c891dd7a4db9ac4` grün (54 Schritte, 20:06:19–20:51:16), `b6254f7e975878e0b8d7abc008e399e26a669b04` grün (54 Schritte, 01:05:14–01:49:39), `fb5d0ed20a1d2215b9eda71b4662f800ff645017` grün (54 Schritte, 05:40:41–06:25:29), `b2653af1375802e42be5d2a32ed65ebe0e6b4698` grün (54 Schritte, 10:54:49–11:39:45), `1fcd209d49a116f283f3750e49d688c405b94e35` grün (54 Schritte, 14:00:32–14:45:34), `f9bef567c57cf498561aa252263f631145fa35eb` grün (54 Schritte, 18:20:06–19:05:39), `c4eb1f024fe778e932347ccd1dd3667fa09b48f0` grün (54 Schritte, 21:31:46–22:17:52), `cf6da8bc64ae8d792830b375149dcfb69a8144f0` grün (54 Schritte, 01:53:21–02:38:50), `79cd02ea18819db6fbca39514d7a95d09f54be74` grün (54 Schritte, 06:25:45–07:11:19), `1a2bf01907b3ed79a6bed27e6f5a29c6944b3f25` grün (54 Schritte, 09:22:06–10:07:47), `f6a454b77da4e20cf347e959658fa71748c8e07e` grün (54 Schritte, 11:47:56–12:34:07), `2e24835b43e1fd2931d8a183589b7ecb0358b019` grün (54 Schritte, 14:21:13–15:08:51) |
| – | **Haltprüfung auf `2e24835`** (Nachtlauf vom 06.12.2026, nach der Uhr des PCs 05.12.2026, 15:09–15:25, in Ruhe; Bericht lokal in `docs/plan/nachtlauf-2026-12-06.md`, «Haltprüfung auf `2e24835`»). Ruheprüfung ohne fremden Lauf, `/var/log/pacman.log` unverändert seit den Halt-Belegen vom 03.12. (kein Systemupdate während des Laufs). Ladeprüfung gegen die Grundlinien: KWin «gesperrt» mit `--bild-schreibtisch` 37/37, KWin «offen» mit `--bild` 36/36, Hyprland «gesperrt» mit `--bild-sperre` 37/37 (sporadisch 0 von 2), Hyprland «offen» mit `--bild` 37/37 (sporadisch 0 von 1) – je nichts neu, nichts weg, jeder Lauf mit `Connected`, Wiederholungsregel nicht gebraucht. Gegenprobe mit stummem Ersatz-Systembus (KWin «gesperrt») bestanden. qmllint 6.12.0, 1013 Dateien, 4900, neu 0, weg 0. `go vet ./...` ohne Meldung, `go test -count=1 ./...` (abgeschottet) 57 Pakete ok. Haltbilder (alle vier angesehen): KWin «gesperrt» Schreibtisch im ausgelieferten Design, KWin «offen» Material-Vorlage «alpe» mit Starter-Knopf, Hyprland «gesperrt» Sperre der Shell (feine Querstreifen, Mac-Punkt der echten Tests), Hyprland «offen» wie KWin «offen». **Halt bestanden** (Urteil des Prüfers; Textauflagen TA1–TA3 und keine neue Code-Auflage; die Code-Auflage CG1 aus der Prüfung zu J bleibt für den nächsten Lauf). `2e24835` ist **am 05.12.2026 gepusht** (vom Maintainer; `origin/phase-a` = `2e24835b43e1fd2931d8a183589b7ecb0358b019`). | Tor `tools/test-commit.sh --gruen 2e24835b43e1fd2931d8a183589b7ecb0358b019`: Rückgabewert 0 |
| – | **Nachtlauf vom 07.12.2026** (Teil 0 = Abschluss, Entscheide zu den geparkten Fragen, Nachträge zu F1; Teil 1 = Testzeit; Teil 2 = F2; Teil 3 = CI für Fedora; Teil 4 = Versionssprung auf 1.1; Bericht lokal in `docs/plan/nachtlauf-2026-12-07.md`; Zeiten nach der Uhr des PCs, die beim Beginn 05.12.2026 16:50 zeigte; Vorproben, Entwicklungsläufe, Syntaxprüfungen und `tools/test-commit.sh` je in einem eigenen Scope). 0.1: Testvermerk und Haltprüfung zu `2e24835` (zwei Zeilen oben), Entscheide zu den geparkten Fragen (0.8 Nr. 155), Abschnitt 7 danach berichtigt. 0.2: Nr. 155 (1), (2), (7), (8), CG1 samt der Grenze aus Befund 3 und die Durchsicht der Ausgabe in `23a00cd`; Nr. 155 (6) in `c53fe79`; Nr. 155 (3) (`docs/plan/echte-tests.md`) und die Textauflagen zu 0.1 im Plan-Commit danach (`d2b3be1`). Teil 1: `tests/test_umzug.py` in neun Teile `tests/test_umzug_*.py` mit Gerüst `tests/umzug_gemeinsam.py`, nebeneinander in `tools/test.sh` (`971fc6c`; 3198 Prüfungen = 3133 + 65 Gerüst; `tools/test-commit.sh` 13 min 29 s statt rund 48 min). Teil 2: Aufteilung von F2 in Stücke in 6.4; F2.0–F2.4 `get.sh` (Rechner, Paket, Halt bei 1.0, empfohlene Pakete, Einrichten und Startzeilen; Nachträge bis `1d8961a`, `3f348a4`); F2.5 `bootstrap.sh` als Übergang (`b2dcadb`, `84392b7`); F2.6 `--aus-quelle` (`64f0608`, `4b88ef8`); `alpe restore` und `*.vor-undo` (`edc426c`). Teil 3: Job «fedora» (`a3b965a`, `9996ddb`). Teil 4: Fassung 1.1 (`636ec6d`). Offene Punkte zu F2.5 und F2.6 und die geparkten Fragen im lokalen Bericht; die Fragen sind seit dem 06.12.2026 entschieden (0.8 Nr. 156). | je Commit `tools/test-commit.sh` auf dem vollen Hash (Zeiten nach der Uhr des PCs, 05./06.12.2026; die Zahl der Schritte wächst mit den neun Teilen des Umzugs-Tests ab `971fc6c` und den neuen Tests): `cff30e36343b4d178098315d82baa406c40e13a5` grün (17:43:05–18:30:00), `23a00cdd45a47b41c8015519d27328081585ef26` grün (bis 20:03:53), `c53fe7979f8adba452838b8a854cb3a27dd5c5fa` grün (bis 21:39:05), `d2b3be197df7f642f1c843207f7df244b3040c78` erster Lauf rot (eine Prüfung unter Last, «Platz: frei»; Protokoll überschrieben), Wiederholung grün (22:49:04–00:01:51), `971fc6caedfbbe083af1f2215ec151e4cceb1715` grün (22:02:20–22:15:48), `6b897af5132d2b0824304e708f1e3365409b4f9c` grün (bis 23:19:10), `c7db3d84fa88cf865f1399dffe94b2546260caef` grün (bis 23:19:04), `a222179352230a287f6607b569911cfefee85245` grün (bis 23:49:02), `cb9b50ac45a602f14407c892d2baaacfaf500e22` grün (bis 23:49:03), `eb1462f4390025786e1be683bd50959e6bb27de4` grün (bis 00:22:51), `7ffc586941df7c96c699767534662de7c8f40e9d` grün (bis 00:22:54), `cc65b451c4dd8389faf8198d5a76c341bd1611b3` grün (bis 00:48:18), `0fc3491042533266366f1812501467c6801e9e2f` grün (bis 01:00:09), `7d73504dee130517611d9ccaad16e591f2af875d` grün (bis 01:22:11), `a0bc09553b94cd582906c9da5931dd4b30898e3b` grün (bis 01:32:48), `1035a2ec09e7409696e2e8a5a57e7bf20dd4c20c` grün (bis 02:02:25), `681c5ebcc565750ac23357fe26a666f27297b1ba` grün (bis 02:13:12), `b817c98deebe735f09a583ec66688c46ff8e9fd0` grün (bis 02:49:05), `2bea8b7c051b32a4b7842f163b163287ec85faaf` grün (bis 03:01:58), `030390f832767233f37a283c3e518de17ee87733` grün (bis 03:11:02), `435f8836b1feba07658e3e01e88a95ba894d21fb` grün (bis 03:32:59), `282d4db551916fedc34a6702e5fe15d9bd6b905e` grün (bis 04:08:07), `1d8961ac77e75a5b435dd49f488869a44debbb2c` grün (bis 04:37:42), `3f348a4a5dd5b56855c7f752efb89caa2421dc29` grün (bis 04:57:48), `b2dcadb79ecb6b86b66d494b005d93a3ff57a1c1` grün (bis 05:25:41), `84392b7413185cb5d68553c7a13eb1317546aa48` grün (bis 06:13:43), `bd1cec452dec99f84b3902379f7ef889bb9ae02e` grün (bis 06:48:49), `64f0608722637f53d5e425299e5ed2911b722f5f` grün (bis 07:08:45), `4b88ef8549e6481fea0f310c09e986077d44ac7c` grün (bis 07:44:52), `edc426ce0a8cc077c329c308b432075e0b4f35bd` grün (bis 08:12:51), `a3b965a6cda295d30fd2b9237c287cf6c6b5bc70` grün (bis 08:45:49), `9996ddbdae2749533906974d8f85fba09e18c054` grün (bis 09:17:38), `636ec6dcb3b2df67103b179552eb39cf39302cfe` grün (bis 09:48:41; Ladeprüfung KWin «gesperrt» 37 gleich, 0 neu), `142027d8ed5204ebb48762d41ebfe0a222f7daa4` grün (10:09:35–10:19:28, in Ruhe) |
| – | **Haltprüfung auf `142027d`** (Nachtlauf vom 07.12.2026, nach der Uhr des PCs 06.12.2026, 10:19–10:38, in Ruhe, Beleg zum Tor um 10:47 nachgeholt; Bericht lokal in `docs/plan/nachtlauf-2026-12-07.md`, «Plan-Commit und Haltprüfung auf der Spitze `142027d`»). Ladeprüfung gegen die Grundlinien: KWin «gesperrt» mit `--bild-schreibtisch` 37/37, KWin «offen» mit `--bild` 36/36, Hyprland «gesperrt» mit `--bild-sperre` 37/37, Hyprland «offen» mit `--bild` im ersten Lauf eine fremde Meldung (nur ShaderEffect «'source' does not have a matching property», eine der drei nach der Wiederholungsregel), im zweiten Lauf in Ruhe 37/37 – bestanden, Zählung 2 Läufe, 1 mit Meldung; jeder Lauf mit `Connected`, nichts neu, nichts weg. Gegenprobe mit stummem Ersatz-Systembus (KWin «gesperrt») bestanden. qmllint 4900, neu 0. `go vet ./...` ohne Meldung. Haltbilder (alle vier angesehen): KWin «gesperrt» Schreibtisch im ausgelieferten Design, KWin «offen» Material-Vorlage mit Starter-Knopf «alpe», Hyprland «gesperrt» Sperre der Shell (feine Querstreifen wie zuvor), Hyprland «offen» wie KWin «offen». Volle Ausgabe von `get.sh --check` für Arch und Fedora (Attrappen) im lokalen Bericht. **Halt bestanden** (Urteil des Prüfers, mit Auflagen: Belege nachgeholt; Textauflagen T1–T4 im lokalen Bericht, T5 im Nachtlauf vom 08.12.2026, Teil 0). `142027d` ist **am 06.12.2026 gepusht** (vom Maintainer; `origin/phase-a` = `142027d8ed5204ebb48762d41ebfe0a222f7daa4`). | Tor `tools/test-commit.sh --gruen 142027d8ed5204ebb48762d41ebfe0a222f7daa4`: Rückgabewert 0 |
| – | **Nachtlauf vom 08.12.2026** (Teil 0 = Abschluss und Entscheide; Teil 1 = Mac-Stand aufnehmen; Teil 5 = CI grün machen; Teil 2 = offene Punkte aus F2.5 und F2.6; Teil 3 = Entscheide im Code; Teil 4 = Erhebungen ohne Codeänderung; Bericht lokal in `docs/plan/nachtlauf-2026-12-08.md`; Zeiten nach der Uhr des PCs, die beim Beginn 06.12.2026 11:06 zeigte). Teil 0: Testvermerk und Haltprüfung zu `142027d` (zwei Zeilen oben), Entscheide zu den geparkten Fragen (0.8 Nr. 156), 6.4 und Abschnitt 7 danach berichtigt, Textauflagen T5 der Haltprüfung (`267203a`). Teil 1: Merge des Mac-Stands `phase-a-e3` (`03749b7`; E3 `3a95720`: `alpe-shell` aus dem Stand nach F1 in mock gebaut); Lizenztexte von highlight und ipp im Paket (`7d43377`); Umzug-Test mit der Rückweg-Liste aus der Umgebung des Laufs und XDG ausserhalb von HOME in `tools/test.sh` (`50e2f6d`). Teil 5 (Nachtrag, CI grün): Attrappen protokollieren unabhängig vom `echo` von `/bin/sh` (`bc3190e`); `alpe doctor`/`alpe version` mit git über `ALPE_GIT`, im Klon wie im Worktree (`db6936e`); wiederverwendete Inode-Nummer im Umzug-Test (`89b6e02`, `a245046`); Go-Caches in `test_makefile.py` (`6b79c47`); Prüfregel «Stand der CI zu jedem Halt» in CLAUDE.md und 0.7 Nr. 6 (`30e044a`); PySide6 6.12.1 im Job «tests» geparkt. Teil 2: F2.5 NA1–NA5 und Nr. 156 (6) (`c4fc74f`, `439e86d`, `faac838`); F2.6-1 bis F2.6-6 und Nr. 156 (7) (`10d33a8`, `891c4d6`, `180527c`). Teil 3: Nr. 156 (1), (2), (4), (5) und kora im Probelauf (`7556f88`, `3773a0a`); (3), (9) (`2b2b588`, `9368d43`, `f27a841`); (11) und Kommentar in `Brand.qml` (`878160b`); Textauflagen in Kommentaren (`086ede6`). Teil 4: Erhebungen zu reinem DMS und zu einer frischen Hyprland-Installation ohne Codeänderung, Optionen im lokalen Bericht. Geparkte Fragen und «Für den Maintainer» im lokalen Bericht. | je Commit `tools/test-commit.sh` auf dem vollen Hash (Zeiten nach der Uhr des PCs, 06.12.2026), alle grün: `267203add03801726429537dff94d526bdb8a6d2` (11:27:15–11:42:33), `03749b75e6835c3c95765deb643cbcc9591c2259` (11:42:16–11:55:05), `7d43377fa009f95adeca82a46046016b1c58bf28` (11:57:51–12:07:52), `50e2f6db087a59d48012cbc8ebe456d9508cbabd` (12:20:24–12:29:55), `bc3190e535be342b4de057bbaa676498cde523f7` (12:56:30–13:09:17), `db6936e5cc708b42081695389ae9a7caede9aa04` (13:09:25–13:22:33), `89b6e02f0258dc94457c2d8a324259f1e66136a2` (13:22:41–13:35:28), `6b79c47dc8b7b045ecd18396109f1836d4dfa115` (13:35:35–13:48:23), `30e044adccd244567032ddc1182210af485e0585` (13:48:46–13:57:50), `a245046eafff4a40b958dcd175d9ba781670332e` (14:10:32–14:23:08), `c4fc74fc31262e9d7a299155f81403d62e535c8d` (14:31:14–14:39:49), `439e86d6b77ddbffda64dfe20057e410185896d8` (14:51:47–15:01:11), `faac838407ea2014303719b785087e79215b84c9` (15:07:31–15:19:52), `10d33a8eb29846035d88a71da8d53c3f048c8470` (15:20:10–15:28:58), `891c4d6fed9f3928f296eaa97328d7ede712125f` (15:43:04–15:54:14), `180527c00a58285030c57c35519dc826c3f05480` (15:59:07–16:10:36), `7556f883469f644bcb9149dcd016c72ef2f2ee65` (16:14:27–16:24:19), `2b2b58870b350af503d10893a7ac31a1522cd509` (16:40:31–16:53:20), `878160b0809cd5db4fa0ef084c4eb920f4c16216` (17:03:25–17:12:36), `9368d4374a91ffac6894a50ae12b1eaac10e9f0d` (17:12:38–17:21:44), `3773a0a509fc0694e6f833ec9e00d1a0bd8bf811` (17:30:03–17:39:05), `f27a84164509e06a2a82de6f0789525963b7aa57` (17:51:04–18:00:51), `086ede611e1a6e826d038d066f182f7f42fc286a` (18:10:25–18:20:14), `147cb5195017afb79b923c67285ff05881ac613e` (Plan-Commit, 18:29:17–18:38:51) |
| – | **Haltprüfung auf `147cb51`** (Nachtlauf vom 08.12.2026, nach der Uhr des PCs 06.12.2026, 18:38–18:57, in Ruhe; Bericht lokal in `docs/plan/nachtlauf-2026-12-08.md`, «Kommentar-Commit, Plan-Commit und Haltprüfung auf `147cb51`»). Tor vor der ersten Ladeprüfung. Ladeprüfung gegen die Grundlinien: KWin «gesperrt» mit `--bild-schreibtisch` 37/37, KWin «offen» mit `--bild` 36/36, Hyprland «gesperrt» mit `--bild-sperre` 37/37 (sporadisch 0 von 2), Hyprland «offen» mit `--bild` 37/37 (sporadisch 0 von 1) – je nichts neu, nichts weg, jeder Lauf mit `Connected`, Wiederholungsregel nicht gebraucht. Gegenprobe mit stummem Ersatz-Systembus (KWin «gesperrt») bestanden. qmllint 6.12.0, 1013 Dateien, 4900, neu 0, weg 0. `go vet ./...` ohne Meldung. **CI des letzten gepushten Commits** (zum ersten Mal als Zeile der Haltprüfung, 0.7 Nr. 6): Lauf 47635336414 (`142027d`) – «tests» rot, «arch-paket» grün, «fedora» rot; Ursachen im Nachtlauf behoben, PySide6 6.12.1 geparkt (seither entschieden, 0.8 Nr. 157 (4)). Haltbilder (alle vier angesehen): KWin «gesperrt» Schreibtisch im ausgelieferten Design, KWin «offen» Material-Vorlage mit Starter-Knopf «alpe», Hyprland «gesperrt» Sperre der Shell, Hyprland «offen» wie KWin «offen». **Halt bestanden** (eigene Auswertung nach Prüfregel; der Prüfer hat den Kommentar- und den Plan-Commit mit Auflagen abgenommen; berichtigt im Nachtlauf vom 09.12.2026, Teil 0: KDE-VM 20, 27, 28a, 29 und Mac 5f in `docs/plan/echte-tests.md`). `147cb51` ist **am 06.12.2026 gepusht** (vom Maintainer; `origin/phase-a` = `147cb5195017afb79b923c67285ff05881ac613e`). | Tor `tools/test-commit.sh --gruen 147cb5195017afb79b923c67285ff05881ac613e`: Rückgabewert 0 |
| – | **Nachtlauf vom 09.12.2026** (Teil 0 = Abschluss und Entscheide; Teil 1 = CI; Teil 2 = kleine Entscheide im Code; Teil 3 = reines DMS von Alpe 1.0 unterscheiden; Teil 4 = frisches Hyprland einrichten; Bericht lokal in `docs/plan/nachtlauf-2026-12-09.md`; Zeiten nach der Uhr des PCs, die beim Beginn 06.12.2026 19:00 zeigte). Teil 0: Testvermerk und Haltprüfung zu `147cb51` (zwei Zeilen oben), Berichtigungen in `docs/plan/echte-tests.md` (KDE-VM 20, 27, 28a, 29, Mac 5f), Entscheide zu den geparkten Fragen (0.8 Nr. 157). Teil 1: CI (`849e452` … `15caf10`). Teil 2: kleine Entscheide (`1b4c540` … `5974b0e`). Teil 3: 7.11 Aufteilung (`4337bf6`, `e0491d0`), D3.1–D3.6 (`d3bc502` … `34e3b0a`). Teil 4: 7.12 Aufteilung (`9f9e64c`, `00a3785`), D4.1–D4.2 (`4af8339` … `b6e25f0`). Halt etwa 08:25–19:24 (nach der Uhr des PCs; die Sicherheitsprüfung des Werkzeugs gab kein Urteil), dann **Fortsetzung**: D4.3–D4.5 (`9839ed8` … `d541892`, `b67fc63`, `159cd9f`), dann mit den Entscheiden (11)–(13) zu Nr. 157 D3.7 (`2daf756`, `5ea309f`) und D4.6 (`9db6f9e`, `49b18ae`); jedes Stück vom Prüfer abgenommen (T65 der Prüfung zu `1d6e076`). Neue Fragen (B, unter «Geparkt» im Bericht und in 7.12): H11 («Jetzt einschalten?» ohne `hypr/alpe`), H12 (Frage nach Hyprland bei jedem `alpe update`) – entschieden in 0.8 Nr. 158. Haltprüfung auf der Spitze: Zeile unten. | je Commit `tools/test-commit.sh` auf dem vollen Hash (Zeiten nach der Uhr des PCs; je ein Protokoll, alle grün): 06.12.2026 `c9c6f8fddc5fb5e2ee9b9029b27b4959fd86dde4` (19:16:17–19:26:07), `bf1c1e72a28face0f47473059443a83ebf598444` (19:35:04–19:44:04), `849e452456608100df95b78f98f8c588dd2ca62f` (19:53:25–20:02:23), `d282090892a29dade2348eb90fa5fc79815be1a7` (20:20:45–20:29:39), `2359eef5ea835fe299c7b2bf6b5fc4f4bc465edc` (20:57:34–21:06:41), `67e1b37f723b0bcdade716844fdc45bf4693fb3e` (21:07:27–21:16:31), `15caf10dd05e2db3ffed451c5bdca7f7d9d3820d` (21:28:57–21:37:47), `1b4c5404a99057bc56934fae3e38098e46e26462` (23:13:58–23:22:28), `81c3a3c1f54cc460dad2f4e9ec839cce7bcb7f6e` (23:31:18–23:39:48), `b31d71edf8f9e95dd3874d9a8b5cf65f1704a7a5` (23:56:34–00:05:05); 07.12.2026 `c14a9454a10b8d16cbcadbe93ed30e685059c050` (00:05:11–00:13:43), `ed62920023692f797d860743dcf4df8e7313e1ca` (00:28:43–00:37:16), `64994bcad1589a7bdaae0a7aaed3928667680a97` (00:53:56–01:02:28), `5974b0e1f241de5d2eedb85d1c8c41f422594225` (01:02:34–01:11:14), `4337bf6808b6b60a6303d83cc65a229b4a19b992` (01:19:16–01:27:49), `e0491d0185a18b3463ec9160d1afe22823e9621f` (01:36:32–01:45:04), `d3bc502053702bee3ca262a93587b40343a6b621` (01:58:07–02:06:40), `88e01351d6f99d97fdea52628aca94bffe544bd5` (02:18:14–02:26:47), `5ee488e4b2862c7dbeaadcbafe0501102b3c610e` (02:43:39–02:52:14), `d9bfe2fc4d9f35733fe1f2c01ba3272bd5ca010c` (03:12:58–03:21:32), `223be237bdc5d29a47250148985ac6570746a75d` (03:31:05–03:39:40), `6884c3e67bfe8c01db9a5b55d8f35fddcca3265a` (03:57:40–04:06:20), `bdbce54c2e41c0c4ae6df06330043629e24986cc` (04:35:01–04:43:39), `1cdee44397ef7d67892d094e75015257bd671e2d` (04:53:56–05:02:35), `a81d6f192386bb0cc2d4fb7131c330b7857017d7` (05:19:20–05:28:01), `cd0c39de36c859248ea015378d2a46cfe9bc3c3c` (05:45:54–05:54:35), `34e3b0a9598538746dfc78c52ab44526628c9ad9` (06:13:01–06:21:43), `9f9e64c59c60579ddb38a07b0e5d7f041469a7a3` (06:30:13–06:38:55), `00a378500379a73df94acae46570b05ed00cefd9` (06:47:27–06:56:09), `4af8339e46c7b07261949c6e08f8e67878191c9a` (07:22:17–07:30:58), `a8b39327100185b7bba24fe758849e5c3b5e45e8` (07:39:55–07:48:37), `b6e25f0bd1357e9f7399f83457bc56268ef62c51` (07:57:28–08:06:10), `9839ed8a2e3815c5945c56b97f9dbdf21afcd56d` (19:33:41–19:42:25), `a6edd1629f42ecbf19f85945e9df02dea08157d7` (19:53:27–20:02:43), `29dadaf9d49d13395224a192a5b4064effcdd7f4` (20:16:18–20:25:17), `4b0f06abb4769360d6e2fd73dc00e5fdb45346b8` (20:42:05–20:51:05), `d541892e6391e747f94ee4f8113d5a7f77c22974` (21:01:41–21:10:40), `b67fc63e53f2c685826f01a45582af05fa49b119` (21:23:37–21:32:50), `2daf756630ddbd8fa774242a0bb42d44fd9bc855` (21:52:44–22:01:44), `159cd9ffa68400e344984016ec85662cc959a8ce` (22:14:06–22:23:07), `5ea309f70c73a51c1e314579368825dca5e123a6` (22:32:20–22:41:06), `9db6f9ed125e2a8fd6963a04296d93e4155808a3` (22:52:56–23:01:42), `49b18ae39a7de86ae579f3d0cbb30fcf3cf57227` (23:14:26–23:23:12), `1d6e0762c416bb31cffb6f51130f6e6ed5f669f2` (23:31:44–23:40:31), `59fe68a61a68b91b993c52c2ab0809ee22515d2e` (23:48:54–23:57:42) |
| – | **Haltprüfung auf `59fe68a`** (Nachtlauf vom 09.12.2026, nach der Uhr des PCs 07./08.12.2026, 23:57–00:14, in Ruhe; Bericht lokal in `docs/plan/nachtlauf-2026-12-09.md`, «Haltprüfung auf `59fe68a…`»). Tor vor der ersten Ladeprüfung. Ladeprüfung gegen die Grundlinien: KWin «gesperrt» mit `--bild-schreibtisch` 37/37, KWin «offen» mit `--bild` 36/36, Hyprland «gesperrt» mit `--bild-sperre` 37/37 (sporadisch 0 von 2), Hyprland «offen» mit `--bild` 37/37 (sporadisch 0 von 1) – je nichts neu, nichts weg, jeder Lauf mit `Connected`, Wiederholungsregel nicht gebraucht. Gegenprobe mit stummem Ersatz-Systembus (KWin «gesperrt») bestanden. qmllint 6.12.0, 1013 Dateien, 4900, neu 0, weg 0. `go vet ./...` ohne Meldung. **CI des letzten gepushten Commits** `147cb51` (Lauf 47682440120): «tests» rot (allein `tests/test_svg.py` unter PySide6 6.12.1, behoben in `849e452`), «arch-paket» grün, «fedora» grün. Haltbilder (alle vier angesehen): KWin «gesperrt» Schreibtisch im ausgelieferten Design, KWin «offen» Material-Vorlage mit Starter-Knopf «alpe», Hyprland «gesperrt» Sperre der Shell, Hyprland «offen» wie KWin «offen». **Halt bestanden** (Urteil des Prüfers, eigene Auswertung bestätigt; Textauflagen T68–T71 im Bericht eingearbeitet). `59fe68a` ist **am 08.12.2026 gepusht** (vom Maintainer; `origin/phase-a` = `59fe68a61a68b91b993c52c2ab0809ee22515d2e`). | Tor `tools/test-commit.sh --gruen 59fe68a61a68b91b993c52c2ab0809ee22515d2e`: Rückgabewert 0 |
| – | **Nachtlauf vom 10.12.2026** (Teil 0 = Abschluss und Entscheide; Teil 1 = CI des Pushs von `59fe68a`; Teil 2 = Entscheide im Code; Teil 3 = Reste aus «Offen notiert» vom 09.12.; Bericht lokal in `docs/plan/nachtlauf-2026-12-10.md`; Zeiten nach der Uhr des PCs, die beim Beginn 08.12.2026 06:44 zeigte). Teil 0: Testvermerk und Haltprüfung zu `59fe68a` (zwei Zeilen oben), Entscheide zu den geparkten Fragen (0.8 Nr. 158), 6.4, 7.11 und 7.12 danach berichtigt, `CLAUDE.md` (Nr. 158 (9)) (`15005f5`, Textauflagen `000b76d`). Teil 1: der Lauf 47996607573 zu `59fe68a` war in «tests» und «fedora» rot – `tests/test_hypr_einrichten*.py` liefen in `tools/test.sh` mit dem HOME des Runners; behoben in `579828e` (Auflagen `c5ebd75`). Teil 2: (3) `alpe kde ein`/`aus` bei «DMS erkannt» (`aea064c`, Nachbesserung `b6fac9a`, Auflagen `f3d1275`); (4) Drop-ins bei `--von-dms` (`0415fd7`, Auflagen `698cf23`); Gruppe (1) `1041d66`, (2) `e9b9f87`, (6) `b1f5b7c`, (7) `144b794`, (8) `9410726`, Auflagen `88a4493`, `c319f36`. Teil 3: 3.1 `c1dd23e`, 3.2 `51dca13`, 3.3 `2fcab94`, Auflagen `6ec9bf9` (mit Auflagen abgenommen in der Prüfung zu `adf9c6c`), deren Auflagen K-f/K-g `cd42e8e`; 3.4 (Qt.atob) nur im lokalen Bericht (seit 0.8 Nr. 159 (7) Vermerk in Abschnitt 10). Jedes Stück bzw. jede Gruppe vom Prüfer abgenommen (Auflagen-Commits jeweils in der folgenden Runde mitgeprüft). Neue Fragen (B) und «Offen notiert» im lokalen Bericht. Haltprüfung auf der Spitze: Zeile «Haltprüfung auf `f930468`» unten (nachgetragen im Nachtlauf vom 12.12.2026, Teil 1; 0.8 Nr. 159 «Offen»). | je Commit `tools/test-commit.sh` auf dem vollen Hash grün, alle Rückgabewert 0 (nach der Uhr des PCs, 08.12.2026; gelesen aus den Protokollen `test-*.log` im Belegordner des Nachtlaufs vom 10.12.2026, im Nachtlauf vom 12.12.2026): `15005f581e77f3d9dd8bd4e5a4a383b02f84d5b7` (07:02–07:10), `000b76d8431d2931fca5fdd40113fdf8c2b5b6d2` (07:19–07:28), `aea064ccc7fb7028bc0dc05ce5d83ea8b2f7a655` (07:49–07:58), `b6fac9a2a896b0d093ff8171e0587381fbcd36e5` (08:17–08:26), `f3d12758519042a9db46f738ec7b7383ec2e7137` (08:36–08:45), `579828ed5ab55f0edc965f0904fc912194aa1d9d` (09:11–09:20), `c5ebd75e21a0dbbfc73dc40648a0eafc2c4a3721` (09:29–09:37), `0415fd7a8b071b89af55f4aa6fe976552540a954` (09:54–10:03), `698cf23c9f663b38350a883352477888bf745207` (10:11–10:20), `1041d664fc3b59a0af5f16693931ad88afa12fbb` (10:38–10:47), `e9b9f8764cb5a17c61f9baed73df2485174f8496` (10:57–11:06), `b1f5b7ce07ebbb87ac96d4c1b98e6701d2eaed26` (11:15–11:24), `144b794aa3a6b60856277e49511c28331e62dd21` (11:34–11:43), `94107263d6780e7f68e4afff6d755a5e18698fe8` (12:02–12:11), `88a44937e426e1dfb7ab492fba9c221894a1465b` (12:23–12:32), `c319f36f1800cb471c78a30fa3bb9e0a224d8f28` (12:48–12:57), `c1dd23ee50934bcaf9ba3d9162ebb950e58e3bb5` (13:12–13:21), `51dca13925cc1fcc4cd6a785964515ea5ff4b8a6` (13:44–13:53), `2fcab94e5578d35bb26412060df6e7ea39738794` (14:08–14:16), `6ec9bf9d6edfe3b843f91af22ca0a6d88220bc15` (14:46–14:55), `adf9c6c3686d73cc4ef9d28f32d45bfd650f92e7` (15:04–15:13), `cd42e8ec6f633cb030053920f165aa09f9950e49` (15:36–15:45), `f930468cc34c5524b5a743f04d57285b87ea6117` (15:54–16:03) |
| – | **Haltprüfung auf `f930468`** (Nachtlauf vom 10.12.2026, nach der Uhr des PCs 08.12.2026, 16:03–16:19, in Ruhe; Bericht lokal in `docs/plan/nachtlauf-2026-12-10.md`, «Haltprüfung auf der Spitze `f930468…`»; nachgetragen im Nachtlauf vom 12.12.2026, Teil 1). **Halt bestanden** (Urteil des Prüfers: bestanden mit Auflagen T1–T7; T2, T6 und die Formel «health» nachgetragen im Nachtlauf vom 12.12.2026, T5 mit dem nächsten Commit an `tests/test_umzug_von_dms.py`). Tor: `test-commit.sh` auf `f930468` grün, `--gruen` 0. Ladeprüfung gegen die Grundlinien: KWin «gesperrt» mit `--bild-schreibtisch` 37/37, KWin «offen» mit `--bild` 36/36, Hyprland «gesperrt» mit `--bild-sperre` 37/37 (sporadisch 0 von 2), Hyprland «offen» mit `--bild` 37/37 (sporadisch 0 von 1), je nichts neu, nichts weg, je ein Lauf, Verbindung von `ladepruefung.py` geprüft (health). Gegenprobe mit stummem Systembus bestanden (KWin «gesperrt»). qmllint 6.12.0: 4900 Meldungen, Grundlinie 4900, neu 0, weg 0. `go vet ./...` ohne Meldung. Beleg K-e: `hyprland 0.57.2-1.1`, die echte Beispieldatei `/usr/share/hypr/hyprland.lua` ist auskommentierbar. CI: Lauf 47996607573 zu `59fe68a` – «tests» und «fedora» rot, «arch-paket» grün; Ursache in `579828e` behoben. Vier Bilder angesehen, keine sichtbare Änderung gegenüber dem 09.12. Am 08.12.2026 gepusht. | – |
| – | **Nachtlauf am Mac vom 11.12.2026** (Zweig `phase-a-mac` ab `f930468`; Teil 0 = Messen auf dem unveränderten Stand; Teil 1 = Entscheide 0.8 Nr. 159; Teil 2 = CI des Pushs von `f930468`; Teil 3 = Nr. 159 (3)–(6) im Code; Teil 4 = Paket für Fedora; Bericht lokal in `docs/plan/nachtlauf-2026-12-11-mac.md`; Zeiten nach der Uhr des Mac, die beim Beginn 08.12.2026 19:09 zeigte; Abschaltung 21:27, wieder in Betrieb 22:46, Bestandsaufnahme im Bericht). Teil 0: `tools/test-commit.sh` auf `f930468` am Mac rot – im Scope `TasksMax=64` durch den gleichzeitigen Start der Umzugsteile (Prüfaufbau), mit 1024 ein echter Fehler nur auf einem MacBook mit gesetzter Ladegrenze (`alpe doctor` rief `systemctl` ohne `$SYSTEMCTL`), behoben in `8eb3093`; qmllint 6.11.2 und `go vet` wie am 07.12.; Ladeprüfungen am Mac nicht möglich (kein `kwin_wayland`). Teil 1: `94d80ce`. Teil 2: gh am Mac nicht angemeldet – geparkt; öffentlich gelesen: Lauf 48124018587 «fedora» und «arch-paket» grün, «tests» rot im Schritt «Tests (wie lokal …)», die Go-Schritte übersprungen; am Mac nicht nachstellbar, für den PC geparkt. Teil 3: (3) `3ddbf2e`, (6) `b09d2e5`, (4) `f589653`, (5) `077aaba`, gemeinsam abgenommen. Teil 4: `alpe-shell` 1.1 aus `077aaba` in mock (`fedora-45-aarch64`, ohne --enable-network) rc 0, `%check` 57× ok, rpmlint 0 Fehler, `/usr/share/alpe/hypr/` mit allen neun Vorlagen, beide Lizenztexte von `core/` im Paket. Jedes Stück vom Prüfer abgenommen. Neue Fragen (B) und «Offen notiert» im lokalen Bericht. Haltprüfung auf der Spitze: lokaler Bericht. | je Commit `tools/test-commit.sh` auf dem vollen Hash, alle grün (Zeiten nach der Uhr des Mac; Scope `TasksMax=1024`, `GOMAXPROCS=2`): 08.12.2026 `8eb30939b44ab109a8547cd4d04837f4064e8b35` (20:14:29–20:23:46), `94d80ce9d5b9963f4791b3e8e70ef7f29c84f6db` (21:10:33–21:20:09; nach der Abschaltung nochmals 23:00:23–23:09:32); 09.12.2026 mit dem neuen Werkzeug `3ddbf2edc9f96375813245243f3b89f1bd7895f9` (00:58:14–01:08:17), `b09d2e56fb0cd4a332001f7959b7d63cd67eb3c7` (01:49:51–01:59:44), `f5896535df2eaa573561c3b5957f2035b3f0c8c0` (02:40:16–02:50:18), `077aabac375644718c88d77fb7b1556e80bc121f` (03:30:49–03:40:11) |
| – | **Nachtlauf vom 11.12.2026** (PC; gleichzeitig Lauf am Mac auf `phase-a-mac`; Bericht lokal in `docs/plan/nachtlauf-2026-12-11.md`; Zeiten nach der Uhr des PCs, die beim Beginn 08.12.2026 19:01 zeigte). Teil 1: Paket 1.1 für die KDE-VM gebaut (kein Commit). Teil 2: `fbcc964`, `94ebfae` – `tools/release-pruefen.sh` (G1). Teil 3: `bf93063` A1, `3179268` A1b, `d084c06` A2, `5cd96ab` A3 – Umzug und «alpe einrichten» bei Basisordnern in einer Sicherung und relativem `XDG_CONFIG_HOME`. Teil 4: `da3ac83`, `f0d6ca6` – `docs/plugins-anpassen.md` für Endnutzer, `docs/nach-qt-update.md`, `tests/test_doku.py`. Teil 5: `fb7c7d7` H-a, `8a5f73b` H-b, `a0bdae7` H-c, `d21fe28` «1.0»-Texte; doctor nach dem Zusammenführen, H8 nach 1.1. `a5643c9` Auflagen. | je Commit `tools/test-commit.sh` auf dem vollen Hash grün: `fbcc9642d673b51d9d8bc3f64168ae02320d9fdf` (19:30–19:39), `94ebfae021efa92fac17834c9aef6ef52be57a2b` (19:56–20:05), `bf9306383a12a40d98dba3419353d000dcd6acec` (20:27–20:36), `31792682adab22b3eee5a534ba02972fb88c3a9f` (21:04–21:13), `d084c0698088c0d0b2216d8abf1b5f0c99224652` (21:37–21:46), `5cd96ab2ad9a4c2c6337bed0e07b29bb5a6ec150` (22:04–22:13), `da3ac83206f01b8adb79dde7fbd2d5a9dd08e1b9` (22:33–22:42), `f0d6ca67a19c9983046853d99a7c851fe1b44c94` (23:03–23:12), `fb7c7d7b7b877f6ea3f629c8d2346c150ca3be39` (23:39–23:48), `8a5f73b545d092876e76360a80ecf59618bde284` (09.12. 00:22–00:31), `a0bdae7bb066990e4108fba4c6a9ca2d5821670e` (00:47–00:57), `d21fe283187f2263b59b534c5b14a416d5f09f03` (01:12–01:21), `a5643c9753a6b968f91a56335070b5625a2cd9de` (02:03–02:12). |
| – | **Haltprüfung vom 09.12.2026 auf `a5643c9`** (nach dem Nachtlauf vom 11.12.2026): Ladeprüfung KWin «gesperrt» 37/37, KWin «offen» 36/36, Hyprland «gesperrt» 37/37 (sporadisch 0 von 2), Hyprland «offen» 37/37 (sporadisch 0 von 1), je nichts neu, nichts weg, Verbindung von `ladepruefung.py` geprüft (health); Gegenprobe mit stummem Systembus bestanden; qmllint 4900, neu 0, weg 0; `go vet` ohne Meldung; vier Bilder angesehen, gleich wie am 10.12. CI: in diesem Lauf vom Mac gelesen. | – |
| – | **Nachtlauf vom 12.12.2026** (Teil 0 = Zusammenführen; Teil 1 = Plan-Commit; Teil 2 = CI; Teil 3 = Entscheide im Code; Teil 4 = Abspaltungsnachweis; Teil 5 = persönliche Werte; Bericht lokal in `docs/plan/nachtlauf-2026-12-12.md`; Zeiten nach der Uhr des PCs, die beim Beginn 09.12.2026 19:31 zeigte). Teil 0: `origin/phase-a-mac` (`a725f4c`) nach `phase-a` zusammengeführt, Merge-Commit `ff36c92`, kein Konflikt, Index = Liste der Gegenseite, Baum gleich dem Probe-Merge; erster Lauf des neuen `tools/test-commit.sh` am PC (TMPDIR neben HOME, Scope TasksMax=1024) 9 min 8 s; vom Prüfer abgenommen (mit Textauflagen). Teil 1: `b52b4ec` Plan-Commit (Nr. 160, Nachträge vom 10./11.12.), `e922237` Textauflagen. Teil 2: CI-Ursache – `tests/test_hypr_einrichten.py` lief mit `HOME=/var/empty` und `cwd=HOME`, auf `ubuntu-latest` fehlt `/var/empty`; behoben mit `b6d6538` (Wächter mit «/» und einem fehlenden Pfad, `cwd` im Temp-Ordner), am PC in einem Namensraum ohne `/var/empty` nachgestellt. Teil 3 (Entscheide Nr. 160): `22f6d3f` (7) und `b9357a1` 3.1K, `d284ed6` (6), `380503c` (3), `0f4f540` (5), `c926633` (8), `d550e9a` (9), `55a9c13` 3.8K, `89ec03b` Mac B3, `3201c4f` Kommentare und Testlücken zu Nr. 159 (4)/(5), `b0118c3` H-b Hinweis 1, `8862dfd` K3-1. Teil 4: Abspaltungsnachweis ohne Commit (Repository, Quellarchiv, Paket und `alpe-dienst`; geparkte Fragen im lokalen Bericht). Teil 5 (Vorname und persönliche Werte): `4d5aa39` Werteprüfung sucht auch den Namen des Home-Ordners, `834563f` Auflagen zu Gruppe 2 (doctor erkennt KDE wie `get.sh`); Erhebung und Vorschlag zur Historie im lokalen Bericht, Historie nicht umgeschrieben. Zuletzt dieser Plan-Commit. | `ff36c92cdf0397271e2e0e670c1652df05586476` (09.12.2026 19:49–19:58) grün; je Commit `tools/test-commit.sh` auf dem vollen Hash grün: `b52b4ec32a1acd452849cd5f0690822c96b3e456` (20:23–20:32), `e9222371f10e3918043f3a642d3d7cecd792a5bb` (20:41–20:50), `b6d65385b8595edbd5114fb792d7e9ba8224a701` (21:01–21:10), `22f6d3fd47e1cefcc159f7ac30c094cfa7e63865` (21:37–21:46), `b9357a1034acfb48a8df4d81f53f06e4c0f8776d` (22:00–22:09), `d284ed67e1178e01b066630e2a2cf5ee4982c959` (22:36–22:45), `380503c873de512ad557641691082c988cae99cd` (23:01–23:10), `0f4f54088eba0e80d46f0d94e93af42b27d71631` (23:19–23:28), `c9266331dd43cc53a58e13b406b5e750a14cd7ce` (23:38–23:47), `d550e9ad3a438062b43a78bf88c508b0a4d4ca55` (10.12. 00:04–00:13), `55a9c13dd67d679cb42492710e78c44a22f52669` (00:34–00:43), `89ec03b57b5946e8ce88eecde36da9bfe80cbdda` (00:54–01:02), `3201c4f1f4092407c3c7f4223cf377c8315e082a` (01:13–01:22), `b0118c385cc9ff0b8c22ca475391b5795eb884fe` (01:38–01:47), `8862dfd3df24a67922b6bae9c77d7e014726393e` (01:55–02:04), `4d5aa39cc3677abaffc0ffa6ef5a65c665d59a9b` (02:33–02:42), `834563f36c0d8bb1ba99d492d7a77c52409f1566` (02:51–02:59); der Plan-Commit `1b39d13d9abff22a7b444c7e53a5fb9b9ed80744` (03:11–03:20) grün (nachgetragen im Nachtlauf vom 13.12.2026, Teil 1) |
| – | **Haltprüfung vom 10.12.2026 auf `1b39d13`** (nach dem Nachtlauf vom 12.12.2026, 03:20–03:36, in Ruhe; Bericht lokal in `docs/plan/nachtlauf-2026-12-12.md`; nachgetragen im Nachtlauf vom 13.12.2026, Teil 1): Tor `--gruen 1b39d13…` 0; Ladeprüfung KWin «gesperrt» 37/37, KWin «offen» 36/36, Hyprland «gesperrt» 37/37 (sporadisch 0 von 2), Hyprland «offen» 37/37 (sporadisch 0 von 1), je nichts neu, nichts weg; Gegenprobe mit stummem Systembus bestanden; Verbindung von `ladepruefung.py` geprüft (health); qmllint 4900, neu 0, weg 0; `go vet` ohne Meldung; vier Bilder angesehen, ohne sichtbare Änderung. Halt bestanden; Prüfung am Haltpunkt bestanden mit Auflagen (a–e im Plan-Commit `28dad84`, f–i im lokalen Bericht). CI damals: `f930468` und `phase-a-mac` je «tests» rot (Ursache `/var/empty`, behoben in `b6d6538`), «fedora» und «arch-paket» grün. `1b39d13` am 10.12.2026 vom Maintainer gepusht; Lauf 48610808274 (headSha `1b39d13`) ganz grün, im Job «tests» zum ersten Mal mit den zwei Go-Schritten (gelesen im Nachtlauf vom 13.12.2026, Teil 0.2). | – |
| – | **Nachtlauf vom 13.12.2026** (Teil 0 = Zusammenführen und CI; Teil 1 = Plan-Commit; Teil 2 = persönliche Werte; Teil 3 = Umzug und Übergang; Teil 4 = kleine Stücke; Teil 5 = Doku für 1.1; Teil 6 = Namensprüfung; Bericht lokal in `docs/plan/nachtlauf-2026-12-13.md`; Zeiten nach der Uhr des PCs, die beim Beginn 10.12.2026 19:01 zeigte). Teil 0: `origin/phase-a-mac` (`1c64fdf`, zwei Commits seit `a725f4c`, nur `CHANGELOG.md`) nach `phase-a` zusammengeführt, Merge-Commit `a31822e`, kein Konflikt, Index = Liste der Gegenseite, Baum gleich dem Probe-Merge; `tools/release-pruefen.sh v1.1` im Temp-Worktree 0; CI zu `1b39d13` ganz grün; vom Prüfer abgenommen (mit Auflagen, nur Belege und Text). Teil 1: Plan-Commit `28dad84` (Nr. 161, Auflagen a–e vom 12.12., `echte-tests.md` nach Nr. 161 (16), (17) und dem Zusatz des Auftrags zu Mac 5b); vom Prüfer abgenommen mit Auflagen (nur Text, mit dem nächsten Plan-Commit). Zu Auflage d nach Klärung mit dem Prüfer: Der Wortlaut von «Auflage 4» zu Gruppe 2 und von T-c («7.4 Wortlaut») ist nicht abgelegt und nicht mehr feststellbar; belegt umgesetzt sind der T4-Zusatz in 7.4 (`1b39d13`), die Hashes von Gruppe 2 in der Zeile «Nachtlauf vom 12.12.2026», in Nr. 160 und in 7.11 (6) sowie die Lage der Mac-Zeilen in `get.sh` (lokaler Bericht); mit diesem Plan-Commit nennen 7.4 und 7.2 Schritt 1 die Bedingung wie `hypr_verweis_vorab` (unter Hyprland, System aus Schritt 1 einer laufenden Generation, sonst die Sitzung; kein Halt nur bei Schritt 7 «fertig» oder einem Plan für ein anderes System), und Nr. 159 nennt zusätzlich `3201c4f`; eine Änderung im Code braucht es nicht. Teil 2 (persönliche Werte): LICENSE und NOTICE nur «alpemessi» (`c3e2d1c`), Koordinaten auch in Testdaten, erfundene Orte und Mannschaften (`472621a`, `aa7fa1e`, `cd85076`, `b3ad35b`), Quellarchiv ohne `CLAUDE.md`/`docs/plan` (`1ce983a`), Doku (`f07db0f`). Teil 3 (Umzug und Übergang, je einzeln geprüft): A1 zu 3.1K (`85614bd`); Nr. 161 (2) (`c2bd22a`, `19f436e`); (3) (`6c148bd`); (15) (`8bad77c`, `20dda77`); (5) und KK-1 (`9e10fd8`, `d1791d8`). Teil 4: (6) und der doctor-Satz (`17c4ef2`), (4) (`9065b67`, Testauflagen `7bc4986`), fremdes HOME ohne `/var/empty` (`ba9d212`), (13) (`36157be`). Teil 5: CHANGELOG «## 1.1» (`dcb9422`, `e617465`, `284c538`), README (`fc08ec5`, `695da41`), `design/README.md` (`730a83f`), `docs/technik.md` (`7c510d0`, `e5103e4`, `128ac52`). Teil 6: Namensprüfung (`157980e`, `860dadf`). Jedes Stück und jede Gruppe vom Prüfer abgenommen (Urteile wörtlich im Belegordner des Laufs). Geparkt für den Maintainer (lokaler Bericht, «Geparkt»): u. a. **B-11 Release-Blocker** – `alpe entfernen` ohne `--alles` überschreibt die Einstellungen von DMS (`tools/entfernen.sh` um Z. 341–345, am Code gelesen); vor dem Push nach `main` beheben oder README/CHANGELOG mit Hinweis. | `a31822e3a09514dd645e2a2f796988d56be5c35c` (10.12.2026 19:58:42–20:07:52) grün; je Commit `tools/test-commit.sh` auf dem vollen Hash grün: `28dad84e3fceb9b310f55d884639bbb791ef541b` (21:16–21:26), `c3e2d1cd7b16f4dd59f27875e472f66e8466e119` (22:08–22:18), `472621a8c88a27deb81cdb7e7740a0d06e86cff7` (22:40–22:49), `aa7fa1ed97c810439ee4556eb89dedb60bb6ad81` (23:04–23:13), `1ce983a5690389b2c2eb103fd169a173ac1e31d8` (23:24–23:33), `f07db0f423c21397a94dcd3242857634e7169555` (23:49–23:59), `cd850767b599ed3ba517f25e15bcf0e3efd97a61` (11.12. 00:30–00:40), `b3ad35b2087676827eceb04e96810f75a37ec5ea` (01:09–01:18), `85614bde97ba9c95b4bd44b16428c4232d519eea` (01:34–01:44), `c2bd22a3504325930fcd7934074c9c55ea321757` (02:15–02:24), `19f436e647237d4fd33a51eb721481be85405ae5` (02:53–03:03), `6c148bdf5e09b8d0611b26ee92debd030d791e21` (03:35–03:45), `8bad77c2de8a5da72153905b1a8fd4f3d508791f` (04:10–04:19), `20dda77d5a9857101a6606996ed6f0d8c0b7af6c` (04:42–04:52), `9e10fd87214fd2585a1e883bb151398cf0e14a5c` (05:10–05:20), `d1791d81bdfc1e42545937822a7426c2fe12e1f1` (05:39–05:48), `17c4ef2846a8bc884ea930cdf53ec35495ccffbb` (06:08–06:18), `9065b6717a3f7939034c7d886628218b4c7bb53e` (06:29–06:39), `7bc49861c00818c44f88c5d1d7b54d75148396d0` (06:59–07:09), `ba9d21222f6bb4e0877d29a845701cd61f243742` (07:26–07:36), `36157bea651d845d4c8fd514978622c3b4c1d1b1` (07:52–08:02), `dcb942204e2ae704b5778d6b2e8612ac4b4d4fe6` (08:24–08:34), `e6174658b66d3890b22c787124ef28b0f053b414` (08:51–09:00), `284c53809717620e7dad624a130d83d7906eeb71` (09:14–09:24), `fc08ec50eed9aaaecf7d5416bd0c46329c921abd` (09:40–09:50), `695da418ada9c5c54923b0f0354595c9b1362afb` (10:07–10:17), `730a83feb7ce3dd7af560ea6efdc7001f09b8ff9` (10:31–10:41), `7c510d0cae8a023c2fc26823bf4f26ddf59a0b26` (11:10–11:19), `e5103e4c8e653dd60326e9c3bbfa7603e82f574d` (11:51–12:01), `128ac52c1602ac885d44e85f61880d33eaf3316c` (12:18–12:28), `157980e673e1e1c3cf715e122b260633da32e3ea` (12:45–12:55), `860dadfeecd7ab622727d59bc4a6dd8220920cbf` (13:16–13:26); der Plan-Commit `840419b4c9100d2c284804b8e72f8549c6933542` (13:40:59–13:50:55) grün (nachgetragen im Nachtlauf vom 14.12.2026, Teil 0). Ohne Protokoll am PC nur `23f95c4` und `1c64fdf` (Commits des Mac, geprüft über den Merge `a31822e`) |
| – | **Haltprüfung vom 11.12.2026 auf `840419b`** (nach dem Nachtlauf vom 13.12.2026, 13:51–14:06, in Ruhe; Bericht lokal in `docs/plan/nachtlauf-2026-12-13.md`; nachgetragen im Nachtlauf vom 14.12.2026, Teil 0): Tor `--gruen 840419b…` 0; Ladeprüfung KWin «gesperrt» 37/37, KWin «offen» 36/36, Hyprland «gesperrt» 37/37 (sporadisch 0 von 2), Hyprland «offen» 37/37 (sporadisch 0 von 1), je nichts neu, nichts weg; Gegenprobe mit stummem Systembus bestanden; Verbindung von `ladepruefung.py` geprüft (health); qmllint 4900, neu 0, weg 0; `go vet` ohne Meldung; vier Bilder angesehen, ohne sichtbare Änderung. Halt bestanden; Prüfung am Haltpunkt bestanden mit Auflagen (volle Hashes im Testvermerk der Zeile «Nachtlauf vom 13.12.2026», Nr. 160 «umgesetzt» – beide im Plan-Commit des Nachtlaufs vom 14.12.2026, Teil 0; übrige im lokalen Bericht). CI damals: `1b39d13` ganz grün (Lauf 48610808274). `840419b` am 12.12.2026 vom Maintainer gepusht; Lauf 48896908490 (headSha `840419b`): tests success, arch-paket success, fedora success (gelesen im Nachtlauf vom 14.12.2026, Teil 0.1). | – |
<!-- D7-Stand -->

Go-Tests (`go test ./...`, abgeschottet): dieselben 3 Fehlschläge wie vor C1 (siehe offene
Fälle). Node-Tests des Ursprungs: 10 Fehlschläge, alle schon vor C1 rot. Jeder Commit nach D3
einzeln mit test.sh geprüft (Zwischenstände in einem Temp-Worktree).

**Zwischenfall (22.11.2026, behoben):** Commit «Dienst: sichtbare Texte» enthielt versehentlich
die gebaute Binärdatei `core/alpe-dienst` (47 MB; `go build ./...` legt sie in `core/` ab,
`.gitignore` kannte nur `core/dms`). Nur lokal, nie gepusht. Aus der Geschichte entfernt
(Commits ab diesem neu angeordnet, Bäume sonst identisch), `core/alpe-dienst` steht jetzt in
`.gitignore`. Deshalb tragen die D6-Commits ab dort neue Hashes (Tabelle nachgeführt).

**Zwischenfall (22.11.2026, behoben):** Der Commit «Plan: Nachprüfungen zum Zwischenhalt» enthielt
zuerst auch zwei Löschungen, die erst zum Dienst-Commit gehören (`netfetch/release.go`, Attrappe
`mocks/version`): `git rm` hatte sie vorgemerkt, und der Commit nahm den ganzen Index mit. Damit
bauten dieser und der folgende Commit nicht (test.sh im Temp-Worktree rot: `test_version.py`,
Go-Test). Nur lokal, nie gepusht. Die drei Commits sind neu aufgebaut (Löschungen im Dienst-Commit,
Endbaum identisch); jeder ist einzeln mit test.sh geprüft und grün. Seither wird vor jedem Commit
der Index angesehen.

Offene Fragen aus C4 (Deployer in `internal/config`, Hinweistexte auf `dms setup`) stehen in
`docs/plan/offene-faelle.md` unter «Nach C4: Liste für D», Folgen von D1–D3 unter «Nach D1» und
«Nach D2/D3».

### Entscheide nach C3 (Punkte 1–4)

Stand: **entschieden am 21.11.2026, siehe 0.5.** Ursprüngliche Vorschläge:

1. `core/internal/distros` (genutzt von `doctor`, `update`, `migrate`, `setup`, `switch`;
   hält `deps.WindowManagerNiri`/`WindowManagerMango` am Leben) – Vorschlag: in C4 entfernen
   samt der Befehle, die nur Distributions-Installation betreffen; `GetOSInfo` für `doctor`
   als kleines eigenes Paket behalten.
2. `shell/VERSION` und `CODENAME` (gelesen von `bootstrap.sh`, `ShellVersionService`,
   `commands_common.go`) – Vorschlag: in C4 zusammen mit `ShellVersionService` entfernen,
   Version allein aus `Brand.qml`.
3. Bildschirmfreigabe-Symbol (Kontrollzentrum, Sperrbildschirm) zeigte nur unter niri etwas
   und ist jetzt immer aus – Vorschlag: an `PrivacyService.screensharingActive` hängen oder
   samt Option entfernen.
4. Abgeschaltete Zweige (niri/Mango-Felder im Fensterregel- und Kürzel-Editor, Zieh-Pfad
   zum Umsortieren der Arbeitsflächen, Übersichts-Pille, `fullscreenAutoHide`-Kette) –
   Vorschlag: eigener Aufräum-Commit vor D7.

### Als Nächstes

- ~~Mac-Test des Stands nach C5~~ erledigt, Befunde in 0.6.
- ~~**C4**, **C5**~~ erledigt.
- ~~SettingsSearchRegistration, **C6**, **D1–D3**~~ erledigt; Halt nach D3 am 22.11.2026
  abgenommen, Entscheide in 0.7. Ladeprüfung bis D3: jeder Commit einzeln, Endstand `170c7d1`
  KWin 29/29, Hyprland 38/38.
- ~~D4, D5, D6~~ erledigt; **Halt nach D6** (22.11.2026). Fragen zum Halt in
  `offene-faelle.md`, Abschnitt «Nach D4–D6: Fragen».
- Mac-Test des Stands nach D6 (Anleitung in `offene-faelle.md`, Abschnitt «Mac-Test»).
- **0.8: D7 kommt wieder**, 2.3 am 22.11.2026 freigegeben mit Änderungen (0.8 Nr. 6–19).
- **D7 läuft** (Entscheide 0.8 Nr. 20–24): D7.G, D7.N, D7.0–D7.7 nach 2.3.5, Zwischenhalt
  nach D7.7; D7.8 erst nach Bestätigung, dass die Plugins an PC und Mac umgestellt sind.
- **Erledigt bis D7.2b** (dazu 0.8 Nr. 25–30). Ladeprüfung KWin auf D7.2b ohne Neues (0.8 Nr. 28). D7.3 erledigt. Entscheide nach D7.3: 0.8 Nr. 31–35. Verbotene `D*`-Namen in der Namensprüfung (0.8 Nr. 34). D7.4, D7.5 erledigt. Entscheide nach D7.5: 0.8 Nr. 36–40. D7.6 erledigt, Nachträge dazu 0.8 Nr. 41–46. **Zwischenhalt nach D7.7 erreicht** (D7.7c–D7.7i und Ladeprüfung mit allen Repo-Plugins erledigt); D7.8 erst nach Bestätigung (Aufteilung D7.7a–D7.7i in 2.3.5), danach Ladeprüfung mit allen Repo-Plugins (0.8 Nr. 33) und Zwischenhalt (0.8 Nr. 29, 45). Installierte Kopien von alpeSport/alpeRadar unter `~/.config/dms/plugins` importieren noch `qs.Modules.DDash` und müssen mit 1.1 durch die Repo-Fassung ersetzt werden.
  Für jeden Bereich eine Tabelle `entwicklung/umbenennen/<bereich>.tsv` anlegen, Probelauf mit
  `--liste` prüfen, dann `--schreiben`; `bash tools/test.sh` muss grün sein, Namensprüfung zeigt
  die sinkende Zahl. D7.2a: nur `git mv` plus Symlinks unter den alten Pfaden (Werkzeug-Art
  `link`); D7.2b: Importe, Typen, Symlinks weg, Übergangs-Hüllen `shell/DCommon/Widgets/D*.qml`
  für sathiAi (2.3.0). Go-Tests abgeschottet mit Temp-HOME (Socket-Pfade unter 108 Zeichen).
  Fehlschläge der Node-Tests stehen in `tests/data/node-bekannte-fehlschlaege.txt`; ändern sich
  Testnamen durch die Umbenennung, die Liste im selben Commit nachführen.
- **Halt nach D7 erreicht** (22.11.2026): D7.8a und D7.8 erledigt, Haltprüfung in der Tabelle oben.
  Offen beim Maintainer: die angepassten Fassungen der fremden Plugins unter
  `~/.config/alpe/plugins` anlegen (PC: hueManager, sathiAi; Mac: hueManager, calculator;
  `docs/plugins-anpassen.md`), Mac-Test des D7-Stands (`offene-faelle.md`, «Anleitung für den
  Stand nach D7»), zwei Fragen aus D7.8a (`offene-faelle.md`).
- **Abschluss des Halts nach D7 läuft noch** (22.11.2026, abends; Zwischenstand in der Tabelle oben). Seither
  dazugekommen: `aae5998` und `21f6ff2` (Design ohne fremdes Plugin, `pciId`, angeheftete Programme und
  programmbezogene Regeln; Export filtert `pciId` und Widgets fremder Plugins; Test gegen persönliche Werte),
  `76f42f0` (Diagnose `ALPE_LP_STAPEL=1`); alle im Temp-Worktree grün (32 Schritte), ebenso `44f99d1`.
  **Ursache der fehlenden Verbindung zum Dienst unter Hyprland gefunden:** Der Dienst wartet nicht auf den
  Compositor, sondern ohne Zeitgrenze auf die Antwort des Ersatz-Systembusses der Ladeprüfung auf `Hello`
  (dessen Richtlinie erlaubt keine Antworten; nachgestellt mit `dbus-send`); unter Hyprland blockiert das über
  die Ruhezustands-Überwachung der Gamma-Initialisierung den Start der Schnittstelle, unter KWin hängen
  Netzwerk-, Loginctl- und Freedesktop-Manager still im Hintergrund. Der Eintrag in `offene-faelle.md`
  («Ladeprüfung») nennt noch Gamma als mögliche Ursache und ist zu berichtigen.
  **Offen, in dieser Reihenfolge:**
  1. **Entschieden (0.8 Nr. 80–82):** erst die Prüfumgebung (Richtlinie des Ersatz-Systembusses, eigener
     Commit; ein Lauf ohne `Connected` gilt als gescheitert), dann der Dienst (Zeitgrenze für alle Verbindungen
     zum Systembus; Plan `docs/plan/dienst-systembus.md` zur Freigabe, vorher keine Umsetzung), Grundlinien erst
     messen, wenn beides committet ist. **Prüfumgebung erledigt:** Die Richtlinie des Ersatz-Systembusses
     erlaubt Antworten (nachgestellt mit `dbus-send`: alte Richtlinie keine Antwort, neue antwortet; Test in
     `tests/test_ladepruefung.py`), sein Protokoll steht in `systembus.log`, `health()` verlangt
     `Connected (API v…)`. Probelauf «gesperrt» unter Hyprland (1 Lauf, gültig, 149 s): die Oberfläche meldet
     `Connected (API v40 …)`; gegen die alte Grundlinie 22 gleich, 25 neu, 16 weg – erwartet, weil der Dienst
     jetzt erreichbar ist (neu: Meldungen des Dienstes zu fehlendem logind, BlueZ, NetworkManager, GeoClue,
     UPower, polkit, CUPS; weg: `dgop is not available`, `Server unavailable, running synchronously` samt
     den Zeilen des synchronen Theme-Laufs, die Zeitüberschreitungen von Bluetooth, UPower, polkit).
     Die Nummer der Anfrage in `ipc error: id=…` wird beim Vergleich ausgeblendet. **Die eingecheckten
     Grundlinien waren damit bis zur Neumessung (Punkt 6, erledigt in `9685ebe`) überholt;** unter KWin noch kein Lauf mit der neuen
     Richtlinie.
     **Plan für den Dienst vorgelegt, nicht freigegeben:** `docs/plan/dienst-systembus.md` (vier Fragen
     darin). Geklärt: Die Sperre, auf die Gamma wartete, ist `systemBusLck` von godbus in
     `dbus.SystemBus()`, gehalten vom Loginctl-Manager in `Hello` (Goroutinen-Stapel). Eintrag in
     `offene-faelle.md` berichtigt, drei offene Fälle dazu (stummer Compositor, Session-Bus,
     gonetworkmanager/Abriss im Betrieb). **Freigegeben (0.8 Nr. 84) und umgesetzt:** `0dbeb27` (Paket
     `systembus`), danach Manager, Gamma und Gegenprobe; Abweichungen in `dienst-systembus.md`, 5a
     (Freedesktop wartet als Ganzes, Ortung wechselt nicht nachträglich, Go-Test 5 kleiner als geplant,
     kein Changelog-Eintrag vor G1). `go vet ./...` ohne Meldung, `go test ./...` abgeschottet: alle
     Pakete grün (vorher 56 mit `systembus`, nachher dieselben; neu Tests in `systembus`, `wayland`,
     `server`, `server/dbus`, mit `-race`). **Gegenprobe mit stummem Systembus bestanden:** Hyprland
     (319 s) und KWin (263 s), `Connected` und genau eine Meldung zum Ausfall.
     **Erledigt (0.8 Nr. 83):** `tools/design.py` wendet `SESSION_GESTALTUNG` auch beim Einspielen an
     (Zustand aus einem Design wird nicht übernommen und beim Einspielen genannt), mit Test; 7.8 nachgeführt,
     der Pin-Filter `installed_pins` ist entfallen.
  2. Behebung im Dienst als eigener Commit mit Test und Eintrag in `offene-faelle.md` (Fehler aus der Zeit vor
     Phase A); Mac-Anleitung: Nachtlicht prüfen.
  3. Prüfen: `Connected` im Protokoll unter dem verschachtelten Hyprland, `cpuUsage` links in der Leiste.
  4. **Export-Ergänzung: erledigt** (0.8 Nr. 79, Liste in 7.8; `recentColors` aus `design/kde/session.json`
     entfernt; kein Stash `export-liste-abgebrochen` vorhanden). Ursprünglicher Auftrag:
     `tools/design.py` nimmt aus `session.json`
     nur eine feste Liste von Schlüsseln, die zur Gestaltung gehören (etwa Material-Vorlage und Form), statt
     einzelne Zustandswerte herauszufiltern. Befund beim Einlesen: Die Liste `SESSION_KEEP` gibt es schon, sie
     enthält aber Zustand (`dockPins`, `barPinnedApps`, `trayItemOrder`, `recentColors`) und kennt
     `materialWallpapers`/`materialWallpaperProfiles` nicht. Zu tun: alle Schlüssel der Session (88 in
     `SessionSpec.js`, dazu die geteilten aus `SharedSessionSpec.js`) in Gestaltung und Zustand einordnen,
     Liste im Code festlegen, Test in `tests/test_design.py`, Liste hier im Plan; `recentColors` kommt damit
     auch aus `design/kde/session.json`. Eigener Commit.
  5. **Vorgelegt, nicht freigegeben:** `docs/plan/sie-form.md` (103 Übersetzungen in Sie-Form, je Schlüssel,
     heutiger Text und Vorschlag; vier Fragen am Ende) und `docs/plan/uebersetzung-luecken.md` (Vorschlag für
     die 42 fehlenden deutschen Texte). Schlüssel und heutige Texte beider Listen sind maschinell mit dem
     Katalog bzw. `tests/data/uebersetzung-bekannte-luecken.txt` abgeglichen. Freigabe durch den Maintainer
     vor G1, Umsetzung in `de.json` danach.
  6. **Neumessung erledigt (`9685ebe`, 22.11.2026).** Endstand `ad91d3f` und `ba4ddbc` (Worktree `wt-alt`
     mit der Ladeprüfung des Endstands), je «gesperrt» und «offen» unter Hyprland und KWin, je 3 Läufe,
     dazu der Lauf für das Bild: 25 Läufe, alle gültig (Compositor und Dienst mit Exit 0, `Connected`,
     Hyprland-IPC), 143–148 s je Lauf. Einträge je Grundlinie: Hyprland 41 / «offen» 40, KWin 39 / «offen»
     38; auf `ba4ddbc` 39 / 39 / 39 / 38. **Unterschiede Endstand gegen `ba4ddbc`: nur umbenannte Namen**
     (`alpe-floating-windows`, `FileSearchService`, `BarTab.qml`, `colors.json`,
     `@Alpe/Widgets/CachingImage.qml`), dazu drei sporadische Meldungen unter Hyprland, je 1 von 3 Läufen
     (Notizblock-Reiter ohne Datei, zwei Zeilen, «gesperrt»; `DeferredAction` `flush`, «offen») –
     **Herkunft offen, Frist vor G1** (`offene-faelle.md`): Die beiden Dateien sind seit `ba4ddbc`
     unverändert, ihre Aufrufer nicht zwingend (D7 hat Aufrufer umbenannt); die Gegenmessung (0 von 6 auf
     `ba4ddbc`) kann bei dieser Häufigkeit nicht belegen, dass sie neu oder alt sind. Die Normalisierung blendet den Zeitstempel
     im Reiternamen und die Nummer des QML-Typs aus. **SettingsRow («Cannot find member data»): in keinem
     der 25 Läufe.** Gegenüber den alten Grundlinien neu: die Meldungen des Dienstes (kein logind, BlueZ,
     NetworkManager, GeoClue am Ersatz-Systembus) statt der Zeitüberschreitungen. **Bild** («offen»,
     Hyprland, Lauf gegen die neue Grundlinie 39 gleich, nichts neu): Leiste oben mit Arbeitsflächen-Umschalter,
     Starter mit Alpe-Logo, drei Systemwerten (48°, 44°, 2 %), Uhr und Wetter in der Mitte, Ton und Mikrofon
     rechts; Material-Vorlage als Hintergrund mit grossem Alpe-Logo; unten in der Mitte das Dock nur mit dem
     Papierkorb; darüber der Hinweisbalken von Hyprland zum Start ohne `start-hyprland`.
     **Haltprüfung im Übrigen:** qmllint 4900 gegen 4902, nichts neu (die zwei weggefallenen wie am Halt
     vermerkt); `go vet ./...` ohne Meldung (auf `6529f85`, seither kein Go geändert); Gegenprobe mit
     stummem Systembus für diesen Halt: bestanden unter beiden Compositors (Punkt 1). Ab jetzt läuft sie
     bei jedem Halt einmal mit (0.8 Nr. 85).
  Rückfragen aus `21f6ff2`, **beantwortet am 22.11.2026 (0.8 Nr. 78, 79):** `dockPins` entfernt statt geleert
  und `WindowClasses` des Unschärfe-Effekts ganz entfernt sind bestätigt; `recentColors` kommt aus
  `design/kde/session.json` heraus; der Export nimmt aus `session.json` nur die feste Liste der
  Gestaltungs-Schlüssel (Punkt 4).
- **Halt nach D7 abgenommen (22.11.2026), vorbehaltlich des Mac-Tests.** Nachgeführt danach:
  1. Sporadische Meldungen (Notizblock «Tab file does not exist» samt `FileView`-Meldung,
     `DeferredAction` `flush`): **Herkunft offen, Frist vor G1**; bei `DeferredAction` vor G1 die
     Aufrufer prüfen, die `flush` erwarten (`offene-faelle.md`, «Ladeprüfung»).
  2. Mac-Anleitung für den Stand nach D7 ergänzt: Dock ohne angeheftete Programme, Symbol des
     Papierkorbs.
  3. Hinweisbalken von Hyprland in der Ladeprüfung abgeschaltet (`1d91c2b`,
     `misc.disable_watchdog_warning`, mit Test; test.sh auf dem Commit im Temp-Worktree grün).
     Bildlauf «offen» unter Hyprland danach: gültig, 148 s, gegen die Grundlinie 39 gleich, nichts
     neu. **Bild:** kein Balken mehr; Leiste oben links mit Arbeitsflächen-Anzeige (leere Pille),
     Starter mit Alpe-Zeichen, drei Systemwerten (48°, 47°, 3 %), in der Mitte Uhr und Wetter,
     rechts Ton (stumm) und Mikrofon; Material-Vorlage mit grossem Alpe-Zeichen rechts. **Unten
     in der Mitte der Papierkorb mit richtigem Symbol, aber auf einem schwarzen, scharfkantigen
     Quadrat statt in einem gerundeten Dock** – offener Fall, **Frist jetzt vor E1**
     (`offene-faelle.md`, «Ladeprüfung»; Gegenprobe mit Anheftungen im Punkt «Ergänzungen zu 6.7»
     unten), Gegenprobe am Mac.
  4. `docs/plan/sie-form.md` und `docs/plan/uebersetzung-luecken.md`: **nicht freigegeben**; die
     drei Stilfragen beantwortet der Maintainer nach der Durchsicht. Bis dahin nichts in `de.json`.
  5. Der Worktree `/tmp/claude-1000/h7/wt-alt` (`ba4ddbc`) bleibt bis nach dem Mac-Test stehen.
- **Vorlage 6.7 vorgelegt, nicht entschieden:** `docs/plan/sperrbildschirm-dateien.md` (Empfehlung:
  Systempaket unverändert, Eigenes nur in `kscreenlockerrc`; vier Fragen). **Nebenbefund daraus,
  nicht behoben (Entscheid nötig, Frage 3 der Vorlage):** `shell/Modules/Lock/Alpe/layout.js` enthält
  absolute Pfade in zwei Home-Verzeichnisse (seit `bfc7243`, laut lokalem Stand der Remote-Zweige
  auch auf `origin/phase-a`); `tests/test_werte.py` prüft darauf nur `design/`. **Inzwischen
  behoben, siehe nächster Punkt;** die Geschichte ist unverändert.
- **Ergänzungen des Maintainers zu 6.7 (22.11.2026, nachts), umgesetzt:**
  - **Version des Sperrpakets (Frage 4): entschieden.** `metadata.json` bekommt die Version beim
    Paketbau aus derselben Quelle wie `Brand.version`; **Umsetzung mit E1** (dazu Prüfung in
    `tests/test_version.py`).
  - **`layout.js` neutral (`56fcedd`):** aus `lockscreen/hyprlock.conf` neu erzeugt (drei Texte,
    Passwortfeld, keine Bilder, kein Pfad mit `/home/`, kein Datum); der Umsetzer kennt dafür
    `--quelle NAME`, `tests/test_hyprlock.py` vergleicht die eingecheckte Datei mit seiner Ausgabe.
    Die Shell-Sperre zeigt damit ohne eigenes Layout die neutrale Vorlage.
  - **Wo die Pfade liegen:** `bfc7243` ist **weder in `main` noch im Tag `v1.0`** (nur `phase-a`
    und `origin/phase-a`). **Dieselben Pfade stehen aber schon in `v1.0` und `main`**, in
    `shell/0001-Alpe-1.0-Zugerberg.patch` (acht Stellen); Einzelheiten in
    `sperrbildschirm-dateien.md`, Abschnitt 2. Über die Geschichte entscheidet der Maintainer.
  - **Prüfung auf persönliche Werte im ganzen Repo (`016d986`):** `tests/test_werte.py` durchsucht
    alle versionierten Textdateien (2618) nach Pfaden in ein Home-Verzeichnis, Benutzer- und
    Rechnernamen, IP- und MAC-Adressen, Gerätekennungen; Ausnahmeliste mit 11 Einträgen je Datei
    und Art. Benutzer- und Rechnername kommen vom Rechner, auf dem der Test läuft (nicht im
    Repo hinterlegt); Allerweltsnamen und Namen aus einem Zeichen werden nicht gesucht, mehrdeutige
    Namen nur in eindeutigem Zusammenhang (seit `4ac9a6c`), Namen unter vier Zeichen ebenso (seit
    dem 24.11.2026; vorher wurden sie gar nicht gesucht); **in der CI wird keiner der beiden gesucht.** Dabei
    bereinigt: Pfad im Sport-Fixture, `pciId` in den Umzugs-Testdaten (jetzt erfunden), ein Name
    als Bezeichner in `tests/test_tools.py`, zwei Stellen im Plan.
  - **Dock (Frist jetzt vor E1):** Gegenprobe mit vier Anheftungen im Temp-HOME, Bild angesehen:
    Mit Anheftungen gerundete dunkle Dock-Fläche um alle Symbole, der Papierkorb darin weiterhin
    auf schwarzem Quadrat. Also: Das Quadrat gehört zum Papierkorb-Symbol und ist keine Folge von
    `dockPins`; ~~ohne Anheftungen fehlt aber die Dock-Fläche ganz~~ **berichtigt am 23.11.2026:
    Die Fläche ist auch ohne Anheftungen da** (klein, gerundet, auf dem dunklen Hintergrund fast
    unsichtbar; siehe unten). Nicht behoben (`offene-faelle.md`, «Ladeprüfung»).
  - `56fcedd` und `016d986` je auf dem Commit im Temp-Worktree mit `tools/test.sh` grün (32 Schritte).
- **6.7 ist vollständig entschieden (0.8 Nr. 86):** Variante A; eigene `hyprlock.conf` einmal
  übernehmen (F1); `layout.js` neutral (`56fcedd`, bestätigt); Version des Sperrpakets mit E1.
  **Die Geschichte wird nicht umgeschrieben** (0.8 Nr. 87), Behebung nur nach vorne.
- **E1 beginnt erst** nach dem Ergebnis des Mac-Tests (0.8 Nr. 6); davor ist ausserdem der
  Entscheid zum Dock nötig (0.8 Nr. 89).
  Offen beim Maintainer: Mac-Test, Entscheid zum Papierkorb-Symbol und zum Dock ohne Anheftungen
  (Möglichkeiten in `offene-faelle.md`, «Ladeprüfung»), Durchsicht der beiden Übersetzungslisten.
  Kein Schritt wurde wegen fehlender Freigabe übersprungen; von E1 ist nichts begonnen.
- **Nachprüfungen vom 23.11.2026:**
  - **Patch-Datei:** `shell/0001-Alpe-1.0-Zugerberg.patch` gibt es auf `phase-a` nicht mehr (in
    `bfc7243` lag sie unter `schichten/`, entfernt in `4a9a1c2` «Schichten aufgelöst»); sie steht
    in keiner Ausnahmeliste, nichts liest sie. Nichts zu löschen. Nebenbefund: `docs/technik.md`
    beschreibt noch `tools/upstream.sh` und `schichten/*.patch`, die es nicht mehr gibt (Doku, 8.).
  - **Werteprüfung (0.8 Nr. 88):** `16ff71d` Ausnahmen je Datei, Art und erwartetem Wert in
    `tools/werte-ausnahmen.txt` (24 Einträge: 20 dauerhaft, 2 «Phase B», je 1 «Umzug-Ende» und
    «G1»), Suche in `tools/werte-pruefen.py`. **Zwischenfall:** `16ff71d` war mit `tools/test.sh`
    im Temp-Worktree **rot** – die Liste nennt die ausgenommenen Werte und wurde, einmal
    versioniert, selbst als Fund gemeldet (im Arbeitsbaum war sie noch unversioniert und darum
    grün). Behoben nach vorne in `d96b0ae` (die Liste wird nicht durchsucht), grün. Nur lokal.
    **Gegenproben** (Temp-Worktrees, wieder entfernt): `bfc7243` 49 Funde in 15 Dateien, darunter
    je 8 Pfade in `layout.js` und `schichten/0001-Alpe-1.0-Zugerberg.patch`; `v1.0` 25 Funde in
    8 Dateien, darunter 8 Pfade in `shell/0001-Alpe-1.0-Zugerberg.patch`. `~/alpe-plugins` (nur
    gelesen): 19 Dateien, kein Fund. Die erfundene `pciId` in den Umzugs-Testdaten hat das Format der echten
    (zweimal vier Hex-Stellen); der Umzug wertet den Wert nicht aus, die Shell vergleicht ihn nur
    auf Gleichheit mit der Kennung, die der Dienst meldet.
  - **`wt-alt`:** `/tmp/claude-1000/h7/wt-alt` ist ein Git-Worktree dieses Repos auf `ba4ddbc`
    («Plan: Stand nach D7.1, Einstieg D7.2a», der Vergleichsstand vor D7.2), losgelöst; darin
    unversioniert `entwicklung/lp-offen/`, die heutige Ladeprüfung, mit der die Grundlinien auf
    dem alten Stand gegengemessen wurden. Bleibt bis nach dem Mac-Test.
  - **Dock:** Ursachen untersucht, Berichtigung und Möglichkeiten in `offene-faelle.md`,
    «Ladeprüfung»: Das schwarze Quadrat ist das Papierkorb-Symbol aus dem Ersatzthema Adwaita, das
    Qt 6.12 mit schwarzem Grund rendert (kein Fehler im Code von Alpe, 1.0 gleich; das Design
    nennt das Symbolthema kora, das niemand mitliefert); **die Dock-Fläche fehlt ohne
    Anheftungen nicht** – die Angabe vom 22.11.2026 war falsch. Nichts behoben, Entscheid offen.
- **Haltprüfung auf dem Endstand `d96b0ae` (23.11.2026):** Ladeprüfung, je 1 Lauf, alle gültig
  (`Connected`, Exit 0, 143–151 s): Hyprland «gesperrt» 39 gleich (von 41 Einträgen, 2
  `SPORADISCH`, keine gesehen), Hyprland «offen» 39 gleich (von 40, 1 `SPORADISCH`), KWin
  «gesperrt» 39 von 39, KWin «offen» 38 von 38 – **nirgends etwas neu oder weg.** Gegenprobe mit
  stummem Systembus unter KWin bestanden (263 s, verbunden, Ausfall einmal gemeldet). qmllint
  4900 gegen 4902, nichts neu (dieselben zwei weg). `go vet ./...` ohne Meldung.
  **Bild «offen» unter Hyprland:** wie am 22.11.2026 ohne Hinweisbalken – Leiste, Material-Vorlage
  mit Alpe-Zeichen, unten der Papierkorb auf schwarzem Quadrat in der kleinen Dock-Fläche.
  **Sperrbildschirm mit der neuen `layout.js`** (Bild unter Hyprland, Variante «gesperrt», aus
  einem Temp-Worktree mit aufgehobener Sperre für `--bild`): unscharfes Bergbild als Hintergrund,
  in der Mitte die Uhr in zwei Zeilen (Stunde über Minute, Alfa Slab One), darunter «Montag,
  23. November» und das Passwortfeld; keine leeren Bildstellen. **Unter KWin gibt es kein Bild:**
  `alpe-dienst screenshot full` meldet dort `compositor does not support
  wlr-screencopy-unstable-v1` (im virtuellen `kwin_wayland`; offener Fall in `offene-faelle.md`).
  Der Lauf «gesperrt» unter KWin lädt die Sperre mit der neuen Vorlage ohne neue Meldung.
- **Zweiter Zwischenfall (23.11.2026):** Der Plan-Commit `f5a5256` war ebenfalls **rot** – der
  «Stand» zitierte die erfundene Gerätekennung der Testdaten, und die Werteprüfung meldete sie
  (so soll sie arbeiten). Der Fehllauf im Arbeitsbaum blieb unbemerkt, weil die Ausgabe durch
  `tail` lief und dessen Rückgabewert galt. Behoben nach vorne im folgenden Commit. Nur lokal.
- **Angehalten (23.11.2026).** `1d91c2b`, `554fd44`, `e9c62c1`, `56fcedd`, `016d986`, `669d08f`,
  `d96b0ae` je auf dem Commit im Temp-Worktree mit `tools/test.sh` grün (32 Schritte), `16ff71d`
  und `f5a5256` rot (siehe oben); keine Läufe und keine Scopes der Ladeprüfung mehr offen; Worktrees: nur der
  Arbeitsbaum und `wt-alt`.
- **Nach dem Halt zur Werteprüfung (23.11.2026, abends; Entscheide 0.8 Nr. 90–94).**
  - **Rote Commits zusammengelegt (0.8 Nr. 90).** Vorprüfung: `origin/phase-a` (`d17558a`) ist
    Vorfahr von `16ff71d`. Sicherung: lokaler **Zweig** `sicherung/vor-zusammenlegen` auf `53c5121`
    (ein Zweig statt eines Tags, weil `CLAUDE.md` das Setzen von Tags ausschliesst). Alt → neu:
    `16ff71d` + `d96b0ae` → **`a7018dc`**; `f5a5256` + `53c5121` → **`3adf214`**. Bäume gleich
    (`a7018dc` = Baum von `d96b0ae`, `3adf214` = Baum von `53c5121`), `git diff` gegen die Sicherung
    leer, `origin/phase-a` unverändert. `tools/test.sh` im Temp-Worktree: beide grün, 32 Schritte.
    Die Hashes `16ff71d`, `d96b0ae`, `f5a5256`, `53c5121` in den Absätzen oben gibt es nur noch auf
    dem Sicherungszweig.
  - **Commits danach**, je im Temp-Worktree grün (32 Schritte, nichts übersprungen): `d1e972f`
    (`CLAUDE.md`: Pipes), `fb85d70` (Werteprüfung: überholte Ausnahmen, Regel zur Ausnahmeliste),
    `ae4e394` (MAC-Adressen aus dem Dokumentationsbereich), `5e062cc` (Design ohne fremde Schrift),
    `016b2d4` (Ladeprüfung: Probe mit vollem Papierkorb).
  - **Werteprüfung.** (a) Die Ausnahmeliste wird als ganze Datei nicht durchsucht (Vergleich des
    absoluten Pfads mit der Liste neben dem Skript) – als bewusste Regel im Skript und in
    `docs/technik.md`, «Tests». (b) Befund: In der CI setzte die Prüfung auf überholte Ausnahmen
    schon richtig aus (Art nicht gesucht); mit einem **anderen Benutzernamen** (Mac) wurde die Art
    aber gesucht, die Ausnahme der LICENSE traf nichts und galt als überholt – der Test wäre dort
    rot gewesen. Behoben (`werte-pruefen.ueberholte`), der Test stellt CI und anderen Rechner nach.
    (c) Beide MAC-Adressen ersetzt, im Bluetooth-Test auch die des namenlosen Geräts, damit die
    geprüfte Reihenfolge dieselbe bleibt; 22 Ausnahmen statt 24.
  - **kora (0.8 Nr. 91).** Installiert: `kora-icon-theme` **2.0.6-1** (AUR, GPL3; liefert `kora` und
    `kora-pgrey`, kein `kora-light`). Gegen die Kopie im Home: `index.theme` gleich
    (`Inherits=breeze,hicolor`, keine Versionszeile); 9821 Dateien und 13707 Symlinks gegen 9823
    und 13706, keiner kaputt; nur im System `apps/scalable/proton-mail.svg` (Symlink), nur im Home
    ein Hilfsskript und eine doppelte Datei mit Leerzeichen im Namen; Inhalt verschieden nur bei
    `application-x-drawy.svg` und dem Cache. Die Kopie im Home ist also praktisch derselbe Stand;
    der Symlink-Verlust von 2.0.0 betrifft 2.0.6 nicht. **Auflösung** (Index der Shell mit
    `IconThemeIndex.js` nachgebildet, nur Systemordner): feste Namen `user-trash`,
    `user-trash-full`, `application-x-executable`, `image-missing` aus kora; von 52 Symbolnamen
    (diese vier und die sichtbaren Desktop-Einträge unter `/usr/share/applications`) 44 aus kora,
    7 aus hicolor (eigene Symbole von Programmen, die kein Thema führt), 1 gar nicht (`hwloc`),
    **keiner aus breeze**. Kette: kora → breeze → hicolor, danach das Ersatzthema von Qt. Die sieben
    Ersatzsymbole und die Papierkörbe aus kora und breeze ausserhalb der Shell gerendert: Ecken
    durchsichtig; alle Dateien von kora, breeze und hicolor: kein Symbol mit schwarzen Ecken,
    Adwaita: 16 (`offene-faelle.md`). Nebenbefund für E2/E3: Das AUR-Paket führt breeze nur als
    `optdepends` (6.2).
  - **Designs:** Befunde und Vorschlag für einen Test in `offene-faelle.md`, «Ladeprüfung»
    («Verweise im ausgelieferten Design»). Kein eigenes Symbolthema für hell.
  - **Bergbild der Sperre:** Standbild, das die Shell mit `ffmpeg` aus
    `design/kde/bilder/jagged-peaks-wolkenzug.mp4` zieht (im Temp-HOME des Laufs
    `~/.cache/alpe/video-wallpaper/<MD5 des Pfads>.jpg`; die eingespielte Videodatei ist byte-gleich
    mit der im Repo). **Die Lizenz ist im Repo nicht belegt:** `NOTICE` nennt die drei Dateien unter
    `design/kde/bilder` nicht, die Dateien tragen keine Urheberangabe; es gibt nur die allgemeine
    Aussage, Bilder kämen beim Export nur als bestätigte eigene mit. Offen beim Maintainer.
  - **`wt-alt`:** lag unter `/tmp/claude-1000/h7` und **hat den Neustart vom 23.11.2026 (18:22) nicht
    überlebt** – `/tmp` ist flüchtig; Git führt den Worktree noch als «prunable». Gebraucht wird er,
    bis die sporadischen Meldungen (Notizblock «Tab file does not exist», `DeferredAction` «flush is
    not a function») geklärt sind. Wiederherstellen: `git worktree prune`, dann `git worktree add
    --detach <Ordner> ba4ddbc` und die heutige Ladeprüfung als unversionierte Kopie nach
    `entwicklung/lp-offen/` darin. Nicht neu angelegt.
  - **Haltprüfung auf dem Endstand `016b2d4`** (kora aus dem System; je 1 Lauf, alle gültig,
    143–148 s): Hyprland «gesperrt» 39 gleich, Hyprland «offen» 39 gleich, KWin «gesperrt» 39 von
    39 – nichts neu, nichts weg. **KWin «offen»: 38 gleich und eine neue Meldung**,
    `@Alpe/Widgets/AlpeTextField.qml: TypeError: Property 'snapTo' of object SpringMotion… is not a
    function`. Gegengemessen (0.8 Nr. 76), je drei weitere Läufe: Endstand 0 von 3, Stand vor den
    heutigen Änderungen (`53c5121`) 0 von 3 – zusammen **1 von 4 auf dem Endstand, 0 von 3 davor**;
    das belegt weder Herkunft noch Alter. Die Oberfläche unterscheidet sich zwischen beiden Ständen
    nur um die entfernte Schrift des abgeschalteten Uhr-Widgets. Nicht in die Grundlinie
    aufgenommen, offener Fall. Gegenprobe mit stummem Systembus unter KWin bestanden (263 s).
    qmllint 4900 gegen 4902, nichts neu (dieselben zwei weg). `go vet ./...` ohne Meldung.
    **Bilder «offen» unter Hyprland:** Leiste mit Arbeitsflächen-Pille, Starter mit Alpe-Zeichen,
    46°, 48°, 2 %, Uhr, Wetter (3 °C), Ton und Mikrofon; Material-Vorlage mit Alpe-Zeichen; unten in
    der kleinen gerundeten Dock-Fläche **der Papierkorb aus kora, ohne schwarzes Quadrat** – leer
    ein grauer Eimer, mit `ALPE_LP_PAPIERKORB=voll` derselbe Eimer mit Papier darin.
  - **Zwischenfall (23.11.2026):** Ein einzelner Go-Testlauf von Hand
    (`HOME=<Temp> GOMODCACHE=$(go env GOMODCACHE) … go test ./internal/server/network`) legte einen
    schreibgeschützten Modul-Cache (80 MB) unter `/tmp/claude-1000/k/gh` an: Die Shell wertete
    `go env` schon mit dem Temp-HOME aus. Kein Schaden am Repo oder am echten HOME; der Ordner liegt
    noch dort (nicht entsperrt), verschwindet mit dem nächsten Neustart. Die Werte künftig vorher in
    eigene Variablen lesen.
  - **Angehalten.** Keine Läufe und keine Scopes offen; Worktrees: nur der Arbeitsbaum (und der
    verwaiste Eintrag `wt-alt`). Nichts gepusht.
- **Zweite Runde am 23.11.2026 (nur Doku, kein Code; darum keine Ladeprüfung).**
  - **`1afca9b` NOTICE (0.8 Nr. 95):** Bilder des Designs vom Maintainer, teils mit KI-Werkzeugen
    erstellt, CC0 1.0. Bestand der übrigen Medien ohne Herkunftsangabe in `offene-faelle.md`
    («Medien ohne Herkunftsangabe»): Logos unter `assets/logo/logo/`, Karten des Radar-Plugins,
    Radar-Musterdatei, sieben Hintergrundmuster, Markenzeichen und Paketformat-Zeichen aus dem
    Ursprung, fcitx5-Bilder, Drucker-Testseite (PDF-Titel noch mit dem Namen des Ursprungs).
  - **`docs/plugins-anpassen.md` überarbeitet.** Geprüft: Alle 44 früheren `Dank*`-Hüllen waren
    reine Weiterleitungen; `DButton`/`DankButton`, `DDropdown`/`DankDropdown`, `DToggle`/`DankToggle`
    führen je zum selben Typ, und die Schnittstellen von neun geprüften Typen sind gegenüber dem
    Stand des Ursprungs unverändert; `AlpeListView` und `AlpeSpinner` gibt es. **Abweichung in der
    Anleitung, berichtigt:** Die Tabelle schrieb alle `Dank*`-Typen `qs.Alpe.Widgets` zu; zehn
    bleiben in `qs.Widgets` bzw. `qs.Modals.Common`, drei liegen in `qs.Alpe.Common`. Die
    `plugin.json` von hueManager 0.5.0 und sathiAi 1.26.46 (nur gelesen) enthalten weder
    `requires_dms` noch `dankbar-widget` noch `"requires"` – keine Pflichtänderung. Die Seiten-ID
    `plugins` gilt in 1.1 weiter. Neue Prüfbefehle je Plugin, an Kopien in einem Temp-Ordner
    durchgespielt. `">=1.0"` gilt nur bis ~~G1 (Aufgabe bei G1 in 10)~~ zum Versionssprung nach F2 (0.8 Nr. 134,
    Zeile «F2→» in 10).
  - **`~/alpe-plugins` (nur gelesen):** kein Remote, ein Commit. Vorhanden: Änderungsvermerk mit
    Datum im Kopf von `CalculatorLauncher.qml`, `CHANGES.md`, `LICENSE` byte-gleich mit dem
    Original. **Es fehlt:** `CHANGES.md` nennt die geänderte `README.md` (vorangestellter Hinweis
    zu Alpe) nicht. Vor dem ersten Push nachtragen; die Umstellung auf `">=1.1"` ~~in G1~~ beim Versionssprung (Nr. 134) braucht
    einen eigenen datierten Eintrag.
  - **Mac-Test für den Stand nach D7 neu gefasst** (`offene-faelle.md`): eigenständiger Ablauf,
    Sicherungen `.vor-d7` (F1 lässt `.vor-phase-a` und `.vor-d7` aus, 10), Sperre nicht auslösen,
    `lockAtStartup` in der Kopie ausschalten, alle vier Repo-Plugins, Nachtlicht, Papierkorb in
    zwei Durchgängen (kora-Tag `v2.0.6` im Ursprung vorhanden), Tabelle für Commit und Ergebnis.
    Der Abschnitt «Rückweg zu 1.0 nach dem Test» ist gestrichen (ohne Zweck).
  - **Geprüft:** `1afca9b`, `308ff7d` (Plugin-Anleitung), `48cf23c` (Plan, Mac-Test) je auf dem
    Commit im Temp-Worktree mit `tools/test.sh` grün (32 Schritte, nichts übersprungen). Kein
    Commit dieser Runde ändert Code der Shell oder des Dienstes; die Haltprüfung auf `016b2d4`
    gilt weiter. **Angehalten**, nichts gepusht.

---

## 0. Befunde vorab

### 0.1 Warum der CI-Lauf zu 1.0 rot ist

Die **Tests** sind auf allen Commits grün (auch auf c988364 und auf `v1.0`). Rot ist ein
**Release**-Lauf:

| Zeit (UTC) | Workflow | Ref | Commit | Ergebnis |
|---|---|---|---|---|
| 19.11. 19:27 | Release | v1.0 | dd66c9d | grün – Release mit Archiv angelegt |
| 19.11. 21:36 | Release | v1.0 | 713bb47 | **rot**: `a release with the same tag name already exists: v1.0` |
| 19.11. 22:25 | (nur Tests) | v1.0 | c988364 | grün – kein Release-Lauf mehr |

Ursache: Der Tag `v1.0` wurde zweimal verschoben (dd66c9d → 713bb47 → c988364). `release.yml`
ruft stur `gh release create` auf und scheitert, sobald es den Release gibt.

Folge, die schwerer wiegt als das rote Kreuz: **Das Archiv `alpe-zugerberg-1.0.tar.gz` am Release
stammt von dd66c9d, nicht vom heutigen Tag-Commit c988364.** Wer «alpe update ARCHIV» mit dem
Release-Archiv macht, bekommt einen älteren Stand als `git pull`. (Bisher 1 Download.)

Korrektur in Phase A (Commit A1):
- `release.yml` idempotent: gibt es den Release schon, `gh release upload --clobber` und
  `gh release edit --notes …`, sonst `create`.
- Prüfschritt: Tag-Name muss zu `version` in `Brand.qml` und zum obersten Eintrag in
  `CHANGELOG.md` passen, sonst Abbruch (verhindert Release mit falscher Nummer).
- Ab 1.1 hängt der Release-Lauf zusätzlich Quell-Tarball mit vendorten Go-Modulen an (für
  PKGBUILD/COPR, siehe 6.3).
- `actions/checkout@v4`, `setup-node@v4`, `setup-python@v5`, `setup-go@v5` laufen auf
  Node 20 (Warnung im Log) → auf die aktuellen Hauptversionen heben.
- Das falsche 1.0-Archiv korrigiere ich nicht (Release-Arbeit gehört dem Maintainer) – siehe Frage 13.

### 0.2 Repository und Branch

- Das GitHub-Repo ist umgezogen: `alpemessi/alpe` leitet auf **`alpe-shell/alpe`** (Organisation)
  um. `get.sh`, `Brand.url`, README, `release.yml`-Kommentare zeigen noch auf `alpemessi/alpe`.
  Die Umleitung hält, solange niemand unter `alpemessi` ein neues Repo `alpe` anlegt.
- `origin/main` ist einen Commit weiter als das lokale `main`: e3de976 «Fix logo path in README
  for dark mode» (README-Pfad `assets/logo/logo/…`). `phase-a` hängt an c988364. Vor dem ersten
  Umsetzungs-Commit: `git fetch` und `phase-a` auf `origin/main` setzen (bisher liegen nur die
  ungetrackten Plan-Dateien darauf, also verlustfrei). Nebenbei: der doppelte Ordner
  `assets/logo/logo/` wird zu `assets/logo/`.

### 0.3 Laufendes System (nur gelesen)

- `dms.service` aus dem Paket `dux-shell 2.1.2-1.1` (cachyos-extra-v3), Drop-ins:
  `kwin.conf` (ExecStart `-c ~/dux-shell/quickshell`, **`QT_QPA_PLATFORMTHEME=kde`** – das muss
  in den neuen Dienst unter KDE mit), `zz-alpe-backend.conf` (eigener Bau
  `~/.local/lib/alpe/alpe`), `zz-alpe-name.conf` (`MALLOC_ARENA_MAX=2`). Ein `alpe.conf`, wie
  `phase-a.md` annimmt, gibt es auf dem PC nicht – die Umzugslogik muss beliebige Drop-ins
  auswerten, nicht feste Namen.
- `~/.local/state/DankMaterialShell` ist ein **Symlink auf `dms`** (Altlast); `alpe backup`
  sichert noch über diesen Pfad.
- `~/.config/dms/plugins/` enthält neben den drei Alpe-Plugins ein fremdes Plugin und
  `.repos` – der Umzug darf nur die Alpe-Plugins ersetzen.
- `~/.config/alpe/` und `~/.local/state/alpe/` existieren schon (Marken, `hyprlock.conf`,
  `update.json`, `lockstil-1.4.3`) – **keine Namenskollision** mit den DMS-Dateien
  (`settings.json`, `plugin_settings.json`, `plugins/`, `plugins.lock.json`, `config.d/`,
  `firefox.css`, `zen.css`, `settings.v*.json`, `session.json`, `appusage.json`, `pam/`,
  `wellbeing/`). Der Umzug prüft das trotzdem dateiweise.
- `kwinrulesrc` enthält keinen Verweis auf dms/dux/quickshell.
- `settings.json` enthält Werte mit «dank» (`dankLauncherV2`) → Einstellungs-Migration nötig.
- Installiert ist auch `dux-gop` (`/usr/bin/dgop`). Die Shell braucht das Programm nicht (der
  Dienst bindet die Go-Bibliothek `dux-gop/gops` direkt ein) – Kandidat zum Entfernen am Schluss.

### 0.4 Freigabe: Entscheide und Änderungen (21.11.2026)

Antworten auf Abschnitt 12:

| # | Entscheid |
|---|---|
| 1 | `alpe` (CLI) + `alpe-dienst` (Go) |
| 2 | App-ID `io.github.alpe_shell.Alpe` |
| 3 | `phase-a` auf `origin/main` gesetzt (erledigt), alle URLs auf `alpe-shell/alpe`; `main` und `v1.0` bleiben unberührt |
| 4 | Übersetzungen nur de + en |
| 5 | Greeter weg; Aktualisierung/Changelog/Willkommen des Ursprungs weg; Plugin- und Theme-Browser **inklusive `internal/registries` ganz entfernen** (eigener Commit, lokales Laden von Plugins bleibt); vsix weg; **Tailscale weg** (QML-Service, `internal/server/tailscale`, Abhängigkeit `tailscale.com`, Einstellungen, Leisten-Widget) |
| 6 | ~~D7 als letzte Etappe mit eigenem Halt~~ geändert in 0.7 Nr. 3 (D7 entfällt), **zurückgenommen in 0.8 Nr. 1:** D7 nach D6 mit eigenem Halt (2.3) |
| 7 | Eigenes COPR `alpe-shell/alpe` mit selbst gebautem Quickshell (Vorlage: errornointernet), bei Bedarf matugen. Mac-Ausgaben inkl. `getconf PAGESIZE` folgen |
| 8 | ~~Hyprland startet über `exec-once = alpe start`~~ **geändert in 0.6 Nr. 1:** Hyprland startet `alpe.service` über `hyprland-session.target` |
| 9 | dux-go/dux-gop bleiben, Ausnahme in der Namensprüfung |
| 10 | AUR-Veröffentlichung zum Release von 1.1 durch den Maintainer; bis dahin baut `get.sh` aus dem PKGBUILD im Repo |
| 11 | Alte Ordner bleiben bis `alpe umzug aufraeumen`; `alpe doctor` erinnert daran |
| 12 | `~/alpe` am Mac bleibt |
| 13 | Archiv aus c988364 bauen, `gh release upload`-Befehl dem Maintainer geben |
| 14 | Bilder bestätigt: `wallpaper.jpg`, `wall.png`, `jagged-peaks-wolkenzug.mp4` sind selbst erstellt bzw. frei weitergebbar und bleiben |
| 15 | Herkunftsvermerk in NOTICE genügt |
| 16 | KWin-Patch v1–v4: vom Maintainer mit Claude vom 15. bis 17.11.2026 gegen DMS v2.1.2 geschrieben, kein fremder Code; in NOTICE als Teil von Alpe (MIT) |
| 17 | `dux-gop` zum Entfernen anbieten (zuerst `--print`) |

Änderungen am Plan:
- **Sperrbildschirm unter `/usr/share`:** `lockscreen.sh` schreibt heute `layout.js` und Bilder ins
  installierte Design. Wo nutzerspezifische Sperr-Dateien künftig liegen und was das für Umzug,
  `design apply/export` und `alpe entfernen` heisst, wird als Abschnitt 6.7 **vor E1 vorgelegt**.
- **Neuer Befehl `alpe start`:** fehlt `~/.config/alpe/settings.json` und gibt es
  `~/.config/dms/settings.json`, zuerst `alpe umzug --nur-dateien`, dann
  `exec alpe-dienst -c … run`. `alpe.service` (ExecStart) und die Hyprland-Startzeile nutzen
  beide `alpe start`; das `ExecStartPre` entfällt.
- **`alpe.service`** bekommt `Conflicts=dms.service` und `After=dms.service`. Das Paket bleibt
  ohne `conflicts`.
- `CLAUDE.md` wird committet, neutral formuliert.
- **Fremde Plugins** (alles ausser `alpe*`) und `.repos` fassen weder der Umzug noch
  `alpe entfernen --alles` an.
- **Sport-Musterdaten:** Der Testlauf darf eingecheckte Dateien nie verändern; `make_fixtures.py`
  bzw. die Szenen schreiben in ein Temp-Verzeichnis. Eigener Commit in C1.
- B3 ist in zwei Commits geteilt: Schicht 0001 übernehmen (Baumvergleich), dann Schichten
  auflösen und Werkzeuge/Tests/CI auf den eigenen Baum umstellen (`ALPE_SHELL_DIR` = Verzeichnis
  mit `shell.qml`, Vorgabe `shell/`).
- Gearbeitet wird im Worktree `~/alpe-phase-a`; `~/alpe` bleibt bis zum Ende von Phase A auf
  eacdaa4 (dort hängt die laufende 1.0-Einrichtung).
- **Halte:** nach A1, nach B3 (Baumvergleich), nach C4 (seit 0.5: nach C5), nach D6, **nach D7** (0.8), nach E4,
  nach F2, zuletzt G1 – jeweils mit Zusammenfassung und Diffstat.

### 0.5 Entscheide nach C3 (21.11.2026)

| # | Entscheid |
|---|---|
| 1 | **C4** = Grenzfälle nach 0.4/4.3, zusätzlich: `core/internal/distros` samt den Befehlen `update`, `migrate`, `setup` und `switch` weg. Vorher prüfen, ob Oberfläche oder `tools/` einen davon aufrufen; wenn ja, bleibt genau dieser und kommt auf die Liste für D. `doctor` bleibt, ohne Distributionsprüfung (`GetOSInfo` als kleines eigenes Paket). Damit dürfen `deps.WindowManagerNiri`/`WindowManagerMango` weg. |
| 2 | `shell/VERSION` und `CODENAME` samt `ShellVersionService` weg. **Einzige Quelle der Version ist `Brand.qml`.** `bootstrap.sh` und `commands_common.go` lesen sie daraus; das Makefile setzt sie beim Bau des Go-Dienstes per `-ldflags` aus `Brand.qml`. Ein Test prüft, dass `dms version` (später `alpe-dienst version`) und `Brand.qml` übereinstimmen. |
| 3 | Bildschirmfreigabe-Symbol: **nicht in Phase A**, bleibt unverändert; in `offene-faelle.md` mit dem Vorschlag, es nach 1.1 an `PrivacyService.screensharingActive` zu hängen. |
| 4 | **C5** = Aufräumen der abgeschalteten Zweige (Fensterregel- und Kürzel-Editor, Zieh-Pfad zum Umsortieren der Arbeitsflächen, Übersichts-Pille). Nur nachweislich toten Code entfernen, Ladeprüfung unter KWin und Hyprland. |
| 5 | Weiterhin ein Thema pro Commit. **Halt nach C5** (statt nach C4). |

### 0.6 Befunde aus dem Mac-Test nach C5 (21.11.2026)

Mac-Test auf `2271063`: Shell startet unter Hyprland 0.57.2 (Fedora Asahi 45, aarch64, Quickshell
0.3.2 aus COPR `avengemedia/quickshell`), alle Plugins geladen, keine QML-Fehler im Log;
`doctor` erkennt Hyprland, 1 Warnung (`QT_QPA_PLATFORMTHEME=gtk3`).

| # | Befund | Entscheid / Folge |
|---|---|---|
| 1 | Am Mac läuft die Shell als `dms.service` (enabled, active), gestartet über `hyprland-session.target`, nicht per `exec-once`. | **Entscheid 8 geändert:** Unter Hyprland startet `alpe.service` wie heute `dms.service` über `hyprland-session.target` (`hyprland-session.target.wants/alpe.service`), unter KDE über `graphical-session.target`. Ein gemeinsamer Startweg: `ExecStart=/usr/bin/alpe start --session` in der Unit für KWin und Hyprland, keine `exec-once`-Zeile. Angepasst: 6.1, 6.4, 6.6, 6.8, 7.2 Schritt 7, 7.4. **Ausnahme (0.8 Nr. 154 (8)):** Startete 1.0 ohne systemd, wird die Startzeile beim Umzug zu «alpe start» (7.4). |
| 2 | Die Testshell schreibt beim Start `~/.config/hypr/dms/layout.lua` (`HyprlandService`). | Mac-Anleitung sichert `~/.config/hypr` mit. Umzug: Die Shell erzeugt Dateien im Hypr-Ordner selbst (`outputs`, `layout`, `cursor`, `input`, `windowrules`, über matugen `colors`); beim Wechsel auf `hypr/alpe/` siehe 7.4. |
| 3 | `hyprctl descriptions parse failed: SyntaxError: JSON.parse` (`HyprlandService.qml:257`) unter Hyprland 0.57.2, auch schon in 1.0. | In `offene-faelle.md`, nicht in Phase A. |
| 4 | Fremde Plugins (Mac: hueManager, calculator; PC: sathiAi, claudeCodeUsage) benutzen DMS-Namen (`DankIcon` …). | Vorschlag in `offene-faelle.md` («Plugin-Kompatibilität»); angenommen in 0.7 Nr. 3. |

Weiter: SettingsSearchRegistration beheben (eigener Commit), **C6** Aufräumen (Reste aus C5 und
der Liste «Nach C4»), dann D1–D3. **Halt nach D3.**

### 0.7 Entscheide nach dem Halt D3 (22.11.2026)

| # | Entscheid |
|---|---|
| 1 | Entfernte versteckte Migrationen (DMS-1.x-Ordner, ICC aus `hypr/dms/`, Zwischenablage aus `dms-clipboard`): einverstanden. Umgezogen wird allein über `alpe umzug`. |
| 2 | Hyprland-Kürzel mit `dms ipc …`/`dms screenshot` schreibt der Umzug (F1) auf `alpe-dienst` um (`offene-faelle.md`, «Nach D1»). |
| 3 | **Ersetzt durch 0.8.** ~~Plugin-Kompatibilität wie vorgeschlagen: die 40 `Dank*`-Weiterleitungen in `shell/Widgets/` bleiben, `requires_dms` wird weiter gelesen, **kein** `/usr/bin/dms`. **D7 entfällt:** Interne Bezeichner (`DMSService`, `DankBar`, `dmsBin`, `isDmsAction`, `source: "dms"` …) kommen auf die Ausnahmeliste der Namensprüfung (G1) und werden erst in Phase C angefasst. Ersetzt 0.4 Nr. 6 und Antwort 12.6.~~ |
| 4 | Root-Helfer der Prozessliste (`process.restartService`, System-Dienste auf Klick) bleibt; 6.8 betrifft nur `alpe.service`. |
| 5 | Werkzeuge mit `dms.service` und 1.0-Pfaden (`tools/alpe`, `entfernen.sh`, `install.sh`, `design.py`): wie geplant in E4. |
| 6 | **Prüfregel ab D4:** `bash tools/test.sh` nach jedem Commit. Die Ladeprüfung läuft **einmal pro Halt** auf dem Endstand unter KWin und Hyprland; nur wenn sie neue Meldungen zeigt, werden die Commits dazwischen einzeln geprüft. Keine Überwachungen, die sich periodisch neu stellen. **Ergänzt (0.8 Nr. 63):** Zur Haltprüfung gehört qmllint (`/usr/lib/qt6/bin/qmllint`) über `shell/` gegen `entwicklung/qmllint/grundlinie.txt` (4902 Meldungen, gezählt mit dem eingecheckten Skript auf `6305cb1`); neue Meldungen werden einzeln eingeordnet. **Ergänzt (0.8 Nr. 70–72):** Die Ladeprüfung läuft bei jedem Halt in beiden Varianten – «gesperrt» und «offen» (`--offen`) –, je unter KWin und Hyprland, gegen die jeweilige Grundlinie; dazu ein Bild der Variante «offen» unter Hyprland mit `alpe-dienst screenshot full` (`--bild`), das angesehen und beschrieben wird. Vor jedem Commit `git diff --cached --name-status` gegen die beabsichtigte Liste, Commit nur mit genannten Pfaden; `tools/test.sh` auf dem Commit selbst im Temp-Worktree. **Ergänzt (0.8 Nr. 76):** Grundlinien können Meldungen als sporadisch kennzeichnen, mit beobachteter Häufigkeit (`SPORADISCH k/n: …`); eine neue Meldung, die nicht in jedem Lauf auftritt, wird vor dem Einordnen mehrfach gegen den Stand vor der Änderung gegengemessen. **Ergänzt (0.8 Nr. 77):** «offen» ist das ausgelieferte Design **plus Abdeckungs-Zusätze** im Temp-HOME (`workspaceSwitcher` und `launcherButton` im Logo-Modus `"alpe"` eingeschaltet), nicht das Design selbst; ein Hyprland-Lauf ohne IPC (Sockets fehlen, `ServerNotFoundError`) ist gescheitert und liefert nichts für die Grundlinie. **Ergänzt (0.8 Nr. 81):** Der Ersatz-Systembus der Ladeprüfung antwortet; ein Lauf, in dem die Oberfläche nicht `Connected (API v…)` meldet, ist unter beiden Compositors gescheitert und liefert nichts für die Grundlinie. **Ergänzt (0.8 Nr. 84):** Die Gegenprobe mit stummem Ersatz-Systembus (`ALPE_LP_STUMMER_BUS=1`) gehört **nicht** zur Haltprüfung; sie lief einmal nach der Behebung im Dienst unter beiden Compositors und läuft danach nur bei Bedarf (Änderungen am Start des Dienstes oder an `core/internal/systembus`). **Geändert (0.8 Nr. 85), ersetzt den Satz davor:** Die Gegenprobe mit stummem Ersatz-Systembus **gehört zur Haltprüfung** – bei jedem Halt einmal, unter einem Compositor (Variante «gesperrt» genügt). Sie besteht, wenn die Oberfläche `Connected` meldet und der Dienst den Ausfall genau einmal meldet; mit der Grundlinie wird sie nicht verglichen. **Ergänzt (0.8 Nr. 71, 103, 112; 25.11.2026):** Pflicht bei jedem Halt sind vier Haltbilder – `halt-hyprland-offen.png`, `halt-hyprland-gesperrt.png`, `halt-kwin-offen.png`, `halt-kwin-gesperrt-schreibtisch.png` –, jedes angesehen und beschrieben; die zwei KWin-Bilder über `kwinbild.py`, solange Weg A besteht. Ein Bildlauf gilt zugleich als Lauf seiner Variante gegen die Grundlinie (`kwin --bild-schreibtisch` also als KWin «gesperrt»; Herkunft: Antwort der Gegenprüfung zu 1.5 im Nachtlauf vom 25.11.2026, wie bei der Haltprüfung auf `4d71036` gehandhabt). **Nachtrag (Nachtlauf vom 08.12.2026, Teil 5.4):** Zu jedem Halt gehört der Stand der CI des letzten gepushten Commits – lesend mit `gh run list --repo alpe-shell/alpe` und `gh run view` (bei Rot mit `--log-failed`, `--job`), als eigene Zeile in der Haltprüfung mit dem Ergebnis je Job («tests», «arch-paket», «fedora»); ein roter Job wird nach Ursache, Nachstellung am PC und Behebung dort, wo der Fehler liegt, behoben oder mit Logauszug und Vorschlag geparkt (Anlass: «tests» war seit `130c7d1` sieben Pushes lang unbemerkt rot; `CLAUDE.md`). |
| 7 | Mac-Test nach D6 statt nach D3. |

### 0.8 Entscheide nach dem Halt D6 (22.11.2026)

| # | Entscheid |
|---|---|
| 1 | **Korrektur zu 0.7 Nr. 3: D7 bleibt.** Vollständige Umbenennung der internen Namen (`DankBar`, `DMSService`, `Dank*`-Widgets usw.). Kompatibilität mit dem DMS-Plugin-Store braucht Alpe nicht; ein eigener Store kommt allenfalls später. |
| 2 | **Keine `Dank*`-Weiterleitungen** (auch nicht `Modules/DankBar`, `Modules/DankDash`, `Common/Dank*`, `DankModal`). Die Plugin-Beschreibung bekommt eigene Namen (`requires_alpe` statt `requires_dms` …); `alpeSport`, `alpeMeteoSwiss`, `alpeRadar` im selben Zug. |
| 3 | **Fremde Plugins** hueManager, calculator (Mac) und sathiAi (PC) werden an die neuen Namen angepasst. Lizenz vorher prüfen: Erlaubt sie es, kommen sie als von Alpe gepflegte Plugins ins Repo, sonst Anleitung für die lokalen Kopien. Befund siehe 2.3.4. |
| 4 | **Kein `/usr/bin/dms`.** |
| 5 | **D7 nach D6 mit eigenem Halt**, skriptbasiert, ein Commit pro Bereich, Ladeprüfung auf dem Endstand unter KWin und Hyprland (Prüfregel 0.7 Nr. 6). Die Weiterleitungen fallen erst weg, wenn alle Plugins angepasst sind (letzter Commit von D7). |

Freigabe von 2.3 am 22.11.2026 mit diesen Entscheiden und Änderungen:

| # | Entscheid |
|---|---|
| 6 | **Reihenfolge:** D7 direkt nach D6, vor E1 (E1–E3 legen Dateinamen und Pfade fest und bauen auf den endgültigen Namen auf). Halt nach D7 → Mac-Test → Vorlage 6.7 → E1. |
| 7 | **Namensregel** (2.3.0): interne Typen ohne Marke; nach aussen sichtbare Kennungen mit `alpe`; Widget-Bibliothek mit Präfix `Alpe`; jeder neue Name wird gegen bestehende Alpe-, Qt- und Quickshell-Typen geprüft, Kollisionen stehen in der Tabelle. |
| 8 | **Namen freigegeben:** `DMSService` → `ShellBackend`, `dank_dash` → `dash`, `dms_*` → `alpe_*`, `dank16` → `palette16` (geprüft: weder Oberfläche, matugen-Vorlagen noch Dateien im HOME des Maintainers rufen `dank16` auf). |
| 9 | **claudeCodeUsage** kommt ins Alpe-Repo wie die Alpe-Plugins (MIT-LICENSE und Copyright bleiben) und wird in D7 angepasst. |
| 10 | **calculator** (AGPL-3.0) nicht ins Alpe-Repo, sondern in ein eigenes lokales Repo `~/alpe-plugins` (Branch `main`, eigener Ordner, unveränderte LICENSE, Copyright-Hinweis, Änderungen gekennzeichnet, README mit Herkunft und Lizenz). GitHub `alpe-shell/alpe-plugins` legt der Maintainer an und pusht. Installation entscheiden E3/E4, bis dahin als Klon. |
| 11 | **sathiAi** (Quell-Repo unbekannt) und **hueManager** (ohne Lizenz): nicht ins Repo, Anleitung für die lokalen Kopien. Anleitungen und calculator-Anpassung sind **vor D7.8 fertig**; D7.8 erst nach Bestätigung des Maintainers. |
| 12 | `requires_alpe`: Entscheid in 2.3.4 (Prüfung gegen `Brand.version`, Hinweis statt Ladesperre). Versionsangaben beziehen sich auf Alpe (1.1), nicht auf die Basis des Ursprungs. |
| 13 | Halt-D6-Frage 2: Material-Vorlage heisst «Alpe», Form = Alpe-Zeichen, Wert `"dank"` → `"alpe"` in v44. Nicht entfernen. |
| 14 | Halt-D6-Frage 4: Doku-Links nach `duxlabs.dev` (Autostart-Seite, doctor) entfernen; **«Wallpaper creator» samt Code entfernen** (ohne `/usr/bin/dms` gibt es keinen Handler für `dms://`), auch die `dms://`-Annahme in `alpe-dienst open` und `DMSShell.qml`. Als mögliche eigene Funktion in `offene-faelle.md`. |
| 15 | Halt-D6-Frage 5: Prüfliste Sie-Form → `docs/plan/sie-form.md` (Schlüssel, alter Text, Vorschlag in Du-Form); Freigabe vor G1, Umsetzung danach. |
| 16 | Halt-D6-Frage 6: **keine dauerhafte Ausnahme.** PAM-Dienst, `/usr/share/dms`-Richtlinien und alle anderen paketierten Pfade werden **in E1 zwingend** umbenannt (`alpe-shell` muss ohne `conflicts` neben `dms` installierbar sein). Hotspot: alten Verbindungsnamen erkennen, neu nur den Alpe-Namen anlegen (D7). CUPS-Benutzer `dms`: geklärt, Befund in `offene-faelle.md`. |
| 17 | Halt-D6-Frage 7: `Brand.heldPackages` mit E4 entfernen. **Umgesetzt in E4.6** (Nachtlauf vom 29.11.2026): weg aus `shell/Common/Brand.qml` und der Kopie im pageharness, Filter in `SystemUpdateService._filterUpdates` weg, auf der Wartungsseite die Zeile zum Festhalten des Pakets samt Befehl für `IgnorePkg` und Prüfung (`holdState`) weg; die drei Ausnahmen der Namensprüfung entfallen; die zwei bekannten Node-Fehlschläge in `system-update-ignore.test.mjs` (sie kamen vom fehlenden `Brand` im Testkontext) sind grün und aus der Liste genommen (10 → 8). **Nebenwirkung:** Bis zum Umzug können Aktualisierungen der Pakete von 1.0 in der Liste der Aktualisierungen erscheinen, wenn sie installiert sind (der Nutzer kann sie dort selbst ausnehmen) – unter pacman nur, wenn sie nicht per `IgnorePkg` festgehalten sind (der Dienst verwirft Zeilen mit `[ignored]`, `backend_pacman.go`; 1.0 empfahl `IgnorePkg`), unter dnf bei Paketen namens `dms`. Mit der Wartungsseite fällt auch die Anzeige «Eigener Hintergrunddienst» (Dienst unter `~/.local/lib/alpe`) weg. Test: `shell/tests/system-update-ignore.test.mjs` |
| 18 | **Ausnahmeliste** enthält nur noch von aussen vorgegebene Namen; jeder Eintrag hat eine Phase, bis wann er erledigt ist (2.3.3). |
| 19 | **Node-Tests in `tools/test.sh`** mit den 10 bekannten Fehlschlägen als fester Liste: neuer Fehlschlag = rot, bekannter nicht. Eigener Commit vor D7.0. |

Folgen: Die Fragen 1 und 3 zum Halt D6 (Kennungen `dms_*`, Logo-Modus `"dank"`) erledigt D7.5.

Entscheide zum Start von D7 (22.11.2026):

| # | Entscheid |
|---|---|
| 20 | **Widget-Bibliothek Variante B:** Die `D*`-Typen aus DCommon heissen überall `Alpe*`; die `Dank*`-Hüllen fallen weg statt umbenannt zu werden. Pro Widget genau ein Typ; die Plugin-API ist dieselbe Bibliothek, die die Shell benutzt. |
| 21 | **Modulnamen** `DCommon`, `DBar`, `DDash`, `DIsland` fallen unter die Namensregel. Module, die Plugins importieren, sind Plugin-API und bekommen eine gepunktete URI im Namensraum Alpe; rein interne Module neutrale Namen, sofern die Kollisionsprüfung nichts findet. Verzeichnisse und `qmldir` mit `git mv` in einem eigenen Commit ohne Inhaltsänderung. Zuordnung 2.3.2. |
| 22 | **CUPS:** Besitzername der Abonnements = Benutzername des laufenden Prozesses (`os/user`), Rückfall `alpe`, nichts fest codiert. Alte Abonnements des Besitzers `dms`: gewählter Weg in 2.3.3. |
| 23 | **«Phase C»** ist im Plan nicht definiert und wird durch einen Auslöser ersetzt: Das Lesen alter Namen bei der Migration fällt weg, sobald der Umzug von 1.0 nicht mehr unterstützt wird, frühestens mit dem ersten Release nach Abschluss von Phase B. |
| 24 | **Prüfung nach dem Zwischenfall `core/alpe-dienst`:** `tools/test.sh` wird rot, wenn ein Commit gegenüber `origin/phase-a` eine Datei über 1 MB oder eine ELF-Binärdatei hinzufügt. Eigener Commit vor bzw. mit D7.N. |
| 25 | **`qs.Alpe.*` freigegeben.** Importpfad der Widget-Bibliothek für Plugin-Autoren: **`import qs.Alpe.Widgets`** (Ordner `shell/Alpe/Widgets/`, bisher `qs.DCommon.Widgets`); dazu `qs.Alpe.Common`, `qs.Alpe.Dash` (2.3.2). |
| 26 | **`DSearchService` → `FileSearchService`** (Regel 1, nach Funktion; Kollisionsprüfung ohne Fund). Das Programm `dsearch` stammt aus dem Umfeld des Ursprungs (`github.com/duxlabs-dev/dux-search`, im Starter als Bezugsquelle genannt, in doctor als «dux-search»): Programmname und Bezugsquelle kommen mit Frist auf die Ausnahmeliste; die Abhängigkeit wird in E3/E4 vermerkt (optional, Paket oder Hinweis). |
| 27 | **Symlinks in D7.2a** freigegeben, mit Bedingungen: D7.2b stellt **alle** Importe um und entfernt die Symlinks im selben Commit, sodass keine Datei über zwei Pfade geladen wird (QML-Typen und Singletons werden über die URL identifiziert). Nach D7.2b findet `namen-pruefen.sh` keinen Import über `qs.DCommon` mehr ausser im markierten Ordner für sathiAi. Dieser Ordner enthält nur Hüllen, keine eigenen Singletons; braucht sathiAi einen Singleton, verweist die Hülle auf den unter `qs.Alpe`. |
| 28 | **Ladeprüfung nach D7.2b** (Ausnahme von 0.7 Nr. 6): unter KWin auf diesem Stand gegen die Grundlinie, bevor D7.3 beginnt; neue Meldungen werden vor D7.3 behoben. |
| 29 | **Zwischenhalt nach D7.7:** hueManager, calculator, sathiAi und claudeCodeUsage werden ins Temp-HOME der Ladeprüfung kopiert und mitgeladen – einmal auf dem Stand D7.7, einmal mit einem nicht committeten Probelauf von D7.8 ohne Hüllen, beide Male mit den Anpassungen aus den Anleitungen. Bericht: laden alle vier ohne neue Meldungen? |
| 30 | **CUPS-Marke** nach der einmaligen Kündigung liegt unter `~/.local/state/alpe/` (nicht unter `~/.config`). |
| 31 | **`requires_alpe` in G1, als Regel:** Jedes Plugin, das mit Alpe ausgeliefert oder von Alpe gepflegt wird (alles unter `plugins/` im Repo und alles in `~/alpe-plugins`), verlangt ab ~~G1~~ dem Versionssprung (seit Nr. 134) mindestens die Fassung, für die es zuletzt angepasst wurde, also `>=1.1`. ~~G1 hebt `Brand.version` und alle diese Angaben im selben Commit.~~ Seit Nr. 134 hebt der eigene Versionssprung-Commit nach F2 (Zeile «F2→» in 10) `Brand.version` und alle diese Angaben (`~/alpe-plugins` ist ein eigenes Repository: dort ein Commit zur selben Zeit). |
| 32 | **Benutzerkopien ausgelieferter Plugins.** Befund (22.11.2026): Einen Befehl `alpe start` gibt es noch nicht (kommt mit E4/F1, 7.2 «Sicherheitsnetz»); heute kopiert nichts aus `~/.config/dms` nach `~/.config/alpe`. Nach 7.2 Schritt 4 wird `plugins/` nicht übernommen (`alpe*` ausgenommen, fremde bleiben unberührt). Liegt ein Plugin mit derselben ID im Benutzerordner und im Systemordner, **gewinnt die Benutzerkopie** (`PluginService._onManifestParsed`: `user` ersetzt `system`, die Systemfassung gilt als verdeckt). Darum für F1: Benutzerkopien von Plugins, die Alpe selbst mitliefert (jede ID unter `/usr/share/alpe/plugins`, heute alpeSport, alpeRadar, alpeMeteoSwiss, claudeCodeUsage), werden beim Umzug **nicht übernommen, sondern mit Rückweg zur Seite gelegt** (protokolliert, `alpe umzug --zurueck` holt sie zurück). Die Mac-Test-Anleitung für den D7-Stand legt die alten Kopien von alpeSport und alpeRadar für den Test zur Seite und holt sie danach zurück (`offene-faelle.md`, «Mac-Test»). |
| 33 | **Ladeprüfung mit allen Repo-Plugins:** Im Temp-HOME werden alle Plugins unter `plugins/` eingeschaltet, nicht nur die drei, die `activate-plugins.py` für Nutzer einschaltet. So werden Plugins im Repo bei jedem Halt mitgeprüft. Umgesetzt spätestens für den Zwischenhalt nach D7.7 (Prüfregel 9/10, `CLAUDE.md`). |
| 34 | **Alte `D*`-Namen verboten:** Die 115 alten Typnamen aus `d7-2b-importe.tsv` kommen als verbotene Namen in `namen-pruefen` (ganze Bezeichner, kein allgemeines Muster wie `D[A-Z]`); ausgenommen bis D7.8 die Hüllen unter `shell/DCommon/Widgets/`. Eigener Commit mit Test vor D7.4. |
| 35 | **`DLogoShape.js`** wird in D7.5 umbenannt. Befund: Die Datei zeichnet die Logoform des Ursprungs (Kommentar «Dux Shell logo (assets/danklogonormal.svg)», benutzt von `MaterialShapes.js`). Darum stellt D7.6 sie zusammen mit der Material-Vorlage auf das Alpe-Zeichen um; beides wird gemeinsam geprüft. |

Entscheide nach D7.5 (22.11.2026):

| # | Entscheid |
|---|---|
| 36 | **Aktionsart `"shell-action"` bestätigt** (statt `"shell"` aus 2.3.2; `"shell"` ist für `spawn_shell` vergeben). |
| 37 | **Markdown-Vorschau im Notizblock:** Die Entfernung (D7.5b) bleibt in D7. Vor G1 wird die Vorschau ohne Plugin mit `Text.MarkdownText` neu gebaut, damit 1.1 gegenüber 1.0 keine Funktion verliert (`offene-faelle.md`, Frist vor G1). `SESSION_BACKED_PLUGIN_IDS` (`SettingsStore.js`, Altdaten von `dankNotepadModule`) steht mit Frist «Umzug-Ende» auf der Ausnahmeliste. |
| 38 | **Restliche `"dms"`-Werte gehören zu D7.7:** Kategorie `"dms"` und `lower.includes("dms")` in `KeybindsContent.qml`, `case "dms"` in `ProcessActions.qml`, `getDMSShellVersion` in doctor. Die Erkennung in `KeybindsContent.qml` erkennt künftig `alpe` und übergangsweise zusätzlich `dms` (die Hyprland-Binds des Maintainers enthalten bis F1 noch `dms`-Befehle); der Übergang steht mit Frist «Umzug-Ende» auf der Ausnahmeliste. |
| 39 | **Veraltete Benutzerkopie eines Plugins:** Ist eine Benutzerkopie älter als die mitgelieferte Fassung, zeigt die Plugin-Seite einen Hinweis. Ohne Frist in Phase A (`offene-faelle.md`). |
| 40 | **Go-Modul-Cache:** Abgeschottete Go-Tests (Temp-HOME) verwenden `GOMODCACHE` auf den bestehenden Cache oder `GOFLAGS=-modcacherw`, damit nichts schreibgeschützt im Temp-Ordner liegen bleibt. Merkregel in `CLAUDE.md`. |

Entscheide und Befunde vor D7.7 (22.11.2026):

| # | Entscheid |
|---|---|
| 41 | **Session-Migration v8 mit Dateitest** wie die Einstellungen: `tests/data/einstellungen-1.0/session.json` (Version 7) wird migriert, `session.v7.json` entsteht, ein zweiter Lauf ändert nichts (`tests/test_einstellungen.mjs`). Dazu: Die Sicherung läuft über `SessionStore.backupFor` (im Node-Test prüfbar), und `SessionData` schreibt den migrierten Stand gleich nach dem Laden zurück statt erst beim nächsten Speichern – vorher blieb `session.json` bis zur ersten Änderung auf Version 7 und die Sicherung wurde bei jedem Start neu geschrieben. Das Schreiben über `FileView` selbst prüft die Ladeprüfung (Session aus 1.0 im Temp-HOME, Zwischenhalt). |
| 42 | **Gespeicherte Kennungen aus D7, geprüft** (Tabelle unten). Einziger Nachzug: `settingsHiddenPages` (Seitenauswahl) speichert Seiten-IDs; v44 zieht `dankbar`, `dankbar_settings`, `dankbar_appearance`, `dankbar_dot`, `dankbar_widgets`, `dank_dash` mit (`Namen44.PAGE_IDS`, `design.py` dieselbe Tabelle, Tests). v44 war noch nicht gepusht und lief auf keinem Rechner, darum Erweiterung von v44 statt v45. |
| 43 | **`TestTerminalPaletteOnlyReachesTerminalTemplates` gehört zu den drei bekannten Go-Fehlschlägen** (`offene-faelle.md`, seit dem Stand nach C3 geführt). Ursache unverändert: Der Test liest `../../../quickshell/matugen/configs/*.toml` am Ursprungspfad. Lauf vor D7.7: genau diese drei (matugen 1, qmlchecks 2), sonst alles grün. |
| 44 | **`dankdash` bekommt keinen Übergang.** F1 schreibt **alle** alten IPC-Ziele und Befehle in den Hyprland-Konfigurationen und in den KWin-Kürzeln **aller Nutzer** um, nicht nur in denen des Maintainers (7.2 Schritt 6, 7.4 Schritt 6). Die Mac-Test-Anleitung für den D7-Stand vermerkt, dass Kürzel mit alten Zielen dort erwartungsgemäss nicht greifen. |
| 45 | **Zwischenhalt nach D7.7 prüft zusätzlich** den Logo-Modus `"alpe"` mit einem Widget (Starter-Knopf in der Leiste) und die Materialform `alpeLogo` als Hintergrund (Material-Vorlage «Alpe» in der Session des Temp-HOME). |
| 46 | **Aufteilung von D7.7** in D7.7a–D7.7h (2.3.5). Go-Bezeichner typbewusst: `gopls` ist auf dem PC nicht installiert, darum `umbenennen.py` mit ganzen Bezeichnern je Paketgruppe; nach jedem Schritt `go build ./...` und `go vet ./...` (bekannte Signaturwarnungen in `internal/mocks` ausgenommen), Go-Tests abgeschottet mit denselben drei Fehlschlägen. |

Entscheide nach dem Halt vor D7.7b (22.11.2026):

| # | Entscheid |
|---|---|
| 47 | **Vorlagen-Variablen:** neu `palette16`/`palette16term`; `dank16`/`dank16term` werden bis F1 zusätzlich mit denselben Werten eingespeist (Test `altnamen_test.go`: beide Namen identisch). **F1 schreibt die eigenen matugen-Vorlagen der Nutzer um** (`~/.config/matugen/config.toml` und die dort genannten Vorlagen: `{{dank16.` → `{{palette16.`, `{{dank16term.` → `{{palette16term.`), nicht nur die mitgelieferten; danach fällt die doppelte Einspeisung. |
| 48 | **Ausgabedateien für Fremdprogramme** heissen `alpe*`. Übergang bis F1 (`core/internal/matugen/altnamen.go`): **Solange es eine Datei unter dem alten Namen gibt** (Datei aus 1.0 oder der eigene Link), hält Alpe sie aktuell – als Symlink auf die neue Datei, oder als zweite Fassung, wo ein Link nicht trägt. Auf frisch eingerichteten Rechnern entsteht nichts. Auslöser ist die alte Datei, nicht die Einbindung selbst: Sie ist die Voraussetzung jeder funktionierenden alten Einbindung, und die Einbindung lässt sich nicht bei jedem Programm zuverlässig finden (Emacs, WezTerm). Die Erkennung «ist aktiv» (GTK, KDE) gilt auch für alte Einbindungen. Weg je Programm: Tabelle unten. **F1 schreibt die Einbindungen um** (Tabelle 7.6); Links und doppeltes Schreiben fallen mit «Umzug-Ende» weg (Nr. 59). |
| 49 | **Null bekannte Go-Fehlschläge:** Alle drei bekannten Fehlschläge lasen die Oberfläche am Ursprungspfad `../../../quickshell/…` (`TestTerminalPaletteOnlyReachesTerminalTemplates`: Vorlagen; `TestLockScreenPasswordFieldBypassesTextInputIME`: prüft in `LockAuthWidget.qml`, dass das Passwortfeld die Eingabemethode umgeht; `TestLockScreenFprintProfileMatchesPamQml`: vergleicht `assets/pam/fprint` mit dem Profil in `Pam.qml`). Sie lesen jetzt `shell/…` und sind grün; der Katalogtest der Hyprland-Kürzel übersprang sich deshalb still und läuft jetzt mit. |
| 50 | **`alpe-open.desktop`** kommt in D7.7b ins Repo (`packaging/`), installiert wird sie in E3, `mimeapps.list` schreibt F1 um. Befund am PC (nur gelesen): `/usr/share/applications/dms-open.desktop` gibt es, sie gehört zum Paket `dux-shell 2.1.2-1.1` (`Exec=dms open %u`); `mimeapps.list` nennt sie für Archive. «Jedes Mal fragen» funktioniert dort heute also nur, solange das Paket des Ursprungs installiert ist. |
| 51 | **`i18nsync.py`, `i18nsync_plugins.py` entfernt.** Übersetzungen werden nur noch im Repo gepflegt. |
| 52 | **Werkzeuge** `tools/backend.sh`, `entfernen.sh`, `alpe`, `maclock.sh` werden **vor D7.8** umgestellt (Schritt D7.7i): Namen, die Alpe selbst bezeichnen, werden umbenannt; Verweise auf 1.0-Artefakte bleiben mit Kommentar am Ort und je einem Eintrag auf der Ausnahmeliste (Frist «solange Update von 1.0 unterstützt wird»). Keine Ausnahme für ganze Dateien. |
| 53 | **v44 lag nirgends:** `origin/phase-a` steht auf Version 43 (D7.6 ist nicht gepusht), Mac und VM beziehen den Stand nur von dort; am PC liegt Version 42 (1.0). Die Erweiterung von v44 um `settingsHiddenPages` bleibt darum v44. |
| 54 | **`go vet` im Ausgangsstand:** Meldungen nur in `internal/mocks` (von mockery erzeugte `MarshalJSON`-Attrappen mit abweichender Signatur, Prüfung `stdmethods`). `go build` ohne Meldung. Behoben in **D7.7h** (dort wird `.mockery.yml` ohnehin angefasst): ~~Die Attrappen werden von dieser einen Prüfung ausgenommen~~ – ersetzt durch Nr. 62 (neu erzeugen statt ausnehmen); Ziel zum Zwischenhalt: `go vet` ohne Meldung. |
| 55 | **JSON-Schlüssel nach den Umbenennungen geprüft:** Alle in D7.4 umbenannten Felder, die über JSON laufen, tragen ein ausdrückliches Tag; die Schlüssel (`fragmentStatus`, `bindsAfterFragment` …) wurden in D7.4 bewusst auf beiden Seiten umgestellt. Ohne Tag sind nur `configfrag.Status` und die Parser-Ergebnisse (`HyprlandParseResult` …); sie werden nie serialisiert. Kein still geänderter Schlüssel. |
| 56 | **qmllint** (Qt 6.12, erzeugte `qmldir` je Ordner) über `shell/`: vor D7.7a und danach gleich viele Meldungen; die 17 abweichenden Zeilen unterscheiden sich nur im Temp-Pfad bzw. im umbenannten `CalendarDuxBackend.qml`. Keine neue Meldung. Die damals genannte Zahl stammte aus einem nicht eingecheckten Aufruf und gilt nicht mehr; massgebend ist Nr. 63. |

Entscheide nach D7.7b (22.11.2026):

| # | Entscheid |
|---|---|
| 57 | **Sicherungen werden nie umbenannt, gelöscht oder verändert.** `gtk-theme.dms-backup` und `icon-theme.dms-backup` werden nicht mehr auf `*.alpe-backup` umbenannt (so stand es in D7.7b2): Alpe liest den neuen Namen und, wenn es ihn nicht gibt, den alten; wo nötig, wird kopiert, nie umbenannt. Umsetzung (`shell/Common/settings/Sicherungen.js`): Die Sicherung des GTK-Themas schreibt die Shell nur – gibt es eine unter einem der beiden Namen, entsteht keine zweite. Die Sicherung des Symbolthemas verbraucht die Shell beim Zurückgeben (lesen, löschen); die Sicherung aus 1.0 wird darum genau einmal unter den neuen Namen kopiert, eine Marke `~/.local/state/alpe/sicherung-1.0-icon-theme.uebernommen` verhindert, dass sie nach dem Verbrauch der Kopie ein zweites Mal gilt. Den alten Namen (und die Marke) räumt erst «Umzug-Ende» ab (0.8 Nr. 23). Test `tests/test_sicherungen.mjs`: alte Sicherung nach jedem Zugriff unverändert vorhanden (Inhalt, Änderungszeit, Inode). **Dasselbe gilt in F1:** Beim Umschreiben alter IPC-Ziele und Befehle (7.4 Schritt 6) sind Sicherungsordner wie `~/.config/hypr/.dms-backups/` ausgenommen und werden nicht verändert. Am Mac kommt `dankdash` nur in einer solchen Sicherung vor, aktiv benutzt wird es nicht. Der Dienst legt neue Sicherungen der Hyprland-Dateien ab D7.7e unter `.alpe-backups/` an; der alte Ordner bleibt, wie er ist. **`tools/maclock.sh undo` (E4.8b, Nachtlauf vom 29.11.2026):** kopiert jede `*.vor-alpe` zurück (`cp -p`) statt sie zu verschieben – die Sicherung bleibt bytegleich liegen – und durchsucht `.alpe-backups/` und `.dms-backups/` nicht (`find … -prune`). Test `tests/test_maclock.py` (Prüfsummen aller Sicherungen vor und nach zwei `undo`, `*.vor-alpe` in den Sicherungsordnern unberührt, eigenes HOME/`XDG_RUNTIME_DIR`, Fallen). **Seit E4.8b-2 (Nr. 148 (1)):** `undo` spielt eine Datei nur zurück, wenn sie genau dem Ergebnis von `apply` aus der Sicherung gleicht (Kopie mit `shutil.copy2` statt `cp -p`, gleiche Wirkung: Rechte und Zeiten der Sicherung); sonst nennt es sie und lässt sie stehen. **`alpe restore` (E4.8d):** entpackt nie über `~/.config/alpe/design-sicherung/` und `umzug-1.1/` (6.6). **`lockscreen.sh hyprlock` (E4.8c):** legt `~/.cache/alpe/layout.vorher.json` nur an, wenn es sie noch nicht gibt (auch nicht als Verweis), und sagt sonst, dass sie bleibt (Test `tests/test_lockscreen.py`). **Seit E4.8c-2** (Nr. 149 (4)): die Sicherung liegt unter `~/.local/state/alpe/layout.vorher.json`; eine am alten Ort `~/.cache/alpe` wird beim ersten Lauf dorthin kopiert (`cp -p`, nie verschoben; abgeräumt erst mit Umzug-Ende); weicht das jetzige Layout von allen Sicherungen ab (`layout.vorher.json` und `layout.vorher-*.json`), kommt es in eine neue Datei `layout.vorher-JJJJMMTT-HHMMSS.json` (bei gleicher Sekunde mit `-N`, geschrieben mit `noclobber`); bestehende Sicherungen werden nie angefasst, auch nicht durch einen Verweis; `alpe entfernen` schützt `layout.vorher*.json`. **Seit E4.8c-3:** entsteht eine nötige Sicherung nicht (erste, mit Zeitstempel, Übernahme aus dem Cache), Abbruch mit Meldung und Rückgabewert 1, bevor das Layout überschrieben wird. **`alpe entfernen` (E4.8a):** kopiert `fastfetch/config.json*.vor-alpe` und `~/.local/bin/alpe.vorher` zurück (`cp -p` bzw. `cp -a`) statt sie zu verschieben; die Sicherungen bleiben bytegleich liegen (Test `tests/test_entfernen.py`). |
| 58 | **Fensterregeln, Rückweg:** `alpe umzug --zurueck` setzt `-- ALPE-RULE:` und die neuen Regel-IDs (`alpe-floating-windows`, `alpe-window-opaque`, `alpe_rule_N`) gezielt auf `-- DMS-RULE:` und die alten IDs zurück, damit 1.0 nach dem Rückweg auch Regeln bearbeiten kann, die nach dem Umzug geändert wurden. Mit Test in F1. **Allgemein (7.2 «Rückweg»):** Der Rückweg stellt den Zustand zum Zeitpunkt des Umzugs wieder her; was danach geändert wurde und nicht ausdrücklich zurückgesetzt wird, ist aufzuzählen (Liste in 7.7, vom Umzug am Ende von `--zurueck` ausgegeben). |
| 59 | **Ausgabedateien: Auslöser «alte Datei existiert» bestätigt** (Nr. 48). F1 stellt je Programm die Einbindung auf den neuen Namen um (Tabelle 7.6); **Links und doppeltes Schreiben fallen erst mit «Umzug-Ende» weg**, nicht schon mit F1 (bis dahin trägt der alte Name auch den Rückweg). `alpe-shell` liefert `alpe-open.desktop` selbst aus (E3, 6.1); F1 stellt `mimeapps.list` von `dms-open.desktop` auf `alpe-open.desktop` um. Ob Vencord beim Wechsel über den Link neu lädt: `offene-faelle.md`, ohne Frist. |
| 60 | **Neovim:** Die base46-Anbindung (`nvim/colors/dms.lua`, Lualine-Thema `dms`, `_DMS_SUPPORT`) bleibt unverändert und steht mit «solange die Anbindung besteht» auf der Ausnahmeliste. Keine offene Frage mehr. |
| 61 | **`shell/translations/WORKFLOW.md` entfernt.** Ersatz: ein kurzer Absatz im README des Übersetzungsordners – `de` und `en` werden nur im Repo gepflegt, einen externen Abgleich gibt es nicht mehr. |
| 62 | **`go vet` und die mockery-Attrappen** (ersetzt den Weg aus Nr. 54): Die Dateien in `internal/mocks` werden nicht von Hand geändert und nicht von der Prüfung ausgenommen, sondern mit dem aktuellen mockery neu erzeugt bzw. über `.mockery.yml` so eingestellt, dass die Meldung nicht mehr entsteht (D7.7h). Ziel bleibt `go vet ./...` ohne Meldung am Zwischenhalt. **Umgesetzt in D7.7h:** Neu erzeugen allein genügt nicht – auch mockery 3.9.1 schreibt für jede Schnittstellen-Methode einen gleichnamigen Expecter-Helfer, und `go vet` (stdmethods) meldet `MarshalJSON` mit fremder Signatur (7 Attrappen der gonetworkmanager-Schnittstellen). mockery kennt keine Einstellung, um einzelne Methoden auszulassen (nur `boilerplate-file`, `mock-build-tags`, `unroll-variadic`). Darum Konfiguration: `.mockery.yml` benutzt `template: file://.mockery/testify.templ`, eine Kopie der Vorlage «testify» aus mockery 3.9.1 (BSD-3-Clause, in NOTICE) mit einer einzigen Bedingung: kein Expecter-Helfer für `MarshalJSON`/`UnmarshalJSON`. Kein Test benutzte ihn. Alle 22 Attrappen sind damit neu erzeugt, `go vet ./...` ist ohne Meldung. |
| 63 | **qmllint wird Teil der Haltprüfung**, nicht von `tools/test.sh`: `/usr/lib/qt6/bin/qmllint` über `shell/` gegen eine eingecheckte Grundlinie. Bei jedem Halt vergleichen; neue Meldungen werden einzeln eingeordnet (behoben oder mit Begründung in die Grundlinie). Prüfregel 0.7 Nr. 6 und `CLAUDE.md` nachgeführt. **Befund bei der Umsetzung:** Das Skript `entwicklung/qmllint/qmllint-pruefung.py` (Baum aus `entwicklung/mklint.py`, Aufruf `qmllint -I <Baum>`, Meldungen ohne Zeile/Spalte/Temp-Pfad als Mehrfachmenge) zählt **4902** Meldungen. Die Liste von Nr. 56 enthielt darüber hinaus `missing-property` (683) und `incompatible-type` (15) auf eigenen Singletons (`FileBrowserMetrics`, `SettingsMetrics`, `DisplayConfigState` …) aus dem damaligen, nicht eingecheckten Aufruf – mit dem eingecheckten lassen sie sich nicht nachstellen (geprüft: `mklint.py` erkennt alle 145 Singletons). **Nachprüfung zum Zwischenhalt (22.11.2026):** Das eingecheckte Skript, unverändert vom Endstand, über `shell/` von `6305cb1` (D7.6, Temp-Worktree, `--shell`): **4902 Meldungen** über 1193 Dateien; gegenüber `grundlinie.txt` unterscheidet sich eine Zeile nur im Dateinamen (`CalendarDankBackend.qml`, seit D7.7a2 `CalendarDuxBackend.qml`). **Die Grundlinie ist 4902** (`entwicklung/qmllint/grundlinie.txt`); die frühere Zahl aus Nr. 56 fällt weg. |
| 64 | **Vorstufe D7.8a vor D7.8** (Entscheid 22.11.2026): Die Fundstellen der Namensprüfung ausserhalb der Dateien, die D7.8 entfernt (167 auf `efb3216`; 166 zum Zwischenhalt, dazu eine Zeile des Tests der Probe), werden einzeln eingeordnet (Tabelle `entwicklung/umbenennen/d7-8a-fundstellen.tsv`). **Stellen, die bei der Migration alte Namen lesen müssen, werden nicht umbenannt**, sondern gehören zur Ausnahme «Lesen alter Namen bei der Migration» (2.3.3), Frist «Umzug-Ende». Solche Bereiche stehen zwischen zwei Kommentarzeilen `alpe-namen-ausnahme: umzug-ende` (Anfang und Ende); `tools/namen-pruefen.py` wertet die Marken aus, statt dass jede Zeile in `namen-ausnahmen.txt` steht. Eine Marke ohne Gegenstück, mit unbekannter Frist oder um einen Bereich ohne Fundstelle ist selbst ein Fund; `--bereiche` listet alle Bereiche. Test in `tests/test_umbenennen.py`. **Übersetzungsschlüssel und Kopien in den Testumgebungen werden umbenannt.** |
| 65 | **`internal/version`:** `CompareVersions` bleibt (Aufrufer in `cmd/alpe-dienst` und `internal/config`, darum bleibt das Paket als gemeinsamer Ort). Der Rest der Aktualisierungsprüfung des Ursprungs ist toter Code und wird entfernt: `VersionFetcher`, `GetInstalledShellVersion`, `GetLatestShellVersion`, `GetShellVersionInfo…`, die Attrappe `internal/mocks/version` samt Eintrag in `.mockery.yml`, `internal/netfetch/release.go`. Eine eigene Aktualisierungsprüfung gegen `alpe-shell/alpe` kommt allenfalls in Phase B (`offene-faelle.md`). |
| 66 | **mockery-Vorlage `core/.mockery/` freigegeben.** Die benutzte Version **mockery v3.9.1** steht im Repo: `MOCKERY_VERSION` in `core/Makefile`, Ziel `make -C core mocks` (bricht bei einer anderen Version ab), `CLAUDE.md`. |
| 67 | **User-Agent mit der echten Version**, Form `Alpe/1.1.0 (+https://github.com/alpe-shell/alpe)`: Die Nummer kommt aus derselben Quelle wie `Brand.version` (`shell/Common/Brand.qml`, vom Makefile beim Bau eingesetzt), auf drei Stellen ergänzt. Gilt für alle eigenen Abrufe des Dienstes (Liedtexte, Wetter, `netfetch`); ein Bau ohne Makefile meldet `Alpe/dev`. Kein fest eingetragenes `Alpe/1` mehr. |
| 68 | **D-Bus-Objektpfade `/io/github/alpe_shell/Alpe/…` freigegeben** (D7.7g). **Layer-Namensräume des Dienstes:** `alpe-colorpicker` und `alpe-screenshot` waren freigegeben, mit der Auflage zu prüfen, ob die Layer-Regeln der eingebetteten Hyprland-Vorlagen alle Alpe-Layer erfassen. **Befund:** nein. Die Vorlage `hyprland.lua` schaltet Animationen für `^(quickshell)$` und `^alpe:.*` ab; die beiden Flächen des Dienstes (Pipette, Bildschirmfoto-Auswahl) trugen einen Bindestrich und fielen durch – ebenso die Regel der Oberfläche `^alpe:.*$` (xray). **Im Ursprung war es gleich:** Oberfläche `dms:<name>`, Dienst `dms-colorpicker`/`dms-screenshot`, Regel `^dms:.*`; die Lücke ist geerbt, nicht in D7 entstanden. **Vereinheitlicht:** ein Schema `alpe:<name>` für alle Layer, der Dienst benutzt `alpe:colorpicker` und `alpe:screenshot`. Test: kein Layer-Namensraum in `shell/` und `core/` ausserhalb des Schemas, die Regel der Vorlage erfasst alle. F1 (7.4 Schritt 6) schreibt eigene Regeln auf die neuen Namen um. |
| 69 | **Fremde Plugins: zwei Ordner.** Die angepassten Fassungen kommen nach `~/.config/alpe/plugins`; die Kopien unter `~/.config/dms/plugins` bleiben für 1.0 unverändert, weil auf beiden Rechnern noch 1.0 läuft. `docs/plugins-anpassen.md` führt das getrennt für PC (hueManager, sathiAi) und Mac (hueManager, calculator), fish-tauglich. **Für F1:** Der Umzug kopiert keine unangepassten Fremd-Plugins über vorhandene Fassungen unter `~/.config/alpe/plugins` und meldet unbekannte Plugins, die ohne Anpassung unter 1.1 nicht laden (7.2). |
| 70 | **Ladeprüfung in zwei Varianten** (Entscheide zum Halt nach D7, 22.11.2026): **«gesperrt»** wie bisher (das ausgelieferte Design sperrt beim Start, `lockAtStartup`) und **«offen»** ohne `lockAtStartup` und mit sichtbarer Material-Vorlage (kein Bild, keine Farbe als Hintergrund; `--offen`). Beide gehören ab jetzt zu jedem Halt, unter KWin und Hyprland, je mit eigener Grundlinie (`grundlinie-<compositor>.txt`, `grundlinie-<compositor>-offen.txt`). |
| 71 | **Bild beim Halt:** `alpe-dienst screenshot full` im verschachtelten Hyprland der Variante «offen» ist der feste Weg (`--bild DATEI`); grim wird nicht installiert und nicht mehr gesucht. Das Bild wird angesehen und dem Maintainer beschrieben. **Ergänzt am 25.11.2026 (Entscheid des Maintainers): Pflicht bei jedem Halt sind vier Haltbilder** – `halt-hyprland-offen.png` (`hyprland --offen --bild`), `halt-hyprland-gesperrt.png` (`hyprland --bild-sperre`, Sperre der Shell), `halt-kwin-offen.png` (`kwin --offen --bild`) und `halt-kwin-gesperrt-schreibtisch.png` (`kwin --bild-schreibtisch`, Nr. 112: Schreibtisch im ausgelieferten Design, nicht die Sperre). Jedes wird angesehen und beschrieben. Die zwei KWin-Bilder entstehen über `kwinbild.py` und gelten, solange Weg A besteht (Nr. 103) (Folgerung, nicht Teil des Entscheids: fällt Weg A, ist neu zu entscheiden). Festgeschrieben in `CLAUDE.md`. |
| 72 | **Commits:** Vor jedem Commit `git diff --cached --name-status` gegen die beabsichtigte Liste prüfen und nur mit ausdrücklich genannten Pfaden committen (`git commit -- PFAD…`), nie den ganzen Index. **Bei einem Merge** (git lässt dort `commit -- PFAD…` nicht zu; Entscheid vom 28.11.2026, Nr. 147 (1)): `git merge --no-commit`, dann `git diff --cached --name-status` gegen die Liste der Gegenseite, dann `git commit -F`; Beleg `git show -m --first-parent --name-status`. `tools/test.sh` läuft immer **auf dem Commit selbst in einem Temp-Worktree**, nicht auf einem baumgleichen Vorgänger und nicht auf dem Arbeitsbaum. Nachgeprüft so: `a364d81`, `46941e1` (Ergebnis im «Stand»). |
| 73 | **WirePlumber:** F1 benennt `~/.config/wireplumber/wireplumber.conf.d/51-dms-audio-aliases.conf` in `51-alpe-audio-aliases.conf` um; danach schreibt `AudioService` nur noch den neuen Namen. Der Rückweg benennt zurück. **Es existieren nie beide Dateien gleichzeitig** (WirePlumber läse beide). Bis F1 schreibt die Shell den alten Namen (Ausnahmeliste, Frist F1); F1 stellt `AudioService.qml` im selben Schritt um (7.2, 7.6). |
| 74 | **Übersetzungsskripte des Ursprungs:** Skripte für den Abgleich mit dem Ursprung oder POEditor werden entfernt. Das Skript, das die Texte aus `qsTr()`/`I18n.tr()` herauszieht, damit `de.json` und `en.json` vollständig bleiben, wird angepasst und behalten. Einordnung je Skript im «Stand». |
| 75 | **Layer der Pipette:** Die Fläche des Dienstes heisst `alpe:eyedropper` statt `alpe:colorpicker` (Nr. 68), damit sie sich klar vom Modal `alpe:color-picker` unterscheidet. Mit Test. F1 schreibt Layer-Regeln mit `dms-colorpicker` auf `alpe:eyedropper` um (7.4 Schritt 6). |
| 76 | **Sporadische Meldungen** (Entscheid 22.11.2026, nach der Messung zu `Cannot find member data`): Eine Grundlinie der Ladeprüfung kann eine Meldung als sporadisch kennzeichnen, mit der beobachteten Häufigkeit (`SPORADISCH k/n: <Meldung>`; `--grundlinie` schreibt die Marke selbst, wenn eine Meldung nicht in jedem Lauf vorkommt). Eine sporadische Meldung darf auftreten oder fehlen; sie zählt weder als neu noch als weg. **Eine neue Meldung, die nicht in jedem Lauf auftritt, wird vor dem Einordnen mehrfach gegen den Stand vor der Änderung gegengemessen** – wenige Läufe allein beweisen bei einer niedrigen Rate weder Herkunft noch Behebung; ein `git bisect` setzt eine Meldung voraus, die auf dem schlechten Stand verlässlich erscheint. Prüfregel 0.7 Nr. 6 und `CLAUDE.md` nachgeführt. |
| 77 | **Variante «offen» = ausgeliefertes Design plus Abdeckungs-Zusätze** (Entscheid 22.11.2026): Im Temp-HOME der Variante «offen» werden zusätzlich eingeschaltet: die Arbeitsflächen-Anzeige (`workspaceSwitcher`) und der Starter-Knopf (`launcherButton`) im Logo-Modus `"alpe"` – beide sind im ausgelieferten Design aus. So berühren Lauf und Bild die Anbindung an den Compositor und das Alpe-Zeichen. **Das Testprofil «offen» ist damit nicht das ausgelieferte Design**; dieses prüft die Variante «gesperrt». **Hyprland-IPC:** Ein Lauf unter Hyprland gilt nur, wenn Signatur und beide Sockets bei der Shell ankommen (`umgebung.log`) und die Shell kein `ServerNotFoundError` meldet; `$ALPE_LP_TMP` darf höchstens 19 Zeichen lang sein (`/tmp/claude-1000` geht), sonst bricht der Lauf ab. Prüfregel 0.7 Nr. 6 und `CLAUDE.md` nachgeführt. |
| 78 | **Design ohne Zustand, bestätigt** (Entscheid 22.11.2026 zu den Rückfragen aus `21f6ff2`): `dockPins` ist aus dem ausgelieferten Design **entfernt, nicht geleert** (ein leeres Dock im Design überschriebe beim Einspielen die Anheftungen des Nutzers). `WindowClasses` des Unschärfe-Effekts ist **ganz entfernt**. `recentColors` kommt aus `design/kde/session.json` heraus. |
| 79 | **Export der Session über eine feste Liste** (Entscheid 22.11.2026): `tools/design.py` übernimmt aus `session.json` nur Schlüssel, die zur Gestaltung gehören (etwa Material-Vorlage und Form), statt einzelne Zustandswerte herauszufiltern. Jeder Schlüssel der Session ist im Code als Gestaltung oder Zustand eingeordnet; ein Test verlangt die Einordnung für jeden Schlüssel aus `SessionSpec.js` und `SharedSessionSpec.js`. Die Liste steht in 7.8. Eigener Commit. |
| 80 | **Dienst hängt am Systembus – Reihenfolge der Behebung** (Entscheid 22.11.2026): (1) zuerst die Prüfumgebung, (2) dann der Dienst, (3) die Grundlinien der Ladeprüfung erst messen, wenn beides committet ist. |
| 81 | **Prüfumgebung** (eigener Commit): Die Richtlinie des Ersatz-Systembusses der Ladeprüfung wird so ergänzt, dass er antwortet. **Jeder Lauf prüft, dass die Oberfläche `Connected` meldet; fehlt die Meldung, gilt der Lauf als gescheitert und liefert nichts für die Grundlinie** (wie beim fehlenden Hyprland-IPC, Nr. 77). Prüfregel 0.7 Nr. 6 und `CLAUDE.md` nachgeführt. |
| 82 | **Dienst: Zeitgrenze für alle Verbindungen zum Systembus**, nicht nur für Gamma. Zuerst ein kurzer Plan unter `docs/plan/` (`dienst-systembus.md`), Umsetzung erst nach Freigabe. Als erster Vorschlag zu prüfen: eine einzige, vom Dienst selbst aufgebaute Systembus-Verbindung mit Zeitgrenze über einen Context (godbus v5), an alle Manager weitergereicht, kein Aufruf von `dbus.SystemBus()` mehr; bei Scheitern gelten die betroffenen Manager als nicht verfügbar (eine Meldung, erneute Versuche im Hintergrund mit wachsendem Abstand); der Wayland-Teil von Gamma bleibt synchron, nur die Überwachung des Ruhezustands wird nach dem Start der Schnittstelle nebenher eingerichtet; Grundsatz: keine Sperre über einen Bus- oder Netzaufruf hinweg. Ob der Wayland-Teil bei einem stummen Compositor hängen kann, ist nicht belegt und bleibt ein offener Fall ohne Umbau. Grundlinien, Vorschlagsdatei der Übersetzungen und der Rest des Halts kommen nach der Behebung. |
| 83 | **Einspielen filtert die Session wie der Export** (Entscheid 22.11.2026, ergänzt Nr. 79): `tools/design.py` wendet die feste Liste `SESSION_GESTALTUNG` auch beim Einspielen an. Zustandswerte aus einem Design (etwa Anheftungen aus älteren Designs) werden nicht übernommen. Mit Test. Eigener Commit, **nach der Behebung im Dienst**; danach die Neumessung der Grundlinien wie geplant (Nr. 80). |
| 84 | **Plan `docs/plan/dienst-systembus.md` freigegeben wie vorgeschlagen** (22.11.2026): NetworkManager-Backend erst, wenn die Verbindung steht, kein Patch von `gonetworkmanager`; 3 s für den Aufbau, erneute Versuche ab 2 s verdoppelnd bis 60 s, ohne Ende; Abriss der Verbindung im Betrieb bleibt draussen (offener Fall). **Gegenprobe mit stummem Systembus** in der Ladeprüfung (Schalter `ALPE_LP_STUMMER_BUS=1`): läuft einmal nach der Behebung unter beiden Compositors, **danach nur bei Bedarf, nicht bei jedem Halt** (Prüfregel 0.7 Nr. 6 nachgeführt). Reihenfolge: Behebung im Dienst, Commit zum Einspielen (Nr. 83), Neumessung der Grundlinien. |
| 85 | **Gegenprobe mit stummem Systembus bei jedem Halt** (Entscheid 22.11.2026, ersetzt in Nr. 84 «danach nur bei Bedarf, nicht bei jedem Halt»): Sie läuft bei jedem Halt einmal mit, unter einem Compositor. Grund: Der Go-Test prüft nur die Bausteine; eine Rückkehr des Fehlers in der Startreihenfolge des Dienstes bliebe sonst unbemerkt. Prüfregel 0.7 Nr. 6 und `CLAUDE.md` nachgeführt. **Für G1 vermerkt:** `CHANGELOG.md`, Abschnitt 1.1, Eintrag zur Behebung «Dienst hing bei stummem Systembus, Oberfläche verband sich nie». |
| 86 | **6.7 vollständig entschieden** (22./23.11.2026, Vorlage `docs/plan/sperrbildschirm-dateien.md`). **Frage 1: Variante A** – das Systempaket des KDE-Sperrbildschirms (`/usr/share/plasma/shells/org.alpe.desktop`) bleibt unverändert, Eigenes steht in `kscreenlockerrc`, unter `~/.local/share/plasma/shells` liegt nichts mehr von Alpe. **Frage 2:** Eine vorhandene eigene `~/.config/alpe/hyprlock.conf` wird einmal übernommen (wenn `Layout` leer ist), danach nicht mehr gelesen; Umsetzung in F1. **Frage 3:** `layout.js` sofort aus der neutralen Vorlage – mit `56fcedd` erledigt und nachträglich bestätigt; die Prüfung auf persönliche Werte gilt für das ganze Repo (Nr. 88). **Frage 4:** Die Version in `metadata.json` des Sperrpakets wird beim Paketbau aus derselben Quelle wie `Brand.version` gesetzt; Umsetzung mit E1. **Umgesetzt am 25.11.2026 (E1):** `make sperrpaket` (Teil von `make build`) setzt das Paket unter `build/plasma/org.alpe.desktop` zusammen – `lockscreen/org.alpe.desktop`, dazu `HyprlockView.qml`, `layout.js` und der ganze Ordner `fonts` aus `shell/Modules/Lock/Alpe` – und schreibt die Version aus `Brand.qml` in `metadata.json` (die Datei im Repository bleibt, wie sie ist); `make install` legt es nach `/usr/share/plasma/shells/org.alpe.desktop`. Prüfung in `tests/test_version.py`. Das `OFL.txt` aus der Shell ersetzt dabei das gleichlautende des Pakets (nur andere Zeilenenden). |
| 87 | **Geschichte wird nicht umgeschrieben** (23.11.2026): weder `phase-a` noch `main` noch `v1.0`. Die persönlichen Pfade, die dort stehen (`layout.js` ab `bfc7243` auf `phase-a`; `shell/0001-Alpe-1.0-Zugerberg.patch` und fünf weitere Dateien in `v1.0`/`main`), bleiben in der Geschichte; **Behebung nur nach vorne.** |
| 88 | **Prüfung auf persönliche Werte im ganzen Repo** (22./23.11.2026): `tests/test_werte.py` durchsucht über `tools/werte-pruefen.py` alle versionierten Textdateien nach Pfaden in ein Home-Verzeichnis, Benutzer- und Rechnernamen, IP- und MAC-Adressen und Gerätekennungen. Ausnahmen in `tools/werte-ausnahmen.txt`, aufgebaut wie `tools/namen-ausnahmen.txt`: je Datei, Art und **erwartetem Wert**, dauerhafte mit Begründung, vorübergehende mit Frist; ein neuer Fund in derselben Datei schlägt an, eine Ausnahme ohne Fund gilt als überholt. |
| 89 | **Dock ohne angeheftete Programme: Frist vor E1** statt vor G1 (22.11.2026), weil es das Erste ist, was ein neuer Nutzer sieht. Ursachen untersucht am 23.11.2026 (`offene-faelle.md`, «Ladeprüfung»); über die Behebung entscheidet der Maintainer. |

Entscheide nach dem Halt zur Werteprüfung (23.11.2026):

| # | Entscheid |
|---|---|
| 90 | **«Geschichte nicht umschreiben» (Nr. 87) betrifft nur Veröffentlichtes.** Lokale Commits, die nach `origin/phase-a` liegen, dürfen zusammengelegt werden. So geschehen mit den beiden roten Commits: Sicherung als lokaler Zweig `sicherung/vor-zusammenlegen`, Zusammenlegen nicht-interaktiv (fixup über `GIT_SEQUENCE_EDITOR`), Endstand byte-gleich, `tools/test.sh` auf jedem neuen Commit im Temp-Worktree (Hashes im «Stand»). |
| 91 | **Symbolthema kora bleibt** das Symbolthema der mitgelieferten Designs und wird **als Abhängigkeit mitgeliefert, nicht ins Paket `alpe-shell` gelegt**. Arch: `depends` auf `kora-icon-theme` (AUR). Fedora: `kora-icon-theme` wird im eigenen COPR mitgebaut, `alpe-shell` verlangt es mit `Requires`. `get.sh` (F2) installiert kora auf beiden Systemen mit. Lizenz von kora: GPL-3.0, als getrenntes Paket verträglich mit MIT. Umsetzung in E3/E4 (6.2, 6.3, 6.4, Tabelle in 10). Befunde zur Systemfassung 2.0.6 im «Stand». |
| 92 | **Papierkorb im Dock: kein eigenes Symbol.** Mit kora als Abhängigkeit kommt der Papierkorb aus kora (belegt mit der Ladeprüfung «offen» unter Hyprland, leer und voll, «Stand»). Der Befund zu Adwaita 51 unter Qt 6.12 betrifft nur Nutzer, die selbst auf Adwaita umstellen (`offene-faelle.md`, ohne Frist, vor G1 neu beurteilen). |
| 93 | **Dock ohne Anheftungen: so lassen für 1.1.** Das ausgelieferte Design heftet nichts an; ein neuer Nutzer sieht das kleine Dock nur mit dem Papierkorb. Die Sichtbarkeit der Dock-Fläche wird **beim Mac-Test auf anderem Hintergrund neu beurteilt**. Der Fall mit Frist vor E1 (Nr. 89) ist damit geschlossen. |
| 94 | **Ausgaben von Prüfungen nicht durch eine Pipe kürzen** (`tail`, `head`, `grep`), ohne `pipefail` zu setzen; bevorzugt Ausgabe in eine Datei, Rückgabewert des Prüfbefehls selbst auswerten, danach den Schluss lesen (`CLAUDE.md`). **Neue eigene Testdaten** verwenden MAC-Adressen aus `00:00:5E:00:53:00/24` und IP-Adressen aus `192.0.2.0/24`, `198.51.100.0/24` oder `203.0.113.0/24`; die Werteprüfung nimmt genau diese Bereiche aus (`CLAUDE.md`, `docs/technik.md`). Die beiden MAC-Adressen mit Frist Phase B sind ersetzt, ihre Ausnahmen gestrichen. **Überholte Ausnahmen:** Eine Ausnahme gilt nur als überholt, wenn ihre Art in diesem Lauf gesucht wurde; für Benutzer- und Rechnernamen zusätzlich nur, wenn der gesuchte Name im Repository vorkommt. |
| 95 | **Bilder unter `design/kde/bilder`** (`jagged-peaks-wolkenzug.mp4`, `wallpaper.jpg`, `wall.png`): stammen vom Maintainer, teils mit KI-Werkzeugen erstellt, **Lizenz CC0 1.0** für alle drei. Abschnitt in `NOTICE` mit derselben Urheberangabe wie in `LICENSE` (Angabe des Maintainers vom 23.11.2026). Weitere Bilder, Videos und Klänge ohne Herkunftsangabe in `NOTICE` stehen als Liste in `offene-faelle.md` («Medien ohne Herkunftsangabe»); **nichts davon wird ohne Angabe des Maintainers eingetragen.** |

Nach dem Mac-Test vom 23.11.2026 (Auftrag des Maintainers vom 24.11.2026; Ergebnis und Zwischenfall in
`offene-faelle.md`, «Mac-Test»):

| # | Entscheid / Befund |
|---|---|
| 96 | **`lua` ist keine Abhängigkeit, `wireplumber` ist eine.** Weder Shell noch Dienst rufen das Programm `lua` auf (gesucht in `shell/`, `core/`, `plugins/`, `tools/`); `shell/scripts/bluez-card-profile.lua` startet `BluetoothService.qml` mit **`wpexec`** (Lua-Laufzeit von WirePlumber; unter Arch im Paket `wireplumber`, unter Fedora vor E3 mit `rpm -qf /usr/bin/wpexec` bestätigen). `lua` braucht nur `shell/tests/bluez-codec.test.mjs`; der Test überspringt sich ohne `lua` mit Begründung. **Ohne `wpexec`:** Die Codec-Auswahl meldet «Codec switching is unavailable. WirePlumber wpexec was not found.», der Rest von Bluetooth läuft. **E2/E3:** `wireplumber` in `depends` bzw. `Requires` (6.2, 6.3); `lua` nicht. **Bestätigt am 24.11.2026: `wireplumber` bleibt harte Abhängigkeit** (nicht `optdepends`/`Recommends`). Begründung: (1) `shell/Services/AudioService.qml` startet WirePlumber nach dem Schreiben der Alias-Datei selbst neu – `writeWireplumberConfig()` ruft `reloadWireplumberConfig()`, mit systemd `systemctl --user restart wireplumber`; die Shell setzt den Sitzungsverwalter also voraus, sobald jemand einem Audiogerät einen eigenen Namen gibt. (2) **Der Betrieb ohne WirePlumber ist nicht belegt:** Lautstärke und Geräteauswahl laufen über PipeWire, das einen Sitzungsverwalter braucht, und auf beiden Zielrechnern ist das WirePlumber; ob ein Rechner mit einem anderen Sitzungsverwalter brauchbar wäre, hat niemand geprüft. Dass F1 WirePlumber nicht voraussetzt (die Alias-Datei wird nur umbenannt, wenn es sie gibt, 7.2 Schritt 4), ändert daran nichts. Offen für E: der Zweig ohne systemd in derselben Funktion ruft `pkill -x wireplumber` (`offene-faelle.md`, «Aufgabe für E: `pkill -x wireplumber` …»; heute nicht geändert). |
| 97 | **Quickshell: Mindestversion bleibt 0.3.2; die Pragmas `RenderControl` und `DiskCache` kennt keine veröffentlichte Fassung.** Belege: (1) Das Programm `quickshell` 0.3.2 von Arch enthält die Pragma-Namen `UseQApplication`, `NativeTextRendering`, `IgnoreSystemSettings`, `RespectSystemStyle`, `DropExpensiveFonts`, `IconTheme`, `AppId`, `ShellId`, `DataDir`, `StateDir`, `CacheDir`, `Env`, `DefaultEnv` – die beiden nicht; die Warnung «Unrecognized pragma» stand darum bis zum 24.11.2026 auch am PC in allen vier Grundlinien der Ladeprüfung. (2) `src/launch/launch.cpp` auf `master` des Ursprungs (Spiegel `quickshell-mirror/quickshell`, gelesen am 24.11.2026) kennt dieselbe Liste, die Änderungsprotokolle bis `v0.3.2` und `next.md` nennen die beiden nicht. (3) Die beiden Zeilen stammen aus `shell.qml` der Dux Modular Shell (`a21d715`); welcher Bau von Quickshell sie versteht, ist **nicht belegt**. **Was ohne sie fehlt:** nichts Nachweisbares – auf beiden Rechnern lief Alpe nie mit einem Quickshell, das sie kennt. **Untergrenze 0.3.0** aus dem Protokoll des Ursprungs: «Unrecognized pragmas are no longer a hard error» – mit einer älteren Fassung lädt `shell.qml` gar nicht. **E2/E3:** `quickshell >= 0.3.2` (wie 6.2/6.3, getestet an PC und Mac). ~~Offen für den Maintainer: die zwei Zeilen stehen lassen (kosten zwei Warnungen) oder entfernen.~~ **Entscheid des Maintainers vom 24.11.2026: entfernt.** Die Zeilen `//@ pragma RenderControl` und `//@ pragma DiskCache` stammen aus `shell.qml` der Dux Modular Shell und werden von keinem verfügbaren Quickshell-Bau verstanden (belegt für das Arch-Paket 0.3.2 am PC und für `master` des Ursprungs, Belege 1 und 2; für das COPR-Paket 0.3.2 am Mac aus der gleichen Version gefolgert, nicht gemessen; ob es je einen Bau gab, der sie verstand, bleibt nach Beleg 3 offen); sie bewirkten nur die zwei Warnungen «Unrecognized pragma». `shell/shell.qml` trägt sie nicht mehr. **Die vier Grundlinien der Ladeprüfung sind um genau diese zwei Warnungen bereinigt, von Hand und sonst unverändert** – die einzige Stelle, an der Grundlinien in dieser Runde geändert wurden; neu gemessen wurden sie dafür nicht. Neue Zahlen der Einträge: KWin «gesperrt» 37, KWin «offen» 36, Hyprland «gesperrt» 39 (davon 2 sporadisch), Hyprland «offen» 38 (davon 1 sporadisch). Sollte ein künftiges Quickshell die beiden Pragmas einführen, ist neu zu entscheiden. |
| 98 | **«qt.svg: Invalid path data; path truncated» stammt nicht aus dem Repository.** Alle 23 SVG-Dateien des Repos laden unter QtSvg ohne Meldung (`tests/test_svg.py`); die fremden Plugins am PC enthalten keine SVG-Dateien; kora 2.0.6 am PC (45 975 Dateien) zeigt die Meldung nicht, **breeze am PC bei 7 Dateien** (`devices/64/camera-photo.svg`, `camera-web.svg`, `computer-laptop.svg`, `cups.svg`, `input-tablet.svg`, `input-touchpad.svg`, `preferences/32/preferences-desktop-touchpad.svg`; weitere Namen sind Links darauf). Am Mac ist breeze nicht installiert, kora dort ist ein jüngerer Git-Stand – welche Dateien es dort sind, zeigt `python3 entwicklung/svgpruefung/svg-pruefen.py --nur "Invalid path data" /usr/share/icons/kora` (braucht PySide6). Nichts zu beheben, da keine eigenen Dateien. |
| 99 | **kora unter Fedora: eigenes COPR baut `kora-icon-theme` für fc45 auf aarch64 und x86_64** (E3; die Chroots in 6.3 entsprechend, Asahi Remix 45). **Zwei COPRs mit demselben Paketnamen** (am Mac: `hazel-bunny/ricing`, 2.0.6-1.20260824git7a75842.fc43): dnf wählt zuerst nach `priority` des Repos (kleinster Wert gewinnt, Vorgabe 99, «possibly despite being … a lower version»), **bei gleicher Priorität gewinnt die höhere Version** (Epoch, Version, Release); **`cost` (Vorgabe 1000) entscheidet nur zwischen Repos, die dasselbe Paket in derselben Version anbieten** – also darüber, aus welchem Repo geladen wird, nicht darüber, welche Fassung gewinnt (berichtigt am 24.11.2026 nach dem Entscheid des Maintainers; vorher stand hier «bei Gleichstand nach `cost`, sonst die höchste Version»). **Worauf sich das stützt:** Für `priority` ist das dnf- und dnf5-Handbuch (`conf_ref`, `dnf5.conf`) die Quelle. Zu `cost` sagt das Handbuch wörtlich nur «This value is compared when the priorities of two repositories are the same. The repository with the lowest cost is picked.» – von «nur bei gleicher Version» steht dort nichts; die alte Lesart folgte diesem Wortlaut. Die Berichtigung folgt dem Entscheid des Maintainers und ist in der Sache gestützt durch libsolv (`src/policy.c`: `prune_to_best_version()` vergleicht zuerst Epoch, Version und Release; die Nachrangigkeit des Repos dient dort nur als Reihenfolge unter gleichen Fassungen). Für dnf5 ist auch der Schritt dazwischen an der Quelle gelesen (von der Gegenprüfung am 24.11.2026, nicht von der Hauptsitzung): `libdnf5/repo/repo.cpp` setzt `set_subpriority(-cost)`, kleineres `cost` ergibt also die höhere Nachrangigkeit, und die wirkt in libsolv erst nach dem Vergleich der Fassung. **Nicht nachgeschlagen:** dieselbe Abbildung in dnf 4 (libdnf), welche dnf-Fassung am Mac läuft, und das Verhalten in der Praxis; ob COPR-Repodateien `priority` setzen, ist ebenfalls nicht belegt (am Mac mit `dnf repolist -v` oder einem Blick in die Repodateien zu klären). Folge: Bei gleicher Priorität bleibt am Mac das fremde Paket installiert, weil sein Release `1.20260824git…` höher zählt als `1.fc45`. **Die Spec berücksichtigt das so:** `alpe-shell` verlangt nur `Requires: kora-icon-theme` ohne Version, Release oder Herkunft und verlässt sich nur auf `/usr/share/icons/kora/index.theme`; keine `Epoch`, kein `Obsoletes`, keine eigene `priority` in der Repodatei (träfe auch `quickshell`). `alpe doctor` nennt die Herkunft des installierten kora als Hinweis. |
| 100 | **`~/.config/alpe` gibt es bei Nutzern von 1.0 schon vor dem Umzug** (Liste abgeschalteter Dienst-Teile `aus`, `core/internal/server/alpe_off.go`; Marken, `hyprlock.conf`; am Mac dazu die angepassten Plugins). **Beleg, soweit heute möglich:** `tools/umzug.py` und `alpe start` gibt es noch nicht; der Plan hängt beide Entscheide an `settings.json` (6.6: «fehlt `~/.config/alpe/settings.json` und gibt es `~/.config/dms/settings.json`»; 7.2 Schritt 4 kopiert dateiweise, ohne zu überschreiben; die Erkundung in 0.3 nennt den Ordner als schon vorhanden). Im heutigen Code entscheidet nichts am blossen Vorhandensein des Ordners (gesucht in `tools/`, `get.sh`, `install.sh`, `bootstrap.sh`, `core/`, `shell/Common`). **Auflage für F1 und E4:** Kein Zweig fragt, ob der Ordner existiert; der Test von F1 stellt ein `~/.config/alpe` mit `aus`, `plugins/` und `hyprlock.conf`, aber ohne `settings.json` nach und verlangt den vollen Umzug. |
| 101 | **Den laufenden Baum nie in Teilschritten verändern.** Am Mac läuft 1.0 aus `~/dux-shell/quickshell`; Quickshell lädt geänderte Dateien des laufenden Baums sofort neu (beim Zwischenfall vom 23.11.2026: «Config reload failed»). **F1 und E4:** Umzug und Aktualisierung schreiben den neuen Stand zuerst vollständig an einen anderen Ort und schalten dann um (umbenennen bzw. Dienst neu starten) – oder stoppen die Shell vorher. Kein `git pull`, `sed`, `cp` oder `rsync` in einen Baum, aus dem gerade eine Shell läuft; das gilt auch für `alpe update` im Entwicklungsmodus (6.6). |
| 102 | **Alte Adresse `alpemessi/alpe`:** Im Repository steht sie nur noch in 0.2 dieses Plans als Beschreibung des damaligen Stands; `get.sh`, `Brand.qml`, README, Werkzeuge, Go-Modulpfad und User-Agent zeigen auf `alpe-shell/alpe`, ebenso `origin` dieses Klons. Nichts umzustellen. (Der Name `alpemessi` als Urheber in `LICENSE`, `NOTICE` und den `plugin.json` ist keine Adresse und bleibt.) |
| 103 | **Bild unter KWin: Weg A umgesetzt, befristet.** `entwicklung/ladepruefung/kwinbild.py` holt das Bild über `org.kde.KWin.ScreenShot2` der Test-Instanz. **Abweichung von Nr. 71 nur für KWin und nur, bis Weg B (KWin-Backend im Dienst) nach G1 entschieden ist.** Schutz: Abbruch ohne Aufnahme, wenn `DBUS_SESSION_BUS_ADDRESS` im Lauf fehlt, keine eindeutige Unix-Adresse ist, der Adresse der Sitzung des Maintainers oder `/run/user/<uid>/bus` gleicht oder wenn der Prozess hinter `org.kde.KWin` an diesem Bus nicht im Scope des Laufs läuft (`/proc/<pid>/cgroup`). Neu `--bild-sperre` für ein Bild der Variante «gesperrt» (seit dem Nachtlauf vom 24.11.2026 nur unter Hyprland; unter KWin bricht der Aufruf mit einer Meldung ab, statt den Schreibtisch zu liefern – dort sperrt KDE, nicht die Shell). **Die Aussage «KWin 6.8.3 prüft an ScreenShot2 keine Berechtigung» ist belegt (berichtigt am 24.11.2026, vorher «unbelegt»):** Bis 6.7 prüfte das Screenshot-Plugin den Aufrufer über die Desktop-Datei (`X-KDE-DBUS-Restricted-Interfaces`, `checkPermissions()` in `src/plugins/screenshot/screenshotdbusinterface2.cpp`, Fehler `org.kde.KWin.ScreenShot2.Error.NoAuthorized`); der KWin-Commit `0ea31ae72eb052cb9c9cc508318fc3f0f329ed53` («plugins/screenshot: Drop X-KDE-DBUS-Restricted-Interfaces») entfernt die Prüfung, er ist in `v6.7.90` und `v6.8.0` enthalten, in `v6.7.6` nicht. Stelle im Tag `v6.8.0`: dieselbe Datei, `ScreenShotDBusInterface2::CaptureWorkspace` ab Zeile 415 – die PID des Aufrufers (`determineCallerPid()`, Zeile 417) dient nur noch `pidToHide` (Zeile 426), `checkPermissions` wird nirgends mehr aufgerufen, die Fehlernamen (Zeilen 147–158) enthalten kein `NoAuthorized`. Gelesen aus einem Klon von `invent.kde.org/plasma/kwin` mit `git show <Tag>:<Pfad>`; die Nummer des Merge-Requests ist nicht selbst nachgeschlagen und steht darum nicht hier. **`KWIN_SCREENSHOT_NO_PERMISSION_CHECKS` wird nicht gesetzt:** Auf dem einzigen unterstützten KWin (6.8) gibt es die Variable im Quelltext nicht mehr, sie wäre wirkungslos und täuschte einen Schalter vor (`tests/test_ladepruefung.py` prüft, dass weder `kwinbild.py` noch `ladepruefung.py` sie setzen). **Folge: Die Abbruchbedingungen von `kwinbild.py` sind die einzige Schranke zwischen der Ladeprüfung und der Sitzung des Maintainers** – KWin selbst hält seit 6.8 keinen Aufrufer am Session-Bus mehr ab. Bedingungen und Test je Bedingung (alle durch `main()` selbst, nur `busctl` als Attrappe und `/proc` als Temp-Ordner): (1) Busadresse fehlt oder ist nicht eindeutig; (2) Busadresse gleich der Sitzung des Maintainers oder `/run/user/<uid>/bus` – `busctl` wird gar nicht aufgerufen; (3) an diesem Bus gibt es kein `org.kde.KWin`; (4) KWin an diesem Bus läuft nicht im Scope des Laufs; (5) neu: KWin meldet `NoAuthorized` (ein KWin bis 6.7) – Abbruch mit klarer Meldung statt Umgehung; erkannt am Fehlernamen und am Fehlertext, weil `busctl` nur den Text ausgibt. In (3) und (4) wird `CaptureWorkspace` nachweislich nicht aufgerufen; eine Gegenprobe (KWin im Scope, Aufnahme erlaubt) schreibt ein Bild. Die Ladeprüfung wertet jeden dieser Abbrüche als ungültigen Lauf. |
| 104 | **Ausgeliefertes Design ohne matugen-Vorlagen für Firefox, Neovim, Zen und Zed.** `design.py export` schreibt die vier immer aus (`SETTINGS_NUR_NEU`), auch wenn der Exportierende sie eingeschaltet hat; `apply` spielt sie nur ein, wenn es noch keine Einstellungen gibt. Bestehende Einstellungen bleiben, auch wenn der Schlüssel fehlt (die Shell schreibt Vorgabewerte nicht aus; Vorgabe für Firefox, Zen und Zed ist «an»). |
| 105 | **`breeze-icons` als Abhängigkeit** (kora erbt davon): Arch `depends=(… breeze-icons hicolor-icon-theme)` (E2), Fedora `Requires: breeze-icon-theme` (E3; Name am Mac bestätigt: 6.32.0-1.fc45, dort nicht installiert). **F2:** `get.sh` baut auf dem Weg ohne AUR-Helfer `kora-icon-theme` **vor** `alpe-shell`, weil `pacman` und `makepkg -s` keine AUR-Abhängigkeiten auflösen; ist ein AUR-Helfer da (`paru`, `yay`), übernimmt er beides. |
| 106 | **Standbild der Sperre ohne `ffmpeg` – Einschätzung, nicht umgesetzt.** Heute erzeugt `VideoWallpaperService.qml` das Standbild beim ersten Bedarf mit `ffmpeg` nach `<Cache>/…/<md5 des Videopfads>.jpg`; ohne `ffmpeg` gibt es weder Standbild noch Farben aus dem Video. Mitliefern geht, **besser als fertige Datei im Repository als beim Paketbau**: (a) Bild einmal mit demselben `ffmpeg`-Aufruf erzeugen und neben das Video legen (`design/kde/bilder/jagged-peaks-wolkenzug.jpg`, unter 1 MB, eigene Ableitung des eigenen Videos, CC0 wie in Nr. 95); (b) der Dienst der Shell nimmt ein gleichnamiges `.jpg` neben dem Video, bevor er `ffmpeg` fragt (rund 15 Zeilen, Node-Test); (c) `design.py` kopiert es mit. Beim Paketbau (E1) erzeugen hiesse `ffmpeg` in `makedepends`/`BuildRequires` und ein vom Bau abhängiges Bild – davon rate ich ab. `ffmpeg` bleibt für eigene Videos der Nutzer `optdepends`/`Recommends`. Aufwand: zwei bis drei Stunden; ~~Entscheid des Maintainers offen.~~ **Angenommen am 24.11.2026; Umsetzung als erster Schritt von E1** (Abschnitt 10), noch nichts gebaut. Auflagen des Maintainers: (1) das Standbild liegt als **fertige Datei im Repository** (neben dem Video, `design/kde/bilder/jagged-peaks-wolkenzug.jpg`); (2) ein **Erzeugungsskript unter `tools/`** schreibt genau diese Datei aus dem Video (derselbe `ffmpeg`-Aufruf wie `VideoWallpaperService.qml`), läuft von Hand und nicht beim Paketbau; (3) ein **Test über die Prüfsumme der Quelle**: Das Skript hält die Prüfsumme des Videos fest, aus dem das Bild entstand, und der Test wird rot, wenn sich das Video ändert, ohne dass das Bild neu erzeugt wurde – er braucht selbst kein `ffmpeg`; (4) ein **Eintrag in `NOTICE`** (Herkunft: eigene Ableitung des eigenen Videos, Lizenz wie das Video, Nr. 95). Dazu wie oben (b) und (c): die Shell nimmt ein gleichnamiges `.jpg` neben dem Video, bevor sie `ffmpeg` fragt, und `design.py` kopiert es mit. **Für die Umsetzung in E1 festzuhalten (aus der Gegenprüfung vom 24.11.2026):** (i) `design.py export` räumt `design/<variante>` ab und übernimmt nur Bilder, auf die Einstellungen verweisen – das Standbild muss beim Export erhalten bleiben und ins Manifest; der Test wird auch rot, wenn das Bild fehlt. (ii) «Unter 1 MB» ist nicht gemessen: Der Aufruf der Shell liefert ein JPEG in voller Grösse; liegt es darüber, schlägt die Prüfung neuer Dateien an (Frage an den Maintainer: Qualität oder Breite im Skript senken, oder Ausnahme). (iii) Der Cache-Name des Standbilds hängt am Videopfad; ob ein umgezogener Nutzer ohne `ffmpeg` das Bild bekommt, ist bei F1 zu klären. (iv) Offen ist, ob die Auswahl «`.jpg` neben dem Video» für jedes Video gilt oder nur im Ordner des Designs (Frage an den Maintainer). **Entscheide des Maintainers vom 25.11.2026 und Umsetzung (E1, Nachtlauf 2.1):** zu (ii) – liegt das Bild mit dem Aufruf der Shell über 1 MB, senkt das Skript die Qualität auf einen festen, im Skript dokumentierten Wert (`-q:v 5`); keine Ausnahme in der Grössenprüfung. Gemessen: mit dem Aufruf der Shell 695 295 Byte, 3440 × 1440 (ffmpeg n9.0.2), die Ersatzqualität wird nicht gebraucht. Zu (iv) – **nur für Videos im Ordner des eingespielten Designs** (`<XDG_DATA_HOME>/alpe/design/`, dorthin legt `design.py apply` Video und Bild), nicht für eigene Videos der Nutzer. Zu (i) – `design.py export` erhält das Standbild (neben dem Video im eingespielten Design, sonst aus dem bisherigen Export, wenn dort dasselbe Video lag) und führt es im Manifest. Dateien: `design/kde/bilder/jagged-peaks-wolkenzug.jpg` (**erzeugt über das Erzeugungsskript nach Auflage (2)**, nicht mit Edit – die einzige Datei, die es schreibt; die Prüfsummen von Video und Bild stehen als Konstanten im Skript und werden von Hand nachgeführt), `tools/standbild.py` (`--pruefen` ohne ffmpeg), `shell/Common/VideoPoster.js` (Auswahl und sh-Skript; das mitgelieferte Bild wird vor `ffmpeg` genommen, auch wenn `ffmpeg` fehlt), `shell/Services/VideoWallpaperService.qml`, `tools/design.py`, `NOTICE`, Manifest. Tests: `tests/test_standbild.py` (Prüfsumme der Quelle, rot ohne Bild, gleicher Aufruf wie die Shell, NOTICE, Manifest, Export), `shell/tests/video-poster.test.mjs` (Auswahl, Skript ohne `ffmpeg`). (iii) bleibt für F1 – **dazu seit dem 25.11.2026:** Für Videos des Designs hängt das Standbild nicht mehr am Cache-Namen, sondern daran, dass das `.jpg` im Ordner des eingespielten Designs liegt; wer aus 1.0 kommt, hat dort nur das `.mp4`, bis das Design neu eingespielt ist. **Nachbesserung (Prüfung zu 2.1):** Fehlt ffmpeg und liegt neben einem Video des Designs kein `.jpg`, gilt das Video nach einem Lauf als gescheitert – `framePending()` wartet nicht ewig, der Rückfall auf die Samenfarbe bleibt wie vorher (reine Funktionen `outcome`, `pending`, `mayRequest` in `VideoPoster.js`, Node-Test des Ablaufs); `BUNDLED_EXIT` zählt nur mit einem mitgelieferten Bild. Shell und `design.py` grenzen den Ordner gleich ab: wörtlicher Pfad, Links werden nicht aufgelöst. **Bekannte Grenzen (vermerkt, nicht geändert):** `design.py apply` kopiert mit `dirs_exist_ok` – ein altes `.jpg` mit dem Namen eines Videos bleibt liegen, wenn ein neues Design dasselbe Video ohne `.jpg` bringt, und die Shell nimmt es ungeprüft; beim Export wird ein Standbild, dessen Name schon von einem anderen übernommenen Bild belegt ist, nur gemeldet, das fremde Bild steht dann unter dem Namen des Standbilds. |
| 107 | **Sporadische Meldungen unter Hyprland «offen»: nicht in die Grundlinie; die Haltprüfung auf `54bb5c0` gilt als bestanden** (Entscheid des Maintainers vom 24.11.2026). Notizblock «Tab file does not exist» (samt `FileView`-Zeile), `DeferredAction.qml` «Cannot read property 'stop' of null» und ShaderEffect «'source' does not have a matching property» erschienen je einmal in 4 Läufen unter Last und in 12 + 12 ruhigen Läufen auf `b04b1bf` und `54bb5c0` nie (die geführte `flush`-Meldung in diesen 24 Läufen ebenfalls nie). Vermerk: **nur unter Last beobachtet, Herkunft offen**; das Notizblock-Paar steht auf `b04b1bf` schon in der Grundlinie «gesperrt». Geführt werden die drei mit den Zählungen in `offene-faelle.md` («Ladeprüfung»), nicht in `grundlinie-hyprland-offen.txt`. **Für Hyprland «offen» gilt die Haltprüfung auf `54bb5c0` mit den zwölf ruhigen Läufen als bestanden** (jeder 39/39, nichts neu, nichts weg). Folge für jeden weiteren Halt: Ladeprüfungen nur in Ruhe, Wiederholungsregel für genau diese drei (`CLAUDE.md`). ~~**Offen beim Maintainer:** ob `SPORADISCH`-Einträge von Hand in eine Grundlinie dürfen.~~ **Entschieden am 25.11.2026 (Nr. 109):** nie von Hand, Grundlinien werden nur gemessen. |
| 108 | **Aufgabe: Bild der KDE-Sperre über `kscreenlocker_greet --testing` im Test-Scope** (Entscheid des Maintainers vom 24.11.2026; noch nichts gebaut). **Anlass:** Alpe liefert Dateien für die KDE-Sperre aus – das Paket `lockscreen/org.alpe.desktop/` (`metadata.json`, `contents/lockscreen/LockScreen.qml`, `CapsLock.qml`, `config.xml`, Schrift mit `OFL.txt`); `tools/lockscreen.sh` kopiert es nach `~/.local/share/plasma/shells`, erzeugt `layout.js` aus `hyprlock.conf` hinein und schaltet es ein. Unter KWin sperrt also KDE mit diesem Paket, nicht die Shell; die Haltbilder zeigen es bisher nie (`kwin --bild-sperre` bricht seit dem 24.11.2026 ab, Nr. 103). **Aufgabe:** In der Ladeprüfung unter KWin das Paket ins Temp-HOME legen (die Kopierschritte von `lockscreen.sh install` nachbilden, ohne `kscreenlockerrc` der echten Sitzung zu berühren), `kscreenlocker_greet --testing --shell org.alpe.desktop` als gewöhnlichen Wayland-Klienten der Test-Instanz im Scope des Laufs starten, zwei bis drei Sekunden warten, Bild über `kwinbild.py` (dessen Abbruchbedingungen gelten unverändert), dann genau diesen einen Kindprozess über seine PID beenden – kein Beenden über Namen. Dazu ein Test (Skripttext, Abbruch mit Meldung, wenn das Programm fehlt). Zu den Kopierschritten gehört mehr als das Paket im Repo: `lockscreen.sh install` legt auch `HyprlockView.qml`, `layout.js` und die Schrift aus `shell/Modules/Lock/Alpe` hinein und schreibt `plasmashellrc` und eine Marke – im Lauf nur im Temp-HOME. **Bildname – entschieden am 25.11.2026:** `halt-kwin-kdesperre.png` (vorher Vorschlag) (die Regel `halt-<compositor>-<variante>.png` kennt «kdesperre» nicht als Variante; `halt-kwin-gesperrt.png` täuschte einen Lauf der Variante «gesperrt» vor). **Aufwand: zwei bis drei Stunden.** **Was das Bild nicht zeigt:** den echten Sperrweg (`ksld`, PAM, Nachfrist) und das Zusammenspiel mit der Shell. **Zur Art des Fensters (berichtigt am 24.11.2026; vorher stand hier «im Testmodus ein gewöhnliches Fenster»):** Nach `greeter/greeterapp.cpp` von kscreenlocker (Tag `v6.8.3`, von der Gegenprüfung gelesen, nicht von der Hauptsitzung) wird die Ansicht unter Wayland auch im Testmodus eine Layer-Shell-Fläche (oberste Ebene, ganze Bildschirmfläche, Tastatur exklusiv); vom Testmodus hängt nur der Fensterrahmen ab. Die Sperre füllt den Bildschirm der Test-Instanz danach voraussichtlich ganz und beansprucht dort die Tastatur – in der Reihenfolge des Sitzungsskripts zu beachten. **Nicht geprüft:** das Verhalten am installierten Paket in der verschachtelten KWin-Instanz und ob ScreenShot2 die Fläche aufnimmt. ~~**Zeitpunkt:** keiner Etappe zugeordnet; hängt am befristeten Weg A (`kwinbild.py`, Nr. 103) und ist darum vor dem Entscheid über Weg B nach G1 sinnvoll – Zuordnung durch den Maintainer.~~ **Zeitpunkt – entschieden am 25.11.2026: Etappe E1, aber ausdrücklich nicht in einem unbeaufsichtigten Lauf zu bauen**. ~~Verwandte offene Frage: ob es unter KWin zusätzlich ein Bild des Schreibtischs im ausgelieferten Design geben soll (heute zeigt unter KWin kein Haltbild das ausgelieferte Design ohne Abwandlung).~~ **Beantwortet am 25.11.2026 (Nr. 112):** `kwin --bild-schreibtisch`, Haltbild `halt-kwin-gesperrt-schreibtisch.png`, Pflicht bei jedem Halt (Nr. 71); die KDE-Sperre selbst zeigt weiter kein Haltbild, bis diese Aufgabe gebaut ist. **Entschieden am 25.11.2026 (Nr. 125 (6)):** `halt-kwin-kdesperre.png` wird Pflichtbild, sobald es gebaut ist. |
| 109 | **Entscheide des Maintainers vom 25.11.2026 zu den geparkten Fragen des Nachtlaufs vom 24.11.2026** (ohne Codeänderung). (1) **Aussage zur Länge des PC-Namens:** Die frühere Plan-Zeile, die die Länge des Rechnernamens nennt, bleibt in der Git-Geschichte stehen (Nr. 87, 90: Veröffentlichtes wird nicht umgeschrieben); berichtigt ist nur der heutige Text (`dc72cf6`). (2) **Rechnername in Binärdateien:** wird roh nicht gesucht, wenn er kürzer als vier Zeichen ist (komprimierte Daten enthalten jede kurze Bytefolge irgendwo); die Grenze bleibt dokumentiert – im Kopf von `tools/werte-pruefen.py` und bei `roh_funde` sowie in `docs/technik.md` (Absatz «Binärdateien» der Werteprüfung). (3) **Paket:** `tools/test-commit.sh` und alle reinen Entwicklungs- und Prüfskripte kommen nicht ins Paket; die Liste der installierten Werkzeuge ist ausdrücklich (E1, 6.1). (4) **Keine harte Sperre in `ladepruefung.py`** für die Schranke `--gruen`; sie bleibt eine Regel in `CLAUDE.md`. (5) **Wiederholungsregel, weite Lesart** wie in `CLAUDE.md` committet: Die fremden Meldungen eines Laufs stammen ausschliesslich aus den drei bekannten, beliebig viele davon. (6) **`SPORADISCH`-Einträge kommen nie von Hand in eine Grundlinie; Grundlinien werden nur gemessen** (`--grundlinie`; schliesst die offene Frage aus Nr. 107). (7) **Der Commit `7c2e349` auf `main` im Plugin-Repo** (`calculator/CHANGES.md`) bleibt. |
| 110 | **Werteprüfung durchsucht jede Textdatei** (Entscheid des Maintainers vom 25.11.2026, Option c der geparkten Frage aus dem Nachtlauf vom 24.11.2026): Die 52 Textdateien mit einer Endung ausserhalb von `ENDUNGEN` (23 `.svg`, 21 `.frag`, 3 `.colors`, je eine `.gitignore`, `.sum`, `.MD`, `.NOTICE`, `.el`) werden zeilenweise durchsucht wie alle anderen. **In SVG-Dateien zählt eine IP-Adresse innerhalb von Pfaddaten (Attribut `d`, auch über mehrere Zeilen) nicht als Fund**; nur diese Art, nur Dateien mit Endung `.svg`. Vorher gemessen: 15 scheinbare IP-Adressen, alle in Pfaddaten von `topography.svg` (14) und `shell/assets/hyprland.svg` (1); sonst kein Fund. Keine neue Ausnahme in `tools/werte-ausnahmen.txt`. Test in `tests/test_werte.py` |
| 111 | **`CLAUDE.md`, «Dateien ändern»: die Regel gilt für alle Dateien** (Entscheid des Maintainers vom 25.11.2026): «versionierte» gestrichen. Die Werkzeug-Ausnahme ist auf das Entschiedene gekürzt: **Attrappen über `make -C core mocks`** (Nr. 62, 66) und **gemessene Grundlinien über `--grundlinie`** (`ladepruefung.py`, `qmllint-pruefung.py`; Nr. 63, 70, 76) – erweitert durch Nr. 122, angepasst durch Nr. 138 (Standbild über `tools/standbild.py`; Programmausgaben fallen nicht unter die Regel). **Offen, zu entscheiden, wenn sie anstehen:** (a) der Suchindex der Einstellungen (`settings_search_index.json`, erzeugt von `shell/translations/extract_settings_index.py`; Nr. 74); (b) Massenumbenennungen mit `entwicklung/umbenennen/umbenennen.py` bzw. `texte-ersetzen.py` samt Tabelle (2.3). Bis zum Entscheid steht keiner der beiden in der Ausnahme. |
| 112 | **Bild des Schreibtischs im ausgelieferten Design unter KWin** (Entscheid des Maintainers vom 25.11.2026; beantwortet die verwandte Frage in Nr. 108): `ladepruefung.py kwin --bild-schreibtisch DATEI` – nur unter KWin, nur in der Variante «gesperrt» (ohne `--offen`, also ohne Abdeckungs-Zusätze, mit `lockAtStartup` wie ausgeliefert), Aufnahme über `kwinbild.py` wie `--bild` (Weg A, Nr. 103). Haltbild **`halt-kwin-gesperrt-schreibtisch.png`**: Der Name sagt, dass es nicht die Sperre zeigt – unter KWin sperrt KDE, die Test-Instanz läuft mit `--no-lockscreen`, auf dem Bildschirm liegt der Schreibtisch. `kwin --bild-sperre` bricht weiter ab. Abgelehnt mit Rückgabewert 2 vor Bau und Lauf: mit `--offen`, `--bild`, `--bild-sperre`, unter Hyprland, mit `--grundlinie`. Test in `tests/test_ladepruefung.py` |
| 113 | **`go-udev` bleibt im Dienst, `GPL-3.0-only` ins Lizenzfeld** (Entscheid des Maintainers vom 25.11.2026, Option (a) der geparkten Frage aus E1 2.8). `github.com/pilebones/go-udev` v0.10.0 (GPL-3.0, ohne «or later»), eingebunden nur in `core/internal/server/brightness/udev_linux.go`. **`NOTICE`** hat einen eigenen Eintrag (Modul, Fassung, wo benutzt): Der Quelltext von Alpe ist MIT, das Programm `alpe-dienst` als Ganzes wird unter den Bedingungen der GPL-3.0 weitergegeben. Der Lizenztext liegt unter `LICENSES/GPL-3.0-only.txt` (bytegleich mit `LICENSE` des Moduls) und kommt mit `make install` nach `/usr/share/licenses/alpe-shell/GPL-3.0-only.txt`. **Kein Ersatz in Phase A** (kein eigener Netlink-Code, keine Abfrage über `/sys`): **Phase B löst den Go-Dienst ab** (Rust, Abschnitt 1), damit fällt `go-udev` weg; ab dann gilt das Feld ohne `GPL-3.0-only` neu zu bilden. Stellen in README, Über-Seite und Paketdateien, die «MIT» ohne diese Einschränkung für das Ganze nennen, sind gemeldet (lokaler Bericht des Nachtlaufs vom 26.11.2026, Punkt 1.1) und nicht geändert. Test: `tests/test_lizenzen.py` (Eintrag mit der Fassung aus `go.mod`, jede einbindende Datei genannt, Text und Installationszeile), `tests/test_makefile.py` (installierter Text = Repository) |
| 114 | **`golang/freetype`: Alpe wählt die FreeType License** (Entscheid des Maintainers vom 25.11.2026; das Modul steht nach Wahl unter FTL oder GPL-2.0-or-later, eingebunden indirekt über `fogleman/gg` aus `go-qrcode/writer/standard` in `core/internal/qrcode/qrcode.go`, `core/internal/server/network/manager.go` und `qr_generator.go` – berichtigt nach der Prüfung zu 1.2, zuerst stand nur `core/internal/qrcode/`). `go mod vendor` übernimmt nur Paketordner, den Text `licenses/ftl.txt` nicht; die FTL verlangt ihn bei der Weitergabe des Quelltexts **unverändert**. Darum keine Kopie im Repository (das Original ist Latin-1 kodiert, eine Abschrift wäre nicht bytegleich), sondern: `make dist` legt die Originaldatei aus dem Modul nach `core/vendor/github.com/golang/freetype/licenses/ftl.txt` ins Quellarchiv, `make install` nach `/usr/share/licenses/alpe-shell/FTL.txt` (aus dem vendor-Baum des Archivs; beim Bau im Repository aus dem Modul-Cache über `go list -m`). `NOTICE`: Eintrag mit Fassung, Weg der Einbindung, Wahl der FTL und der verlangten Nennung des FreeType-Teams. Lizenzfeld: `FTL` (Arch) bzw. `FTL` statt `(FTL OR GPL-2.0-or-later)` (Fedora). Test: `tests/test_lizenzen.py`, `tests/test_makefile.py` (Archiv und Paket bytegleich mit dem Original, Installation aus dem Archiv ohne Modul-Cache) |
| 115 | **`yeqown/reedsolomon`: MIT, am Ursprung belegt** (Auftrag des Maintainers vom 25.11.2026: nachschlagen, bei belegter Lizenz Eintrag in `NOTICE` mit Fundstelle). v1.0.0 (2018, einziger Tag) hat keine Lizenzdatei; der Autor `yeqown` (einziger Autor aller Commits) hat am **08.03.2026** mit Commit `c5f4bc9af094852b52e593a5f964647c43028c51` auf `master` eine MIT-Lizenz («Copyright (c) 2026 yeqown») hinzugefügt; `compare v1.0.0...master` zeigt nur diese Datei, der Code ist also derselbe. Das einbindende Modul `go-qrcode/v2` (MIT) verlangt weiter v1.0.0. Eingebunden über `go-qrcode/v2` in `core/internal/qrcode/qrcode.go` und `core/internal/server/network/{manager,qr_generator}.go`. Kein Ersatz, nichts geparkt; das Lizenzfeld ändert sich nicht (MIT steht schon drin). Die Köpfe von `reedsolomon.go` und `binary/binary.go` nennen `skip2/go-qrcode` (MIT) als Vorlage – in `NOTICE` vermerkt. Abfrage über die GitHub-API, Beleg im lokalen Bericht. Test: `tests/test_lizenzen.py` |
| 116 | **Klänge: `desktop-login` entfernt, `NOTICE` auf die ausgelieferten Dateien berichtigt** (Entscheid des Maintainers vom 25.11.2026, damals mit der Begründung «Herkunft unbekannt»). **Inzwischen belegt** (Nachtlauf vom 26.11.2026, GitLab-API von `gitlab.freedesktop.org/xdg/xdg-sound-theme`): `desktop-login.oga` ist bytegleich mit `stereo/desktop-login.oga` des freedesktop-Klangthemas im Stand vor Commit `7c4e2f7739a08b145b87c4162b05c6c863b2034a` («remove desktop login/logout for now», 28.09.2009, Fassung 0.7); dieser Commit strich in `CREDITS` den Block «Copyright: Red Hat, Inc. – Created by: Mike Langlie – License: CC-BY-SA». Entfernt ist die Datei trotzdem, wie entschieden (Prüfer: Einordnung A); ob sie zurückkommt, ist eine Rückfrage an den Maintainer (lokaler Bericht). **Shell:** `AudioService.getSoundPath("desktop-login")` gibt ohne Klang aus dem Systemthema eine leere Quelle zurück (vorher wäre `message.wav` eingesprungen), `playSound` spielt bei leerer Quelle still nichts; Test `shell/tests/sound-paths.test.mjs`. **`NOTICE`** nennt jetzt genau die ausgelieferten Dateien: `audio-volume-change` (Lucas McCallister) unter CC-BY-SA **ohne Fassung** (am Ursprung nicht angegeben; Fedora und Arch führen CC-BY-SA-3.0), `message` (Ivica Bukvic, «Borealis») **widersprüchlich** (`CREDITS` CC-BY-SA; README 2009 erst «Creative Commons Share-Alike 3.0 Unported», ab Commit `bc4fe27` «Artistic License»), `message-new-instant` (seit dem ersten Stand 2008 im Thema, `CREDITS` nennt weder Urheber noch Lizenz – auch in keiner früheren Fassung von `CREDITS`), die `.wav` als PCM-gleiche ffmpeg-Umwandlung der `.oga`; dazu die zwei Harmony-2-Klänge. **Geparkt** (lokaler Bericht): Fassung der CC-BY-SA, Lizenz von `message` und von `message-new-instant`, Schalter «Anmeldeklang». **Folge für F1:** Wer unter 1.0 den Anmeldeklang eingeschaltet hat, hört ihn nach dem Umzug nur noch mit einem Systemklangthema, das `desktop-login` hat – gehört in die Hinweise zu 1.1. Test: `tests/test_lizenzen.py` (NOTICE = Dateien im Repository) |
| 117 | **Zeichen Dritter und drei Code-Teile in `NOTICE`, `discord.svg`/`reddit.svg` entfernt** (Entscheid des Maintainers vom 25.11.2026). `NOTICE`, Abschnitt «Zeichen Dritter (shell/assets/), nur zur Bezeichnung»: `hyprland.svg` (bytegleich mit der Datei der Dux Modular Shell; ~~eine Quelle bei hyprwm nicht gefunden~~, berichtigt unten), `package-sources/flatpak.svg` und `snap.svg` (Pfaddaten und Füllfarbe aus Simple Icons; ~~CC0 1.0~~ **berichtigt in der Nachbesserung:** Simple Icons ist CC0, die Zeichen darin nicht – Flatpak **CC BY 3.0** (flatpak.org/press; «© Flatpak Team» aus dem Seitenfuss derselben Seite), Snapcraft **CC BY-SA 3.0** nach den Daten von Simple Icons (design.ubuntu.com/resources)), `nix.svg` (bytegleich mit `logo/nix-snowflake-colours.svg` aus `NixOS/nixos-artwork`, Simon Frankau/Tim Cuthbertson, CC BY 4.0), `appimage.svg` (Herkunft nicht belegt; **seit Nr. 129 entfernt**); `hyprland.svg` **berichtigt:** hyprwm stellt seine Logodateien «ARR» bereit (`assets/logo/LICENSE`), Nutzung nach `hypr.land/trademark-usage/` (zur Bezeichnung erlaubt, aber mit der offiziellen Vorlage – die Datei von Alpe ist nicht die heutige Vorlage). Code: `fzf.js` (BSD-3-Clause, Ajit), `Hct.js` (Apache-2.0, Google LLC, Material Color Utilities), `MaterialShapeData.js` (Apache-2.0, Android Open Source Project) – je Lizenz aus dem Dateikopf, die Lizenz der Ursprungs-Repositories stimmt überein (`gh api`, Beleg im lokalen Bericht). **Geparkt** (lokaler Bericht): Umgang mit Flatpak/Snapcraft (entschieden mit Nr. 130), ~~Hyprland-Zeichen (offizielle Vorlage, neutral, Erlaubnis)~~ (entschieden mit Nr. 143: neutral), Herkunft von `appimage.svg` (erledigt mit Nr. 129). **Lizenzfeld:** `CC-BY-4.0` steht schon drin; **`CC-BY-3.0` und `CC-BY-SA-3.0` wären neu, ~~das Hyprland-Zeichen (ARR) ist offen~~** (Zeichen seit Nr. 143 entfernt) – keine Vermutung ins Feld, Entscheid bei E2/E3. `tests/test_werte.py`: Untergrenze der Textdateien mit anderer Endung 52 → 50. Test: `tests/test_lizenzen.py` (NOTICE nennt genau die Zeichen unter `shell/assets/`, die drei Code-Teile mit Lizenz). **Seit Nr. 143** `hyprland.svg` entfernt, Prozessliste und das Logo im Modus «compositor» zeigen das Symbol `team_dashboard` aus der Symbolschrift |
| 118 | **PAM: eine eigene `dankshell` aus 1.0 wird nicht abgelöst** (Entscheid des Maintainers vom 25.11.2026, Option (b) der Prüfung zu E1 2.5). Findet `alpe-dienst auth sync` eine eigene, nicht verwaltete `/etc/pam.d/dankshell` und keine `/etc/pam.d/alpe`, schreibt es `alpe` nicht und meldet «Custom /etc/pam.d/dankshell from Alpe 1.0 found and no /etc/pam.d/alpe: … is not created, the lock screen keeps using …» – die Sperre nimmt dann weiter `dankshell` (`Pam.qml`: `alpe` vor `dankshell`). Eine verwaltete `dankshell` (Block von 1.0) wird wie bisher durch ein neues `alpe` abgelöst; gibt es `alpe` schon (verwaltet), wird es auch neben einer eigenen `dankshell` nachgeführt. `dankshell` selbst wird nie verändert. ~~Der U2F-Dienst (`dankshell-u2f`/`alpe-u2f`) ist vom Entscheid nicht erfasst und unverändert (Frage im lokalen Bericht)~~ (U2F seit Nr. 135 nach derselben Regel). Test: `core/internal/pam/pam_test.go` (`TestSyncLockscreenPamConfigWithDeps`) |
| 119 | **Richtlinie des Administrators aus 1.0 als Rückfall** (Entscheid des Maintainers vom 25.11.2026, Option (b) der Prüfung zu E1 2.5). `core/internal/clipolicy`: `EffectiveAdminPath` ist `/etc/alpe/cli-policy.json`, ausser diese fehlt und `/etc/dms/cli-policy.json` gibt es – dann gilt die alte, mit der Meldung «CLI policy: /etc/alpe/cli-policy.json is missing, using the policy of Alpe 1.0 from /etc/dms/cli-policy.json. Copy it to … to keep it; the old path is read only until the move from 1.0 is finished.» (bei jedem Laden: beim Start der Oberfläche über `ShellEnv` und beim Start des logind-Managers zweimal, also dreimal je Start; dazu bei Befehlen mit Sperrprüfung). Ist der alte Pfad da, aber nicht lesbar (etwa ohne Leserechte), gilt er trotzdem als Rückfall: Meldung, Lesefehler, alle Schalter ein – kein stiller Wegfall (Nachbesserung nach der Prüfung zu 1.7). Gilt für alle Leser: Schalter und `lock_settings` für die Oberfläche (`ShellEnv`), `LogindUnlockDisabled`, `LockSettings` (Dienst) und die Befehlssperre (`immutable_policy.go`). Die Richtlinie des Pakets von 1.0 (`/usr/share/dms`) wird nie gelesen. Der alte Pfad steht zwischen Marken `alpe-namen-ausnahme: umzug-ende` (Frist Umzug-Ende). Test: `clipolicy_test.go` (`TestLegacyAdminFallback`: nur alt, beide, keine, nur Paket von 1.0, alte fehlerhaft, Schalter in `ShellEnv`), `tests/test_pam_dienste.py` (statisch). **Seit Nr. 139 (bei E4):** die Warnung einmal je Prozess, dazu eine Zeile in `alpe-dienst doctor` |
| 120 | **`alpe.service` ohne `BusName=`** (Entscheid des Maintainers vom 25.11.2026, Option (a) der Prüfung zu E1 2.4). Zwei Units mit demselben Busnamen laden nicht nebeneinander (`dms.service` aus 1.0 trägt `BusName=org.freedesktop.Notifications`; Ladefehler, den `Conflicts=` nicht abwendet), und bei `Type=notify` ist der Busname nicht nötig – die Bereitschaft meldet `sd_notify`. Am PC gemessen, nur lesend: `systemd-analyze --user verify` mit der alten Unit meldet «dms.service: Two services allocated for the same bus name org.freedesktop.Notifications, refusing operation», mit der neuen nicht mehr (übrig bleibt nur «/usr/bin/alpe is not executable», weil das Paket am PC nicht installiert ist). `Conflicts=`/`After=dms.service` bleiben. 2.2 und 6.1 nachgeführt. **Die Messung mit beiden Paketen in der VM** (Umzug, Rückweg) steht auf der Liste des Installationstests (`offene-faelle.md`). Test: `tests/test_paketdateien.py` |
| 121 | **Material-Vorlage «alpe»: `softBurst` und `alpeLogo` gemeinsam auf der Mitte 0,453** (Entscheid des Maintainers vom 25.11.2026, Option (b) der Prüfung zum Befund 1.8 vom 25.11.2026). Mit 0,45 endeten zwei Täler zwischen den unteren Zacken von `softBurst` bei y/H ≈ 0,9986, knapp über dem Bildrand; der dunkle Grund schien als zwei Bogen durch (Haltbild Hyprland «offen» vom 25.11.: y = 719 bei x ≈ 931 und 1224). Nach `place()` ist die Höhe im Querformat proportional zu H; mit 0,453 liegen die Täler bei jedem Querformat unter dem Rand – gerechnet 1,15 px (1280 × 720) bis 3,8 px (3840 × 2160), am Mac (2560 × 1664) 2,7 px. Das Zeichen bleibt mittig auf der Form (beide 3/1000 der Höhe tiefer). `shell/Alpe/Common/MaterialWallpaper.js`, nur die Vorlage; gespeicherte eigene Anordnungen sind nicht betroffen, das Design speichert keine. Test: `shell/tests/material-alpe-edge.test.mjs` (rechnet die Täler über `place()` und `cubicsOf()` für zehn Querformate; mit 0,45 rot) |
| 122 | **`CLAUDE.md`, «Dateien ändern»: Reichweite** (Entscheid des Maintainers vom 25.11.2026, Option (b) der geparkten Frage «Reichweite von ‹alle Dateien›» aus dem Nachtlauf vom 25.11.2026). Ein Satz: Ausgaben von Programmen (Belege, Protokolle, Build- und Install-Ergebnisse in Temp-Ordnern) fallen nicht unter die Regel; versionierte Dateien, die eingecheckte Werkzeuge erzeugen, werden einzeln entschieden. Entschieden ist ausser Attrappen und gemessenen Grundlinien (Nr. 111) das **Standbild der Sperre über `tools/standbild.py`** (Nr. 106). Offen und einzeln zu entscheiden bleiben etwa `en.json` (`extract_translations.py`), `design.py export`, `go.mod`/`go.sum`, Suchindex und Massenumbenennung (Nr. 111). **Angepasst durch Nr. 138:** das Standbild steht als dritte Art in der Zeile der Ausnahmen; Belege zählen zu den Programmausgaben, wo sie auch liegen; Inhalt der Sitzung bleibt unter der Regel, auch in Temp-Ordnern |
| 123 | **Ablehnungstests der Ladeprüfung starten nie einen echten Lauf** (Entscheid des Maintainers vom 25.11.2026; Befund 4 der Prüfung zu 1.4 im Nachtlauf vom 25.11.2026). `tests/test_ladepruefung.py` ruft jede Ablehnung über eine Hilfsfunktion mit `--dienst <Pfad, den es nicht gibt>` (kein Bau) und `PATH` = leerer Temp-Ordner (kein `kwin_wayland`) auf; ein durchgerutschter Fall endet «übersprungen: kwin_wayland nicht installiert», rc 0, und der Test wird rot, statt mitten in `tools/test.sh` einen Lauf zu starten. Eine Selbstprobe belegt das Netz (Aufruf ohne Ablehnungsgrund → «übersprungen», kein Bau, kein Lauf). Damit auch «hyprland mit zu langem `$ALPE_LP_TMP`» so laufen kann, prüft `ladepruefung.py` die Länge des Socket-Pfads jetzt **vor** der Suche nach den Programmen (alle Ablehnungen, die nur Argumente und Umgebung prüfen, stehen davor; «es läuft schon eine Ladeprüfung» braucht `systemctl` und steht dahinter); der Test braucht dafür kein installiertes Hyprland mehr |
| 124 | **CI: der Teil von `tests/test_makefile.py` mit Bau, Installation und Quellarchiv läuft** (Entscheid des Maintainers vom 25.11.2026, Option (a) der Prüfung zu E1 2.2). Der erste Schritt (`tools/test.sh`) setzt `ALPE_SKIP_GO=1`, darum lief dieser Teil in der CI nie. Jetzt ruft der Go-Schritt von `.github/workflows/tests.yml` nach `actions/setup-go` zusätzlich `python3 tests/test_makefile.py` in der Wurzel auf, ohne `ALPE_SKIP_GO`. Test: `tests/test_makefile.py` prüft statisch, dass genau ein Schritt nach `setup-go` den Test ohne `ALPE_SKIP_GO` und ohne `working-directory` aufruft |
| 125 | **Entscheide des Maintainers vom 25.11.2026 zu geparkten Fragen aus E1, nur vermerkt** (Nachtlauf vom 26.11.2026, Punkt 1.14; nichts umgesetzt). (1) **E4:** die Desktop-Datei `io.github.alpe_shell.Alpe.desktop` bekommt `Exec=alpe start` (**berichtigt durch Nr. 150 (3):** `Exec=/usr/bin/alpe start`, vom Makefile auf `PREFIX/bin/` umgeschrieben), und `alpe start` und `alpe-dienst doctor` lösen den Pfad der Oberfläche gemeinsam auf (Option (a) bzw. (b) der Prüfungen zu 2.4 und 2.6). (2) **E4:** `alpe test` im installierten Paket meldet «nur im Repository» und endet mit einem Rückgabewert ungleich 0 (Option (b) zu 1.1/Nr. 109); **umgesetzt in E4.4** (Nachtlauf vom 29.11.2026, rc 1, 6.6; Test `tests/test_alpe_befehl.py`). (3) **6.4:** Die Nutzerkopie des Sperrpakets beim Weg ohne Paket (`make build install PREFIX=$HOME/.local` legt `~/.local/share/plasma/shells/org.alpe.desktop` an) wird hingenommen; `doctor`/`entfernen` behandeln sie wie die von `alpe entwicklung ein` (Option (a) zu 2.3); **seit Nr. 139 (bei E4)** bricht `make install` ab, wenn unter `PREFIX` eine Kopie des Sperrpakets aus 1.0 liegt, ausser mit Schalter. (4) **Bis F1 werden beide Release-Archive hochgeladen**: `alpe-zugerberg-<v>.tar.gz` aus `release.yml` (Weg von 1.0, `alpe update ARCHIV`) und ~~`alpe-<v>.tar.gz`~~ `alpe-shell-<v>.tar.gz` (seit Nr. 132) aus `make dist`, mit unverwechselbaren Namen (Option (a) zu 2.2); **berichtigt mit Nr. 132:** bis einschliesslich Release 1.1. (5) **`design.py` grenzt den Ordner des Designs wörtlich ab** (`abspath`, nicht `realpath`), wie in `3447fb6` umgesetzt – bestätigt (Option (a) zu 2.1). (6) **`halt-kwin-kdesperre.png` wird Pflichtbild, sobald es gebaut ist** (Nr. 108; dann fünf Pflichtbilder) |
| 126 | **E2: `packaging/arch/PKGBUILD` nach 6.2** (Nachtlauf vom 26.11.2026, Punkt 2.1). `pkgname=alpe-shell`, `arch=(x86_64 aarch64)`, `depends` = Liste aus 6.2 und `kora-icon-theme` (Nr. 91; `quickshell>=0.3.2`, `wireplumber`, `breeze-icons`, `hicolor-icon-theme`, kein `lua`), `makedepends=(go make git)`, `optdepends` aus 6.2 je mit Zweck und `dsearch` (Nr. 26), kein `conflicts`/`replaces`. Lizenzfeld wie in 6.2 festgelegt (13 Kennungen, Ungeklärtes nicht im Feld). Quelle: ~~`alpe-<v>.tar.gz`~~ `alpe-shell-<v>.tar.gz` (seit Nr. 132) aus dem Release (Archiv von `make dist`, Module vendort); `build()` `make build`, `check()` `go test -count=1 ./...` in `core/` mit eigenem `HOME`/`XDG_*` im Bauordner und ohne Session-Bus, `package()` `make install DESTDIR="$pkgdir" PREFIX=/usr`; Go mit `CGO_ENABLED=0`, `GOFLAGS='-mod=vendor -buildmode=pie'`, `GOPROXY=off`, Caches im Bauordner; `options=(!debug)` (Dienst mit `-s -w` gebaut). **Offen:** ~~`pkgver` (folgt `Brand.qml`, heute 1.0 – siehe 2.2 im lokalen Bericht) und~~ (`pkgver` entschieden mit Nr. 134) die Prüfsumme (`sha256sums=('SKIP')`, bis die Veröffentlichung sie einträgt). Test: `tests/test_pkgbuild.py` (liest das PKGBUILD mit bash und vergleicht mit 6.2) |
| 127 | **CI: das PKGBUILD im Arch-Container bauen** (Plan 9; Nachtlauf vom 26.11.2026, Punkt 2.4). Eigener Job `arch-paket` in `.github/workflows/tests.yml`, `container: archlinux:latest`: `pacman -Syu base-devel git go namcap sudo`, Benutzer `bauer` (makepkg nie als root), `make dist` als `bauer`, `kora-icon-theme` aus dem AUR (`makepkg -si`, nicht in den Paketquellen; seit Nr. 137 auf einen Commit des AUR-Repositorys festgenagelt), dann PKGBUILD und Archiv in einen eigenen Ordner und `makepkg -s --noconfirm` (mit `check()`, also `go test ./...`), `namcap` auf PKGBUILD und Paket, Dateiliste mit `pacman -Qlp`. Alle übrigen `depends` liegen in `core`/`extra` (am PC nachgesehen). Token nur lesend (`permissions: contents: read`) und nicht im Arbeitsbaum (`persist-credentials: false`), weil fremder Code aus dem AUR unter dem Benutzer läuft, dem der Arbeitsbaum gehört; `timeout-minutes: 45`. **Nicht gelaufen** (nicht gepusht; am PC keine Container-Laufzeit ohne root – `systemd-nspawn` bräuchte sudo); ob `namcap` warnt (etwa wegen `CGO_ENABLED=0`), zeigt erst der erste Lauf – `namcap` gibt nach einem Hinweis auch bei «E:»-Befunden 0 zurück, bricht den Job also nicht ab (unbelegt); offen auch `go test` im Container (ohne systemd/udev/`/run/user`) und die Landlock-Sandbox von pacman 7 in Docker. Die Dateiliste wird nur ausgegeben, nicht gegen 6.1 verglichen (das tut `tests/test_makefile.py` am Repository-Stand). **Seit Nr. 139:** nach dem ersten Lauf auf GitHub wird `namcap` zur Schranke und die Dateiliste des Pakets gegen 6.1 geprüft. Test: `tests/test_pkgbuild.py` prüft den Job statisch |
| 128 | **Klänge aus dem System** (Entscheid des Maintainers vom 26.11.2026; Nachtlauf vom 27.11.2026, Punkt 1.1). Die Shell nimmt `audio-volume-change`, `message` und `message-new-instant` aus dem installierten freedesktop-Klangthema – je Ereignis die erste Datei `<Ordner>/sounds/freedesktop/stereo/<Ereignis>.{oga,ogg,wav}` in der Reihenfolge von `$XDG_DATA_DIRS` (ohne die Variable `/usr/local/share`, `/usr/share`), **auch ohne `useSystemSoundTheme`**; fehlt die Datei, bleibt es still (leere Quelle, keine Meldung). Ein gewähltes Systemthema geht vor, wo es den Klang hat; der Sonderfall «smooth» (Lautstärke nach dem Standard) bleibt und nimmt jetzt den freedesktop-Klang. Ein Klang, der vor dem Nachschlagen verlangt wird, wartet und spielt danach (`AudioService.qml`, `discoverFreedesktopSounds`, `defaultSoundPath`). Die Kopien der drei (`.oga`/`.wav`) und `CREDITS` sind aus `shell/assets/sounds/freedesktop/` entfernt, `NOTICE` nennt nur noch Harmony 2 und verweist auf das Paket; `sound-theme-freedesktop` steht in `depends` (6.2, PKGBUILD) und als `Requires` (6.3). Mitgeliefert bleiben die Klänge von Harmony 2; `desktop-login` bleibt entfernt (Nr. 116). Der Schalter «Anmeldeklang» erscheint nur, wenn das gewählte Systemthema den Klang hat (`SoundsTab.qml`). Damit erledigt: die offenen Lizenzfragen zu `audio-volume-change`, `message` und `message-new-instant`. Test: `shell/tests/sound-paths.test.mjs` (Suche mit echtem `sh` in Temp-Ordnern, Reihenfolge, fehlende Datei, Warten, «smooth», Schalter), `tests/test_lizenzen.py`, `tests/test_pkgbuild.py` (über die Liste in 6.2) |
| 129 | **AppImage ohne fremdes Zeichen** (Entscheid des Maintainers vom 26.11.2026; Nachtlauf vom 27.11.2026, Punkt 1.2). `shell/assets/package-sources/appimage.svg` (Herkunft unbelegt) ist entfernt; `SourceBadge.qml` zeigt für AppImage das Symbol `deployed_code` aus der mitgelieferten Symbolschrift Material Symbols Rounded (über `AlpeIcon`, Farbe `Theme.surfaceVariantText`; das Symbol nutzt die Shell schon in den Einstellungen). Entschieden hat der Maintainer das neutrale Symbol aus der Schrift; **die Wahl von `deployed_code` und der Farbe stammt von der Sitzung** (Rückfragen im lokalen Bericht). Flatpak, Snap und Nix behalten ihre Zeichen (Nr. 117, 1.4 des Auftrags vom 26.11.2026). `NOTICE` nennt statt des Zeichens das Symbol. Test: `shell/tests/source-badge.test.mjs`, `tests/test_lizenzen.py` |
| 130 | **Entscheide des Maintainers vom 26.11.2026 zu geparkten Fragen des Nachtlaufs vom 26.11.2026, nur vermerkt** (Nachtlauf vom 27.11.2026, Punkt 1.4). (1) **Flatpak- und Snap-Zeichen bleiben** mit Nennung in `NOTICE` (CC BY 3.0 bzw. CC BY-SA 3.0, Nr. 117; die Lizenzen stehen im Lizenzfeld, 6.2 – *berichtigt: das Snap-Zeichen ist seit dem Nachtlauf vom 03.12.2026 (2.1) entfernt, `CC-BY-SA-3.0` seit dem Nachtlauf vom 04.12.2026 (1.1) nicht mehr im Lizenzfeld*; eine Prüfung unter Fedora ist nicht vermerkt – Empfehlung der Prüfung vom 26.11., offen beim Maintainer). (2) **Die FTL bekommt keine Kopie im Repository:** `make dist` und `make install` nehmen den Text weiter unverändert aus dem Modul bzw. aus `core/vendor` (Nr. 114). (3) **`yeqown/reedsolomon` bleibt auf v1.0.0**, die MIT-Lizenz ist in `NOTICE` mit Fundstelle belegt (Nr. 115); keine Pseudo-Version auf den Lizenz-Commit. (4) **Die Material-Vorlage «alpe» im Hochformat bleibt ungeprüft** (Nr. 121; Begründung der Sitzung vom 26.11., nicht gemessen: keiner der beiden Rechner nutzt Hochformat) |
| 131 | **Lizenztexte der vendorten Go-Module im Paket** (Entscheid des Maintainers vom 26.11.2026, Option (b) der Prüfung zu E2 2.1; Nachtlauf vom 27.11.2026, Punkt 1.5). `make install` legt, wenn `core/vendor` vorliegt (Quellarchiv von `make dist`, also im Paketbau), alle Dateien `LICENSE*`, `COPYING*` und `NOTICE*` aus `core/vendor/<Modul>/` unverändert unter `$(PREFIX)/share/licenses/alpe-shell/vendor/<Modul>/` ab (Pfad wie unter `core/vendor`, Modus 0644); im Repository (ohne `core/vendor`) entsteht der Ordner nicht. Die statisch gelinkten Module unter MIT, BSD und Apache verlangen den Hinweis bei Weitergabe als Binärdatei; `core/vendor` enthält mehr als die gelinkten (alle Plattformen, Testabhängigkeiten – etwa `go-winio`), das Paket also die Texte der vendorten Module, darunter die gelinkten (Prüfung zu 1.5). `NOTICE` berichtigt: Der Satz «einzeln genannt unten» galt nur für drei Module; jetzt: Lizenztexte unter `vendor/<Modul>/`, einzeln genannt nur die Module mit Besonderheiten (go-udev, freetype, reedsolomon – Letzteres ohne Lizenzdatei im Modul, Nr. 115). Test: `tests/test_makefile.py` (Installation aus dem Archiv: genau diese Dateien, bytegleich, 0644; im Repository kein Ordner `vendor/`) |
| 132 | **Name des Archivs von `make dist`: `alpe-shell-<Version>.tar.gz` mit Ordner `alpe-shell-<Version>/`** (Entscheid des Maintainers vom 26.11.2026, Option (b) der Prüfung zu 1.14 vom 26.11.; Nachtlauf vom 27.11.2026, Punkt 1.6). Grund: GitHub erzeugt zu jedem Tag ein eigenes «Source code»-Archiv, bei `v1.1` vermutlich `alpe-1.1.tar.gz` mit Ordner `alpe-1.1/` – ohne vendorte Module und ohne `licenses/ftl.txt` (gefolgert); der neue Name = `$pkgname-$pkgver` ist davon nicht zu verwechseln. Nachgeführt: `Makefile` (`DIST_NAME`), `packaging/arch/PKGBUILD` (`source` ohne Umbenennung, `cd "$pkgname-$pkgver"`), CI-Job `arch-paket` (`cp … alpe-shell-*.tar.gz`), 6.1, 6.2, Nr. 125 (4). **Bis einschliesslich Release 1.1 werden beide Release-Archive hochgeladen** (`alpe-zugerberg-<v>.tar.gz` für den Weg von 1.0 und `alpe-shell-<v>.tar.gz`); **die Änderung an `release.yml` ist ein eigener Punkt vor G1** (heute lädt es nur `alpe-zugerberg-<v>.tar.gz` hoch). Die Spec (E3) nimmt denselben Namen. Test: `tests/test_makefile.py` (Name, alles im Ordner `alpe-shell-<Version>/`, alter Name entsteht nicht), `tests/test_pkgbuild.py` (Quelle, Ordner, CI), `tests/test_lizenzen.py` (FTL-Zeile im Makefile) |
| 133 | **`wtype` nur noch optional** (Entscheid des Maintainers vom 26.11.2026, Option (b) der Prüfung zu E2 2.3; Nachtlauf vom 27.11.2026, Punkt 1.7). Nachgesehen (Beleg im lokalen Bericht): kein Plugin unter `plugins/`, keine Vorlage unter `design/` und `docs/plugins-anpassen.md` rufen `wtype` auf (versioniert und nicht versioniert); im Repository nennt es sonst nur ein Kommentar in `core/internal/clipboard/pastekey.go` (Alpe fügt über `zwp_virtual_keyboard_v1` im Dienst ein) und `get.sh` (Weg von 1.0, F2). Darum: PKGBUILD `optdepends` ~~«wtype: Texteingabe für eigene Befehle und Plugins»~~ (Zweck-Text seit Nr. 146: «Texteingabe für eigene Befehle und fremde Plugins (nur Hyprland)») statt `depends` (6.2), in der Spec `Recommends` statt `Requires` (6.3). Test: `tests/test_pkgbuild.py` (ausdrücklich: nicht in `depends`, in `optdepends` mit Zweck; dazu `sound-theme-freedesktop` in `depends`, Hinweis der Prüfung zu 1.1) |
| 134 | **`pkgver` bleibt gleich `Brand.version`; Versionssprung als eigener Commit** (Entscheid des Maintainers vom 26.11.2026, Option (a) der Frage aus E2 2.2; Nachtlauf vom 27.11.2026, Punkt 1.8). Der Sprung auf 1.1 (`Brand.version`, `requires_alpe` aller Plugins, `docs/plugins-anpassen.md`) wird ein **eigener Commit nach F2 und vor den echten Tests in VM, am PC und am Mac** (Zeile «F2→» in Abschnitt 10); **G1 behält Doku und Changelog**. Dasselbe gilt für `Version:` in der Spec (6.3, E3). Bis dahin baut das PKGBUILD lokal `alpe-shell 1.0` mit dem Stand von 1.1 (Probe, CI); zwischen F1 und dem Sprung melden Dienst und Paket 1.0 (folgt aus dem Entscheid, F1 liegt vor F2). Nachgeführt: 6.2 (`pkgver`-Absatz), Abschnitt 10 (neue Zeile, G1), Meldung in `tests/test_pkgbuild.py`, Abschnitt «Plugins» (`">=1.0"` bis zum Sprung), Kommentar im PKGBUILD; nach der Prüfung auch Nr. 31, Nr. 126, 6.3 und der Absatz zu `~/alpe-plugins`. ~~**Offen:** `tests/test_release.py` koppelt `Brand.version` an den obersten Eintrag in `CHANGELOG.md`; der Sprung-Commit wäre ohne Eintrag 1.1 rot (Optionen im lokalen Bericht)~~ entschieden in Nr. 141 (4): der Sprung-Commit legt nur die Überschrift für 1.1 an |
| 135 | **U2F: eigene `dankshell-u2f` wird nicht abgelöst** (Entscheid des Maintainers vom 26.11.2026, Option (b) der geparkten Frage vom 26.11.; Nachtlauf vom 27.11.2026, Punkt 1.9). Dieselbe Regel wie Nr. 118: Findet `alpe-dienst auth sync` beim **Einschalten** von U2F eine eigene, nicht verwaltete `/etc/pam.d/dankshell-u2f` (ohne den Block von 1.0) und **kein** `/etc/pam.d/alpe-u2f`, schreibt es `alpe-u2f` nicht und meldet das («… is not created, the lock screen keeps using … for security keys»); die Sperre nimmt dann weiter den alten Dienst (`Pam.qml`: `alpe-u2f` vor `dankshell-u2f`). Grund: `alpe-u2f` hat festen Inhalt (`pam_u2f.so cue nouserok timeout=10`), eine eigene `dankshell-u2f` mit eigenem `authfile=`/`origin=` würde sonst durch den Standard abgelöst. Ein verwaltetes `alpe-u2f` wird weiter nachgeführt, eine verwaltete `dankshell-u2f` wie bisher abgelöst; Abschalten unverändert (löscht nur ein verwaltetes `alpe-u2f`, die alte Datei nie). Test: `core/internal/pam/pam_test.go` (zwei neue Fälle), `tests/test_pam_dienste.py` (Pfade von 1.0 nur in `reportLegacyPamFile` und den zwei Meldungen) |
| 136 | **PAM und Richtlinie des Dienstes bei jedem Testlauf** (Entscheid des Maintainers vom 26.11.2026, Option (b) der Prüfung zu 1.6 vom 26.11.; Nachtlauf vom 27.11.2026, Punkt 1.10). `tools/test.sh` hat einen eigenen Schritt «Dienst: PAM und Richtlinie»: `go test -count=1 ./internal/pam ./internal/clipolicy`, **abgeschottet** – eigenes `HOME` und alle `XDG_*` (CONFIG, DATA, STATE, CACHE, RUNTIME) in einem Temp-Ordner, ohne `DBUS_SESSION_BUS_ADDRESS`, `WAYLAND_DISPLAY`, `DISPLAY`; `GOMODCACHE`, `GOCACHE`, `GOPATH` werden vor dem Wechsel von `HOME` mit `go env` festgehalten (Nr. 40); mit `ALPE_SKIP_GO` übersprungen; Temp-Ordner danach entfernt. Weil die CI `tools/test.sh` mit `ALPE_SKIP_GO` ausführt, ruft der Go-Schritt der CI die zwei Pakete zusätzlich auf (dort ist das `HOME` ein Wegwerf-Runner). Test: `tests/test_testsh.py` (führt den Schritt mit einer `go`-Attrappe aus und prüft Argumente, Ordner, `HOME`, alle `XDG_*`, ohne Bus/Display, Caches, Aufräumen, Fehlschlag, Überspringen; CI-Zeile) |
| 137 | **CI: Token, Version im Go-Schritt, kein stilles Überspringen, kora festgenagelt** (Entscheide des Maintainers vom 26.11.2026 zu den geparkten Fragen der Prüfungen zu 2.4 und 1.12 vom 26.11.; Nachtlauf vom 27.11.2026, Punkt 1.11). In `.github/workflows/tests.yml`: (1) `permissions: contents: read` **auf Ebene des Workflows** (der Job `arch-paket` behält seinen eigenen Block). (2) `tests/test_version.py` läuft im Go-Schritt mit (dort ohne `ALPE_SKIP_GO`: `make dev`, Version des gebauten Dienstes, User-Agent). (3) Im Go-Schritt `ALPE_GO_PFLICHT: "1"`: fehlen `go`, `make` oder `git` (oder ist `ALPE_SKIP_GO` gesetzt), sind `tests/test_makefile.py` und `tests/test_version.py` rot statt «übersprungen»; ebenso, wenn `make dist` mangels Git-Repository übersprungen würde. Der statische Check verlangt: `ALPE_SKIP_GO` steht (ohne Kommentare) **nur im ersten Schritt** (`run: bash tools/test.sh`, vor `setup-go`), nicht auf Job- oder Workflow-Ebene; `test_version.py` und `test_makefile.py` genau einmal im Go-Schritt nach `setup-go`; dort `ALPE_GO_PFLICHT`. (4) Job `arch-paket`: `kora-icon-theme` aus dem AUR **auf den Commit `3c8eea0fc119e23eb1bbd2114970302ae55acd50`** festgenagelt (2.0.6-1, «update to 2.0.6», 24.08.2026; gelesen am 26.11.2026, PKGBUILD angesehen: Quelle `github.com/bikass/kora` v2.0.6 mit sha256, `package()` kopiert nur die Themen und die Lizenz), Klon ohne `--depth`, `git checkout <Commit>` vor `makepkg -si`. Dazu die Auflagen der Prüfung zu 1.10 in `tests/test_testsh.py` (`go`-Attrappe abhängig von `$HOME`, CI-Zeile nach dem Schritt-Muster). Test: `tests/test_makefile.py`, `tests/test_version.py`, `tests/test_pkgbuild.py`, `tests/test_testsh.py` |
| 138 | **`CLAUDE.md`, «Dateien ändern»: drei Arten von Ausnahmen, Inhalt der Sitzung bleibt unter der Regel** (Entscheide des Maintainers vom 26.11.2026, Option (b) der Prüfung zu 1.10 vom 26.11., B1 und B2; Nachtlauf vom 27.11.2026, Punkt 1.12). Die Zeile zu den Ausnahmen nennt jetzt «nur diese drei Arten erzeugter Dateien»: Attrappen (`make -C core mocks`), gemessene Grundlinien (`--grundlinie`) und das Standbild der Sperre (`tools/standbild.py`); der Satz zu den Programmausgaben behält Protokolle und Build-/Install-Ergebnisse, nimmt die Belege ausdrücklich dazu («wo sie auch liegen» – der Belegordner ist kein Temp-Ordner) und sagt: **von der Sitzung verfasster oder geänderter Inhalt bleibt unter der Regel, auch in Temp-Ordnern** (Temp-Kopien für Gegenproben, Hilfsdateien); weitere erzeugte versionierte Dateien werden einzeln entschieden (Nr. 122) |
| 139 | **Entscheide des Maintainers vom 26.11.2026 zu geparkten Fragen des Nachtlaufs vom 26.11.2026, nur vermerkt** (Nachtlauf vom 27.11.2026, Punkt 1.13; nichts umgesetzt). (1) **E4:** Die Warnung zum Rückfall auf `/etc/dms/cli-policy.json` (Nr. 119) wird **einmal je Prozess** gemeldet (bisher bis zu dreimal je Start) und in **`alpe-dienst doctor`** genannt (Option (c) der Prüfung zu 1.7 vom 26.11.; Aufteilung in Teil 3 dieses Laufs). **Umgesetzt in E4.5** (Nachtlauf vom 29.11.2026): `clipolicy.EffectiveAdminPath` meldet über ein `sync.Once`, die Prüfung selbst steht in `clipolicy.LegacyAdminInUse` (ohne Meldung); `alpe-dienst doctor` zeigt unter «Config Files» die Zeile `cli-policy.json` (Rückfall als Warnung mit beiden Pfaden, sonst vorhanden bzw. nicht vorhanden). Test: `core/internal/clipolicy/clipolicy_test.go` (genau eine Meldung über mehrere Ladevorgänge), `core/cmd/alpe-dienst/commands_doctor_policy_test.go`. (2) **E4:** `make install` **bricht ab**, wenn unter `PREFIX` eine Kopie des Sperrpakets aus 1.0 liegt (`<PREFIX>/share/plasma/shells/org.alpe.desktop` von 1.0, etwa `~/.local/…` beim Weg ohne Paket), **ausser mit Schalter** (Option (b) der Prüfung zu 1.14 vom 26.11., B3; ergänzt Nr. 125 (3)). **Umgesetzt in E4.7** (Nachtlauf vom 01.12.2026): `make sperrpaket` legt die Marke `alpe-sperrpaket` (mit der Version) neben `metadata.json`, das unverändert bleibt; `make install` prüft als ersten Schritt `$(DESTDIR)$(PREFIX)/share/plasma/shells/org.alpe.desktop` – ohne Marke Abbruch ohne eine Datei zu schreiben, `ALT_SPERRPAKET=ueberschreiben` ersetzt die Kopie ganz; Test `tests/test_makefile.py`, `tests/test_version.py`. (3) **CI-Job `arch-paket`:** Nach dem ersten Lauf auf GitHub wird **`namcap` zur Schranke** (Abbruch bei «E:»-Befunden mit Ausnahmeliste) und die **Dateiliste des Pakets gegen 6.1** geprüft (Optionen (1b) und (2b) der Prüfung zu 2.4 vom 26.11.; ergänzt Nr. 127) |
| 140 | **Probe des PKGBUILD mit makepkg und namcap** (Nachtlauf vom 27.11.2026, Teil 2). `make dist` in einen Temp-Ordner, `makepkg` ohne `-s`/`-i`/`-d` am PC: gebaut, `check()` (57 Go-Pakete) grün; Dateiliste = 6.1 (1457 Dateien, darunter 77 Lizenztexte unter `vendor/`), keine gemeinsame Datei mit `dux-shell`. `namcap` PKGBUILD: nur «Missing Maintainer tag» (kein Name im Repository; setzt der Maintainer im AUR). `namcap` Paket: **ein «E:» behoben** – das Sperrpaket (`CapsLock.qml`) importiert `org.kde.plasma.private.keyboardindicator` aus `plasma-workspace` → `optdepends` «plasma-workspace: Sperre unter KDE …» (6.2; unter Fedora bei E3 entsprechend `Recommends`, Paketname dort bestätigen). Übrige «W:»: `qs.*`-Module (Selbstbezüge, falsch positiv), «may not be needed» für Abhängigkeiten, die namcap nicht sieht, fehlendes FULL RELRO (Go ohne cgo), Python/bash. `namcap` endet auch bei «E:» mit 0 (gemessen). Das Lizenzfeld braucht kein ISC (nur der nicht gelinkte AVL-Baum in `emirpasic/gods`; gefolgert aus `go list -deps`). Gelinkt ist auch `sergi/go-diff` (über go-git), dessen `APACHE-LICENSE-2.0` in der Modulwurzel `go mod vendor` nicht übernimmt – ~~fehlt im Paket (offen, lokaler Bericht)~~ seit Nr. 145 im Archiv und im Paket. Test: `tests/test_pkgbuild.py` (über die Liste in 6.2) |
| 141 | **Entscheide des Maintainers vom 28.11.2026 zu geparkten Fragen des Nachtlaufs vom 27.11.2026 und Befunde vom Mac zu E3, nur vermerkt** (Nachtlauf vom 28.11.2026, Punkt 0.2; nichts umgesetzt). (1) **Suchindex `soundLogin` bleibt** (Option (a) der Prüfung zu 1.1 vom 27.11.; Vermerk in `offene-faelle.md`, «Vermerke vom 28.11.2026»). (2) **Symbol `deployed_code` für AppImage bleibt** (Option (a) der Prüfung zu 1.2 vom 27.11.; zu Nr. 129). (3) **Hyprland-Zeichen:** Punkt 1.3 vom 27.11. (Grösse der Vorlage `hyprland_short.svg` an der Datei oder in der Darstellung) **entfällt**; das Zeichen wird durch ein neutrales Symbol der mitgelieferten Symbolschrift ersetzt, auf Arch und Fedora gleich (Nachtlauf vom 28.11.2026, Teil 2.2). (4) **Versionssprung** (zu Nr. 134): Der Sprung-Commit legt in `CHANGELOG.md` **nur die Überschrift für 1.1** an, Inhalt und Datum kommen in G1 (Option (a) der Prüfung zu 1.8 vom 27.11.; damit bleibt `tests/test_release.py` auf dem Sprung-Commit grün). (5) **Rückfälle auf `dankshell`/`dankshell-u2f`** in `Pam.qml` (Frist «Umzug-Ende») fallen erst weg, wenn `alpe-dienst doctor` den Fall «eigene alte Datei, keine neue» meldet (Option (a) der Prüfung zu 1.9 vom 27.11.; zu Nr. 118 und 135). (6) **Einfügen aus dem Zwischenablage-Verlauf unter KWin** gilt als ungeprüft, der Maintainer misst es am PC (`offene-faelle.md`, «Vermerke vom 28.11.2026»). (7) **`plasma-workspace` bleibt in `optdepends`**; Zweck-Text genauer «Anzeige der Feststelltaste auf der KDE-Sperre» (PKGBUILD und 6.2, mit dem nächsten Commit, der das PKGBUILD ändert; zu Nr. 140). (8) **E3, Befunde vom Mac** (Nachtlauf vom 27.11.2026 am Mac, Bericht nicht im Repository): Fedora 45 hat `matugen` 3.1.0 aus `rust-matugen`; `jemalloc` aus Fedora ist für Seiten bis 64 KiB gebaut und läuft auf 16-KB-Seiten; Lizenzfeld von `quickshell` nach dem Quelltext `LGPL-3.0-only AND BSD-3-Clause AND HPND-sell-variant AND MIT`; ~~`matugen` wird im COPR mit Netz und `cargo build --locked` gebaut~~ (ersetzt durch Nr. 147 (6): ohne Netz, mit vendortem Crate-Archiv); das SRPM wird bis G1 von Hand hochgeladen, danach `.copr/Makefile` mit `spectool -g`; `%changelog` behält die neutrale Adresse; die übrigen `optdepends` stehen in der Spec als `Suggests`, für Energieprofile `(power-profiles-daemon or tuned-ppd)`; COPR nimmt nur Material unter Lizenzen aus Fedoras Liste; fremde COPRs mit `quickshell` und `matugen` konkurrieren über EVR – **für F1: fremde Repos beim Umzug nennen** (Abschnitt 10, F1); ~~`entwicklung/pageharness/kuerzel_last.py` ist am Mac schon auf `346312b` rot, Ursache unbekannt~~ (Ursache gefunden und behoben: V1 im Nachtlauf vom 29.11.2026, `QT_LOGGING_RULES`; `offene-faelle.md`, «Vermerke vom 28.11.2026»). (9) **CI-Job im Fedora-Container** (`rpmbuild -bb`, `rpmlint`) ist ein **eigener Punkt vor G1** (Abschnitt 10, G1). (10) **Überschrift von «Stand»** nennt den aktuellen Halt und wird **bei jedem Halt nachgeführt** (Option (b) der geparkten Frage zu 0.1 vom 27.11.) |
| 142 | **Logo und Zeichen von Alpe unter CC-BY-SA-4.0** (Entscheid des Maintainers vom 28.11.2026; Nachtlauf vom 28.11.2026, Punkt 2.1). Alle Dateien, die bisher unter der eigenen Kennung `LicenseRef-Alpe-Logo` standen – `assets/logo/logo/` (`alpe-zeichen`, `alpe-logo-hell`, `alpe-logo-dunkel`, `alpe-avatar`, `alpe-social` als SVG und PNG, `erzeugen.py`), `shell/Alpe/Widgets/LogoShape.js` und die daraus erzeugten `shell/assets/alpe-zeichen.svg`, `shell/assets/alpe-zeichen-akzent.svg`; installiert auch als Symbol der App-ID –, stehen unter **CC BY-SA 4.0**, Urheberangabe **«Alpe-Projekt»**. Die eigene Kennung verschwindet aus `license=()` (6.2), `License:` (6.3), `NOTICE` und den Tests; der Text der eigenen Bedingungen («Rechte beim Maintainer», «Erlaubt: … um Alpe zu bezeichnen») ist aus `NOTICE` entfernt, unter `LICENSES/` lag keiner. `NOTICE` trägt den Satz «Name und Zeichen kennzeichnen dieses Projekt; wer eine veränderte Fassung verbreitet, wird gebeten, sie nicht als Alpe auszugeben.» CC-BY-SA-4.0 stand schon im Feld (Harmony 2), die Zahl der Kennungen sinkt auf 12. Im selben Commit der Zweck-Text von `plasma-workspace` (Nr. 141 (7)). `packaging/fedora/LIESMICH.md` nennt die alte Kennung noch (gehört dem Mac). Test: `tests/test_lizenzen.py` (Abschnitt in `NOTICE`, keine alte Kennung in PKGBUILD, Spec, `NOTICE`, `LICENSES/`, `tests/`), `tests/test_pkgbuild.py` und `tests/test_spec.py` über 6.2. **Ergänzt (Entscheid vom 29.11.2026, Nachtlauf vom 03.12.2026, Teil 2.3):** Der Code des Logos – `assets/logo/logo/erzeugen.py` und `shell/Alpe/Widgets/LogoShape.js` – steht unter **MIT** wie der übrige Code von Alpe; CC BY-SA 4.0 gilt nur für die Bilddateien (SVG, PNG, die erzeugten `shell/assets/alpe-zeichen*.svg`). `NOTICE` nennt die beiden in einer eigenen Zeile «Code:», ihre Köpfe sagen dasselbe; MIT steht schon im Lizenzfeld. Test `tests/test_lizenzen.py` |
| 143 | **Hyprland ohne fremdes Zeichen, neutrales Symbol aus der Symbolschrift** (Entscheid des Maintainers vom 28.11.2026; Nachtlauf vom 28.11.2026, Punkt 2.2; ersetzt die geparkte Frage 1.3 vom 27.11., Nr. 141 (3)). `shell/assets/hyprland.svg` (ARR nach der Markenrichtlinie von hyprwm, nicht die offizielle Vorlage) ist entfernt; auf Arch und Fedora gleich. **Gewählt (umstossbar wie bei AppImage, Nr. 129):** `team_dashboard` aus Material Symbols Rounded (in der TTF belegt: Ligatur und Glyphenname; ein in Kacheln geteiltes Fenster, passend zu einem kachelnden Compositor; in der Shell vorher nirgends benutzt – andere Kandidaten wie `dashboard`, `grid_view`, `view_quilt`, `window` stehen schon für anderes). **Stellen:** das Logo im Modus «compositor» – Starter-Knopf in Leiste und Dock, Starter-Fläche und Punkt der Island (`shell/Widgets/LauncherLogo.qml`: `compositorGlyph` statt `compositorSource`, `AlpeIcon` in der Farbe der Einstellung oder der Leiste; unter KWin wie bisher leer) und Prozessliste (`ProcessIcons.js`: Zeile Hyprland mit `glyph` statt `logo`; `ProcessListMetrics.appGlyph()`; ein Prozess mit Symbol übernimmt kein Symbol einer Eltern-App, wie vorher mit der Datei; `ProcessRow.qml`/`ProcessDetailStrip.qml` zeichnen das Symbol statt des Anfangsbuchstabens). `NOTICE`: Eintrag entfernt, Satz zum Symbol bei den Zeichen Dritter. `tests/test_werte.py`: Textdateien mit anderer Endung nach dem Merge von E3 50 (`.rpmlintrc`), jetzt 49 – die Untergrenze bleibt 49 (~~49 → 48~~, berichtigt nach der Prüfung); `tests/test_svg.py`: eigene SVG 20 → 19. Im Modus «compositor» wirken Helligkeit und Kontrast nicht mehr (Regler bleiben sichtbar, wie im Modus «alpe»). Die Teile der geparkten Lösung vom 27.11. bleiben im lokalen Belegordner liegen. Test: `shell/tests/compositor-glyph.test.mjs` (Glyphe in der TTF über die Tabelle `post`, nur an den zwei Stellen benutzt, Datei und Verweise weg, Zeilen und Logik der Prozessliste, Starter-Logo), `tests/test_lizenzen.py` |
| 144 | **`matugen >= 4.1`** (Entscheid des Maintainers vom 28.11.2026; Nachtlauf vom 28.11.2026, Punkt 2.4). **Begründung:** Das ausgelieferte Design setzt `matugenSourceMode` «lightness» (`design/kde/settings.json`); der Dienst gibt die Quellwahl mit `--prefer` an matugen weiter, und `--prefer` gibt es erst ab matugen 4.1 (`core/internal/matugen/matugen.go`: `matugenSupportsPrefer`; mit 4.0.x fällt die Quellwahl still auf die dominante Farbe zurück, 3.x kennt auch `--source-color-index` nicht). **Upstream belegt** (Prüfung vom 28.11.2026): `--prefer` kam mit matugen **4.1.0** (22.03.2026; `CHANGELOG.md` am Tag v4.1.0: PR #264 «feat/prefer-color-option»; `src/util/arguments.rs` hat am Tag v4.0.0 kein `prefer`, am Tag v4.1.0 schon); `--source-color-index` mit 4.0.0. PKGBUILD `depends` `'matugen>=4.1'`, Spec `Requires: matugen >= 4.1` (Fedora 45 hat nur 3.1.0 aus `rust-matugen`; das eigene COPR baut `matugen`, Nr. 141 (8)), Plan 6.2 und 6.3. Test: `tests/test_pkgbuild.py` (genau `matugen>=4.1`, gleiche Grenze wie `matugenSupportsPrefer` im Dienst, Design setzt einen Modus mit `--prefer`; über die Liste in 6.2), `tests/test_spec.py` (genau einmal `matugen >= 4.1`, wie in 6.3) |
| 145 | **Lizenztexte der Go-Module vollständig** (Entscheid des Maintainers vom 28.11.2026; Nachtlauf vom 28.11.2026, Punkt 2.5 und Auflagen der Prüfung dazu; erweitert Nr. 131, ersetzt die geparkte Frage «Weitere Lizenz-Metadateien» und den offenen Punkt zu go-diff aus dem Nachtlauf vom 27.11.). (1) `make install` legt aus `core/vendor/<Modul>/` **alle Dateien mit den neun Präfixen** von `go mod vendor` ab – AUTHORS, CONTRIBUTORS, COPYLEFT, COPYING, COPYRIGHT, LEGAL, LICENSE, NOTICE, PATENTS. ~~wie go ohne Rücksicht auf Gross- und Kleinschreibung~~ **Berichtigt nach der Prüfung (an `cmd/go/internal/modcmd/vendor.go` nachgeschlagen):** go nimmt aus den Elternordnern bis zur Modulwurzel nur Namen, die **gross geschrieben** mit einem Präfix beginnen («insisting on capitalized file names»), und aus den Paketordnern alle Dateien (ausser `*_test.go`); `make install` sucht **bewusst ohne Rücksicht auf Gross- und Kleinschreibung** (`find -iname`, Obermenge: auch ein `License` im Paketordner kommt mit) und **ohne Go-Quelltext** (`! -name '*.go'`; `license.go` ist Code). Heute liegt keine klein geschriebene solche Datei im vendor-Baum. Neu dabei u. a. `PATENTS` der `golang.org/x`-Module und von `ProtonMail/go-crypto`, `AUTHORS` von `golang/freetype` (auf die `NOTICE` verweist), `AUTHORS`/`CONTRIBUTORS` von `go-diff`; zusammen 94 Dateien (vorher 77). (2) **`github.com/sergi/go-diff`** (v1.4.0, gelinkt über go-git): MIT, dazu der volle Text der Apache License 2.0 des Originals von Google in `APACHE-LICENSE-2.0` (README des Moduls, «Copyright and License»). `make dist` legt die Datei aus dem Modul-Cache unverändert nach `core/vendor/github.com/sergi/go-diff/APACHE-LICENSE-2.0` (Muster der FTL, Nr. 114; Variablen `GODIFF`, `GODIFF_VENDOR`), `make install` nimmt sie mit nach `licenses/alpe-shell/vendor/…`. `NOTICE` nennt go-diff mit Fassung, Einbindung (`core/internal/gitssh/gitssh.go`, `core/internal/plugins/plugin.go`), Urhebern und beiden Lizenzen; Abschnitt 3 hat eine Zeile dazu. Lizenzfeld unverändert (Apache-2.0 und MIT stehen schon drin). Spec: `%license %{lizenzdir}/vendor/` deckt die neuen Dateien als Ordner ab (Nr. 141, 1.2). 6.1 nachgeführt. Test: `tests/test_makefile.py` (Erwartung: Name beginnt ohne Rücksicht auf die Schreibweise mit einem Präfix, ohne `*.go`, dazu go-diff; genau diese Dateien bytegleich und 0644; ausdrücklich `freetype/AUTHORS`, ein `golang.org/x/…/PATENTS`, go-diff `LICENSE` und `APACHE-LICENSE-2.0` = Modul-Cache; Archiv enthält die Apache-Datei unverändert; zwei künstliche Dateien im Paketordner des entpackten Archivs: `License.txt` kommt mit, `license.go` nicht), `tests/test_lizenzen.py` (Eintrag in `NOTICE` mit Fassung aus `go.mod`, beiden Lizenzen, Orten, jeder Datei, die go-git einbindet; Makefile-Zeilen) |
| 146 | **Zweck-Text von `wtype`** (Entscheid des Maintainers vom 28.11.2026, Option (b) der Prüfung zu 1.7 vom 27.11.; Nachtlauf vom 28.11.2026, Punkt 2.6). «Texteingabe für eigene Befehle und fremde Plugins (nur Hyprland)» – KWin bietet `zwp_virtual_keyboard_v1` nicht an (KDE-Bug 497774), «Plugins» meint fremde Plugins (Alpe selbst ruft `wtype` nicht auf, Nr. 133). PKGBUILD `optdepends`, Plan 6.2 und 6.3; in der Spec als Kommentar direkt über `Recommends: wtype`. Dazu die Hinweise der Prüfung zu 2.4: `tests/test_pkgbuild.py` prüft den Modus des Designs gegen `matugenPreferValues` in `core/internal/matugen/sourcecolor.go` (statt «nicht dominant»), `tests/test_spec.py` vergleicht `matugen >= 4.1` mit der Liste `Requires: …` in 6.3 (statt mit dem ganzen Abschnitt). Test: `tests/test_pkgbuild.py` (genau ein Eintrag `wtype:` mit diesem Text), `tests/test_spec.py` (Kommentar über der Zeile) |
| 147 | **Entscheide des Maintainers vom 28.11.2026 abends zu geparkten Fragen des Nachtlaufs vom 28.11.2026 und zu E3, nur vermerkt** (alle Einordnung A; Nachtlauf vom 29.11.2026, Punkt 0.1). (1) **Merge-Weg** (Option (b) der Prüfung zu 1.1 vom 28.11.): Bei einem Merge gilt `git merge --no-commit`, dann `git diff --cached --name-status` gegen die Liste der Gegenseite, dann `git commit -F`; Beleg `git show -m --first-parent --name-status`. Aufgenommen in `CLAUDE.md` («Git und GitHub») und bei Nr. 72. (2) **`-iname` bei den Lizenztexten der Go-Module bleibt** (Option (a) der Prüfung zu 2.5; Nr. 145). (3) **Symbol `team_dashboard`** (Nr. 143): Der Maintainer sieht es sich beim nächsten Test am Mac an (Option (a)). (4) **Snapcraft-Zeichen wird neutral wie AppImage** (Option (b) der Klärung 2.3 vom 28.11.; Nr. 129), **Flatpak bleibt** (Nr. 130 (1)); vorgesehen im Nachtlauf vom 29.11.2026, Teil 2, nur wenn Platz bleibt. (5) **`alpe-dienst doctor` meldet ein `matugen` unter 4.1 als Hinweis** («Quellwahl des Designs nicht verfügbar»; Option (b) der Prüfung zu 2.4; zu Nr. 144); vorgesehen in E4.14c (Go-Teil von doctor, zusammen mit dem fehlenden Klangthema `sounds/freedesktop/stereo` als optionale Funktion). (6) **E3:** `matugen` wird im COPR **ohne Netz** gebaut, mit einem vendorten Crate-Archiv als zweite Quelle – das ersetzt den Entscheid «mit Netz» aus Nr. 141 (8). Das Release der eigenen COPR-Pakete liegt **strikt über dem höchsten bekannten fremden Release**; vor jedem Hochladen wird das geprüft. `quickshell` wird nach jeder Qt-Aktualisierung neu gebaut. `plasma-workspace` steht in der Spec als `Recommends: (plasma-workspace if kwin)` (zu Nr. 140, 141 (7)). Je Paket eine eigene `rpmlintrc`, `rpmlint` immer mit `-r`. Der Bau von `alpe-shell`, `quickshell` und `kora` in `mock` auf `fedora-45-aarch64` ist am 28.11.2026 am Mac gelungen, `matugen` steht aus (überholt durch Nr. 148 (4): auch `matugen` baut). Fedoras `jemalloc` meldet im Chroot 64-KiB-Seiten (zu Nr. 141 (8)). Die Spec ändert der Mac (Zweig `phase-a-e3`). (7) **Weitere Entscheide desselben Abends** stehen im Auftrag zum Nachtlauf vom 29.11.2026, Teil 2 (lokaler Bericht); sie werden mit dem Commit vermerkt, der sie umsetzt |
| 148 | **Entscheide des Maintainers vom 28.11.2026 abends zu geparkten Fragen des Nachtlaufs vom 29.11.2026 und Stand von E3 vom Mac, nur vermerkt** (alle Einordnung A; Nachtlauf vom 30.11.2026, Punkt 0.1). (1) **`maclock.sh undo`** (Option (c) der Prüfung zu E4.8b vom 29.11.; zu Nr. 57): `undo` spielt eine Datei nur zurück, wenn ihr heutiger Inhalt genau dem entspricht, was `apply` aus der Sicherung erzeugen würde; sonst nennt es die Datei und lässt sie stehen; nur für Dateien, die `apply` bearbeitet. Keine Sicherung wird angefasst. Umgesetzt in E4.8b-2 (Nachtlauf vom 30.11.2026; `undo` im Python-Teil von `tools/maclock.sh`, Test `tests/test_maclock.py`). (2) **Marken «umzug-ende» bei `alpe restart`** werden mit E4.18 entschieden, wie in 6.6 vermerkt. (3) **Regel «nichts unter `~/.claude`»** der Nachtläufe gilt ohne die Sitzungsdateien, die Claude Code selbst anlegt. (4) **E3, Stand vom Mac (28.11.2026 abends):** `alpe-shell`, `quickshell`, `kora-icon-theme` und `matugen` bauen in `mock` auf `fedora-45-aarch64` ohne Netz; `rpmlint` je Paket mit eigener `rpmlintrc` ohne Fehler (zu Nr. 147 (6)). Die Spec hat `%dir %{lizenzdir}`, den `%check` mit kurzem Laufzeitordner und `Recommends: (plasma-workspace if kwin)`; KWin heisst unter Fedora 45 `kwin` (6.3). Das RPM legt `README.md` und `CHANGELOG.md` als `%doc` ab (Fedora-Zusatz, 6.1). Das Crate-Archiv von `matugen` wird mit `cargo vendor-filterer` nur für die zwei Linux-Ziele erzeugt (macht der Mac). Nach einer reinen Kommentaränderung an einer Spec genügt ein Diff-Beleg statt eines Neubaus. (5) **F1, offene Punkte** (nicht jetzt geändert; Abschnitt 10, F1): Plan 7.4 Schritt 6 nennt `*.vor-alpe` unter `~/.config/hypr` nicht bei den Sicherungen, die F1 nicht umschreibt; `IgnorePkg` mit dem Paket von 1.0 in `/etc/pacman.conf` bleibt nach dem Umzug stehen, der Umzug soll es nennen |
| 149 | **Entscheide des Maintainers vom 28.11.2026 spät abends zu geparkten Fragen des Nachtlaufs vom 30.11.2026 und Stand von E3 vom Mac, nur vermerkt** (alle Einordnung A; Nachtlauf vom 01.12.2026, Punkt 0.1). (1) **`bash -n` auch für `packaging/*/*.sh`:** `tools/test.sh` prüft die Skripte unter `packaging/` mit (Stück V2, in der ersten Gruppe des Nachtlaufs vom 01.12.2026). (2) **`maclock.sh undo`** (zu Nr. 148 (1)) endet weiter mit 0, auch wenn Dateien stehen bleiben; es erkennt das Ergebnis von `maclock.sh` 1.0 (`dms ipc call lock lock`) nicht, das wird dokumentiert (E4.17). (3) **`alpe restore`** (zu E4.8d, 6.6, Nr. 57) lässt zusätzlich `~/.config/alpe/plugins.beiseite/` aus und überall die Namensmuster aus 7.4 Schritt 6 (`.alpe-backups`, `.dms-backups`, `*.vor-alpe`, `*.vor-alpe-1.1`, `*.vor-umzug`, `*.bak`, `*.dms-backup`, `*.alpe-backup`) – Stück E4.8d-2, vor E4.16. (4) **`layout.vorher.json`** (zu E4.8c, Nr. 57) liegt neu unter `~/.local/state/alpe/`; beim ersten Lauf wird eine vorhandene aus `~/.cache/alpe` dorthin kopiert, nie verschoben; der alte Ort wird erst mit «Umzug-Ende» abgeräumt. Ein weiteres `lockscreen.sh hyprlock DATEI` sichert das jetzige Layout in eine neue Datei mit Zeitstempel, wenn es von allen vorhandenen Sicherungen abweicht; bestehende werden nie angefasst – Stück E4.8c-2, nach E4.11. (5) **`alpe entfernen` und die Unit von 1.0** (zu E4.15a, 6.6): Unter Hyprland hält `alpe entfernen` auch die Unit von 1.0 an, nur wenn sie läuft und erst am Schluss, zwischen Marken «umzug-ende» (Entscheid zu den Marken mit E4.18, wie Nr. 148 (2)). Ohne `--ja` und mit einem Terminal an stdin fragt es vor dem Anhalten «Enter drücken, um Alpe anzuhalten» – Stück E4.15a-2. (6) **`alpe entfernen` und fastfetch** (zu E4.8a, Nr. 57): `fastfetch/config.json*.vor-alpe` wird nur zurückgespielt, solange `fastfetch/alpe-logo.txt` existiert; die echte `.vor-alpe` hat Vorrang vor `programme/fastfetch` aus der `design-sicherung`, damit fastfetch wie vor Alpe zurückkommt – Stück E4.8a-2; geht der zweite Teil nicht sauber und testbar, wird nur er geparkt. (7) **`alpe entfernen --alles`** nennt auch das Paket `alpe-shell` in der Anzeige (mit E4.15c; 6.6). (8) **E3, Stand vom Mac:** Im gefilterten Crate-Archiv von `matugen` bleibt die eine Datei `psm-0.1.25/src/arch/wasm32.o`; sie wird hingenommen. Das COPR `alpe-shell/alpe` ist angelegt; `quickshell` 0.3.2-5, `kora-icon-theme` 2.0.6-1 und `matugen` 4.2.0-2 sind am 28.11.2026 hochgeladen. Die Paketnamen `sound-theme-freedesktop` und `wireplumber` (liefert `/usr/bin/wpexec`) sind am Mac am 26.11.2026 mit `rpm` bestätigt (6.3). Die Korrektur V1 für `kuerzel_last.py` (Nr. 147) ist am Mac bestätigt (vier Läufe mit Rückgabewert 0, `tools/test-commit.sh` grün). (9) **F1, offene Punkte** (nicht jetzt geändert; Abschnitt 10, F1): `maclock.sh undo` von 1.1 spielt ein `apply` von 1.0 und von F1 umgeschriebene Dateien nicht zurück; `install.sh` Z. 124 überschreibt eine liegengebliebene `~/.local/bin/alpe.vorher` (`mv`; seit E4.8a bleibt sie nach `alpe entfernen` liegen); 7.2 Schritt 9 nennt noch «dann `sudo pacman -Rns …`» (seit E4.15b zeigt `alpe entfernen` die Pakete nur an, 6.6) |
| 150 | **Entscheide des Maintainers vom 29.11.2026 zu geparkten Fragen des Nachtlaufs vom 01.12.2026, nur vermerkt** (alle Einordnung A; Nachtlauf vom 02.12.2026, Punkt 0.1). (1) **`alpe entfernen --alles` und `~/.config/hypr/alpe`** (Option (i) der Prüfung zu E4.15c, 6.6) bleibt wie umgesetzt: Der Ordner geht nur, wenn ihn ausser Sicherungen nichts einbindet. Bleibt er, nennt das Skript die älteste Sicherung der `hyprland.lua` unter `~/.config/hypr/.alpe-backups/` zum Zurückspielen von Hand; es spielt sie nicht selbst zurück (mit E4.17 oder dem nächsten Commit an `tools/entfernen.sh`). (2) **Namen bleiben:** Der Unterbefehl heisst weiter `alpe-dienst shell-path`; `alpe doctor dienst` und `alpe doctor pakete` bleiben eigene Aufrufe; die Marke des Sperrpakets heisst weiter `alpe-sperrpaket`, und «ohne Marke» bleibt die Erkennung einer Kopie aus 1.0 (Nr. 139 (2), Option (a) der Prüfung zu E4.7, Teil (3)); bis E4.11 trifft «ohne Marke» auch eine Kopie aus `lockscreen.sh install` von 1.1 – die Texte dazu werden berichtigt, E4.11 (keine Nutzerkopie mehr) schliesst die Lücke. (3) **Desktop-Datei mit festem Pfad:** `io.github.alpe_shell.Alpe.desktop` bekommt `Exec=/usr/bin/alpe start`; das Makefile schreibt `/usr/bin/` auf `PREFIX/bin/` um wie bei der Unit (Option (b) der Prüfung zu E4.3b). Das berichtigt Nr. 125 (1) – Stück E4.3c. (4) **`alpe kde ein`** bricht ohne übernommene Einstellungen von 1.0 weiter ab (seit E4.12a); für F1 vermerkt: Es ruft den Umzug nicht selbst auf. (5) **`alpe design apply`** bricht mit Meldung ab, wenn der eigene Prozess laut `/proc/self/cgroup` in `alpe.service` läuft (Option (a) der Prüfung zu E4.12a) – Stück E4.12d. (6) **fastfetch ohne eigene Einstellung vor Alpe** (`fastfetch/alpe-logo.txt` da, keine `.vor-alpe`; zu Nr. 149 (6)): `alpe entfernen` übergeht `programme/fastfetch` und entfernt die `config.jsonc` von Alpe (Option (b) der Prüfung zu E4.8a-2) – Stück E4.8a-3. (7) **Drop-in `alpe.service.d/kde.conf`** mit `QT_QPA_PLATFORMTHEME=kde`: `alpe kde ein` legt ihn an, `alpe kde aus` entfernt ihn – Stück E4.12c; vorher werden 2.2 (Tabelle) und 7.4 Schritt 7 gelesen, bei einem Widerspruch wird das Stück mit Optionen geparkt. (8) **F1, offene Punkte** (nicht jetzt geändert; Abschnitt 10, F1): `tools/umzug.py` muss in `TOOLS` des Makefiles, ohne Terminal und innerhalb von `TimeoutStartSec` fertig werden, und `alpe start` prüft nach dem Umzug nochmals, ob `settings.json` da ist; der Umzug ersetzt oder entfernt `~/.local/bin/alpe` von 1.0, behandelt eine Nutzerkopie des Sperrpakets ohne Marke und schreibt auch Lua-Dateien unter `~/.config/hypr` um (am Mac steht `dms ipc call lock lock` in `hypr/dms/binds.lua`); `*.vor-alpe` fasst er nie an (am Mac liegt `hyprlock.conf.vor-alpe`). (9) **Für die echten Tests** (Abschnitt 10, Schlussabsatz nach «Halte»): Das Umschalten unter KDE über `systemd-run` (E4.12a, `alpe entfernen`, `alpe kde aus --jetzt`, `alpe kde plasma-jetzt`) ist nur mit Attrappen geprüft |
| 151 | **Entscheide des Maintainers vom 29.11.2026 (nach dem Halt auf `35ee317`) zu geparkten Fragen des Nachtlaufs vom 02.12.2026** (alle Einordnung A; Nachtlauf vom 03.12.2026, Punkt 0.3; umzusetzen in den Stücken N1–N5). (1) **`alpe einrichten` schaltet die Sitzung nie um** (B1 zu E4.13, Option (c)): kein `kde ein`, kein `systemd enable`; es zeigt den Zustand und nennt den Befehl. Das Umschalten bleibt bei `alpe kde ein`, `alpe systemd enable` und bei `get.sh`, das vorher fragt (F2). Die Kürzel setzt es nur einmal, mit einer Marke nach Erfolg (B2 zu E4.13, Option (b)) – Stück N2. (2) **`alpe.service` setzt `ALPE_DISABLE_HOT_RELOAD=1`** (B1 zu E4.10, Option (b); zu Nr. 101); `entwicklung.conf` von `alpe entwicklung ein` schaltet es wieder ein; `alpe update` nennt im Paketweg danach «alpe restart» – Stück N3. (3) **`alpe restore` ruft nach dem Entpacken `daemon-reload`**; `alpe backup` packt `alpe.service.d/entwicklung.conf` und `layout.vorher*.json` nicht ein, `alpe restore` entpackt nie darüber (B1 zu E4.16, Optionen (a) und (c); B2 zu E4.8c-2, Option (a)) – Stück N1. (4) **`alpe entfernen` entfernt `alpe.service.d/entwicklung.conf`**, wenn sie die Kopfzeile von `alpe entwicklung` trägt, dann `daemon-reload`; `alpe doctor dienst` meldet einen Drop-in, dessen `ALPE_DIENST` oder `ALPE_SHELL_DIR` nicht existiert (Frage zu E4.9, Optionen (a) und (b)) – Stück N4. (5) **Sicherungsnamen dauerhaft** (B2 zu E4.18, Option (c)): Die Sicherungsnamen in `SICHERUNGEN` (`tools/entfernen.sh`) und `RESTORE_SKIP_NAMEN` (`tools/alpe`) bekommen in `tools/namen-ausnahmen.txt` einen Eintrag «dauerhaft»; die Marken «umzug-ende» dort entfallen. Die Zeilen-Ausnahmen mit Frist Umzug-Ende bleiben, ihr Grund wird berichtigt, die Zeile für `tools/backend.sh` entfällt (B1 zu E4.18, Option (a)) – Stück N5. (6) **So bleibt es:** fehlende freedesktop-Klänge sind in `alpe-dienst doctor` eine Warnung (Frage zu E4.14c, Option (a)); die Ladeprüfung bleibt vom Fallenordner ausgenommen (Frage zu Teil 0 vom 02.12., Option (a)); die PFAD-Vorgabe von `alpe entwicklung ein` bleibt (Repository des Befehls, sonst `~/alpe`; Frage zu E4.9, Option (a)). (7) **F1, offene Punkte** (nicht jetzt geändert; Abschnitt 10, F1): Die `hyprland.lua` von vor Alpe liegt bei Nutzern von 1.0 unter `~/.config/hypr/.dms-backups/` (Frage des Prüfers zu E4.8a-3, Option (a)); `install.sh` bricht unter KDE ohne Sperrpaket ab (seit E4.11, B1 zu E4.11 Option (a)); der Umzug kopiert `~/.cache/alpe/layout.vorher.json` einmal nach `~/.local/state/alpe` (B1 zu E4.8c-2, Option (a)); ein Nutzer von 1.0 mit dem `tools/alpe` von 1.1 in `~/alpe` bekommt bei `alpe update` «nicht im Entwicklungsmodus»; `make install` mit `PREFIX` im Home ersetzt `~/.local/bin/alpe` von 1.0 ohne Sicherung; `alpe einrichten` ruft den Umzug nicht selbst auf. (8) **Vom Mac bestätigt (29.11.2026):** systemd 262.1; Pakete von 1.0 `dms`, `dms-cli`, `dgop` (kein `dms-shell`); `dnf repoquery --installed --qf` mit `from_repo` liefert die erwartete Form, kora stammt dort aus einem fremden COPR; coreutils 9.11 |
| 152 | **Entscheide des Maintainers vom 29.11.2026 (nach dem Halt auf `ac84018`) zu den Fragen 1–14 vor dem ersten F1-Stück** (alle Einordnung A; Nachtlauf vom 04.12.2026, Punkt 0.1; Fragen, Optionen und Empfehlungen aus der Aufteilung von F1 im Nachtlauf vom 03.12.2026, jetzt 7.9 und 7.10; Abschnitt 7 danach berichtigt: 7.1, 7.2 Schritte 3, 5, 6, 7, 9, «Rückweg», «Sicherheitsnetz», 7.5). (1) **Testdaten** (Option (a)): erfundene Bäume nach der Bestandsliste 7.9, nichts vom echten System im Repository (7.5). (2) **Auslöser** (a): Den vollen Umzug löst nur `alpe umzug` aus, dazu der Übergang über `install.sh` und `alpe update` im Repository von 1.0; `alpe start` ruft nur `--nur-dateien`; `alpe einrichten`, `alpe kde ein` und `alpe doctor` nennen den Befehl (7.1). (3) **Sitzung** (a): Der Umzug schaltet die Sitzung um (Unit von 1.0 aus, `alpe.service` über die `wants`-Verweise ein); er startet und stoppt Units nur mit `--jetzt`, an einem Terminal und nach Rückfrage (7.2 Schritt 7). (4) **Kürzel unter KDE** (a mit b, Empfehlung nach der Abwägung des Prüfers): Der Umzug meldet die Aktionen von 1.0 sofort ab und merkt sich die Tasten im Protokoll; die Shell setzt die gemerkten Tasten beim ersten Start als `alpe.service` selbst, sobald ihre Aktionen angemeldet sind, und vermerkt es im Protokoll; eine Taste wird nie doppelt vergeben (7.2 Schritt 6). (5) **`~/.local/bin/alpe` von 1.0** (a): Verweis ins Archiv, dann entfernen; `alpe.vorher` und `dms.vor-alpe` bleiben liegen und werden genannt (7.2 Schritt 9). (6) **Eigener Bau aus 1.0** (a): Ein Drop-in auf `~/dux-shell`, `~/alpe/shell` oder einen lokalen Dienst wird nur genannt und kommt ins Archiv; der Umzug baut nichts und ruft `alpe entwicklung` nicht auf (7.2 Schritt 7). (7) **Fremde Drop-ins an der Unit von 1.0** (a, mit dem Nachtrag des Prüfers): Übersetzt wird nur `QT_QPA_PLATFORMTHEME=kde` nach `alpe.service.d/kde.conf`, genau mit dem Inhalt `DROPIN_INHALT` aus `tools/kde-sitzung.sh`; jede andere Zeile wird genannt, die Datei kommt ins Archiv; der Rückweg entfernt nur eine `kde.conf`, die der Umzug angelegt hat (7.2 Schritt 7). (8) **`--nur-dateien`** (a; erweitert durch Nr. 154 (2): auch WirePlumber im Fall «nur alt»): zieht nur `settings.json`, `plugin_settings.json`, `session.json` und die Plugins um und vermerkt den Status «nur Dateien»; den Rest holt der volle Umzug nach. Hält ein laufender Umzug die Sperre, wartet `--nur-dateien` kurz und endet mit 0, wenn `settings.json` danach da ist (7.2 «Sicherheitsnetz»). (9) **Nutzerkopie des Sperrpakets ohne Marke** (a): ins Archiv, dann entfernen; eine Kopie mit Marke bleibt (7.2 Schritt 5). (10) **`hyprland.lua` unter `.dms-backups`** (a): Der Umzug schreibt den Pfad der ältesten `hyprland.lua` unter `~/.config/hypr/.dms-backups/` ins Protokoll; `alpe entfernen --alles` nennt ihn (F1.8, F1.13). (11) **Paket** (a): Der Umzug zeigt den Befehl und hält mit dem Status «wartet auf Paket» an, fortsetzbar; nur `alpe update` im Repository von 1.0 führt den Befehl nach Rückfrage selbst aus (7.2 Schritt 3, F1.2b). (12) **Umzug nach einem Rückweg** (a): Ein neuer Umzug legt eine zweite Generation unter `umzug-1.1/<Zeitstempel>/` mit eigenem Archiv und Protokoll an; die erste bleibt unverändert (7.2 «Rückweg»). (13) **Standbild** (c, Nr. 106 (iii)): Der Umzug kopiert nur das Bild aus dem Paket an den Ort nach Nr. 106 (neben das Video im Ordner des eingespielten Designs); er ruft `alpe design apply` nicht auf (7.2 Schritt 5, F1.5). (14) **`make install` mit `PREFIX` im Home** (a): bricht ab, wenn `~/.local/bin/alpe` nicht von `make install` stammt, ausser mit einem Schalter wie bei `ALT_SPERRPAKET` (F1.12). **Geparkt bis Umzug-Ende:** die Drop-ins von 1.0 in `alpe backup` und `alpe restore` (B1 zu N1); die weiteren Stellen, die Sicherungen von 1.0 schützen (`tools/maclock.sh`, `shell/scripts/gtk.sh`, `shell/Common/settings/Sicherungen.js`, `core/internal/config/deployer.go`; Frage 1 zu Gruppe 3 vom 03.12.). **Für die echten Tests** (Abschnitt 10, Schlussabsatz): Am PC setzt ein fremder Drop-in `kwin.conf` an der Unit von 1.0 zusätzlich eine Variable mit `_QT6`, die der Umzug nicht übernimmt (nach (7) genannt); ein echter `makepkg`-Lauf mit dem neuen `check()` (2.4) steht aus |
| 153 | **Entscheide des Maintainers vom 30.11.2026 (nach dem Halt auf `929489a`) zu den geparkten Fragen des Nachtlaufs vom 04.12.2026** (alle Einordnung A; Nachtlauf vom 05.12.2026, Punkt 0.1; Abschnitt 7 danach berichtigt: 7.2 Schritte 2, 4, 6, 7, «Sicherheitsnetz», 7.7, 7.9, 7.10). (1) **Kürzel** (Frage 2 zu 0.1, Option (b)): Die Shell meldet beim ersten Start als `alpe.service` noch angemeldete `dms-*`-Aktionen erneut ab, bevor sie die gemerkten Tasten setzt – nur wenn das Protokoll den Schritt des Umzugs als fertig führt (7.2 Schritt 6 d; Stück F1.6). (2) **`kde.conf`** (Frage 3 zu 0.1, Option (a)): Unter KDE legt der Umzug `alpe.service.d/kde.conf` mit dem Inhalt `DROPIN_INHALT` aus `tools/kde-sitzung.sh` immer an; eine vorhandene Datei bleibt unverändert und wird genannt. Der Rückweg entfernt nur eine selbst angelegte. Nr. 152 (7) gilt für alle anderen Zeilen fremder Drop-ins weiter (7.2 Schritt 7; Stück F1.7). (3) **`dms-cmd-*` und `dms-lock`** (Frage zu F1.0, Option (a)): aus 7.9 und dem Testbaum gestrichen; die Testdaten bekommen die Kennungen, die der Quelltext von 1.0 wirklich anmeldet, dazu eine unbekannte Aktion als eigener, so benannter Fall – vor F1.6. (4) **Dateimodus** (B1 zu F1.1, Option (a) mit (c)): `tools/umzug.py` bekommt 755; ein Test prüft jedes Skript in `TOOLS` mit Shebang ohne x-Recht gegen die Filter der rpmlintrc. (5) **Verweise** (Frage 2 zu F1.2, Optionen (b) und (c)): Ist eine Konfigurationsdatei ein Verweis, kommt zusätzlich der Inhalt des Ziels unter eigenem Präfix ins Archiv, ausser das Ziel liegt in einer Sicherung. Ist ein Ordner ein Verweis, nennt ihn Schritt 1, und ein Schritt, der durch ihn schreiben müsste, hält fortsetzbar an (Status «wartet», Meldung nennt den Ordner und den Ausweg, den Verweis aufzulösen). Für die Doku in G1 vermerkt (Abschnitt 10). Für `~/.config/hypr` als Verweis unter Hyprland, wenn Schritt 7 dort schreiben müsste, ersetzt durch Nr. 160 (7): Halt in Schritt 1 vor jeder Änderung. (6) **Rechte** (Frage 3 zu F1.2, Option (a)): Archiv und Protokoll 0600, die Ordner unter `umzug-1.1` 0700, auch bei weiter Umask. `alpe backup` bleibt bis G1 geparkt. (7) **Plugins** (B1 zu F1.3b, Option (a)): Kopien mitgelieferter Plugins unter `~/.config/dms/plugins` bleiben liegen; ihre IDs stehen im Protokoll, für `aufraeumen` in F1.10. (8) **`--nur-dateien` nach «fertig»** (F5 zu F1.3a, Option (b)): Ist Schritt 4 fertig oder «nur Dateien» und fehlt `~/.config/alpe/settings.json` danach, endet `--nur-dateien` mit 0, kopiert nichts und meldet «Umzug schon erfolgt – Alpe startet mit Werkseinstellungen»; `alpe start` startet. (9) **Ordnerzeiten** (F2 zu F1.3a, Option (b)): Der Rückweg setzt Ordnerzeiten nur innerhalb der Bäume `…/alpe` zurück, und nur, wenn die Zeit seit dem Ende von Schritt 4 unverändert ist. Der Vergleich «Byte für Byte» in F1.11 prüft Ordnerzeiten nur dort. (10) **Zeitgrenze in `alpe start`:** Vorgabe 30 s, zulässig 1 bis 45 s, damit bei `TimeoutStartSec=90s` genug für den Start der Shell bleibt. (11) **Frage 3 zu 1.1:** Gemeint war rpmlint über das neu gebaute Paket, das jetzt auch `tools/einrichten.sh` und `tools/umzug.py` enthält. «`alpe einrichten`» am Mac gehört in die echten Tests, nicht in einen Lauf. **Pakete von 1.0 unter Fedora** (Auftrag 0.1, mit dem Prüfer nach dem `install.sh` von 1.0): Das `install.sh` von 1.0 installiert unter Fedora kein Paket von 1.0 (`get.sh` ruft dort den Installer von DMS); gemessen sind am Mac `dms`, `dms-cli`, `dgop` (Nr. 151 (8)) – `dms-shell` gehört nicht in die Liste (Prüfer zu 0.1, Frage 1, A; 6.6 wie 7.2 Schritt 9; `doctor_dienst` in `tools/alpe` und die Prüfung «Pakete von 1.0 unter Fedora» in `tests/test_alpe_befehl.py` sind mit `8a869d1` nachgeführt). Die Namen der Aufträge laufen dem Kalender voraus; im Plan steht für Ereignisse das Datum nach der Uhr des PCs, der Auftragsname bleibt als Bezeichnung |
| 154 | **Entscheide des Maintainers vom 02.12.2026 (nach dem Halt auf `3030bf1`) zu den geparkten Fragen des Nachtlaufs vom 05.12.2026** (alle Einordnung A; Nachtlauf vom 06.12.2026, Punkt 0.1; Abschnitt 7 und 0.6 danach berichtigt: 0.6 Nr. 1, 7.2 Schritte 2, 4, 5, 6, 7, «Rückweg», «Sicherheitsnetz», 7.4, 7.6, 7.7, 7.10, Abschnitt 10). (1) **Ordner-Verweise** (Teilpunkt B zu Frage 2, zu Nr. 153 (5)): Jeder Ordner zwischen HOME und dem Ziel zählt, ausser den Basisordnern `~/.config`, `~/.local`, `~/.local/share`, `~/.local/state` und `~/.cache` bzw. dem, was die XDG-Variablen stattdessen nennen. Ein Basisordner als Verweis wird in Schritt 1 genannt und hält nichts an (7.2 Schritt 2) – ausser ein Basisordner liegt aufgelöst in einer Sicherung der Schutzliste: dann halten Umzug, Rückweg, `aufraeumen` und `--nur-dateien` vor der ersten Änderung an, der Probelauf nennt es, und `alpe start` endet wie bei einem Ordner-Verweis mit 78 (Nachtlauf vom 11.12.2026, Teil 3, A1, `bf93063`); `alpe umzug --auskunft xdg` nennt den Fall, sodass `alpe update`, auch über `install.sh`, vor dem Paket anhält und `alpe doctor` ihn statt «alpe umzug» nennt (A1b, `3179268`). (2) **WirePlumber** (B1 zu F1.4): `--nur-dateien` benennt im Fall «nur alt» ebenfalls um und vermerkt es; der Rückweg nach `--nur-dateien` benennt zurück. Nr. 152 (8) ist darum erweitert (7.2 Schritt 4, «Sicherheitsnetz»). (3) **Plugin-Anleitung** (B2 zu 0.2): `docs/plugins-anpassen.md` kommt als Doku ins Paket (Makefile, PKGBUILD, Spec). Die Meldung nennt den lokalen Pfad und die Adresse auf den Tag der Fassung, einmal je Lauf und nicht je Plugin (7.2 Schritt 4). (4) **Sperrpaket** (B1, B2 zu F1.5): B1 ist gegenstandslos (die Probe läuft vor jeder Änderung), B2 bleibt (a): der Rückweg setzt `ShellPackage` nur, wenn das Paket auffindbar ist, und nennt sonst den Ort (7.2 Schritt 5). (5) **Wirksamwerden** (B1 zu F1.7): bleibt «Rechner neu starten» oder «alpe umzug --jetzt» (7.2 Schritt 7, «Rückweg»). (6) **Kürzel im Umzug** (F1, F2 zu F1.6a): beide (a) – eine unbekannte `dms-*`-Aktion bleibt und wird genannt; die Tasten gehen im Rückweg über `kwriteconfig6` in `kglobalshortcutsrc` zurück, mit «Rechner jetzt neu starten». Für die echten Tests: ob ein laufendes kglobalaccel den Rückweg überschreibt (7.2 Schritt 6, Abschnitt 10). (7) **Kürzel in der Shell** (B1 bis B4 zu F1.6b): B1 (a) – eine in 1.0 leere Liste wird gesetzt und genannt; B2 (a) – ist keine gemerkte Taste frei, bleibt die Vorgabe von 1.1. B3: Die Shell vermerkt vor dem Setzen den bisherigen Stand jedes `alpe-*`-Eintrags im Protokoll; der Rückweg setzt genau diese Einträge auf den vermerkten Stand zurück (gab es den Eintrag nicht: löschen), über `kwriteconfig6`, mit dem Hinweis auf den Neustart. B4 (b): eine Mitteilung der Shell, einmal, nur wenn eine gemerkte Taste nicht gesetzt wurde (7.2 Schritt 6, 7.7). (8) **Hyprland** (B1 bis B4 zu F1.8a): B1 (a) – die `source`-Zeile der Umlenkung wird auskommentiert; B2 (a) – die Kopien unter `hypr/alpe/` werden beim Kopieren umgeschrieben, ohne eigene Sicherung; B3 (b) – eine Konfigurationsdatei als Verweis wird übersprungen und genannt, `alpe.conf` bleibt, solange eine nicht umschreibbare Datei sie einbindet; B4 (c) – startete 1.0 ohne systemd, wird die Startzeile zu «alpe start». 0.6 Nr. 1 hat dafür die Ausnahme (7.4). (9) **Einbindungen** (B1, B2 zu F1.9a): B1 (a) – fehlt die neue Ausgabedatei, legt der Umzug eine Kopie der alten an. B2 (b): Eine `gtk.css`, die als Verweis in einen fremden Ordner zeigt, wird nicht umgestellt, nur genannt (7.6). (10) **matugen** (B3, B4 zu F1.9): B3 (a) als Stück F1.9c – eigene Vorlagen unter `~/.config/matugen/dms/configs` nach `~/.config/matugen/alpe/configs`, `dank16` → `palette16`, Rückweg entfernt die Kopien. B4 (b), allgemein gefasst: Der Umzug schreibt nie in `~/dux-shell`, `~/alpe` oder einen anderen Git-Arbeitsbaum, aus dem 1.0 lief; solche Stellen nennt er (7.6, 7.10). Im Bestand umzusetzen (soweit F1.0 bis F1.9): (1), (2), (3), (7), (9), (10) B4 – Punkt 0.2 des Nachtlaufs vom 06.12.2026 (0.2a: (1), (2), (9), (10) B4; 0.2b: (3); 0.2c: (7)). Prüfer zu 0.1, Frage 1 (A): Der Vorher-Vermerk nach (7) B3 gilt für die `alpe-*`-Einträge, die die Shell setzen will (die Zielaktionen der gemerkten Tasten, auch nicht vorhandene), nicht für alle `alpe-*`-Einträge |
| 155 | **Entscheide des Maintainers vom 05.12.2026 (nach dem Halt auf `2e24835`) zu den geparkten Fragen des Nachtlaufs vom 06.12.2026** (alle Einordnung A; Nachtlauf vom 07.12.2026, Punkt 0.1; Abschnitt 7 danach berichtigt: 7.1, 7.2 Schritte 1, 6, Punkt 9 (im Code Schritt 10 «Aufräumen») und `aufraeumen`, 7.6, Abschnitt 10). (1) **Erneuter Umzug nach einem Rückweg** (B1 zu F1.12): (b). Nach einer zurückgenommenen Generation fragt der Übergang (`install.sh`, `alpe update` im Repository von 1.0) am Terminal vor dem Umzug; ohne Terminal nur der Hinweis. `alpe doctor` und `alpe umzug --offen` sagen dann «umgezogen und zurückgenommen», nicht «noch nicht umgezogen» (7.1). (2) **`install.sh` aus `bootstrap.sh`** (B1 zu F1.13a): (b). Mit `ALPE_NO_RESTART` endet `install.sh` immer mit 1 und dem Hinweis (Paket und `alpe einrichten` bzw. `alpe entwicklung ein`); `bootstrap.sh` richtet unter 1.1 nichts ein (7.1; die Neufassung von `bootstrap.sh` gehört zu F2). (3) **Liste der echten Tests** (B des Prüfers zu J): (b). Sie kommt als `docs/plan/echte-tests.md` ins Repository, nur mit `~`-Pfaden und ohne persönliche Werte, geordnet nach Rechner (KDE-VM, PC, Mac) und darin nach der Reihenfolge der Handgriffe; Abschnitt 10 verweist darauf. (4) **Tasten im Rückweg** (Frage 2 des Prüfers zu 0.1): (b), wie umgesetzt – der Rückweg setzt einen `alpe-*`-Eintrag nur zurück, wenn er noch die von der Shell gesetzten Tasten trägt, sonst bleibt er und wird genannt (7.2 Schritt 6). (5) **Plugin-Anleitung** (Frage 3 des Prüfers zu 0.1): (a), `docs/plugins-anpassen.md` bleibt bis G1 in der heutigen Form im Paket; die Fassung für Endnutzer gehört zu G1 (Abschnitt 10). (6) **Sprache der Mitteilung** (B1 des Prüfers zu 0.2, zu Nr. 154 (7) B4): (b). Englischer Quelltext mit `I18n.tr` in `KwinService.qml` und deutscher Übersetzung; `alpe-kwin.py` liefert nur Zahl und Zeilen (7.2 Schritt 6). (7) **XDG-Ordner ausserhalb von HOME** (B2 des Prüfers zu 0.2, Befund 8 zu F1.10a): Liegt `XDG_CONFIG_HOME`, `XDG_STATE_HOME`, `XDG_CACHE_HOME` oder `XDG_DATA_HOME` ausserhalb von HOME, hält der volle Umzug in Schritt 1 an und sagt, dass dieser Aufbau von Hand umzuziehen ist; nichts wird geändert. `--nur-dateien` bleibt, wie es ist – ausser ein Basisordner liegt aufgelöst in einer Sicherung der Schutzliste: dann halten Umzug, Rückweg, `aufraeumen` und `--nur-dateien` vor der ersten Änderung an, der Probelauf nennt es, und `alpe start` endet wie bei einem Ordner-Verweis mit 78 (Nachtlauf vom 11.12.2026, Teil 3, A1, `bf93063`); `alpe umzug --auskunft xdg` nennt den Fall, sodass `alpe update`, auch über `install.sh`, vor dem Paket anhält und `alpe doctor` ihn statt «alpe umzug» nennt (A1b, `3179268`). Für die Doku in G1 vermerkt (7.2 Schritt 1, Abschnitt 10). (8) **Einbindungen** (B des Prüfers zu F1.9c): (b). Alle `.config/`-Muster von `EINBINDUNGEN` relativ zu `XDG_CONFIG_HOME`, mit Test; die Ausnahmen mit festem HOME (`~/.wezterm.lua`, `~/.emacs*`, `~/.emacs.d`) bleiben (7.6). (9) **`palette16` unter laufender 1.0** (B des Prüfers zu F1.9c): (a) bis zur Messung – Hinweis in der Ausgabe von «Einbindungen», Messung in den echten Tests (7.6). (10) **Bau von 1.0 und Neustart** (Frage 1 des Prüfers zu F1.10a, B3 zu F1.10b): (c) und (b), wie umgesetzt – den Bau entfernt erst `alpe umzug aufraeumen`, und `aufraeumen` lehnt im selben Start des Rechners wie der Umzug ab, ausser nach `--jetzt` (7.2 Punkt 9, im Code Schritt 10, und `aufraeumen`). Im Bestand umzusetzen: (1), (2), (3), (6), (7), (8) – Punkt 0.2 des Nachtlaufs vom 07.12.2026, zusammen mit CG1 samt der Grenze aus Befund 3 (`doctor` unterscheidet «Stand nicht lesbar» von fehlendem Werkzeug), TA1–TA3 und drei Punkten aus der Durchsicht der Ausgabe durch den Maintainer: ein Drop-in von 1.0 ohne `ExecStart` heisst «Eintrag von 1.0 (install.sh), entfällt», nur einer mit `ExecStart` «Startbefehl von 1.0, entfällt – 1.1 startet aus dem Paket»; «Nächste Handgriffe» bekommt nach dem Punkt zu `aufraeumen` einen eigenen Punkt für die Pakete von 1.0 mit dem Befehl des Systems; der Rückweg nennt ein Plugin wie der Hinweg mit ID und Ordner |
| 156 | **Entscheide des Maintainers vom 06.12.2026 (nach dem Halt auf `142027d`) zu den geparkten Fragen des Nachtlaufs vom 07.12.2026** (alle Einordnung A; Nachtlauf vom 08.12.2026, Teil 0; 6.4, 6.5, 6.6, 7.1, 7.2, 7.6 und Abschnitt 10 danach berichtigt; umgesetzt in diesem Nachtlauf: (6) in Teil 2.1 (`c4fc74f`, `439e86d`, `faac838`), (7) in Teil 2.2 (`10d33a8`, `891c4d6`, `180527c`), (1), (2), (4), (5) in `7556f88` und `3773a0a`, (3) und (9) in `2b2b588`, `9368d43` und `f27a841`, (11) in `878160b`; (8): `tools/backend.sh` bleibt bis G1, die Texte «mit F2»/«bis F2» in `tools/alpe`, `tools/backend.sh` und `tests/test_alpe_befehl.py` sind noch nicht berichtigt – wann, ist eine offene Frage im lokalen Bericht; (10) als Handgriff in `docs/plan/echte-tests.md`). (1) **B7, `get.sh` bei Alpe 1.0:** (b), Halt vor dem Paket. Gibt es `~/alpe` als Repository, nennt der Text `alpe update` dort; sonst nennt er den Paketbefehl des Systems und danach `alpe umzug --check`. Ist 1.1 schon installiert, bleibt Weg (c) (`alpe doctor`, `alpe umzug aufraeumen --check`). (2) **B1 zu F2.2/F2.3** (Weg (c), 1.1 installiert): (c). Halt nur bei dem, was `befund()` als erkannt zählt (Einstellungen, eingeschaltete Unit, Drop-ins); Pakete von 1.0 allein sind ein Hinweis mit dem Befehl (zuerst `pacman -Rs --print …`). (3) **`_pacman_installiert()` im Umzug:** (b), auch über `%PROVIDES%`, dieselbe Erkennung wie in `get.sh`. (4) **B2 zu F2.3:** (b), `dnf install` der empfohlenen Pakete ohne `-y`. (5) **F2.4:** Dotfile-Repository (a), wie umgesetzt; Rückgabewert bei gescheitertem Befehl in Schritt 4 (b), 1; B-1 (a), nach erfolgreichem `alpe kde ein --jetzt` ruft `get.sh` `alpe einrichten` erneut auf; B-2 (b), `alpe einrichten` unter Hyprland ohne Terminal nur gezeigt. (6) **F2.5:** B1 (a), `bootstrap.sh` als schlanker Übergang mit vollem `--undo`; Rückgabewerte Frage 4 (a) (`--undo`: 4 beim Halt, 1 bei Teilfehlern), Frage 5 (a) (`--check`: 1 bei gescheitertem Probelauf oder unlesbarem Stand), Frage 6 (a) (`alpe entfernen`: 1 bei einem Halt von `--undo`); Frage 7 (b), `alpe entfernen` fragt zu Beginn `umzug.py --auskunft laeuft` und hält bei offenem Umzug vor jeder Änderung mit 4 an; Frage 8 bleibt (c) (ohne `bootstrap.sh` wird der Drop-in von 1.0 nur genannt), mit der Ergänzung (b): dann endet `alpe entfernen` mit 1 und sagt, was liegen blieb; Welt von 1.0 und `hypr/alpe.conf` (b): auch dort nur die eigene Datei – eine fremde, erweiterte oder verlinkte `alpe.conf` bleibt samt der Zeile, die sie einbindet, und wird genannt. (7) **F2.6:** B-1 (a), der Rückweg hält an, solange Alpe eingerichtet ist, und nennt die Befehle; B-2 (b), ein zweiter Lauf vereinigt die Listen; B-3 (b), Prüfsumme der Unit-Kopie in der Liste; B-4 (a), `alpe entfernen` lässt die Liste stehen und nennt den Rückweg; B-5 (b) als Text im Schluss: die Laufzeit-Abhängigkeiten aus PKGBUILD und Spec samt `quickshell>=0.3.2` werden genannt, nicht geprüft; B-6 (b), kora unter Arch nur genannt, ohne `--asdeps`; B-7 (c), nur ein Hinweis, dass ein ausgeschaltetes, noch laufendes `alpe.service` bis zum Abmelden läuft. (8) **B2:** `tools/backend.sh` bleibt bis G1. **B3:** `alpe update` für den Weg ohne Paket kommt nach 1.1; die Texte «mit F2»/«bis F2» werden berichtigt. **B5:** (a), `--ja` bleibt mit seiner Bedeutung aus 6.4 und Hilfetext. **B6:** später. (9) **`palette16`-Hinweis** im Schritt «Einbindungen»: (b), eine eigene Hinweiszeile mit Test. **Protokolle von `tools/test-commit.sh`:** (c), ein vorhandenes Protokoll wird nie überschrieben, ein weiterer Lauf schreibt `test-<Hash>.<Zeit>.log`, `--gruen` wertet das jüngste aus. **Fedora-Paketliste in «Nächste Handgriffe»:** (a) bis zur Messung. **Ausgabedateien unter `.local/share`:** (a) bis G1. **`ALPE_GO_PFLICHT` im Job «fedora»:** (a). (10) **Paketweg vor G1:** (b), lokal `make dist`, das Archiv neben das PKGBUILD, `makepkg` ohne `-i` (Handgriff in `docs/plan/echte-tests.md`). Kein Tag und kein Release v1.1 vor G1. Der Schutz in `tools/release-pruefen.sh` (Inhalt unter der obersten Überschrift) gehört zu G1 und steht dort (Abschnitt 10). (11) **Test Plugins gegen `Brand.version`:** ja, in Teil 3 des Nachtlaufs vom 08.12.2026 (`requires_alpe` jedes `plugins/*/plugin.json` gleich `">="` + `Brand.version`). |
| 157 | **Entscheide des Maintainers vom 06.12.2026 (nach dem Halt auf `147cb51`) zu den geparkten Fragen des Nachtlaufs vom 08.12.2026** (alle Einordnung A; Nachtlauf vom 09.12.2026, Teil 0; umzusetzen im selben Nachtlauf, die Hashes trägt der Plan-Commit am Schluss nach: (4) in Teil 1, (1), (2), (3), (5), (8), (9) in Teil 2, (6) in Teil 3, (7) in Teil 4; (10) bleibt, wie committet). (1) **Gegenproben mit Inhalten, die Edit nicht schreiben kann** (B1 der Prüfung zu Teil 3 vom 08.12., zu V4): (b). Solche Fehlerwege (etwa ungültiges UTF-8) prüft der Test selbst mit einer Datei, die er in seinem Temp-Ordner anlegt; kein `cp` in Temp-Kopien. Vermerk in `CLAUDE.md`, «Dateien ändern». Für `tests/test_plugins_fassung.py` heisst das: der Test bekommt den Wurzelordner als Parameter und legt die Datei mit ungültigen Bytes selbst an. (2) **Name im Befehl zum Entfernen** (L1 der Prüfung zu Teil 3): (b). Wird ein Paket von 1.0 nur über `%PROVIDES%` erkannt (etwa `dux-shell-git`, das `dux-shell` liefert), nennt jeder Befehl den `%NAME%` des liefernden Pakets, in `get.sh` und im Umzug gleich. (3) **Texte «mit F2» und «bis F2»** (Nr. 156 (8)): (b), jetzt berichtigen, mit Test. (4) **PySide6 6.12.1 im Job «tests»** (U5): (c). Im Job «tests» `PySide6-Essentials` auf 6.12.0 festhalten, mit einem Kommentar, der die Frist nennt (bis der Fehler am PC unter 6.12.1 nachgestellt ist); die Nachstellung folgt in einem späteren Lauf nach einem Systemupdate des Maintainers. (5) **Lizenzprüfung über den Wortlaut von NOTICE hinaus** (Frage 1 zu 1.2): (b) – jede versionierte Datei, deren Name nach Lizenztext aussieht (`LICENSE*`, `LICENCE*`, `COPYING*`, `OFL*`, `*NOTICE*`, ohne `tests/`), steht in der Dateiliste von `make install` oder in einer Ausnahmeliste mit Grund. **`core/pkg/ipp/CREDITS.MD`** (Frage 2 zu 1.2): (a), am Quelltext klären und in NOTICE vermerken. (6) **Reine DMS-Nutzer** (Teil 4.1 vom 08.12.): (b). «Alpe 1.0» nur mit mindestens einem Merkmal von Alpe 1.0 (Drop-in an `dms.service` von `install.sh` oder `bootstrap.sh`, Marke unter `~/.config/alpe/`, `~/.local/bin/alpe` als Verweis auf `tools/alpe`, Alpe-Plugin unter `~/.config/dms/plugins`, `hypr/alpe.conf`, Repository `~/alpe` bzw. `~/dux-shell`); sonst, mit Einstellungen, Paket oder Unit von DMS, «DMS erkannt»: kein Umzug ohne ausdrücklichen Schalter `--von-dms` und Rückfrage, Alpe wird neben DMS installiert. Nach Teil 3 des Auftrags vom 09.12. (7) **Frisches Hyprland** (Teil 4.2 vom 08.12., B4): (a). `alpe einrichten` legt unter Hyprland nach Rückfrage, mit Sicherung und Rückweg die Dateien unter `~/.config/hypr/alpe/` an (was der Deployer bei 1.0 anlegte und ein neuer Nutzer braucht: Start des `hyprland-session.target`, Tasten samt Sperre, Fensterregeln) und bindet sie über Zeilen mit Marke ein. Nach Teil 4 des Auftrags vom 09.12. (8) **`alpe entfernen` bei unlesbarem Stand des Umzugs** (Frage 1 zu 2.1): (b), Halt mit 4; die Meldung nennt den Ordner der Sicherungen und den Ausweg. (9) **Inode-Regel im Rückweg-Test** (B1 zu Teil 5, C): (b), «Nummer gegenüber dem Stand vor dem Rückweg neu» gilt immer. (10) **Regel «ein roter Job wird nicht hingenommen»** in `CLAUDE.md` und 0.7 Nr. 6: (a), bleibt. **Umgesetzt** (Hashes, Plan-Commit am Schluss des Nachtlaufs): (4) `849e452`; (1), (9) `1b4c540`; (2), (3) `81c3a3c`; (5) `b31d71e`; (8) `c14a945`, `64994bc`; (6) 7.11 Aufteilung `4337bf6`, `e0491d0`, Stücke D3.1–D3.6 `d3bc502` … `34e3b0a`; (7) 7.12 Aufteilung `9f9e64c`, `00a3785`, Stücke D4.1–D4.5 `4af8339` … `d541892`, dazu `b67fc63`, `159cd9f` (T66); (10) bleibt, wie committet. **Nachtrag – Entscheide des Maintainers in der Fortsetzung des Nachtlaufs vom 09.12.2026** (Einordnung A; wörtlich, Fundstelle: lokaler Bericht `docs/plan/nachtlauf-2026-12-09.md`, «Fortsetzung vom 09.12.2026», Punkte 1–3): (11) «Merkmale 3 und 6 (Frage zur Aufteilung von Teil 3): (c). ~/alpe zählt nur als Merkmal, wenn es wie das Repository von 1.0 aufgebaut ist (BASE und shell/*.patch, kein shell/shell.qml), ~/dux-shell nur mit dem Zweig alpe, ~/.local/bin/alpe nur mit einem Ziel in einem solchen Baum. Die Regel steht an der einen Stelle und in der Kopie in get.sh; der Vergleichstest deckt sie ab. Danach ist die Sperre von get.sh --aus-quelle bei «DMS erkannt» (K16) aufgehoben, mit einem Test, dass der Rechner nach --aus-quelle neben DMS weiter «DMS erkannt» heisst und «alpe entfernen --alles» die Ordner von DMS lässt. Als eigenes Stück D3.7 nach D4.5, einzeln geprüft.» – umgesetzt in D3.7 (`2daf756`, Auflagen `5ea309f`), 7.11. (12) «H4: (b). Ist hyprland.lua byteweise gleich der Beispieldatei, die das installierte Hyprland mitliefert, kommentiert «alpe einrichten» deren Bindungen mit Marke aus, nach derselben Rückfrage, mit Sicherung und Rückweg; der Probelauf nennt jede Zeile. Weicht die Datei ab, gilt weiter: Die Tasten des Nutzers gewinnen. Wo die Beispieldatei im Paket liegt, belegst du an der Dateiliste des Pakets (pacman -Ql hyprland, lesend); im Test ist sie eine Datei unter der Paketwurzel. Als eigenes Stück D4.6 nach D3.7, einzeln geprüft.» – belegt `/usr/share/hypr/hyprland.lua` (hyprland 0.57.2), umgesetzt in D4.6 (`9db6f9e`, Auflagen `49b18ae`), 7.12. (13) «H7: (b). Leere Teile unter hypr/alpe/ aus der Reparatur der Shell gelten als fehlend und werden gefüllt. In D4.6.» – umgesetzt in D4.6. «H1, H2, H5, H6, H8, H9 und H10 bleiben, wie sie bis zum Entscheid umgesetzt sind.» Offen für den Maintainer (nicht Teil des Nachtrags): H11, H12 (7.12) und die geparkten Fragen aus Teil 3 (lokaler Bericht, «Geparkt») – entschieden in Nr. 158. |
| 158 | **Entscheide des Maintainers vom 08.12.2026 (nach dem Halt auf `59fe68a`) zu den geparkten Fragen des Nachtlaufs vom 09.12.2026** (alle Einordnung A; Nachtlauf vom 10.12.2026, Teil 0; 6.4, 7.11 und 7.12 danach berichtigt; umzusetzen im selben Nachtlauf, Teil 2: (1)–(4) und (6)–(8) je ein eigenes Stück mit einem Test, der vorher das bisherige Verhalten rot zeigt, (3) und (4) einzeln geprüft und mit allem aus Punkt 2.2 vom 04.12.2026, die übrigen in einer gemeinsamen Prüfrunde; die Hashes trägt der Plan-Commit am Schluss nach). (1) **H11** («Jetzt einschalten?» in `get.sh` unter Hyprland, wenn «alpe einrichten» nicht durch ist): (b). `get.sh` bietet unter Hyprland «Jetzt einschalten?» nur an, wenn «alpe einrichten» durch ist; sonst nennt der Schluss «zuerst `alpe einrichten`, dann `alpe-dienst systemd enable`». (2) **H12** (Frage nach Hyprland bei jedem `alpe update`): (b). `alpe update` zeigt den Schritt Hyprland nur und nennt den Befehl; es fragt nicht. (3) **`alpe kde ein` und `aus` bei «DMS erkannt»** (Frage zu D3.5): (b). `ein` hält den Zustand vorher fest (`dms.service` eingeschaltet oder nicht, plasmashell maskiert oder nicht), `aus` und `alpe entfernen` stellen ihn bei «DMS erkannt» wieder her. Der Ort der Datei übersteht `alpe entfernen --alles` bis zum Wiederherstellen und steht in den Schutzlisten, wo nötig. Danach sagt `get.sh` unter KDE ohne Einschränkung, was mit `dms.service` geschieht und wie es zurückkommt. (4) **Drop-ins an `dms.service` bei `--von-dms`** (Frage zu D3.4): (b). Bei «quelle: dms» bleiben sie stehen; übernommen wird nur `QT_QPA_PLATFORMTHEME=kde` nach `kde.conf` wie bei 1.0, jede andere Zeile wird genannt. (5) **Eigene `~/.config/alpe/settings.json` vor `--von-dms`** (Frage zu D3.4): (a), bleibt (Kollision, nie überschrieben; wie umgesetzt). (6) **`alpe doctor` bei «DMS erkannt»** (Frage zu D3.3): (b), warnt auch bei nur eingeschalteter Unit und nennt unter Hyprland die Startzeilen wie `get.sh`. (7) **Zeile «Merkmale von Alpe 1.0: keine» im Probelauf von `get.sh`** (Frage zu D3.1): (b), nur wenn Spuren von DMS da sind. (8) **Ausweg bei unlesbarem Stand des Umzugs** (Frage 3 zu 2d, Nr. 157 (8)): (d), nichts verschieben. Dazu nennen `alpe umzug --offen`, `alpe doctor` und `alpe entfernen` die Datei, die nicht lesbar ist, und den Grund (kaputtes JSON, falscher Aufbau, keine Rechte); `alpe entfernen` prüft alle Generationen, nicht nur die jüngste. (9) **«kein cp» in Vorprobe und Entwicklungslauf** (Frage 4 zu Teil 1 vom 09.12.): (b), wie seit K1 umgesetzt (der Arbeitsbaum kommt über einen Temp-Index – `GIT_INDEX_FILE` auf eine Temp-Datei – im Arbeitsbaum der Sitzung, `alpe-phase-a`, nicht `~/alpe`, in einen Commit, den Temp-Worktree darauf schreibt nur git); in `CLAUDE.md`, «Dateien ändern», festgehalten mit dem Plan-Commit zu dieser Nummer. **Umgesetzt** (Nachtlauf vom 10.12.2026): (1) `1041d66`, Auflagen `88a4493`, `6ec9bf9`; (2) `e9b9f87`; (3) `aea064c`, `b6fac9a`, `f3d1275`, `c5ebd75`; (4) `0415fd7`, `698cf23`; (5) bleibt; (6) `b1f5b7c`, `c319f36`; (7) `144b794`, `88a4493`; (8) `9410726`, `c319f36`, `6ec9bf9`, `cd42e8e` (K-f); (9) `15005f5`, `000b76d`. |
| 159 | **Entscheide des Maintainers vom 08.12.2026 (nach dem Push von `f930468`) für den Nachtlauf am Mac vom 11.12.2026** (alle Einordnung A; Nachtlauf Mac vom 11.12.2026, Teil 1; (3) bis (6) im Code in Teil 3 desselben Laufs, je mit einem Test, der vorher das heutige Verhalten rot zeigt; die Hashes trägt der Plan-Commit am Schluss nach). (1) **Reihenfolge der echten Tests:** KDE-VM, dann Mac, dann PC; `docs/plan/echte-tests.md` und dieser Plan sind so geordnet. (2) **Paket 1.1 vor G1 für KDE-VM und PC:** lokal `make dist` und `makepkg`, dann `pacman -U`; kein Tag, kein Release. Vermerkt bei den betroffenen Punkten in `docs/plan/echte-tests.md`. (3) **`tools/test-commit.sh` läuft wie die CI:** eigenes `TMPDIR` neben dem Temp-HOME statt darunter oder darüber, und die statische Prüfung erkennt auch Aufrufe von `heim_pruefen(` mit dem HOME des Prozesses. Anlass: Die zwei Hyprland-Tests brachen auf dem Runner an ihrem HOME-Wächter ab (behoben in `579828e`), lokal blieb das unsichtbar. (4) **Schluss von `get.sh` unter Hyprland, wenn der Nutzer eigene Startzeilen hat:** Wortlaut behalten und den Hinweis anhängen, danach `get.sh` nochmals laufen zu lassen. Grund: Sonst starten beim nächsten Anmelden zwei Shells. (5) **«alpe kde aus» und `dms.service`:** Es bleibt bei der Frage ja oder nein; die Sätze dazu in `get.sh` und in «aus» sagen, dass der Zustand «nach [Install] der Unit» wiederhergestellt wird, und versprechen nicht mehr. (6) **Rat «systemctl --user disable dms.service» in `get.sh`:** unter KDE weglassen, unter Hyprland bleibt er. Grund: Der Umzug übernimmt es, und wer es vorher von Hand tut, bekommt DMS über den Rückweg nicht zurück. Der Test trennt nach Sitzung. (7) **`Qt.atob`:** nichts ändern; Vermerk in Abschnitt 10 für die Zeit nach 1.1 mit den Fundstellen `shell/Modals/Clipboard/ClipboardEditor.qml:53` und `shell/Services/BluetoothService.qml:227`. ~~**Offen (trägt der PC nach):** der Testvermerk und die Haltprüfung des PCs zum Nachtlauf vom 10.12.2026 (Zeile «Nachtlauf vom 10.12.2026» in der Tabelle oben verweist bis dahin auf den lokalen Bericht).~~ Nachgetragen im Nachtlauf vom 12.12.2026, Teil 1 (Zeilen «Nachtlauf vom 10.12.2026» und «Haltprüfung auf `f930468`» oben). **Umgesetzt** (Nachtlauf am Mac vom 11.12.2026, Zweig `phase-a-mac`): (1), (2), (7) `94d80ce` (Nachtrag KDE-VM 30 im Plan-Commit am Schluss); (3) `3ddbf2e`; (4) `f589653`; (5) `077aaba`; (6) `b09d2e5`. Nachgezogen am PC (Nachtlauf vom 12.12.2026): `3201c4f` (Kommentare nach (5), Testlücken zu (4)). |
| 160 | **Entscheide des Maintainers vom 09.12.2026 (vor dem Nachtlauf vom 12.12.2026) zu den geparkten Fragen der Läufe am PC und am Mac vom 11.12.2026** (alle Einordnung A; Nachtlauf vom 12.12.2026, Teil 1; umgesetzt im selben Nachtlauf, Teil 3: (7) als Stück 3.1 `22f6d3f` mit 3.1K `b9357a1` und (6) als Stück 3.2 `d284ed6`, je einzeln geprüft; (3) `380503c` mit K3-1 `8862dfd`, (5) `0f4f540`, (8) `c926633` mit 3.8K `55a9c13`, (9) `d550e9a` und Mac B3 aus (10) `89ec03b` mit `834563f` in Prüfrunden zu höchstens vier; (1), (2), (4), (11) sowie Mac B1 und B4 aus (10) im Plan bzw. in `CLAUDE.md` mit `b52b4ec`, `e922237`; umgesetzt im Nachtlauf vom 13.12.2026, Teil 3, nach Nr. 161: A1 zu 3.1K `85614bd`, KK-1 zu 3.8K `9e10fd8`, `d1791d8`). Fragen P1–P7 und B1: lokaler Bericht `docs/plan/nachtlauf-2026-12-11.md`, «Geparkt»; Mac B1, B3, B4: lokaler Bericht des Mac `docs/plan/nachtlauf-2026-12-11-mac.md`. (1) **P1 (woher vor G1 das Paket 1.1 für KDE-VM 24, 27 und 30 (b) kommt):** (a). Vor G1 kommt das Paket für KDE-VM 6, 27 und 30 (b) über `sudo pacman -U`, für 24 über `get.sh` mit `SRCDEST`. Die Berichtigungen für `echte-tests.md` zu Teil 1 vom 11.12. werden so eingetragen. (2) **P2 (laufen die echten Tests vor dem Merge mit `~/alpe` auf `phase-a`):** (a). In der VM steht `~/alpe` ausdrücklich auf `phase-a`; in `echte-tests.md` vermerkt. (3) **P3 (welcher Abschnitt des CHANGELOG für `tools/release-pruefen.sh` als Inhalt zählt):** (c). Die erste Überschrift «## » im CHANGELOG muss eine Nummer tragen, sonst FEHLER. (4) **P4 (Weg unter CachyOS, wenn der Nachbau von Quickshell fehlt, `docs/nach-qt-update.md`):** (a) bleibt, bis der Maintainer den Weg mit erhöhtem `pkgrel` am PC geprüft hat. **P5 (`quickshell --private-check-compat` als Erkennung nennen):** nein, wie umgesetzt. (5) **P6 (Umfang von `tests/test_doku.py`):** (b). `tests/test_doku.py` prüft auch `docs/technik.md`. (6) **P7 (doctor entdoppelt die Startzeilen nicht, 7.11):** gemeinsamer Helfer für die Startzeilen, den `get.sh` und `tools/alpe` benutzen, mit Vergleichstest doctor gegen `get.sh --check`. (7) **B1 vom 11.12. (`~/.config/hypr` als Verweis hält den Umzug erst in Schritt 7 an):** (b). Ist unter Hyprland `~/.config/hypr` ein Verweis und müsste Schritt 7 dort schreiben, hält der Umzug in Schritt 1 vor jeder Änderung an, wie bei `~/.config/alpe`. Das ersetzt Nr. 153 (5) für diesen Fall. (8) `get.sh` bekommt den Fall «Basisordner in einer Sicherung» in seine Kopie der XDG-Prüfung; der Vergleichstest deckt ihn ab. (9) `docs/nach-qt-update.md` wird wie `plugins-anpassen.md` nach `share/doc/alpe-shell/` ausgeliefert (Makefile, PKGBUILD, Spec, Tests). (10) **Mac B1 (Scope und TasksMax für `tools/test-commit.sh`):** (b), wie in Teil 0 des Nachtlaufs vom 12.12.2026: ein Scope um den ganzen Testlauf mit TasksMax=1024, Gegenproben einzelner Tests weiter mit 64 bzw. 256; `tools/test.sh` selbst ruft kein `systemd-run` auf. **Mac B3 (Rat zu `dms.service` in `alpe doctor`):** (b), `alpe doctor` rät unter KDE nicht zu `systemctl --user disable dms.service`, sondern trennt wie `get.sh`. **Mac B4 (Haltprüfung am Mac):** (b), die Mac-Form der Haltprüfung bleibt ohne Ladeprüfung; die echten Tests am Mac ersetzen sie. `CLAUDE.md` und Plan entsprechend. (11) Am Mac gilt wie am PC: kein `make -n` und kein `make -p`; Werte aus dem Makefile nur lesend aus der Datei. |
| 161 | **Entscheide des Maintainers vom 10.12.2026 (vor dem Nachtlauf vom 13.12.2026) zu den geparkten Fragen des Nachtlaufs vom 12.12.2026 und des Mac** (alle Einordnung A; Nachtlauf vom 13.12.2026, Teil 1). Fragen Q1–Q16: lokaler Bericht `docs/plan/nachtlauf-2026-12-12.md`, «Geparkt»; B-N4, B-N6 und F2–F9: lokaler Bericht des Mac. Umsetzung im Nachtlauf vom 13.12.2026: (1), (16), (17), (18) und der Zusatz des Auftrags zu Mac 5b in diesem Plan-Commit; (11), (12) und der erste Halbsatz von (8) in Teil 2; (2), (3), (5), (15) und A1 zu 3.1K, KK-1 zu 3.8K in Teil 3; (4), (6), (13) in Teil 4; (7), (14) in Teil 5; (10) (a) in Teil 6. (1) **Q1 (Wort «Ausfall» im Testvermerk der Zeile «Nachtlauf am Mac vom 11.12.2026»):** (b), «nach der Abschaltung nochmals». (2) **Q2 (Vorab-Halt auf alle Verweise, an denen Schritt 7 wartet):** (b), die ganze Liste, an der Schritt 7 wartet (`_hypr_wartet`: `~/.config/hypr`, `hypr/alpe`, Zielordner darunter, `environment.d` mit Umzuschreibendem), hält vorab in Schritt 1 vor jeder Änderung; kein Umzug wartet mehr nach den Schritten 1–6. Das ersetzt Nr. 153 (5) für die Verweise, an denen Schritt 7 wartet (gefolgert, weil `_hypr_wartet` nur Schritt 7 betrifft; 7.4). (3) **Q3 (Übergang vor dem Paket):** (b) mit eigener Auskunft: `tools/umzug.py` nennt die Verweis-Halte über eine eigene Auskunft (nicht über `xdg`); `alpe update` und `install.sh` halten vor dem Paket, `alpe doctor` nennt den Halt (wie A1b). (4) **Q4 (Wortlaut von doctor bei «DMS erkannt» für «alpe start» und «alpe-dienst … run»):** (b), dieselben Zeilen wie `get.sh`, Wortlaut je Art: «dms … run» wie bisher; «alpe start»/«alpe-dienst run» mit eingeschaltetem `alpe.service` «startet Alpe ein zweites Mal», sonst nur der Hinweis «Alpe startet über diese Zeile (wie nach «alpe umzug --von-dms»)»; die Überschrift in `get.sh` (Zweig «Hinweis») angleichen. (5) **Q5 (Rückwege von `get.sh` bei einem Basisordner in einer Sicherung):** (b), die Prüfung kommt vor `--zurueck-start` und `--aus-quelle --zurueck`, die dort ebenso halten. (6) **Q11 (doctor unter KDE, wenn `~/.config/alpe/kde-vorher` schon liegt und `dms.service` wieder eingeschaltet ist):** (b), eigener Satz «alpe kde ein ist schon gelaufen; nochmals «alpe kde ein» schaltet es aus, der festgehaltene Zustand bleibt», ohne den Rat zu `systemctl`. (7) **Q6 (`docs/technik.md` beschreibt noch 1.0):** (b), und zwar jetzt: `docs/technik.md` und der Abschnitt «Aufbau» im README beschreiben 1.1; was nur Geschichte ist, kommt in einen kurzen Abschnitt «Bis 1.0» (ersetzt die Frist «G1» in `offene-faelle.md`). (8) **Q7 (Regeln zu 1.0 in `CLAUDE.md`):** `CLAUDE.md` und `docs/plan` kommen nicht ins Quellarchiv von `make dist` (`export-ignore`); die Regeln zum laufenden 1.0 in `CLAUDE.md` bleiben bis zum Umzug am PC. **Q8 (`.gitignore` `core/dms`):** nach dem Umzug am PC. (9) **Q9 (`.BUILDINFO` nennt die Pakete des Bau-Rechners):** (b), bleibt; ein gebautes Arch-Paket wird nicht veröffentlicht. (10) **Q10 (Abdeckung der Namensprüfung):** (a) jetzt – Bereich um die Wurzel, `docs/` ohne `docs/plan` und `.github`, `dgop`, `dsearch`, `dcal`, `dfiles`, Typnamen ohne Rücksicht auf die Schreibweise; (b) – Prüfung des gebauten Pakets im Job «arch-paket» – nach 1.1. (11) **Q12 (Vorname in den Urhebervermerken):** (b). `LICENSE` und `NOTICE` nennen als Urheber nur «alpemessi»: «Copyright (c) 2026 alpemessi». Die Historie wird nicht umgeschrieben, bis der Maintainer es eigens entscheidet. (12) **Q13 (realer Ort und Sport-Favorit):** (b). Realer Ort mit Koordinaten und einzeln gewählte Mannschaften werden durch erfundene Werte ersetzt, auch an den ausgelieferten Stellen. Tabellen, die alle Mannschaften oder Orte einer Liga oder eines Landes aufzählen, bleiben. (13) **Q14 (`dgop` als eigene Schnittstelle):** (c), jetzt Eintrag in der Ausnahmeliste als eigene Schnittstelle unter fremdem Namen mit Frist «Phase B», die Umbenennung nach Funktion in Phase B. **Q15 (`~/.cache/thumbnails/fail/dankfiles`):** (a), bis Phase B hingenommen, Eintrag in der Ausnahmeliste und Vermerk in `offene-faelle.md`. Der Auftrag nennt für die Einträge in der Ausnahmeliste dazu `dcal` und `dfiles` (Teil 4). **Q16 (eigene Neovim-Meldungen mit «dms»):** bleibt bis Phase B. (14) **Changelog B-N4:** (a), claudeCodeUsage wird genannt. **B-N6:** (a), «Unterstützt sind …». (15) `alpe update` unter Arch nimmt wie `get.sh` paru oder yay; die Grenze im Changelog entfällt. (16) **Echte Tests am Mac:** F2 Stash nach Schnappschuss; F3 SRPM aus der zusammengeführten Spitze; F4 Punkt 24 ans Ende; F5 und F9: 5e, 5f und 17 am Mac auslassen, in `echte-tests.md` als «für 1.1 nicht gemessen» geführt; F6: `~/alpe` am Mac für die Tests auf `phase-a`, wie in der KDE-VM; F7 entfällt; F8: Mac 1, 2, 5 und «8 vorher» laufen vor dem Paket mit `python3` aus dem Klon mit `--check`. (17) **Frisches Hyprland (Mac 27–35):** Sie ziehen in die KDE-VM: Snapshot «frisch» mit dem Paket `hyprland`, Sitzung am Anmeldebildschirm gewählt; startet Hyprland in der VM nicht, laufen sie am Schluss in einem zweiten Konto am PC. Grund: Der Mac meldet den Maintainer beim Start automatisch in Hyprland an und zeigt Hyprlock als Sperre; ein zweites Konto lässt sich dort nicht wählen, und einen Anmeldebildschirm mit Kontowahl richtet der Maintainer nicht ein. `echte-tests.md` wird so umgestellt, samt Vorbereitung und der Zählung je Rechner. (18) **Neue Aufgabe für G1:** Das Paket `alpe-shell` muss zum Release im AUR liegen (der Changelog nennt es; Abschnitt 10, G1). **Zusatz des Auftrags** (eigene Zeile nach den Entscheiden): in `echte-tests.md` der Vorschlag aus «Für den Mac» vom 12.12.: `alpe doctor` nach Mac 5b gegen `get.sh --check`. **Umgesetzt im Nachtlauf vom 13.12.2026:** (1), (16), (17), (18) und der Zusatz in `28dad84`; (11) `c3e2d1c`; (12) `472621a`, `aa7fa1e`, `cd85076`, `b3ad35b`; (8) erster Halbsatz `1ce983a`; (2) `c2bd22a`, `19f436e`; (3) `6c148bd`; (15) `8bad77c`, `20dda77`; (5) `9e10fd8`, `d1791d8` (dazu KK-1 zu 3.8K); A1 zu 3.1K `85614bd`; (4) `9065b67`, `7bc4986`; (6) `17c4ef2`; (13) `36157be` (Q15 dazu in `offene-faelle.md`); (14) und (7) in Teil 5 (`dcb9422`, `e617465`, `284c538`, `fc08ec5`, `695da41`, `730a83f`, `7c510d0`, `e5103e4`, `128ac52`); (10) (a) `157980e`, `860dadf`; (9) unverändert (kein Code). |
| 162 | **Entscheide des Maintainers vom 12.12.2026 (vor dem Nachtlauf vom 14.12.2026) zu den geparkten Fragen des Nachtlaufs vom 13.12.2026** (alle Einordnung A; Nachtlauf vom 14.12.2026, Teil 0). Fragen R1–R4 und B-1 bis B-16: lokaler Bericht `docs/plan/nachtlauf-2026-12-13.md`, «Geparkt». Umsetzung im Nachtlauf vom 14.12.2026: (2) und (4) in `echte-tests.md` mit diesem Plan-Commit; (1) in Teil 1; (3), (6), (7), (9), (10) in Teil 2; (5), (8), (11) und (12) ohne Änderung im Code (so umgesetzt bzw. für nach 1.1). (1) **B-11 (Release-Blocker: `alpe entfernen` ohne `--alles` überschreibt die Einstellungen von DMS):** (a), jetzt beheben (Nachtlauf vom 14.12.2026, Teil 1). (2) **R1 (Snapshot für KDE-VM 31–39):** (a), ein eigener Snapshot «frisch mit Hyprland», abgeleitet von «frisch»; «frisch» und «mit 1.0» bleiben unverändert. **R2 (KDE-VM 1–3 und 6 «vorher»):** (a), wie F8 am Mac mit `python3 ~/alpe/tools/umzug.py --check` aus dem Klon auf `phase-a`; die Punkte kommen in die Liste von Nr. 160 (2). **R3 (Stash in `~/alpe` am Mac):** (a), nach dem letzten Mac-Punkt `git -C ~/alpe stash apply` auf dem Zweig, auf dem er entstand, dann `drop`. (3) **R4 (Favoriten im Fixture-Generator):** (a), eine erfundene Mannschaft in den Musterdaten, Favoriten `hockey:900001` und `soccer:900002`, mit der einmaligen Erlaubnis, `entwicklung/sportharness/make_fixtures.py` als Erzeuger der versionierten Musterdaten laufen zu lassen (abgeschottet im eigenen Scope, mit Beleg); mitzuziehen die Stellen, die R4 nennt (in `tests/test_sport.py` die Variable `zug`, die Torhüterzeile und das Kürzel `EHCB`). (4) **B-1 (doctor gegen `get.sh --check` unter Hyprland bei «DMS erkannt»):** (b), für 1.1 nicht gemessen, der Vergleichstest mit Attrappen genügt. **B-4 (KDE-VM-Punkt für den Übergang an einem Verweis):** nein. (5) **B-2 (Historie vor dem Push):** (a), `aa7fa1e` und `cd85076` bleiben, wie sie sind (Nr. 161 (11)). **B-3 (Rückgabewert des Übergangs beim Lesefehler):** (a), `alpe update` bleibt bei 4, wie umgesetzt und beschrieben. (6) **B-5 (Umzug nur mit yay):** (b), nur in der Anzeige des Umzugs (`paket_probe`, `paket_aus`) «(oder yay -S alpe-shell)» anhängen, `--paket` unverändert. **B-6 (Hinweise in `tools/alpe` zu kora und den Effekten):** (b), «(oder yay)» wie `get.sh`, mit dem Test von `doctor pakete`. **B-7 (das doppelte «eingeschaltet war» in `get.sh`):** (b), angleichen, mit `tests/test_get.py` und `echte-tests.md` KDE-VM 30 (a). (7) **B-8 (Ausnahme der Namensprüfung nur für den getroffenen Teil der Zeile):** (c), Vermerk für Phase B in `offene-faelle.md`. **B-15 (Frist für «DMS neben Alpe» in der Namensprüfung):** (a), bleibt; Vermerk in `offene-faelle.md`, entschieden beim Ende des Umzugs. **B-16 (Frist für `docs/plugins-anpassen.md`):** (b), «solange die Anbindung besteht». (8) **B-9 (`get.sh` «Getestet ist Alpe unter …»):** (a), bleibt. (9) **B-10 (`jq` für Claude Code Usage):** (a) mit (b), `jq` als optionale Abhängigkeit in PKGBUILD und Spec, Halbsatz im Changelog. (10) **B-12 (Lizenz im README):** (a), Halbsatz in «Dank und Lizenz» zu `alpe-dienst` und GPL-3.0 (NOTICE). (11) **B-13 (eigenes Hyprland-Design):** nicht in 1.1; der Befund, dass `alpe design apply` unter Hyprland die KWin-Teile mitschreibt, kommt nach 1.1. (12) **B-14 (`GOTOOLCHAIN` beim Bau aus der Quelle):** jetzt (a) (Text berichtigt im Nachtlauf vom 13.12.2026, `e5103e4`), nach 1.1 (c) (Fassung vor dem Bau gegen `core/go.mod` vergleichen, klare Meldung). |

Ausgabedateien für Fremdprogramme (0.8 Nr. 48). Basis: `~/.config`, sofern nichts anderes steht.

| Programm | Alter Name | Neuer Name | Weg | Begründung, Einbindung (für F1) |
|---|---|---|---|---|
| GTK 3/4 | `gtk-3.0/dank-colors.css`, `gtk-4.0/dank-colors.css` | `alpe-colors.css` | Symlink | `@import` in `gtk.css` bzw. `gtk.css` als Link; GTK folgt Links. `gtk.sh` erkennt Import, Marken (`.dms-copy`) und Sicherungen (`*.dms-backup`) aus 1.0 weiter |
| kitty | `kitty/dank-theme.conf`, `dank-tabs.conf` | `alpe-theme.conf`, `alpe-tabs.conf` | Symlink | `include` in `kitty.conf` liest über den Link |
| Alacritty | `alacritty/dank-theme.toml` | `alpe-theme.toml` | Symlink | `import` in `alacritty.toml` |
| WezTerm | `wezterm/colors/dank-theme.toml` | `alpe-theme.toml` | Symlink | Schema-Name = Dateiname (`color_scheme = "dank-theme"`) |
| Ghostty | `ghostty/themes/dankcolors` | `alpecolors` | Symlink | `theme = dankcolors` |
| foot | `foot/dank-colors.ini` | `alpe-colors.ini` | Symlink | `include=` in `foot.ini` |
| Equibop, Vesktop, Vencord | `…/themes/dank-discord.css` | `alpe-discord.css` | Symlink | Auswahl über den Dateinamen; bis F1 stehen beide Namen in der Themenliste |
| pywalfox | `~/.cache/wal/dank-pywalfox.json` | `alpe-pywalfox.json` | Symlink | Zweitkopie; pywalfox selbst liest `wal/colors.json` (unverändert) |
| fcitx5 | `~/.local/share/fcitx5/themes/dms/` | `themes/alpe/` | doppelt schreiben | `Theme=dms` in `classicui.conf` meint den Ordner; ein echter Ordner aus 1.0 wird nicht durch einen Link ersetzt |
| KDE-Farbschema | `~/.local/share/color-schemes/DankMatugen{,Light,Dark}.colors` | `AlpeMatugen…` | doppelt schreiben, alter Name im Inhalt | Name steht in der Datei (`ColorScheme=`, `Name=`); `kdeglobals`, `qt5ct.conf`/`qt6ct.conf` (`color_scheme_path`) und qtengine verweisen darauf. Wer auf dem alten Schema steht, bekommt weiter das alte angewendet |
| Zed | `zed/themes/dank-zed-theme.json` (Themen «DankShell …») | `alpe-zed-theme.json` («Alpe …») | doppelt schreiben, alte Themennamen | Auswahl in `settings.json` über den Themennamen im Inhalt; ein Link ergäbe dieselben Namen doppelt |
| Emacs | `themes/dank-emacs-theme.el` (Thema `dank-emacs`) | `alpe-emacs-theme.el` | doppelt schreiben, alter Themenname | Dateiname und `provide-theme` müssen übereinstimmen |
| Neovim | `nvim/colors/dms.lua`, `nvim/lua/lualine/themes/dms.lua` | unverändert | – | Anbindung an ein fremdes base46 mit `_DMS_SUPPORT`; Name von aussen vorgegeben (Ausnahmeliste «solange die Anbindung besteht», Nr. 60) |
| Shell selbst | `~/.cache/alpe/dms-colors.json`, `dms-typography.json` | `colors.json`, `typography.json` | kein Übergang | liest nur die Shell selbst; alte Dateien räumt F1 weg |
| WirePlumber | `wireplumber/wireplumber.conf.d/51-dms-audio-aliases.conf` | `51-alpe-audio-aliases.conf` | **umbenennen in F1** (0.8 Nr. 73), nie beide gleichzeitig | Namen der Audiogeräte, von `AudioService` geschrieben; WirePlumber liest jede Datei im Ordner, zwei Fassungen würden sich überlagern. Bis F1 schreibt die Shell den alten Namen; F1 benennt um und stellt `AudioService.qml` im selben Schritt auf den neuen Namen, der Rückweg benennt zurück |
| Sicherungen | `gtk-3.0/gtk-theme.dms-backup`, `icon-theme.dms-backup` | `*.alpe-backup` | **alte bleibt unverändert** (Nr. 57): gelesen wird neu, sonst alt; Symbolthema einmal kopiert | enthält das Thema, das beim Abschalten zurückkommt; alter Name weg mit «Umzug-Ende» |

Gespeicherte Kennungen aus D7 (0.8 Nr. 42): wo sie liegen können und was mit ihnen geschieht.

| Kennung (alt → neu) | Kann gespeichert sein in | Ergebnis |
|---|---|---|
| Starter-Einträge `dms_*` → `alpe_*` | `settings.json` (`builtInPluginSettings`, überall im Baum), `session.json` (`dockPins`, `barPinnedApps`, `hiddenApps`, `appOverrides` …) | v44 / Session v8, ganzer Baum; Tests mit Dateien aus 1.0 |
| dieselben | `~/.cache/…/launcher_cache.json` | keine Migration nötig: Kern-Einträge werden beim Laden gegen die lebenden Einträge geprüft, veraltete fallen weg, der Cache wird neu geschrieben |
| dieselben | `appusage.json` | kommt nicht vor: Starter-Einträge werden nicht gezählt (nur Desktop-Einträge) |
| Seiten-IDs `dankbar…`, `dank_dash` → `bar…`, `dash` | `settings.json` `settingsHiddenPages` | **neu in v44** (Nr. 42) |
| dieselben und die Aliasse `dank_island`, `dankdot` | Argument von `ipc call settings …` in eigenen Kürzeln | nicht in Dateien der Shell; F1 (Nr. 44) |
| Logo-Modus und Punkt-Symbol `"dank"` → `"alpe"` | `settings.json` (`launcherLogoMode`, `islandFreeIconMode` in Leisten-, Dock-, Insel-Widgets) | v44, unter diesen Schlüsseln in jeder Tiefe |
| Material-Vorlage `"dank"`, Form `dankLogo` | `session.json` (`materialWallpapers`, `materialWallpaperProfiles`) | Session v8 |
| matugen-Spec `"dms"` → `"alpe"` | `settings.json` `matugenSpec`; `cache.json` (`matugenAppliedKey`, Vorschauen) | v44; der Cache-Schlüssel passt einmal nicht, matugen läuft dann einmal neu |
| Einstellungsschlüssel `dankLauncherV2*`, `runDmsMatugenTemplates`, `dmsWindowsFloatingSeeded`, Werte `"dms"` | `settings.json` | v43 (D5) |
| Plugin `dankNotepadModule` | `session.json` `builtInPluginState`, `plugin_settings.json` | bleibt als Altdaten liegen (0.8 Nr. 37), wird nicht mehr gelesen |
| IPC-Ziel `dankdash`, Befehle `dms …`, `dank16`, `dms://` | Hyprland-Dateien, KWin-Kürzel (`alpe-cmd-*`, `net.local.*`), `hypridle.conf`, eigene Skripte | F1 (Nr. 44) |
| Bar-Widget-Kennungen (`launcherButton`, `clock` …) | `settings.json` `barConfigs` | in D7 nicht umbenannt (geprüft: kein Widget-ID-Literal mit altem Namen entfernt) |
| Fähigkeit `dankbar-widget`, `requires_dms` | `plugin.json` fremder Plugins | keine Migration: Die Fähigkeit wertet die Shell nicht aus, `requires_dms` wird nicht mehr gelesen (Hinweis entfällt); Anleitung `docs/plugins-anpassen.md` |
| Module und Typen `qs.DCommon.*`, `D*`, `Dank*`, Funktionen `PopoutService.toggleDankLauncherV2` u. ä. | QML fremder Plugins | Hüllen bis D7.8, Anleitung; nicht in Datendateien |
| Kürzel-Quelle `"dms"`, Aktionsart `"dms"`, JSON-Felder `dmsStatus` … | nur zur Laufzeit zwischen Dienst und Oberfläche | nichts gespeichert |
| Layer-Namensräume `dms:…` → `alpe:…` (D7.7a2) | eigene `layerrule`/`layer_rule` in Hyprland-Dateien; KWin kennt keine Layer-Regeln (Fensterregeln in `kwinrulesrc` treffen Fensterklassen, nicht Namensräume) | **F1 deckt ab** (7.4 Schritt 6). PC (nur gelesen): kommt nicht vor |
| `ALPE_DANKBAR_LAYER`, `ALPE_DANKISLAND_LAYER` → `ALPE_BAR_LAYER`, `ALPE_ISLAND_LAYER` (D7.7a2) | `env =` in Hyprland-Dateien, `~/.config/environment.d/*.conf`, Drop-ins von `alpe.service` | **F1 deckt ab** (7.4 Schritt 6, 7.2 Schritt 7). PC: kommt nicht vor |
| systemd-Einheit `app-dms-…` → `app-alpe-…` (D7.7a2) | Overrides unter `~/.config/systemd/user/app-dms-*.d/` | **F1 deckt ab**: Ordner umbenennen (7.2 Schritt 7). PC: keine Overrides |
| IPC-Antworten `DANK_ISLAND_…`/`DANK_DOT_…` → `ISLAND_…`/`DOT_…` (D7.7a2) | eigene Skripte, die die Antwort auswerten | **F1 deckt nicht ab** (Skripte der Nutzer werden nicht umgeschrieben): Hinweis im Protokoll des Umzugs und im CHANGELOG. PC: kommt nicht vor |
| Auswahl-Eintrag `dms-open` → `alpe-open` (D7.7a2) | `mimeapps.list` | **F1 deckt ab** (0.8 Nr. 50). PC: fünf Einträge für Archive |
---

## 1. Zielstruktur des Repos

```
alpe/
├── shell/                 QML (bisher dux-shell/quickshell/), Einstieg shell/shell.qml
│   ├── DCommon/           bisher Submodul dux-qml-common/DCommon – jetzt normaler Ordner
│   ├── Common/ Services/ Modules/ Modals/ Widgets/ Shaders/ matugen/ assets/ scripts/
│   ├── translations/      (Umfang: Frage 4)
│   └── tests/             Node-Tests des Ursprungs (*.test.mjs), soweit sie bleiben
├── core/                  Go-Dienst (bisher dux-shell/core/), Modul github.com/alpe-shell/alpe/core
│   └── cmd/alpe-dienst/   bisher cmd/dms
├── plugins/               alpeMeteoSwiss, alpeRadar, alpeSport (unverändert)
├── lockscreen/            org.alpe.desktop (KDE-Sperre) + hyprlock-Vorlage
├── tools/                 alpe (CLI), design.py, einrichten.sh (bisher install.sh), umzug.py (neu),
│                          kde-sitzung.sh, lockscreen.sh, kuerzel.py, titelleisten.py, …
├── packaging/
│   ├── arch/PKGBUILD
│   ├── fedora/alpe-shell.spec
│   ├── systemd/alpe.service
│   └── desktop/           *.desktop, Icon
├── design/  assets/  docs/  entwicklung/  tests/
├── Makefile               build | install DESTDIR=… PREFIX=… | test | dist
├── get.sh                 Einzeiler-Installation (neu: installiert das Paket)
├── LICENSE                MIT, Alpe (Copyright-Zeile wie bisher)
├── NOTICE                 Herkunft DMS + alle Fremdteile (siehe 3)
├── CHANGELOG.md  README.md
```

Begründung:
- **`shell/` und `core/`** statt `quickshell/`: der Ordner enthält Alpes Oberfläche, nicht
  Quickshell. `core/` bleibt `core/` – in Phase B wird der Go-Dienst durch Rust ersetzt; ein
  sprechender, technikneutraler Name überlebt das.
- `DCommon` behält seinen Namen (Import-Namespace in Hunderten Dateien; «D» trifft keine der
  Suchen nach dms/dux/dank). Ebenso `DBar`, `DDash`, `DIsland`, `DListView` usw.
- **Installierter Baum spiegelt das Repo** unter `/usr/share/alpe/` (`shell/`, `plugins/`,
  `tools/`, `design/`, `lockscreen/`). So findet `tools/alpe` alles über denselben relativen Pfad
  wie im Repo – Entwicklung und Paket nutzen denselben Code ohne Sonderfälle.
- `BASE`, `shell/*.patch`, `rerere/`, `tools/upstream.sh`, der Rebuild in `install.sh`,
  `tools/backend.sh` und `~/dux-shell` entfallen.

Das Go-Binary bettet die Oberfläche **nicht** mehr ein (Bau ohne Tag `withshell`). Der Dienst
startet mit `-c /usr/share/alpe/shell`. Vorteil: Werkzeuge (lockscreen.sh, alpe-kwin.py,
Seitenprüfungen) lesen dieselben Dateien, die laufen; kein Entpacken nach `~/.cache` beim Start;
das Binary wird deutlich kleiner. Entwicklung: `-c ~/alpe/shell` (siehe 6.5).

---

## 2. Namensentscheide

### 2.1 Dienst-Binary vs. CLI «alpe» – Entscheid

**Zwei Programme mit klarer Rolle:**

| Programm | Was | Pfad |
|---|---|---|
| `alpe` | Befehl für Menschen (heute `tools/alpe`, Bash): doctor, update, design, kde, kuerzel, entfernen, umzug, entwicklung, … Unbekannte Befehle gehen an `alpe-dienst` weiter (`alpe ipc call …`, `alpe restart` usw.) | `/usr/bin/alpe` → `/usr/share/alpe/tools/alpe` |
| `alpe-dienst` | Go-Dienst + dessen Unterbefehle (bisher `dms`) | `/usr/bin/alpe-dienst` |

Begründung:
- **Phase A schreibt nichts neu.** Ein einziges Programm hiesse, entweder die Alpe-Befehle in Go
  nachzubauen oder das Bash-Skript als Go-Unterbefehle einzuhängen. Beides ist Neubau, und in
  Phase B fliegt der Go-Teil ohnehin raus. Das heutige Muster (CLI vorne, Dienst dahinter) ist
  erprobt.
- **Zusammenstösse vermeiden:** Beide kennen `doctor`, `version`, `backup`, `restart`, `update`
  mit verschiedener Bedeutung. Getrennte Namen halten das sauber; `alpe` entscheidet, was es
  selbst macht.
- **Leistung:** Die Oberfläche ruft den Dienst an 50+ Stellen direkt auf (`dms cl copy`,
  `dms matugen queue`, `dms ipc …`). Diese Aufrufe gehen künftig direkt an `alpe-dienst`, ohne
  einen Bash-Start dazwischen.
- `alpe-dienst` ist 11 Zeichen – passt in `comm` (15), heisst so in `ps`, `top`, `systemctl`.
- Deutsch statt `alped`/`alpe-core`, weil der Name in Prozessanzeigen sichtbar ist und
  Oberflächentexte deutsch sind. (Wer lieber `alped` will: Frage 1.)

### 2.2 Umbenennungstabelle

| Heute | Neu |
|---|---|
| Paket `dux-shell` / `dms-shell` | Paket **`alpe-shell`** (Arch und Fedora), ohne `conflicts` (siehe 6.2) |
| `/usr/bin/dms` | `/usr/bin/alpe-dienst` |
| `dms.service` | **`alpe.service`** (user unit, im Paket; `MALLOC_ARENA_MAX=2` fest drin; ~~`BusName=org.freedesktop.Notifications` bleibt~~ **ohne `BusName=`**, 0.8 Nr. 120) |
| Drop-in `kwin.conf` (`QT_QPA_PLATFORMTHEME=kde`) | `alpe.service.d/kde.conf`, geschrieben von `alpe kde ein` (nicht im Paket – unter Hyprland falsch) |
| `~/.config/dms/` | `~/.config/alpe/` (zusammengeführt, siehe 7) |
| `~/.local/state/dms/` (+ Symlink `DankMaterialShell`) | `~/.local/state/alpe/` |
| `~/.cache/dms/` | `~/.cache/alpe/` (nur Zwischenablage-Verlauf und Mitteilungsverlauf ziehen um, Rest baut sich neu) |
| `~/.config/hypr/dms/*.lua` | `~/.config/hypr/alpe/*.lua` (siehe 7.4: heutiges `hypr/alpe.conf` ist eine **Datei** und kollidiert – fällt weg) |
| `/etc/xdg/quickshell/dms-plugins` (System-Plugins) | `/usr/share/alpe/plugins` |
| `$XDG_RUNTIME_DIR/dms-<pid>.sock`, Suche nach `dms`/`danklinux` | `alpe-<pid>.sock` |
| Umgebungsvariablen `DMS_*` (≈40, z. B. `DMS_SHELL_DIR`, `DMS_SOCKET`, `DMS_POLICY_*`) | `ALPE_*` (Achtung bei bestehenden `ALPE_*` der Werkzeuge: Liste wird auf Kollisionen geprüft) |
| Desktop-ID/App-ID `dev.duxlabs.shell` (+ `.notepad`, `dms-open.desktop`) | **`io.github.alpe_shell.Alpe`** (+ `.Notepad`, `.Open`) – Vorschlag, Frage 2 |
| D-Bus `dev.duxlabs.KwinBridge`, `dev.duxlabs.NMAgent`, `com.danklinux.dms` | `io.github.alpe_shell.Alpe.KwinBridge`, `….NMAgent`, `io.github.alpe_shell.Alpe` |
| KWin-Skript `Services/kwin/dms-bridge.js`, Skriptname `dms-bridge`, Befehle `dms-cmd-*` | `alpe-bridge.js`, `alpe-bridge`, `alpe-cmd-*` |
| kglobalaccel-Aktionen `dms-launcher`, `dms-clipboard`, … (Komponente `kwin`) | `alpe-launcher`, `alpe-clipboard`, … – Tasten werden übernommen (7.3) |
| kitty `dank-theme.conf`, `dank-tabs.conf` (matugen-Vorlagen, Design) | `alpe-theme.conf`, `alpe-tabs.conf` (+ `include`-Zeilen in kitty.conf) |
| matugen-Vorlagen `dank*.json`, `dank-zed.json`, `dank-emacs.el`, `dms-theme.vsix` | `alpe*` (VS-Code-Erweiterung: Frage 5) |
| Go-Modul `github.com/duxlabs-dev/dux-shell/core` | `github.com/alpe-shell/alpe/core` |
| QML-Typen/Dateien `DMSService`, `DMSNetworkService`, `DMSShell*.qml`, `DankBar`, `DankDash`, `dankLauncherV2` … | siehe 2.3.2 (D7, Namensregel 2.3.0) |
| Einstellungs-Schlüssel/-Werte mit dank/dms (`dankLauncherV2`, `alpeLockStyle: "dms"`, …) | umbenannt **mit Migration** in `SettingsData` (Versionssprung, alte Datei als `settings.v<N>.json`) |
| Texte «DMS», «Dux Modular Shell», «DankMaterialShell», Willkommens-/Changelog-Dialog | weg bzw. «Alpe»; `Brand.apply()`-Ersetzung entfällt; Über-Seite: «basiert ursprünglich auf der Dux Modular Shell (MIT)» |
| `Brand.heldPackages: ["dux-shell","dms","dms-cli"]` | entfällt (Alpe wird normal über die Paketverwaltung aktualisiert) |
| Prozessname über `~/.local/share/applications/dev.duxlabs.shell.desktop` | entfällt – das Paket liefert die eigene Desktop-Datei |

**Begründete Ausnahmen** (bleiben, werden in der Abnahme-Liste geführt; massgeblich ist seit 0.8 die Ausnahmeliste mit Fristen in 2.3.3):
- Go-Abhängigkeiten `github.com/duxlabs-dev/dux-go` und `dux-gop` (MIT, Avenge Media). Beide sind
  sauber parametrisiert (z. B. `shellapp.ID`), enthalten selbst keine sichtbaren Namen. Sie stehen
  in `go.mod`/`go.sum` und in Importzeilen. Alternative: Frage 9.
- Umzugscode und Tests dazu (`tools/umzug.py`, `tests/test_umzug_*.py` und `tests/umzug_gemeinsam.py`, bis zum
  Nachtlauf vom 07.12.2026 eine Datei `tests/test_umzug.py`; Testdaten): müssen die
  alten Namen kennen.
- `NOTICE`, README-Abschnitt «Herkunft», `CHANGELOG.md`, `LICENSE`-Verweis.

### 2.3 D7: Umbenennung der internen Namen (0.8, freigegeben 22.11.2026)

Ziel: Nach D7 trifft eine Suche nach `dms|dank|dux` (Gross/klein) in `shell/`, `core/`, `plugins/`
und `tools/` nur noch die Einträge der Ausnahmeliste (2.3.3). Skriptbasiert, ein Commit pro
Bereich, `bash tools/test.sh` nach jedem Commit, Ladeprüfung auf dem Endstand. Reihenfolge:
direkt nach D6, vor E1 (0.8 Nr. 6).

#### 2.3.0 Namensregel (0.8 Nr. 7)

1. **Interne Typen und Bezeichner ohne Marke**, nach ihrer Rolle: `ShellBackend`, `dash`,
   `palette16`.
2. **Nach aussen sichtbare Kennungen mit `alpe`:** D-Bus-Namen, App-ID, CLI (`alpe`,
   `alpe-dienst`), Plugin-Namensraum (`requires_alpe`, Starter-Plugins `alpe_*`), gespeicherte
   Kennungen, die Nutzer oder Fremdprogramme sehen (Regel-IDs, Vorlagen- und Themennamen).
3. **Ausnahme Widget-Bibliothek: Präfix `Alpe`** (`AlpeButton`, `AlpeTextField`, `AlpeIcon` …),
   weil neutrale Namen mit QtQuick.Controls kollidieren (geprüft: `Button`, `TextField`,
   `Slider`, `Switch`, `ListView`, `Popup`, `Dialog`, `ToolTip`, `Icon` gibt es dort) und weil
   das die Plugin-API ist.
4. **Kollisionsprüfung** für jeden neuen Namen gegen bestehende Alpe-Typen und -Bezeichner
   (Dateinamen und `git grep -w`), Qt-Typen (1208 aus `/usr/lib/qt6/qml/**/*.qmltypes`) und
   Quickshell-Typen (139). Das Skript (D7.0) wiederholt die Prüfung vor jedem Lauf.

**Lesart von Nr. 3: Variante B** (0.8 Nr. 20). Die 77 `D*`-Typen aus DCommon (`DButton`,
`DIcon` …, ≈1330 Verwendungen in der Shell) heissen `Alpe*`. Abgeleitet aus Regel 1 und 3 für die
übrigen 36 `D*`-Typen ausserhalb von DCommon: Was in einem Modul liegt, das Plugins importieren,
und ein Baustein ist (`qs.Widgets`: `DPopout`, `DTooltip`, `DContextMenu`, `DSeekbar` …;
`qs.Modals.Common`: `DModal`, `DModalHost`), gehört zur Bibliothek und heisst `Alpe*`; rein
interne Typen verlieren das «D» (`DBarWindow` → `BarWindow`, `DDashPopout` → `DashPopout`,
`DIslandSurface` → `IslandSurface`, Einstellungsseiten `DBarTab` → `BarTab` …). `DSearchService` heisst nach seiner Funktion `FileSearchService` (0.8 Nr. 26). Die genaue
Liste erzeugt D7.0 (Zuordnungstabelle im Repo) mit Kollisionsprüfung.

**Module (0.8 Nr. 21).** Quickshell lädt Shell-Module nur über `qs.<Pfad>` (der Baum hat keine
eigenen `qmldir`; Verzeichnis = Modul). Der Namensraum Alpe ist darum `qs.Alpe.*` (Ordner
`shell/Alpe/`); eine URI ohne `qs.` (`Alpe.Common`) bräuchte einen eigenen QML-Importpfad samt
`qmldir` neben dem Mechanismus von Quickshell und ist nicht vorgesehen. Gemessen, was Plugins
importieren (Alpe-Plugins und die vier fremden): `qs.Common` 76, `qs.DCommon.Widgets` 52,
`qs.Services` 18, `qs.Modules.Plugins` 17, `qs.Widgets` 14, `qs.Modules.DDash` 6 (alpeSport,
alpeRadar), `qs.Modals.Common` 3. Zuordnung in 2.3.2.

**Übergang für fremde Plugins bis D7.8:** sathiAi benutzt `qs.DCommon.Widgets` und `D*`-Typen
direkt (`DActionButton`, `DTextField`, `DDropdown`, `DButton`, `DToggle`, `DSpinner`), hueManager,
claudeCodeUsage und calculator die `Dank*`-Hüllen aus `qs.Widgets`. Damit lokale Kopien bis zur
Bestätigung weiterladen, bleiben bis D7.8 vorübergehend: die `Dank*`-Hüllen (auf `Alpe*`
umgestellt) und ein Ordner `shell/DCommon/Widgets/` mit erzeugten `D*`-Hüllen auf `Alpe*`. Beides
ist markiert und fällt in D7.8 vollständig weg.

#### 2.3.1 Umfang (gemessen, Stand `fab0760`)

| Was | Menge |
|---|---|
| Dateien mit dms/dank im Namen (`shell/`, `core/`) | 105, davon **91 reine Weiterleitungen** (40 `Widgets/Dank*`, 33 `Modules/DankBar/Widgets/*`, 14 `Modules/DankDash/*`, 3 `Common/Dank*`, `Modals/Common/DankModal`) – die Shell selbst benutzt keine davon |
| echte Dateien | `DMSShell.qml`, `DMSShellIPC.qml`, `Services/DMSService.qml`, `Services/DMSNetworkService.qml`, `Services/CalendarDankBackend.qml`, `core/internal/dank16/`, `core/internal/config/dms.go`, matugen `dank.json`, `dank-zed.json`, `dank-emacs.el` |
| Bezeichner Oberfläche (QML/JS, mit DCommon) | 311 verschiedene, ≈2000 Vorkommen (`DMSService` 472, `dmsBin` 73, `DMSNetworkService` 65, `DankBar` 35, `dankDashPopout` 32, `dankLauncherV2Modal` 31 …) |
| Bezeichner Dienst (Go) | 161 verschiedene, ≈1170 Vorkommen (`dmsDir`, `dmsPath`, `DMSStatus`, `dank16` …) |
| Gespeicherte Kennungen | Seiten-IDs `dankbar*`, `dank_dash`, Starter-Plugins `dms_*`, Logo-Modus und Material-Vorlage `"dank"`, matugen-Spec `"dms"`, Kürzel-Quelle `"dms"`/`"dms-default"`, Regel-IDs `dms-floating-windows`/`dms-window-opaque`, Marke `-- DMS-RULE:` |
| Dateien bei Fremdprogrammen | Cache `dms-colors.json`, `dms-typography.json`; kitty `dank-theme.conf`/`dank-tabs.conf`; fcitx5-Thema `dms`; Lualine-Thema `dms` |
| IPC | Ziel `dankdash` (Doppel zu `dash`) |
| Plugin-Beschreibung | `requires_dms`, Fähigkeit `dankbar-widget` (alpeSport); `requires: ["dms"]` (calculator, nur Information, wird nicht ausgewertet) |

#### 2.3.2 Zuordnung (freigegeben; nach Regel 2.3.0 geprüft)

Spalte «R» = Regel aus 2.3.0. Kollisionen: geprüft wie in 2.3.0 Nr. 4; gefundene stehen in der
letzten Spalte mit der Ausweichlösung.

| Heute | Neu | R | Kollision |
|---|---|---|---|
| `DMSService` | `ShellBackend` | 1 | keine |
| `DMSNetworkService` | `BackendNetworkService` | 1 | keine |
| `DMSShell.qml`, `DMSShellIPC.qml` | `ShellMain.qml`, `ShellIpc.qml` | 1 | `ShellRoot` (erste Wahl) ist ein Quickshell-Typ → `ShellMain`; `AlpeShell*` aus der ersten Fassung widerspricht Regel 1 |
| `CalendarDankBackend.qml` | `CalendarDuxBackend.qml` | – | keine; «Dux» ist hier der Name der fremden App (Ausnahmeliste) |
| `Proc.dmsBin`, `checkDMSCapabilities` | `backendBin`, `checkBackendCapabilities` | 1 | keine |
| `dmsAvailable` | `backendReachable` | 1 | `backendAvailable` gibt es schon (`ThemeAutoService`, andere Bedeutung) |
| `isDmsAction`, `dmsActions`, `DMS_ACTION_ARGS`, Aktionsart `"dms"` | `isShellAction`, `shellActions`, `SHELL_ACTION_ARGS`, `"shell-action"` | 1 | `"shell"` ist schon die Aktionsart von `spawn_shell` → `"shell-action"` (0.8 Nr. 36) |
| `DankBar…`, `dankBar…` (Rest-Bezeichner) | `Bar…`, `bar…` | 1 | keine (`Bar` ist weder Qt- noch Quickshell-Typ) |
| `DankDash…`, `dankDashPopout(Loader)` | `Dash…`, `dashPopout(Loader)` | 1 | keine |
| `DankIsland…`, `dankIsland…`, `DankDot` | `Island…`, `island…`, `Dot` | 1 | keine |
| `dankLauncherV2Modal(Loader)` u. ä. | `launcherModal(Loader)` | 1 | keine |
| `hyprDmsDir`, `dmsParsedArgs` | `hyprAppDir`, `shellParsedArgs` | 1 | keine |
| `dmsStatus` (QML, JSON zwischen Dienst und Oberfläche) | `fragmentStatus` | 1 | `includeStatus` gibt es schon (`DisplayConfigState`) |
| Go: `dmsDir`, `dmsState`, `DMSStatus`, `LoadDMSRules` … | `appDir`, `appState`, `FragmentStatus`, `LoadShellRules` … | 1 | keine |
| Go: `dmsPath` (Pfad der Oberfläche) | `shellConfigPath` | 1 | `shellPath` gibt es schon (doctor, Schriftprüfung) |
| Go-Paket `internal/dank16`, Befehl `alpe-dienst dank16` | `internal/palette16`, Befehl `palette16` | 1 | keine; kein Aufrufer ausserhalb des Dienstes |
| Importname `danklog` (dux-go bleibt) | `duxlog` | – | keine; «dux» = Name des fremden Moduls (Ausnahmeliste) |
| Widget-Typen `D*` (77 in DCommon, Bibliotheks-Typen in `qs.Widgets` und `qs.Modals.Common`) | `Alpe*` (`AlpeButton`, `AlpeIcon`, `AlpeTextField` …); die 44 `Dank*`-Hüllen entfallen (D7.8) | 3 | keine mit Qt/Quickshell; keine mit bestehenden `Alpe*`-Dateien (`AlpeKwinTab` … sind Seiten). Vollständige Liste in der Zuordnungstabelle (D7.0) |
| übrige `D*`-Typen (intern) | ohne «D» (`BarWindow`, `DashPopout`, `IslandSurface`, `BarTab` …) | 1 | Prüfung je Name in D7.0 |
| Modul `qs.DCommon.*` (Ordner `DCommon/`: Common, Widgets, Session, FileBrowser, Shaders, assets, translations) | `qs.Alpe.*` (Ordner `Alpe/`); **Widget-Bibliothek für Plugins: `import qs.Alpe.Widgets`** (`shell/Alpe/Widgets/`), dazu `qs.Alpe.Common`, `qs.Alpe.Session`, `qs.Alpe.FileBrowser` | API | Plugins importieren `qs.DCommon.Widgets`; keine Kollision (`Modules/Lock/Alpe` ist `qs.Modules.Lock.Alpe`) |
| Modul `qs.Modules.DDash` (+ Overview, Media, Weather, Wellbeing, utils) | `qs.Alpe.Dash` (Ordner `Alpe/Dash/`) | API | alpeSport, alpeRadar importieren es; keine |
| Modul `qs.Modules.DBar` (+ Widgets, Popouts) | `qs.Modules.Bar` | 1 | intern; keine (weder Ordner noch Qt-/Quickshell-Typ `Bar`) |
| Modul `qs.Modules.DIsland` (+ Activities) | `qs.Modules.Island` | 1 | intern; keine |
| Modul `qs.Modals.DLauncherV2` | `qs.Modals.Launcher` | 1 | intern; keine |
| Harness-Module `entwicklung/*/qs/DCommon/**/qmldir` | `…/qs/Alpe/**/qmldir` | – | im Verschiebe-Commit mit |
| Seiten-IDs `dankbar`, `dankbar_appearance`, `dankbar_dot`, `dankbar_settings`, `dankbar_widgets`, `dank_dash` | `bar`, `bar_appearance`, `bar_dot`, `bar_settings`, `bar_widgets`, `dash` | 1 | im Skript gegen bestehende Seiten-IDs prüfen |
| Starter-Plugins `dms_settings` … `dms_vpn` | `alpe_settings` … `alpe_vpn` | 2 | keine |
| Logo-Modus `"dank"`, Material-Vorlage `"dank"` (Ebene `dankLogo`) | `"alpe"`, Vorlage «Alpe», Form = Alpe-Zeichen (0.8 Nr. 13) | 2 | keine |
| matugen-Spec `"dms"` (`SpecDMS`) | `"alpe"` | 2 | keine |
| Kürzel-Quelle `"dms"`, `"dms-default"` | `"shell"`, `"shell-default"` | 1 | intern zwischen Dienst und Oberfläche; keine |
| Regel-IDs `dms-floating-windows`, `dms-window-opaque`; Marke `-- DMS-RULE:` | `alpe-floating-windows`, `alpe-window-opaque`; `-- ALPE-RULE:` (alte Marke wird gelesen, beim nächsten Schreiben ersetzt) | 2 | keine |
| Cache `dms-colors.json`, `dms-typography.json` | `colors.json`, `typography.json` | 1 | keine im Ordner `~/.cache/alpe` |
| matugen-Vorlagen `dank.json`, `dank-zed.json`, `dank-emacs.el`, kitty `dank-*.conf`, fcitx5-/Lualine-Thema `dms` | `alpe*` | 2 | keine; Einbindung in den Fremdprogrammen schreibt F1 um |
| IPC-Ziel `dankdash` | entfällt (`dash` bleibt) | – | – |
| Hotspot-Verbindung «DankMaterialShell Hotspot» | «Alpe Hotspot»; die alte wird erkannt und weiter benutzt, neu angelegt wird nur der Alpe-Name (0.8 Nr. 16) | 2 | keine |
| `plugin.json`: `requires_dms`, Fähigkeit `dankbar-widget` | `requires_alpe`, `bar-widget` | 2 | keine |
| Plugin `dankNotepadModule` (Store-Plugin des Ursprungs, Sonderweg im Notizblock) | Anbindung entfällt | – | – |
| «Wallpaper creator», Annahme von `dms://` | entfällt (0.8 Nr. 14) | – | – |
| 91 Weiterleitungen, `Common/Deprecation.qml` | entfallen (D7.8) | – | – |

Gespeicherte Kennungen ziehen mit **Migration v44** um (wie v43, `settings.v43.json` bleibt
liegen; Session-Daten wie `builtInPluginState` im selben Zug).

#### 2.3.3 Ausnahmeliste (0.8 Nr. 18: nur von aussen vorgegebene Namen, je mit Frist)

| Eintrag | Warum von aussen vorgegeben | Erledigt bis |
|---|---|---|
| Go-Module `github.com/duxlabs-dev/dux-go`, `dux-gop` (Importpfade, `go.mod`/`go.sum`), Importname `duxlog` | fremde Bibliotheken (0.4 Nr. 9) | Abschluss von Phase B (Go-Dienst durch Rust ersetzt) |
| Herkunft: NOTICE, LICENSE-Vermerk, `LICENSE_CHANGE_12_11_2025.md`, README «Herkunft», `CHANGELOG.md`, `Brand.upstream*`, Herkunftszeile der Über-Seite | Rechtspflicht bzw. historische Angabe | dauerhaft |
| Lesen alter Namen bei der Migration: `SettingsStore` v43/v44, `SESSION_BACKED_PLUGIN_IDS` (Altdaten von `dankNotepadModule`, 0.8 Nr. 37), Kopfzeile «DMS Include Configs», Marke `-- DMS-RULE:`, Hotspot-Name, Erkennung von `dms`-Befehlen in eigenen Kürzeln (`KeybindsContent.qml`, 0.8 Nr. 38), Sicherungen `gtk-theme.dms-backup`/`icon-theme.dms-backup` und Marken `.dms-copy` (nie umbenannt, 0.8 Nr. 57), alte Ausgabenamen für Fremdprogramme (Links und zweite Fassungen, 0.8 Nr. 59), Umzugscode `tools/umzug.py` und seine Tests/Testdaten | Daten aus 1.0 auf den Rechnern der Nutzer | sobald der Umzug von 1.0 nicht mehr unterstützt wird, frühestens mit dem ersten Release nach Abschluss von Phase B (0.8 Nr. 23) |
| Fremde App «Dux Calendar»: `dev.duxlabs.calendar`, Socket `dankcal`, `CalendarDuxBackend.qml` | Namen der fremden App | solange die Anbindung besteht |
| Fremdes Programm `dsearch` («dux-search», `github.com/duxlabs-dev/dux-search`): Programmname, Bezugsquelle im Starter-Hinweis, doctor-Eintrag | Name und Quelle des fremden Programms (0.8 Nr. 26) | solange die Anbindung besteht; in E3 optionale Abhängigkeit (`optdepends` im PKGBUILD, `Recommends:` in der RPM-Spec), keine harte |
| PAM-Dienste `dankshell`, `dankshell-u2f`, Blockmarken «DMS LOCKSCREEN AUTH»; Richtlinien `/usr/share/dms`, `/etc/dms`; alle anderen paketierten Pfade | heute vom Paket `dux-shell`/`dms` belegt | **E1** (zwingend, 0.8 Nr. 16; alte Blöcke erkennen) – **umgesetzt am 25.11.2026:** PAM-Dienste `alpe`, `alpe-u2f` (unter der Richtlinie `alpe-fprint`), im Nutzerordner `alpe`; Blockmarken «ALPE LOCKSCREEN AUTH» / «ALPE LOCKSCREEN U2F AUTH»; Richtlinien `/usr/share/alpe/cli-policy.json`, `/etc/alpe/cli-policy.json`. Die Dienste und Blöcke von 1.0 werden erkannt (Meldung beim Abgleich; die Sperre nimmt sie als Rückfall, solange es die neuen nicht gibt) und nie geschrieben, umbenannt oder gelöscht; im Code stehen sie nur zwischen Marken mit Frist «Umzug-Ende». Die Einträge der Ausnahmeliste mit Frist E1 sind weg. Seit 0.8 Nr. 118 löst `auth sync` eine eigene `dankshell` nicht ab (seit Nr. 135 auch eine eigene `dankshell-u2f` nicht), seit Nr. 119 gilt `/etc/dms/cli-policy.json` als Rückfall (`/usr/share/dms` nie) |
| CUPS `requesting-user-name` `dms` | Besitzerkennung von Abonnements in cupsd (Befund in `offene-faelle.md`) | D7.7: Benutzername zur Laufzeit (`os/user`, Rückfall `alpe`); `dms` nur noch beim einmaligen Kündigen alter Abonnements (siehe unten), Frist wie Migration |
| Dateien fremder Plugins im Original, Herkunftsvermerke im README von `~/alpe-plugins` | Lizenz/Herkunft | dauerhaft |
| ~~`Brand.heldPackages` (`dux-shell`, `dms`, `dms-cli`)~~ | Paketnamen des Ursprungs | ~~**E4** (0.8 Nr. 17)~~ entfernt in E4.6, Ausnahmen gestrichen |
| Neovim: `nvim/colors/dms.lua`, Lualine-Thema `dms`, `_DMS_SUPPORT` | Anbindung an ein fremdes base46, das diese Namen erwartet (0.8 Nr. 60) | solange die Anbindung besteht |
| WirePlumber: `~/.config/wireplumber/wireplumber.conf.d/51-dms-audio-aliases.conf` (`AudioService.qml`) | Datei aus 1.0, liegt auf den Rechnern schon dort; WirePlumber liest jede Datei im Ordner, eine zweite unter neuem Namen würde sich mit ihr überlagern | **F1** (0.8 Nr. 73): Der Umzug benennt sie in `51-alpe-audio-aliases.conf` um, im selben Schritt stellt F1 `AudioService` auf den neuen Namen um; nie beide gleichzeitig – **erledigt in F1.4** (Nachtlauf vom 05.12.2026): `AudioService` nur noch mit `51-alpe-audio-aliases.conf`, Eintrag aus `tools/namen-ausnahmen.txt` entfernt |

**Alte CUPS-Abonnements (0.8 Nr. 22), gewählt: einmal kündigen.** Der Dienst legte Abonnements
mit Laufzeit 0 (Abfrageweg; bei cupsd bedeutet 0 «ohne Ende», sofern `MaxLeaseDuration` es
zulässt – `cupsd.conf` ist nur für root lesbar und liess sich nicht prüfen) bzw. 86400 s (D-Bus)
an. Auf ein Auslaufen ist also kein Verlass. Beim ersten Start fragt der Dienst darum einmal
`Get-Subscriptions` ab und kündigt nur Abonnements mit Besitzer `dms`, deren Ereignisliste und
Zustellweg (`ippget` bzw. `dbus://`) denen des Dienstes entsprechen; danach eine Marke in
`~/.local/state/alpe/` (0.8 Nr. 30; nicht unter `~/.config`). Befund am PC (22.11.2026, lesend über IPP): kein Abonnement mit Besitzer
`dms`, eines des angemeldeten Benutzers (`dbus://`, Auftragsereignisse, 3600 s – nicht vom Dienst). Test mit
einer IPP-Attrappe.

**Marken statt Zeileneinträge (0.8 Nr. 64).** Bereiche im Code, die zur Zeile «Lesen alter Namen
bei der Migration» gehören, stehen zwischen zwei Kommentarzeilen `alpe-namen-ausnahme: umzug-ende`.
Die Namensprüfung nimmt alles zwischen den Marken aus und meldet Marken ohne Gegenstück, mit
unbekannter Frist oder ohne Fundstelle dazwischen. `bash tools/namen-pruefen.sh --bereiche` listet
sie; mit «Umzug-Ende» fallen die Bereiche samt Marken weg – **ausser** Bereichen, die Sicherungen von 1.0 schützen
(`SICHERUNGEN` in `tools/entfernen.sh`, `RESTORE_SKIP_NAMEN` in `tools/alpe`, Testdaten dazu; Nr. 57): sie bleiben. **Seit
N5** (0.8 Nr. 151 (5)) decken die beiden Listen Einträge «dauerhaft» in `tools/namen-ausnahmen.txt` statt Marken; die
Testdaten dazu tragen weiter Marken «umzug-ende» und werden bei Umzug-Ende umgestellt, nicht gelöscht. Die Zeilen-Ausnahmen
mit Frist Umzug-Ende für `tools/alpe` und `tools/entfernen.sh` decken nur noch die Stellen ausserhalb der Marken; die für
`tools/backend.sh` entfiel (die Marke umfasst die ganze Datei). Bereiche mit Logik, die bleibt (Rang der
Kürzel-Komponenten in `alpe-kwin.py`, Testdaten in `tests/test_kwin.py`), werden dann umgeschrieben, nicht gelöscht. Ohne
Namen des Ursprungs und darum ohne Marke, aber auch Umzug-Ende: der alte Ort `~/.cache/alpe/layout.vorher.json`
(`lockscreen.sh`, `entfernen.sh`; Nr. 149 (4)).

Alles andere ist nach D7 ein Fehler der Namensprüfung. `tools/namen-pruefen.sh` (aus G1
vorgezogen) meldet ab D7.0 und schlägt ab D7.8 in `tools/test.sh` fehl.

#### 2.3.4 Plugins

**`requires_alpe` (0.8 Nr. 12), Entscheid:** `PluginService` prüft das Feld gegen
`Brand.version` (Alpe, z. B. 1.1) mit derselben Ausdruckssyntax wie heute (`>=1.1`, `<2` …).
Ergebnis ist **ein Hinweis, keine Ladesperre** – wie heute bei `requires_dms`: Markierung in der
Plugin-Liste und Hinweis auf der Plugin-Seite («Braucht Alpe 1.2»). Begründung: Eine Sperre
schützt vor nichts, was der Hinweis nicht auch zeigt, nähme aber Plugins weg, deren Angabe zu
streng ist. `requires_dms` wird nicht mehr gelesen; der Test in `plugin-reload.test.mjs` prüft
gegen `Brand.version`.

Alpe-Plugins (alpeSport, alpeMeteoSwiss, alpeRadar): keine `Dank*`-Typen; `requires_alpe`
dazu, alpeSport `dankbar-widget` → `bar-widget`.

| Plugin | Lizenz (Repo geprüft 22.11.2026) | Benutzt vom Ursprung | Weg (0.8) |
|---|---|---|---|
| claudeCodeUsage (Nicolas Bellamy) | MIT, LICENSE mit Copyright | `DankTextField`, `DankIcon`, `DankButton` | **ins Alpe-Repo** `plugins/claudeCodeUsage/` mit LICENSE, Copyright in NOTICE; angepasst in D7.3 |
| calculator (rochacbruno/DankCalculator) | AGPL-3.0 (Standardtext; Autor laut README Bruno Cesar Rocha) | `["dms","cl","copy"]`, `requires_dms` | **eigenes Repo `~/alpe-plugins`** (lokal `git init`, Branch `main`), Ordner `calculator/`, LICENSE unverändert, Copyright-Hinweis, Änderungen im Kopf der Dateien und in `CHANGES.md` gekennzeichnet, README mit Herkunft und Lizenz. GitHub `alpe-shell/alpe-plugins` und Push: Maintainer. Installation: E3/E4, bis dahin Klon |
| hueManager (derethil/dms-hue-manager) | keine Lizenz | `DankIcon` (7), `DankSlider`, `DankListView`, `DankToggle`, `DankDropdown`, `DankButton` | **Anleitung** `docs/plugins-anpassen.md` |
| sathiAi (Shinda Singh) | README sagt MIT, LICENSE fehlt, Repo unbekannt | `dms notify`, `dms ipc call settings …` | **Anleitung** wie hueManager |

Anpassung (Repo, `~/alpe-plugins` oder Anleitung): `import qs.Widgets` bzw. `qs.DCommon.Widgets`
→ Modul der Widget-Bibliothek, `DankX` → `AlpeX`, `dms …` → `alpe-dienst …`,
`requires_dms` → `requires_alpe`, Ablage `~/.config/alpe/plugins`. Plugins im Repo behalten ihre
ID (`plugin_settings.json` passt weiter), der Umzug kopiert ihre Nutzerkopien nicht. Die
Anleitungen und die calculator-Anpassung sind fertig, bevor D7.8 beginnt; **D7.8 erst nach
Bestätigung des Maintainers**, dass PC und Mac umgestellt sind.

#### 2.3.5 Commits D7

| # | Bereich |
|---|---|
| D7.G | `tools/test.sh`: rot bei neuen Dateien über 1 MB oder ELF-Binärdateien gegenüber `origin/phase-a` (0.8 Nr. 24) |
| D7.N | Node-Tests der Oberfläche in `tools/test.sh` mit fester Liste der 10 bekannten Fehlschläge (neuer Fehlschlag = rot) – vor D7.0 (0.8 Nr. 19) |
| D7.0 | Werkzeug `entwicklung/umbenennen/` (Skript, Zuordnungstabelle, Probelauf, Kollisionsprüfung nach 2.3.0); `tools/namen-pruefen.sh` mit Ausnahmeliste 2.3.3, nur meldend |
| D7.1 | Plugin-Beschreibung: `requires_alpe` gegen `Brand.version`, `bar-widget`; Alpe-Plugins; Tests |
| D7.2a | Module verschieben, **nur `git mv`, ohne Inhaltsänderung** (0.8 Nr. 21): `DCommon/` → `Alpe/`, `Modules/DDash/` → `Alpe/Dash/`, `Modules/DBar/` → `Modules/Bar/`, `Modules/DIsland/` → `Modules/Island/`, `Modals/DLauncherV2/` → `Modals/Launcher/`, Harness-`qmldir`-Ordner. Damit dieser Commit grün bleibt, zeigen Symlinks unter den alten Pfaden auf die neuen (neue Dateien, keine Inhaltsänderung); `git log --follow` behält die Geschichte |
| D7.2b | Importe auf die neuen Module, **alle** Importe und Symlinks im selben Commit (0.8 Nr. 27); danach Ladeprüfung KWin gegen die Grundlinie, neue Meldungen vor D7.3 beheben (0.8 Nr. 28); `D*` → `Alpe*` bzw. ohne «D» (Dateien per `git mv`, dann Bezüge); Übergangs-Hüllen `shell/DCommon/Widgets/D*.qml` und umgestellte `Dank*`-Hüllen bis D7.8 |
| D7.3 | Plugins: claudeCodeUsage ins Repo und angepasst, NOTICE; `~/alpe-plugins` mit calculator; `docs/plugins-anpassen.md` für hueManager und sathiAi |
| D7.4 | Schnittstelle Dienst ↔ Oberfläche: `ShellBackend`, `BackendNetworkService`, `backendBin`, JSON-Felder (`fragmentStatus`, Kürzel-Quelle) samt Go-Gegenstücken |
| D7.5 | Oberfläche: `ShellMain.qml`/`ShellIpc.qml`, Bezeichner Bar/Dash/Island/Launcher, Kürzel-Aktionen; `DLogoShape.js` umbenennen (0.8 Nr. 35); `dankNotepadModule`-Anbindung, «Wallpaper creator», `dms://` und Doku-Links nach `duxlabs.dev` weg |
| D7.6 | Gespeicherte Kennungen, Migration v44 (Seiten-IDs, Starter-Plugins, Logo-Modus, Material-Vorlage «Alpe» mit Alpe-Zeichen samt Logoform aus D7.5 statt der des Ursprungs, gemeinsam geprüft (0.8 Nr. 35), matugen-Spec), IPC-Ziel `dankdash` weg; Test mit Einstellungen aus 1.0 und v43 |
| D7.7a | Restliche `"dms"`-Werte (0.8 Nr. 38) und übrige Bezeichner der Oberfläche: Kürzel-Kategorie und -Erkennung (`alpe`, übergangsweise auch `dms`), `case "dms"` in `ProcessActions.qml`, `getDMSShellVersion` in doctor, verbliebene `dms…`/`dank…`-Bezeichner in `shell/` |
| D7.7a2 | Übrige Bezeichner der Oberfläche (`shell…`/`backend…` statt `dms…`, Kalender `dux…`), sichtbare Kennungen: Layer-Namensräume `alpe:…` (auch `alpe:island`), systemd-Einheit `app-alpe-…`, IPC-Antworten `ISLAND_…`/`DOT_…`, `ALPE_BAR_LAYER`/`ALPE_ISLAND_LAYER`, Auswahl-Eintrag `alpe-open` |
| D7.7b | Erzeugte Dateien und Vorlagen: Cache `colors.json`/`typography.json`, matugen-Vorlagen und -Ausgaben (`alpe*.json`, kitty, GTK, fcitx5, Lualine), Vorlagen-Variablen `dank16.*` → `palette16.*`, Regel-IDs `alpe-*`, Marke `-- ALPE-RULE:` (alte wird gelesen) – Oberfläche und Dienst gemeinsam, weil beide Seiten dieselben Dateinamen kennen |
| D7.7b3 | Regel-IDs `alpe-floating-windows`, `alpe-window-opaque`, Marke `-- ALPE-RULE:` (alte Marke und IDs werden gelesen, beim nächsten Schreiben ersetzt) |
| D7.7b4 | `packaging/alpe-open.desktop` (Installation E3, `mimeapps.list` F1) |
| D7.7c | Hotspot («Alpe Hotspot», alte Verbindung wird erkannt und weiter benutzt) und CUPS (Benutzername zur Laufzeit, einmaliges Kündigen alter Abonnements des Besitzers `dms`, Marke unter `~/.local/state/alpe/`) mit IPP-Attrappe als Test |
| D7.7d | Dienst intern: Paket `internal/dank16` → `internal/palette16`, Befehl `alpe-dienst palette16` |
| D7.7e | Dienst intern: `internal/config`, `configfrag`, `luaconfig`, `keybinds`, `windowrules` (`dmsDir` → `appDir`, `dmsPath` → `shellConfigPath`, `LoadDMSRules` → `LoadShellRules` …), Marken `-- DMS_STARTUP_BEGIN`/`…_END` (alte werden gelesen), Sicherungsordner `.alpe-backups` (der alte bleibt unberührt, 0.8 Nr. 57) |
| D7.7f | Dienst intern: `internal/matugen` (Rest nach D7.7b) |
| D7.7g | Dienst intern: `cmd/alpe-dienst`, `internal/version`, `internal/log` und die Pakete unter `internal/server` |
| D7.7h | Dienst intern: übrige Pakete, `core/README.md`, `Makefile`, `.mockery.yml`; Attrappen in `internal/mocks` mit dem aktuellen mockery neu erzeugt bzw. Konfiguration angepasst, bis `go vet ./...` ohne Meldung läuft (0.8 Nr. 62); Prüfung, dass weder Paketverzeichnisse noch `go.mod` alte Namen tragen (ausser Ausnahmeliste: `dux-go`, `dux-gop`) |
| D7.7i | Werkzeuge `tools/backend.sh`, `entfernen.sh`, `alpe`, `maclock.sh` (0.8 Nr. 52) – vor dem Zwischenhalt |
| D7.8a | Vorstufe (0.8 Nr. 64–68): Fundstellen ausserhalb der Dateien von D7.8 einzeln eingeordnet; Marken `alpe-namen-ausnahme: umzug-ende` um die Bereiche, die beim Umzug alte Namen lesen; Übersetzungsschlüssel und Kopien der Testumgebungen umbenannt; toter Code der Aktualisierungsprüfung weg; User-Agent mit Version; Layer-Namensräume in einem Schema |
| D7.8 | **Nach Bestätigung:** `Dank*`-Hüllen, Übergangs-Hüllen `DCommon/Widgets`, `Modules/DankBar`, `Modules/DankDash` und `Deprecation.qml` weg; Namensprüfung schlägt ab jetzt fehl |

Dazu im Lauf von D7 (Doku, kein Code): `docs/plan/sie-form.md` (0.8 Nr. 15).

Zwischenhalt nach D7.7 (dazu 0.8 Nr. 45: Logo-Modus `"alpe"` mit einem Widget, Materialform
`alpeLogo` als Hintergrund, Session aus 1.0 im Temp-HOME): `~/alpe-plugins` mit calculator lokal fertig, Anleitungen für
hueManager und sathiAi (PC und Mac, fish-tauglich) in `offene-faelle.md`; Ladeprobe aller vier
fremden Plugins im Temp-HOME auf D7.7 und mit nicht committetem D7.8-Probelauf (0.8 Nr. 29);
D7.8 erst nach Bestätigung. Nach jedem Commit wird «Stand» nachgeführt.

Prüfung: je Commit `bash tools/test.sh`; Go-Tests wie bekannt; Ladeprüfung einmal auf dem
Endstand unter KWin und Hyprland (Meldungen mit umbenannten Namen werden in den Grundlinien
nachgeführt, jede andere Abweichung einzeln erklärt); dazu bei jedem Halt qmllint
(`/usr/lib/qt6/bin/qmllint`) über `shell/` gegen die Grundlinie von 4902 Meldungen, neue Meldungen
einzeln eingeordnet (0.8 Nr. 63), und `go vet ./...` ohne Meldung (0.8 Nr. 62).
**Halt nach D7**, Mac-Test, dann 6.7, E1.

Folgen für F1 (Umzug), zusätzlich zu 7.2: kitty-`include`-Zeilen, fcitx5- und Lualine-
Themenwahl, **alle alten IPC-Ziele und Befehle in den Hyprland-Dateien und KWin-Kürzeln aller
Nutzer** (0.8 Nr. 44; Liste in 7.2 Schritt 6 und 7.4 Schritt 6), Regel-IDs und `-- DMS-RULE:` in eigenen
Hyprland-Dateien; Nutzerkopien der Repo-Plugins nicht kopieren; Hotspot-Verbindung bleibt.
Dazu aus D7.7a2: eigene Hyprland-Regeln mit Layer-Namensraum `dms:…` (`layerrule`, `layer_rule`)
→ `alpe:…` (`dms:dankisland` → `alpe:island`); `mimeapps.list` mit `dms-open.desktop` → `alpe-open.desktop`.
Dazu aus 0.8 Nr. 57–59: Sicherungsordner bleiben beim Umschreiben unberührt; der Rückweg setzt
Marke und IDs der Fensterregeln gezielt zurück; Einbindungen der Ausgabedateien je Programm nach 7.6.
Folgen für E3: `alpe-shell` liefert `alpe-open.desktop` selbst aus (`packaging/desktop/alpe-open.desktop`,
seit E1 über `make install` → `/usr/share/applications/`; Auswahl «jedes Mal fragen» der Standardprogramme, ruft
`alpe-dienst open`); bisher lieferte das Paket des Ursprungs `dms-open.desktop` (0.8 Nr. 50, 59).
Folgen für E1: PAM-Dienste, Richtlinien und alle paketierten Pfade mit `alpe`-Namen (2.3.3).

---

## 3. Lizenzprüfung

Ergebnis: **Alles weiterverteilbar.** Pflichten: Copyright- und Lizenzhinweise beilegen,
CC-BY-SA-Klänge kennzeichnen, Apache-2.0-Teile mit Lizenztext. Alles kommt in `NOTICE`
(Repo-Wurzel) und wird vom Paket nach `/usr/share/licenses/alpe-shell/` installiert.

| Teil | Ort (heute) | Lizenz | Copyright / Herkunft |
|---|---|---|---|
| Dux Modular Shell 2.1.2 (QML + Go) | gesamter Baum | MIT | © 2025 Avenge Media LLC; Relizenzierung GPL-3.0 → MIT am 11.12.2025 mit Zustimmung aller 21 Mitwirkenden (`LICENSE_CHANGE_12_11_2025.md`, PR #686) – die Datei bleibt als Beleg erhalten |
| dux-qml-common (DCommon) | Submodul | MIT | © 2025–2026 Avenge Media LLC |
| KWin-Unterstützung «Patch v4» | `shell/0000-…patch` | **offen** – im Patch steht nur noch alpemessi als Autor; laut KONTEXT auf Basis eines fremden Patches → Frage 16 |
| Google Sans Flex, DM Serif Display, Gochi Hand, Notable | `DCommon/assets/fonts/*` | SIL OFL 1.1 | OFL.txt liegt jeweils bei |
| FiraCode Nerd Font | `DCommon/assets/fonts/nerd-fonts` | SIL OFL 1.1 | The Fira Code Project Authors |
| Material Symbols Rounded | `DCommon/assets/fonts/material-design-icons` | Apache 2.0 | Google |
| Alfa Slab One, JetBrains Mono | `Modules/Lock/Alpe/fonts`, `lockscreen/…/fonts` | SIL OFL 1.1 | OFL-Dateien liegen bei |
| Klänge «freedesktop» | ~~`assets/sounds/freedesktop`~~ | ~~CC-BY-SA / CC-BY 3.0 / GPLv2+ je Datei~~ ~~ausgeliefert nur `audio-volume-change`, `message` (CC-BY-SA ohne Fassung) und `message-new-instant` (Lizenz am Ursprung nicht angegeben), je `.oga`/`.wav`; `desktop-login` entfernt (0.8 Nr. 116)~~ **Seit 0.8 Nr. 128 nicht mehr im Repository:** Die Shell nimmt die drei Klänge aus dem installierten Paket `sound-theme-freedesktop` (Abhängigkeit), mit dessen Lizenzen | ~~`CREDITS`~~ entfernt; `NOTICE` verweist auf das Paket |
| Klänge «Harmony 2» (Plasma) | `assets/sounds/plasma` | CC-BY-SA 4.0 | LICENSE + README bleiben |
| suncalc.js | `Common/suncalc.js` | BSD-2-Clause | © Vladimir Agafonkin |
| chroma-Lexer (Syntaxhervorhebung) | `core/internal/highlight` | MIT | © 2017 Alec Thomas (`COPYING`) |
| IPP-Bibliothek | `core/pkg/ipp` | Apache 2.0 | LICENSE liegt bei |
| Wayland-Protokollbindungen | `core/internal/proto/*` | MIT-artig (Protokoll-Copyright im Kopf) | Chromium Authors, Simon Ser, Purism, Intel, Collabora … – Köpfe bleiben |
| matugen-VS-Code-Theme | `matugen/vsix-build` | MIT | © 2025 DankLinux |
| Quell-Farbwahl «ported from caelestia-cli» | `core/internal/matugen/sourcecolor.go` | **zu prüfen** – nur Gewichtungs-Konstanten (stammen ursprünglich aus Material Color Utilities, Apache 2.0). Kein übernommener Code erkennbar → Hinweis in NOTICE, Frage 15 |
| `github.com/pilebones/go-udev` v0.10.0 (im Dienst gelinkt) | `core/internal/server/brightness/udev_linux.go` | **GPL-3.0-only** – das Programm `alpe-dienst` als Ganzes wird unter den Bedingungen der GPL-3.0 weitergegeben, der Quelltext von Alpe bleibt MIT | `NOTICE`, Text `LICENSES/GPL-3.0-only.txt`; bleibt in Phase A, fällt mit der Ablösung des Go-Dienstes in Phase B weg (0.8 Nr. 113) |
| `github.com/golang/freetype` (über `fogleman/gg` aus `go-qrcode/writer/standard`) | `core/internal/qrcode/`, `core/internal/server/network/` (WLAN-QR) | **FTL** (gewählt; sonst GPL-2.0-or-later) | `NOTICE` mit Nennung des FreeType-Teams, `licenses/ftl.txt` unverändert in Archiv und Paket (0.8 Nr. 114) |
| `github.com/yeqown/reedsolomon` v1.0.0 (über `go-qrcode/v2`) | `core/internal/qrcode/`, `core/internal/server/network/` | MIT (Lizenzdatei erst seit 08.03.2026 am Ursprung, Code gleich v1.0.0) | `NOTICE` mit Fundstelle (0.8 Nr. 115) |
| `github.com/sergi/go-diff` v1.4.0 (über `go-git`) | `core/internal/gitssh/`, `core/internal/plugins/` | MIT; das Original von Google unter Apache-2.0, Text in `APACHE-LICENSE-2.0` des Moduls | `NOTICE`; `make dist` legt `APACHE-LICENSE-2.0` in den vendor-Baum, `make install` ins Paket (0.8 Nr. 145) |
| Go-Abhängigkeiten (≈90 Module) | `go.mod` | MIT/BSD/Apache/ISC u. a. | Liste wird beim Umsetzen mit `go-licenses report` erzeugt und in `NOTICE` bzw. `packaging/LICENSES-go.txt` abgelegt; GPL-Module würden auffallen (bisher keines erkannt; **berichtigt in E1 2.8:** `go-udev`, Zeile oben) |
| Logos Dritter | `assets/` (niri, sway, mango, labwc, miracle, umbriel, hyprland, discord, reddit, matrix, flatpak, snap, nix, appimage) | Marken | **seit 0.8 Nr. 143 (28.11.2026) auch `hyprland.svg` entfernt** (Symbol `team_dashboard` aus der Symbolschrift, Arch und Fedora gleich); fallen bis auf ~~`hyprland.svg` und~~ die Paketquellen-Symbole weg (Kandidaten-Liste 4); **seit 0.8 Nr. 117** `discord.svg`/`reddit.svg` entfernt, die übrigen fünf (seit Nr. 129 vier, seit Nr. 143 drei) in `NOTICE` als Zeichen Dritter nur zur Bezeichnung (Flatpak CC BY 3.0, Snapcraft CC BY-SA 3.0, Nix CC BY 4.0, ~~Hyprland ARR nach Markenrichtlinie~~, AppImage unbelegt); **seit 0.8 Nr. 129** `appimage.svg` entfernt, AppImage mit dem Symbol `deployed_code` aus Material Symbols Rounded (Apache-2.0, schon im Feld); **seit dem Nachtlauf vom 03.12.2026 (Teil 2.1, Auftrag vom 29.11.2026)** auch `snap.svg` entfernt, Snap mit dem Symbol `package_2` aus derselben Schrift, Farbe der Symbole als Eigenschaft von `SourceBadge.qml`; in `NOTICE` bleiben Flatpak und Nix |
| DMS-Logos | `danklogo*.svg`, `dank.svg`, `dev.duxlabs.shell.svg`, `core/assets/*` | MIT, aber fremde Marke | **werden entfernt**, Ersatz: Alpe-Logo aus `assets/logo` |
| Alpe-Design-Bilder | `design/kde/bilder/` (wallpaper.jpg, wall.png, jagged-peaks-wolkenzug.mp4) | laut Export als eigene bestätigt | Frage 14 (kurze Bestätigung, weil «keine fremden Bilder» Projektregel ist) |
| MeteoSchweiz-Daten | Laufzeit | Open Government Data, Quellenangabe | wie bisher |

Was ich nicht prüfen kann: ob jeder MIT-Teil des Ursprungs wirklich frei von früherem GPL-Code
ist. Die Relizenzierungsurkunde deckt das ab; wir übernehmen sie als Beleg.

---

## 4. Zu entfernende Teile (Kandidaten)

Legende: **sicher** = gehört zu nicht unterstützten Compositors oder ist Ursprungs-Infrastruktur;
**Grenzfall** = der Maintainer entscheidet (Frage 5).

### 4.1 Ursprungs-Infrastruktur (sicher)

`distro/` (Debian/Ubuntu/openSUSE/Void/FreeBSD/Nix/OBS/PPA), `flake.nix`, `flake.lock`,
`.github/` des Ursprungs (17 Workflows), `.agents/`, `AGENTS.md`, `CONTRIBUTING.md`,
`.pre-commit-config.yaml`, `scripts/` des Ursprungs (port, release-notes, vendor-hash …),
`quickshell/README.md`, `CHANGELOG.MD`, `CODENAME`, `VERSION` (Version kommt aus `Brand.qml`),
`qmlformat-all.sh`, `PLUGINS/` (Beispiel-Plugins), `core/cmd/duxinstall`,
`core/build_duxinstall.sh`, `core/install.sh`, `core/internal/distros/` (Installer für 10
Distributionen), `quickshell/scripts/spam-notifications.sh` u. ä.

### 4.2 Nicht unterstützte Compositors (sicher)

QML:
- `Services/NiriService.qml` (2001 Z.), `NiriFullscreen.js`, `NiriOutputCycle.qml`,
  `niri-wpblur.kdl`, `MangoService.qml` (821), `LabwcService.qml`, `UmbrielService.qml`
- `CompositorService.qml` (2183 Z.): Zweige `isNiri`, `isMango`, `isSway`, `isScroll`,
  `isMiracle`, `isLabwc`, `isUmbriel` raus; es bleiben `isHyprland` und `isKwin`
  (61 Dateien fragen Niri ab, 40 die übrigen – je Datei Zweig entfernen, nicht umschreiben)
- Einstellungsseiten bzw. Teile: `CompositorLayoutTab.qml` (niri/mango-Layout), Niri-/Mango-
  Abschnitte in `KeybindsTab`, `DisplayConfig`, `WindowRulesTab`, Fenster-/Workspace-Overlays,
  die nur unter niri arbeiten (`Modules/WorkspaceOverlays`: einzeln prüfen)
- matugen-Konfigurationen `niri.toml`, `mangowc.toml`; Assets `niri.svg`, `sway.svg`,
  `mango.png`, `labwc.png`, `miraclewm.svg`, `umbriel.svg`
- Node-Tests in `quickshell/tests/`, die nur diese Wege prüfen

Go:
- `internal/keybinds/providers/{niri,mangowc,sway,scroll,miracle}*`
- `internal/windowrules/providers/{niri,mango}_parser*`
- `internal/mangoconf/`, Niri-/Mango-Teile in `internal/config` (Deployer, eingebettete
  `niri-*.kdl`, `mango-*`), `commands_setup.go`-Zweige, `commands_doctor.go`-Prüfungen für
  niri/mango, `mango-monitor-rules`, `wlcontext`-Sonderfälle
- `internal/server/wlroutput` nur, falls weder Hyprland noch KWin es nutzt (KWin: kscreen,
  Hyprland: eigenes IPC) → beim Umsetzen messen, sonst bleibt es

### 4.3 Grenzfälle (Frage 5)

| Teil | Was es tut | Mein Vorschlag |
|---|---|---|
| Greeter (`GreeterTab`, `GreeterAuthTab`, `commands_greeter.go`, `dux-greeter`) | greetd-Anmeldebildschirm im DMS-Stil | **weg** – Alpe nutzt SDDM/Plasma-Login bzw. die Anmeldung von Fedora |
| Selbst-Aktualisierung des Ursprungs (`ShellVersionService`, `ChangelogService`, `FirstLaunchService`, `RepoMoveNotice.js`, `releases.json`-Abfrage, `ChangelogTab`, Willkommen/`Modals/Greeter/*`) | prüft GitHub-Releases von DMS, zeigt deren Versionshinweise | **weg** (zeigt sonst DMS-Releases); Alpe-eigene Hinweise später |
| Plugin- und Theme-Browser (`PluginDiscover`, `PluginBrowser`, `ThemeBrowser`, `RegistryBrowserWindow`, `internal/registries`) | lädt Plugins/Themes aus dem DMS-Register im Netz | **ausblenden, Code behalten** in 1.1; das Register gehört dem Ursprung, Kompatibilität ungewiss |
| Tailscale (`TailscaleService`, `internal/server/tailscale`, `tailscale.com` ≈ grösste Go-Abhängigkeit) | Tailnet-Status in der Leiste | Entscheid offen (siehe 0.4) |
| Übersetzungen (22 Sprachen, 6,4 MB) | | **de + en** behalten (en = Quelltexte), Rest weg |
| `dms-theme.vsix` + `vsix-build` | VS-Code-Farbschema aus matugen | weg (Zed-Vorlage bleibt) |
| matugen-Vorlagen für equibop/vencord/vesktop/pywalfox/zenbrowser/firefox/emacs/neovim/ghostty/alacritty/wezterm/foot | Farbübernahme in Fremdprogramme | behalten (kostet nichts, schaltbar) |
| Notepad, Mux (tmux/zellij), Lyrics, Wellbeing, Drucker (CUPS), ICC, Fcitx5 | Funktionen | behalten – nicht compositorspezifisch, nichts davon neu |
| `assets/discord.svg`, `reddit.svg`, `matrix-logo-white.svg` | Community-Links des Ursprungs auf der Über-Seite | weg |
| `dux-gop`-Paket (`dgop`) | Programm | wird nicht gebraucht; am Ende zum Entfernen anbieten |

Vor dem Löschen erzeuge ich je Kandidat eine Referenzliste (`git grep`), damit nichts Verwaistes
oder fälschlich Entferntes übrig bleibt, und führe danach die Ladeprüfung der ganzen Shell aus
(siehe 9).

---

## 5. Einverleiben – technisch

1. Exakter Baum: frischer Klon `v2.1.2` mit Submodul, `git am` beider Schichten → muss Baum-gleich
   mit `~/dux-shell@alpe` (b5e13ed) sein (Prüfung per `git rev-parse HEAD^{tree}`).
2. Commit **«DMS 2.1.2 einverleibt»**: unveränderter Ursprungsstand v2.1.2 (Submodul als normale
   Dateien, Symlink `DCommon` aufgelöst) unter `shell/` und `core/` – ohne Ursprungs-Git-Geschichte.
3. Commit **«KWin-Unterstützung (Patch v4)»** und **«Alpe 1.0 «Zugerberg» (bisherige Schicht)»**:
   die zwei Schichten auf den neuen Pfaden. So bleibt im Alpe-Log nachvollziehbar, was Ursprung,
   was KWin-Patch und was Alpe ist. Prüfung: Baum unter `shell/`+`core/` = `~/dux-shell@alpe`.
4. Danach `BASE`, Patches, `rerere/`, `upstream.sh` weg; `install.sh`-Rebuild weg.

`~/dux-shell` bleibt auf dem PC unberührt liegen, bis der Maintainer umgezogen ist (er läuft daraus).

---

## 6. Paketierung und Installation

### 6.1 Was das Paket installiert (Arch und Fedora gleich)

```
/usr/bin/alpe-dienst                         Go-Dienst (ohne eingebettete Oberfläche)
/usr/bin/alpe -> ../share/alpe/tools/alpe    CLI
/usr/share/alpe/{shell,plugins,tools,design,lockscreen}/   (lockscreen/ seit E4.11 nur hyprlock.conf, die Vorlage)
/usr/share/alpe/assets/fastfetch-logo.txt    Logo für tools/fastfetch.py (liest ../assets/)
/usr/share/alpe/hypr/   Vorlagen für Hyprland aus core/internal/config/embedded (Plan 7.12, D4.1; tools/hypr_einrichten.py)
/usr/share/plasma/shells/org.alpe.desktop/   KDE-Sperre, beim Bau mit der Ansicht aus shell/Modules/Lock/Alpe zusammengesetzt
                                             (HyprlockView.qml, layout.js, ganzer Ordner fonts; Version aus Brand.qml),
                                             dazu die Marke alpe-sperrpaket (seit E4.7, 0.8 Nr. 139 (2))
/usr/lib/systemd/user/alpe.service
/usr/share/applications/io.github.alpe_shell.Alpe{,.Notepad}.desktop
/usr/share/applications/alpe-open.desktop    Auswahl «jedes Mal fragen» (packaging/desktop/alpe-open.desktop, 0.8 Nr. 50, 59)
/usr/share/icons/hicolor/scalable/apps/io.github.alpe_shell.Alpe.svg   aus assets/logo/logo/alpe-zeichen.svg
/usr/share/bash-completion/completions/alpe-dienst
/usr/share/zsh/site-functions/_alpe-dienst
/usr/share/fish/vendor_completions.d/alpe-dienst.fish
/usr/share/licenses/alpe-shell/{LICENSE,NOTICE,GPL-3.0-only.txt,FTL.txt,…}   Lizenztexte (0.8 Nr. 113, 114); dazu
                                             vendor/<Modul>/{AUTHORS*,CONTRIBUTORS*,COPYLEFT*,COPYING*,COPYRIGHT*,
                                             LEGAL*,LICENSE*,NOTICE*,PATENTS*} der vendorten Go-Module (seit Nr. 145
                                             alle neun Präfixe von «go mod vendor», ohne *.go) und
                                             vendor/github.com/sergi/go-diff/APACHE-LICENSE-2.0,
                                             wenn core/vendor vorliegt (Quellarchiv; 0.8 Nr. 131, 145);
                                             core/internal/highlight/COPYING und core/pkg/ipp/LICENSE
                                             (eigene Kopien fremden Codes im Dienst, NOTICE; Nachtlauf vom
                                             08.12.2026, Teil 1.2, `7d43377`)
/usr/share/doc/alpe-shell/plugins-anpassen.md   Anleitung für fremde Plugins (0.8 Nr. 154 (3)); Fedora legt dort
                                             zusätzlich README.md und CHANGELOG.md ab (%doc)
/usr/share/doc/alpe-shell/nach-qt-update.md   Quickshell nach einem Update von Qt neu bauen (0.8 Nr. 160 (9))
```

**Fedora-Zusatz (0.8 Nr. 148 (4)):** Das RPM legt zusätzlich `README.md` und `CHANGELOG.md` als `%doc` ab
(`/usr/share/doc/alpe-shell/`); das PKGBUILD tut das nicht.

**Makefile in der Wurzel (E1, 25.11.2026):** `make build` baut `alpe-dienst` ohne eingebettete Oberfläche (kein Tag
`withshell`, `-trimpath`, `CGO_ENABLED=0`, Version aus `Brand.qml` über ldflags wie in `core/Makefile`,
`SOURCE_DATE_EPOCH` wird beachtet); `make install DESTDIR=… PREFIX=…` legt den Baum an (Oberfläche und Plugins ohne
Tests – Liste `core/shell-test-excludes.txt` –, ohne `translations/*.py` und `scripts/qmllint-entrypoints.sh`;
**Werkzeuge nur aus der ausdrücklichen Liste `TOOLS`**: `alpe`, `activate-plugins.py`, `design.py`, `einrichten.sh` (seit E4.13), `entfernen.sh`,
`fastfetch.py`, `hyprlock2qml.py`, `kde-sitzung.sh`, `kopfleiste.py`, `kuerzel.py`, `lockscreen.sh`, `maclock.sh`,
`titelleisten.py`; nicht ins Paket: `test.sh`, `test-commit.sh`, `node-tests.py`, `namen-*`, `werte-*`,
`neue-dateien-pruefen.sh`, `release-pruefen.sh`, `standbild.py`, `build-basemap.py`, `radar-probe.py`, `backend.sh` –
0.8 Nr. 109 (3)); `make test` = `tools/test.sh`; `make dist` = Quellarchiv aus `git archive HEAD` mit vendorten
Go-Modulen, reproduzierbar gepackt (seit 0.8 Nr. 132 `alpe-shell-<Version>.tar.gz` mit Ordner `alpe-shell-<Version>/`). Test: `tests/test_makefile.py`. **Seit 2.3/2.4 (25.11.2026)** installiert
`make install` auch das Sperrpaket (`make sperrpaket`, Teil von `build`), die Unit aus
`packaging/systemd/alpe.service`, die Desktop-Dateien aus `packaging/desktop/` (Pfade jeweils auf `PREFIX`
umgeschrieben), das Symbol und die Vervollständigungen (beim Bau mit `alpe-dienst completion bash|zsh|fish` erzeugt).
**Zu `.Open`:** Die Umbenennungstabelle (2.2) schlug `io.github.alpe_shell.Alpe.Open` als neuen Namen für
`dms-open.desktop` vor; entschieden ist `alpe-open.desktop` (0.8 Nr. 50, 59). Eine Datei `….Alpe.Open.desktop`
gibt es nicht – zwei Einträge für dieselben Link- und HTML-Typen erschienen doppelt in «Öffnen mit».
**Unit:** **seit N3** (0.8 Nr. 101, 151 (2)) dazu `ALPE_DISABLE_HOT_RELOAD=1` – die Shell lädt einen Baum, den eine
Paketaktualisierung gerade ersetzt, nicht nach; der Drop-in von `alpe entwicklung ein` setzt den Wert auf `0` zurück.
Zusätzlich zu den Angaben unten `ALPE_SHELL_ARENA=1` (wie das Drop-in aus 1.0: die Shell gibt
`MALLOC_ARENA_MAX` nicht an Programme weiter, die man aus ihr startet, `SessionService.qml`) und die übrigen Zeilen
von `dms.service` (`ExecReload`, `LimitNOFILE`, `Restart…`, `Timeout…`, `Before=tray.target`). Test:
`tests/test_paketdateien.py`.
**Nachgebessert (Prüfung zu 2.2):** Zusätzlich `/usr/share/alpe/assets/fastfetch-logo.txt` – `tools/fastfetch.py`
liest `../assets/fastfetch-logo.txt` (der Baum spiegelt das Repo); sonst nichts aus `assets/`. `make install` baut
den Dienst nicht neu, wenn er schon gebaut ist (im Paketbau gingen sonst die `GOFLAGS` des Bauschritts verloren,
etwa `-buildmode=pie`); `EXTRA_LDFLAGS` für Zusätze wie eine Build-ID; `-buildvcs=false`, der Commit kommt nur aus
diesem Repository (nicht aus einem umschliessenden) oder aus der Datei `COMMIT` im Quellarchiv. `make dist` nimmt
Version und Commit aus `HEAD`, packt mit festen Modi (`--mode=u+rwX,go=rX`) und ist damit unabhängig von der umask
bytegleich (Test: zweiter Lauf mit umask 002); das Ergebnis hängt noch an der Go-Version, die vendort
(`vendor/modules.txt`).

`alpe.service` (aus `dms.service` abgeleitet):
`Description=Alpe`, `PartOf/After/Requisite=graphical-session.target`, `Type=notify`,
~~`BusName=org.freedesktop.Notifications`~~ (**seit 0.8 Nr. 120 kein `BusName=`**: zwei Units mit demselben
Busnamen laden nicht nebeneinander, `dms.service` aus 1.0 trägt ihn; bei `Type=notify` nicht nötig),
`Environment=QS_DISABLE_CRASH_HANDLER=1 MALLOC_ARENA_MAX=2`,
`Conflicts=dms.service`, `After=dms.service` (nie zwei Shells gleichzeitig),
`ExecStart=/usr/bin/alpe start --session` (siehe 6.6: `alpe start` holt bei Bedarf die Dateien
aus `~/.config/dms` und ersetzt sich dann per `exec` durch `alpe-dienst -c … run`),
`RestartPreventExitStatus=78` (seit E4.3: `alpe start` endet mit 78, solange die Einstellungen von 1.0 nicht
übernommen sind – kein Neustart),
`WantedBy=graphical-session.target`.

**Seit E4.3** (Nachtlauf vom 01.12.2026; 0.8 Nr. 100, 125 (1), Entscheid vom 28.11.2026 zu 3.1): `alpe start [ARGS]`
in `tools/alpe` löst den Pfad über `alpe-dienst shell-path` auf (E4.2, wie doctor) und geht per `exec` in
`alpe-dienst -c <Pfad> run ARGS` über. Haken: fehlt `~/.config/alpe/settings.json` und gibt es
`~/.config/dms/settings.json`, läuft zuerst `tools/umzug.py --nur-dateien` (F1; gibt es noch nicht) – fehlt der Umzug
oder scheitert er: Meldung, Rückgabewert 78. Ein `~/.config/alpe` mit `aus`, `plugins/`, `hyprlock.conf`, aber ohne
`settings.json` zählt nicht (Nr. 100). Ohne Oberfläche oder Dienst: Meldung, Rückgabewert 1. Test
`tests/test_alpe_befehl.py` (Attrappe hält argv und PID), `tests/test_paketdateien.py`. Bis F1 startet `alpe.service`
also bei jedem Nutzer von 1.0 nicht. **Seit E4.3b** (0.8 Nr. 125 (1)): die Desktop-Datei
`io.github.alpe_shell.Alpe.desktop` hatte `Exec=alpe start` statt `alpe-dienst run -c /usr/share/alpe/shell` – derselbe
Ablauf in `tools/alpe` wie `ExecStart` der Unit, samt Haken; `--session` fehlt. **Seit E4.3c** (0.8 Nr. 150 (3)):
`Exec=/usr/bin/alpe start` mit festem Pfad wie `ExecStart`; `make install` schreibt `/usr/bin/` in den Desktop-Dateien
wie in der Unit auf `PREFIX/bin/` um (Tests `tests/test_paketdateien.py`, `tests/test_makefile.py`). Damit kommt kein
`alpe` aus dem `PATH` der Sitzung dazwischen (bei Nutzern von 1.0 etwa `~/.local/bin/alpe`). Gefolgert, nicht getestet:
Ein `PREFIX` ausserhalb des `PATH` geht auch, weil `backend()` in `tools/alpe` `PREFIX/bin/alpe-dienst` aus dem eigenen
Ort ableitet. Notizblock und `alpe-open` rufen `alpe-dienst` weiter aus dem `PATH`.

Eingeschaltet wird die Unit je Compositor wie heute `dms.service` (0.6 Nr. 1): unter KDE
`alpe kde ein` (seit E4.12a; legt seit E4.12c auch `alpe.service.d/kde.conf` an und schaltet über `graphical-session.target.wants` ein), unter Hyprland
`alpe-dienst systemd enable` (→ `hyprland-session.target.wants/alpe.service`; Hyprland ≥ 0.57
liefert die Target-Unit selbst und startet sie). Derselbe `ExecStart` für beide; keine
`exec-once`-Zeile – ausser beim Umzug von einer 1.0, die ohne systemd startete: dort wird die Startzeile zu `alpe start`
(0.6 Nr. 1, 0.8 Nr. 154 (8)).

Hinweis zu `Type=notify`: `alpe start` muss per `exec` in `alpe-dienst` übergehen (gleiche PID),
sonst passt `NotifyAccess=main` nicht.

Per Benutzer bleibt (das Paket fasst `$HOME` nie an): `alpe einrichten` (bisher `install.sh`
ohne Schichten-Teil: Plugins einschalten, Sperrbildschirm prüfen/aktivieren, Titelleisten,
Kürzel, fastfetch, Proton-VPN-Kopfleiste), `alpe kde ein`, `alpe design apply`.
**Umgesetzt in E4.13** (Nachtlauf vom 02.12.2026; `tools/einrichten.sh`, in `TOOLS`): bricht mit den Einstellungen von 1.0
und ohne `~/.config/alpe/settings.json` vor allem anderen ab (Haken wie `alpe start`, Auftrag 1.3); dann Plugins
(`activate-plugins.py`), unter KDE `lockscreen.sh install` (ohne Sperrpaket übersprungen, es bleibt der von KDE),
fastfetch, Proton-VPN-Kopfleiste und Titelleisten je einmal (Marken wie bei `install.sh`), dann (**Stand bis N2**, siehe
unten) `alpe.service`: unter KDE `alpe kde ein` (prüft selbst noch einmal; scheitert eine dieser Vorprüfungen, Meldung und Rückgabewert 1 – scheitern
`mask` oder `enable` selbst, endet `kde ein` mit 0), unter Hyprland `alpe-dienst systemd enable`; Kürzel unter KDE nur,
wenn `alpe.service` läuft, sonst Hinweis. Kopiert keine Dateien aus dem Paket ins Home (geschrieben werden Einstellungen:
`~/.config/alpe`, `gtk-3.0`/`gtk-4.0` der Kopfleiste, `kwinrulesrc`, `kscreenlockerrc`, fastfetch und unter
`~/.config/systemd/user` Maske, Verknüpfung und `kde.conf`), startet nichts, fasst `entwicklung.conf` nicht an; `--check`
schreibt nichts. Test `tests/test_einrichten.py`. **Seit N2** (0.8 Nr. 151 (1)): `einrichten` schaltet die Sitzung nie
um – kein `alpe kde ein`, kein `alpe-dienst systemd enable`, also auch keine Maske, keine Verknüpfung und keine
`kde.conf` unter `~/.config/systemd/user`; es zeigt den Zustand (KDE: `kde-sitzung.sh status`, Hyprland: `is-enabled`)
und nennt den Befehl. Umgeschaltet wird mit `alpe kde ein`, `alpe systemd enable` oder von `get.sh` nach Rückfrage (F2).
Die Kürzel setzt es unter KDE einmal, wenn `alpe.service` läuft; die Marke `~/.config/alpe/kuerzel-eingerichtet` entsteht
erst nach Erfolg (`kuerzel.py vorgaben` endet mit 1, wenn kglobalaccel nicht erreichbar ist, eine Aktion fehlt oder eine
Änderung ablehnt). Rückgabewert 1 nur noch beim Haken und bei fehlender `shell.qml`.

### 6.2 Arch / CachyOS: `packaging/arch/PKGBUILD`

- `pkgname=alpe-shell`, `arch=(x86_64 aarch64)`, `license=(MIT CC-BY-4.0 CC0-1.0)` (Entscheid vom
  24.11.2026: MIT für Alpe und den Ursprung, CC-BY-4.0 für die Hintergrundmuster von Hero Patterns,
  CC0-1.0 für die Bilder des ausgelieferten Designs; Einzelheiten in `NOTICE`). ~~**Offen beim
  Maintainer:** ob das Feld bei diesen drei bleibt oder nach der Dateiliste von E1 vollständig wird~~
  **Entschieden am 25.11.2026:** Das Feld wird **vollständig aus der Dateiliste von `make install`**
  gebildet und am Ende von E1 festgelegt – Vorschlag aus der Tabelle Datei → Lizenz, Entscheid des
  Maintainers (`offene-faelle.md`, «Lizenzfeld der Pakete»); bis dahin stehen hier die drei.
  **Entschieden am 25.11.2026:** `GPL-3.0-only` gehört ins Feld (`go-udev` im Dienst, 0.8 Nr. 113), ebenso `FTL`
  (`golang/freetype`, Alpe wählt die FTL, Nr. 114).
  **Umgesetzt in E2 (Nachtlauf vom 26.11.2026, 0.8 Nr. 126):**
  `license=(MIT GPL-3.0-only Apache-2.0 BSD-2-Clause BSD-3-Clause OFL-1.1 CC-BY-3.0 CC-BY-4.0 CC-BY-SA-4.0 CC0-1.0 FTL)`
  (seit 0.8 Nr. 142 ohne die eigene Kennung für das Logo, die vorher am Ende stand) – je Kennung belegt: MIT (Alpe, DMS, Plugins, Go-Module), GPL-3.0-only (`go-udev`), Apache-2.0 (Material Symbols,
  `core/pkg/ipp`, `Hct.js`, `MaterialShapeData.js`, Vorlagen von cobra, Go-Module), BSD-2-Clause (`suncalc.js`,
  Go-Module), BSD-3-Clause (`fzf.js`, Go-Module), OFL-1.1 (Schriften), CC-BY-3.0 (Zeichen von Flatpak), CC-BY-4.0
  (Hero Patterns, Nix-Schneeflocke), ~~CC-BY-SA-3.0 (Zeichen von Snapcraft, nach Simple Icons)~~ – **seit dem
  Nachtlauf vom 03.12.2026 (Teil 2.1) ohne Datei** (`snap.svg` entfernt, Symbol «package_2»), **die Kennung fiel im
  Nachtlauf vom 04.12.2026 (Teil 1) aus beiden Feldern und hier zugleich**, nachdem `git grep` keine andere Datei mehr
  unter CC BY-SA 3.0 zeigte, CC-BY-SA-4.0 (Harmony 2;
  seit 0.8 Nr. 142 auch Logo und Zeichen von Alpe, Urheber «Alpe-Projekt»; ihr Code `LogoShape.js`, `erzeugen.py` seit
  dem 29.11.2026 unter MIT, Nr. 142), CC0-1.0 (Bilder des Designs), FTL
  (`golang/freetype`); ~~`LicenseRef-Alpe-Logo` (Logo und Symbol, Bedingungen in `NOTICE`)~~ entfällt seit Nr. 142.
  **Ungeklärt und darum nicht im Feld** (`offene-faelle.md`, «Lizenzfeld der Pakete»; lokaler Bericht,
  «Geparkt»): ~~Fassung der CC-BY-SA bei `audio-volume-change`; Lizenz von `message` (CREDITS CC-BY-SA, README 2009
  «Artistic License»); Lizenz von `message-new-instant`~~ (seit 0.8 Nr. 128 nicht mehr ausgeliefert, die Klänge kommen
  aus `sound-theme-freedesktop`); ~~Zeichen von Hyprland (ARR nach der Markenrichtlinie)~~ (`hyprland.svg` seit 0.8
  Nr. 143 entfernt) ~~und von AppImage (Herkunft unbelegt)~~ (`appimage.svg` seit 0.8 Nr. 129 entfernt); Schreibweise `OFL-1.1-no-RFN` für Schriften ohne Reserved Font Name; die
  MIT-artigen Lizenzen der Wayland-Protokolle (`core/internal/proto`, eigene SPDX-Kennungen möglich); die
  Kartengrundlage aus Natural Earth ist gemeinfrei und hat keine Kennung.
- **`pkgver` – entschieden am 26.11.2026 (0.8 Nr. 134):** `pkgver` bleibt gleich `Brand.version`. Der
  Versionssprung auf 1.1 (`Brand.version`, `requires_alpe` aller Plugins, `docs/plugins-anpassen.md`) wird ein
  **eigener Commit nach F2 und vor den echten Tests in VM, am PC und am Mac**; G1 behält Doku und Changelog. Dasselbe
  gilt für `Version:` in der Spec (6.3). Bis zu diesem Commit baut das PKGBUILD `alpe-shell 1.0` mit dem Stand von 1.1
  (nur lokal: Probe, CI). ~~**`pkgver` – offen (Nachtlauf vom 26.11.2026, Punkt 2.2):**~~ Bisheriger Befund: Das PKGBUILD nimmt `pkgver` aus `Brand.version`, heute
  1.0; `Brand.version` steigt ~~erst mit G1~~ (seit Nr. 134: mit dem eigenen Commit nach F2) auf 1.1. Das reibt sich: Ein Paket `alpe-shell 1.0` mit dem Aufbau von 1.1
  wäre mit Alpe 1.0 verwechselbar, und die Quelle `…/releases/download/v1.0/alpe-shell-1.0.tar.gz` (Name seit 0.8 Nr. 132; vorher `alpe-1.0.tar.gz`) gibt es nicht (das
  Release 1.0 trägt nur `alpe-zugerberg-1.0.tar.gz`) – bis zum Release 1.1 baut das PKGBUILD nur mit einem lokal danebengelegten
  Archiv. ~~Optionen und Empfehlung im lokalen Bericht («Geparkt»); bis zum Entscheid bleibt `pkgver = Brand.version`~~
  `pkgver = Brand.version` (Test `tests/test_pkgbuild.py`). Ebenfalls offen: die Prüfsumme (`sha256sums=('SKIP')`, bis die Veröffentlichung sie
  einträgt). `-trimpath` setzt das Makefile selbst; `GOFLAGS` im PKGBUILD nennt es zusätzlich (Prüfung zu 2.1).
- `depends=(quickshell>=0.3.2 qt6-base qt6-declarative qt6-multimedia qt6-svg accountsservice python matugen>=4.1 wireplumber breeze-icons hicolor-icon-theme sound-theme-freedesktop)`
  (~~`wtype`~~ seit 0.8 Nr. 133 in `optdepends`)
  (`matugen>=4.1` seit 0.8 Nr. 144: das ausgelieferte Design setzt `matugenSourceMode` «lightness», das braucht
  `--prefer` ab matugen 4.1 – mit 4.0.x fällt der Dienst still auf die dominante Farbe zurück, mit 3.x fehlt auch
  `--source-color-index` (`core/internal/matugen/matugen.go`; upstream belegt: `--prefer` seit 4.1.0, PR #264, Nr. 144); `sound-theme-freedesktop`: die Klänge für Lautstärke und Mitteilungen, 0.8 Nr. 128; `quickshell>=0.3.2`: so verlangt es die Systemprüfung des Ursprungs, und mit 0.3.2 ist an PC und
  Mac getestet; Untergrenze und Pragmas in 0.8 Nr. 97. `wireplumber`: liefert `wpexec` für den
  Codec-Wechsel bei Bluetooth, 0.8 Nr. 96 – `lua` wird nicht gebraucht. `breeze-icons`,
  `hicolor-icon-theme`: 0.8 Nr. 105)
- **Aufgabe (0.8 Nr. 91): `kora-icon-theme` in `depends`** (AUR, GPL-3.0, getrenntes Paket). Zu beachten
  beim Umsetzen: (a) `pacman` löst AUR-Abhängigkeiten nicht auf – der Weg «PKGBUILD aus dem Repo mit
  `makepkg -si`» braucht kora vorher (AUR-Helfer oder eigener Bau, siehe 6.4); (b) das AUR-Paket
  `kora-icon-theme` 2.0.6 führt `breeze-icons` und `hicolor-icon-theme` nur als `optdepends`, kora erbt
  aber von beiden (`Inherits=breeze,hicolor`) – Vorschlag: `breeze-icons` und `hicolor-icon-theme`
  ebenfalls in `depends` von `alpe-shell`.
- `makedepends=(go make git)`
- `optdepends`: `python-h5py` (Radar), `ffmpeg` (Video-Hintergrund auf der Sperre), `kitty`,
  `fastfetch`, `kwin-effects-better-blur-dx` / `kwin-effect-rounded-corners` (AUR, Unschärfe/Ecken),
  `hyprlock`, `hypridle`, `slurp`, `cava`, `cups-pk-helper`, `power-profiles-daemon`,
  `networkmanager`, `i2c-tools`, `qt6ct`, `headsetcontrol`, `plasma-workspace` (Anzeige der Feststelltaste auf der KDE-Sperre,
  Zweck-Text seit 0.8 Nr. 141 (7): das Sperrpaket importiert in CapsLock.qml das QML-Modul keyboardindicator aus plasma-workspace; namcap meldete es als «E:», Probe
  vom 26.11.2026 im Nachtlauf vom 27.11.2026, 0.8 Nr. 140), `wtype` (Texteingabe für eigene Befehle und
  fremde Plugins (nur Hyprland) – Zweck-Text seit 0.8 Nr. 146; seit 0.8 Nr. 133 keine harte Abhängigkeit mehr – Alpe fügt über den Dienst ein, kein Plugin, keine Vorlage
  und keine Anleitung ruft das Programm auf)
- **kein `conflicts`/`replaces`**: Die Pakete teilen keine Datei; nur die Dienste dürfen nicht
  beide laufen. Das regeln Umzug und `alpe kde ein` (schalten `dms.service` ab; `kde ein` seit E4.12a: schaltet
  `alpe.service` ein und die Unit von 1.0 ab, bricht ohne übernommene Einstellungen von 1.0 ab (dieselbe Bedingung wie
  der Haken von `alpe start`, aber ohne `umzug.py --nur-dateien` aufzurufen); `kde aus` schaltet `alpe.service` und eine
  eingeschaltete Unit von 1.0 ab; **seit E4.12c** (0.8 Nr. 150 (7), 2.2) legt `kde ein` vor dem Einschalten den Drop-in
  `~/.config/systemd/user/alpe.service.d/kde.conf` mit `Environment=QT_QPA_PLATFORMTHEME=kde` an (`daemon-reload`), `kde
  aus` entfernt ihn samt leerem Ordner; eine `kde.conf` mit anderem Inhalt bleibt bei beiden stehen und wird genannt
  (Test `tests/test_kde_sitzung.py`; «7.4 Schritt 7» im Auftrag meint 7.2 Schritt 7 – 7.4 hat nur die Schritte 1–6);
  `kde aus --jetzt` und `plasma-jetzt` halten Alpe an und starten erst danach plasmashell, über `systemd-run`
  (`plasma-jetzt` bricht bei maskiertem plasmashell ab);
  `kreadconfig6`, `systemd-run` über `ALPE_KREADCONFIG`, `ALPE_SYSTEMD_RUN`; `design.py service()` hält
  `alpe.service` statt der Unit von 1.0 an, über `ALPE_SYSTEMCTL`; Tests `tests/test_kde_sitzung.py`,
  `tests/test_design.py`, `tests/test_entfernen.py`), `alpe doctor`
  warnt. So kann `dux-shell` während des Umzugs als Rückweg installiert bleiben. `replaces`
  würde ausserdem auf fremden Rechnern DMS still austauschen.
- Quelle: Release-Tarball ~~`alpe-<v>.tar.gz`~~ **`alpe-shell-<v>.tar.gz` mit Ordner `alpe-shell-<v>/`** (seit 0.8
  Nr. 132; = `$pkgname-$pkgver`, nicht verwechselbar mit dem «Source code» von GitHub zum Tag) **mit vendorten
  Go-Modulen** (vom Release-Workflow gebaut) → Bau ohne Netz, reproduzierbar; `GOFLAGS=-mod=vendor -trimpath -buildmode=pie`,
  `CGO_ENABLED=0` wie beim Ursprung
- `make install DESTDIR="$pkgdir" PREFIX=/usr`
- Prüfung im Bau: `go test ./...` in `check()`, `namcap` in CI (nach dem ersten Lauf auf GitHub als Schranke, die die
  Ausgabe nach « E: » auswertet – `namcap` endet auch dann mit 0, gemessen am 26.11.2026 –, dazu die Dateiliste gegen
  6.1; 0.8 Nr. 139 (3))
- Veröffentlichung im AUR macht der Maintainer (Frage 10). Bis dahin baut `get.sh` das PKGBUILD aus dem
  Repo mit `makepkg -si` (braucht `base-devel`).

### 6.3 Fedora / Asahi: `packaging/fedora/alpe-shell.spec` (COPR)

- **Stand der Spec** (E3 am Mac, zusammengeführt am 28.11.2026; Anpassung an den PC im Nachtlauf vom 28.11.2026, Punkt
  1.2): Quellarchiv und Ordner `%global quelle %{name}-%{version}` = `alpe-shell-<Version>` wie `make dist` (0.8 Nr.
  132); `%license %{lizenzdir}/vendor/` als ganzer Ordner für die Lizenztexte der vendorten Go-Module (0.8 Nr. 131);
  die übrigen `optdepends` des PKGBUILD als `Suggests` (nicht mehr vorläufig), Energieprofile als
  `(power-profiles-daemon or tuned-ppd)` (0.8 Nr. 141 (8)). Test: `tests/test_spec.py`. Gebaut wird das RPM am Mac.
  **Stand vom Mac (28.11.2026 abends, 0.8 Nr. 148 (4)):** `%dir %{lizenzdir}`, `%check` mit kurzem Laufzeitordner
  (`mktemp -d` unter `/tmp`), `plasma-workspace` als Empfehlung `(plasma-workspace if kwin)` (unten),
  alle vier Pakete bauen in `mock` auf `fedora-45-aarch64` ohne Netz, `rpmlint` je Paket mit eigener `rpmlintrc` ohne
  Fehler. `%doc README.md CHANGELOG.md` (6.1) steht schon seit dem Merge vom 28.11.2026 (`de89cf8`) in der Spec.
  **COPR (0.8 Nr. 149 (8)):** `alpe-shell/alpe` ist angelegt; `quickshell` 0.3.2-5, `kora-icon-theme` 2.0.6-1 und
  `matugen` 4.2.0-2 sind am 28.11.2026 hochgeladen. Im gefilterten Crate-Archiv von `matugen` bleibt die eine Datei
  `psm-0.1.25/src/arch/wasm32.o`; sie wird hingenommen.
- **`Version:` = `Brand.version`** (0.8 Nr. 134, wie `pkgver` in 6.2): steigt auf 1.1 mit dem eigenen
  Versionssprung-Commit nach F2, nicht mit G1.
- Chroots: **`fedora-45-aarch64` und `fedora-45-x86_64`** (der Mac läuft mit Fedora Asahi Remix 45,
  Mac-Test vom 23.11.2026), dazu die jeweils nächste Fassung, sobald Asahi Remix folgt
- **Entschieden am 25.11.2026:** `GPL-3.0-only` gehört auch in dieses Feld – das RPM liefert `alpe-dienst` mit
  `go-udev` aus (0.8 Nr. 113); die Spec liefert `LICENSES/GPL-3.0-only.txt` als `%license` mit. Ebenso `FTL`
  (`golang/freetype`, Nr. 114) – nur `FTL`, nicht `(FTL OR GPL-2.0-or-later)`, weil Alpe gewählt hat (gefolgert, an
  der Fedora-Richtlinie bei E3 nachschlagen); `%license` dazu `core/vendor/github.com/golang/freetype/licenses/ftl.txt`
  aus dem Archiv von `make dist` (nicht unter `LICENSES/`).
- `License: MIT AND CC-BY-4.0 AND CC0-1.0` (Entscheid vom 24.11.2026: das Lizenzfeld nennt MIT,
  CC-BY-4.0 und CC0-1.0, wie in 6.2; die Verknüpfung mit `AND` ist die SPDX-Schreibweise von Fedora
  für «alles davon ist enthalten» – der Entscheid nennt die drei Namen, die Schreibweise ist hier
  ergänzt und nicht an der Fedora-Richtlinie nachgeschlagen; bei E3 dort und mit `rpmlint`
  bestätigen). Unter `shell/` liegen nach `NOTICE` auch Teile unter anderen Lizenzen (Schriften
  OFL-1.1 und Apache-2.0, Klänge CC-BY-SA 4.0, CC-BY 3.0 und GPLv2+ – seit 0.8 Nr. 116 berichtigt: CC-BY-SA 4.0
  ~~und CC-BY-SA ohne Fassung, `message` widersprüchlich, `message-new-instant` ungeklärt~~; seit 0.8 Nr. 128 nur
  noch Harmony 2 (CC-BY-SA 4.0), die freedesktop-Klänge kommen aus dem Paket `sound-theme-freedesktop` –, `suncalc.js` BSD-2-Clause,
  seit 0.8 Nr. 117 auch `fzf.js` BSD-3-Clause, `Hct.js` und `MaterialShapeData.js` Apache-2.0, Zeichen Dritter
  (CC BY 3.0, ~~CC BY-SA 3.0~~ Snapcraft seit dem Nachtlauf vom 03.12.2026 (2.1) entfernt, CC BY 4.0, ~~Hyprland ARR~~
  seit Nr. 143 entfernt),
  dazu die Go-Abhängigkeiten im Programm). **Entschieden am 25.11.2026 (`offene-faelle.md`,
  «Lizenzfeld der Pakete»):** Das Lizenzfeld wird vollständig aus der Dateiliste von `make install`
  gebildet, festgelegt am Ende von E1 – Vorschlag aus der Tabelle Datei → Lizenz, Entscheid des
  Maintainers; dasselbe gilt für 6.2. **Seit 0.8 Nr. 142:** Logo und Zeichen von Alpe stehen unter `CC-BY-SA-4.0`
  (Urheber «Alpe-Projekt»); die eigene Kennung für das Logo fällt aus `License:` weg, das Feld ist inhaltlich wie
  `license=()` in 6.2 (`tests/test_spec.py`). **Befund der Prüfung (28.11.2026):** Fedora führt CC-BY-SA-4.0 nur
  als `allowed-content` und `allowed-documentation`, **nicht für Code** (fedora-license-data, `data/CC-BY-SA-4.0.toml`,
  Tag `fedora-license-data-1.75-1` vom 18.05.2026; Fedora Legal, R. Fontana, 16.05.2025: «allowed for documentation and
  content but not code»). Unter Nr. 142 fallen zwei Code-Dateien: `shell/Alpe/Widgets/LogoShape.js` (installiert) und
  `assets/logo/logo/erzeugen.py` (nur im Quellarchiv); die Bilder sind «content». COPR nimmt nur Lizenzen aus Fedoras
  Liste (Nr. 141 (8)) – ~~offen beim Maintainer (lokaler Bericht, «Geparkt»). Am Mac mit `rpmlint` bestätigen.~~
  **Erledigt seit dem Nachtlauf vom 03.12.2026 (Teil 2.3, Nr. 142 ergänzt):** `LogoShape.js` und `erzeugen.py` stehen
  unter MIT wie der übrige Code; CC-BY-SA-4.0 gilt nur noch für Bilddateien («content»), MIT steht schon im Feld.
- `Requires: quickshell >= 0.3.2, matugen >= 4.1, python3, accountsservice, qt6-qtmultimedia,
  wireplumber, kora-icon-theme, breeze-icon-theme, sound-theme-freedesktop` (`wtype` seit 0.8 Nr. 133 nicht mehr
  hier, sondern unter `Recommends`; `matugen >= 4.1` seit 0.8 Nr. 144, Begründung wie in 6.2 – Fedora 45 hat nur 3.1.0
  aus `rust-matugen`; das eigene COPR baut `matugen` (Nr. 141 (8)), dessen Fassung muss mindestens 4.1 sein (~~am Mac
  bestätigen~~ im COPR liegt `matugen` 4.2.0-2, hochgeladen am 28.11.2026, 0.8 Nr. 149 (8)); `wireplumber` für `wpexec`, 0.8 Nr. 96 – ~~vor dem
  Umsetzen am Mac mit `rpm -qf /usr/bin/wpexec` bestätigen~~ bestätigt am Mac am 26.11.2026 (`rpm`, 0.8 Nr. 149 (8));
  `quickshell`: 0.8 Nr. 97;
  `breeze-icon-theme`: 0.8 Nr. 105; `sound-theme-freedesktop`: Klänge für Lautstärke und Mitteilungen, 0.8 Nr. 128 –
  ~~Paketname unter Fedora bei E3 am Mac mit `rpm -q sound-theme-freedesktop` bestätigen~~ bestätigt am Mac am
  26.11.2026 (`rpm`, 0.8 Nr. 149 (8)); kein `lua`);
- **kora und fremde COPRs (0.8 Nr. 99):** Das eigene COPR baut `kora-icon-theme` für fc45 auf beiden
  Architekturen. `alpe-shell` verlangt `kora-icon-theme` ohne Version und ohne Herkunft; liegt
  schon ein gleichnamiges Paket aus einem anderen COPR vor (am Mac: `hazel-bunny/ricing`), bleibt
  es bei gleicher Repo-Priorität bestehen, wenn sein Release höher zählt. Keine `Epoch`, kein
  `Obsoletes`, keine `priority` in der eigenen Repodatei.
  `Recommends: python3-h5py, ffmpeg-free, slurp, hyprlock, hypridle, kitty, fastfetch, wtype` (`wtype`: Texteingabe
  für eigene Befehle und fremde Plugins (nur Hyprland), in der Spec als Kommentar zur Zeile `Recommends: wtype`, 0.8
  Nr. 146; seit 0.8 Nr. 133 nicht mehr `Requires`); dazu das Gegenstück zu `plasma-workspace`
  (Anzeige der Feststelltaste auf der KDE-Sperre, `CapsLock.qml`; 0.8 Nr. 140) als Empfehlung mit Bedingung
  `(plasma-workspace if kwin)` (Nr. 147 (6)); ~~Paketname unter Fedora bei E3 bestätigen~~ bestätigt am Mac: KWin heisst unter Fedora 45
  `kwin` (im `mock`-Chroot; 0.8 Nr. 148 (4))
- **Aufgabe (0.8 Nr. 91): `kora-icon-theme` im eigenen COPR mitbauen** (eigene Spec, Lizenz GPL-3.0,
  Quelle `github.com/bikass/kora`), `alpe-shell` verlangt es mit `Requires: kora-icon-theme`. Dazu
  prüfen: das Ersatzthema breeze (`Inherits=breeze,hicolor`) – unter Fedora `breeze-icon-theme`, auf
  Fedora Asahi mit Hyprland nicht in der Grundinstallation; Vorschlag: ebenfalls `Requires`.
- **Woher kommen Quickshell und matugen unter Fedora?**
  - Quickshell: im offiziellen Fedora-Repo (Fedora 44/Rawhide), laut Paketseite aber Stand 0.2.1
    – **zu alt** für die verlangte 0.3.2. Aktuelle Builds mit aarch64 im COPR
    `errornointernet/quickshell` (betreut vom Fedora-Paketierer) und `avengemedia/quickshell`
    (DMS-Projekt; von dort kommt es vermutlich heute auf dem Mac, weil der DMS-Installer es
    einrichtet).
  - matugen: offiziell `rust-matugen` (Stand 3.1.0), Arch hat 4.2.0. ~~Ob 3.x reicht, prüfe ich
    beim Umsetzen gegen die Aufrufe in `core/internal/matugen`; sonst COPR.~~ Entschieden mit 0.8 Nr. 144: 3.x reicht
    nicht, verlangt ist `matugen >= 4.1`; das eigene COPR baut es (Nr. 141 (8)).
  - Vorschlag: eigenes COPR `alpe-shell/alpe` mit `alpe-shell` **und** nachgebautem `quickshell`
    (und ~~bei Bedarf~~ `matugen` ≥ 4.1) – ein einziges `dnf copr enable`, keine Abhängigkeit vom
    DMS-COPR. Frage 7.
- **Go-Version:** `go.mod` verlangt Go ≥ 1.27.3. Fedora-Builder haben kein Netz für
  `GOTOOLCHAIN=auto`. Prüfen, welche `golang`-Version Fedora 43/44 liefert; reicht sie nicht,
  `go`-Direktive senken (nur wenn keine Abhängigkeit es verlangt) oder Toolchain als Source1.
- **Asahi-Risiko:** 16-KB-Seiten. Quickshell hängt auf Arch an jemalloc; ein für 4-KB-Seiten
  gebautes jemalloc stürzt auf Asahi ab. Fedora baut jemalloc für aarch64 mit grösseren Seiten –
  am Mac mit `alpe doctor` prüfen, bevor das COPR-Quickshell ausgerollt wird.

### 6.4 `get.sh` neu

Seit 0.8 Nr. 157 (6): «Alpe 1.0» heisst ein Rechner nur mit einem Merkmal von 1.0; Spuren von DMS ohne Merkmal heissen «DMS
erkannt» und halten nicht als 1.0 an – Begriffe und Verhalten in 7.11 (Nachtlauf vom 09.12.2026, Teil 3).

1. Rechner/Sitzung prüfen (wie heute).
2. Paket installieren: Arch → AUR-Helfer (`paru`/`yay -S alpe-shell`), sonst PKGBUILD aus dem
   Repo per `makepkg -si`; Fedora → `dnf copr enable alpe-shell/alpe` + `dnf install alpe-shell`.
   **Kein DMS-Installer, kein `dux-shell` mehr.** Ist Alpe 1.0 da, hält `get.sh` vor dem Paket an und nennt den Weg
   zum Umzug (0.8 Nr. 156 (1): mit `~/alpe` als Repository `alpe update` dort, sonst der Paketbefehl und danach
   `alpe umzug --check`); ist 1.1 schon installiert, nennt es `alpe doctor` und `alpe umzug aufraeumen --check`.
3. Optionale Pakete (h5py, ffmpeg, kitty, fastfetch, KWin-Effekte) wie heute, mit Merkliste.
   **Aufgabe (0.8 Nr. 91): kora wird auf beiden Systemen mitinstalliert** – über die Abhängigkeit des
   Pakets (AUR-Helfer bzw. COPR); auf dem Weg ohne AUR-Helfer (`makepkg -si` aus dem Repo) baut
   `get.sh` zuerst `kora-icon-theme` aus dem AUR, **vor** `alpe-shell` – `pacman` löst
   AUR-Abhängigkeiten nicht auf (0.8 Nr. 105); `breeze-icons` kommt aus den Paketquellen. Probelauf `--check` prüft, dass
   `/usr/share/icons/kora/index.theme` danach vorhanden ist.
4. `alpe einrichten`, dann nach Rückfrage unter KDE `alpe kde ein --jetzt`, unter Hyprland
   `alpe-dienst systemd enable` (`hyprland-session.target` will `alpe.service`, 0.6 Nr. 1) – seit N2 (0.8 Nr. 151 (1))
   schaltet `alpe einrichten` selbst nie um, das Umschalten liegt allein hier; eine
   vorhandene `exec-once`-Zeile mit `dms run`/`alpe start` wird mit Sicherung auskommentiert,
   sonst liefen zwei Shells. Entschieden in 0.8 Nr. 158, umgesetzt im Nachtlauf vom 10.12.2026 ((1) `1041d66`,
   `88a4493`, `6ec9bf9`; (3) `aea064c`, `b6fac9a`, `f3d1275`, `c5ebd75`): (1) unter
   Hyprland fragt `get.sh` «Jetzt einschalten?» nur, wenn `alpe einrichten` durch ist (Rückgabewert 0); sonst nennt der
   Schluss «zuerst `alpe einrichten`, dann `alpe-dienst systemd enable`» (7.12). (3) `alpe kde ein` hält den Zustand
   vorher fest (`dms.service` eingeschaltet oder nicht, plasmashell maskiert oder nicht), `alpe kde aus` und
   `alpe entfernen` stellen ihn bei «DMS erkannt» wieder her; `get.sh` sagt unter KDE ohne Einschränkung, was mit
   `dms.service` geschieht und wie es zurückkommt (7.11).
5. Design einspielen (wie heute).
- Fallback ohne Paket für Entwicklung: `make build install PREFIX=$HOME/.local` + Unit nach
  `~/.config/systemd/user/` (Option `--aus-quelle`). `build` gehört dazu: `install` allein nimmt einen schon
  gebauten Dienst aus `build/`, der nach `git pull` veraltet sein kann (Makefile, Nachbesserung zu 2.2).
  `make install` im Repository braucht den Modul-Cache desselben Benutzers (Lizenztext von `golang/freetype`,
  0.8 Nr. 114) – also nicht `sudo make install` nach einem Bau als Benutzer. Die Nutzerkopie des Sperrpakets, die
  dieser Weg unter `~/.local/share/plasma/shells/org.alpe.desktop` anlegt, wird hingenommen; `doctor` und `entfernen`
  behandeln sie wie die von `alpe entwicklung ein` (Entscheid vom 25.11.2026, 0.8 Nr. 125 (3)); liegt dort noch die
  Kopie aus 1.0, bricht `make install` seit 0.8 Nr. 139 (2) ab, ausser mit `ALT_SPERRPAKET=ueberschreiben` (ersetzt
  die Kopie ganz; umgesetzt in E4.7, Kopie erkannt am Fehlen der Marke `alpe-sperrpaket`).
- `ALPE_REPO_URL` zeigt auf `alpe-shell/alpe`; `~/alpe` wird für Benutzer nicht mehr gebraucht
  (nur noch für Entwicklung).

**Aufteilung von F2 in Stücke (Nachtlauf vom 07.12.2026, Teil 2; berichtigt nach der Prüfung des ersten Entwurfs
`6b897af`).** Jedes Stück ein Commit (oder wenige), einzeln geprüft, mit Test. Für jedes Stück gilt **Punkt 2.2 des
Auftrags vom 04.12.2026** wie bei F1 (7.10): Probelauf `--check`, der nichts ändert (Baum samt Zeiten) und nur lesend
abfragt; jede Datei, die geschrieben wird, vorher gesichert (Schutzliste wie im Umzug, Vergleich der Sicherungen über
sha256, Inode und Änderungszeit), über Temp-Datei und Umbenennen; erzwungene Abbrüche (Testhaken `ALPE_GET_ABBRUCH`,
nur mit Temp-HOME) mit Fortsetzen; der Rückweg im selben Stück. **Kein Paketbefehl und kein `sudo` ohne Rückfrage am
Terminal; ohne Terminal werden die Befehle nur gezeigt, der Lauf endet dann mit 1 und richtet nichts ein** (kein
`alpe einrichten` ohne Paket). `--ja` beantwortet nur Fragen ohne Paketbefehl, ohne `sudo` und ohne Eingriff in die
laufende Sitzung (Umschalten, Kürzel über kglobalaccel, Design, das die Shell anhält); der Schalter bleibt mit
dieser Bedeutung und Hilfetext erhalten (Frage B5, entschieden (a), 0.8 Nr. 156 (8)). **Aufrufe:** `alpe` aus dem Paket mit festem Pfad
`/usr/bin/alpe` (auf dem Weg ohne Paket `~/.local/bin/alpe`), nie über `PATH` – bei Nutzern von 1.0 liegt dort das
`alpe` von 1.0 (0.8 Nr. 152 (5)); im Test unter der Temp-Wurzel (PA2 unten). Im Test erreichen Netz (`curl` über
`ALPE_CURL`, `git clone` über `ALPE_GIT`), Paketverwaltung (`ALPE_PACMAN`, `ALPE_PARU`, `ALPE_YAY`, `ALPE_MAKEPKG`,
`ALPE_DNF`, `ALPE_RPM`), `ALPE_SUDO`, `ALPE_SYSTEMCTL`, `ALPE_MAKE` und `alpe` das Skript nur als Attrappen (neu sind
`ALPE_YAY`, `ALPE_MAKEPKG`, `ALPE_CURL`); unter den echten Namen liegen Fallen vorne im PATH (für `tests/test_get.py`
neu: siehe PA2). Was installiert ist, liest
`get.sh` nicht vom Rechner (`have`, `python3 -c 'import h5py'`), sondern unter der Wurzel `ALPE_GET_WURZEL` (Vorgabe
`/`): `etc/os-release` (sonst `usr/lib/os-release`, wie `os_familie()` in `tools/umzug.py` und os-release(5)), die
Datenbank `var/lib/pacman/local` (wie `_pacman_installiert()` in `tools/umzug.py`, ohne `pacman -Q`), unter
Fedora `rpm -q` über `ALPE_RPM`, Programme als Dateien unter `usr/bin`, kora als `usr/share/icons/kora/index.theme`.
`tools/umzug.py` bekommt die Wurzel weiter als `ALPE_UMZUG_WURZEL`. Das Terminal kommt über `ALPE_TTY` (Vorgabe
`/dev/tty`) – auch als stdin für `alpe umzug` und die Paketbefehle (`tools/alpe` prüft `[ -t 0 ]`); der Test spielt es
mit einem Pseudo-Terminal. Testdatei je Stück `tests/test_get.py` (für `bootstrap.sh` `tests/test_bootstrap.py`), Gerüst
aus `tests/umzug_gemeinsam.py`/`tests/umzug_baeume.py` (Wächter als Erstes, Fallen, Attrappen, `lauf_pty`). Die
Namensprüfung bekommt je Stück den nötigen Eintrag in `tools/namen-ausnahmen.txt` (die Tests nennen `dms run`,
`dux-shell` usw.; `get.sh` erfasst `tools/namen-pruefen.py` seit 0.8 Nr. 161 (10) mit, zusammen mit den übrigen Dateien
in der Wurzel, `docs/` ohne `docs/plan/` und `.github/` – Nachtlauf vom 13.12.2026, Teil 6, `157980e`).

| Stück | Inhalt | Entscheide | Vorher gesichert, wohin; Rückweg | Abhängig von | Test |
|---|---|---|---|---|---|
| **F2.0** Testgerüst | `tests/test_get.py`: Wächter, Fallen (samt den neuen oben), Attrappen, Wurzeln für Arch (CachyOS, KDE) und Fedora (Asahi, Hyprland), Lauf ohne und mit Pseudo-Terminal. `get.sh` bekommt die Anbindung (`ALPE_GET_WURZEL`, `ALPE_TTY`, die `ALPE_*`-Aufrufe statt `pacman -Q`, `rpm -q`, `have`, `systemctl`) ohne Änderung des Ablaufs. Szenario: frisches HOME ohne `~/alpe` | 6.4 | – (schreibt nichts) | – | Gerüst: Abbruch ohne Temp-HOME, eine Falle wird festgehalten; `get.sh --check` im frischen Baum ruft nur Attrappen, keine Falle |
| **F2.1** Rechner und Paket | **Kein DMS mehr** (kein `dux-shell`, kein DMS-Installer, kein `ALPE_DMS_INSTALLER`). **Ab hier klont `get.sh` kein `~/alpe` mehr und ruft weder `bootstrap.sh` noch `--build-backend`** (heutiger Schritt 3); bis F2.4 endet ein Lauf nach dem Paket mit dem Hinweis «weiter mit: alpe einrichten». Paket `alpe-shell`, die Befehle gleich denen von `tools/umzug.py --paket` (Test vergleicht): Arch mit AUR-Helfer `paru`/`yay -S --needed alpe-shell` (kora und breeze über die Abhängigkeiten); ohne AUR-Helfer zuerst `kora-icon-theme` aus dem AUR (`git clone` über `ALPE_GIT` in einen Temp-Ordner, `makepkg -si --asdeps`, damit kora mit `alpe-shell` als Waise erkennbar bleibt), dann das PKGBUILD von `raw.githubusercontent.com/alpe-shell/alpe/main/packaging/arch/PKGBUILD` (über `ALPE_CURL`) mit `makepkg -si` in einem Temp-Ordner (0.8 Nr. 105; das PKGBUILD lädt selbst das Release-Archiv `v$pkgver`); Fedora `sudo dnf copr enable alpe-shell/alpe`, `sudo dnf install alpe-shell`. Ist `alpe-shell` schon installiert: nichts. `--check` zeigt die Befehle und ob kora da ist. Ohne Terminal: Befehle gezeigt, Rückgabewert 1 | 6.4 Punkt 2, 3; Nr. 91, 105 | schreibt nur Temp-Ordner (weg danach); Paketverwaltung: Rückweg ist `alpe entfernen --alles` (zeigt die Pakete) | F2.0 | Probelauf Arch (mit und ohne AUR-Helfer) und Fedora: Baum samt Zeiten gleich, nur Lesendes; ohne Terminal nur gezeigt, rc 1, kein Paketaufruf; «n» – nichts, rc 1; «j» – genau die Befehle in dieser Folge (ohne Helfer kora mit `--asdeps` vor `alpe-shell`); scheitert ein Befehl: rc 1, nichts weiter; Temp-Ordner danach weg |
| **F2.2** Alpe 1.0 erkannt | **Überholt durch PA3 und 0.8 Nr. 156 (1), (2)** (Halt vor dem Paket, Weg (c) bei installiertem 1.1; Nachträge unten) – ursprünglich: Entschieden wird allein über **`/usr/bin/alpe umzug --offen`** des installierten Pakets (7.1), also nach dem Paket. Vor dem Paket (Probelauf, «n») nur ein Hinweis «Alpe 1.0 erkannt – nach dem Paket steht der Umzug an», wenn `~/.config/dms/settings.json` oder ein Paket von 1.0 da ist (dieselbe Liste wie `PAKETE_10` in `tools/umzug.py`, Arch `dux-shell`, `dux-gop`, Fedora `dms`, `dms-cli`, `dgop`; Test vergleicht). Steht der Umzug an: **`alpe umzug`** statt Einrichten – an einem Terminal nach Rückfrage (stdin `ALPE_TTY`), ohne Terminal nur gezeigt; nach einem zurückgenommenen Umzug fragt der Umzug selbst nicht – `get.sh` nennt den Stand wie 0.8 Nr. 155 (1) und fragt. Kein `alpe einrichten`, kein Design über Einstellungen von 1.0 | 6.4 Punkt 2; 7.1; Nr. 152 (2) (der Umzug wird über `alpe umzug` ausgelöst, hier nach Rückfrage); Nr. 155 (1) | – (alles im Umzug, F1) | F2.1 | Baum von 1.0 (`tests/umzug_baeume.py`) mit Attrappe `alpe` (Rückgabe von `--offen` einstellbar): Probelauf nennt den Umzug, ruft ihn nicht; «j» ruft genau `alpe umzug` mit dem Terminal als stdin; ohne Terminal nichts, rc 1; Liste der Pakete gleich `PAKETE_10` |
| **F2.3** Optionale Pakete | h5py, ffmpeg, kitty, fastfetch, KWin-Effekte wie heute, erkannt unter `ALPE_GET_WURZEL`; Merkliste `~/.config/alpe/pakete` (nur neu installierte, auch kora vom Weg ohne AUR-Helfer); dieselbe Regel für Paketbefehle – ohne Terminal werden die Befehle gezeigt und der Lauf endet mit 1, wenn Empfohlenes fehlt; «n» am Terminal ist eine Entscheidung und endet mit 0 (umgesetzt mit `681c5eb` und dem Nachtrag danach) | 6.4 Punkt 3 | Merkliste: vor dem Paketbefehl ein Vermerk `pakete.offen`, danach und zu Beginn jedes Laufs nachgetragen; nur anhängen, über Temp-Datei und Umbenennen; eine bestehende Liste bleibt als Präfix unverändert; Rückweg: `alpe entfernen --alles` zeigt die Liste | F2.1 | Merkliste nur nach «j» und nur mit neu installierten Paketen; Probelauf und «n» ohne Merkliste; Abbruch zwischen Paket und Eintrag: der nächste Lauf trägt nach, nie doppelt |
| **F2.4** Einrichten, Umschalten, Design | `/usr/bin/alpe einrichten` – unter KDE nach Rückfrage, weil es Kürzel über kglobalaccel setzt (0.8 Nr. 151 (1)); dann nach Rückfrage unter KDE `alpe kde ein --jetzt`, unter Hyprland `alpe systemd enable` und eine vorhandene Startzeile der Shell (`exec-once` mit `dms run`/`alpe start`, Lua `hl.exec_cmd("dms run")` und ähnliche, wie `tools/entfernen.sh` sie erkennt) mit der Marke `# alpe-get: ` bzw. `-- alpe-get: ` auskommentiert, sonst liefen zwei Shells; Design wie heute (`alpe design apply`, Vorgabe «nein», wenn es `~/.config/alpe/settings.json` schon gibt); Schluss mit «ab- und wieder anmelden» (der Hinweis zu `~/.local/bin` im PATH entfällt, ausser bei `--aus-quelle`) | 6.4 Punkt 4, 5; Nr. 151 (1) | Datei mit der Startzeile: vorher `<datei>.vor-alpe-get` (exklusiv; gibt es sie schon, bleibt sie und es wird keine neue angelegt – die Marke allein erlaubt den Rückweg); Schreiben über Temp-Datei und Umbenennen, nur wenn die Datei seit dem Lesen unverändert ist; **Rückweg `get.sh --zurueck-start`**: Zeilen mit der Marke wieder einsetzen (nur sie; eine seither geänderte Datei bleibt sonst unberührt); `alpe entfernen` nennt Zeilen mit der Marke. `einrichten`, `kde ein`, `systemd enable`, `design apply` haben ihren eigenen Rückweg (`alpe kde aus`, `alpe systemd disable` über `alpe-dienst`, das Design über seine Sicherung `~/.config/alpe/design-sicherung/<Zeit>/` wie heute) | F2.1, F2.2 | Folge der Aufrufe je System (Attrappe `alpe`); Startzeile (conf und Lua) auskommentiert samt Sicherung nur nach «j»; vorhandene Sicherung bleibt bytegleich; Datei zwischen Lesen und Schreiben geändert: nichts geschrieben; erzwungene Abbrüche: fortgesetzt bzw. zurückgenommen, keine Temp-Reste; Rückweg stellt die Datei wie vorher her; Probelauf ändert nichts |
| **F2.5** `bootstrap.sh` (`install.sh` bleibt) | **Weg (a), entschieden (Frage B1, 0.8 Nr. 156 (6)):** `bootstrap.sh` wird ein schlanker Übergang (schreibt ausser mit `--undo` nichts, Hinweis auf Paket und `alpe einrichten` bzw. `alpe entwicklung ein`, Rückgabewert 1); **`bootstrap.sh --check`** zeigt bei anstehendem Umzug (`tools/umzug.py --offen` 0) den Probelauf `tools/umzug.py --check` und endet mit 0 (Befund 7 zu F1.13a), sonst den Hinweis und 0; `--build-backend` und `--force` entfallen mit Hinweis. **`--undo` bleibt vollständig** wie heute (Drop-in `dms.service.d/alpe.conf`, `hypr/alpe.conf` samt `source`-Zeile, eigener Dienst über `tools/backend.sh use system`), ohne Rückfrage (so ruft es `tools/entfernen.sh` beim Entfernen auf), aber: hält an, solange ein Umzug offen ist (Sperre, Status «wartet» oder «läuft»), und bekommt `--undo --check`. `install.sh` bleibt, wie es ist (0.8 Nr. 155 (2): mit `ALPE_NO_RESTART` immer 1) | 7.1; Nr. 155 (2); Befund 7 zu F1.13a | `--undo`: wie heute; die `source`-Zeile neu über Temp-Datei und Umbenennen statt `sed -i`, Sicherung `hyprland.conf.vor-alpe` bleibt; Rückweg von `--undo` ist ein erneutes `bootstrap.sh` von 1.0 (nicht mehr vorgesehen – genannt) | F1; `tools/entfernen.sh`, `tests/test_entfernen.py` | `tests/test_bootstrap.py`: ohne und mit anstehendem Umzug, `--check` (rc 0, Probelauf) und ohne Umzug; `--undo` und `--undo --check` mit und ohne Umlenkung von 1.0; `--undo` bei offenem Umzug hält an und ändert nichts; `tests/test_entfernen.py` bleibt grün |
| **F2.6** `--aus-quelle` | Weg ohne Paket für Entwicklung: nur ohne Alpe 1.0 (sonst Hinweis auf den Umzug; `make install` bricht dort ohnehin an `ALT_ALPE` ab, 0.8 Nr. 152 (14)); Abhängigkeiten für den Bau (`go`, `make`, Quickshell, kora, breeze) nach Rückfrage wie F2.1; `~/alpe` nach Rückfrage geklont; `make build install PREFIX=$HOME/.local`; die Unit von `~/.local/lib/systemd/user/alpe.service` (nicht im Suchpfad von systemd) als Kopie mit Kopfzeile nach `~/.config/systemd/user/`; Hinweis auf die Nutzerkopie des Sperrpakets (0.8 Nr. 125 (3)) | 6.4 «Fallback» | Kopie der Unit mit Kopfzeile, exklusiv (eine fremde bleibt, Abbruch); Rückweg `get.sh --aus-quelle --zurueck`: entfernt nur die Kopie mit Kopfzeile, `make uninstall PREFIX=$HOME/.local` wird genannt; wichtig: diese Kopie verdeckt später die Unit des Pakets – `alpe doctor` nennt sie (Hinweis) | F2.1–F2.4 | nur Probelauf und Aufruffolge mit Attrappe `make` (`ALPE_MAKE`); kein `make install` ausserhalb eines Temp-Ordners; Unit-Kopie und Rückweg |

**Nachträge aus der Abnahme von `a222179` (abgenommen mit Auflagen; sie gehen der Tabelle vor und stehen vor dem
jeweiligen Stück fest):**
- **PA2 (vor F2.0):** Jeder feste Programmpfad in `get.sh` wird aus `ALPE_GET_WURZEL` gebildet (`<Wurzel>/usr/bin/alpe`,
  `<Wurzel>/usr/bin/alpe-dienst`; Vorgabe `/`), nie als Literal; `ALPE_ALPE` entfällt – im Test liegt unter der
  Temp-Wurzel eine Attrappe. Mit dem Testhaken `ALPE_GET_NUR_TEMP=1` bricht `get.sh` ab, wenn `ALPE_GET_WURZEL` oder HOME
  nicht unter einem Temp-Ordner liegt. Test: kein Aufruf ausserhalb der Temp-Wurzel (die Attrappen protokollieren jeden
  Aufruf; Fallen für die Namen ohne Pfad). Einheitlich `alpe-dienst systemd enable` über `<Wurzel>/usr/bin/alpe-dienst`
  (6.4 Punkt 4). Die Fallen des Umzugs enthalten `git` und `make` schon; neu für `tests/test_get.py`: `curl`, `wget`,
  `alpe`, `alpe-dienst`, `qs`, `quickshell`. Eigenes Präfix der Temp-Ordner `alpe-test-get-` (die Selbstprobe zählt nur
  diese); das Gerüst aus `tests/umzug_gemeinsam.py` wird dafür nicht übernommen, sondern nur Wächter, Fallen und
  Attrappen aus `tests/umzug_baeume.py`.
- **PA1 (vor F2.1):** `tools/umzug.py --paket` und `paket_installieren` in `tools/alpe` bleiben unverändert (F1). Der Test
  vergleicht nur die Fedora-Befehle und die Zeile mit `paru` mit `--paket`; `--needed`, `yay` und der Weg ohne AUR-Helfer
  gibt es nur in `get.sh`. «Installiert» heisst in `get.sh` «in der Paketdatenbank» (Arch `var/lib/pacman/local`,
  Fedora `rpm -q`), in `paket_da()` des Umzugs «die Dateien des Pakets liegen da» – der Unterschied wird im Kommentar
  genannt. Der Weg ohne AUR-Helfer baut mit dem PKGBUILD, das `sha256sums=('SKIP')` führt (offen nach 0.8 Nr. 126) –
  `get.sh` nennt das vor der Rückfrage. Quelle des PKGBUILD über `ALPE_PKGBUILD_URL` (Vorgabe `main`) überschreibbar, für
  die echten Tests vor dem Merge (in `docs/plan/echte-tests.md` aufnehmen).
- **PA3 und Frage B7 (vor F2.2; B7 entschieden: Weg (b), 0.8 Nr. 156 (1); Frage B1: Weg (c), Nr. 156 (2)):** Erkennt `get.sh` **vor dem Paket** Alpe 1.0
  (`~/.config/dms/settings.json`, ein Paket aus `PAKETE_10`, die Unit `dms.service` unter `~/.config/systemd/user`
  eingeschaltet oder Drop-ins an ihr – wie `befund()` im Umzug) **oder** einen XDG-Ordner ausserhalb von HOME (dieselbe
  Regel wie `xdg_ausserhalb()` in `tools/umzug.py`), hält es an: Rückgabewert 1 (im Probelauf genannt, 0), kein Paket,
  nichts eingerichtet. Der Hinweis (Nr. 156 (1)): gibt es `~/alpe` als Repository, `alpe update` dort (es holt den
  neuen Stand selbst; ein `bash ~/alpe/install.sh` ohne `git pull` liefe den Installer von 1.0); sonst der Paketbefehl
  des Systems (wie `alpe umzug --paket`) und danach `alpe umzug --check`; für XDG der Satz aus Nr. 155 (7). Ist
  `alpe-shell` schon installiert (Weg (c) der Prüfung zu F2.2, bestätigt mit Nr. 156 (1)), hält `get.sh` nur bei dem an,
  was `befund()` als erkannt zählt (Einstellungen, eingeschaltete Unit, Drop-ins), und nennt `alpe doctor` und
  `alpe umzug aufraeumen --check`; liegen von 1.0 nur noch Pakete, ist das ein Hinweis mit dem Befehl zum Entfernen
  (zuerst `pacman -Rs --print …`), kein Halt (Nr. 156 (2)). Umgesetzt im Nachtlauf vom 08.12.2026, Teil 3 (`7556f88`,
  `3773a0a`; der Paketbefehl unter Arch wie Schritt 2: mit paru bzw. yay ein Befehl, ohne AUR-Helfer zuerst kora aus dem
  AUR). Nach dem Paket (frischer Rechner) gilt
  `alpe umzug --offen`: 0 – anhalten mit Hinweis auf `alpe umzug`; 1 – weiter; jeder andere Rückgabewert – anhalten,
  nichts einrichten. `get.sh` ruft `alpe umzug` nicht selbst auf (B7 Weg (b)).
- **PA4 (vor F2.5):** `bootstrap.sh --undo` ruft in der Welt von 1.1 – Paket `alpe-shell` installiert oder eine Generation
  des Umzugs vorhanden – weder `tools/backend.sh use system` (es legte `~/.local/bin/alpe` auf `/usr/bin/dms` an und
  verdeckte `/usr/bin/alpe`, 0.8 Nr. 152 (5)) noch `systemctl` ohne Rückfrage (Neustart von `dms.service` hielte über
  `Conflicts=` ein laufendes `alpe.service` an); es entfernt nur seine eigenen Dateien (Drop-in `dms.service.d/alpe.conf`,
  `hypr/alpe.conf`, die `source`-Zeile), je mit Sicherung `<datei>.vor-undo` (exklusiv), über Temp-Datei und Umbenennen,
  und nennt `systemctl --user daemon-reload`. Ohne Paket und ohne Umzug (reine Welt von 1.0) bleibt es wie heute.
  `bootstrap.sh` und `tools/backend.sh` rufen `systemctl` über `ALPE_SYSTEMCTL`. `tools/entfernen.sh` wertet den
  Rückgabewert von `bootstrap.sh --undo` aus: bei einem Halt entfernt es den Drop-in nicht selbst, sondern nennt den Stand
  (kein halber Stand); Test in `tests/test_entfernen.py`.
- **PA5 (vor F2.6):** Ein Ziel `uninstall` gibt es im `Makefile` nicht. `--aus-quelle` hält die Dateiliste von
  `make install DESTDIR=… PREFIX=$HOME/.local` (ein Lauf in einen Temp-Ordner vorab) unter
  `~/.local/share/alpe/aus-quelle-dateien` fest; der Rückweg `get.sh --aus-quelle --zurueck` entfernt genau diese
  Dateien, soweit unverändert (sha256 aus der Liste), und die Kopie der Unit mit Kopfzeile. Test mit erzwungenem Abbruch
  beim Anlegen der Unit-Kopie und im Rückweg.
- **Zu F2.4:** `tools/entfernen.sh` erkennt heute nur `dms … run` und überspringt auskommentierte Zeilen; dass es Zeilen
  mit der Marke `alpe-get:` nennt, ist eine Änderung an `tools/entfernen.sh` und gehört samt Test zu F2.4.
- **Umgesetzt mit F2.4 und Nachtrag (Abweichungen von der Zeile F2.4):** Das Design kommt immer erst nach Rückfrage mit
  Vorgabe «nein», auch wenn es noch keine eigenen Einstellungen gibt; das ist vorsichtiger als «wie heute». `alpe einrichten`
  läuft unter Hyprland ohne Rückfrage, aber nur an einem Terminal. Ohne Terminal wird es nur gezeigt (Frage B-2,
  entschieden (b), 0.8 Nr. 156 (5)). Umgestellt werden nur Startzeilen, die eine vollständige Anweisung in einer Zeile sind
  (conf `exec(-once) = …`, Lua `hl.exec_cmd("…")` allein in der Zeile); die sicheren Zeilen einer Datei werden auch dann
  umgestellt, wenn sie daneben unsichere enthält. Alle anderen Zeilen, dazu Datei- und Ordner-Verweise (nur Dateien,
  deren realpath unter `~/.config/hypr` liegt, werden geschrieben), Hardlinks und schreibgeschützte Dateien, werden nur
  genannt (Rückgabewert 1). Erkannt werden `dms … run`, `alpe start` und `alpe-dienst … run` – mehr, als
  `tools/entfernen.sh` erkennt. Gelingt das Auskommentieren nach dem Einschalten nicht ganz, endet `get.sh` mit 1 und
  nennt die Gefahr zweier Shells. Nach «n» oder einem gescheiterten Befehl nennt der Schluss die offenen Befehle statt
  «einmal ab- und wieder anmelden»; ein gescheiterter Befehl endet mit 1 (Frage B, entschieden (b), Nr. 156 (5)), «n» mit
  0. Bei einer unbekannten Sitzung zeigt Schritt 4 nur die Befehle und gibt `--variante` nur für kde oder hyprland
  weiter. Der Rückweg wird als `curl … | bash -s -- --zurueck-start` genannt (get.sh liegt nicht im Paket), dazu
  `alpe-dienst systemd disable`. Liegt ein Basisordner – Verweise aufgelöst – in einer Sicherung, halten
  `--zurueck-start` und `--aus-quelle --zurueck` vor jeder Änderung an, Rückgabewert 1 auch im Probelauf (Nr. 161 (5),
  Nachtlauf vom 13.12.2026, Teil 3.5). Unter KDE ruft `get.sh` nach erfolgreichem `alpe kde ein --jetzt` `alpe einrichten`
  erneut auf, damit die Tastenkürzel gesetzt werden (Frage B-1, entschieden (a), Nr. 156 (5); vorher nannte der Schluss
  es nur; umgesetzt im Nachtlauf vom 08.12.2026, Teil 3, `7556f88`, `3773a0a` – nur, wenn der Nutzer das Einrichten
  zuvor angenommen hat). Ist `~/.config/hypr` ein Verweis (Dotfiles), schreibt `get.sh` ins Verweisziel und nennt es (Frage zum
  Dotfile-Repository, entschieden (a), Nr. 156 (5)); dieselbe Datei unter zwei Pfaden wird nur einmal umgestellt, in
  eine Sicherung wird nie geschrieben. Die empfohlenen Pakete installiert `dnf install` ohne `-y` (Frage B2 zu F2.3,
  entschieden (b), Nr. 156 (4); umgesetzt in `7556f88` – auch für die Abhängigkeiten von `--aus-quelle`).
- **Umgesetzt mit F2.5 (`b2dcadb`, `84392b7`; Abweichungen und Präzisierungen zur Zeile F2.5 und zu PA4):**
  `bootstrap.sh --undo` hält bei jedem Status der jüngsten Generation ausser «fertig» und «zurückgenommen» an (auch
  «fehler», «nur_dateien», «wartet», «begonnen»), ebenso bei gehaltener Sperre und unlesbarem Stand: Rückgabewert 4,
  nichts geändert; bleibt etwas stehen (genannt), 1. `--check` endet mit 1, wenn der Probelauf des Umzugs scheitert oder
  der Stand nicht lesbar ist (Frage 5). «Eigene Datei» von `bootstrap.sh` 1.0: nur seine Kopfzeile, `[Service]`,
  `ExecStart=`, `ExecStart=<Programm> -c <Ordner> run…`, `env = DMS_SHELL_DIR,…` und Leerzeilen. In der Welt von 1.1
  bleiben eine fremde oder verlinkte `alpe.conf` samt der Zeile, die sie einbindet; jede andere Einbindung von
  `alpe.conf` lässt beides stehen. `tools/entfernen.sh` endet mit 1, wenn `--undo` anhält oder etwas stehen lässt
  (Frage 6), lässt dann mit `--alles` `~/alpe` stehen und nennt ohne `bootstrap.sh` (aus dem Paket) den Drop-in von 1.0
  nur (Frage 8, Weg (c)). Testhaken `ALPE_BOOTSTRAP_NUR_TEMP`, `ALPE_BOOTSTRAP_ABBRUCH`, `ALPE_BOOTSTRAP_STOEREN`. Nach
  zwei Runden «Nachbessern» offen (Nachtlauf vom 07.12.2026, «Offen notiert»): NA1–NA5. **Entschieden (0.8 Nr. 156 (6)),
  umgesetzt mit NA1–NA5 im Nachtlauf vom 08.12.2026, Teil 2.1 (`c4fc74f`, `439e86d`, `faac838`):** B1 (a) und die
  Rückgabewerte der Fragen 4–6 wie umgesetzt; Frage 7 (b) – `alpe entfernen` fragt zu Beginn `tools/umzug.py --auskunft
  laeuft` und hält bei offenem Umzug vor jeder Änderung mit 4 an (bei unlesbarem Stand zunächst nur ein Hinweis mit der
  Meldung des Umzugs; seit 0.8 Nr. 157 (8) Halt mit 4, die Meldung nennt den Ordner der Sicherungen und den Ausweg;
  entschieden in Nr. 158 (8), umgesetzt im Nachtlauf vom 10.12.2026 (`9410726`, `c319f36`, `6ec9bf9`; `--auskunft
  unlesbar`): der Ausweg ist (d) – nichts verschieben –,
  und `alpe entfernen` prüft alle Generationen, nicht nur die
  jüngste, und nennt wie `alpe umzug --offen` und `alpe doctor` die Datei, die nicht lesbar ist, samt Grund: kaputtes JSON,
  falscher Aufbau, keine Rechte); Frage 8 bleibt (c), dann endet `alpe entfernen` mit 1 und nennt, was liegen blieb; in der Welt von 1.0
  entfernt `--undo` nur die eigene `hypr/alpe.conf` – eine fremde, erweiterte oder verlinkte bleibt samt Zeile und wird
  genannt (wie in der Welt von 1.1). Dazu NA1: liegt schon eine abweichende `<datei>.vor-undo`, hält `--undo` an und
  nennt, wann sie angelegt oder zuletzt verändert wurde und welchen Stand sie hält; die Sicherung von `hyprland.conf`
  entsteht erst unmittelbar vor dem Umbenennen (Abbruchstelle dazwischen, fortsetzbar); `~/.local/lib/alpe` bleibt mit
  `--alles`, wenn `--undo` anhält (NA2); `--check` nennt, woran der echte Lauf anhielte (NA4).
- **Umgesetzt mit F2.6 (`64f0608` und Nachtrag; Abweichungen von der Zeile F2.6):** «`make uninstall` wird genannt» ist
  durch PA5 überholt – der Rückweg arbeitet die Dateiliste ab (je Zeile sha256 bzw. `verweis:<Ziel>`, die Unit-Kopie als
  `@unit`). Abhängigkeiten für den Bau: auch `git`; kora unter Arch nur genannt, ohne `--asdeps` (B-6, entschieden (b));
  die Laufzeit-Abhängigkeiten aus PKGBUILD und Spec samt `quickshell>=0.3.2` nennt der Schluss, geprüft werden sie nicht
  (B-5, entschieden (b) als Text im Schluss). Der Rückweg läuft vor den Halten bei 1.0 (er entfernt nur, was die
  Liste nennt) und hält an, solange Alpe eingerichtet ist, und nennt die Befehle (B-1, entschieden (a)); läuft ein nur
  ausgeschaltetes `alpe.service` noch, nennt er, dass es bis zum Abmelden läuft (B-7, entschieden (c)). Ein zweiter Lauf
  vereinigt die Listen (B-2, entschieden (b)) und hält vor `make install` an, wenn an einem Pfad der Liste etwas Fremdes
  oder eine eigene, seit dem letzten Lauf geänderte Datei liegt. Eine unveränderte eigene Unit-Kopie wird erneuert, eine
  geänderte bleibt (B-3, entschieden (b)). `alpe entfernen` lässt die Liste stehen und nennt den Rückweg (B-4, entschieden
  (a)); `alpe doctor` nennt `~/.config/systemd/user/alpe.service`. Entscheide in 0.8 Nr. 156 (7). Nach zwei Runden
  «Nachbessern» offen (lokaler Bericht, «Offen notiert»): F2.6-1 bis F2.6-6, darunter ein abgebrochener zweiter Lauf,
  der sich nicht fortsetzen liess – umgesetzt im Nachtlauf vom 08.12.2026, Teil 2.2 (`10d33a8`, `891c4d6`, `180527c`):
  während eines Laufs gilt die vorige Liste als `aus-quelle-dateien.vorher` weiter (angelegt vor der neuen Liste, nach
  weiteren Abbrüchen um die Liste erweitert, entfernt erst am Ende eines vollständigen Laufs); ein abgebrochener zweiter
  Lauf – auch mehrmals hintereinander – lässt sich fortsetzen und zurücknehmen, Test für jede Abbruchstelle von Hin- und
  Rückweg; eine unveränderte eigene Unit-Kopie behält ihren Eintrag, wenn der Bau keine Unit liefert (F2.6-2); eine
  scheiternde Liste lässt die alte unverändert (F2.6-3); kein Temp-Ordner bleibt (F2.6-4); der Schluss nennt den Rückweg
  der Sperre unter KDE (F2.6-5).

`tools/backend.sh` bleibt bis G1 (Frage B2, entschieden in 0.8 Nr. 156 (8)); entfernt wird es erst, wenn
`bootstrap.sh --undo` dessen Rückweg (`use system`) selbst übernimmt. `alpe update` für den Weg ohne Paket (6.6: Abbruch
mit Meldung, `tools/alpe`) kommt nach 1.1 (Frage B3, entschieden Nr. 156 (8)); bis dahin bleibt die Meldung, F2.6 baut
nur, und die Texte «mit F2»/«bis F2» in `tools/alpe` und `tools/backend.sh` werden berichtigt. `--ja` bleibt mit der
Bedeutung oben und Hilfetext (B5 (a)). Der Deployer in
`core/internal/config` für eine frische Hyprland-Installation (`offene-faelle.md`, «in E4/F2 entscheiden») ist Frage B4;
bis zum Entscheid unverändert, vor den echten Tests am Mac zu entscheiden (Erhebung im Nachtlauf vom 08.12.2026,
Teil 4.2, mit Optionen im lokalen Bericht unter «Geparkt»). Fremde COPRs und das AUR-PKGBUILD von kora zum Ansehen (Frage B6) kommen später, nicht in F2. Was von `docs/technik.md` (Abschnitt Installation) und `README.md` zu F2
gehört: die Befehle und Schritte von `get.sh`, nachgeführt mit F2.4; Erklärtexte und Doku für Endnutzer bleiben G1. Am
Halt nach F2 gehört zur Haltprüfung die volle Ausgabe von `get.sh --check` für Arch und Fedora (Attrappen).

### 6.5 Entwicklung auf dem PC (ersetzt `backend.sh`)

`alpe entwicklung ein [PFAD]`: baut `core/` nach `~/.local/lib/alpe/alpe-dienst` und legt
`alpe.service.d/entwicklung.conf` an (~~`ExecStart=… -c ~/alpe/shell run --session`~~ nach der Aufteilung vom
27.11.2026, Zeile E4.9: nur `Environment=ALPE_SHELL_DIR=<Repo>/shell ALPE_DIENST=<Bau>`, `ExecStart` bleibt
`alpe start`; Pfade ohne Leerzeichen und ohne Anführungszeichen – so liest es `alpe doctor` seit E4.14a).
`alpe entwicklung aus` nimmt das zurück. `alpe doctor` zeigt deutlich, wenn der Entwicklungsstand
läuft (seit E4.14a: «Entwicklungsmodus: Oberfläche aus …»).

**Umgesetzt in E4.9** (Nachtlauf vom 02.12.2026): `alpe entwicklung ein [PFAD]` – ohne PFAD das Repository des Befehls
selbst, sonst `~/alpe` (erkannt an `core/go.mod`, `shell/shell.qml`, `Makefile`); Pfade nur aus `A–Z a–z 0–9 ._/@+-`
(kein Leerzeichen, kein Anführungszeichen, kein `%` für systemd), sonst Abbruch vor dem Bau. Bau über `make dienst
BUILD=<neuer Ordner unter ~/.local/lib/alpe>`, dann `mv` nach `~/.local/lib/alpe/alpe-dienst`; scheitert er, bleiben Dienst
und Drop-in. Drop-in `~/.config/systemd/user/alpe.service.d/entwicklung.conf` mit Kopfzeile, `[Service]` und
`Environment=ALPE_SHELL_DIR=<Repo>/shell ALPE_DIENST=<Bau>`, **seit N3** (0.8 Nr. 151 (2)) dazu eine Zeile
`Environment=ALPE_DISABLE_HOT_RELOAD=0` (Hot Reload wieder an); ein gleichnamiger fremder Drop-in (ohne die Kopfzeile)
bricht ab. Unter KDE die Nutzerkopie des Sperrpakets nur über `make sperrpaket` (Marke `alpe-sperrpaket`, dazu
`alpe-entwicklung`); eine Kopie ohne Marke (1.0) oder vom Weg ohne Paket bleibt. `daemon-reload`, kein Neustart (das macht
`alpe restart`). `aus` nimmt den eigenen Drop-in, den Bau und die eigene Nutzerkopie zurück. `make` über `ALPE_MAKE`; Test
`tests/test_alpe_befehl.py`. `tools/backend.sh` bleibt bis G1 (0.8 Nr. 156 (8)). Nach `aus` zeigt die laufende Shell bis `alpe restart`
noch auf den gelöschten Bau (`ALPE_DIENST` der Unit).

### 6.6 Angepasste Befehle

- `alpe doctor`: prüft `alpe.service`, Version Dienst = Oberfläche (beide aus demselben Paket),
  Rest wie heute; Hinweis, wenn noch `dms.service` aktiv oder `dux-shell` installiert ist. **Teil «Dienst» umgesetzt
  in E4.14a** (`doctor_dienst` in `tools/alpe`, allein als `alpe doctor dienst`): Zustand und Einschalten von
  `alpe.service`, Dienst = Oberfläche (Pfad über `alpe-dienst shell-path`, E4.2), Unit und Pakete von 1.0 (nach 7.2
  Schritt 9: Arch `dux-shell`, `dux-gop`; Fedora `dms`, `dms-cli`, `dgop` – ohne `dms-shell`, 0.8 Nr. 153; der Code fragte bis 0.2 des Nachtlaufs vom 05.12.2026 auch `dms-shell` ab; nur abgefragt, zum Entfernen
  zuerst zeigen), Shell ausserhalb der Unit am Muster `alpe-dienst … run`, Entwicklungsmodus
  aus dem Drop-in `alpe.service.d/entwicklung.conf` (E4.9), Nutzerkopie des Sperrpakets (mit oder ohne Marke, Nr. 125
  (3)); keine Prüfung mehr auf `dev.duxlabs.shell.desktop`, keine Verweise auf `backend.sh`/`install.sh`; `systemctl`,
  `pgrep`, `pacman`, `rpm` über `ALPE_*`; die Hilfe zeigt den ganzen Kopf. Test `tests/test_alpe_befehl.py`. **Seit N4**
  (0.8 Nr. 151 (4)): jeder Drop-in `alpe.service.d/*.conf`, dessen `ALPE_DIENST` nicht ausführbar ist oder dessen
  `ALPE_SHELL_DIR` keine `shell.qml` hat, wird als Fehler gemeldet (mit «alpe entwicklung ein PFAD oder alpe entwicklung
  aus»).
  **Teil «Pakete» seit E4.14b** (`doctor_pakete`, allein `alpe doctor pakete`; 0.8 Nr. 91, 99, 105, Entscheid (a) vom
  28.11.2026): kora und breeze da oder nicht (Hinweis mit Befehl zum Installieren), Herkunft – Arch über `pacman -Qm`
  (kora aus dem AUR erwartet), Fedora über `dnf repoquery --installed --qf '%{from_repo}\n'`; kora aus einem fremden
  COPR wird genannt (Nr. 99). Nur Abfragen; `dnf` über `ALPE_DNF`.
  **Go-Teil seit E4.14c** (`alpe-dienst doctor`, «Optional Features»; 0.8 Nr. 147 (5), 144, 128): `matugen --prefer` –
  ab 4.1 «Available», darunter ein Hinweis (Info, keine Warnung) «Quellwahl des Designs nicht verfügbar – matugen ab 4.1
  nötig» mit der Version, Version unlesbar ebenfalls als Hinweis (Abfrage `matugen.PreferSupport()`, dieselbe Erkennung
  wie beim Einspielen); `sound-theme-freedesktop` – je Ereignis (`audio-volume-change`, `message`,
  `message-new-instant`) die erste Datei in `XDG_DATA_DIRS` unter `sounds/freedesktop/stereo` mit `oga`, `ogg`, `wav`
  wie `AudioService.qml`; fehlt eines, Warnung mit den Ereignissen und dem Paket. Test
  `core/cmd/alpe-dienst/commands_doctor_sounds_test.go`.
- `alpe design` (E4.12b, 0.8 Nr. 91, 105): `apply` nennt danach jedes Symbolthema des Designs (`iconTheme*`), das hier
  fehlt, samt geerbten (`Inherits=`, ohne `hicolor`), mit Paketname (kora, breeze); `export` nur im Repository (mit
  `.git` oder ausdrücklichem `ALPE_DESIGN_DIR`), sonst Abbruch mit Rückgabewert 1. Test `tests/test_design.py`.
  **Seit E4.12d** (0.8 Nr. 150 (5)): `apply` bricht vor allem anderen mit Meldung und Rückgabewert 1 ab, wenn der eigene
  Prozess laut `/proc/self/cgroup` in `alpe.service` läuft (ein Teil des Pfads heisst genau so) – sonst endete ein
  Terminal aus dem Starter mit dem Anhalten der Shell, bevor das Design geschrieben und Alpe wieder gestartet wäre; mit
  `ALPE_DESIGN_NO_SERVICE` (nichts wird angehalten) kein Abbruch. Tests geben die Datei über `ALPE_PROC_CGROUP`.
- **Pfad der Oberfläche (E4.2, 0.8 Nr. 125 (1)):** `alpe-dienst doctor` und der neue Unterbefehl `alpe-dienst
  shell-path [--source]` (für `alpe start`, E4.3) lösen ihn gleich auf (`resolveShellPath`, `core/cmd/alpe-dienst/
  shellpath.go`): `-c`, `ALPE_SHELL_DIR`, Pfad der laufenden Instanz, eingebaute Oberfläche (Reihenfolge von
  `ResolveConfig`), dann die Suche im Dateisystem (`config.LocateShellConfigStage`: `~/.config/quickshell/alpe`,
  `<XDG_DATA_HOME>/alpe/shell`, `<XDG_DATA_DIRS>/alpe/shell`, Quickshell-Ordner) – die Stufen wie bisher im doctor.
  Neu: ein ungültiges `-c` oder `ALPE_SHELL_DIR` fällt nicht still auf einen anderen Baum zurück (Fehler); «Install
  Type» nach der Stufe benannt (vorher hiess `~/.local/share/alpe/shell` «System package»). Der Entwicklungsmodus
  (E4.9) läuft über `ALPE_SHELL_DIR` aus dem Drop-in, keine eigene Stufe. Go-Tests `shellpath_test.go`,
  `shellconfig_test.go`.
- `alpe update`: Paketweg (`paru -S alpe-shell` – seit Nr. 161 (15) paru oder yay – bzw. `dnf upgrade alpe-shell`) +
  `alpe einrichten`;
  im Entwicklungsmodus `git pull` + Neubau. Archiv-Weg entfällt. **Umgesetzt in E4.10** (Nachführung vom 28.11.2026
  Z. 486): ein Argument (Archiv) wird mit Rückgabewert 2 abgelehnt. Entwicklungsmodus (eigener `entwicklung.conf`):
  Repository aus dem Drop-in; aus einem Terminal in `alpe.service` Abbruch (`/proc/self/cgroup`, wie E4.12d); läuft
  `alpe.service`, wird es angehalten (Nr. 101: nie in den laufenden Baum), dann `git pull --ff-only` und Neubau über
  `alpe entwicklung ein <Repo>`, danach wieder gestartet (auch wenn `git pull` scheitert; Rückgabewert dann 1). Paket
  (Werkzeug unter `<PREFIX>/share/alpe`): Arch `paru -S alpe-shell` (ohne `paru` Hinweis), Fedora `sudo dnf upgrade
  alpe-shell`, danach `alpe einrichten` (endet es mit 1, etwa bei einem Nutzer von 1.0, meldet `update` das; seit N2
  schaltet es die Sitzung dabei nie um, ein `alpe kde aus` bleibt also bestehen); neu
  gestartet wird nichts (6.8, `alpe restart`). Weg ohne Paket (Werkzeug unter `~`) und ein Repository ohne
  Entwicklungsmodus: Abbruch mit Meldung (der Weg ohne Paket kommt nach 1.1, 0.8 Nr. 156 (8)). `git`, `paru`, `sudo` über `ALPE_GIT`, `ALPE_PARU`, `ALPE_SUDO`; Test
  `tests/test_alpe_befehl.py`. ~~**Offen (Nr. 101 im Paketweg):** `update_paket` lässt `alpe.service` laufen, während
  `paru`/`dnf` den laufenden Baum ersetzen (Hot Reload ist an) – lokaler Bericht vom 02.12.2026, «Geparkt» B1 zu E4.10.~~
  **Seit N3** (0.8 Nr. 151 (2)): `alpe.service` setzt `ALPE_DISABLE_HOT_RELOAD=1`, die laufende Shell lädt den
  ersetzten Baum also nicht nach (gilt für jede Paketaktualisierung); `update` nennt im Paketweg zuletzt «Die laufende
  Shell lädt die neue Fassung nicht von selbst – danach: alpe restart».
  **Seit E4.17:** ein Repository ohne Entwicklungsmodus wird vor dem Weg ohne Paket erkannt; der Weg ohne Paket ist danach
  jedes Werkzeug unter `~` (auch `PREFIX=$HOME`); die Meldung dazu nennt `stop`/`start` um `make install`.
- Erkennung der Shell-Aktualisierung im Dienst (`core/internal/server/sysupdate`, `shellPackageNames`): Ist der
  Besitzer der Binärdatei nicht bekannt, gilt nur `alpe-shell` als Paket der Shell, nicht mehr die Pakete von 1.0
  (Entscheid vom 28.11.2026, Nachtlauf vom 28.11., 3.1; E4.18a, Test `shell_test.go`). ~~Die Ausnahme der
  Namensprüfung für `sysupdate` bleibt bis E4.18~~ seit E4.18 gestrichen: Beispielausgaben und Parsertests mit `alpe-shell`,
  der Test der Pakete von 1.0 zwischen Marken.
- `alpe entfernen [--alles]` (E4.15a: `systemctl --user disable alpe.service` unter KDE und Hyprland – unter Hyprland
  statt `dms.service` anzuhalten –, `stop alpe.service` erst als letzter Schritt, weil Programme aus dem Starter in der
  Kontrollgruppe der Unit liegen; beides nur, wenn `LoadState` der Unit «loaded» ist – sonst die Meldung «gibt es hier
  nicht»; Rückgabewert 0; **seit E4.15c** aus `LoadState` und `ActiveState` zusammen: eine maskierte oder nicht mehr
  gefundene, aber laufende Unit wird am Schluss angehalten (ohne `disable`), ohne Antwort von `systemctl` eine eigene
  Meldung, ein scheiterndes `stop` wird gemeldet; **seit E4.15a-2** (0.8 Nr. 149 (5)) hält es unter Hyprland auch die
  Unit von 1.0 an, nur wenn sie läuft und erst am Schluss, im selben `stop` wie `alpe.service` (eine Transaktion erst ab
  systemd 262, `EnqueueUnitJobMany`; davor nacheinander, dann kann der zweite Auftrag ausbleiben, wenn die Unit mit dem
  Terminal zuerst abläuft; am PC systemd 262.2) (zwischen Marken
  «umzug-ende», seit E4.18 zwischen Marken); ohne `--ja` und mit einem Terminal an stdin fragt es vorher «Enter
  drücken, um Alpe anzuhalten»; unter KDE hält ~~weiter `kde-sitzung.sh` die Unit von 1.0 an (Reihenfolge mit
  E4.12a)~~ seit E4.12a `kde-sitzung.sh plasma-jetzt` am Schluss Alpe und die Unit von 1.0 an; ~~`kde aus` über
  `kde-sitzung.sh aus --jetzt`~~ **seit E4.12a** früh nur `kde-sitzung.sh aus` (ab der nächsten Anmeldung), am Schluss
  `kde-sitzung.sh plasma-jetzt` statt des `stop`: Alpe und die Unit von 1.0 anhalten, erst danach plasmashell starten,
  in einer kurzlebigen Unit über `systemd-run` (überlebt das Ende des Terminals aus dem Starter; nie beide Oberflächen
  zugleich; bricht ab, solange plasmashell maskiert ist); `lockscreen.sh use kde` wie bisher; Test
  `tests/test_entfernen.py`): `alpe.service` aus, `kde aus`, Sicherungen zurück wie heute; **seit N4** (0.8 Nr. 151 (4))
  entfernt es `alpe.service.d/entwicklung.conf`, wenn sie die Kopfzeile von `alpe entwicklung ein` trägt (sonst bleibt
  sie und wird genannt), danach `daemon-reload` – auch ohne `--alles`, weil `~/.local/lib/alpe` immer geht; mit
  `--alles` zusätzlich `~/.config/alpe`, `~/.local/state/alpe`, `~/.cache/alpe`,
  `~/.config/hypr/alpe/`, Paket `alpe-shell` und gemerkte Pakete (zuerst `pacman -Rs --print`). **Seit E4.15b**
  (Nachtlauf vom 28.11.2026, 3.4: Paketentfernung wird nur angezeigt): `alpe entfernen --alles` zeigt die gemerkten
  Pakete mit `pacman -Rs --print` und nennt den Befehl `sudo pacman -Rns …`, führt ihn aber nie aus (auch nicht mit
  `--ja`); unter Fedora wie bisher nur der Hinweis auf `dnf remove`. ~~Das Paket `alpe-shell` zeigt es heute nicht (nur
  die Merkliste von `get.sh`).~~ **Seit E4.15c** (0.8 Nr. 57, 149 (7); Entscheid (a) zu 3.1 vom 28.11.2026): das Paket
  `alpe-shell` steht zuerst in der Anzeige, auch ohne Merkliste; `--alles` lässt alle Sicherungen stehen und nennt sie
  (`design-sicherung/`, `umzug-1.1/`, `plugins.beiseite/`, `layout.vorher*.json` und die Namensmuster aus 7.4 Schritt 6),
  spielt `fastfetch/config.json*.vor-alpe` zurück, statt den Ordner samt Sicherung zu löschen (~~noch nicht, wenn die
  älteste `design-sicherung` `programme/kitty` bzw. `programme/fastfetch` hat – dann ersetzt sie den Ordner samt den
  Sicherungen darin, bis E4.8a-2~~ **seit E4.8a-2** (0.8 Nr. 149 (6)): `programme/<app>` kommt zurück, ohne Sicherungen
  im Ordner zu löschen oder zu überschreiben; `fastfetch/config.json*.vor-alpe` nur, solange `fastfetch/alpe-logo.txt`
  da ist – ein zweiter Lauf lässt spätere Änderungen stehen –, und dann vor `programme/fastfetch` der Sicherung, die
  schon die Fassung von Alpe hält; **seit E4.8a-3** (0.8 Nr. 150 (6)): gibt es bei `alpe-logo.txt` keine Sicherung
  von `fastfetch.py` – auch keine mit Zeitstempel, `config.json*.vor-alpe-*` –, hatte fastfetch vor Alpe keine
  Einstellung: `programme/fastfetch` wird übergangen, die `config.jsonc` von Alpe entfernt und der Ordner, wenn er danach
  leer ist; eigene Dateien darin bleiben), und nimmt
  `~/.config/hypr/alpe/` nur weg, wenn keine eigene Hyprland-Datei (ausser Sicherungen, auch durch Verweise hindurch) es
  mehr einbindet (`require("alpe.…")` in einer `hyprland.lua`, wie sie der Dienst früher mit `setup` schrieb – den Befehl
  gibt es seit C4 nicht mehr, und in 1.1 legt kein Code `.alpe-backups/*/hyprland.lua` an (gefolgert) –, sonst fände
  Hyprland die Teile nicht) –
  **so entschieden** (0.8 Nr. 150 (1); **seit E4.8a-3** nennt das Skript, wenn der Ordner bleibt, die älteste Sicherung
  der `hyprland.lua` unter `~/.config/hypr/.alpe-backups/<Zeitstempel>/` samt dem Befehl `cp … ~/.config/hypr/hyprland.lua`
  zum Zurückspielen von Hand, ohne sie selbst zurückzuspielen; ohne Sicherung den Hinweis, die Einbindung von Hand zu
  entfernen). Ohne `--alles` wie mit: das
  `hyprland-session.target` des Dienstes (eine der Fassungen aus `hyprland_session_target.go`) und der leere `.wants`-Ordner
  gehen, wenn ausser `alpe.service` nichts die Unit will und Hyprland ein eigenes Ziel mitliefert oder keine eigene
  Hyprland-Datei sie mehr startet; eine andere Fassung, weitere Units in `.wants` oder ein Start in der eigenen
  Konfiguration (ohne mitgeliefertes Ziel) lassen sie stehen und werden genannt; Zeilen mit `dms run` nennt das
  Skript nach dem Muster von `bootstrap.sh` (rekursiv unter `~/.config/hypr`, mit Optionen, auch Lua, ohne Sicherungen und
  Kommentare); die Hilfe bei unbekannter Option ist der ganze Kopf. Test `tests/test_entfernen.py`.
- `alpe backup`: Pfadliste auf die neuen Namen. **Seit E4.16** (Auftrag vom 02.12.2026, 1.3): dazu
  `~/.config/hypr/alpe`, `~/.config/systemd/user/alpe.service.d` und `~/.local/state/alpe/session.json`; die Orte von 1.0
  (`dms/settings.json`, `hypr/dms`, `dms.service.d`, `DankMaterialShell/session.json`) bleiben bis Umzug-Ende. Die
  Sicherungsordner unter `~/.config/alpe` (`design-sicherung/`, `umzug-1.1/`, `plugins.beiseite/`) kommen nicht ins
  Archiv (`tar --anchored --exclude`) und werden genannt. Test `tests/test_alpe_befehl.py`. **Seit N1** (0.8 Nr. 151
  (3)): auch `alpe.service.d/entwicklung.conf` nicht (Entwicklungsmodus dieses Rechners, wird genannt) und
  `layout.vorher*.json` nirgends.
- `alpe restore ARCHIV` (E4.8d, 0.8 Nr. 57): entpackt nie über die Sicherungen unter `~/.config/alpe`
  (`design-sicherung/`, `umzug-1.1/`) und legt dort auch nichts neu an (`tar --no-anchored --exclude`, auch bei «./» im
  Namen); die ausgelassenen Pfade nennt es vor der Rückfrage unter «Bleibt unberührt». Test `tests/test_alpe_befehl.py`.
  **Seit E4.8d-2** (0.8 Nr. 149 (3)): dazu `plugins.beiseite/` und überall die Namensmuster aus 7.4 Schritt 6
  (`.alpe-backups`, `.dms-backups`, `*.vor-alpe`, `*.vor-alpe-*` – umfasst `*.vor-alpe-1.1` und die Sicherungen von
  `fastfetch.py` mit Zeitstempel –, `*.vor-umzug`, `*.bak`, `*.dms-backup`, `*.alpe-backup`): trägt ein Pfadteil einen
  solchen Namen, bleibt der ganze Eintrag aus (wie `tar --exclude`, das führende Ordner trifft; im Test mit echtem `tar`
  geprüft). **Seit N1** (0.8 Nr. 151 (3)): dazu `alpe.service.d/entwicklung.conf` und `layout.vorher*.json` – `restore`
  entpackt nie darüber und legt sie nicht neu an (ein Archiv von vor N1 kann den Drop-in enthalten); nach dem Entpacken
  ruft es `systemctl --user daemon-reload`, damit systemd zurückgespielte Drop-ins liest.
- `alpe log`: `journalctl --user -u alpe.service`.
- `alpe test`: nur im Repository; im Paket (kein `tools/test.sh` neben dem Befehl) Meldung «nur im
  Repository» und Rückgabewert 1 (0.8 Nr. 125 (2); E4.4, Test `tests/test_alpe_befehl.py`).
- `alpe restart` (Entscheid vom 28.11.2026; E4.1b): liest `ActiveState` von `alpe.service`. Ist er nicht «active»
  und läuft `dms.service`, Abbruch mit «Alpe 1.0 läuft noch, zuerst alpe umzug» und Rückgabewert 1 – ein Start
  beendete über `Conflicts=dms.service` die 1.0-Shell, und `alpe start` endet ohne Umzug mit 78 (E4.3). Sonst
  `systemctl --user restart alpe.service`, wenn der Zustand nicht «inactive» ist (auch «failed», «activating»); bei
  «inactive» oder ohne Antwort `alpe-dienst restart` für die eigene Instanz (6.8). Test `tests/test_alpe_befehl.py`.
  ~~Die Marken «umzug-ende», die der Entscheid nennt, fehlen um den Abbruch~~ **Seit E4.18** steht der Abbruch zwischen
  Marken «umzug-ende»; die Ausnahme `tools/*` mit Frist E4 ist gestrichen (0.8 Nr. 148 (2), Auftrag vom 02.12.2026, 1.4).
- **`alpe start [ARGS]`** (neu): fehlt `~/.config/alpe/settings.json` und gibt es
  `~/.config/dms/settings.json`, zuerst `alpe umzug --nur-dateien`; danach
  `exec alpe-dienst -c <Oberfläche> run ARGS`. Oberfläche = `/usr/share/alpe/shell`, im
  Entwicklungsmodus der Repo-Baum. Einziger Startweg: `ExecStart` von `alpe.service`, unter KWin
  und Hyprland gleich (0.6 Nr. 1; Ausnahme nach Nr. 154 (8): nach dem Umzug von einer 1.0 ohne systemd die Startzeile
  `alpe start` in `hyprland.lua`). **Umgesetzt in E4.3** (Einzelheiten 6.1, «Seit E4.3»): der Umzug ist
  `tools/umzug.py --nur-dateien` neben dem Befehl (F1); fehlt er oder scheitert er, Rückgabewert 78; ohne Oberfläche
  (`alpe-dienst shell-path`, E4.2) oder Dienst Rückgabewert 1.
- `alpe doctor` erinnert an `alpe umzug aufraeumen`, solange die alten DMS-Ordner liegen.

### 6.7 Sperrbildschirm: nutzerspezifische Dateien (wird vor E1 vorgelegt)

Heute kopiert `lockscreen.sh` das Design nach `~/.local/share/plasma/shells/org.alpe.desktop` und
schreibt dort das erzeugte `layout.js` und die Bilder hinein. Ein Paket unter
`/usr/share/plasma/shells/` ist schreibgeschützt. Entscheidungsvorlage (Varianten: Greeter liest
aus `~/.config/alpe`, oder bewusst erzeugte Nutzerkopie) mit Folgen für Umzug,
`design apply/export` und `alpe entfernen` folgt vor E1.

**Vorgelegt am 22.11.2026, nicht entschieden: `docs/plan/sperrbildschirm-dateien.md`.** Berichtigung
zum Absatz oben: Bilder schreibt `lockscreen.sh` nicht ins Paket (das Layout nennt sie mit
absolutem Pfad); nutzerspezifisch ist dort allein `layout.js`, und nur mit einer eigenen
`~/.config/alpe/hyprlock.conf`. **Entschieden (22.11.2026):** Frage 4 – die Version in
`metadata.json` des Sperrpakets wird beim Paketbau aus derselben Quelle wie `Brand.version`
gesetzt, umgesetzt mit E1; Frage 3 – neutrale `layout.js` und Prüfung des ganzen Repos sind
erledigt (`56fcedd`, `016d986`). **Vollständig entschieden am 23.11.2026 (0.8 Nr. 86): Frage 1
Variante A** (Systempaket unverändert, Eigenes in `kscreenlockerrc`, nichts mehr unter
`~/.local/share/plasma/shells`); **Frage 2:** eine vorhandene eigene `hyprlock.conf` wird einmal
übernommen, Umsetzung in F1. Aufteilung: Zusammenbau des Pakets und Version in E1,
`lockscreen.sh`/`AlpeLockTab.qml`/`entfernen` in E4, Übernahme im Umzug in F1 (7.2 Nr. 5).
**Umgesetzt in E4.11 (Nachtlauf vom 02.12.2026):** `lockscreen.sh install` kopiert nichts mehr ins Home und baut keine
`layout.js` mehr; es sucht das Sperrpaket wie Plasma (`~/.local/share`, dann `XDG_DATA_DIRS`), bricht ohne es ab (ebenso
`use alpe`) und schaltet nach der Probe ein. Eine Nutzerkopie unter `~/.local/share/plasma/shells` wird genannt (mit der
Marke von `make sperrpaket` als Weg ohne Paket oder Entwicklung, ohne als Kopie aus 1.0), nie angelegt, geändert oder
gelöscht; eine eigene `~/.config/alpe/hyprlock.conf` wird nur genannt, solange `Layout` leer ist (Übernahme F1).
Vorlage ist immer `lockscreen/hyprlock.conf` des Baums; `make install` legt unter `/usr/share/alpe/lockscreen/` nur sie
ab (Frage 3 vom 27.11.2026, Option (a)). Die Einstellungsseiten erkennen das Paket ebenso unter `XDG_DATA_HOME` und
jedem Eintrag von `XDG_DATA_DIRS` (`AlpeLockTab.qml`; seit Nachbesserung 1 erst zusammengesetzt, dann getrennt) und
nehmen `hyprlock2qml.py` aus dem Baum neben der Oberfläche (`AlpeLockDesignTab.qml`: `Quickshell.shellDir + "/../tools"`
statt `~/alpe/tools`). **Folge bis F1/F2** (für `install.sh` erledigt mit F1.12, es ruft `lockscreen.sh` nicht mehr;
`get.sh` ruft `bootstrap.sh` seit F2.1 nicht mehr): `install.sh` (Weg von 1.0, `set -euo pipefail`) rief unter KDE
`lockscreen.sh install`; ohne Paket und ohne Nutzerkopie endet das jetzt mit 1, und `install.sh` bricht nach den
Plugins ab (Name, Titelleisten, Befehl `alpe` und Neustart entfallen) – ebenso über `alpe update` (bis E4.10) und
`get.sh` → `bootstrap.sh` auf einem frischen CachyOS mit KDE (bis F2); mit einer Kopie aus 1.0 läuft es durch. Tests
`tests/test_lockscreen.py` (auch die Erkennung der Einstellungsseite), `tests/test_makefile.py`.

### 6.8 `alpe-dienst` startet nie eine systemd-Unit (D1)

Heute leitet der Dienst `dms restart` über den Haken `TryManagedRestart` (`core/cmd/dms/shellapp.go:34`
→ `systemd_restart.go`) an systemd weiter: Ist `dms.service` aktiv, ruft er
`systemctl --user restart dms.service` auf; sonst unter Umständen `systemctl --user start dms.service`
(`trySystemdStart`). Ausgelöst wird das durch `dms restart`: Energiemenü «Neu starten»
(`SessionService.qml:692`), Neustart nach Systemaktualisierung (`SystemUpdateService.qml:436`),
Prozessliste (`ProcessActions.qml:240`), `dms update` (`commands_features.go:117`). Ein von Hand oder in
einem Test gestarteter Dienst kann so die Unit des laufenden Systems neu starten.

Ab D1:
- `alpe-dienst` ruft nie `systemctl start/stop/restart` auf und nutzt keinen Haken, der das tut
  (`TryManagedRestart` entfällt, ebenso `trySystemdStart`; `runSystemctl` bleibt nur für lesende
  Abfragen in `doctor`). `alpe-dienst systemd enable/disable` setzt bzw. entfernt nur die
  Wants-Verknüpfung (Datei, `daemon-reload`); die Option `--now` (startet/stoppt die Unit) entfällt.
  Der Deployer in `internal/config` (`startInLiveSession`) hat keinen Aufrufer; bleibt er nach
  E4/F2, verliert er den `start`-Aufruf ebenfalls.
- `alpe-dienst restart` startet nur die eigene Instanz neu (wie der Weg ohne systemd heute). Läuft der
  Dienst unter systemd (`INVOCATION_ID`/`NOTIFY_SOCKET` gesetzt), meldet `alpe-dienst restart`, dass die
  Unit über `alpe restart` neu zu starten ist, und ändert nichts. Läuft er nicht unter systemd, meldet er
  das beim Start einmal im Log und läuft normal weiter.
- Den bewussten Neustart der Unit übernimmt allein die CLI `alpe restart` (Benutzerhandlung). Die
  Aufrufer in der Oberfläche (Energiemenü, Aktualisierung, Prozessliste) rufen künftig `alpe restart`
  statt `dms restart` auf.
- Test (`core/cmd/alpe-dienst/…_test.go`): `runSystemctl` wird durch eine Attrappe ersetzt, die jeden
  Aufruf protokolliert; `restart` mit und ohne systemd-Umgebung darf kein `start`, `stop` oder
  `restart` erzeugen; ohne systemd erscheint die Log-Meldung und der Dienst läuft weiter. Zusätzlich
  meldet die Ladeprüfung jeden abgefangenen `start`/`stop`/`restart` in `stubs.log`.

---

## 7. Umzug 1.0 → 1.1 (`tools/umzug.py`, Befehl `alpe umzug`)

### 7.1 Wie der Umzug ausgelöst wird

Seit 0.8 Nr. 157 (6): ein Umzug steht nur bei «Alpe 1.0» an (Spuren von DMS und ein Merkmal von 1.0); bei «DMS erkannt» nur mit
`alpe umzug --von-dms` – 7.11.

Auf 1.0 heisst «aktualisieren»: `alpe update` = `git pull` in `~/alpe` + `bash install.sh`.
Darum bleibt in 1.1 ein **schlankes `install.sh` als Übergang** (F1.12): Es fragt `alpe umzug --offen` (nur lesend),
ob ein voller Umzug ansteht – Alpe 1.0 ist eingerichtet, wie der Umzug es erkennt (Einstellungen von 1.0, eine
eingeschaltete Unit oder Drop-ins von `dms.service`), oder die jüngste Generation ist weder fertig noch zurückgenommen.
Dann übernimmt `alpe update --ohne-pull` aus dem frisch gezogenen Repository: das Paket – an einem Terminal nach
Rückfrage über die Befehle aus `alpe umzug --paket` (Arch `paru -S alpe-shell`, Fedora `sudo dnf copr enable …` und
`sudo dnf install alpe-shell`), ohne Terminal nur gezeigt –, dann `tools/umzug.py` (ohne Paket Halt bei Schritt 3,
«wartet auf Paket», fortsetzbar). Damit klappt Abnahme 4 («Mac: `alpe update` ohne Handarbeit»; sudo-Passwort für die
Paketinstallation ausgenommen). Ohne anstehenden Umzug sagt `install.sh` nur, dass es durch Paket + `alpe einrichten`
ersetzt ist, mit dem Befehl des Systems, und ändert nichts. `install.sh --check` zeigt den Probelauf des Umzugs.
Ruft `bootstrap.sh` von 1.0 es auf (`ALPE_NO_RESTART=1`), endet es **immer** nur mit dem Hinweis (Paket und
`alpe einrichten` bzw. `alpe entwicklung ein`) und 1 – auch ohne anstehenden Umzug (0.8 Nr. 155 (2); vorher nur bei
anstehendem Umzug, CD1 zu F1.12): `bootstrap.sh` stellte danach den Start auf den Shell-Code im Repository um und drehte
Teile des Umzugs zurück; unter 1.1 richtet es in keinem Weg etwas Richtiges ein (`bootstrap.sh` selbst gehört zu F2).
**Nach einem Rückweg (0.8 Nr. 155 (1)):** Ist die jüngste Generation zurückgenommen und 1.0 wieder erkannt, steht der
Umzug zwar an, aber der Übergang (`install.sh`, `alpe update` im Repository von 1.0) fragt am Terminal vor dem Umzug,
ob erneut umgezogen werden soll; ohne Terminal nur der Hinweis, nichts wird geändert. `alpe doctor` und
`alpe umzug --offen` nennen diesen Stand «umgezogen und zurückgenommen», nicht «noch nicht umgezogen».
Was `install.sh` von 1.0 selbst tat (Plugins kopieren, Sperrpaket über `lockscreen.sh install`, Drop-ins, Desktop-Datei,
`~/.local/bin/alpe` samt `alpe.vorher`), tut es nicht mehr – damit entfallen der Abbruch unter KDE ohne Sperrpaket und das
Überschreiben von `alpe.vorher` (0.8 Nr. 149 (9), 151 (7)). `alpe update` von 1.1 im Repository von 1.0 (kein
Entwicklungsmodus, ein Umzug steht an) macht dasselbe nach `git pull --ff-only`; steht keiner an, bleibt es bei «nicht
im Entwicklungsmodus».

**Wer den Umzug auslöst (0.8 Nr. 152 (2)):** Den vollen Umzug lösen nur `alpe umzug` von Hand, der Übergang
über `install.sh` und `alpe update` im Repository von 1.0 aus. `get.sh` hält bei erkanntem Alpe 1.0 vor dem Paket an
(6.4, Nachtrag PA3; Frage B7 entschieden, Weg (b), 0.8 Nr. 156 (1)) und nennt mit `~/alpe` als Repository
`alpe update` dort, sonst den Paketbefehl des Systems und danach `alpe umzug --check`; es ruft `alpe umzug` nie selbst
auf. `alpe start` ruft nur `alpe umzug --nur-dateien`
(«Sicherheitsnetz» in 7.2); `alpe einrichten`, `alpe kde ein` und `alpe doctor` nennen den Befehl `alpe umzug`,
rufen ihn aber nicht auf (F1.12: über `alpe umzug --offen`; `alpe doctor` nennt dazu eine nur eingeschaltete Unit von
1.0, unter Hyprland gewollt von `hyprland-session.target`). **`make install` mit `PREFIX` im Home (0.8 Nr. 152 (14)):**
bricht vor jeder Datei ab, wenn `PREFIX/bin/alpe` nicht der Verweis `../share/alpe/tools/alpe` von `make install` ist
(etwa der Verweis von 1.0 ins Repository); `ALT_ALPE=ueberschreiben` nur auf der Befehlszeile ersetzt es.

### 7.2 Ablauf (idempotent, jeder Schritt protokolliert in `~/.config/alpe/umzug-1.1/protokoll.json`)

1. **Prüfen** (`--check` zeigt nur): 1.0 erkannt (seit Nr. 157 (6): Spuren von DMS und ein Merkmal von 1.0, sonst «DMS
   erkannt» – 7.11)? Sitzung KDE/Hyprland? Paket `alpe-shell`
   installierbar? Freier Platz? Alles Folgende wird zuerst als Liste gezeigt. **XDG-Ordner ausserhalb von HOME
   (0.8 Nr. 155 (7)):** Liegt `XDG_CONFIG_HOME`, `XDG_STATE_HOME`, `XDG_CACHE_HOME` oder `XDG_DATA_HOME` ausserhalb von
   HOME, hält der volle Umzug hier an (nichts wird geändert) und sagt, dass dieser Aufbau von Hand umzuziehen ist;
   `--check` zeigt dasselbe. `--nur-dateien` bleibt, wie es ist (umgesetzt mit 0.2 des Nachtlaufs vom 07.12.2026, `23a00cd`) – ausser bei einem
   Basisordner in einer Sicherung (Nachtrag an Nr. 154 (1) und 155 (7); A1 `bf93063`, A1b `3179268`). Seit A1b meldet
   `alpe umzug --auskunft xdg` auch diesen Fall, sodass `alpe update` (auch über `install.sh`) vor dem Paket anhält und
   `alpe doctor` den Halt statt «alpe umzug» nennt – wie seit K1 zu 0.2 für XDG-Ordner ausserhalb von HOME. Unter
   Hyprland hält Schritt 1 auch an, wenn `~/.config/hypr` ein Verweis ist (System aus Schritt 1 einer laufenden
   Generation, sonst die Sitzung; kein Halt nur bei Schritt 7 «fertig» oder einem Plan für ein anderes System; 0.8
   Nr. 160 (7), 7.4) – diesen Fall meldete `alpe umzug --auskunft xdg` nicht, und `alpe update` hielt darum bis
   `6c148bd` nicht vor dem Paket an, erst der Umzug in Schritt 1 (geparkt im Nachtlauf vom 12.12.2026 als Frage Q3;
   entschieden in Nr. 161 (3)).
   **Umgesetzt im Nachtlauf vom 13.12.2026, Teil 3.3 (`6c148bd`):** `alpe umzug --auskunft verweise` nennt jeden
   Verweis-Halt (`umzug-1.1` als Verweis, unter Hyprland die Liste aus Nr. 161 (2) mit dem System aus Schritt 1, ein
   Lesefehler davor); `alpe update` und damit `install.sh` halten vor der Paket-Rückfrage an (Rückgabewert 4, nichts
   geändert; auch bei einem Lesefehler, bei dem der Umzug selbst mit 1 endet – geparkt als Frage B-3 im lokalen
   Bericht vom 13.12.2026), `alpe doctor` nennt den Halt statt «alpe umzug».
2. **Sichern** nach `~/.config/alpe/umzug-1.1/sicherung.tar.gz`: `~/.config/dms`,
   `~/.local/state/dms` (+ Symlink), `~/.cache/dms/{clipboard,notification_history.json}`,
   `~/.config/alpe`, `~/.config/systemd/user/dms.service.d`, `kglobalshortcutsrc`,
   `kwinrc`, `kwinrulesrc`, `kscreenlockerrc`, `plasmashellrc`, `~/.config/hypr` (ohne Bilder),
   `~/.config/kitty`, `~/.local/share/plasma/shells/org.alpe.desktop`,
   `~/.local/share/applications/dev.duxlabs.shell.desktop`, `~/.local/bin/alpe` (Link),
   `~/.local/lib/alpe`. **Verweise (0.8 Nr. 153 (5)):** Ist eine Konfigurationsdatei ein Verweis, kommt neben dem
   Verweis auch der Inhalt seines Ziels unter eigenem Präfix ins Archiv, ausser das Ziel liegt in einer Sicherung. Ist
   ein Ordner ein Verweis, nennt ihn Schritt 1; ein Schritt, der durch ihn schreiben müsste, hält fortsetzbar an
   (Status `wartet`, die Meldung nennt den Ordner und den Ausweg, den Verweis aufzulösen) – ausser `~/.config/hypr` unter
   Hyprland: dort hält schon Schritt 1 an (0.8 Nr. 160 (7), 7.4). Liegt `umzug-1.1` selbst hinter
   einem Ordner-Verweis (etwa `~/.config/alpe` von einem Dotfiles-Werkzeug), schreibt der Umzug gar nichts – auch kein
   Protokoll, der Status `wartet` steht dann nicht darin – und endet mit 4; der Probelauf zeigt das, `--zurueck` hält
   ebenso an. `--nur-dateien` endet dann mit 0, wenn `settings.json` da ist oder Nr. 153 (8) gilt, sonst mit 1 – Alpe 1.1
   startet dann nicht (`alpe start` 78), bis der Verweis aufgelöst ist (Prüfer zu 0.1 im Nachtlauf vom 05.12.2026, Frage
   2). **Als Verweis zählt (0.8 Nr. 154 (1))** jeder Ordner zwischen HOME und dem Ziel, ausser den Basisordnern
   `~/.config`, `~/.local`, `~/.local/share`, `~/.local/state` und `~/.cache` bzw. dem, was `XDG_CONFIG_HOME`,
   `XDG_DATA_HOME`, `XDG_STATE_HOME` und `XDG_CACHE_HOME` stattdessen nennen. Ein Basisordner als Verweis wird in Schritt 1
   genannt und hält nichts an (umgesetzt in 0.2a des Nachtlaufs vom 06.12.2026).
   **Rechte (0.8 Nr. 153 (6)):**
   Archiv und Protokoll 0600, die Ordner unter `umzug-1.1` 0700, auch bei weiter Umask.
3. **Paket** (berichtigt nach 0.8 Nr. 152 (11); Stück F1.2b): Der Umzug installiert nichts. Er zeigt
   den Befehl (Arch: `paru -S alpe-shell`; Fedora: COPR einschalten und `sudo dnf install alpe-shell`)
   und prüft danach, ob `/usr/lib/systemd/user/alpe.service` und `/usr/bin/alpe` da sind; sonst hält er
   bei diesem Schritt an – im Protokoll Status `wartet`, angezeigt «wartet auf Paket», Rückgabewert 4 –, und
   kein späterer Schritt läuft (auch Schritt 4 nicht); ein späteres `alpe umzug` setzt dort fort. Nur `alpe update` im Repository von 1.0 führt den Befehl nach
   Rückfrage selbst aus (sudo-Passwort von Hand, Abnahme 4). `alpe-shell` teilt nach
   der Umbenennung keine Datei mit `dux-shell`, beide Pakete stehen also für die Dauer des Umzugs
   nebeneinander. Damit bleibt der Rückweg bis Schritt 9 offen. (Deshalb **kein** `conflicts` im
   Paket, siehe 6.2.)
4. **Dateien**: `~/.config/dms/*` → `~/.config/alpe/` kopieren (nie überschreiben; Kollisionen
   ins Protokoll, Alpe-Datei gewinnt, DMS-Datei bleibt in der Sicherung). Ausnahme
   `plugins/alpe*` (kommen jetzt aus `/usr/share/alpe/plugins`; eine Nutzerkopie würde das Paket
   verdecken). **Allgemein (0.8 Nr. 32):** Kopien von Plugins, deren ID Alpe selbst mitliefert,
   werden weder übernommen noch gelöscht, sondern – auch wenn sie schon in `~/.config/alpe/plugins`
   liegen – nach `~/.config/alpe/plugins.beiseite/<Zeitpunkt>/` gelegt und protokolliert; der
   Rückweg holt sie zurück. *(Umgesetzt in F1.3b nur für Kopien unter `~/.config/alpe/plugins`.)* Kopien
   mitgelieferter Plugins unter `~/.config/dms/plugins` bleiben dort liegen; ihre IDs stehen im Protokoll, für
   `alpe umzug aufraeumen` (F1.10; 0.8 Nr. 153 (7)).
   **Fremde Plugins und `.repos` bleiben unberührt** in `~/.config/dms/plugins`
   (weder kopiert noch verschoben); `alpe doctor` nennt sie, damit man sie bei Bedarf selbst
   nach `~/.config/alpe/plugins` holt. Auch `alpe entfernen --alles` lässt sie stehen.
   **Angepasste Fassungen (0.8 Nr. 69):** Liegt ein fremdes Plugin schon unter
   `~/.config/alpe/plugins` (nach `docs/plugins-anpassen.md` angepasst), bleibt es, wie es ist –
   der Umzug kopiert nie eine unangepasste Fassung aus `~/.config/dms/plugins` darüber, auch nicht
   einzelne Dateien. **Meldung:** Für jedes Plugin unter `~/.config/dms/plugins`, das Alpe nicht
   selbst mitliefert und zu dem es unter `~/.config/alpe/plugins` keine Fassung gibt, und für jede
   Fassung dort, die noch alte Namen trägt (`Dank*`-Typen, `qs.DCommon`, `qs.Modules.DDash`,
   Aufruf von `dms`, `requires_dms`), nennt der Umzug am Ende ID, Ordner und Grund: «lädt unter
   1.1 nicht ohne Anpassung», mit Verweis auf die Anleitung – **nach 0.8 Nr. 154 (3)** einmal je Lauf, nicht je
   Plugin (seit F1.13a in Punkt 2 von «Nächste Handgriffe», Schritt 4 sagt «Anleitung unten»; endet der Lauf ohne
   Handgriffe, steht sie am Ende – CE1; unter Schritt 4 selbst nur bei `--nur-dateien`; jede Plugin-ID einmal je Liste,
   zwei Ordner derselben ID in einer Zeile – 1.5 e), mit dem lokalen Pfad der Doku im Paket (`docs/plugins-anpassen.md` kommt über Makefile, PKGBUILD und Spec als
   Doku mit) und der Adresse auf den Tag der Fassung. `plugin_settings.json` zieht mit den
   übrigen Dateien um; ein dort eingeschaltetes, aber nicht ladbares Plugin steht in der Meldung.
   Test in F1 mit beiden Fällen (angepasste Fassung bleibt bytegleich; unangepasstes wird gemeldet).
   `~/.local/state/dms/*` → `~/.local/state/alpe/`. Aus `~/.cache/dms` nur Zwischenablage und
   Mitteilungsverlauf. **Alte Ordner bleiben unangetastet** (Rückweg); weg mit
   `alpe umzug aufraeumen` oder `alpe entfernen --alles` (0.4 Nr. 11).
   Schlüssel/Werte in `settings.json` benennt die Shell selbst beim ersten Start um
   (`SettingsData`-Migration, legt `settings.v<alt>.json` an) – eine Stelle, auch für Leute,
   die alte Sicherungen zurückspielen.
   **WirePlumber (0.8 Nr. 73):** `~/.config/wireplumber/wireplumber.conf.d/51-dms-audio-aliases.conf`
   wird in `51-alpe-audio-aliases.conf` **umbenannt** (nicht kopiert; Inhalt unverändert, Eintrag
   im Protokoll). Liegt der neue Name schon vor, bleibt er, und die alte Datei geht in die
   Sicherung und wird entfernt – **es liegen nie beide im Ordner**, weil WirePlumber jede Datei dort
   liest. Mit F1 schreibt und löscht `AudioService` nur noch den neuen Namen (bis dahin den alten,
   Ausnahmeliste 2.3.3); der Eintrag der Ausnahmeliste fällt im selben Commit weg. Test in F1:
   nur alte Datei, nur neue Datei, beide, keine; danach jeweils höchstens eine, und der Rückweg
   stellt den alten Namen wieder her. WirePlumber wird vom Umzug nicht neu gestartet (6.8).
   **Umgesetzt in F1.4** (Nachtlauf vom 05.12.2026): im vollen Schritt 4; **seit 0.8 Nr. 154 (2)** benennt auch
   `--nur-dateien` im Fall «nur alt» um und vermerkt es im Protokoll, der Rückweg nach `--nur-dateien` benennt zurück
   (erweitert Nr. 152 (8); damit liegen im Fall «nur alt» auch zwischen dem ersten Start von 1.1 und dem vollen Umzug
   nicht beide da – schreibt eine danach wieder laufende 1.0 den alten Namen neu, macht der volle Umzug daraus den Fall
   «beide»);
   erst geplant ins Protokoll, dann `os.rename` im selben Ordner. Im Fall «beide» wird die alte erst entfernt, wenn sie mit
   gleichem Inhalt im Archiv liegt (sonst vorher als `51-dms-audio-aliases.conf.vor-umzug` daneben gesichert). Der Rückweg
   gibt im Fall «beide» die neue vorher als `51-alpe-audio-aliases.conf.vor-umzug` in eine Sicherung (bleibt, 7.7).
   Schreibt die noch laufende Shell von 1.0 nach dem Umzug den alten Namen neu, liegen beide da; der Rückweg benennt dann
   nichts um und nennt beide. Die Zeit von `wireplumber.conf.d` setzt der Rückweg nicht zurück (ausserhalb von `…/alpe`,
   Nr. 153 (9)).
5. **Sperrbildschirm (KDE), Standbild (beide Systeme)** (berichtigt nach 0.8 Nr. 152 (9), (13); Stück F1.5): Eine Nutzerkopie
   `~/.local/share/plasma/shells/org.alpe.desktop` **ohne Marke** (Kopie aus 1.0; sie würde das Paket
   verdecken) kommt ins Archiv `sicherung.tar.gz` (Schritt 2) und wird danach entfernt; eine Kopie
   **mit** Marke `alpe-sperrpaket` bleibt. Dann `lockscreen.sh install` – Probe mit dem Systempaket,
   `ShellPackage` nur bei Erfolg. Layout in `kscreenlockerrc` bleibt. **Standbild (Nr. 106 (iii)), auf
   beiden Systemen:** Liegt im Ordner des eingespielten Designs (`<XDG_DATA_HOME>/alpe/design/`) das
   Video des Designs ohne sein Standbild, kopiert der Umzug nur das `.jpg` aus dem Paket daneben; er ruft
   `alpe design apply` nicht auf.
   **Umgesetzt in F1.5** (Nachtlauf vom 05.12.2026): Die Kopie ohne Marke wird nur entfernt, wenn sie vollständig und
   unverändert im Archiv liegt (sonst hält Schritt 5 an); entfernt über einen Namen `.org.alpe.desktop.<pid>.weg` im selben
   Ordner. Zuerst (C1) die lesende Prüfung, ob die Kopie vollständig im Archiv liegt, **dann die Probe mit dem Systempaket**
   (Nachbesserung 1: `lockscreen.sh use alpe` mit leerem `XDG_DATA_HOME`, damit die Nutzerkopie das Paket nicht verdeckt, mit
   dem Protokoll der Probe im Temp-Ordner und – C1 – mit `kwriteconfig6` ohne Wirkung, die Probe schreibt also auch bei Erfolg
   nichts; sie läuft immer, auch wenn `ShellPackage` schon `org.alpe.desktop` ist, wie bei jedem Nutzer von 1.0; unsichtbar,
   bricht der Greeter ohne QML-Fehler ab, wiederholt `lockscreen.sh` sie 5 s sichtbar). Scheitert sie, hält Schritt 5
   an, bevor etwas geändert ist (Kopie bleibt, `ShellPackage` bleibt, Meldungen der Probe im Protokoll, Ausweg in der
   Meldung). Dann die Kopie entfernen, dann `lockscreen.sh install` aus dem Paket (`<PREFIX>/share/alpe/tools`), ohne
   Terminal; sein Beginn steht vorher im Protokoll; scheitert es, hält Schritt 5 an. ShellPackage und Stil von vorher stehen
   im Protokoll; der Rückweg setzt sie über `kwriteconfig6` zurück, wenn sie heute anders sind – `ShellPackage` aber nur,
   wenn das Paket noch auffindbar ist (sonst genannt; B2 zu F1.5 so entschieden, 0.8 Nr. 154 (4); B1 zu F1.5 ist seit der
   Probe vor jeder Änderung gegenstandslos) –, und spielt die Kopie aus dem Archiv zurück
   (Zeiten auch der Ordner). Ein Video zählt nur, wenn das Paket dasselbe Video (Name und Inhalt) samt Bild liefert; das
   Video von 1.0 ist bytegleich mit dem von 1.1 (gemessen im Nachtlauf vom 05.12.2026). Folgen: `lockscreen.sh install`
   selbst kann ein fremdes, in `ShellPackage` genanntes Paket unter `~/.local/share/plasma/shells` nach
   `~/.local/share/alpe/alte-shells` verschieben («repair») – im Normalweg nicht mehr, weil `ShellPackage` dann schon
   `org.alpe.desktop` ist oder erst `install` es setzt; ein fremdes Paket bleibt dann liegen und wird nur genannt –, stellt
   den Stil einmal auf «hyprlock» und legt die Marke
   `~/.local/state/alpe/lockstil-1.4.3` an, wenn sie fehlt – das nimmt der Rückweg nicht zurück (7.7).
6. **Kürzel (KDE, während KWin läuft)** – Reihenfolge ist wichtig, weil kglobalaccel eine
   Vorgabe-Taste nicht doppelt vergibt:
   (berichtigt nach 0.8 Nr. 152 (3), (4); Stück F1.6)
   a) aktuelle Tasten aller `dms-*`-Aktionen der Komponente `kwin` lesen (kglobalaccel per D-Bus,
      Ersatz: `kglobalshortcutsrc`) und ins Protokoll;
   b) **sofort** im Umzug: Skript `dms-bridge` in KWin entladen, `dms-*`-Aktionen abmelden
      (`unregister`, wie `alpe-kwin.py shortcut-remove`) – damit ist keine Vorgabe-Taste mehr von 1.0
      belegt, wenn `alpe.service` zum ersten Mal startet; `dms.service` wird dabei nicht gestoppt (nur mit
      `--jetzt`, Schritt 7). **Folge für die laufende Sitzung:** `dms-bridge` liefert der Shell von 1.0 auch Fenster und
      Arbeitsflächen – bis zum Wechsel läuft 1.0 ohne Kürzel und ohne Fensterdaten; der Umzug sagt darum am Ende
      «Rechner neu starten oder «alpe umzug --jetzt»» und unter KDE, dass die Tasten von 1.0 bis dahin nicht greifen
      (0.8 Nr. 154 (5); Auftrag vom 06.12.2026, 1.5 b). Die Shell von 1.0 lädt die Brücke bei einem Neustart ihres Monitors oder von
      `dms.service` selbst wieder und meldet `dms-*` wieder an (gefolgert aus dem KWin-Patch von 1.0) – das fängt
      die Shell von 1.1 in d ab (0.8 Nr. 153 (1));
   c) `alpe.service` startet (nach dem nächsten Neustart des Rechners, oder mit `--jetzt`; Nr. 154 (5)) → `alpe-bridge` meldet
      `alpe-*` an;
   d) **die Shell selbst** meldet beim ersten Start als `alpe.service` – nur wenn das Protokoll Schritt 6 als
      fertig führt – noch angemeldete `dms-*`-Aktionen erneut ab (0.8 Nr. 153 (1)) und setzt danach, sobald ihre
      `alpe-*`-Aktionen angemeldet sind, die gemerkten Tasten aus dem Protokoll mit `setForeignShortcutKeys` (damit bleiben
      auch eigene Änderungen, nicht nur die Vorgaben) und vermerkt das im Protokoll; eine Taste, die schon
      eine andere Aktion hält, wird nicht gesetzt, sondern genannt – **eine Taste wird nie doppelt
      vergeben**.
   e) **Befehle in Kürzeln umschreiben (0.8 Nr. 44), für jeden Nutzer, nicht nur für den
      Maintainer:** In allen Befehlskürzeln (eigene `net.local.*`-Einträge samt ihren `.desktop`-Dateien;
      `dms-cmd-*` sind in 1.0 kurzlebige KWin-Skripte, keine Kürzel – 0.8 Nr. 153 (3)) werden alte Befehle und IPC-Ziele nach
      derselben Tabelle wie in 7.4 Schritt 6 ersetzt. Der Umzug sucht nach dem Muster, nicht nach
      einer festen Liste von Kürzeln; jede Ersetzung steht im Protokoll, `--zurueck` nimmt sie zurück.
   Tasten der eigenen Programm-/Befehlskürzel (`net.local.*`) und Meta+Q/Meta+M sind nicht betroffen.
   **Umgesetzt in F1.6, Teil im Umzug** (Nachtlauf vom 05.12.2026, Schritt «Kürzel» vor «Dienste»): a) die Tasten liest
   der Umzug aus `kglobalshortcutsrc` (dem Speicher von kglobalaccel; eigene Wahl statt D-Bus – lesend, ohne laufende
   Sitzung prüfbar; die Werte nach dem Dateiformat von KConfig gelesen – erst die Maskierung der Datei, dann die Liste –,
   im Protokoll als echte Tastenfolgen, Nachbesserung 1), nur für die neun Kennungen aus `dms-bridge.js` von 1.0; eine
   andere `dms-*`-Aktion bleibt und wird genannt (F1 zu F1.6a (a), 0.8 Nr. 154 (6)); `alpe-grip-*` bleiben (1.1
   meldet dieselben an). b) `busctl --user` (über `ALPE_BUSCTL`): erst
   `unloadScript dms-bridge`, dann `unregister kwin dms-…` je Aktion; scheitert das Abmelden, hält der Schritt an
   (fortsetzbar; ein wiederholtes Abmelden ist harmlos). e) Befehle in `Exec=` der `net.local.*.desktop` nach der Tabelle
   7.4 (`befehl_neu`, gemeinsam mit F1.8), je Datei `*.vor-alpe-1.1`, wenn es sie noch nicht gibt. `kwinrc
   [Effect-better-blur-dx] WindowClasses` und die Fensterklasse (`wmclass`) von Regeln in `kwinrulesrc`:
   `dev.duxlabs.shell` → `io.github.alpe_shell.Alpe` über `kwriteconfig6`. Befehle auch mit Pfad (`/usr/bin/dms …`,
   `~/.local/bin/dms …`); eine Zeile mit `dms://` bleibt ganz. Rückweg: Befehle im aktuellen Stand zurück, WindowClasses und
   `wmclass` wie vorher (nur, wenn noch der Wert des Umzugs gilt), die gemerkten Tasten zurück in `kglobalshortcutsrc` über
   `kwriteconfig6` (nur mit der Listenmaskierung; die Dateimaskierung übernimmt `kwriteconfig6`) – kglobalaccel liest sie
   beim nächsten Start, und die Brücke von 1.0 meldet ihre Aktionen mit diesen Tasten wieder an (gefolgert). **Risiko, für
   die echten Tests (KDE-VM):** Ein laufendes kglobalaccel schreibt die Gruppe `kwin` beim nächsten eigenen Speichern aus dem
   Speicher neu (`Component::writeSettings` beginnt mit `deleteGroup`) – ohne die abgemeldeten `dms-*`. Belegt
   (`kglobalacceld.cpp`): gespeichert wird 500 ms nach jeder Änderung, beim Beenden nur, wenn noch etwas aussteht
   (`~KGlobalAccelD`). Gefolgert bleibt, ob das Zusammenführen von KConfig die von aussen geschriebenen `dms-*`-Einträge
   dabei entfernt. Der Rückweg sagt darum «jetzt den Rechner neu starten» (F2 zu F1.6a (a), 0.8 Nr. 154 (6); ob ein
   laufendes kglobalaccel den Rückweg überschreibt, steht in der Liste für die echten Tests); er hilft nur, wenn
   bis dahin nichts ein Speichern auslöst (etwa eine laufende Shell 1.1, die `alpe-*` anmeldet) – in der VM messen. Die
   Tasten schreibt der Rückweg für alle gemerkten Aktionen, sobald die Brücke entladen ist (auch für eine, die nach einem
   Abbruch abgemeldet, aber noch nicht vermerkt ist; K-a). Fensterklassen nur, falls vorhanden (auf dem PC heute keine).
   Der Teil in der Shell (d, Nr. 153 (1)) ist ein eigener Commit.
   **Umgesetzt in F1.6b, Teil in der Shell** (Nachtlauf vom 05.12.2026): `alpe-kwin.py kuerzel-uebernehmen`, von
   `KwinService.qml` einmal je Start aufgerufen, sobald die Brücke verbunden ist (ihre `alpe-*`-Aktionen also angemeldet).
   Es tut nur etwas, wenn die Shell als `alpe.service` läuft (cgroup), das Protokoll der jüngsten Generation den Schritt
   «Kürzel» als fertig führt, noch kein Vermerk der Shell darin steht und alle Zielaktionen bei kglobalaccel bekannt sind
   (`allShortcutInfos` der Komponente `kwin` liefert auch inaktive Einträge aus der Konfiguration; die Brücke meldet ihre
   Kürzel vor dem ersten Zustand an); unter der einen Sperre (`flock` auf `umzug-1.1/sperre`, nicht wartend – hält der Umzug
   sie, beim nächsten Start). Dann: noch angemeldete gemerkte Aktionen von 1.0 abmelden (`unregister`; nur die gemerkten; als
   abgemeldet gilt eine Aktion nur, wenn der Aufruf gelingt – die Antwort `b` wird nicht ausgewertet, «false» heisst, die
   Aktion ist unbekannt und hält keine Taste), die gemerkten Tasten in Qt-Tastencodes umrechnen (Grossschreibung wie
   `QChar::toUpper`), jede mit `globalShortcutsByKey` prüfen (Signatur `(ai)(i)` – `MatchType` als Struktur, 0 = Equal –,
   Rückgabe `a(ssssssaiai)`; zählt auch inaktive Einträge). Wünschen sich mehrere Ziele dieselbe Taste (in 1.0 hatten zwei
   Aktionen dieselbe), behält sie das erste in sortierter Reihenfolge, die anderen werden genannt. Frei ist eine Taste, die
   niemand hält ausser dem Ziel selbst, einer eben abgemeldeten Aktion von 1.0 oder einem anderen Ziel, das eine neue Liste
   ohne diese Taste bekommt (Tausch; der Fixpunkt ist von sich aus unabhängig von der Reihenfolge, der Code sortiert die
   Ziele zudem). Eine Taste, die eine andere Aktion hält oder deren Name unbekannt ist, wird nicht gesetzt, sondern genannt
   (**nie doppelt**); ist keine gemerkte Taste frei, bleibt die Vorgabe von 1.1 (B2 zu F1.6b, (a), 0.8 Nr. 154 (7)); eine in 1.0 leere Liste
   wird gesetzt und genannt (B1 zu F1.6b, (a); beide so entschieden, 0.8 Nr. 154 (7)). Gesetzt wird mit `setForeignShortcutKeys`, danach der Vermerk
   `schritte.kuerzel.shell` (gesetzt, genannt, abgemeldet) atomar ins Protokoll – **nur, wenn nichts an kglobalaccel
   scheiterte** (Abmelden, Prüfen, Setzen); sonst kein Vermerk, und der nächste Start wiederholt (Abmelden und Setzen sind
   wiederholbar). Abbruchstellen (Testhaken `ALPE_KWIN_ABBRUCH`, nur mit `ALPE_UMZUG_NUR_TEMP`) nach jedem Abmelden und
   Setzen, vor dem Vermerk und vor dem Umbenennen des Protokolls. Was genannt wird, steht im Journal von `alpe.service`;
   **nach 0.8 Nr. 154 (7), B4 (b)** zeigt die Shell zusätzlich einmal eine Mitteilung, nur wenn eine gemerkte Taste nicht
   gesetzt wurde – **nach 0.8 Nr. 155 (6)** mit englischem Quelltext über `I18n.tr` in `KwinService.qml` und deutscher
   Übersetzung; `alpe-kwin.py` liefert dafür nur die Zahl und die Zeilen (umgesetzt mit `c53fe79`). Sicherungen berührt der Teil in der Shell nicht (gefolgert: er schreibt nur das Protokoll
   und ruft kglobalaccel). **Rückweg (0.8 Nr. 154 (7), B3):** Die Shell vermerkt vor dem ersten Setzen, atomar und genau
   einmal (ein Wiederholen nach einem Fehler oder Abbruch behält den ersten Vermerk), den bisherigen Stand jedes
   `alpe-*`-Eintrags von `kglobalshortcutsrc`, den sie setzen will – der Zielaktionen der gemerkten Tasten, auch nicht
   vorhandener (Prüfer zu 0.1, Frage 1, A) –, im Protokoll (`schritte.kuerzel.shell_vorher`, unabhängig vom
   Abschluss-Vermerk `schritte.kuerzel.shell`). Der Rückweg des Umzugs wendet diesen Vermerk auch ohne Abschluss-Vermerk an
   und setzt die Einträge über `kwriteconfig6` auf den vermerkten Stand zurück (gab es den Eintrag nicht: `--delete`), mit
   «jetzt den Rechner neu starten» – im aktuellen Stand: nur einen Eintrag, der noch die von der Shell gesetzten Tasten
   trägt; einen danach geänderten lässt er und nennt ihn (Frage 2 des Prüfers zu 0.1, entschieden (b), 0.8 Nr. 155 (4)). Gibt es keinen Vorher-Vermerk, hat die Shell nichts gesetzt.
   (Vorher: Die gesetzten Tasten blieben bei den `alpe-*`-Einträgen; ein nicht vorhandener Eintrag greift in kglobalacceld
   keine Taste – `!_isPresent`, Quelle master –, zu erwarten waren Konflikte und doppelte Belegungen, sobald die Brücke von
   1.1 wieder läuft.)
7. **Dienste** (berichtigt nach 0.8 Nr. 152 (3), (6), (7); Stück F1.7): Der Umzug **schaltet die
   Sitzung um**: `dms.service` aus, `alpe.service` ein – `alpe.service` wird von denselben Targets
   gewollt wie bisher `dms.service`: jede Verknüpfung `<target>.wants/dms.service` unter
   `~/.config/systemd/user/` wird zu `<target>.wants/alpe.service` (PC: `graphical-session.target`,
   Mac: `hyprland-session.target`), die alte kommt ins Archiv. Units **gestartet oder gestoppt** werden
   nur mit `--jetzt`, an einem Terminal und nach Rückfrage; sonst wirkt das Umschalten ab dem nächsten
   Neustart des Rechners (seit F1.7, Nachbesserung 1; so entschieden, 0.8 Nr. 154 (5)). Dass systemd `dms.service` vor dem Start
   von `alpe.service` anhält, folgt aus `After=dms.service` (systemd.unit(5): bei Stop und Start zweier geordneter Units
   kommt der Stop zuerst), nicht aus `Conflicts=` allein; dass der Start im Dienst-Manager weiterläuft, wenn der Aufrufer
   endet, ist gefolgert – **für die echten Tests** (KDE-VM, Mac): `alpe umzug --jetzt` aus einem Terminal, das der Starter
   von 1.0 geöffnet hat, danach nachsehen, ob `alpe.service` läuft. Scheitert `start`, nennt der Umzug den möglichen Stand
   und den Ausweg (D1 zu F1.7). Drop-ins aus `dms.service.d/` kommen ins Archiv und werden entfernt (nach einem Umzug von DMS, «quelle: dms», seit
   0.8 Nr. 158 (4) nicht mehr: dort bleiben sie stehen – 7.11, «Entscheide nach dem Halt auf `59fe68a`»). Übersetzt wird
   **nur** `QT_QPA_PLATFORMTHEME=kde` → `alpe.service.d/kde.conf`, genau mit dem Inhalt `DROPIN_INHALT`
   aus `tools/kde-sitzung.sh` (sonst lässt `alpe kde aus` die Datei stehen); jede andere Zeile (auch eine
   Variante mit `_QT6`) wird nicht übernommen, sondern genannt. **Seit F1.13a (Auftrag vom 06.12.2026, 1.5 c):** Was die
   Werkzeuge von 1.0 selbst in die Drop-ins schrieben – gelesen aus `~/alpe` von 1.0 (`~/dux-shell` hat kein `install.sh`):
   `install.sh` `zz-alpe-name.conf` (`Description=Alpe (Shell)`, `Environment=MALLOC_ARENA_MAX=2 ALPE_SHELL_ARENA=1`),
   `tools/backend.sh use alpe` `zz-alpe-backend.conf` und `bootstrap.sh` `alpe.conf` (je `ExecStart=<Dienst> -c
   <…>/quickshell run --session`, ein leeres `ExecStart=` davor nur dann) – heisst «Startbefehl von 1.0, entfällt – 1.1
   startet aus dem Paket», eine Zeile je Drop-in. Nur eine davon **abweichende** Startzeile auf einen **eigenen Bau**
   (`~/dux-shell`, `~/alpe/shell` oder ein lokaler Dienst) wird einzeln genannt, mit dem Hinweis auf `alpe entwicklung
   ein`; der Umzug baut nichts und ruft `alpe entwicklung` nicht auf. `MALLOC_ARENA_MAX` steckt im Paket
   (`packaging/systemd/alpe.service`). **Unter KDE legt der Umzug `alpe.service.d/kde.conf` mit
   `DROPIN_INHALT` immer an** (0.8 Nr. 153 (2), auch ohne fremden Drop-in – der Endzustand gleicht `alpe kde ein`); eine
   schon vorhandene `kde.conf` bleibt unverändert und wird genannt. Der Rückweg entfernt nur eine `kde.conf`, die der Umzug
   angelegt hat (Protokoll) und die seither unverändert ist; eine schon vorhandene bleibt. **Umgesetzt in F1.7** (Nachtlauf
   vom 05.12.2026): neue Verweise `<ziel>.wants/alpe.service` → `/usr/lib/systemd/user/alpe.service` nie überschreibend, alte
   Verweise und Drop-ins erst nach dem Abgleich mit dem Archiv entfernt (sonst angehalten), der leere `dms.service.d/` danach
   auch; den Inhalt von `kde.conf` liest der Umzug aus `tools/kde-sitzung.sh` (eine Stelle). Ohne `--jetzt` meldet er «Wirksam
   ab dem nächsten Neustart des Rechners – oder sofort an einem Terminal mit «alpe umzug --jetzt» (fragt vorher)»
   (Nachbesserung 1: nach dem blossen Abmelden kann der Dienst-Manager weiterlaufen und die neuen Verweise ohne
   `daemon-reload` nicht kennen; so entschieden, 0.8 Nr. 154 (5)); gab es keinen Verweis von 1.0, nennt er «alpe kde ein» bzw.
   «alpe systemd enable». Mit `--jetzt` an einem Terminal und nach «j»: `systemctl --user daemon-reload` und, nur wenn das
   gelingt, `start alpe.service` – **kein eigenes `stop dms.service`**: `Conflicts=` lässt systemd die Unit von 1.0 in
   derselben Transaktion anhalten, und ein Terminal aus dem Starter von 1.0 (in der cgroup von `dms.service`) endete sonst
   vor dem Start. Ohne Terminal oder zusammen mit `--check`, `--zurueck`, `--nur-dateien`: Rückgabewert 2, nichts geändert.
   Jede nicht übernommene Zeile wird genannt, auch `QT_QPA_PLATFORMTHEME=kde`, wenn keine `kde.conf` neu entsteht; ein schon
   vorhandener Verweis `alpe.service` bleibt auch nach dem Rückweg. Bis F1.6 heisst der Schritt in der Anzeige «Schritt 6 –
   Dienste» (die Kürzel kommen mit F1.6 davor). Die Zeiten von `~/.config/systemd/user` und der `.wants`-Ordner bleiben nach
   dem Rückweg verändert (ausserhalb von `…/alpe`). Unter KDE bleibt
   `plasma-plasmashell.service` maskiert (geprüft, nicht geändert).
8. **Hyprland (Mac)**: siehe 7.4.
9. **Aufräumen** (berichtigt nach 0.8 Nr. 152 (5), Nr. 149 (9); Stück F1.10): Verweis
   `~/.local/bin/alpe` von 1.0 (zeigt ins Repo oder auf einen eigenen Bau, verdeckt `/usr/bin/alpe`)
   ins Archiv, dann entfernen; `~/.local/bin/alpe.vorher` und `~/.local/bin/dms.vor-alpe` sind
   Sicherungen, bleiben liegen und werden genannt. `~/.local/lib/alpe/`,
   `~/.local/share/applications/dev.duxlabs.shell.desktop` ins Archiv. Einbindungen der Ausgabedateien in den Fremdprogrammen auf die neuen Namen
   umstellen (umgesetzt als eigener Schritt «Einbindungen» nach «Dienste», F1.9a; Tabelle 7.6; die Dateien unter den alten Namen bleiben bis «Umzug-Ende» liegen und
   aktuell). `mimeapps.list`: `dms-open.desktop` → `alpe-open.desktop`. Für den Zeitpunkt nach erfolgreichem Start und
   `alpe doctor` ohne Fehler (der Umzug zeigt die Befehle schon vorher, mit genau dieser Bedingung; siehe «Entschieden (0.8 Nr. 155 (10))» unten):
   **`dux-shell` (und `dux-gop`) zum Entfernen nur anzeigen** (wie `alpe entfernen` seit E4.15b, 6.6) –
   `pacman -Rs --print dux-shell dux-gop` und danach den Befehl `sudo pacman -Rns …` zum Selbst-Ausführen
   nennen; Fedora: `dnf remove --assumeno dms dms-cli dgop` zeigen und danach `sudo dnf remove …` nennen. Der Umzug
   führt keinen davon aus. Hinweis auf
   die `IgnorePkg`-Zeile in `/etc/pacman.conf` (die fasse ich nicht an) und auf fremde COPRs mit
   `quickshell`, `matugen` oder `kora` (0.8 Nr. 141 (8)).
   `~/alpe` bleibt (0.4 Nr. 12), `~/dux-shell` ebenso (7.9, 0.8 Nr. 152 (6)): ihn hat jeder Nutzer von 1.0 (`install.sh`
   von 1.0 baut den Shell-Code dort); der Umzug baut nichts daraus, `alpe umzug aufraeumen` nennt ihn nur.
   **Entschieden (0.8 Nr. 155 (10)), Hergang** (geparkt im Nachtlauf vom 06.12.2026 als Frage 1 zu F1.10a): Ohne `--jetzt`
   startet im selben Lauf nichts (Nr. 152 (3)); der Schritt wird trotzdem im selben Lauf fertig – die entfernten Einträge
   liegen im Archiv (Rückweg namentlich daraus), `/usr/bin/alpe` aus dem Paket ist seit Schritt 3 da, und die Drop-ins
   mit dem eigenen Bau hat «Dienste» auf der Platte schon entfernt. Eine laufende 1.0 behält ihre geöffneten Dateien bis
   zum Neustart; **aber** ohne `daemon-reload` behält der Dienst-Manager die geladene `ExecStart`-Zeile von 1.0 (Drop-in
   von `backend.sh` auf `~/.local/lib/alpe/alpe`): Startet `dms.service` vor dem Rechnerneustart neu (Absturz,
   `RestartForceExitStatus=TEMPFAIL`, `systemctl --user restart`), fehlt der Bau, wenn Schritt 10 ihn schon entfernt hat
   (Prüfer zu F1.10a, Befund 1). Optionen: (a) wie bis D umgesetzt, alles im selben Lauf; (b) Schritt 10 wartet auf den
   Neustart; (c) `~/.local/bin/alpe` und `dev.duxlabs.shell.desktop` im selben Lauf, der Bau
   (`~/.local/lib/alpe/{alpe,alpe.prev}`, `~/.local/bin/dms`) erst mit `alpe umzug aufraeumen` nach dem Neustart.
   Entschieden ist (c), wie umgesetzt mit F1.10b. Die Pakete von 1.0 nennt der Schritt mit der Bedingung «nach dem
   Neustart, wenn Alpe 1.1 läuft und `alpe doctor` ohne Fehler endet». **Umgesetzt als Schritt 10 «Aufräumen»** (nach «Einbindungen»): entfernt nur, was
   unverändert gegenüber dem Archiv ist (sonst bleibt es und wird genannt); `~/.local/bin/alpe` nur als Verweis und
   `dev.duxlabs.shell.desktop`; den Bau (`~/.local/bin/dms` nur als Verweis auf `~/.local/lib/alpe/alpe`,
   `~/.local/lib/alpe/{alpe,alpe.prev}`) nennt er seit F1.10b nur («bleibt bis `alpe umzug aufraeumen`»); Pakete von 1.0 unter Arch nur die installierten (gelesen aus der
   Datenbank von pacman unter der Wurzel, keine Paketverwaltung gefragt; erkannt über `%NAME%` und `%PROVIDES%` wie in
   `get.sh`, 0.8 Nr. 156 (3), umgesetzt im Nachtlauf vom 08.12.2026, Teil 3, `2b2b588`; der Befehl zum Entfernen nennt
   dabei den gelieferten Namen – welcher Name dort stehen soll, ist eine offene Frage im lokalen Bericht); unter Fedora
   bleibt die feste Liste bis zur
   Messung, Nr. 156 (9)), `IgnorePkg`-Zeilen mit `dux-shell`/`dux-gop`,
   unter Fedora jedes eingeschaltete fremde COPR (ausser `alpe-shell/alpe`), mit dem Befehl zum Nachsehen, ob es
   `quickshell`, `matugen` oder `kora` liefert (`dnf repoquery --repo=…`; ohne dnf zu fragen lässt sich das nicht
   vorher filtern); ein Ordner-Verweis auf dem Weg lässt den Schritt warten (Nr. 153 (5)), bei jedem Lauf geprüft, und
   ebenso den Rückweg des Schritts (CA1 zu F1.10a). **Schluss (F1.13a, Auftrag vom 06.12.2026, 1.5 b):** Nach «Umzug
   fertig» endet der Lauf mit «Nächste Handgriffe», nummeriert – 1. Rechner neu starten oder `alpe umzug --jetzt` (unter
   KDE: bis dahin greifen die Tasten von 1.0 nicht; nach `--jetzt` entfällt der Neustart), 2. fremde Plugins mit der
   Anleitung, 3. wann `alpe umzug aufraeumen` dran ist (zuerst `--check`), 4. der Rückweg. Die Meldungen jedes Schritts
   stehen eingerückt unter seiner Zeile (1.5 a). **F1.13b:** `alpe doctor` erinnert nach einem fertigen Umzug an `alpe
   umzug aufraeumen`, bis es gelaufen ist (`alpe umzug --auskunft aufraeumen`, nur lesend).
   **`alpe umzug aufraeumen [--check]` (F1.10b, Nachtlauf vom 06.12.2026, Auftrag 1.2):** nur nach einem fertigen Umzug
   der jüngsten Generation (sonst Rückgabewert 1). Zeigt zuerst die volle Liste – `--check` zeigt dieselbe und ändert
   nichts –, entfernt nur an einem Terminal (sonst 2) und nach Rückfrage `[j/N]`. Entfernt, was laut Protokoll umgezogen
   ist und unverändert im Archiv liegt (sonst «bleibt», genannt): den Bau von 1.0 (Option (c)), die Quellen, die Schritt 4
   mit Status «neu» kopiert hat (unter `~/.config/dms`, `~/.local/state/dms`, `~/.cache/dms`), die Kopien mitgelieferter
   Plugins unter `~/.config/dms/plugins` nach den IDs im Protokoll (Nr. 153 (7)), die Quellen in `hypr/dms/`, die der
   Schritt «Hyprland» kopiert hat (Fall neu, gleich, ersetzen), die Zeilen mit der Marke `alpe-umzug 1.1:` in den
   umgeschriebenen Dateien und den Kopien (Zeilen samt Stelle und sha256 vorher ins Protokoll), danach Ordner, die leer
   sind und als Ordner im Archiv liegen (`~/.config/dms` bleibt, solange darin etwas liegt). Nie die Schutzliste
   (`*.vor-umzug`, `windowrules.lua.vor-alpe-1.1` …), das Archiv oder `umzug-1.1/`; fremde Plugins, `.repos`, Ordner-Verweise,
   Kollisionen und Zwischenspeicher bleiben und werden genannt, ebenso `~/dux-shell`, Zeilen der Hyprland-Konfiguration,
   die `dms` noch aufrufen (Frage 2 zu F1.10a, A), und die Pakete. Hält an (4, nichts geschrieben) bei einem
   Ordner-Verweis auf dem Weg und, solange Quellen in `hypr/dms/` offen sind, bei Restverweisen darauf: Zeilen (ausser
   Kommentaren) mit `hypr/dms` als Pfad, `require("dms.…")` bzw. `require("dms/…")`, `source`/`dofile` mit relativem
   `dms/` – in jeder `*.lua`/`*.conf` unter `hypr/` ausser `hypr/dms/` und den Sicherungen und in Dateien ausserhalb,
   die eine davon mit Pfad einbindet; seit CB5 auch `require("dms")` und `require "dms"` ohne Untermodul. **Grenzen der
   Suche (T4 zu F1.10b):** nur `*.lua` und `*.conf` (keine Skripte unter `hypr/`); ausserhalb von `hypr/` nur Einbindungen
   mit absolutem Pfad oder `~`/`$HOME`; Lua-Verkettungen wie `dofile(base .. "dms/x.lua")` und `package.path` werden nicht
   verfolgt; Kommentare am Zeilenende und Lua-Blockkommentare zählen mit (die vorsichtige Richtung). **Seit den Auflagen
   CB1–CB3 und B3 (b, entschieden in 0.8 Nr. 155 (10)):** hält auch bei einem Verweis auf `umzug-1.1` an (4); lehnt ab
   (1), wenn die Marke `fertig` fehlt, ein Schritt nicht fertig ist oder ein Rückweg begonnen hat, und im selben
   Start des Rechners wie der Umzug (`boot_id` im Protokoll), ausser nach `--jetzt` («umgeschaltet» im Protokoll);
   `--check` zeigt die Liste und nennt die Ablehnung. Die Liste vergleicht schon beim Zeigen mit dem Archiv: abweichende
   Einträge stehen unter «Bleibt» mit Grund, ebenso Kollisionen und Quellen im Fall «bleibt» und Verweise wie
   `~/.local/state/DankMaterialShell`, die danach ins Leere zeigen. Erst geplant ins Protokoll (`aufraeumen_befehl`), dann
   entfernt; ein Abbruch setzt
   fort. Rückweg: `alpe umzug --zurueck` nimmt ihn vor allen Schritten zurück – die Zeilen mit der Marke wieder an ihre
   Stelle (nur, solange die Datei genau so ist wie nach dem Aufräumen), dann Ordner und Einträge namentlich aus dem
   Archiv, nur wo heute nichts liegt.
10. Marke `~/.config/alpe/umzug-1.1/fertig` (bzw. `<Generation>/fertig`, 0600), zusammen mit dem Status «fertig» im
    Protokoll, sobald alle Schritte fertig sind; der Rückweg entfernt sie zuerst (F1.10a).

**Rückweg** `alpe umzug --zurueck` (solange `dux-shell` noch installiert ist): `alpe.service`
aus, Sicherung zurückspielen, `dms.service` + Drop-ins an, Kürzel `dms-*` wieder setzen,
Hyprland-Zeilen zurück. Danach läuft 1.0 wie vorher. *(Seit F1.7: «aus»/«an» heisst nur Verweise und Drop-ins; der
Rückweg startet und stoppt keine Unit – wirksam ab dem nächsten Neustart des Rechners, 0.8 Nr. 154 (5).)* **Seit 0.8 Nr.
154 (7):** Der Rückweg setzt auch die von der Shell gesetzten `alpe-*`-Einträge auf den vermerkten Stand zurück (Schritt 6).
**Ganzer Rückweg (F1.11):** namentlich wie `aus_archiv` – das Archiv wird nie als Ganzes entpackt; was nach dem Umzug
geändert wurde, bleibt (7.6, 7.7). **Umzug nach einem Rückweg (0.8 Nr. 152 (12)):**
Ein neuer `alpe umzug` legt eine zweite Generation unter `umzug-1.1/<Zeitstempel>/` mit eigenem Archiv und
Protokoll an; die erste Generation bleibt unverändert liegen (Sicherung, 0.8 Nr. 57).

**Was der Rückweg leistet (0.8 Nr. 58):** Er stellt den Zustand **zum Zeitpunkt des Umzugs**
wieder her. Was nach dem Umzug geändert wurde, kommt nur zurück, wenn es ausdrücklich
zurückgesetzt wird; beides zählt 7.7 auf, und `--zurueck` gibt die Liste am Ende aus.

**Sicherheitsnetz** `alpe umzug --nur-dateien` (aufgerufen von `alpe start`): Gibt es
`~/.config/dms/settings.json`, aber kein `~/.config/alpe/settings.json`, nur Schritt 4 – damit
startet Alpe nie mit Werkseinstellungen, falls jemand das Paket ohne Umzug installiert. **Umfang (0.8
Nr. 152 (8), erweitert durch Nr. 154 (2)):** nur `settings.json`, `plugin_settings.json`, `session.json` und die Plugins
(nach den Regeln von Schritt 4), dazu im Fall «nur alt» die Umbenennung von `51-dms-audio-aliases.conf` (vermerkt; der
Rückweg nach `--nur-dateien` benennt zurück); Schritt 4 bekommt im Protokoll den Status «nur Dateien», der volle Umzug holt den
Rest nach. Hält ein laufender Umzug die Sperre, wartet `--nur-dateien` kurz (unter der Zeitgrenze von
`alpe start`) und endet mit 0, wenn `settings.json` danach da ist, sonst mit Fehler. **Seit F1.3a:** Ein abgebrochenes
`--nur-dateien` setzt der nächste Aufruf fort (auch wenn `settings.json` schon da ist); einen angefangenen vollen Schritt 4
setzt es nur für die drei Dateien fort, dessen Status bleibt. **Ist Schritt 4 schon «fertig» oder «nur Dateien» und fehlt
`settings.json` danach** (0.8 Nr. 153 (8)), endet `--nur-dateien` mit 0, kopiert nichts und meldet «Umzug schon erfolgt –
Alpe startet mit Werkseinstellungen»; `alpe start` startet. Mit `--check` oder `--zurueck` verbunden: Rückgabewert 2.
`alpe start` ruft es mit einer Zeitgrenze (`ALPE_UMZUG_ZEITGRENZE`, **Vorgabe 30 s, zulässig 1 bis 45 s**, 0.8 Nr. 153
(10)); wird sie überschritten, endet `alpe start` mit 78 – kein automatischer Neustart, das nächste `alpe restart` setzt
fort. Budget: höchstens 45 s Grenze plus 5 s bis zum KILL gegen `TimeoutStartSec=90s` bei `Type=notify` – bis `READY=1`
bleiben dann mindestens 40 s für den Start der Shell.
**Plugins (F1.3b):** Auch `--nur-dateien` legt Nutzerkopien mitgelieferter Plugins unter `~/.config/alpe/plugins` beiseite.
Kopien mitgelieferter Plugins unter `~/.config/dms/plugins` bleiben dort (alter Ordner, unangetastet, im Archiv) und werden
nicht übernommen – nur die unter `~/.config/alpe/plugins` verdeckten das Paket und gehen nach `plugins.beiseite/<Zeit>/`;
die IDs der liegengebliebenen stehen im Protokoll, für `aufraeumen` (F1.10; 0.8 Nr. 153 (7)).

### 7.3 Was nicht umzieht

DMS-eigene Dateien ohne Bedeutung für Alpe (`releases.json`, `launcher_cache.json`,
`imagecache/`, `lyrics/`, `video-wallpaper/`) – bauen sich neu.

### 7.4 Hyprland (Mac)

**`~/.config/hypr` als Verweis** (0.8 Nr. 160 (7), Nachtlauf vom 12.12.2026, Teil 3.1 `22f6d3f` und 3.1K): unter Hyprland
hält der Umzug schon in Schritt 1 an (vor Sperre, Protokoll und Archiv, Rückgabewert 4; bei einer angefangenen Generation
ebenso, ohne «Schritt 1»); der Probelauf nennt es. Als System gilt wie bei Schritt 7 das aus Schritt 1 einer laufenden,
nicht zurückgenommenen Generation, sonst die Sitzung; kein Halt nur, wenn Schritt 7 dieser Generation «fertig» ist oder
sein Plan einem anderen System gilt (`hypr_verweis_vorab` in `tools/umzug.py`; Wortlaut nach Klärung mit dem Prüfer im
Nachtlauf vom 13.12.2026, Auflage d vom 12.12.). Seit Nr. 161 (2) (Nachtlauf vom 13.12.2026, Teil 3.2: `c2bd22a`,
Nachbesserung `19f436e`) hält derselbe Halt auch bei `hypr/alpe`, einem Zielordner darunter und `environment.d` mit
Umzuschreibendem; ein Lesefehler unter `~/.config/hypr`, `environment.d` oder `systemd/user` (der Halt liest diese
Dateien seither vor der Sperre) hält vor jeder Änderung mit 1 an (bei einer angefangenen Generation ohne «Schritt 1»,
seit Teil 3.3); Schritt 7 wartet nur noch bei einem Verweis, der während desselben Laufs nach der Vorabprüfung entsteht
(ein später entstandener hält im nächsten Lauf vorab). Ein Grund mehr für den frühen Halt (gefolgert, Prüfung zu 3.1, T4): Das Archiv aus Schritt 2 entstand durch den
Verweis und enthält `hypr/alpe.conf` nicht; nach dem Auflösen des Verweises endete Schritt 7 mit «fehlt im Archiv – nicht
entfernt» (Rückgabewert 1). Eine so angefangene Generation aus einem Lauf vor `22f6d3f` kommt mit `alpe umzug --zurueck` und
einem neuen Umzug weiter (gefolgert).

Heute (Mac-Test nach C5, 0.6): `dms.service` ist eingeschaltet und wird von
`hyprland-session.target` gestartet; Hyprland 0.57 liefert und startet das Target selbst.
`bootstrap.sh` nahm noch `exec-once = dms run` an – das ist am Mac nicht der Fall. Dazu
`source = ~/.config/hypr/alpe.conf` (Datei mit `env = DMS_SHELL_DIR,…`) ganz oben, und – vom
DMS-Setup – Includes aus `~/.config/hypr/dms/*.lua` (binds, colors, layout, outputs, cursor,
input, windowrules, binds-user).

**Die Shell schreibt selbst in diesen Ordner** (0.6 Nr. 2): `HyprlandService` erzeugt beim Start
bzw. bei Änderungen `outputs.lua`, `layout.lua`, `cursor.lua`, `input.lua` und legt
`windowrules.lua` an, matugen schreibt `colors.lua`, der Kürzel-Editor `binds-user.lua`. Ab D2
schreibt Alpe nach `hypr/alpe/`. Folge: Startet Alpe 1.1 einmal vor dem Umzug (z. B. Paket ohne
Umzug, `alpe start`), liegen in `hypr/alpe/` schon frisch erzeugte Dateien, die
`hyprland.lua` noch nicht einbindet.

Umzug:
1. `hypr/alpe.conf` und ihre `source`-Zeile entfernen (die Umlenkung ist überflüssig). *(Nach 0.8 Nr. 154 (8), B1 (a):
   die `source`-Zeile wird auskommentiert, nicht entfernt; `alpe umzug aufraeumen` entfernt die Zeilen mit der Marke.)*
2. `hypr/dms/` → `hypr/alpe/` kopieren, alte bleibt bis zum Aufräumen. Kollisionen: Für die
   erzeugten Dateien (`outputs`, `layout`, `cursor`, `input`, `colors`) gewinnt die Fassung aus
   `hypr/dms/` nur, wenn `hypr/alpe/` sie noch nicht hat – die Shell erzeugt sie ohnehin aus den
   Einstellungen neu. Von Hand gepflegte Dateien (`binds-user.lua`, `windowrules.lua`, alles
   Unbekannte) gewinnen aus `hypr/dms/`; eine abweichende Datei in `hypr/alpe/` geht als
   `*.vor-umzug` daneben und ins Protokoll.
3. Alle Verweise `hypr/dms/` in `hyprland.conf`/`hyprland.lua` und Unterdateien auf `hypr/alpe/`
   umschreiben (Sicherung `*.vor-alpe-1.1`).
4. Start: Verknüpfung `hyprland-session.target.wants/dms.service` → `…/alpe.service` (7.2
   Schritt 7). Eine `exec-once`-Zeile mit `dms run` gibt es am Mac nicht; findet der Umzug doch
   eine, wird sie auskommentiert (sonst zwei Shells) – **ausser 1.0 startete ohne systemd: dann wird sie zu «alpe
   start»** (0.8 Nr. 154 (8), B4 (c); Ausnahme zu 0.6 Nr. 1).
5. Wirksam nach einem Neustart des Rechners (0.8 Nr. 154 (5); früher «nach Ab-/Anmelden»); `--jetzt` stoppt `dms.service` und startet `alpe.service` (nur
   mit dieser Option und nach Rückfrage im Umzug). *(Seit F1.7: wirksam ab dem nächsten Neustart; `--jetzt` ruft
   `daemon-reload` und `start alpe.service`, das `Conflicts=` hält `dms.service` an – kein eigenes `stop`.)*
   **Umgesetzt in F1.8a (Schritte 1–4, Nachtlauf vom 05.12.2026):** eigener Schritt «Hyprland» zwischen «Kürzel» und
   «Dienste» (unter KDE ohne Wirkung). Geplant ins Protokoll, dann ausgeführt. `hypr/dms/` → `hypr/alpe/` samt Unterordnern
   (etwa `profiles/`), Sicherungen darin bleiben, wo sie sind; Kollisionen nach Schritt 2 – eine Datei von 1.1, die ersetzt
   wird, geht als `*.vor-umzug` daneben, gibt es die schon, bleibt die Datei von 1.1 (nie überschreiben). Beim Kopieren
   werden auch in den Kopien die Verweise umgeschrieben (es sind eigene neue Dateien, ohne `*.vor-alpe-1.1`). Verweise in
   den `*.lua`/`*.conf` direkt unter `hypr/` (`require("dms.…")` → `require("alpe.…")`, `hypr/dms/` → `hypr/alpe/` in
   `source`/`dofile`) mit `*.vor-alpe-1.1`, wenn es sie nicht gibt – **nur, wenn das Ziel in `hypr/alpe/` danach da ist**
   (sonst bleibt die Zeile und wird genannt, etwa wenn `hypr/dms` ein Verweis ist oder fehlt; Nachbesserung 1, N2). Die
   `source`-Zeile der Umlenkung wird **auskommentiert** (Marke `alpe-umzug 1.1:`, Rückweg genau; eigene Wahl statt
   «entfernen»; B1 zu F1.8a (a), 0.8 Nr. 154 (8); `aufraeumen` entfernt die Zeilen mit der Marke später). Eine Startzeile mit `dms run` – `exec-once = …` in `.conf`, oder der Aufruf
   `hl.exec_cmd("dms run")` im Block `hl.on("hyprland.start", …)`, den 1.0 ohne systemd in `hyprland.lua` schreibt
   (`hyprland_lua.go`; N1) – wird auskommentiert, wenn die Shell über systemd startet (ein `*.wants/dms.service` oder schon
   `*.wants/alpe.service`; Schritt «Dienste» übernimmt den Start; M1), sonst zu `alpe start` (sonst startete nach dem Umzug
   keine Shell; N4) – **Abweichung von 0.6 Nr. 1** («ein Startweg über die Unit, keine `exec-once`-Zeile») und von Schritt
   4 oben («auskommentiert»): B4 zu F1.8a (c), 0.8 Nr. 154 (8) – es gilt `alpe start` (0.6 Nr. 1 hat dafür die
   Ausnahme), und «Dienste» rät dann nicht
   zusätzlich zu `alpe systemd enable` (M1). Beides vor dem Umschreiben der Befehle (F1.8b). Gearbeitet wird Byte für Byte (CRLF bleibt, Nicht-UTF-8 wird unverändert kopiert,
   nicht umgeschrieben; N5). Eine Konfigurationsdatei unter `hypr/`, die ein Verweis ist, wird nicht umgeschrieben,
   sondern samt den nötigen Änderungen genannt; bindet sie die Umlenkung ein, bleibt `alpe.conf` (B3 zu F1.8a (b), 0.8
   Nr. 154 (8)).
   Ein Unterordner in `hypr/dms/` als Verweis wird genannt, nicht kopiert; ein Zielordner in `hypr/alpe/` als Verweis lässt
   den Schritt «wartet» anhalten (Nr. 153 (5); N6). Was genannt wird, steht im Probelauf und in der Ausgabe (N4).
   `hypr/alpe.conf` wird entfernt, nur wenn sie unverändert im Archiv liegt; der Rückweg spielt sie zurück.
   Der Pfad der ältesten `hyprland.lua` unter `.dms-backups/` steht im Protokoll (Nr. 152 (10)). Rückweg im aktuellen Stand:
   Zeilen zurück, solange sie genau so stehen; Kopien weg, solange unverändert; ersetzte Dateien aus ihrer `*.vor-umzug`
   (bleibt, 7.7); leere neue Ordner weg. Nie unter `.dms-backups`/`.alpe-backups`, nie in eine `*.vor-alpe` (Auftrag 1.4,
   getestet nach Hinweg, nach jedem Abbruch und nach dem Rückweg). Die Prüfung der Sperrzeile in `binds.lua` ist in F1.8a
   nur trivial erfüllt (`hypr/dms/binds.lua` wird nicht berührt); aussagekräftig wird sie mit F1.8b.
   **Umgesetzt in F1.8b (Schritt 6 und die Tabelle, im selben Schritt «Hyprland»):** `hypr_befehle_neu` je Zeile – Befehle
   und IPC-Ziele über `befehl_neu` (gemeinsam mit F1.6: `dms ipc` und Unterbefehle → `alpe-dienst`, `dankdash`, Seiten-IDs,
   `dank16`; `dms://` und `dms kill` bleiben mit Hinweis), Layer-Namensräume nur in `layerrule`/`layer_rule`,
   `ALPE_DANKBAR_LAYER`/`ALPE_DANKISLAND_LAYER`, eigene Regeln (Kopf `-- DMS-RULE:` → `-- ALPE-RULE:`, `dms_rule_N` →
   `alpe_rule_N`, `dms-floating-windows`, `dms-window-opaque`; Nr. 68). Angewandt in den Kopien unter `hypr/alpe/` beim
   Kopieren, ohne eigene Sicherung (B2 zu F1.8a (a), 0.8 Nr. 154 (8): das Original liegt in `hypr/dms/` und im Archiv; der Probelauf
   nennt jede Zeile), in den `*.lua`/`*.conf` direkt unter `hypr/` (`hyprland.lua`, `hypridle.conf`, `hyprlock.conf` …,
   mit `*.vor-alpe-1.1`) und in `~/.config/environment.d/*.conf` (nur die Ebenen-Variablen, mit `*.vor-alpe-1.1`).
   `hypr/dms/` bleibt unverändert – die Zeile mit dem Sperrbefehl in `hypr/dms/binds.lua` ist nach dem Rückweg die alte, die
   umgeschriebene Kopie ist weg (Auftrag 1.4). Rückweg der Regeln im aktuellen Stand (7.7): Ist
   `hypr/alpe/windowrules.lua` nach dem Umzug geändert, kommt sie mit `ALPE-RULE` → `DMS-RULE` samt IDs nach
   `hypr/dms/windowrules.lua` zurück (deren Fassung von 1.0 vorher als `*.vor-alpe-1.1`, wenn es sie nicht gibt; im Protokoll,
   bevor sie entsteht); die geänderte Kopie bleibt. **Abweichung von Schritt 6 («allen von dort eingebundenen Dateien»,
   P7):** umgeschrieben werden nur die `*.lua`/`*.conf` direkt unter `hypr/` und die Kopien unter `hypr/alpe/`; andere
   eingebundene Dateien (etwa in weiteren Unterordnern von `hypr/` oder ausserhalb) behalten `dms …` – `alpe umzug aufraeumen` sucht dort nach Restverweisen auf `hypr/dms/` und hält an bzw. nennt
   Aufrufe von `dms` (F1.10b, 7.2 Schritt 9). Ein
   Pfad zu `dms` in einer Lua-Verkettung (`os.getenv("HOME") .. "/.local/bin/dms …"`) bleibt und wird genannt (P5). Der
   Schritt wartet an `~/.config/environment.d` als Verweis nur, wenn dort etwas umzuschreiben ist (P3); der Rückweg prüft
   alle seine Wege auf Ordner-Verweise (P2).
6. **Alte IPC-Ziele und Befehle umschreiben (0.8 Nr. 44), für jeden Nutzer:** in
   `hyprland.conf`/`hyprland.lua`, allen von dort eingebundenen Dateien, `hypr/alpe/*.lua`
   (auch `binds-user.lua`), `hypridle.conf` und `hyprlock.conf` (Sicherung `*.vor-alpe-1.1`,
   Protokoll, `--zurueck`). **Ausgenommen sind Sicherungen (0.8 Nr. 57):** Ordner wie
   `~/.config/hypr/.dms-backups/` und `.alpe-backups/`, Dateien `*.vor-alpe-1.1`, `*.vor-umzug`,
   `*.bak`, `*.dms-backup`, `*.alpe-backup` werden weder umgeschrieben noch sonst verändert, auch
   wenn sie alte Ziele enthalten (am Mac steht `dankdash` nur in einer solchen Sicherung). Der
   Test prüft, dass ein Sicherungsordner mit alten Zielen nach dem Umzug Byte für Byte gleich ist.
   Tabelle, gemeinsam mit 7.2 Schritt 6 e:

   | Alt | Neu |
   |---|---|
   | `dms ipc …`, `dms ipc call …` | `alpe-dienst ipc …` |
   | `dms screenshot …`, `dms cl …`, `dms notify …` und alle übrigen Unterbefehle von `dms` | `alpe-dienst …` |
   | `dms run`, `dms restart`, `dms kill` | `alpe start` bzw. `alpe restart` (6.8); eine `exec-once`-Zeile wird auskommentiert, ausser 1.0 startete ohne systemd – dann wird sie zu `alpe start` (Schritt 4, 0.8 Nr. 154 (8)) |
   | IPC-Ziel `dankdash` (`ipc call dankdash wallpaper`) | `dash` (`ipc call dash toggle wallpaper`) |
   | Seiten-IDs als Argument (`ipc call settings …`): `dankbar`, `dankbar_settings`, `dankbar_appearance`, `dankbar_dot`, `dankbar_widgets`, `dank_dash`, Aliasse `dank_island`, `dankdot` | `bar`, `bar_settings`, `bar_appearance`, `bar_dot`, `bar_widgets`, `dash`, `island`, `dot` |
   | `dms dank16 …` | `alpe-dienst palette16 …` |
   | `dms://…` (Aufruf über `dms open`) | entfällt (0.8 Nr. 14): Zeile bleibt, Hinweis im Protokoll |
   | Layer-Namensraum in `layerrule`/`layer_rule`: `dms:…`, `dms:dankisland` | `alpe:…`, `alpe:island` |
   | `env = ALPE_DANKBAR_LAYER,…`, `ALPE_DANKISLAND_LAYER` (auch `~/.config/environment.d/`) | `ALPE_BAR_LAYER`, `ALPE_ISLAND_LAYER` |
   | Layer-Namensräume des Dienstes in `layerrule`/`layer_rule`: `dms-colorpicker`, `dms-screenshot` (D7.7h; Schema vereinheitlicht, 0.8 Nr. 68, 75) | `alpe:eyedropper`, `alpe:screenshot` |
   | Ereignis an die Shell `hl.dsp.event("dms:geometry")` (in der `binds.lua` von 1.0; D7.7e; ergänzt nach der Prüfung zu F1.8b, P1) | `alpe:geometry` |

   Ohne Übergang in der Shell: Bis zum Umzug greifen Kürzel mit alten Zielen nicht (`dms` spricht
   nur DMS-Sockets an; `dankdash` gibt es nicht mehr).

### 7.5 Test

`tests/test_umzug_*.py` – neun Teile nach Schritten, die `tools/test.sh` nebeneinander laufen lässt, mit dem gemeinsamen
Gerüst `tests/umzug_gemeinsam.py`; jeder Teil prüft als Erstes sein HOME und hat eigene Fallen und Attrappen (bis Teil 1
des Nachtlaufs vom 07.12.2026, `971fc6c`, eine Datei `tests/test_umzug.py`) – mit **erfundenen Bäumen** (berichtigt nach 0.8 Nr. 152 (1)): Ein Hilfsmodul baut im
Temp-HOME je einen Baum wie nach 1.0 auf – KDE und Hyprland mit Lua – nach der Bestandsliste 7.9, aus frei
erfundenen Werten (Namen, Pfade, Orts-IDs, Rechnernamen; Adressen nur aus RFC 7042 und RFC 5737); nichts
vom echten System kommt ins Repository. Jeder Test bricht als Erstes ab, wenn `HOME` nicht unter einem
Temp-Ordner liegt. Attrappen für `systemctl`, `kwriteconfig6`, `kreadconfig6`, `busctl`/kglobalaccel,
`qdbus6`, `pacman`/`dnf`/`rpm`, `hyprctl` über `ALPE_*`-Variablen (Muster `tests/data/kwinstub`). Geprüft:
- Endzustand (Dateien, Drop-ins, Hyprland-Zeilen, kitty-Includes, Kürzel-Aufrufe in richtiger
  Reihenfolge);
- zweiter Lauf ändert nichts;
- `--zurueck` ergibt Byte für Byte den Ausgangsbaum, ausgenommen die Sicherungen, die der Umzug selbst angelegt hat
  (Liste 7.7);
- fremdes Plugin bleibt, Alpe-Plugins nicht als Nutzerkopie;
- Kollision in `~/.config/alpe` → Alpe-Datei gewinnt, Protokolleintrag;
- Sicherungsordner (`hypr/.dms-backups/` mit alten IPC-Zielen) und `*.dms-backup` nach Umzug und
  nach `--zurueck` unverändert (0.8 Nr. 57);
- Fensterregeln: Nach dem Umzug wird eine Regel geändert und eine neue angelegt (`-- ALPE-RULE:`,
  `alpe_rule_N`); `--zurueck` setzt Marke und IDs auf `-- DMS-RULE:` und die alten IDs, der
  Parser von 1.0 (Marke `DMS-RULE`) findet alle Regeln (0.8 Nr. 58);
- Einbindungen je Programm aus 7.6 stehen nach dem Umzug auf dem neuen Namen, nach `--zurueck`
  wieder auf dem alten; `mimeapps.list` ebenso.

### 7.6 Einbindungen der Ausgabedateien (0.8 Nr. 48, 59)

Der Umzug stellt die Einbindung in jedem Programm auf den neuen Namen um – nur dort, wo die alte
Einbindung tatsächlich steht (Muster, keine feste Zeile), je Datei mit Sicherung `*.vor-alpe-1.1`
und Protokolleintrag. Die Dateien unter den alten Namen (Links bzw. zweite Fassungen aus
`core/internal/matugen/altnamen.go`) bleiben liegen und aktuell; **Links und doppeltes Schreiben
fallen mit «Umzug-Ende» weg** (0.8 Nr. 23), dann räumt Alpe auch die alten Namen ab.

**Basis (0.8 Nr. 155 (8)):** `~/.config` in der Tabelle steht für `XDG_CONFIG_HOME` (Vorgabe `~/.config`) – alle
`.config/`-Muster von `EINBINDUNGEN` gelten relativ dazu, wie 1.0 die Ausgabedateien schreibt; die Ausnahmen mit festem
HOME bleiben (`~/.wezterm.lua`, `~/.emacs`, `~/.emacs.el`, `~/.emacs.d`). Umgesetzt mit 0.2 des Nachtlaufs vom
07.12.2026 (`23a00cd`), mit Test unter einem anderen `XDG_CONFIG_HOME` in HOME (ausserhalb von HOME hält Schritt 1 an, Nr. 155 (7)).

| Programm | Datei mit der Einbindung | Alt → neu |
|---|---|---|
| KDE-Farbschema | `~/.config/kdeglobals` (`[General] ColorScheme`) | `DankMatugen{,Light,Dark}` → `AlpeMatugen{,Light,Dark}` |
| qt5ct, qt6ct | `~/.config/qt5ct/qt5ct.conf`, `~/.config/qt6ct/qt6ct.conf` (`color_scheme_path`); qtengine-Konfiguration, falls sie das Schema nennt | `…/color-schemes/DankMatugen….colors` → `…/AlpeMatugen….colors` |
| Zed | `~/.config/zed/settings.json` (`theme`, auch die Form mit `light`/`dark`) | Themennamen «… DankShell …» → «… Alpe …» (dieselben Paare wie `altnamen.go`) |
| kitty | `~/.config/kitty/kitty.conf` und eingebundene Dateien (`include`) | `dank-theme.conf`, `dank-tabs.conf` → `alpe-theme.conf`, `alpe-tabs.conf` |
| Ghostty | `~/.config/ghostty/config` (`theme =`) | `dankcolors` → `alpecolors` |
| Alacritty | `~/.config/alacritty/alacritty.toml` (`import` bzw. `general.import`) | `dank-theme.toml` → `alpe-theme.toml` |
| foot | `~/.config/foot/foot.ini` (`include=`) | `dank-colors.ini` → `alpe-colors.ini` |
| WezTerm | `~/.config/wezterm/wezterm.lua` bzw. `~/.wezterm.lua` (`color_scheme`) | `"dank-theme"` → `"alpe-theme"` |
| Emacs | `init.el`/`early-init.el` im Emacs-Ordner, `~/.emacs` (`load-theme`, `custom-enabled-themes`) | `dank-emacs` → `alpe-emacs` |
| GTK 3/4 | `~/.config/gtk-3.0/gtk.css`, `gtk-4.0/gtk.css` (`@import`; oder `gtk.css` als Link auf die Farbdatei) | `dank-colors.css` → `alpe-colors.css` |
| fcitx5 | `~/.config/fcitx5/conf/classicui.conf` (`Theme=`, `DarkTheme=`) | `dms` → `alpe` |
| Discord-Clients | Equibop, Vesktop: `settings/settings.json` (`enabledThemes`); Vencord: dieselbe Liste in seinen Einstellungen | `dank-discord.css` → `alpe-discord.css` |
| Standardprogramme | `~/.config/mimeapps.list` | `dms-open.desktop` → `alpe-open.desktop` (liefert `alpe-shell`, 6.1) |

**Umgesetzt in F1.9a (Nachtlauf vom 05.12.2026):** eigener Schritt «Einbindungen» **nach «Dienste»** (7.2 Schritt 9;
Nachbesserung 1 – ein Ordner-Verweis bei einem Programm hält so nur die Umstellung auf, nicht den Wechsel zu 1.1), unter
KDE und Hyprland, für die Zeilen, die nur auf eine Datei verweisen: GTK 3/4 (`@import`, oder `gtk.css` als Verweis auf die
Farbdatei – der Verweis wird umgestellt), kitty (`include`/`globinclude` in `kitty/*.conf`), Alacritty, foot, Ghostty
(`theme =`), WezTerm (`color_scheme`), Equibop, Vesktop, Vencord (`settings/settings.json`), `mimeapps.list` (nur, wenn
`alpe-open.desktop` in `~/.local/share/applications` oder `XDG_DATA_DIRS` liegt; sonst genannt). Ganze Namen, nur passende
Zeilen, Kommentare bleiben; Byte für Byte; je Datei `*.vor-alpe-1.1`, wenn es sie nicht gibt. **Eigene Wahl:** Fehlt die
neue Ausgabedatei (Alpe 1.1 hat noch keine Farben geschrieben), legt der Umzug sie zuerst als Kopie der alten an (exklusiv,
Rechte und Zeit der alten) – die Einbindung zeigt dann nie auf eine fehlende Datei (fehlen alte und neue, wird trotzdem
umgestellt, mit Hinweis – **seit F1.13a (1.5 d)** nur für eine Datei, die die umgeschriebene Einbindung nennt
(`_farbdatei_genannt`: ein alter Name der Paare bezeichnet die Datei über Dateiname, Stamm, `<Name>-theme` wie bei Emacs
oder Ordner wie bei fcitx5; bezeichnet keiner sie, etwa Zed mit einem Themennamen, bleibt der Hinweis); 1.1 überschreibt
sie beim nächsten Farbwechsel (B1 zu F1.9a (a), 0.8 Nr. 154 (9)). Bis zum Neustart
erreichen Farbwechsel der noch laufenden 1.0 diese Programme nicht mehr – sie lesen die Kopie. `gtk.css` als Verweis: die
Kopie entsteht neben dem wirklichen Ziel, fehlt dieses, bleibt der Verweis (genannt). Eine Konfigurationsdatei als Verweis
oder ohne UTF-8 wird genannt, nicht umgeschrieben. Rückweg im aktuellen Stand: Zeilen und Verweise zurück, solange sie so
stehen; Kopien weg, solange unverändert (Inode, Zeit und Inhalt seit dem Anlegen; eine von 1.1 inzwischen geschriebene bleibt
und wird genannt). Hat 1.1 den alten Namen zum Verweis auf die Kopie gemacht (`altnamen.go`), bekommt er vor dem Entfernen
der Kopie wieder ihren Inhalt – nie ein Verweis ins Leere (Nachbesserung 1). Hat 1.1 die neue Datei zwischen Planen und
Anlegen selbst geschrieben (etwa nach einem Abbruch und Neustart, oder mit `--jetzt`: die Einbindungen laufen nach dem
Start von `alpe.service`), wird sie übernommen, nicht überschrieben, und bleibt im Rückweg (Qa). Eine Kopie in einem
Ordner, in den weder 1.0 noch 1.1 schreiben (`gtk.css` als Verweis dorthin), blieb statisch – **nach 0.8 Nr. 154 (9),
B2 (b)** wird eine `gtk.css`, die als Verweis in einen fremden Ordner zeigt (nicht `gtk-3.0/`, `gtk-4.0/`), nicht umgestellt,
nur genannt (umgesetzt in 0.2a des Nachtlaufs vom 06.12.2026). **Nie in einen Git-Arbeitsbaum von 1.0 (0.8 Nr. 154 (10),
B4 (b)):** Der Umzug schreibt nie in `~/dux-shell`, `~/alpe` oder einen anderen Git-Arbeitsbaum, aus dem 1.0 lief (etwa
eine matugen-Vorlage, die die eigene `config.toml` dorthin zeigen lässt); solche Stellen nennt er. Erkannt werden
`~/dux-shell` und `~/alpe` (auch ohne `.git`) und die Bäume mit `.git` hinter dem Verweis `~/.local/bin/alpe`, hinter
den Pfaden in den Drop-ins von `dms.service` und in `hypr/alpe.conf` (nie HOME selbst oder ein Ordner darüber); Schritt 1
hält sie im Protokoll fest, jeder Lauf nimmt sie von dort dazu – die Drop-ins und `alpe.conf` entfernt der Umzug, bevor
«Einbindungen» läuft (K1 der Prüfung zu 0.2). Die Schreibwege selbst (`_eigene_reste`, `_exklusiv`, `sicherung_anlegen`,
`_ersetze_bytes`, `_ersetze_atomar`) halten vor einem solchen Baum an. **Umgesetzt in F1.9b (im selben Schritt):** KDE-Farbschema
(`kdeglobals` `ColorScheme=`), qt5ct/qt6ct (`color_scheme_path=`), Zed (`"theme"`, `"light"`, `"dark"`), Emacs (`load-theme`,
`custom-enabled-themes` in `init.el`, `early-init.el` unter `~/.config/emacs` bzw. `~/.emacs.d`, `~/.emacs`, `~/.emacs.el`), fcitx5
(`classicui.conf` `Theme=`, `DarkTheme=`). Die neuen Ausgabedateien mit dem Namen im Inhalt (`AlpeMatugen*.colors`,
`alpe-zed-theme.json`, `alpe-emacs-theme.el`, `fcitx5/themes/alpe/theme.conf`) entstehen als Kopie mit denselben Paaren wie
in `altnamen.go` (dort als (neu, alt)); fehlende Ordner (`fcitx5/themes/alpe/`) legt der Umzug an, der Rückweg entfernt sie,
wenn leer. Nr. 47: in `~/.config/matugen/config.toml` und den dort mit `input_path` genannten Vorlagen `{{dank16term.` →
`{{palette16term.`, `{{dank16.` → `{{palette16.` (auch in Kommentarzeilen – sie sind Ausgabe), je Datei `*.vor-alpe-1.1`.
Autostart: Abhängigkeiten (`After=`, `Wants=`, `Requires=`, `PartOf=` …) anderer Units und ihrer Drop-ins unter
`~/.config/systemd/user` auf `alpe.service` (die eigene Unit von 1.0 samt Drop-ins regelt F1.7); wirksam ab dem nächsten
Neustart. Rückweg der Einträge mit Namen im aktuellen Stand (R1): auf den gefilterten Zeilen gehen die Namen von Alpe
zurück auf die von 1.0, auch nachdem 1.1 etwa nach einem Wechsel hell/dunkel `ColorScheme=AlpeMatugenLight` gesetzt hat;
für Zed nur die Themennamen aus `alpe-zed.json`. Ändert ein anderes Programm eine Datei zwischen Lesen und Ersetzen,
liest der Schritt neu; nach drei Versuchen hält er an (R3). Jede Datei, die der Schritt umschreiben kann und die es beim
Sichern (Schritt 2) schon gibt, kommt ins Archiv – dieselbe Auswahl (`einbindung_pfade`), also auch `~/.emacs.el`, Units
unter `~/.config/systemd/user` und Vorlagen ausserhalb von `~/.config/matugen`. Was zwischen Schritt 2 und Schritt 9
neu entsteht (der Umzug kann etwa bei «wartet auf Paket» lange stehen), ist nur mit `*.vor-alpe-1.1` gesichert, nicht im
Archiv (Prüfer zu R; der Satz im Docstring von `einbindung_pfade` ist entsprechend zu lesen). Nicht erfasst: die qtengine-Konfiguration (1.1 setzt
`theme.colorScheme` selbst auf `AlpeMatugen.colors`, wenn qtengine aktiv ist, `qtengine.go`), ein eigenes `custom-file` von
Emacs mit `custom-enabled-themes`. **Eigene matugen-Vorlagen unter `~/.config/matugen/dms/configs/*.toml` (0.8 Nr. 154
(10), B3 (a); Stück F1.9c):** 1.0 hängt sie immer an (`matugen.go` von 1.0), 1.1 liest `~/.config/matugen/alpe/configs`;
der Umzug kopiert sie dorthin und schreibt in den dort genannten Vorlagen `dank16` → `palette16` um (nach Nr. 47), der
Rückweg entfernt die Kopien, solange sie unverändert sind. **Umgesetzt in F1.9c (Nachtlauf vom 06.12.2026, im Schritt
«Einbindungen»):** jede `*.toml` unter `$XDG_CONFIG_HOME/matugen/dms/configs` (Vorgabe `~/.config`; so liest sie auch
1.0, C2 der Prüfung zu F1.9c – ebenso `config.toml`) als Kopie nach `$XDG_CONFIG_HOME/matugen/alpe/configs` (in der Kopie
`dank16` → `palette16` wie in `config.toml`, auch in Kommentarzeilen; die Konfigurationen von 1.0 bleiben unverändert);
eine Datei, die es dort schon gibt, bleibt (Fassung von 1.1, genannt); fehlende Ordner legt der Umzug an, der Rückweg
entfernt sie, wenn leer. Die Vorlagen, die diese Konfigurationen mit `input_path` nennen, schreibt der Eintrag
«matugen» um wie die aus `config.toml` (`*.vor-alpe-1.1`, im Archiv, Rückweg im aktuellen Stand; in einem Git-Baum von
1.0 nur genannt). Eine nach dem Umzug geänderte Kopie bleibt im Rückweg.

**`palette16` unter einer noch laufenden 1.0 (0.8 Nr. 155 (9), (a) bis zur Messung):** 1.0 kennt nur `dank16`; die
umgeschriebenen Vorlagen bleiben, und Nr. 154 (5) sieht ohnehin den Neustart vor. Die Ausgabe von «Einbindungen» nannte
nur die Ersetzung («… {{dank16.…}} → {{palette16.…}}»); den ausdrücklichen Hinweis, dass 1.0 nur `dank16` kennt, gab
nur die Liste des Rückwegs. **Entschieden (0.8 Nr. 156 (9), Weg (b)):** «Einbindungen» bekommt dazu eine eigene
Hinweiszeile (bis zum Neustart kennt eine laufende 1.0 nur `dank16`), mit Test – umgesetzt im Nachtlauf vom 08.12.2026,
Teil 3 (`2b2b588`, `f27a841`: nur, wenn «Einbindungen» wirklich `dank16` umschreibt, in einer Vorlage oder einer kopierten
matugen-Konfiguration).
Gemessen wird in den echten Tests (`docs/plan/echte-tests.md`).

Nicht umgestellt: Neovim (Namen bleiben, 0.8 Nr. 60), pywalfox (liest `wal/colors.json`).
Läuft ein Programm während des Umzugs, sieht es die Umstellung je nach Programm erst nach
Neuladen; ob Vencord beim Wechsel über den Link neu lädt, steht in `offene-faelle.md`.

### 7.7 Rückweg: was zurückgesetzt wird und was nicht (0.8 Nr. 58)

Grundsatz: `alpe umzug --zurueck` stellt den Zustand zum Zeitpunkt des Umzugs wieder her
(Sicherung, Protokoll). Stand der Liste: D7.7, zu Ende geführt mit F1.11. `--zurueck` und `--zurueck --check` geben sie
am Ende aus, in Worten für den Nutzer und je System (`rueckweg_liste`: Fensterregeln nur unter Hyprland, Kürzel und
Sperrpaket nur unter KDE), seit F1.13a (CC3 zu F1.11) in vier Blöcken: zurückgesetzt auch wenn seither geändert;
zurückgeschrieben, was der Umzug umgeschrieben hat (Hyprland-Zeilen, Kürzel `net.local.*`, unter KDE die von der Shell
gesetzten `alpe-*`-Tasten, solange unverändert – Nr. 154 (7) B3, Weg (b) –, Einbindungen, `mimeapps.list`, Autostart,
Verknüpfungen der Dienste, Plugin-Kopien); «wirkt erst nach dem nächsten Neustart» (Dienste, unter KDE die Tasten von 1.0);
nicht zurückgesetzt (samt seither vergebener anderer `alpe-*`-Tasten, unter KDE einer geänderten `kde.conf` und einem
schon vorhandenen Verweis `alpe.service`; CE3 zu F1.13a). Der Test vergleicht den ganzen Hin- und Rückweg auf beiden Bäumen mit der Liste
`ERLAUBT_RUECKWEG` in `tests/test_umzug_aufraeumen_rueckweg.py` (je Regel ein Grund; eine Regel, die in keinem Lauf greift, ist ein Fehler).
Einen neuen Inode aus dem Archiv erlaubt eine Regel nur für Einträge, die der Hinweg entfernt oder ersetzt hat; im Lauf
mit `aufraeumen` kommt `ERLAUBT_AUFRAEUMEN` dazu, gebunden an das, was der Weg bis vor dem Rückweg entfernt oder ersetzt
hat (Hinweg und `aufraeumen`; was `aufraeumen` liegen liess, etwa ein fremdes Plugin, behält seinen Inode). Änderungen nach dem Umzug stehen mit Grund in
`NACH_DEM_UMZUG`. Fälle, die die Testbäume nicht erzeugen (WirePlumber «beide», `*.vor-umzug`, eine geänderte
`kde.conf`), und alle abgebrochenen und fortgesetzten Rückwege prüft weiter `nach_rueckweg` über das Protokoll.

Ausdrücklich zurückgesetzt, auch wenn nach dem Umzug geändert:
- **Fensterregeln:** `-- ALPE-RULE:` → `-- DMS-RULE:`, `alpe-floating-windows` →
  `dms-floating-windows`, `alpe-window-opaque` → `dms-window-opaque`, `alpe_rule_N` → `dms_rule_N` (die Form
  der automatischen IDs von 1.0) – im aktuellen Stand der Regeldatei, nicht aus der Sicherung;
  so bleiben Regeln erhalten, die nach dem Umzug geändert oder angelegt wurden.
- Alles, was der Umzug selbst umgeschrieben hat (Protokoll): Hyprland-Zeilen, Kürzel und ihre
  Befehle, Einbindungen nach 7.6, `mimeapps.list`, Verknüpfungen der Dienste, zur Seite gelegte
  Plugin-Kopien.
- **WirePlumber (0.8 Nr. 73):** `51-alpe-audio-aliases.conf` → `51-dms-audio-aliases.conf`, im
  aktuellen Stand der Datei (Gerätenamen, die nach dem Umzug vergeben wurden, bleiben erhalten; auch wenn vor dem Umzug
  keine Datei lag);
  auch hier nie beide Dateien gleichzeitig. Hat der Umzug eine alte Datei neben einer schon
  vorhandenen neuen entfernt, kommt die alte aus der Sicherung zurück und die neue geht weg – vorher gesichert als
  `51-alpe-audio-aliases.conf.vor-umzug` (bleibt). **Ausnahme (F1.4, Prüfer A):** Hat die noch laufende Shell von 1.0
  den alten Namen nach dem Umzug neu geschrieben, liegen beim Rückweg beide da; er benennt dann nichts um und nennt beide
  (kein Datenverlust). WirePlumber lädt nur `*.conf` in `wireplumber.conf.d` (Doku von WirePlumber, «Configuration file»,
  pipewire.pages.freedesktop.org/wireplumber/daemon/configuration/conf_file.html) – die `*.vor-umzug` liest es nicht.

Nicht zurückgesetzt (bleibt auf dem Stand des Umzugs bzw. geht 1.0 verloren):
- Einstellungen und Session, die nach dem Umzug in `~/.config/alpe` und `~/.local/state/alpe`
  geändert wurden (1.0 liest `~/.config/dms` und `~/.local/state/dms` im Stand des Umzugs);
- Kürzel und Anzeigeprofile, die nach dem Umzug unter `hypr/alpe/` bzw. über die KWin-Brücke
  `alpe-*` angelegt wurden;
- nach dem Umzug installierte oder geänderte Plugins unter `~/.config/alpe/plugins`;
- Zwischenablage und Mitteilungsverlauf seit dem Umzug;
- eigene matugen-Vorlagen, die nach dem Umzug mit `palette16` geschrieben wurden (1.0 kennt nur
  `dank16`);
- Sicherungen unter neuem Namen (`*.alpe-backup`, `hypr/.alpe-backups/`), die 1.0 nicht kennt;
  die Sicherungen aus 1.0 liegen unverändert daneben (0.8 Nr. 57);
- die Sicherungen, die der Umzug selbst angelegt hat (0.8 Nr. 57, 152 (12)): `~/.config/alpe/umzug-1.1/` mit Protokoll,
  Archiv und weiteren Generationen, die neuen Unterordner unter `~/.config/alpe/plugins.beiseite/` (der Rückweg kopiert
  die Plugins zurück), neu angelegte `*.vor-alpe-1.1` und `*.vor-umzug`, die einmal kopierte Layout-Sicherung
  `~/.local/state/alpe/layout.vorher.json` (Nr. 149 (4), F1.3a) – «Byte für Byte der Ausgangsbaum» (7.5, F1.11) gilt ohne
  sie;
- Kopien von Schritt 4, die nach dem Umzug geändert wurden (Inhalt anders als beim Kopieren): sie bleiben und werden
  genannt (F1.3a);
- Schritt «Kürzel» (F1.6): zurückgeschriebene Befehlskürzel haben einen neuen Inode und eine neue Zeit, ihre
  `*.vor-alpe-1.1` bleiben; die gemerkten Tasten kommen über `kglobalshortcutsrc` zurück, erst ab dem nächsten Start von
  kglobalaccel; die von der Shell gesetzten `alpe-*`-Einträge gehen auf den vor dem Setzen vermerkten Stand zurück (gab
  es den Eintrag nicht: gelöscht; 0.8 Nr. 154 (7)); andere nach dem Umzug in 1.1 vergebene Tasten der `alpe-*`-Aktionen
  bleiben;
- Schritt «Hyprland» (F1.8a): zurückgeschriebene `hyprland.lua`/`hyprland.conf` haben einen neuen Inode und eine neue
  Zeit, ihre `*.vor-alpe-1.1` bleiben; `hypr/alpe.conf` kommt aus dem Archiv mit neuem Inode; die Zeiten von
  `~/.config/hypr` und `hypr/alpe` bleiben verändert; `*.vor-umzug` in `hypr/alpe/` bleiben liegen; nach dem Umzug
  geänderte Kopien in `hypr/alpe/` bleiben und werden genannt; F1.8b: `hypr/dms/windowrules.lua` steht nach dem Rückweg im
  aktuellen Stand der Regeln (neuer Inode), ihre `*.vor-alpe-1.1` bleibt in `hypr/dms/`; zurückgeschriebene Dateien in
  `environment.d` haben neue Inodes; die Zeiten von `hypr/dms` und `environment.d` bleiben verändert;
- Schritt «Einbindungen» (F1.9): Einträge mit Namen (KDE-Farbschema, qt5ct/qt6ct, Zed, Emacs, fcitx5) gehen im
  aktuellen Stand auf die Namen von 1.0 zurück, auch nach einem Wechsel durch 1.1 (R1); zurückgeschriebene Dateien haben
  einen neuen Inode und eine neue Zeit, ihre
  `*.vor-alpe-1.1` bleiben; die Zeiten der Programmordner bleiben verändert (bei `~/.emacs`, `~/.emacs.el` und
  `~/.wezterm.lua` auch die Zeit von HOME, dort liegt ihre `*.vor-alpe-1.1`); eine von 1.1 geschriebene neue Ausgabedatei
  bleibt; ein alter Name, den 1.1 zum Verweis gemacht hat, bleibt Verweis, solange die neue Datei bleibt, sonst wird er
  wieder eine eigene Datei (neuer Inode);
- Schritt «Dienste» (F1.7): Der Rückweg schaltet keine Unit um (wirksam ab dem nächsten Neustart); zurückgespielte
  Verweise und Drop-ins haben neue Inodes; die Zeiten von `~/.config/systemd/user` und der `.wants`-Ordner bleiben
  verändert (ausserhalb von `…/alpe`); eine nach dem Umzug geänderte `kde.conf` und ein schon vor dem Umzug vorhandener
  Verweis `alpe.service` bleiben;
- Schritt 5 (F1.5): was `lockscreen.sh install` selbst tut – ein nach `~/.local/share/alpe/alte-shells` verschobenes
  fremdes Shell-Paket (ein Schreibweg, den keine Prüfung auf Ordner-Verweise abdeckt), die Marke
  `~/.local/state/alpe/lockstil-1.4.3`, falls sie fehlte, und bei einer Probe `~/.cache/alpe/lock-probe.log` (die eigene
  Probe des Umzugs schreibt ihr Protokoll in einen Temp-Ordner); die zurückgespielte Nutzerkopie des Sperrpakets hat neue
  Inodes, und die Zeit von `~/.local/share/plasma/shells` bleibt verändert (ausserhalb von `…/alpe`). `aus_archiv` setzt
  die Zeiten der Ordner, die es neu anlegt, aus dem Archiv – auch ausserhalb von `…/alpe` (`org.alpe.desktop` und
  darunter); das widerspricht Nr. 153 (9) nicht, weil diese Ordner neu angelegt und nicht geteilt sind;
- die zurückkopierten Plugins unter `~/.config/alpe/plugins` haben neue Inodes (F1.3b);
- **Ordnerzeiten (0.8 Nr. 153 (9)):** Der Rückweg setzt Ordnerzeiten nur innerhalb der Bäume `…/alpe` zurück (etwa
  `~/.config/alpe`, `~/.local/state/alpe`, `~/.cache/alpe`, seit F1.5 `~/.local/share/alpe` und darunter), und nur, wenn
  die Zeit seit dem Ende von Schritt 4 (beim Standbild von Schritt 5: seit dem Kopieren) unverändert ist; geteilte Ordner wie `~/.local/state` behalten die Zeit, die das Anlegen von `…/alpe` ergab.
  Der Vergleich «Byte für Byte» (F1.11) prüft Ordnerzeiten nur innerhalb der Bäume `…/alpe`;
- die Hotspot-Verbindung «Alpe Hotspot», falls sie nach dem Umzug neu angelegt wurde (1.0 legt
  seine eigene wieder an), und gekündigte CUPS-Abonnements des Besitzers `dms` (1.0 abonniert neu).

### 7.8 Design-Export: Schlüssel der Session (0.8 Nr. 79)

`tools/design.py export` übernimmt aus `session.json` nur die Schlüssel der Liste `SESSION_GESTALTUNG`.
Alle 100 Schlüssel der Session (88 in `SessionSpec.js`, 12 in `SharedSessionSpec.js`) sind im Code
eingeordnet; `tests/test_design.py` verlangt die Einordnung für jeden Schlüssel und prüft, dass
`design/*/session.json` nur Gestaltung enthält. Ein Schlüssel, den die Spec nicht kennt, wird nicht
exportiert.

**Gestaltung (26, werden exportiert):**

| Gruppe | Schlüssel |
|---|---|
| Hell/Dunkel, Hintergrund | `isLightMode`, `wallpaperPath`, `wallpaperPathLight`, `wallpaperPathDark` (die beiden letzten nur mit `perModeWallpaper`), `perModeWallpaper`, `wallpaperTransition`, `includedTransitions` |
| Material-Vorlage und Formen | `materialWallpapers` (nur der Eintrag `""` für alle Bildschirme; Einträge je Bildschirm fallen weg, mit Hinweis), `materialWallpaperProfiles` |
| Zeitplan Hell/Dunkel | `themeModeAutoEnabled`, `themeModeAutoMode`, `themeModeStartHour`, `themeModeStartMinute`, `themeModeEndHour`, `themeModeEndMinute`, `themeModeShareGammaSettings` |
| Nachtlicht | `nightModeEnabled`, `nightModeTemperature`, `nightModeHighTemperature`, `nightModeAutoEnabled`, `nightModeAutoMode`, `nightModeStartHour`, `nightModeStartMinute`, `nightModeEndHour`, `nightModeEndMinute`, `nightModeTransitionMinutes` |

**Zustand (74, bleiben beim Nutzer):** Augenblickszustand (Nicht stören, Wachhalten, Hinweise des
Aktualisierers, `builtInPluginState`, `lastAppliedIconTheme`, `showConfigReloadToast`); Verläufe und
zuletzt Benutztes (`recentColors`, Starter- und Notizblock-Verläufe, VPN, Medienspieler,
`lastBrightnessDevice`); Programme des Nutzers (`dockPins`, `barPinnedApps`, `hiddenTrayIds`,
`trayItemOrder`, `hiddenApps`, `appOverrides`, `searchAppActions`, `terminalOverride`); Ort und Sprache
(`weatherLocation`, `weatherCoordinates`, `latitude`, `longitude`, `nightModeUseIPLocation`,
`nightModeLocationName`, `locale`, `timeLocale`); alles mit Bildschirmnamen oder -modellen als Schlüssel
(`perMonitorWallpaper`, `monitorWallpapers*`, `monitorWallpaperFillModes`, `monitorCyclingSettings`,
`desktopWidgetInstancePositions`, `lockScreenAutoPositions`, `desktopWidgetGridSettings`,
`lockScreenWidgetGridSettings`, `islandFreePositions`, `hyprlandOutputSettings`, `activeDisplayProfile*`,
`displayGamma`, `displayContrast`); Hintergrundwechsel aus einem eigenen Ordner (`wallpaperCycling*`);
Geräte (Helligkeit, Grafikkarten, WLAN, Bluetooth, Lautstärken, ausgeblendete Audiogeräte).

**Gegenüber der früheren Liste `SESSION_KEEP` geändert:** neu dabei `materialWallpapers`,
`materialWallpaperProfiles`; nicht mehr exportiert `dockPins`, `barPinnedApps`, `trayItemOrder`,
`recentColors` (Zustand), `desktopWidgetGridSettings`, `lockScreenWidgetGridSettings`,
`islandFreePositions` (Schlüssel sind Bildschirmnamen), `locale`, `timeLocale` (Sprache des Nutzers);
gestrichen `wallpaperFillMode` (kein Schlüssel der Session, steht in `settings.json`).
**Einspielen:** Eigene Formen des Nutzers (`materialWallpaperProfiles`) bleiben neben denen des Designs
bestehen. **Das Einspielen wendet dieselbe Liste an (0.8 Nr. 83):** Aus der Session eines Designs kommen
nur Schlüssel aus `SESSION_GESTALTUNG` in die Session des Nutzers; Zustand (etwa Anheftungen, Farbverlauf
oder Sprache aus einem älteren Export) und unbekannte Schlüssel werden weggelassen und beim Einspielen
genannt. Der frühere Filter «nur installierte Programme anheften» ist damit entfallen.

### 7.9 Bestandsliste: was 1.0 auf einem Rechner hinterlässt (Nachtlauf vom 03.12.2026, Teil 3)

Grundlage: die Werkzeuge von 1.0 in `~/alpe` (Stand `eacdaa4`, 21.11.2026: `install.sh`, `bootstrap.sh`,
`get.sh`, `tools/backend.sh`), am PC nur Namen und Aufbau gelesen, am Mac vom Maintainer gemessen. Abgenommen
vom Prüfer mit dem Nachtrag des Berichts (dort eingearbeitet). Keine Inhalte, keine persönlichen Werte.

**Gemeinsam (KDE und Hyprland):**

| Ort | Herkunft | Inhalt / Art |
|---|---|---|
| `~/alpe` | `get.sh` (git clone) | Repository von 1.0; Verweisziel von `~/.local/bin/alpe` |
| `~/dux-shell` | `install.sh` von 1.0 (baut den Shell-Code dort: Zweig `alpe` = Tag aus `BASE` + Schichten `shell/*.patch`), `bootstrap.sh` (klont ihn) | Shell-Code von 1.0; jeder Nutzer von 1.0 hat ihn. Der Umzug lässt ihn stehen, `alpe umzug aufraeumen` nennt ihn nur |
| `~/.config/dms/` | DMS, `install.sh` | `settings.json`, `settings.json.bak` (Sicherung), `plugin_settings.json`, `plugins.lock.json`, `.firstlaunch`, `.changelog-*`, Browser-CSS; `plugins/` mit Kopien der Alpe-Plugins (`install.sh`: alpeMeteoSwiss, alpeRadar, alpeSport, claudeCodeUsage), fremden Plugins und `.repos/` |
| `~/.config/alpe/` | `install.sh`, `get.sh`, Dienst | Marken `kopfleiste-eingerichtet`, `titelleisten-eingerichtet(-2)`, `pakete` (Merkliste `get.sh`), `aus`, `hyprlock.conf`; **ohne** `settings.json` (0.8 Nr. 100) |
| `~/.local/state/dms/` + Verweis `DankMaterialShell → dms` | DMS | `session.json`, `appusage.json`, `pam/`, `plugins/`, `wellbeing/` |
| `~/.local/state/alpe/` | Werkzeuge von 1.0 | `lockstil-1.4.3`, `update.json` |
| `~/.cache/dms/` | DMS | `clipboard/`, `notification_history.json` (ziehen um), `imagecache/`, `lyrics/` (nicht, 7.3) |
| `~/.cache/alpe/` | Shell, `lockscreen.sh` | Plugin-Caches, Logs, ggf. `layout.vorher.json` (alter Ort, 0.8 Nr. 149 (4)) |
| `~/.config/systemd/user/dms.service.d/` | `install.sh` `zz-alpe-name.conf`; `backend.sh` `zz-alpe-backend.conf`; `bootstrap.sh` `alpe.conf` | Drop-ins an der Unit von 1.0 (Name, `MALLOC_ARENA_MAX`, `ExecStart` auf einen eigenen Bau bzw. `~/dux-shell`); dazu können fremde Drop-ins liegen, die nicht von den Werkzeugen von 1.0 stammen (etwa mit `QT_QPA_PLATFORMTHEME`) |
| `~/.config/systemd/user/<ziel>.wants/dms.service` | `systemctl enable` (DMS, `get.sh`) | Verweis auf die Unit des Pakets |
| `~/.local/bin/alpe` (+ ggf. `alpe.vorher`) | `install.sh` (Verweis ins Repo); `backend.sh use system` (Verweis auf `/usr/bin/dms`); `backend.sh use alpe` (Verweis auf den eigenen Bau) | verdeckt `/usr/bin/alpe`; `alpe.vorher` ist eine Sicherung |
| `~/.local/bin/dms` (+ ggf. `dms.vor-alpe`) | `backend.sh use alpe` ohne systemd | Verweis auf den eigenen Bau; `dms.vor-alpe` ist eine Sicherung |
| `~/.local/lib/alpe/alpe`, `alpe.prev` | `backend.sh build` | eigener Bau des Dienstes |
| `~/.local/share/applications/dev.duxlabs.shell.desktop` | `install.sh` | Name «Alpe» für die App-ID von 1.0 |
| Ausgabedateien und Einbindungen (7.6) | Dienst/matugen von 1.0 | `~/.local/share/color-schemes/DankMatugen*.colors` + `kdeglobals` `ColorScheme`; `gtk-3.0`/`gtk-4.0` `dank-colors.css` (+ `gtk-theme.dms-backup`); `kitty` `dank-theme.conf`, `dank-tabs.conf`; qt5ct/qt6ct, Zed, Ghostty, Alacritty, foot, WezTerm, Emacs, fcitx5, Discord-Clients je nach Rechner; `mimeapps.list` `dms-open.desktop`; WirePlumber `51-dms-audio-aliases.conf`; eigene matugen-Vorlagen mit `dank16` (0.8 Nr. 47) |
| fastfetch, Proton VPN | `fastfetch.py`, `kopfleiste.py` | `alpe-logo.txt`, `config.jsonc.vor-alpe` (Sicherung); Kopfleiste in `gtk-3.0`/`gtk-4.0` |
| Autostart-Drop-ins | Autostart-Seite der Shell | `~/.config/systemd/user/<app>.service.d/` mit `After=dms.service` (offene-faelle «Nach D2/D3») |

**KDE (PC), zusätzlich:**

| Ort | Herkunft | Inhalt / Art |
|---|---|---|
| `~/.config/systemd/user/plasma-plasmashell.service` | `kde-sitzung.sh ein` (1.0) | Maske (Verweis auf `/dev/null`) |
| `~/.config/systemd/user/graphical-session.target.wants/dms.service` | Einschalten | Start der Shell von 1.0 |
| `~/.local/share/plasma/shells/org.alpe.desktop` | `lockscreen.sh install` von 1.0 | Nutzerkopie des Sperrpakets **ohne Marke**; verdeckt das Paket |
| `kscreenlockerrc` | `lockscreen.sh`, `design.py` | `[Greeter][LnF][General]` `Style`, `Layout`, ggf. `LockOnStart` |
| `plasmashellrc` | `lockscreen.sh` | `ShellPackage=org.alpe.desktop` |
| `kglobalshortcutsrc` | KWin-Brücke `dms-bridge`, Befehlskürzel | Komponente `kwin` mit den Aktionen, die `dms-bridge.js` von 1.0 anmeldet (Quelltext `~/dux-shell`, Zweig `alpe`, `b5e13ed`): `dms-launcher`, `dms-clipboard`, `dms-processlist`, `dms-settings`, `dms-notifications`, `dms-control-center`, `dms-dash`, `dms-powermenu`, `dms-notepad`, dazu ohne Taste `alpe-grip-begin`, `alpe-grip-end` (nur mit Griffleisten); eigene Befehlskürzel `net.local.*` mit `dms`-Befehlen; es können schon `alpe-*`-Aktionen von 1.1 daneben stehen (F1.6: eine Taste nie doppelt vergeben). `dms-cmd-*` sind in 1.0 kurzlebige KWin-Skripte (`KwinService.qml`), keine Kürzel, und `dms-lock` gibt es nicht – gestrichen (0.8 Nr. 153 (3)) |
| `kwinrulesrc` | `titelleisten.py` | Regel «Alpe: ohne Titelleiste», Format `Order` (KWin 6.8) |
| `kwinrc` | `design.py`, Effekte | Effekt-Einstellungen; ggf. `[Effect-better-blur-dx] WindowClasses` mit `dev.duxlabs.shell` |
| `kdeglobals` | `design.py`, matugen | `ColorScheme=DankMatugen…`, `TerminalApplication` |
| Pakete | `get.sh` (Merkliste) | `dux-shell` 2.1.2, `dux-gop` (Arch/CachyOS), `quickshell`, `matugen`, `kora-icon-theme` (AUR), KWin-Effekte (AUR); `IgnorePkg = dux-shell` in `/etc/pacman.conf` |
| Units | – | `dms.service` eingeschaltet und aktiv, `plasma-plasmashell.service` maskiert, `alpe.service` gibt es vor dem Paket nicht |

**Hyprland (Mac)** – gemessen vom Maintainer: Pakete, Start, `binds.lua`, `.dms-backups/`, `hyprlock.conf.vor-alpe`,
fremde COPRs; gefolgert aus den Werkzeugen: `hypridle.conf`, `environment.d`, `hypr/alpe.conf`,
`hyprland.conf.vor-alpe`, die übrigen Dateien unter `hypr/dms/` und die übrigen Orte:

| Ort | Herkunft | Inhalt / Art |
|---|---|---|
| Pakete | Fedora, COPR | `dms`, `dms-cli`, `dgop` (kein `dms-shell`); `kora`, `quickshell`, `matugen` aus fremden COPRs |
| Start | `bootstrap.sh`/`backend.sh` | `dms.service` aus `~/dux-shell/quickshell` (Drop-in mit `ExecStart`), gewollt von `hyprland-session.target` (`…/hyprland-session.target.wants/dms.service`); seit F1.12 meldet `alpe doctor` eine noch eingeschaltete Unit von 1.0, auch unter Hyprland |
| `~/.config/hypr/hyprland.lua` | DMS-Setup, Nutzer | bindet `hypr/dms/*.lua` ein; ggf. Einbindung von `hypr/alpe.conf` (`bootstrap.sh`, nur ohne systemd-Start) |
| `~/.config/hypr/dms/*.lua` | DMS, Shell 1.0 | `binds.lua` (mit `dms ipc call lock lock`), `binds-user.lua`, `colors`, `layout`, `outputs`, `cursor`, `input`, `windowrules` (Marke `DMS-RULE`, IDs `dms_rule_N`, `dms-floating-windows`) |
| `~/.config/hypr/.dms-backups/` | Dienst 1.0 (`deployer.go`) | Sicherungen, darunter die `hyprland.lua` von vor Alpe – **Sicherung, nie anfassen** |
| `~/.config/hypr/hyprlock.conf`, `hyprlock.conf.vor-alpe`, `hypridle.conf` | `maclock.sh apply`, `alpe-hyprlock.py`, Nutzer | `*.vor-alpe` sind Sicherungen; `hypridle.conf`/Kürzel mit `dms ipc call lock lock` |
| `~/.config/hypr/alpe.conf`, `hyprland.conf.vor-alpe` | `bootstrap.sh` (nur ohne systemd-Start) | `env = DMS_SHELL_DIR,…`; Sicherung |
| `~/.config/environment.d/` | Nutzer | ggf. `ALPE_DANKBAR_LAYER`/`ALPE_DANKISLAND_LAYER` (7.4) |
| Sicherungen der Mac-Tests | Maintainer | `~/.config/{dms,hypr,alpe}.vor-d7`, `~/.local/state/alpe.vor-d7`, gleichnamige `.vor-phase-a` (Abschnitt 10, F1) – nie anfassen |
| übrige Orte | wie «Gemeinsam» | `~/.config/dms`, `~/.local/state/dms`, `~/.cache/dms`, `~/.config/alpe` (mit `aus`, `plugins/`, `hyprlock.conf`), `~/.local/bin/alpe`, `~/.local/lib/alpe` (falls gebaut), Ausgabedateien |

Nicht gemessen (Mac): ob `~/.local/bin/dms` (Verweis von `backend.sh`) und `dev.duxlabs.shell.desktop` liegen; ob die
Unit `dms.service` des Fedora-Pakets `BusName=` trägt (offene-faelle, «Installationstest»).

### 7.10 Aufteilung von F1 in Stücke (Nachtlauf vom 03.12.2026, Teil 3; Entscheide 0.8 Nr. 152)

**Grundsätze für alle Stücke:** ein Modul `tools/umzug.py` mit einem Schritt je Funktion und dem Gegenstück
(Rückweg) je Schritt, im selben Stück getestet. Jeder Schritt hat einen Probelauf (`--check`), der nichts
schreibt – der ganze Baum bleibt unverändert, auch die Änderungszeiten. Jede Datei entsteht über eine
Temp-Datei im Zielordner und Umbenennen. Das Protokoll `umzug-1.1/protokoll.json` wird nach jedem Schritt
atomar fortgeschrieben (Status je Schritt: `begonnen`, `fertig`, `fehler` – angezeigt «angehalten» –, `wartet` – angezeigt
«wartet auf Paket» –, `zurueckgenommen`, dazu «nur Dateien» für Schritt 4); ein abgebrochener Umzug setzt beim nächsten Aufruf beim ersten nicht fertigen Schritt fort, ein
fertiger Schritt läuft nicht noch einmal; ein im Test erzwungener Abbruch an jeder Stelle hinterlässt einen
Stand, von dem der nächste Aufruf fortsetzt. Eine Sperre (`flock` auf `umzug-1.1/sperre`) verhindert zwei
Läufe. Nach einem Rückweg legt ein neuer Umzug eine zweite **Generation** `umzug-1.1/<Zeitstempel>/` an (Nr.
152 (12)). Alles, was root braucht oder Pakete betrifft, wird nur angezeigt (Nr. 152 (11)). Units werden nur
mit `--jetzt`, an einem Terminal und nach Rückfrage gestartet oder gestoppt (Nr. 152 (3)). Fremde Programme
nur über `ALPE_*`-Variablen; in den Tests Attrappen und der Fallenordner vorne im `PATH`.

**Schutzliste** (eine Stelle im Modul, von allen Schritten benutzt): die Namensmuster aus 0.8 Nr. 149 (3) und
148 (5) (`.dms-backups`, `.alpe-backups`, `*.vor-alpe`, `*.vor-alpe-*`, `*.vor-umzug`, `*.bak`, `*.dms-backup`,
`*.alpe-backup`; 7.4 Schritt 6 nennt `*.vor-alpe` und `*.vor-alpe-*` noch nicht allgemein, offener Punkt Nr. 148 (5)),
`layout.vorher*.json`, die Ordner `design-sicherung/`, `umzug-1.1/`, `plugins.beiseite/`,
Ordner mit `.vor-phase-a`/`.vor-d7`, dazu `~/.local/bin/alpe.vorher` und `~/.local/bin/dms.vor-alpe`, seit F2.5 auch
`*.vor-undo` (Sicherungen von `bootstrap.sh --undo` in der Welt von 1.1; in `tools/umzug.py`, `tools/entfernen.sh` und
`RESTORE_SKIP_NAMEN` von `tools/alpe` – `alpe backup` packt `dms.service.d` ein, und `restore` entpackte sonst darüber) – darin
wird nie geschrieben, nichts umbenannt, gelöscht oder verändert. **Ausnahme für den Umzug selbst:** Er schreibt
unter `umzug-1.1/` nur seine eigenen Dateien – `protokoll.json`, `sperre`, `sicherung.tar.gz`, die Marke `fertig`
(7.2 Schritt 10), die kurzlebigen Temp-Dateien für das atomare Schreiben (`*.neu` im selben Ordner), eine Generation im
Aufbau (`umzug-1.1/.generation-<Zeitstempel>.<pid>.neu/`, wird vollständig geschrieben und dann umbenannt) und für eine
zweite Generation den Ordner `umzug-1.1/<Zeitstempel>/` mit eigenem Protokoll, Archiv und `fertig` (Nr. 152 (12)); die
Sperre gibt es **genau einmal**, `umzug-1.1/sperre`, für alle Generationen und für den Vermerk der Shell – und legt unter
`plugins.beiseite/<Zeitpunkt>/` nur **neue** Unterordner an – über einen Aufbau-Ordner `plugins.beiseite/.<Zeit>.<pid>.neu/`,
der danach in `<Zeit>` umbenannt wird; nach einem Abbruch bewegt der Rückweg den Inhalt eines nicht fertigen Aufbau-Ordners
zurück und entfernt ihn (`rmdir`; er war noch keine Sicherung) (F1.3b) –; Bestehendes darin ändert er nie. Neue
`*.vor-alpe-1.1` bzw. `*.vor-umzug` legt er nur an, wenn es sie nicht gibt (`sicherung_anlegen`, über eine Temp-Datei
`<Ziel>.<pid>.neu` und `os.link`); diese eigenen Temp-Reste neben einer Sicherung, die der Umzug anlegt oder im Protokoll
geplant hat, entfernt nach einem Abbruch nur `sicherung_reste_entfernen` – auch im Rückweg, nie die Sicherung selbst
(F1.6a, Nachbesserung 1). Den Vermerk der Shell
nach Nr. 152 (4) schreibt die Shell über dieselbe Sperre (`flock` auf `umzug-1.1/sperre`) und denselben atomaren Weg
ins Protokoll der jüngsten Generation. Dateien mit
Sicherungsnamen aus `~/.config/dms` (etwa `settings.json.bak`) werden nicht kopiert; sie bleiben im alten Ordner, ins
Archiv kommen sie nicht (Schutzliste, F1.2). Schritt 4 legt dazu einmal `~/.local/state/alpe/layout.vorher.json` als
Kopie des alten Orts `~/.cache/alpe/layout.vorher.json` an, nur wenn es sie nicht gibt (Nr. 149 (4), 151 (7)); sie bleibt
auch nach dem Rückweg (7.7). `*.vor-umzug` und `*.vor-alpe-1.1` entstehen nur, wenn es sie noch nicht gibt (sonst Protokoll und
Archiv). Ein Test vergleicht alle Sicherungen des Testbaums vor und nach jedem Schritt, nach dem Probelauf und
nach dem Rückweg des Schritts mit sha256, Inode und Änderungszeit. **«Ausgangsbaum nach dem Rückweg»** heisst immer:
gleich bis auf die Sicherungen, die der Umzug selbst angelegt hat und die nach Nr. 57 liegen bleiben (`umzug-1.1/` mit
Protokoll und Archiv, neue Unterordner unter `plugins.beiseite/`, neu angelegte `*.vor-alpe-1.1` und `*.vor-umzug`;
Liste in 7.7).

| Stück | Was sich ändert | Entscheide | Test | Vorher gesichert, wohin; Rückweg | Abhängig von |
|---|---|---|---|---|---|
| **F1.0** Testgerüst | Hilfsmodul, das im Temp-HOME die Bäume nach 7.9 aufbaut (KDE; Hyprland mit Lua), aus erfundenen Werten; `tests/test_umzug.py` (Gerüst, Abbruch ohne Temp-HOME, Attrappen, Fallen, Vergleich der Sicherungen; seit `971fc6c` `tests/umzug_gemeinsam.py` und die Teile `tests/test_umzug_*.py`) | 7.5, Nr. 152 (1) | Baum entsteht; jeder Name der Schutzliste kommt als Sicherung vor; Vergleich erkennt jede Änderung an einer Sicherung | – (nur Testdaten) | – |
| **F1.1** Grundgerüst `tools/umzug.py` | Befehle `alpe umzug [--check\|--zurueck\|--nur-dateien\|aufraeumen]`, Schritt 1 «Prüfen» (1.0 erkannt, KDE/Hyprland, Paket da, Platz), Protokoll, Sperre, Fortsetzen, Generationen, Schutzliste; `TOOLS` im Makefile (Nr. 150 (8)); Hilfe in `tools/alpe` | 7.1, 7.2 Schritt 1, Nr. 57, 150 (8), 152 (2), (12) | Erkennung KDE/Hyprland/keine 1.0; `--check` schreibt nichts; Abbruch nach Schritt n → Fortsetzen ab n; zwei Läufe gleichzeitig: einer bricht ab | schreibt nur `umzug-1.1/protokoll.json` und die leere Sperrdatei `umzug-1.1/sperre`; Rückweg: nichts | F1.0 |
| **F1.2** Sichern (Schritt 2) | `umzug-1.1/sicherung.tar.gz` mit der Liste aus 7.2 Schritt 2, ergänzt um `hypr/dms`, `hypr/*.lua`, die `wants`-Verweise, `mimeapps.list`, `kdeglobals`, alle Ausgabedateien unter den alten Namen (`core/internal/matugen/altnamen.go`), die Einbindungen aus 7.6 samt `qtengine` und `~/.emacs.d/early-init.el` (seit den Auflagen R zu F1.9b: jede Datei, die der Schritt «Einbindungen» umschreiben kann und die es beim Sichern schon gibt, aus derselben Auswahl `einbindung_pfade`; später neu entstandene nur mit `*.vor-alpe-1.1`), `~/.local/bin/{alpe,dms}` (Verweise als Verweise), Autostart-Drop-ins mit `dms.service`, `net.local.*.desktop`, `matugen/`, `environment.d/`; Sicherungen ausgeschlossen (Schutzliste) – darum auch `~/.cache/alpe/layout.vorher.json` nicht (sie heisst wie eine Sicherung, bleibt liegen, F1.3 kopiert sie); erst `.tar.gz.neu`, dann umbenennen; besteht schon ein vollständiges, bleibt es; Verweise auf Dateien zusätzlich mit dem Inhalt des Ziels unter eigenem Präfix (ausser das Ziel liegt in einer Sicherung), Archiv und Protokoll 0600, Ordner unter `umzug-1.1` 0700 (Nr. 153 (5), (6); nachgeführt in 0.2 des Nachtlaufs vom 05.12.2026, ebenso – für Schritt 4 und `--nur-dateien` – der Halt mit Status «wartet» an einem Ordner-Verweis; die späteren Schritte F1.5–F1.9 prüfen ihre Schreibwege ebenso, jeder in seinem Stück; Dateimodus 755 von `tools/umzug.py` und der Test gegen die rpmlintrc, Nr. 153 (4), ebenfalls in 0.2) | 7.2 Schritt 2, Nr. 57, 101 | Inhalt der Liste; keine Sicherung im Archiv; zweiter Lauf legt kein zweites an und ändert das erste nicht; Abbruch mitten im Packen hinterlässt kein halbes Archiv | ist selbst die Sicherung; der Rückweg spielt namentlich daraus zurück, nie als Ganzes und nie über Sicherungen (Auftrag vom 06.12.2026, 1.3) | F1.1 |
| **F1.2b** Paket (Schritt 3) | zeigt den Befehl (`paru -S alpe-shell` bzw. COPR und `sudo dnf install alpe-shell`), prüft `/usr/lib/systemd/user/alpe.service` und `/usr/bin/alpe`, sonst Halt bei Schritt 3 (Status `wartet`, «wartet auf Paket», Rückgabewert 4; nichts danach), fortsetzbar; die Ausführung nach Rückfrage nur in `alpe update` von 1.0 (F1.12) | 7.2 Schritt 3, Nr. 152 (11) | ohne Paket: Halt mit Status, nichts danach; mit Paket: weiter; nie ein Aufruf von `sudo`, `pacman -S`, `dnf install` (Fallen) | – (schreibt nur das Protokoll) | F1.2 |
| **F1.3** Dateien (Schritt 4) = `--nur-dateien` | `~/.config/dms/*` → `~/.config/alpe/` (nie überschreiben, Kollision ins Protokoll), Plugins (Kopien eigener IDs unter `~/.config/alpe/plugins` nach `plugins.beiseite/<Zeit>/` – die unter `~/.config/dms/plugins` bleiben, ihre IDs im Protokoll (Nr. 153 (7)) –, fremde bleiben, angepasste bleiben, Meldung), `state/dms` → `state/alpe`, Zwischenablage und Mitteilungsverlauf, `layout.vorher.json` einmal Cache → State (`cp -p`); `--nur-dateien` nur `settings.json`, `plugin_settings.json`, `session.json` und Plugins, Status «nur Dateien», Warten auf die Sperre; `alpe start` ruft es ohne Terminal mit Zeitgrenze und prüft danach `settings.json`. Geteilt (Auftrag vom 04.12.2026, 2.4): **F1.3a** Dateien, `--nur-dateien` ohne Plugins, Zeitgrenze (`ALPE_UMZUG_ZEITGRENZE`, seit Nr. 153 (10) Vorgabe 30 s, zulässig 1 bis 45 s; überschritten → `alpe start` endet mit 78), leeres stdin und Nachprüfung in `alpe start`; **F1.3b** Plugins (auch in `--nur-dateien`), Befüllen von `plugins.beiseite/<Zeit>/` über einen Aufbau-Ordner (N3 zu F1.1) | 7.2 Schritt 4, Nr. 32, 69, 100, 101, 151 (7), 152 (8) | Nr. 100 (`~/.config/alpe` mit `aus`, `plugins/`, `hyprlock.conf`, ohne `settings.json` → Umzug); Kollision; Plugins in allen Fällen; `stdin=/dev/null` und Laufzeit unter einer Grenze; Sperre gehalten → Warten, rc 0 mit `settings.json`; Sicherungen bytegleich | Quellen bleiben unangetastet; beiseitegelegte Plugins in `plugins.beiseite/` (selbst Sicherung); Rückweg: **kopiert** die Plugins zurück (`plugins.beiseite/` bleibt bytegleich), entfernt nur, was laut Protokoll neu ist | F1.2 |
| **F1.4** WirePlumber (umgesetzt im Nachtlauf vom 05.12.2026, 7.2 Schritt 4) | `51-dms-audio-aliases.conf` → `51-alpe-…` umbenennen, `AudioService.qml` schreibt nur noch den neuen Namen, Eintrag der Ausnahmeliste fällt (Frist F1) | 7.2 Schritt 4, Nr. 73, 96 | nur alt, nur neu, beide, keine – danach höchstens eine; Rückweg stellt den alten Namen her (QML → Ladeprüfung) | alte Datei in `sicherung.tar.gz` (F1.2); Rückweg: Umbenennen zurück im aktuellen Stand | F1.3 |
| **F1.5** Sperrbildschirm KDE (Schritt 5), Standbild (umgesetzt im Nachtlauf vom 05.12.2026, 7.2 Schritt 5) | Nutzerkopie `org.alpe.desktop` **ohne Marke** ins Archiv, dann aus `~/.local/share/plasma/shells` entfernen; `lockscreen.sh install` mit dem Paket; `ShellPackage` nur bei Erfolg; Layout bleibt; Standbild aus dem Paket neben das Video des eingespielten Designs (beide Systeme) | 7.2 Schritt 5, Nr. 106 (iii), 139, 150 (8), 152 (9), (13) | ohne Paket erreicht der Umzug Schritt 5 nicht (Halt bei Schritt 3, F1.2b); mit Paket: Kopie im Archiv bytegleich, `ShellPackage` gesetzt; Kopie **mit** Marke bleibt; Standbild unter KDE **und Hyprland**, nur wo das Video liegt und das Bild fehlt; kein `alpe design apply` | Kopie in `sicherung.tar.gz`; Rückweg: namentlich aus dem Archiv zurück, `ShellPackage` wie vorher (aus dem Protokoll), ein vom Umzug kopiertes Standbild weg | F1.2, F1.2b |
| **F1.6** Kürzel KDE (Schritt 6; Teil im Umzug umgesetzt im Nachtlauf vom 05.12.2026, 7.2 Schritt 6) | Tasten der `dms-*`-Aktionen lesen (kglobalaccel, Ersatz `kglobalshortcutsrc`), ins Protokoll, `dms-*` sofort abmelden; die Shell meldet beim ersten Start noch angemeldete `dms-*` erneut ab, nur wenn das Protokoll Schritt 6 als fertig führt (Nr. 153 (1); eigener Commit nach dem Teil im Umzug), und setzt beim ersten Start als `alpe.service` die gemerkten Tasten, sobald `alpe-*` angemeldet ist, und vermerkt es; Befehle in Kürzeln nach der Tabelle 7.4 umschreiben (gemeinsames Modul mit F1.8); `kwinrc` `WindowClasses` | 7.2 Schritt 6, Nr. 44, 152 (4) | Reihenfolge der kglobalaccel-Aufrufe (Attrappe); eigene Tasten bleiben; eine Taste, die schon eine `alpe-*`-Aktion hält, wird nie doppelt vergeben; Vermerk der Shell im Protokoll | gelesene Tasten und alte Befehle im Protokoll, `kglobalshortcutsrc` im Archiv; Rückweg: `dms-*` wieder setzen, Befehle zurück | F1.1, F1.7 |
| **F1.7** Dienste (Schritt 7; umgesetzt im Nachtlauf vom 05.12.2026, 7.2 Schritt 7) | `dms.service` aus, `<ziel>.wants/dms.service` → `…/alpe.service`; Drop-ins aus `dms.service.d/` ins Archiv, dann entfernen; unter KDE `kde.conf` genau mit `DROPIN_INHALT` immer (eine vorhandene bleibt und wird genannt; Nr. 153 (2)); jede andere Zeile und ein eigener Bau nur genannt; `plasmashell` bleibt maskiert; Start/Stopp nur mit `--jetzt`, Terminal, Rückfrage | 7.2 Schritt 7, Nr. 120, 151 (1), 152 (3), (6), (7) | je Drop-in-Art; fremde Zeile genannt; `kde.conf` gleich `DROPIN_INHALT`; kein `start`/`stop` ohne `--jetzt`; kein Bau, kein `alpe entwicklung` | Drop-ins und Verweise im Archiv, Protokoll; Rückweg: `alpe.service` aus, Drop-ins und Verweise zurück, `dms.service` an, nur eine vom Umzug angelegte `kde.conf` weg | F1.2, F1.2b |
| **F1.8** Hyprland (7.4) | (a) `hypr/alpe.conf` samt Einbindung entfernen; `hypr/dms/` → `hypr/alpe/` (Kollisionen nach 7.4 Schritt 2, `*.vor-umzug`); Verweise `hypr/dms/` → `hypr/alpe/` in `.conf` **und `.lua`** (`require`, `dofile`); `exec-once … dms run` auskommentieren (startete 1.0 ohne systemd: zu `alpe start`, Nr. 154 (8)); Pfad der ältesten `hyprland.lua` unter `.dms-backups` ins Protokoll; (b) IPC-Ziele und Befehle nach der Tabelle 7.4 in `hyprland.lua`/`.conf`, eingebundenen Dateien, `hypr/alpe/*.lua`, `hypridle.conf`, `hyprlock.conf`; Layer-Namen, `environment.d`; eigene Regeln `DMS-RULE` → `ALPE-RULE` (Nr. 68) | 7.4, Nr. 2, 44, 57, 68, 75, 148 (5), 150 (8), 152 (10) | Lua- und conf-Baum; `binds.lua` mit `dms ipc call lock lock` → `alpe-dienst ipc call lock lock`; `.dms-backups/` und `*.vor-alpe` bytegleich; zweiter Lauf ändert nichts | je umgeschriebene Datei `*.vor-alpe-1.1` daneben **nur, wenn es sie noch nicht gibt**, dazu im Archiv; Rückweg: Zeilen laut Protokoll zurück, `ALPE-RULE` → `DMS-RULE` samt IDs im aktuellen Stand (7.7) | F1.2; (b) teilt das Modul mit F1.6 |
| **F1.9** Einbindungen (7.6; im Nachtlauf vom 05.12.2026 umgesetzt und abgenommen: eigener Schritt «Einbindungen» nach «Dienste», 7.2 Schritt 9 – F1.9a `b7ca478`/`34cecb6`, F1.9b `b09d7bd`, Auflagen R `1b71cc1`) | Einbindungen je Programm auf `alpe*`, `mimeapps.list`, eigene matugen-Vorlagen (`dank16` → `palette16`, Nr. 47), Autostart-Drop-ins `After=dms.service` → `alpe.service` | 7.6, Nr. 47, 48, 50, 59 | je Programm alt → neu, nach Rückweg wieder alt; nur wo die alte Einbindung steht | `*.vor-alpe-1.1` je Datei (nur wenn noch nicht da) und Archiv; Rückweg: zurück im aktuellen Stand | F1.2 |
| **F1.9c** matugen-Vorlagen (0.8 Nr. 154 (10), B3 (a); umgesetzt im Nachtlauf vom 06.12.2026 im Schritt «Einbindungen», 7.6) | eigene Vorlagen unter `$XDG_CONFIG_HOME/matugen/dms/configs/*.toml` (Vorgabe `~/.config`) nach `$XDG_CONFIG_HOME/matugen/alpe/configs` kopieren, in den dort genannten Vorlagen `dank16` → `palette16` (Nr. 47); nie in einen Git-Arbeitsbaum von 1.0 (Nr. 154 (10), B4) | 7.6, Nr. 47, 154 (10) | Kopie entsteht, Vorlagen umgeschrieben, nach Rückweg weg; Kollision mit vorhandener Datei unter `alpe/configs` | Archiv (Schritt 2; `~/.config/matugen` liegt dort ganz, samt `dms/configs`), `*.vor-alpe-1.1` je umgeschriebene Vorlage; Rückweg: Kopien weg, solange unverändert; die umgeschriebenen Vorlagen im aktuellen Stand zurück wie in F1.9b | F1.9 |
| **F1.10** Aufräumen (Schritt 9; geteilt im Nachtlauf vom 06.12.2026: **F1.10a** = Schritt 10 «Aufräumen» im Hinweg samt Marke `fertig` und Rückweg, umgesetzt; **F1.10b** = `alpe umzug aufraeumen [--check]`, Auftrag 1.2, umgesetzt) | Schritt 10: `~/.local/bin/alpe` von 1.0 ins Archiv, dann entfernen (`alpe.vorher`, `dms.vor-alpe` bleiben und werden genannt), ebenso `dev.duxlabs.shell.desktop`; der Bau von 1.0 – `~/.local/bin/dms` von `backend.sh` und `~/.local/lib/alpe/{alpe,alpe.prev}` (nie `alpe-dienst` mit `entwicklung.conf`) – geht erst mit `alpe umzug aufraeumen` (Option (c), T3 zu F1.10b); `aufraeumen` entfernt auch die auskommentierten Zeilen mit der Marke `alpe-umzug 1.1:` (7.4, Nr. 154 (8)); **nur anzeigen:** `pacman -Rs --print dux-shell dux-gop` bzw. `dnf remove --assumeno dms dms-cli dgop`, `IgnorePkg`, fremde COPRs mit `quickshell`/`matugen`/`kora`; Marke `fertig`; `alpe umzug aufraeumen` (entfernt nur, was laut Protokoll umgezogen ist, nach Rückfrage; Sicherungen, fremde Plugins und `.repos` bleiben; `~/.config/dms` bleibt, solange darin etwas liegt; Kopien mitgelieferter Plugins unter `~/.config/dms/plugins` nach den IDs im Protokoll, Nr. 153 (7); `~/dux-shell` nur genannt); Status ohne `--jetzt` (fertig im selben Lauf; entschieden (c), 0.8 Nr. 155 (10), aus 7.2 Schritt 9, umgesetzt mit F1.10b: der Bau geht erst mit `aufraeumen`); **geparkt bis Umzug-Ende (Nr. 152):** die Orte von 1.0 in `BACKUP_PATHS` (B1 zu N1) | 7.2 Schritt 9, Nr. 141, 148 (5), 150 (8), 151 (7), 152 (5) | Pakete nur gezeigt (Fallen für `sudo`, `pacman -R…`); `alpe.vorher` bleibt; `alpe-dienst` mit Drop-in bleibt | entfernte Verweise/Dateien im Archiv; Rückweg: namentlich aus dem Archiv zurück (solange `dux-shell` installiert ist) | F1.2–F1.9 |
| **F1.11** Rückweg `--zurueck` | ganzer Rückweg: namentlich zurückspielen wie `aus_archiv` – das Archiv wird nie als Ganzes entpackt, was nach dem Umzug geändert wurde, bleibt (berichtigt im Nachtlauf vom 06.12.2026, Auftrag 1.3) –, nie über Sicherungen (gleiche Liste wie `alpe restore`), Protokoll rückwärts, `ALPE-RULE` → `DMS-RULE` und IDs, WirePlumber, Kürzel, Hyprland, Einbindungen, Plugins; am Ende die Liste 7.7; danach zweite Generation möglich | 7.2 «Rückweg», 7.7, Nr. 57, 58, 152 (12) | Byte für Byte Ausgangsbaum (ausser Liste 7.7, auch ohne die eigenen Sicherungen des Umzugs; Ordnerzeiten nur innerhalb der Bäume `…/alpe`, Nr. 153 (9)); Regel nach dem Umzug geändert/angelegt → mit `DMS-RULE` und alten IDs; Sicherungen bytegleich; neuer Umzug danach → zweite Generation, erste unverändert | – | F1.3–F1.10 |
| **F1.12** Übergang `install.sh`, Auslöser | schlankes `install.sh` (7.1): steht ein Umzug an (`alpe umzug --offen`), übergibt es an `alpe update --ohne-pull` (Paket nach Rückfrage, dann `alpe umzug`), aus `bootstrap.sh` heraus (`ALPE_NO_RESTART`) nur der Hinweis und 1 (CD1); sonst Hinweis; behebt den Abbruch unter KDE ohne Sperrpaket und das Überschreiben von `alpe.vorher` (Nr. 149 (9), 151 (7)); `alpe update` im Repository von 1.0 ohne Entwicklungsmodus → Paket nach Rückfrage, dann Umzug; Hinweise in `einrichten`, `kde ein`, `doctor` (auch auf eine eingeschaltete Unit von 1.0 unter Hyprland); `make install` mit `PREFIX` im Home bricht ab, wenn `~/.local/bin/alpe` nicht von `make install` stammt, ausser mit Schalter | 7.1, Nr. 150 (4), 151 (7), 152 (2), (11), (14) | Weg von 1.0 (`git pull` + `install.sh`) mit Attrappen bis zum fertigen Umzug; ohne 1.0 nur Hinweis; `make install` mit fremdem `~/.local/bin/alpe` bricht ab | wie F1.2 | F1.1–F1.11 |
| **F1.13** Texte und Plan (geteilt im Nachtlauf vom 06.12.2026: **F1.13a** = Ausgabe und Abschluss nach Auftrag 1.5 a–e – Meldungen unter der Schrittzeile (auch im Rückweg; ein erzwungener Abbruch gibt sie noch aus), «Nächste Handgriffe» nummeriert, Drop-ins von 1.0 als «Startbefehl von 1.0, entfällt – 1.1 startet aus dem Paket», Farbdatei-Hinweise nur bei genannter Datei, jede Plugin-ID einmal je Liste, `lockscreen.sh`-Ausgabe eingerückt; dazu CC3 zu F1.11 (`rueckweg_liste` nach 7.7) und T7 zu F1.12 (Grund einmal; `--offen` nach einem Rückweg); **F1.13b** = das Übrige dieser Zeile, umgesetzt: `alpe umzug --auskunft aufraeumen|hyprland-sicherung` (nur lesend) für `doctor` (erinnert an `aufraeumen`) und `alpe entfernen --alles` (nennt die älteste `hyprland.lua` aus dem Protokoll), Hinweis in `maclock.sh undo` nach einem Umzug, `docs/technik.md` mit «Umzug von 1.0 auf 1.1» samt Hinweisen zu Anmeldeklang und Standbild, Plan 7.2/7.6 nach dem Umgesetzten) | Plan 7.x nach dem Umgesetzten, `docs/technik.md`, Hinweise zu 1.1 (Anmeldeklang Nr. 116, Standbild Nr. 106), `maclock.sh undo`-Hinweis (Nr. 149 (9)), `doctor` erinnert an `alpe umzug aufraeumen`; `alpe entfernen --alles` nennt den Pfad der ältesten `hyprland.lua` aus dem Protokoll (Nr. 152 (10)); **geparkt bis Umzug-Ende (Nr. 152), nicht Teil des Stücks:** die weiteren Sicherungsstellen (`maclock.sh`, `gtk.sh`, `Sicherungen.js`, `deployer.go`) | Nr. 152 (10) | Namensprüfung, Texte | – | alle |

**Reihenfolge:** F1.0 → F1.1 → F1.2 → F1.2b → F1.3 → F1.4 → F1.5 → F1.7 → F1.6 → F1.8 → F1.9 → F1.9c → F1.10 →
F1.11 → F1.12 → F1.13, danach Halt. 15 Stücke, alle einzeln geprüft; F1.3 und F1.8 (a/b) werden sich
voraussichtlich teilen – rund 16–18 Prüfrunden. Nach F1 an der Shell-Sperre am Mac zu beurteilen
(Passwortfeld, Streifen; Abschnitt 10, F1) – kein Stück, Liste der echten Tests.

### 7.11 Reines DMS von Alpe 1.0 unterscheiden (Nachtlauf vom 09.12.2026, Teil 3; 0.8 Nr. 157 (6))

Anlass: Erhebung 4.1 des Nachtlaufs vom 08.12.2026 (lokaler Bericht): `get.sh`, `alpe start` (`--nur-dateien`), `alpe umzug
--offen`/`--check` und `alpe umzug` behandelten einen Rechner mit reinem DMS (Einstellungen, Paket und eingeschaltete Unit von
DMS, nie Alpe) als Alpe 1.0 – Halt mit «alpe update», stille Übernahme der Einstellungen, voller Umzug samt Rat zum Entfernen
der Pakete von DMS.

**Begriffe** (gelten für `befund()`, `get.sh`, `alpe start`, `--offen` und `alpe doctor`):
- **Spuren von DMS**: `~/.config/dms/settings.json`, ein Paket von DMS (Arch `dux-shell`, `dux-gop`, auch über `%PROVIDES%`;
  Fedora `dms`, `dms-cli`, `dgop`), `dms.service` eingeschaltet (`*.wants/dms.service`), Drop-ins `dms.service.d/*.conf`.
  Für «Alpe 1.0» in `befund()`/`offen_grund()` (D3.3) und für den Weg (c) in `get.sh` (D3.6) zählen die Spuren **ohne** Pakete,
  wie bisher `erkannt` (Nr. 156 (2)); Pakete allein entscheiden nur zwischen «dms» und «» (etwa in `alpe doctor`) – sonst hätte
  ein Rechner mit nur einem Paket und `~/dux-shell` plötzlich einen offenen Umzug (A3 der Prüfung zur Aufteilung).
- **Merkmale von Alpe 1.0** – die eine Liste `MERKMALE_10` in `tools/umzug.py`. `get.sh` führt eine Kopie derselben Liste, weil
  es vor dem Paket läuft (ohne `tools/umzug.py`); ein Vergleichstest hält beide gleich (wie die Paketliste seit F2.2). Gelesen
  aus `install.sh`, `bootstrap.sh`, `tools/backend.sh` und `plugins/` von v1.0:
  1. ein Drop-in an `dms.service`: `dms.service.d/zz-alpe-name.conf` (von `install.sh`), `alpe.conf` (von `bootstrap.sh`),
     `zz-alpe-backend.conf` (von `tools/backend.sh use alpe`, das `bootstrap.sh --build-backend` aufruft);
  2. eine Marke unter `~/.config/alpe/`: `kopfleiste-eingerichtet`, `titelleisten-eingerichtet-2` (von `install.sh`). Andere
     Dateien dort (`pakete`, `design-eingespielt`, `hyprlock.conf`, `design-sicherung/`) sind kein Merkmal, weil 1.1 sie auch
     schreibt – und damit die zwei Marken eines bleiben, schreibt 1.1 sie nicht mehr (D3.2);
  3. `~/.local/bin/alpe` als Verweis, dessen Ziel auf `/tools/alpe` endet (nach `tools/backend.sh use alpe` bzw. `use system`
     zeigte er bei 1.0 auf `~/.local/lib/alpe/alpe` bzw. das Paket – dann treffen Merkmal 1 und 6);
  4. ein Alpe-Plugin unter `~/.config/dms/plugins`, erkannt an der ersten Angabe `"id": "…"` in `plugin.json` (zeilenweise,
     in beiden Fassungen gleich gelesen, nie der Ordnername): `alpeMeteoSwiss`, `alpeRadar`, `alpeSport` (die drei IDs von
     v1.0 als feste Liste);
  5. `~/.config/hypr/alpe.conf`;
  6. das Repository `~/alpe` (Ordner mit `.git`) bzw. der Ordner `~/dux-shell`.
- **Alpe 1.0**: Spuren von DMS **und** mindestens ein Merkmal. **DMS erkannt**: Spuren von DMS ohne Merkmal. Sonst nichts.
- **Regel: 1.1 legt kein Merkmal an.** Merkmal 2 schreibt heute `alpe einrichten` von 1.1 (`tools/einrichten.sh`: Proton VPN
  und Titelleisten) – ab D3.2 unter neuen Namen, die alten gelten weiter als «schon eingerichtet» (sonst liefe nach einem
  Umzug von 1.0 nochmals «titelleisten aus»). `alpe einrichten` unter Hyprland legt nie `hypr/alpe.conf` an (gilt auch für
  Teil 4). **Grenze bis zum Entscheid (Frage B unten):** der Weg ohne Paket (`get.sh --aus-quelle`) klont nach `~/alpe` und
  legt `~/.local/bin/alpe → ../share/alpe/tools/alpe` an (Merkmal 6 bzw. 3) – ein solcher Rechner mit DMS daneben hiesse
  «Alpe 1.0». **Seit D3.7 aufgehoben** (Entscheid (c), Nachtrag zu Nr. 157 (11); unten).

**Verhalten bei «DMS erkannt»** (Nr. 157 (6)): `alpe umzug --offen` meldet keinen anstehenden Umzug (1); `alpe umzug
--nur-dateien` übernimmt nichts und sagt es, `alpe start` startet mit Werkseinstellungen; `get.sh` hält nicht als 1.0 an,
sondern erklärt in einem Absatz, dass Alpe neben DMS installiert wird, DMS unberührt bleibt und nicht beide Shells zugleich
laufen sollen, nennt bei eingeschaltetem `dms.service` die Befehle zum Ausschalten – `systemctl --user disable dms.service`
(wirksam beim nächsten Anmelden; mit `--now` endete die laufende Oberfläche von DMS sofort), unter Hyprland dazu die
Startzeilen `exec-once … dms run`, die `get.sh` schon sucht; `alpe.service` trägt `Conflicts=dms.service` – und fährt nach
Rückfrage fort (ohne Terminal nur gezeigt, Rückgabewert 1; Probelauf gezeigt, 0); ist `alpe-shell` schon installiert, kein Halt
«von Alpe 1.0 liegt noch» und kein Rat, die Pakete zu entfernen, sondern ein Hinweis «DMS erkannt»; `--aus-quelle` war bei «DMS
erkannt» bis zum Entscheid über die Merkmale 3 und 6 gesperrt (K16 der Prüfung zu D3.6); seit D3.7 (Entscheid (c)) nicht mehr –
`~/alpe` von 1.1 und sein Verweis zählen nicht als Merkmale, der Rechner heisst danach weiter «DMS erkannt». `alpe einrichten` und `alpe kde ein` halten nicht mehr an, weil
`~/.config/dms/settings.json` ohne `~/.config/alpe/settings.json` liegt – nur noch bei «Alpe 1.0». `alpe umzug` (auch
`--check`) läuft nur mit dem Schalter `--von-dms`, der volle Umzug nur am Terminal nach Rückfrage, nennt die Pakete «Pakete von
DMS» und rät nicht zu ihrem Entfernen; der Rückweg bleibt wie bei 1.0; `alpe umzug aufraeumen` lässt nach einem Umzug von DMS
die Quellen von DMS (`~/.config/dms`, `~/.local/state/dms`, `~/.cache/dms`) liegen und nennt sie nur. `alpe doctor` nennt «DMS
erkannt – Alpe läuft daneben» statt des Rats, Pakete von 1.0 zu entfernen. `alpe entfernen` (auch `--alles`) lässt bei «DMS
erkannt» die Ordner von DMS und ein laufendes `dms.service` unberührt. **Seit 0.8 Nr. 158** (umzusetzen im Nachtlauf vom
10.12.2026, Teil 2; unten, «Entscheide nach dem Halt auf `59fe68a`»): (3) `alpe kde ein` schaltet `dms.service` unter KDE
weiter aus, aber `alpe kde aus` und `alpe entfernen` schalten es bei «DMS erkannt» wieder ein, wenn es vorher an war –
«DMS bleibt unberührt» gilt also bis auf diesen Weg hin und zurück, den `get.sh` so nennt; (4) die Drop-ins an `dms.service`
bleiben beim Umzug von DMS stehen; (6) `alpe doctor` warnt auch bei nur eingeschaltetem `dms.service`.

**Bestehende Tests mit Spuren von DMS ohne Merkmal** (Prüfung zur Aufteilung, N5; keine Prüfung wird abgeschwächt): Jeder
Test, der heute mit nur `~/.config/dms/settings.json` (bzw. Paket oder Unit) «Alpe 1.0» erwartet, bekommt im Stück, das das
Verhalten umschaltet, ein Merkmal von 1.0 und bleibt ein Test für 1.0; für denselben Fall ohne Merkmal kommt ein neuer Test
für «DMS erkannt» dazu. Das Merkmal darf den geprüften Weg nicht ändern (A4: eine Marke `kopfleiste-eingerichtet` überspränge in
`test_einrichten.py` den Schritt Proton VPN) – je Test ein Merkmal, das für diesen Test neutral ist; kein Merkmal ist überall
neutral (`~/dux-shell` erscheint in `befund()` als «Shell-Code von 1.0» und hängt an der geparkten Frage zu Merkmal 6, ein
Drop-in ist zugleich Spur und wird im Schritt «Dienste» entfernt) – die Neutralität je Test zeigt der Bericht des Stücks. Betroffen nach Durchsicht: `tests/test_get.py`
(Halte bei 1.0, Weg (c), nur Pakete), `tests/test_alpe_befehl.py` (`alpe start`, doctor), `tests/test_einrichten.py`,
`tests/test_kde_sitzung.py`, `tests/test_umzug_pruefen_bis_dateien.py` (`--nur-dateien`), `tests/test_umzug_aufraeumen_rueckweg.py`
(`--offen`, Auskünfte); die Zuordnung je Fall steht im Bericht des Stücks.

**Stücke** (jedes einzeln geprüft, das nächste erst nach dem Urteil; Punkt 2.2 vom 04.12.2026 gilt für jedes). Die Wege der
Erhebung 4.1: 1 = `get.sh --check`, 2 = `alpe umzug --offen`, 3 = `alpe start` (`--nur-dateien`), 4 = `alpe umzug --check` und
`alpe umzug`.

| Stück | Inhalt | Tests |
|---|---|---|
| **D3.1** Merkmale an einer Stelle (ohne neues Verhalten) | `MERKMALE_10`, `merkmale_10()` und `--auskunft merkmale` (nur lesend, je Merkmal eine Zeile) in `tools/umzug.py`; `befund()` bekommt `spuren`, `merkmale` und `art` («1.0», «dms», «») – `erkannt` behält seine Bedeutung bis D3.3; `get.sh` mit `merkmale_10()` derselben Liste, im Probelauf eine Zeile «Merkmale von Alpe 1.0: …»; Testbäume in `tests/umzug_baeume.py`: «reines DMS» (Arch mit Paket `dux-shell`; Einstellungen, Session unter `~/.local/state/dms`, Unit eingeschaltet; Fedora mit `dms` erst in D3.3, weil `art` bis dahin keinen Nutzer hat) und auf dieser Grundlage je ein Baum mit genau einem Merkmal: die drei Drop-ins einzeln, die zwei Marken einzeln, der Verweis `~/.local/bin/alpe`, je Plugin-ID ein Plugin, `hypr/alpe.conf`, `~/alpe`, `~/dux-shell` | Vergleichstest: Liste aus `get.sh --check` gleich `--auskunft merkmale` in jedem verglichenen Baum (gezählt; die Bäume decken `MERKMALE_10` und `PLUGIN_IDS_10` des Werkzeugs ganz ab); die Bäume von 1.0 haben die erwarteten Merkmale (KDE 11 mit `zz-alpe-backend.conf`, Hyprland 12 mit `alpe.conf` und `hypr/alpe.conf`) und `art` «1.0»; jeder Ein-Merkmal-Baum «1.0»; reines DMS «dms»; ohne Spuren «» (diese Tests zeigen kein Fehlverhalten vom 08.12., auf dem Vorgänger rot, weil Liste und Auskunft fehlen) |
| **D3.2** 1.1 legt kein Merkmal an | `tools/einrichten.sh` schreibt seine Marken unter neuen Namen (`~/.config/alpe/kopfleiste-eingerichtet-1.1`, `titelleisten-eingerichtet-1.1`, wie die eigene Marke `kuerzel-eingerichtet`) und liest die alten als «schon eingerichtet»; `alpe entfernen`, `alpe restore` und der Umzug kennen die neuen Namen, wo sie die alten kennen | auf den DMS-Bäumen (KDE und Hyprland, mit `protonvpn-app` als Falle im PATH – nur über `command -v` gesehen, nie aufgerufen) **mit** `~/.config/alpe/settings.json` (sonst hält `einrichten.sh` bis D3.3 vorher an) entstehen nach `alpe einrichten` weder `kopfleiste-eingerichtet` noch `titelleisten-eingerichtet-2`, `--auskunft merkmale` bleibt leer (rot auf D3.1 bzw. an den Dateien auf `147cb51`, A1); nach einem Umzug von 1.0 läuft «titelleisten aus» nicht nochmals; `test_einrichten.py` auf die neuen Namen |
| **D3.3** Umzug, Start und Einrichten bei «DMS erkannt» | `erkannt` heisst jetzt «Alpe 1.0»; `offen_grund()` (`--offen` 1), `--nur-dateien` übernimmt nichts (Meldung endet wie die bisherige mit «Alpe startet mit Werkseinstellungen», `tools/alpe` start erkennt beide), `alpe start` startet; `tools/einrichten.sh` und `tools/kde-sitzung.sh` halten nur bei «Alpe 1.0» an; `alpe umzug`/`--check` ohne `--von-dms`: Hinweis, nichts geändert (1); `alpe doctor`: «DMS erkannt», Pakete «von DMS» ohne Rat; bestehende Tests nach der Regel oben; Fedora (K4 der Prüfung zu D3.1): Paketwurzel und Baum «reines DMS» unter Fedora, `art` zählt dort die Pakete von DMS an einer Datei des Pakets unter der Wurzel (`dms`: `/usr/lib/systemd/user/dms.service`, `dms-cli`: `/usr/bin/dms`, nach `distro/fedora/dms.spec`; `dgop`: `/usr/bin/dgop`, nach `dgop.spec` im Repository von dgop, U1 der Prüfung zu D3.2) – ohne `rpm` im Umzug; dazu `--auskunft art` (nur lesend, ohne Platz und Archiv) für `einrichten.sh`, `kde-sitzung.sh` und `alpe doctor`; ist die Art nicht zu bestimmen, halten die zwei Skripte wie bisher an; mit diesem Stück K6 (Anker: die Marken von 1.1 entstehen auf den DMS-Bäumen), K7 (statischer Vergleich der Liste in `get.sh` mit `MERKMALE_10`) und G1 (Gegenprobe zur Bedingung mit den alten Marken) der Prüfung zu D3.2 | Wege 2, 3 und 4 (`--check`) auf den DMS-Bäumen rot auf `147cb51`; `alpe einrichten`/`kde ein` auf dem DMS-Baum; die Bäume von 1.0 unverändert |
| **D3.4** `alpe umzug --von-dms` | `--check --von-dms` zeigt; der volle Umzug nur am Terminal nach Rückfrage («Die Einstellungen von DMS übernehmen?»), ohne Terminal 2; Protokoll vermerkt `quelle: dms`; Texte «Pakete von DMS», kein Rat zum Entfernen (Schritt 10, «Nächste Handgriffe»); `aufraeumen` lässt die Quellen von DMS liegen; Rückweg wie bei 1.0; der DMS-Baum unter Hyprland bekommt, was `dms setup` anlegt (`hyprland.lua`, `hypr/dms/*.lua`, Sicherungen unter `hypr/.dms-backups/<Zeit>/`; K5 der Prüfung zu D3.1), damit der Vergleich der Sicherungen etwas prüft; T3 der Prüfung zu D3.3: (a) `--nur-dateien` bei vorhandener Generation ohne Merkmal (nach `--von-dms` und Rückweg übernähme `alpe start` sonst die Einstellungen von DMS ohne Rückfrage, während `--offen` keinen Umzug meldet) und (b) eine schon vorhandene eigene `~/.config/alpe/settings.json` von Alpe vor `--von-dms` – beides regeln und testen. **Geregelt (D3.4):** eine neue Generation mit «quelle: dms» nur nach der Rückfrage; eine angefangene setzt jeder Aufruf von `alpe umzug` ohne neue Frage fort (die Zustimmung steht im Protokoll); (a) `--nur-dateien` übernimmt ohne Merkmal nur bei einer laufenden oder fertigen Generation, sonst (keine oder eine zurückgenommene) «DMS erkannt», nichts übernommen; (b) eine schon vorhandene eigene `~/.config/alpe/settings.json` bleibt (Kollision wie bei 1.0, nie überschrieben), der Probelauf und die Rückfrage nennen das; `--von-dms` auf einem Rechner mit 1.0 1, ohne Spuren 0, mit `--zurueck`/`--nur-dateien`/`aufraeumen`/Auskünften 2; nur Pakete von DMS ohne Einstellungen (T8, K12 der Prüfung zu D3.4): `art` «dms», ohne Schalter Hinweis (1), mit `--check --von-dms` ein Umzug ohne Dateien (0) – der volle Umzug schaltet dann nur, was es gibt (Units, Hyprland); Schritt 10 nennt nach einem Umzug von DMS `~/.local/bin/alpe` und `dev.duxlabs.shell.desktop` nur, entfernt sie nie (K11) | Weg 4 (voller Umzug) auf dem DMS-Baum; Punkt 2.2 (Sicherungen vor/nach mit sha256, Inode, Zeit; Probelauf; Abbrüche mit Fortsetzen; Rückweg) mit dem DMS-Baum |
| **D3.5** `alpe entfernen` bei «DMS erkannt» | `--alles` leert die Ordner von DMS nur bei «Alpe 1.0»; ein laufendes `dms.service` wird bei «DMS erkannt» nicht angehalten, nur genannt (vor `get.sh`, damit dessen Zusage «DMS bleibt unberührt» erst erscheint, wenn sie stimmt – A2). **Umgesetzt (D3.5, nach N1/N2 der Prüfung):** `entfernen.sh` fragt vor jeder Änderung `alpe umzug --auskunft art` und, ohne Spuren, `--auskunft merkmale`. Die Ordner von DMS und `dms.service` gehören nur dann zu Alpe (leeren bzw. anhalten wie bisher), wenn die Art «1.0» ist oder es keine Spuren, aber ein Merkmal gibt (Reste von 1.0, etwa nach `alpe umzug aufraeumen`). Bei «dms», bei keinen Spuren ohne Merkmal (DMS schreibt `settings.json` erst beim ersten Speichern) und wenn die Art nicht zu bestimmen ist, bleiben sie unberührt und werden genannt; `dms.service` nur lesend abgefragt (`is-active`, `is-enabled`). `kde-sitzung.sh` bestimmt dasselbe selbst (`dms_zu_10`, auch bei `alpe kde aus` direkt; `ALPE_DMS_LASSEN` von `entfernen.sh` geht vor): `aus` schaltet die Unit dann nicht aus, `plasma-jetzt` hält nur `alpe.service` an, `status` und `ein` nennen sie «DMS»; `ein` schaltet sie bis zum Entscheid über die geparkte Frage B (Option (a)) weiter aus und nennt den Befehl zum Wiedereinschalten – **entschieden (b), 0.8 Nr. 158 (3)**: `ein` hält den Zustand vorher fest, `aus` und `alpe entfernen` stellen ihn bei «DMS erkannt» wieder her (unten, «Entscheide nach dem Halt auf `59fe68a`») | `alpe entfernen --alles` auf dem DMS-Baum: Ordner von DMS byte- und inodegleich, kein `systemctl` an `dms.service` (vorher rot) |
| **D3.6** `get.sh` bei «DMS erkannt» | der Absatz, die Befehle zum Ausschalten, Rückfrage; mit installiertem `alpe-shell` Hinweis statt Halt bzw. Rat zum Entfernen; `--aus-quelle` bis zum Entscheid über die Merkmale 3 und 6 gesperrt (K16 der Prüfung zu D3.6; seit D3.7 aufgehoben); nach dem Paket weiter `alpe umzug --offen` (dann 1); `docs/plan/echte-tests.md`: ein Punkt für einen Rechner mit reinem DMS (VM), vom Snapshot «frisch» aus – Rechner, auf denen ein früherer Stand von `phase-a` `alpe einrichten` ausführte (PC, Mac, ältere VM-Stände), tragen die alten Marken und zählen als 1.0 (U5 der Prüfung zu D3.2); T1 der Prüfung zu D3.3: zwischen D3.3 und D3.6 weicht `get.sh` bei reinem DMS vom Umzug ab (hält als 1.0 an, während `alpe umzug --offen` 1 sagt) – D3.6 schliesst das und erweitert den Abgleich K2 zu F2.2 in `tests/test_get.py` auf die Bäume mit einer Spur **ohne** Merkmal (beide: kein Halt als 1.0). **Umgesetzt (D3.6):** «DMS erkannt» in `get.sh` = Spuren oder Pakete von DMS ohne Merkmal (wie `_art()`); Absatz «DMS erkannt, aber kein Merkmal von Alpe 1.0» mit `systemctl --user disable dms.service` (ohne `--now`, mit Grund), unter Hyprland den Startzeilen von DMS (Schritt 4 kommentiert sie nach Rückfrage aus, zurück mit `--zurueck-start`), unter KDE dem Satz, dass Schritt 4 (`alpe kde ein`) `dms.service` ausschaltet (T14 der Prüfung zu D3.5, bis zum Entscheid über die geparkte Frage; seit 0.8 Nr. 158 (3) ohne Einschränkung samt dem Weg zurück über `alpe kde aus` bzw. `alpe entfernen`), und dem Hinweis auf `alpe umzug --von-dms`; Rückfrage «Alpe neben DMS installieren?» nur am Terminal (ohne Terminal 1, «n» 1, Probelauf gezeigt und weiter); mit installiertem `alpe-shell` nur «Hinweis». Mit diesem Stück K14 (`ALPE_DMS_LASSEN` wirkt nur als «1») und K15 (die Regel «gehört zu Alpe 1.0» als `alpe umzug --auskunft zu-10` an einer Stelle, `entfernen.sh` und `kde-sitzung.sh` fragen dort) der Prüfung zu D3.5N sowie T16 (`alpe umzug aufraeumen` rät nach einem Umzug von DMS nicht zum Entfernen der Pakete) | Weg 1 (`get.sh --check`) auf den DMS-Bäumen rot auf `147cb51`; die Halte bei 1.0 unverändert |
| **D3.7** Merkmale 3 und 6 am Aufbau (nach D4.5; Fortsetzung des Nachtlaufs, Entscheid (c)) | `baum_wie_10()` und `zweig_alpe()` in `tools/umzug.py`, `MERKMALE_10`: `~/alpe` (Repository wie 1.0), `~/dux-shell` (Zweig alpe), `~/.local/bin/alpe` (Ziel in einem Baum wie 1.0); dieselbe Regel in der Kopie in `get.sh`; Sperre K16 von `--aus-quelle` aufgehoben; die Testbäume von 1.0 bekommen `BASE` und einen Patch | Vergleichstest mit Gegenfällen (Repository von 1.1 samt Verweis, Verweis von `--aus-quelle`, gemischter Baum, ohne Patch, anderer Zweig, ohne `.git`) und Positivfällen (`gitdir:`, Aufbau von 1.0); `get.sh --aus-quelle` neben DMS baut und der Rechner heisst danach «DMS erkannt»; `alpe entfernen --alles` lässt danach die Ordner von DMS |

6.4 (Halt bei 1.0), 7.1 (Auslösen) und 7.2 Schritt 1 (Erkennung) gelten mit diesen Begriffen; dort steht ein Verweis hierher.

**Entscheide nach dem Halt auf `59fe68a`** (0.8 Nr. 158; die geparkten Fragen zu D3.1, D3.3, D3.4 und D3.5; umgesetzt im
Nachtlauf vom 10.12.2026, Teil 2, je ein Stück mit einem Test, der vorher das bisherige Verhalten rot zeigt – Hashes in
Nr. 158):
- **(3) `alpe kde ein`/`aus` bei «DMS erkannt», (b)** (einzeln geprüft, Punkt 2.2 vom 04.12.2026 ganz):
  - `ein` hält vor der ersten Änderung den Zustand vorher in einer Datei fest: `dms.service` eingeschaltet oder nicht,
    plasmashell maskiert oder nicht. Die Datei entsteht über Temp-Datei und Umbenennen; ein weiteres `ein` überschreibt sie
    nicht.
  - `aus` und `alpe entfernen` stellen bei «DMS erkannt» diesen Zustand wieder her (`dms.service` wieder einschalten, wenn es
    vorher an war; plasmashell maskiert lassen, wenn es vorher maskiert war) und entfernen die Datei erst danach.
  - Der Ort der Datei übersteht `alpe entfernen --alles`, bis wiederhergestellt ist, und steht in den Schutzlisten, wo nötig.
    Ort und Listen nennt der Bericht des Stücks vor der Prüfung des Codes; der Plan-Commit am Schluss trägt sie hier nach.
    Zu prüfen (Prüfung zu Teil 0, T6): `SICHERUNGEN` in `tools/entfernen.sh`, `SCHUTZ_NAMEN` in `tools/umzug.py`,
    `BACKUP_SKIP` und `RESTORE_SKIP` in `tools/alpe` (sonst überschriebe `alpe restore` die Datei mit einem alten Stand), bei
    Bedarf `tools/namen-ausnahmen.txt`. `--alles` leert `~/.config/alpe` und `~/.local/state/alpe`.
  - Die Prüfung der Zeile D3.5 («kein `systemctl` an `dms.service`») heisst danach: ohne Zustandsdatei keiner; mit «vorher
    an» genau ein `enable`.
  - **Umgesetzt** (Nachtlauf vom 10.12.2026, Stück (3), `aea064c`, Nachbesserung `b6fac9a`, Auflagen `f3d1275`,
    `c5ebd75`; `kde.conf` seither ebenfalls über Temp-Datei und `ln`): Datei `~/.config/alpe/kde-vorher`
    (`dms.service=an|aus|unbekannt`, `plasmashell=maskiert|zugelassen|unbekannt`, `zu10=ja|nein`), angelegt über eine
    Temp-Datei und `ln` (nie überschreibend). Wiederhergestellt wird nur, wenn `dms.service` bei `ein` und bei `aus` nicht zu
    Alpe 1.0 gehört (`zu10=nein`; «DMS erkannt» hier: Art «dms», keine Spuren ohne Merkmal oder nicht zu bestimmen –
    dieselbe Regel `--auskunft zu-10`, nach der `aus` die Unit schon bisher stehen liess). Wirkt `ein` schon (Stand vor der
    Datei), heisst der Zustand «unbekannt», und `aus` verhält sich wie bisher. Schutzlisten: `SICHERUNGEN` (`entfernen.sh`),
    `BACKUP_SKIP` und `RESTORE_SKIP` (`tools/alpe`); für den Umzug eine Ausnahme mit Grund im Test F1.11 (der Umzug ändert
    die Datei nie). **Zusatz** (über den Wortlaut hinaus, Folge mit E4.12a): bleibt plasmashell maskiert und ist
    `dms.service` eingeschaltet, starten `aus --jetzt` und `plasma-jetzt` (am Schluss von `alpe entfernen`) DMS statt
    Plasma; ist keine andere Oberfläche eingeschaltet, halten sie Alpe nicht an (läuft bis zum Abmelden).
  - **Offen (B, geparkt):** «wieder einschalten» ist nur ja/nein über `enable` (Verweise nach `[Install]`); eigene
    Verweise über `add-wants` an andere Ziele kommen nicht zurück.
  - Bei «Alpe 1.0» bleibt alles wie bisher (die Unit von 1.0 wird ausgeschaltet und nicht wieder eingeschaltet).
  - `get.sh` sagt danach unter KDE ohne Einschränkung, was mit `dms.service` geschieht (Schritt 4 schaltet es aus) und wie es
    zurückkommt (`alpe kde aus` bzw. `alpe entfernen` schalten es wieder ein).
- **(4) Drop-ins an `dms.service` bei `--von-dms`, (b)** (einzeln geprüft, Punkt 2.2 ganz): Bei «quelle: dms» bleiben die
  Drop-ins `dms.service.d/*.conf` im Schritt «Dienste» stehen – kein Entfernen (das Archiv des Umzugs enthält sie weiter als
  Kopie: `dms.service.d` steht ausdrücklich in `archiv_quellen`, weil der Weg von 1.0 sie braucht). Übernommen wird nur eine Zeile `QT_QPA_PLATFORMTHEME=kde` nach
  `alpe.service.d/kde.conf`, wie bei 1.0; jede andere Zeile nennen Probelauf und Umzug. Bisher (bis zum Entscheid (a)) kamen
  sie ins Archiv und wurden entfernt. **Umgesetzt** (Nachtlauf vom 10.12.2026, Stück (4), `0415fd7`, Auflagen `698cf23`):
  im Plan des Schritts je Drop-in
  `bleibt`; der Rückweg nimmt solche nie aus dem Archiv; der Satz vor der Rückfrage (`VON_DMS_UMFANG`) sagt es. Ein Plan
  ohne `bleibt` (vor Nr. 158 (4) geplant) wird mit der alten Bedeutung fortgesetzt und zurückgenommen (der Probelauf zeigt
  dann trotzdem «bleibt stehen»); die Kopie im Archiv hält auch einen älteren Stand stimmig. Nicht getestet: Hyprland mit
  Drop-ins an `dms.service`, ein alter Plan ohne `bleibt`, Abbrüche im Rückweg mit `bleibt` (Stellen unverändert).
- **(5) Eigene `~/.config/alpe/settings.json` vor `--von-dms`, (a):** bleibt, wie in D3.4 umgesetzt.
- **(6) `alpe doctor`, (b):** warnt bei «DMS erkannt» auch bei nur eingeschaltetem `dms.service` (nicht erst bei laufendem),
  mit `systemctl --user disable dms.service`, und nennt unter Hyprland die Startzeilen von DMS wie `get.sh`. Umgesetzt
  (`b1f5b7c`, `c319f36`, Nr. 158). **Offen (Nachtlauf vom 11.12.2026, Teil 5): doctor entdoppelt nicht – nach dem
  Zusammenführen.** `alpe doctor` nennt unter Hyprland die Startzeilen von DMS über `grep -R` (folgt Verweisen in jeder
  Tiefe, entdoppelt nicht); `get.sh` (`startzeilen_dateien`) betritt Ordner-Verweise genau eine Ebene tief, entdoppelt über
  `realpath` und zieht den direkten Pfad vor. Darum kann doctor dieselbe Datei doppelt und Dateien nennen, die `get.sh`
  nicht auskommentiert – obwohl der Hinweis «get.sh kommentiert sie nach Rückfrage aus» sagt. Nach dem Zusammenführen: ein
  gemeinsamer Helfer (etwa `tools/hypr-startzeilen.sh`), den `get.sh` und `tools/alpe` lesen, dazu ein Vergleichstest
  doctor ↔ `get.sh --check` auf Bäumen mit Ordner-Verweis, Verweis zurück nach `hypr` und zweitem Weg. Nicht im Nachtlauf
  vom 11.12.2026 umgesetzt: eine Kopie der Regel in `tools/alpe` wäre die zweite Kopie derselben Regel gewesen, und der
  Helfer braucht `get.sh`, das in diesem Lauf gesperrt war (Teil 5, entschieden mit dem Prüfer, A). **Entschieden in
  0.8 Nr. 160 (6)** (gemeinsamer Helfer, Vergleichstest doctor gegen `get.sh --check`); dazu Nr. 160 (10) Mac B3: unter KDE
  kein Rat zu `systemctl --user disable dms.service`, getrennt wie `get.sh`. **Umgesetzt im Nachtlauf vom 12.12.2026:**
  `d284ed6` (Helfer `tools/hypr-startzeilen.sh`, derselbe Block zwischen Marken in `get.sh`, weil `get.sh` allein über
  `curl | bash` läuft; Gleichheitstest und Vergleichstest doctor gegen `get.sh --check`), `89ec03b` (Mac B3; dazu K1, K2 der
  Prüfung zu 3.2), `3201c4f` (K3), `834563f` (doctor erkennt KDE wie `get.sh`, auch `KWin`). Geparkt im Nachtlauf vom
  12.12.2026 (Fragen Q4 und Q11 im lokalen Bericht): doctor nennt bei «DMS erkannt» auch «alpe start» und «alpe-dienst …
  run» als Startzeile von DMS – nach `alpe umzug --von-dms` ohne systemd ist das die eine Startzeile von Alpe (gefolgert);
  und was doctor unter KDE sagt, wenn `kde-vorher` liegt und `dms.service` wieder eingeschaltet ist. Entschieden in 0.8
  Nr. 161 (4) (Q4 (b), Wortlaut je Art) und (6) (Q11 (b), eigener Satz), umgesetzt im Nachtlauf vom 13.12.2026, Teil 4:
  `17c4ef2` ((6) und der doctor-Satz ohne das doppelte «eingeschaltet war»), `9065b67` ((4), dazu die Überschrift in
  `get.sh`: «Startzeilen von DMS», «von Alpe» bzw. «von DMS und Alpe»).
- **(7) Zeile «Merkmale von Alpe 1.0: …» im Probelauf von `get.sh`, (b):** nur, wenn Spuren von DMS da sind. Umgesetzt
  (`144b794`, `88a4493`: «… keine» nur bei Spuren; Merkmale ohne Spur nennt die Zeile weiter).
- **(8) Unlesbarer Stand des Umzugs, (d):** siehe 6.4 (nichts verschieben; Datei und Grund genannt; alle Generationen).
  Umgesetzt (`9410726`, `c319f36`, `6ec9bf9`, `cd42e8e` (K-f), Nr. 158).

**Merkmale 3 und 6 bei Entwicklern – entschieden (c)** (Fortsetzung des Nachtlaufs vom 09.12.2026, Nachtrag zu 0.8 Nr. 157;
vorher geparkt): Ein `~/alpe` von 1.1 (`get.sh --aus-quelle`), sein Verweis `~/.local/bin/alpe` und ein Klon von DMS unter
`~/dux-shell` zählten nach der wörtlichen Liste als Merkmal. Jetzt wird am Aufbau erkannt:
- `~/alpe` nur als Repository (mit `.git`) mit `BASE` und mindestens einer `shell/*.patch` und ohne `shell/shell.qml` (so sieht
  das Repository von 1.0 aus, gelesen an `v1.0`);
- `~/dux-shell` nur auf dem Zweig `alpe` (erste Zeile von `HEAD` «ref: refs/heads/alpe», `.git` als Ordner oder `gitdir:`;
  `install.sh` von 1.0 verlangte genau das);
- `~/.local/bin/alpe` nur mit einem Ziel `…/tools/alpe` in einem Baum dieses Aufbaus (dort ohne `.git`).

Die Regel steht in `tools/umzug.py` (`baum_wie_10`, `zweig_alpe`) und in der Kopie in `get.sh`; der Vergleichstest
(`tests/test_umzug_merkmale.py`) deckt sie samt Gegenfällen ab. Die Sperre K16 ist aufgehoben (D3.7).

Grenzen (Prüfung zu D3.7):
- **Umzug nach `git pull` (K31):** «alpe update» von 1.0 zieht `~/alpe` vor dem Umzug auf den Stand von 1.1 (`git pull
  --ff-only`). Ab dann zählen `~/alpe` und der Verweis darauf nicht mehr. Beim Umzug hängt die Erkennung an den Drop-ins,
  den Marken und `~/dux-shell` (Zweig alpe) – `install.sh` von 1.0 schrieb `zz-alpe-name.conf` immer und verlangte
  `~/dux-shell` auf dem Zweig alpe. Ein Rechner, der von 1.0 nur `~/alpe` trägt, heisst danach «DMS erkannt». Das ist für die
  Daten sicher: Die Ordner von DMS bleiben, und der Umzug geht über `--von-dms`. Testbaum «1.0 nach git pull» in
  `tests/test_umzug_merkmale.py`.
- **Reftable:** Mit dem Format `reftable` steht in `HEAD` nur `ref: refs/heads/.invalid`; ein solcher Klon zählt nicht als
  «Zweig alpe». Die Klone von 1.0 stammen aus der Zeit vor diesem Format; gefolgert unerheblich.
- **Toter Verweis (K30):** Ein `~/.local/bin/alpe`, dessen Ziel samt Ordner fehlt, zählt nicht – auch in `get.sh` nicht,
  unabhängig vom Arbeitsordner.

### 7.12 Frisches Hyprland einrichten (Nachtlauf vom 09.12.2026, Teil 4; Entscheid 7, 0.8 Nr. 157 (7))

Anlass: Auf einem Rechner ohne Alpe 1.0 legt bisher niemand an, was der Deployer von 1.0 (`core/internal/config`,
`deployHyprlandConfig`) unter Hyprland anlegte; den Befehl dafür gibt es seit C4 nicht mehr, der Code samt Vorlagen
(`core/internal/config/embedded/hyprland.lua`, `hypr-*.lua`) wird von keinem Befehl mehr benutzt. Die Shell erwartet die Dateien
aber: Tasten in `~/.config/hypr/alpe/binds.lua` und `binds-user.lua` (`shell/Common/ConfigIncludeResolve.js`,
`Modules/Settings/KeybindsTab.qml`), Anzeigeprofile unter `~/.config/hypr/alpe/profiles`.

**Erhebung** (gelesen, nicht gemessen):
- Der Deployer von 1.0 ersetzte `~/.config/hypr/hyprland.lua` ganz (vorher Sicherung unter `.dms-backups/<Zeit>/`) und legte
  unter `hypr/alpe/` (bei 1.0 `hypr/dms/`) `binds.lua`, `binds-user.lua`, `colors.lua`, `layout.lua`, `outputs.lua`,
  `cursor.lua`, `input.lua`, `windowrules.lua` an – eine vorhandene, nicht leere Datei liess er stehen, **ausser `binds.lua`**:
  die ersetzte er immer durch den Grundstock und sicherte eine abweichende Fassung unter `.alpe-backups` (`deployer.go:497–538`,
  T23 der Prüfung). Der Start steht in `hyprland.lua` zwischen `-- ALPE_STARTUP_BEGIN`/`_END`:
  `dbus-update-activation-environment --systemd --all` und `systemctl --user start hyprland-session.target`. Die Fenster- und
  Ebenenregeln stehen in der Vorlage `hyprland.lua` selbst (Z. 61–82, darunter `hl.layer_rule` für `^(quickshell)$` und
  `^alpe:.*`, die die Shell braucht); `hypr-windowrules.lua` ist leer. Die `require`-Zeilen stehen dort am **Ende** (Z. 84–91),
  damit `outputs`, `layout`, `input`, `cursor` und `colors` gewinnen – die Shell schreibt diese Dateien (`colors.lua` über
  matugen, `outputs.lua`/`profiles`, `binds-user.lua`). `hypr-binds.lua` enthält `{{TERMINAL_COMMAND}}` (Z. 25f.), ersetzt
  über `deps.Terminal.Command()` (kitty, alacritty, sonst ghostty – die Wahl im Installer von 1.0). Er verlangt Hyprland 0.55 oder
  neuer (`hyprlandLuaUnsupported`). Unter Hyprland legte er dazu Konfigurationen des gewählten Terminals an (kitty, ghostty,
  alacritty, `deployer.go:135–160`) – die gehören nicht zu Teil 4 (Alpe 1.1 richtet Terminals über `alpe design` ein).
- **Sperre (T26):** Der Deployer legte nur die Taste an (`SUPER + ALT + L` → `alpe-dienst ipc call lock lock`,
  `hypr-binds.lua:49`); eine `hypridle.conf` schrieb er nicht (Suche in `core/internal/config`: kein Treffer). Sperren nach
  Leerlauf über hypridle ist Sache des Nutzers (`alpe doctor` nennt hypridle nur, `tools/alpe:386`); nicht Teil 4.
- Die Shell hängt selbst `require("alpe.…")`-Zeilen ohne Marke an `hyprland.lua` an (`shell/Common/ConfigIncludeResolve.js`,
  `buildRepairScript`, Kopf «Alpe: eingebundene Dateien») und liest nur aktive Zeilen.
- `alpe-dienst systemd enable` (heute von `get.sh` Schritt 4 aufgerufen) legt die Unit `hyprland-session.target` an, wenn das
  Paket von Hyprland keine liefert (`EnsureHyprlandSessionTarget`), und schaltet `alpe.service` dafür ein – **gestartet** wird
  das Target nur aus der Konfiguration von Hyprland.
- Dokumentation von Hyprland (https://wiki.hypr.land/configuring/core/, `…/core/binds/`, Stand der Seite: jüngster
  Git-Stand): Die Konfiguration ist `$XDG_CONFIG_HOME/hypr/hyprland.lua`; weitere Dateien über `require`, relativ zum Ort von
  `hyprland.lua` («`.` should be preferred»); ein fehlendes Modul hält die ganze Konfiguration an, ein Fehler in einem
  geladenen nicht. Fehlt eine Konfiguration, legt Hyprland eine Beispieldatei an. Änderungen an Dateien laden neu (ob auch
  geladene Module, ist nicht dokumentiert). **Doppelte Tasten** (T24): unter «Multiple binds to one key»: «The keybinds will be
  executed top to bottom, in the order they were written» – mehrere Bindungen auf einer Taste laufen **alle**; dazu «Unbind will
  remove all occurrences of the key that were registered before it». Eine Taste von Alpe neben derselben Taste des Nutzers
  liefe also beide Aktionen; die Messung bleibt in den echten Tests.
- `hyprland.conf` nennt die Dokumentation nicht mehr; `get.sh` behandelt Startzeilen in `.conf` und `.lua` (F2.4).

**Regeln** (aus Auftrag 4.1–4.5):
- Werkzeug `tools/hypr_einrichten.py`, aufgerufen von `tools/einrichten.sh` unter Hyprland (und so von `get.sh` Schritt 4,
  ohne eigene Kopie der Logik); Vorlagen aus dem Paket: `make install` legt `core/internal/config/embedded/hypr-*.lua` unter
  `$(PREFIX)/share/alpe/hypr/` ab (eine Quelle, keine Kopie im Repository); im Repository liest das Werkzeug sie dort, wo sie
  liegen.
- Ziel: `~/.config/hypr/alpe/` mit den acht Dateien des Deployers, `start.lua` (der Startblock der Vorlage) und `regeln.lua`
  (die Fenster- und Ebenenregeln der Vorlage `hyprland.lua`, Z. 61–82; P1 der Prüfung zur Aufteilung); den Rest der Vorlage
  (`hl.config` mit Abständen, Rundung, Schatten, Animationen, Eingabe) nicht (Frage H6). Jede vorhandene Datei dort wird nie
  überschrieben, sondern genannt – auch `binds.lua` (anders als der Deployer).
- **Terminal (P2):** `{{TERMINAL_COMMAND}}` in `binds.lua` wird ersetzt durch `$TERMINAL`, wenn es gesetzt und im PATH ist,
  sonst das erste vorhandene von `kitty`, `ghostty`, `alacritty` (die Terminals des Deployers, kitty zuerst wie die empfohlenen
  Pakete von `get.sh`); gibt es keines, stehen die zwei Zeilen mit dem Platzhalter auskommentiert mit Marke («kein Terminal
  gefunden»), und der Probelauf nennt es.
- **Einbindung (P6):** in `~/.config/hypr/hyprland.lua` als aktive Zeilen mit angehängter Marke, z. B.
  `require("alpe.binds") -- alpe-einrichten` (die Shell liest nur aktive Zeilen): `start` und `regeln` am Anfang (nach einem
  vorhandenen Startblock der Vorlage bzw. am Dateianfang), `binds` und `binds-user` **vor** der ersten Bindung des Nutzers,
  `colors`, `layout`, `outputs`, `cursor`, `input`, `windowrules` am **Ende** (wie in der Vorlage, damit die Einstellungen der
  Shell gewinnen). Eine Zeile `require("alpe.X")`, die es schon aktiv gibt (etwa von der Shell angehängt), wird nicht doppelt
  eingefügt. Geschrieben wird `hyprland.lua` über Temp-Datei und Umbenennen, nur wenn sie seit dem Lesen unverändert ist, mit
  einer Sicherung je Lauf `hyprland.lua.vor-alpe-einrichten-<Zeit>` (exklusiv; der Name fällt unter `*.vor-alpe-*` beider
  Schutzlisten; T25). Gibt es nur `hyprland.conf` (Hyprland vor 0.55), hält das Werkzeug an und nennt es (Frage H1).
- **Reihenfolge (P3):** anlegen zuerst die Dateien unter `hypr/alpe/`, dann die Zeilen (Hyprland lädt `hyprland.lua` sofort neu,
  ein fehlendes Modul hielte die ganze Konfiguration an; `deployer.go:455`); der Rückweg zuerst die Zeilen, dann die Dateien –
  und eine Datei nur, wenn **keine** aktive Zeile irgendeiner Datei unter `hypr` sie noch lädt (auch keine, die die Shell ohne
  Marke angehängt hat; wie `entfernen.sh` es für `hypr/alpe` prüft), sonst bleibt sie und wird genannt. Sicherungen zählen
  dabei nicht (`*.vor-*`, `.dms-backups`, `.alpe-backups` – dieselbe Prüfung wie `in_sicherung` in `entfernen.sh`; T28).
- Verweise und Dateien ausserhalb von `~/.config/hypr` wie in `get.sh` (C1): ist `hypr`, `hypr/alpe` oder `hyprland.lua` ein
  Verweis bzw. liegt sein Ziel ausserhalb, wird dort nichts geschrieben, nur genannt. Kein Schritt schreibt in eine Sicherung
  oder unter `.dms-backups`, `.alpe-backups`.
- Nur am Terminal nach Rückfrage; ohne Terminal nur zeigen, Rückgabewert wie `get.sh` Schritt 4 (1). Probelauf
  `alpe einrichten --check`: jede Datei und jede Zeile, jede belegte Taste; ändert nichts (ganzer Baum samt Zeiten).
  **Ohne Terminal ruft `alpe einrichten` das Werkzeug nur mit `--check` auf** (T46 der Prüfung zu D4.3, umgesetzt in D4.5):
  ein angefangener Lauf setzt ohne Rückfrage fort (die Zustimmung steht im Protokoll) und darf darum nie ohne Terminal starten.
- Protokoll `~/.config/alpe/hypr-einrichten.json` (sha256 jeder angelegten Datei, die eingefügten Zeilen, die Sicherung),
  vor dem Schreiben geplant, danach «fertig» – ein Abbruch an jeder Stelle setzt beim nächsten Aufruf fort; beim Fortsetzen
  hält ein inzwischen begonnener Umzug an (T45). Ein Abbruch im Anlegen und danach der Rückweg ergeben den Baum wie vorher
  (bis auf Protokoll und Sicherung): eine Datei im Stand «geplant» zählt als eigene, wenn sie genau den geplanten Inhalt hat
  (K23 der Prüfung zu D4.3).
- **Rechte und Zeilenenden (K24, K25 der Prüfung zu D4.3):** `hyprland.lua` behält beim Schreiben und im Rückweg ihre Rechte,
  die Sicherung bekommt die Rechte von `hyprland.lua`, neue Teile die einer neuen Datei (0666 ohne umask). Die Zeilen des
  Nutzers bleiben samt ihren Enden; die eigenen bekommen das Zeilenende der Datei (CRLF oder LF). Ist `hyprland.lua` seit dem
  Einrichten unverändert, stellt der Rückweg sie bytegleich aus der Sicherung her, sonst entfernt er nur die eigenen Zeilen.
  Eine `hyprland.lua`, die kein gültiges UTF-8 ist, hält an.
- **Tasten (4.3):** Jede Taste aus `binds.lua` von Alpe, die in der Konfiguration des Nutzers (`hyprland.lua` und die von ihr
  geladenen Dateien unter `hypr`, soweit `hl.bind("…"` lesbar) schon belegt ist, nennt der Probelauf gut sichtbar; in der
  angelegten `alpe/binds.lua` steht sie auskommentiert mit Marke («belegt in …»). Weil Hyprland mehrere Bindungen einer Taste
  **alle** ausführt (Doku, oben), ist das der einzige Weg, auf dem die Bindung des Nutzers allein gilt (H3 ist damit entschieden,
  A der Prüfung). Die Beispieldatei von Hyprland: entschieden H4 (b), umgesetzt in D4.6 – ist `hyprland.lua` byteweise gleich
  der Beispieldatei des installierten Pakets, werden ihre Bindungen mit Marke auskommentiert und keine Taste gilt als belegt;
  weicht sie ab, gewinnen die Tasten des Nutzers.
  «Vor der ersten Bindung des Nutzers» (P6) heisst: vor der ersten `hl.bind`-Zeile oder dem ersten `require` auf eine Datei des
  Nutzers, die Bindungen enthält – je nachdem, was zuerst kommt (T29); eine eingerückte Bindung (in einer Schleife oder
  Funktion) zählt dafür nicht – steht die erste Bindung nur in einem Block, kommen `binds`/`binds-user` ans Ende, hinter die
  Bindungen im Block; für 4.3 ohne Folge (T41 der Prüfung zu D4.2N). **Lesen der Tasten (K20–K22 der Prüfung zu D4.2):** die erste Angabe von `hl.bind(…)` – auch in
  `local x = hl.bind(…)` – als Text in `"…"`, `'…'` oder `[[…]]`, als Name mit festem Text aus derselben Datei (`local mainMod =
  "SUPER"`) und als Verkettung mit `..`, so wie die Beispieldatei von Hyprland ihre Tasten schreibt; was so nicht bestimmbar ist
  (etwa eine Schleifenvariable), nennt der Probelauf als «nicht geprüft: Datei:Zeile». Namen derselben Modifikatoren gelten als
  gleich (SUPER/WIN/LOGO/MOD4, CTRL/CONTROL, ALT/MOD1; die Lua-Doku nennt keine Liste – im Zweifel kommentiert Alpe eine Taste
  mehr aus), ebenso Gross- und Kleinschreibung.
- **Nicht anlegen (4.4, P5, H5)** – mit Meldung, nichts geschrieben:
  - nach einem Umzug von 1.0: `hyprland.lua` lädt `require("alpe.…")` aus Zeilen ohne die Marke dieses Werkzeugs (der Umzug
    schreibt `require("dms.…")` auf `alpe.…` um, `tools/umzug.py`), oder die Dateien unter `hypr/alpe/` stehen im Protokoll des
    Umzugs;
  - bei «Alpe 1.0», noch nicht umgezogen (`alpe umzug --auskunft art` «1.0», oder `require("dms.…")` ohne Generation des
    Umzugs) – Verweis auf `alpe umzug` (auch wenn `~/.config/alpe/settings.json` schon da ist und `einrichten.sh` darum nicht
    anhält);
  - bei «DMS erkannt» mit `require("dms.…")` (`dms setup`): nichts, Verweis auf `alpe umzug --von-dms` (H5, so entschieden: «bleibt, wie umgesetzt», Nachtrag zu Nr. 157);
    Zeilen von `dms setup` ohne Spuren (weder 1.0 noch DMS erkannt): nichts, «von Hand prüfen» (K18 der Prüfung zu D4.1);
  - ein Umzug, der nicht abgeschlossen ist (jüngste Generation weder fertig noch zurückgenommen): nichts, «zuerst `alpe umzug`
    zu Ende bringen»; der Stand kommt aus `alpe umzug --auskunft umgezogen` (dieselbe Zählung der Generationen, K17);
  - keine Konfiguration von Hyprland (weder `hyprland.lua` noch `hyprland.conf`): nichts, Hinweis «Hyprland einmal starten»
    (T34 der Prüfung zu D4.1; Frage H9). D4.5 nennt das in der Zusammenfassung von `get.sh` als offenen Schritt – ohne
    `start.lua` startet niemand `hyprland-session.target`.
  - **Erkennung «nach Umzug» (T27):** nur am Protokoll des Umzugs (eine Generation fertig oder laufend) bzw. an Zeilen, die der
    Umzug geschrieben hat (`require("alpe.…")` an der Stelle früherer `require("dms.…")`, im Protokoll vermerkt). Zeilen unter
    dem Kopf der Shell («Alpe: eingebundene Dateien», auch der alte «DMS Include Configs», `ConfigIncludeResolve.js`
    `buildRepairScript`) zählen nicht, ebenso die leeren Teile, die diese Reparatur anlegt (Frage H7).
- **Rückweg (P4):** `tools/hypr_einrichten.py --zurueck` entsteht mit dem Anlegen im selben Stück (Punkt 2.2): erst die Zeilen
  mit der Marke, dann nur Dateien, deren sha256 dem Protokoll entspricht und die keine aktive Zeile mehr lädt (P3); eine
  geänderte Datei bleibt und wird genannt; die Sicherung bleibt. `alpe entfernen` nennt ihn im Probelauf und führt ihn aus
  (vor dem Leeren von `~/.config/alpe`, wo das Protokoll liegt). **D4.4:**
  - Der Rückweg läuft vor allem, was `~/.config/hypr` prüft.
  - Im Probelauf zählen seine Zeilen und Dateien dort nicht mehr als Einbindung bzw. Start (sonst hiesse es «eingebunden
    von hyprland.lua», obwohl die Ausführung die Zeile zuerst entfernt).
  - Hält er an (oder fehlen Werkzeug bzw. `python3`), bleibt `~/.config/alpe` samt Protokoll, auch mit `--alles`, und es
    wird genannt.
  - Mit `--alles` gilt für `~/.config/hypr/alpe` danach die bisherige Regel (weg, wenn nichts es mehr einbindet; auch eine
    vom Rückweg stehen gelassene, geänderte Datei).
- `neuer_text` trennt nur an `\n` (T47 der Prüfung zu D4.3N).
- **`get.sh` Schritt 4 (P7):** ruft `alpe einrichten` unter Hyprland heute mit `</dev/null` (Nr. 156 (5): ohne Terminal nur
  zeigen). Mit Teil 4 fragt `alpe einrichten` dort selbst: Aufruf am Terminal (`$TTY`, wie `run_tty`), ohne Terminal weiter nur
  gezeigt – Nr. 156 (5) bleibt so gewahrt, die Rückfrage stellt das Werkzeug statt `get.sh`. `get.sh --ja` beantwortet diese
  Rückfrage nicht (wie `ask_paket`), sonst schriebe es ohne Frage in die Konfiguration von Hyprland (T33).
- **Einbindung (D4.5):**
  - `tools/einrichten.sh` hat unter Hyprland den Schritt «Hyprland (~/.config/hypr/alpe)».
    - `--check`: der Probelauf des Werkzeugs.
    - Ohne Terminal nur der Probelauf; `hypr_einrichten.py --auskunft offen` sagt, ob es etwas anzulegen gäbe. Dann
      endet «alpe einrichten» mit 5, sonst mit 0 (T46, T55 der Prüfung zu b67fc63).
    - Die Auskunft (K29 der Prüfung zu b67fc63): 0 es gäbe etwas anzulegen, 7 nichts zu tun, 2 angehalten, 4 keine
      Konfiguration, 6 Fehler (Protokoll nicht lesbar, Vorlagen fehlen, abgefangene Ausnahme). «alpe einrichten» macht
      aus jedem anderen Wert, auch aus 1 (Absturz von Python), einen Fehler (1).
    - Am Terminal das Werkzeug selbst, das fragt.
  - Rückgabewerte des Werkzeugs beim Anlegen (K28 der Prüfung zu D4.5N): 0 eingerichtet bzw. nichts zu tun, 3 abgelehnt,
    4 keine Konfiguration von Hyprland (H9), 5 angehalten bzw. ohne Terminal nichts geschrieben, 1 Fehler (Vorlagen fehlen,
    Protokoll nicht lesbar – Frage 1 der Prüfung zu b67fc63 –, Absturz).
  - Rückgabewerte von «alpe einrichten» (K26 der Prüfung zu D4.5, K28): 3, 4 und 5 wie das Werkzeug (Grund oben, T51),
    jeder andere Wert ≠ 0 des Werkzeugs wird 1. Die 1 heisst immer Fehler (auch Haken für 1.0, `shell.qml` fehlt).
    «alpe update» nennt 3–5 als Hinweis, nicht als Fehler.
  - `get.sh` Schritt 4 ruft «alpe einrichten» über `run_tty` und reiht 3–5 unter «Noch nicht getan» ein (4 als «Hyprland
    einmal starten, dann: alpe einrichten»). Jeder andere Wert ≠ 0 ist ein Fehler.
  - Ist Hyprland nicht eingerichtet (3–5), sagt `get.sh` vor «Jetzt einschalten?», dass bis dahin nach dem Anmelden keine
    Shell startet und die Startzeilen der bisherigen Shell auskommentiert wären (K27; Frage H11, bis zum Entscheid Weg
    (a)); nach einem Fehler nur «Vor dem Einschalten die Ausgabe von «alpe einrichten» oben prüfen» (T54). **Seit 0.8
    Nr. 158 (1) (H11 (b)):** «Jetzt einschalten?» nur, wenn «alpe einrichten» durch ist (0); sonst fragt `get.sh` nicht und
    nennt im Schluss «zuerst `alpe einrichten`, dann `alpe-dienst systemd enable`».
  - Frage H12 (`alpe update` fragt bei jedem Update erneut nach Hyprland): bis zum Entscheid hingenommen (a). **Seit 0.8
    Nr. 158 (2) (H12 (b)):** `alpe update` zeigt den Schritt Hyprland nur (Probelauf) und nennt den Befehl
    (`alpe einrichten`); es fragt nicht.
  - `hyprland()` erkennt die Sitzung wie `kde()` und `get.sh` nur an `XDG_CURRENT_DESKTOP` (T52).
  - Das Werkzeug setzt einen angefangenen Lauf ohne Terminal selbst nicht fort (T46, doppelt gesichert). Ctrl+C bei der
    Frage gilt als «n».
  - Aus der Prüfung zu D4.4:
    - T48: Test «Rückweg hält an» mit `hyprland.lua` und `hypr/alpe`.
    - T49: `--alles` sagt, dass geänderte Teile mitgehen.
    - T50: `plan_zeilen` zählt wie `neuer_text` (`zeilen_mit_ende`).
- **Verpackung (P8, T30):** abgedeckt – das PKGBUILD baut mit `make install DESTDIR="$pkgdir" PREFIX=/usr`
  (`packaging/arch/PKGBUILD:86`) und packt alles, die Spec führt `%{_datadir}/alpe/` als ganzen Ordner in `%files`
  (`packaging/fedora/alpe-shell.spec:153`); zu ändern ist nur die erwartete Dateiliste in `tests/test_makefile.py`, und die
  Dateiliste der CI muss die neuen Dateien zeigen. Die Vorlagen stammen von DMS (MIT), durch LICENSE/NOTICE gedeckt.
- Was sich nur an einem laufenden Hyprland zeigt (startet es das Target, greifen die Tasten, laufen doppelte Tasten beide, lädt
  es nach dem Schreiben neu, auch geladene Module): als Liste mit Handgriff in `docs/plan/echte-tests.md`, am Mac (4.5);
  seit 0.8 Nr. 161 (17) in der KDE-VM, Punkte 31–39 (bis zum 13.12.2026 Mac 27–35).

**Offene Fragen** (Maintainer, Präfix H für Teil 4 – «B4» ist im Auftrag vom 09.12. schon vergeben, T31; bis zum Entscheid
gilt der vorsichtigere Weg):
- **H1** Nur `hyprland.conf`: (a) anhalten und nennen (Alpe braucht Hyprland ≥ 0.55 mit Lua, wie der Deployer); (b) eine
  `.conf`-Fassung der Dateien. Empfehlung (a); bis zum Entscheid (a). **Entschieden: bleibt (a)** (Nachtrag zu Nr. 157:
  «H1, H2, H5, H6, H8, H9 und H10 bleiben, wie sie bis zum Entscheid umgesetzt sind»; gilt ebenso für die Punkte unten).
- **H2** Vorlagen: (a) `make install` legt die Dateien aus `core/internal/config/embedded/` unter `share/alpe/hypr/` ab;
  (b) ein Unterbefehl von `alpe-dienst`, der die eingebetteten Vorlagen ausgibt. Empfehlung (a) – kein Go, eine Quelle.
- **H3** entschieden (A, nach der Doku von Hyprland): belegte Tasten in `alpe/binds.lua` auskommentiert mit Marke.
- **H4** Beispieldatei von Hyprland: auf einem frischen Hyprland belegt sie viele Tasten von Alpe. (a) sie zählt als
  Konfiguration des Nutzers (Alpe kommentiert seine belegten Tasten aus); (b) ist `hyprland.lua` byteweise gleich der
  Beispieldatei des Pakets, kommentiert das Werkzeug deren Bindungen mit Marke aus, der Rückweg setzt sie wieder ein; (c) die
  Beispieldatei durch die Vorlage ersetzen (mit Sicherung). **Entschieden (b)** (Fortsetzung des Nachtlaufs vom 09.12.2026,
  Entscheid 2, Nachtrag zu 0.8 Nr. 157), umgesetzt in D4.6:
  - Ort der Beispieldatei belegt an der Dateiliste des Pakets (`pacman -Ql hyprland`, 0.57.2): `/usr/share/hypr/hyprland.lua`;
    unter Fedora gefolgert gleich (Hyprland legt sie selbst unter `share/hypr/` ab) – Prüfung am Mac.
  - Die Paketwurzel ist `ALPE_HYPR_WURZEL`, sonst die des Umzugs (Testhaken), sonst `/`; mit `ALPE_HYPR_NUR_TEMP` (Tests) ohne
    angegebene Wurzel nie `/` (Vorschlag der Prüfung zu D4.6).
  - **K32 der Prüfung zu D4.6:** ausgelegt wird nur, wenn jede Bindungszeile ihren Aufruf in derselben Zeile schliesst und
    kein Name aus `local NAME = hl.bind(…)` in einer anderen aktiven Zeile vorkommt; sonst gilt (a), und der Probelauf nennt
    den Grund. Für 0.57.2 trifft keins zu (30 einzeilige Bindungen, `closeWindowBind` nur in einem Kommentar).
  - **Grenzen (T61):** Wurde Hyprland seit dem ersten Start aktualisiert und hat sich die Beispieldatei des Pakets geändert,
    ist `hyprland.lua` nicht mehr byteweise gleich – dann gilt (a). Namen aus `local … = hl.bind(…)` (etwa `closeWindowBind`)
    sind nach dem Auskommentieren nil; der Probelauf sagt das.
  - **Grenzen von K32 (T64 der Prüfung zu `49b18ae`; keine kommt in 0.57.2 vor) – seit `2fcab94` (Nachtlauf vom
    10.12.2026, Teil 3.3) im Code abgefangen** (dann gilt (a), der Probelauf nennt den Grund): eine Zuweisung ohne `local`
    (`x = hl.bind(…)`, `t.x = …`) mit späterer Benutzung; ein Blockkommentar `--[[` in einer Bindungszeile; eine Zeile, die
    mit «:» oder «.» beginnt, direkt nach einer Bindung (`:set_enabled(false)`). Weiter nicht erkannt (sichere Richtung bei
    einem Treffer, nur künftige Beispieldateien): Fortsetzung nach einer Kommentarzeile, `a, b = hl.bind(…)`, `t[1] = …`,
    Benutzung über die ganze Tabelle, Bindungszeilen in einem Blockkommentar oder langen String, der vorher beginnt. Mac-Punkt
    28 (`hyprctl configerrors`) zeigt, ob das Ergebnis gültig ist. Seit `2fcab94` endet die Temp-Sperre der Tests mit dem
    eigenen Rückgabewert 8 (`RC_TEMP_SPERRE`), und der Probelauf nennt die belegten Tasten nach Datei und Zeile sortiert.
  - Auskommentiert wird jede aktive Zeile mit `hl.bind(` (auch eingerückt in der Schleife und `local x = hl.bind(…)`), mit der
    Marke `-- alpe-einrichten-aus: ` hinter der Einrückung; der Probelauf nennt jede Zeile.
  - Nach derselben Rückfrage, in derselben Sicherung und demselben Schreiben wie die Zeilen mit `require`.
  - Der Rückweg stellt `hyprland.lua` aus der Sicherung bytegleich her (seither unverändert) oder nimmt die Marke Zeile für
    Zeile weg.
- **H5** Reines DMS mit `dms setup` (`require("dms.…")`, `hypr/dms/*.lua`): (a) die Bindungen von DMS zählen als die des Nutzers;
  (b) nichts anlegen, auf `alpe umzug --von-dms` verweisen (danach gilt «nach Umzug»); (c) die `require("dms.…")`-Zeilen mit
  Marke auskommentieren. Empfehlung (b); bis zum Entscheid (b). **Entschieden: bleibt (b).**
- **H6** Rest der Vorlage `hyprland.lua` (Abstände, Rundung, Schatten, Animationen, Eingabe): (a) bleibt beim Nutzer; (b) als
  `hypr/alpe/aussehen.lua` mit anlegen und einbinden. Bis zum Entscheid (a). **Entschieden: bleibt (a).**
- **H7** Leere Teile unter `hypr/alpe/` (0 Byte, von der Reparatur der Shell): (a) bleiben, werden genannt (Alpe hat dann keine
  Tasten); (b) eine Datei mit 0 Byte gilt als fehlend – gefüllt über Temp-Datei, im Protokoll, der Rückweg leert sie wieder (wie
  der Deployer, `deployer.go:573`); (c) nennen und einen eigenen Befehl zum Füllen ausgeben. **Entschieden (b)** (Fortsetzung,
  Entscheid 3), umgesetzt in D4.6: eine gewöhnliche Datei mit 0 Byte (kein Verweis) wird wie eine fehlende geplant
  («vorher_leer» im Protokoll), über Temp-Datei gefüllt (ihre Rechte bleiben), nur wenn sie beim Schreiben noch leer ist; der
  Rückweg leert sie wieder (sha256 wie geplant), statt sie zu entfernen – eine Zeile der Shell lädt sie womöglich weiter.
- **H8** Sperre bei Leerlauf und vor dem Ruhezustand: (a) nur die Taste; (b) ohne `hypridle.conf` eine anlegen (Sperrbefehl wie
  die Vorgabe von 1.1, `before_sleep_cmd = loginctl lock-session`), mit Protokoll und Rückweg. Die Pakete empfehlen hypridle
  (`PKGBUILD:32`, Spec Z. 63), `alpe doctor` warnt ohne. Empfehlung (Prüfer) (b), wenn das zu «was ein neuer Nutzer braucht»
  gehört – vorher an der Quelle klären, welche Sperre die Vorgabe ist (T32). Bis zum Entscheid (a). **Entschieden: bleibt
  (a).** Nach 1.1 (Nachtlauf vom 11.12.2026, Teil 5): Der Entscheid vom 09.12.2026 («bleibt, wie umgesetzt»: nur die Taste
  der Sperre) gilt für 1.1. Sperren bei Leerlauf und vor dem Ruhezustand (hypridle) verlangten eine eigene Datei mit
  Sicherung und Rückweg, eine Frage zu einer bestehenden `hypridle.conf`, die Abhängigkeit `hypridle` (PKGBUILD, Spec) und
  eine Messung am Mac (`echte-tests.md`) – kein kleines Stück, und es berührt Dateien, die in diesem Lauf gesperrt waren.
- **H9** Keine `hyprland.lua` vorhanden (Hyprland nie gestartet): (a) Halt mit dem Hinweis «Hyprland einmal starten»;
  (b) eine `hyprland.lua` nur mit den Zeilen von Alpe anlegen (mit Marke; der Rückweg entfernt sie samt Datei, wenn
  unverändert) – Hyprland legt dann keine Beispieldatei mehr an. Empfehlung (Prüfer) (a); bis zum Entscheid (a).
  **Entschieden: bleibt (a).**
- **H10** Tasten zur Laufzeit aus Hyprland lesen (`hyprctl binds -j`, auch aus Schleifen und Funktionen): (a) nur aus den
  Dateien (K20–K22); (b) unter laufendem Hyprland zusätzlich `hyprctl binds` (Attrappe in Tests). Empfehlung (Prüfer) (a) jetzt,
  (b) später prüfen – (b) bringt einen Aufruf eines fremden Programms ins Einrichten und sähe beim ersten Einrichten auch
  die eigenen Tasten von Alpe. Bis zum Entscheid (a). **Entschieden: bleibt (a).**
- **H11** (Prüfung zu D4.5) «Jetzt einschalten?» in `get.sh` unter Hyprland, wenn `~/.config/hypr/alpe` nicht angelegt ist
  («alpe einrichten» abgelehnt, keine Konfiguration oder angehalten):
  - (a) Weiter anbieten, mit dem deutlichen Hinweis (K27).
  - (b) Nicht anbieten; der Schluss nennt «zuerst `alpe einrichten`, dann `alpe-dienst systemd enable`».
  - Empfehlung (Prüfer): (b) – ohne `start.lua` bewirkt das Einschalten nur das Auskommentieren der bisherigen
    Startzeilen, und der Nutzer steht ohne Shell da.
  - Bis zum Entscheid (a). **Entschieden (b)** (0.8 Nr. 158 (1)), umgesetzt in `1041d66` (Auflagen `88a4493`, `6ec9bf9`:
    auch ohne Terminal und im Probelauf; bei «DMS erkannt» mit `dms setup` nennt der Schluss `alpe umzug --von-dms`).
    Offen (B, lokaler Bericht): was der Schluss bei eigenen Startzeilen sagt.
- **H12** (Prüfung zu D4.5N) `alpe update` fragt am Terminal bei jedem Update erneut nach dem Einrichten von Hyprland,
  solange es nicht eingerichtet ist: (a) hinnehmen; (b) nur zeigen und den Befehl nennen; (c) ein abgelehntes Einrichten
  merken. **Entschieden (b)** (0.8 Nr. 158 (2)), umgesetzt in `e9b9f87` (`alpe einrichten --hypr-zeigen`).
- **Welche Sperre die Taste zeigt (T32):** `SUPER + ALT + L` ruft `alpe-dienst ipc call lock lock` (`hypr-binds.lua:49`), also
  die Sperre der Shell; `tools/maclock.sh` (Kopf, Z. 2–4) sagt dagegen «Seit Alpe 1.0 bleibt unter Hyprland hyprlock die
  Vorgabe». Was die Shell unter Hyprland für `lock lock` zeigt, ist nicht erhoben – Messung in den echten Tests (Mac).

**Stücke** (jedes einzeln geprüft; Punkt 2.2 vom 04.12.2026 gilt für jedes; Reihenfolge nach der Prüfung zur Aufteilung):

| Stück | Inhalt | Tests |
|---|---|---|
| **D4.1** Vorlagen und Probelauf | `make install` mit `share/alpe/hypr/` (P8, T30); `tools/hypr_einrichten.py --check`: Ziel (`hyprland.lua`, nur `.conf` → Halt H1, Verweise C1), «nicht anlegen» (4.4, P5, H5, T27), geplanter Inhalt samt Terminal (P2), `start.lua`/`regeln.lua` (P1), Zeilen mit Platz (P6); ändert nichts (die belegten Tasten kommen mit D4.2) | frischer Hyprland-Baum (Beispiel-`hyprland.lua`), nach Umzug von 1.0, 1.0 nicht umgezogen (mit `settings.json`), DMS mit `dms setup`, Reparatur der Shell (T27), nur `hyprland.conf`, Verweise; ganzer Baum samt Zeiten unverändert; `test_makefile.py` |
| **D4.2** Tasten im geplanten Inhalt | belegte Tasten aus der Konfiguration des Nutzers lesen (auch aus geladenen Dateien), in der geplanten `alpe/binds.lua` auskommentiert mit Marke, im Probelauf genannt | eigene Bindung auf einer Taste von Alpe, in einer geladenen Datei, Beispieldatei von Hyprland, Gegenfall ohne Belegung |
| **D4.3** Anlegen samt Rückweg | Terminal und Rückfrage; Protokoll; Dateien exklusiv über Temp-Datei, dann die Zeilen (P3); `hyprland.lua` mit Sicherung je Lauf; `--zurueck` (P3, P4) | Punkt 2.2: Sicherungen vor/nach (sha256, Inode, Zeit), keine vorhandene Datei überschrieben, Abbruchschleife im Anlegen und im Rückweg, Zeile der Shell ohne Marke (Datei bleibt) |
| **D4.4** `alpe entfernen` | `entfernen.sh` nennt den Rückweg im Probelauf und führt ihn aus, vor dem Leeren von `~/.config/alpe` | `test_entfernen.py`: Probelauf, Ausführung, geänderte Datei bleibt |
| **D4.5** Einbindung und echte Tests | `tools/einrichten.sh` unter Hyprland ruft das Werkzeug (Probelauf mit `--check`; ohne Terminal nur `--check`, T46); `get.sh` Schritt 4 ruft `alpe einrichten` am Terminal (P7); `echte-tests.md` Mac: Liste aus 4.5 (seit 0.8 Nr. 161 (17) KDE-VM 31–39) | `test_einrichten.py` (Hyprland), `test_get.py` Schritt 4 (Terminal, ohne Terminal); Probelauf auf frischem Hyprland-Baum für «Für den Maintainer» |
| **D4.6** Beispieldatei (H4 (b)) und leere Teile (H7 (b)) (nach D3.7; Fortsetzung, Entscheide 2 und 3) | Erkennung der unveränderten Beispieldatei des Pakets (byteweise, `/usr/share/hypr/hyprland.lua` unter der Paketwurzel); ihre Bindungen mit Marke `-- alpe-einrichten-aus: ` aus, keine Taste belegt; Probelauf nennt jede Zeile; Rückweg setzt sie wieder ein; leere Teile gefüllt, im Rückweg wieder geleert. **Auflagen (`49b18ae`):** K32 – ausgelegt nur, wenn jede Bindungszeile ihren Aufruf schliesst und kein Name aus `local … = hl.bind` benutzt wird, sonst (a) mit Grund (Grenzen oben); T60–T62 | Beispieldatei in einer Paketwurzel im Temp-Ordner: Probelauf (jede Zeile, nichts geändert), ein Byte anders (Tasten des Nutzers gewinnen), Anlegen und Rückweg (bytegleich, ganzer Baum), Rückweg Zeile für Zeile (Marken vorher, nicht aus der Sicherung), Abbruchschleifen (fortsetzen bzw. Rückweg); leere Teile: gefüllt mit Rechten, Rückweg leert, Abbruchschleifen mit Fortsetzen und mit Rückweg; K32: mehrzeilige Bindung, benutzte Variable; K33: Abbruch an jeder Stelle des Rückwegs (Beispieldatei, leere Teile) |

---

## 8. Doku und Version

`README.md` (Installation per Paket, Abschnitt «Herkunft: basiert ursprünglich auf der Dux
Modular Shell 2.1.2, MIT»), `docs/technik.md` (neue Struktur, Namen, Dienst, Entwicklung),
`design/README.md`, `CHANGELOG.md` (1.1: eigenständig, Paket, Umzug), `Brand.qml`
`version: "1.1"`, `url` → `alpe-shell/alpe`. Eine Tabelle «alter Name → neuer Name» in
`docs/technik.md` für alle, die Skripte gegen `dms ipc` geschrieben haben.

---

## 9. Tests und CI nach der Abspaltung

- `tools/test.sh` arbeitet auf dem Repo selbst (`ALPE_SHELL_DIR` Vorgabe `./shell`, kein
  `~/dux-shell` mehr); CI klont nichts mehr vom Ursprung.
- Go: `go vet ./...`, `go test ./...` (bisher nur `TestReadAlpeOff`; **seit 0.8 Nr. 136** dazu `go test -count=1
  ./internal/pam ./internal/clipolicy` als eigener, abgeschotteter Schritt in `tools/test.sh` und im Go-Schritt der
  CI), `make build`.
- Node-Tests des Ursprungs (`shell/tests/*.test.mjs`, 72 Stück), soweit sie nach dem Entschlacken
  übrig sind, kommen in `tools/test.sh`.
- **Neu: Ladeprüfung der ganzen Shell.** Bisher laden nur die Alpe-Seiten mit Attrappen. Nach so
  vielen Umbenennungen braucht es einen Lauf, der `shell/shell.qml` wirklich startet: in einem
  Arch-Container (wie die QML-Tests des Ursprungs) mit `quickshell` unter einem verschachtelten
  Compositor ohne Bildschirm (`kwin_wayland --virtual` bzw. Hyprland headless) und Abbruch bei
  jedem `ReferenceError`/`is not a type`/`module … not installed` im Log. Läuft auch lokal in
  einem Temp-`HOME`.
- CI (0.8 Nr. 137): Token nur lesend auf Ebene des Workflows; `tests/test_version.py` und `tests/test_makefile.py`
  laufen im Go-Schritt mit `ALPE_GO_PFLICHT` (fehlendes `go`, `make`, `git` ist dort ein Fehler); `ALPE_SKIP_GO` nur im
  ersten Schritt; kora im Job `arch-paket` auf einen Commit des AUR-Repositorys festgenagelt.
- Paket-Prüfungen in CI: PKGBUILD in `archlinux:latest` bauen (`makepkg`, `namcap`) – **umgesetzt in E2, Job
  `arch-paket` (0.8 Nr. 127)**; nach dem ersten Lauf auf GitHub `namcap` als Schranke und Dateiliste gegen 6.1 (Nr. 139
  (3)) –, Spec mit `rpmbuild` in `fedora:latest` (x86_64; aarch64 erst im COPR).
- Abnahme-Grep als Test: `tools/namen-pruefen.sh` listet jeden Treffer von `dms|dux|dank`
  ausserhalb einer Ausnahmeliste und schlägt fehl, wenn etwas Neues dazukommt.
  Auf der Ausnahmeliste stehen die Ausnahmen aus 2.2 und 2.3.3 (0.8: interne Bezeichner und
  `Dank*`-Weiterleitungen nicht mehr). Vorgezogen nach D7 (2.3.5).

---

## 10. Reihenfolge der Commits (Branch `phase-a`)

Jeder Commit: `bash tools/test.sh` grün (ab F1 zusätzlich Umzugstest). Ladeprüfung: von C3 bis D3
je Commit; **ab D4 einmal pro Halt auf dem Endstand** unter KWin und Hyprland, bei neuen
Meldungen die Commits dazwischen einzeln (0.7 Nr. 6). Im Temp-HOME sind dabei **alle Plugins
unter `plugins/`** eingeschaltet (0.8 Nr. 33).

| # | Commit | Inhalt |
|---|---|---|
| A0 | Plan Phase A | `docs/plan/phase-a*.md` + `CLAUDE.md` (neutral formuliert) |
| A1 | CI: Release idempotent | release.yml, Versionsprüfung, Actions-Versionen; Repo-URL `alpe-shell/alpe` überall |
| B1 | DMS 2.1.2 einverleibt | unveränderter Ursprung unter `shell/`, `core/`; `NOTICE` |
| B2 | KWin-Unterstützung (Patch v4) | Schicht 0000 auf neuen Pfaden |
| B3 | Alpe 1.0 im Quellbaum | Schicht 0001; Baumvergleich mit `~/dux-shell@alpe`; Patches, `BASE`, `rerere/`, `upstream.sh` weg; `tools/test.sh`/CI auf Repo-Baum |
| C1 | Ursprungs-Infrastruktur entfernt | 4.1 |
| C2 | niri entfernt | QML + Go + Assets + Tests |
| C3 | mango, sway, scroll, miracle, labwc, umbriel, river entfernt | dito; CompositorService auf Hyprland + KWin |
| C4 | Grenzfälle entfernt | nach Entscheid des Maintainers (4.3), je Thema ein Commit |
| C5 | Abgeschaltete Zweige aufgeräumt | 0.5 Nr. 4: nur nachweislich toter Code; Ladeprüfung KWin + Hyprland |
| C6 | Aufräumen der Reste (0.6) | leere `CompositorService`-Funktionen (`toggleOverview`, `workspaceSecondaryAction`, `overviewActiveForScreen`) samt Aufrufern, `fullscreenAutoHide`-Kette, `_bindsStale`, `duxinstall`-Dateilogger, veraltete Entwicklerwerkzeuge; davor eigener Commit: SettingsSearchRegistration |
| D1 | Go: Modulpfad, Binary `alpe-dienst`, Socket, Umgebungsvariablen; **kein Neustart von systemd-Units** (6.8) | zentrale Konstanten in `core/internal/brand`; Test zu 6.8 |
| D2 | Go/QML: Pfade `~/.config|state|cache/alpe`, System-Plugins, hypr-Ordner | zentrale Stellen `Paths.qml`/`brand` statt verstreuter Literale |
| D3 | App-ID, Desktop-Dateien, D-Bus-Namen, Icon | |
| D4 | KWin-Brücke `alpe-bridge`, Aktionen `alpe-*` | Test test_bridge.js angepasst |
| D5 | Einstellungen: Schlüssel/Werte + Migration | Test mit alter settings.json |
| D6 | Sichtbare Texte, Über-Seite, Brand.apply weg, Übersetzungen | |
| D7.N, D7.0–D7.8 | Node-Tests in test.sh; interne Namen, Widget-Bibliothek `Alpe*`, Plugin-Beschreibung, Plugins, Migration v44; Weiterleitungen weg (D7.8 erst nach Bestätigung) | **direkt nach D6, vor E1** (0.8 Nr. 6), Bereiche in 2.3.5; Halt nach D7, Mac-Test, dann 6.7 |
| E1 | **Erster Schritt: Standbild der Sperre ohne `ffmpeg`** (0.8 Nr. 106, angenommen am 24.11.2026) – fertige Datei `design/kde/bilder/jagged-peaks-wolkenzug.jpg` im Repository, Erzeugungsskript unter `tools/`, Test über die Prüfsumme der Quelle, Eintrag in `NOTICE`; die Shell nimmt das mitgelieferte Bild vor `ffmpeg`, `design.py` kopiert es mit. Danach: Makefile, systemd-Unit, Desktop-Dateien; **PAM-Dienste, Richtlinien und alle paketierten Pfade mit `alpe`-Namen** (0.8 Nr. 16). **Am Ende von E1** (Entscheid vom 25.11.2026): Lizenzfeld der Pakete vollständig aus der Dateiliste von `make install`. **Zu E1 gehört auch das Bild der KDE-Sperre** (0.8 Nr. 108, `halt-kwin-kdesperre.png`), **aber nicht in einem unbeaufsichtigten Lauf** | Standbild: Test der Prüfsumme und Node-Test der Auswahl; `make install DESTDIR` getestet in Temp-Wurzel; Dateiliste ohne Überschneidung mit dem Paket `dms`/`dux-shell` |
| E2 | PKGBUILD; **`depends` auf `kora-icon-theme`** (AUR; 0.8 Nr. 91, Einzelheiten 6.2 – der Entscheid nennt E3/E4, das PKGBUILD selbst entsteht hier); `depends` dazu `wireplumber` (`wpexec`, 0.8 Nr. 96), `breeze-icons`, `hicolor-icon-theme` (0.8 Nr. 105), `quickshell>=0.3.2` (0.8 Nr. 97); kein `lua`; `license=(MIT CC-BY-4.0 CC0-1.0)` (6.2; seit dem 25.11.2026 entschieden: das Feld wird vollständig aus der Dateiliste von `make install` gebildet, festgelegt am Ende von E1; `offene-faelle.md`, «Lizenzfeld der Pakete»; **`GPL-3.0-only` und `FTL` gehören dazu**, 0.8 Nr. 113, 114) | CI-Bau |
| E3 | RPM-Spec; `dsearch` (dux-search) wird **optionale** Abhängigkeit, keine harte, weil die Dateisuche ohne das Programm läuft: `optdepends` im PKGBUILD, `Recommends:` in der RPM-Spec (0.8 Nr. 26). **Aufgabe kora (0.8 Nr. 91):** `kora-icon-theme` im eigenen COPR mitbauen, `Requires: kora-icon-theme` in der Spec; Arch `depends` (6.2, 6.3). **Nach dem Mac-Test (0.8 Nr. 96, 97, 99, 105):** `Requires` dazu `wireplumber`, `breeze-icon-theme`, `quickshell >= 0.3.2`; Chroots fc45 auf aarch64 und x86_64; `kora-icon-theme` ohne Version und Herkunft, keine `Epoch`/`Obsoletes`/`priority` wegen fremder COPRs. **Lizenzfeld der Pakete (Entscheid vom 24.11.2026): MIT, CC-BY-4.0 und CC0-1.0; seit dem 25.11.2026 vollständig aus der Dateiliste von `make install`, festgelegt am Ende von E1** – bis dahin in der Spec `License: MIT AND CC-BY-4.0 AND CC0-1.0` (6.3), im PKGBUILD `license=(MIT CC-BY-4.0 CC0-1.0)` (6.2); **`GPL-3.0-only` und `FTL` gehören in beide Felder** (`go-udev` im Dienst, 0.8 Nr. 113; `golang/freetype` unter der FTL, Nr. 114; Texte als `%license`: `LICENSES/GPL-3.0-only.txt` und `core/vendor/github.com/golang/freetype/licenses/ftl.txt` aus dem Archiv); `NOTICE` nennt je CC-BY-Quelle Urheber, Lizenzverweis und ob die Datei verändert wurde. **Lizenztexte der vendorten Go-Module (0.8 Nr. 131):** `make install` legt im `%install` rund 77 Dateien unter `/usr/share/licenses/alpe-shell/vendor/` ab – `%files` muss sie erfassen (sonst «Installed (but unpackaged) file(s)», gefolgert); ob sie als `%license` laufen und wie das kumulative `License:`-Feld über alle vendorten Module samt `go-vendor-tools` aussieht, an der Fedora-Richtlinie für Go nachschlagen | CI-Bau x86_64 |
| E4 | Werkzeuge: `alpe` CLI, einrichten.sh, entwicklung, doctor/update/entfernen/backup, kde-sitzung, lockscreen, kuerzel, titelleisten, design.py. **Aufgabe kora (0.8 Nr. 91):** Die Werkzeuge setzen kora als Abhängigkeit des Pakets voraus (kein eigenes Kopieren ins Home); Vorschlag dazu, noch nicht entschieden: `alpe doctor` meldet ein fehlendes Symbolthema des Designs (kora, Ersatzthema breeze), `design.py` nennt beim Einspielen ein Symbolthema, das nicht installiert ist. **Laufender Baum (0.8 Nr. 101):** `alpe update` und jede Aktualisierung schreiben erst vollständig, dann wird umgeschaltet oder neu gestartet – nie in Teilschritten in einen Baum, aus dem eine Shell läuft. `alpe start` hängt nur an `settings.json`, nicht am Ordner `~/.config/alpe` (0.8 Nr. 100). `alpe doctor` nennt die Herkunft von kora (0.8 Nr. 99). **Lizenzfeld der Pakete (Entscheid vom 24.11.2026, vom Maintainer für E3 und E4 genannt): MIT, CC-BY-4.0 und CC0-1.0; seit dem 25.11.2026 vollständig aus der Dateiliste von `make install`, festgelegt am Ende von E1; dazu gehören `GPL-3.0-only` und `FTL`, 0.8 Nr. 113, 114**; die Paketdateien selbst entstehen nach dieser Tabelle in E2 (PKGBUILD) und E3 (Spec). **Entschieden am 25.11.2026 für E4 (0.8 Nr. 125):** `Exec=alpe start` in `io.github.alpe_shell.Alpe.desktop` (berichtigt durch Nr. 150 (3): `Exec=/usr/bin/alpe start`, das Makefile schreibt auf `PREFIX/bin/` um; E4.3c), gemeinsame Pfadauflösung für `alpe start` und `doctor`, `alpe test` im Paket meldet «nur im Repository» mit Rückgabewert ungleich 0. **Entschieden am 26.11.2026 für E4 (0.8 Nr. 139):** die Warnung zum Rückfall auf `/etc/dms/cli-policy.json` einmal je Prozess und als Zeile in `alpe-dienst doctor`; `make install` bricht ab, wenn unter `PREFIX` eine Kopie des Sperrpakets aus 1.0 liegt, ausser mit Schalter | bestehende Tests nachgeführt |
| F1 | Umzug: `tools/umzug.py`, `install.sh`-Übergang, Testdaten, Test; **fremde COPRs mit `quickshell` oder `matugen` beim Umzug nennen** (sie konkurrieren über EVR; 0.8 Nr. 141 (8)); **nach F1 an der Shell-Sperre zu beurteilen** (aus der Mac-Liste verschoben, Entscheid vom 25.11.2026; `offene-faelle.md`, Punkte 4 und 5): Breite und Lesbarkeit des Passwortfelds am Bildschirm des MacBooks (2560 × 1664), Streifen im Himmel des Sperrbilds am Mac; **Standbild des Design-Videos** (0.8 Nr. 106 (iii)): das `.jpg` muss nach `<XDG_DATA_HOME>/alpe/design/bilder/` kommen, sonst gibt es ohne ffmpeg kein Standbild; Benutzerkopien ausgelieferter Plugins mit Rückweg zur Seite legen (0.8 Nr. 32). **Sicherungen der Mac-Tests auslassen:** Ordner mit `.vor-phase-a` oder `.vor-d7` im Namen (`~/.config/dms.vor-d7`, `~/.config/hypr.vor-d7`, `~/.config/alpe.vor-d7`, `~/.local/state/alpe.vor-d7` und die gleichnamigen mit `.vor-phase-a`) gelten als Sicherungen und werden weder umgezogen noch umgeschrieben noch gelöscht (wie 0.8 Nr. 57), mit Test. **Nach dem Mac-Test vom 23.11.2026:** (a) `~/.config/alpe` gibt es vor dem Umzug schon (`aus`, Marken, angepasste Plugins) – entschieden wird nur an `settings.json`, eigener Testfall (0.8 Nr. 100); (b) der laufende Baum von 1.0 (`~/dux-shell/quickshell`) wird nie in Teilschritten verändert: erst vollständig schreiben, dann umschalten oder neu starten (0.8 Nr. 101); (c) Kürzel aus `hypr/dms/binds.lua` (`dms ipc call …`, `dms screenshot …`) greifen bis zum Umzug nicht, 7.4 Schritt 6 schreibt sie um (im Mac-Test bestätigt). **Offene Punkte (0.8 Nr. 148 (5); erledigt in F1: die Schutzliste führt `*.vor-alpe`, `*.vor-phase-a`, `*.vor-d7`; `IgnorePkg` nennt Schritt 10 (F1.10a); `maclock.sh undo` nennt den Rückweg des Umzugs (F1.13b); der Rückweg spielt namentlich zurück (F1.11)):** 7.4 Schritt 6 nennt `*.vor-alpe` unter `~/.config/hypr` (angelegt von `maclock.sh`, `alpe-hyprlock.py`, `bootstrap.sh`) nicht bei den Sicherungen, die F1 nicht umschreibt; `IgnorePkg` mit dem Paket von 1.0 in `/etc/pacman.conf` bleibt nach dem Umzug stehen – der Umzug soll es nennen (schreiben braucht root); `maclock.sh undo` (seit E4.8b-2) spielt Dateien aus einem `apply` von 1.0 (`dms ipc call lock lock`) und Dateien, die F1 nach 7.4 Schritt 3/6 umschreibt, nicht zurück, sondern nennt sie – wiederherstellen geht dort nur von Hand; der Rückweg (`alpe umzug --zurueck` spielt namentlich aus `umzug-1.1/sicherung.tar.gz` zurück, nie als Ganzes mit `~/.config/alpe`, 7.2 Schritt 2) darf wie `alpe restore` (E4.8d, 6.6) nicht über `design-sicherung/` und `umzug-1.1/` entpacken – dieselbe Ausschlussliste. **Offene Punkte (0.8 Nr. 149 (9); erledigt im Nachtlauf vom 06.12.2026: der Hinweis in `maclock.sh undo` mit F1.13b, `install.sh` und `alpe.vorher` mit F1.12):** `maclock.sh undo` von 1.1 spielt ein `apply` von 1.0 und von F1 umgeschriebene Dateien nicht zurück (wie oben); `install.sh` Z. 124 überschreibt mit `mv` eine liegengebliebene `~/.local/bin/alpe.vorher` (seit E4.8a bleibt sie nach `alpe entfernen` liegen) – mit dem `install.sh`-Übergang; 7.2 Schritt 9 nennt noch «dann `sudo pacman -Rns …`», seit E4.15b zeigt `alpe entfernen` die Pakete nur an (6.6). **Offene Punkte (0.8 Nr. 150 (4), (8); erledigt in F1: `tools/umzug.py` in `TOOLS` mit F1.1 (`3ad8928`), die Prüfung und Zeitgrenze in `alpe start` mit F1.3a (`1034a53`) und 0.2b des Nachtlaufs vom 05.12.2026 (`8a869d1`), `~/.local/bin/alpe` mit Schritt 10 (F1.10a), die Nutzerkopie des Sperrpakets mit F1.5, Lua unter `~/.config/hypr` mit F1.8; `alpe kde ein` bricht ohne übernommene Einstellungen ab und ruft den Umzug nicht auf (`tools/kde-sitzung.sh`, F1.12); `kde.conf` hat den Inhalt aus `DROPIN_INHALT` (seit E4.12c, Schritt «Dienste» liest ihn aus `tools/kde-sitzung.sh`, F1.7); offen nur am echten Rechner: Laufzeit innerhalb von `TimeoutStartSec` – Liste der echten Tests):** `tools/umzug.py` muss in `TOOLS` des Makefiles, läuft ohne Terminal und wird innerhalb von `TimeoutStartSec` der Unit fertig; `alpe start` prüft nach dem Umzug nochmals, ob `~/.config/alpe/settings.json` da ist; der Umzug ersetzt oder entfernt `~/.local/bin/alpe` von 1.0, behandelt eine Nutzerkopie des Sperrpakets ohne Marke und schreibt auch Lua-Dateien unter `~/.config/hypr` um (am Mac `dms ipc call lock lock` in `hypr/dms/binds.lua`); `*.vor-alpe` fasst er nie an (am Mac `hyprlock.conf.vor-alpe`); `alpe kde ein` ruft den Umzug nicht selbst auf und bricht ohne übernommene Einstellungen ab. **Seit E4.12c:** Schreibt der Umzug nach 7.2 Schritt 7 `alpe.service.d/kde.conf`, dann genau den Inhalt von `DROPIN_INHALT` in `tools/kde-sitzung.sh` (oder beide teilen ihn) – sonst lässt `alpe kde aus` die Datei stehen. **Offene Punkte (0.8 Nr. 151 (7); alle erledigt: `alpe entfernen --alles` nennt die älteste `hyprland.lua` aus dem Protokoll des Umzugs mit F1.13b, Nr. 152 (10); `install.sh`, `alpe update` und `make install` mit F1.12; `layout.vorher.json` mit F1.3a; der Hinweis in `alpe einrichten` mit F1.12):** die `hyprland.lua` von vor Alpe liegt bei Nutzern von 1.0 unter `~/.config/hypr/.dms-backups/` (der Hinweis von `alpe entfernen --alles` sucht nur unter `.alpe-backups`); `install.sh` bricht unter KDE ohne Sperrpaket ab; der Umzug kopiert `~/.cache/alpe/layout.vorher.json` einmal nach `~/.local/state/alpe`; ein Nutzer von 1.0 mit dem `tools/alpe` von 1.1 in `~/alpe` bekommt bei `alpe update` «nicht im Entwicklungsmodus»; `make install` mit `PREFIX` im Home ersetzt `~/.local/bin/alpe` von 1.0 ohne Sicherung; `alpe einrichten` ruft den Umzug nicht selbst auf. **Seit dem Nachtlauf vom 04.12.2026:** Bestandsliste in 7.9, Aufteilung in die Stücke F1.0–F1.13 und F1.2b in 7.10, die offenen Punkte oben dort je einem Stück zugeordnet; Entscheide zu den Fragen 1–14 in 0.8 Nr. 152 | Stücke nach 7.10, jedes einzeln geprüft |
| F2 | get.sh neu; **installiert kora auf beiden Systemen mit** (0.8 Nr. 91, 6.4); `bootstrap.sh` ruft noch `install.sh` (mit `ALPE_NO_RESTART=1`) und stellt danach den Start auf den Shell-Code im Repository um – seit CD1 zu F1.12 bricht es bei anstehendem Umzug vorher ab, seit 0.8 Nr. 155 (2) endet `install.sh` mit `ALPE_NO_RESTART` immer mit 1 und dem Hinweis; mit F2 neu fassen oder entfernen, dazu `bootstrap.sh --check` (Befund 7 zu F1.13a: endet bei anstehendem Umzug mit 1 statt den Probelauf zu zeigen). **Aufteilung in die Stücke F2.0–F2.6 in 6.4** (Nachtlauf vom 07.12.2026, Teil 2) | Probelauf `--check` in Temp-`HOME` mit Attrappen; Stücke nach 6.4, jedes einzeln geprüft |
| F2→ | **Erledigt im Nachtlauf vom 07.12.2026 (`636ec6d`); `~/alpe-plugins` bleibt ein Handgriff des Maintainers (calculator: `requires_alpe` und datierter Eintrag in `CHANGES.md`).** **Versionssprung auf 1.1 als eigener Commit (0.8 Nr. 134), nach F2 und vor den echten Tests in VM, am PC und am Mac:** `Brand.version` auf 1.1 (damit `pkgver` und `Version:` der Spec) und **im selben Commit** `requires_alpe: >=1.1` für jedes Plugin, das Alpe ausliefert oder pflegt (`plugins/` im Repo, `~/alpe-plugins`; 0.8 Nr. 31) und `docs/plugins-anpassen.md` auf `requires_alpe: ">=1.1"` (alle `sed`-Zeilen und der erklärende Absatz). Bis dahin `>=1.0`, solange `Brand.version` noch 1.0 meldet. **Achtung (Prüfung zu 1.8):** `tests/test_release.py` ruft `tools/release-pruefen.sh` auf das Repository und verlangt `Brand.version` = oberster Eintrag in `CHANGELOG.md` (heute `## 1.0`); behält G1 den Changelog, wäre dieser Commit rot – **entschieden am 28.11.2026 (0.8 Nr. 141 (4)):** der Sprung-Commit legt in `CHANGELOG.md` nur die Überschrift für 1.1 an, Inhalt und Datum kommen in G1 | test.sh; `tests/test_version.py`, `tests/test_pkgbuild.py`, `tests/test_release.py` |
| G1 | **Vorher eigener Punkt (0.8 Nr. 141 (9)):** CI-Job im Fedora-Container (`rpmbuild -bb`, `rpmlint`) – **erledigt im Nachtlauf vom 07.12.2026 (Job «fedora», `a3b965a`, `9996ddb`), mit `rpmbuild -ba`** (Obermenge von `-bb`: rpmlint prüft Spec, SRPM und RPM zusammen, `packaging/fedora/LIESMICH.md`; das SRPM geht ins COPR), dazu `tools/test.sh` in `fedora:latest`. **Vorher eigener Punkt (0.8 Nr. 132):** `release.yml` lädt zusätzlich `alpe-shell-<v>.tar.gz` aus `make dist` hoch (beide Archive bis einschliesslich Release 1.1). **Vorher (0.8 Nr. 156 (10)):** kein Tag und kein Release v1.1 vor G1; der Arch-Paketweg wird aus einem lokalen `make dist` geprüft – Archiv neben das PKGBUILD, `makepkg` ohne `-i` (`docs/plan/echte-tests.md`, KDE-VM). **In G1 (0.8 Nr. 156 (10)):** `tools/release-pruefen.sh` verlangt Inhalt unter der obersten Überschrift des CHANGELOG (mit Test), damit ein Tag mit leerem Abschnitt scheitert. **– erledigt im Nachtlauf vom 11.12.2026 (`fbcc964`, `94ebfae`):** als Inhalt zählt jede Zeile bis zur nächsten «## », die weder leer ist noch in einem HTML-Kommentar steht (einzeilig oder über mehrere Zeilen); `tests/test_release.py` prüft mit Fallen für git, gh, curl, wget und dem Stand der Testbäume sowie von HOME, TMPDIR und XDG_* des Skripts, dass es nur liest. Die Selbstprüfung des Repositorys lässt Rückgabewert 1 dauerhaft nur wegen des leeren obersten Abschnitts zu (nach jedem Versionssprung, 0.8 Nr. 141 (4)). Der Job in `release.yml` läuft erst nach dem Push des Tags – vor `git tag` darum `bash tools/release-pruefen.sh vX.Y` lokal. Entschieden in 0.8 Nr. 160 (3), umgesetzt: `380503c`, K3-1 `8862dfd`: die erste Überschrift «## » muss eine Nummer tragen, sonst FEHLER. Doku, ~~Brand 1.1,~~ CHANGELOG (der Eintrag 1.1 übernimmt die Hinweise zu 1.1 aus `docs/technik.md`, «Umzug von 1.0 auf 1.1»: Anmeldeklang, Standbild, `maclock.sh undo`; Nachtlauf vom 06.12.2026, F1.13b), Namensprüfung + Ausnahmeliste; ~~`Brand.version` auf 1.1 und **im selben Commit** `requires_alpe: >=1.1` für jedes Plugin, das Alpe ausliefert oder pflegt (`plugins/` im Repo, `~/alpe-plugins`; 0.8 Nr. 31). Bis dahin `>=1.0`, solange `Brand.version` noch 1.0 meldet.~~ (Versionssprung seit 0.8 Nr. 134 eigener Commit nach F2, Zeile davor). **CHANGELOG 1.1 enthält den Eintrag zur Behebung «Dienst hing bei stummem Systembus, Oberfläche verband sich nie»** (0.8 Nr. 85; `docs/plan/dienst-systembus.md`). **Doku zum Umzug (0.8 Nr. 153 (5), (6)):** Verweise – eine Konfigurationsdatei als Verweis kommt samt Inhalt ihres Ziels ins Archiv; ein Ordner als Verweis hält den Schritt an, der durch ihn schreiben müsste (Status «wartet», Ausweg: Verweis auflösen; `~/.config/hypr` unter Hyprland hält schon Schritt 1 an, Nr. 160 (7), 7.4) – ausser den Basisordnern `~/.config`, `~/.local`, `~/.local/share`, `~/.local/state`, `~/.cache` bzw. den XDG-Ordnern, die nur genannt werden (Nr. 154 (1)); `docs/plugins-anpassen.md` für Endnutzer fassen (liegt seit Nr. 154 (3) im Paket; Prüfer zu 0.1, Frage 3; entschieden in Nr. 155 (5)) **– erledigt im Nachtlauf vom 11.12.2026 (`da3ac83`, `f0d6ca6`)**, dazu `docs/nach-qt-update.md` (Quickshell nach einem Update von Qt neu bauen; Arch/CachyOS und Fedora) und die Doku-Prüfung `tests/test_doku.py` (Verweise, Unterbefehle von `alpe`, Optionen von `alpe umzug`, Pfade). Offen bleibt in G1 die Doku zum Umzug bei XDG-Ordnern ausserhalb von HOME und bei Verweisen (Nr. 153 (5), 155 (7)) samt der Ausnahme aus Teil 3 (A1, A1b, A2); **XDG-Ordner ausserhalb von HOME** (Nr. 155 (7)): der volle Umzug hält in Schritt 1 an, dieser Aufbau ist von Hand umzuziehen – beschreiben, wie; die Rechte von `alpe backup` (Archiv 0600 wie beim Umzug?) sind bis G1 geparkt. ~~**`docs/plugins-anpassen.md` auf `requires_alpe: ">=1.1"` umstellen** (alle `sed`-Zeilen und der erklärende Absatz; bis G1 steht dort `">=1.0"`, weil `Brand.version` bis G1 1.0 meldet), im selben Commit wie `Brand.version`~~ (gehört seit 0.8 Nr. 134 zum Versionssprung, Zeile davor). **Neu (0.8 Nr. 161 (18)):** Das Paket `alpe-shell` muss zum Release im AUR liegen (der Changelog nennt «das Paket `alpe-shell` aus dem AUR, mit paru oder yay»); vorher das PKGBUILD mit echter Prüfsumme statt `SKIP` (gefolgert, nicht Teil des Entscheids: offene Frage aus 6.2 und 0.8 Nr. 126, `packaging/arch/PKGBUILD`). **Nach 1.1 (Nr. 161 (10) (b)):** Namensprüfung über das gebaute Paket im Job «arch-paket». **Nr. 161 (9):** ein gebautes Arch-Paket wird nicht veröffentlicht (`.BUILDINFO` bleibt, wie es ist). | |
| nach 1.1 | **Vermerk `Qt.atob` (0.8 Nr. 159 (7))** | bis 1.1 nichts ändern; danach ansehen: `shell/Modals/Clipboard/ClipboardEditor.qml:53` und `shell/Services/BluetoothService.qml:227` |

**Halte** (Zusammenfassung + Diffstat, dann Freigabe abwarten): nach A1, nach B3
(Baumvergleich), nach C5 (statt C4, siehe 0.5), nach D3 (0.6, abgenommen), nach D6, nach D7 (0.8), nach E4, nach F2, zuletzt G1. Vor B2 zusätzlich,
falls die Herkunft des KWin-Patches nicht als MIT belegt ist; vor C4 wegen Tailscale; vor E1 mit
der Vorlage 6.7.

Danach Zusammenfassung mit fish-tauglichen Testanleitungen (VM «frisch», Mac-Umzug, PC-Umzug – in dieser Reihenfolge,
0.8 Nr. 159 (1);
Messung Speicher/Startzeit vorher/nachher mit `alpe doctor`). Kein Push, kein Tag. **Für die echten Tests
(0.8 Nr. 150 (9)):** Das Umschalten unter KDE über `systemd-run` (E4.12a: `alpe entfernen`, `alpe kde aus --jetzt`,
`alpe kde plasma-jetzt`) ist nur mit Attrappen geprüft – in der VM und am PC unter KWin ausprobieren. **Dazu
(0.8 Nr. 152):** Am PC setzt ein fremder Drop-in `kwin.conf` an der Unit von 1.0 zusätzlich eine Variable mit
`_QT6`, die der Umzug nicht übernimmt (er nennt sie, 7.2 Schritt 7) – nach dem Umzug am PC prüfen, ob sie fehlt;
ein echter `makepkg`-Lauf mit dem neuen `check()` des PKGBUILD (2.4) steht aus. **Dazu (0.8 Nr. 154 (6)):** in der
KDE-VM messen, ob ein laufendes kglobalaccel den Rückweg der Tasten (Umzug und Shell, 7.2 Schritt 6) überschreibt. Die
vollständige Liste der Aussagen aus F1, die nur gefolgert oder nur mit Attrappen geprüft sind, steht mit Rechner und
Handgriff seit 0.8 Nr. 155 (3) in **`docs/plan/echte-tests.md`** (nach Rechner KDE-VM, Mac, PC – seit 0.8 Nr. 159 (1)
auch die Reihenfolge der echten Tests – und darin nach der
Reihenfolge der Handgriffe; angelegt mit 0.2 des Nachtlaufs vom 07.12.2026, im selben Commit wie dieser Satz, aus dem
lokalen Bericht vom 06.12.2026).

Grössenordnung: B1 ≈ 2800 Dateien (inkl. Schriften, Übersetzungen). Umbenennungen laufen
skriptbasiert und nachvollziehbar; geprüft wird nach 0.7 Nr. 6.

---

## 11. Risiken

| Risiko | Gegenmassnahme |
|---|---|
| Umbenennung von Tausenden Bezeichnern bricht unauffällig etwas (QML meldet Fehler erst zur Laufzeit) | volle Ladeprüfung (9), Namensprüfung, kleine Commits; externe Schnittstellen zuerst, interne zuletzt und abschaltbar |
| Kürzel gehen beim Umzug verloren oder kollidieren | Reihenfolge 7.2/6, Tasten vorher protokolliert, Rückweg |
| Zwei Shells gleichzeitig (`BusName` Mitteilungen, Leisten doppelt; `alpe.service` seit 0.8 Nr. 120 ohne `BusName=`, der Name der Mitteilungen wird zur Laufzeit belegt) | Umzug stoppt `dms.service` vor dem Start von `alpe.service`; `alpe doctor` warnt |
| Einstellungs-Migration verliert Werte | Shell sichert `settings.v<N>.json`; Umzug sichert alles; Test mit echter (anonymisierter) Datei |
| Quickshell unter Fedora zu alt / aus fremdem COPR | eigenes COPR (Frage 7); `alpe doctor` prüft Version ≥ 0.3.2 |
| jemalloc/16-KB-Seiten auf Asahi | vor Ausrollen am Mac prüfen |
| Go ≥ 1.27.3 im COPR ohne Netz | vendorter Tarball, Go-Version der Chroots prüfen |
| Keine Ursprungs-Korrekturen mehr (auch Sicherheit) | bewusster Preis der Abspaltung; ich notiere in `docs/technik.md`, wie man einzelne Ursprungs-Commits gezielt prüft (Liste beobachteter Bereiche: PAM/Sperre, Mitteilungen, Netzwerk) |
| Sperrbildschirm: Nutzerkopie verdeckt Systempaket, oder Systempaket lädt nicht → blaues Notdesign | Umzug verschiebt Nutzerkopie, `lockscreen.sh install` schaltet nur nach erfolgreicher Probe um |
| Hyprland-Konfiguration am Mac weicht von der Annahme ab | Umzug ändert nur erkannte Zeilen, alles andere als Hinweis; Mac-Dateien vorher ansehen (Frage 7/8) |
| AUR-Name `alpe-shell` vergeben | vor Veröffentlichung prüfen (Maintainer) |
| Ich arbeite auf dem PC, auf dem Alpe läuft | Ich fasse `~/dux-shell`, Dienste, KWin, kglobalaccel und `$HOME` nicht an; alle Läufe in Temp-`HOME`; reale Umzüge macht der Maintainer |
| Speicher/Start schlechter | Ohne Einbettung entfällt das Entpacken; weniger Code lädt; trotzdem vorher/nachher messen (Abnahme 7) |

---

## 12. Offene Fragen an den Maintainer (beantwortet, siehe 0.4)

1. **Namen:** CLI `alpe` (Bash) + Dienst `alpe-dienst` (Go), wie in 2.1 begründet – einverstanden?
   Oder `alped`/`alpe-core`?
2. **App-ID / Reverse-Domain:** `io.github.alpe_shell.Alpe` (übliche Form für GitHub-Organisationen)
   – oder hast du eine eigene Domain (z. B. `ch.…`)?
3. **Repo-URL** überall auf `github.com/alpe-shell/alpe` umstellen und `phase-a` vor dem Start auf
   `origin/main` (e3de976) setzen – einverstanden?
4. **Übersetzungen:** nur Deutsch (+ Englisch als Quelle) behalten?
5. **Grenzfälle (4.3):** Greeter weg? Ursprungs-Aktualisierung/Changelog/Willkommen weg?
   Plugin-/Theme-Browser ausblenden? **Nutzt du Tailscale?** VS-Code-vsix weg?
6. **Tiefe der Umbenennung:** auch rein interne Bezeichner (`DMSService` → …, `DankBar` …, ≈ 4000
   Stellen) in Phase A? Die Abnahme («grep trifft nur Herkunft») verlangt es; Alternative wäre,
   interne Namen als Ausnahme zu führen und in Phase B mit dem Neubau zu erledigen. Meine
   Empfehlung: ja, skriptbasiert in D7, weil es danach nie billiger wird. → Geändert in 0.7 Nr. 3:
   D7 entfällt; **zurückgenommen in 0.8:** D7 nach D6 mit eigenem Halt (2.3).
7. **Fedora:** eigenes COPR mit nachgebautem Quickshell (+ matugen), oder fremde COPRs als
   Abhängigkeit? Und bitte vom Mac (fish):
   `rpm -qi quickshell matugen`
   `dnf repolist`
   `ls -la ~/.config/hypr ~/.config/hypr/dms`
   `grep -rn dms ~/.config/hypr`
   `systemctl --user cat dms.service`
   `alpe version`
8. **Hyprland-Start:** weiter `exec-once = alpe-dienst … run` (wie heute) oder über
   `alpe.service` (setzt eine `graphical-session.target` unter Hyprland voraus, z. B. uwsm)?
   Empfehlung für 1.1: `exec-once`, keine zweite Baustelle. → Nach dem Mac-Test geändert:
   `alpe.service` über `hyprland-session.target` (0.6 Nr. 1).
9. **dux-go / dux-gop** als Go-Abhängigkeiten behalten (Ausnahme in der Namensprüfung) oder
   vendoren und umbenennen (= weiterer Fork von ~2 MB Code)? Empfehlung: behalten.
10. **AUR:** Veröffentlichst du `alpe-shell` im AUR (und später `alpe-shell-git`)? Bis dahin baut
    `get.sh` aus dem PKGBUILD im Repo.
11. **Alte Ordner** (`~/.config/dms`, `~/.local/state/dms`, `~/.cache/dms`, `~/.config/hypr/dms`)
    nach dem Umzug liegen lassen bis `alpe umzug aufraeumen` – oder gleich löschen?
12. **`~/alpe` am Mac** nach dem Umzug entfernen (Benutzer brauchen es nicht mehr) oder liegen lassen?
13. **Release v1.0:** Das angehängte Archiv stammt von dd66c9d, nicht vom Tag-Commit. Willst du es
    ersetzen (`gh release upload v1.0 … --clobber` mit einem Archiv aus c988364 – mache ich nicht
    selbst) oder so lassen?
14. **Bilder** in `design/kde/bilder/` (`wallpaper.jpg` vom Februar 2026, `wall.png`,
    `jagged-peaks-wolkenzug.mp4`): bestätigst du, dass alle drei von dir stammen bzw. frei sind?
15. **caelestia-Hinweis** in `sourcecolor.go`: nur übernommene Gewichtungszahlen (ursprünglich aus
    Material Color Utilities, Apache 2.0). Reicht dir ein Herkunftsvermerk in `NOTICE`?
16. **KWin-Patch v4:** Von wem stammt die ursprüngliche Fassung, und unter welcher Lizenz (PR an
    DMS → MIT)? Ich nenne die Person in `NOTICE`, sofern du nichts dagegen hast.
17. **`dux-gop`/`dgop`** am Ende des Umzugs mit zum Entfernen anbieten? (Wird nach meiner Prüfung
    nicht gebraucht.)
