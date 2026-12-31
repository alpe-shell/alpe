// Package dateiart bestimmt den Dateityp, ohne aus einem Rohr oder einem Gerät zu lesen.
package dateiart

import (
	"mime"
	"os"
	"path/filepath"
	"strconv"
	"strings"

	"github.com/alpe-shell/alpe/core/internal/files"
	"golang.org/x/sys/unix"
)

// dux-go bestimmt den Typ auch in Hintergrundarbeiten einer Ordnerbeobachtung.
// Der Dienst für die Erkennung bekommt nur den festen Verweis auf die geprüfte
// Datei. So bleibt die Auswertung der ersten 512 Bytes bei dux-go.
type leser struct{ erkennung *files.Service }

func Neu(cacheHome string) files.MimeResolver {
	return leser{erkennung: files.NewService(nil, cacheHome, nil)}
}

// Dieselben Ergänzungen wie in core/internal/files/mime.go. Der Namensleser
// dort ist intern und darf hier noch nicht auf den Inhalt zugreifen.
var dateiendungen = map[string]string{
	"7z": "application/x-7z-compressed", "appimage": "application/x-executable",
	"avif": "image/avif", "conf": "text/plain", "desktop": "application/x-desktop",
	"go": "text/x-go", "heic": "image/heif", "jxl": "image/jxl", "log": "text/plain",
	"md": "text/markdown", "mkv": "video/x-matroska", "opus": "audio/opus",
	"qml": "text/x-qml", "rs": "text/rust", "sh": "application/x-shellscript",
	"toml": "application/toml", "ts": "text/x-typescript", "webp": "image/webp",
	"zst": "application/zstd",
}

func (leser) FromName(name string) string {
	endung := strings.ToLower(strings.TrimPrefix(filepath.Ext(name), "."))
	if art, ok := dateiendungen[endung]; ok || endung == "" {
		return art
	}
	art, _, _ := strings.Cut(mime.TypeByExtension("."+endung), ";")
	return strings.TrimSpace(art)
}

func (d leser) Sniff(pfad string) string {
	// O_PATH folgt Verweisen, öffnet aber weder Geräte noch ein Rohr zum Lesen.
	ziel, err := os.OpenFile(pfad, unix.O_PATH, 0)
	if err != nil {
		return ""
	}
	defer ziel.Close()
	return d.amZiel(ziel)
}

func (d leser) amZiel(ziel *os.File) string {
	info, err := ziel.Stat()
	if err != nil || !info.Mode().IsRegular() {
		return ""
	}
	// Ab hier den Namen nicht mehr auflösen. Auch nach einem Austausch oder
	// Löschen führt dieser Verweis auf genau den geprüften Inode.
	e, err := d.erkennung.Stat("/proc/self/fd/" + strconv.FormatUint(uint64(ziel.Fd()), 10))
	if err != nil {
		return ""
	}
	return e.Mime
}
