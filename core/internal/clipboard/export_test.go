package clipboard

import (
	"fmt"
	"os"
	"path/filepath"
	"testing"
	"time"

	"github.com/stretchr/testify/require"
)

func TestSaveExportNeverReusesAFileOrLink(t *testing.T) {
	root := t.TempDir()
	t.Setenv("XDG_CACHE_HOME", root)
	pfad, err := GetDBPath()
	require.NoError(t, err)
	dir := filepath.Dir(pfad)
	zeit := time.Now().UnixNano()
	alt := filepath.Join(dir, fmt.Sprintf("%d.png", zeit))
	link := filepath.Join(dir, fmt.Sprintf("%d.png", zeit+1))
	require.NoError(t, os.WriteFile(alt, []byte("Original"), 0600))
	require.NoError(t, os.Symlink(alt, link))
	neu, err := saveExport(zeit, ".png", []byte("Bild"))
	require.NoError(t, err)
	require.Equal(t, fmt.Sprintf("%d.png", zeit+2), filepath.Base(neu))
	ziel, err := os.Readlink(link)
	require.NoError(t, err)
	require.Equal(t, alt, ziel)
	for datei, inhalt := range map[string]string{alt: "Original", neu: "Bild"} {
		b, err := os.ReadFile(datei)
		require.NoError(t, err)
		require.Equal(t, inhalt, string(b))
	}
	anderes, err := saveExport(zeit, "/../../ausserhalb", []byte("Daten"))
	require.NoError(t, err)
	require.Equal(t, dir, filepath.Dir(anderes))
	require.Equal(t, ".bin", filepath.Ext(anderes))
}
