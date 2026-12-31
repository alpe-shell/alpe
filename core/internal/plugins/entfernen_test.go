package plugins

import (
	"os"
	"path/filepath"
	"testing"

	"github.com/spf13/afero"
	"github.com/stretchr/testify/require"
)

const testQuelle = "https://example.org/sammlung"

func testOrdner(t *testing.T) *Manager {
	t.Helper()
	t.Setenv("XDG_CONFIG_HOME", t.TempDir())
	m, err := NewManager()
	require.NoError(t, err)
	require.NoError(t, os.MkdirAll(m.pluginsDir, 0700))
	return m
}

func schreibeProbe(t *testing.T, pfad, text string) {
	t.Helper()
	require.NoError(t, os.MkdirAll(filepath.Dir(pfad), 0700))
	require.NoError(t, os.WriteFile(pfad, []byte(text), 0600))
}

func TestEntfernenSammlung(t *testing.T) {
	for _, fall := range []string{"letztes", "geteilt", "einzelne-datei", "ausserhalb", "tot", "hauptordner", "ersatz"} {
		t.Run(fall, func(t *testing.T) {
			m := testOrdner(t)
			klon := filepath.Join(m.pluginsDir, ".repos", m.getRepoName(testQuelle))
			eins := filepath.Join(m.pluginsDir, "eins")
			zwei := filepath.Join(m.pluginsDir, "zwei")
			notiz := filepath.Join(klon, "kalender", "notiz")
			schreibeProbe(t, notiz, "eigene Arbeit")
			uhr := filepath.Join(klon, "uhr")
			if fall == "ersatz" {
				schreibeProbe(t, filepath.Join(uhr, "plugin.json"), "{\"id\":\"andere\"}")
				uhr = t.TempDir()
			}
			schreibeProbe(t, filepath.Join(uhr, "plugin.json"), "{\"id\":\"eins\"}")
			require.NoError(t, os.Symlink(uhr, eins))
			schreibeProbe(t, eins+".meta", "repo="+testQuelle+"\npath=uhr\nrepodir="+filepath.Base(klon))
			lock := NewPluginLockfile()
			lock.Plugins["eins"] = LockedPlugin{Repo: testQuelle, Path: "uhr", Commit: testCommit}
			require.NoError(t, m.lockStore().Write(lock))

			// Was nach der ersten Aufnahme hinzukommt, fehlt in der Liste.
			switch fall {
			case "geteilt", "ausserhalb":
				if fall == "ausserhalb" {
					zwei = filepath.Join(t.TempDir(), "zwei")
				}
				schreibeProbe(t, filepath.Join(klon, "kalender", "plugin.json"), "{\"id\":\"zwei\"}")
				require.NoError(t, os.Symlink(filepath.Dir(notiz), zwei))
			case "einzelne-datei":
				schreibeProbe(t, filepath.Join(zwei, "plugin.json"), "{\"id\":\"zwei\"}")
				require.NoError(t, os.Symlink(notiz, filepath.Join(zwei, "notiz")))
			case "tot":
				require.NoError(t, os.Symlink("fehlt", zwei))
			case "hauptordner":
				schreibeProbe(t, filepath.Join(klon, "plugin.json"), "{\"id\":\"zwei\"}")
				require.NoError(t, os.Symlink(klon, zwei))
			}
			err := m.UninstallByIDOrName("eins")
			if fall == "ersatz" {
				require.Error(t, err)
				require.FileExists(t, eins+".meta")
				ziel, err := os.Readlink(eins)
				require.NoError(t, err)
				require.Equal(t, uhr, ziel)
				require.FileExists(t, filepath.Join(klon, "uhr", "plugin.json"))
			} else {
				require.NoError(t, err)
				_, err = os.Lstat(eins)
				require.ErrorIs(t, err, os.ErrNotExist)
				require.NoFileExists(t, eins+".meta")
				delete(lock.Plugins, "eins")
			}
			got, err := m.lockStore().Load()
			require.NoError(t, err)
			require.Equal(t, lock, got)
			data, err := os.ReadFile(notiz)
			require.NoError(t, err)
			require.Equal(t, "eigene Arbeit", string(data))
			if fall == "geteilt" || fall == "ausserhalb" || fall == "hauptordner" || fall == "einzelne-datei" {
				require.FileExists(t, filepath.Join(zwei, "plugin.json"))
			}
		})
	}
}

