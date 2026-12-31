package server

import (
	"context"
	"encoding/json"
	"image"
	"image/png"
	"os"
	"path/filepath"
	"testing"

	"github.com/alpe-shell/alpe/core/internal/files"
	"github.com/duxlabs-dev/dux-go/ipc"
	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

type vorschauUmgebung struct {
	home, system, bin, spur, dateien string
}

// Eigene Ordner für Programme und .thumbnailer. Jedes Vorschauprogramm hinterlässt eine Spur, wenn es läuft.
func vorschauOrdner(t *testing.T) vorschauUmgebung {
	t.Helper()
	root := t.TempDir()
	u := vorschauUmgebung{
		home: filepath.Join(root, "home"), system: filepath.Join(root, "system"),
		bin: filepath.Join(root, "bin"), spur: filepath.Join(root, "spur"), dateien: filepath.Join(root, "dateien"),
	}
	for _, dir := range []string{filepath.Join(u.home, "thumbnailers"), filepath.Join(u.system, "thumbnailers"), u.bin, u.dateien} {
		require.NoError(t, os.MkdirAll(dir, 0o755))
	}
	t.Setenv("XDG_DATA_HOME", u.home)
	t.Setenv("XDG_DATA_DIRS", u.system)
	t.Setenv("PATH", u.bin)
	return u
}

func (u vorschauUmgebung) programm(t *testing.T, name string) string {
	t.Helper()
	path := filepath.Join(u.bin, name)
	require.NoError(t, os.WriteFile(path, []byte("#!/bin/sh\necho \""+name+"\" >> '"+u.spur+"'\nexit 1\n"), 0o755))
	return path
}

func (u vorschauUmgebung) eintrag(t *testing.T, dataDir, name, programm, mime string) {
	t.Helper()
	text := "[Thumbnailer Entry]\nExec=" + programm + " %i %o %s\nMimeType=" + mime + ";\n"
	require.NoError(t, os.WriteFile(filepath.Join(dataDir, "thumbnailers", name+".thumbnailer"), []byte(text), 0o644))
}

func (u vorschauUmgebung) bild(t *testing.T, name string) string {
	t.Helper()
	path := filepath.Join(u.dateien, name)
	file, err := os.Create(path)
	require.NoError(t, err)
	require.NoError(t, png.Encode(file, image.NewNRGBA(image.Rect(0, 0, 300, 150))))
	require.NoError(t, file.Close())
	return path
}

func (u vorschauUmgebung) video(t *testing.T, name string) string {
	t.Helper()
	path := filepath.Join(u.dateien, name)
	require.NoError(t, os.WriteFile(path, []byte("kein echtes Video"), 0o644))
	return path
}

func vorschauDienst(t *testing.T) {
	t.Helper()
	service, ohne := filesService, filesOhneSandbox
	t.Setenv("XDG_CACHE_HOME", t.TempDir())
	InitializeFilesService()
	t.Cleanup(func() {
		filesService.Close()
		filesService, filesOhneSandbox = service, ohne
	})
}

type vorschauAntwort struct {
	Size       string             `json:"size"`
	Results    []vorschauErgebnis `json:"results"`
	Restricted *bool              `json:"restricted"`
}

func vorschauen(t *testing.T, paths ...string) vorschauAntwort {
	t.Helper()
	list := make([]any, len(paths))
	for i, path := range paths {
		list[i] = path
	}
	return vorschauMit(t, map[string]any{"paths": list, "size": "normal"})
}

func vorschauMit(t *testing.T, angaben map[string]any) vorschauAntwort {
	t.Helper()
	conn := &mockConn{}
	RouteRequest(context.Background(), ipc.NewConnWriter(conn), ipc.Request{ID: 1, Method: "files.thumbnail", Params: angaben})
	var response ipc.Response[vorschauAntwort]
	require.NoError(t, json.Unmarshal(conn.written, &response), string(conn.written))
	require.NotNil(t, response.Result, string(conn.written))
	return *response.Result
}

func TestVorschauOhneAbschottungStartetKeinFremdesProgramm(t *testing.T) {
	u := vorschauOrdner(t)
	u.programm(t, "ffmpegthumbnailer")
	u.programm(t, "pdftoppm")
	u.eintrag(t, u.system, "bild", u.programm(t, "bildprogramm"), "image/png;image/svg+xml")
	u.eintrag(t, u.system, "text", u.programm(t, "textprogramm"), "text/plain")
	vorschauDienst(t)
	require.NotNil(t, filesOhneSandbox)

	bild, video := u.bild(t, "bild.png"), u.video(t, "film.mp4")
	antwort := vorschauen(t, bild, video, u.video(t, "akte.pdf"), u.video(t, "notiz.txt"), filepath.Join(u.dateien, "fehlt.png"))

	assert.Equal(t, "normal", antwort.Size)
	require.Len(t, antwort.Results, 5)
	assert.Equal(t, bild, antwort.Results[0].Path)
	assert.FileExists(t, antwort.Results[0].Thumbnail, "ein Bild liest der Dienst selbst")
	for _, ergebnis := range antwort.Results[1:] {
		assert.True(t, ergebnis.Failed, ergebnis.Path)
		assert.Empty(t, ergebnis.Thumbnail)
	}
	require.NotNil(t, antwort.Restricted)
	assert.True(t, *antwort.Restricted)
	assert.NoFileExists(t, u.spur, "es lief ein fremdes Programm ohne Abschottung")

	nurBild := vorschauen(t, bild)
	assert.False(t, *nurBild.Restricted, "ohne abgelehnte Datei gibt es nichts zu melden")
	assert.Equal(t, antwort.Results[0].Thumbnail, nurBild.Results[0].Thumbnail)
}

// Dieselbe Frage lässt sich auf drei Arten stellen, und die Bibliothek versteht alle.
func TestVorschauOhneAbschottungInJederForm(t *testing.T) {
	u := vorschauOrdner(t)
	u.programm(t, "ffmpegthumbnailer")
	vorschauDienst(t)
	film, zweiter := u.video(t, "film.mp4"), u.video(t, "zweiter.mp4")

	for name, angaben := range map[string]map[string]any{
		"Liste":            {"paths": []any{film}},
		"path":             {"path": film},
		"Text":             {"paths": film},
		"Text mit Komma":   {"paths": film + "," + zweiter},
		"leere Liste":      {"paths": []any{}, "path": film},
		"Text geht vor":    {"paths": film, "path": zweiter},
		"Text mit watchId": {"paths": film, "watchId": "w1"},
	} {
		antwort := vorschauMit(t, angaben)
		require.NotEmpty(t, antwort.Results, name)
		assert.Equal(t, film, antwort.Results[0].Path, name)
		assert.True(t, antwort.Results[0].Failed, name)
		if assert.NotNil(t, antwort.Restricted, name) {
			assert.True(t, *antwort.Restricted, name)
		}
		assert.NoFileExists(t, u.spur, "%s: es lief ein fremdes Programm ohne Abschottung", name)
	}
}

func TestVorschauOhneAbschottungAuchKeinEigenesProgramm(t *testing.T) {
	u := vorschauOrdner(t)
	u.eintrag(t, u.home, "eigenes", u.programm(t, "eigenes"), "image/png")
	vorschauDienst(t)

	antwort := vorschauen(t, u.bild(t, "bild.png"))
	assert.True(t, antwort.Results[0].Failed)
	assert.True(t, *antwort.Restricted)
	assert.NoFileExists(t, u.spur)
}

func TestVorschauMitAbschottungGehtAnDieBibliothek(t *testing.T) {
	u := vorschauOrdner(t)
	u.programm(t, "bwrap")
	u.programm(t, "ffmpegthumbnailer")
	vorschauDienst(t)
	require.Nil(t, filesOhneSandbox)

	antwort := vorschauen(t, u.video(t, "film.mp4"))
	assert.True(t, antwort.Results[0].Failed)
	assert.Nil(t, antwort.Restricted)
	spur, err := os.ReadFile(u.spur)
	require.NoError(t, err)
	assert.Equal(t, "bwrap\n", string(spur), "das Vorschauprogramm darf nur über bwrap starten")
}

func TestVorschauOhneAbschottungKenntNurEigeneBilder(t *testing.T) {
	vorschauOrdner(t)
	thumbs := files.NewThumbs(t.TempDir())
	for _, mime := range eigeneBildarten {
		assert.True(t, thumbs.Supports(mime), "%s liest die Bibliothek nicht mehr selbst", mime)
	}
	assert.False(t, thumbs.Supports("video/mp4"), "die Probe braucht eine Umgebung ohne Vorschauprogramme")
}

func TestEigeneVorschauprogramme(t *testing.T) {
	dir := t.TempDir()
	assert.False(t, eigeneVorschauprogramme(filepath.Join(dir, "fehlt")))
	assert.False(t, eigeneVorschauprogramme(dir))
	require.NoError(t, os.WriteFile(filepath.Join(dir, "a.thumbnailer"), nil, 0o644))
	assert.True(t, eigeneVorschauprogramme(dir))
	assert.True(t, eigeneVorschauprogramme(filepath.Join(dir, "a.thumbnailer")), "nicht lesbar zählt als vorhanden")
}
