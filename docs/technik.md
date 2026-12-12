# Alpe – Technik

Wie Alpe aufgebaut ist und wie die einzelnen Teile arbeiten. Für Installation und Überblick siehe das
[README](../README.md).

Beschrieben ist Alpe 1.1: ein eigenes Paket `alpe-shell` mit Oberfläche, Plugins und Werkzeugen unter
`/usr/share/alpe` und dem Dienst `/usr/bin/alpe-dienst`. Die Werkzeuge heissen aus dem Paket `/usr/share/alpe/tools/…` (oder `alpe …`), in einer Kopie des
Repositorys `tools/…`. Wie Alpe bis 1.0 aufgebaut war, steht kurz am Schluss unter «Bis 1.0».

## Befehl `alpe`

Seit 1.1 bringt das Paket `alpe-shell` den Befehl als `/usr/bin/alpe`; `install.sh` legt kein `~/.local/bin/alpe` mehr
an (es ist nur noch der Übergang von 1.0, siehe «Umzug von 1.0 auf 1.1»). Eigene Befehle: `alpe version [--short]`,
`alpe doctor [dienst|pakete|sport]`, `alpe ram`, `alpe fastfetch`, `alpe kopfleiste [schlank|weg|aus|status]`, `alpe titelleisten
[status|aus|an]`, `alpe kde [status|ein|aus]`, `alpe kuerzel [status|vorgaben|zurueck]`,
`alpe design [status|export|apply]`, `alpe einrichten [--check]`, `alpe update`, `alpe umzug`, `alpe backup`,
`alpe restore ARCHIV`, `alpe start`, `alpe restart`, `alpe lock`, `alpe log`, `alpe test`,
`alpe entwicklung ein [PFAD]` bzw. `aus`, `alpe entfernen [--alles] [--check]`, `alpe help`. Alles andere geht
unverändert an den Hintergrunddienst (etwa `alpe-dienst ipc call …`, `alpe-dienst run` …).

`alpe entfernen --alles` entfernt das Repository, aus dem es läuft, nur wenn das ein Klon ist (mit `.git` oder
`bootstrap.sh`, etwa `~/alpe` von 1.0); aus einer Installation (Paket unter `/usr/share/alpe`, `get.sh --aus-quelle`
unter `~/.local/share/alpe`) nie – ein Klon `~/alpe` bleibt dann liegen.

## Umzug von 1.0 auf 1.1

`alpe umzug` (`tools/umzug.py`) zieht eine Einrichtung von Alpe 1.0 auf 1.1 um, in zehn Schritten: Prüfen, Sichern
(Archiv und Protokoll unter `~/.config/alpe/umzug-1.1/`), Paket, Dateien, Sperrbildschirm und Standbild, Kürzel,
Hyprland, Dienste, Einbindungen, Aufräumen. Jeder Schritt steht im Protokoll und setzt nach einem Abbruch fort;
Sicherungen werden nie verändert. `alpe umzug --check` zeigt alles vorher, ohne etwas zu ändern. Der Lauf endet mit
«Nächste Handgriffe»: Rechner neu starten (oder sofort an einem Terminal `alpe umzug --jetzt`), fremde Plugins nach
[plugins-anpassen.md](plugins-anpassen.md) anpassen, nach dem Neustart `alpe umzug aufraeumen --check` und `alpe umzug
aufraeumen` (entfernt den Bau und die umgezogenen Dateien von 1.0; `alpe doctor` erinnert daran, bis es gelaufen ist),
danach die Pakete von 1.0 mit dem Befehl des Systems entfernen, zurück mit `alpe umzug --zurueck` (am Ende steht, was
zurückgesetzt wird und was nicht).

Halte vor jeder Änderung (vor Sperre, Protokoll und Archiv; der Probelauf nennt sie):

- **XDG-Ordner ausserhalb von HOME** (`XDG_CONFIG_HOME`, `XDG_STATE_HOME`, `XDG_CACHE_HOME`, `XDG_DATA_HOME`):
  Rückgabewert 1; dieser Aufbau ist von Hand umzuziehen.
- **Basisordner in einer Sicherung:** liegt `~/.config`, `~/.local`, `~/.local/share`, `~/.local/state`, `~/.cache`
  bzw. ein XDG-Ordner – Verweise aufgelöst – in einer Sicherung der Schutzliste (etwa `~/.config` als Verweis auf
  `~/.config.vor-alpe`), Rückgabewert 1. Ebenso halten dann der Rückweg (`--zurueck`), `aufraeumen` und
  `--nur-dateien`; `get.sh` hält vor dem Paket (im Probelauf mit 0, sonst mit 1), seine beiden Rückwege
  (`--zurueck-start`, `--aus-quelle --zurueck`) mit 1, auch im Probelauf. Als Verweis zählen die Basisordner sonst
  nicht: durch sie schreibt der Umzug hindurch.
- **Verweise, an denen später ein Schritt warten müsste:** ist `~/.config/alpe/umzug-1.1` oder ein Ordner auf dem Weg
  dorthin ein Verweis, oder unter Hyprland `~/.config/hypr`, `~/.config/hypr/alpe`, ein Zielordner darunter oder
  `~/.config/environment.d` mit Umzuschreibendem: Rückgabewert 4. Andere Ordner hinter einem Verweis lassen den
  betroffenen Schritt fortsetzbar warten (Status «wartet», die Meldung nennt Ordner und Ausweg).
- **Lesefehler** bei der Prüfung der Verweise unter Hyprland (unter `~/.config/hypr`, `environment.d` oder
  `systemd/user`, etwa eine Datei ohne Leserecht): Rückgabewert 1.

Der Übergang von 1.0 (`alpe update`, `install.sh`) fragt dieselben Halte vor dem Paket ab – `tools/umzug.py` mit
`--auskunft xdg` (XDG und Sicherung) und `--auskunft verweise` (die Verweise oben) – und hält mit demselben Rückgabewert an (1 bzw. 4; ein
Lesefehler bei der Verweis-Prüfung zählt dort als 4), ohne Paket und ohne Umzug. Ist der Grund behoben, geht es mit
nochmals `alpe update` weiter, nicht mit `alpe umzug`: erst so kommt das Paket, dann der Umzug. `alpe doctor` nennt diese
Halte ebenfalls.

Den vollen Umzug lösen nur `alpe umzug` von Hand und der Weg aus, auf dem 1.0 aktualisierte: `alpe update` von 1.0
holt mit `git pull` den neuen Stand und ruft `install.sh` auf; das gibt an `alpe update --ohne-pull` ab, das nach
Rückfrage das Paket installiert und dann umzieht. Nach einem Rückweg fragt dieser Weg vor einem erneuten Umzug (ohne
Terminal nur ein Hinweis). `alpe start` ruft als Sicherheitsnetz nur `alpe umzug --nur-dateien`
(Einstellungen von 1.0 übernehmen, wenn `~/.config/alpe/settings.json` fehlt; den Rest holt `alpe umzug` nach).
`alpe einrichten`, `alpe kde ein` und `alpe doctor` nennen einen anstehenden Umzug nur. `alpe entfernen --alles` nennt
die älteste `hyprland.lua` vor Alpe aus dem Protokoll des Umzugs und spielt sie nicht zurück.

Hinweise zu 1.1 für umgezogene Rechner:

