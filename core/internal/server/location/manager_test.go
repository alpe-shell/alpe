package location

import (
	"sync"
	"testing"
	"time"

	"github.com/alpe-shell/alpe/core/internal/geolocation"
)

type fakeClient struct {
	mutex    sync.Mutex
	location geolocation.Location
	active   map[string]chan geolocation.Location
	starts   int
}

func (c *fakeClient) GetLocation() (geolocation.Location, error) {
	c.mutex.Lock()
	defer c.mutex.Unlock()
	if c.location == (geolocation.Location{}) {
		return c.location, geolocation.ErrNoLocation
	}
	return c.location, nil
}

func (c *fakeClient) Subscribe(id string) chan geolocation.Location {
	c.mutex.Lock()
	defer c.mutex.Unlock()
	c.starts++
	ch := make(chan geolocation.Location, 4)
	c.active[id] = ch
	return ch
}

func (c *fakeClient) Unsubscribe(id string) {
	c.mutex.Lock()
	defer c.mutex.Unlock()
	close(c.active[id])
	delete(c.active, id)
}

func (c *fakeClient) Close() {}

func (c *fakeClient) counts() (active, starts int) {
	c.mutex.Lock()
	defer c.mutex.Unlock()
	return len(c.active), c.starts
}

func waitFor(t *testing.T, what string, done func() bool) {
	t.Helper()
	deadline := time.Now().Add(3 * time.Second)
	for !done() {
		if time.Now().After(deadline) {
			t.Fatal(what)
		}
		time.Sleep(2 * time.Millisecond)
	}
}

func TestOrtungNurSolangeAbonniert(t *testing.T) {
	client := &fakeClient{active: map[string]chan geolocation.Location{}}
	m, err := NewManager(client)
	if err != nil {
		t.Fatal(err)
	}
	defer m.Close()
	m.stopDelay = 40 * time.Millisecond

	if state := m.GetState(); state != (State{}) {
		t.Fatalf("Zustand ohne Ort: %v", state)
	}
	if active, starts := client.counts(); active != 0 || starts != 0 {
		t.Fatal("eine Statusfrage darf keine Ortung auslösen")
	}

	m.Subscribe("a")
	waitFor(t, "ein Abonnement startet die Ortung", func() bool { active, _ := client.counts(); return active == 1 })
	// Neu verbinden, bevor die Frist abläuft: derselbe Lauf geht weiter.
	m.Unsubscribe("a")
	states := m.Subscribe("a")
	time.Sleep(80 * time.Millisecond)
	if active, starts := client.counts(); active != 1 || starts != 1 {
		t.Fatalf("nach dem Neuverbinden: %d aktiv, %d gestartet", active, starts)
	}

	client.mutex.Lock()
	for _, ch := range client.active {
		ch <- geolocation.Location{Latitude: 47, Longitude: 8}
	}
	client.mutex.Unlock()
	select {
	case state := <-states:
		if state.Latitude != 47 {
			t.Fatalf("gemeldeter Ort: %v", state)
		}
	case <-time.After(3 * time.Second):
		t.Fatal("Ort nicht gemeldet")
	}

	m.Unsubscribe("a")
	waitFor(t, "ohne Abonnent endet die Ortung", func() bool { active, _ := client.counts(); return active == 0 })
	m.Subscribe("b")
	waitFor(t, "ein neues Abonnement startet sie wieder", func() bool { active, starts := client.counts(); return active == 1 && starts == 2 })
}
