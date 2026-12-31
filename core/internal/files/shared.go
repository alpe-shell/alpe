package files

import (
	"errors"
	"io/fs"
	"os"
	"sync"
	"time"

	"github.com/fsnotify/fsnotify"
	"golang.org/x/sys/unix"
)

const (
	// Die erste Änderung geht sofort an alle, die nächste nach einer Pause. Weil
	// das Verteilen je Empfänger Zeit kostet, wächst die Pause mit ihrer Zahl. Bei
	// einem einzelnen Fenster ist sie nicht spürbar, bei 800 sind es 40 ms.
	sharePause    = 50 * time.Microsecond
	sharePauseMax = 50 * time.Millisecond
	// Warten bei einem Empfänger mehr Namen, liest er den Ordner neu.
	shareLimit = 4096
)

// sharer beobachtet jeden Ordner beim System nur einmal, auch wenn ihn viele
// offen haben. Sonst käme jede Änderung für jeden einzeln aus dem Kernel.
type sharer struct {
	open func() (notifier, error)

	mu   sync.Mutex
	dirs map[string]*sharedDir
}

type sharedDir struct {
	path  string
	inner notifier
	// Welcher Ordner beobachtet wird. Fehlt die Angabe, teilt ihn niemand.
	info *identity

	mu      sync.Mutex
	members map[*member]bool
	closed  bool
}

// member ist die Sicht einer einzelnen Beobachtung auf den geteilten Ordner.
type member struct {
	from   *sharer
	dir    *sharedDir
	events chan fsnotify.Event
	errs   chan error
	wake   chan struct{}
	done   chan struct{}
	once   sync.Once

	mu   sync.Mutex
	next parcel
}

// parcel ist, was ein Empfänger noch nicht hat. gone steht für sich, damit es
// auch dann ankommt, wenn die Namen verloren gehen.
type parcel struct {
	names map[string]fsnotify.Op
	lost  bool
	gone  *fsnotify.Event
}

// identity unterscheidet Ordner auch dann, wenn ein neuer die Nummer eines
// gelöschten bekommt. born fehlt, wenn das Dateisystem keine Entstehungszeit kennt.
type identity struct {
	info fs.FileInfo
	born *unix.StatxTimestamp
}

// identify folgt Verweisen, es zählt also ihr Ziel.
func identify(path string) (*identity, error) {
	info, err := os.Stat(path)
	if err != nil {
		return nil, err
	}
	id := &identity{info: info}
	var stat unix.Statx_t
	if unix.Statx(unix.AT_FDCWD, path, 0, unix.STATX_BTIME, &stat) == nil && stat.Mask&unix.STATX_BTIME != 0 {
		id.born = &stat.Btime
	}
	return id, nil
}

func (id *identity) same(other *identity) bool {
	if id.born != nil && other.born != nil && *id.born != *other.born {
		return false
	}
	return os.SameFile(id.info, other.info)
}

func newSharer(open func() (notifier, error)) *sharer {
	return &sharer{open: open, dirs: map[string]*sharedDir{}}
}

func (s *sharer) notifier() (notifier, error) {
	return &member{
		from:   s,
		events: make(chan fsnotify.Event),
		errs:   make(chan error),
		wake:   make(chan struct{}, 1),
		done:   make(chan struct{}),
	}, nil
}

func (m *member) Events() <-chan fsnotify.Event { return m.events }
func (m *member) Errors() <-chan error          { return m.errs }