- **Anmeldeklang:** Den Klang `desktop-login` liefert Alpe nicht mehr mit, und `sound-theme-freedesktop` hat ihn nicht.
  Die Shell spielt ihn nur, wenn unter Einstellungen → Sounds der Schalter «Systemklänge» an ist (Vorgabe an), als
  «Sound-Theme» ein Systemthema (nicht «Integriert») gewählt ist, das ihn hat, und dort der Schalter «Login»
  eingeschaltet ist (Vorgabe aus; er erscheint nur bei einem solchen Thema); sonst bleibt es bei der Anmeldung still.
  Die übrigen Klänge kommen aus `sound-theme-freedesktop` (Lautstärke, Mitteilungen) bzw. aus den mitgelieferten Klängen von Harmony 2 (etwa Netzteil an/ab).
- **Standbild der Sperre:** Liegt im Ordner des eingespielten Designs (`$XDG_DATA_HOME/alpe/design/`, Vorgabe
  `~/.local/share/alpe/design/`) dasselbe Video wie im Paket, kopiert der Umzug das mitgelieferte Standbild daneben,
  falls es fehlt. Für ein eigenes Video gibt es kein mitgeliefertes Standbild – die Shell erzeugt es mit `ffmpeg`, ohne
  `ffmpeg` bleibt die Sperre ohne Standbild. Der Umzug ruft `alpe design apply` nicht auf.
- **`maclock.sh undo`** nimmt nur zurück, was `maclock.sh` von 1.1 umgestellt hat – nicht ein `apply` von 1.0 und nicht
  die vom Umzug umgeschriebenen Dateien (`*.vor-alpe-1.1`); zurück zu 1.0 geht es mit `alpe umzug --zurueck`.

## Eigene Skripte gegen die IPC von 1.0

Alpe 1.0 sprach den Dienst und die Oberfläche über den Befehl und die Namen der Shell an, auf der es gründete. In 1.1
heissen sie anders, und einen Übergang für die alten Namen gibt es in 1.1 nicht. Der Umzug schreibt die alten Namen in
den Hyprland-Dateien, in `hypridle.conf`, `hyprlock.conf` und in den KWin-Kürzeln um (Schritte «Kürzel» und «Hyprland»);
**eigene Skripte schreibt er nicht um** – sie sind von Hand nach dieser Tabelle anzupassen. Die Spalte «im Code» nennt,
wo der neue Name in 1.1 steht (bei «entfällt»: was es dort nicht mehr gibt); dieselbe Zuordnung wendet der Umzug an
(`befehl_neu` und `hypr_befehle_neu` in `tools/umzug.py`), ausser bei den Antworten der IPC, die nur Skripte auswerten,
und beim weggefallenen Ziel `welcome`.
Statt `alpe-dienst …` geht auch `alpe …`, ausser für die Befehle, die `alpe` selbst kennt (`alpe help`), etwa `doctor`,
`version`, `start`, `restart`: Alles andere reicht `alpe` an den Dienst weiter.

<!-- alpe-namen-ausnahme: umzug-ende – Tabelle der alten Namen von 1.0 für eigene Skripte (Plan 8) -->

| In 1.0 | In 1.1 | im Code |
|---|---|---|
| `dms ipc call ZIEL FUNKTION …` (auch `dms ipc …`) | `alpe-dienst ipc call ZIEL FUNKTION …` | `"ipc"` in `core/cmd/alpe-dienst/commands_common.go` |
| `dms ipc call dankdash wallpaper` (das Ziel `dankdash` gibt es nicht mehr) | `alpe-dienst ipc call dash toggle wallpaper` | `target: "dash"` und `function toggle(tab: string): string` in `shell/ShellIpc.qml`; `"id": "wallpaper"` in `shell/Alpe/Dash/DashRegistry.qml` |
| Seiten-IDs bei `ipc call settings …`: `dankbar`, `dankbar_settings`, `dankbar_appearance`, `dankbar_dot`, `dankbar_widgets`, `dank_dash`, `dank_island`, `dankdot` | `bar`, `bar_settings`, `bar_appearance`, `bar_dot`, `bar_widgets`, `dash`, `island`, `dot` (in derselben Reihenfolge) | `target: "settings"` in `shell/ShellIpc.qml`; `"id": "bar_settings"`, `"aliases": ["island"]` und `"aliases": ["dot"]` in `shell/Common/SettingsTabs.qml` |
| `dms dank16 …` | `alpe-dienst palette16 …` | `"palette16 [hex_color]"` in `core/cmd/alpe-dienst/commands_palette16.go` |
| `dms screenshot …`, `dms cl …`, `dms notify …` und die übrigen Unterbefehle | `alpe-dienst screenshot …`, `alpe-dienst cl …`, `alpe-dienst notify …` usw. | `"screenshot"` in `core/cmd/alpe-dienst/commands_screenshot.go`; `[]string{"cl"}` in `core/cmd/alpe-dienst/commands_clipboard.go`; `"notify <summary> [body]"` in `core/cmd/alpe-dienst/commands_notify.go` |
| `dms run`, `dms restart` | `alpe start`, `alpe restart` | `start)` und `restart)` in `tools/alpe` |
| `dms kill` | `alpe-dienst kill`; läuft Alpe als `alpe.service`, kann systemd die Shell danach neu starten – ganz beenden mit `systemctl --user stop alpe.service` (der Umzug lässt `dms kill` stehen und nennt die Zeile) | `shellApp.Commands()` in `core/cmd/alpe-dienst/commands_common.go`; `Restart=on-failure` in `packaging/systemd/alpe.service` |
| Layer-Namensräume in `layerrule`/`layer_rule`: `dms:…`, `dms:dankisland`, `dms-colorpicker`, `dms-screenshot` | `alpe:…`, `alpe:island`, `alpe:eyedropper`, `alpe:screenshot` | `"alpe:island"` in `shell/Modules/Bar/BarWindow.qml`; `"alpe:eyedropper"` in `core/internal/colorpicker/picker.go`; `"alpe:screenshot"` in `core/internal/screenshot/region.go` |
| Ereignis an die Shell `hl.dsp.event("dms:geometry")` | `hl.dsp.event("alpe:geometry")` | `"alpe:geometry"` in `shell/Services/CompositorService.qml` |
| Umgebung `ALPE_DANKBAR_LAYER`, `ALPE_DANKISLAND_LAYER` | `ALPE_BAR_LAYER`, `ALPE_ISLAND_LAYER` | `"ALPE_BAR_LAYER"` und `"ALPE_ISLAND_LAYER"` in `shell/Modules/Bar/BarWindow.qml` |
| Aufrufe `dms://…` | entfallen (der Umzug lässt die Zeile stehen und nennt sie) | `entfällt (0.8 Nr. 14)` in `tools/umzug.py` |
| Antworten der Ziele `island` und `dot` (etwa auf `ipc call island move …`): `DANK_ISLAND_…`, `DANK_DOT_…` | `ISLAND_…`, `DOT_…` (etwa `ISLAND_MOVED`, `DOT_NOT_FREE`) | `target: "island"`, `target: "dot"` und `"DOT" : "ISLAND"` in `shell/Modules/Island/Island.qml` |
| `ipc call welcome …` | entfällt (das Ziel gibt es in 1.1 nicht) | `target: "welcome"` fehlt unter `shell/` |

<!-- alpe-namen-ausnahme: umzug-ende -->

## Aufbau

