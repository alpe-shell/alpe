# Fedora und Fedora Asahi Remix: Pakete im COPR `alpe-shell/alpe`

Alpe wird unter Fedora als RPM aus einem eigenen COPR verteilt (Plan 6.3). Nutzer binden nur dieses eine COPR ein:

```
sudo dnf copr enable alpe-shell/alpe
sudo dnf install alpe-shell
```

Alpe hängt von keinem fremden COPR ab. Was Fedora nicht oder zu alt liefert, baut das eigene COPR mit.

## Dateien

| Datei | Paket | Stand |
|---|---|---|
| `alpe-shell.spec` | `alpe-shell` (Dienst, Oberfläche, Werkzeuge, Design, KDE-Sperre, Benutzer-Unit) | vorhanden, in mock ohne Netz gebaut (`fedora-45-aarch64`), zuletzt aus dem Stand nach F1 (Nachtlauf vom 07.12.2026; `%check` 11 s); die zwei damals fehlenden Lizenztexte legt `make install` seit dem 08.12.2026 ab (siehe «Lizenzen»; der Neubau damit steht aus) |
| `kora-icon-theme.spec` | `kora-icon-theme` (Symbolthema des ausgelieferten Designs) | vorhanden, in mock gebaut |
| `quickshell.spec` | `quickshell` 0.3.2 (Fedora 45 liefert 0.2.1; alpe-shell verlangt ≥ 0.3.2), abgeleitet von der Fedora-Spec aus dist-git `rpms/quickshell`, Zweig `f45` | vorhanden, in mock gebaut |
| `matugen.spec` | `matugen` 4.2.0 (Fedora 45 liefert nur 3.1.0 – Binärpaket `matugen` aus dem Quellpaket `rust-matugen` –; das ausgelieferte Design braucht `--prefer`, das es ab 4.1 gibt) | vorhanden, in mock ohne Netz gebaut; braucht das Crate-Archiv als `Source1` (siehe unten) |
| `matugen-vendor.sh` | – (erzeugt das Crate-Archiv von matugen) | vorhanden |
| `<Paket>.rpmlintrc` | – (begründete Ausnahmen für rpmlint, je Paket eine: `alpe-shell`, `kora-icon-theme`, `quickshell`, `matugen`) | vorhanden |

`rpmlint` immer mit `-r` und der rpmlintrc des Pakets, etwa
`rpmlint -r packaging/fedora/matugen.rpmlintrc packaging/fedora/matugen.spec <SRPM> <RPM>` (liegt mehr als eine
`*.rpmlintrc` im Ordner, lädt rpmlint ohne `-r` keine; die Ausnahmen eines Pakets gelten nicht für ein anderes).
Erwartet beim gemeinsamen Lauf auf Spec, SRPM und RPM: 0 Fehler; als Warnung bleibt nur `no-manual-page-for-binary`.
Wird die Spec allein geprüft, meldet rpmlint `E: unused-rpmlintrc-filter` für Filter, die nur das RPM betreffen.

## Quellarchiv von alpe-shell

Name und Ordner des Archivs stehen in `alpe-shell.spec` an genau einer Stelle (`%global quelle`). Das Archiv ist das
von `make dist` (Go-Module vendort); gebaut wird ohne Netz (`GOFLAGS=-mod=vendor`, `GOPROXY=off`).

## Crate-Archiv von matugen

`matugen.spec` baut ohne Netz: `Source0` ist das Archiv des Tags, `Source1` (`matugen-<Version>-vendor.tar.gz`) der
Ordner `vendor/` mit den Crates aus `Cargo.lock`, gefiltert auf die Ziele `x86_64-unknown-linux-gnu` und
`aarch64-unknown-linux-gnu` (Entscheid P23). Beide prüft `%prep` gegen ihre sha256 (`quelle_sha256`,
`vendor_sha256` in der Spec). Das Crate-Archiv liegt nicht im Repository; es wird mit `matugen-vendor.sh` erzeugt und
mit dem SRPM hochgeladen. So entsteht es im mock-Chroot von Fedora 45; der Chroot selbst hat nur im Schritt mit
`--enable-network` Netz (`--init` und `--install` laden Pakete wie bei jedem Bau). Die Befehle laufen in der Wurzel
des Repositorys; `spectool` (Paket `rpmdevtools`) lädt `Source0` dorthin (`*.tar.gz` ist in `.gitignore`):

```
spectool -g packaging/fedora/matugen.spec
sha256sum matugen-4.2.0.tar.gz
mock -r fedora-45-aarch64 --init
mock -r fedora-45-aarch64 --install cargo cargo-vendor-filterer rust tar gzip findutils coreutils
mock -r fedora-45-aarch64 --copyin packaging/fedora/matugen-vendor.sh matugen-4.2.0.tar.gz /builddir/
mock -r fedora-45-aarch64 --unpriv --chroot "mkdir -p /builddir/aus"
mock -r fedora-45-aarch64 --enable-network --unpriv --chroot "bash /builddir/matugen-vendor.sh /builddir/matugen-4.2.0.tar.gz /builddir/aus"
mock -r fedora-45-aarch64 --copyout /builddir/aus/matugen-4.2.0-vendor.tar.gz .
sha256sum matugen-4.2.0-vendor.tar.gz
```

