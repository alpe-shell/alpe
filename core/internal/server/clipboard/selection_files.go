package clipboard

import (
	"os"
	"slices"
	"sync"

	"github.com/alpe-shell/alpe/core/internal/log"
	"github.com/duxlabs-dev/dux-go/wayland/ext_data_control"
	"github.com/duxlabs-dev/dux-go/wlclipboard"
)

// Vor dem ersten Angebot oder bei einem Lesefehler ist die Auswahl unbekannt.
// Nur Dateinamen aufbewahren, weder die Zwischenablage noch den Portalpfad.
type selectionFiles struct {
	mu         sync.Mutex
	changes    uint64
	generation uint64
	unknown    bool
	current    exportNames
	owned      *fileOffer
	pending    map[*fileOffer]bool
	cleaning   bool
}

type fileOffer struct {
	names   exportNames
	unknown bool
}

func (s *selectionFiles) reserved(name string) bool {
	if s.owned != nil && (s.owned.unknown || s.owned.names[name]) {
		return true
	}
	for offer := range s.pending {
		if offer.unknown || offer.names[name] {
			return true
		}
	}
	return false
}

// Zwischen dem Erstellen einer Datei, dem Auftrag an den Dispatcher und
// der tatsächlichen Übernahme kann ein Löschauftrag eintreffen.
func (m *Manager) reserveFiles(offers []wlclipboard.Offer) func(bool) {
	s := &m.selection
	p := &fileOffer{names: make(exportNames)}
	for _, offer := range offers {
		if err := p.names.add(offer.Data, offer.MimeType); err != nil {
			p.unknown = true
		}
	}
	s.mu.Lock()
	if s.pending == nil {
		s.pending = make(map[*fileOffer]bool)
	}
	s.pending[p] = true
	s.mu.Unlock()
	return func(accepted bool) {
		s.mu.Lock()
		defer s.mu.Unlock()
		delete(s.pending, p)
		if accepted {
			s.owned = p
			s.current, s.unknown = p.names, p.unknown
			s.generation++
		}
		if accepted || len(p.names) != 0 || p.unknown {
			m.scheduleCleanupLocked()
		}
	}
}

// Das Ereignis zur vorherigen Auswahl kann nach SetSelection eintreffen.
// Erst das Ende der eigenen Quelle gibt deren Dateinamen wieder frei.
// Die zuletzt beobachtete Auswahl schützt sie unabhängig davon weiter.
func (m *Manager) releaseSourceFiles() {
	s := &m.selection
	s.mu.Lock()
	defer s.mu.Unlock()
	if s.owned != nil {
		s.owned = nil
		m.scheduleCleanupLocked()
	}
}

func (m *Manager) reserveFile(path string) func() {
	end := m.reserveFiles([]wlclipboard.Offer{{MimeType: "text/plain", Data: []byte(path)}})
	return func() { end(false) }
}

func (m *Manager) fileForCopy(entry *Entry) (string, func()) {
	m.dbMu.RLock()
	defer m.dbMu.RUnlock()
	path := m.EntryToFile(entry)
	return path, m.reserveFile(path)
}

// Der Dispatcher soll nicht auf die Datenbank oder ein fsync warten.
// Mehrere Änderungen während einer Bereinigung zusammenfassen.
func (m *Manager) scheduleCleanupLocked() {
	s := &m.selection
	s.changes++
	if s.unknown || s.cleaning {
		return
	}
	s.cleaning = true
	go func() {
		for {
			s.mu.Lock()
			changes := s.changes
			s.mu.Unlock()
			if err := m.cleanExports(); err != nil && m.hasDB() {
				log.Warn("Could not finish clipboard file cleanup")
			}
			s.mu.Lock()
			if changes == s.changes || s.unknown {
				s.cleaning = false
				s.mu.Unlock()
				return
			}
			s.mu.Unlock()
		}
	}()
}

func (m *Manager) selectionPending() uint64 {
	s := &m.selection
	s.mu.Lock()
	defer s.mu.Unlock()
	s.generation++
	s.unknown = true
	return s.generation
}

func (m *Manager) selectionReceived(generation uint64, data []byte, mime string) {
	names := make(exportNames)
	if err := names.add(data, mime); err != nil {
		return
	}
	s := &m.selection
	s.mu.Lock()
	defer s.mu.Unlock()
	if s.generation != generation {
		return
	}
	s.current, s.unknown = names, false
	m.scheduleCleanupLocked()
}

// Der erste Hinweis nach dem Start wird nur auf Dateiverweise geprüft.
// Die alte Auswahl darf dadurch nicht wieder in den Verlauf gelangen.
func (m *Manager) observeSelection(offer *ext_data_control.ExtDataControlOfferV1, mimes []string) {
	generation := m.selectionPending()
	index := slices.IndexFunc(mimes, isFileList)
	if offer == nil || index < 0 {
		m.selectionReceived(generation, nil, "")
		return
	}
	if m.hasSensitiveMimeType(mimes) || m.getConfig().Disabled {
		return
	}
	mime := mimes[index]
	r, w, err := os.Pipe()
	if err != nil {
		return
	}
	if err := offer.Receive(mime, int(w.Fd())); err != nil {
		w.Close()
		r.Close()
		return
	}
	w.Close()
	go func() {
		defer r.Close()
		const limit = 1 << 20
		data := readPipeTimeout(r, limit)
		if len(data) > 0 && len(data) <= limit {
			m.selectionReceived(generation, data, mime)
		}
	}()
}