Seit 1.1 liegt der ganze Quellbaum im Repository; die Herkunft aus der Dux Modular Shell (DMS) steht in `NOTICE`. Das
Paket `alpe-shell` baut und installiert ihn mit dem `Makefile` (Oberfläche, Plugins, Design und Werkzeuge unter
`/usr/share/alpe`; der Dienst als `/usr/bin/alpe-dienst`, der Befehl `/usr/bin/alpe`; die Unit `alpe.service`):

1. **Oberfläche** (`shell/`, Quickshell/QML), mit der **KWin-Unterstützung**: ein KWin-Skript als Brücke
   (`shell/Services/kwin/alpe-bridge.js`) für Arbeitsflächen, Fensterliste, Leiste und Dock; unter anderen
   Fensterverwaltungen bleibt sie untätig.
2. **Was Alpe gegenüber dem Ursprung an der Oberfläche geändert hat**, nach Themen:
   - **Name und Zeichen:** `shell/Common/Brand.qml` hält Name, Version, Codename und Adresse. Seit 1.1 tragen
     Quelltexte und Übersetzungen selbst die Namen von Alpe; `I18n.tr` ersetzt nichts mehr (bis 1.0 tat es das zur
     Laufzeit).
   - **KDE Plasma:** Sperre über logind und den KDE-Sperrbildschirm (im Alpe-Design, Sperre beim
     Start über `LockOnStart`), Bildschirme aus mit `kscreen-doctor`, Helligkeit über Plasma
     (`scripts/alpe-brightness.py`), Tastenkürzel heissen in KDE «Alpe: …».
   - **Griffleisten:** Fenster ohne Titelleiste am oberen Rand ziehen, Einrasten am Bildschirmrand,
     Fenstermenü per Rechtsklick, Grösse an Ecken und Rändern ändern (siehe unten).
   - **Einstellungen:** nur, was der Rechner hat; unter KWin eigene Seiten für Fensterregeln,
     Fenster & Effekte, Tastenkürzel, Dienste (`scripts/alpe-kwin.py`), dazu Leistung,
     Geräte-Akkus, Wartung, Seitenauswahl, Sport und «Sperrbildschirm gestalten».
   - **Geräte:** Erkennung von Desktop und Laptop («Dieses Gerät»), Funk-Headsets
     (`scripts/alpe-headset.py`), Ladegrenze und Zuklappen (`scripts/alpe-root.sh`),
     Tastaturbeleuchtung.
   - **Hyprland:** Unschärfe einstellbar, hyprlock in den Einstellungen gestalten, Fenster anklicken
     für Fensterregeln.
   - **Wetter und Übersicht:** amtliche Regenmenge und Quelle in der Tagesprognose, Systemmonitor
     mit Auslastung statt Temperatur, Datum nach Landessprache.
3. **Hintergrunddienst** `alpe-dienst` (`core/`, Go): Teile davon lassen sich vor dem Start abschalten
   (`~/.config/alpe/aus`, `core/internal/server/alpe_off.go`; siehe «Leistung»).
4. **Plugins** (`plugins/`): MeteoSchweiz, Radar, Sport und Claude Code Usage, unabhängig vom Shell-Code.

Ausserhalb davon liegen das Design (`design/`), die Sperre (`lockscreen/`: das Paket für KDEs Sperrbildschirm und die
Vorlage `hyprlock.conf`) und die Werkzeuge in `tools/`.

## Sport

Plugin `alpeSport`: ein Tab «Sport» und eine Übersichtskarte «Sport heute» im Dashboard
(`alpe-dienst ipc call dash open plugin_alpeSport`). Aufbau wie FotMob:

- **Links** die Wettbewerbe, darüber «Alle Spiele», «Live» und «Favoriten». Die Zahl neben einem Eintrag
  zählt die laufenden Spiele.
- **Mitte** die Spiele des gewählten Tages, nach Wettbewerb (Datumsleiste, Pfeiltasten links/rechts), oder
  die Seite eines Wettbewerbs mit «Spiele» und «Tabelle».
- **Rechts** das Spieldetail mit Übersicht (Verlauf, Topspieler, Infos), Statistik und Aufstellung bzw.
  Boxscore. Unter etwa 1000 px Breite legt es sich über die Liste (Esc oder Pfeil schliesst).

Breite und Höhe des Tabs lassen sich im Bearbeiten-Modus des Dashboards ziehen; für alle drei Spalten
nebeneinander 8 Spalten breit. Welche Wettbewerbe erscheinen, steht in den Optionen des Tabs
(Einstellungen → Dashboard). Champions League, Europa League und Super League sind wählbar, aber aus.

Länderspiele der Schweiz: «Nati Fussball» kommt aus dem Spielplan des Teams bei ESPN (alle Wettbewerbe,
mit Spieldetail). «Nati Eishockey» liest die Resultate-Seite von sihf.ch, weil die Statistik-Schnittstelle
keine Länderspiele führt – dort gibt es Datum, Turnier, Ort und Resultat, aber keine Anspielzeit und kein
Detail.

Fehlersuche: `/usr/share/alpe/plugins/alpeSport/sport selftest --text` prüft jede Quelle mit Zeitmessung
(auch in `alpe doctor`); langsame und fehlgeschlagene Abrufe stehen in `~/.cache/alpe/sport/log.txt`.

Favoriten: Stern beim Team im Spieldetail oder Rechtsklick auf eine Tabellenzeile. Gespeichert in den
Plugin-Daten (`favorites`, je `Sportart:Team-ID`, etwa `hockey:<ID>` für eine Mannschaft der National League).

Quellen, ohne Schlüssel und nicht offiziell dokumentiert: ESPN (`site.api.espn.com`) für Fussball und NBA,
die Statistik-Schnittstelle des Verbands (`data.sihf.ch`) für die National League. Das Hilfsprogramm
`plugins/alpeSport/sport` vereinheitlicht beide (`sport day [JJJJ-MM-TT]`, `sport league ID`,
`sport match ID SPIEL`, Ausgabe JSON) und braucht nur Python. Während ein Spiel läuft, lädt der Tab alle
30 s nach, sonst seltener und nur, solange er sichtbar ist. Antworten und Logos liegen in
`~/.cache/alpe/sport`; fällt eine Quelle aus, bleibt der letzte Stand stehen. Die Statistik-Schnittstelle der
National League liefert keine Logos; sie kommen von TheSportsDB (`HOCKEY_LOGOS` im Hilfsprogramm), fehlende
Vereine zeigen Kürzel in den Vereinsfarben (`HOCKEY_TEAMS`).

Vorschau ohne Shell: `python3 entwicklung/sportharness/make_fixtures.py`, dann
`python3 entwicklung/sportharness/shot.py entwicklung/sportharness/scenes/tab_wide.qml bild.png`.

## Sperrbildschirm gestalten

Stil «Eigenes Layout» (Vorgabe): Texte, Bilder und Passwortfeld frei angeordnet. Gestaltet wird in den
Einstellungen unter Sicherheit → **Sperrbildschirm gestalten**: Die Vorschau ist der echte
Sperrbildschirm; Elemente anklicken, ziehen, mit dem Mausrad vergrössern, Feinheiten in den Karten.

Eine Ansicht für alles: `shell/Modules/Lock/Alpe/HyprlockView.qml` (mit Vorlage `layout.js` und
Schriften) zeichnet die Vorschau, die Sperre der Shell (Hyprland) und – beim Einrichten ins KDE-Design
kopiert – den KDE-Sperrbildschirm. Gespeichert wird das Layout als JSON: unter KWin in `kscreenlockerrc`
(`[Greeter][LnF][General] Layout`), sonst in den Einstellungen der Shell (`alpeLockLayout`).

