package clipboard

import (
	"fmt"
	"runtime"
	"sync"
	"testing"
	"time"

	"github.com/stretchr/testify/require"
)

func TestUnsubscribeWhileClearing(t *testing.T) {
	m := testStore(t)
	m.dirty = make(chan struct{}, 1)
	m.stopChan = make(chan struct{})
	m.subscribers = make(map[string]chan State)
	m.notifierWg.Add(1)
	go m.notifier()
	defer func() {
		close(m.dirty)
		m.notifierWg.Wait()
	}()
	bleibt := m.Subscribe("bleibt")
	defer m.Unsubscribe("bleibt")
	stop := make(chan struct{})
	var wg sync.WaitGroup
	defer func() {
		close(stop)
		wg.Wait()
	}()
	for i := range 8 {
		id := fmt.Sprint(i)
		wg.Go(func() {
			for {
				select {
				case <-stop:
					return
				default:
				}
				m.Subscribe(id)
				runtime.Gosched()
				m.Unsubscribe(id)
			}
		})
	}
	for range 32 {
		require.NoError(t, m.StoreData([]byte("Kopie"), "text/plain"))
		require.NoError(t, m.ClearHistory())
	}
	require.Eventually(t, func() bool { return len(bleibt) != 0 }, time.Second, time.Millisecond)
}
