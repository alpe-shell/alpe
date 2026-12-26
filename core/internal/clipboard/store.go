package clipboard

import (
	"github.com/alpe-shell/alpe/core/internal/brand"
	"os"
	"path/filepath"
)

func GetDBPath() (string, error) {
	cacheDir, err := os.UserCacheDir()
	if err != nil {
		homeDir, err := os.UserHomeDir()
		if err != nil {
			return "", err
		}
		cacheDir = filepath.Join(homeDir, ".cache")
	}

	// Den Verlauf aus ~/.cache/dms/clipboard holt «alpe umzug»; hier wird nichts verschoben.
	newDir := filepath.Join(cacheDir, brand.DirName, "clipboard")
	newPath := filepath.Join(newDir, "db")

	if err := os.MkdirAll(newDir, 0o700); err != nil {
		return "", err
	}
	// Ein Ordner, den es schon gab (aus dem Umzug oder von einer früheren Fassung), war für alle lesbar.
	if info, err := os.Lstat(newDir); err == nil && info.IsDir() && info.Mode().Perm()&0o077 != 0 {
		_ = os.Chmod(newDir, 0o700)
	}
	return newPath, nil
}
