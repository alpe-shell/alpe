# Echte Tests nach F1 (Umzug 1.0 → 1.1)

Plan 0.8 Nr. 155 (3): jede Aussage aus F1, die nur gefolgert oder nur mit Attrappen geprüft ist, mit dem Rechner, an
dem sie zu messen ist, und dem Handgriff dafür. Geordnet nach Rechner in der Reihenfolge der echten Tests – KDE-VM, dann
Mac, dann PC (0.8 Nr. 159 (1)) – und darin nach der Reihenfolge der Handgriffe; eine Aussage, die an mehreren Rechnern zu messen ist, steht bei jedem. Übernommen aus dem lokalen
Bericht des Nachtlaufs vom 06.12.2026 («Für die echten Tests»), ergänzt um die Entscheide in Nr. 155. In Klammern die
Herkunft (Stück, Nummer in 0.8, Auflage).

Vor jedem echten Umzug: Snapshot bzw. `alpe backup`; zuerst immer der Probelauf des Umzugs – vor dem Paket mit
`python3 ~/alpe/tools/umzug.py --check` aus dem Klon auf `phase-a` (mit `~/alpe` auf 1.0 ginge `alpe umzug` an den
Hintergrunddienst von 1.0; KDE-VM «Ablauf zu Beginn», Mac «Vorbereitung»), nach dem Paket mit
`/usr/bin/alpe umzug --check`. Befehle für fish: ein Befehl
pro Zeile, Dateien einzeln nennen (ein Muster ohne Treffer bricht dort den Befehl ab), Rückgabewert mit `echo $status`.

**Zählung je Rechner** (Stand Nachtlauf vom 13.12.2026, nach 0.8 Nr. 161 (16), (17); im Nachtlauf vom 14.12.2026 nur
ergänzt, keine Punkte dazu): **KDE-VM 40 Punkte** (1–30 mit 28a,
dazu 31–39 «Frisches Hyprland», bis zum 13.12. Mac 27–35); **Mac 29 Punkte** (1–26 mit 5a–5f; davon 5e, 5f und 17 «für 1.1
nicht gemessen», sie zählen nicht – also 32 Punkte, davon 29 gezählt; Punkt 24 zuletzt); **PC 18 Punkte** (1–17 mit 5a). Reihenfolge KDE-VM, dann Mac, dann
PC (Nr. 159 (1)); startet Hyprland in der VM nicht, laufen KDE-VM 31–39 ganz am Schluss in einem zweiten Konto am PC
(Nr. 161 (17)).

## KDE-VM (CachyOS mit KDE, Snapshots «frisch», «mit 1.0» und «frisch mit Hyprland»)

**Vorbereitung** (Berichtigung aus dem Nachtlauf vom 11.12.2026, Teil 1; P1 und P2 entschieden in 0.8 Nr. 160 (1), (2))

Vor Punkt 1: zwei Snapshots für die Punkte 1–30 (den dritten, «frisch mit Hyprland», für 31–39 siehe unten; einen
vierten, «nach 18», legt Punkt 20 im Durchgang selbst an) – «frisch» (CachyOS mit KDE, aktualisiert, ohne Alpe und DMS; ohne `kora-icon-theme`) und
«mit 1.0» (vom Snapshot «frisch» aus Alpe 1.0 wie am PC: `dux-shell` und `dux-gop` aus den Paketquellen von CachyOS –
`cachyos-extra-v3` verlangt eine CPU mit x86-64-v3 in der VM, sonst die Quelle vorher nachsehen –, Repository `~/alpe` auf
dem Stand von 1.0, einmal angemeldet, Einstellungen geändert, eine Taste für Punkt 4, das Video der Sperre aus dem Design
und `ffmpeg` für Punkt 16). `kora-icon-theme`, `paru` und `yay` liegen in keinem der beiden Snapshots fest: `command -v
paru yay` notieren; kora erst im Durchgang selbst unmittelbar vor `pacman -U` (Punkt 6) bzw. vor Punkt 29 installieren.
Das Paket 1.1 kommt vor G1 aus `make dist` und `makepkg` am PC (Archiv, PKGBUILD und Paket in die VM, sha256 vergleichen).
In der VM steht `~/alpe` für die Punkte, die den Stand von 1.1 aus dem Repository brauchen (1, 2, 3, 6 «vorher», 5, 7,
23, 28, 28a), ausdrücklich auf `phase-a` (Nr. 160 (2); 1–3 und 6 «vorher» seit Nr. 162 (2), R2 (a)).

**Ablauf zu Beginn** (Nr. 162 (2), R2 (a); wie F8 am Mac), der Reihe nach:
(i) Snapshot «mit 1.0» laden (die Taste für Punkt 4 liegt schon darin, siehe oben).
(ii) `~/alpe` auf `phase-a` bringen: `get.sh` von 1.0 klont `main` mit `--depth 1` (also nur einen Zweig); zuerst
`git -C ~/alpe config --get remote.origin.fetch` notieren, dann – **ungeprüft** – je auf einer eigenen Zeile
`git -C ~/alpe remote set-branches --add origin phase-a`, `git -C ~/alpe fetch --depth 1 origin phase-a`,
`git -C ~/alpe switch phase-a`.
(iii) Punkte 1, 2, 3 und 6 «vorher» mit `python3 ~/alpe/tools/umzug.py --check` aus dem Klon: Mit `~/alpe` auf 1.0 ginge
`alpe umzug` an den Hintergrunddienst von 1.0 (1.0 `tools/alpe`, letzter Zweig `*)`), und `python3 …` macht den Aufruf
unabhängig von Verweis und PATH. Steht `~/alpe` auf `phase-a`, zählen `~/alpe` und `~/.local/bin/alpe` nicht mehr als
Merkmal von 1.0; die VM gilt dann über die übrigen Merkmale (Drop-ins von `install.sh` an `dms.service`, Marken unter
`~/.config/alpe`, Plugins) als Alpe 1.0 (gefolgert, `MERKMALE_10` in `tools/umzug.py`).
(iv) Punkt 5.
(v) Snapshot «mit 1.0» zurückspielen – `~/alpe` steht wieder auf 1.0 (Punkt 7 braucht das).
(vi) Weiter mit Punkt 6 «nachher» (Paket, dann `/usr/bin/alpe umzug --check`; ein `~/.local/bin/alpe` kann das Paket im
PATH verdecken, gefolgert) und den übrigen Punkten in ihrer Reihenfolge.

**Eigene Durchgänge:** zu 12.1, 13, 18 und 20 (vom Snapshot «nach 18», siehe dort) kommen 27 (zweiter Durchgang
mit «n»), 28a (nach 28), 30 (Weg aus der Quelle) und 36 (vom Snapshot «frisch mit Hyprland», ohne 32 und 33).

**Für 31–39 (frisches Hyprland, 0.8 Nr. 161 (17))** ein dritter Snapshot «frisch mit Hyprland»: vom Snapshot «frisch» aus
nur das Paket `hyprland` installieren (`sudo pacman -S hyprland`), `pacman -Q hyprland` notieren (Alpe braucht 0.55 oder
neuer mit Lua) und **Hyprland für das Konto nie starten**, bevor der Snapshot entsteht – sonst liegt
`~/.config/hypr/hyprland.lua` schon da und Punkt 31 misst den ersten Start nicht mehr. Die Snapshots «frisch» und «mit 1.0»
bleiben ohne Hyprland; «frisch» selbst wird nicht erweitert, «frisch mit Hyprland» ist ein eigener Snapshot, abgeleitet
von «frisch» (0.8 Nr. 162 (2), R1 (a)). Im
Durchgang selbst, vor Punkt 31 und noch vor dem ersten Anmelden in Hyprland: `kora-icon-theme` aus dem AUR und das Paket
1.1 aus dem lokalen Bau (Punkt 29) mit `sudo pacman -U …` installieren (Nr. 160 (1)). Am Anmeldebildschirm die Sitzung
«Hyprland» wählen (Datei `hyprland.desktop`, nicht «Hyprland (uwsm-managed)» aus `hyprland-uwsm.desktop`); der
Anmeldebildschirm merkt sich die zuletzt gewählte Sitzung (gefolgert) – nach jedem Anmelden `echo $XDG_CURRENT_DESKTOP`
notieren. 31–39 und die KDE-Punkte nie im selben Durchgang mischen; danach immer auf den Snapshot zurück. Startet Hyprland
in der VM nicht (etwa ohne 3D-Beschleunigung), 31–39 ganz am Schluss in einem zweiten Konto am PC: `sudo useradd -m
alpetest` und `sudo passwd alpetest` (ohne Passwort ist das Konto gesperrt), dort am Anmeldebildschirm Hyprland wählen. Das
Konto hat kein sudo: Schritte von `get.sh` in Punkt 36, die sudo brauchen, gehen dort nicht (das Paket liegt am PC dann
schon); Aufräumen in Punkt 39.

**Vor dem Umzug**

1. Erkennung einer echten Einrichtung von 1.0 (F1.1, F1.2). `python3 ~/alpe/tools/umzug.py --check` (Ablauf zu Beginn, (iii))
   lesen – Schritt 1: erkannte Orte, Basisordner-Verweise, Git-Baum `~/dux-shell` (in der VM mit `dux-shell` aus dem Paket
   wohl keiner – dann ist «keiner» richtig, gefolgert); `~/alpe` steht auf `phase-a` und zählt
   nicht als Merkmal.
