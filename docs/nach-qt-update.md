# Nach einem Update von Qt: quickshell neu bauen

Alpe läuft auf [Quickshell](https://quickshell.org). Diese Seite erklärt, warum Quickshell nach jedem Update von Qt
neu gebaut sein muss, woran du merkst, dass das fehlt, und was du unter Arch Linux bzw. CachyOS und unter Fedora tust.

## Warum

Quickshell benutzt neben den öffentlichen auch **private Schnittstellen von Qt** (etwa von QtQuick). Für diese sagt Qt
nicht zu, dass sie von einer Fassung zur nächsten gleich bleiben – auch nicht zwischen zwei Patch-Fassungen wie 6.12.0
und 6.12.1. Darum muss Quickshell gegen genau die Fassung von Qt gebaut sein, mit der es läuft; die Anleitung zum
Bauen von Quickshell verlangt ausdrücklich, es gegen jede Fassung von Qt neu zu bauen.

Die Distribution baut ihr Paket `quickshell` bei jedem Update von Qt neu. Dazwischen gerät ein Rechner, wenn Qt schon
neu ist, Quickshell aber noch nicht: bei einem Update genau zwischen den beiden Paketen, mit einem Quickshell aus dem
AUR oder aus einem COPR, das noch nicht nachgebaut ist.

## Woran du es merkst

- Nach dem Update startet die Leiste nicht, stürzt ab oder zeigt nur Teile.
- Im Protokoll von Alpe steht die Warnung von Quickshell selbst:

  ```
  journalctl --user -u alpe.service -b -g "built against Qt"
  ```

  Beim Start von Alpe lautet sie «Quickshell was built against Qt 6.x.y but the system has updated to Qt 6.x.z
  without rebuilding the package. This is likely to cause crashes, so the quickshell package must be rebuilt.»
  Sie steht nur dort, wenn Alpe nach dem Update schon einmal gestartet ist (nach dem Anmelden oder mit `alpe restart`).
- Die Fassungen der Pakete:

  ```
  pacman -Q qt6-base qt6-declarative quickshell
  ```

  unter Fedora:

  ```
  rpm -q qt6-qtbase qt6-qtdeclarative quickshell
  ```

Gibt der Befehl mit `journalctl` nach einem Start von Alpe nichts aus und nennen die Fassungen dieselbe Qt, liegt
vermutlich ein anderer Fehler vor – `alpe doctor` und `alpe log` helfen weiter.

## Arch Linux und CachyOS

`quickshell` kommt aus den Paketquellen (Arch: `extra`, CachyOS: die eigenen Quellen von CachyOS).

1. Das ganze System aktualisieren, nie nur einzelne Pakete:

   ```
   sudo pacman -Syu
   ```

   Meist bringt das den nachgebauten Quickshell mit. Danach Alpe neu starten und die Warnung erneut suchen – nur im
   jüngsten Start von Alpe (`-I`; mit `-b` fände der Befehl die Warnung von vor dem Neustart wieder; `-a` zeigt die
   Zeile auch mit ihren Farbzeichen im Wortlaut):

   ```
   alpe restart
   journalctl --user -u alpe.service -I -a -g "built against Qt"
   ```

2. Steht die Warnung noch da, ist der Nachbau in den Paketquellen noch nicht angekommen. Dann baust du Quickshell aus
   der Paketvorlage von Arch selbst (der Ordner `/tmp/quickshell-paket` darf noch nicht bestehen):

   ```
   git clone https://gitlab.archlinux.org/archlinux/packaging/packages/quickshell.git /tmp/quickshell-paket
   pacman -Q quickshell
   ```

   **Vor dem Bau die Release-Nummer heben:** In `/tmp/quickshell-paket/PKGBUILD` die Zeile `pkgrel=…` mit einem Editor auf
   einen Wert setzen, der über der Release des installierten Pakets liegt, die `pacman -Q quickshell` zeigt (die Zahl
   nach dem letzten Bindestrich) – etwa `pkgrel=1.9`, wenn dort `0.3.2-1.1` steht. Sonst trägt das eigene Paket die
   Release der Vorlage von Arch; unter CachyOS liegt die tiefer als die eigene von CachyOS (etwa `0.3.2-1` gegen
   `0.3.2-1.1`), `makepkg -si` stufte herunter, und das nächste `sudo pacman -Syu` holte wieder das alte Paket von
   CachyOS. Dann bauen und installieren (`-s` installiert fehlende Abhängigkeiten zum Bauen, `-i` danach das Paket):

   ```
   makepkg -si -D /tmp/quickshell-paket
   alpe restart
   journalctl --user -u alpe.service -I -a -g "built against Qt"
   ```

   Ist Quickshell jetzt gegen das installierte Qt gebaut, findet der letzte Befehl nichts (er sucht nur im jüngsten
   Start von Alpe).

   **Die Folge der höheren Release:** Dein Paket verdeckt danach jeden Nachbau der Paketquelle mit einer tieferen
   Release – kommt dort etwa nach dem nächsten Update von Qt `0.3.2-1.2`, behält `sudo pacman -Syu` dein `0.3.2-1.9`, das
   gegen das alte Qt gebaut ist, und meldet dabei «quickshell: local (0.3.2-1.9) is newer than … (0.3.2-1.2)». Erreicht
   die Paketquelle genau deine Release, behält `-Syu` dein Paket ohne jede Meldung. Nach jedem Update von Qt darum die
   Warnung erneut suchen. Ist der Nachbau der Paketquelle da (`pacman -Si quickshell` zeigt seine Release), holst du ihn
   ausdrücklich zurück; pacman warnt dabei mit «downgrading package …» und fragt wie bei jeder Installation, ob es
   weitergehen soll:

   ```
   sudo pacman -S quickshell
   alpe restart
   ```

   Fehlt der Nachbau noch, baust du wie oben neu, mit einer noch höheren Release: nach `1.9` etwa `1.10` (pacman
   vergleicht die Teile als Zahlen, `1.10` liegt über `1.9`; nicht `1.9.1`, das lässt makepkg nicht zu, und nicht `2`,
   sonst verdeckte dein Paket einen späteren Nachbau von Arch mit derselben Release). Prüfen lässt sich ein Vergleich
   mit `vercmp`, das `1` ausgibt, wenn die erste Fassung höher ist:

   ```
   vercmp 0.3.2-1.10 0.3.2-1.9
   ```

3. Hast du Quickshell aus dem AUR (etwa `quickshell-git`), baut dein AUR-Helfer es neu, mit `paru` so:

   ```
   paru -S --rebuild quickshell-git
   alpe restart
   ```

## Fedora

Unter Fedora kommt `quickshell` aus dem COPR von Alpe. Wer das COPR pflegt, baut Quickshell nach jedem Update von Qt in
Fedora neu. Für rc.2 ist Fedora nicht freigegeben.

1. Aktualisieren:

   ```
   sudo dnf upgrade --refresh
   alpe restart
   ```

   Das Paket verlangt die Minor-Fassung von Qt, gegen die es gebaut ist: Bei einem Sprung etwa von 6.12 auf 6.13 hält
   dnf das Update von Qt zurück oder meldet einen Konflikt, bis der Nachbau im COPR liegt. Bei einer neuen Patch-Fassung
   greift diese Sperre nicht – dann zeigt sich das Problem nur an der Warnung oben.

2. Liegt der Nachbau noch nicht im COPR, baust du Quickshell aus seinem Quellpaket selbst (der Ordner
   `/tmp/quickshell-srpm` darf noch nicht bestehen):

   ```
   sudo dnf install rpm-build dnf5-plugins
   dnf download --srpm quickshell --destdir /tmp/quickshell-srpm
   sudo dnf builddep /tmp/quickshell-srpm/quickshell-*.src.rpm
   rpmbuild --rebuild /tmp/quickshell-srpm/quickshell-*.src.rpm
   ```

   (Fedora 41 und neuer benutzen dnf5; unter dnf4 heisst die Option `--source` statt `--srpm` und das Paket
   `dnf-plugins-core`.) Danach das gebaute Paket aus `~/rpmbuild/RPMS/` (Ordner der Architektur, etwa `aarch64`)
   installieren. Weil es dieselbe Fassung samt Release trägt wie das installierte, geht das mit `sudo dnf reinstall`
   und dem Pfad der Datei, nicht mit `install`; danach `alpe restart`.

## Was Alpe dabei nicht tut

Alpe baut Quickshell nie selbst und hält Qt nicht zurück. Ein Update der Distribution entscheidet, wann ein neues Qt
kommt; diese Seite beschreibt nur, wie Quickshell nachzieht.