Beide Prüfsummen mit `quelle_sha256` und `vendor_sha256` in `matugen.spec` vergleichen (das Skript prüft die Quelle
zusätzlich selbst).

Das Skript prüft die Quelle, holt die Crates mit `cargo vendor-filterer --versioned-dirs
--platform=x86_64-unknown-linux-gnu --platform=aarch64-unknown-linux-gnu` und packt reproduzierbar (Namen sortiert,
Zeit von `Cargo.lock`, Besitzer 0/0, `gzip -n`); am Ende stehen Grösse und sha256. `cargo vendor-filterer` ersetzt
Crates, die für keines der zwei Ziele gebraucht werden, durch leere Stubs (nur `Cargo.toml`, leeres `src/lib.rs`,
`.cargo-checksum.json`), damit `cargo build --locked --offline` alle Einträge von `Cargo.lock` findet. Es kennt in
0.5.18 (Fedora 45) kein `--locked`; das Skript bricht darum ab, wenn sich `Cargo.lock` dabei ändert. Im Nachtlauf
vom 30.11.2026 mit cargo 1.100.0, cargo-vendor-filterer 0.5.18, tar 1.35 und gzip 1.14 aus Fedora 45 zweimal
erzeugt, bytegleich: **21 099 202 Byte**, sha256
`7ff1e94782b4f052ba3e35a1ca69a06ea18ed3c890fa3535b760f230b40e6180` (= `vendor_sha256`); 381 Crates, davon 137 als Stub.
Mit einer anderen Fassung von cargo oder cargo-vendor-filterer kann die Summe abweichen; dann das neue Archiv nehmen
und `vendor_sha256` nachführen. Bei einer neuen Fassung von matugen: `version` und `quelle_sha256` im Skript und in
der Spec gemeinsam ändern, das Archiv neu erzeugen, Lizenzfeld neu ermitteln (der Lizenzabgleich in `%check` bricht
sonst den Bau).

Vorgebaute Dateien: Das ungefilterte Archiv (`cargo vendor`) enthielt 2838 Dateien `.lib/.a/.dll/.so/.exe/.o`
(206 MB unkomprimiert, fast alle Windows-Bibliotheken aus `winapi-*-windows-gnu` und `windows_*`). Im gefilterten
Archiv bleibt eine: `vendor/psm-0.1.25/src/arch/wasm32.o` (389 Byte), die `build.rs` von `psm` nur für das Ziel
`wasm32` nimmt; für die zwei Linux-Ziele wird sie weder benutzt noch gelinkt. Fedoras Packaging Guidelines verlangen,
vorgebaute Programme und Bibliotheken in `%prep` vor dem Bau zu entfernen («Remove all pre-built program binaries and
program libraries in %prep»); für ein COPR ist das nicht bindend. Ein Löschen in `%prep` bräche die Prüfsummen in
`.cargo-checksum.json`; ob die Datei bleibt, ist offen.

## Baureihenfolge im COPR

1. `quickshell`, `kora-icon-theme` und `matugen` – voneinander unabhängig, in beliebiger Reihenfolge
2. `alpe-shell` – erst, wenn alle drei in beiden Chroots erfolgreich gebaut sind

`alpe-shell` verlangt die drei mit `Requires`; in einem COPR ohne sie lässt es sich bauen, aber nicht installieren.
COPR kann die Reihenfolge der Bauten festlegen («Build batches»: `copr build … --after-build-id <Nr.>` bzw.
`--with-build-id <Nr.>`, auch im Web-Formular des Baus), wartet dabei aber nur, bis der vorige Bau **beendet** ist –
auch ein gescheiterter gilt als beendet. Ob die drei erfolgreich waren, vor dem Bau von `alpe-shell` selbst
nachsehen.

**Pflicht: `quickshell` nach jeder Aktualisierung von Qt in Fedora neu bauen** (Entscheid P15). Quickshell nutzt
private Schnittstellen von Qt (`BUILD.md` des Ursprungs: «MUST be rebuilt against each Qt release»); das RPM verlangt
die Minor-Fassung von Qt, gegen die es gebaut ist (`libQt6*.so.6(Qt_6.<Minor>_PRIVATE_API)`); bei einer neuen
Patch-Fassung greift diese Abhängigkeit nicht (gefolgert). Darum nach jeder neuen Fassung von `qt6-qtbase` oder
`qt6-qtdeclarative` (private Schnittstellen von QtQuick, `cmake(Qt6QuickPrivate)`) in Fedora 45 das Release von
`quickshell` erhöhen, das SRPM neu bauen und hochladen.