func (m *member) Add(path string) error {
	s := m.from
	s.mu.Lock()
	seen := s.dirs[path]
	s.mu.Unlock()
	if seen != nil {
		// Unter demselben Pfad kann inzwischen ein anderer Ordner liegen, ohne dass
		// eine Meldung kam, etwa wenn ein übergeordneter umbenannt wurde.
		if info, err := identify(path); err == nil && info.same(seen.info) && seen.join(m) {
			return nil
		}
	}

	dir, err := s.watch(path)
	if err != nil {
		return err
	}
	// Erst wenn der Erste eingetragen ist, wird gelesen. Sonst könnte ihm entgehen,
	// dass der Ordner gleich wieder verschwindet.
	defer func() { go dir.run() }()
	if dir.info == nil {
		dir.admit(m)
		return nil
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	other := s.dirs[path]
	if other != nil && other != seen && other.info.same(dir.info) && other.join(m) {
		go dir.inner.Close()
		return nil
	}
	s.dirs[path] = dir
	dir.admit(m)
	return nil
}

func (s *sharer) watch(path string) (*sharedDir, error) {
	before, errBefore := identify(path)
	inner, err := s.open()
	if err != nil {
		return nil, err
	}
	if err := inner.Add(path); err != nil {
		_ = inner.Close()
		return nil, err
	}
	dir := &sharedDir{path: path, inner: inner, members: map[*member]bool{}}
	if after, err := identify(path); errBefore == nil && err == nil && before.same(after) {
		dir.info = after
	}
	return dir, nil
}

// Close trägt nur aus. Das Schliessen beim System kann in der Bibliothek hängen
// bleiben, darum wartet niemand darauf, und keine Sperre ist dabei gehalten.
func (m *member) Close() error {
	m.once.Do(func() {
		close(m.done)
		if m.dir == nil || !m.dir.leave(m) {
			return
		}
		m.from.mu.Lock()
		if m.from.dirs[m.dir.path] == m.dir {
			delete(m.from.dirs, m.dir.path)
		}
		m.from.mu.Unlock()
		go m.dir.inner.Close()
	})
	return nil
}

// join nimmt niemanden mehr auf, wenn der Ordner weg ist oder der Letzte ging.
func (d *sharedDir) join(m *member) bool {
	d.mu.Lock()
	defer d.mu.Unlock()
	if d.closed {
		return false
	}
	d.admit(m)
	return true
}

func (d *sharedDir) admit(m *member) {
	d.members[m] = true
	m.dir = d
	go m.deliver()
}

// leave meldet, ob m der Letzte war. Danach kommt niemand mehr dazu.
func (d *sharedDir) leave(m *member) bool {
	d.mu.Lock()
	defer d.mu.Unlock()
	delete(d.members, m)
	if len(d.members) == 0 {
		d.closed = true
		return true
	}
	return false
}

// run liest, bis der Beobachter des Systems geschlossen ist. Es wartet nie auf
// einen Empfänger.
func (d *sharedDir) run() {
	names := map[string]fsnotify.Op{}
	timer := time.NewTimer(sharePauseMax)
	timer.Stop()
	waiting := false
	pass := func() {
		told := d.tell(parcel{names: names})
		clear(names)
		timer.Reset(min(time.Duration(told)*sharePause, sharePauseMax))
		waiting = true
	}
	for {
		select {
		case event, ok := <-d.inner.Events():
			if !ok {
				return
			}
			if event.Name == d.path && event.Op&(fsnotify.Remove|fsnotify.Rename) != 0 {
				d.tell(parcel{gone: &event})
				continue
			}
			names[event.Name] |= event.Op
			if !waiting {
				pass()
			}
		case err, ok := <-d.inner.Errors():
			if !ok {
				return
			}
			if errors.Is(err, fsnotify.ErrEventOverflow) {
				clear(names)
				d.tell(parcel{lost: true})
			}
		case <-timer.C:
			waiting = false
			if len(names) > 0 {
				pass()
			}
		}
	}
}

func (d *sharedDir) tell(news parcel) int {
	d.mu.Lock()
	defer d.mu.Unlock()
	d.closed = d.closed || news.gone != nil
	for m := range d.members {
		m.put(news)
	}
	return len(d.members)
}

func (m *member) put(news parcel) {
	m.mu.Lock()
	if news.gone != nil {
		m.next.gone = news.gone
	}
	if !news.lost && !m.next.lost {
		if m.next.names == nil {
			m.next.names = map[string]fsnotify.Op{}
		}
		for name, op := range news.names {
			m.next.names[name] |= op
		}
	}
	if news.lost || len(m.next.names) > shareLimit {
		m.next.names, m.next.lost = nil, true
	}
	m.mu.Unlock()
	select {
	case m.wake <- struct{}{}:
	default:
	}
}

func (m *member) take() parcel {
	m.mu.Lock()
	defer m.mu.Unlock()
	news := m.next
	m.next = parcel{}
	return news
}

// outdated sagt, ob die Namen von vorhin nicht mehr zählen.
func (m *member) outdated() bool {
	m.mu.Lock()
	defer m.mu.Unlock()
	return m.next.lost || m.next.gone != nil
}

// deliver gibt weiter, was ansteht. Ist der Empfänger beschäftigt, wartet nur
// diese Schleife, und Neues sammelt sich in next.
func (m *member) deliver() {
	for {
		select {
		case <-m.done:
			return
		case <-m.wake:
		}
		news := m.take()
		if news.gone != nil {
			select {
			case m.events <- *news.gone:
			case <-m.done:
			}
			return
		}
		if news.lost {
			select {
			case m.errs <- fsnotify.ErrEventOverflow:
			case <-m.done:
				return
			}
		}
		for name, op := range news.names {
			if m.outdated() {
				break
			}
			select {
			case m.events <- fsnotify.Event{Name: name, Op: op}:
			case <-m.done:
				return
			}
		}
	}
}
