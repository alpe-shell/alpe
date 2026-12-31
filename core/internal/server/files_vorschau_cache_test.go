package server

import (
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

// Das eingesperrte Vorschauprogramm darf nur den eigenen GStreamer-Ordner von alpe beschreiben.
func TestVorschauprogrammSiehtNurEigenenGStreamerOrdner(t *testing.T) {
	u := vorschauOrdner(t)
	bwrap := filepath.Join(u.bin, "bwrap")
	require.NoError(t, os.WriteFile(bwrap, []byte("#!/bin/sh\nfor a in \"$@\"; do echo \"$a\"; done >> '"+u.spur+"'\nexit 1\n"), 0o755))
	u.programm(t, "ffmpegthumbnailer")
	vorschauDienst(t)
	cache := os.Getenv("XDG_CACHE_HOME")

	vorschauen(t, u.video(t, "film.mp4"))
	spur, err := os.ReadFile(u.spur)
	require.NoError(t, err)
	args := strings.Split(string(spur), "\n")
	eigen := filepath.Join(cache, "alpe", "vorschau", "gstreamer-1.0")
	assert.Contains(t, args, eigen)
	assert.NotContains(t, args, filepath.Join(cache, "gstreamer-1.0"))

	info, err := os.Lstat(eigen)
	require.NoError(t, err)
	assert.True(t, info.IsDir())
	assert.Equal(t, os.FileMode(0o700), info.Mode().Perm())
}

func TestVorschauenBleibenAmGemeinsamenOrt(t *testing.T) {
	u := vorschauOrdner(t)
	vorschauDienst(t)
	cache := os.Getenv("XDG_CACHE_HOME")

	antwort := vorschauen(t, u.bild(t, "bild.png"))
	require.NotEmpty(t, antwort.Results[0].Thumbnail)
	assert.FileExists(t, filepath.Join(cache, "thumbnails", "normal", filepath.Base(antwort.Results[0].Thumbnail)))
}

// Aufräumprogramme löschen ~/.cache/thumbnails auch, während der Dienst läuft.
func TestVorschauenNachDemAufraeumen(t *testing.T) {
	for name, abschottung := range map[string]bool{"mit bwrap": true, "ohne bwrap": false} {
		t.Run(name, func(t *testing.T) {
			u := vorschauOrdner(t)
			if abschottung {
				u.programm(t, "bwrap")
			}
			vorschauDienst(t)
			require.Equal(t, abschottung, filesOhneSandbox == nil)
			gemeinsam := filepath.Join(os.Getenv("XDG_CACHE_HOME"), "thumbnails")
			bild := u.bild(t, "bild.png")
			require.NotEmpty(t, vorschauen(t, bild).Results[0].Thumbnail)

			require.NoError(t, os.RemoveAll(gemeinsam))
			antwort := vorschauen(t, bild, u.bild(t, "neu.png"))
			for _, ergebnis := range antwort.Results {
				assert.FileExists(t, ergebnis.Thumbnail, ergebnis.Path)
				assert.FileExists(t, filepath.Join(gemeinsam, "normal", filepath.Base(ergebnis.Thumbnail)))
			}
		})
	}
}

func TestVorschauCache(t *testing.T) {
	cache := t.TempDir()
	eigen := vorschauCache(cache)
	assert.Equal(t, filepath.Join(cache, "alpe", "vorschau"), eigen)
	assert.Equal(t, eigen, vorschauCache(cache), "beim zweiten Start ist alles schon da")

	// Die Einrichtung stellt einen eigenen Ordner her.
	fremd := t.TempDir()
	require.NoError(t, os.MkdirAll(filepath.Join(fremd, "alpe", "vorschau"), 0o700))
	require.NoError(t, os.Mkdir(filepath.Join(fremd, "gstreamer-1.0"), 0o700))
	verweis := filepath.Join(fremd, "alpe", "vorschau", "gstreamer-1.0")
	require.NoError(t, os.Symlink("../../gstreamer-1.0", verweis))
	assert.Equal(t, filepath.Join(fremd, "alpe", "vorschau"), vorschauCache(fremd))
	info, err := os.Lstat(verweis)
	require.NoError(t, err)
	assert.True(t, info.IsDir(), "aus dem Verweis wird ein eigener Ordner")
	assert.DirExists(t, filepath.Join(fremd, "gstreamer-1.0"), "der gemeinsame bleibt")

	// Vorschauen, die nach dem Aufräumen des Caches hier statt am gemeinsamen Ort entstanden, bleiben
	belegt := t.TempDir()
	datei := filepath.Join(belegt, "alpe", "vorschau", "thumbnails", "eigene.png")
	require.NoError(t, os.MkdirAll(filepath.Dir(datei), 0o700))
	require.NoError(t, os.WriteFile(datei, nil, 0o600))
	assert.Equal(t, filepath.Join(belegt, "alpe", "vorschau"), vorschauCache(belegt))
	assert.FileExists(t, datei)

	// Liegt der Ordner von alpe auf einer anderen Platte, zeigen die Verweise trotzdem auf den gemeinsamen Ort
	platte, anderswo := t.TempDir(), t.TempDir()
	require.NoError(t, os.Symlink(anderswo, filepath.Join(platte, "alpe")))
	require.NoError(t, os.WriteFile(filepath.Join(vorschauCache(platte), "thumbnails", "neu.png"), nil, 0o600))
	assert.FileExists(t, filepath.Join(platte, "thumbnails", "neu.png"))

	// Wer Vorschauen mit einem Verweis auf /dev/null abschaltet, bekommt auch über alpe keine
	aus := t.TempDir()
	require.NoError(t, os.Symlink("/dev/null", filepath.Join(aus, "thumbnails")))
	eigen = vorschauCache(aus)
	assert.Equal(t, filepath.Join(aus, "alpe", "vorschau"), eigen)
	assert.Error(t, os.MkdirAll(filepath.Join(eigen, "thumbnails", "normal"), 0o700))
	assert.DirExists(t, filepath.Join(eigen, "gstreamer-1.0"))

	// Lässt sich nichts anlegen, bekommen die Vorschauprogramme gar keinen GStreamer-Ordner
	kaputt := t.TempDir()
	require.NoError(t, os.WriteFile(filepath.Join(kaputt, "alpe"), nil, 0o600))
	ohne := vorschauCache(kaputt)
	assert.NotEqual(t, kaputt, ohne)
	assert.NoFileExists(t, filepath.Join(ohne, "gstreamer-1.0"))
}
