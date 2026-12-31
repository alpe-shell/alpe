package wellbeing

import (
	"bytes"
	"encoding/json"
	"net"
	"os"
	"path/filepath"
	"testing"
	"time"

	"github.com/duxlabs-dev/dux-go/ipc"
	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

type antwort struct {
	net.Conn
	daten bytes.Buffer
}

func (a *antwort) Write(p []byte) (int, error)      { return a.daten.Write(p) }
func (a *antwort) SetWriteDeadline(time.Time) error { return nil }

func clearResult(t *testing.T, m *Manager) string {
	t.Helper()
	mc := &antwort{}
	HandleRequest(ipc.NewConnWriter(mc), ipc.Request{ID: 1, Method: "wellbeing.clear"}, m)
	var resp ipc.Response[struct {
		Success bool `json:"success"`
	}]
	require.NoError(t, json.NewDecoder(&mc.daten).Decode(&resp))
	require.Equal(t, resp.Error == "", resp.Result != nil && resp.Result.Success)
	return resp.Error
}

func TestClearResultAndBytes(t *testing.T) {
	for _, fall := range []string{"0500", "0400", "Sicherung", "Erfolg"} {
		t.Run(fall, func(t *testing.T) {
			const app = "Zeitprobe-Herbstlaub"
			dir := t.TempDir()
			path := filepath.Join(dir, "db")
			c := &clock{now: time.Unix(1790000000, 0)}
			now := func() time.Time { return c.now }
			m, err := newManager(path, now)
			require.NoError(t, err)
			defer func() { m.Close() }()
			m.SetLimits(Limits{Apps: map[string]int64{app: 5}})
			m.SetState(app, true, 1)
			c.advance(9 * time.Second)
			m.Flush()
			c.advance(2 * time.Second)
			vorher, err := os.ReadFile(path)
			require.NoError(t, err)
			require.True(t, bytes.Contains(vorher, []byte(app)))
			switch fall {
			case "0500":
				require.NoError(t, os.Chmod(dir, 0500))
				defer os.Chmod(dir, 0700)
			case "0400":
				require.NoError(t, os.Chmod(path, 0400))
			case "Sicherung":
				require.NoError(t, os.WriteFile(path+".corrupt.1", vorher, 0600))
				assert.Equal(t, "history partially cleared: db.corrupt* in "+dir, clearResult(t, m))
				sicherung, err := os.ReadFile(path + ".corrupt.1")
				require.NoError(t, err)
				require.True(t, bytes.Equal(vorher, sicherung))
			case "Erfolg":
				require.Empty(t, clearResult(t, m))
			}
			if fall == "0400" || fall == "0500" {
				assert.Equal(t, "history not cleared", clearResult(t, m))
				assert.Equal(t, int64(11), m.Summary(1)[0].Apps[app])
				assert.Contains(t, m.alerted.Keys, "app:"+app)
				jetzt, err := os.ReadFile(path)
				require.NoError(t, err)
				assert.True(t, bytes.Equal(vorher, jetzt))
				return
			}
			assert.Empty(t, m.Summary(1)[0].Apps)
			assert.Empty(t, m.alerted.Keys)
			jetzt, err := os.ReadFile(path)
			require.NoError(t, err)
			assert.False(t, bytes.Contains(jetzt, []byte(app)))
			m.Close()
			m, err = newManager(path, now)
			require.NoError(t, err)
			assert.Zero(t, m.Summary(1)[0].Active)
			if fall == "Erfolg" {
				require.Empty(t, clearResult(t, m))
			}
		})
	}
}