2. Pakete von 1.0 aus `/var/lib/pacman/local/<name>-<Fassung>/desc` (F1.10a; im Test nachgebaut).
   `python3 ~/alpe/tools/umzug.py --check` mit `pacman -Qq dux-shell dux-gop` vergleichen; «Nächste Handgriffe» nennt dieselben Pakete mit `pacman -Rs --print`
   (Durchsicht des Maintainers, Nr. 155).
3. Drop-ins von 1.0 (F1.13a c, Nr. 155): `ls ~/.config/systemd/user/dms.service.d/`, jede Datei mit `cat` ansehen; dann im
   Abschnitt «Dienste» von `python3 ~/alpe/tools/umzug.py --check` je Drop-in genau eine Zeile – «Startbefehl von 1.0, entfällt …» nur bei
   einem Drop-in mit `ExecStart`, sonst «Eintrag von 1.0 (install.sh), entfällt»; eigene, von Hand geänderte Zeilen
   einzeln.
4. Mitteilung der Shell nach Nr. 154 (7) B4 (Nr. 155 (6): Text über `I18n.tr`, deutsch übersetzt): einer Aktion von 1.0
   eine Taste geben, die in der VM schon eine andere Aktion hält (so wird sie beim ersten Start nicht gesetzt). Nach dem
   Umzug und Neustart (Punkt 13) die Mitteilung lesen – einmal, auf Deutsch – und dem Pfad «Systemeinstellungen →
   Tastatur → Kurzbefehle» folgen.
5. `bootstrap.sh` nach `git pull` (H/CD1, Nr. 155 (2)): `ls -la ~/.config/systemd/user/dms.service.d/` und
   `systemctl --user status dms.service` festhalten, `bash ~/alpe/bootstrap.sh`, `echo $status` – erwartet 1, der
   Hinweis, nichts geändert; danach dieselben zwei Befehle vergleichen. Ebenso (F2.5) `bash ~/alpe/bootstrap.sh --check`
   – erwartet den Probelauf des Umzugs und 0 – und `bash ~/alpe/bootstrap.sh --undo --check` – erwartet die Welt von
   1.0 (Drop-in; den eigenen Dienst über `tools/backend.sh` nur, wenn `~/.local/lib/alpe/alpe` da ist) und 0, nichts
   geändert. Der Stand «nach `git pull`» ist hier `~/alpe` auf `phase-a` aus Schritt (ii) des Ablaufs zu Beginn (P2,
   entschieden (a), Nr. 160 (2); `get.sh` von 1.0 klont `main`). **Danach den Snapshot «mit 1.0» zurückspielen**
   (Schritt (v)) – `~/.local/bin/alpe` von 1.0 zeigt auf `~/alpe/tools/alpe`, und Punkt 7 braucht `~/alpe` auf dem Stand
   von 1.0.

**Paket und Umzug**

6. Paketerkennung über die echte Paketwurzel (F1.2b). Schritt 3 vor und nach `paru -S alpe-shell`: «vorher» mit
   `python3 ~/alpe/tools/umzug.py --check` im Ablauf zu Beginn (Schritt (iii), vor Punkt 5), «nachher» mit
   `/usr/bin/alpe umzug --check`. Vor G1 (0.8 Nr. 159 (2), Nr. 160 (1)): statt `paru -S alpe-shell` `sudo pacman -U <Paket aus make dist und
   makepkg>` (nach `kora` aus dem AUR) – das lokal gebaute Paket aus Punkt 29.
7. Der Weg über `alpe update` von 1.0 (F1.12): Nach (v) steht `~/alpe` auf 1.0; zuerst die drei `git`-Befehle aus
   Schritt (ii) des Ablaufs zu Beginn (sonst holt `git pull --ff-only` von 1.0 vor dem Merge nur `main`, also 1.0), dann
   `time alpe update`; bis «Umzug fertig». Nach den drei Befehlen ist `~/.local/bin/alpe` (ein Verweis auf
   `~/alpe/tools/alpe`, von `install.sh` von 1.0 angelegt) schon das Skript von 1.1: gemessen wird also `update_von_10` von
   1.1 (`tools/alpe` um Z. 619–684), nicht der erste Schritt von 1.0 (`git pull`, dann `bash install.sh`). Das Paket ist seit Punkt 6 installiert (vor G1 aus dem lokalen Bau,
   Punkt 29; 0.8 Nr. 159 (2)): Erwartet wird darum **keine** Frage nach dem Paket, sondern die Zeile «… – «alpe update»
   zieht um: Paket alpe-shell, dann «alpe umzug».» und gleich danach den Umzug (`tools/alpe:658–684`; `umzug.py --paket`
   liefert 0). Danach `ls -l ~/.config/alpe/umzug-1.1/` (F1.2: Grösse des Archivs).
8. Reihenfolge der Ausgabe mit echten `kwriteconfig6`/`busctl` (F1.13a): steht etwas von stderr über einer Schrittzeile?
   Die Ausgabe von Punkt 7 im Terminal zurückblättern und lesen (kein zweiter Lauf – ein zweites `alpe umzug` zeigt nach
   Punkt 7 nur «schon erledigt»; Punkt 7 nicht über `less` laufen lassen, sonst gingen Rückfragen in den Pager).
9. Probe des Sperrbildschirms mit `kscreenlocker_greet --testing` und `lockscreen.sh install` (F1.5): Ausgabe von
   Schritt 5 lesen.

**Nach dem Umzug, vor dem Neustart**

10. «Bis dahin greifen die Tastenkürzel von Alpe 1.0 nicht» (Nächste Handgriffe 1, TA7 zum Halt vom 06.12.): ohne
    `--jetzt`, ohne Neustart die Tasten von 1.0 drücken – erwartet keine Wirkung und keine Fehlermeldung von KWin
    (`journalctl --user -b` nach «kwin» durchsehen).
11. Die geladene `ExecStart`-Zeile von 1.0 (Befund 1 zu F1.10a): `systemctl --user show -p ExecStart -p NeedDaemonReload
    dms.service`, dann `systemctl --user restart dms.service` und das Journal ansehen – startet die alte Zeile noch (der
    Bau liegt bis `aufraeumen`)?
12. `aufraeumen` vor dem Neustart (B3 (b), Nr. 155 (10)): `alpe umzug aufraeumen`, `echo $status` – erwartet Ablehnung,
    Rückgabewert 1. (12.1) Nur mit einer eigenen Kopie der VM: die Prüfung umgehen, `systemctl --user restart dms.service`,
    Journal ansehen – der Handgriff zum Umgehen ist nicht festgelegt (offen, lokaler Bericht des Nachtlaufs vom 14.12.2026).
    Dazu: in 1.0 Einstellungen ändern (Leiste, Zwischenablage, Mitteilungen) – für Punkt 17.
13. `alpe umzug --jetzt` aus einem Terminal, das der Starter von 1.0 geöffnet hat (F1.7): läuft danach `alpe.service`,
    endet das Terminal? (Nur in einem eigenen Durchgang; sonst den Rechner neu starten.)

**Nach dem Neustart**

14. Erster Start als `alpe.service` (Nr. 150 (4)): `journalctl --user -u alpe.service -b` – das Sicherheitsnetz
    `alpe umzug --nur-dateien` läuft ohne Terminal und innerhalb der Zeitgrenze (30 s bzw. `TimeoutStartSec`).
15. Tasten (F1.6): Systemeinstellungen → Kurzbefehle, die Aktionen «Alpe: …» ansehen, die Tasten von 1.0 ausprobieren;
    die Mitteilung aus Punkt 4.
16. Sperre (F1.5): Meta+L, ansehen; `ls ~/.local/share/alpe/design/` (Standbild neben dem Video).
17. `alpe doctor` (F1.13b): vor dem Neustart hiess es «nach dem Neustart des Rechners», jetzt «jetzt». Dann
    `alpe umzug aufraeumen --check` lesen – welche Einträge bleiben als «seit dem Sichern geändert» (T5 zu F1.10b)?
18. `systemd-run`-Wege unter KWin (Nr. 150 (9)): `alpe kde aus --jetzt`, `alpe kde plasma-jetzt` je einmal (in einem
    eigenen Durchgang), danach `systemctl --user status alpe.service plasma-plasmashell.service`.

**Aufräumen**

19. `alpe umzug aufraeumen` (F1.10b): «j», die Shell bedienen, `alpe restart`, Journal von `alpe.service` – läuft 1.1 ohne
    `~/.local/lib/alpe/alpe` und `~/.config/dms`? `alpe doctor` erinnert danach nicht mehr.
