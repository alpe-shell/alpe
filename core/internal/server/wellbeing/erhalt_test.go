package wellbeing

import (
	"bytes"
	"encoding/json"
	"path/filepath"
	"testing"
	"time"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
	bolt "go.etcd.io/bbolt"
)

// Real read-only bbolt transaction. The clock and all file access are local to the test.
func recordingWithoutWriter(t *testing.T) (m *Manager, advance func(time.Duration), restore func()) {
	t.Helper()
	path := filepath.Join(t.TempDir(), "db")
	rw, err := openDB(path)
	require.NoError(t, err)
	require.NoError(t, rw.Close())
	ro, err := bolt.Open(path, 0600, &bolt.Options{ReadOnly: true, Timeout: time.Second})
	require.NoError(t, err)
	now := time.Date(2026, 12, 26, 14, 0, 0, 0, time.UTC)
	m = &Manager{db: ro, now: func() time.Time { return now }, cur: segment{AppID: "eins", Active: true, Since: now.Unix()}}
	t.Cleanup(func() { m.db.Close() })
	return m, func(d time.Duration) { now = now.Add(d) }, func() {
		require.NoError(t, ro.Close())
		m.db, err = openDB(path)
		require.NoError(t, err)
	}
}

func TestCreditKeepsDamagedAndUnknownFields(t *testing.T) {
	const date = "2026-12-26"
	for _, old := range []string{
		"{\"date\":\"2026-12-26\",\"active\":100,\"apps\":",
		"{\"active\":90,\"apps\":{\"eins\":\"unlesbar\"}}",
		"null",
		"{\"date\":\"2026-12-26\",\"active\":100,\"apps\":{\"alt\":100},\"neuerWert\":9007199254740993}",
	} {
		t.Run(old, func(t *testing.T) {
			m, advance, restore := recordingWithoutWriter(t)
			restore()
			require.NoError(t, m.dbUpdate(func(tx *bolt.Tx) error { return tx.Bucket(bucketDays).Put([]byte(date), []byte(old)) }))
			advance(time.Second)
			m.Flush()
			require.NoError(t, m.dbView(func(tx *bolt.Tx) error {
				raw := tx.Bucket(bucketDays).Get([]byte(date))
				if !bytes.Contains([]byte(old), []byte("neuerWert")) {
					assert.Equal(t, old, string(raw))
				} else {
					var data map[string]json.RawMessage
					require.NoError(t, json.Unmarshal(raw, &data))
					assert.Equal(t, "9007199254740993", string(data["neuerWert"]))
					assert.Equal(t, "101", string(data["active"]))
				}
				return nil
			}))
		})
	}
}

func TestNewerRecordsSurviveAnOlderWriter(t *testing.T) {
	m, advance, restore := recordingWithoutWriter(t)
	restore()
	const alert = "{\"date\":\"2026-12-26\",\"keys\":[\"x\"],\"future\":9007199254740993}"
	require.NoError(t, m.dbUpdate(func(tx *bolt.Tx) error {
		days := tx.Bucket(bucketDays)
		if err := days.Put([]byte("!format"), []byte("v2")); err != nil {
			return err
		}
		if err := days.Put([]byte("2026-01-01"), []byte("{}")); err != nil {
			return err
		}
		return tx.Bucket(bucketMeta).Put(keyAlerted, []byte(alert))
	}))
	require.NoError(t, m.dbView(func(tx *bolt.Tx) error {
		require.True(t, readMeta(tx.Bucket(bucketMeta), keyAlerted, &m.alerted))
		return nil
	}))
	m.SetLimits(Limits{Daily: 1})
	advance(time.Second)
	m.Flush()
	require.NoError(t, m.dbView(func(tx *bolt.Tx) error {
		days := tx.Bucket(bucketDays)
		assert.Equal(t, "v2", string(days.Get([]byte("!format"))))
		assert.Nil(t, days.Get([]byte("2026-01-01")))
		var meta map[string]json.RawMessage
		require.NoError(t, json.Unmarshal(tx.Bucket(bucketMeta).Get(keyAlerted), &meta))
		assert.Equal(t, "9007199254740993", string(meta["future"]))
		return nil
	}))
	assert.NotPanics(t, func() { m.SetLimits(Limits{Daily: 2}) })
}
