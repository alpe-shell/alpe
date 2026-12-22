package network

import (
	"os"
	"path/filepath"
	"testing"

	"github.com/alpe-shell/alpe/core/internal/brand"
	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

func TestTextQRCodeIsPrivate(t *testing.T) {
	runtime := t.TempDir()
	t.Setenv("XDG_RUNTIME_DIR", runtime)

	paths, err := generateTextQRCode("WIFI:T:WPA;S:home;P:example;;")
	require.NoError(t, err)

	dir := filepath.Join(runtime, brand.DirName, "qrcode")
	for _, path := range paths {
		assert.Equal(t, dir, filepath.Dir(path))
		info, err := os.Stat(path)
		require.NoError(t, err)
		assert.Equal(t, os.FileMode(0o600), info.Mode().Perm())
		assert.True(t, isValidQRCodePath(path))
	}
	info, err := os.Stat(dir)
	require.NoError(t, err)
	assert.Equal(t, os.FileMode(0o700), info.Mode().Perm())
}

func TestIsValidQRCodePath(t *testing.T) {
	runtime := t.TempDir()
	t.Setenv("XDG_RUNTIME_DIR", runtime)
	themed, _ := qrCodePaths("home")

	assert.True(t, isValidQRCodePath(themed))
	for _, path := range []string{
		"/tmp/alpe-wifi-qrcode-home-themed.png",
		filepath.Join(runtime, brand.DirName, "qrcode", "..", "settings.png"),
		filepath.Join(runtime, brand.DirName, "qrcode", "sub", "x.png"),
		filepath.Join(runtime, brand.DirName, "qrcode", "x.txt"),
	} {
		assert.False(t, isValidQRCodePath(path), path)
	}
}
