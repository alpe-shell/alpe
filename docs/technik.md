# Alpe – Technik

Wie Alpe aufgebaut ist und wie die einzelnen Teile arbeiten. Für Installation und Überblick siehe das
[README](../README.md).

Hinweis zum Stand (Phase A von 1.1): Die Abschnitte «Aufbau in drei Schichten», «Unterbau» und
«Neue Version des Ursprungsprojekts» beschreiben noch den Weg von 1.0 (`~/alpe`, `bootstrap.sh`, `backend.sh`); sie werden
mit dem neuen Installer (F2) und der Doku (G1) nachgeführt. Die Befehle `bash ~/alpe/tools/…` gelten für eine Kopie des
Repositorys unter `~/alpe`; aus dem Paket heissen die Werkzeuge `/usr/share/alpe/tools/…` (oder `alpe …`).

## Befehl `alpe`

Seit 1.1 bringt das Paket `alpe-shell` den Befehl als `/usr/bin/alpe`; `install.sh` legt kein `~/.local/bin/alpe` mehr
an (es ist nur noch der Übergang von 1.0, siehe «Umzug von 1.0 auf 1.1»). Eigene Befehle: `alpe version [--short]`,
`alpe doctor`, `alpe ram`, `alpe fastfetch`, `alpe kopfleiste [schlank|weg|aus|status]`, `alpe titelleisten
[status|aus|an]`, `alpe kde [status|ein|aus]`, `alpe design [status|export|apply]`, `alpe update`, `alpe umzug`,
`alpe backup`, `alpe restore ARCHIV`, `alpe restart`, `alpe lock`, `alpe log`, `alpe test`. Alles andere geht
unverändert an den Hintergrunddienst (etwa `alpe-dienst ipc call …`, `alpe-dienst run` …).

## Umzug von 1.0 auf 1.1

`alpe umzug` (`tools/umzug.py`) zieht eine Einrichtung von Alpe 1.0 auf 1.1 um, in zehn Schritten: Prüfen, Sichern
(Archiv und Protokoll unter `~/.config/alpe/umzug-1.1/`), Paket, Dateien, Sperrbildschirm und Standbild, Kürzel,
Hyprland, Dienste, Einbindungen, Aufräumen. Jeder Schritt steht im Protokoll und setzt nach einem Abbruch fort;
Sicherungen werden nie verändert. `alpe umzug --check` zeigt alles vorher, ohne etwas zu ändern. Der Lauf endet mit
«Nächste Handgriffe»: Rechner neu starten (oder sofort an einem Terminal `alpe umzug --jetzt`), fremde Plugins nach
[plugins-anpassen.md](plugins-anpassen.md) anpassen, nach dem Neustart `alpe umzug aufraeumen --check` und `alpe umzug
aufraeumen` (entfernt den Bau und die umgezogenen Dateien von 1.0; `alpe doctor` erinnert daran, bis es gelaufen ist),
danach die Pakete von 1.0 mit dem Befehl des Systems entfernen, zurück mit `alpe umzug --zurueck` (am Ende steht, was
zurückgesetzt wird und was nicht). Liegt ein XDG-Ordner (`XDG_CONFIG_HOME`, `XDG_STATE_HOME`, `XDG_CACHE_HOME`,
`XDG_DATA_HOME`) ausserhalb von HOME, hält der Umzug in Schritt 1 an, ohne etwas zu ändern; dieser Aufbau ist von Hand
umzuziehen.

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

## Aufbau in drei Schichten

1. **KWin-Unterstützung** (`schichten/0000`): ein Patch, der der Dux Modular Shell die Zusammenarbeit
   mit KWin beibringt – KWin-Skript als Brücke (`Services/kwin/dms-bridge.js`), Arbeitsflächen,
   Fensterliste, Leiste und Dock. Unter anderen Fensterverwaltungen bleibt er untätig.
