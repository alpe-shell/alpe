package clipboard

import (
	"bytes"
	"cmp"
	"encoding/binary"
	"errors"
	"fmt"
	"image"
	_ "image/gif"
	_ "image/jpeg"
	_ "image/png"
	"io"
	"math"
	"net/url"
	"os"
	"os/exec"
	"path/filepath"
	"regexp"
	"runtime/debug"
	"slices"
	"strings"
	"syscall"
	"time"

	"hash/fnv"

	"github.com/fsnotify/fsnotify"
	"github.com/godbus/dbus/v5"
	_ "golang.org/x/image/bmp"
	_ "golang.org/x/image/tiff"
	_ "golang.org/x/image/webp"

	bolt "go.etcd.io/bbolt"
	berrors "go.etcd.io/bbolt/errors"

	clipboardstore "github.com/alpe-shell/alpe/core/internal/clipboard"
	"github.com/alpe-shell/alpe/core/internal/log"
	"github.com/alpe-shell/alpe/core/internal/proto/virtual_keyboard"
	"github.com/alpe-shell/alpe/core/internal/server/wlcontext"
	"github.com/alpe-shell/alpe/core/internal/verlauf"
	wlclient "github.com/duxlabs-dev/dux-go/wayland/client"
	"github.com/duxlabs-dev/dux-go/wayland/ext_data_control"
	"github.com/duxlabs-dev/dux-go/wlclipboard"
)

var errEntryNotFound = errors.New("entry not found")

// These mime types won't be stored in history
var sensitiveMimeTypes = []string{
	"x-kde-passwordManagerHint",
}

func NewManager(wlCtx wlcontext.WaylandContext, config Config) (*Manager, error) {
	display := wlCtx.Display()
	dbPath, err := clipboardstore.GetDBPath()
	if err != nil {
		return nil, fmt.Errorf("failed to get db path: %w", err)
	}

	configPath, _ := getConfigPath()

	var dbFile verlauf.Datei
	db, err := verlauf.Oeffnen(dbPath, &dbFile, bucketName)
	if err != nil {
		return nil, fmt.Errorf("failed to open db: %w", err)
	}

	m := &Manager{
		config:         config,
		selection:      selectionFiles{unknown: true},
		db:             db,
		dbFile:         dbFile,
		configPath:     configPath,
		display:        display,
		wlCtx:          wlCtx,
		stopChan:       make(chan struct{}),
		subscribers:    make(map[string]chan State),
		dirty:          make(chan struct{}, 1),
		offerMimeTypes: make(map[any][]string),
		dbPath:         dbPath,
	}

	if !config.Disabled {
		if err := m.setupRegistry(); err != nil {
			db.Close()
			return nil, err
		}
	}

	m.notifierWg.Add(1)
	go m.notifier()

	go m.watchConfig()

	if err := m.migrateHashes(); err != nil {
		log.Errorf("Failed to migrate hashes: %v", err)
	}

	if config.Disabled {
		// Eine beim letzten Leeren noch aktive Datei kann inzwischen
		// abgelöst sein. Die kurze Abfrage übernimmt nichts in den Verlauf.
		if err := m.cleanExports(); err != nil {
			log.Warn("Could not finish clipboard file cleanup")
		}
	} else {
		if config.ClearAtStartup {
			if err := m.ClearHistory(); err != nil {
				log.Errorf("Failed to clear history at startup: %v", err)
			}
		}

		if config.AutoClearDays > 0 {
			if err := m.clearOldEntries(config.AutoClearDays); err != nil {
				log.Errorf("Failed to clear old entries: %v", err)
			}
		}
	}

	m.stateMutex.Lock()
	m.alive = true
	m.stateMutex.Unlock()
	m.updateState()

	if !config.Disabled && m.dataControlMgr != nil && m.seat != nil {
		m.setupDataDeviceSync()
	}

	return m, nil
}

func openDB(path string) (*bolt.DB, error) {
	return verlauf.Oeffnen(path, nil, bucketName)
}

// bbolt reports corrupted pages by panicking (internal/common/verify.go), not
// by returning errors, so every db touchpoint recovers and converts to error.
func recoverDBPanic(err *error) {
	r := recover()
	if r == nil {
		return
	}
	*err = errors.New("clipboard database unavailable")
}

// a pgid past the mmap end faults instead of panicking; only recoverable while armed
func armDBFaultPanics() func() {
	prev := debug.SetPanicOnFault(true)
	return func() { debug.SetPanicOnFault(prev) }
}

func (m *Manager) hasDB() bool {
	m.dbMu.RLock()
	defer m.dbMu.RUnlock()
	return m.db != nil
}

func (m *Manager) dbUpdate(fn func(tx *bolt.Tx) error) (err error) {
	defer recoverDBPanic(&err)
	defer armDBFaultPanics()()
	m.dbMu.RLock()
	defer m.dbMu.RUnlock()
	if m.db == nil {
		return berrors.ErrDatabaseNotOpen
	}
	return m.db.Update(fn)
}

func (m *Manager) dbView(fn func(tx *bolt.Tx) error) (err error) {
	defer recoverDBPanic(&err)
	defer armDBFaultPanics()()
	m.dbMu.RLock()
	defer m.dbMu.RUnlock()
	if m.db == nil {
		return berrors.ErrDatabaseNotOpen
	}
	return m.db.View(fn)
}

func (m *Manager) post(fn func()) {
	m.wlCtx.Post(fn)
}

func (m *Manager) setupRegistry() error {
	ctx := m.display.Context()

	registry, err := m.display.GetRegistry()
	if err != nil {
		return fmt.Errorf("failed to get registry: %w", err)
	}
	m.registry = registry

	registry.SetGlobalHandler(func(e wlclient.RegistryGlobalEvent) {
		switch e.Interface {
		case "ext_data_control_manager_v1":
			if e.Version < 1 {
				return
			}
			dataControlMgr := ext_data_control.NewExtDataControlManagerV1(ctx)
			if err := registry.Bind(e.Name, e.Interface, e.Version, dataControlMgr); err != nil {
				log.Errorf("Failed to bind ext_data_control_manager_v1: %v", err)
				return
			}
			m.dataControlMgr = dataControlMgr
			log.Info("Bound ext_data_control_manager_v1")
		case "wl_seat":
			if m.seat != nil {
				return
			}
			seat := wlclient.NewSeat(ctx)
			if err := registry.Bind(e.Name, e.Interface, e.Version, seat); err != nil {
				log.Errorf("Failed to bind wl_seat: %v", err)
				return
			}
			m.seat = seat
			m.seatName = e.Name
			log.Info("Bound wl_seat")
		case virtual_keyboard.ZwpVirtualKeyboardManagerV1InterfaceName:
			m.pasteSupported = true
		}
	})

	m.display.Roundtrip()
	m.display.Roundtrip()

	if m.dataControlMgr == nil {
		return fmt.Errorf("compositor does not support ext_data_control_manager_v1")
	}

	if m.seat == nil {
		return fmt.Errorf("no seat available")
	}

	return nil
}

func (m *Manager) setupDataDeviceSync() {
	if !m.bindDataDevice() {
		return
	}

	if err := m.display.Context().Dispatch(); err != nil {
		log.Errorf("Failed to dispatch initial events: %v", err)
		return
	}

	log.Info("Data device setup complete")
}

