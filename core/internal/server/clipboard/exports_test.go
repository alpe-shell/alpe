package clipboard

import (
	"bytes"
	"fmt"
	"os"
	"path/filepath"
	"testing"
	"time"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
	"golang.org/x/sys/unix"

	clipboardstore "github.com/alpe-shell/alpe/core/internal/clipboard"
	"github.com/alpe-shell/alpe/core/internal/verlauf"
)

func legacyImage(t *testing.T, m *Manager) string {
	t.Helper()
	pfad := filepath.Join(filepath.Dir(m.dbPath), fmt.Sprintf("%d.png", time.Now().UnixNano()))
	require.NoError(t, os.WriteFile(pfad, []byte("\x89PNG\r\n\x1a\nBisherige Bildkopie"), 0600))
	return pfad
}

func TestLegacyExportNeedsNameSignatureAndTime(t *testing.T) {
	const png = "\x89PNG\r\n\x1a\nKopie ohne Verlaufseintrag"
	for _, fall := range []struct {
		name, endung, daten string
		differenz           time.Duration
		entfernen           bool
	}{
		{"alte Kopie", ".png", png, 0, true},
		{"ältere Kopie 0644", ".png", png, 0, true},
		{"ältere Kopie 0640", ".png", png, 0, true},
		{"Zeit gerundet", ".png", png, -4 * time.Millisecond, true},
		{"gerade noch", ".png", png, 2 * time.Second, true},
		{"vorher", ".png", png, -4*time.Millisecond - 1, false},
		{"später", ".png", png, 2*time.Second + 1, false},
		{"bearbeitet", ".png", png, 30 * time.Second, false},
		{"kein Bild", ".png", "anderer Inhalt", 0, false},
		{"zu kurz", ".png", "\x89PNG\r\n", 0, false},
		{"anderer Typ", ".jpg", png, 0, false},
		{"andere Schreibweise", ".PNG", png, 0, false},
	} {
		t.Run(fall.name, func(t *testing.T) {
			m := testStore(t)
			jetzt := time.Now()
			pfad := filepath.Join(filepath.Dir(m.dbPath), fmt.Sprintf("%d%s", jetzt.UnixNano(), fall.endung))
			require.NoError(t, os.WriteFile(pfad, []byte(fall.daten), 0600))
			switch fall.name {
			case "ältere Kopie 0640":
				require.NoError(t, os.Chmod(pfad, 0640))
			case "ältere Kopie 0644":
				require.NoError(t, os.Chmod(pfad, 0644))
			}
			zeit := jetzt.Add(fall.differenz)
			require.NoError(t, os.Chtimes(pfad, zeit, zeit))
			err := m.ClearHistory()
			if fall.entfernen {
				require.NoError(t, err)
				require.NoFileExists(t, pfad)
			} else {
				require.ErrorIs(t, err, verlauf.Teilweise)
				daten, err := os.ReadFile(pfad)
				require.NoError(t, err)
				require.Equal(t, fall.daten, string(daten))
			}
		})
	}
}

func TestLegacyExportCreationTime(t *testing.T) {
	for _, fall := range []struct {
		abstand  time.Duration
		loeschen bool
	}{
		{-4*time.Millisecond - 1, false},
		{-4 * time.Millisecond, true},
		{20 * time.Millisecond, true},
		{1900 * time.Millisecond, true},
		{2 * time.Second, true},
		{2100 * time.Millisecond, false},
	} {
		t.Run(fall.abstand.String(), func(t *testing.T) {
			m := testStore(t)
			pfad := legacyImage(t, m)
			var x unix.Statx_t
			if unix.Statx(unix.AT_FDCWD, pfad, unix.AT_SYMLINK_NOFOLLOW, unix.STATX_BTIME, &x) != nil || x.Mask&unix.STATX_BTIME == 0 {
				t.Skip("Dateisystem ohne Erstellungszeit")
			}
			// Genau gemessener Abstand ohne Warten. Die Änderungszeit
			// passt auch beim Ersatz durch eine spätere Kopie zum Namen.
			start := time.Unix(x.Btime.Sec, int64(x.Btime.Nsec)).Add(-fall.abstand)
			neu := filepath.Join(filepath.Dir(pfad), fmt.Sprintf("%d.png", start.UnixNano()))
			require.NoError(t, os.Rename(pfad, neu))
			require.NoError(t, os.Chtimes(neu, start, start))
			antwort := clearResult(t, m)
			if fall.loeschen {
				require.Empty(t, antwort)
				require.NoFileExists(t, neu)
			} else {
				require.Equal(t, "history partially cleared: image copies in "+filepath.Dir(neu), antwort)
				require.FileExists(t, neu)
			}
		})
	}
}