2. **Alpe im Shell-Code** (`schichten/0001`): alles, was Alpe an der Shell ändert. Jede Stelle ist
   klein gehalten und mit `Alpe:` kommentiert, damit sich neue Versionen des Ursprungsprojekts
   weiter übernehmen lassen. Nach Themen:
   - **Name und Zeichen:** `Common/Brand.qml` hält Name, Version, Codename und Adresse; `I18n.tr`
     ersetzt den Namen des Ursprungsprojekts in der Ausgabe, die Quelltexte bleiben unberührt.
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
   - **Dienst:** Teile des Hintergrunddienstes lassen sich vor dem Start abschalten
     (`~/.config/alpe/aus`, `core/internal/server/alpe_off.go`).
3. **Plugins**: `plugins/`, unabhängig vom Shell-Code.

`install.sh` baut den Zweig `alpe` in `~/dux-shell` immer als Ursprungsstand (`BASE`) plus alle
Schichten auf; weicht das Ergebnis vom vorhandenen Zweig ab, springt der Zweig darauf (mit Angabe
des Stands davor).

Ausserhalb des Shell-Codes liegen das Design des Sperrbildschirms (`lockscreen/`) und die
Werkzeuge in `tools/`.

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

Fehlersuche: `~/.config/dms/plugins/alpeSport/sport selftest --text` prüft jede Quelle mit Zeitmessung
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

Eine Ansicht für alles: `quickshell/Modules/Lock/Alpe/HyprlockView.qml` (mit Vorlage `layout.js` und
Schriften) zeichnet die Vorschau, die Sperre der Shell (Hyprland) und – beim Einrichten ins KDE-Design
kopiert – den KDE-Sperrbildschirm. Gespeichert wird das Layout als JSON: unter KWin in `kscreenlockerrc`
(`[Greeter][LnF][General] Layout`), sonst in den Einstellungen der Shell (`alpeLockLayout`).

Ohne eigenes Layout gilt die neutrale Vorlage `lockscreen/hyprlock.conf` des Pakets, umgesetzt von
`tools/hyprlock2qml.py`. Bilder darin erwartet die Vorlage unter `~/Pictures/Hyprlock/`. Eine eigene
`~/.config/alpe/hyprlock.conf` (Alpe 1.0) liest der KDE-Sperrbildschirm seit 1.1 nicht mehr; `lockscreen.sh status`
nennt sie, übernommen wird sie mit `lockscreen.sh hyprlock DATEI` (einmal auch vom Umzug, Plan 0.8 Nr. 86). Das Sperrpaket
kommt mit dem Paket (`/usr/share/plasma/shells/org.alpe.desktop`); ins Home kopiert Alpe nichts mehr.

    bash ~/alpe/tools/lockscreen.sh hyprlock /pfad/hyprlock.conf   (KDE) hyprlock.conf als Layout übernehmen
    bash ~/alpe/tools/lockscreen.sh show                           (KDE) 15 s zur Ansicht
    bash ~/alpe/tools/maclock.sh [apply|undo]                      (Hyprland) hyprlock durch die Shell-Sperre ersetzen

**Am Mac (Hyprland) bleibt hyprlock die Sperre.** «Sperrbildschirm gestalten» liest und schreibt dort
`~/.config/hypr/hyprlock.conf` (`quickshell/scripts/alpe-hyprlock.py`): Alpe schreibt die Blöcke background,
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
- **Hyprland:** über `slurp -p` und `hyprctl clients` (`quickshell/scripts/alpe-hypr-pick.py`). Bei
  überlappenden Fenstern gewinnt das oberste (Spezial-Arbeitsfläche, schwebend, zuletzt fokussiert).
  Der Titel wird als Regex maskiert (`^Downloads \(2\)$`). Esc bricht ab. Ohne `slurp` nimmt Alpe nach
  3 Sekunden das fokussierte Fenster.

## Hyprland: Unschärfe

