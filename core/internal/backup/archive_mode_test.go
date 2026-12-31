package backup

import (
	"archive/tar"
	"os"
	"os/exec"
	"path/filepath"
	"syscall"
	"testing"

	"github.com/stretchr/testify/require"
)

// Keep the process-wide creation mask out of other tests. Only this
// dedicated child ever changes its own mask, and only for fresh test files.
func TestArchiveReplacesWithPrivateMode(t *testing.T) {
	const flag = "ALPE_TEST_UMASK_backup"
	if os.Getenv(flag) != "child" {
		exe, err := os.Executable()
		require.NoError(t, err)
		cmd := exec.CommandContext(t.Context(), exe, "-test.run=^TestArchiveReplacesWithPrivateMode$")
		cmd.Env = append(os.Environ(), flag+"=child")
		out, err := cmd.CombinedOutput()
		require.NoError(t, err, "%s", out)
		return
	}
	defer syscall.Umask(syscall.Umask(0077))
	dir := setupConfigHome(t)
	for _, tc := range []struct {
		name string
		mode os.FileMode
		mask int
	}{
		{"privat", 0600, 0022},
		{"gruppe", 0640, 0022},
		{"lesbar", 0644, 0077},
		{"geteilt", 0664, 0022},
		{"offen", 0666, 0000},
	} {
		t.Run(tc.name, func(t *testing.T) {
			path := filepath.Join(dir, tc.name)
			syscall.Umask(tc.mask)
			require.NoError(t, Create(path))
			require.NoError(t, os.Chmod(path, tc.mode))
			before, err := os.Stat(path)
			require.NoError(t, err)
			original, err := os.ReadFile(path)
			require.NoError(t, err)

			var mode os.FileMode
			err = writeArchive(path, func(*tar.Writer) error {
				files, err := filepath.Glob(filepath.Join(dir, ".alpe-*.tmp"))
				require.NoError(t, err)
				require.Len(t, files, 1)
				info, err := os.Stat(files[0])
				require.NoError(t, err)
				mode = info.Mode().Perm()
				return syscall.ENOSPC
			})
			require.ErrorIs(t, err, syscall.ENOSPC)
			unchanged, err := os.Stat(path)
			require.NoError(t, err)
			require.True(t, os.SameFile(before, unchanged))
			require.Equal(t, tc.mode, unchanged.Mode().Perm())
			got, err := os.ReadFile(path)
			require.NoError(t, err)
			require.Equal(t, original, got)

			require.NoError(t, Create(path))
			after, err := os.Stat(path)
			require.NoError(t, err)
			require.Equal(t, os.FileMode(0600), after.Mode().Perm())
			require.Equal(t, os.FileMode(0600), mode)
			require.False(t, os.SameFile(before, after))
			require.NoError(t, validateArchive(path))
		})
	}
}