**Pflicht: vor jedem Hochladen das Release fremder Pakete gleichen Namens prüfen** (Entscheid P18). dnf wählt bei
gleicher Priorität die höhere EVR; bei gleicher Fassung samt Release entschiede nicht das eigene COPR. Das eigene
Release muss darum **strikt über** dem höchsten bekannten fremden liegen. Gemessen am 28.11.2026 in einem fremden COPR:
`quickshell-0.3.2-4.fc45` und `matugen-4.2.0-1.fc45`; die eigenen Releases sind 5 und 2. Prüfen etwa mit
`dnf repoquery --qf '%{name}-%{epoch}:%{version}-%{release} %{repoid}\n' quickshell matugen` auf einem Rechner mit
den betreffenden Quellen (dazu die Paketsuche der COPR-Weboberfläche nach `quickshell` und `matugen`), Vergleich mit
`rpmdev-vercmp` (Paket `rpmdevtools`). Liegt ein fremdes Release gleich hoch oder höher, das eigene Release vor dem
Hochladen erhöhen.

## Chroots

- `fedora-45-aarch64` (MacBook mit Fedora Asahi Remix 45: 16-KB-Seiten; jemalloc aus Fedora ist für Seiten bis 64 KiB
  gebaut, Quickshell braucht dafür keinen eigenen Schalter)
- `fedora-45-x86_64`

Die jeweils nächste Fassung kommt dazu, sobald Fedora Asahi Remix folgt.

## Im COPR von Hand einzustellen

- Projekt `alpe` unter dem Konto `alpe-shell` anlegen, Chroots wie oben.
- **Keine Priorität setzen** und keine Abhängigkeit auf ein anderes COPR eintragen (Plan 0.8 Nr. 99). Pakete gleichen
  Namens aus fremden COPRs mit höherer Fassung bleiben bei gleicher Priorität installiert; das ist hingenommen.
- **Netz im Builder: aus**, in den Projekteinstellungen und je Bau («Enable internet access during builds» nicht
  ankreuzen). Kein Paket braucht Netz im Bau: `alpe-shell` baut aus dem Archiv von `make dist`, `matugen` aus dem
  Crate-Archiv, `quickshell` und `kora-icon-theme` aus ihren Quellarchiven.
- **SRPM von Hand hochladen** (bis G1): SRPM lokal bauen (`rpmbuild -bs` mit den Quellen nach `Source0`, bei `matugen`
  dazu `Source1`), dann im Projekt «New Build» → «Upload» und die `.src.rpm` wählen (oder
  `copr build alpe-shell/alpe <Datei>.src.rpm`). Je Paket ein Bau, Chroots wie oben. Das SRPM immer aus dem Stand
  bauen, der hochgeladen werden soll (ein SRPM aus einem früheren Probebau enthält dessen Spec).
- Beschreibung und Installationshinweis des Projekts: die zwei Befehle oben, dazu die Lizenzen der Pakete (COPR-Doku,
  «What I can build in Copr?»: «It would be nice if you stated the license of your packages in the Description or
  Install instructions»).

## Lizenzen

COPR nimmt nur Material unter Lizenzen aus Fedoras Liste (COPR-Doku, «What I can build in Copr?», Punkt b). Erfüllt
seit dem Nachtlauf vom 03.12.2026, 2.3 (Fedora erlaubt CC-BY-SA-4.0 nur für Inhalte und Doku, nicht für Code): Logo
und Symbol von Alpe stehen unter CC-BY-SA-4.0, ihr Code (`LogoShape.js`, `erzeugen.py`) unter MIT wie der übrige Code
(das Lizenzfeld von `alpe-shell.spec` nennt nur Kennungen aus Fedoras Liste), und unter `shell/assets/` liegt kein
Hyprland-Zeichen mehr (neutrales Symbol, Plan 0.8 Nr. 143). Seit das Snapcraft-Zeichen entfernt ist (Nachtlauf vom
03.12.2026, 2.1), steht `CC-BY-SA-3.0` nicht mehr im Feld (Nachtlauf vom 04.12.2026, 1.1). `matugen` legt die
Lizenz jedes gelinkten Crates in `LICENSE.dependencies` ab; `%check` bricht den Bau, wenn das Lizenzfeld nicht mehr
zu den Crates passt.

Die Lizenztexte von zwei Teilen des Dienstes, auf die `NOTICE` «im Ordner» verweist – `core/internal/highlight/COPYING`
(MIT) und `core/pkg/ipp/LICENSE` (Apache-2.0) –, legt `make install` seit dem Nachtlauf vom 08.12.2026 (1.2) mit ihrem
Pfad im Quellbaum unter `licenses/alpe-shell/core/…` ab (Befund vom Nachtlauf am Mac, 07.12.2026); die Spec führt sie mit
`%license %{lizenzdir}/core/`. `tests/test_makefile.py` sucht jede Datei, auf die `NOTICE` «im Ordner» verweist, in der
Dateiliste von `make install`.

Das Paket aktiviert und startet keine Unit; eingeschaltet wird Alpe pro Benutzer mit `alpe systemd enable` (Hyprland)
bzw. `alpe kde ein` (KDE). `alpe einrichten` richtet ein, schaltet die Sitzung aber nie um (Plan 0.8 Nr. 151 (1)); es
zeigt den Zustand und nennt den Befehl.
