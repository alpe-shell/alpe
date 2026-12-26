# Installing alpe 1.1.0-rc.3

[Overview](../README.en.md) · [Deutsch](installation.md) · [Known limitations](bekannte-grenzen.md#english)

This guide covers CachyOS and Arch Linux on x86_64 with KDE Plasma, KWin and Wayland. Back up your data before trying this release candidate.

The [MacBook Air M2 trial](geraete.md#macbook-air-m2-experimental) used a locally built RPM and custom lock and lid settings. Fedora, Hyprland and ARM64 are unsupported in rc.3. There is no alpe RPM in this release.

The commands work in fish and bash. Run them one at a time.

The commands are in German: *einrichten* means set up, *ein* on, *aus* off, *jetzt* now, *umzug* move, *zurueck* back, *entfernen* remove and *alles* everything.

## Requirements

- CachyOS or Arch Linux on x86_64, kept up to date
- KDE Plasma 6.8 with KWin on Wayland
- `kora-icon-theme` from the AUR

`pacman` installs all other required packages itself: `quickshell` 0.3.2 or later, `qt6-base`, `qt6-declarative`, `qt6-multimedia`, `qt6-svg`, `accountsservice`, `python`, `matugen` 4.1 or later, `wireplumber`, `breeze-icons`, `hicolor-icon-theme` and `sound-theme-freedesktop`. Optional packages are listed as `optdepends` in the [PKGBUILD](../packaging/arch/PKGBUILD). The precipitation radar needs `python-h5py`.

Update the system and install the icon theme, here with `paru` (`yay` works too):

```sh
sudo pacman -Syu
paru -S kora-icon-theme
sudo pacman -S python-h5py
```

## Option A: ready-made package

Download the Arch package and `SHA256SUMS` from [Releases](https://github.com/alpe-shell/alpe/releases) into the same folder. If no Arch package is listed there, use option B.

```sh
cd ~/Downloads
sha256sum --check --ignore-missing SHA256SUMS
```

The package name must be followed by “OK”. If it is not, download the file again and do not install it. The checksum shows whether the file arrived complete and unchanged. It does not replace a signature.

```sh
sudo pacman -U ./alpe-shell-1.1.0rc3-1-x86_64.pkg.tar.zst
```

Your desktop does not change yet. Continue with [First start](#first-start).

## Option B: from source

To build alpe you need `base-devel`, `git`, `go` and `make`. `kora-icon-theme` must already be installed, because `makepkg` does not fetch anything from the AUR.

```sh
sudo pacman -S --needed base-devel git go make
```

### With the source archive

Download `alpe-shell-1.1.0-rc.3.tar.gz` and `SHA256SUMS` from [Releases](https://github.com/alpe-shell/alpe/releases), and the [PKGBUILD](../packaging/arch/PKGBUILD), into an empty folder. Do not use GitHub’s “Source code” archive: it lacks the Go modules.

```sh
sha256sum --check --ignore-missing SHA256SUMS
makepkg --syncdeps --install
```

The PKGBUILD in this repository does not verify the archive’s checksum itself (`SKIP`), so do not leave out the first command.

### With the repository

`make dist` creates the same source archive from the checked-out commit. It downloads the Go modules to do so.

```sh
git clone --branch v1.1.0-rc.3 https://github.com/alpe-shell/alpe.git
cd alpe
make dist
cp build/alpe-shell-1.1.0-rc.3.tar.gz packaging/arch/
cd packaging/arch
makepkg --syncdeps --install
```

## First start

Open a terminal in your Plasma session. Run these commands **without** `sudo`:

```sh
alpe einrichten
alpe kde ein --jetzt
alpe design apply
alpe einrichten
```

1. `alpe einrichten` turns on MeteoSwiss, radar and sport. `alpe einrichten --check` shows beforehand what it would do.
2. `alpe kde ein --jetzt` replaces Plasma’s panel and desktop with alpe, now and after every login. KWin and your apps stay.
3. `alpe design apply` applies alpe’s look. It asks first and makes a backup.
4. The second `alpe einrichten` sets `Meta+Q` (close window) and `Meta+M` (system monitor). This only works once alpe is running.

Then choose your place under Weather in Settings, for example Bern. Until then, alpe requests no weather. After an automatic login, the design locks the screen once. You can turn this off in the lock screen settings.

`alpe doctor` checks the setup, and `alpe log` shows the log.

## Updating

Install the new package with `pacman -U` as above. Your settings stay.

```sh
alpe einrichten
alpe restart
```

From rc.1 or rc.2 to rc.3, `alpe restart` is enough. Only then does the new background service run; coming from rc.1, that includes the fix for VPN login. The bar and dock disappear briefly, and your apps stay open. `alpe version` shows the version.

## Moving from alpe 1.0 (experimental)

**Only after a backup.** The move is still experimental in rc.3. Back up your whole home directory to another drive and check that you can restore it.

Install the 1.1 package first. Leave the 1.0 packages installed. Use the full path, because `alpe` on its own may still mean 1.0:

```sh
/usr/bin/alpe umzug --check
```

`--check` changes nothing. Read all of the output. If it names an obstacle, resolve that first. Then run:

```sh
/usr/bin/alpe umzug
```

When the command reports that the move is finished (“fertig”), restart the computer and check with `alpe version` and `alpe doctor`. If it stops, resolve the cause and run it again; it continues where it left off.

- Going back: `/usr/bin/alpe umzug --zurueck` reverses the steps. `/usr/bin/alpe umzug --zurueck --check` only shows them.
- Remove the 1.0 packages and run `alpe umzug aufraeumen` only once 1.1 works reliably for you. Until then, going back stays simpler.
- The move does not carry over third-party plugins. They need [changes](plugins-anpassen.md) (in German).

## Back to Plasma

```sh
alpe kde aus --jetzt
```

Plasma’s panel and desktop return, and alpe stays installed. To switch it on again: `alpe kde ein --jetzt`. Afterwards, check under Screen Locking in Plasma’s System Settings when the screen locks. `alpe kuerzel zurueck --abmelden` releases alpe’s keyboard shortcuts.

## Removing alpe

The order matters: undo alpe’s changes first, then remove the package. The graphical session is the easiest place to do this. Since rc.2, a text console or SSH works too.

```sh
alpe entfernen --check
alpe entfernen
pacman -Rs --print alpe-shell
sudo pacman -Rns alpe-shell
```

`--check` only shows what would happen. `alpe entfernen` restores Plasma. Your backups are kept. KDE, kitty, fastfetch and hyprlock files return to their state before alpe; if you have changed them since, your version stays next to them, with the ending `.vor-entfernen-<time>.alpe-backup`. `alpe entfernen --alles` also removes alpe’s settings. Log out and back in once afterwards.

If `alpe entfernen` names a step to do by hand at the end, do it before you remove the package. On a text console or over SSH, log in directly as your own user, not through `su`, and run `alpe entfernen` without `sudo`.

**Still on rc.1?** There, `alpe entfernen` leaves Plasma switched off on a text console or over SSH, and the screen stays empty after the next login. Install rc.3 first. If it has already happened, this command helps while the package is still installed:

```sh
alpe kde aus --jetzt
```

If alpe still provides the desktop, `pacman` stops the package removal and shows a note.

## If something goes wrong

**The interface is missing or frozen.** Press `Ctrl+Alt+F3` to switch to a text console and log in.

```sh
alpe restart
```

If that does not help, return to Plasma with `alpe kde aus --jetzt`.

**The package is gone and the screen stays empty after login.** Switch Plasma back on by hand:

```sh
kwriteconfig6 --file plasmashellrc --group Shell --key ShellPackage --delete
systemctl --user unmask plasma-plasmashell.service
systemctl --user reset-failed plasma-plasmashell.service
systemctl --user restart plasma-plasmashell.service
```

**The lock screen does not open.** Log in on a text console and run `loginctl unlock-sessions`.

**alpe does not start after a Qt update.** See [After a Qt update](nach-qt-update.md) (in German).

Anything else? Open an [issue](https://github.com/alpe-shell/alpe/issues) with the output of `alpe version` and `alpe doctor`. Remove personal details first.
