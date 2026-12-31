package clipboard

import (
	"os"
	"path/filepath"

	"golang.org/x/sys/unix"

	"github.com/alpe-shell/alpe/core/internal/brand"
)

func GetDBPath() (string, error) {
	dir, err := openCache()
	if err != nil {
		return "", err
	}
	defer dir.Close()
	return filepath.Join(dir.Name(), "db"), nil
}

// CachePath behält die Schreibweise von früheren Dateiadressen bei.
// Der Benutzer kann den Cache oder den Programmordner verlegt haben.
func CachePath() (string, error) {
	cacheDir, err := os.UserCacheDir()
	if err != nil {
		homeDir, err := os.UserHomeDir()
		if err != nil {
			return "", err
		}
		cacheDir = filepath.Join(homeDir, ".cache")
	}
	return filepath.Join(cacheDir, brand.DirName, "clipboard"), nil
}

func openCache() (*os.File, error) {
	path, err := CachePath()
	if err != nil {
		return nil, err
	}
	parent := filepath.Dir(path)
	if err := os.MkdirAll(parent, 0700); err != nil {
		return nil, err
	}
	const flags = unix.O_RDONLY | unix.O_DIRECTORY | unix.O_CLOEXEC
	fd, err := unix.Open(parent, flags, 0)
	if err != nil {
		return nil, err
	}
	defer unix.Close(fd)
	name := filepath.Base(path)
	if err := unix.Mkdirat(fd, name, 0700); err != nil && err != unix.EEXIST {
		return nil, err
	}
	child, err := unix.Openat(fd, name, flags|unix.O_NOFOLLOW, 0)
	if err != nil {
		return nil, err
	}
	var info unix.Stat_t
	if unix.Fstat(child, &info) != nil || info.Uid != uint32(os.Geteuid()) {
		unix.Close(child)
		return nil, os.ErrPermission
	}
	if info.Mode&0077 != 0 {
		// Alte Ordner waren für alle lesbar. Keine entzogenen
		// Schreibrechte zurückgeben.
		if err := unix.Fchmod(child, info.Mode&0700); err != nil {
			unix.Close(child)
			return nil, err
		}
	}
	return os.NewFile(uintptr(child), path), nil
}
