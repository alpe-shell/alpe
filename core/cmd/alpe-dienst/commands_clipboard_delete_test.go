package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"net"
	"os"
	"os/exec"
	"strings"
	"testing"
	"time"

	"github.com/duxlabs-dev/dux-go/ipc"
	"github.com/stretchr/testify/require"
)

func TestClipboardReplyTimeout(t *testing.T) {
	done := make(chan struct{})
	defer close(done)
	fakeServer(t, func(conn net.Conn) {
		fmt.Fprintln(conn, "{}")
		_, _ = bufio.NewReader(conn).ReadBytes('\n')
		<-done
	})
	_, err := sendServerRequestWithTimeout(ipc.Request{ID: 1, Method: "clipboard.clearHistory"}, 50*time.Millisecond)
	require.ErrorContains(t, err, "failed to read response")
}

// Eigener Prozess, weil die Befehle im Fehlerfall mit Status 1 enden.
func TestClipboardDeleteReport(t *testing.T) {
	switch os.Getenv("TEST_CLIPBOARD_METHOD") {
	case "clipboard.deleteEntry":
		runClipDelete(nil, []string{"17"})
		return
	case "clipboard.clearHistory":
		runClipClear(nil, nil)
		return
	}
	type probe struct {
		response string
		success  bool
		message  string
	}
	responses := make(chan string, 1)
	methods := make(chan string, 1)
	fakeServer(t, func(conn net.Conn) {
		fmt.Fprintln(conn, "{}")
		line, _ := bufio.NewReader(conn).ReadBytes('\n')
		var req ipc.Request
		_ = json.Unmarshal(line, &req)
		methods <- req.Method
		if answer := <-responses; answer != "" {
			fmt.Fprintln(conn, answer)
		}
	})
	for _, method := range []string{"clipboard.clearHistory", "clipboard.deleteEntry"} {
		for _, p := range []probe{
			{response: `{"id":1,"result":{"success":true}}`, success: true},
			{response: `{"id":1,"result":{"success":false}}`},
			{response: `{"id":2,"result":{"success":true}}`},
			{response: `{"id":1,"result":{"success":"true"}}`},
			{response: `{"id":1,"result":{}}`},
			{response: `{"id":1,"result":null}`},
			{response: `{"id":1,"error":"history not cleared"}`, message: "write access"},
			{response: `{"id":1,"error":"history partially cleared"}`, message: "personal data"},
			{response: `{"id":1,"error":"history partially cleared: db.corrupt*, image copies in /Ablage A/clipboard"}`, message: `db.corrupt*, image copies in "/Ablage A/clipboard"`},
			{response: `{"id":1,"error":"history clear outcome unknown"}`, message: "confirm"},
			{response: `{"id":1,"error":"history partially cleared","result":{"success":true}}`, message: "personal data"},
			{response: ""},
		} {
			responses <- p.response
			cmd := exec.Command(os.Args[0], "-test.run=^TestClipboardDeleteReport$")
			cmd.Env = append(os.Environ(), "TEST_CLIPBOARD_METHOD="+method, "GORACE=atexit_sleep_ms=0")
			output, err := cmd.CombinedOutput()
			select {
			case got := <-methods:
				require.Equal(t, method, got)
			default:
				t.Fatalf("kein Auftrag eingetroffen: %s", output)
			}
			if p.success != (err == nil) {
				t.Errorf("%s, Antwort %q, Status %v, Ausgabe %s", method, p.response, err, output)
			}
			text := string(output)
			if p.success != (strings.Contains(text, "Clipboard history cleared") || strings.Contains(text, "Deleted entry 17")) {
				t.Errorf("falsche Erfolgsmeldung für %s, Antwort %q, Ausgabe %s", method, p.response, text)
			}
			if !strings.Contains(text, p.message) {
				t.Errorf("Hinweis %q fehlt in %s", p.message, text)
			}
		}
	}
}
