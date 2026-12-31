package clipboard

import (
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"time"

	"golang.org/x/sys/unix"
)

// Wo Dateiattribute verfügbar sind, lassen sich auch seltene Bildtypen
// eindeutig den eigenen Exporten zuordnen. Alte Kopien haben kein Attribut.
const ExportAttribute = "user.alpe.clipboard"

// ExportMark ändert sich, wenn am gleichen Ort ein neues oder bearbeitetes
// Bild gespeichert wurde. Der Inhalt selbst steht nie im Attribut.
func ExportMark(name string, st *unix.Stat_t) []byte {
	return []byte(fmt.Sprintf("%s %d %d %d %d", name, st.Ino, st.Size, st.Mtim.Sec, st.Mtim.Nsec))
}

var validExtension = regexp.MustCompile("^[.][A-Za-z0-9][A-Za-z0-9._+-]{0,31}$")

// SaveExport reserviert den Namen vor dem Schreiben. Frühere Aufrufe im
// gleichen Zeittakt und gleichnamige Verweise bleiben unangetastet.
func SaveExport(ext string, data []byte) (string, error) {
	return saveExport(time.Now().UnixNano(), ext, data)
}

func saveExport(stamp int64, ext string, data []byte) (string, error) {
	if !validExtension.MatchString(ext) {
		ext = ".bin"
	}
	dir, err := openCache()
	if err != nil {
		return "", err
	}
	defer dir.Close()
	for range 128 {
		name := fmt.Sprintf("%d%s", stamp, ext)
		fd, err := unix.Openat(int(dir.Fd()), name, unix.O_WRONLY|unix.O_CREAT|unix.O_EXCL|unix.O_CLOEXEC|unix.O_NOFOLLOW, 0600)
		if err == unix.EEXIST {
			stamp++
			continue
		}
		if err != nil {
			return "", err
		}
		f := os.NewFile(uintptr(fd), filepath.Join(dir.Name(), name))
		if err = unix.Flock(fd, unix.LOCK_EX|unix.LOCK_NB); err == nil {
			_, err = f.Write(data)
			var st unix.Stat_t
			if err == nil && unix.Fstat(fd, &st) == nil {
				_ = unix.Fsetxattr(fd, ExportAttribute, ExportMark(name, &st), 0)
			}
		}
		if err == nil {
			err = f.Sync()
		}
		if err != nil {
			var original, jetzt unix.Stat_t
			if unix.Fstat(fd, &original) == nil && unix.Fstatat(int(dir.Fd()), name, &jetzt, unix.AT_SYMLINK_NOFOLLOW) == nil &&
				original.Dev == jetzt.Dev && original.Ino == jetzt.Ino {
				_ = unix.Unlinkat(int(dir.Fd()), name, 0)
			}
		}
		if err := errors.Join(err, f.Close()); err != nil {
			return "", err
		}
		return f.Name(), nil
	}
	return "", errors.New("no free clipboard export name")
}
