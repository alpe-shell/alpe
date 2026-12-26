# Sicherheit · Security

[Deutsch](#deutsch) · [English](#english)

## Deutsch

**Melde ein mögliches Sicherheitsproblem vertraulich.** Lass technische Einzelheiten, Protokolle, Bilder und Beispieldaten aus öffentlichen Issues, Diskussionen und Pull Requests heraus.

1. Öffne den [Sicherheitsbereich des Repositorys](https://github.com/alpe-shell/alpe/security). Falls GitHub dort **Report a vulnerability** anbietet, nutze das private Formular.
2. Fehlt die Schaltfläche, frage in einem [neuen Issue](https://github.com/alpe-shell/alpe/issues/new) ausschliesslich nach einem vertraulichen Meldeweg. Ein Satz genügt. «Wie kann ich dem Projekt vertraulich ein Sicherheitsproblem melden?» Warte mit den Einzelheiten auf einen privaten Kanal.
3. Nenne dort die betroffene Fassung oder Revision, das erwartete Verhalten, die Auswirkung und möglichst kurze Schritte mit erfundenen Daten. Entferne persönliche Angaben, Zugangsdaten und eindeutige Kennungen. Teile auch privat keine echten Geheimnisse.

### Stand der Versionen

alpe 1.1.0-rc.4 ist eine Vorabversion. Es gibt noch keine stabile Fassung und keine Zusage zu Sicherheitsupdates. Hinweise zum aktuellen Quellstand sind willkommen.

**Frühere Versionen** · rc.1 konnte ein VPN-Anmelde-Cookie, geöffnete Linkadressen und Bluetooth-Kopplungscodes im Journal hinterlassen. Die betreffenden Ausgaben wurden mit rc.2 korrigiert. Aktualisiere eine [ältere Installation](docs/installation.md#aktualisieren) und behandle frühere Journaleinträge weiterhin vertraulich. Die [Änderungen](CHANGELOG.md#deutsch) beschreiben den Umfang.

**Wechsel von rc.1 bis rc.3 auf rc.4** · Lies vor dem Update die [Sicherheitshinweise im Änderungsprotokoll](CHANGELOG.md#deutsch). Die Korrekturen ändern weder bestehende Netzwerkprofile noch frühere Journaleinträge.

- Richte ein Firmen- oder Hochschul-WLAN, das du in einer dieser Fassungen über alpe eingerichtet hast, nach dem Update erneut ein. Beachte die [Hinweise zu WLAN](docs/bekannte-grenzen.md#bedienung).
- Prüfe auf Systemen ohne NetworkManager und ohne iwd auch lokale Journaleinträge nach einem fehlgeschlagenen Verbindungsaufbau. Falls dort ein WLAN-Passwort steht, wechsle es. Teile die Einträge nicht.
- Weitere Änderungen betreffen die Namen von Themen und Tongeräten, Bilder in der Zwischenablage und Dateivorschauen. `bubblewrap` ist jetzt eine [Voraussetzung](docs/installation.md#voraussetzungen).

## English

**Report possible security issues privately.** Keep technical details, logs, images and sample data out of public issues, discussions and pull requests.

1. Open the [repository security page](https://github.com/alpe-shell/alpe/security). If GitHub offers **Report a vulnerability**, use the private form.
2. If the button is unavailable, open a [new issue](https://github.com/alpe-shell/alpe/issues/new) asking only for a confidential reporting channel. A single question is enough. “How can I report a security issue to the project privately?” Wait for a private channel before disclosing details.
3. There, include the affected version or revision, the expected behaviour, the impact and minimal steps using synthetic data. Remove personal information, credentials and unique identifiers. Keep real secrets out of private reports too.

### Version status

alpe 1.1.0-rc.4 is a release candidate. There is no stable release or security update commitment yet. Reports against the current source are welcome.

**Earlier releases** · rc.1 could write a VPN login cookie, opened link addresses and Bluetooth pairing codes to the journal. Those log messages were fixed in rc.2. [Update older installations](docs/installation.en.md#updating) and continue to treat earlier journal entries as confidential. See the [changes](CHANGELOG.md#english) for details.

Further fixes for rc.1 through rc.3 are in rc.4, including the following changes.

- Older versions could run a command hidden in the name of a sound, icon or cursor theme or of an audio device, if you select that theme or save that name in the rename dialog.
- Company or university Wi-Fi set up through those releases does not check the login server. A fake network with the same name could receive the login. Forget such a network once and set it up again; an update does not change it.
- Without `bubblewrap`, older versions started the preview programs of other packages unconfined.
- On computers without NetworkManager and without iwd, older versions could write a Wi-Fi password to the journal if wpa_supplicant does not answer. If that applies to you, search the journal for it and change the password.

Entries already written to the journal stay there after the update until they expire or you delete them.

Other changes cover images in the clipboard history. See the [security entries in the changelog](CHANGELOG.md#english), the [Wi-Fi notes](docs/bekannte-grenzen.md#everyday-use) and the updated [requirements](docs/installation.en.md#requirements).
