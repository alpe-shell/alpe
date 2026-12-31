package dateiart

import (
	"os"
	"path/filepath"
	"testing"

	"github.com/alpe-shell/alpe/core/internal/files"
	"github.com/stretchr/testify/require"
	"golang.org/x/sys/unix"
)

func TestBeiAustauschNurGewaehltesZielLesen(t *testing.T) {
	ordner := t.TempDir()
	t.Setenv("XDG_DATA_HOME", ordner)
	t.Setenv("XDG_DATA_DIRS", ordner)
	t.Setenv("PATH", ordner)
	erkennung := files.NewService(nil, ordner, nil)
	defer erkennung.Close()
	arten := leser{erkennung: erkennung}
	name := filepath.Join(ordner, "ohne Endung")
	require.NoError(t, os.WriteFile(name, []byte("\x89PNG\r\n\x1a\n"), 0o600))
	ziel, err := os.OpenFile(name, unix.O_PATH, 0)
	require.NoError(t, err)
	defer ziel.Close()
	require.NoError(t, os.Remove(name))
	require.NoError(t, os.WriteFile(name, []byte("%PDF-1.5"), 0o600))
	require.Equal(t, "application/pdf", arten.Sniff(name))
	require.Equal(t, "image/png", arten.amZiel(ziel))
	require.NoError(t, os.Remove(name))
	require.NoError(t, unix.Mkfifo(name, 0o600))
	require.Equal(t, "image/png", arten.amZiel(ziel))
}