// Runs on the dispatcher goroutine; a disabled manager must hold no device so it receives no offers.
func (m *Manager) syncTracking() {
	if m.getConfig().Disabled {
		m.releaseDataDevice()
		return
	}
	if m.dataDevice != nil {
		return
	}
	if m.registry == nil {
		if err := m.setupRegistry(); err != nil {
			log.Errorf("Failed to enable clipboard tracking: %v", err)
			return
		}
	}
	if m.bindDataDevice() {
		log.Info("Data device setup complete")
	}
}

func (m *Manager) releaseDataDevice() {
	m.selectionPending()
	m.deviceBound.Store(false)

	if m.currentOffer != nil {
		m.releaseOffer(m.currentOffer)
		m.currentOffer = nil
	}

	if m.dataDevice == nil {
		return
	}
	m.dataDevice.(*ext_data_control.ExtDataControlDeviceV1).Destroy()
	m.dataDevice = nil
	m.mimeTypes = nil
}

func (m *Manager) bindDataDevice() bool {
	if m.dataControlMgr == nil || m.seat == nil {
		return false
	}

	dataMgr := m.dataControlMgr.(*ext_data_control.ExtDataControlManagerV1)

	dataDevice, err := dataMgr.GetDataDevice(m.seat)
	if err != nil {
		log.Errorf("Failed to send get_data_device request: %v", err)
		return false
	}

	dataDevice.SetDataOfferHandler(func(e ext_data_control.ExtDataControlDeviceV1DataOfferEvent) {
		if e.Id == nil {
			return
		}

		m.offerMutex.Lock()
		m.offerMimeTypes[e.Id] = make([]string, 0)
		m.offerMutex.Unlock()

		e.Id.SetOfferHandler(func(me ext_data_control.ExtDataControlOfferV1OfferEvent) {
			m.offerMutex.Lock()
			m.offerMimeTypes[e.Id] = append(m.offerMimeTypes[e.Id], me.MimeType)
			m.offerMutex.Unlock()
		})
	})

	dataDevice.SetSelectionHandler(func(e ext_data_control.ExtDataControlDeviceV1SelectionEvent) {
		m.offerMutex.RLock()
		mimes := slices.Clone(m.offerMimeTypes[e.Id])
		m.offerMutex.RUnlock()
		m.ownerLock.Lock()
		wasOwner := m.isOwner
		m.ownerLock.Unlock()

		// Do not store a replay or our own selection a second time.
		if !m.initialized || wasOwner {
			m.initialized = true
			m.observeSelection(e.Id, mimes)
			if e.Id != nil {
				m.releaseOffer(e.Id)
			}
			return
		}

		var offer any
		if e.Id != nil {
			offer = e.Id
		}
		prevOffer := m.currentOffer
		m.currentOffer = offer

		if prevOffer != nil && prevOffer != offer {
			m.releaseOffer(prevOffer)
		}

		// An event can land between a runtime disable and the posted release.
		m.mimeTypes = mimes
		preferredMime := m.selectMimeType(mimes)
		if offer == nil || m.getConfig().Disabled || m.hasSensitiveMimeType(mimes) || preferredMime == "" {
			m.observeSelection(e.Id, mimes)
			return
		}
		// Read a file list only once. Some owners serve only the first request.
		var generation uint64
		if isFileList(preferredMime) || (isTextMimeType(preferredMime) && !slices.ContainsFunc(mimes, isFileList)) {
			generation = m.selectionPending()
		} else {
			m.observeSelection(e.Id, mimes)
		}
		typedOffer := offer.(*ext_data_control.ExtDataControlOfferV1)

		r, w, err := os.Pipe()
		if err != nil {
			return
		}

		if err := typedOffer.Receive(preferredMime, int(w.Fd())); err != nil {
			r.Close()
			w.Close()
			return
		}
		w.Close()

		altMime := ""
		if m.isImageMimeType(preferredMime) && !slices.Contains(mimes, "x-special/gnome-copied-files") {
			altMime = selectAltTextMimeType(mimes)
		}
		if altMime == "" {
			go m.readAndStore(generation, r, preferredMime, nil, "")
			return
		}

		altR, altW, err := os.Pipe()
		if err != nil {
			go m.readAndStore(generation, r, preferredMime, nil, "")
			return
		}
		if err := typedOffer.Receive(altMime, int(altW.Fd())); err != nil {
			altR.Close()
			altW.Close()
			go m.readAndStore(generation, r, preferredMime, nil, "")
			return
		}
		altW.Close()

		go m.readAndStore(generation, r, preferredMime, altR, altMime)
	})

	m.initialized = false
	m.dataDevice = dataDevice
	m.deviceBound.Store(true)
	return true
}

func (m *Manager) releaseOffer(offer any) {
	if offer == nil {
		return
	}
	typedOffer, ok := offer.(*ext_data_control.ExtDataControlOfferV1)
	if !ok {
		return
	}
	m.offerMutex.Lock()
	delete(m.offerMimeTypes, offer)
	m.offerMutex.Unlock()
	typedOffer.Destroy()
}

func (m *Manager) releaseCurrentSource() {
	if m.currentSource == nil {
		return
	}
	m.releaseSourceFiles()
	source, ok := m.currentSource.(*ext_data_control.ExtDataControlSourceV1)
	m.currentSource = nil
	if !ok {
		return
	}
	source.Destroy()
}

func readPipeTimeout(r *os.File, maxSize int64) []byte {
	done := make(chan []byte, 1)
	go func() {
		data, _ := io.ReadAll(io.LimitReader(r, maxSize+1))
		done <- data
	}()

	select {
	case data := <-done:
		return data
	case <-time.After(500 * time.Millisecond):
		return nil
	}
}

func (m *Manager) readAndStore(generation uint64, r *os.File, mimeType string, altR *os.File, altMime string) {
	defer r.Close()

	cfg := m.getConfig()

	altCh := make(chan []byte, 1)
	switch altR {
	case nil:
		altCh <- nil
	default:
		go func() {
			defer altR.Close()
			altCh <- readPipeTimeout(altR, cfg.MaxEntrySize)
		}()
	}

	data := readPipeTimeout(r, cfg.MaxEntrySize)
	altData := <-altCh

	if len(bytes.TrimSpace(altData)) == 0 || int64(len(altData)) > cfg.MaxEntrySize {
		altData, altMime = nil, ""
	}

	if len(data) == 0 || int64(len(data)) > cfg.MaxEntrySize {
		return
	}
	if generation != 0 {
		m.selectionReceived(generation, data, mimeType)
	}
	if len(bytes.TrimSpace(data)) == 0 {
		return
	}

	if !cfg.Disabled && m.hasDB() {
		m.storeClipboardEntry(data, mimeType, altData, altMime)
	}

	m.updateState()
	m.notifySubscribers()

	if len(data)+len(altData) >= largeEntryBytes {
		debug.FreeOSMemory()
	}
}

func (m *Manager) storeClipboardEntry(data []byte, mimeType string, altData []byte, altMime string) {
	if mimeType == "text/uri-list" {
		if imgData, imgMime, ok := m.tryReadImageFromURI(data); ok {
			data = imgData
			mimeType = imgMime
		}
	}

	entry := m.buildEntry(data, mimeType)
	entry.AltData = altData
	entry.AltMimeType = altMime

	if err := m.storeEntry(entry); err != nil {
		log.Errorf("Failed to store clipboard entry: %v", err)
	}
}

