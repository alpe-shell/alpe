# Änderungen

Alle Fassungen heissen «Zugerberg»; gezählt wird nur die Nummer.

## 1.1

Alpe steht jetzt auf eigenen Füssen. Bis 1.0 wurde Alpe auf eine installierte Dux Modular Shell (DMS) aufgesetzt;
ab 1.1 bringt Alpe Oberfläche, Hintergrunddienst und Plugins selbst mit, in einem eigenen Paket `alpe-shell`. DMS
braucht es dafür nicht mehr.

- **Befehle:** `alpe` bleibt der Befehl für alles Tägliche; `alpe help` zeigt alle Befehle. Der Hintergrunddienst
  heisst jetzt `alpe-dienst` (bisher `dms`). Befehle, die `alpe` nicht selbst kennt, gibt es an ihn weiter, etwa
  `alpe ipc call …`.
- **Start der Shell:** Die Shell startet über die systemd-Unit `alpe.service` (bisher `dms.service`). Startet
  `alpe.service`, hält es `dms.service` an – die beiden laufen nie gleichzeitig. Neu starten mit `alpe restart`, das
  Protokoll zeigt `alpe log`.
- **Paket:** Die Shell liegt unter `/usr/share/alpe`, die Befehle sind `/usr/bin/alpe` und `/usr/bin/alpe-dienst`.
  `alpe update` aktualisiert das Paket (Arch: `paru -S alpe-shell`, ohne paru `yay -S alpe-shell`; Fedora: `sudo dnf
  upgrade alpe-shell`) und ruft danach `alpe einrichten` auf. Gibt es unter Arch weder paru noch yay, nennt
  `alpe update` den Weg von Hand. Die laufende Shell lädt die neue Fassung nicht von selbst: danach `alpe restart`.
- **Plugins:** Wetter, Radar, Sport und Claude Code Usage (Verbrauch eines Claude-Code-Abos in der Leiste; braucht
  `jq`, das Paket nennt es als optionale Abhängigkeit) kommen mit
  dem Paket (`/usr/share/alpe/plugins`); eigene Plugins liegen unter
  `~/.config/alpe/plugins`. Weil die Shell intern neue Namen hat, lädt ein Plugin, das für DMS oder Alpe 1.0
  geschrieben wurde, erst nach einer Anpassung. Wie das geht, steht in `plugins-anpassen.md` (im Paket unter
  `/usr/share/doc/alpe-shell/`).

### Von 1.0 auf 1.1: `alpe umzug`

Der Umzug übernimmt, was Alpe 1.0 eingerichtet hat: Einstellungen, Plugins, Sperrbildschirm, Tastenkürzel, unter
Hyprland die Dateien unter `~/.config/hypr/dms` samt den Verweisen darauf. Dabei stellt er den Start der Shell von
`dms.service` auf `alpe.service` um.

- **Der kürzeste Weg** führt über das bisherige Update: `alpe update` von 1.0 holt die neue Fassung nach `~/alpe`,
  installiert nach Rückfrage das Paket `alpe-shell` und startet den Umzug. Liegt 1.0 nicht als Repository unter
  `~/alpe`, zuerst das Paket installieren (siehe Installation), dann `alpe umzug`. Fehlt das Paket, hält der Umzug
  an und läuft nach der Installation mit `alpe umzug` weiter. Würde der Umzug gleich zu Beginn anhalten (an einem
  Verweis, an einem XDG-Ordner ausserhalb des Home-Ordners oder an einem Ordner in einer Sicherung; siehe Bekannte
  Grenzen), hält schon `alpe update` vor dem Paket an, installiert nichts, zieht nicht um und nennt den Grund.
- **Probelauf:** `alpe umzug --check` zeigt, was 1.0 hinterlassen hat und was der Umzug täte, und ändert nichts.
- **Sicherung:** Der Umzug legt ein Archiv unter `~/.config/alpe/umzug-1.1/sicherung.tar.gz` an. Vorhandene
  Sicherungen (etwa `*.bak`, `.alpe-backups`, `*.vor-alpe`) verändert und löscht er nicht.