func TestUnidentifiedPNGIsReportedBeforeOpeningOrRemoving(t *testing.T) {
	for _, fall := range []string{"0444", "0664", "0000", "zweiter Name", "führende Null", "angeheftet", "aktuell"} {
		t.Run(fall, func(t *testing.T) {
			m := testStore(t)
			dir := filepath.Dir(m.dbPath)
			pfad := legacyImage(t, m)
			soll, err := os.ReadFile(pfad)
			require.NoError(t, err)
			switch fall {
			case "0444":
				require.NoError(t, os.Chmod(pfad, 0444))
			case "0664":
				require.NoError(t, os.Chmod(pfad, 0664))
			case "0000":
				require.NoError(t, os.Chmod(pfad, 0))
			case "zweiter Name":
				require.NoError(t, os.Link(pfad, filepath.Join(dir, "mein Bild.png")))
			case "führende Null":
				neu := filepath.Join(dir, "0123456789012345678.png")
				require.NoError(t, os.Rename(pfad, neu))
				pfad = neu
			case "angeheftet", "aktuell":
				spaeter := time.Now().Add(time.Minute)
				require.NoError(t, os.Chtimes(pfad, spaeter, spaeter))
				if fall == "angeheftet" {
					require.NoError(t, m.storeEntry(Entry{Data: []byte(pfad), MimeType: "text/plain", Pinned: true}))
				} else {
					m.selection.current = exportNames{filepath.Base(pfad): true}
				}
			}
			require.Equal(t, "history partially cleared: image copies in "+dir, clearResult(t, m))
			require.NoError(t, os.Chmod(pfad, 0600))
			ist, err := os.ReadFile(pfad)
			require.NoError(t, err)
			require.Equal(t, soll, ist)
		})
	}
}

func TestUnrelatedFileAndSymlinkDoNotReportAnImageCopy(t *testing.T) {
	m := testStore(t)
	dir := filepath.Dir(m.dbPath)
	original := filepath.Join(dir, "Foto.png")
	require.NoError(t, os.WriteFile(original, []byte("Privat"), 0600))
	link := filepath.Join(dir, "1700000000000000000.png")
	require.NoError(t, os.Symlink(original, link))
	require.Empty(t, clearResult(t, m))
	ziel, err := os.Readlink(link)
	require.NoError(t, err)
	require.Equal(t, original, ziel)
	require.FileExists(t, original)
}

func TestDeleteExportsFromOldAndNewVersions(t *testing.T) {
	for _, fall := range []string{"alles", "einzeln", "mehrere", "Suche", "Anzahl"} {
		t.Run(fall, func(t *testing.T) {
			m := testStore(t)
			alt := legacyImage(t, m)
			e := Entry{Data: []byte("Waldlichtung"), IsImage: true, MimeType: "image/png", Timestamp: time.Unix(1700000000, 0)}
			require.NoError(t, m.storeEntry(e))
			neu := m.EntryToFile(&e)
			require.FileExists(t, neu)
			zweite := m.EntryToFile(&e)
			require.NotEqual(t, neu, zweite)
			require.NoError(t, os.Remove(zweite))
			switch fall {
			case "alles":
				require.NoError(t, m.ClearHistory())
				require.NoError(t, m.ClearHistory())
			case "einzeln":
				require.NoError(t, m.DeleteEntry(1))
			case "mehrere":
				n, err := m.DeleteEntries([]uint64{1, 1})
				require.NoError(t, err)
				require.Equal(t, 1, n)
			case "Suche":
				n, err := m.DeleteMatching(SearchParams{Type: "image"})
				require.NoError(t, err)
				require.Equal(t, 1, n)
			case "Anzahl":
				m.config.MaxHistory = 1
				storeTestEntry(t, m, "Löwenzahn")
				cleanupFinished(t, m)
			}
			assert.NoFileExists(t, alt)
			assert.NoFileExists(t, neu)
			if fall == "Anzahl" {
				require.NoError(t, m.ClearHistory())
			}
			daten, err := os.ReadFile(m.dbPath)
			require.NoError(t, err)
			assert.False(t, bytes.Contains(daten, e.Data))
		})
	}
}

func TestChangedCopyHasBecomeAPersonalFile(t *testing.T) {
	m := testStore(t)
	path := m.EntryToFile(&Entry{Data: []byte("Bild aus dem Verlauf"), IsImage: true, MimeType: "image/png"})
	require.FileExists(t, path)
	require.NoError(t, os.WriteFile(path, []byte("später bearbeitet und gespeichert"), 0600))
	zeit := time.Unix(1670000000, 0)
	require.NoError(t, os.Chtimes(path, zeit, zeit))
	require.ErrorIs(t, m.ClearHistory(), verlauf.Teilweise)
	content, err := os.ReadFile(path)
	require.NoError(t, err)
	assert.Equal(t, "später bearbeitet und gespeichert", string(content))
}

