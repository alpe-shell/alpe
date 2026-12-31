# Quickshell nach einem Qt-Update prüfen

[Deutsch](#deutsch) · [English](#english)

## Deutsch

**Gilt für alpe 1.1.0 auf CachyOS und Arch Linux.** Wenn die Leiste nach einem Update verschwindet oder wiederholt abstürzt, können Quickshell und Qt auseinanderliegen. Quickshell nutzt auch private Schnittstellen von Qt. Nach einem Qt-Update kann ein Neubau des Quickshell-Pakets nötig sein. Das betrifft auch [selbst gebaute Pakete](https://quickshell.org/docs/v0.3.0/guide/install-setup/).

### Die letzte Meldung finden

Melde dich mit deinem eigenen Konto an. Bei einer leeren Oberfläche geht das auch auf einer Textkonsole mit `Strg+Alt+F3`.

```sh
alpe doctor dienst
pacman -Q qt6-base qt6-declarative quickshell
journalctl --user -u alpe.service -I --no-pager -g 'built against Qt'
```

- Vergleiche die beiden Qt-Pakete. Quickshell hat eine eigene Versionsnummer. An ihr allein erkennst du nicht, gegen welche Qt-Version es gebaut wurde.
- Nennt die Warnung zwei verschiedene Qt-Versionen, passen Bau und Laufzeit nicht zusammen. `-I` durchsucht nur den letzten Start des Dienstes. Dazu muss alpe nach dem Update schon einen Start versucht haben.
- Kein Treffer beweist noch keinen erfolgreichen Start. Lies bei Bedarf die letzten Zeilen mit `alpe log` und beende die Anzeige mit `Strg+C`. Gib nur die bereinigte Qt-Meldung weiter. Ältere Journaleinträge können Zugangsdaten enthalten.

Kennt dein [`journalctl`](https://man.archlinux.org/man/journalctl.1.en) die Option `-I` nicht, suche seit dem letzten Systemstart. Vergleiche die Zeitstempel. Frühere Versuche stehen ebenfalls im Journal.

```sh
journalctl --user -u alpe.service -b --no-pager -g 'built against Qt'
```

### Passende Pakete einspielen

1. Sichere offene Arbeiten und aktualisiere das ganze System mit `sudo pacman -Syu`. Lies die Paketmeldungen. Bei Konflikten anhalten. Ein einzelnes Qt-Paket zurückzustufen kann andere Programme beeinträchtigen.
2. **Paket aus der Distribution** · Prüfe mit `pacman -Si quickshell`, welche Fassung die Paketquelle anbietet. Fehlt der passende Neubau, warte auf ihn. Eine manuell erhöhte Paketversion kann spätere Korrekturen verdecken.
3. **Eigener Bau oder AUR** · Prüfe den tatsächlichen Paketnamen. Bei `quickshell-git` findet `pacman -Q quickshell` unter Umständen nichts. Baue deine Variante nach ihrer eigenen Anleitung gegen das installierte Qt neu.
4. Starte den Rechner neu, wenn die Aktualisierung es erfordert. Andernfalls genügt für eine bereits eingeschaltete alpe-Sitzung `alpe restart`. Prüfe die letzte Meldung erneut. Bleibt die Oberfläche leer, kehre unter KDE mit `alpe kde aus --jetzt` zu Plasma zurück und beachte die Ausgabe vor dem Abmelden.

alpe baut Quickshell nicht selbst neu. Die Erprobung auf Fedora Asahi Remix verwendete einen eigenen Paketaufbau. Für 1.1.0 gibt es keinen freigegebenen Installationsweg auf Fedora, auch nicht über COPR.

## English

**For alpe 1.1.0 on CachyOS and Arch Linux.** If the bar disappears or keeps crashing after an update, Quickshell and Qt may be out of sync. Quickshell uses some private Qt interfaces. A Qt update can require a Quickshell rebuild. This also affects [locally built packages](https://quickshell.org/docs/v0.3.0/guide/install-setup/).

### Find the latest message

Log in as yourself. If the desktop is blank, use `Ctrl+Alt+F3` to reach a text console.

```sh
alpe doctor dienst
pacman -Q qt6-base qt6-declarative quickshell
journalctl --user -u alpe.service -I --no-pager -g 'built against Qt'
```

- Compare the two Qt packages. Quickshell has its own version number. That number alone cannot tell you which Qt version it was built against.
- If the warning mentions two different Qt versions, the build and runtime versions differ. `-I` searches only the most recent service invocation. There must have been a startup attempt since the update.
- An empty result does not prove that startup succeeded. For more context, read the latest lines with `alpe log` and press `Ctrl+C` to stop following. Share only the redacted Qt message. Older journal entries may contain credentials.

If [`journalctl`](https://man.archlinux.org/man/journalctl.1.en) does not recognise `-I`, search the current boot instead. Check timestamps as the results can include earlier attempts.

```sh
journalctl --user -u alpe.service -b --no-pager -g 'built against Qt'
```

### Get matching packages

1. Save your work and update the whole system with `sudo pacman -Syu`. Read the package messages. Stop on conflicts. Downgrading just one Qt package can affect other applications.
2. **Distribution package** · Use `pacman -Si quickshell` to see the version your repository offers. If a matching rebuild is pending, wait for it. Artificially raising the package version can hide later fixes.
3. **Local or AUR build** · Check the actual package name. For `quickshell-git`, `pacman -Q quickshell` may find nothing. Rebuild your variant against the installed Qt version following its own instructions.
4. Reboot if the update requires it. Otherwise, for a session already using alpe, run `alpe restart`. Check the latest message again. If the desktop is still blank, use `alpe kde aus --jetzt` on KDE to return to Plasma. Read the output before logging out.

alpe does not rebuild Quickshell itself. The Fedora Asahi Remix trial used a custom package setup. There is no supported installation path on Fedora for 1.1.0, including via COPR.
