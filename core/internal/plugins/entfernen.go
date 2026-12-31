package plugins

import (
	"bytes"
	"encoding/json"
	"errors"
	"os"
	"path/filepath"
	"strings"

	"github.com/alpe-shell/alpe/core/internal/brand"
	"github.com/spf13/afero"
	"golang.org/x/sys/unix"
)

func (m *Manager) Uninstall(plugin Plugin) error {
	_, err := m.uninstall(plugin.ID, true)
	return err
}

func (m *Manager) UninstallByIDOrName(name string) error {
	_, err := m.UninstallWithNotice(name)
	return err
}

// UninstallWithNotice liefert Dienst und Befehl denselben Hinweis zum Verbleib der Dateien.
func (m *Manager) UninstallWithNotice(name string) (string, error) {
	return m.uninstall(name, false)
}

// Verzeichnisname, Kennung und Anzeigename können verschiedene Einträge
// bezeichnen. Keinen davon bevorzugen und nie über die Kennung neu auswählen.
func (m *Manager) selectPlugin(name string, idOnly bool) (os.FileInfo, *pluginManifest, error) {
	if !isSafePluginPathComponent(name) || !filepath.IsAbs(m.pluginsDir) || strings.HasPrefix(m.pluginsDir+"/", brand.SystemPluginDir+"/") {
		return nil, nil, errors.New("invalid plugin name or directory")
	}
	entries, err := afero.ReadDir(m.fs, m.pluginsDir)
	if err != nil && !os.IsNotExist(err) {
		return nil, nil, errors.New("cannot read the plugin directory")
	}
	ambiguous := errors.New("the plugin name or ID is ambiguous")
	var chosen os.FileInfo
	var manifest *pluginManifest
	// Jede Kennung und jeden Ordnernamen pro Eintrag nur einmal zählen.
	names := make(map[string]int)
	for _, entry := range entries {
		key := entry.Name()
		if key == ".repos" || strings.HasSuffix(key, ".meta") || (!entry.IsDir() && entry.Mode()&os.ModeSymlink == 0) {
			continue
		}
		names[key]++
		item := m.getPluginManifest(filepath.Join(m.pluginsDir, key))
		if key == name && (item == nil || item.ID != key) {
			return nil, nil, ambiguous
		}
		if item == nil {
			continue
		}
		if item.ID != key {
			names[item.ID]++
		}
		if item.ID == name || (!idOnly && item.Name == name) {
			if chosen != nil || !isSafePluginPathComponent(item.ID) {
				return nil, nil, ambiguous
			}
			chosen, manifest = entry, item
		}
	}
	if chosen == nil {
		return nil, nil, errors.New("plugin not installed in the user directory")
	}
	if names[manifest.ID] != 1 || names[chosen.Name()] != 1 {
		return nil, nil, ambiguous
	}
	return chosen, manifest, nil
}

// Nur echte Ordner brauchen eine Prüfung auf Mitbenutzung. Auch einzelne
// Dateien anderer Erweiterungen können auf den gewählten Ordner verweisen.
func (m *Manager) checkDirectory(dir, id string) error {
	inside := func(p string) bool { return p == dir || strings.HasPrefix(p, dir+"/") }
	shared := errors.New("another plugin or file uses this folder. Nothing was removed")
	return afero.Walk(m.fs, m.pluginsDir, func(path string, entry os.FileInfo, err error) error {
		if err != nil {
			return errors.New("cannot check whether the plugin folder is shared")
		}
		if inside(path) {
			if entry.Name() == "plugin.json" && filepath.Dir(path) != dir {
				if other := m.getPluginManifest(filepath.Dir(path)); other == nil || other.ID != id {
					return shared
				}
			}
		} else if entry.Mode()&os.ModeSymlink != 0 {
			target, err := os.Readlink(path)
			if err != nil {
				return shared
			}
			if !filepath.IsAbs(target) {
				target = filepath.Join(filepath.Dir(path), target)
			}
			resolved, err := filepath.EvalSymlinks(path)
			if inside(filepath.Clean(target)) || inside(resolved) || (err != nil && !os.IsNotExist(err)) {
				return shared
			}
		}
		return nil
	})
}

