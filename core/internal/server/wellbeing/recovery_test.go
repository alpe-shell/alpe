package wellbeing

import (
	"bytes"
	"encoding/binary"
	"os"
	"path/filepath"
	"testing"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

func TestStateLocationAndFinalDirectory(t *testing.T) {
	for _, name := range []string{"state", "alpe", "wellbeing"} {
		t.Run(name, func(t *testing.T) {
			home := t.TempDir()
			state := filepath.Join(home, "state")
			t.Setenv("XDG_STATE_HOME", state)
			link := state
			if name != "state" {
				link = filepath.Join(state, "alpe")
			}
			if name == "wellbeing" {
				link = filepath.Join(link, name)
			}
			require.NoError(t, os.MkdirAll(filepath.Dir(link), 0700))
			ziel := t.TempDir()
			require.NoError(t, os.Symlink(ziel, link))
			path := DBPath()
			require.Equal(t, filepath.Join(state, "alpe", "wellbeing", "db"), path)
			db, err := openDB(path)
			if name == "wellbeing" {
				require.Error(t, err)
				require.Nil(t, db)
				require.NoFileExists(t, filepath.Join(ziel, "db"))
				return
			}
			require.NoError(t, err)
			require.NoError(t, db.Close())
			require.FileExists(t, path)
		})
	}
}

func TestOpenDBKeepsUnwritableAndNewerFiles(t *testing.T) {
	dir := t.TempDir()
	db, err := openDB(filepath.Join(dir, "vorlage"))
	require.NoError(t, err)
	page := db.Info().PageSize
	require.NoError(t, db.Close())
	seed, err := os.ReadFile(filepath.Join(dir, "vorlage"))
	require.NoError(t, err)
	for _, name := range []string{"schreibgeschützt", "neue Version"} {
		t.Run(name, func(t *testing.T) {
			path := filepath.Join(t.TempDir(), "db")
			want := bytes.Clone(seed)
			mode := os.FileMode(0400)
			if name == "neue Version" {
				// bbolt prüft die Formatversion beider Metaseiten vor der Prüfsumme.
				for _, offset := range []int{20, page + 20} {
					binary.NativeEndian.PutUint32(want[offset:], 99)
				}
				mode = 0600
			}
			require.NoError(t, os.WriteFile(path, want, mode))
			require.NoError(t, os.WriteFile(path+".corrupt", []byte("ältere Sicherung"), 0600))
			db, err := openDB(path)
			if db != nil {
				require.NoError(t, db.Close())
			}
			assert.Error(t, err)
			got, err := os.ReadFile(path)
			require.NoError(t, err)
			assert.True(t, bytes.Equal(got, want), "ursprüngliche Datenbank verändert")
			old, err := os.ReadFile(path + ".corrupt")
			require.NoError(t, err)
			assert.True(t, string(old) == "ältere Sicherung", "Sicherung überschrieben")
		})
	}
}

func TestOpenDBKeepsPreviousRecovery(t *testing.T) {
	dir := t.TempDir()
	path := filepath.Join(dir, "db")

	damaged := bytes.Repeat([]byte{0xab}, 128<<10)
	require.NoError(t, os.WriteFile(path, damaged, 0600))
	for _, name := range []string{path + ".corrupt", path + ".salvage"} {
		require.NoError(t, os.WriteFile(name, []byte("vorher"), 0600))
	}
	db, err := openDB(path)
	require.NoError(t, err)
	require.NoError(t, db.Close())
	for _, name := range []string{path + ".corrupt", path + ".salvage"} {
		b, err := os.ReadFile(name)
		assert.NoError(t, err)
		assert.True(t, string(b) == "vorher", "vorhandene Datei %s verändert", name)
	}
	saved, err := os.ReadFile(path + ".corrupt.1")
	require.NoError(t, err)
	assert.True(t, bytes.Equal(saved, damaged))
	info, err := os.Stat(path)
	require.NoError(t, err)
	assert.Equal(t, os.FileMode(0600), info.Mode().Perm())
}

func TestOpenDBRejectsLinkToAnotherFile(t *testing.T) {
	dir := t.TempDir()
	original, path := filepath.Join(dir, "mein-original"), filepath.Join(dir, "db")
	const data = "Bitte behalten"
	require.NoError(t, os.WriteFile(original, []byte(data), 0600))
	require.NoError(t, os.Symlink(original, path))
	db, err := openDB(path)
	if db != nil {
		require.NoError(t, db.Close())
	}
	assert.Error(t, err)
	link, err := os.Readlink(path)
	assert.NoError(t, err)
	assert.Equal(t, original, link)
	contents, err := os.ReadFile(original)
	require.NoError(t, err)
	assert.Equal(t, data, string(contents))
	assert.NoFileExists(t, path+".corrupt")
}
