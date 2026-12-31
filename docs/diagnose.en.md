# Troubleshooting alpe 1.1.0

[Overview](../README.en.md) · [Deutsch](diagnose.md) · [Installation](installation.en.md) · [Known limitations](bekannte-grenzen.md#english)

| What is happening? | Start here |
|---|---|
| Bar or dock missing | [Startup and service](#startup-and-service) |
| Wrong icons or no radar | [Packages](#packages-and-tools) |
| High memory use | [Memory and CPU time](#memory-and-cpu-time) |
| Missing plugin or load failure | [Plugins](#plugins) |
| Missing scores or standings | [Sport data](#sport-data) |
| Video wallpaper stutters | [Video and still images](#video-and-still-images) |
| Screen locked at login or after waking up | [Login and suspend](#login-and-suspend) |

## Startup and service

Log in as yourself. On KDE these commands show the installed version, the selected desktop and the state of the service. They run without `sudo` and do not contact the sport providers. Command output is in German.

```sh
alpe version --short
alpe kde status
alpe doctor dienst
```

- **Plasma is providing the desktop.** It is normal for alpe to be off if you have not switched yet. See [first start](installation.en.md#first-start).
- **Service running, bar missing.** Look for “Oberfläche” (interface) in `alpe ram`. Check the last error message. After a package update, `alpe restart` loads the new version. Avoid starting a second instance.
- **Service and interface versions differ.** `alpe version` shows the paths it found. Check `alpe doctor dienst` for old local copies or custom startup paths. Find out where they came from and back up any local changes before replacing files.
- **No access to user services.** Log in directly to the affected account. Status 78 indicates a setup problem. Read the preceding message and resolve the cause before restarting the service.

```sh
alpe log
```

This shows the last 200 journal entries for the service and follows new ones. Press `Ctrl+C` to stop following. **Keep full logs private.** Even after an update, [older entries](../SECURITY.md#version-status) may contain credentials. Check the time of the most recent start. For “built against Qt”, see the [Qt checks](nach-qt-update.md#english). If you cannot use the desktop, press `Ctrl+Alt+F3` for a text console and follow the [recovery instructions](installation.en.md#if-something-goes-wrong).

## Packages and tools

```sh
alpe doctor pakete
pacman -Q alpe-shell quickshell qt6-base qt6-declarative qt6-multimedia matugen bubblewrap
```

On Arch and CachyOS `alpe doctor pakete` checks the `kora-icon-theme` and `breeze-icons` icon themes. Kora typically comes from the AUR. The second line shows installed versions of some key packages. The [requirements](installation.en.md#requirements) list all mandatory packages. Radar also needs `python-h5py`.

For a broader check, run `alpe doctor`. **This contacts the [sport providers](../PRIVACY.en.md#sport) even when the sport plugin is disabled.** The bundled sport plugin checks ESPN only if you enabled it. To avoid sport requests, stick to `dienst` and `pakete`. In the full report `✗` indicates an error, `!` a limitation and `·` an informational message. Read the details and the final summary. The exit status alone tells you little.

## Memory and CPU time

```sh
alpe ram
```

Wait about five minutes after startup. Compare two readings taken during the same activity with the same displays.

- **Dienst** (service), **Oberfläche** (interface) and **Hilfsprozesse** (helpers) appear separately. If the service or interface is missing, the measurement is incomplete.
- **PSS** counts each process’s share of shared memory. Read the “zusammen” (total) row. If alpe warns that PSS is unavailable, it uses RSS for the affected process. This can inflate the total. Swap is shown separately.
- **CPU-Zeit** is the CPU time used since that process started. The increase between readings tells you how much CPU time it used in the interval. Restarting the process resets the counter.

## Plugins

1. In Settings, open Plugins and change the Enabled filter to show disabled plugins. Click the error icon for details. Read the line after “Type … unavailable” too.
2. Check whether an old copy in `~/.config/alpe/plugins/` takes precedence over the packaged plugin. Back up your changes outside the plugin directory. Edit a separate copy.
3. For “is not a type” or “module … is not installed”, check the named QML file and its imports. `requires_alpe` in `plugin.json` provides version guidance. It cannot update old type names. The [plugin guide](plugins-anpassen.md#english) shows how to adapt a copy. After changing other QML files in a plugin you may need `alpe restart`.

## Sport data

If you want to contact the providers now, run the sport check alone. It can take up to a minute. An executable user copy of the sport plugin takes precedence.

```sh
alpe doctor sport
```

**National League** · The federation has closed public access to these data. A message saying that all *available* sources are reachable can still be correct. Reinstalling will not bring back the standings.

**ESPN** · Football and NBA scores are off by default, including when upgrading from rc.1 through rc.3. A choice saved in rc.4 carries over. Leagues and favourites stay saved. Check the “Fussball und NBA von ESPN” switch under Sport in Settings and read the [notes on requests](../PRIVACY.en.md#sport) first. Depending on your network, some or all requests may be refused. After repeated refusals alpe waits five minutes at first and up to an hour later on. Check the message for each provider and wait before trying again. Other competitions can still work.

## Video and still images

Switch to a still image temporarily. If the desktop runs smoothly, try a short local MP4, MKV or WebM file. Some AVI files produce large numbers of journal entries. Switch back to an image if that happens. Video may pause automatically when a full-screen window covers it.

If only the lock screen image is missing, check for `ffmpeg`. It extracts a frame from your own videos. The bundled design may already include a still image. A static background saves CPU time on a laptop.

## Login and suspend

- **Locked immediately after login.** The design can lock once after automatic login. Check “Nach der Anmeldung sperren” (lock after login). Distinguish between automatic and password login. After switching back to Plasma you may see a lock screen even after signing in with a password.
- **Password rejected on the first attempt.** Check your keyboard layout and Caps Lock. With two displays, wait one second after locking before typing.
- **Bar missing or lock behaviour changed after wake.** Record separately what happened at login, whether the machine actually suspended and what you saw on wake. Check the session’s lock and power settings, both on battery and on mains power for a laptop. Save your work. Verify the screen locks while you are present before leaving the computer unattended.

The [device matrix](geraete.md#english) lists the checks performed on each device. Screen locking on Hyprland is unsupported in 1.1.0.

## Reporting a problem

Include version, system, desktop, display count, steps and **one redacted message**. Remove names, paths, addresses and credentials. Even when `alpe doctor` abbreviates your home directory to `~`, personal details may remain. Keep full logs, configuration files and archives private. [Report a bug](../CONTRIBUTING.md#english) · [Report security issues privately](../SECURITY.md#english)
