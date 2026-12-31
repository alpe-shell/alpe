# Sicherheit · Security

[Deutsch](#deutsch) · [English](#english)

## Deutsch

**Melde ein mögliches Sicherheitsproblem vertraulich.** Lass technische Einzelheiten, Protokolle, Bilder und Beispieldaten aus öffentlichen Issues, Diskussionen und Pull Requests heraus.

1. Öffne den [Sicherheitsbereich des Repositorys](https://github.com/alpe-shell/alpe/security). Falls GitHub dort **Report a vulnerability** anbietet, nutze das private Formular.
2. Fehlt die Schaltfläche, frage in einem [neuen Issue](https://github.com/alpe-shell/alpe/issues/new) ausschliesslich nach einem vertraulichen Meldeweg. Ein Satz genügt. «Wie kann ich dem Projekt vertraulich ein Sicherheitsproblem melden?» Warte mit den Einzelheiten auf einen privaten Kanal.
3. Nenne dort die betroffene Fassung oder Revision, das erwartete Verhalten, die Auswirkung und möglichst kurze Schritte mit erfundenen Daten. Entferne persönliche Angaben, Zugangsdaten und eindeutige Kennungen. Teile auch privat keine echten Geheimnisse.

### Stand der Versionen

Sicherheitskorrekturen erscheinen nur für die jeweils neueste Fassung, derzeit alpe 1.1.0. Es gibt keine Zusage für Support oder Reaktionszeiten. Hinweise zum aktuellen Quellstand sind willkommen.

**rc.1 und VPN** · Bei der Anmeldung an GlobalProtect über den Browser konnten der Benutzername und ein Anmelde-Cookie im Journal landen. Auch geöffnete Linkadressen und Bluetooth-Kopplungscodes konnten dort stehen. rc.2 hat diese Ausgaben korrigiert. Falls du dich mit rc.1 an einem VPN angemeldet hast, trenne die Verbindung und lass offene Sitzungen beim Betreiber beenden. Die VPN-Korrektur wurde mit nachgestellten Daten geprüft.

**Profile und Protokolle aus rc.1 bis rc.3** · Die Korrekturen aus rc.4 sind in 1.1.0 enthalten. Sie ändern bestehende Netzwerkprofile und frühere Journaleinträge nicht.

- Hast du ein Firmen- oder Hochschul-WLAN über alpe eingerichtet, prüfte das Profil den Anmeldeserver nicht. Ein nachgemachtes Netz hätte deine Anmeldung entgegennehmen können. [Aktualisiere alpe](docs/installation.md#aktualisieren), starte es neu und wähle «Netzwerk vergessen». Erscheint das Netz noch als gespeichert, wähle «Netzwerk vergessen» nochmals. [Richte das Netz erst danach neu ein](docs/bekannte-grenzen.md#bedienung). Hast du das schon mit rc.4 getan, ist nichts weiter nötig. Heimnetze mit Passwort und in Plasma eingerichtete Profile sind von diesem Fehler nicht betroffen.
- Auf Rechnern ohne NetworkManager und ohne iwd konnte ein WLAN-Passwort ins Journal gelangen, wenn wpa_supplicant nicht antwortete. Prüfe frühere Einträge nur lokal und wechsle ein betroffenes Passwort.
- Beim Auswählen eines Klang-, Symbol- oder Zeigerthemas oder beim Speichern des Namens eines Tongeräts konnte ein fremder Name einen Befehl auslösen. Die [Änderungsliste](CHANGELOG.md#deutsch) beschreibt auch die Korrekturen an Fensterregeln und Bildern im Verlauf der Zwischenablage.
- Ohne `bubblewrap` starteten frühere Fassungen die Programme für Dateivorschauen ungeschützt. Es ist jetzt eine [Voraussetzung](docs/installation.md#voraussetzungen).

**Journal bis und mit rc.4** · Eigene Befehle fürs Abmelden, Ausschalten und Aktualisieren, Befehle hinter Tastenkürzeln, Werte von `alpe ipc call settings set` und die Umgebung neu gestarteter Programme konnten im Journal deines Kontos landen. Darin konnten Passwörter und Zugangsschlüssel stehen. Die betreffenden Ausgaben sind mit 1.1.0 korrigiert. Auch WLAN-Namen in den betroffenen Dienstmeldungen und ungültige Suchmuster in Mitteilungsregeln entfallen.

**Alte Einträge bleiben nach einem Update erhalten**, bis sie ablaufen oder gelöscht werden. Wechsle betroffene Zugangsdaten. Gib keine vollständigen Protokolle weiter. Prüfe Auszüge unter anderem auf Namen von Netzen, Geräten, Benutzern und Druckaufträgen.

**Drucker bis und mit rc.4** · «Alle Aufträge löschen» konnte bei Umlauten oder Prozentzeichen im Druckernamen auch andere Warteschlangen leeren. Vermeide diese Aktion vor dem Update. 1.1.0 beschränkt sie auf den gewählten Drucker und verweigert sie ohne Ziel. [Einschränkungen beim Pausieren](docs/bekannte-grenzen.md#bedienung) bleiben. Wenn du [zu rc.4 zurückkehrst](docs/rc4.md), gelten die dortigen Risiken erneut.

**Dateiauswahl bis und mit rc.4** · Ein präparierter Ordner konnte den Dienst aufhalten oder den Arbeitsspeicher füllen. Öffne dort vor dem Update keine Ordner aus unbekannter Quelle. 1.1.0 behebt diesen Fehler. Wähle Bilder und Hintergrundbilder auch nach dem Update nur aus Ordnern, denen du vertraust.

**Kalender, Hinweise, Vorschauen und Netzwerk** · 1.1.0 enthält auch hier Korrekturen für mehr Sicherheit. alpe öffnet aus Terminen nur Web- und E-Mail-Adressen und zeigt Namen in Hinweisen als reinen Text. Vorschauprogramme verwenden einen eigenen Zwischenspeicher für Medien. Änderst du bei einem Firmen-WLAN die Angaben zum Server, verbindet alpe erst, wenn sie gespeichert sind. Aus VPN-Profilen gibt der Dienst nur die angezeigten Angaben weiter. Verwende deshalb keine Vorabfassung mehr.

#### Zwischenablage und Bildschirmzeit

Frühere Fassungen konnten das Leeren bestätigen, obwohl Daten noch lesbar waren. Auch beim Öffnen einer schreibgeschützten Verlaufsdatei konnte eine zusätzliche Kopie entstehen. Leere den jeweiligen Verlauf nach dem Update erneut und beachte die Hinweise zu verbliebenen Dateien. Prüfe Rettungskopien vor dem Entfernen, falls du daraus noch etwas wiederherstellen musst. [Hinweise zum Datenschutz](PRIVACY.md#lokale-daten)

#### Plugins aus Sammlungen

**Entferne in rc.1 bis rc.4 keine Plugins mehr. alpe 1.1.0 behebt den Fehler.** In diesen Vorabfassungen konnte das Entfernen eines einzigen Plugins die ganze Sammlung löschen. Das galt für die Einstellungen, den Dienst und die Befehlszeile. Auch wenn alpe Erfolg meldete, konnten andere Plugins, eigene Änderungen und Notizen endgültig verloren gehen. Einstellungen und Daten ausserhalb der gelöschten Ordner blieben in den geprüften Fällen erhalten.

Das konnte dich nur betreffen, wenn es beim Entfernen im Plugin-Ordner den versteckten Ordner `.repos` gab. Er kann selbst ein Verweis sein. Auch einzelne verknüpfte Dateien und Verweise von ausserhalb des Plugin-Ordners konnten auf die gelöschte Sammlung zeigen. alpe 1.1 legt solche Sammlungen selbst nicht an.

**Sichere vor dem Update** den ganzen Plugin-Ordner samt versteckten Dateien und die zugehörige Liste. In der Regel sind das `~/.config/alpe/plugins` und `~/.config/alpe/plugins.lock.json`. Liegt die Sammlung anderswo, sichere auch die Dateien dort. Wer nur den Verweis kopiert, hat die Dateien noch nicht gesichert. Lass `.repos` und die Liste unverändert. Bewahre die Sicherung ausserhalb des Plugin-Ordners auf.

In 1.1.0 bleibt die Sammlung auch dann erhalten, wenn du ihr letztes Plugin entfernst. alpe entfernt nur den gewählten Verweis und die zugehörigen Einträge. Ist die Zuordnung unklar, etwa bei [zwei Kopien mit derselben Kennung](docs/bekannte-grenzen.md#plugins), bricht alpe ab. **Bei einem einzeln installierten Plugin löscht alpe weiterhin den Ordner samt Inhalt.**

Ein Update stellt gelöschte Dateien nicht wieder her. Prüfe deine Sicherungen, bevor du eine verlorene Sammlung neu anlegst.

## English

**Report possible security issues privately.** Keep technical details, logs, images and sample data out of public issues, discussions and pull requests.

1. Open the [repository security page](https://github.com/alpe-shell/alpe/security). If GitHub offers **Report a vulnerability**, use the private form.
2. If the button is unavailable, open a [new issue](https://github.com/alpe-shell/alpe/issues/new) asking only for a confidential reporting channel. A single question is enough. “How can I report a security issue to the project privately?” Wait for a private channel before disclosing details.
3. There, include the affected version or revision, the expected behaviour, the impact and minimal steps using synthetic data. Remove personal information, credentials and unique identifiers. Keep real secrets out of private reports too.

### Version status

Security fixes go into the latest release only, currently alpe 1.1.0. There is no support commitment and no guaranteed response time. Reports against the current source are welcome.

**VPN in rc.1** · Signing in to GlobalProtect through a browser could leave a username and login cookie in the journal. Opened links and Bluetooth pairing codes could also appear there. Those messages were fixed in rc.2. If you signed in to a VPN using rc.1, disconnect and have the operator end any open sessions. The VPN fix was tested with simulated data.

**Profiles and logs from rc.1 through rc.3** · The fixes in rc.4 are included in 1.1.0. Existing network profiles and past journal entries remain unchanged.

- Company or university Wi-Fi profiles created through alpe did not verify the authentication server. An imitation network could have received your credentials. [Update alpe](docs/installation.en.md#updating), restart it and forget the network. If the network still appears as saved, forget it again. Then [set it up again](docs/bekannte-grenzen.md#everyday-use). If you already did this in rc.4, no further action is needed. This issue did not affect home networks with passwords or profiles created in Plasma.
- On systems with neither NetworkManager nor iwd, a Wi-Fi password could end up in the journal if wpa_supplicant failed to respond. Review past entries locally and change any affected password.
- Choosing a sound, icon or cursor theme or saving the name of an audio device could run a command embedded in its name. The [changelog](CHANGELOG.md#english) also covers fixes to window rules and clipboard history images.
- Without `bubblewrap`, older releases launched file preview programs unconfined. It is now a [requirement](docs/installation.en.md#requirements).

**Journal entries up to and including rc.4** · Your account’s journal could contain custom logout, shutdown and update commands, commands assigned to shortcuts, values passed to `alpe ipc call settings set` and the environment of restarted programs. These could include passwords and access keys. Version 1.1.0 corrects the affected messages. It also omits Wi-Fi names from the affected service messages and no longer prints invalid patterns in notification rules.

**Earlier entries survive an update** until they expire or are deleted. Replace any affected credentials. Keep full logs private. Before sharing an excerpt, check it for network and device names, usernames and print job titles.

**Printing up to and including rc.4** · Clearing all jobs on a printer with an umlaut or percent sign in its name could also empty other queues. Avoid that action until you update. Version 1.1.0 limits it to the selected printer and refuses requests without a destination. [Pausing a job](docs/bekannte-grenzen.md#everyday-use) still has limitations. [Going back to rc.4](docs/rc4.md#english) reintroduces its risks.

**File picker up to and including rc.4** · A crafted folder could stall the service or fill up memory. Until you update, avoid opening folders from unknown sources there. Version 1.1.0 fixes this issue. Even after updating, choose images and wallpapers only from folders you trust.

**Calendar, tooltips, previews and networking** · Version 1.1.0 also includes security improvements here. alpe opens only web and email addresses from events and shows names in tooltips as plain text. Preview programs use a media cache of their own. When you change the server details of a company network, alpe connects only once they are saved. From VPN profiles, the service passes on only the details alpe displays. Please stop using the release candidates.

#### Clipboard and screen time

Earlier versions could report that history had been cleared while data was still readable. Opening a read-only history file could also create an extra copy. Clear the relevant history again after updating and check any warnings about remaining files. Before removing recovery copies, check whether you still need to restore anything from them. [Privacy information](PRIVACY.en.md#local-data)

#### Plugins from a collection

**Avoid removing plugins in rc.1 through rc.4. Version 1.1.0 fixes the problem.** In these release candidates, removing one plugin could delete the entire collection. This could happen through Settings, the service or the command line. Even if alpe reported success, you could permanently lose other plugins, your changes and your notes. In the cases tested, settings and data outside the deleted folders stayed intact.

This could only affect you if your plugins folder contained a hidden folder called `.repos` at the time of removal. That folder can itself be a symbolic link. Deleting the collection could also break links to individual files or links from outside the plugins folder. alpe 1.1 does not create these collections itself.

**Before updating, back up** the entire plugins folder, including hidden files, and its lockfile. The usual locations are `~/.config/alpe/plugins` and `~/.config/alpe/plugins.lock.json`. If the collection is stored elsewhere, back up the files there too. Copying just the link leaves those files behind. Leave `.repos` and the lockfile unchanged. Keep the backup outside the plugins folder.

Version 1.1.0 keeps the collection even after you remove its last plugin. alpe removes only the selected link and its associated entries. If it cannot tell which plugin to remove, for example because [two copies share an ID](docs/bekannte-grenzen.md#plugins-and-collections), it stops. **Removing a standalone plugin still deletes its folder and everything in it.**

Updating cannot recover deleted files. Check your backups before recreating a lost collection.