Einstellungen → System → **Fenster & Effekte** zeigt unter Hyprland einen Modus für die Unschärfe: wie in
DMS eingestellt, mit Feineinstellungen (Körnung, Kontrast, Helligkeit, Sättigung, `ignore_opacity`,
`new_optimizations`, Popups, Spezial-Arbeitsflächen) oder ganz aus. Geschrieben wird über die
Lua-Konfiguration, die DMS ohnehin erzeugt (`HyprlandService.blurLines`), es gibt also keinen zweiten Ort.
«Robust einstellen» setzt die Werte, die am seltensten Darstellungsfehler zeigen; eine Karte zeigt live,
was Hyprland gerade verwendet (`hyprctl getoption`).

## MacBook: Dieses Gerät

- **Akku schonen:** Ladegrenze 50–100 % (`charge_control_end_threshold`, am MacBook `macsmc-battery`).
  Der Kernel vergisst sie beim Neustart; der Systemdienst `alpe-ladegrenze` setzt sie wieder.
- **Zuklappen:** Verhalten im Akkubetrieb, am Netzteil und mit externem Bildschirm
  (`/etc/systemd/logind.conf.d/60-alpe-deckel.conf`).
- **Tastaturbeleuchtung:** Helligkeit, aus nach einer Zeit ohne Eingabe und beim Sperren.

Was Root braucht, läuft über `pkexec` und `quickshell/scripts/alpe-root.sh`, das jede Eingabe prüft.

## Leistung

Einstellungen → System → **Leistung** zeigt Speicher (PSS) und CPU von Oberfläche und Dienst
(`scripts/alpe-perf.py`, nur solange die Seite offen ist). Teile des Dienstes, die ein Rechner nicht
braucht, stehen in `~/.config/alpe/aus` und starten dann gar nicht (`core/internal/server/alpe_off.go`):
`bluetooth`, `wellbeing`, `clipboard`, `location`, `trayrecovery`, `evdev`, `notifyactions`. Das wirkt nur mit
dem eigenen Dienst (siehe «Unterbau») und nach einem Neustart der Shell.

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
  `~/.config/hypr/.dms-backups/` und den Ausweg (`alpe umzug --offen` und `alpe doctor` zeigen, was nicht lesbar ist; das
  Protokoll von Hand richten, nichts darunter löschen oder verschieben); es ruft `--undo`; hält das an oder lässt es
  etwas stehen (4 bzw. 1), bleiben mit `--alles` auch `~/alpe`
  und `~/.local/lib/alpe`, und es endet mit 1. Ohne
  `bootstrap.sh` (aus dem Paket) nennt `alpe entfernen` einen verbliebenen Drop-in nur und endet ebenfalls mit 1 –
  der Schluss sagt dann, dass etwas liegen blieb.

Die Einstellungen eines Rechners (`~/.config/dms/settings.json`) wandern nicht mit; jeder
behält seine eigenen. Nur zwei Dinge setzt `install.sh` (über `tools/activate-plugins.py`), und
nur, wo sie fehlen: Die Plugins MeteoSchweiz und Radar werden eingeschaltet, und MeteoSchweiz
kommt an die erste Stelle der Wetteranbieter. Ein bewusst ausgeschaltetes Plugin bleibt aus.

## Unterbau

Der Hintergrunddienst und die Oberfläche müssen zusammenpassen. Zwei Wege:

**Dienst aus dem Paket** (`/usr/bin/dms` aus `dux-shell`). Damit ein Systemupdate ihn nicht an
der Oberfläche vorbei erneuert, ist das Paket von Updates ausgenommen:

    sudo sed -i -E 's/^#?[[:space:]]*IgnorePkg[[:space:]]*=[[:space:]]*(.*)$/IgnorePkg = \1 dux-shell/' /etc/pacman.conf

**Eigener Dienst** `alpe` (`tools/backend.sh`), gebaut aus demselben Quellbaum `~/dux-shell`
wie die Oberfläche. Er meldet sich als `2.1.2-alpe1.0` (Ursprungsstand und Alpe-Version) und passt per Bau immer; die Ausnahme in
`pacman.conf` ist dann unnötig.

    sudo pacman -S --needed go make        # Fedora: sudo dnf install golang make
    bash ~/alpe/tools/backend.sh build     # nach ~/.local/lib/alpe/alpe (alter Stand: alpe.prev)
    bash ~/alpe/tools/backend.sh use alpe  # dms.service startet ihn (Drop-in zz-alpe-backend.conf)
    bash ~/alpe/tools/backend.sh status
    bash ~/alpe/tools/backend.sh use system    # zurück zum Dienst aus dem Paket
    bash ~/alpe/tools/backend.sh rollback      # vorherigen eigenen Bau wieder einsetzen