Ohne eigenes Layout gilt die neutrale Vorlage `lockscreen/hyprlock.conf` des Pakets, umgesetzt von
`tools/hyprlock2qml.py`. Bilder darin erwartet die Vorlage unter `~/Pictures/Hyprlock/`. Eine eigene
`~/.config/alpe/hyprlock.conf` (Alpe 1.0) liest der KDE-Sperrbildschirm seit 1.1 nicht mehr; `lockscreen.sh status`
nennt sie, übernommen wird sie mit `lockscreen.sh hyprlock DATEI` (einmal auch vom Umzug, Plan 0.8 Nr. 86). Das Sperrpaket
kommt mit dem Paket (`/usr/share/plasma/shells/org.alpe.desktop`); ins Home kopiert Alpe nichts mehr.

    bash /usr/share/alpe/tools/lockscreen.sh hyprlock /pfad/hyprlock.conf   (KDE) hyprlock.conf als Layout übernehmen
    bash /usr/share/alpe/tools/lockscreen.sh show                           (KDE) 15 s zur Ansicht
    bash /usr/share/alpe/tools/maclock.sh [apply|undo]                      (Hyprland) hyprlock durch die Shell-Sperre ersetzen

**Am Mac (Hyprland) bleibt hyprlock die Sperre.** «Sperrbildschirm gestalten» liest und schreibt dort
`~/.config/hypr/hyprlock.conf` (`shell/scripts/alpe-hyprlock.py`): Alpe schreibt die Blöcke background,
label, image, shape und input-field neu; general, auth, animations und `$variablen` bleiben. Vor jedem Schreiben
liegt eine Sicherung in `~/.local/state/alpe/hyprlock/` (die erste zusätzlich als `hyprlock.conf.vor-alpe`).
Folgt der Hintergrund dem Desktop, trägt die Datei die Marke `# alpe: hintergrund = desktop`, und die Shell
tauscht das Bild bei jedem Wechsel des Desktop-Bilds (bei Video das Standbild). Die Sprache für Wochentag und
Monat steht als `LC_TIME=… date` im Text. Deckkraft von Bildern kennt hyprlock nicht; die Seite blendet sie aus.

Wahlweise sperrt stattdessen die Shell selbst (Einstellungen → Sicherheit → Sperrbildschirm):
`maclock.sh` ersetzt dafür in `~/.config/hypr` (`.conf` und `.lua`) Aufrufe von hyprlock durch
`alpe-dienst ipc call lock lock`, stellt `lock_cmd` von hypridle um und ersetzt das Sperren beim Start durch die
Einstellung `lockAtStartup`. Ohne `apply` zeigt es nur; jede geänderte Datei bekommt eine Sicherung (`*.vor-alpe`).
`undo` spielt eine Datei nur zurück, wenn sie genau dem Ergebnis von `apply` aus der Sicherung gleicht, sonst nennt es
sie; das Ergebnis von `maclock.sh` aus 1.0 (`dms ipc call lock lock`) erkennt es nicht – dort geht es nur von Hand.

## Fensterregeln: Fenster anklicken

Wie im KDE-Dialog: In den Fensterregeln **Fenster anklicken** drücken, dann das gewünschte Fenster
anklicken. Alpe öffnet eine neue Regel mit Klasse und Titel.

- **KWin:** über `queryWindowInfo` von KWin (Fadenkreuz von KWin). Die neue Regel bekommt die Klasse
  und den Titel (genau); unter «Fenstertitel» lässt sich das auf «enthält», «Regulärer Ausdruck» oder
  «Titel egal» stellen (`title`/`titlematch` in der `kwinrulesrc`, wie im KDE-Dialog).
- **Hyprland:** über `slurp -p` und `hyprctl clients` (`shell/scripts/alpe-hypr-pick.py`). Bei
  überlappenden Fenstern gewinnt das oberste (Spezial-Arbeitsfläche, schwebend, zuletzt fokussiert).
  Der Titel wird als Regex maskiert (`^Downloads \(2\)$`). Esc bricht ab. Ohne `slurp` nimmt Alpe nach
  3 Sekunden das fokussierte Fenster.

## Hyprland: Unschärfe

Einstellungen → System → **Fenster & Effekte** zeigt unter Hyprland einen Modus für die Unschärfe: «Standard»
(wie unter «Interface-Stil» eingestellt), mit Feineinstellungen (Körnung, Kontrast, Helligkeit, Sättigung,
`ignore_opacity`, `new_optimizations`, Popups, Spezial-Arbeitsflächen) oder ganz aus. Geschrieben wird über die
Lua-Konfiguration, die die Shell ohnehin erzeugt (`HyprlandService.blurLines`), es gibt also keinen zweiten Ort.
«Robust einstellen» setzt die Werte, die am seltensten Darstellungsfehler zeigen; eine Karte zeigt live,
was Hyprland gerade verwendet (`hyprctl getoption`).

## MacBook: Dieses Gerät

- **Akku schonen:** Ladegrenze 50–100 % (`charge_control_end_threshold`, am MacBook `macsmc-battery`).
  Der Kernel vergisst sie beim Neustart; der Systemdienst `alpe-ladegrenze` setzt sie wieder.
- **Zuklappen:** Verhalten im Akkubetrieb, am Netzteil und mit externem Bildschirm
  (`/etc/systemd/logind.conf.d/60-alpe-deckel.conf`).
- **Tastaturbeleuchtung:** Helligkeit, aus nach einer Zeit ohne Eingabe und beim Sperren.

Was Root braucht, läuft über `pkexec` und `shell/scripts/alpe-root.sh`, das jede Eingabe prüft.

## Leistung

Einstellungen → System → **Leistung** zeigt Speicher (PSS) und CPU von Oberfläche und Dienst
(`shell/scripts/alpe-perf.py`, nur solange die Seite offen ist). Teile des Dienstes, die ein Rechner nicht
braucht, stehen in `~/.config/alpe/aus` und starten dann gar nicht (`core/internal/server/alpe_off.go`):
`bluetooth`, `wellbeing`, `clipboard`, `location`, `trayrecovery`, `evdev`, `notifyactions`. Das wirkt nach einem
Neustart der Shell (`alpe restart`); seit 1.1 ist der Dienst immer der von Alpe (siehe «Unterbau»).

## Ein weiterer Rechner

Es gibt nur eine Ausgabe von Alpe. Was ein Rechner hat (Akku, WLAN, KWin oder Hyprland,
Tastaturbeleuchtung), erkennt die Shell zur Laufzeit; Einstellungen → System → «Dieses Gerät»
zeigt das Ergebnis. Am einfachsten richtet `get.sh` alles ein (siehe README): Paket `alpe-shell`, `alpe einrichten`,
Umschalten, Design – jeder Paketbefehl und jeder Eingriff in die Sitzung nach Rückfrage am Terminal.

