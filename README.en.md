<p><picture>
  <source media="(min-width: 900px)" srcset="docs/zugerberg/en/titel.webp">
  <source media="(max-width: 900px)" srcset="docs/zugerberg/en/titel-mobil.webp">
  <img src="docs/zugerberg/en/titel.webp" width="100%" alt="alpe 1.1 «Zugerberg» against the Matterhorn. A sample dashboard showing the time, calendar, weather, NBA scores and CPU and RAM usage, or the dock with the chough on narrow screens.">
</picture></p>

alpe is a modular desktop for Linux.

**[Install](docs/installation.en.md)** · [Download](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0) · [Gallery](docs/galerie.en.md) · [DE](README.md)

Click the clock on the panel to open your dashboard with your calendar, weather and music. Customise the panel, dock and individual modules to suit your daily routine.

From your wallpaper to your lock screen, make your desktop your own.

<sub>Weather by [Open-Meteo](https://open-meteo.com/) · [Sample NBA scores in the wide header](docs/bildernachweis.en.md#weather-radar-and-sport) · ESPN is off by default</sub>

## Installation

You’ll need **CachyOS or Arch Linux** on x86_64 with KDE Plasma 6.8 and KWin on Wayland. [Requirements](docs/installation.en.md#requirements) · [Back to Plasma](docs/installation.en.md#back-to-plasma)

<details>
<summary>First steps, updates and switching back to Plasma</summary>

The `kora-icon-theme` package from the AUR is required. Read the [known limitations](docs/bekannte-grenzen.md#english). Verify the package against `SHA256SUMS` on the [release page](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0).

- **New to alpe?** Installing the package leaves your current desktop in place. Save your work. Run `alpe einrichten --check` to preview changes to screen locking and plugins before the [first start](docs/installation.en.md#first-start).
- **Already using alpe?** Before [updating to 1.1.0](docs/installation.en.md#updating), read the [security notes](SECURITY.md#version-status) on Wi-Fi profiles, plugins and the file picker. Run `alpe restart` after installing the package. If you previously deleted sensitive entries, check the guidance on [clipboard and screen time history](SECURITY.md#clipboard-and-screen-time).
- **Back to Plasma?** Run `alpe kde aus --jetzt` and check the notes on [screen locking and keyboard shortcuts](docs/installation.en.md#back-to-plasma).

</details>

## The desktop

alpe replaces the panel and desktop in KDE Plasma. Your applications stay in place, and KWin still manages your windows. Click the chough in the dock to open the [launcher](docs/galerie.en.md#launcher) and type the name of an app or setting.

![Mountain wallpaper with a slim panel at the top, a large clock on the right and a dock at the bottom](docs/zugerberg/en/desktop.webp)

[Full-size desktop](docs/zugerberg/en/desktop.webp) · [Weather data from Open-Meteo](https://open-meteo.com/) · [Image credits](docs/bildernachweis.en.md)

### Your day at a glance

On your [dashboard](docs/galerie.en.md#dashboard), a dot on the calendar marks a day with an event or a task. Click the date to see what’s planned.

Open the [control centre](docs/galerie.en.md#control-centre) in the top right to switch audio outputs or turn on dark mode. The controls you see depend on your device.

<p align="center"><picture>
  <source media="(min-width: 900px)" srcset="docs/zugerberg/en/kontrollzentrum-tafel.webp">
  <source media="(max-width: 900px)" srcset="docs/zugerberg/en/kontrollzentrum-tafel-mobil.webp">
  <img src="docs/zugerberg/en/kontrollzentrum-tafel.webp" alt="Control centre with the volume slider, Studio output, Dark mode and Color Picker.">
</picture></p>

### Weather and radar

Will it stay dry by Lake Zug? Check the [hourly forecast](docs/galerie.en.md#weather) for the chance of rain. The [radar map](docs/galerie.en.md#precipitation-radar) shows observations from the past hour. alpe estimates where the precipitation might move over the next hour.

<p align="center"><picture>
  <source media="(min-width: 900px)" srcset="docs/zugerberg/en/wetter-tafel.webp">
  <source media="(max-width: 900px)" srcset="docs/zugerberg/en/wetter-tafel-mobil.webp">
  <img src="docs/zugerberg/en/wetter-tafel.webp" alt="Hourly forecast for Zug with a temperature curve and chance of rain from 8 to 11 pm.">
</picture></p>

[Source: MeteoSwiss](https://opendatadocs.meteoswiss.ch/general/terms-of-use) · [Open-Meteo](https://open-meteo.com/) · [Data and charts](docs/bildernachweis.en.md#weather-radar-and-sport)

### Music and lyrics

Switch from [cover art to lyrics](docs/galerie.en.md#music). With timed lyrics, the highlight follows the song. Read ahead and jump back to the current line. alpe works with players that support MPRIS, the Linux media control interface.

<p align="center"><picture>
  <source media="(min-width: 900px)" srcset="docs/zugerberg/en/liedtext-tafel.webp">
  <source media="(max-width: 900px)" srcset="docs/zugerberg/en/liedtext-tafel-mobil.webp">
  <img src="docs/zugerberg/en/liedtext-tafel.webp" alt="The line “The train rounds the hill” highlighted in the lyrics of the sample track “Evening Train”.">
</picture></p>

### Sport

When does the Swiss men’s ice hockey team play next? The [sports plugin](docs/galerie.en.md#sport) lists international matches when data is available. National League games are currently unavailable. Football and NBA scores from ESPN are off by default. [Coverage and limitations](docs/bekannte-grenzen.md#sport-weather-and-cover-art)

## Style and plugins

Choose your wallpaper, colours, font size and panel position. Reduce motion or customise the [clock on your lock screen](docs/galerie.en.md#customise-the-lock-screen).

<p align="center"><picture>
  <source media="(min-width: 900px)" srcset="docs/zugerberg/en/aussehen-tafel.webp">
  <source media="(max-width: 900px)" srcset="docs/zugerberg/en/aussehen-tafel-mobil.webp">
  <img src="docs/zugerberg/en/aussehen-tafel.webp" alt="Light theme with dark mode settings and theme colours.">
</picture></p>

Under [Plugins](docs/galerie.en.md#plugins), you can turn MeteoSwiss, radar and sport on or off individually. [Custom plugins](docs/plugins-anpassen.md#english) run with your user permissions. Review third-party code before enabling it.

## What stays on your computer?

You don’t need an alpe account. alpe stores your settings in `~/.config/alpe/`. It saves tasks and history locally too. Automatic location detection and online lyrics search are off by default.

Weather, location search and sport contact external services directly. These services see your IP address. When you choose a location for the forecast, Open-Meteo receives its coordinates. alpe can fetch cover art from a URL supplied by your player. There’s no separate switch for this yet. [Privacy and local control](PRIVACY.en.md)

## Where can I run alpe?

1.1.0 «Zugerberg» is the first stable release of alpe. **CachyOS and Arch Linux on x86_64** with KDE Plasma 6.8 and KWin on Wayland share the same package. Radar also requires `python-h5py`.

The interface is available in Swiss Standard German and English. Some labels and the terminal commands are still in German. [Devices and previous tests](docs/geraete.md#english) · [Known limitations](docs/bekannte-grenzen.md#english)

## Get help or contribute

[Build from source](docs/installation.en.md#option-b-from-source) · [Troubleshooting](docs/diagnose.en.md) · [Uninstall](docs/installation.en.md#removing-alpe) · [Changelog](CHANGELOG.md#english)

To check the local service, run `alpe doctor dienst`. The full `alpe doctor` check contacts [sports providers](PRIVACY.en.md#sport) even when the sports plugin is off.

[Report a bug](CONTRIBUTING.md#english) with details about your system and steps to reproduce the problem. Remove personal information from screenshots and logs. Report security issues [in private](SECURITY.md#english). [Development and testing](docs/entwicklung.en.md)

## Credits and licences

alpe grew out of [Dux Modular Shell](https://github.com/duxlabs-dev/dux-shell). Thanks to Avenge Media, the contributors to [KDE Plasma](https://kde.org/plasma-desktop/), Qt and Quickshell, and everyone who provides data, fonts and icons.

The code uses the [MIT licence](LICENSE), with the exceptions listed in [NOTICE](NOTICE). The compiled service as a whole is licensed under [GPLv3](LICENSES/GPL-3.0-only.txt). No additional licence is granted for the chough or wordmark. [Licensing overview](docs/lizenzen.md#english)

[Photograph by Sam Ferrara, screenshots and data sources](docs/bildernachweis.en.md)

Developed in Switzerland.
