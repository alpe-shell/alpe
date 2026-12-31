package clipboard

import (
	"path/filepath"
	"testing"

	"github.com/stretchr/testify/require"
)

func TestFileSelectionOnlyRequestsFileLists(t *testing.T) {
	for _, fall := range []struct {
		mimes []string
		typ   string
	}{
		{nil, ""},
		{[]string{"text/plain", "image/png", "UTF8_STRING", "text/html"}, ""},
		{[]string{"text/plain", "x-special/gnome-copied-files"}, "x-special/gnome-copied-files"},
		{[]string{"x-special/gnome-copied-files", "text/uri-list"}, "text/uri-list"},
	} {
		typ, err := fileListType(fall.mimes)
		require.NoError(t, err)
		require.Equal(t, fall.typ, typ)
	}
	_, err := fileListType([]string{"text/uri-list", "x-kde-passwordManagerHint"})
	require.ErrorIs(t, err, errUnknownSelection)
	t.Setenv("WAYLAND_DISPLAY", filepath.Join(t.TempDir(), "ohne-Anzeige"))
	_, _, err = CurrentFileList()
	require.Error(t, err)
}