func (m *Manager) buildEntry(data []byte, mimeType string) Entry {
	entry := Entry{
		Data:      data,
		MimeType:  mimeType,
		Size:      len(data),
		Timestamp: time.Now(),
		IsImage:   m.isImageMimeType(mimeType),
	}

	switch {
	case entry.IsImage:
		entry.Preview = m.imagePreview(data, mimeType)
	case mimeType == "text/uri-list":
		entry.Preview, entry.IsImage = m.uriListPreview(data)
	default:
		entry.Preview = m.textPreview(data)
	}

	return entry
}

func (m *Manager) storeEntry(entry Entry) error {
	cfg := m.getConfig()
	if cfg.Disabled {
		return errTrackingDisabled
	}

	entry.Hash = computeHash(entry.Data)

	return m.writeHistory(func(w *historyWriter) error {
		if err := w.deleteUnpinnedWithHash(entry.Hash); err != nil {
			return err
		}

		id, err := w.nextID()
		if err != nil {
			return err
		}
		entry.ID = id

		if err := w.put(entry); err != nil {
			return err
		}
		return w.trim(cfg)
	})
}

func encodeEntry(e Entry) ([]byte, error) {
	buf := new(bytes.Buffer)

	binary.Write(buf, binary.BigEndian, e.ID)
	binary.Write(buf, binary.BigEndian, uint32(len(e.Data)))
	buf.Write(e.Data)
	binary.Write(buf, binary.BigEndian, uint32(len(e.MimeType)))
	buf.WriteString(e.MimeType)
	binary.Write(buf, binary.BigEndian, uint32(len(e.Preview)))
	buf.WriteString(e.Preview)
	binary.Write(buf, binary.BigEndian, int32(e.Size))
	binary.Write(buf, binary.BigEndian, e.Timestamp.UnixNano())
	if e.IsImage {
		buf.WriteByte(1)
	} else {
		buf.WriteByte(0)
	}
	binary.Write(buf, binary.BigEndian, e.Hash)
	if e.Pinned {
		buf.WriteByte(1)
	} else {
		buf.WriteByte(0)
	}
	if e.AltMimeType != "" {
		binary.Write(buf, binary.BigEndian, uint32(len(e.AltMimeType)))
		buf.WriteString(e.AltMimeType)
		binary.Write(buf, binary.BigEndian, uint32(len(e.AltData)))
		buf.Write(e.AltData)
	}

	return buf.Bytes(), nil
}

func decodeEntry(data []byte) (Entry, error) {
	return decodeEntryFields(data, true)
}

func decodeEntryMeta(data []byte) (Entry, error) {
	return decodeEntryFields(data, false)
}

type entryReader struct {
	truncated bool
	data      []byte
	off       int
}

func (r *entryReader) remaining() int {
	return len(r.data) - r.off
}

func (r *entryReader) next(n uint32) []byte {
	if uint64(n) > uint64(r.remaining()) {
		r.truncated = true
		r.off = len(r.data)
		return nil
	}
	size := int(n)
	b := r.data[r.off : r.off+size]
	r.off += size
	return b
}

func (r *entryReader) uint32() uint32 {
	b := r.next(4)
	if len(b) < 4 {
		return 0
	}
	return binary.BigEndian.Uint32(b)
}

func (r *entryReader) uint64() uint64 {
	b := r.next(8)
	if len(b) < 8 {
		return 0
	}
	return binary.BigEndian.Uint64(b)
}

func (r *entryReader) byte() byte {
	b := r.next(1)
	if len(b) < 1 {
		return 0
	}
	return b[0]
}

func (r *entryReader) bytes(withData bool) []byte {
	b := r.next(r.uint32())
	if !withData {
		return nil
	}
	return slices.Clone(b)
}

// A truncated alternate offer must not hide a pin in the intact header.
func (r *entryReader) header(withData bool) (Entry, bool) {
	var e Entry

	e.ID = r.uint64()
	e.Data = r.bytes(withData)
	e.MimeType = string(r.next(r.uint32()))
	e.Preview = string(r.next(r.uint32()))
	e.Size = int(int32(r.uint32()))

	timestamp := int64(r.uint64())
	// Rows written before the switch to nanosecond precision hold seconds;
	// no second-resolution stamp reaches 1e12 until the year 33658.
	if timestamp < 1e12 {
		e.Timestamp = time.Unix(timestamp, 0)
	} else {
		e.Timestamp = time.Unix(0, timestamp)
	}

	image := r.byte()
	e.IsImage = image == 1

	// A complete legacy record ends after the image flag or the hash.
	// Any optional field that starts must also fit in the record.
	if r.remaining() > 0 {
		e.Hash = r.uint64()
	}

	var pinned byte
	if r.remaining() > 0 {
		pinned = r.byte()
		e.Pinned = pinned == 1
	}
	return e, !r.truncated && image <= 1 && pinned <= 1 && e.Size >= 0
}

func decodeEntryFields(data []byte, withData bool) (Entry, error) {
	r := &entryReader{data: data}
	e, ok := r.header(withData)
	if !ok {
		return Entry{}, errInvalidEntry
	}
	if r.remaining() > 0 {
		e.AltMimeType = string(r.next(r.uint32()))
		e.AltData = r.bytes(withData)
		if e.AltMimeType == "" {
			return Entry{}, errInvalidEntry
		}
	}
	if r.truncated || r.remaining() != 0 {
		return Entry{}, errInvalidEntry
	}
	return e, nil
}

var errInvalidEntry = errors.New("incomplete or unsupported clipboard entry")

func entryAt(id uint64, raw []byte) (Entry, error) {
	entry, err := decodeEntry(raw)
	if err != nil {
		return Entry{}, err
	}
	if id == 0 || entry.ID != id {
		return Entry{}, errInvalidEntry
	}
	return entry, nil
}

func matchesEntryID(key []byte, id uint64) bool {
	return id != 0 && len(key) == 8 && binary.BigEndian.Uint64(key) == id
}

func itob(v uint64) []byte {
	b := make([]byte, 8)
	binary.BigEndian.PutUint64(b, v)
	return b
}

func computeHash(data []byte) uint64 {
	h := fnv.New64a()
	h.Write(data)
	return h.Sum64()
}

func extractHash(data []byte) uint64 {
	buf := bytes.NewReader(data)
	if _, err := buf.Seek(8, io.SeekStart); err != nil {
		return 0
	}
	for range 3 { // data, mime type, preview
		var length uint32
		if binary.Read(buf, binary.BigEndian, &length) != nil {
			return 0
		}
		if _, err := buf.Seek(int64(length), io.SeekCurrent); err != nil {
			return 0
		}
	}
	if _, err := buf.Seek(4+8+1, io.SeekCurrent); err != nil { // size, timestamp, isImage
		return 0
	}
	var hash uint64
	if binary.Read(buf, binary.BigEndian, &hash) != nil {
		return 0
	}
	return hash
}

func (m *Manager) hasSensitiveMimeType(mimes []string) bool {
	return slices.ContainsFunc(mimes, func(mime string) bool {
		return slices.Contains(sensitiveMimeTypes, mime)
	})
}

