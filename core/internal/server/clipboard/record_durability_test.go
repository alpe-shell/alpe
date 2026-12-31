package clipboard

import (
	"bytes"
	"slices"
	"testing"
	"time"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
	bolt "go.etcd.io/bbolt"
)

func historyRecord(t *testing.T, id uint64, text string) []byte {
	t.Helper()
	e := Entry{ID: id, Data: []byte(text), MimeType: "text/plain", Size: len(text), Timestamp: time.Unix(1700000000, 0), Hash: computeHash([]byte(text))}
	b, err := encodeEntry(e)
	require.NoError(t, err)
	return b
}

func insertRecord(t *testing.T, m *Manager, id uint64, data []byte) {
	t.Helper()
	require.NoError(t, m.dbUpdate(func(tx *bolt.Tx) error { return tx.Bucket(bucketName).Put(itob(id), data) }))
}
func readRecord(t *testing.T, m *Manager, id uint64) []byte {
	t.Helper()
	var out []byte
	require.NoError(t, m.dbView(func(tx *bolt.Tx) error { out = slices.Clone(tx.Bucket(bucketName).Get(itob(id))); return nil }))
	return out
}

func TestBrokenRecordNeverRewritesNeighbour(t *testing.T) {
	m := newTestManagerWithDB(t)
	wrong := historyRecord(t, 2, "falsche Kennung")
	neighbour := historyRecord(t, 2, "unveraendert")
	insertRecord(t, m, 1, wrong)
	insertRecord(t, m, 2, neighbour)
	assert.Error(t, m.PinEntry(1))
	assert.Equal(t, neighbour, readRecord(t, m, 2), "pinning id 1 changed id 2")
	_, err := m.GetEntries([]uint64{1})
	assert.Error(t, err)
	_, err = m.GetEntry(1)
	assert.Error(t, err)
}

func TestBrokenRecordIsNotMigratedOrReplaced(t *testing.T) {
	m := newTestManagerWithDB(t)
	valid := historyRecord(t, 5, "alt")
	short := slices.Clone(valid[:15])
	insertRecord(t, m, 5, short)
	require.NoError(t, m.migrateHashes())
	assert.True(t, bytes.Equal(short, readRecord(t, m, 5)), "rewrote truncated original")
	future := append(historyRecord(t, 6, "neu"), 0x23, 0x45)
	insertRecord(t, m, 6, future)
	assert.Error(t, m.PinEntry(6))
	assert.Equal(t, future, readRecord(t, m, 6))
}

func TestRecordLengthsAndEarlierFormats(t *testing.T) {
	b := historyRecord(t, 9, "alt")
	// The base row predates hashes. The next format adds only the hash.
	base := len(b) - 9
	for _, size := range []int{base, base + 8, len(b)} {
		e, err := decodeEntry(b[:size])
		require.NoError(t, err)
		require.Equal(t, "alt", string(e.Data))
	}
	e, err := decodeEntry(b)
	require.NoError(t, err)
	e.AltMimeType = "text/html"
	e.AltData = []byte("<b>alt</b>")
	extended, err := encodeEntry(e)
	require.NoError(t, err)
	for i := 0; i < len(extended); i++ {
		if i == base || i == base+8 || i == len(b) {
			continue
		}
		_, err := decodeEntry(extended[:i])
		require.Error(t, err, "truncated after %d bytes", i)
		_, err = decodeEntryMeta(extended[:i])
		require.Error(t, err, "metadata truncated after %d bytes", i)
	}
	_, err = decodeEntry(append(extended, 1))
	require.Error(t, err)
	alternate, err := decodeEntry(extended)
	require.NoError(t, err)
	require.Equal(t, e.AltData, alternate.AltData)
}

func TestStaleSequenceNeverOverwritesExistingData(t *testing.T) {
	for _, op := range []string{"store", "import", "edit"} {
		t.Run(op, func(t *testing.T) {
			m := newTestManagerWithDB(t)
			prior := historyRecord(t, 1, "vorher")
			insertRecord(t, m, 1, prior)
			switch op {
			case "store":
				require.NoError(t, m.storeEntry(m.buildEntry([]byte("neu"), "text/plain")))
			case "import":
				n, err := m.Import([]ImportEntry{{Data: []byte("neu")}})
				require.NoError(t, err)
				require.Equal(t, 1, n)
			case "edit":
				insertRecord(t, m, 17, historyRecord(t, 17, "Aenderung"))
				require.NoError(t, m.EditEntry(17, "neu"))
			}
			require.Equal(t, prior, readRecord(t, m, 1), "previous row overwritten")
			entry, err := m.GetEntry(2)
			require.NoError(t, err)
			require.Equal(t, "neu", string(entry.Data))
		})
	}
}

func TestOlderHistoryRemainsWritableAndNewerRowsStayIntact(t *testing.T) {
	m := newTestManagerWithDB(t)
	for _, id := range []uint64{31, 32} {
		encoded := historyRecord(t, id, "alt")
		if id == 31 {
			encoded = encoded[:len(encoded)-9]
		} else {
			encoded = encoded[:len(encoded)-1]
		}
		insertRecord(t, m, id, encoded)
	}
	future := append(historyRecord(t, 33, "zukunft"), 42, 74)
	insertRecord(t, m, 33, future)
	require.NoError(t, m.migrateHashes())
	m.reloadHistory()
	for _, id := range []uint64{31, 32} {
		e, err := m.GetEntry(id)
		require.NoError(t, err)
		require.Equal(t, computeHash(e.Data), e.Hash)
		require.Equal(t, "alt", string(e.Data))
	}
	require.NoError(t, m.PinEntry(31))
	next, err := m.GetEntry(31)
	require.NoError(t, err)
	require.True(t, next.Pinned)
	require.NoError(t, m.clearOldEntries(1))
	require.Equal(t, future, readRecord(t, m, 33))
}

func TestBrokenRecordRejectsInvalidFlagsAndOverflow(t *testing.T) {
	row := historyRecord(t, 7, "wert")
	for _, i := range []int{len(row) - 10, len(row) - 1, 8} {
		bad := slices.Clone(row)
		bad[i] = 0xff
		_, err := decodeEntry(bad)
		require.Error(t, err)
	}
	m := newTestManagerWithDB(t)
	require.NoError(t, m.dbUpdate(func(tx *bolt.Tx) error { return tx.Bucket(bucketName).SetSequence(^uint64(0)) }))
	_, err := m.Import([]ImportEntry{{Data: []byte("neu")}})
	require.Error(t, err)
	require.Empty(t, m.GetHistory())
}