- **Abgebrochen?** Ein neues `alpe umzug` setzt beim ersten Schritt fort, der noch nicht fertig ist.
- **Umschalten:** Alpe 1.1 startet nach dem nächsten Neustart des Rechners. Sofort umschalten geht an einem Terminal
  mit `alpe umzug --jetzt` (fragt vorher). Unter KDE greifen bis dahin die Tastenkürzel von 1.0 nicht mehr; Alpe 1.1
  setzt sie beim ersten Start.
- **Aufräumen:** Wenn Alpe 1.1 läuft, entfernt `alpe umzug aufraeumen` die umgezogenen Dateien von 1.0 und, falls
  1.0 seinen Hintergrunddienst selbst gebaut hatte, diesen Bau (`~/.local/bin/dms`); die Liste zeigt vorher
  `alpe umzug aufraeumen --check`. Bis dahin bleiben die Dateien von 1.0 liegen. Die Pakete von 1.0 entfernt der
  Umzug nicht; er nennt am Schluss die Befehle dazu (zuerst anzeigen, dann entfernen).
- **Rückweg:** `alpe umzug --zurueck` nimmt die Schritte des Umzugs in umgekehrter Folge zurück; `alpe umzug
  --zurueck --check` zeigt vorher, was zurückgesetzt wird und was nicht.

### Installation

Ein Befehl installiert und richtet Alpe ein:

    curl -fsSL https://raw.githubusercontent.com/alpe-shell/alpe/main/get.sh | bash

Nur zeigen, was geschähe:

    curl -fsSL https://raw.githubusercontent.com/alpe-shell/alpe/main/get.sh | bash -s -- --check

- **Arch und CachyOS:** das Paket `alpe-shell` aus dem AUR, mit paru oder yay; ohne einen der beiden mit `makepkg`.
- **Fedora und Asahi:** aus dem COPR `alpe-shell/alpe` (`sudo dnf copr enable alpe-shell/alpe`, dann `sudo dnf
  install alpe-shell`); quickshell, matugen und das Symbolthema kora kommen aus demselben COPR.
- Paketbefehle führt `get.sh` nur nach Rückfrage an einem Terminal aus; ohne Terminal zeigt es sie nur. Nach dem
  Paket folgen `alpe einrichten`, das Umschalten auf Alpe und das Design. Umschalten heisst: Unter KDE ersetzt
  `alpe kde ein` Plasmas Leiste und Desktop durch Alpe; unter Hyprland sorgt `alpe-dienst systemd enable` dafür, dass
  Alpe mit Hyprland startet (ein Befehl des Hintergrunddienstes; `alpe` gibt ihn ebenso weiter).
- **Alpe 1.0 eingerichtet:** `get.sh` hält an und nennt den Weg zum Umzug.
- **DMS ohne Alpe 1.0:** `get.sh` meldet «DMS erkannt» und fragt, ob Alpe daneben installiert werden soll. DMS bleibt
  installiert, seine Einstellungen unter `~/.config/dms` bleiben, wie sie sind – auch `alpe entfernen` schreibt nie in
  die Ordner von DMS, mit `--alles` ebenso wenig. Unter KDE schaltet `alpe kde ein`
  `dms.service` aus und merkt sich, ob es eingeschaltet war; `alpe kde aus` und `alpe entfernen` schalten es dann
  wieder ein, und zwar so, wie DMS es selbst vorsieht (wie `systemctl --user enable dms.service`). Von Hand ausschalten
  sollte man es unter KDE nicht – dann käme es so nicht zurück; das sagt auch `alpe doctor`. Unter Hyprland rät
  `get.sh`, ein eingeschaltetes `dms.service` auszuschalten, und kommentiert unter `~/.config/hypr` die Startzeilen
  von DMS und von Alpe (etwa `alpe start`) nach Rückfrage aus (mit Sicherung; zurück: `get.sh --zurueck-start`).
  Die Einstellungen von DMS übernimmt auf Wunsch `alpe umzug --von-dms` (zuerst ansehen:
  `alpe umzug --check --von-dms`); die Pakete und Ordner von DMS bleiben auch dann.

