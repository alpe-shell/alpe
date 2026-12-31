package clipboard

import (
	"bytes"
	"errors"
	"os"
	"path/filepath"
	"regexp"
	"strconv"
	"strings"
	"syscall"
	"time"

	bolt "go.etcd.io/bbolt"
	"golang.org/x/sys/unix"

	clipboardstore "github.com/alpe-shell/alpe/core/internal/clipboard"
	"github.com/alpe-shell/alpe/core/internal/verlauf"
)

var (
	portalPath = regexp.MustCompile("^/run/user/[0-9]+/doc/(by-app/[^/]+/)?[^/]+/[^/]+$")
	exportName = regexp.MustCompile("^[1-9][0-9]{18}[.][A-Za-z0-9][A-Za-z0-9._+-]{0,31}$")
	pngName    = regexp.MustCompile("^[0-9]{19}[.]png$")
	mediaExt   = regexp.MustCompile("(?i)^[.](png|jpe?g|gif|webp|bmp|tiff?|svg([+]xml)?|avif|heic|heif|ico|x-xcf|mp4|webm|mov|m4v|mkv|avi)$")
)

type exportNames map[string]bool

func isFileList(mime string) bool {
	return mime == "text/uri-list" || mime == "x-special/gnome-copied-files"
}

// Nur beim Dokumentenportal ersetzt ein anderer Ordner den ursprünglichen
// Pfad. Gleichnamige Bilder in fremden Ordnern sind eigene Dateien.
func (names exportNames) remember(path string) bool {
	portal := portalPath.MatchString(path) && filepath.Clean(path) == path
	base := filepath.Base(path)
	if !exportName.MatchString(base) {
		return portal
	}
	if !portal {
		dir, err := clipboardstore.CachePath()
		if err != nil {
			return false
		}
		if filepath.Dir(path) != dir {
			// Nur den konfigurierten Elternordner auflösen, niemals
			// einen beliebigen Pfad aus der Zwischenablage.
			parent, err := filepath.EvalSymlinks(filepath.Dir(dir))
			if err != nil || filepath.Dir(path) != filepath.Join(parent, filepath.Base(dir)) {
				return false
			}
		}
	}
	names[strings.Clone(base)] = true
	return true
}

func (names exportNames) addPath(path string) error {
	if !filepath.IsAbs(path) || strings.ContainsRune(path, 0) || names.remember(path) {
		return nil
	}
	// Auch ein anders benannter Verweis kann eine Bildkopie benutzen.
	// O_PATH und O_NOFOLLOW liefern den Verweis selbst. Ein weiterer
	// Verweis in einem Elternordner verhindert die Bereinigung.
	fd, err := unix.Openat2(unix.AT_FDCWD, path, &unix.OpenHow{
		Flags: unix.O_CLOEXEC | unix.O_PATH | unix.O_NOFOLLOW, Resolve: unix.RESOLVE_NO_SYMLINKS,
	})
	if errors.Is(err, unix.ENOENT) || errors.Is(err, unix.ENOTDIR) {
		return nil
	}
	if err != nil {
		return err
	}
	defer unix.Close(fd)
	var buf [unix.PathMax]byte
	n, err := unix.Readlinkat(fd, "", buf[:])
	if errors.Is(err, unix.ENOENT) || errors.Is(err, unix.EINVAL) {
		return nil
	}
	if err != nil || n == len(buf) {
		return verlauf.Teilweise
	}
	target := string(buf[:n])
	if !filepath.IsAbs(target) {
		target = filepath.Join(filepath.Dir(path), target)
	}
	if !exportName.MatchString(filepath.Base(target)) || !names.remember(target) {
		// Eine mögliche Verweiskette nicht verfolgen.
		return verlauf.Teilweise
	}
	return nil
}

func (names exportNames) add(data []byte, mime string) error {
	if !isFileList(mime) && !isTextMimeType(mime) {
		return nil
	}
	for line := range bytes.Lines(data) {
		line = bytes.TrimSpace(line)
		if !bytes.HasPrefix(line, []byte("file://")) && !bytes.HasPrefix(line, []byte("/")) {
			continue
		}
		if len(line) > 3*unix.PathMax {
			continue
		}
		path := string(line)
		// Bei reinem Text genügt der Vergleich. Beliebiger kopierter Text
		// darf keine Zugriffe auf Pfade im Dateisystem auslösen.
		if !isFileList(mime) && !strings.HasPrefix(path, "file://") {
			names.remember(path)
			continue
		}
		if strings.HasPrefix(path, "file://localhost/") {
			path = "file://" + strings.TrimPrefix(path, "file://localhost")
		}
		if strings.HasPrefix(path, "file://") {
			path = pathFromFileURI(path)
		}
		if err := names.addPath(path); err != nil {
			return err
		}
	}
	return nil
}