func (m *Manager) selectMimeType(mimes []string) string {
	preferredTypes := []string{
		"text/uri-list",
		"image/png",
		"image/jpeg",
		"image/gif",
		"image/bmp",
		"image/tiff",
		"text/plain;charset=utf-8",
		"text/plain",
		"UTF8_STRING",
		"STRING",
		"TEXT",
	}

	for _, pref := range preferredTypes {
		for _, mime := range mimes {
			if mime == pref {
				return mime
			}
		}
	}

	// Skip useless MIME types when falling back
	for _, mime := range mimes {
		switch mime {
		case "application/vnd.portal.filetransfer":
			continue
		default:
			return mime
		}
	}

	return ""
}

var altTextMimeTypes = []string{
	"text/plain;charset=utf-8",
	"text/plain",
	"UTF8_STRING",
	"STRING",
	"TEXT",
}

func selectAltTextMimeType(mimes []string) string {
	for _, pref := range altTextMimeTypes {
		if slices.Contains(mimes, pref) {
			return pref
		}
	}
	return ""
}

func isTextMimeType(mime string) bool {
	if mime == "" || strings.HasPrefix(mime, "text/plain") {
		return true
	}
	return slices.Contains(altTextMimeTypes, mime)
}

func (m *Manager) isImageMimeType(mime string) bool {
	return strings.HasPrefix(mime, "image/")
}

func (m *Manager) textPreview(data []byte) string {
	text := string(data)
	text = strings.TrimSpace(text)
	text = strings.Join(strings.Fields(text), " ")

	if len(text) > 100 {
		return text[:100] + "…"
	}
	return text
}

func (m *Manager) imagePreview(data []byte, format string) string {
	config, imgFmt, err := image.DecodeConfig(bytes.NewReader(data))
	if err != nil {
		return fmt.Sprintf("[[ image %s %s ]]", sizeStr(len(data)), format)
	}
	return fmt.Sprintf("[[ image %s %s %dx%d ]]", sizeStr(len(data)), imgFmt, config.Width, config.Height)
}

// URI convention: what we store and what we offer on the clipboard are always
// percent-encoded file:// URIs; every read path decodes exactly once through
// pathFromFileURI, so encode and decode stay a true round-trip.
func encodeFileURI(path string) string {
	return (&url.URL{Scheme: "file", Path: path}).String()
}

// pathFromFileURI strips the file:// prefix and decodes once. A raw "%" that
// was never encoded (invalid escape) falls back to the raw remainder rather
// than mangling a real path.
func pathFromFileURI(uri string) string {
	path, ok := strings.CutPrefix(uri, "file://")
	if !ok {
		return ""
	}
	if decoded, err := url.PathUnescape(path); err == nil {
		return decoded
	}
	return path
}

func (m *Manager) uriListPreview(data []byte) (string, bool) {
	text := strings.TrimSpace(string(data))
	uris := strings.Split(text, "\r\n")
	if len(uris) == 0 {
		uris = strings.Split(text, "\n")
	}

	if len(uris) > 1 {
		return fmt.Sprintf("[[ %d files ]]", len(uris)), false
	}

	if len(uris) == 1 && strings.HasPrefix(uris[0], "file://") {
		filePath := pathFromFileURI(uris[0])
		info, err := os.Stat(filePath)
		if err != nil || info.IsDir() {
			return m.textPreview(data), false
		}

		if imgData, err := readRegularFile(filePath, m.getConfig().MaxEntrySize); err == nil {
			if config, imgFmt, err := image.DecodeConfig(bytes.NewReader(imgData)); err == nil {
				return fmt.Sprintf("[[ file %s %s %dx%d ]]", filepath.Base(filePath), imgFmt, config.Width, config.Height), true
			}
		}
		return fmt.Sprintf("[[ file %s ]]", filepath.Base(filePath)), false
	}

	return m.textPreview(data), false
}

// errNotInline: nicht einlesen, nur auf die Datei verweisen.
var errNotInline = errors.New("not a regular file within the size limit")

// readRegularFile liest höchstens limit Bytes. Den Pfad nennt das Programm, das kopiert hat:
// /dev/zero meldet die Grösse 0 und endet nie, eine Pipe ohne Schreiber blockiert schon beim Öffnen.
func readRegularFile(path string, limit int64) ([]byte, error) {
	info, err := os.Stat(path)
	if err != nil {
		return nil, err
	}
	if !info.Mode().IsRegular() || info.Size() > limit {
		return nil, errNotInline
	}
	file, err := os.OpenFile(path, os.O_RDONLY|syscall.O_NONBLOCK, 0)
	if err != nil {
		return nil, err
	}
	defer file.Close()
	if info, err = file.Stat(); err != nil {
		return nil, err
	}
	if !info.Mode().IsRegular() {
		return nil, errNotInline
	}
	data, err := io.ReadAll(io.LimitReader(file, limit+1))
	if err != nil {
		return nil, err
	}
	if int64(len(data)) > limit {
		return nil, errNotInline
	}
	return data, nil
}

func (m *Manager) tryReadImageFromURI(data []byte) ([]byte, string, bool) {
	text := strings.TrimSpace(string(data))
	uris := strings.Split(text, "\r\n")
	if len(uris) == 0 {
		uris = strings.Split(text, "\n")
	}

	if len(uris) != 1 || !strings.HasPrefix(uris[0], "file://") {
		return nil, "", false
	}

	imgData, err := readRegularFile(pathFromFileURI(uris[0]), m.getConfig().MaxEntrySize)
	if err != nil {
		return nil, "", false
	}

	_, imgFmt, err := image.DecodeConfig(bytes.NewReader(imgData))
	if err != nil {
		return nil, "", false
	}

	return imgData, "image/" + imgFmt, true
}

func sizeStr(size int) string {
	units := []string{"B", "KiB", "MiB"}
	var i int
	fsize := float64(size)
	for fsize >= 1024 && i < len(units)-1 {
		fsize /= 1024
		i++
	}
	return fmt.Sprintf("%.0f %s", fsize, units[i])
}

func (m *Manager) updateState() {
	newState := &State{}
	m.readHistory(func(h *historyIndex) {
		newState.Revision = h.revision
		newState.HistoryCount = len(h.recent)
		newState.PinnedCount = len(h.pinned)
		if newest := h.newest(); newest != nil {
			current := newest.entry()
			newState.Current = &current
		}
	})

	m.stateMutex.Lock()
	if m.state == nil || newState.Revision >= m.state.Revision {
		newState.Enabled = m.alive
		m.state = newState
	}
	m.stateMutex.Unlock()
}

func (m *Manager) notifier() {
	defer m.notifierWg.Done()

	for range m.dirty {
		state := m.GetState()

		if m.lastState != nil && stateEqual(m.lastState, &state) {
			continue
		}

		m.lastState = &state

		// Unsubscribe schliesst unter der Schreibsperre. Bis zum
		// nicht blockierenden Senden die Lesesperre behalten.
		m.subMutex.RLock()
		for _, ch := range m.subscribers {
			select {
			case ch <- state:
			default:
			}
		}
		m.subMutex.RUnlock()
	}
}

func stateEqual(a, b *State) bool {
	if a == nil || b == nil {
		return false
	}
	return a.Enabled == b.Enabled && a.Revision == b.Revision
}

func (m *Manager) GetHistory() []Entry {
	return m.Search(SearchParams{Limit: -1}).Entries
}