20. Danach `alpe entfernen --alles --check` lesen; `alpe entfernen` nur in einem eigenen Durchgang (Nr. 150 (9)). Nach
    einem fertigen Umzug vor «aufraeumen» (nach Punkt 18) hält `alpe entfernen` **nicht** an, sondern entfernt. Es hält
    nur bei einem laufenden, wartenden oder angehaltenen Umzug an (Status weder «fertig» noch «zurückgenommen»,
    `tools/umzug.py --auskunft laeuft`; 0.8 Nr. 156 (6), Frage 7 (b)) – etwa einem Umzug, der an einem Ordner-Verweis
    wartet: dann `echo $status` 4, nichts geändert (Berichtigung A1 der Prüfung zum Plan-Commit vom 08.12.). Der eigene
    Durchgang mit `alpe entfernen` (ohne `--alles`) läuft von einem Stand **im Hauptstrang nach Punkt 17 und vor Punkt
    19** (18 läuft selbst in einem eigenen Durchgang; vor `aufraeumen`, das die umgezogenen Dateien unter `~/.config/dms`
    wegräumt): dort einen vierten Snapshot «nach 18» anlegen, den Durchgang davon aus, danach zurück auf «nach 18» und
    weiter mit Punkt 19. Darin B-11 (0.8 Nr. 162 (1)): die Befehle «vorher» und
    «nachher» aus Punkt 30 (f), «nachher» gleich nach dem Lauf, vor dem Abmelden – erwartet alle Vergleiche leer. Dazu
    vorher `ls -lR ~/.config/alpe/design-sicherung`: Die älteste Sicherung stammt hier von 1.0 und trägt keine Marke
    (`herkunft.json`); enthält sie `settings.json`, `plugin_settings.json` oder `session.json`, nennt `alpe entfernen
    --check` sie mit «nicht zurückgespielt: Sicherung … – Herkunft unklar (…)» samt Handgriff, und der Lauf spielt nichts
    nach `~/.config/alpe` zurück (`tools/entfernen.sh`, `einstellungen_zurueck`, `hat_einstellungen`); enthält sie keine
    dieser Dateien, entfällt die Zeile.

**Rückweg**

21. Rückweg der Tasten bei laufendem kglobalaccel (Nr. 154 (6), (7) B3): `alpe umzug --zurueck`, ohne Neustart
    `kglobalshortcutsrc` lesen, dann neu starten und wieder lesen – überschreibt kglobalaccel die zurückgesetzten
    `alpe-*`- und `dms-*`-Einträge?
22. Ganzer Rückweg (F1.11): `alpe umzug --zurueck --check` lesen, `--zurueck`, Neustart, `systemctl --user status
    dms.service`, Leiste und Kürzel von 1.0 ausprobieren; die Liste am Ende mit dem Befund vergleichen. `alpe doctor` nennt
    danach «umgezogen und zurückgenommen» (Nr. 155 (1)).
23. Erneuter Umzug nach dem Rückweg (Nr. 155 (1)): in `~/alpe` `alpe update` an einem Terminal – erwartet die Frage
    «Erneut auf Alpe 1.1 umziehen (Paket alpe-shell, dann «alpe umzug»)? [j/N]»; mit «N» die Zeile «Nicht umgezogen –
    nichts geändert. Später: alpe umzug», `echo $status` 1.

**Neuinstallation mit `get.sh` (F2; Snapshot «frisch», ohne Alpe 1.0 – ausser Punkt 26, der auf dem Snapshot mit 1.0 läuft)**

24. Weg ohne AUR-Helfer (F2.1, Plan 6.4 PA1): ohne `paru`/`yay`, vor dem Merge von `phase-a` mit
    `ALPE_PKGBUILD_URL=<raw-URL von packaging/arch/PKGBUILD auf phase-a>` (die Vorgabe zeigt auf `main`, dort liegt bis zum
    Merge der Stand von 1.0): `bash get.sh --check`, dann `bash get.sh` an einem Terminal, «j» – erwartet kora mit
    `makepkg -si --asdeps` vor `alpe-shell`, danach `pacman -Qi kora-icon-theme` («Installiert als: Abhängigkeit»), kein
    Ordner `tmp.*` aus dem Lauf unter `$TMPDIR`; das PKGBUILD führt noch `sha256sums=('SKIP')` (0.8 Nr. 126). Vor G1
    (0.8 Nr. 159 (2)) gibt es kein Release, aus dem das PKGBUILD das Archiv laden könnte. Nach Nr. 160 (1) läuft Punkt 24
    trotzdem über `get.sh`: vorher `paru`/`yay` entfernen und `command -v paru yay` (leer) belegen; das PKGBUILD lädt
    `…/releases/download/v1.1/alpe-shell-1.1.tar.gz`, das es vor G1 nicht gibt – `get.sh` mit `SRCDEST=<Ordner mit dem
    Archiv aus make dist>` aufrufen (makepkg erbt die Umgebung; gefolgert, ungeprüft). Dazu die raw-URL von `get.sh` und
    `packaging/arch/PKGBUILD` auf `phase-a`.
25. Nach dem Paket (F2.2): `alpe umzug --offen` gibt auf dem frischen System 1 (`echo $status`), `get.sh` läuft weiter.
26. Halt bei 1.0 (F2.2, Snapshot mit 1.0): `bash get.sh --check` – erwartet «Probelauf: get.sh hielte hier an» mit den
    Merkmalen von 1.0, `echo $status` 0; ohne `--check` 1, nichts installiert. Der Text (0.8 Nr. 156 (1)): mit `~/alpe`
    als Repository «alpe update» dort; nach `mv ~/alpe ~/alpe.weg` den Paketbefehl (mit paru bzw. yay ein Befehl, ohne
    AUR-Helfer zuerst kora aus dem AUR) und danach `alpe umzug --check`; danach `mv ~/alpe.weg ~/alpe`. Ist `alpe-shell`
    schon installiert und liegen von 1.0 nur noch Pakete (Nr. 156 (2)): kein Halt, ein Hinweis mit `pacman -Rs --print …`.
    `kora` darf vorher nicht installiert sein, sonst fehlt der Teil «zuerst kora-icon-theme aus dem AUR».
27. Einrichten und Umschalten unter KDE (F2.4, Snapshot «frisch»): `bash get.sh` an einem Terminal, alle Fragen «j» –
    `get.sh` ruft nach dem Umschalten `alpe einrichten` nochmals (0.8 Nr. 156 (5), B-1 (a); nur in Attrappen geprüft,
    T7 der Prüfung zu Teil 3 vom 08.12.): danach sofort, ohne Neuanmeldung, die Tastenkürzel Meta+Q und Meta+M prüfen und
    `alpe doctor` lesen. Fehlen sie, nach einem Neustart erneut prüfen und das Ergebnis melden; dass das zweite
    `alpe einrichten` sie nicht setzt, solange `alpe.service` erst startet, ist nur eine Vermutung (nicht gemessen; A4
    der Prüfung zum Plan-Commit vom 08.12.). In einem zweiten Durchgang «n» beim Einrichten, «j»
    beim Umschalten: kein `alpe einrichten`, der Schluss nennt es als offen. Vor G1 (0.8 Nr. 159 (2)): das Paket vorher
    aus dem lokalen Bau (Punkt 29) mit `sudo pacman -U …` installieren – `paru -S --needed alpe-shell` scheitert vor G1
    (nicht im AUR); vorher `sudo pacman -U` mit dem Paket aus Punkt 6, dann `get.sh` (Nr. 160 (1)).
28. Aus der Quelle (F2.6, Snapshot «frisch», ohne Paket; für 28 und 28a vorher `git clone --branch phase-a
    https://github.com/alpe-shell/alpe.git ~/alpe` – `get.sh --aus-quelle` klont sonst `main` (Stand 1.0); Nr. 160 (2)):
    `bash get.sh --aus-quelle --check`, dann `bash get.sh
    --aus-quelle` an einem Terminal – erwartet den echten Bau (`go`, `make`), `~/.local/share/alpe/aus-quelle-dateien`,
    `~/.config/systemd/user/alpe.service` mit Kopfzeile, `alpe doctor` nennt die Kopie. Dann `systemctl --user
    daemon-reload`, `~/.local/bin/alpe einrichten` und `~/.local/bin/alpe kde ein`; `bash get.sh --aus-quelle
    --zurueck` – erwartet den Halt (4, nichts entfernt). Nach
    `~/.local/bin/alpe kde aus` und `~/.local/bin/alpe entfernen` nochmals – `find ~/.local -type f` und `-type l` gegen
    die Liste vorher, leere Ordner bleiben.
28a. Abgebrochener zweiter Lauf aus der Quelle (F2.6-1, Nachtlauf vom 08.12.2026, Teil 2.2; nur in Attrappen geprüft):
    nach Punkt 28 in `~/alpe` eine Datei unter `shell/` ändern, `bash get.sh --aus-quelle` und Ctrl-C während des
    **zweiten** `make install` (nach der Zeile «Dateiliste: …»; `get.sh` ruft `make install` zuerst in einen Temp-Ordner
    für die Liste, dann echt, und die Datei `.vorher` liegt erst vor dem zweiten; A4 der Prüfung zum Plan-Commit vom
    08.12.) – erwartet `~/.local/share/alpe/aus-quelle-dateien.vorher` neben der Liste. Dann `bash get.sh --aus-quelle`
    nochmals: Rückgabewert 0, die Datei `.vorher` ist weg. Danach wie oben zurück (`alpe kde aus`, `get.sh --aus-quelle
    --zurueck`): `find ~/.local -type f` und `-type l` gegen die Liste vom Anfang.
