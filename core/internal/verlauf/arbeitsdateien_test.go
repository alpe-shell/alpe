package verlauf

import (
	"os"
	"path/filepath"
	"syscall"
	"testing"

	"github.com/stretchr/testify/require"
)

func TestFremderInhaltUnterArbeitsnamen(t *testing.T) {
	for _, name := range []string{"db.compact", ".compact-5372917", ".compact-alpe-78934"} {
		t.Run(name, func(t *testing.T) {
			dir := t.TempDir()
			path, arbeit := filepath.Join(dir, "db"), filepath.Join(dir, name)
			db, err := Oeffnen(path, nil, []byte("Tage"))
			require.NoError(t, err)
			require.NoError(t, db.Close())
			inhalt := []byte("Fremder Text")
			require.NoError(t, os.WriteFile(arbeit, inhalt, 0600))
			var info Datei
			db, err = Oeffnen(path, &info, []byte("Tage"))
			require.NoError(t, err)
			defer func() { db.Close() }()
			require.FileExists(t, arbeit)
			ok, err := Ersetzen(&db, path, &info, nil, nil)
			require.True(t, ok)
			require.ErrorIs(t, err, Teilweise)
			b, err := os.ReadFile(arbeit)
			require.NoError(t, err)
			require.Equal(t, inhalt, b)
			for _, kopf := range []string{"leer", "erste Seite", "zweite Seite"} {
				var test []byte
				if kopf != "leer" {
					test, err = os.ReadFile(path)
					require.NoError(t, err)
					start := 16
					if kopf == "erste Seite" {
						start += db.Info().PageSize
					}
					clear(test[start : start+4])
				}
				require.NoError(t, os.WriteFile(arbeit, test, 0600))
				ok, err := Ersetzen(&db, path, &info, nil, nil)
				require.True(t, ok)
				require.NoError(t, err)
				require.NoFileExists(t, arbeit)
			}
		})
	}
}

func TestAlteDateienUndGesperrteArbeit(t *testing.T) {
	for _, name := range []string{"db.compact", ".compact-5372917", ".compact-alpe-78934"} {
		t.Run(name, func(t *testing.T) {
			dir := t.TempDir()
			path, arbeit := filepath.Join(dir, "db"), filepath.Join(dir, name)
			var info Datei
			db, err := Oeffnen(path, &info, []byte("Tage"))
			require.NoError(t, err)
			defer func() { db.Close() }()
			datei, err := os.OpenFile(arbeit, os.O_CREATE|os.O_EXCL|os.O_RDWR, 0600)
			require.NoError(t, err)
			defer datei.Close()
			require.NoError(t, syscall.Flock(int(datei.Fd()), syscall.LOCK_EX|syscall.LOCK_NB))
			original, err := os.ReadFile(path)
			require.NoError(t, err)
			_, err = datei.Write(original)
			require.NoError(t, err)
			ok, err := Ersetzen(&db, path, &info, nil, nil)
			require.True(t, ok)
			require.ErrorIs(t, err, Teilweise)
			b, err := os.ReadFile(arbeit)
			require.NoError(t, err)
			require.Equal(t, original, b)
			require.NoError(t, syscall.Flock(int(datei.Fd()), syscall.LOCK_UN))
			ok, err = Ersetzen(&db, path, &info, nil, nil)
			require.True(t, ok)
			require.NoError(t, err)
			require.NoFileExists(t, arbeit)
		})
	}
}

func TestArbeitsdateiAlsEinzigeDatenbank(t *testing.T) {
	for _, name := range []string{"fehlt", "leer", "beschädigt"} {
		t.Run(name, func(t *testing.T) {
			dir := t.TempDir()
			path, arbeit := filepath.Join(dir, "db"), filepath.Join(dir, ".compact-7391")
			db, err := Oeffnen(path, nil, []byte("Tage"))
			require.NoError(t, err)
			require.NoError(t, db.Close())
			require.NoError(t, os.Rename(path, arbeit))
			vorher, err := os.ReadFile(arbeit)
			require.NoError(t, err)
			switch name {
			case "leer":
				require.NoError(t, os.WriteFile(path, nil, 0600))
			case "beschädigt":
				require.NoError(t, os.WriteFile(path, []byte("nicht lesbar"), 0600))
			}
			for range 2 {
				db, err := Oeffnen(path, nil, []byte("Tage"))
				require.Error(t, err)
				require.Nil(t, db)
				nachher, err := os.ReadFile(arbeit)
				require.NoError(t, err)
				require.Equal(t, vorher, nachher)
			}
		})
	}
}

func TestRettungskopienUndFremdeDateien(t *testing.T) {
	for _, name := range []string{"db.corrupt", "db.corrupt.12", "db.salvage", ".recover-1999"} {
		t.Run(name, func(t *testing.T) {
			dir := t.TempDir()
			path := filepath.Join(dir, "db")
			var info Datei
			db, err := Oeffnen(path, &info, []byte("Tage"))
			require.NoError(t, err)
			defer func() { db.Close() }()
			for _, datei := range []string{name, ".compact-erhalten", "db.compact.1", "anderer"} {
				require.NoError(t, os.WriteFile(filepath.Join(dir, datei), []byte("behalten"), 0600))
			}
			link := filepath.Join(dir, ".compact-934737")
			require.NoError(t, os.Symlink("anderer", link))
			require.NoError(t, os.Link(filepath.Join(dir, "anderer"), filepath.Join(dir, "db.compact")))
			ok, err := Ersetzen(&db, path, &info, nil, nil)
			require.True(t, ok)
			require.ErrorIs(t, err, Teilweise)
			for _, datei := range []string{name, ".compact-erhalten", "db.compact.1", "anderer", "db.compact"} {
				b, err := os.ReadFile(filepath.Join(dir, datei))
				require.NoError(t, err)
				require.Equal(t, "behalten", string(b))
			}
			ziel, err := os.Readlink(link)
			require.NoError(t, err)
			require.Equal(t, "anderer", ziel)
		})
	}
}
