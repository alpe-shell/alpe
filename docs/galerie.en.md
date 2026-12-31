<p><picture>
  <source media="(min-width: 650px)" srcset="zugerberg/en/galerie.webp">
  <source media="(max-width: 650px)" srcset="zugerberg/en/galerie-mobil.webp">
  <img src="zugerberg/en/galerie.webp" width="100%" alt="alpe 1.1 «Zugerberg». Pink clouds above the Matterhorn.">
</picture></p>

# Gallery

[Overview](../README.en.md) · [Install alpe](installation.en.md) · [Deutsch](galerie.md)

These twelve screenshots take you from the desktop to the dashboard and the lock screen editor. We used a sample profile on 27 December 2026 while preparing alpe 1.1.0. Some labels are still in German. [Image credits](bildernachweis.en.md)

[Dashboard](#dashboard) · [Weather](#weather) · [Music](#music) · [Sport](#sport) · [Appearance](#appearance)

## Desktop

A slim panel leaves the centre of the desktop clear. You’ll find the clock and [weather from Open-Meteo](https://open-meteo.com/) on the left and the control centre on the right.

![Large clock to the right, slim top panel and dock against a mountain wallpaper](zugerberg/en/desktop.webp)

[Full-size desktop](zugerberg/en/desktop.webp)

### Launcher

Click the chough in the dock. The launcher lists apps and alpe tools and lets you search for settings.

![Launcher with a search box, Files, KCalc, Konsole and alpe tools](zugerberg/en/starter.webp)

### Dashboard

The panel now shows playback controls. Click the clock on the panel to open the dashboard. The [weather for Zug](https://open-meteo.com/) and the current track sit beside the calendar. Drag the cards to rearrange them.

![Calendar for Sunday 27 December, overcast skies, six degrees and “Evening Train” playing](zugerberg/en/dashboard.webp)

[Full-size dashboard](zugerberg/en/dashboard.webp)

### Weather

It’s six degrees in Zug at eight in the evening. The chart on the right shows the temperature forecast until 11 pm. Below are sunrise and sunset, the path of the moon, wind speed and the week ahead.

![Weather cards for Zug with hourly temperatures, sun and moon charts and a seven-day forecast](zugerberg/en/wetter.webp)

[Open-Meteo](https://open-meteo.com/) · [Source: MeteoSwiss](https://opendatadocs.meteoswiss.ch/general/terms-of-use) · [Data and charts](bildernachweis.en.md#weather-radar-and-sport)

### Precipitation radar

The timeline runs from the past hour of observations to alpe’s own projection, labelled “Hochrechnung”. Here the slider is set to 33 minutes ahead. Radar requires `python-h5py`.

![Radar map of Switzerland with precipitation in blue, a projection label and the slider at 20:55](zugerberg/en/radar.webp)

[Source: MeteoSwiss](https://opendatadocs.meteoswiss.ch/general/terms-of-use) · [Open-Meteo](https://open-meteo.com/) · [Map and calculations](bildernachweis.en.md#weather-radar-and-sport)

## Music

The Matterhorn from the header appears again on the cover. Here mpv is playing a silent sample file with timed lyrics. Your player determines which controls are available.

![Cover art showing the Matterhorn next to the title, progress bar and playback controls for “Evening Train”](zugerberg/en/medien.webp)

### Synced lyrics

Three seconds later, the Lyrics tab is open. The highlight follows the song. The lyrics were written for this example. [Online lyrics search](../PRIVACY.en.md#music-and-lyrics) is off by default.

![The line “The train rounds the hill” highlighted in the sample lyrics for “Evening Train”](zugerberg/en/liedtext.webp)

### Control centre

Turn down the music or switch audio outputs. “Studio” is the name of the sample device. The controls you see depend on your hardware.

![Studio audio output at 42% beside Dark mode, Color Picker and Keep Awake](zugerberg/en/kontrollzentrum.webp)

## Sport

**Sample data.** The date selector shows a fictional fixture labelled “Example game”. No live sports feed was used for this screenshot.

![Date selector with the Swiss men’s ice hockey category and an explicit “Example game” label](zugerberg/en/sport-detail.webp)

The plugin lists international games played by the Swiss men’s ice hockey team when the federation provides data. National League games are currently unavailable. ESPN requests for football and NBA scores are off by default. Settings saved in rc.4 carry over. ESPN prohibits automated requests. [Coverage](bekannte-grenzen.md#sport-weather-and-cover-art) · [Privacy](../PRIVACY.en.md#sport)

## Appearance

Choose a wallpaper and a light or dark theme. The light theme is active here.

![Light settings panel with a mountain wallpaper, light and dark options and theme colours](zugerberg/en/aussehen.webp)

### Plugins

The list shows the three plugins enabled by `alpe einrichten`. The National League mentioned in the plugin description is currently unavailable. Review the code before enabling [other plugins](plugins-anpassen.md#english).

![Enabled plugins for MeteoSwiss, precipitation radar and sport](zugerberg/en/plugins.webp)

### Customise the lock screen

The preview in Settings shows how the time and date will look against your wallpaper. Read the [screen locking notes](bekannte-grenzen.md#everyday-use).

![Lock screen editor with a preview of a white clock against a darkened mountain wallpaper](zugerberg/en/sperre.webp)

[Install alpe](installation.en.md) · [Systems and devices](geraete.md#english) · [Image credits](bildernachweis.en.md) · [Overview](../README.en.md)
