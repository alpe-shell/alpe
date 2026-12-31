package verlauf

import (
	"os"
	"path/filepath"
	"testing"

	"github.com/stretchr/testify/require"
	bolt "go.etcd.io/bbolt"
)

func TestIntakterVerlaufBleibtBeimOeffnenBytegleich(t *testing.T) {
	path := filepath.Join(t.TempDir(), "db")
	var original Datei
	db, err := Oeffnen(path, &original, []byte("clipboard"))
	require.NoError(t, err)
	require.NoError(t, db.Update(func(tx *bolt.Tx) error {
		return tx.Bucket([]byte("clipboard")).Put([]byte("1"), []byte("Vorher"))
	}))
	require.NoError(t, db.Close())
	vorher, err := os.ReadFile(path)
	require.NoError(t, err)
	var geoeffnet Datei
	db, err = Oeffnen(path, &geoeffnet, []byte("clipboard"))
	require.NoError(t, err)
	require.NoError(t, db.Close())
	require.True(t, os.SameFile(original.FileInfo, geoeffnet.FileInfo))
	nachher, err := os.ReadFile(path)
	require.NoError(t, err)
	require.Equal(t, vorher, nachher)
	require.NoError(t, os.Chmod(path, 0400))
	_, err = Oeffnen(path, nil, []byte("clipboard"))
	require.ErrorIs(t, err, os.ErrPermission)
	require.NoFileExists(t, path+".corrupt")
}

func TestDatenbankMitFremdemZweitnamenBleibtUnberuehrt(t *testing.T) {
	dir := t.TempDir()
	path, original := filepath.Join(dir, "db"), filepath.Join(dir, "original")
	require.NoError(t, os.WriteFile(original, []byte("Original"), 0600))
	require.NoError(t, os.Link(original, path))
	_, err := Oeffnen(path, nil, []byte("clipboard"))
	require.ErrorIs(t, err, os.ErrPermission)
	inhalt, err := os.ReadFile(original)
	require.NoError(t, err)
	require.Equal(t, "Original", string(inhalt))
	require.NoFileExists(t, path+".corrupt")
}
