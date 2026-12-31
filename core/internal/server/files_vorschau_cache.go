package server

import (
	"os"
	"path/filepath"

	"github.com/alpe-shell/alpe/core/internal/log"
)

// vorschauCache trennt den GStreamer-Ordner der Vorschauprogramme vom übrigen Cache.
// Die fertigen Vorschauen bleiben am gemeinsamen Ort. Unter «ohne» entfällt der GStreamer-Ordner.
func vorschauCache(cacheHome string) string {
	eigen := filepath.Join(cacheHome, "alpe", "vorschau")
	if err := vorschauCacheAnlegen(cacheHome, eigen); err != nil {
		log.Warnf("Eigener Cache für Vorschauen: %v", err)
		return filepath.Join(eigen, "ohne")
	}
	return eigen
}

func vorschauCacheAnlegen(cacheHome, eigen string) error {
	gst := filepath.Join(eigen, "gstreamer-1.0")
	// GStreamer erhält ein eigenes Verzeichnis.
	if err := verweisWeg(gst); err != nil {
		return err
	}
	if err := os.MkdirAll(gst, 0o700); err != nil {
		return err
	}
	// Über /dev/null abgeschaltete Vorschauen bleiben ausgeschaltet.
	if err := gemeinsameVorschauenAnlegen(cacheHome); err != nil {
		log.Warnf("Gemeinsamer Ordner für Vorschauen: %v", err)
	}
	for _, name := range []string{"thumbnails", "fontconfig"} {
		// Der ganze Pfad gilt auch bei einem ausgelagerten alpe-Ordner.
		link, ziel := filepath.Join(eigen, name), filepath.Join(cacheHome, name)
		if da, err := os.Readlink(link); err == nil && da == ziel {
			continue
		}
		if err := verweisWeg(link); err != nil {
			return err
		}
		// Ein nach dem Aufräumen neu angelegter Ordner behält seine Vorschauen.
		if info, err := os.Lstat(link); err == nil && info.IsDir() {
			continue
		}
		if err := os.Symlink(ziel, link); err != nil {
			return err
		}
	}
	return nil
}

// Nach dem Aufräumen stellt die nächste Anfrage den gemeinsamen Vorschauordner wieder her.
func gemeinsameVorschauenAnlegen(cacheHome string) error {
	return os.MkdirAll(filepath.Join(cacheHome, "thumbnails"), 0o700)
}

func verweisWeg(pfad string) error {
	info, err := os.Lstat(pfad)
	if err != nil || info.Mode()&os.ModeSymlink == 0 {
		return nil
	}
	return os.Remove(pfad)
}