### Hyprland: `alpe einrichten`

Auf einem Hyprland ohne Alpe legt `alpe einrichten` nach Rückfrage den Ordner `~/.config/hypr/alpe` an (Kürzel,
Farben, Layout, Bildschirme, Cursor, Eingabe, Fensterregeln und der Start der Shell) und bindet ihn in
`~/.config/hypr/hyprland.lua` ein. Eine Datei, die es dort schon gibt, überschreibt es nie. Danach schaltet
`alpe-dienst systemd enable` Alpe ein: Es startet dann mit Hyprland. Gibt es noch keine `hyprland.lua`, zuerst
Hyprland einmal starten – es legt eine an –, dann nochmals `alpe einrichten`. `alpe entfernen` nimmt die Zeilen in
`hyprland.lua` und die unveränderten Dateien unter `~/.config/hypr/alpe` wieder weg.

### Was wegfällt oder anders heisst

| Bis 1.0 | Ab 1.1 |
|---|---|
| Alpe auf einer installierten Dux Modular Shell | eigenes Paket `alpe-shell` |
| Programm `dms` | `alpe-dienst` |
| `dms.service` | `alpe.service` |
| `~/.config/dms` | `~/.config/alpe` |
| `~/.local/state/dms` | `~/.local/state/alpe` |
| `~/.cache/dms` | `~/.cache/alpe` (umgezogen werden nur Zwischenablage und Mitteilungen) |
| `~/.config/hypr/dms` | `~/.config/hypr/alpe` |
| kitty: `dank-theme.conf`, `dank-tabs.conf` | `alpe-theme.conf`, `alpe-tabs.conf` |
| `dev.duxlabs.shell.desktop` | `io.github.alpe_shell.Alpe.desktop` (aus dem Paket) |
| `alpe update`: `git pull` in `~/alpe`, dann `install.sh` | `alpe update`: das Paket, dann `alpe einrichten`; `~/alpe` nur noch für die Entwicklung (`alpe entwicklung ein`) |
| `alpe update` mit einem Archiv | entfällt |
| `install.sh`, `bootstrap.sh` | nur noch Übergang zum Umzug bzw. zum Paket; sie richten selbst nichts mehr ein |
| Plugins: `requires_dms`, `qs.DCommon.Widgets`, `dms ipc call …` | `requires_alpe`, `qs.Alpe.Widgets`, `alpe-dienst ipc call …` |

### Bekannte Grenzen

- Unterstützt sind KDE Plasma 6.8 (KWin) und Hyprland. Erkennt `get.sh` keine der beiden Sitzungen, fragt es, ob es
  trotzdem weitergehen soll. Paketnamen kennt es nur für Arch/CachyOS und Fedora (auch Asahi); anderswo
  installiert man die Pakete selbst.
- `alpe einrichten` braucht unter Hyprland eine `hyprland.lua` (Hyprland 0.55 oder neuer). Gibt es nur eine
  `hyprland.conf`, legt es nichts an.
- Fremde Plugins, die für DMS oder Alpe 1.0 geschrieben wurden, laden erst nach der Anpassung (siehe Plugins).
- Liegt ein Ordner, in den der Umzug schreiben müsste, hinter einem symbolischen Verweis (etwa aus einem
  Dotfiles-Repository), hält der Umzug an und nennt den Ordner und den Ausweg. Ist der Verweis aufgelöst, geht es mit
  `alpe umzug` weiter. `~/.config`, `~/.local`, `~/.cache` und die XDG-Ordner selbst zählen dabei nicht: Durch sie
  schreibt der Umzug hindurch (anhalten lassen sie ihn nur, wenn sie in einer Sicherung liegen oder – über die
  XDG-Variable – ausserhalb des Home-Ordners; siehe unten).
