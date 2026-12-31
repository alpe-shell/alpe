# Bei alpe mitwirken · Contributing to alpe

[Deutsch](#deutsch) · [English](#english)

## Deutsch

Schreib auf Deutsch oder Englisch. Ein gutes Beispiel für einen Fehler, ein Hinweis auf eine unklare Anleitung oder eine kleine Korrektur hilft auch ohne eigene Entwicklungsumgebung.

### Fehler und Wünsche

1. Schau in die [bekannten Grenzen](docs/bekannte-grenzen.md), die [Fehlerdiagnose](docs/diagnose.md) und die [bestehenden Issues](https://github.com/alpe-shell/alpe/issues). **Sicherheitsprobleme gehören in einen [vertraulichen Bericht](SECURITY.md#deutsch).**
2. [Eröffne ein Issue](https://github.com/alpe-shell/alpe/issues/new/choose) oder ergänze einen passenden Bericht um neue Beobachtungen. Für einen Fehler genügen die Ausgabe von `alpe version --short` oder die Revision, System und Oberfläche, die kürzesten Schritte, das erwartete und das beobachtete Ergebnis. Tritt er nach einem Update auf, nenne den letzten funktionierenden Stand.
3. Bei Darstellungsfehlern helfen Fenstergrösse, Anzahl der Bildschirme, Auflösung, Skalierung, Schriftgrösse, helles oder dunkles Design und Eingabemethode. Stelle das Problem mit erfundenen Daten nach. Schneide Bilder zu und entferne Metadaten. Lass Namen, private Pfade, Benachrichtigungen, Zugangsdaten und vollständige Protokolle weg.

Eine knappe Meldung könnte so aussehen. «Nach dem Wechsel auf das helle Design bleibt der Kalender dunkel. Ich öffne ihn über die Uhr, schalte das Design um und öffne ihn erneut. Ich hätte erwartet, dass er wie die Leiste hell wird.» Ergänze bei deinem eigenen Fall Version und System. Ein solches Beispiel braucht weder ein echtes Profil noch einen ganzen Bildschirmabzug.

**Für einen Wunsch** beschreibe, was du gerade tun möchtest, wo du stecken bleibst und woran du eine Verbesserung erkennen würdest. Ein konkreter Arbeitsablauf reicht.

### Eine Änderung vorschlagen

- Beginne beim aktuellen `main`. Die [Entwicklungsanleitung](docs/entwicklung.md) zeigt den Aufbau und kleine Tests. Für einen Hinweis zur Dokumentation nenne die Seite und die betreffende Stelle.
- Halte zusammengehörige Änderungen zusammen. Erkläre im Pull Request, wie sich das bisherige Verhalten nachstellen lässt, welchen Unterschied dein Vorschlag macht und was du geprüft hast. Ergänze für behobene Fehler möglichst einen Test, der vor der Änderung scheitert.
- Prüfe bei Änderungen an der Oberfläche Tastaturbedienung, Fokus nach Grössenänderungen, helle und dunkle Farben und grosse Schrift. Unterscheide Tests mit nachgestellten Daten, in einer virtuellen Maschine und auf einem echten Gerät. Nenne offene Prüfungen.
- Verwende eine öffentliche Git-Identität, die du verwenden darfst. Kontrolliere vor dem Hochladen jeden Commit einschliesslich Autor, Committer, Text und Zusätzen. Entferne persönliche Angaben, Rechnernamen, Profile, Protokolle und Bildmetadaten aus allen neuen Zwischenständen.
- Beachte die [Lizenzübersicht](docs/lizenzen.md), [LICENSE](LICENSE) und [NOTICE](NOTICE). Erhalte alle Herkunfts- und Lizenzangaben. Nenne für neue Dateien Dritter die Quelle und die Bedingungen für die Weitergabe. Die Weitergabe der Projektgrafik erteilt keine zusätzliche Lizenz an der Dohle.

## English

Write in English or German. A small reproduction, a note about a confusing instruction or a correction is useful even without a development environment.

### Bugs and feature requests

1. Check the [known limitations](docs/bekannte-grenzen.md#english), [troubleshooting guide](docs/diagnose.en.md) and [existing issues](https://github.com/alpe-shell/alpe/issues). **Report security issues [privately](SECURITY.md#english).**
2. [Open an issue](https://github.com/alpe-shell/alpe/issues/new/choose) or add new observations to a matching report. For a bug, include the output of `alpe version --short` or a revision, your system and desktop, minimal steps, the expected result and what happened. For a regression, include the last working version if you know it.
3. For visual problems, include window size, display count, resolution, scaling, text size, light or dark theme and input method. Reproduce with invented data. Crop screenshots and strip metadata. Leave out names, personal paths, notifications, credentials and complete logs.

A brief report might read “After I switch to the light theme, the calendar stays dark. I open it from the clock, switch themes and open it again. I expected it to turn light along with the bar.” Include your actual version and system. A report like this needs neither a real profile nor an entire desktop screenshot.

**For a feature request**, describe what you are trying to do, what gets in the way and how you would recognise an improvement. A concrete example is enough.

### Proposing a change

- Start from the current `main`. The [development guide](docs/entwicklung.en.md) introduces the code and small tests. For a documentation issue, point to the page and passage.
- Keep related changes together. In the pull request explain how to reproduce the previous behaviour, how your change helps and what you checked. For bug fixes, try to include a test that fails before the fix.
- For interface changes check keyboard navigation, focus after resizing, light and dark colours and large text. Distinguish simulated data, virtual machines and physical devices. Say what still needs testing.
- Use a public Git identity you are entitled to use. Inspect the author, committer, message and trailers of every commit before publishing. Remove personal details, host names, profiles, logs and image metadata from all new intermediate revisions.
- Review the [licence overview](docs/lizenzen.md#english), [LICENSE](LICENSE) and [NOTICE](NOTICE). Keep all licence and attribution notices. For new third-party files, include their origin and redistribution terms. Distribution of the project artwork grants no additional licence to the Alpine chough artwork.