29. Arch-Paketweg vor G1 (0.8 Nr. 156 (10), Nr. 159 (2): so für KDE-VM und PC; kein Tag, kein Release v1.1 vor G1): im Repository auf dem Stand von
    `phase-a` `make dist` – legt `build/alpe-shell-1.1.tar.gz` an (Name wie in `source=` des PKGBUILD). In einem leeren
    Ordner `packaging/arch/PKGBUILD` und das Archiv nebeneinander ablegen, dort `makepkg` **ohne `-i`** (mit `-s`, falls
    Abhängigkeiten für den Bau fehlen) – erwartet «Found alpe-shell-1.1.tar.gz» statt eines Downloads (makepkg lädt eine
    Quelle nicht, die neben dem PKGBUILD oder in `SRCDEST` liegt; Beleg im lokalen Bericht vom 08.12.2026, «Für den
    Maintainer») und ein Paket `alpe-shell-1.1-1-x86_64.pkg.tar.zst`. Installieren nur von Hand mit
    `sudo pacman -U …` in der VM; `sha256sums=('SKIP')` prüft das Archiv nicht (G1). **Vorbedingungen** (A2 der Prüfung
    zum Plan-Commit vom 08.12.): `make dist` braucht `go`, `git` und Netz (`go mod vendor`) und ein Repository auf dem
    Stand von `phase-a` – in einer frischen VM gibt es kein `~/alpe`, darum das Archiv am PC bauen und in die VM
    kopieren. `makepkg -s` installiert fehlende Abhängigkeiten für Bau und Laufzeit aus den Repositorys, aber nichts aus
    dem AUR: `kora-icon-theme` vorher aus dem AUR (oder ein Snapshot nach Punkt 24), sonst bricht `makepkg` ab;
    `quickshell` 0.3.2 liegt in extra. Ob `makepkg.conf` von CachyOS `PKGEXT` oder `CARCH` ändert, ist nicht geprüft –
    den Namen des Pakets mit `ls` nachsehen.
30. Rechner mit reinem DMS (Plan 7.11, Nachtlauf vom 09.12.2026, Teil 3; nur in Attrappen geprüft). **Vom Snapshot
    «frisch» aus** – ein Rechner, auf dem ein früherer Stand von `phase-a` `alpe einrichten` ausführte (PC, Mac, ältere
    VM-Stände), trägt die Marken `kopfleiste-eingerichtet`/`titelleisten-eingerichtet-2` und zählt als Alpe 1.0 (U5 der
    Prüfung zu D3.2). DMS aus seinem Paket installieren (unter Arch heisst es `dux-shell`, dazu `dux-gop` – wie
    `PAKETE_10` in `tools/umzug.py`; die Bezugsquelle für die CachyOS-VM vorher nachsehen, sie ist hier nicht geprüft) und
    einmal starten, eine Einstellung ändern (DMS schreibt
    `~/.config/dms/settings.json` erst beim ersten Speichern), `systemctl --user is-enabled dms.service` und (für (f))
    `systemctl --user is-enabled plasma-plasmashell.service` notieren. Dann:
    (a) `bash get.sh --check` – erwartet den Absatz «DMS erkannt, aber kein Merkmal von Alpe 1.0» **ohne**
    `systemctl --user disable dms.service` (seit Nr. 159 (6) nur noch unter Hyprland) und mit dem Satz zu «alpe kde ein»
    (seit Nr. 158 (3), Wortlaut seit Nr. 162 (6), B-7: schaltet es aus und hält fest, ob es eingeschaltet war; «alpe kde
    aus» und «alpe entfernen» schalten es dann wieder ein (nach [Install] der Unit) und lassen plasmashell maskiert, wenn es
    das vorher war – «eingeschaltet war» steht nur einmal), keinen Halt «Alpe 1.0 ist
    eingerichtet», keinen Rat zum Entfernen der Pakete; die Zeile «Merkmale von Alpe 1.0: keine». Gleich danach, noch
    **ohne Paket**: `bash get.sh --aus-quelle --check` – seit D3.7 (Merkmale 3 und 6 entschieden, (c)) kein Halt mehr:
    erwartet den Absatz «DMS erkannt, aber kein Merkmal von Alpe 1.0» und «Probelauf: get.sh fragte hier «Alpe neben DMS
    installieren?»» (mit installiertem Paket hielte es stattdessen an: «Das Paket alpe-shell ist installiert – für die
    Entwicklung daneben: alpe entwicklung ein», `get.sh:961–962`). (b) Vor G1 (0.8 Nr. 159 (2), Nr. 160 (1)) zuerst das
    Paket aus dem lokalen Bau (Punkt 29) mit `sudo pacman -U …`, dann `bash get.sh` an einem Terminal – mit installiertem
    Paket erwartet unter «Hinweis» denselben Absatz zu DMS, **keine** Frage «Alpe neben DMS installieren?» (`get.sh:885–888`);
    die Frage selbst zeigt nur der Weg ohne Paket (in einem eigenen Durchgang wie Punkt 24, mit `ALPE_PKGBUILD_URL` und
    `SRCDEST`). Bei «Design jetzt einspielen?» «j» (30 (f) braucht die Sicherung des Designs). Danach je auf einer eigenen Zeile
    `alpe umzug --offen` und `echo $status` – erwartet 1. Wer den Weg ohne Paket wirklich geht (in einem eigenen
    Durchgang vom Snapshot aus; vorher wie Punkt 28 `git clone --branch phase-a https://github.com/alpe-shell/alpe.git
    ~/alpe`, sonst klont `get.sh --aus-quelle` `main`): nach `bash get.sh --aus-quelle` mit «j» je auf einer eigenen Zeile
    `~/.local/bin/alpe umzug --auskunft art` (erwartet `dms`) und `~/.local/bin/alpe entfernen --alles --check` (erwartet
    «bleibt: ~/.config/dms …»; T58 der Prüfung zu D3.7). (c) Nach dem Anmelden: `alpe doctor` nennt «DMS erkannt (kein Alpe 1.0)», keinen Umzug; `ls ~/.config/alpe` – keine
    Marke ohne «-1.1». (g) (gleich nach (c); Nr. 158 (6)) `systemctl --user enable dms.service` (ohne `--now`), dann
    `alpe doctor` – erwartet die Warnung «dms.service ist eingeschaltet (startet beim nächsten Anmelden)», und weil
    `~/.config/alpe/kde-vorher` dann schon liegt, den Satz nach 0.8 Nr. 161 (6) ««alpe kde ein» ist schon gelaufen
    (~/.config/alpe/kde-vorher); nochmals «alpe kde ein» schaltet es aus, der festgehaltene Zustand bleibt» – ohne
    `systemctl --user disable` als Rat (der einzige echte Messpunkt für Nr. 161 (6)); danach
    `systemctl --user disable dms.service` (`~/.config/alpe/kde-vorher` ist dann schon geschrieben, (f) bleibt richtig).
    (d) `alpe umzug --check --von-dms` lesen; `alpe umzug --von-dms` mit «n» – nichts geändert. (e) `alpe entfernen --alles
    --check` – erwartet «bleibt: ~/.config/dms …» und kein Anhalten von `dms.service`. (f) Zum Schluss (Nr. 158 (3),
    Nachtlauf vom 10.12.2026): `cat ~/.config/alpe/kde-vorher` – Zuordnung zu den vor (a) notierten Werten:
    `dms.service=an`, wenn `is-enabled` «enabled» (Rückgabewert 0) sagte, sonst `aus`; `plasmashell=maskiert` nur bei
    «masked», sonst `zugelassen`; dazu `zu10=nein`. Dann B-11 (0.8 Nr. 162 (1): «alpe entfernen» schreibt nie in die
    Ordner von DMS, Sicherungen bleiben unverändert, Einstellungen von vor dem Design kommen nach `~/.config/alpe`
    zurück, der Probelauf nennt dasselbe wie der Lauf). «Vorher» (je eine Zeile, für fish):

    ```
    ls -ld ~/.config/dms ~/.local/state/dms ~/.cache/dms
    ls -lR ~/.config/alpe/design-sicherung
    find ~/.config/dms ~/.local/state/dms ~/.cache/dms -type f -exec sha256sum {} + > ~/dms-vorher.txt
    ls -lAiR --time-style=full-iso ~/.config/dms ~/.local/state/dms ~/.cache/dms > ~/dms-vorher-ls.txt
    ls -ldi --time-style=full-iso ~/.config/dms ~/.local/state/dms ~/.cache/dms > ~/dms-vorher-ordner.txt
    find ~/.config/alpe/design-sicherung -type f -exec sha256sum {} + > ~/sicherung-vorher.txt
    alpe entfernen --check 2>&1 | tee ~/entfernen-check.txt
    alpe entfernen 2>&1 | tee ~/entfernen-lauf.txt
    ```

    Fehlt einer der drei Ordner (erste Zeile), misst der Vergleich für ihn nichts – das notieren. Ein Terminal, das der
    Starter von Alpe geöffnet hat, schliesst sich am Ende des Laufs (`tools/entfernen.sh` um Z. 895) – «nachher» dann in
    einem neuen Terminal. Gleich nach dem Lauf, **vor dem Abmelden** (startet DMS wieder, darf es selbst in seine Ordner
    schreiben), «nachher» mit denselben vier Befehlen in `~/dms-nachher.txt`, `~/dms-nachher-ls.txt`,
    `~/dms-nachher-ordner.txt` und `~/sicherung-nachher.txt`, dann je auf einer eigenen Zeile
    `diff ~/dms-vorher.txt ~/dms-nachher.txt`, `diff ~/dms-vorher-ls.txt ~/dms-nachher-ls.txt`,
    `diff ~/dms-vorher-ordner.txt ~/dms-nachher-ordner.txt` und `diff ~/sicherung-vorher.txt ~/sicherung-nachher.txt` –
    erwartet alle vier leer (gleich nach sha256, Inode und Zeit). Randfall: War vor «alpe kde ein» plasmashell maskiert
    und `dms.service` eingeschaltet, startet das Umschalten DMS sofort (`tools/kde-sitzung.sh` um Z. 304); dann kann DMS
    schon vor dem Abmelden in seine Ordner schreiben, und die `diff` sind nicht leer, ohne dass `alpe entfernen` schuld ist –
    das notieren. Im Probelauf und im Lauf erwartet: keine Datei unter `~/.config/dms` als zurückzuspielend; **enthält die
    Sicherung mit Marke `settings.json`** (siehe `ls -lR` oben; das Design sichert die Datei nur, wenn es sie vorher gab,
    `tools/design.py` um Z. 1017, und Alpe legt sie erst beim ersten Speichern an), dazu die Zeile «zurück:
    ~/.config/alpe/settings.json (aus …)» (`tools/entfernen.sh` um Z. 420) – sonst entfallen diese Zeile und der
    sha256-Vergleich unten, das notieren. Die Zeilen «zurück:», «unverändert:» und «nicht zurückgespielt» sind im
    Probelauf und im Lauf gleich, je auf einer eigenen Zeile:

    ```
    grep -E '^ *(zurück:|unverändert:|nicht zurückgespielt)' ~/entfernen-check.txt > ~/zeilen-check.txt
    grep -E '^ *(zurück:|unverändert:|nicht zurückgespielt)' ~/entfernen-lauf.txt > ~/zeilen-lauf.txt
    diff ~/zeilen-check.txt ~/zeilen-lauf.txt
    ```

    erwartet leer (`alpe entfernen` rückt seine Zeilen um drei Leerzeichen ein). Nach dem Abmelden, wenn die Zeile zu
    `settings.json` kam: `sha256sum ~/.config/alpe/settings.json` und die Datei der Sicherung, aus der sie zurückkam (in
    `~/entfernen-lauf.txt` genannt) – erwartet gleich. Danach beide Abfragen wie vor
    (a), `~/.config/alpe/kde-vorher` weg; nach dem Abmelden und Anmelden startet die Oberfläche wie vor Alpe (Plasma bzw.
    DMS).