func (m *Manager) GetEntry(id uint64) (*Entry, error) {
	if !m.hasDB() {
		return nil, fmt.Errorf("database not available")
	}

	var entry Entry
	var found bool

	err := m.dbView(func(tx *bolt.Tx) error {
		b := tx.Bucket([]byte("clipboard"))
		if b == nil {
			return nil
		}
		v := b.Get(itob(id))
		if v == nil {
			return nil
		}

		var err error
		entry, err = entryAt(id, v)
		if err != nil {
			return err
		}
		found = true
		return nil
	})

	if err != nil {
		return nil, err
	}
	if !found {
		return nil, errEntryNotFound
	}

	return &entry, nil
}

func (m *Manager) DeleteEntry(id uint64) error {
	err := m.deleteHistory(func(w *historyWriter) error {
		return w.delete(id)
	})

	if err == nil {
		m.updateState()
		m.notifySubscribers()
	}

	return err
}

// DeleteEntries removes several entries in one transaction and reports how many
// were actually deleted. Pinned entries are skipped: a bulk delete must never be
// able to take out saved items.
func (m *Manager) DeleteEntries(ids []uint64) (int, error) {
	if len(ids) == 0 {
		return 0, nil
	}

	wanted := make(map[uint64]struct{}, len(ids))
	for _, id := range ids {
		wanted[id] = struct{}{}
	}

	return m.deleteUnpinnedWhere(func(e *entryMeta, _ *bolt.Bucket) bool {
		_, ok := wanted[e.id]
		return ok
	})
}

func (m *Manager) DeleteMatching(params SearchParams) (int, error) {
	return m.deleteUnpinnedWhere(params.matcher(m.getConfig().AutoClearDays))
}

func (m *Manager) deleteUnpinnedWhere(pred entryMatcher) (int, error) {
	deleted := 0
	err := m.deleteHistory(func(w *historyWriter) error {
		var err error
		deleted, err = w.deleteWhere(func(e *entryMeta) bool {
			return !e.pinned && pred(e, w.b)
		})
		return err
	})
	if err != nil {
		return 0, err
	}

	if deleted > 0 {
		m.updateState()
		m.notifySubscribers()
	}

	return deleted, nil
}

func (m *Manager) TouchEntry(id uint64) error {
	// storeEntry would dedupe the row against itself and hand out a fresh
	// sequence number, invalidating the id the UI is still holding.
	err := m.writeHistory(func(w *historyWriter) error {
		entry, err := w.get(id)
		if err != nil {
			return err
		}
		entry.Timestamp = time.Now()
		return w.put(entry)
	})
	if err != nil {
		return err
	}

	m.updateState()
	m.notifySubscribers()

	return nil
}

func (m *Manager) CreateHistoryEntryFromPinned(pinnedEntry *Entry) error {
	if !m.hasDB() {
		return fmt.Errorf("database not available")
	}

	// Create a new unpinned entry with the same data
	newEntry := Entry{
		Data:        pinnedEntry.Data,
		MimeType:    pinnedEntry.MimeType,
		Size:        pinnedEntry.Size,
		Timestamp:   time.Now(),
		IsImage:     pinnedEntry.IsImage,
		Preview:     pinnedEntry.Preview,
		Pinned:      false,
		AltData:     pinnedEntry.AltData,
		AltMimeType: pinnedEntry.AltMimeType,
	}

	if err := m.storeEntry(newEntry); err != nil {
		return err
	}

	m.updateState()
	m.notifySubscribers()

	return nil
}

func (m *Manager) ClearHistory() error {
	h := &m.history
	h.mu.Lock()
	if !h.loaded {
		m.loadHistoryLocked()
	}
	ersetzt, err := m.ersetzen(func(name, key, raw []byte) bool {
		if !bytes.Equal(name, bucketName) {
			return true
		}
		// Bei einer beschädigten Zweitfassung oder einer nur im Index
		// erkennbaren Markierung den ursprünglichen Eintrag bewahren.
		e, _ := (&entryReader{data: raw}).header(false)
		return e.Pinned || slices.ContainsFunc(h.pinned, func(p entryMeta) bool { return matchesEntryID(key, p.id) })
	})
	if ersetzt {
		h.recent = nil
		h.mimes = nil
		h.revision++
	}
	h.mu.Unlock()
	if ersetzt {
		err = m.afterDeletion(err)
		m.updateState()
		m.notifySubscribers()
	}
	return err
}

func (m *Manager) ersetzen(behalten verlauf.Auswahl) (bool, error) {
	m.dbMu.Lock()
	defer m.dbMu.Unlock()
	return verlauf.Ersetzen(&m.db, m.dbPath, &m.dbFile, behalten, nil)
}

var (
	errSelectionUnavailable = errors.New("clipboard selection unavailable: tracking disabled or no data control protocol")
	errTrackingDisabled     = errors.New("clipboard tracking disabled")
)

// A disabled manager still serves copy requests; failing here lets callers
// such as alpe-dienst screenshot fall back to their own copy.
func (m *Manager) canTakeSelection() bool {
	return m.deviceBound.Load() && !m.getConfig().Disabled
}

func (m *Manager) SetClipboard(data []byte, mimeType string) error {
	if !m.canTakeSelection() {
		return errSelectionUnavailable
	}
	if int64(len(data)) > m.getConfig().MaxEntrySize {
		return fmt.Errorf("data too large")
	}

	dataCopy := make([]byte, len(data))
	copy(dataCopy, data)

	m.takeSelection(wlclipboard.ExpandOffers(dataCopy, mimeType))
	return nil
}

// SetClipboardEntry takes the selection serving the entry's primary
// representation plus its stored alternate, so history restores keep
// both the text and image sides pasteable.
func (m *Manager) SetClipboardEntry(entry *Entry) error {
	if !m.canTakeSelection() {
		return errSelectionUnavailable
	}
	if int64(len(entry.Data)) > m.getConfig().MaxEntrySize {
		return fmt.Errorf("data too large")
	}

	offers := wlclipboard.ExpandOffers(slices.Clone(entry.Data), entry.MimeType)
	if entry.AltMimeType != "" {
		offers = append(offers, wlclipboard.ExpandOffers(slices.Clone(entry.AltData), entry.AltMimeType)...)
	}

	m.takeSelection(offers)
	return nil
}

const selectionWriteTimeout = 30 * time.Second

// Runs off the shared dispatcher: a receiver that never drains its pipe
// would otherwise stall every Wayland event in the daemon.
func writeSelection(fd int, data []byte, timeout time.Duration) {
	_ = syscall.SetNonblock(fd, true)
	file := os.NewFile(uintptr(fd), "clipboard-pipe")
	defer file.Close()

	_ = file.SetWriteDeadline(time.Now().Add(timeout))
	if _, err := file.Write(data); err != nil {
		log.Errorf("Failed to write clipboard data: %v", err)
	}
}

