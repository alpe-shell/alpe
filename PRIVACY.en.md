# Privacy and local controls

[Overview](README.en.md) · [Deutsch](PRIVACY.md)

> **Which version does this cover?** alpe 1.1.0, the source code in this repository. It describes a new profile. Choices saved earlier, such as lyrics providers, stay in effect when settings are carried over.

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
| Football and NBA from ESPN | off until you turn on the switch under Sport in Settings |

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

If the player supplies an image address on the internet, alpe loads the cover from there. If a YouTube video has none, alpe uses the video ID to load the thumbnail from img.youtube.com. The remote server sees your IP address. **There is no switch for this yet.**

Animated covers are off. When turned on, alpe sends the artist and album to Apple to search for artwork. The lyrics switches affect lyrics only.

## Sport

**By default,** the plugin retrieves fixtures, scores and standings from the Swiss Ice Hockey Federation only (data.sihf.ch and sihf.ch). Requests can identify the competition, date or match. alpe shows abbreviations there instead of club logos, which takes no request.

**ESPN is off by default.** This also applies when upgrading from rc.1 through rc.3. A choice saved in rc.4 carries over. When ESPN is off, your leagues and favourites stay saved without triggering requests to ESPN. ESPN’s terms prohibit requests by automated programs. Whether you turn them on anyway is up to you: the switch is «Fussball und NBA von ESPN» (football and NBA from ESPN) under Sport in Settings.

When it is on, alpe loads fixtures, scores, standings, statistics, player figures and images from servers under espn.com and espncdn.com. ESPN receives your IP address, the identifier “Alpe-Shell sport plugin” and the address of the request, which reveals the competition, date, match, team or player. alpe does not send your list of favourites, but ESPN may be able to infer them from the requests. If you turn ESPN off again, alpe no longer contacts it.

If you have chosen favourites, the plugin also makes requests while the dashboard is closed, following the fixture list. When the screen is locked, it pauses only if no notifications are wanted. Disable the plugin to stop these requests. The [diagnostic checks](docs/diagnose.en.md#sport-data) `alpe doctor` and `alpe doctor sport` contact the providers over the network even when the plugin is disabled. `alpe doctor dienst` and `alpe doctor pakete` skip sport requests. The bundled plugin contacts ESPN during this check only if you have enabled it. An older user copy may behave differently.

If a provider refuses a request for match data, alpe waits five minutes at first and twice as long after each further refusal, up to one hour. For data.sihf.ch the limit is 24 hours. If that server has not answered at all in the past 24 hours, alpe waits that long straight away. alpe asks sooner only after a change of network and, except for data.sihf.ch, when you refresh. To notice a change, alpe stores a checksum of the local network address and the default route in `~/.cache/alpe/sport`. It is not sent anywhere.

## Other bundled plugins

“Claude Code Usage” is off, and `alpe einrichten` does not turn it on. When enabled, it reads Claude Code’s local usage data and credentials file and uses them to query api.anthropic.com. It gets prices and exchange rates from raw.githubusercontent.com and api.frankfurter.app.

## Local data

Configuration, session state and caches are stored in `~/.config/alpe`, `~/.local/state/alpe` and `~/.cache/alpe`. Clipboard history and screen-time tracking can retain sensitive information on the device. Review those services under Performance and disable the ones you do not need. Some changes take effect when alpe next starts. Previously saved data may remain.

Clear clipboard history and screen time separately. Pinned entries stay in the history. Delete them individually if needed. The current clipboard contents remain available until you copy something else. An image you can still paste may need a copy in `~/.cache/alpe/clipboard` until then.

If alpe reports an incomplete deletion, check the folder it names. A recovery file such as `db.corrupt` may contain the entire previous history. Keep these files private. Deleting data in alpe affects the active history files and their image copies. Data may remain on SSDs, in Btrfs snapshots and in backups. [Limits of deletion](docs/bekannte-grenzen.md#deleting-history)

Under `~/.config/alpe/`, `settings.json` stores interface preferences and `plugin_settings.json` stores plugin settings. Your own [plugins](docs/plugins-anpassen.md#english) go in the `plugins/` subdirectory. Custom XDG paths can change these locations. Keep these files and backups private. [Removing the package](docs/installation.en.md#removing-alpe) leaves personal data in your home directory.

The system journal may still contain sensitive entries from earlier versions after an update. The [security notes](SECURITY.md#version-status) explain when to change credentials or recreate a Wi-Fi profile.

This document covers the bundled features. Other applications and additional plugins can make their own requests. Fully offline operation is not guaranteed.
