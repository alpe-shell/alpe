package clipboard

import (
	"bytes"
	"os"
	"path/filepath"
	"syscall"
	"testing"
	"time"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"

	clipboardstore "github.com/alpe-shell/alpe/core/internal/clipboard"
	"github.com/alpe-shell/alpe/core/internal/verlauf"
)

func cleanupFinished(t *testing.T, m *Manager) {
	t.Helper()
	require.Eventually(t, func() bool {
		m.selection.mu.Lock()
		defer m.selection.mu.Unlock()
		return !m.selection.cleaning
	}, 5*time.Second, time.Millisecond)
}

func TestActiveFileUntilReplaced(t *testing.T) {
	for _, fall := range []string{"alles", "einzeln", "Neustart"} {
		t.Run(fall, func(t *testing.T) {
			m := testStore(t)
			e := Entry{Data: []byte("Sonnenhut"), MimeType: "image/png", IsImage: true, Timestamp: time.Now()}
			require.NoError(t, m.storeEntry(e))
			alteKopie := legacyImage(t, m)
			aktuell := m.EntryToFile(&e)
			portal := "/run/user/1000/doc/4ced30/" + filepath.Base(aktuell)
			dateiliste := []byte(encodeFileURI(portal) + "\r\n")
			m.selectionReceived(m.selectionPending(), dateiliste, "text/uri-list")
			cleanupFinished(t, m)
			if fall == "einzeln" {
				require.NoError(t, m.DeleteEntry(1))
			} else {
				require.NoError(t, m.ClearHistory())
			}
			require.NoFileExists(t, alteKopie)
			require.Empty(t, m.GetHistory())
			daten, err := os.ReadFile(m.dbPath)
			require.NoError(t, err)
			require.False(t, bytes.Contains(daten, e.Data))
			if fall == "Neustart" {
				m.CloseStore()
				m, err = OpenStore()
				require.NoError(t, err)
				defer m.CloseStore()
				require.FileExists(t, aktuell)
				m.selectionReceived(m.selectionPending(), dateiliste, "text/uri-list")
				cleanupFinished(t, m)
				require.Empty(t, m.GetHistory())
			}
			data, err := os.ReadFile(aktuell)
			require.NoError(t, err)
			require.Equal(t, e.Data, data)
			m.observeSelection(nil, nil)
			cleanupFinished(t, m)
			assert.NoFileExists(t, aktuell)
			require.NoError(t, m.ClearHistory())
		})
	}
}

func TestNewSourceSurvivesPreviousSelectionEvent(t *testing.T) {
	m := testStore(t)
	for range 4 {
		datei, release := m.fileForCopy(&Entry{Data: []byte("Blüte"), MimeType: "image/png", IsImage: true})
		finish := m.reserveFiles(clipboardstore.FileOffers(datei, datei, nil))
		release()
		finish(true)
		// Beim Ablösen meldet der Compositor zunächst die leere Auswahl
		// der alten Quelle. Die neue liefert zu diesem Zeitpunkt schon.
		m.observeSelection(nil, nil)
		cleanupFinished(t, m)
		require.FileExists(t, datei)
		require.NoError(t, m.ClearHistory())
		require.FileExists(t, datei)
		m.releaseSourceFiles()
		cleanupFinished(t, m)
		require.NoFileExists(t, datei)
	}
}

func TestPendingOffersAndLateArrival(t *testing.T) {
	m := testStore(t)
	current := legacyImage(t, m)
	finish := m.reserveFiles(clipboardstore.FileOffers("/run/user/1000/doc/a/"+filepath.Base(current), current, nil))
	finish(true)
	cleanupFinished(t, m)
	old := m.selectionPending()
	now := m.selectionPending()
	m.selectionReceived(now, []byte(encodeFileURI(current)), "text/uri-list")
	m.selectionReceived(old, nil, "")
	cleanupFinished(t, m)
	require.FileExists(t, current)

	next, release := m.fileForCopy(&Entry{Data: []byte("andere Kopie"), MimeType: "image/png", IsImage: true})
	finish = m.reserveFiles(clipboardstore.FileOffers("/run/user/1000/doc/b/"+filepath.Base(next), next, nil))
	release()
	require.NoError(t, m.ClearHistory())
	require.FileExists(t, current)
	require.FileExists(t, next)
	finish(true)
	cleanupFinished(t, m)
	assert.NoFileExists(t, current)
	assert.FileExists(t, next)
	abgebrochen := legacyImage(t, m)
	finish = m.reserveFiles(clipboardstore.FileOffers(abgebrochen, abgebrochen, nil))
	finish(false)
	cleanupFinished(t, m)
	assert.NoFileExists(t, abgebrochen)
	assert.FileExists(t, next)
	m.releaseSourceFiles()
	m.selectionReceived(m.selectionPending(), []byte("neuer Text"), "text/plain")
	cleanupFinished(t, m)
	assert.NoFileExists(t, next)
}

func TestUnknownSelectionOrBusyFile(t *testing.T) {
	for _, fall := range []string{"unbekannt", "gesperrt", "beschädigte Zeile"} {
		t.Run(fall, func(t *testing.T) {
			m := testStore(t)
			storeTestEntry(t, m, "Schnittlauch")
			datei := legacyImage(t, m)
			var freigeben func()
			switch fall {
			case "unbekannt":
				generation := m.selectionPending()
				freigeben = func() { m.selectionReceived(generation, nil, "") }
			case "gesperrt":
				f, err := os.Open(datei)
				require.NoError(t, err)
				require.NoError(t, syscall.Flock(int(f.Fd()), syscall.LOCK_EX|syscall.LOCK_NB))
				freigeben = func() { require.NoError(t, f.Close()) }
			case "beschädigte Zeile":
				id := storeTestEntry(t, m, "Angeheftet")
				require.NoError(t, m.PinEntry(id))
				insertRecord(t, m, id, []byte("kurz"))
				freigeben = func() { require.NoError(t, m.DeleteEntry(id)) }
			}
			require.ErrorIs(t, m.ClearHistory(), verlauf.Teilweise)
			require.Nil(t, readRecord(t, m, 1))
			require.FileExists(t, datei)
			freigeben()
			cleanupFinished(t, m)
			require.NoError(t, m.ClearHistory())
			require.NoFileExists(t, datei)
		})
	}
}

func TestDisabledHistoryKeepsFilesWhenSelectionUnavailable(t *testing.T) {
	m := testStore(t)
	t.Setenv("WAYLAND_DISPLAY", filepath.Join(t.TempDir(), "ohne-Anzeige"))
	m.config.Disabled = true
	pfad := legacyImage(t, m)
	require.ErrorIs(t, m.ClearHistory(), verlauf.Teilweise)
	require.FileExists(t, pfad)
	require.NoError(t, os.Remove(pfad))
	require.NoError(t, m.ClearHistory())
}

func TestFailedDeletionKeepsEveryImage(t *testing.T) {
	m := testStore(t)
	id := storeTestEntry(t, m, "alte Datei")
	datei := legacyImage(t, m)
	require.NoError(t, os.Chmod(m.dbPath, 0400))
	require.ErrorIs(t, m.DeleteEntry(id), verlauf.Nichts)
	require.ErrorIs(t, m.ClearHistory(), verlauf.Nichts)
	require.FileExists(t, datei)
	require.Len(t, m.GetHistory(), 1)
}
