# Privacy and local controls

[Overview](README.en.md) · [Deutsch](PRIVACY.md)

> **Which version does this cover?** alpe 1.1.0-rc.3, the source code in this repository. It describes a new profile. Choices saved earlier, such as lyrics providers, stay in effect when settings are carried over.

alpe stores settings locally. There is no alpe account, and alpe runs no server of its own for these features. Online features contact the providers directly, in some cases while their panel is closed. The recipient sees the connection’s public IP address as well as the information needed to answer the request.

## Defaults in a new profile

| Feature | Default |
|---|---|
| Automatic location | off |
| Estimate location from the IP address | off, needs separate consent |
| Weather | on, but requests nothing until a place is chosen |
| Search lyrics online | off, no provider selected |
| Animated covers from Apple | off |
| Cover art from the player’s address | on, no switch |
| MeteoSwiss, radar and sport | off until `alpe einrichten` or `alpe design apply` turns on the plugins |

## Weather, radar and location

- **Fixed place:** Search for your place under Weather in Settings, or enter coordinates. The search text goes to OpenStreetMap’s Nominatim after a 500 ms pause while typing. Open-Meteo can resolve a place name to coordinates. For the reverse lookup, Nominatim, Photon or BigDataCloud can receive coordinates to find a name.
- **Automatic location:** When turned on, alpe asks the system location service. The coordinates go to the weather providers and, for the place name, to OpenStreetMap or a fallback service.
- **Location from the IP address:** Only if you allow this as well, and the system finds no location, alpe asks ip-api.com. That connection is unencrypted. Night mode and automatic switching between light and dark have a separate switch for this, which is also off.
- **Forecasts:** Open-Meteo receives the coordinates of the place, even when MeteoSwiss is the first choice. alpe downloads the MeteoSwiss local forecast as files from data.geo.admin.ch without sending your coordinates. MET Norway is off and receives the coordinates only if you turn it on.
- **Radar:** The plugin downloads MeteoSwiss precipitation images from data.geo.admin.ch.

If you want none of these requests, turn off weather and disable the MeteoSwiss and radar plugins.

## Music and lyrics

The media player reads track information from players on your device. alpe can show lyrics supplied by the player or stored next to the music file without going online.

To search online, turn on “Search lyrics online” under Sound & media → Media player and choose at least one provider there. The choices are Better Lyrics, Unison, LyricsPlus, KuGou, LRCLIB and YouTube Music, plus any added by your own plugins. While lyrics are on screen, the title, artist, album and duration go to the chosen providers. This includes the lyric line in the bar.

## Cover art

If the player supplies an image address on the internet, alpe loads the cover from there. If a YouTube video has none, alpe uses the video ID to load the thumbnail from img.youtube.com. The remote server sees your IP address. **rc.3 has no switch for this yet.**

Animated covers are off. When turned on, alpe sends the artist and album to Apple to search for artwork. The lyrics switches affect lyrics only.

## Sport

The plugin retrieves fixtures, scores and standings from ESPN and the Swiss Ice Hockey Federation (data.sihf.ch and sihf.ch). Requests can identify the competition, date or match. Team images may come from ESPN and TheSportsDB.

If you have chosen favourites, the plugin also makes requests while the dashboard is closed, following the fixture list. When the screen is locked, it pauses only if no notifications are wanted. Disable the plugin to stop these requests. The [diagnostic checks](docs/diagnose.en.md#sport-data) `alpe doctor` and `alpe doctor sport` contact the providers over the network even when the plugin is disabled. `alpe doctor dienst` and `alpe doctor pakete` skip sport requests.

If a provider refuses a request for match data, alpe waits five minutes at first and twice as long after each further refusal, up to one hour. For data.sihf.ch the limit is 24 hours. If that server has not answered at all in the past 24 hours, alpe waits that long straight away. alpe asks sooner only after a change of network and, except for data.sihf.ch, when you refresh. To notice a change, alpe stores a checksum of the local network address and the default route in `~/.cache/alpe/sport`. It is not sent anywhere.

## Other bundled plugins

“Claude Code Usage” is off, and `alpe einrichten` does not turn it on. When enabled, it reads Claude Code’s local usage data and credentials file and uses them to query api.anthropic.com. It gets prices and exchange rates from raw.githubusercontent.com and api.frankfurter.app.

## Local data

Configuration, session state and caches are stored in `~/.config/alpe`, `~/.local/state/alpe` and `~/.cache/alpe`. Clipboard history and screen-time tracking can retain sensitive information on the device. Review those services under Performance and disable the ones you do not need. Some changes take effect when alpe next starts. Previously saved data may remain.

This document covers the bundled features. Other applications and additional plugins can make their own requests. Fully offline operation is not guaranteed.
