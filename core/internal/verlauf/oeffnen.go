// Package verlauf schützt die lokalen Verlaufsdaten beim Öffnen und Ersetzen.
package verlauf

import (
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"runtime/debug"
	"syscall"

	bolt "go.etcd.io/bbolt"
	berrors "go.etcd.io/bbolt/errors"
)

var errSeite = errors.New("damaged database page")

func beschaedigt(err error) bool {
	return errors.Is(err, berrors.ErrInvalid) || errors.Is(err, berrors.ErrChecksum) || errors.Is(err, errSeite)
}

func eigeneDatei(info os.FileInfo) bool {
	stat, ok := info.Sys().(*syscall.Stat_t)
	return ok && info.Mode().IsRegular() && stat.Uid == uint32(os.Geteuid()) && stat.Nlink == 1
}

func dieselbeDatei(path string, identity os.FileInfo) bool {
	info, err := os.Lstat(path)
	return err == nil && identity != nil && eigeneDatei(info) && info.Mode().Perm()&0200 != 0 && os.SameFile(identity, info)
}

// Die Sperre kann erst nach einem Austausch frei werden. In diesem Fall
// darf keine bestätigte Änderung mehr an den alten Deskriptor gehen.
func oeffnen(path string, original os.FileInfo, nurLesen bool) (db *bolt.DB, stand *Datei, err error) {
	var file *os.File
	var info os.FileInfo
	defer func() {
		if recover() != nil {
			if file != nil {
				file.Close()
			}
			db, err = nil, errSeite
		}
	}()
	defer debug.SetPanicOnFault(debug.SetPanicOnFault(true))
	db, err = bolt.Open(path, 0600, &bolt.Options{
		Timeout:  sperrfrist,
		ReadOnly: nurLesen,
		OpenFile: func(name string, flags int, mode os.FileMode) (*os.File, error) {
			if original == nil {
				flags |= os.O_EXCL
			} else {
				flags &^= os.O_CREATE
			}
			f, err := os.OpenFile(name, flags|syscall.O_NOFOLLOW|syscall.O_NONBLOCK, mode)
			if err != nil {
				return nil, err
			}
			file = f
			info, err = f.Stat()
			if err == nil && (!eigeneDatei(info) || (original != nil && !os.SameFile(info, original))) {
				err = os.ErrInvalid
			}
			if err != nil {
				f.Close()
				return nil, err
			}
			return f, nil
		},
	})
	if err == nil && (!dieselbeDatei(path, info) || !nurLesen && alterAustausch(path, info)) {
		db.Close()
		return nil, nil, os.ErrInvalid
	}
	return db, &Datei{info, file}, err
}

// bbolt meldet defekte Seiten auch per Panic oder Speicherzugriffsfehler.
// Weder einen Seitenausschnitt noch einen Pfad in die Antwort übernehmen.
func pruefen(db *bolt.DB, buckets [][]byte) (err error) {
	defer func() {
		if recover() != nil {
			err = errSeite
		}
	}()
	defer debug.SetPanicOnFault(debug.SetPanicOnFault(true))
	fehlt := false
	err = db.View(func(tx *bolt.Tx) error {
		for _, name := range buckets {
			b := tx.Bucket(name)
			if b == nil {
				fehlt = true
				continue
			}
			if err := b.ForEach(func(_, _ []byte) error { return nil }); err != nil {
				return err
			}
		}
		return nil
	})
	if err != nil || !fehlt {
		return err
	}
	return db.Update(func(tx *bolt.Tx) error {
		for _, name := range buckets {
			if _, err := tx.CreateBucketIfNotExists(name); err != nil {
				return err
			}
		}
		return nil
	})
}