func TestEntfernenBrichtVorAenderungAb(t *testing.T) {
	for _, fall := range []string{
		"ordnername", "fremde-kennung", "kennung", "name", "unbekannt", "unterordner", "direkt", "relativ", "kette", "datei",
		"kaputt", "widerspruch", "andere-quelle", "metadaten", "doppelt", "unvollstaendig", "unlesbar", "fehlende-liste", "rueckverweis",
	} {
		t.Run(fall, func(t *testing.T) {
			m := testOrdner(t)
			eins := filepath.Join(m.pluginsDir, "eins")
			zwei := filepath.Join(m.pluginsDir, "zwei")
			manifest := filepath.Join(eins, "plugin.json")
			notiz := filepath.Join(eins, "teil", "notiz")
			schreibeProbe(t, notiz, "privat")
			schreibeProbe(t, manifest, "{\"id\":\"eins\",\"name\":\"Uhr\"}")
			frage := "eins"
			switch fall {
			case "ordnername":
				schreibeProbe(t, manifest, "{\"id\":\"andere\"}")
			case "fremde-kennung":
				schreibeProbe(t, manifest, "{\"id\":\"zwei\",\"name\":\"Uhr\"}")
				schreibeProbe(t, filepath.Join(zwei, "plugin.json"), "{\"id\":\"andere\"}")
				frage = "Uhr"
			case "kennung":
				schreibeProbe(t, filepath.Join(zwei, "plugin.json"), "{\"id\":\"eins\"}")
				frage = "Uhr"
			case "name":
				schreibeProbe(t, filepath.Join(zwei, "plugin.json"), "{\"id\":\"zwei\",\"name\":\"Uhr\"}")
				frage = "Uhr"
			case "unbekannt":
				require.NoError(t, os.Remove(manifest))
			case "unterordner":
				schreibeProbe(t, filepath.Join(eins, "teil", "plugin.json"), "{\"id\":\"zwei\"}")
			case "direkt":
				require.NoError(t, os.Symlink(eins, zwei))
			case "relativ":
				require.NoError(t, os.Symlink("eins/teil", zwei))
			case "kette":
				weg := filepath.Join(t.TempDir(), "weg")
				require.NoError(t, os.Symlink(eins, weg))
				require.NoError(t, os.Symlink(filepath.Join(weg, "teil"), zwei))
			case "datei":
				schreibeProbe(t, filepath.Join(zwei, "plugin.json"), "{\"id\":\"zwei\"}")
				require.NoError(t, os.Symlink(notiz, filepath.Join(zwei, "notiz")))
			case "kaputt":
				schreibeProbe(t, m.lockPath, "{")
			case "widerspruch":
				lock := NewPluginLockfile()
				lock.Plugins["eins"] = LockedPlugin{Repo: testQuelle, Path: "uhr", Commit: testCommit}
				require.NoError(t, m.lockStore().Write(lock))
			case "andere-quelle":
				lock := NewPluginLockfile()
				lock.Plugins["eins"] = LockedPlugin{Repo: testQuelle, Commit: testCommit}
				require.NoError(t, m.lockStore().Write(lock))
				m.gitClient = &mockGitClient{originFunc: func(string) (string, error) { return "https://example.org/anders", nil }}
			case "metadaten":
				schreibeProbe(t, eins+".meta", "privat")
			case "doppelt":
				schreibeProbe(t, m.lockPath, "{\"lockfileVersion\":2,\"lockfileVersion\":1,\"plugins\":{}}")
			case "unvollstaendig":
				schreibeProbe(t, m.lockPath, "{\"lockfileVersion\":1}")
			case "unlesbar":
				require.NoError(t, os.Chmod(m.pluginsDir, 0300))
				defer os.Chmod(m.pluginsDir, 0700)
			case "fehlende-liste":
				require.NoError(t, os.Symlink("fehlt", m.lockPath))
			case "rueckverweis":
				require.NoError(t, os.RemoveAll(m.pluginsDir))
				require.NoError(t, os.Symlink(".", m.pluginsDir))
				schreibeProbe(t, manifest, "{\"id\":\"eins\"}")
				schreibeProbe(t, notiz, "privat")
				var err error
				m, err = NewManager()
				require.NoError(t, err)
			}
			vor, fehlt := os.ReadFile(m.lockPath)
			require.Error(t, m.UninstallByIDOrName(frage))
			require.FileExists(t, notiz)
			nach, err := os.ReadFile(m.lockPath)
			require.Equal(t, os.IsNotExist(fehlt), os.IsNotExist(err))
			require.Equal(t, vor, nach)
		})
	}
}

