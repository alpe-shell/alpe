package location

import (
	"sync"
	"time"

	"github.com/alpe-shell/alpe/core/internal/geolocation"
	"github.com/duxlabs-dev/dux-go/syncmap"
)

type State struct {
	Latitude  float64 `json:"latitude"`
	Longitude float64 `json:"longitude"`
}

type Manager struct {
	state      *State
	stateMutex sync.RWMutex

	client geolocation.Client

	pumpMutex sync.Mutex
	pumpCount int
	stopPump  chan struct{}
	stopTimer *time.Timer
	stopDelay time.Duration
	closed    bool

	stopChan chan struct{}
	sigWG    sync.WaitGroup

	subscribers  syncmap.Map[string, chan State]
	dirty        chan struct{}
	notifierWg   sync.WaitGroup
	lastNotified *State
}
