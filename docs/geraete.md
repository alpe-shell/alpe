# alpe 1.1.0 · Systeme und Geräte / Systems and devices

## Deutsch

[Übersicht](../README.md) · [Installation](installation.md) · [Bekannte Grenzen](bekannte-grenzen.md) · [English](#english)

**Zum Installieren brauchst du CachyOS oder Arch Linux auf x86_64 mit KDE Plasma 6.8, KWin und Wayland.** Beide verwenden dasselbe [Arch-Paket für 1.1.0](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0). Die Anleitung zeigt dir, wie du [deine Sitzung prüfst](installation.md#voraussetzungen).

### Was gilt für mein System?

- **Unterstützt** bezeichnet die vorgesehene Plattform für Paket und Anleitung. Das umfasst keine Garantie für einzelne Geräte.
- **Virtuell geprüft** bezeichnet einen Test in einer virtuellen Maschine mit genau dieser Version.
- **Persönlich erprobt** gilt für das genannte Gerät und die genannte Fassung.
- **Experimentell** bezeichnet einen Versuch ausserhalb der unterstützten Plattformen. **Nicht freigegeben** bedeutet, dass es für 1.1.0 keine allgemeine Installationsempfehlung gibt.

**CachyOS, x86_64** · Unterstützt. In der virtuellen Maschine mit KDE Plasma wurden mit 1.1.0 Neuinstallation, Anmelden, Sperren mit zwei virtuellen Bildschirmen, Neustart und Entfernen geprüft. Dazu kamen der direkte Wechsel von rc.1, das Update von rc.4 und der Rückweg auf rc.4. Für Firmen-WLAN und Druckaufträge wurden Gegenstellen im Testsystem verwendet.

**Arch Linux, x86_64** · Unterstützt. Für Arch Linux ist keine separate Erprobung auf einem physischen Rechner dokumentiert.

**Hyprland** · Experimentell. Hyprland übernimmt hier die Fensterverwaltung. Die für Plasma geprüfte Einrichtung lässt sich nicht unverändert übernehmen. Insbesondere die Sperre ist nicht freigegeben. X11 und andere Desktop-Umgebungen sind für diese Fassung nicht vorgesehen.

**Fedora und Fedora Asahi Remix** · Für 1.1.0 nicht freigegeben. Es gibt kein offizielles RPM und keinen freigegebenen COPR-Installationsweg. Der [Versuch mit Asahi](#macbook-air-m2-experimentell) betraf rc.3.

**ARM64 und Apple Silicon** · Für 1.1.0 nicht freigegeben. Das [PKGBUILD](../packaging/arch/PKGBUILD) nennt auch `aarch64`. Für diese Architektur wird hier kein Binärpaket angeboten. Ein erfolgreicher Bau allein belegt weder Installation noch Alltagstauglichkeit.

### PC und Bildschirme

Auf einem PC mit **CachyOS und NVIDIA-Grafik** wurde das veröffentlichte Paket von rc.3 persönlich im Alltag erprobt. `alpe doctor` meldete keine Fehler. Standby am PC sowie AMD- und Intel-Grafik waren nicht Teil dieses Versuchs.

Zwei echte Bildschirme, WLAN, Bluetooth, Ton und Bildschirmsperre funktionierten bei einer früheren Erprobung mit rc.1. Diese Punkte wurden bei rc.3 am Gerät nicht einzeln wiederholt. Die Tests von rc.3 und rc.4 mit zwei Bildschirmen liefen virtuell. Bei rc.3 wurde der zweite Bildschirm auch aus- und wieder eingeschaltet. Warte beim Sperren mit zwei Bildschirmen eine Sekunde, bevor du das Passwort eingibst.

### MacBook Air M2 (experimentell)

Auf **einem MacBook Air M2 mit Fedora Asahi Remix 45 und Hyprland** war rc.3 einen Tag persönlich im Einsatz. Das RPM wurde vor Ort aus dem unveränderten Quelltext gebaut. Die Go-Tests bestanden und alpe lief mit 16 KiB grossen Speicherseiten. Sperre und Verhalten beim Zuklappen waren lokal angepasst. Diese Anpassungen gehören nicht zum Paket.

- **Vor dem Systemupdate** funktionierten Anmeldung, Sperre mit hyprlock, Bildschirmhelligkeit, Tastaturlicht und die Ladegrenze bei 80 %. Das Zuklappen löste im Akku- und Netzbetrieb den Standby aus.
- **Nach dem Systemupdate** waren Anmeldung und Sperre beim Start erneut erfolgreich. Die vollständige Prüfung von Sperre und Standby wurde nicht wiederholt.
- **Offen** bleiben externe Bildschirme, Zuklappen mit angeschlossenem Bildschirm, Ladegrenze nach dem Neustart, Standby über Nacht, Stromverbrauch, Akkulaufzeit und die Lage der Uhr bei der Kamera.

### Hinweise zu Hyprland

Das mitgelieferte Design setzt KDE-Werkzeuge voraus. Führe `alpe design apply` unter Hyprland in dieser Version nicht aus. Ohne die Werkzeuge bricht der Vorgang mittendrin ab. Fenster und Bildschirme verwaltest du in Hyprland. Ein Hintergrundvideo beanspruchte auf dem MacBook laufend Rechenzeit. Probiere dort ein Standbild. Achte bei einem [Qt-Update](nach-qt-update.md) darauf, dass Quickshell und Qt zusammenpassen.

**Sperre nur auf einem Weg.** Sperrst du mit hyprlock, schalte in alpe «Nach der Anmeldung sperren» aus und lass hypridle nicht zusätzlich alpe sperren. In einer Testsitzung mit Hyprland 0.57.2 stürzte bei einer zweiten Sperranfrage die Oberfläche ab. Die bestehende Sperre blieb aktiv.

---

## English

[Overview](../README.en.md) · [Installation](installation.en.md) · [Known limitations](bekannte-grenzen.md#english) · [Deutsch](#deutsch)

**You need CachyOS or Arch Linux on x86_64 with KDE Plasma 6.8, KWin and Wayland.** Both use the same [1.1.0 Arch package](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0). The installation guide explains how to [check your session](installation.en.md#requirements).

### Will it work on my system?

- **Supported** means the package and instructions target this platform. Individual devices may vary.
- **Tested in a VM** means this particular version was checked in a virtual machine.
- **Used on hardware** records hands-on experience with one device and the stated version.
- **Experimental** describes a trial outside the supported platforms. **Unsupported** means there is no general installation recommendation for 1.1.0.

**CachyOS, x86_64** · Supported. Tests of 1.1.0 in a KDE Plasma VM covered a clean install, login, locking with two virtual displays, reboot and removal. They also covered a direct update from rc.1, an update from rc.4 and a rollback to rc.4. The tests used local stand-ins for enterprise Wi-Fi and printers.

**Arch Linux, x86_64** · Supported. No separate trial on a physical machine running Arch Linux has been documented.

**Hyprland** · Experimental. Hyprland manages the windows in this configuration. The Plasma setup does not carry over as it stands. Screen locking in particular is unsupported. This release does not target X11 or other desktop environments.

**Fedora and Fedora Asahi Remix** · Unsupported in 1.1.0. There is no official RPM or supported COPR installation path. The [Asahi trial](#macbook-air-m2-experimental) used rc.3.

**ARM64 and Apple Silicon** · Unsupported in 1.1.0. The [PKGBUILD](../packaging/arch/PKGBUILD) also lists `aarch64`. There is no binary download for this architecture. A successful build alone tells you little about installation or everyday use.

### PC and displays

The published rc.3 package was used day to day on a **CachyOS PC with NVIDIA graphics**. `alpe doctor` reported no errors. This trial did not cover suspend on the PC or AMD and Intel graphics.

Two physical displays, Wi-Fi, Bluetooth, sound and screen locking worked in an earlier trial of rc.1. These checks were not individually repeated on the PC with rc.3. The dual-display tests of rc.3 and rc.4 used virtual displays. On rc.3 the second display was also turned off and back on. With two displays, wait one second after locking before you type your password.

### MacBook Air M2 (experimental)

The rc.3 trial covered one day on **one MacBook Air M2 running Fedora Asahi Remix 45 and Hyprland**. The RPM was built locally from unmodified source. The Go tests passed and alpe ran with 16 KiB memory pages. The device used custom lock and lid settings which are outside the package.

- **Before the system update**, login, locking with hyprlock, display brightness, the keyboard backlight and the 80% charge limit worked. Closing the lid suspended the device on both battery and mains power.
- **After the system update**, login and locking at startup worked again. The full lock and suspend checks were not repeated.
- **Still untested** are external displays, closing the lid with a display connected, the charge limit after a restart, overnight suspend, power consumption, battery life and clock placement near the camera.

### Notes on Hyprland

The bundled design needs KDE tools. Avoid `alpe design apply` on Hyprland in this release. It stops partway through if the tools are missing. Use Hyprland to manage windows and displays. A video wallpaper kept the CPU busy on the MacBook. Try a still image there. Check that Quickshell and Qt match when [updating Qt](nach-qt-update.md#english).

**Lock in one way only.** If you lock with hyprlock, turn off locking after login in alpe («Nach der Anmeldung sperren») and do not let hypridle lock through alpe as well. In a test session with Hyprland 0.57.2, a second lock request caused the interface to crash. The existing lock stayed in place.