Für die Entwicklung ohne Paket: `get.sh --aus-quelle` baut `~/alpe` (geklont nach Rückfrage, ein vorhandenes Repository
ohne `git pull`) und installiert es mit `make install PREFIX=~/.local`. Vorher hält es die Liste der Dateien unter
`~/.local/share/alpe/aus-quelle-dateien` fest (ein zweiter Lauf behält die Einträge des ersten; bis er fertig ist, gilt die
vorige Liste als `aus-quelle-dateien.vorher` weiter, nach weiteren Abbrüchen um deren Listen erweitert – bricht er ab,
auch mehrmals hintereinander, lässt er sich fortsetzen oder zurücknehmen) und hält an, wenn an einem dieser Pfade schon
etwas Fremdes liegt; der Schluss nennt die Laufzeit-Abhängigkeiten aus dem PKGBUILD bzw. der Spec des Checkouts
(geprüft werden sie nicht); nach der Installation legt es eine Kopie der Unit mit Kopfzeile unter
`~/.config/systemd/user/alpe.service` an (sie verdeckt später die Unit eines Pakets; `alpe doctor` nennt sie). Nur ohne
Alpe 1.0 und ohne Paket `alpe-shell`. `get.sh --aus-quelle --zurueck` entfernt genau diese Dateien und die Kopie der Unit,
soweit unverändert; ist Alpe noch eingerichtet (`alpe kde ein`, eingeschaltete Unit, Sperre), hält es an – zuerst
`~/.local/bin/alpe kde aus` bzw. `~/.local/bin/alpe-dienst systemd disable`, unter KDE dazu die Sperre zurück
(`alpe einrichten` hat sie eingestellt): `bash ~/.local/share/alpe/tools/lockscreen.sh use kde`. Ohne Liste und ohne
eigene Unit-Kopie hält der Rückweg nicht an (nichts zu entfernen). Ein nur ausgeschaltetes, noch laufendes Alpe läuft bis
zum Abmelden weiter. `alpe entfernen` lässt die Liste stehen.

`bootstrap.sh` war der Weg von Alpe 1.0 (Shell-Code aus `~/alpe`, Start über einen Drop-in an `dms.service` bzw. über
`~/.config/hypr/alpe.conf`). Es richtet nichts mehr ein:

- `bash ~/alpe/bootstrap.sh` nennt nur den Weg über das Paket (Rückgabewert 1);
- `bash ~/alpe/bootstrap.sh --check` zeigt bei einer Einrichtung von 1.0 den Probelauf des Umzugs (`alpe update` zieht
  um), sonst den Hinweis;
- `bash ~/alpe/bootstrap.sh --undo` nimmt die Umlenkung von 1.0 zurück: den Drop-in
  `~/.config/systemd/user/dms.service.d/alpe.conf`, `~/.config/hypr/alpe.conf` und die Zeile `source = …/hypr/alpe.conf`
  in `hyprland.conf` (über eine Temp-Datei; `hyprland.conf.vor-alpe` bleibt). Solange ein Umzug offen ist, hält es an
  und ändert nichts. Ist Alpe 1.1 da (Paket oder ein Umzug), entfernt es nur diese eigenen Dateien, je mit Sicherung
  `<datei>.vor-undo`, ruft weder `systemctl` noch `tools/backend.sh` und nennt `systemctl --user daemon-reload`.
  Wird `alpe.conf` anders eingebunden, als `bootstrap.sh` von 1.0 es schrieb (genau `source = <Pfad>/hypr/alpe.conf`
  mit dem eigenen Pfad), bleiben Zeile und Datei und werden genannt; ebenso, wenn sie vom Nutzer erweitert oder ein
  Verweis ist – in beiden Welten. Liegt schon eine abweichende `<datei>.vor-undo`, hält es dort an und nennt, wann sie
  angelegt oder zuletzt verändert wurde und welchen Stand sie hält; die Sicherung von `hyprland.conf` entsteht erst
  unmittelbar vor dem Umbenennen, ein abgebrochener Lauf lässt sich fortsetzen. `--undo --check` zeigt nur (auch, woran
  der echte Lauf anhielte). `alpe entfernen` hält bei einem offenen Umzug zu Beginn an (Rückgabewert 4, nichts
  geändert), ebenso, wenn der Stand des Umzugs nicht lesbar ist – dann nennt es den Ordner des Umzugs samt Archiven,
  `~/.config/hypr/.dms-backups/` und den Ausweg (`alpe umzug --auskunft unlesbar` und `alpe doctor` zeigen, was nicht lesbar ist; das
  Protokoll von Hand richten, nichts darunter löschen oder verschieben); es ruft `--undo`; hält das an oder lässt es
  etwas stehen (4 bzw. 1), bleiben mit `--alles` auch das Repository, aus dem es läuft (in der Regel `~/alpe`),
  und `~/.local/lib/alpe`, und es endet mit 1. Ohne
  `bootstrap.sh` (aus dem Paket) nennt `alpe entfernen` einen verbliebenen Drop-in nur und endet ebenfalls mit 1 –
  der Schluss sagt dann, dass etwas liegen blieb.

Die Einstellungen eines Rechners (`~/.config/alpe/settings.json`) wandern nicht mit; jeder
behält seine eigenen. Nur wenige Dinge setzt `alpe einrichten` (über `tools/activate-plugins.py`), und
nur, wo sie fehlen: Die Plugins MeteoSchweiz, Radar und Sport werden eingeschaltet, MeteoSchweiz
kommt an die erste Stelle der Wetteranbieter, und das Element «Sport» kommt einmal rechts in die Leiste. Ein bewusst
ausgeschaltetes Plugin bleibt aus, ein entferntes Element kommt nicht wieder.

## Unterbau

Hintergrunddienst und Oberfläche müssen zusammenpassen. Seit 1.1 kommen beide aus demselben Paket `alpe-shell`
(`/usr/bin/alpe-dienst`, `/usr/share/alpe/shell`); ein Update des Pakets erneuert beide zugleich, danach `alpe restart`.
`alpe.service` startet die Shell über `alpe start`; die Unit hält ein laufendes `dms.service` an
(`Conflicts=dms.service`), damit nie zwei Shells laufen.

Für die Entwicklung gibt es zwei Wege ohne Neubau des Pakets:

- **Entwicklungsmodus** (`alpe entwicklung ein [PFAD]`, zurück mit `alpe entwicklung aus`): baut den Dienst aus dem
  Repository nach `~/.local/lib/alpe/alpe-dienst` (erst in einen neuen Ordner, dann umgeschaltet; scheitert der Bau,
  bleibt der bisherige Stand) und legt den Drop-in `~/.config/systemd/user/alpe.service.d/entwicklung.conf` an, der
  `ALPE_SHELL_DIR` auf die Oberfläche im Repository und `ALPE_DIENST` auf den Bau setzt (dazu
  `ALPE_DISABLE_HOT_RELOAD=0`); unter KDE entsteht eine Nutzerkopie des Sperrpakets. Neu gestartet wird nichts – das
  macht `alpe restart`; `alpe update` hält Alpe dann an, holt mit `git pull`, baut neu und startet es wieder.
- **Ohne Paket** (`get.sh --aus-quelle`, siehe «Ein weiterer Rechner»): `make install PREFIX=~/.local`.

Gebaut wird mit `go` und `make` (`sudo pacman -S --needed go make`, Fedora: `sudo dnf install golang make`). Go muss
mindestens die Fassung aus `core/go.mod` haben. Weder der Entwicklungsmodus noch `get.sh --aus-quelle` setzen
`GOTOOLCHAIN`; unter Fedora gilt `GOTOOLCHAIN=local` (in `go.env` des Pakets `golang`), ein älteres Go lädt dort also
nichts nach, der Bau bricht ab. Dann entweder ein `golang` in der verlangten Fassung oder den Bau von Hand mit
`GOTOOLCHAIN=auto` (Go lädt die passende Toolchain aus dem Netz), etwa `GOTOOLCHAIN=auto alpe entwicklung ein`; unter
Fedora 42 und älter setzt `go.env` zudem `GOSUMDB=off`, dann scheitert das Nachladen ohne Prüfsumme – dort zusätzlich
`GOSUMDB=sum.golang.org`.

