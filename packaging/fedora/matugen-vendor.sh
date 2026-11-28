#!/usr/bin/env bash
# Alpe: Crate-Archiv für packaging/fedora/matugen.spec (Source1; Entscheide P19 vom 28.11.2026 und P23)
#
#   bash packaging/fedora/matugen-vendor.sh QUELLARCHIV ZIELORDNER
#
# QUELLARCHIV ist das Archiv des Tags (Source0 der Spec, matugen-<Version>.tar.gz); seine Prüfsumme wird zuerst
# geprüft. Das Skript entpackt es in einen Temp-Ordner und holt mit «cargo vendor-filterer --versioned-dirs» die
# Crates aus Cargo.lock, gefiltert auf die Ziele x86_64-unknown-linux-gnu und aarch64-unknown-linux-gnu (P23: ohne die
# vorgebauten Windows-Bibliotheken der Crates winapi-*-windows-gnu und windows_*; braucht Netz, als einziger Schritt).
# cargo vendor-filterer kennt in 0.5.18 (Fedora 45) kein --locked; darum muss Cargo.lock danach bytegleich sein,
# sonst Abbruch. Dann packt das Skript den Ordner vendor/ reproduzierbar nach
# ZIELORDNER/matugen-<Version>-vendor.tar.gz: Namen sortiert, alle Zeiten gleich der Zeit von Cargo.lock im
# Quellarchiv, Besitzer 0/0 numerisch, Modi ohne Schreibrecht für Gruppe und andere, gzip ohne Name und Zeit.
# Am Ende stehen Grösse und sha256 – die sha256 gehört ins Makro vendor_sha256 der Spec.
#
# Gedacht für einen Chroot von Fedora (mock) mit cargo, cargo-vendor-filterer, tar, gzip; CARGO_HOME liegt im
# Temp-Ordner, nichts geht ins Home des Aufrufers. Ein bestehendes Archiv wird nicht überschrieben. Das Archiv kommt
# nicht ins Repository (packaging/fedora/LIESMICH.md).
set -euo pipefail
umask 022
export LC_ALL=C TZ=UTC

version=4.2.0
# Gleich %global quelle_sha256 in matugen.spec (tests/test_spec_matugen.py prüft das)
quelle_sha256=82044ab8ac3e793b2b94f8f75917b348b4038585133a77c07f5de59c88d65244

[ $# -eq 2 ] || { echo "Aufruf: $0 QUELLARCHIV ZIELORDNER" >&2; exit 2; }
quelle=$(readlink -f "$1")
ziel=$(readlink -f "$2")
archiv="$ziel/matugen-$version-vendor.tar.gz"
[ -d "$ziel" ] || { echo "Zielordner fehlt: $ziel" >&2; exit 2; }
[ ! -e "$archiv" ] || { echo "besteht schon, wird nicht überschrieben: $archiv" >&2; exit 2; }

echo "$quelle_sha256  $quelle" | sha256sum -c -

arbeit=$(mktemp -d)
trap 'rm -rf "$arbeit"' EXIT
tar -xzf "$quelle" -C "$arbeit"
baum="$arbeit/matugen-$version"
[ -f "$baum/Cargo.lock" ] || { echo "Cargo.lock fehlt im Quellarchiv" >&2; exit 1; }

# Nur Crates von crates.io: Git-Quellen bräuchten eine eigene Ersetzung in der Cargo-Konfiguration der Spec
if grep -q '^source = "git+' "$baum/Cargo.lock"; then
    echo "Cargo.lock enthält Git-Quellen – die Spec ersetzt nur crates-io" >&2
    exit 1
fi

command -v cargo-vendor-filterer > /dev/null || { echo "cargo-vendor-filterer fehlt (Paket cargo-vendor-filterer)" >&2; exit 1; }

export CARGO_HOME="$arbeit/cargo-home"
lock_vorher=$(sha256sum < "$baum/Cargo.lock")
(cd "$baum" && cargo vendor-filterer --versioned-dirs \
    --platform=x86_64-unknown-linux-gnu --platform=aarch64-unknown-linux-gnu vendor > "$arbeit/cargo-vendor-config.toml")
echo "Ausgabe von cargo vendor-filterer (die Spec schreibt die Ersetzung von crates-io selbst):"
cat "$arbeit/cargo-vendor-config.toml"
# Ersatz für --locked: Cargo.lock darf sich nicht geändert haben
[ "$(sha256sum < "$baum/Cargo.lock")" = "$lock_vorher" ] || { echo "Cargo.lock wurde verändert" >&2; exit 1; }
echo "Cargo.lock unverändert"

zeit=$(stat -c %Y "$baum/Cargo.lock")
anzahl=$(find "$baum/vendor" -mindepth 1 -maxdepth 1 -type d | wc -l)
echo "Crates unter vendor/: $anzahl; Zeit für alle Einträge: $zeit ($(date -u -d "@$zeit" '+%Y-%m-%d %H:%M:%S UTC'))"

(cd "$baum" && tar --format=gnu --sort=name --mtime="@$zeit" --owner=0 --group=0 --numeric-owner \
    --mode='u+rw,go-w,a+rX' -cf - vendor) | gzip -9 -n > "$archiv.teil"
mv "$archiv.teil" "$archiv"

echo "Archiv: $archiv"
echo "Grösse: $(stat -c %s "$archiv") Byte"
sha256sum "$archiv"