// Eine fehlende Datei ist zulässig, ein unlesbarer Eintrag oder Verweis nicht.
func (m *Manager) optionalFile(path string) ([]byte, error) {
	fs, ok := m.fs.(afero.Lstater)
	if !ok {
		return nil, errors.New("cannot check the file type")
	}
	info, _, err := fs.LstatIfPossible(path)
	if os.IsNotExist(err) {
		return nil, nil
	}
	if err != nil || !info.Mode().IsRegular() {
		return nil, errors.New("expected a regular file")
	}
	return afero.ReadFile(m.fs, path)
}

// Die Liste enthält nur Objekte mit einfachen Werten. json.Unmarshal allein
// würde bei mehrfach vorhandenen Schlüsseln den letzten Eintrag bevorzugen.
func uniqueFields(data []byte) bool {
	dec := json.NewDecoder(bytes.NewReader(data))
	if token, err := dec.Token(); err != nil || token != json.Delim('{') {
		return false
	}
	seen := make(map[string]bool)
	for dec.More() {
		token, err := dec.Token()
		key, ok := token.(string)
		if err != nil || !ok {
			return false
		}
		name := strings.ToLower(key)
		var value json.RawMessage
		if seen[name] || dec.Decode(&value) != nil || (value[0] == '{' && !uniqueFields(value)) {
			return false
		}
		seen[name] = true
	}
	return true
}

func (m *Manager) removalLock(before []byte) (PluginLockfile, error) {
	if before == nil {
		lock, _, err := m.SnapshotLockfile()
		return lock, err
	}
	var lock PluginLockfile
	dec := json.NewDecoder(bytes.NewReader(before))
	dec.DisallowUnknownFields()
	if !json.Valid(before) || dec.Decode(&lock) != nil || lock.Plugins == nil || !uniqueFields(before) || lock.Validate() != nil {
		return lock, errors.New("the plugin lockfile is invalid or ambiguous")
	}
	return lock, nil
}

// Die Liste und eine allfällige .meta müssen das tatsächliche Ziel
// bezeichnen. Verschiedene Schreibweisen desselben Ordners sind zulässig.
func (m *Manager) matchesSource(path string, target os.FileInfo, locked LockedPlugin, meta bool) bool {
	same := func(expected string) bool {
		info, err := m.fs.Stat(expected)
		return err == nil && os.SameFile(info, target)
	}
	if meta {
		info, repo, err := m.lockedPluginFromInstall(path)
		if err != nil || !same(filepath.Join(repo, info.Path)) {
			return false
		}
		if locked.Repo != "" && (locked.Repo != info.Repo || locked.Path != info.Path) {
			return false
		}
	}
	if locked.Path != "" {
		return same(filepath.Join(m.pluginsDir, ".repos", m.getRepoName(locked.Repo), locked.Path))
	}
	if locked.Repo != "" && !meta {
		if repo, err := m.gitClient.OriginURL(path); err == nil && repo != "" && repo != locked.Repo {
			return false
		}
	}
	return true
}