// takeSelection makes the daemon the selection owner, serving the given
// offers until another client claims the clipboard.
func (m *Manager) takeSelection(offers []wlclipboard.Offer) {
	finish := m.reserveFiles(offers)
	m.post(func() {
		accepted := false
		defer func() { finish(accepted) }()
		if m.dataControlMgr == nil || m.dataDevice == nil {
			log.Error("Data control manager or device not initialized")
			return
		}

		dataMgr := m.dataControlMgr.(*ext_data_control.ExtDataControlManagerV1)

		source, err := dataMgr.CreateDataSource()
		if err != nil {
			log.Errorf("Failed to create data source: %v", err)
			return
		}

		offerData := make(map[string][]byte, len(offers))
		for _, offer := range offers {
			if err := source.Offer(offer.MimeType); err != nil {
				log.Errorf("Failed to offer %s: %v", offer.MimeType, err)
				return
			}
			offerData[offer.MimeType] = offer.Data
		}

		source.SetSendHandler(func(e ext_data_control.ExtDataControlSourceV1SendEvent) {
			data, ok := offerData[e.MimeType]
			if !ok {
				syscall.Close(e.Fd)
				return
			}
			go writeSelection(e.Fd, data, selectionWriteTimeout)
		})

		source.SetCancelledHandler(func(e ext_data_control.ExtDataControlSourceV1CancelledEvent) {
			if source == m.currentSource {
				m.releaseSourceFiles()
				m.ownerLock.Lock()
				m.isOwner = false
				m.ownerLock.Unlock()
			}
		})

		m.releaseCurrentSource()
		m.currentSource = source

		m.ownerLock.Lock()
		m.isOwner = true
		m.ownerLock.Unlock()

		device := m.dataDevice.(*ext_data_control.ExtDataControlDeviceV1)
		if err := device.SetSelection(source); err != nil {
			m.ownerLock.Lock()
			m.isOwner = false
			m.ownerLock.Unlock()
			log.Errorf("Failed to set selection: %v", err)
			return
		}
		accepted = true
	})
}

func (m *Manager) CopyText(text string) error {
	if err := m.SetClipboard([]byte(text), "text/plain;charset=utf-8"); err != nil {
		return err
	}

	entry := Entry{
		Data:      []byte(text),
		MimeType:  "text/plain;charset=utf-8",
		Size:      len(text),
		Timestamp: time.Now(),
		IsImage:   false,
		Preview:   m.textPreview([]byte(text)),
	}

	if err := m.storeEntry(entry); err != nil {
		log.Errorf("Failed to store clipboard entry: %v", err)
	}

	m.updateState()
	m.notifySubscribers()

	return nil
}

func (m *Manager) PasteText() (string, error) {
	history := m.GetHistory()
	if len(history) == 0 {
		return "", fmt.Errorf("no clipboard data available")
	}

	entry := history[0]

	fullEntry, err := m.GetEntry(entry.ID)
	if err != nil {
		return "", err
	}

	switch {
	case !fullEntry.IsImage:
		return string(fullEntry.Data), nil
	case fullEntry.AltMimeType != "":
		return string(fullEntry.AltData), nil
	default:
		return "", fmt.Errorf("clipboard contains image, not text")
	}
}

func (m *Manager) Close() {
	m.stateMutex.Lock()
	if !m.alive {
		m.stateMutex.Unlock()
		return
	}

	m.alive = false
	close(m.stopChan)

	close(m.dirty)
	m.stateMutex.Unlock()
	m.notifierWg.Wait()

	m.subMutex.Lock()
	for _, ch := range m.subscribers {
		close(ch)
	}
	m.subscribers = make(map[string]chan State)
	m.subMutex.Unlock()

	m.releaseCurrentSource()
	m.releaseDataDevice()

	if m.dataControlMgr != nil {
		mgr := m.dataControlMgr.(*ext_data_control.ExtDataControlManagerV1)
		mgr.Destroy()
	}

	if m.registry != nil {
		m.registry.Destroy()
	}

	m.CloseStore()
}

func (m *Manager) clearOldEntries(days int) error {
	cutoff := time.Now().AddDate(0, 0, -days).UnixNano()

	return m.deleteHistory(func(w *historyWriter) error {
		_, err := w.deleteWhere(func(e *entryMeta) bool {
			return !e.pinned && e.ts < cutoff
		})
		return err
	})
}

func (m *Manager) migrateHashes() error {
	if !m.hasDB() {
		return nil
	}

	var needsMigration bool
	if err := m.dbView(func(tx *bolt.Tx) error {
		b := tx.Bucket([]byte("clipboard"))
		if b == nil {
			return nil
		}
		c := b.Cursor()
		for k, v := c.First(); k != nil; k, v = c.Next() {
			if extractHash(v) == 0 {
				needsMigration = true
				return nil
			}
		}
		return nil
	}); err != nil {
		return err
	}

	if !needsMigration {
		return nil
	}

	log.Info("Migrating clipboard entries to add hashes...")

	return m.dbUpdate(func(tx *bolt.Tx) error {
		b := tx.Bucket([]byte("clipboard"))
		if b == nil {
			return nil
		}

		var updates []struct {
			key   []byte
			entry Entry
		}

		c := b.Cursor()
		for k, v := c.First(); k != nil; k, v = c.Next() {
			entry, err := decodeEntry(v)
			if err != nil || !matchesEntryID(k, entry.ID) {
				continue
			}
			if entry.Hash != 0 {
				continue
			}
			entry.Hash = computeHash(entry.Data)
			keyCopy := make([]byte, len(k))
			copy(keyCopy, k)
			updates = append(updates, struct {
				key   []byte
				entry Entry
			}{keyCopy, entry})
		}

		for _, u := range updates {
			encoded, err := encodeEntry(u.entry)
			if err != nil {
				continue
			}
			if err := b.Put(u.key, encoded); err != nil {
				return err
			}
		}

		log.Infof("Migrated %d clipboard entries", len(updates))
		return nil
	})
}

func (m *Manager) Search(params SearchParams) SearchResult {
	switch {
	case params.Limit == 0:
		params.Limit = 50
	case params.Limit < 0:
		params.Limit = math.MaxInt
	}
	params.Offset = max(params.Offset, 0)

	match := params.matcher(m.getConfig().AutoClearDays)
	result := SearchResult{Entries: []Entry{}}

	m.readHistory(func(h *historyIndex) {
		collect := func(b *bolt.Bucket) {
			h.eachNewest(params.Pinned, func(e *entryMeta) bool {
				if !match(e, b) {
					return true
				}
				if result.Total >= params.Offset && len(result.Entries) < params.Limit {
					result.Entries = append(result.Entries, e.entry())
				}
				result.Total++
				return true
			})
		}

		if !m.hasDB() || params.Query == "" {
			collect(nil)
			return
		}
		if err := m.dbView(func(tx *bolt.Tx) error {
			collect(tx.Bucket(bucketName))
			return nil
		}); err != nil {
			log.Errorf("Clipboard search failed: %v", err)
		}
	})

	result.HasMore = params.Offset+len(result.Entries) < result.Total
	return result
}

func (m *Manager) SetConfig(cfg Config) error {
	if err := SaveConfig(cfg); err != nil {
		return err
	}
	m.applyConfigChange(cfg)
	return nil
}

func (m *Manager) getConfig() Config {
	m.configMutex.RLock()
	defer m.configMutex.RUnlock()
	return m.config
}