// Der Suchindex sieht abgelaufene und beschädigte Zeilen nicht. Auch die
// zweite Darstellung eines Eintrags kann eine Datei noch benötigen.
func (names exportNames) read(tx *bolt.Tx) error {
	b := tx.Bucket(bucketName)
	if b == nil {
		return verlauf.Teilweise
	}
	return b.ForEach(func(key, raw []byte) error {
		meta, err := decodeEntryMeta(raw)
		if err != nil || !matchesEntryID(key, meta.ID) {
			return errInvalidEntry
		}
		main := isFileList(meta.MimeType) || isTextMimeType(meta.MimeType)
		alt := meta.AltMimeType != "" && (isFileList(meta.AltMimeType) || isTextMimeType(meta.AltMimeType))
		if !main && !alt {
			return nil
		}
		e, err := decodeEntry(raw)
		if err != nil {
			return err
		}
		if err := names.add(e.Data, e.MimeType); err != nil {
			return err
		}
		return names.add(e.AltData, e.AltMimeType)
	})
}

func privateFile(st *unix.Stat_t) bool {
	// Die frühere Vorgabe 0644 unterliegt der umask, etwa 0027 für 0640.
	mode := st.Mode & 07777
	return st.Mode&unix.S_IFMT == unix.S_IFREG && mode&^0044 == 0600 && st.Nlink == 1 && st.Uid == uint32(os.Geteuid())
}

func ownedExport(fd int, name string, st *unix.Stat_t) (bool, error) {
	var label [256]byte
	n, err := unix.Fgetxattr(fd, clipboardstore.ExportAttribute, label[:])
	if err == nil {
		if bytes.Equal(label[:n], clipboardstore.ExportMark(name, st)) {
			return true, nil
		}
		// Eine persönliche Bearbeitung verliert ihre Zuordnung. Nicht
		// zusätzlich wie eine unmarkierte alte Kopie behandeln.
		return false, verlauf.Teilweise
	}
	if err != unix.ENODATA && err != unix.ENOTSUP {
		return false, err
	}
	if !mediaExt.MatchString(name[19:]) {
		return false, nil
	}
	// Frühere Fassungen bildeten den Namen unmittelbar vor WriteFile.
	// Die grobe Zeit des Dateisystems kann der Uhr des Dienstes leicht
	// nachgehen. Ein später ersetztes Bild möglichst auch dann erkennen,
	// wenn die Änderungszeit noch in das Schreibfenster fällt.
	stamp, err := strconv.ParseInt(name[:19], 10, 64)
	if err != nil || name[19:] != ".png" {
		return false, verlauf.Teilweise
	}
	start := time.Unix(0, stamp)
	passt := func(zeit time.Time) bool {
		dauer := zeit.Sub(start)
		return dauer >= -4*time.Millisecond && dauer <= 2*time.Second
	}
	if !passt(time.Unix(st.Mtim.Sec, st.Mtim.Nsec)) {
		return false, verlauf.Teilweise
	}
	var x unix.Statx_t
	if unix.Statx(fd, "", unix.AT_EMPTY_PATH, unix.STATX_BTIME, &x) == nil && x.Mask&unix.STATX_BTIME != 0 {
		if !passt(time.Unix(x.Btime.Sec, int64(x.Btime.Nsec))) {
			return false, verlauf.Teilweise
		}
	}
	var kopf [8]byte
	if n, err := unix.Pread(fd, kopf[:], 0); err != nil || n != len(kopf) || string(kopf[:]) != "\x89PNG\r\n\x1a\n" {
		return false, verlauf.Teilweise
	}
	return true, nil
}

func sameExport(a, b unix.Stat_t) bool {
	return a.Dev == b.Dev && a.Ino == b.Ino && a.Ctim == b.Ctim && a.Mtim == b.Mtim && a.Size == b.Size && privateFile(&a)
}

// Öffnen und Entfernen immer relativ zum selben bereits geprüften Ordner.
func checkExport(dir int, name string, before unix.Stat_t, keep bool) (bool, error) {
	fd, err := unix.Openat(dir, name, unix.O_RDONLY|unix.O_NOFOLLOW|unix.O_NONBLOCK|unix.O_CLOEXEC, 0)
	if err != nil {
		return false, err
	}
	defer unix.Close(fd)
	var st, last unix.Stat_t
	if unix.Flock(fd, unix.LOCK_EX|unix.LOCK_NB) != nil || unix.Fstat(fd, &st) != nil || !sameExport(st, before) {
		return false, verlauf.Teilweise
	}
	if owned, err := ownedExport(fd, name, &st); !owned || keep {
		return false, err
	}
	if unix.Fstatat(dir, name, &last, unix.AT_SYMLINK_NOFOLLOW) != nil || !sameExport(last, before) {
		return false, verlauf.Teilweise
	}
	if err := unix.Unlinkat(dir, name, 0); err != nil {
		return false, err
	}
	return true, nil
}

