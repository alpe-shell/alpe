package ipp

import (
	"net"
	"net/http"
	"net/http/httptest"
	"testing"
)

func TestDruckerziel(t *testing.T) {
	for name, segment := range map[string]string{
		"probe":      "probe",
		"Büro-Küche": "B%C3%BCro-K%C3%BCche",
		"Probe%41":   "Probe%2541",
		"a/b #?":     "a%2Fb%20%23%3F",
	} {
		t.Run(name, func(t *testing.T) {
			var ziele [][2]string
			s := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
				req, err := NewRequestDecoder(r.Body).Decode(nil)
				if err != nil {
					t.Error(err)
				} else {
					uri, _ := req.OperationAttributes[AttributePrinterURI].(string)
					ziele = append(ziele, [2]string{r.RequestURI, uri})
				}
				http.Error(w, "Ende der Probe", http.StatusBadRequest)
			}))
			c := NewIPPClient("127.0.0.1", s.Listener.Addr().(*net.TCPAddr).Port, "", "", false)
			_, _ = c.GetPrinterAttributes(name, nil)
			_ = c.CancelAllJob(name, true)
			s.Close()
			pfad := "/printers/" + segment
			uri := "ipp://localhost" + pfad
			if len(ziele) != 2 || ziele[0] != [2]string{pfad, uri} || ziele[1] != [2]string{"/admin/", uri} {
				t.Errorf("falsche Ziele: %q", ziele)
			}
			if c.getClassUri(name) != "ipp://localhost/classes/"+segment {
				t.Error("falsche Klassenadresse")
			}
		})
	}
}