## Neue Version des Ursprungsprojekts

Seit 1.1 liegt der ganze Quellbaum im Repository (siehe «Bis 1.0» für den Weg davor). Neue Stände des Ursprungs (der
Dux Modular Shell, siehe [NOTICE](../NOTICE)) kommen nicht mehr von selbst herein, auch Sicherheitskorrekturen nicht –
das ist der bewusste Preis der Abspaltung. Stattdessen werden einzelne Commits des Ursprungs gezielt geprüft und, wenn
sie Alpe betreffen, von Hand übernommen.

**Zuordnung.** Alpe gründet auf dem Stand `v2.1.2` des Ursprungs (`upstreamVersion` in `shell/Common/Brand.qml`). Die
Oberfläche liegt dort unter `quickshell/`, hier unter `shell/`; der Dienst liegt in beiden unter `core/`, sein Programm
dort unter `core/cmd/dms/`, hier unter `core/cmd/alpe-dienst/`. Viele Namen sind umbenannt (Dateien, Bezeichner, IPC;
siehe «Eigene Skripte gegen die IPC von 1.0»), ein Patch des Ursprungs passt darum oft nur teilweise.

Zwei Teile kommen nicht aus diesem Repository des Ursprungs:

- Der Baustein dux-qml-common (dort ein eigenes Repository, im Ursprung als Ordner DCommon eingebunden) liegt hier unter
  `shell/Alpe/`, übernommen im Stand `0877466` (NOTICE). Seine Commits zeigt das Log des Ursprungs nur als neuen Stand
  des eingebundenen Repositorys – sie werden in jenem Repository selbst auf dieselbe Weise geprüft.
- Die Go-Module dux-go und dux-gop bindet der Dienst weiter als Module ein (`core/go.mod`); ihre Korrekturen kommen nur
  mit einer neuen Fassung in `core/go.mod` herein, die wie jede andere Änderung geprüft wird.

**Beobachtete Bereiche** – hier zuerst nachsehen, besonders bei Sicherheitskorrekturen:

- Sperre und PAM: `shell/Modules/Lock/`, `core/internal/pam/`
- Mitteilungen: `shell/Services/NotificationService.qml`
- Netzwerk: `core/internal/server/network/`

Im Ursprung liegen diese Teile unter denselben Pfaden, mit `quickshell/` statt `shell/`.

**Einzelne Commits prüfen** (in einem Klon dieses Repositorys; nur lesend gegenüber dem Ursprung):

```
git remote add --no-tags ursprung https://github.com/duxlabs-dev/dux-shell
git remote set-url --push ursprung nicht-pushen
git fetch ursprung
git fetch ursprung refs/tags/v2.1.2:refs/remotes/ursprung/v2.1.2
git log --oneline ursprung/v2.1.2..ursprung/HEAD -- quickshell/Modules/Lock core/internal/pam
git show --stat COMMIT
git show COMMIT -- quickshell/ | git apply --check -v -p2 --directory=shell
git show COMMIT -- core/ | git apply --check -v
```

`--no-tags` hält die Tags des Ursprungs aus den eigenen Tags heraus (sonst lägen fremde `v…` neben denen von Alpe, und
ein `git push --tags` brächte sie ins Repository von Alpe); den einen Stand, auf dem Alpe gründet, holt die vierte Zeile
als `ursprung/v2.1.2` neben die Zweige des Ursprungs. Die zweite Zeile stellt die Push-Adresse auf einen ungültigen
Namen; ein versehentliches `git push ursprung` scheitert dann. `git fetch` legt `ursprung/HEAD` an (sonst `git remote
set-head ursprung --auto`). Die Zeile mit `git log` listet die Commits seit dem Stand von Alpe, die die genannten Pfade
ändern (weitere Pfade anhängen). Die letzten zwei Zeilen ändern nichts: Sie prüfen nur, ob der Teil des Commits unter
`quickshell/` noch auf `shell/` passt (`-p2` nimmt `a/quickshell/` weg, `--directory=shell` setzt `shell/` davor) bzw. der
Teil unter `core/` auf `core/`. Passt er nicht, ist meist ein Name umbenannt – dann den Commit lesen und die Änderung von
Hand übernehmen. Jede Übernahme ist ein eigener Commit, der den Commit des Ursprungs mit vollem Hash nennt, und läuft
durch dieselben Prüfungen wie jede andere Änderung.

## Griffleisten

Die Fensterregel «keine Titelleiste» nimmt den Fenstern ihren Griff. Ersatz: Auf dem oberen
Rand jedes solchen Fensters liegt ein unsichtbarer Streifen, der es verschiebt (Doppelklick:
maximieren). So greifen die Teile ineinander:

1. `shell/Services/kwin/alpe-bridge.js` (läuft in KWin) kennt Lage und Stapelfolge aller Fenster und
   meldet mit jedem Zustand, wo der obere Rand sichtbar ist (`grips`). Ausgelassen werden
   Vollbild, minimierte Fenster, Fenster mit KWin-Titelleiste, ausgenommene Programme und
   solche, die ihre Titelleiste selbst zeichnen (erkannt am eigenen Schatten:
   `bufferGeometry` grösser als `frameGeometry`).
2. `shell/Modules/WindowGrips.qml` legt über jede gemeldete Stelle eine kleine Layer-Shell-Fläche.
   Solange ein Popout oder Dialog der Shell offen ist, ruhen die Flächen.
3. Ein Druck ruft über kglobalaccel das Tastenkürzel `alpe-grip-begin` auf. Das Skript sucht
   die Leiste unter dem Zeiger und führt das Fenster nach (`workspace.cursorPosChanged`), bis
   `alpe-grip-end` kommt, das Fenster verschwindet oder der Zeiger fünf Sekunden ruht.

Der Streifen sitzt rittlings auf dem Rand: `windowGripHeight` Pixel im Fenster (diese Klicks
erreichen das Programm nicht mehr, deshalb wenig) und `windowGripOutside` Pixel darüber, dort
aber nur, wo kein anderes Fenster liegt. Von Hand auslösen, etwa zur Fehlersuche:

    busctl --user call org.kde.kglobalaccel /component/kwin org.kde.kglobalaccel.Component invokeShortcut s alpe-grip-begin

Dazu:

- Über einem Streifen zeigt der Zeiger eine offene Hand, beim Ziehen eine geschlossene.
- Losgelassen am linken oder rechten Bildschirmrand füllt das Fenster die Hälfte, in einer Ecke
  ein Viertel, am oberen Rand wird es maximiert. Eine Fläche zeigt vorher, wohin es geht.
  Ränder, an die ein weiterer Bildschirm grenzt, sind Durchgänge und rasten nicht ein.
  Abschalten: Einstellungen → KWin & Plasma → «Am Bildschirmrand einrasten».
- Rechtsklick auf den Streifen: Minimieren, Maximieren, Im Vordergrund halten, Auf allen
  Arbeitsflächen, Schliessen.
