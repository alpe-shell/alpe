# Von alpe 1.1.0 zurück zu rc.4 · Returning to rc.4

[Deutsch](#deutsch) · [English](#english)

## Deutsch

**Nur zur vorübergehenden Fehlereingrenzung auf CachyOS oder Arch Linux, x86_64.** Möchtest du bloss wieder Plasma verwenden, [wechsle die Oberfläche](installation.md#zurück-zu-plasma). Du kannst das aktuelle Paket installiert lassen.

Mit rc.4 kehren [bekannte Risiken](../SECURITY.md#stand-der-versionen) zurück. Zugangsdaten in Befehlen, Einstellungen oder der Programmumgebung können im Journal stehen. Verwende keine vertraulichen Werte in eigenen Befehlen. **Lösche in rc.4 keine ganze Druckerwarteschlange über alpe.** Dabei können auch Aufträge anderer Drucker verloren gehen.

**Entferne in rc.4 keine Plugins.** Dabei kann die ganze Sammlung mit eigenen Dateien verloren gehen. Sichere auch die [Dateien, auf die Verweise zeigen](../SECURITY.md#plugins-aus-sammlungen). Öffne in der Dateiauswahl von alpe keine Ordner aus unbekannter Quelle.

**Ein gelöschter Verlauf kann in rc.4 auf der Festplatte lesbar bleiben**, und alpe meldet auch nach einem Fehler Erfolg. Lösche Vertrauliches, bevor du zurückwechselst.

1. Speichere deine Arbeit. Sichere `~/.config/alpe/` und `~/.local/state/alpe/` privat. Ein Paketwechsel stellt keinen früheren Stand deiner Daten wieder her.
2. Lade aus den [Dateien von rc.4](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0-rc.4) das Paket `alpe-shell-1.1.0rc4-1-x86_64.pkg.tar.zst` und die zugehörige `SHA256SUMS` in einen eigenen, leeren Ordner. Öffne dort ein Terminal.
3. Prüfe den Eintrag für genau diese Datei. Vergleiche die Prüfsumme mit der Release-Seite. Das Paket ist unsigniert.

```sh
awk '$2 == "alpe-shell-1.1.0rc4-1-x86_64.pkg.tar.zst"' SHA256SUMS | sha256sum --check --strict -
```

Fahre nur fort, wenn der richtige Dateiname mit `OK` erscheint und keine Fehler auftreten. Führe die Befehle einzeln aus. Prüfe die angezeigte Rückstufung, bevor du sie bestätigst.

```sh
sudo pacman -U ./alpe-shell-1.1.0rc4-1-x86_64.pkg.tar.zst
pacman -Q alpe-shell
```

Erwarte `alpe-shell 1.1.0rc4-1`. Starte nun nur alpe neu, im betroffenen Konto in der Plasma-Sitzung. Schliesst dabei dein Terminal aus dem alpe-Starter, öffne für die beiden Prüfungen ein neues.

```sh
alpe restart
alpe version --short
alpe doctor dienst
```

Prüfe, dass die Version `1.1.0-rc.4` und der laufende Dienst angezeigt werden. Kontrolliere deine Einstellungen und Kürzel. [Kehre anschliessend zu 1.1.0 zurück](installation.md#aktualisieren). Prüfe bei Problemen zuerst die [Fehlerdiagnose](diagnose.md).

## English

**For short-term troubleshooting on CachyOS or Arch Linux, x86_64 only.** If you just want Plasma back, [switch desktops](installation.en.md#back-to-plasma). You can keep the current package installed.

Going back to rc.4 reintroduces [known risks](../SECURITY.md#version-status). Credentials in commands, settings or the program environment may end up in the journal. Keep secrets out of custom commands. **Avoid clearing an entire print queue through alpe in rc.4.** Jobs on other printers could be lost as well.

**Avoid removing plugins in rc.4.** Doing so can delete the entire collection, including your own files. Remember to [back up the files that symbolic links point to](../SECURITY.md#plugins-from-a-collection). In alpe’s file picker, avoid folders from unknown sources.

**In rc.4, deleted history can remain readable on disk**, and alpe reports success even after an error. Delete anything sensitive before you switch back.

1. Save your work. Make a private backup of `~/.config/alpe/` and `~/.local/state/alpe/`. Changing packages will not restore an earlier copy of your data.
2. Download `alpe-shell-1.1.0rc4-1-x86_64.pkg.tar.zst` and the matching `SHA256SUMS` from the [rc.4 release](https://github.com/alpe-shell/alpe/releases/tag/v1.1.0-rc.4) into a separate, empty folder. Open a terminal there.
3. Check the entry for this exact file. Compare its checksum with the release page. The package is unsigned.

```sh
awk '$2 == "alpe-shell-1.1.0rc4-1-x86_64.pkg.tar.zst"' SHA256SUMS | sha256sum --check --strict -
```

Continue only if the right filename appears with `OK` and there are no errors. Run each command separately. Review the proposed downgrade before you confirm it.

```sh
sudo pacman -U ./alpe-shell-1.1.0rc4-1-x86_64.pkg.tar.zst
pacman -Q alpe-shell
```

Expect `alpe-shell 1.1.0rc4-1`. Now restart just alpe from your own account in the Plasma session. If a terminal you opened from the alpe launcher closes, open a new one for the two checks.

```sh
alpe restart
alpe version --short
alpe doctor dienst
```

Check that the version is `1.1.0-rc.4` and the service is running. Check your settings and shortcuts. [Return to 1.1.0](installation.en.md#updating) once you have finished testing. If something goes wrong, start with [troubleshooting](diagnose.en.md).