**Frisches Hyprland: «alpe einrichten» legt `~/.config/hypr/alpe` an (Plan 7.12, Teil 4, D4.1–D4.5; bis zum 13.12.2026
Mac 27–35, verschoben nach 0.8 Nr. 161 (17))**

Was nur ein laufendes Hyprland zeigt; in den Tests nur mit Attrappen geprüft. Warum nicht am Mac: Der Mac meldet den
Maintainer beim Start automatisch in Hyprland an und zeigt Hyprlock als Sperre; ein zweites Konto lässt sich dort nicht
wählen, und einen Anmeldebildschirm mit Kontowahl richtet der Maintainer nicht ein. Der Fedora-Teil (Pfad der Beispieldatei
mit `rpm -ql`, der Fedora-Zweig von `get.sh` in Punkt 36) wird damit für 1.1 nicht gemessen.
- Wo: Snapshot «frisch mit Hyprland» (Vorbereitung oben), Sitzung «Hyprland» am Anmeldebildschirm; ersatzweise ein zweites
  Konto am PC (Vorbereitung oben). Beim ersten Anmelden legt Hyprland seine Beispieldatei an.
- Zuerst festhalten:
  - `hyprctl version` (H1: Alpe braucht 0.55 oder neuer mit Lua);
  - welche Datei Hyprland beim ersten Start angelegt hat (`hyprland.lua` oder `hyprland.conf`);
  - `ls -la ~/.config/hypr` und `sha256sum ~/.config/hypr/hyprland.lua`.

31. Probelauf: `alpe einrichten --check` – die Dateien unter `~/.config/hypr/alpe/` und die Zeilen in `hyprland.lua` mit
    Platz lesen; danach `sha256sum` wie vorher.
    - D4.6 (H4 (b)): Zuerst `pacman -Ql hyprland` und darin den Pfad der Beispieldatei suchen (erwartet
      `/usr/share/hypr/hyprland.lua`, in 0.57.2 so belegt). Dann `cmp ~/.config/hypr/hyprland.lua` gegen diesen Pfad:
      Legt Hyprland beim ersten Start genau diese Datei an?
    - Wenn ja, nennt der Probelauf «Beispieldatei von Hyprland unverändert …» und jede Bindungszeile «würde
      auskommentieren», und keine Taste gilt als belegt.
    - Wenn nicht (anderer Pfad oder andere Bytes), nennt er die belegten Tasten (SUPER+Q, SUPER+M usw.) und «nicht
      geprüft: …» für die Schleife. Dann Pfad bzw. Unterschied notieren.
32. Anlegen am Terminal: `alpe einrichten`, «j».
    - Danach `hyprctl configerrors` (erwartet leer – bei gleicher Beispieldatei zugleich der Beleg, dass das Auskommentieren
      gültiges Lua liess, K32), `cat ~/.config/hypr/hyprland.lua` (die Zeilen mit `-- alpe-einrichten` und, bei gleicher
      Beispieldatei, die mit `-- alpe-einrichten-aus:`) und `ls -l ~/.config/hypr/alpe ~/.config/hypr/hyprland.lua*`
      (Rechte wie vorher bzw. 0644).
    - Lädt Hyprland nach dem Schreiben sofort neu, auch die geladenen Module? `hyprctl binds -j | grep -c alpe-dienst`
      vor und nach dem Anlegen.
33. Start über das Target: zuerst `alpe-dienst systemd enable` (`alpe einrichten` schaltet nicht ein), dann abmelden,
    anmelden (Sitzung «Hyprland»); `systemctl --user status hyprland-session.target
    alpe.service` und `pgrep -u $USER -a qs` (genau eine Shell dieses Kontos, gestartet über `alpe.service`).
34. Tasten:
    - Eine Taste von Alpe, die die Beispieldatei nicht belegt, drücken (etwa `SUPER + ALT + L`): Welche Sperre zeigt sie
      – die der Shell oder hyprlock (T32)?
    - Ergab Punkt 31 «gleich» (D4.6): `SUPER + Q` usw. lösen nur die Aktion von Alpe aus; in `~/.config/hypr/alpe/binds.lua`
      steht nichts «belegt in». Ergab Punkt 31 «nicht gleich»: Eine Taste der Beispieldatei, die in `alpe/binds.lua`
      auskommentiert ist, löst nur die Aktion des Nutzers aus (T63 der Prüfung zu `49b18ae`).
    - Doppelte Tasten (T24): in `~/.config/hypr/alpe/binds-user.lua` eine Taste des Nutzers ein zweites Mal binden,
      `hyprctl reload` – laufen beide Aktionen?
35. Namen der Modifikatoren (H10, K22): in einer Probedatei `hl.bind("MOD4 + F12", …)`, `hl.bind("WIN + F11", …)`,
    `hl.bind("CONTROL + F10", …)` und `hl.bind("MOD1 + F9", …)` einbinden, `hyprctl configerrors` und `hyprctl binds -j`
    – nimmt Hyprland die Namen an, und welche Taste ergibt sich?
36. `get.sh` Schritt 4 am Terminal (P7, T33) – **in einem eigenen Durchgang** vom Snapshot «frisch mit Hyprland», nach
    dem ersten Anmelden in Hyprland, ohne die Punkte 32 und 33 (danach meldet `alpe einrichten` «schon eingerichtet … –
    nichts zu tun», `tools/hypr_einrichten.py:877`, und die Frage käme nicht). Paket und kora wie in der Vorbereitung
    (oben). Die übrigen Fragen von `get.sh` (Pakete, «Design jetzt einspielen?») mit «n» beantworten; gemessen wird nur
    die Frage von «alpe einrichten». `bash get.sh` in der Hyprland-Sitzung – erwartet die Frage von «alpe
    einrichten» (auch mit `--ja`); nach «n» fragt get.sh seit Nr. 158 (1) nicht «Jetzt einschalten?», und der Schluss nennt
    unter «Noch nicht getan (später von Hand):» die Zeile «zuerst /usr/bin/alpe einrichten, dann /usr/bin/alpe-dienst
    systemd enable», Rückgabewert 0. Ohne Terminal (`setsid -w bash get.sh
    </dev/null` – eine Umleitung von stdin allein nimmt das Terminal nicht weg, get.sh liest `/dev/tty`): nur gezeigt,
    kein Einschalten, dieselbe Folge im Schluss, Rückgabewert 1. Der Fall «vor dem ersten Start von Hyprland» (keine
    `hyprland.lua`; der Schluss nennt dann «Hyprland einmal starten (es legt ~/.config/hypr/hyprland.lua an), dann:
    zuerst /usr/bin/alpe einrichten, dann /usr/bin/alpe-dienst systemd enable») ist **offen, bis der Maintainer entscheidet**
    (lokaler Bericht des Nachtlaufs vom 14.12.2026): `get.sh` erkennt Hyprland nur an der Umgebung (`XDG_CURRENT_DESKTOP`
    oder `HYPRLAND_INSTANCE_SIGNATURE`, `get.sh:154–157`), und in einer echten Hyprland-Sitzung gibt es die Datei immer,
    weil Hyprland sie beim ersten Start anlegt; messen liesse er sich nur künstlich (Umgebung von Hand gesetzt), bisher nur
    in Attrappen geprüft. Nach «j» bei «alpe einrichten»
    fragt get.sh «Jetzt einschalten?». Das Paket vor G1 vorher aus dem lokalen Bau (Punkt 29) mit `sudo pacman -U …`
    (Nr. 160 (1)). Später `alpe update` (sobald es ein neueres Paket gibt): fragt nicht nach Hyprland, zeigt nur den
    Probelauf und nennt «alpe einrichten» (Nr. 158 (2)).