- Auch die Fenster der Shell (Einstellungen, Systemmonitor) haben einen Streifen.
- In den beiden unteren Ecken liegt je eine Fläche von 18 px; der Zeiger wird zum
  Doppelpfeil, Ziehen ändert die Grösse (mindestens 160 × 100). Abschalten: «Grösse an den
  unteren Ecken ziehen» (`windowGripCorners`).

## Sperrbildschirm

Unter KWin sperrt KDEs `kscreenlocker`. Welches Design er zeigt, steht in
`~/.config/plasmashellrc` unter `[Shell] ShellPackage`. Fehlt das genannte Paket oder lädt es
nicht, fällt er auf ein Notdesign zurück (blau, «Lockscreen QML outdated»).

`lockscreen/org.alpe.desktop` ist ein eigenes Design im Alpe-Look: Hintergrund des Desktops,
weichgezeichnet und abgedunkelt. Stil «klar» (Vorgabe): Datum in Versalien, schlanke Uhr in
einer Zeile (Inter, sonst Noto Sans), Name mit Bild oder Initiale, Passwortfeld aus Milchglas
mit Pfeilknopf. Stil «slab»: Stunden und Minuten übereinander in Alfa Slab One
(`kscreenlockerrc [Greeter][LnF][General] Style=slab`, oder Schalter in den Einstellungen). Es
braucht nur QtQuick; fehlt Plasmas Tastaturmodul, entfällt nur der Hinweis zur Feststelltaste.

    bash /usr/share/alpe/tools/lockscreen.sh status
    bash /usr/share/alpe/tools/lockscreen.sh install   # das Paket 5 s im Testmodus laden, dann einschalten (kopiert nichts)
    bash /usr/share/alpe/tools/lockscreen.sh use kde   # zurück zu KDEs Design
    bash /usr/share/alpe/tools/lockscreen.sh repair    # nur einen ungültigen Eintrag entfernen

Eingeschaltet wird nur, was im Testmodus fehlerfrei lud. Ein Eintrag, der auf ein fehlendes
oder kaputtes Paket zeigt (etwa ein übrig gebliebenes `caelestia.desktop`), wird entfernt; das
Paket wandert nach `~/.local/share/alpe/alte-shells`. In den Einstellungen (Sperrbildschirm)
lassen sich Design, Unschärfe und Abdunkeln wählen; der Hintergrund folgt dem Desktop.

Notausgang, falls eine Sperre nicht aufgeht: Strg+Alt+F3, anmelden,
`loginctl unlock-sessions`, zurück mit Strg+Alt+F1 (oder F2).

## Headset-Akku

UPower meldet nur Geräte, die der Kernel als Akku kennt (die Logitech-Maus etwa). Funk-Headsets
mit eigenem Empfänger brauchen ein Werkzeug, das ihr HID-Protokoll spricht:

    paru -S headsetcontrol        # HyperX Cloud II Wireless (03f0:0696, 03f0:018b, 0951:1718) u. v. a.
    paru -S hyper-headset-bin     # HyperX, ausdrücklich auch Cloud II Core Wireless

Danach den Empfänger einmal aus- und einstecken (udev-Regel). Prüfen:

    lsusb | grep -i -e hyperx -e 03f0 -e 0951
    python3 /usr/share/alpe/shell/scripts/alpe-headset.py

Die Antwort von `hyper_headset_cli --json` ist nicht dokumentiert; das Skript sucht darin nach
Bedeutung (Feldnamen mit `battery`, `charg`, `connect`). Stimmt etwas nicht, die Rohausgabe
ansehen und `parse_generic` anpassen.

## Tests

Alles auf einmal, genau wie auf GitHub:

    alpe test                       (oder: bash tools/test.sh)

Das sind:

    node tests/test_bridge.js       (KWin-Brücke shell/Services/kwin/alpe-bridge.js, braucht node)
    python3 tests/test_*.py         (Wetter, Radar mit h5py, Headset, Helligkeit, KWin-Helfer,
                                     hyprlock, Gerät, Fenster anklicken unter Hyprland …)
    bash -n DATEI                   (Syntax je Skript einzeln: get.sh, install.sh, bootstrap.sh, tools/*.sh,
                                     tools/alpe, packaging/*/*.sh)
    entwicklung/pageharness/loadall.py
                                    (jede Alpe-Einstellungsseite muss laden; braucht PySide6,
                                     sonst übersprungen)
    go test ./internal/server -run TestReadAlpeOff   (in core/, braucht go; dazu PAM und Richtlinie)

### Prüfung auf persönliche Werte

`tests/test_werte.py` durchsucht über `tools/werte-pruefen.py` alle versionierten Textdateien nach
Pfaden in ein Home-Verzeichnis, Benutzer- und Rechnernamen, IP- und MAC-Adressen, Gerätekennungen und
Koordinaten eines Wetterorts. Von Hand, auch gegen einen anderen Ordner:

    python3 tools/werte-pruefen.py [ORDNER] [--ausnahmen] [--ohne-ausnahmen]

- **Benutzername** heisst zweierlei, beides zur Laufzeit vom Rechner gelesen und nie im Repository
  abgelegt: der Name des Kontos und der Name des Home-Ordners, wenn er davon abweicht (oft der Vorname).
  Gesucht wird als ganzes Wort, ohne Rücksicht auf Gross- und Kleinschreibung. Für Namen gibt es keine
  Ausnahme mehr: `LICENSE` und `NOTICE` nennen als Urheber nur das Pseudonym «alpemessi»
  (Plan 0.8 Nr. 161 (11)); der Test prüft den Wortlaut beider Vermerke auch in der CI, wo das Konto
  `runner` heisst und kein Name gesucht wird.
- **Koordinaten** (Plan 0.8 Nr. 161 (12)): ein Paar Breite/Länge im Raum der Schweiz (Breite 45–47.x,
  Länge 5–10.x, je mit mindestens zwei Nachkommastellen, getrennt durch Komma, Strichpunkt,
  Schrägstrich oder Leerzeichen), dasselbe Paar mit der Länge zuerst (wie in GeoJSON), eine Breite im
  Feld `lat`/`latitude` oder ein Paar Landeskoordinaten LV95 (Ost 24xxxxx–28xxxxx, Nord
  10xxxxx–13xxxxx) – in jeder Textdatei, auch in Testdaten. Erfundene Orte («Beispielhausen» bei
  Breite 46.50 und Länge 7.50, mit erfundenen Postleitzahlen und Landeskoordinaten), die zehn Städte,
  die der Radar als Sprungziele anbietet, und die Ecke des Radargitters (in LV95 Ost 2400000 und Nord
  1000000, kein Ort) stehen je Wert mit Grund in der Ausnahmeliste. Nicht gesucht wird in Binärdateien und in den
  Pfaddaten einer SVG-Datei. **Grenzen:** Landeskoordinaten LV03 (sechsstellig), LV95 mit
  Tausendertrennern («2'600'000») oder Leerzeichen in der Zahl, Nord vor Ost, Ost und Nord in getrennten
  Feldern oder Zeilen, Grad und Minuten, Werte mit nur einer Nachkommastelle, ein Feld `lon`/`lng` allein
  und Postleitzahlen erkennt die Prüfung nicht; umgekehrt träfe jedes Paar siebenstelliger Zahlen im
  Bereich von LV95 (etwa zwei Bytegrössen) – dann eine Ausnahme mit Grund.