- Einige Verweise halten den Umzug schon vor der ersten Änderung an: unter Hyprland `~/.config/hypr`,
  `~/.config/hypr/alpe` oder ein Ordner darunter, ebenso `~/.config/environment.d`, wenn der Umzug dort etwas
  umschreiben muss; unter beiden Sitzungen ein Verweis auf dem Weg zu `~/.config/alpe/umzug-1.1` (etwa
  `~/.config/alpe` selbst). `alpe update` und `install.sh` halten dann beim Übergang von 1.0 schon vor dem Paket; ist
  der Verweis aufgelöst, geht es dort mit `alpe update` weiter (nicht mit `alpe umzug`) – erst damit kommt das Paket,
  dann der Umzug.
- Liegt ein XDG-Ordner (`XDG_CONFIG_HOME` und die anderen) ausserhalb des Home-Ordners, halten `get.sh`, der Umzug und
  – beim Übergang von 1.0 – `alpe update` vor jeder Änderung an. Liegt `~/.config`, `~/.local` oder ein XDG-Ordner –
  auch über einen Verweis – in einer Sicherung (etwa `~/.config.vor-alpe` oder unter `.dms-backups`), halten ebenso
  die Rückwege an (`alpe umzug --zurueck`, `alpe umzug aufraeumen`, `get.sh --zurueck-start`,
  `get.sh --aus-quelle --zurueck`): Alpe schreibt nie in eine Sicherung.
- Nach einem Update von Qt muss quickshell gegen die neue Fassung neu gebaut sein; bis dahin startet die Leiste
  womöglich nicht. Was dann zu tun ist, steht in `nach-qt-update.md` (im Paket unter `/usr/share/doc/alpe-shell/`).
- Eine Installation ohne Paket (`get.sh --aus-quelle`, der Weg für die Entwicklung) aktualisiert `alpe update` nicht;
  der Befehl nennt die Handgriffe dafür.

## 1.0 (November 2026)

Erste Fassung.

- **Installation mit einem Befehl:** `get.sh` prüft Rechner und Sitzung, installiert bei Bedarf die
  Dux Modular Shell, richtet Alpe ein (baut einen passenden Dienst, wenn der installierte nicht
  passt), installiert auf Wunsch kitty, fastfetch und die KWin-Effekte (Unschärfe, runde Ecken),
  ersetzt unter KDE Plasmas Oberfläche und spielt das Design ein. Jeder Schritt mit
  Rückfrage, `--check` für einen Probelauf.
- **Wetter:** Prognose von MeteoSchweiz (amtliche Tagesprognose, Stundenwerte aus ICON-CH),
  Niederschlagsradar der Schweiz als Film mit Hochrechnung der nächsten Stunde.
- **Sport:** National League, Super League, Nati im Eishockey und Fussball, Top-5-Ligen mit Cups,
  Champions und Europa League, NBA – Spiele, Live-Resultate, Tabellen, Bestenlisten, Spielerwerte
  und Spieldetails; Favoriten mit Mitteilungen bei Toren, Live-Spiel in der Leiste, Streamingdienst
  je Wettbewerb. Der Tab ist 6 × 8 gross, mit Spieldetail daneben 8 × 8.
- **KDE Plasma:** Alpe anstelle von plasmashell (`alpe kde ein|aus`); Griffleisten, Einrasten und
  Fenstermenü für Fenster ohne Titelleiste; Fensterregeln, Effekte, Tastenkürzel (auch eigene für
  Programme und Befehle) und Dienste in den Einstellungen; Sperrbildschirm im Alpe-Design, gesperrt
  beim Start nach automatischer Anmeldung. Vorgaben: Meta+Q schliesst Fenster, Meta+M öffnet den
  Systemmonitor (`alpe kuerzel`).
- **Hyprland und Laptops:** Unschärfe einstellbar, hyprlock in Alpe gestalten, Ladegrenze,
  Zuklappen, Tastaturbeleuchtung.
- **Design:** `alpe design export|apply|status` hält das Aussehen fest und spielt es ein – samt
  kitty und fastfetch, ohne Persönliches (Wetterort, Favoriten, Bildschirme, Pfade), Bilder nur
  als bestätigte eigene.
- **Befehl `alpe`:** `doctor`, `update`, `backup`/`restore`, `ram`, `fastfetch`, `test`, `entfernen` und mehr.
