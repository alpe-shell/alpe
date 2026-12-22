package location

import (
	"fmt"
	"time"

	"github.com/alpe-shell/alpe/core/internal/geolocation"
	"github.com/alpe-shell/alpe/core/internal/log"
)

func NewManager(client geolocation.Client) (*Manager, error) {
	m := &Manager{
		client:    client,
		dirty:     make(chan struct{}),
		stopChan:  make(chan struct{}),
		stopDelay: stopDelay,
		state:     &State{},
	}

	m.notifierWg.Add(1)
	go m.notifier()

	return m, nil
}

// Die Oberfläche verbindet sich bei jeder Änderung ihrer Abonnements neu. Erst nach dieser Frist
// ohne Abonnent endet die Ortung, sonst startete GeoClue jedes Mal neu.
const stopDelay = 10 * time.Second

// syncPump ortet genau so lange, wie jemand den Standort abonniert hat.
func (m *Manager) syncPump() {
	m.pumpMutex.Lock()
	defer m.pumpMutex.Unlock()
	if m.stopTimer != nil {
		m.stopTimer.Stop()
		m.stopTimer = nil
	}
	if m.closed {
		return
	}
	wanted := false
	m.subscribers.Range(func(string, chan State) bool {
		wanted = true
		return false
	})
	switch {
	case wanted && m.stopPump == nil:
		m.stopPump = make(chan struct{})
		m.startSignalPump(m.stopPump)
	case !wanted && m.stopPump != nil:
		pump := m.stopPump
		m.stopTimer = time.AfterFunc(m.stopDelay, func() { m.endPump(pump) })
	}
}

func (m *Manager) endPump(pump chan struct{}) {
	m.pumpMutex.Lock()
	defer m.pumpMutex.Unlock()
	// Ein neuer Abonnent kann die Frist gerade noch aufgehoben haben.
	if m.stopTimer == nil || m.stopPump != pump {
		return
	}
	m.stopTimer = nil
	m.stopPump = nil
	close(pump)
}

func (m *Manager) Close() {
	m.pumpMutex.Lock()
	m.closed = true
	if m.stopTimer != nil {
		m.stopTimer.Stop()
		m.stopTimer = nil
	}
	m.pumpMutex.Unlock()

	close(m.stopChan)
	m.notifierWg.Wait()

	m.sigWG.Wait()

	m.subscribers.Range(func(key string, ch chan State) bool {
		close(ch)
		m.subscribers.Delete(key)
		return true
	})
}

func (m *Manager) Subscribe(id string) chan State {
	ch := make(chan State, 64)
	m.subscribers.Store(id, ch)
	m.syncPump()
	return ch
}

func (m *Manager) Unsubscribe(id string) {
	if ch, ok := m.subscribers.LoadAndDelete(id); ok {
		close(ch)
	}
	m.syncPump()
}

func (m *Manager) startSignalPump(stop chan struct{}) {
	// Eigene Kennung je Lauf: Das Ende eines alten Laufs darf den neuen nicht abmelden.
	m.pumpCount++
	id := fmt.Sprintf("locationManager-%d", m.pumpCount)
	m.sigWG.Go(func() {
		subscription := m.client.Subscribe(id)
		defer m.client.Unsubscribe(id)

		if location, err := m.client.GetLocation(); err == nil {
			m.handleLocationChange(location)
		}
		for {
			select {
			case <-m.stopChan:
				return
			case <-stop:
				return
			case location, ok := <-subscription:
				if !ok {
					return
				}

				m.handleLocationChange(location)
			}
		}
	})
}

func (m *Manager) handleLocationChange(location geolocation.Location) {
	m.stateMutex.Lock()
	defer m.stateMutex.Unlock()

	m.state.Latitude = location.Latitude
	m.state.Longitude = location.Longitude

	m.notifySubscribers()
}

func (m *Manager) notifySubscribers() {
	select {
	case m.dirty <- struct{}{}:
	default:
	}
}

// GetState nennt den bekannten Ort; eine Ortung löst nur ein Abonnement aus.
func (m *Manager) GetState() State {
	m.stateMutex.RLock()
	defer m.stateMutex.RUnlock()
	if m.state == nil {
		return State{
			Latitude:  0.0,
			Longitude: 0.0,
		}
	}
	stateCopy := *m.state
	return stateCopy
}

func (m *Manager) notifier() {
	defer m.notifierWg.Done()
	const minGap = 200 * time.Millisecond
	timer := time.NewTimer(minGap)
	timer.Stop()
	var pending bool

	for {
		select {
		case <-m.stopChan:
			timer.Stop()
			return
		case <-m.dirty:
			if pending {
				continue
			}
			pending = true
			timer.Reset(minGap)
		case <-timer.C:
			if !pending {
				continue
			}

			currentState := m.GetState()

			if m.lastNotified != nil && !stateChanged(m.lastNotified, &currentState) {
				pending = false
				continue
			}

			m.subscribers.Range(func(key string, ch chan State) bool {
				select {
				case ch <- currentState:
				default:
					log.Warn("Location: subscriber channel full, dropping update")
				}
				return true
			})

			stateCopy := currentState
			m.lastNotified = &stateCopy
			pending = false
		}
	}
}

func stateChanged(old, new *State) bool {
	if old == nil || new == nil {
		return true
	}
	if old.Latitude != new.Latitude {
		return true
	}
	if old.Longitude != new.Longitude {
		return true
	}

	return false
}