func TestEntfernenSchuetztNachbardatei(t *testing.T) {
	m := testOrdner(t)
	schreibeProbe(t, filepath.Join(m.pluginsDir, "eins", "plugin.json"), "{\"id\":\"eins\"}")
	schreibeProbe(t, m.lockPath+".tmp", "unbekannt")
	require.NoError(t, m.UninstallByIDOrName("eins"))
	require.NoDirExists(t, filepath.Join(m.pluginsDir, "eins"))
	data, err := os.ReadFile(m.lockPath + ".tmp")
	require.NoError(t, err)
	require.Equal(t, "unbekannt", string(data))
}

// Während die Liste geschrieben wird, wird der gewählte Eintrag ausgetauscht.
type tauschFS struct {
	*afero.OsFs
	tausch func()
}

func (fs *tauschFS) Rename(von, nach string) error {
	if err := fs.OsFs.Rename(von, nach); err != nil {
		return err
	}
	if fs.tausch != nil {
		fs.tausch()
		fs.tausch = nil
	}
	return nil
}

func TestEntfernenErkenntTausch(t *testing.T) {
	m := testOrdner(t)
	eins := filepath.Join(m.pluginsDir, "eins")
	schreibeProbe(t, filepath.Join(eins, "plugin.json"), "{\"id\":\"eins\"}")
	lock := NewPluginLockfile()
	lock.Plugins["eins"] = LockedPlugin{Repo: testQuelle, Commit: testCommit}
	require.NoError(t, m.lockStore().Write(lock))
	m.fs = &tauschFS{&afero.OsFs{}, func() {
		require.NoError(t, os.Rename(eins, eins+"-alt"))
		schreibeProbe(t, filepath.Join(eins, "plugin.json"), "{\"id\":\"eins\"}")
		schreibeProbe(t, filepath.Join(eins, "notiz"), "privat")
	}}
	require.Error(t, m.UninstallByIDOrName("eins"))
	require.FileExists(t, filepath.Join(eins, "notiz"))
	require.FileExists(t, filepath.Join(eins+"-alt", "plugin.json"))
	got, err := m.lockStore().Load()
	require.NoError(t, err)
	require.Equal(t, lock, got)
}

func TestEntfernenErkenntNeueListe(t *testing.T) {
	m := testOrdner(t)
	manifest := filepath.Join(m.pluginsDir, "eins", "plugin.json")
	schreibeProbe(t, manifest, "{\"id\":\"eins\"}")
	lock := NewPluginLockfile()
	lock.Plugins["eins"] = LockedPlugin{Repo: testQuelle, Commit: testCommit}
	require.NoError(t, m.lockStore().Write(lock))
	m.fs = &tauschFS{&afero.OsFs{}, func() {
		schreibeProbe(t, m.lockPath, "inzwischen geändert")
	}}
	require.Error(t, m.UninstallByIDOrName("eins"))
	require.FileExists(t, manifest)
	data, err := os.ReadFile(m.lockPath)
	require.NoError(t, err)
	require.Equal(t, "inzwischen geändert", string(data))
}
