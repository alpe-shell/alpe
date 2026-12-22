package geolocation

import (
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"sync"
	"time"

	"github.com/alpe-shell/alpe/core/internal/log"
)

const (
	ipAPIURL = "http://ip-api.com/json/"

	// So lange darf GeoClue nach dem Start einen Ort liefern, bevor die IP-Adresse zählt.
	systemLocationWait = 3 * time.Second

	ipRetryMin = time.Minute
	ipRetryMax = time.Hour
)

type ipAPIResponse struct {
	Status string  `json:"status"`
	Lat    float64 `json:"lat"`
	Lon    float64 `json:"lon"`
}

// ipFallbackClient fragt zuerst den Standortdienst des Systems und danach ip-api.com.
type ipFallbackClient struct {
	Client
	lookup func() (Location, error)
	wait   time.Duration
	now    func() time.Time

	mutex    sync.Mutex
	pending  chan struct{}
	cached   Location
	failures int
	retryAt  time.Time
}

// WithIPFallback ergänzt client um die Ortung über die IP-Adresse. Nur für Aufrufer, bei denen der
// Nutzer genau das eingeschaltet hat: ip-api.com sieht seine Adresse, unverschlüsselt.
func WithIPFallback(client Client) Client {
	return &ipFallbackClient{
		Client: client,
		lookup: func() (Location, error) { return fetchIPLocation(ipAPIURL) },
		wait:   systemLocationWait,
		now:    time.Now,
	}
}

func (c *ipFallbackClient) GetLocation() (Location, error) {
	for {
		c.mutex.Lock()
		if c.cached.known() {
			defer c.mutex.Unlock()
			return c.cached, nil
		}
		if c.now().Before(c.retryAt) {
			c.mutex.Unlock()
			return Location{}, ErrNoLocation
		}
		pending := c.pending
		if pending == nil {
			c.pending = make(chan struct{})
			c.mutex.Unlock()
			return c.locate()
		}
		c.mutex.Unlock()
		// Nachtmodus und Themenwechsel fragen beim Start gleichzeitig; eine Abfrage genügt.
		<-pending
	}
}

func (c *ipFallbackClient) locate() (Location, error) {
	location, err := c.systemLocation()
	if err != nil {
		location, err = c.lookup()
	}

	c.mutex.Lock()
	defer c.mutex.Unlock()
	close(c.pending)
	c.pending = nil
	if err != nil {
		c.retryAt = c.now().Add(retryDelay(c.failures))
		c.failures++
		log.Warnf("IP location lookup failed: %v", err)
		return Location{}, err
	}
	c.failures = 0
	c.cached = location
	return location, nil
}

func (c *ipFallbackClient) systemLocation() (Location, error) {
	const id = "ip-fallback"
	updates := c.Client.Subscribe(id)
	defer c.Client.Unsubscribe(id)

	if location, err := c.Client.GetLocation(); err == nil && location.known() {
		return location, nil
	}
	timeout := time.NewTimer(c.wait)
	defer timeout.Stop()
	for {
		select {
		case location, ok := <-updates:
			if !ok {
				return Location{}, ErrNoLocation
			}
			if location.known() {
				return location, nil
			}
		case <-timeout.C:
			return Location{}, ErrNoLocation
		}
	}
}

func retryDelay(failures int) time.Duration {
	delay := ipRetryMin
	for range failures {
		delay *= 2
		if delay >= ipRetryMax {
			return ipRetryMax
		}
	}
	return delay
}

func fetchIPLocation(url string) (Location, error) {
	client := &http.Client{Timeout: 10 * time.Second}

	resp, err := client.Get(url)
	if err != nil {
		return Location{}, fmt.Errorf("failed to fetch IP location: %w", err)
	}
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusOK {
		return Location{}, fmt.Errorf("ip-api.com returned status %d", resp.StatusCode)
	}

	body, err := io.ReadAll(io.LimitReader(resp.Body, 1<<16))
	if err != nil {
		return Location{}, fmt.Errorf("failed to read response: %w", err)
	}

	var data ipAPIResponse
	if err := json.Unmarshal(body, &data); err != nil {
		return Location{}, fmt.Errorf("failed to parse response: %w", err)
	}

	location := Location{Latitude: data.Lat, Longitude: data.Lon}
	if data.Status == "fail" || !location.known() {
		return Location{}, fmt.Errorf("ip-api.com returned no location data")
	}
	return location, nil
}