func (m *Manager) watchConfig() {
	if m.configPath == "" {
		return
	}

	watcher, err := fsnotify.NewWatcher()
	if err != nil {
		log.Warnf("Failed to create config watcher: %v", err)
		return
	}
	defer watcher.Close()

	configDir := filepath.Dir(m.configPath)
	if err := watcher.Add(configDir); err != nil {
		log.Warnf("Failed to watch config directory: %v", err)
		return
	}

	for {
		select {
		case <-m.stopChan:
			return
		case event, ok := <-watcher.Events:
			if !ok {
				return
			}
			if event.Name != m.configPath {
				continue
			}
			if event.Op&(fsnotify.Write|fsnotify.Create) == 0 {
				continue
			}
			// os.WriteFile truncates first; parsing that empty read would
			// briefly reset every setting to its default.
			newCfg, err := readConfig()
			if err != nil {
				continue
			}
			m.applyConfigChange(newCfg)
		case err, ok := <-watcher.Errors:
			if !ok {
				return
			}
			log.Warnf("Config watcher error: %v", err)
		}
	}
}

func (m *Manager) applyConfigChange(newCfg Config) {
	m.configMutex.Lock()
	oldCfg := m.config
	m.config = newCfg
	m.configMutex.Unlock()

	if newCfg.Disabled != oldCfg.Disabled {
		log.Infof("Clipboard tracking disabled=%v", newCfg.Disabled)
		m.post(m.syncTracking)
	}

	m.updateState()
	m.notifySubscribers()
}

func (m *Manager) StoreData(data []byte, mimeType string) error {
	cfg := m.getConfig()

	if cfg.Disabled {
		return errTrackingDisabled
	}

	if !m.hasDB() {
		return fmt.Errorf("database not available")
	}

	if len(data) == 0 {
		return nil
	}

	if int64(len(data)) > cfg.MaxEntrySize {
		return fmt.Errorf("data too large")
	}

	if len(bytes.TrimSpace(data)) == 0 {
		return nil
	}

	if err := m.storeEntry(m.buildEntry(data, mimeType)); err != nil {
		return err
	}

	m.updateState()
	m.notifySubscribers()

	return nil
}

// Import stores many entries in one transaction. An entry keeps its timestamp
// and pin when given; a duplicate of a newer unpinned row is skipped.
func (m *Manager) Import(items []ImportEntry) (int, error) {
	cfg := m.getConfig()
	if cfg.Disabled {
		return 0, errTrackingDisabled
	}

	imported := 0
	err := m.writeHistory(func(w *historyWriter) error {
		newestByHash := make(map[uint64]int64, len(w.h.recent))
		for _, e := range w.h.recent {
			newestByHash[e.hash] = max(newestByHash[e.hash], e.ts)
		}
		keepByHash := make(map[uint64]uint64)

		for _, item := range items {
			if len(bytes.TrimSpace(item.Data)) == 0 || int64(len(item.Data)) > cfg.MaxEntrySize {
				continue
			}

			entry := m.buildEntry(item.Data, cmp.Or(item.MimeType, "text/plain;charset=utf-8"))
			entry.Hash = computeHash(entry.Data)
			if !item.Timestamp.IsZero() {
				entry.Timestamp = item.Timestamp
			}

			switch {
			case item.Pinned && w.h.hasPinnedHash(entry.Hash):
				continue
			case item.Pinned && len(w.h.pinned) < cfg.MaxPinned:
				entry.Pinned = true
			}

			ts := entry.Timestamp.UnixNano()
			if !entry.Pinned {
				if newest, ok := newestByHash[entry.Hash]; ok && newest >= ts {
					continue
				}
				newestByHash[entry.Hash] = ts
			}

			id, err := w.nextID()
			if err != nil {
				return err
			}
			entry.ID = id

			if err := w.appendUnordered(entry); err != nil {
				return err
			}
			if !entry.Pinned {
				keepByHash[entry.Hash] = id
			}
			imported++
		}

		if len(keepByHash) > 0 {
			if _, err := w.deleteWhere(func(e *entryMeta) bool {
				keep, ok := keepByHash[e.hash]
				return ok && !e.pinned && e.id != keep
			}); err != nil {
				return err
			}
		}

		w.h.sort()
		return w.trim(cfg)
	})
	if err != nil {
		return 0, err
	}

	if imported > 0 {
		m.updateState()
		m.notifySubscribers()
	}

	return imported, nil
}

func (m *Manager) GetEntries(ids []uint64) ([]Entry, error) {
	entries := make([]Entry, 0, len(ids))
	err := m.dbView(func(tx *bolt.Tx) error {
		b := tx.Bucket(bucketName)
		if b == nil {
			return nil
		}
		for _, id := range ids {
			v := b.Get(itob(id))
			if v == nil {
				continue
			}
			entry, err := entryAt(id, v)
			if err != nil {
				return err
			}
			entries = append(entries, entry)
		}
		return nil
	})
	return entries, err
}

// OpenStore opens the history without a Wayland connection, for CLI writes
// while no daemon holds the database lock.
func OpenStore() (*Manager, error) {
	dbPath, err := clipboardstore.GetDBPath()
	if err != nil {
		return nil, err
	}

	var dbFile verlauf.Datei
	db, err := verlauf.Oeffnen(dbPath, &dbFile, bucketName)
	if err != nil {
		return nil, err
	}

	return &Manager{config: LoadConfig(), db: db, dbFile: dbFile, dbPath: dbPath, selection: selectionFiles{unknown: true}}, nil
}

func (m *Manager) CloseStore() {
	m.dbMu.Lock()
	defer m.dbMu.Unlock()
	if m.db != nil {
		m.db.Close()
		m.db = nil
	}
}

func (m *Manager) PinEntry(id uint64) error {
	maxPinned := m.getConfig().MaxPinned

	err := m.writeHistory(func(w *historyWriter) error {
		entry, err := w.get(id)
		if err != nil {
			return err
		}

		if w.h.hasPinnedHash(entry.Hash) {
			return nil
		}

		if len(w.h.pinned) >= maxPinned {
			return fmt.Errorf("maximum pinned entries reached (%d)", maxPinned)
		}

		entry.Pinned = true
		return w.put(entry)
	})

	if err == nil {
		m.updateState()
		m.notifySubscribers()
	}

	return err
}

func (m *Manager) UnpinEntry(id uint64) error {
	err := m.writeHistory(func(w *historyWriter) error {
		entry, err := w.get(id)
		if err != nil {
			return fmt.Errorf("entry not found")
		}

		if entry.Pinned {
			var keepID uint64
			for _, e := range w.h.recent {
				if e.hash == entry.Hash {
					keepID = max(keepID, e.id)
				}
			}

			if keepID != 0 {
				if _, err := w.deleteWhere(func(e *entryMeta) bool {
					return !e.pinned && e.hash == entry.Hash && e.id != keepID
				}); err != nil {
					return err
				}
				return w.delete(id)
			}
		}

		entry.Pinned = false
		return w.put(entry)
	})

	if err == nil {
		m.updateState()
		m.notifySubscribers()
	}

	return err
}