// Oeffnen unterscheidet beschädigte Daten von Schreibfehlern, belegten
// Sperren und neueren Dateiformaten. Eine intakte Datei bleibt unverändert.
func Oeffnen(path string, identity *Datei, buckets ...[]byte) (*bolt.DB, error) {
	dir, err := os.Lstat(filepath.Dir(path))
	if err != nil {
		return nil, err
	}
	if !dir.IsDir() || dir.Sys().(*syscall.Stat_t).Uid != uint32(os.Geteuid()) || dir.Mode().Perm()&0022 != 0 {
		return nil, os.ErrPermission
	}
	original, err := os.Lstat(path)
	if err != nil && !os.IsNotExist(err) {
		return nil, err
	}
	if original != nil && (!eigeneDatei(original) || original.Mode().Perm()&0200 == 0) {
		return nil, os.ErrPermission
	}
	if (original == nil || original.Size() == 0) && arbeitVorhanden(path) {
		return nil, errors.New("history recovery required")
	}
	db, info, err := oeffnen(path, original, false)
	if err == nil {
		if err = pruefen(db, buckets); err != nil {
			db.Close()
		}
	}
	if err != nil && original != nil && beschaedigt(err) && !arbeitVorhanden(path) {
		db, info, err = retten(path, original, buckets)
	}
	if err != nil {
		return nil, err
	}
	if identity != nil {
		*identity = *info
	}
	// Ein Rest sperrt den lesbaren Verlauf nicht. Beim Leeren wird er
	// erneut geprüft und gegebenenfalls als Teilerfolg gemeldet.
	_ = aufraeumen(path, info.FileInfo)
	return db, nil
}

func lesbaresRetten(path string, original os.FileInfo, dst *bolt.DB) (err error) {
	defer func() {
		if recover() != nil {
			err = errSeite
		}
	}()
	defer debug.SetPanicOnFault(debug.SetPanicOnFault(true))
	src, _, err := oeffnen(path, original, true)
	if err != nil {
		return err
	}
	defer src.Close()
	// Vor der ersten unlesbaren Seite abgeschlossene Blöcke bleiben erhalten.
	return bolt.Compact(dst, src, 64<<10)
}

// Die alte Datei erhält einen zweiten, dauerhaften Namen, bevor der
// geprüfte Ersatz an ihre Stelle tritt. Keine ältere Sicherung überschreiben.
func retten(path string, original os.FileInfo, buckets [][]byte) (*bolt.DB, *Datei, error) {
	dir, err := os.Open(filepath.Dir(path))
	if err != nil {
		return nil, nil, err
	}
	defer dir.Close()
	tmp, err := os.CreateTemp(dir.Name(), ".recover-*")
	if err != nil {
		return nil, nil, err
	}
	info, err := tmp.Stat()
	if err != nil {
		tmp.Close()
		return nil, nil, err
	}
	defer func() {
		if dieselbeDatei(tmp.Name(), info) {
			os.Remove(tmp.Name())
		}
	}()
	db, err := bolt.Open(tmp.Name(), 0600, &bolt.Options{
		OpenFile: func(string, int, os.FileMode) (*os.File, error) { return tmp, nil },
	})
	if err != nil {
		return nil, nil, err
	}
	ersetzt := false
	defer func() {
		if !ersetzt {
			db.Close()
		}
	}()
	if err := lesbaresRetten(path, original, db); err != nil && !beschaedigt(err) {
		return nil, nil, err
	}
	if err := pruefen(db, buckets); err != nil {
		return nil, nil, err
	}
	if err := db.Sync(); err != nil {
		return nil, nil, err
	}

	alt, err := os.OpenFile(path, os.O_RDWR|syscall.O_NOFOLLOW|syscall.O_NONBLOCK, 0)
	if err != nil {
		return nil, nil, err
	}
	defer alt.Close()
	if err := syscall.Flock(int(alt.Fd()), syscall.LOCK_EX|syscall.LOCK_NB); err != nil {
		return nil, nil, err
	}
	jetzt, err := alt.Stat()
	if err != nil || !os.SameFile(original, jetzt) || jetzt.Size() != original.Size() ||
		!jetzt.ModTime().Equal(original.ModTime()) || !dieselbeDatei(path, original) || !dieselbeDatei(tmp.Name(), info) {
		return nil, nil, os.ErrInvalid
	}
	name := path + ".corrupt"
	for i := 1; ; i++ {
		err = os.Link(path, name)
		if err == nil {
			break
		}
		if !os.IsExist(err) {
			return nil, nil, err
		}
		name = fmt.Sprintf("%s.corrupt.%d", path, i)
	}
	if err := dir.Sync(); err != nil {
		return nil, nil, err
	}
	if err := os.Rename(tmp.Name(), path); err != nil {
		return nil, nil, err
	}
	if err := dir.Sync(); err != nil {
		return nil, nil, err
	}
	ersetzt = true
	return db, &Datei{info, tmp}, nil
}