- **Favoriten des Sport-Plugins** (Plan 0.8 Nr. 161 (12)): (1) jede Kennung der Form `Sportart:Zahl`
  im Repository ist erfunden (ab 900000) – ausgenommen bis zum Entscheid über seine Musterdaten der
  Generator `entwicklung/sportharness/make_fixtures.py`; (2) Ausgeliefertes und Doku (`shell/`,
  `plugins/` ohne die Tabellen des Sport-Plugins, `design/`, `docs/`, `README.md`, `CHANGELOG.md`) nennen
  keine Mannschaft aus dessen Tabelle `HOCKEY_TEAMS`. Die Tabellen selbst zählen alle Mannschaften der
  Liga auf und bleiben.

- **Binärdateien** (Schriften, Bilder, Klänge, Video, PDF, Shader – was ein NUL-Byte enthält oder
  kein UTF-8 ist) werden roh nach denselben Werten durchsucht: als Bytefolge und noch einmal ohne
  NUL-Bytes (UTF-16 in Metadaten), dazu der Inhalt von Hex-Zeichenketten (`<FEFF…>`, so legt PDF
  Titel und Erzeuger ab; UTF-16 wird darin nur mit der Marke `FEFF` erkannt, wie PDF sie verlangt).
  Eine Datei mit Textendung, die ein NUL-Byte enthält, wird roh und zusätzlich zeilenweise
  durchsucht. Grenzen: Namen unter vier Zeichen werden dort nicht gesucht (in
  Binärdaten träfen sie zufällig) – **ein Rechner- oder Benutzername unter vier Zeichen wird in
  Binärdateien also gar nicht gesucht**; eine IP-Adresse zählt nur streng gültig; komprimierte
  Ströme und Base64 werden nicht dekodiert; Namen mit Zeichen ausserhalb von ASCII werden nicht
  gefunden.
- **Jede Textdatei wird durchsucht, gleich welcher Endung** (seit dem 25.11.2026; vorher blieben die
  52 Dateien mit einer Endung ausserhalb von `ENDUNGEN` – `.svg`, `.frag`, `.colors` … – undurchsucht).
  Der Lauf nennt ihre Zahl. **In SVG-Dateien zählt eine «IP-Adresse» innerhalb von Pfaddaten (Attribut
  `d`) nicht:** Koordinatenfolgen wie in `topography.svg` sehen aus wie Adressen. Ausgenommen sind dort
  nur diese Art und die Koordinaten; ein Pfad in ein Home oder eine MAC-Adresse zählt auch in Pfaddaten. Erkannt wird das
  Attribut am Muster `d="…"` bzw. `d='…'` ohne XML-Parser: Steht dieses Muster in einem Kommentar, im
  Text oder in einem anderen Attributwert, gilt es dort ebenfalls als Pfaddaten.
- **Ausnahmen** stehen in `tools/werte-ausnahmen.txt`: je Datei, Art und erwartetem Wert, mit Frist
  und Grund. Ein anderer Fund in derselben Datei schlägt an.
- **Die Ausnahmeliste selbst wird als ganze Datei nicht durchsucht** – bewusste Regel: Sie muss die
  ausgenommenen Werte nennen. Das gilt nur für die Liste, die der Lauf anwendet (die Datei neben dem
  Skript), nicht für eine gleichnamige Datei in einem anderen durchsuchten Ordner. Kommentare und
  Begründungen in der Liste prüft darum niemand; persönliche Werte gehören auch dort nicht hin.
- **Überholte Ausnahmen:** Eine Ausnahme ohne Treffer gilt als überholt und macht den Test rot – aber
  nur, wenn ihre Art in diesem Lauf gesucht wurde. Benutzer- und Rechnername kommen vom Rechner, auf
  dem der Test läuft (Namen aus einem Zeichen und Allerweltsnamen wie `runner` werden nicht
  gesucht; Namen unter vier Zeichen und solche, die auch eine Distribution oder ein Produkt
  bezeichnen, nur in eindeutigem Zusammenhang: `nutzer@name`, Hostname-Feld oder -Befehl, Pfad in
  ein Home, Rechnerfeld einer Journal-Zeile im Syslog-Format – `journalctl -o short`,
  `short-precise`, `short-iso`, `short-iso-precise`, `short-full`, `with-unit`, RFC 3164 und
  RFC 5424; **nicht** erkannt werden Ausgaben ohne Uhrzeit vor dem Rechnerfeld – `short-unix`,
  `short-monotonic`, `short-delta` – und Zeilen nach RFC 5424, deren PROCID weder «-» noch eine
  Zahl ist). Ausnahmen dieser beiden Arten werden nur beurteilt, wenn der Name des Rechners gesucht
  wurde und im Repository überhaupt vorkommt; in der CI und auf einem Rechner mit anderem Namen sagt
  der Lauf über sie nichts aus.
- **Dokumentationsbereiche sind kein Fund:** MAC-Adressen aus `00:00:5E:00:53:00/24` (RFC 7042) und
  IP-Adressen aus `192.0.2.0/24`, `198.51.100.0/24` und `203.0.113.0/24` (RFC 5737). Neue eigene
  Testdaten verwenden nur solche Werte und brauchen dann keine Ausnahme.

Quelle der Prognose- und Radardaten: MeteoSchweiz. Wetterdaten über Open-Meteo.com.
Kartengrundlage: Natural Earth. Musterdatei in `tests/data`: MeteoSchweiz Open Data.

## Bis 1.0

Bis Alpe 1.0 war Alpe keine eigene Shell, sondern eine Ergänzung zu einer installierten Dux Modular Shell (DMS):

- **Drei Schichten:** ein Patch für die KWin-Unterstützung (`schichten/0000`, mit der KWin-Brücke `dms-bridge.js`), ein
  Patch mit allem, was Alpe am Shell-Code änderte (`schichten/0001`, jede Stelle mit `Alpe:` kommentiert), und die
  Plugins. `install.sh` baute daraus den Zweig `alpe` in `~/dux-shell` als Ursprungsstand (`BASE`) plus alle Schichten;
  das Skript `upstream.sh` legte die Schichten auf einen neuen Stand des Ursprungs (mit `rerere/`). `I18n.tr` ersetzte
  den Namen des Ursprungs zur Laufzeit.
- **Start:** über `dms.service` mit einem Drop-in von `bootstrap.sh` bzw. unter Hyprland über `~/.config/hypr/alpe.conf`;
  die Einstellungen lagen unter `~/.config/dms`, der Befehl `alpe` unter `~/.local/bin`.
- **Unterbau:** entweder der Dienst `dms` aus dem Paket `dux-shell` (in `pacman.conf` per `IgnorePkg` von Updates
  ausgenommen, damit er nicht an der Oberfläche vorbei erneuert wurde) oder ein eigener Bau mit `backend.sh` aus demselben
  Quellbaum nach `~/.local/lib/alpe/alpe`, eingebunden über den Drop-in `zz-alpe-backend.conf` bzw. `~/.local/bin/dms`.
- **Update:** `alpe update` holte mit `git pull` den neuen Stand nach `~/alpe` und rief `install.sh` auf.

Seit 1.1 gibt es Schichten, `BASE`, `rerere/` und `upstream.sh` nicht mehr (die Schichten aufgelöst mit `4a9a1c2`);
`tools/backend.sh` liegt nur noch im Repository, nicht im Paket, für `bootstrap.sh --undo` in einer Einrichtung von 1.0.
Den Weg von einer Einrichtung von 1.0 auf 1.1 beschreibt «Umzug von 1.0 auf 1.1».

