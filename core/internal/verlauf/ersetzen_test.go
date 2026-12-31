package verlauf

import (
	"bytes"
	"os"
	"path/filepath"
	"testing"

	"github.com/stretchr/testify/require"
	bolt "go.etcd.io/bbolt"
)

func TestAustauschUndAbbruch(t *testing.T) {
	for _, art := range []string{"erfolg", "abbruch", "weitere Kopie", "Sicherung", "nicht einsehbar", "verwechselt", "umgeleitet"} {
		t.Run(art, func(t *testing.T) {
			dir := t.TempDir()
			path := filepath.Join(dir, "db")
			var id Datei
			db, err := Oeffnen(path, &id)
			require.NoError(t, err)
			defer func() { require.NoError(t, db.Close()) }()
			const wort = "urleeresBeispiel27"
			require.NoError(t, db.Update(func(tx *bolt.Tx) error {
				b, err := tx.CreateBucket([]byte("Tage"))
				if err != nil {
					return err
				}
				if err = b.Put([]byte("behalten"), []byte("vorher")); err != nil {
					return err
				}
				if err = b.SetSequence(100); err != nil {
					return err
				}
				return b.Put([]byte("entfernen"), []byte(wort))
			}))
			alt := id
			var soll error
			erfolgt := true
			zustimmen := func() error { return nil }
			stattdessen := filepath.Join(dir, "andere")
			switch art {
			case "abbruch":
				zustimmen = func() error { return os.ErrClosed }
				erfolgt, soll = false, Nichts
			case "weitere Kopie":
				require.NoError(t, os.Link(path, stattdessen))
				erfolgt, soll = false, Nichts
			case "Sicherung":
				require.NoError(t, os.WriteFile(path+".corrupt.2", []byte(wort), 0600))
				soll = Teilweise
			case "nicht einsehbar":
				if os.Geteuid() == 0 {
					t.Skip("root übergeht die fehlende Leseberechtigung")
				}
				zustimmen = func() error { return os.Chmod(dir, 0300) }
				defer os.Chmod(dir, 0700)
				soll = Unklar
			case "verwechselt":
				zustimmen = func() error {
					if err := os.Rename(path, stattdessen); err != nil {
						return err
					}
					return os.WriteFile(path, []byte("andere Datei"), 0600)
				}
				erfolgt, soll = false, Nichts
			case "umgeleitet":
				link := filepath.Join(dir, "verweis")
				require.NoError(t, os.Symlink(path, link))
				path = link
				erfolgt, soll = false, Nichts
			}

			gewechselt, err := Ersetzen(&db, path, &id, func(_, k, _ []byte) bool {
				return !bytes.Equal(k, []byte("entfernen"))
			}, zustimmen)
			require.ErrorIs(t, err, soll)
			require.Equal(t, erfolgt, gewechselt)
			require.False(t, db.NoSync)
			require.False(t, db.NoGrowSync)
			require.Equal(t, !erfolgt, os.SameFile(alt.FileInfo, id.FileInfo))
			require.NoError(t, os.Chmod(dir, 0700))
			if art == "verwechselt" {
				andere, err := os.ReadFile(path)
				require.NoError(t, err)
				require.Equal(t, "andere Datei", string(andere))
				path = stattdessen
			}
			raw, err := os.ReadFile(path)
			require.NoError(t, err)
			require.Equal(t, !erfolgt, bytes.Contains(raw, []byte(wort)))
			if art == "Sicherung" {
				kopie, err := os.ReadFile(path + ".corrupt.2")
				require.NoError(t, err)
				require.Equal(t, wort, string(kopie))
			}
			info, err := os.Stat(path)
			require.NoError(t, err)
			require.True(t, os.SameFile(id.FileInfo, info))
			require.Equal(t, os.FileMode(0600), info.Mode().Perm())
			tmp, err := filepath.Glob(filepath.Join(dir, ".compact-*"))
			require.NoError(t, err)
			require.Empty(t, tmp)
			require.NoError(t, db.Update(func(tx *bolt.Tx) error {
				b := tx.Bucket([]byte("Tage"))
				require.Equal(t, []byte("vorher"), b.Get([]byte("behalten")))
				n, err := b.NextSequence()
				require.Equal(t, uint64(101), n)
				return err
			}))
		})
	}
}
