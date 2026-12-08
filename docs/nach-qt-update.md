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

   Meist bringt das den nachgebauten Quickshell mit. Danach Alpe neu starten und die Warnung erneut suchen:

   ```
   alpe restart
   journalctl --user -u alpe.service -b -g "built against Qt"
   ```

2. Steht die Warnung noch da, ist der Nachbau in den Paketquellen noch nicht angekommen. Dann baust du Quickshell aus
   der Paketvorlage von Arch selbst (der Ordner `/tmp/quickshell-paket` darf noch nicht bestehen; `makepkg -s`
   installiert fehlende Abhängigkeiten zum Bauen, `-i` danach das Paket):

   ```
   git clone https://gitlab.archlinux.org/archlinux/packaging/packages/quickshell.git /tmp/quickshell-paket
   makepkg -si -D /tmp/quickshell-paket
   alpe restart
   ```

   Das selbst gebaute Paket trägt die Fassung der Vorlage von Arch. Unter Arch ist das dieselbe wie in `extra`; sobald
   dort der Nachbau erscheint (höhere Release-Nummer), ersetzt ihn das nächste `sudo pacman -Syu`. **Unter CachyOS**
   liegt die Release von Arch tiefer als die von CachyOS (etwa `0.3.2-1` gegen `0.3.2-1.1`): `makepkg -si` stuft
   darum herunter, und das nächste `sudo pacman -Syu` holt wieder das Paket von CachyOS – auch das alte, solange CachyOS
   nicht nachgebaut hat. Nach jedem `sudo pacman -Syu` darum die Warnung erneut suchen und diesen Schritt bei Bedarf
   wiederholen.

3. Hast du Quickshell aus dem AUR (etwa `quickshell-git`), baut dein AUR-Helfer es neu, mit `paru` so:

   ```
   paru -S --rebuild quickshell-git
   alpe restart
   ```

## Fedora

Unter Fedora kommt `quickshell` aus dem COPR von Alpe. Wer das COPR pflegt, baut Quickshell nach jedem Update von Qt in
Fedora neu (`packaging/fedora/LIESMICH.md`, «Pflicht: quickshell nach jeder Aktualisierung von Qt in Fedora neu bauen»).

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
