package backup

import (
	"archive/tar"
	"compress/gzip"
	"crypto/rand"
	"errors"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"slices"
	"strings"
	"syscall"
	"time"

	"github.com/alpe-shell/alpe/core/internal/brand"
	"golang.org/x/sys/unix"
)

const dirName = brand.DirName

func ConfigDir() (string, error) {
	configDir, err := os.UserConfigDir()
	if err != nil {
		return "", err
	}
	return filepath.Join(configDir, dirName), nil
}

func DefaultArchiveName() string {
	return fmt.Sprintf("alpe-backup-%s.tar.gz", time.Now().Format("20060102-150405"))
}

func Create(outputPath string) error {
	srcDir, err := ConfigDir()
	if err != nil {
		return err
	}
	if _, err := os.Stat(srcDir); err != nil {
		return fmt.Errorf("no Alpe configuration found at %s: %w", srcDir, err)
	}

	// A temporary archive inside the source would archive itself. Also
	// reject a destination symlink pointing back into the source tree.
	root, err := filepath.EvalSymlinks(srcDir)
	if err != nil {
		return err
	}
	target, err := archiveTarget(outputPath)
	if err != nil {
		return err
	}
	rel, err := filepath.Rel(root, target)
	if err != nil {
		return err
	}
	if filepath.IsLocal(rel) {
		return fmt.Errorf("archive must be outside the configuration directory")
	}

	return writeCheckedArchive(target, func(tw *tar.Writer) error {
		return addPath(tw, srcDir, dirName)
	}, validateArchive)
}

func writeArchive(outputPath string, fill func(*tar.Writer) error) error {
	return writeCheckedArchive(outputPath, fill, nil)
}

func writeCheckedArchive(outputPath string, fill func(*tar.Writer) error, check func(string) error) error {
	dir, err := os.Open(filepath.Dir(outputPath))
	if err != nil {
		return err
	}
	defer dir.Close()

	// Keep the old archive in place until all writers and the file itself
	// have completed successfully. A dangling link must never be replaced.
	old, err := os.Lstat(outputPath)
	if err != nil && !os.IsNotExist(err) {
		return err
	}
	if old != nil {
		if !old.Mode().IsRegular() || old.Mode().Perm()&0222 == 0 || old.Sys().(*syscall.Stat_t).Nlink != 1 {
			return &os.PathError{Op: "replace", Path: outputPath, Err: os.ErrPermission}
		}
		f, err := os.OpenFile(outputPath, os.O_WRONLY|unix.O_NOFOLLOW|unix.O_NONBLOCK, 0)
		if err != nil {
			return err
		}
		defer f.Close()
		if err := checkArchiveACL(f); err != nil {
			return err
		}
	}
	// Older backups may be readable by other users. Keep the replacement private from the first byte.
	tmp, err := os.OpenFile(filepath.Join(dir.Name(), ".alpe-"+rand.Text()+".tmp"), os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0600)
	if err != nil {
		return err
	}
	defer os.Remove(tmp.Name())
	err = finishArchive(tmp, outputPath, old, fill)
	if closeErr := tmp.Close(); err == nil {
		err = closeErr
	}
	if err != nil {
		return err
	}

	// Check the finished backup before it can replace the last usable copy.
	// Session snapshots use a different archive layout.
	if check != nil {
		if err := check(tmp.Name()); err != nil {
			return err
		}
	}

	current, err := os.Lstat(outputPath)
	if err != nil && !os.IsNotExist(err) {
		return err
	}
	if old == nil {
		if current != nil {
			return &os.PathError{Op: "create", Path: outputPath, Err: os.ErrExist}
		}
		err = createArchive(tmp.Name(), outputPath)
	} else {
		if current == nil || !os.SameFile(old, current) || old.Mode() != current.Mode() || !sameArchiveOwner(old, current) || old.Size() != current.Size() || !old.ModTime().Equal(current.ModTime()) {
			return fmt.Errorf("archive changed during backup: %s", outputPath)
		}
		err = os.Rename(tmp.Name(), outputPath)
	}
	if err != nil {
		return err
	}
	err = dir.Sync()
	if errors.Is(err, unix.EINVAL) || errors.Is(err, unix.ENOTSUP) {
		return nil
	}
	return err
}