// Ein geschützter Dateiname kann im eigenen Ordner ein Verweis sein.
// Nur den Verweistext lesen. Bleibt das Ziel ungewiss, keine Kopie
// entfernen. Das gilt auch für eine Kette innerhalb des Ordners.
func (names exportNames) protectLinks(fd int, path string, links exportNames, keep func(string) bool) error {
	for name := range links {
		if !keep(name) {
			continue
		}
		var buf [unix.PathMax]byte
		n, err := unix.Readlinkat(fd, name, buf[:])
		if err != nil || n == len(buf) {
			return verlauf.Teilweise
		}
		target := string(buf[:n])
		if !filepath.IsAbs(target) {
			target = filepath.Join(path, target)
		}
		if links[filepath.Base(target)] || !names.remember(target) {
			return verlauf.Teilweise
		}
	}
	return nil
}

// Die Schreibsperre umfasst auch das Prüfen der aktuellen Einträge. Erst
// nach dem Entfernen darf ein zweiter Dienst dieselbe Datenbank übernehmen.
func (m *Manager) cleanExports() (err error) {
	m.dbMu.Lock()
	defer m.dbMu.Unlock()
	if m.db == nil || m.dbFile.FileInfo == nil {
		return verlauf.Teilweise
	}
	defer func() {
		if recover() != nil {
			err = verlauf.Teilweise
		}
	}()
	defer armDBFaultPanics()()
	path := filepath.Dir(m.dbPath)
	fd, err := unix.Open(path, unix.O_RDONLY|unix.O_DIRECTORY|unix.O_CLOEXEC|unix.O_NOFOLLOW, 0)
	if err != nil {
		return verlauf.Teilweise
	}
	dir := os.NewFile(uintptr(fd), path)
	defer dir.Close()
	var db, folder unix.Stat_t
	info := m.dbFile.Sys().(*syscall.Stat_t)
	if unix.Fstat(fd, &folder) != nil || folder.Uid != uint32(os.Geteuid()) || folder.Mode&0022 != 0 ||
		unix.Fstatat(fd, filepath.Base(m.dbPath), &db, unix.AT_SYMLINK_NOFOLLOW) != nil ||
		db.Dev != info.Dev || db.Ino != info.Ino {
		return verlauf.Teilweise
	}
	files, err := dir.ReadDir(-1)
	if err != nil {
		return verlauf.Teilweise
	}
	var rest error
	candidates := make(map[string]unix.Stat_t)
	links := make(exportNames)
	for _, f := range files {
		recognised := exportName.MatchString(f.Name())
		if !recognised && !pngName.MatchString(f.Name()) {
			continue
		}
		var st unix.Stat_t
		if err := unix.Fstatat(fd, f.Name(), &st, unix.AT_SYMLINK_NOFOLLOW); err == unix.ENOENT {
			continue
		} else if err != nil {
			return verlauf.Teilweise
		}
		if st.Mode&unix.S_IFMT == unix.S_IFLNK {
			links[f.Name()] = true
		} else if recognised && privateFile(&st) {
			candidates[f.Name()] = st
		} else if st.Mode&unix.S_IFMT == unix.S_IFREG && pngName.MatchString(f.Name()) {
			// Auch nach einem Wechsel von Eigentümer, Rechten oder
			// Linkzahl kann die Datei noch persönliche Daten enthalten.
			rest = verlauf.Teilweise
		}
	}
	if len(candidates) == 0 {
		return rest
	}
	names := make(exportNames)
	if err := m.db.View(names.read); err != nil {
		return verlauf.Teilweise
	}
	disabled := m.getConfig().Disabled
	if disabled {
		data, mime, err := clipboardstore.CurrentFileList()
		if err != nil || names.add(data, mime) != nil {
			return verlauf.Teilweise
		}
	}
	s := &m.selection
	s.mu.Lock()
	if disabled != m.getConfig().Disabled {
		s.mu.Unlock()
		return verlauf.Teilweise
	}
	protected := func(name string) bool {
		return names[name] || s.reserved(name) || (!disabled && s.current[name])
	}
	if (!disabled && s.unknown) || names.protectLinks(fd, path, links, protected) != nil {
		s.mu.Unlock()
		return verlauf.Teilweise
	}
	changed := false
	for name, st := range candidates {
		keep := protected(name)
		if keep && !pngName.MatchString(name) {
			continue
		}
		removed, err := checkExport(fd, name, st, keep)
		if err != nil && !errors.Is(err, unix.ENOENT) {
			rest = verlauf.Teilweise
		}
		changed = changed || removed
	}
	s.mu.Unlock()
	if changed && dir.Sync() != nil {
		return verlauf.Unklar
	}
	return rest
}

func (m *Manager) afterDeletion(previous error) error {
	err := m.cleanExports()
	if previous == verlauf.Unklar || err == nil {
		return previous
	}
	if err == verlauf.Teilweise {
		return verlauf.MitBildresten(previous)
	}
	return err
}
