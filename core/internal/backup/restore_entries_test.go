package backup

import (
	"os"
	"path/filepath"
	"testing"

	"github.com/stretchr/testify/require"
)

func TestCreateChecksRestorableEntries(t *testing.T) {
	for _, kind := range []string{"read-only", "directory", "dangling", "regular", "relative", "empty"} {
		t.Run(kind, func(t *testing.T) {
			home := setupConfigHome(t)
			config := filepath.Join(home, ".config", dirName)
			settings := filepath.Join(config, "settings.json")
			dir := filepath.Join(config, "templates")
			old := filepath.Join(home, "old.tar.gz")
			require.NoError(t, Create(old))
			original, err := os.ReadFile(old)
			require.NoError(t, err)
			switch kind {
			case "read-only", "regular", "empty":
				require.NoError(t, os.Mkdir(dir, 0755))
				if kind != "empty" {
					writeFile(t, filepath.Join(dir, "text.txt"), "Rigi")
				}
				if kind != "regular" {
					require.NoError(t, os.Chmod(dir, 0555))
					t.Cleanup(func() { _ = os.Chmod(dir, 0755) })
				}
			case "directory", "dangling", "relative":
				require.NoError(t, os.Remove(settings))
				if kind == "directory" {
					require.NoError(t, os.Mkdir(settings, 0755))
				} else {
					if kind == "relative" {
						writeFile(t, filepath.Join(config, "local.json"), "{}")
					}
					require.NoError(t, os.Symlink("local.json", settings))
				}
			}

			switch kind {
			case "regular", "relative", "empty":
				require.NoError(t, Create(old))
				previous, err := Restore(old)
				require.NoError(t, err)
				if kind == "empty" {
					require.DirExists(t, dir)
					require.NoError(t, os.Chmod(filepath.Join(previous, "templates"), 0755))
				} else if kind == "regular" {
					require.Equal(t, "Rigi", readFile(t, filepath.Join(dir, "text.txt")))
				} else {
					require.Equal(t, "{}", readFile(t, settings))
				}
			default:
				fresh := filepath.Join(home, "new.tar.gz")
				for _, dst := range []string{old, fresh} {
					require.Error(t, Create(dst))
					got, err := os.ReadFile(old)
					require.NoError(t, err)
					require.Equal(t, original, got)
					require.NoFileExists(t, fresh)
					files, err := filepath.Glob(filepath.Join(home, ".alpe-*.tmp"))
					require.NoError(t, err)
					require.Empty(t, files)
				}
			}
		})
	}
}