37. Rückweg: `alpe entfernen --check` (nennt Zeilen und Dateien), dann `alpe entfernen 2>&1 | tee ~/entfernen-lauf.txt`
    – frisches 1.1 ohne DMS (B-11, Auftrag 1.2 «kein cp-Fehler ohne DMS»): `grep -c 'cp:' ~/entfernen-lauf.txt` und
    `grep -c FEHLER ~/entfernen-lauf.txt` erwartet je 0, der Rückgabewert von `alpe entfernen` 0 (gleich nach dem Lauf
    `echo $pipestatus[1]` – `$status` wäre der von `tee`) – danach
    `sha256sum ~/.config/hypr/hyprland.lua` gleich wie vor Punkt 32, `hyprland.lua.vor-alpe-einrichten-*` liegt;
    `~/.config/hypr/alpe` ist weg bis auf die Teile, die die Shell seit Punkt 33 geändert hat (etwa `colors.lua` über
    matugen, `outputs.lua`) – der Rückweg nennt sie «bleibt (seit dem Anlegen geändert)», `alpe entfernen --alles` nähme
    sie mit; `hyprctl configerrors` (erwartet leer, kein fehlendes Modul); bei gleicher Beispieldatei sind ihre Bindungen
    wieder aktiv: `grep -c "alpe-einrichten-aus" ~/.config/hypr/hyprland.lua` – erwartet 0.
38. Abbruch: Punkt 32 wiederholen und `alpe einrichten` während der Frage mit Ctrl+C beenden – nichts geschrieben,
    Rückgabewert 3; danach `alpe einrichten` und «j» – eingerichtet.
39. Aufräumen: in der VM den Snapshot zurückspielen. Im Ersatzkonto am PC (am Schluss, nach den PC-Punkten, wenn
    `alpe-shell` dort installiert ist; vom Maintainer selbst): abmelden, dann `sudo userdel -r alpetest` – scheitert es,
    weil der Benutzermanager des Kontos noch läuft, zuerst `loginctl terminate-user alpetest`.

## Mac (Fedora Asahi Remix, Hyprland)

**Vorbereitung** (0.8 Nr. 161 (16))

- Erst den Schnappschuss des Mac (wie der Maintainer ihn macht; hier nicht festgelegt), dann lokale Änderungen in `~/alpe`
  beiseitelegen: `git -C ~/alpe stash push -u -m vor-echten-tests` und `git -C ~/alpe stash list` notieren (F2), dazu
  den Zweig mit `git -C ~/alpe branch --show-current` und den Stand mit `git -C ~/alpe log -1 --oneline` (Punkt 6 kehrt
  dorthin zurück; ob dieser Stand 1.0 ist, ist so belegt). Zurück
  kommt der Stash nach dem letzten Mac-Punkt (24, «Zuletzt»), auf dem Zweig, auf dem er entstand (0.8 Nr. 162 (2), R3 (a);
  Handgriffe dort).
- `~/alpe` steht für die Punkte 1, 2, 5, «8 vorher», 5a, 5d und 6 auf `phase-a`, wie in der KDE-VM (F6, Nr. 160 (2));
  vor Punkt 9 zurück auf den Stand von 1.0 (wie Punkt 6 es verlangt). Punkt 5b läuft nach dem Umzug, wenn `~/alpe` wieder
  auf 1.0 steht: `get.sh` dort aus einem eigenen Klon auf `phase-a` aufrufen (etwa `git clone --branch phase-a
  https://github.com/alpe-shell/alpe.git /tmp/alpe-phase-a`, dann `bash /tmp/alpe-phase-a/get.sh …`). Folge (gefolgert, `tools/umzug.py`, `baum_wie_10`):
  Steht `~/alpe` auf `phase-a`, zählen `~/alpe` und `~/.local/bin/alpe` nicht mehr als Merkmal von 1.0; der Mac gilt dann
  über `hypr/alpe.conf`, `~/dux-shell` auf dem Zweig `alpe`, die Plugins und Drop-ins als Alpe 1.0.
- Punkte 1, 2, 5 und «8 vorher» laufen als Block **vor dem Paket und vor Punkt 6** mit `python3 ~/alpe/tools/umzug.py
  --check` aus dem Klon (F8): Mit `~/alpe` auf 1.0 ginge `alpe umzug` an den Hintergrunddienst von 1.0, und `python3 …`
  macht den Aufruf unabhängig von Verweis und PATH. Nach dem Paket `/usr/bin/alpe umzug --check` (ein `~/.local/bin/alpe`
  kann das Paket im PATH verdecken; gefolgert).
- Das SRPM für Punkt 7 kommt aus der zusammengeführten Spitze von `phase-a` (F3; Befehle im lokalen Bericht des
  Nachtlaufs, «Für den Maintainer»).
- Nicht am Mac (F5, F9): 5e, 5f und 17 – «für 1.1 nicht gemessen». F7 entfällt. Frisches Hyprland (früher 27–35): KDE-VM
  31–39.

**Vor dem Umzug**

1. Erkennung (F1.1, F1.2): `python3 ~/alpe/tools/umzug.py --check` (Vorbereitung, F8) lesen – Verweise unter
   `~/.config/hypr`, Startzeile von 1.0, `.dms-backups`; als Merkmale von 1.0 erwartet `hypr/alpe.conf`, `~/dux-shell`
   (Zweig `alpe`), Plugins und Drop-ins, nicht `~/alpe` (steht auf `phase-a`).
2. Verweise aus Dotfiles (F1.8a): `ls -la ~/.config/hypr ~/.config/environment.d`, dann `python3 ~/alpe/tools/umzug.py
   --check` (Vorbereitung, F8) – Verweise
   auf `~/.config/hypr`, `hypr/dms`, `hyprland.lua` oder `environment.d` werden genannt. Ist `~/.config/hypr` selbst ein
   Verweis, hält der Umzug seit 0.8 Nr. 160 (7) schon in Schritt 1 an (Rückgabewert 4, nichts geschrieben; der Probelauf
   nennt den Halt und endet mit 0); seit Nr. 161 (2) (`c2bd22a`, `19f436e`) ebenso bei `hypr/alpe`, einem Zielordner
   darunter oder `environment.d` mit Umzuschreibendem – Schritt 7 wartet dort nicht mehr. Dazu
   `python3 ~/alpe/tools/umzug.py --auskunft verweise` (seit Nr. 161 (3)): nennt denselben Halt (0) oder nichts (1).
3. Sicherungen `*.vor-phase-a` und `*.vor-d7` (Nr. 148 (5)): je Ordner `find ~/.config/dms.vor-d7 -type f -exec sha256sum
   {} +` und `ls -laR --time-style=full-iso ~/.config/dms.vor-d7` festhalten (ebenso jeder `*.vor-phase-a`); nach Umzug,
   `aufraeumen` und Rückweg vergleichen.
4. Startzeile ohne systemd-Start (Nr. 154 (8)): `grep -n "dms run" ~/.config/hypr/hyprland.lua` (und ebenso
   `hyprland.conf`, falls es sie gibt); nach dem Umzug dieselben Dateien nach `alpe start` durchsuchen.
5. COPR-Dateien (F1.10a, gefolgert): `ls /etc/yum.repos.d`, `dnf repolist`, dann `python3 ~/alpe/tools/umzug.py --check`
   und den genannten Befehl `dnf repoquery --repo=…` ausführen. Gleich danach, im selben Block vor Punkt 6, «8 vorher»
   (Punkt 8).
5a. `get.sh` bei 1.0 (F2.2): `bash get.sh --check` – erwartet den Halt mit «Paket dms» bzw. den übrigen Merkmalen;
   `echo $status` 0.