func finishArchive(tmp *os.File, outputPath string, old os.FileInfo, fill func(*tar.Writer) error) error {
	if old != nil {
		if err := checkArchiveACL(tmp); err != nil {
			return err
		}
		next, err := tmp.Stat()
		if err != nil {
			return err
		}
		if !sameArchiveOwner(old, next) {
			return fmt.Errorf("cannot preserve archive owner or group: %s", outputPath)
		}
	}
	gz := gzip.NewWriter(tmp)
	tw := tar.NewWriter(gz)
	if err := errors.Join(fill(tw), tw.Close(), gz.Close()); err != nil {
		return err
	}
	return tmp.Sync()
}

func createArchive(src, dst string) error {
	err := unix.Renameat2(unix.AT_FDCWD, src, unix.AT_FDCWD, dst, unix.RENAME_NOREPLACE)
	if err != unix.EINVAL && err != unix.ENOSYS && err != unix.EOPNOTSUPP {
		return err
	}
	if err = os.Link(src, dst); err == nil {
		return os.Remove(src)
	}
	// Filesystems without hard links, many FUSE mounts among them, answer EPERM.
	if !errors.Is(err, unix.EPERM) && !errors.Is(err, unix.EOPNOTSUPP) && !errors.Is(err, unix.ENOSYS) && !errors.Is(err, unix.EINVAL) {
		return err
	}
	if _, err := os.Lstat(dst); err == nil {
		return &os.PathError{Op: "create", Path: dst, Err: os.ErrExist}
	} else if !os.IsNotExist(err) {
		return err
	}
	return os.Rename(src, dst)
}

func archiveTarget(outputPath string) (string, error) {
	if _, err := os.Lstat(outputPath); os.IsNotExist(err) {
		dir, err := filepath.EvalSymlinks(filepath.Dir(outputPath))
		if err != nil {
			return "", err
		}
		return filepath.Abs(filepath.Join(dir, filepath.Base(outputPath)))
	}
	target, err := filepath.EvalSymlinks(outputPath)
	if err != nil {
		return "", err
	}
	return filepath.Abs(target)
}

func sameArchiveOwner(a, b os.FileInfo) bool {
	x, y := a.Sys().(*syscall.Stat_t), b.Sys().(*syscall.Stat_t)
	return x.Uid == y.Uid && x.Gid == y.Gid
}

func checkArchiveACL(f *os.File) error {
	_, err := unix.Fgetxattr(int(f.Fd()), "system.posix_acl_access", nil)
	if err == unix.ENOTSUP || err == unix.ENODATA {
		return nil
	}
	if err == nil {
		return fmt.Errorf("cannot preserve extended permissions: %s", f.Name())
	}
	return err
}

// addPath archives the file or tree at src as name. A symlinked src is followed so dotfile-managed
// configs are captured, not just the link.
func addPath(tw *tar.Writer, src, name string) error {
	root, err := filepath.EvalSymlinks(src)
	if err != nil {
		return err
	}
	var readOnlyDir string
	return filepath.Walk(root, func(path string, info os.FileInfo, err error) error {
		if err != nil {
			return err
		}

		rel, err := filepath.Rel(root, path)
		if err != nil {
			return err
		}

		if name == dirName {
			// Restore creates each subdirectory with its final mode before
			// extracting its children. Walk visits the first child immediately
			// after the directory, so empty read-only directories are fine.
			if readOnlyDir != "" && filepath.Dir(path) == readOnlyDir {
				return fmt.Errorf("cannot restore files in directory without owner write and search permission: %s", readOnlyDir)
			}
			if rel != "." && info.IsDir() && info.Mode().Perm()&0300 != 0300 {
				readOnlyDir = path
			}
			if rel == "settings.json" && !info.Mode().IsRegular() {
				config, err := os.OpenRoot(root)
				if err != nil {
					return err
				}
				defer config.Close()
				target, err := config.Stat(rel)
				if err != nil {
					return err
				}
				if !target.Mode().IsRegular() {
					return fmt.Errorf("settings.json is not a regular file")
				}
			}
		}

		var link string
		if info.Mode()&os.ModeSymlink != 0 {
			if link, err = os.Readlink(path); err != nil {
				return err
			}
		}

		header, err := tar.FileInfoHeader(info, link)
		if err != nil {
			return err
		}
		header.Name = filepath.ToSlash(filepath.Join(name, rel))

		if err := tw.WriteHeader(header); err != nil {
			return err
		}
		if !info.Mode().IsRegular() {
			return nil
		}

		f, err := os.Open(path)
		if err != nil {
			return err
		}
		defer f.Close()
		_, err = io.Copy(tw, f)
		return err
	})
}

