# alpe 1.1.0-rc.4 · Systeme und Geräte / Systems and devices

## Deutsch

[Übersicht](../README.md) · [Installation](installation.md) · [Bekannte Grenzen](bekannte-grenzen.md) · [English](#english)

**Offizielle Zielsysteme für diese Vorabversion** sind CachyOS und Arch Linux auf x86_64 mit KDE Plasma 6.8, KWin und Wayland. Eine stabile Version mit zugesichertem Support gibt es für kein System. Die Tabelle trennt die vorgesehenen Systeme von den tatsächlich durchgeführten Prüfungen.

| System | Oberfläche | Stand für rc.4 |
|---|---|---|
| CachyOS · x86_64 | KDE Plasma, KWin, Wayland | **Auf echter Hardware erprobt** mit rc.3 auf einem PC mit NVIDIA-Grafik und dem veröffentlichten Arch-Paket. |
| Arch Linux · x86_64 | KDE Plasma, KWin, Wayland | **Zielsystem** für dasselbe Paket. Eine separate Erprobung auf einem PC mit Arch Linux ist nicht belegt. |
| Virtuelle Maschine · x86_64 | KDE Plasma 6.8, KWin, Wayland | **Virtuell geprüft** mit rc.4 von der Neuinstallation über Anmeldung und Sperre bis zum Entfernen. Mit rc.3 funktionierten auch die Updates von rc.1 und rc.2. |
| Fedora Asahi Remix 45 · ARM64 (aarch64) | Hyprland | **Experimentell** mit rc.3 auf einem MacBook Air M2 mit lokal gebautem RPM und eigenen Anpassungen erprobt. |
| Fedora · x86_64 | KDE Plasma oder Hyprland | Für rc.4 ist kein eigener Gerätetest dokumentiert. |
| CachyOS oder Arch Linux · x86_64 | Hyprland | Kein vollständiger Test wie unter Plasma belegt. |
| X11 oder andere Desktops | verschiedene | Für diese Version nicht vorgesehen. |

Fedora, Fedora Asahi Remix, ARM64 und Hyprland sind für rc.4 nicht freigegeben. Das [PKGBUILD](../packaging/arch/PKGBUILD) nennt auch `aarch64`. Zum [Download für rc.4](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0-rc.4) gehören das Arch-Paket für x86_64, das Quellarchiv und die Prüfsummen. Es gibt dort weder ein ARM64-Paket noch ein RPM.

### PC und Bildschirme

- Auf dem **PC mit CachyOS und NVIDIA** lief rc.3 im Alltag. `alpe doctor` meldete keine Fehler. Standby auf dem PC und der Betrieb mit AMD- oder Intel-Grafik auf echter Hardware sind offen.
- **Zwei virtuelle Bildschirme** wurden mit rc.3 beim Sperren und Entsperren geprüft. Auch der zweite Bildschirm wurde aus- und wieder eingeschaltet. Warte nach dem Sperren eine Sekunde, bevor du das Passwort eingibst.
- **Zwei echte Bildschirme** funktionierten bei einer früheren Erprobung mit rc.1. Das gilt auch für WLAN, Bluetooth, Ton und die Bildschirmsperre. Diese Punkte wurden mit rc.3 auf dem PC nicht einzeln wiederholt.

### MacBook Air M2 (experimentell)

Neben dem PC ist das MacBook Air M2 mit Fedora Asahi Remix und Hyprland ein strategisches Entwicklungsziel von alpe. Die Erprobung von rc.3 umfasst ein Gerät und einen Tag. Die Sperre unter Hyprland ist nicht freigegeben. Für 1.1.1 ist eine Paketvorlage zum Selbstbauen und Ausprobieren auf Fedora geplant.

Das RPM wurde vor Ort aus dem unveränderten Quelltext gebaut. Die Go-Tests bestanden, und alpe lief mit 16 KiB grossen Speicherseiten. Bildschirmsperre und Verhalten beim Zuklappen waren auf dem Gerät lokal angepasst. Diese Einstellungen gehören nicht zur Veröffentlichung.

| Zeitpunkt | Ergebnis |
|---|---|
| Vor dem Systemupdate | Umzug von alpe 1.0, Anmeldung und Sperre mit hyprlock funktionierten. Beim Zuklappen wechselte das Gerät mit Akku und mit Netzteil in den Standby. Auch Bildschirmhelligkeit, Tastaturlicht und die Ladegrenze bei 80 % funktionierten. |
| Nach dem Systemupdate | Die Anmeldung und die Sperre beim Start funktionierten erneut. Die vollständige Prüfung von Sperre und Standby wurde nicht wiederholt. |
| Noch nicht geprüft | Externe Bildschirme, Zuklappen mit angeschlossenem Bildschirm, Ladegrenze nach einem Neustart, Standby über Nacht, Stromverbrauch und Akkulaufzeit. Die Lage der Uhr bei der Kamera ist noch offen. |

Die Ergebnisse gelten für dieses eine Gerät. Der [Wechsel von alpe 1.0](installation.md#wechsel-von-alpe-10-experimentell) bleibt auf allen Systemen experimentell.

### Hinweise zu Hyprland

Das mitgelieferte Design setzt KDE-Werkzeuge voraus. Führe `alpe design apply` unter Hyprland in dieser Version nicht aus. Ohne die Werkzeuge bricht der Vorgang mittendrin ab. Fenster und Bildschirme verwaltest du in Hyprland. Ein Hintergrundvideo beanspruchte auf dem MacBook laufend Rechenzeit. Probiere dort ein Standbild. Achte bei einem [Qt-Update](nach-qt-update.md) darauf, dass Quickshell und Qt zusammenpassen.

**Sperre nur auf einem Weg.** Sperrst du mit hyprlock, schalte in alpe «Nach der Anmeldung sperren» aus und lass hypridle nicht zusätzlich alpe sperren. Verlangen beide gleichzeitig die Sperre, kann die Oberfläche abstürzen. Der Bildschirm bleibt dabei gesperrt.

---

## English

[Overview](../README.en.md) · [Installation](installation.en.md) · [Known limitations](bekannte-grenzen.md#english) · [Deutsch](#deutsch)

**The official targets for this release candidate** are CachyOS and Arch Linux on x86_64 with KDE Plasma 6.8, KWin and Wayland. There is no stable release with a support commitment for any platform. The table distinguishes target systems from the checks actually performed.

| System | Desktop | Status for rc.4 |
|---|---|---|
| CachyOS · x86_64 | KDE Plasma, KWin, Wayland | **Tried on physical hardware** with rc.3 on one PC with NVIDIA graphics and the published Arch package. |
| Arch Linux · x86_64 | KDE Plasma, KWin, Wayland | **Target system** for the same package. No separate trial on a PC running Arch Linux has been documented. |
| Virtual machine · x86_64 | KDE Plasma 6.8, KWin, Wayland | **Tested in a virtual machine** with rc.4 from a fresh install through login, locking and removal. In the rc.3 tests, updates from rc.1 and rc.2 also worked. |
| Fedora Asahi Remix 45 · ARM64 (aarch64) | Hyprland | **Experimental** rc.3 trial on one MacBook Air M2 with a locally built RPM and local changes. |
| Fedora · x86_64 | KDE Plasma or Hyprland | No separate hardware trial is documented for rc.4. |
| CachyOS or Arch Linux · x86_64 | Hyprland | No documented test covering the full Plasma test sequence. |
| X11 or other desktops | various | Outside the scope of this release. |

Fedora, Fedora Asahi Remix, ARM64 and Hyprland are unsupported in rc.4. The [PKGBUILD](../packaging/arch/PKGBUILD) also lists `aarch64`. The [rc.4 downloads](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0-rc.4) include the x86_64 Arch package, source archive and checksums. There is no ARM64 package or RPM in this release.

### PC and displays

- The **PC with CachyOS and NVIDIA graphics** ran rc.3 in daily use. `alpe doctor` reported no errors. Suspend on the PC and physical systems with AMD or Intel graphics remain untested.
- **Two virtual displays** were used to test locking and unlocking with rc.3. The second display was also switched off and back on. Wait a second after locking before you type your password.
- **Two physical displays** worked in an earlier trial with rc.1, as did Wi-Fi, Bluetooth, sound and screen locking. These checks were not repeated individually on the PC with rc.3.

### MacBook Air M2 (experimental)

Alongside the PC, the MacBook Air M2 running Fedora Asahi Remix and Hyprland is a strategic development target for alpe. The rc.3 trial covered one device for one day. Screen locking on Hyprland is unsupported. A package recipe for building and trying alpe on Fedora is planned for 1.1.1.

The RPM was built locally from unmodified source. The Go tests passed and alpe ran with 16 KiB memory pages. The screen lock and lid behaviour were customised on the device. Those settings are separate from the release.

| When | Result |
|---|---|
| Before the system update | Migration from alpe 1.0, login and locking with hyprlock worked. Closing the lid suspended the device on battery and on mains power. Display brightness, the keyboard backlight and the 80% charge limit also worked. |
| After the system update | Login and locking at startup worked again. The full lock and suspend checks were not repeated. |
| Still untested | External displays, closing the lid with a display connected, the charge limit after a restart, overnight suspend, power consumption and battery life. Clock placement near the camera is still unverified. |

These results apply to this one device. [Moving from alpe 1.0](installation.en.md#moving-from-alpe-10-experimental) remains experimental on all platforms.

### Notes on Hyprland

The bundled design needs KDE tools. Avoid `alpe design apply` on Hyprland in this release. It stops partway through if the tools are missing. Use Hyprland to manage windows and displays. A video wallpaper kept the CPU busy on the MacBook. Try a still image there. Check that Quickshell and Qt match when [updating Qt](nach-qt-update.md#english).

**Lock in one way only.** If you lock with hyprlock, turn off locking after login in alpe («Nach der Anmeldung sperren») and do not let hypridle lock through alpe as well. If both ask for the lock at the same time, the interface can crash. The screen stays locked.