func TestRetainedPathsAndOtherFiles(t *testing.T) {
	m := testStore(t)
	verwaist := legacyImage(t, m)
	ordner := filepath.Dir(m.dbPath)
	original := filepath.Join(t.TempDir(), "Ursprung.png")
	require.NoError(t, os.WriteFile(original, []byte("Original"), 0600))
	link := filepath.Join(ordner, fmt.Sprintf("%d.png", time.Now().UnixNano()))
	require.NoError(t, os.Symlink(original, link))
	fremd := filepath.Join(ordner, "Urlaubsbild.png")
	require.NoError(t, os.WriteFile(fremd, []byte("eigenes Foto"), 0600))
	aehnlich := filepath.Join(ordner, "1234567890123456789.png")
	require.NoError(t, os.WriteFile(aehnlich, []byte("eigenes Foto"), 0600))
	kenntlich := filepath.Join(ordner, fmt.Sprintf("%d.txt", time.Now().UnixNano()))
	require.NoError(t, os.WriteFile(kenntlich, []byte("Text"), 0600))
	hart := legacyImage(t, m)
	require.NoError(t, os.Link(hart, filepath.Join(t.TempDir(), "weitere")))
	direkt, alternativ, alias, portal, pfad := legacyImage(t, m), legacyImage(t, m), legacyImage(t, m), legacyImage(t, m), legacyImage(t, m)
	verweis := filepath.Join(t.TempDir(), "mit Leerzeichen")
	require.NoError(t, os.Symlink(alias, verweis))
	uri := "file://localhost" + direkt + "\r\n" + encodeFileURI(verweis) + "\r\n" + "file:///run/user/1000/doc/ab123/" + filepath.Base(portal)
	e := Entry{Data: []byte(uri), MimeType: "text/uri-list", AltMimeType: "x-special/gnome-copied-files", AltData: []byte("copy\n" + encodeFileURI(alternativ)), Pinned: true}
	require.NoError(t, m.storeEntry(e))
	require.NoError(t, m.storeEntry(Entry{Data: []byte(pfad), MimeType: "text/plain;charset=utf-8", Pinned: true}))
	require.ErrorIs(t, m.ClearHistory(), verlauf.Teilweise)
	assert.NoFileExists(t, verwaist)
	for _, datei := range []string{direkt, alternativ, alias, portal, pfad, verweis, fremd, aehnlich, kenntlich, link, hart, original} {
		assert.FileExists(t, datei)
	}
	data, err := os.ReadFile(original)
	require.NoError(t, err)
	require.Equal(t, "Original", string(data))
	require.ErrorIs(t, m.DeleteEntry(1), verlauf.Teilweise)
	for _, datei := range []string{direkt, alternativ, alias, portal} {
		assert.NoFileExists(t, datei)
	}
	_, err = os.Readlink(verweis)
	require.NoError(t, err)
	assert.FileExists(t, pfad)
}

func TestProtectedAliasWithExportName(t *testing.T) {
	for _, fall := range []string{"aktuell", "angeheftet", "Pfad als Text", "externer Verweis", "Kette im Ordner"} {
		t.Run(fall, func(t *testing.T) {
			m := testStore(t)
			bild := legacyImage(t, m)
			dir := filepath.Dir(bild)
			link := filepath.Join(dir, "1700000000000000000.png")
			require.NoError(t, os.Symlink(filepath.Base(bild), link))
			angebot := link
			switch fall {
			case "externer Verweis":
				angebot = filepath.Join(t.TempDir(), "mein Foto")
				require.NoError(t, os.Symlink(link, angebot))
			case "Kette im Ordner":
				angebot = filepath.Join(dir, "1600000000000000000.png")
				require.NoError(t, os.Symlink(filepath.Base(link), angebot))
			}
			daten, art := []byte(encodeFileURI(angebot)+"\r\n"), "text/uri-list"
			if fall == "Pfad als Text" {
				daten, art = []byte(angebot), "text/plain"
			}
			if fall == "aktuell" {
				m.selectionReceived(m.selectionPending(), daten, art)
				cleanupFinished(t, m)
			} else {
				require.NoError(t, m.storeEntry(Entry{Data: daten, MimeType: art, Pinned: true}))
			}
			err := m.ClearHistory()
			if fall == "Kette im Ordner" {
				require.ErrorIs(t, err, verlauf.Teilweise)
			} else {
				require.NoError(t, err)
			}
			ist, err := os.ReadFile(angebot)
			require.NoError(t, err)
			require.Equal(t, "\x89PNG\r\n\x1a\nBisherige Bildkopie", string(ist))
			if fall == "aktuell" {
				m.observeSelection(nil, nil)
				cleanupFinished(t, m)
			} else {
				require.NoError(t, m.DeleteEntry(1))
			}
			require.NoFileExists(t, bild)
			ziel, err := os.Readlink(link)
			require.NoError(t, err)
			require.Equal(t, filepath.Base(bild), ziel)
		})
	}
}

