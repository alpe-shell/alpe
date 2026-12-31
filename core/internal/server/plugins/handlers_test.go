package plugins

import (
	"encoding/json"
	"os"
	"path/filepath"
	"testing"

	"github.com/alpe-shell/alpe/core/internal/mocks/net"
	"github.com/duxlabs-dev/dux-go/ipc"
	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/mock"
	"github.com/stretchr/testify/require"
)

func TestUninstallKeepsCollection(t *testing.T) {
	home := t.TempDir()
	t.Setenv("XDG_CONFIG_HOME", home)
	dir := filepath.Join(home, "alpe", "plugins")
	target := filepath.Join(dir, ".repos", "beispiel", "uhr")
	require.NoError(t, os.MkdirAll(target, 0700))
	require.NoError(t, os.WriteFile(filepath.Join(target, "plugin.json"), []byte("{\"id\":\"eins\"}"), 0600))
	require.NoError(t, os.Symlink(target, filepath.Join(dir, "eins")))
	mc := net.NewMockConn(t)
	mc.EXPECT().SetWriteDeadline(mock.Anything).Return(nil).Maybe()
	mc.EXPECT().Write(mock.Anything).RunAndReturn(func(b []byte) (int, error) {
		var resp ipc.Response[SuccessResult]
		require.NoError(t, json.Unmarshal(b, &resp))
		require.Empty(t, resp.Error)
		require.True(t, resp.Result.Success)
		require.Contains(t, resp.Result.Message, "collection")
		require.Contains(t, resp.Result.Message, "kept")
		require.NotContains(t, resp.Result.Message, home)
		return len(b), nil
	}).Once()
	HandleUninstall(ipc.NewConnWriter(mc), ipc.Request{ID: 5, Method: "plugins.uninstall", Params: map[string]any{"name": "eins"}})
	require.FileExists(t, filepath.Join(target, "plugin.json"))
}

func TestHandleUninstallMissingName(t *testing.T) {
	mc := net.NewMockConn(t)
	mc.EXPECT().SetWriteDeadline(mock.Anything).Return(nil).Maybe()
	conn := ipc.NewConnWriter(mc)
	var written []byte
	mc.EXPECT().Write(mock.Anything).RunAndReturn(func(b []byte) (int, error) {
		written = b
		return len(b), nil
	}).Maybe()

	req := ipc.Request{
		ID:     123,
		Method: "plugins.uninstall",
		Params: map[string]any{},
	}

	HandleUninstall(conn, req)

	var resp ipc.Response[SuccessResult]
	err := json.Unmarshal(written, &resp)
	assert.NoError(t, err)
	assert.NotEmpty(t, resp.Error)
}
