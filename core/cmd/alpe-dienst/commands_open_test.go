package main

import (
	"bufio"
	"bytes"
	"encoding/json"
	"net"
	"os"
	"path/filepath"
	"testing"
	"time"

	"github.com/alpe-shell/alpe/core/internal/log"
	"github.com/duxlabs-dev/dux-go/ipc"
)

// «alpe-dienst open» läuft als Standardprogramm für Links; seine Ausgabe landet im Journal.
func TestOpenKeepsTheTargetOutOfTheLog(t *testing.T) {
	const geheim = "should-not-leak"
	datei := filepath.Join(t.TempDir(), geheim+".pdf")
	if err := os.WriteFile(datei, nil, 0o600); err != nil {
		t.Fatal(err)
	}

	for name, tt := range map[string]struct{ target, method, sent string }{
		"web":      {"https://example.test/reset?token=" + geheim, "browser.open", "https://example.test/reset?token=" + geheim},
		"file uri": {"file://" + datei, "apppicker.open", datei},
		"path":     {datei, "apppicker.open", datei},
		"other":    {"mailto:" + geheim + "@example.test", "apppicker.open", "mailto:" + geheim + "@example.test"},
	} {
		t.Run(name, func(t *testing.T) {
			requests := make(chan ipc.Request, 1)
			fakeServer(t, func(conn net.Conn) {
				_, _ = conn.Write([]byte("{}\n"))
				scanner := bufio.NewScanner(conn)
				if !scanner.Scan() {
					return
				}
				var req ipc.Request
				if json.Unmarshal(scanner.Bytes(), &req) == nil {
					requests <- req
				}
			})

			var protokoll bytes.Buffer
			logger := log.GetLogger()
			level := logger.GetLevel()
			logger.SetOutput(&protokoll)
			log.SetLevel("debug")
			defer func() {
				logger.SetOutput(os.Stderr)
				logger.SetLevel(level)
			}()

			runOpen(tt.target)

			select {
			case req := <-requests:
				if req.Method != tt.method || req.Params["target"] != tt.sent {
					t.Errorf("sent %s %v, want %s %s", req.Method, req.Params["target"], tt.method, tt.sent)
				}
			case <-time.After(2 * time.Second):
				t.Fatal("no request arrived")
			}
			if !bytes.Contains(protokoll.Bytes(), []byte("Sending request")) {
				t.Error("the log was not captured")
			}
			if bytes.Contains(protokoll.Bytes(), []byte(geheim)) {
				t.Errorf("the target is in the log:\n%s", protokoll.String())
			}
		})
	}
}