func (m *Manager) uninstall(name string, idOnly bool) (string, error) {
	entry, manifest, err := m.selectPlugin(name, idOnly)
	if err != nil {
		return "", err
	}
	path := filepath.Join(m.pluginsDir, entry.Name())
	target, err := m.fs.Stat(path)
	if err != nil || !target.IsDir() {
		return "", errors.New("cannot identify the plugin folder")
	}
	store := m.lockStore()
	before, err := m.optionalFile(store.Path())
	if err != nil {
		return "", errors.New("cannot read the plugin lockfile")
	}
	meta, err := m.optionalFile(path + ".meta")
	conflict := errors.New("the plugin folder, metadata and lockfile do not agree")
	if err != nil || (entry.IsDir() && meta != nil) {
		return "", conflict
	}
	lock, err := m.removalLock(before)
	if err != nil {
		return "", err
	}
	locked, listed := lock.Plugins[manifest.ID]
	_, other := lock.Plugins[entry.Name()]
	if (other && entry.Name() != manifest.ID) || (entry.IsDir() && locked.Path != "") || !m.matchesSource(path, target, locked, meta != nil) {
		return "", conflict
	}

	changed := errors.New("the selected plugin changed. Nothing was removed")
	remove, removeAll := m.fs.Remove, m.fs.RemoveAll
	var root *os.Root
	if entry.Sys() != nil {
		config, err := filepath.EvalSymlinks(filepath.Dir(store.Path()))
		if err != nil || m.pluginsDir == "/" || strings.HasPrefix(config+"/", m.pluginsDir+"/") {
			return "", errors.New("the plugin directory contains the configuration folder")
		}
		root, err = os.OpenRoot(m.pluginsDir)
		if err != nil {
			return "", changed
		}
		defer root.Close()
		// Den Eintrag selbst offen halten. Seine Dateinummer kann dann
		// nach einem Austausch nicht sofort wieder vergeben werden.
		pin, err := os.OpenFile(path, unix.O_PATH|unix.O_NOFOLLOW, 0)
		if err != nil {
			return "", changed
		}
		defer pin.Close()
		if held, err := pin.Stat(); err != nil || !os.SameFile(entry, held) {
			return "", changed
		}
		remove = func(p string) error { return root.Remove(filepath.Base(p)) }
		removeAll = func(p string) error { return root.RemoveAll(filepath.Base(p)) }
	}
	check := func() error {
		if entry.IsDir() {
			if err := m.checkDirectory(path, manifest.ID); err != nil {
				return err
			}
		}
		current, info, err := m.selectPlugin(name, idOnly)
		if err != nil || current.Name() != entry.Name() || info.ID != manifest.ID || info.Name != manifest.Name {
			return changed
		}
		data, err := m.optionalFile(path + ".meta")
		if err != nil || (data == nil) != (meta == nil) || !bytes.Equal(data, meta) {
			return changed
		}
		if root != nil {
			parent, e1 := root.Stat(".")
			configured, e2 := os.Stat(filepath.Join(filepath.Dir(store.Path()), "plugins"))
			now, e3 := os.Stat(path)
			selected, e4 := root.Lstat(entry.Name())
			if e1 != nil || e2 != nil || e3 != nil || e4 != nil || !os.SameFile(parent, configured) ||
				!os.SameFile(target, now) || !os.SameFile(entry, selected) || !os.SameFile(entry, current) {
				return changed
			}
		}
		return nil
	}
	// Nie einem Verweis folgen. Auch das letzte Mitglied besitzt die
	// Sammlung nicht. Darin können weitere Erweiterungen und eigene Dateien liegen.
	removeEntry := func() error {
		if err := check(); err != nil {
			return err
		}
		if entry.IsDir() {
			return removeAll(path)
		}
		return remove(path)
	}
	write := before == nil || listed
	if write {
		if err := check(); err != nil {
			return "", err
		}
		delete(lock.Plugins, manifest.ID)
	}
	if err := m.removeWithLock(before, lock, write, removeEntry); err != nil {
		return "", err
	}
	if meta != nil {
		if data, err := m.optionalFile(path + ".meta"); err != nil || !bytes.Equal(data, meta) || remove(path+".meta") != nil {
			return "", errors.New("the plugin link was removed but its metadata could not be removed")
		}
	}
	if !entry.IsDir() {
		return ". The link was removed. The target and any plugin collection were kept.", nil
	}
	return "", nil
}

// Bei einem Fehler nur die eigene Änderung zurücknehmen, keine neuere Liste.
func (m *Manager) removeWithLock(before []byte, lock PluginLockfile, write bool, removeEntry func() error) error {
	store := m.lockStore()
	matches := func(expected []byte) bool {
		data, err := m.optionalFile(store.Path())
		return err == nil && (data == nil) == (expected == nil) && bytes.Equal(data, expected)
	}
	lockChanged := errors.New("the plugin lockfile changed")
	if !matches(before) {
		return lockChanged
	}
	if !write {
		return removeEntry()
	}
	after, err := store.write(lock)
	if err != nil {
		return errors.New("cannot update the plugin lockfile")
	}
	if !matches(after) {
		return lockChanged
	}
	if err = removeEntry(); err != nil && matches(after) {
		var restore error
		if before == nil {
			restore = m.fs.Remove(store.Path())
		} else {
			restore = store.replace(before)
		}
		if restore != nil {
			return errors.Join(err, errors.New("cannot restore the plugin lockfile"))
		}
	}
	return err
}
