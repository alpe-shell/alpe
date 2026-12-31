package backup

import (
	"os"
	"path/filepath"
	"testing"

	"github.com/stretchr/testify/require"
)

func TestCreateRejectsIncompleteBackup(t *testing.T) {
	home := setupConfigHome(t)
	dir := filepath.Join(home, "archives")
	require.NoError(t, os.Mkdir(dir, 0700))
	old := filepath.Join(dir, "previous.tar.gz")
	require.NoError(t, Create(old))
	original, err := os.ReadFile(old)
	require.NoError(t, err)
	config := filepath.Join(home, ".config", dirName)
	require.NoError(t, os.Remove(filepath.Join(config, "settings.json")))
	writeFile(t, filepath.Join(config, "plugins.json"), "{}")

	for _, dst := range []string{old, filepath.Join(dir, "new.tar.gz")} {
		t.Run(filepath.Base(dst), func(t *testing.T) {
			require.ErrorContains(t, Create(dst), "settings.json missing")
			files, err := os.ReadDir(dir)
			require.NoError(t, err)
			require.Len(t, files, 1)
			got, err := os.ReadFile(old)
			require.NoError(t, err)
			require.Equal(t, original, got)
			require.NoError(t, validateArchive(old))
		})
	}
}
