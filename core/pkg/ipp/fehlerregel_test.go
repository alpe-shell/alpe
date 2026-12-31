package ipp

import (
	"net"
	"net/http"
	"net/http/httptest"
	"sync/atomic"
	"testing"
)

// Die Prüfstelle sieht die wirklich gesendete IPP-Anfrage am HTTP-Endpunkt.
// Die Antwort ist absichtlich ein Fehler. Weder Drucker noch Druckdaten nötig.
func TestFehlerregelBeimAnlegen(t *testing.T) {
	for _, tc := range []struct {
		name, regel string
	}{
		{"ohne", ""},
		{"retry-job", "retry-job"},
		{"abort-job", "abort-job"},
		{"stop-printer", "stop-printer"},
		{"retry-current-job", "retry-current-job"},
		{"ungültig", "unbekannte-regel"},
	} {
		t.Run(tc.name, func(t *testing.T) {
			var anzahl atomic.Int32
			server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
				anzahl.Add(1)
				defer http.Error(w, "Ende der Probe", http.StatusBadRequest)
				if r.Method != "POST" || r.URL.Path != "/admin/" || r.Header.Get("Content-Type") != "application/ipp" {
					t.Errorf("unerwarteter HTTP-Aufruf %s %s %s", r.Method, r.URL.Path, r.Header.Get("Content-Type"))
				}
				req, err := NewRequestDecoder(r.Body).Decode(nil)
				if err != nil {
					t.Error(err)
					return
				}
				if req.Operation != OperationCupsAddModifyPrinter || req.OperationAttributes[AttributePrinterURI] != "ipp://localhost/printers/probe" ||
					req.OperationAttributes[AttributePPDName] != "raw" || req.PrinterAttributes[AttributeDeviceURI] != "file:///dev/null" ||
					req.PrinterAttributes[AttributePrinterInfo] != "Etiketten" || req.PrinterAttributes[AttributePrinterLocation] != "Foyer" {
					t.Errorf("Druckerangaben beim Anlegen verändert")
				}
				if _, falsch := req.OperationAttributes[AttributePrinterErrorPolicy]; falsch {
					t.Error("Fehlerregel in falscher Gruppe")
				}
				wert, da := req.PrinterAttributes[AttributePrinterErrorPolicy]
				if tc.regel == "" {
					if da {
						t.Errorf("optionale Fehlerregel trotz leerer Eingabe gesendet: %q", wert)
					}
				} else if !da || wert != tc.regel {
					t.Errorf("eingestellte Fehlerregel verloren: %q statt %q", wert, tc.regel)
				}
			}))
			defer server.Close()
			client := NewCUPSClient("127.0.0.1", server.Listener.Addr().(*net.TCPAddr).Port, "", "", false)
			if client.CreatePrinter("probe", "file:///dev/null", "raw", false, tc.regel, "Etiketten", "Foyer") == nil {
				t.Error("Fehlerantwort nicht gemeldet")
			}
			if n := anzahl.Load(); n != 1 {
				t.Errorf("%d statt genau einer Anfrage", n)
			}
		})
	}
}
