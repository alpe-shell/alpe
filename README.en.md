<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/bilder/en/titel-dunkel.webp">
  <img src="docs/bilder/en/titel-hell.webp" width="100%" alt="alpe 1.1 «Zugerberg» for KDE Plasma and Wayland, with the chough, wordmark and control centre">
</picture></p>

# alpe 1.1 «Zugerberg»

**The Swiss desktop for Linux.**

alpe replaces KDE Plasma’s panel and desktop with a slim bar, a dock and a dashboard for your calendar, the weather and sport. KWin still manages your windows. You keep your applications and Linux distribution. You don’t need an alpe account.

[Deutsch](README.md) · English

> **alpe 1.1.0 is the first stable public release.** It supports CachyOS and Arch Linux on x86_64 with KDE Plasma 6.8 and KWin on Wayland.

**[Download 1.1.0](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0)** · [Installation](docs/installation.en.md) · [Features](#the-desktop) · [Systems and devices](docs/geraete.md#english) · [Known limitations](docs/bekannte-grenzen.md#english)

## The desktop

These screenshots show rc.1 with a sample profile. Some defaults have changed since then, particularly for [sport](#sport).

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/bilder/en/desktop.webp">
  <img src="docs/bilder/desktop.webp" width="100%" alt="A mountain landscape with the bar along the top and the dock along the bottom">
</picture></p>

The bar keeps the time, weather and music on the left, and the microphone, notifications and system controls on the right. The middle stays clear. In the dock, a short line marks the apps you have open.

Click the chough in the dock to open the launcher. It finds apps and individual settings as you type.

<p><img src="docs/bilder/en/starter.webp" width="100%" alt="The launcher with a search for “sound”, listing the matching settings"></p>

## Dashboard

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/bilder/en/dashboard-dunkel.webp">
  <img src="docs/bilder/en/dashboard-hell.webp" width="100%" alt="The dashboard with a clock, monthly calendar, current weather, game results, and processor and memory load">
</picture></p>

Click the clock to open the dashboard. Dots in the calendar mark events and tasks. Pick a date to read them. You decide where each card goes. The NBA scores shown here are from 22 December. [ESPN](#sport) is off in a new profile.

## Control centre

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/bilder/en/kontrollzentrum-dunkel.webp">
  <img src="docs/bilder/en/kontrollzentrum-hell.webp" width="100%" alt="The control centre with brightness and volume sliders, network, speakers, microphone, power profile and VPN">
</picture></p>

Brightness, sound, network, power profile and VPN share one panel. The controls you see depend on your device.

## Weather and radar

<p><img src="docs/bilder/en/wetter.webp" width="100%" alt="The weather view for Bern with an hourly curve, precipitation, sun, moon, wind and a seven-day forecast"></p>

Local forecasts come from MeteoSwiss, with additional data from [Open-Meteo](https://open-meteo.com/) ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). Where a reading is missing, the curve shows a gap.

<p><img src="docs/bilder/en/radar.webp" width="100%" alt="MeteoSwiss precipitation radar with the Swiss border, lakes, cities and a timeline"></p>

The radar shows precipitation over the past few hours. alpe works out the next hour itself, using the MeteoSwiss images.

## Sport

The bundled sport plugin shows games involving the Swiss men’s national ice hockey team when data is available. ESPN requests for football and the NBA have been off by default since rc.4. A choice saved in rc.4 carries over. Look for “Fussball und NBA von ESPN” (football and NBA from ESPN) in Settings.

Why off by default? ESPN’s interface is undocumented, and ESPN’s terms prohibit requests by automated programs. When you turn it on, alpe contacts ESPN directly, and ESPN sees your IP address. The data can disappear without notice.

Switzerland’s National League is currently unavailable. The ice hockey federation has closed public access to its data.

## Music and lyrics

<p><img src="docs/bilder/en/musik.webp" width="100%" alt="The media view playing an invented song, with the current lyric highlighted on the left and playback controls on the right"></p>

alpe controls players that support MPRIS. When timed lyrics are available, the current line follows the song. You can read ahead, then return to the current line.

## Make it yours

<p><img src="docs/bilder/en/hell-dunkel.webp" width="100%" alt="Wallpaper and colour settings, light on the left half and dark on the right"></p>

Light or dark, bar at the top or bottom, larger type, less motion: the search field takes you to the right setting. The interface speaks English and Swiss Standard German.

<p><img src="docs/bilder/en/sperrbildschirm.webp" width="100%" alt="The lock screen with a large clock, the date and a password field over a blurred mountain landscape"></p>

You can change the look of the lock screen in Settings, too.

## Privacy

Settings, tasks and history stay on your device.

For weather, radar, sport and place search, alpe contacts outside providers directly, mainly MeteoSwiss, Open-Meteo, OpenStreetMap and the Swiss Ice Hockey Federation. They can see your IP address. Location lookup, online lyrics search and sport data from ESPN are off until you turn them on. Cover art is loaded from the address your player supplies. There is no switch for this yet.

[Privacy and local controls](PRIVACY.en.md) explains what is sent where, and what you can turn off.

## Requirements

- CachyOS or Arch Linux on x86_64
- KDE Plasma 6.8 with KWin on Wayland
- The `kora-icon-theme` icon theme and the [other dependencies](docs/installation.en.md#requirements)

### What we’ve tested

rc.3 was used day to day on a **CachyOS PC with NVIDIA graphics**.

On a **MacBook Air M2** running Fedora Asahi Remix 45 and Hyprland, a locally built RPM of rc.3 was used with custom lock and lid settings. Login, locking and suspend worked. After a system update, login and locking at startup worked again. The full lock and suspend checks were not repeated.

Tests in a KDE Plasma VM covered installing 1.1.0, updating and going back to rc.4. The MacBook trial was experimental. Fedora, Hyprland and ARM64 are unsupported in 1.1.0. See [systems and devices](docs/geraete.md#english) for the scope of each check.

## Installation and first steps

[Download the x86_64 Arch package and `SHA256SUMS`](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0). The [installation guide](docs/installation.en.md) covers verification, requirements and building from the source archive with the [PKGBUILD](packaging/arch/PKGBUILD).

**From rc.1 through rc.4**, you can [update directly](docs/installation.en.md#updating). First read the [notes on Wi-Fi profiles, earlier logs, print jobs and plugins](SECURITY.md#version-status). For troubleshooting, you can [go back to rc.4](docs/rc4.md#english).

For a fresh installation, follow these steps.

1. Install `kora-icon-theme` from the AUR, then the alpe package with `pacman`. Your desktop does not change yet. The radar also needs `python-h5py`.
2. `alpe einrichten --check` previews the changes. `alpe einrichten` enables weather, radar and sport and sets up the lock screen and title bars in KDE, among other things.
3. `alpe kde ein --jetzt` replaces Plasma’s panel and desktop with alpe.
4. If you want the bundled design, `alpe design apply` backs up your settings and applies it. Once alpe is running, run `alpe einrichten` again to set the keyboard shortcuts.
5. Choose your location under Weather in Settings. Until then, alpe requests no weather.

The commands are in German. *Einrichten* means set up, *ein* means on, *aus* means off, *jetzt* means now and *entfernen* means remove.

## Updating, going back, removing

| Task | Command |
|---|---|
| Update from rc.1 through rc.4 to 1.1.0 | [Install the package](docs/installation.en.md#updating), then run `alpe restart` |
| Return to Plasma and keep alpe installed | `alpe kde aus --jetzt` |
| Preview what removal would do | `alpe entfernen --check` |
| Remove alpe | `alpe entfernen` first, then the package |
| Check service and memory use | [`alpe doctor dienst` and `alpe ram`](docs/diagnose.en.md) |

Since rc.2, `alpe entfernen` also works from a text console or over SSH. There, rc.1 leaves Plasma switched off afterwards. `alpe kde aus --jetzt` then helps, while the package is still installed.

## Known limitations

- The rc.3 trials did not cover suspend on the PC, external displays on the MacBook, battery life or screen readers.
- Plugins written for Dux Modular Shell typically need [adapting](docs/plugins-anpassen.md#english).
- The sport and radar plugins, several settings pages, the lock screen’s password field, some theme names and a few weather labels are still in German.
- After an automatic login, the design locks the screen once. Look for “Nach der Anmeldung sperren” (lock after login) in Settings.
- At very large text sizes, the system monitor loses columns.
- Displays are still arranged in Plasma’s System Settings.

[Troubleshooting](docs/diagnose.en.md) · [Known limitations](docs/bekannte-grenzen.md#english)

The full `alpe doctor` check contacts the [sport providers](PRIVACY.en.md#sport) even if the sport plugin is disabled. The bundled plugin contacts ESPN only if you have enabled it.

## Technology and contributing

The interface is written in QML and runs on Qt 6 and Quickshell. A Go service connects it to the system. Weather, radar and sport are plugins that use Python.

[Interface](shell/) · [Service](core/) · [Plugins](plugins/) · [Design](design/kde/) · [Changes](CHANGELOG.md)

[Development and testing](docs/entwicklung.en.md) · [Report bugs or contribute](CONTRIBUTING.md#english) · [Report security issues privately](SECURITY.md#english)

## Origins and licences

alpe grew out of [Dux Modular Shell](https://github.com/duxlabs-dev/dux-shell) and builds on [Quickshell](https://quickshell.org/), Qt and [KDE Plasma](https://kde.org/plasma-desktop/). Thank you to Avenge Media, to everyone who contributes to these projects, to MeteoSwiss and Open-Meteo, and to the authors of the fonts, sounds and [kora icons](docs/kora/). The radar map uses Natural Earth.

alpe’s own code is available under the [MIT licence](LICENSE), except for the parts marked otherwise in NOTICE. The linked service as a whole is covered by the [GPLv3](LICENSES/GPL-3.0-only.txt). [NOTICE](NOTICE) lists third-party components, the CC0 landscape and the rights to the chough. No additional licence is granted for the chough. [Licences at a glance](docs/lizenzen.md#english)

<sub>These are genuine captures of alpe 1.1.0-rc.1 in a virtual machine, taken on 22 and 23 December 2026. The title and the light/dark image are composed from such captures. The profile “alpe”, the events, files and music are examples. The weather view, radar and game results are from 22 December. Bern is an example location. The NBA scores shown here came from ESPN. Requests have been off by default since rc.4. Team logos were blocked for the captures, so abbreviations appear in their place.</sub>
