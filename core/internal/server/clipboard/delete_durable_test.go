package clipboard

import (
	"bytes"
	"fmt"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

func TestDeletingRewritesOnlyWhatRemains(t *testing.T) {
	for _, fall := range []string{"einzeln", "angeheftet", "mehrere", "Suche", "Alter", "Anzahl", "lösen", "bearbeiten"} {
		t.Run(fall, func(t *testing.T) {
			m := testStore(t)
			const marke = "Seeanemone"
			const wert = "Blaustern"
			alt := time.Now().Add(-72 * time.Hour)
			p := strings.Repeat("Storchschnabel", 50)
			ziel := Entry{Timestamp: alt, MimeType: "text/plain", Data: []byte(p + marke)}
			ziel.Size = len(ziel.Data)
			ziel.Preview = p[:60]
			if fall == "angeheftet" || fall == "lösen" {
				ziel.Pinned = true
			}
			if fall == "lösen" {
				ziel.Data = []byte("Doppel")
				ziel.AltData = []byte(marke)
				ziel.AltMimeType = "text/html"
			}
			require.NoError(t, m.storeEntry(ziel))
			bleibt := storeTestEntry(t, m, wert)
			require.NoError(t, m.PinEntry(bleibt))
			pin := readRecord(t, m, bleibt)
			vorher, err := os.ReadFile(m.dbPath)
			require.NoError(t, err)
			require.True(t, bytes.Contains(vorher, []byte(marke)))
			info, err := os.Stat(m.dbPath)
			require.NoError(t, err)
			switch fall {
			case "einzeln", "angeheftet":
				require.NoError(t, m.DeleteEntry(1))
			case "mehrere":
				n, err := m.DeleteEntries([]uint64{1, 1, bleibt, 12345})
				require.NoError(t, err)
				require.Equal(t, 1, n)
			case "Suche":
				n, err := m.DeleteMatching(SearchParams{Query: strings.ToLower(marke)})
				require.NoError(t, err)
				require.Equal(t, 1, n)
			case "Alter":
				require.NoError(t, m.clearOldEntries(1))
			case "Anzahl":
				m.config.MaxHistory = 1
				storeTestEntry(t, m, "neu")
			case "lösen":
				id := storeTestEntry(t, m, "Doppel")
				require.NoError(t, m.UnpinEntry(1))
				require.NotNil(t, readRecord(t, m, id))
			case "bearbeiten":
				require.NoError(t, m.EditEntry(1, "neuer Text"))
			}
			automatisch := fall == "Anzahl" || fall == "lösen" || fall == "bearbeiten"
			neuInfo, err := os.Stat(m.dbPath)
			require.NoError(t, err)
			assert.Equal(t, automatisch, os.SameFile(info, neuInfo))
			erwartet := m.GetHistory()
			m.CloseStore()
			neu, err := OpenStore()
			require.NoError(t, err)
			defer neu.CloseStore()
			assert.Equal(t, erwartet, neu.GetHistory())
			assert.Nil(t, readRecord(t, neu, 1))
			assert.Equal(t, pin, readRecord(t, neu, bleibt))
			if automatisch {
				// Beim nächsten ausdrücklichen Löschen verschwinden auch
				// freie Bereiche aus gewöhnlichen Schreibvorgängen.
				require.NoError(t, neu.ClearHistory())
				assert.Equal(t, pin, readRecord(t, neu, bleibt))
			}
			nachher, err := os.ReadFile(neu.dbPath)
			require.NoError(t, err)
			assert.False(t, bytes.Contains(nachher, []byte(marke)), "verworfenes Feld noch als freie Bytes vorhanden")
		})
	}
}

func TestDeleteDeniedKeepsIndexAndBytes(t *testing.T) {
	for _, fall := range []string{"einzeln", "mehrere", "Suche", "Anzahl"} {
		t.Run(fall, func(t *testing.T) {
			m := testStore(t)
			ziel := storeTestEntry(t, m, "Ziel")
			vorher := m.GetHistory()
			roh, err := os.ReadFile(m.dbPath)
			require.NoError(t, err)
			dir := filepath.Dir(m.dbPath)
			require.NoError(t, os.Chmod(dir, 0500))
			defer os.Chmod(dir, 0700)
			switch fall {
			case "einzeln":
				err = m.DeleteEntry(ziel)
			case "mehrere":
				_, err = m.DeleteEntries([]uint64{ziel})
			case "Suche":
				_, err = m.DeleteMatching(SearchParams{Query: "Ziel"})
			case "Anzahl":
				// Die Datei selbst ist beschreibbar. Gewöhnliches Kürzen
				// benötigt keine neue Datei im Ordner.
				m.config.MaxHistory = 1
				require.NoError(t, m.StoreData([]byte("Nachfolger"), "text/plain"))
				require.Nil(t, readRecord(t, m, ziel))
				require.Len(t, m.GetHistory(), 1)
				return
			}
			assert.EqualError(t, err, "history not cleared")
			assert.Equal(t, vorher, m.GetHistory())
			nachher, err := os.ReadFile(m.dbPath)
			require.NoError(t, err)
			assert.True(t, bytes.Equal(roh, nachher))
			require.NoError(t, os.Chmod(dir, 0700))
			require.NoError(t, m.DeleteEntry(ziel))
			assert.Empty(t, m.GetHistory())
		})
	}
}

func TestCopyWithFullHistoryKeepsDatabase(t *testing.T) {
	m := testStore(t)
	m.config.MaxHistory = 100
	for i := range 100 {
		require.NoError(t, m.StoreData([]byte(fmt.Sprintf("Bild %d", i)), "image/png"))
	}
	vorher, err := os.Stat(m.dbPath)
	require.NoError(t, err)
	require.NoError(t, m.StoreData([]byte("Bild 100"), "image/png"))
	require.Nil(t, readRecord(t, m, 1))
	require.Len(t, m.GetHistory(), 100)
	require.NoError(t, m.StoreData([]byte("Bild 45"), "image/png"))
	require.Len(t, m.GetHistory(), 100)
	require.NoError(t, m.TouchEntry(2))
	require.NoError(t, m.PinEntry(2))
	e, err := m.GetEntry(2)
	require.NoError(t, err)
	require.NoError(t, m.CreateHistoryEntryFromPinned(e))
	require.NoError(t, m.UnpinEntry(2))
	require.NoError(t, m.clearOldEntries(1))
	jetzt, err := os.Stat(m.dbPath)
	require.NoError(t, err)
	require.True(t, os.SameFile(vorher, jetzt))
	require.NoError(t, m.DeleteEntry(3))
	danach, err := os.Stat(m.dbPath)
	require.NoError(t, err)
	require.False(t, os.SameFile(vorher, danach))
	daten, err := os.ReadFile(m.dbPath)
	require.NoError(t, err)
	require.False(t, bytes.Contains(daten, []byte("Bild 0")))
}

func TestDeleteMatchingSpansDatabasePages(t *testing.T) {
	m := testStore(t)
	m.config.MaxHistory = -1
	var eintraege []ImportEntry
	for i := range 600 {
		name := "behalten"
		if i%3 != 0 {
			name = "entfernen"
		}
		eintraege = append(eintraege, ImportEntry{Data: []byte(strings.Repeat(fmt.Sprintf("%s-%04d-", name, i), 300))})
	}
	n, err := m.Import(eintraege)
	require.NoError(t, err)
	require.Equal(t, 600, n)
	n, err = m.DeleteMatching(SearchParams{Query: "entfernen"})
	require.NoError(t, err)
	require.Equal(t, 400, n)
	m.CloseStore()
	neu, err := OpenStore()
	require.NoError(t, err)
	defer neu.CloseStore()
	require.Len(t, neu.GetHistory(), 200)
	for i := 0; i < 600; i += 3 {
		e, err := neu.GetEntry(uint64(i + 1))
		require.NoError(t, err)
		require.Equal(t, eintraege[i].Data, e.Data)
	}
	daten, err := os.ReadFile(neu.dbPath)
	require.NoError(t, err)
	require.False(t, bytes.Contains(daten, []byte("entfernen")))
}
