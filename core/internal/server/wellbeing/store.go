package wellbeing

import (
	"encoding/json"
	"errors"
	"github.com/alpe-shell/alpe/core/internal/brand"
	"os"
	"path/filepath"
	"runtime/debug"
	"time"

	"github.com/alpe-shell/alpe/core/internal/utils"
	"github.com/alpe-shell/alpe/core/internal/verlauf"
	bolt "go.etcd.io/bbolt"
)

var (
	bucketDays = []byte("days")
	bucketMeta = []byte("meta")
	keyAlerted = []byte("alerted")
)

func DBPath() string {
	return filepath.Join(utils.XDGStateHome(), brand.DirName, "wellbeing", "db")
}

func openDB(path string) (*bolt.DB, error) {
	return openStoreDB(path, nil)
}

func openStoreDB(path string, identity *verlauf.Datei) (*bolt.DB, error) {
	if err := os.MkdirAll(filepath.Dir(path), 0o700); err != nil {
		return nil, err
	}
	return verlauf.Oeffnen(path, identity, bucketDays, bucketMeta)
}

// bbolt reports corrupted pages by panicking (internal/common/verify.go), not
// by returning errors, so every db touchpoint recovers and converts to error.
func recoverDBPanic(err *error) {
	r := recover()
	if r == nil {
		return
	}
	*err = errors.New("wellbeing database unavailable")
}

// a pgid past the mmap end faults instead of panicking; only recoverable while armed
func armDBFaultPanics() func() {
	prev := debug.SetPanicOnFault(true)
	return func() { debug.SetPanicOnFault(prev) }
}

func (m *Manager) dbUpdate(fn func(tx *bolt.Tx) error) (err error) {
	defer recoverDBPanic(&err)
	defer armDBFaultPanics()()
	return m.db.Update(fn)
}

func (m *Manager) dbView(fn func(tx *bolt.Tx) error) (err error) {
	defer recoverDBPanic(&err)
	defer armDBFaultPanics()()
	return m.db.View(fn)
}

func readDay(b *bolt.Bucket, date string) DayUsage {
	day := DayUsage{Date: date, Apps: map[string]int64{}}
	raw := b.Get([]byte(date))
	if raw == nil {
		return day
	}
	if err := json.Unmarshal(raw, &day); err != nil || day.Apps == nil {
		day.Apps = map[string]int64{}
	}
	day.Date = date
	return day
}

func writeDay(b *bolt.Bucket, day DayUsage) error {
	if day.Active < 0 {
		return errInvalidRecord
	}
	for _, seconds := range day.Apps {
		if seconds < 0 {
			return errInvalidRecord
		}
	}
	return writeRecord(b, []byte(day.Date), day)
}

func readMeta(b *bolt.Bucket, key []byte, out any) bool {
	raw := b.Get(key)
	if raw == nil {
		return false
	}
	return json.Unmarshal(raw, out) == nil
}

var errInvalidRecord = errors.New("unreadable wellbeing record")

// An update must neither replace a damaged record with defaults nor discard
// additional fields written by a newer client. Keep unknown numbers exact.
func writeRecord[T DayUsage | alertRecord](b *bolt.Bucket, key []byte, value T) error {
	raw, err := json.Marshal(value)
	if err != nil {
		return err
	}
	if prior := b.Get(key); prior != nil {
		var previous *T
		if err := json.Unmarshal(prior, &previous); err != nil || previous == nil {
			return errInvalidRecord
		}
		if day, ok := any(previous).(*DayUsage); ok && day.Date != "" && day.Date != string(key) {
			return errInvalidRecord
		}
		var fields map[string]json.RawMessage
		if err := json.Unmarshal(prior, &fields); err != nil {
			return errInvalidRecord
		}
		if err := json.Unmarshal(raw, &fields); err != nil {
			return err
		}
		raw, err = json.Marshal(fields)
		if err != nil {
			return err
		}
	}
	return b.Put(key, raw)
}

func pruneDays(b *bolt.Bucket, oldest string) error {
	c := b.Cursor()
	var stale [][]byte
	for k, _ := c.First(); k != nil && string(k) < oldest; k, _ = c.Next() {
		if _, err := time.Parse(dateLayout, string(k)); err == nil && b.Bucket(k) == nil {
			stale = append(stale, append([]byte(nil), k...))
		}
	}
	for _, k := range stale {
		if err := b.Delete(k); err != nil {
			return err
		}
	}
	return nil
}
