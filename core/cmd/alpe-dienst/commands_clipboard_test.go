package main

import (
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"testing"

	"github.com/alpe-shell/alpe/core/internal/brand"
	"github.com/spf13/cobra"
	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

// Ein geladenes Bild liegt wie die Bilder aus dem Verlauf nur für das eigene Konto lesbar da, auch wenn der Ordner schon offen war.
func TestDownloadedImageIsPrivate(t *testing.T) {
	cache := t.TempDir()
	t.Setenv("XDG_CACHE_HOME", cache)
	dir := filepath.Join(cache, brand.DirName, "clipboard")
	require.NoError(t, os.MkdirAll(dir, 0o755))
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, _ *http.Request) {
		w.Header().Set("Content-Type", "image/png")
		_, _ = w.Write([]byte("Bild"))
	}))
	defer server.Close()

	path, err := downloadToTempFile(server.URL + "/a/bild.png")
	require.NoError(t, err)
	require.Equal(t, dir, filepath.Dir(path))
	for name, want := range map[string]os.FileMode{dir: 0o700, path: 0o600} {
		info, err := os.Stat(name)
		require.NoError(t, err)
		assert.Equal(t, want, info.Mode().Perm(), name)
	}
}

// Die Oberfläche ruft «cl copy -- TEXT» auf: Der Text kommt unverändert an, auch wenn er wie eine Option aussieht.
func TestClipCopyTakesTextAfterDoubleDash(t *testing.T) {
	root := &cobra.Command{Use: "alpe-dienst"}
	root.AddCommand(clipboardCmd)
	t.Cleanup(func() { root.RemoveCommand(clipboardCmd) })

	for _, text := range []string{"-7", "--help", "-d", "--", "Bericht.pdf"} {
		cmd, rest, err := root.Find([]string{"cl", "copy", "--", text})
		require.NoError(t, err)
		require.Same(t, clipCopyCmd, cmd)
		require.NoError(t, cmd.ParseFlags(rest))
		assert.Equal(t, []string{text}, cmd.Flags().Args())
		assert.False(t, clipCopyDownload)
	}

	_, rest, err := root.Find([]string{"cl", "copy", "-7"})
	require.NoError(t, err)
	assert.Error(t, clipCopyCmd.ParseFlags(rest), "ohne «--» gilt der Text als Option")
}