5b. `get.sh` unter Hyprland mit Lua (F2.4, nach dem Umzug bzw. auf einem frischen Fedora Asahi): `bash get.sh --check` –
   die gezeigten Startzeilen unter `~/.config/hypr` (auch `alpe start` aus dem Umzug, Nr. 154 (8), und `alpe-dienst run`
   des Deployers) mit `grep -rn` vergleichen; nach «j» `hyprctl configerrors`, Neustart: genau eine Shell
   (`pgrep -a qs`), `systemctl --user status alpe.service` über `hyprland-session.target`; Rückweg vor dem Merge aus dem
   Checkout mit `bash get.sh --zurueck-start` (`curl …/main/get.sh` holt bis dahin das alte get.sh ohne diese Option),
   nach dem Merge mit `curl … | bash -s -- --zurueck-start`; dann `alpe-dienst systemd disable`. Vor dem Rückweg
   (Nachtlauf vom 14.12.2026, Teil 1.4a, `05268b4`): `alpe entfernen --check` lesen – es nennt unter «Hyprland: diese
   Startzeilen hat get.sh auskommentiert» dieselben Zeilen wie der Lauf (`grep -rn` von oben) samt Rückweg; der Rückweg in
   dieser Meldung holt `…/main/get.sh`, das vor dem Merge `--zurueck-start` nicht kennt – bis dahin den Rückweg aus dem
   Checkout nehmen (oben). `alpe entfernen` selbst hier nicht laufen lassen. Vorher
   `ls -ld ~/.config/hypr`: ist es ein Verweis (Dotfiles), liegen Marke und `.vor-alpe-get` im Verweisziel (get.sh nennt
   es). Zusatz des Auftrags vom 13.12. (Vorschlag aus «Für den Mac» vom 12.12.): `alpe doctor dienst` lesen und die dort
   genannten Startzeilen mit denen aus `bash get.sh --check` vergleichen – beide lesen seit `d284ed6` denselben Helfer
   `tools/hypr-startzeilen.sh` (`find -H`, `realpath`, `awk`). Beide nennen die Startzeilen aber nur bei «DMS erkannt»
   (doctor über `startzeilen_zeilen` bei `art = dms`, `get.sh` in `dms_absatz`); der Mac ist vor dem Umzug Alpe 1.0 und
   danach 1.1, doctor nennt dort also keine Startzeile, und der Vergleich misst am Mac nichts (gefolgert, Prüfung zu
   Teil 1, Befund 2). Für 1.1 nicht gemessen; der Vergleichstest mit Attrappen genügt (0.8 Nr. 162 (4), B-1 (b)).
5c. Ob `dnf remove --assumeno` ohne root läuft (K-b zu F2.4): `dnf remove --assumeno <Paket>` als Nutzer, Ausgabe und
   `echo $status`. Der Halt von `get.sh` nennt darum nur `sudo dnf remove`; `tools/alpe` und `tools/umzug.py` nennen
   noch `dnf remove --assumeno` – nach der Messung alle drei Stellen einheitlich nachführen.
5d. `bootstrap.sh --undo --check` am Mac (F2.5): `ls -ld ~/.config/hypr ~/.config/hypr/hyprland.conf`, dann
   `bash ~/alpe/bootstrap.sh --undo --check` – erwartet in der Welt von 1.1 (Paket oder Umzug) bei Lua ohne
   `hyprland.conf` nur den Drop-in bzw. «nichts zu tun», in der Welt von 1.0 «würde: …» und «Probelauf – verändert wurde
   nichts.»; steht die `source`-Zeile in einer `hyprland.conf`, die ein Verweis ist, die Meldung «ein Verweis … bitte von
   Hand» und Rückgabewert 1, nichts geändert.
5e. **Am Mac für 1.1 nicht gemessen** (0.8 Nr. 161 (16), F5/F9; zählt nicht). `get.sh --aus-quelle --check` auf einem
   frischen Fedora Asahi (F2.6): erwartet die fehlenden Pakete für den Bau samt
   `sudo dnf copr enable alpe-shell/alpe` (quickshell und kora kommen aus dem COPR); prüfen, ob `rpm -q quickshell` danach
   0.3.2 oder neuer nennt (Fedora liefert 0.2.1, Frage B-5).
5f. **Am Mac für 1.1 nicht gemessen** (0.8 Nr. 161 (16), F5/F9; zählt nicht). `dnf install` ohne `-y` (0.8 Nr. 156 (4),
   Nachtlauf vom 08.12.2026, Teil 3; nur in Attrappen geprüft): `get.sh` auf
   einem Fedora Asahi ohne die empfohlenen Pakete an einem Terminal, «j» – erwartet die Transaktion von dnf mit dessen
   eigener Rückfrage über das Terminal (sudo fragt vorher nach dem Passwort); mit «n» bei dnf nichts installiert, die
   Merkliste `~/.config/alpe/pakete` ohne diese Pakete. Der Schluss von `get.sh --aus-quelle` nennt die `Requires:` der
   Spec des Checkouts (F2.6, B-5): `bash get.sh --aus-quelle --check` und die Zeile «Für den Betrieb braucht Alpe
   ausserdem …» mit `grep '^Requires:' packaging/fedora/alpe-shell.spec` vergleichen (das Muster in Anführungszeichen).
6. `bootstrap.sh` nach `git pull` (H/CD1, Nr. 155 (2)): wie KDE-VM Punkt 5; danach `~/alpe` wieder auf den Stand von
   1.0 – auf den Zweig, auf dem es vor der Vorbereitung stand (`git -C ~/alpe switch <Zweig>`, in der Vorbereitung
   notieren), denn Punkt 9 braucht ihn; wie Punkt 9 dann zum Stand von 1.1 kommt, ist offen (T5-G).
7. Neubau in mock mit `%doc … docs/plugins-anpassen.md` (Nr. 154 (3)), das SRPM aus der zusammengeführten Spitze von
   `phase-a` (Nr. 161 (16), F3): nach `packaging/fedora/LIESMICH.md`, dann
   `rpmlint -r packaging/fedora/alpe-shell.rpmlintrc` über Spec, SRPM und RPM; erwartet 0 Fehler.

**Paket und Umzug**

8. Paketerkennung (F1.2b): vor und nach dem Installieren von `alpe-shell` je den Probelauf des Umzugs, Schritt 3 –
   «vorher» mit `python3 ~/alpe/tools/umzug.py --check` im Block mit 1, 2 und 5 vor Punkt 6 (F8), «nachher» mit
   `/usr/bin/alpe umzug --check`. Vor G1 gibt es `alpe-shell` 1.1 nur so, wie der Maintainer es aus dem SRPM von Punkt 7
   bereitstellt (eigenes COPR oder das RPM aus mock); welches Paket installiert wurde, notieren.
9. `alpe update` von 1.0 (F1.12) – **offen bis zum Entscheid** (lokaler Bericht des Nachtlaufs vom 14.12.2026, T5-G):
   Vor dem Merge holt `git pull` in `~/alpe` auf `main` nur 1.0, ein losgelöster Stand (etwa `git switch --detach <Hash>`)
   scheitert an `git pull --ff-only`; und ist das Paket seit Punkt 8 installiert, fragt `alpe update` nicht mehr nach dem
   Paket (wie KDE-VM 7), die Rückfragen von `dnf` lassen sich dann nicht messen. Gemessen werden soll: gibt es
   `dnf copr enable` (dnf5-Plugin), erreichen die Rückfragen von `dnf` das Terminal? In `~/alpe` von 1.0 `alpe update`, «j». Zeigte Punkt 2 einen Verweis, an dem Schritt 7 schreiben müsste,
   hält `alpe update` seit Nr. 161 (3) mit 4 vor dem Paket – erwartetes Ergebnis notieren, dann den Verweis auflösen und
   `alpe update` nochmals. **Bis zum Entscheid die Mac-Punkte ab 9 (und 5b, der nach dem Umzug läuft) nicht beginnen** –
   der Umzug am Mac läuft nur über Punkt 9.
10. Neuladen von Hyprland während des Umzugs (F1.8a/b): `hyprctl configerrors` während und nach Schritt 7; `hypr/alpe/`
    muss da sein, wenn `hyprland.lua` neu geladen wird.
11. Dauer und Grösse (F1.2): `ls -l ~/.config/alpe/umzug-1.1/`.

**Nach dem Umzug, vor dem Neustart**

12. `palette16` unter der laufenden 1.0 (Nr. 155 (9)): wie PC Punkt 8.
13. `alpe umzug --jetzt` aus einem Terminal, das der Starter von 1.0 geöffnet hat (F1.7) – nur in einem eigenen
    Durchgang.

**Nach dem Neustart**

14. Erster Start (Nr. 150 (4)): `journalctl --user -u alpe.service -b`.
15. Fensterregeln mit `ALPE-RULE`, Dock bei Verschieben per Taste (`alpe:geometry`, P1 zu F1.8b): eine Fensterregel und
    das Dock ausprobieren.
16. Einbindungen (F1.9): Farbwechsel, kitty, eine GTK-Anwendung und Ghostty neu öffnen.
17. **Am Mac für 1.1 nicht gemessen** (0.8 Nr. 161 (16), F5/F9; zählt nicht). Standbild ohne `ffmpeg` (F1.5, Nr. 106):
    `command -v ffmpeg`, sperren, ansehen.
18. Sperre der Shell (Plan 10, Zeile F1): Breite des Passwortfelds (2560 × 1664) und Streifen im Sperrbild beurteilen;
    Bild an den Bericht.
