#!/usr/bin/env bash
# Alpe: Passt ein Versions-Tag zum Stand im Repository? Vor jedem Release (GitHub Actions) und lokal.
#
#   bash tools/release-pruefen.sh v1.1     prüft Tag gegen shell/Common/Brand.qml und den obersten
#                                         Eintrag in CHANGELOG.md, dass unter diesem Eintrag etwas steht und dass
#                                         die erste Überschrift «## » eine Nummer trägt (Plan 0.8 Nr. 160 (3))
#
# Das Skript prüft nur: Es liest Brand.qml und CHANGELOG.md, schreibt nichts, setzt keinen Tag und lädt nichts hoch
# (tests/test_release.py prüft das mit Fallen für git, gh, curl und wget und dem Stand des Testbaums sowie von HOME,
# TMPDIR und XDG_* vorher/nachher).
# Rückgabewert 0 alles passt, 1 eine Prüfung scheitert, 2 Aufruf ohne Tag.
# Plan G1 (0.8 Nr. 156 (10)): ein Tag mit leerem Abschnitt im CHANGELOG scheitert – als Inhalt zählt jede Zeile zwischen
# der obersten Überschrift «## …» und der nächsten, die weder leer ist noch in einem HTML-Kommentar steht (einzeilig
# «<!-- … -->» oder über mehrere Zeilen von einer Zeile, die mit «<!--» beginnt, bis zur Zeile mit «-->»).
# Der Job in .github/workflows/release.yml läuft erst nach dem Push des Tags – vor «git tag» das Skript lokal ausführen.
set -uo pipefail
ALPE_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/.." && pwd)"

tag="${1:-}"
[ -n "$tag" ] || { printf 'Aufruf: %s vX.Y\n' "$0" >&2; exit 2; }
want="${tag#v}"
case "$want" in
    [0-9]*.[0-9]*) ;;
    *) printf 'FEHLER: «%s» ist kein Versions-Tag (erwartet vX.Y oder vX.Y.Z)\n' "$tag"; exit 1 ;;
esac

brand="$(sed -n 's/.*property string version: "\([^"]*\)".*/\1/p' "$ALPE_DIR/shell/Common/Brand.qml" 2>/dev/null | head -1)"
changelog="$(sed -n 's/^## \([0-9][0-9.]*\).*/\1/p' "$ALPE_DIR/CHANGELOG.md" 2>/dev/null | head -1)"

fails=0
if [ "$brand" = "$want" ]; then printf 'ok    Brand.qml: %s\n' "$brand"
else printf 'FEHLER: Brand.qml hat Version «%s», der Tag sagt «%s»\n' "${brand:-?}" "$want"; fails=1; fi
if [ "$changelog" = "$want" ]; then printf 'ok    CHANGELOG.md: oberster Eintrag %s\n' "$changelog"
else printf 'FEHLER: oberster Eintrag in CHANGELOG.md ist «%s», der Tag sagt «%s»\n' "${changelog:-?}" "$want"; fails=1; fi
# Inhalt des obersten Abschnitts: Zeilen bis zur nächsten Überschrift «## », ohne leere und ohne HTML-Kommentare (auch
# über mehrere Zeilen: «kom» gilt von einer Zeile, die mit «<!--» beginnt und kein «-->» enthält, bis zur Zeile mit «-->»)
inhalt="$(awk '/^## / { n++; next }
               n != 1 { next }
               kom { if ($0 ~ /-->/) kom = 0; next }
               /^[[:space:]]*<!--/ && $0 !~ /-->/ { kom = 1; next }
               /^[[:space:]]*$/ || /^[[:space:]]*<!--.*-->[[:space:]]*$/ { next }
               { z++ }
               END { print z + 0 }' "$ALPE_DIR/CHANGELOG.md" 2>/dev/null)"
if [ "${inhalt:-0}" -gt 0 ]; then printf 'ok    CHANGELOG.md: unter dem obersten Eintrag stehen %s Zeilen\n' "$inhalt"
else printf 'FEHLER: unter dem obersten Eintrag in CHANGELOG.md («## %s») steht nichts – zuerst die Änderungen dieser Fassung eintragen\n' "${changelog:-?}"; fails=1; fi
# Plan 0.8 Nr. 160 (3), Frage P3 (c): Versionsvergleich, Inhalt und Release-Notizen (release.yml) gelten demselben
# Abschnitt – die erste Überschrift «## » muss darum eine Nummer tragen (sonst bestünde etwa «## Unveröffentlicht» mit Text
# über einer leeren «## 1.1»)
# K3-1 der Prüfung: eine leere Überschrift «## » zählt mit (awk oben und release.yml nehmen sie als ersten Abschnitt)
if grep -q '^## ' "$ALPE_DIR/CHANGELOG.md" 2>/dev/null; then
    erste="$(sed -n 's/^## //p' "$ALPE_DIR/CHANGELOG.md" 2>/dev/null | head -1)"
    case "$erste" in
        [0-9]*) ;;
        *) printf 'FEHLER: die erste Überschrift in CHANGELOG.md («## %s») trägt keine Nummer – sie muss die Fassung des Tags sein\n' "$erste"; fails=1 ;;
    esac
fi
exit "$fails"
