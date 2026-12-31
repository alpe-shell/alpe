package clipboard

import (
	"bytes"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"testing"
	"time"

	"github.com/duxlabs-dev/dux-go/ipc"
	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

func testStore(t *testing.T) *Manager {
	t.Helper()
	dir := t.TempDir()
	t.Setenv("XDG_CACHE_HOME", dir)
	t.Setenv("XDG_CONFIG_HOME", dir)
	m, err := OpenStore()
	require.NoError(t, err)
	// Kein Wayland im Test. Die simulierte Auswahl ist anfangs leer.
	m.selection.unknown = false
	t.Cleanup(m.CloseStore)
	return m
}

func clearResult(t *testing.T, m *Manager) string {
	t.Helper()
	mc := newClipboardTestConn()
	HandleRequest(ipc.NewConnWriter(mc), ipc.Request{ID: 1, Method: "clipboard.clearHistory"}, m)
	var resp ipc.Response[struct {
		Success bool `json:"success"`
	}]
	require.NoError(t, json.NewDecoder(mc.writeBuf).Decode(&resp))
	require.Equal(t, resp.Error == "", resp.Result != nil && resp.Result.Success)
	return resp.Error
}

func TestClearPinsAndBytes(t *testing.T) {
	for _, pin := range []bool{false, true} {
		t.Run(fmt.Sprintf("pin=%t", pin), func(t *testing.T) {
			m := testStore(t)
			if pin {
				require.NoError(t, m.storeEntry(Entry{Data: []byte("Schlüsselblume"), MimeType: "text/plain", Size: 15, Timestamp: time.Unix(1700000000, 12345), Pinned: true}))
			}
			vorher := m.GetHistory()
			pinDaten := readRecord(t, m, 1)
			var items []ImportEntry
			for i := range 99 {
				items = append(items, ImportEntry{Data: bytes.Repeat([]byte(fmt.Sprintf("Markierung-%02d-Pusteblume", i)), 64)})
			}
			n, err := m.Import(items)
			require.NoError(t, err)
			require.Equal(t, 99, n)
			roh, err := os.ReadFile(m.dbPath)
			require.NoError(t, err)
			// Auch die Vorschau enthält die Marke. Jeden vollständigen Text einzeln prüfen.
			for _, item := range items {
				require.True(t, bytes.Contains(roh, item.Data))
			}
			require.Empty(t, clearResult(t, m))
			pruefen := func(m *Manager) {
				t.Helper()
				assert.Equal(t, vorher, m.GetHistory())
				assert.Equal(t, pinDaten, readRecord(t, m, 1))
				roh, err := os.ReadFile(m.dbPath)
				require.NoError(t, err)
				assert.Zero(t, bytes.Count(roh, []byte("Pusteblume")))
			}
			pruefen(m)
			m.CloseStore()
			neu, err := OpenStore()
			require.NoError(t, err)
			defer neu.CloseStore()
			pruefen(neu)
			require.Empty(t, clearResult(t, neu))
			pruefen(neu)
			require.NoError(t, neu.StoreData([]byte("danach"), "text/plain"))
			assert.Greater(t, neu.GetHistory()[0].ID, uint64(99))
		})
	}
}

func TestClearResultAndOldFile(t *testing.T) {
	for _, fall := range []string{"0500", "0400", "Sicherung"} {
		t.Run(fall, func(t *testing.T) {
			m := testStore(t)
			storeTestEntry(t, m, "unverändert")
			vorher, err := os.ReadFile(m.dbPath)
			require.NoError(t, err)
			dir := filepath.Dir(m.dbPath)
			switch fall {
			case "0500":
				require.NoError(t, os.Chmod(dir, 0500))
				defer os.Chmod(dir, 0700)
			case "0400":
				require.NoError(t, os.Chmod(m.dbPath, 0400))
			case "Sicherung":
				require.NoError(t, os.WriteFile(m.dbPath+".corrupt", vorher, 0600))
				assert.Equal(t, "history partially cleared: db.corrupt* in "+dir, clearResult(t, m))
				assert.Empty(t, m.GetHistory())
				daten, err := os.ReadFile(m.dbPath + ".corrupt")
				require.NoError(t, err)
				require.True(t, bytes.Equal(vorher, daten))
				return
			}
			assert.Equal(t, "history not cleared", clearResult(t, m))
			nachher, err := os.ReadFile(m.dbPath)
			require.NoError(t, err)
			assert.True(t, bytes.Equal(vorher, nachher))
			assert.Len(t, m.GetHistory(), 1)
		})
	}
}

func TestPartialDeletionListsKindsAndFolderOnly(t *testing.T) {
	m := testStore(t)
	storeTestEntry(t, m, "Vertrauliche Notiz")
	dir := filepath.Dir(m.dbPath)
	for _, name := range []string{"db.corrupt.13", "db.salvage", ".recover-423", "db.compact", ".compact-44", "1724567823000000000.png"} {
		require.NoError(t, os.WriteFile(filepath.Join(dir, name), []byte("Vertrauliche Notiz"), 0600))
	}
	const erwartet = "history partially cleared: db.corrupt*, db.salvage, .recover-*, db.compact, .compact-*, image copies in "
	require.Equal(t, erwartet+dir, clearResult(t, m))
	require.Empty(t, m.GetHistory())
	require.Equal(t, erwartet+dir, clearResult(t, m))
}

func TestClearAndReopenRemoveAbandonedWork(t *testing.T) {
	m := testStore(t)
	storeTestEntry(t, m, "Wert der alten Arbeitsdatei")
	dir := filepath.Dir(m.dbPath)
	alt, err := os.ReadFile(m.dbPath)
	require.NoError(t, err)
	rest := filepath.Join(dir, ".compact-82003122")
	require.NoError(t, os.WriteFile(rest, alt, 0600))
	m.CloseStore()
	neu, err := OpenStore()
	require.NoError(t, err)
	defer neu.CloseStore()
	assert.NoFileExists(t, rest)
	require.NoError(t, os.WriteFile(rest, alt, 0600))
	require.Empty(t, clearResult(t, neu))
	assert.NoFileExists(t, rest)
}