Ohne `dms.service` (Hyprland mit `exec-once`) zeigt `~/.local/bin/dms` auf den eigenen Dienst
(Sicherung eines vorhandenen Eintrags: `dms.vor-alpe`). `go.mod` verlangt Go 1.27.3; ist die
installierte Version älter, lädt Go die passende selbst nach (`GOTOOLCHAIN=auto`).

## Neue Version des Ursprungsprojekts

Bis Alpe 1.0 legte ein Skript `upstream.sh` die Schichten (`schichten/*.patch`, `BASE`, `rerere/`) auf einen neuen
Stand des Ursprungs. Seit 1.1 liegt der ganze Quellbaum im Repository, und Schichten, `BASE`, `rerere/` und dieses Skript
gibt es nicht mehr (entfernt mit «Schichten aufgelöst», `4a9a1c2`). Wie neue Stände des Ursprungs übernommen werden, ist
noch nicht beschrieben; das folgt mit der Doku zu 1.1.

## Griffleisten

Die Fensterregel «keine Titelleiste» nimmt den Fenstern ihren Griff. Ersatz: Auf dem oberen
Rand jedes solchen Fensters liegt ein unsichtbarer Streifen, der es verschiebt (Doppelklick:
maximieren). So greifen die Teile ineinander:

1. `Services/kwin/dms-bridge.js` (läuft in KWin) kennt Lage und Stapelfolge aller Fenster und
   meldet mit jedem Zustand, wo der obere Rand sichtbar ist (`grips`). Ausgelassen werden
   Vollbild, minimierte Fenster, Fenster mit KWin-Titelleiste, ausgenommene Programme und
   solche, die ihre Titelleiste selbst zeichnen (erkannt am eigenen Schatten:
   `bufferGeometry` grösser als `frameGeometry`).
2. `Modules/WindowGrips.qml` legt über jede gemeldete Stelle eine kleine Layer-Shell-Fläche.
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

    bash ~/alpe/tools/lockscreen.sh status
    bash ~/alpe/tools/lockscreen.sh install   # das Paket 5 s im Testmodus laden, dann einschalten (kopiert nichts)
    bash ~/alpe/tools/lockscreen.sh use kde   # zurück zu KDEs Design
    bash ~/alpe/tools/lockscreen.sh repair    # nur einen ungültigen Eintrag entfernen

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
    python3 ~/dux-shell/quickshell/scripts/alpe-headset.py

Die Antwort von `hyper_headset_cli --json` ist nicht dokumentiert; das Skript sucht darin nach
Bedeutung (Feldnamen mit `battery`, `charg`, `connect`). Stimmt etwas nicht, die Rohausgabe
ansehen und `parse_generic` anpassen.

## Tests

Alles auf einmal, genau wie auf GitHub:

    alpe test                       (oder: bash tools/test.sh)

Das sind:

    node tests/test_bridge.js       (KWin-Brücke in ~/dux-shell, braucht node)
    python3 tests/test_*.py         (Wetter, Radar mit h5py, Headset, Helligkeit, KWin-Helfer,
                                     hyprlock, Gerät, Fenster anklicken unter Hyprland …)
    bash -n DATEI                   (Syntax je Skript einzeln: get.sh, install.sh, bootstrap.sh, tools/*.sh,
                                     tools/alpe, packaging/*/*.sh)
    entwicklung/pageharness/loadall.py
                                    (jede Alpe-Einstellungsseite muss laden; braucht PySide6,
                                     sonst übersprungen)
    go test ./internal/server -run TestReadAlpeOff   (in ~/dux-shell/core, braucht go)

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

