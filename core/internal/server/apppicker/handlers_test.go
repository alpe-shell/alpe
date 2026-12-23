package apppicker

import (
	"bytes"
	"net"
	"os"
	"testing"
	"time"

	"github.com/alpe-shell/alpe/core/internal/log"
	"github.com/duxlabs-dev/dux-go/ipc"
	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

type schreibConn struct {
	net.Conn
	written bytes.Buffer
}

func (c *schreibConn) Write(b []byte) (int, error)      { return c.written.Write(b) }
func (c *schreibConn) SetWriteDeadline(time.Time) error { return nil }

// Webadressen und Pfade gehen unverändert an die Oberfläche, aber auf keiner Stufe ins Protokoll.
func TestOpenTargetStaysOutOfTheLog(t *testing.T) {
	for name, tt := range map[string]struct {
		method string
		params map[string]any
		want   OpenEvent
	}{
		"browser": {
			"browser.open",
			map[string]any{"url": "https://example.test/reset?token=should-not-leak"},
			OpenEvent{Target: "https://example.test/reset?token=should-not-leak", RequestType: "url"},
		},
		"file": {
			"apppicker.open",
			map[string]any{"target": "/tmp/should-not-leak.pdf", "requestType": "file", "mimeType": "application/pdf"},
			OpenEvent{Target: "/tmp/should-not-leak.pdf", RequestType: "file", MimeType: "application/pdf"},
		},
		"both": {
			"browser.open",
			map[string]any{"target": "https://example.test/#should-not-leak", "url": "https://example.test/#should-not-leak", "requestType": "url"},
			OpenEvent{Target: "https://example.test/#should-not-leak", RequestType: "url"},
		},
	} {
		t.Run(name, func(t *testing.T) {
			var protokoll bytes.Buffer
			logger := log.GetLogger()
			level := logger.GetLevel()
			logger.SetOutput(&protokoll)
			log.SetLevel("debug")
			defer func() {
				logger.SetOutput(os.Stderr)
				logger.SetLevel(level)
			}()

			manager := NewManager()
			defer manager.Close()
			events := manager.Subscribe("test")
			conn := &schreibConn{}
			HandleRequest(ipc.NewConnWriter(conn), ipc.Request{ID: 1, Method: tt.method, Params: tt.params}, manager)

			require.JSONEq(t, `{"id":1,"result":"ok"}`, conn.written.String())
			require.Len(t, events, 1)
			assert.Equal(t, tt.want, <-events)
			assert.Contains(t, protokoll.String(), "Received "+tt.method, "die Aufzeichnung muss greifen")
			assert.NotContains(t, protokoll.String(), "should-not-leak")
		})
	}
}
