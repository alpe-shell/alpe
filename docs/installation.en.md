# Installing alpe 1.1.0

[Overview](../README.en.md) · [Deutsch](installation.md) · [Systems and devices](geraete.md#english) · [Troubleshooting](diagnose.en.md) · [Known limitations](bekannte-grenzen.md#english)

You need **CachyOS or Arch Linux on x86_64 with KDE Plasma 6.8, KWin and Wayland**. alpe replaces Plasma’s panel and desktop. Your apps and window manager stay in place. Save your work, back up your data and read how to [switch back to Plasma](#back-to-plasma) before you start.

- **New to alpe?** Check the [requirements](#requirements), install the [prebuilt package](#option-a-prebuilt-package) and follow [first start](#first-start).
- **Running rc.1 through rc.4?** Start with [updating](#updating). You can go straight to 1.1.0.
- **Building it yourself?** Use the [source archive or Git tag](#option-b-from-source).
- **Need help?** [Startup problems](#if-something-goes-wrong) · [Back to rc.4](rc4.md#english) · [Uninstall](#removing-alpe)

The [MacBook Air M2 trial](geraete.md#macbook-air-m2-experimental) used a locally built RPM of rc.3 and custom settings. There is no supported installation path for Fedora, Hyprland or ARM64 in 1.1.0. The bundled design requires KDE tools.

Run the commands in a terminal in fish or Bash **one at a time**. Read the messages and stop on any error. Always run alpe commands as yourself, without `sudo`.

Commands and messages are in German. *Einrichten* means set up, *ein* means on, *aus* means off, *jetzt* means now, *zurueck* means back and *entfernen* means remove.

## Requirements

Check your architecture with `uname -m` and your session type with `echo "$XDG_SESSION_TYPE"`. Look for `x86_64` and `wayland`. Info Centre shows your Plasma version. KDE must use systemd to start the session, which is the default. Update the whole system first. If you need to reboot, do so before switching desktops.

```sh
sudo pacman -Syu
```

You need the [`kora-icon-theme`](https://aur.archlinux.org/packages/kora-icon-theme) icon theme. This is the only step here that uses the Arch User Repository (AUR). Review the third-party build recipe and its sources before building. If you already use `paru`, you can install it as shown below. Otherwise, see the [Arch guide](https://wiki.archlinux.org/title/Arch_User_Repository#Installing_and_upgrading_packages).

```sh
paru -S kora-icon-theme
```

`pacman` resolves the remaining dependencies from your configured repositories. These include `quickshell` 0.3.2 or later, `qt6-base`, `qt6-declarative`, `qt6-multimedia`, `qt6-svg`, `accountsservice`, `python`, `matugen` 4.1 or later, `bubblewrap`, `wireplumber`, `breeze-icons`, `hicolor-icon-theme` and `sound-theme-freedesktop`. See the [PKGBUILD](../packaging/arch/PKGBUILD) for the complete lists. Resolve any missing requirements before installing.

**Optional packages** include `python-h5py` for the precipitation radar and `ffmpeg` to extract a still image from a video for the lock screen.

```sh
sudo pacman -S --needed python-h5py ffmpeg
```

## Option A (prebuilt package)

1. Open the [1.1.0 downloads on GitHub](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0). Save `alpe-shell-1.1.0-3-x86_64.pkg.tar.zst` and `SHA256SUMS` from **Assets** in a new, empty folder. You do not need the source archive for a regular installation.
2. Open a terminal in that folder. Check the entry for the package itself.

```sh
awk '$2 == "alpe-shell-1.1.0-3-x86_64.pkg.tar.zst"' SHA256SUMS | sha256sum --check --strict -
```

Continue only if the check succeeds and prints **`alpe-shell-1.1.0-3-x86_64.pkg.tar.zst: OK`**. If the entry is missing or the checksum does not match, stop and check the version and download. Compare the checksum with the one on the release page too. The files are unsigned. A checksum from the same source detects transfer errors but cannot independently establish provenance.

```sh
sudo pacman -U ./alpe-shell-1.1.0-3-x86_64.pkg.tar.zst
pacman -Q alpe-shell
```

Expect `alpe-shell 1.1.0-3`. The final `-3` is the Arch package revision. For rc.4 this line read `alpe-shell 1.1.0rc4-1`. Installing it alone leaves your desktop in place. For a fresh installation, continue to [first start](#first-start). If you replaced a release candidate, [restart alpe](#after-changing-packages).

## Option B (from source)

Choose **one** of the two methods. You need the requirements above plus `base-devel`, `git`, `go` and `make`. See [go.mod](../core/go.mod) for the required Go version. Run `makepkg` as a regular user. It may request privileges to install dependencies and the package.

```sh
sudo pacman -S --needed base-devel git go make
```

### With the source archive

Download `alpe-shell-1.1.0.tar.gz` and `SHA256SUMS` from the [1.1.0 release](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0). Save the [1.1.0 build recipe](https://raw.githubusercontent.com/alpe-shell/alpe/v1.1.0/packaging/arch/PKGBUILD) as `PKGBUILD` in the same, otherwise empty folder. GitHub’s automatic “Source code” archives lack the Go modules.

```sh
awk '$2 == "alpe-shell-1.1.0.tar.gz"' SHA256SUMS | sha256sum --check --strict -
```

Look for **`alpe-shell-1.1.0.tar.gz: OK`** and review the `PKGBUILD`. Its checksum is set to `SKIP`, so it does not verify the archive itself. Leave the verified file in this folder while building.

```sh
makepkg --syncdeps --install
```

### With the repository

Start in a folder that does not already contain an `alpe` directory. `make dist` uses the commit at `HEAD` and may download Go modules. The Go version can affect the resulting archive.

```sh
git clone --branch v1.1.0 --single-branch https://github.com/alpe-shell/alpe.git
cd alpe
make dist
cp build/alpe-shell-1.1.0.tar.gz packaging/arch/
cd packaging/arch
makepkg --syncdeps --install
```

## First start

For a fresh install only. Save your work and open a terminal in your Plasma session. Keep that terminal open for the remaining steps.

```sh
alpe einrichten --check
```

Read the preview and resolve any problems it reports. If you are comfortable with the changes, set up alpe and switch desktops.

```sh
alpe einrichten
alpe kde ein --jetzt
```

- `alpe einrichten` enables weather, radar and sport. It can also change the lock screen, title bars, fastfetch and the Proton VPN header. Read about [network requests](../PRIVACY.en.md).
- `alpe kde ein --jetzt` replaces Plasma’s panel and desktop immediately and at subsequent logins. KWin and your applications stay. If the interface is missing, [return to Plasma](#back-to-plasma).
- **Optional** · `alpe design apply` asks for confirmation in a terminal before applying the bundled design. It backs up existing settings in `~/.config/alpe/design-sicherung/` and can change colours, shortcuts and application settings. Skip this step to keep your own design. Use the terminal you kept open or start one with a KWin shortcut. A terminal opened from the alpe launcher can close along with the service. The design tool stops if it detects this situation.

Once alpe is running, repeat setup to assign the default shortcuts, including `Meta+Q` to close a window and `Meta+M` for the system monitor.

```sh
alpe einrichten
alpe version --short
alpe doctor dienst
```

The output should include `1.1.0` and the service should be running. To see a forecast, choose a location under Weather. Your settings are in `~/.config/alpe/`. After automatic login the design locks the screen once. Check “Nach der Anmeldung sperren” (lock after login) before logging out.

## Updating

You can update directly from rc.1, rc.2, rc.3 or rc.4 to 1.1.0. **Before updating**, read the [security notes](../SECURITY.md#version-status). If you ever used rc.1, also check the [note on past VPN logins](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0-rc.2). Earlier journal entries remain. Replace any credentials that may have been logged.

1. Save your work. Make a private backup of your settings and session data in `~/.config/alpe/` and `~/.local/state/alpe/`. [Avoid removing plugins before you update](../SECURITY.md#plugins-from-a-collection). Back up hidden files and the files that symbolic links point to as well. Store your backups outside the plugins folder.
2. Check the [requirements](#requirements) and install the verified package using [option A](#option-a-prebuilt-package) or [option B](#option-b-from-source). If `alpe-shell 1.1.0-3` is already installed, go straight to the restart below.

### After changing packages

Restart alpe in your current Plasma session and check the version and service. If possible, use a terminal opened through KWin. A terminal opened from the alpe launcher may close during the restart. If it does, open a new one for the two checks.

```sh
alpe restart
alpe version --short
alpe doctor dienst
```

Look for `1.1.0` and a running service. Restarting loads the new service and interface. The bar and dock briefly disappear. Your settings are preserved. You can skip setup and applying the design again.

**Clipboard and screen time** · If either history contained sensitive entries, read the [update instructions](../SECURITY.md#clipboard-and-screen-time). After updating, clear the relevant history again. Check what you still need before removing any recovery copies.

**Company or university Wi-Fi from rc.1 through rc.3** · If you set up the network in alpe, restart alpe and forget the network. If the network still appears as saved, forget it again. Then [set it up again](bekannte-grenzen.md#everyday-use). Use the server domain from your IT department. You can keep a profile recreated in rc.4, a home network with a password or a network set up in Plasma.

The bundled sport plugin leaves ESPN off when upgrading from rc.1 through rc.3. If you already made a choice in rc.4, it carries over. Your leagues and favourites are preserved. Review “Fussball und NBA von ESPN” under Sport in Settings and the [privacy notes](../PRIVACY.en.md#sport).

If something goes wrong, you can [switch back to Plasma](#back-to-plasma) and keep alpe installed. To return temporarily to the last release candidate, read the [rc.4 instructions and risks](rc4.md#english).

## Back to Plasma

To switch desktops and keep alpe installed, run this in your KDE session.

```sh
alpe kde aus --jetzt
```

Check that Plasma’s panel returns. Read any messages about a masked or blocked `plasmashell` before logging out. Check the screen lock in System Settings. In Plasma, `alpe kuerzel zurueck --abmelden` releases shortcuts still assigned to alpe. `alpe kde ein --jetzt` switches back to alpe.

## Removing alpe

Save your work. Undo the setup in each affected account first. This is easiest in a graphical session. Since rc.2 you can also log in directly as that user on a text console or over SSH. Avoid `su` and `sudo` for alpe commands.

**Still on rc.1?** Update to 1.1.0 before removing alpe. Otherwise rc.1 leaves Plasma switched off when removed from a text console or over SSH. If that has already happened, use `alpe kde aus --jetzt` while the package is still installed.

```sh
alpe entfernen --check
```

Read the preview. Normal removal keeps backups. When settings are restored, the files they replace may be saved alongside them as `*.vor-entfernen-<time>.alpe-backup`.

**Leave out `--alles` for normal removal.** This option can also delete your own plugins and collections, settings, session data and caches. If you run the command from a Git clone, it can even remove the clone itself.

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
- **The package is already gone and the desktop is empty.** Reinstall the verified [package](#option-a-prebuilt-package). Log in directly to the affected account and restore Plasma with `/usr/bin/alpe kde aus --jetzt`. Read the output before logging out. Ask the system administrator about any system-wide mask.
- **Lock screen unresponsive.** Check the keyboard layout and Caps Lock. With two displays, wait one second before typing. Leave other users’ sessions locked.
- **Bar missing after a Qt update.** Check [Quickshell and Qt](nach-qt-update.md#english).
- **Missing plugin, radar or video.** See [troubleshooting](diagnose.en.md) to narrow down the cause.

A [bug report](../CONTRIBUTING.md#english) only needs the version, steps and relevant message with personal details removed. Leave out full logs and backups.