func TestExportDoesNotWriteThroughCacheLink(t *testing.T) {
	root := t.TempDir()
	t.Setenv("XDG_CACHE_HOME", root)
	dir := filepath.Join(root, "alpe")
	require.NoError(t, os.Mkdir(dir, 0700))
	ziel := t.TempDir()
	require.NoError(t, os.Symlink(ziel, filepath.Join(dir, "clipboard")))
	m := newTestManagerWithDB(t)
	assert.Empty(t, m.EntryToFile(&Entry{IsImage: true, MimeType: "image/png", Data: []byte("Bild")}))
	_, err := clipboardstore.GetDBPath()
	assert.Error(t, err)
	files, err := os.ReadDir(ziel)
	require.NoError(t, err)
	assert.Empty(t, files)
}

func TestOnlyDocumentPortalMatchesBasename(t *testing.T) {
	t.Setenv("XDG_CACHE_HOME", t.TempDir())
	base := "1798572811010019981.png"
	for _, verzeichnis := range []string{"/run/user/1000/doc/12a", "/run/user/123/doc/by-app/Anwendung/ab12"} {
		names := make(exportNames)
		require.True(t, names.remember(verzeichnis+"/"+base))
		require.True(t, names[base])
	}
	for _, verzeichnis := range []string{"/run/user/1000/Bilder/doc/12a", "/run/user/1000/doc/12a/Bilder", "/run/user/1000/doc/..", "/run/user/andere/doc/12a", "/Bilder"} {
		names := make(exportNames)
		require.False(t, names.remember(verzeichnis+"/"+base), verzeichnis)
		require.Empty(t, names)
	}
}

func TestCacheLocationAndFileReferences(t *testing.T) {
	for _, name := range []string{".cache", "alpe", "ohne Verweis"} {
		t.Run(name, func(t *testing.T) {
			home := t.TempDir()
			t.Setenv("HOME", home)
			t.Setenv("XDG_CACHE_HOME", "")
			t.Setenv("XDG_CONFIG_HOME", home)
			cache := filepath.Join(home, ".cache")
			parent := filepath.Join(cache, "alpe")
			switch name {
			case ".cache":
				require.NoError(t, os.Symlink(t.TempDir(), cache))
			case "alpe":
				require.NoError(t, os.Mkdir(cache, 0700))
				require.NoError(t, os.Symlink(t.TempDir(), parent))
			}
			m, err := OpenStore()
			require.NoError(t, err)
			defer m.CloseStore()
			bild := []byte("Fingerhut")
			require.NoError(t, m.StoreData(bild, "image/png"))
			e, err := m.GetEntry(1)
			require.NoError(t, err)
			datei := m.EntryToFile(e)
			dir := filepath.Join(parent, "clipboard")
			require.Equal(t, dir, filepath.Dir(datei))
			require.Equal(t, filepath.Join(dir, "db"), m.dbPath)
			aktiv := legacyImage(t, m)
			aufgeloest, err := filepath.EvalSymlinks(aktiv)
			require.NoError(t, err)
			eigen := filepath.Join(t.TempDir(), filepath.Base(datei))
			require.NoError(t, os.WriteFile(eigen, []byte("eigenes Bild"), 0600))
			angebot := encodeFileURI(eigen) + "\r\n" + encodeFileURI(aufgeloest)
			m.selectionReceived(m.selectionPending(), []byte(angebot), "text/uri-list")
			cleanupFinished(t, m)
			require.NoError(t, m.ClearHistory())
			assert.FileExists(t, aktiv)
			assert.NoFileExists(t, datei)
			assert.FileExists(t, eigen)
			m.observeSelection(nil, nil)
			cleanupFinished(t, m)
			assert.NoFileExists(t, aktiv)
			neu := m.EntryToFile(e)
			require.Equal(t, dir, filepath.Dir(neu))
			m.selectionReceived(m.selectionPending(), []byte(encodeFileURI(neu)), "text/uri-list")
			cleanupFinished(t, m)
			require.NoError(t, m.ClearHistory())
			daten, err := os.ReadFile(neu)
			require.NoError(t, err)
			require.Equal(t, bild, daten)
		})
	}
}