19. `alpe doctor` (F1.13b): Erinnerung an `aufraeumen` («jetzt»).
20. `maclock.sh undo` nach dem Umzug (F1.13b): `bash /usr/share/alpe/tools/maclock.sh undo` – nennt es den Rückweg des
    Umzugs, und spielt es nichts von 1.0 zurück? Die umgeschriebenen Dateien mit ihren `*.vor-alpe-1.1` vergleichen
    (`diff`).
21. `alpe entfernen --alles --check` nennt die älteste `hyprland.lua` vor Alpe (F1.13b, Nr. 152 (10)).

**Aufräumen**

22. Restverweise (F1.10b): `alpe umzug aufraeumen --check` gegen die echte `hyprland.lua` mit Modulen (`require`, `dofile`,
    `package.path`); nach dem Aufräumen `hyprctl reload` und `hyprctl configerrors`.
23. `alpe umzug aufraeumen` (F1.10b): «j», die Shell bedienen, `alpe restart`, Journal ansehen.

**Rückweg**

25. Ganzer Rückweg (F1.11): wie KDE-VM Punkt 22 (unter Hyprland), danach die Sicherungen aus Punkt 3 vergleichen.
26. Erneuter Umzug nach dem Rückweg (Nr. 155 (1)): wie KDE-VM Punkt 23.

**Zuletzt** (0.8 Nr. 161 (16), F4: Rückweg und erneuter Umzug brauchen die Pakete von 1.0)

24. Pakete von 1.0 (F1.10a, Nr. 155): `dnf remove --assumeno dms dms-cli dgop`, auch wenn eines fehlt – Rückgabewert und
    Meldung; dann selbst `sudo dnf remove …`.

Danach den Stash aus der Vorbereitung zurückholen (0.8 Nr. 162 (2), R3 (a)), je auf einer eigenen Zeile:
`git -C ~/alpe stash list` – der Eintrag «vor-echten-tests» nennt den Zweig («On <Zweig>: vor-echten-tests») und seine
Nummer N; `git -C ~/alpe switch <Zweig>`; `git -C ~/alpe stash apply stash@{N}`; `git -C ~/alpe status` lesen; erst dann
`git -C ~/alpe stash drop stash@{N}`.

**Frisches Hyprland** – bis zum 13.12.2026 hier als Punkte 27–35; nach 0.8 Nr. 161 (17) in der KDE-VM als Punkte 31–39
(Grund dort).

## PC (CachyOS, KWin, Alpe 1.0 in Gebrauch)

Paket vor G1 (0.8 Nr. 159 (2)): `alpe-shell` 1.1 kommt am PC aus einem lokalen Bau – `make dist` im Repository auf dem
Stand von `phase-a`, `makepkg` mit dem PKGBUILD und dem Archiv nebeneinander (wie KDE-VM Punkt 29), dann
`sudo pacman -U …`; kein Tag, kein Release. Wo ein Punkt das Paket aus dem AUR erwartet, gilt bis G1 dieser Weg.

**Vor dem Umzug**

Punkte 1–3 laufen vor dem Paket mit `python3 <Checkout>/tools/umzug.py --check` aus einem Checkout auf `phase-a`: Am PC
trägt `~/alpe` die laufende 1.0 (mit `BASE`, ohne `tools/umzug.py`), `alpe umzug` ginge dort an den Hintergrunddienst von
1.0 (wie der Kopf dieser Datei und KDE-VM «Ablauf zu Beginn» (iii)). Den Checkout holen, wie in Mac 5b:
`git clone --branch phase-a https://github.com/alpe-shell/alpe.git /tmp/alpe-phase-a`, dann `<Checkout>` =
`/tmp/alpe-phase-a`.

**Offen bis zum Entscheid (lokaler Bericht des Nachtlaufs vom 14.12.2026, T5-G):** Am PC gibt es keinen Snapshot. Wie
`~/alpe` vor dem Merge auf den Stand von 1.1 kommt, ist noch nicht entschieden: `~/alpe` steht am PC heute losgelöst
(`git -C ~/alpe status` nennt keinen Zweig), `git pull --ff-only` – auch im `alpe update` von 1.0 – scheitert dort schon
jetzt, und auf `main` holte es vor dem Merge nur 1.0. Welche der Punkte 6 und 9 laufen und in welcher Folge, hängt am
Entscheid (nur über das Paket: nur 6; mit einem eigenen Zweig, der `origin/phase-a` folgt: zuerst 9 mit «N», dann
`sudo pacman -U …`, dann 6). Bis dahin die PC-Punkte ab 6 nicht beginnen.

1. Erkennung (F1.1, F1.2): `python3 <Checkout>/tools/umzug.py --check` lesen (Schritt 1).
2. `IgnorePkg` in der echten `/etc/pacman.conf` (F1.10a): `grep IgnorePkg /etc/pacman.conf`, dann in
   `python3 <Checkout>/tools/umzug.py --check` die Zeile in Schritt 10.
3. Pakete von 1.0 (F1.10a): `python3 <Checkout>/tools/umzug.py --check` mit `pacman -Qq dux-shell dux-gop` vergleichen.
4. Drop-ins von 1.0 (F1.13a c, Nr. 155): wie KDE-VM Punkt 3; dazu der fremde Drop-in `kwin.conf` mit der Variable mit
   `_QT6` (Nr. 152) – er wird nur genannt.
5. Ein echter `makepkg`-Lauf mit `check()` des PKGBUILD (Plan 10): `makepkg -f` im Paketordner (ohne `-i`), Ausgabe von
   `check()` lesen. Vor G1 (0.8 Nr. 159 (2)): mit dem Archiv aus `make dist` neben dem PKGBUILD wie KDE-VM Punkt 29; das
   Paket aus diesem Lauf ist das, das später mit `sudo pacman -U …` installiert wird.
5a. `get.sh` bei 1.0 (F2.2): `bash get.sh --check` – erwartet den Halt mit den Merkmalen von 1.0 (Einstellungen,
   `dux-shell`, `dms.service`, Drop-ins) und «alpe update»; `echo $status` 0; es installiert nichts.

**Umzug, nach dem Umzug ohne Neustart**

6. Dauer und Grösse (F1.2; Weg über das Paket, siehe «Offen bis zum Entscheid» oben): zuerst das Paket aus Punkt 5 mit
   `sudo pacman -U …`, dann `time /usr/bin/alpe umzug` bis «Umzug fertig» (mit installiertem Paket hält der Umzug nicht
   bei Schritt 3) und `ls -l ~/.config/alpe/umzug-1.1/`. Mit vollem Pfad: ein blosses `alpe umzug` ginge an das
   `~/.local/bin/alpe` von 1.0 und damit an dessen Hintergrunddienst (1.0 `tools/alpe`, letzter Zweig `*)`).
7. 1.0 läuft weiter, obwohl der Bau bis `aufraeumen` liegt (F1.10a, gefolgert): Umzug ohne `--jetzt`, die Shell von 1.0
   bedienen (Starter, Sperre) bis zum Neustart.
8. `palette16` unter der laufenden 1.0 (Nr. 155 (9), gemessen statt gefolgert): in 1.0 einen Farbwechsel auslösen, dann
   das Journal von `dms.service` und die Ausgaben einer Vorlage aus `config.toml` bzw. `matugen/dms/configs` ansehen –
   bricht matugen an `{{palette16.…}}` den ganzen Lauf ab oder nur die eine Vorlage?
9. Zwischen `git pull` und fertigem Umzug (F1.12, gefolgert; Weg über `alpe update` von 1.0 – Reihenfolge mit Punkt 6 je
   nach Entscheid, siehe
   «Offen bis zum Entscheid» oben): bei «N» am Paketprompt bleibt `~/.local/bin/alpe` das Skript
   von 1.1, während 1.0 läuft; in 1.0 die Sperr-Gestaltung öffnen und anwenden (ruft `~/alpe/tools/hyprlock2qml.py`).
   Vor G1 (0.8 Nr. 159 (2)) bietet der Paketprompt kein `alpe-shell` 1.1 aus dem AUR; das Paket kommt aus dem lokalen
   Bau (oben).

**Nach dem Neustart**

10. `which alpe` → `/usr/bin/alpe` (F1.10a).
11. Einstellungen, Session, Zwischenablage (F1.3): Leiste, Wetter, Sport und Zwischenablage ansehen;
    `ls ~/.config/alpe/plugins.beiseite/`.
12. WirePlumber (F1.4): `wpctl status` – stehen die eigenen Gerätenamen da?
13. Einbindungen (F1.9): in Alpe einen Farbwechsel auslösen, kitty, eine GTK-Anwendung und Discord neu öffnen und die
    Farben vergleichen.
14. Der fremde Drop-in `kwin.conf` (Nr. 152): `systemctl --user show -p Environment alpe.service` – fehlt die Variable mit
    `_QT6`, und stört es?
15. Anmeldeklang (F1.13b, Nr. 116): abmelden, anmelden, hören; Einstellungen → Sounds ansehen («Systemklänge» an,
    Systemthema mit `desktop-login`).

**Aufräumen**

16. `time alpe umzug aufraeumen --check` mit einem echten, grossen `~/.cache/dms/clipboard` (F1.10b): Dauer und Länge der
    Liste.
17. Danach die Pakete von 1.0 nach «Nächste Handgriffe»: zuerst `pacman -Rs --print dux-shell dux-gop`, dann selbst
    `sudo pacman -Rns …`.
