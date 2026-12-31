package backup

import (
	"archive/tar"
	"bytes"
	"errors"
	"os"
	"os/exec"
	"os/signal"
	"path/filepath"
	"syscall"
	"testing"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

func TestArchiveKeepsPreviousAfterFillError(t *testing.T) {
	home := setupConfigHome(t)
	dst := filepath.Join(home, "sicherung.tar.gz")
	require.NoError(t, Create(dst))
	previous, err := os.ReadFile(dst)
	require.NoError(t, err)
	require.ErrorIs(t, writeArchive(dst, func(*tar.Writer) error { return syscall.ENOSPC }), syscall.ENOSPC)
	got, err := os.ReadFile(dst)
	require.NoError(t, err)
	require.True(t, bytes.Equal(previous, got), "previous archive changed on error")
}

// With a small input gzip has only emitted its header when the tar writer
// finishes. An error at Close must be returned to the backup command.
func TestArchiveShortWrite(t *testing.T) {
	if os.Getenv("ALPE_TEST_SHORT_ARCHIVE") != "1" {
		exe, err := os.Executable()
		require.NoError(t, err)
		cmd := exec.CommandContext(t.Context(), exe, "-test.run=^TestArchiveShortWrite$")
		cmd.Env = append(os.Environ(), "ALPE_TEST_SHORT_ARCHIVE=1")
		output, err := cmd.CombinedOutput()
		require.NoError(t, err, "%s", output)
		return
	}
	home := setupConfigHome(t)
	path := filepath.Join(home, "sicherung.tar.gz")
	require.NoError(t, Create(path))
	before, err := os.ReadFile(path)
	require.NoError(t, err)
	require.Greater(t, len(before), 19)
	signal.Ignore(syscall.SIGXFSZ)
	require.NoError(t, syscall.Setrlimit(syscall.RLIMIT_FSIZE, &syscall.Rlimit{Cur: 19, Max: 19}))
	err = Create(path)
	assert.True(t, errors.Is(err, syscall.EFBIG), "expected EFBIG while completing gzip, got %v", err)
	after, err := os.ReadFile(path)
	require.NoError(t, err)
	assert.True(t, bytes.Equal(before, after), "previous archive was %d bytes, now %d", len(before), len(after))
}

func TestArchiveBrokenTrailerPreservesCurrentSettings(t *testing.T) {
	home := setupConfigHome(t)
	path := filepath.Join(home, "sicherung.tar.gz")
	require.NoError(t, Create(path))
	b, err := os.ReadFile(path)
	require.NoError(t, err)
	b[len(b)-1] ^= 1
	require.NoError(t, os.WriteFile(path, b, 0600))
	settings := filepath.Join(home, ".config", dirName, "settings.json")
	current := "{\"configVersion\":42}"
	writeFile(t, settings, current)
	_, err = Restore(path)
	assert.Error(t, err)
	assert.Equal(t, current, readFile(t, settings))
}

func TestArchiveNoSelfOverwrite(t *testing.T) {
	home := setupConfigHome(t)
	path := filepath.Join(home, ".config", dirName, "settings.json")
	saved := readFile(t, path)
	require.Error(t, Create(path))
	require.Equal(t, saved, readFile(t, path))
}

func TestArchiveThroughRelativeSymlink(t *testing.T) {
	home := setupConfigHome(t)
	dst := filepath.Join(home, "archiv")
	require.NoError(t, os.WriteFile(dst, []byte("vorher"), 0600))
	link := filepath.Join(home, "aktuell")
	require.NoError(t, os.Symlink("archiv", link))
	require.NoError(t, Create(link))
	target, err := os.Readlink(link)
	require.NoError(t, err)
	require.Equal(t, "archiv", target)
	require.NoError(t, validateArchive(dst))
	info, err := os.Stat(dst)
	require.NoError(t, err)
	require.Equal(t, os.FileMode(0600), info.Mode().Perm())
}

func TestArchiveOtherWriter(t *testing.T) {
	for _, exists := range []bool{true, false} {
		home := setupConfigHome(t)
		path := filepath.Join(home, "archiv")
		if exists {
			require.NoError(t, os.WriteFile(path, []byte("alt"), 0600))
		}
		err := writeArchive(path, func(*tar.Writer) error {
			return os.WriteFile(path, []byte("anderes Programm"), 0600)
		})
		require.Error(t, err)
		got, readErr := os.ReadFile(path)
		require.NoError(t, readErr)
		require.Equal(t, "anderes Programm", string(got))
	}
}

func TestArchiveProtectedTarget(t *testing.T) {
	dir := setupConfigHome(t)
	readonly := filepath.Join(dir, "archiv")
	require.NoError(t, os.WriteFile(readonly, []byte("vorher"), 0400))
	require.Error(t, Create(readonly))
	got, err := os.ReadFile(readonly)
	require.NoError(t, err)
	require.Equal(t, "vorher", string(got))
	link := filepath.Join(dir, "ziel")
	require.NoError(t, os.Symlink("fehlt", link))
	require.Error(t, Create(link))
	require.NoError(t, os.Remove(link))
	require.NoError(t, os.Symlink(filepath.Join(dir, ".config", dirName, "settings.json"), link))
	require.Error(t, Create(link))
}
