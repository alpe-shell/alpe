package wellbeing

import (
	"fmt"
	"runtime"
	"sync"
	"testing"
	"time"

	"github.com/stretchr/testify/require"
)

func TestUnsubscribeWhileClearing(t *testing.T) {
	m, _ := newTestManager(t, time.Unix(1700000000, 0))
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
		require.NoError(t, m.Clear())
	}
	require.NotEmpty(t, bleibt)
}