func Restore(archivePath string) (string, error) {
	dstDir, err := ConfigDir()
	if err != nil {
		return "", err
	}

	if err := validateArchive(archivePath); err != nil {
		return "", err
	}

	previous := ""
	if _, err := os.Stat(dstDir); err == nil {
		previous = dstDir + ".pre-restore-" + time.Now().Format("20060102-150405")
		if err := os.Rename(dstDir, previous); err != nil {
			return "", fmt.Errorf("failed to move existing configuration aside: %w", err)
		}
	}

	if err := extract(archivePath, dstDir); err != nil {
		if previous != "" {
			os.RemoveAll(dstDir)
			os.Rename(previous, dstDir)
		}
		return "", err
	}
	return previous, nil
}

func validateArchive(archivePath string) error {
	hasSettings := false
	err := walkArchive(archivePath, func(header *tar.Header, _ *tar.Reader) error {
		name := filepath.ToSlash(filepath.Clean(header.Name))
		if strings.HasPrefix(name, "..") || filepath.IsAbs(header.Name) {
			return fmt.Errorf("unsafe path in archive: %s", header.Name)
		}
		if !strings.HasPrefix(name, dirName+"/") && name != dirName {
			return fmt.Errorf("not an Alpe backup: unexpected entry %s", header.Name)
		}
		if header.Typeflag == tar.TypeSymlink && escapingLink(header.Linkname) {
			return fmt.Errorf("unsafe symlink in archive: %s -> %s", header.Name, header.Linkname)
		}
		if name == dirName+"/settings.json" {
			hasSettings = true
		}
		return nil
	})
	if err != nil {
		return err
	}
	if !hasSettings {
		return fmt.Errorf("not an Alpe backup: settings.json missing from archive")
	}
	return nil
}

func extract(archivePath, dstDir string) error {
	if err := os.MkdirAll(dstDir, 0o755); err != nil {
		return err
	}
	root, err := os.OpenRoot(dstDir)
	if err != nil {
		return err
	}
	defer root.Close()

	return walkArchive(archivePath, func(header *tar.Header, tr *tar.Reader) error {
		name, ok := strings.CutPrefix(filepath.ToSlash(filepath.Clean(header.Name)), dirName+"/")
		if !ok {
			return nil
		}

		switch header.Typeflag {
		case tar.TypeDir:
			return root.MkdirAll(name, os.FileMode(header.Mode).Perm())
		case tar.TypeSymlink:
			if err := root.MkdirAll(filepath.Dir(name), 0o755); err != nil {
				return err
			}
			return root.Symlink(header.Linkname, name)
		case tar.TypeReg:
			if err := root.MkdirAll(filepath.Dir(name), 0o755); err != nil {
				return err
			}
			f, err := root.OpenFile(name, os.O_CREATE|os.O_WRONLY|os.O_TRUNC, os.FileMode(header.Mode).Perm())
			if err != nil {
				return err
			}
			defer f.Close()
			_, err = io.Copy(f, tr)
			return err
		default:
			return nil
		}
	})
}

func escapingLink(target string) bool {
	return filepath.IsAbs(target) || slices.Contains(strings.Split(filepath.ToSlash(target), "/"), "..")
}

func walkArchive(archivePath string, visit func(*tar.Header, *tar.Reader) error) error {
	f, err := os.Open(archivePath)
	if err != nil {
		return err
	}
	defer f.Close()

	gz, err := gzip.NewReader(f)
	if err != nil {
		return fmt.Errorf("not a gzip archive: %w", err)
	}
	defer gz.Close()

	tr := tar.NewReader(gz)
	for {
		header, err := tr.Next()
		if err == io.EOF {
			// tar may reach its zero blocks before gzip checks its trailer.
			_, err = io.Copy(io.Discard, gz)
			return err
		}
		if err != nil {
			return err
		}
		if err := visit(header, tr); err != nil {
			return err
		}
	}
}
