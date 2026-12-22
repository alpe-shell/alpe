package geolocation

import (
	"errors"
	"net/http"
	"net/http/httptest"
	"sync"
	"sync/atomic"
	"testing"
	"time"
)

func fakeGeoClue() (*GeoClueClient, *[]string) {
	calls := &[]string{}
	c := &GeoClueClient{currLocation: &Location{}, subscribers: map[string]chan Location{}}
	c.send = func(method string) { *calls = append(*calls, method) }
	return c, calls
}

func TestGeoClueOrtetNurMitAbonnent(t *testing.T) {
	c, calls := fakeGeoClue()
	if _, err := c.GetLocation(); !errors.Is(err, ErrNoLocation) {
		t.Fatalf("GetLocation ohne Ort: %v", err)
	}
	if len(*calls) != 0 {
		t.Fatalf("Ortung ohne Abonnent: %v", *calls)
	}
	c.Subscribe("a")
	c.Subscribe("b")
	c.Unsubscribe("a")
	if len(*calls) != 1 || (*calls)[0] != dbusGeoClueClientTimeStart {
		t.Fatalf("zwei Abonnenten, eine Ortung erwartet: %v", *calls)
	}
	c.Unsubscribe("b")
	c.Unsubscribe("b")
	if len(*calls) != 2 || (*calls)[1] != dbusGeoClueClientTimeStop {
		t.Fatalf("die Ortung endet mit dem letzten Abonnenten: %v", *calls)
	}
}

func TestOhneGeoClueKeinOrtUndKeineIPAbfrage(t *testing.T) {
	client := NewClient(nil)
	if _, err := client.GetLocation(); !errors.Is(err, ErrNoLocation) {
		t.Fatalf("GetLocation: %v", err)
	}
	if _, ok := <-client.Subscribe("a"); ok {
		t.Fatal("ohne Standortdienst kommt nie ein Ort")
	}
}

func fallback(inner Client, now *time.Time, lookup func() (Location, error)) *ipFallbackClient {
	c := WithIPFallback(inner).(*ipFallbackClient)
	c.lookup = lookup
	c.wait = 10 * time.Millisecond
	c.now = func() time.Time { return *now }
	return c
}

func TestIPNurWennDerSystemdienstNichtsWeiss(t *testing.T) {
	now := time.Unix(1000, 0)
	geoClue, calls := fakeGeoClue()
	geoClue.currLocation = &Location{Latitude: 47, Longitude: 8}
	c := fallback(geoClue, &now, func() (Location, error) {
		t.Fatal("IP-Abfrage trotz bekanntem Ort")
		return Location{}, nil
	})
	if location, err := c.GetLocation(); err != nil || location.Latitude != 47 {
		t.Fatalf("GetLocation: %v %v", location, err)
	}
	if len(*calls) != 2 {
		t.Fatalf("die Ortung für den Ersatzweg endet wieder: %v", *calls)
	}
}

func TestIPAbfrageGebuendeltUndMitWachsendemAbstand(t *testing.T) {
	now := time.Unix(1000, 0)
	var lookups atomic.Int32
	failing := true
	c := fallback(unavailableClient{}, &now, func() (Location, error) {
		lookups.Add(1)
		time.Sleep(20 * time.Millisecond)
		if failing {
			return Location{}, errors.New("offline")
		}
		return Location{Latitude: 46, Longitude: 7}, nil
	})

	var wg sync.WaitGroup
	for range 4 {
		wg.Go(func() { _, _ = c.GetLocation() })
	}
	wg.Wait()
	if n := lookups.Load(); n != 1 {
		t.Fatalf("%d gleichzeitige Abfragen", n)
	}

	now = now.Add(61 * time.Second)
	_, _ = c.GetLocation()
	now = now.Add(61 * time.Second)
	_, _ = c.GetLocation()
	if n := lookups.Load(); n != 2 {
		t.Fatalf("nach dem zweiten Fehler gilt ein längerer Abstand, %d Abfragen", n)
	}

	failing = false
	now = now.Add(time.Hour)
	for range 3 {
		if location, err := c.GetLocation(); err != nil || location.Latitude != 46 {
			t.Fatalf("GetLocation: %v %v", location, err)
		}
	}
	if n := lookups.Load(); n != 3 {
		t.Fatalf("ein bekannter Ort wird nicht erneut abgefragt, %d Abfragen", n)
	}
	if retryDelay(0) != ipRetryMin || retryDelay(50) != ipRetryMax {
		t.Fatal("Abstände nach Fehlern sind begrenzt")
	}
}

func TestFetchIPLocation(t *testing.T) {
	answers := map[string]string{
		"/ok":   `{"status":"success","lat":46.5,"lon":7.5}`,
		"/fail": `{"status":"fail"}`,
		"/leer": `{"status":"success"}`,
	}
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		_, _ = w.Write([]byte(answers[r.URL.Path]))
	}))
	defer server.Close()
	if location, err := fetchIPLocation(server.URL + "/ok"); err != nil || location != (Location{Latitude: 46.5, Longitude: 7.5}) {
		t.Fatalf("Antwort: %v %v", location, err)
	}
	for _, path := range []string{"/fail", "/leer", "/kein-json"} {
		if _, err := fetchIPLocation(server.URL + path); err == nil {
			t.Errorf("%s: Fehler erwartet", path)
		}
	}
}
