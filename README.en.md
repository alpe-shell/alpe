<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/bilder/en/titel-dunkel.webp">
  <img src="docs/bilder/en/titel-hell.webp" width="100%" alt="alpe 1.1 «Zugerberg», release candidate: the chough, the wordmark and views of the interface">
</picture></p>

# alpe 1.1 «Zugerberg»

**A Swiss desktop for Linux.**

alpe puts a quiet interface on top of KDE Plasma: a slim bar, a dock, and a dashboard for your calendar, the weather and sport. Your apps and window manager stay as they are. There is no alpe account.

[Deutsch](README.md) · English

> **1.1.0-rc.4 is a release candidate** for CachyOS and Arch Linux on x86_64 with KDE Plasma. It is intended for testing. A stable 1.1 release is still pending.

**[Download rc.4](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0-rc.4)** · [Install or update](docs/installation.en.md) · [Systems and devices](docs/geraete.md#english) · [Known limitations](docs/bekannte-grenzen.md#english)

## The desktop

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

Click the clock to open the dashboard. Dots in the calendar mark events and tasks; pick a date to read them. You decide where each card goes. NBA scores like those shown here appear once you enable ESPN under [Sport](#sport).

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

By default, the dashboard shows the games of the Swiss men’s national ice hockey team. Scores, fixtures and standings for Swiss and European football and the NBA come from ESPN. These requests are off until you turn on «Fussball und NBA von ESPN» (football and NBA from ESPN) under Sport in Settings. You then choose the leagues.

Why off by default? ESPN’s interface is undocumented, and ESPN’s terms prohibit requests by automated programs. When you turn it on, alpe contacts ESPN directly, and ESPN sees your IP address. The data can disappear without notice.

Switzerland’s National League is currently unavailable. The ice hockey federation has closed public access to its data.

## Music and lyrics

<p><img src="docs/bilder/en/musik.webp" width="100%" alt="The media view playing an invented song, with the current lyric highlighted on the left and playback controls on the right"></p>

alpe controls players that support MPRIS. Lyrics follow the song. You can read ahead, then return to the current line.

## Make it yours

<p><img src="docs/bilder/en/hell-dunkel.webp" width="100%" alt="Wallpaper and colour settings, light on the left half and dark on the right"></p>

Light or dark, bar at the top or bottom, larger type, less motion: the search field takes you to the right setting. The interface speaks English and Swiss Standard German.

<p><img src="docs/bilder/en/sperrbildschirm.webp" width="100%" alt="The lock screen with a large clock, the date and a password field over a blurred mountain landscape"></p>

You can change the look of the lock screen in Settings, too.

## Privacy

Settings, tasks and history stay on your device.

For weather, radar, sport and place search, alpe contacts outside providers directly, mainly MeteoSwiss, Open-Meteo, OpenStreetMap and the Swiss Ice Hockey Federation. They can see your IP address. Location lookup, online lyrics search and sport data from ESPN are off until you turn them on. Cover art is loaded from the address your player supplies. There is no switch for this yet.

[Privacy and local controls](PRIVACY.en.md) explains what is sent where, and what you can turn off.

alpe is meant to use little power. This has not yet been measured on physical devices.

## Requirements

- CachyOS or Arch Linux on x86_64
- KDE Plasma 6.8 with KWin on Wayland
- preferably a new installation, with no earlier version of alpe

### On physical hardware

rc.3 was used day to day on a **CachyOS PC with NVIDIA graphics**.

On a **MacBook Air M2** running Fedora Asahi Remix 45 and Hyprland, a locally built RPM of rc.3 was used with custom lock and lid settings. Migration from alpe 1.0, login, locking and suspend worked. After a system update, login and locking at startup worked again. The full lock and suspend checks were not repeated.

Testing for rc.4 used a virtual machine. The MacBook trial was experimental. Fedora, Hyprland and ARM64 are unsupported in rc.4. See [systems and devices](docs/geraete.md#english) for the scope of each check.

## Installation and first steps

[Download the x86_64 Arch package and `SHA256SUMS`](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0-rc.4). The [installation guide](docs/installation.en.md) covers verification, requirements and building from the source archive with the [PKGBUILD](packaging/arch/PKGBUILD).

**Already using alpe 1.0?** Start with the [experimental migration guide](docs/installation.en.md#moving-from-alpe-10-experimental). Back up your entire home directory first.

For a fresh installation, follow these steps.

1. Install `kora-icon-theme` from the AUR, then the alpe package with `pacman`. Your desktop does not change yet. The radar also needs `python-h5py`.
2. `alpe einrichten --check` previews the changes. `alpe einrichten` enables weather, radar and sport and sets up the lock screen and title bars in KDE, among other things.
3. `alpe kde ein --jetzt` replaces Plasma’s panel and desktop with alpe.
4. `alpe design apply` applies the look shown here, after making a backup. Run `alpe einrichten` once more to set the keyboard shortcuts.
5. Choose your location under Weather in Settings. Until then, alpe requests no weather.

The commands are in German: *einrichten* means set up, *ein* on, *aus* off, *jetzt* now and *entfernen* remove.

## Updating, going back, removing

| Task | Command |
|---|---|
| Update from rc.1, rc.2 or rc.3 to rc.4 | [Install the package](docs/installation.en.md#updating), then run `alpe restart` |
| Return to Plasma and keep alpe installed | `alpe kde aus --jetzt` |
| Preview what removal would do | `alpe entfernen --check` |
| Remove alpe | `alpe entfernen` first, then the package |
| Check service and memory use | [`alpe doctor dienst` and `alpe ram`](docs/diagnose.en.md) |

Since rc.2, `alpe entfernen` also works from a text console or over SSH. There, rc.1 leaves Plasma switched off afterwards. `alpe kde aus --jetzt` then helps, while the package is still installed.

## Known limitations

- Suspend on the PC, external displays on the MacBook, battery life and screen readers remain untested.
- Plugins written for alpe 1.0 or Dux Modular Shell often need [changes](docs/plugins-anpassen.md) (in German) before they load.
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

alpe’s own code is available under the [MIT licence](LICENSE), except for the parts marked otherwise in NOTICE; the linked service as a whole is covered by the [GPLv3](LICENSES/GPL-3.0-only.txt). [NOTICE](NOTICE) lists third-party components, the CC0 landscape and the rights to the chough. No additional licence is granted for the chough.

<sub>**About the images:** genuine captures of alpe 1.1.0-rc.1 in a virtual machine, taken on 22 and 23 December 2026. The title and the light/dark image are composed from such captures. The profile “alpe”, the events, files and music are examples. The weather view, radar and game results are from 22 December; Bern is an example location. The game results come from ESPN and appear only once you turn ESPN on. Team logos were blocked for the captures, so abbreviations appear in their place.</sub>
