# Installing alpe 1.1.0-rc.4

[Overview](../README.en.md) · [Deutsch](installation.md) · [Systems and devices](geraete.md#english) · [Troubleshooting](diagnose.en.md) · [Known limitations](bekannte-grenzen.md#english)

For **CachyOS and Arch Linux on x86_64 with KDE Plasma 6.8, KWin and Wayland**. rc.4 is a release candidate. Back up your data and make sure you know how to return to Plasma.

| What are you running? | Where to start |
|---|---|
| No previous installation | [Requirements](#requirements), [Arch package](#option-a-ready-made-package), then [first start](#first-start) |
| alpe 1.1.0-rc.1, rc.2 or rc.3 | [Update](#updating). Your settings carry over. |
| alpe 1.0 | Read the [experimental migration guide](#moving-from-alpe-10-experimental) first. The startup sequence is different. |
| Ready to switch back | [Return to Plasma](#back-to-plasma) or [remove alpe](#removing-alpe) |
| Missing bar or dock | [Startup help](#if-something-goes-wrong) |

The [MacBook Air M2 trial](geraete.md#macbook-air-m2-experimental) used a locally built RPM of rc.3 and custom settings. There is no supported installation path for Fedora, Hyprland or ARM64 in rc.4. The bundled design requires KDE tools.

Run the commands in a terminal in fish or Bash **one at a time**. Read the messages and stop on any error. Always run alpe commands as yourself, without `sudo`.

Commands and messages are in German. *Einrichten* means set up, *ein* means on, *aus* means off, *jetzt* means now, *umzug* means migration, *zurueck* means back, *aufraeumen* means clean up and *entfernen* means remove.

## Requirements

KDE must use systemd to start the session, which is the default. Update the whole system first. If you need to reboot, do so before switching desktops.

```sh
sudo pacman -Syu
```

The required [`kora-icon-theme`](https://aur.archlinux.org/packages/kora-icon-theme) package comes from the AUR. Review the build recipe first. If you already use `paru`, run the following command.

```sh
paru -S kora-icon-theme
```

`pacman` resolves the remaining dependencies from your configured repositories. These include `quickshell` 0.3.2 or later, `qt6-base`, `qt6-declarative`, `qt6-multimedia`, `qt6-svg`, `accountsservice`, `python`, `matugen` 4.1 or later, `bubblewrap`, `wireplumber`, `breeze-icons`, `hicolor-icon-theme` and `sound-theme-freedesktop`. See the [PKGBUILD](../packaging/arch/PKGBUILD) for the complete lists. Resolve any missing requirements before installing.

**Optional packages** include `python-h5py` for the precipitation radar and `ffmpeg` to extract a still image from a video for the lock screen.

```sh
sudo pacman -S --needed python-h5py ffmpeg
```

## Option A: ready-made package

1. Open the [rc.4 downloads](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0-rc.4). Save `alpe-shell-1.1.0rc4-1-x86_64.pkg.tar.zst` and `SHA256SUMS` in a new, empty folder.
2. Open a terminal in that folder. Check the entry for the package itself.

```sh
awk '$2 == "alpe-shell-1.1.0rc4-1-x86_64.pkg.tar.zst"' SHA256SUMS | sha256sum --check --strict -
```

Continue only if the check succeeds and prints **`alpe-shell-1.1.0rc4-1-x86_64.pkg.tar.zst: OK`**. If the entry is missing or the checksum does not match, stop and check the version and download. The checksum compares the file with the published list. rc.4 is unsigned.

```sh
sudo pacman -U ./alpe-shell-1.1.0rc4-1-x86_64.pkg.tar.zst
pacman -Q alpe-shell
```

Expect `alpe-shell 1.1.0rc4-1`. This is how the package identifies `1.1.0-rc.4`. Installing it alone leaves your desktop in place. Continue with [first start](#first-start), [updating](#updating) or [migration](#moving-from-alpe-10-experimental).

## Option B: from source

Choose **one** of the two methods. You need the requirements above plus `base-devel`, `git`, `go` and `make`. See [go.mod](../core/go.mod) for the required Go version. Run `makepkg` as a regular user. It may request privileges to install dependencies and the package.

```sh
sudo pacman -S --needed base-devel git go make
```

### With the source archive

Download `alpe-shell-1.1.0-rc.4.tar.gz` and `SHA256SUMS` from the [rc.4 release](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0-rc.4). Save the [rc.4 build recipe](https://raw.githubusercontent.com/alpe-shell/alpe/v1.1.0-rc.4/packaging/arch/PKGBUILD) as `PKGBUILD` in the same, otherwise empty folder. GitHub’s automatic “Source code” archives lack the Go modules.

```sh
awk '$2 == "alpe-shell-1.1.0-rc.4.tar.gz"' SHA256SUMS | sha256sum --check --strict -
```

Look for **`alpe-shell-1.1.0-rc.4.tar.gz: OK`** and review the `PKGBUILD`. Its checksum is set to `SKIP`, so it does not verify the archive itself. Leave the verified file in this folder while building.

```sh
makepkg --syncdeps --install
```

### With the repository

Start in a folder that does not already contain an `alpe` directory. `make dist` uses the commit at `HEAD` and may download Go modules. The Go version can affect the resulting archive.

```sh
git clone --branch v1.1.0-rc.4 --single-branch https://github.com/alpe-shell/alpe.git
cd alpe
make dist
cp build/alpe-shell-1.1.0-rc.4.tar.gz packaging/arch/
cd packaging/arch
makepkg --syncdeps --install
```

## First start

For a fresh install only. Save your work and open a terminal in your Plasma session. Keep the terminal open until the bar appears.

```sh
alpe einrichten --check
```

Read the preview. If alpe detects an older installation, check the [migration instructions](#moving-from-alpe-10-experimental) first. Otherwise set up your account and switch desktops.

```sh
alpe einrichten
alpe kde ein --jetzt
```

- `alpe einrichten` enables weather, radar and sport. It can also change the lock screen, title bars, fastfetch and the Proton VPN header. Read about [network requests](../PRIVACY.en.md).
- `alpe kde ein --jetzt` replaces Plasma’s panel and desktop immediately and at subsequent logins. KWin and your applications stay. If the interface is missing, [return to Plasma](#back-to-plasma).
- **Optional** · `alpe design apply` asks for confirmation in a terminal before applying the look shown in the screenshots. It backs up existing settings in `~/.config/alpe/design-sicherung/` and can change colours, shortcuts and application settings. Skip this step to keep your own design.

Once alpe is running, repeat setup to assign the default shortcuts, including `Meta+Q` to close a window and `Meta+M` for the system monitor.

```sh
alpe einrichten
alpe version --short
alpe doctor dienst
```

The output should include `1.1.0-rc.4` and the service should be running. Choose your location under Weather. After automatic login the design locks the screen once. Check “Nach der Anmeldung sperren” (lock after login) before logging out.

## Updating

**From rc.1, rc.2 or rc.3** you can go straight to rc.4. If you are on rc.1, read the [note about old journal entries](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0-rc.2) first. Updating leaves previous entries in place. Before updating, read the [security notes](../SECURITY.md#version-status). Some older settings require further steps.

Back up your data. Install the verified package using [option A](#option-a-ready-made-package) or [option B](#option-b-from-source). Then restart just alpe in your current Plasma session.

```sh
alpe restart
alpe version --short
alpe doctor dienst
```

Restarting loads the new service and interface. The bar and dock briefly disappear and your applications stay open. Your settings are preserved. You can skip setup and applying the design again.

Football and the NBA from ESPN are off after the update. Your leagues and favourites stay saved. To turn them back on: Settings → Sport → «Fussball und NBA von ESPN». [Privacy](../PRIVACY.en.md#sport) says what is then sent.

## Moving from alpe 1.0 (experimental)

1. **Back up your entire home directory to another drive.** Check that you can restore your data. `alpe backup` covers selected settings. Among other things it excludes design and migration backups.
2. Install the 1.1 package using [option A](#option-a-ready-made-package) or [option B](#option-b-from-source). Leave the 1.0 packages installed. Skip “First start”. Use the full path here because `alpe` alone may still refer to 1.0.
3. Read the whole preview. It makes no changes. Even a successful exit can include a warning about a blocker.

```sh
/usr/bin/alpe umzug --check
```

Resolve any missing package, unsuitable symlink or migration already in progress before continuing. If you see “DMS erkannt” (DMS detected) or “Keine Einrichtung von Alpe 1.0 gefunden” (no alpe 1.0 setup found), check your starting point. Proceed only with a recognised 1.0 setup.

```sh
/usr/bin/alpe umzug
```

By default, `protokoll.json` (the log) and `sicherung.tar.gz` (the archive) are in `~/.config/alpe/umzug-1.1/`. A new migration after a rollback creates a separate subfolder there. Keep this folder private. If you see “wartet” (waiting) or “angehalten” (stopped), resolve the reported cause and repeat the same command. Migration resumes where it left off. Run only one migration at a time.

When “Umzug fertig” (migration complete) appears, **reboot the computer**. Some old shortcuts can stop working until then. Check the version, service, your settings and important shortcuts after restarting.

```sh
/usr/bin/alpe version --short
/usr/bin/alpe doctor dienst
```

Plugin settings carry over. Personal copies of bundled plugins may move to `~/.config/alpe/plugins.beiseite/`. Third-party plugins stay in the old folder. [Adapt a copy](plugins-anpassen.md) (in German) before using it in 1.1.

### Going back to 1.0

Back up changes made since the move as well. Rollback reverses the recorded migration steps. Version 1.0 reads the old settings again. Newer settings, plugins, clipboard and notification history from 1.1 do not carry over to 1.0. The preview lists what will be reset and what will be left in place.

```sh
/usr/bin/alpe umzug --zurueck --check
```

Proceed only if you want to go back and the prerequisites are met.

```sh
/usr/bin/alpe umzug --zurueck
```

Reboot when you see “Rückweg fertig”. Services and shortcuts switch back on reboot. The `alpe-shell` package remains installed. Check that 1.0 works as expected first.

### Staying on 1.1

Wait until 1.1 works reliably after a reboot. The following preview shows which old files would be affected.

```sh
/usr/bin/alpe umzug aufraeumen --check
```

`/usr/bin/alpe umzug aufraeumen` asks for confirmation before removing the old build and migrated files. It leaves the old packages installed. Keep the 1.0 packages, files and backups as long as you need the option to go back.

## Back to Plasma

To switch desktops and keep alpe installed, run this in your KDE session.

```sh
alpe kde aus --jetzt
```

Check that Plasma’s panel returns. Read any messages about a masked or blocked `plasmashell` before logging out. Check the screen lock in System Settings. In Plasma, `alpe kuerzel zurueck --abmelden` releases shortcuts still assigned to alpe. `alpe kde ein --jetzt` switches back to alpe.

## Removing alpe

Undo the setup in each affected account first. This is easiest in a graphical session. Since rc.2 you can also log in directly as that user on a text console or over SSH. Avoid `su` and `sudo` for alpe commands.

**Still on rc.1?** Update to rc.4 before removing alpe. Otherwise rc.1 leaves Plasma switched off when removed from a text console or over SSH. If that has already happened, use `alpe kde aus --jetzt` while the package is still installed.

```sh
alpe entfernen --check
```

Read the preview. Normal removal keeps backups. When settings are restored, the files they replace may be saved alongside them as `*.vor-entfernen-<time>.alpe-backup`. Leave out `--alles` for normal removal. This option can also delete settings, session data, caches and even the clone itself if used from a source checkout.

```sh
alpe entfernen
```

Complete any manual steps while the package is still available. Pay particular attention to shortcuts and restoring Plasma. Log out and back in once. If anything still fails, leave the package installed.

```sh
pacman -R --print alpe-shell
```

If the preview is correct, remove just the package. This leaves its dependencies installed.

```sh
sudo pacman -R alpe-shell
```

If the [package check](../packaging/arch/alpe-shell-entfernen.hook) stops removal, restore Plasma in the account it names before trying again.

## If something goes wrong

- **Bar and dock missing.** Press `Ctrl+Alt+F3` for a text console and log in directly as yourself. Check `alpe kde status` and `alpe doctor dienst`. If alpe was active, try `alpe restart`. Otherwise, or if it fails again, [return to Plasma](#back-to-plasma).
- **The package is already gone and the desktop is empty.** Reinstall the verified [package](#option-a-ready-made-package). Log in directly to the affected account and restore Plasma with `/usr/bin/alpe kde aus --jetzt`. Read the output before logging out. Ask the system administrator about any system-wide mask.
- **Lock screen unresponsive.** Check the keyboard layout and Caps Lock. With two displays, wait a moment before typing. Leave other users’ sessions locked.
- **Bar missing after a Qt update.** Check [Quickshell and Qt](nach-qt-update.md#english).
- **Missing plugin, radar or video.** See [troubleshooting](diagnose.en.md) to narrow down the cause.

A [bug report](../CONTRIBUTING.md#english) only needs the version, steps and relevant message with personal details removed. Leave out full logs and backups.