func (m *Manager) EditEntry(id uint64, text string) error {
	data := []byte(text)
	mimeType := "text/plain;charset=utf-8"

	if len(bytes.TrimSpace(data)) == 0 {
		return fmt.Errorf("cannot save empty entry")
	}

	cfg := m.getConfig()
	if int64(len(data)) > cfg.MaxEntrySize {
		return fmt.Errorf("data too large")
	}

	newHash := computeHash(data)
	preview := m.textPreview(data)

	err := m.writeHistory(func(w *historyWriter) error {
		existing, err := w.get(id)
		if err != nil {
			return err
		}

		if existing.IsImage {
			return errors.New("cannot edit image entry")
		}

		if !isTextMimeType(existing.MimeType) {
			return errors.New("cannot edit non-text entry")
		}

		if err := w.delete(id); err != nil {
			return err
		}

		if err := w.deleteUnpinnedWithHash(newHash); err != nil {
			return err
		}

		if existing.Pinned && w.h.hasPinnedHash(newHash) {
			return nil
		}

		newID, err := w.nextID()
		if err != nil {
			return err
		}

		if err := w.put(Entry{
			ID:        newID,
			Data:      data,
			MimeType:  mimeType,
			Preview:   preview,
			Size:      len(data),
			Timestamp: time.Now(),
			Hash:      newHash,
			Pinned:    existing.Pinned,
		}); err != nil {
			return err
		}

		return w.trim(cfg)
	})

	if err == nil {
		if clipErr := m.SetClipboard(data, mimeType); clipErr != nil {
			log.Errorf("Failed to set clipboard selection: %v", clipErr)
		}
		m.updateState()
		m.notifySubscribers()
	}

	return err
}

func (m *Manager) GetPinnedEntries() []Entry {
	pinned := true
	return m.Search(SearchParams{Pinned: &pinned, Limit: -1}).Entries
}

func (m *Manager) GetPinnedCount() int {
	count := 0
	m.readHistory(func(h *historyIndex) {
		count = len(h.pinned)
	})
	return count
}

func (m *Manager) CopyFile(filePath string) error {
	if !m.canTakeSelection() {
		return errSelectionUnavailable
	}
	release := m.reserveFile(filePath)
	defer release()
	if _, err := os.Stat(filePath); err != nil {
		return fmt.Errorf("file not found: %w", err)
	}

	// Files over MaxEntrySize are no longer read into memory (this used to
	// fail the copy outright): the uri-list / plain path offers below let the
	// paste target read the file itself, and the image probe size-guards
	// internally.
	fileData, err := readRegularFile(filePath, m.getConfig().MaxEntrySize)
	if err != nil && !errors.Is(err, errNotInline) {
		return fmt.Errorf("read file: %w", err)
	}

	exportedPath, err := m.ExportFileForFlatpak(filePath)
	if err != nil {
		exportedPath = filePath
	}

	if imgData, imgMime, ok := m.tryReadImageFromURI([]byte(encodeFileURI(filePath))); ok {
		entry := Entry{
			Data:      imgData,
			MimeType:  imgMime,
			Size:      len(imgData),
			Timestamp: time.Now(),
			IsImage:   true,
			Preview:   m.imagePreview(imgData, imgMime),
		}
		if err := m.storeEntry(entry); err != nil {
			log.Errorf("Failed to store file entry: %v", err)
		}
	} else {
		entryData := fileData
		if entryData == nil {
			// Oversized: store the encoded URI instead of the body so the
			// entry can be restored through EntryToFile later.
			entryData = []byte(encodeFileURI(filePath) + "\r\n")
		}
		entry := Entry{
			Data:      entryData,
			MimeType:  "text/uri-list",
			Size:      len(entryData),
			Timestamp: time.Now(),
			IsImage:   false,
			Preview:   fmt.Sprintf("[[ file %s ]]", filepath.Base(filePath)),
		}
		if err := m.storeEntry(entry); err != nil {
			log.Errorf("Failed to store file entry: %v", err)
		}
	}

	m.updateState()
	m.notifySubscribers()

	m.takeSelection(clipboardstore.FileOffers(exportedPath, filePath, fileData))
	return nil
}

func (m *Manager) EntryToFile(entry *Entry) string {
	switch {
	case entry.MimeType == "text/uri-list":
		data := strings.TrimSpace(string(entry.Data))
		lines := strings.Split(data, "\n")
		if len(lines) == 0 {
			return ""
		}
		uri := strings.TrimSuffix(strings.TrimSpace(lines[0]), "\r")
		if strings.HasPrefix(uri, "file://") {
			return pathFromFileURI(uri)
		}
	case entry.IsImage:
		filePath, err := clipboardstore.SaveExport(imageExt(entry.MimeType), entry.Data)
		if err != nil {
			return ""
		}
		return filePath
	}
	return ""
}

var safeImageSubtype = regexp.MustCompile(`^[A-Za-z0-9][A-Za-z0-9.+-]{0,31}$`)

// imageExt: Den Typ nennt das Programm, das kopiert hat, wörtlich, auch eines aus einer Sandbox.
// Was kein schlichter Name ist, wird deshalb nie Teil des Pfads.
func imageExt(mimeType string) string {
	if subtype, ok := strings.CutPrefix(mimeType, "image/"); ok && safeImageSubtype.MatchString(subtype) {
		return "." + subtype
	}
	return ".png"
}

func (m *Manager) dbusConnForFlatpak() (*dbus.Conn, error) {
	m.dbusConnMutex.Lock()
	defer m.dbusConnMutex.Unlock()

	if m.dbusConn != nil {
		return m.dbusConn, nil
	}

	conn, err := dbus.SessionBus()
	if err != nil {
		return nil, fmt.Errorf("connect session bus: %w", err)
	}
	if !conn.SupportsUnixFDs() {
		return nil, fmt.Errorf("D-Bus connection does not support Unix FD passing")
	}
	m.dbusConn = conn
	return conn, nil
}

func (m *Manager) ExportFileForFlatpak(filePath string) (string, error) {
	info, err := os.Stat(filePath)
	if err != nil {
		return "", fmt.Errorf("file not found: %w", err)
	}
	// Eine Pipe ohne Schreiber blockiert schon beim Öffnen.
	if !info.Mode().IsRegular() && !info.IsDir() {
		return "", errNotInline
	}

	dbusConn, err := m.dbusConnForFlatpak()
	if err != nil {
		return "", err
	}

	file, err := os.Open(filePath)
	if err != nil {
		return "", fmt.Errorf("open file: %w", err)
	}
	fd := int(file.Fd())

	portal := dbusConn.Object("org.freedesktop.portal.Documents", "/org/freedesktop/portal/documents")

	var docIds []string
	var extra map[string]dbus.Variant
	flags := uint32(0)

	err = portal.Call(
		"org.freedesktop.portal.Documents.AddFull",
		0,
		[]dbus.UnixFD{dbus.UnixFD(fd)},
		flags,
		"",
		[]string{},
	).Store(&docIds, &extra)

	file.Close()

	if err != nil {
		return "", fmt.Errorf("AddFull: %w", err)
	}

	if len(docIds) == 0 {
		return "", fmt.Errorf("no doc IDs returned")
	}

	docId := docIds[0]

	for _, app := range getInstalledFlatpaks() {
		_ = portal.Call(
			"org.freedesktop.portal.Documents.GrantPermissions",
			0,
			docId,
			app,
			[]string{"read"},
		).Err
	}

	uid := os.Getuid()
	basename := filepath.Base(filePath)
	exportedPath := fmt.Sprintf("/run/user/%d/doc/%s/%s", uid, docId, basename)

	return exportedPath, nil
}

func getInstalledFlatpaks() []string {
	out, err := exec.Command("flatpak", "list", "--app", "--columns=application").Output()
	if err != nil {
		return nil
	}

	var apps []string
	for line := range strings.SplitSeq(strings.TrimSpace(string(out)), "\n") {
		if app := strings.TrimSpace(line); app != "" {
			apps = append(apps, app)
		}
	}
	return apps
}
