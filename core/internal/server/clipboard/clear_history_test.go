package clipboard

import (
	"testing"
	"time"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

func TestClearHistoryPreservesPinWithDamagedAlternateOffer(t *testing.T) {
	m := testStore(t)
	row, err := encodeEntry(Entry{
		ID: 1, Data: []byte("wichtig"), MimeType: "text/plain", Pinned: true,
		AltData: []byte("<b>wichtig</b>"), AltMimeType: "text/html",
	})
	require.NoError(t, err)
	broken := row[:len(row)-1]
	insertRecord(t, m, 1, broken)
	require.Empty(t, m.GetHistory())
	require.NoError(t, m.ClearHistory())
	assert.Equal(t, broken, readRecord(t, m, 1))
}

// The running service still knows the pin although its row on disk no longer
// shows it.
func TestClearHistoryPreservesKnownPinWithUnreadableRow(t *testing.T) {
	m := testStore(t)
	require.NoError(t, m.storeEntry(Entry{Data: []byte("wichtig"), MimeType: "text/plain", Pinned: true, Timestamp: time.Now()}))
	broken := []byte("kurz")
	insertRecord(t, m, 1, broken)
	insertRecord(t, m, 2, broken)
	require.Equal(t, 1, m.GetPinnedCount())
	m.ClearHistory()
	assert.Equal(t, broken, readRecord(t, m, 1))
	assert.Nil(t, readRecord(t, m, 2))
}

// The write lock lets the clear start, but holds the transaction until a new
// offer and a second writer have arrived. Neither may be lost to compaction.
func TestClearHistoryKeepsConcurrentCopy(t *testing.T) {
	m := testStore(t)
	require.NoError(t, m.storeEntry(Entry{Data: []byte("vorher"), MimeType: "text/plain"}))
	tx, err := m.db.Begin(true)
	require.NoError(t, err)
	defer tx.Rollback()
	done := make(chan error, 1)
	go func() {
		done <- m.ClearHistory()
	}()
	require.Eventually(t, func() bool {
		if !m.history.mu.TryRLock() {
			return true
		}
		m.history.mu.RUnlock()
		return false
	}, time.Second, time.Millisecond)
	copied := make(chan error, 1)
	go func() {
		copied <- m.storeEntry(Entry{Data: []byte("nachher"), MimeType: "text/plain"})
	}()
	require.NoError(t, tx.Rollback())
	require.NoError(t, <-done)
	require.NoError(t, <-copied)
	m.CloseStore()
	m, err = OpenStore()
	require.NoError(t, err)
	defer m.CloseStore()
	entries := m.GetHistory()
	require.Len(t, entries, 1)
	e, err := m.GetEntry(entries[0].ID)
	require.NoError(t, err)
	assert.Equal(t, "nachher", string(e.Data))
}
