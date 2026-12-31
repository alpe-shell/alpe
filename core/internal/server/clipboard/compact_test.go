package clipboard

import (
	"fmt"
	"os"
	"testing"
	"time"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
	bolt "go.etcd.io/bbolt"
	berrors "go.etcd.io/bbolt/errors"
)

func (m *Manager) compactDB() error {
	_, err := m.ersetzen(nil)
	return err
}

// A concurrent write after ClearHistory must go to the database that survives.
func TestCompactDuringWrite(t *testing.T) {
	const n = 32
	m := testStore(t)
	start := make(chan struct{})
	writes := make(chan error, n)
	go func() {
		<-start
		for i := range n {
			writes <- m.storeEntry(Entry{Data: []byte(fmt.Sprintf("Kopie %d", i)), MimeType: "text/plain"})
		}
		close(writes)
	}()
	close(start)
	for range 8 {
		assert.NoError(t, m.compactDB())
	}
	for err := range writes {
		assert.NoError(t, err)
	}
	m.CloseStore()
	again, err := OpenStore()
	require.NoError(t, err)
	defer again.CloseStore()
	assert.Len(t, again.GetHistory(), n)
}

// The second writer opened the old inode before bbolt waited for the lock.
// Releasing that lock must not send a successful transaction to an unlinked file.
func TestCompactWithWaitingWriter(t *testing.T) {
	m := testStore(t)
	type testOpen struct {
		store *Manager
		err   error
	}
	result := make(chan testOpen, 1)
	go func() {
		other, err := OpenStore()
		result <- testOpen{other, err}
	}()
	// Only inspect the descriptors of this process that point to our fixture.
	require.Eventually(t, func() bool {
		names, err := os.ReadDir("/proc/self/fd")
		if err != nil {
			return false
		}
		n := 0
		for _, name := range names {
			if p, _ := os.Readlink("/proc/self/fd/" + name.Name()); p == m.dbPath {
				n++
			}
		}
		return n >= 2
	}, 750*time.Millisecond, time.Millisecond)
	err := m.compactDB()
	m.CloseStore()
	opened := <-result
	other := opened.store
	require.NoError(t, err)
	if other == nil {
		require.True(t, opened.err == os.ErrInvalid || opened.err == berrors.ErrTimeout, "unerwarteter Fehler %v", opened.err)
		return
	} // refusing a stale handle is safe
	n, err := other.Import([]ImportEntry{{Data: []byte("bestätigt"), MimeType: "text/plain"}})
	require.NoError(t, err)
	require.Equal(t, 1, n)
	other.CloseStore()
	check, err := OpenStore()
	require.NoError(t, err)
	defer check.CloseStore()
	assert.Len(t, check.GetHistory(), 1, "bestätigter Schreibvorgang verschwand")
}

// Frühere Fassungen prüfen nach dem Warten nicht, ob der Pfad noch
// zum gesperrten Inode gehört. Sie dürfen die alte Sperre nicht erben.
func TestLegacyWaiterCannotOpenUnlinkedHistory(t *testing.T) {
	m := testStore(t)
	for range 2 {
		offen := make(chan struct{})
		ergebnis := make(chan error, 1)
		go func() {
			db, err := bolt.Open(m.dbPath, 0600, &bolt.Options{
				Timeout: time.Second,
				OpenFile: func(name string, flags int, mode os.FileMode) (*os.File, error) {
					f, err := os.OpenFile(name, flags, mode)
					close(offen)
					return f, err
				},
			})
			if err == nil {
				db.Close()
			}
			ergebnis <- err
		}()
		<-offen
		require.NoError(t, m.ClearHistory())
		require.ErrorIs(t, <-ergebnis, berrors.ErrTimeout)
	}
}
