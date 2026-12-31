package verlauf

import (
	"errors"
	"os"
	"path/filepath"
	"runtime/debug"
	"syscall"

	bolt "go.etcd.io/bbolt"
)

// Nach aussen gelangen weder der Pfad noch die Daten einer beschädigten Seite.
var (
	Nichts    = errors.New("history not cleared")
	Teilweise = errors.New("history partially cleared")
	Unklar    = errors.New("history clear outcome unknown")
)

type Auswahl func(bucket, key, value []byte) bool

// Nur die verbleibenden Zeilen gelangen in die neue Datei. Auch deren
// freie Seiten können darum keine verworfene Zeile enthalten. Begrenzte
// Transaktionen halten bei grossen Bildern den Speicherbedarf klein.
func kopieren(src *bolt.Tx, neu *bolt.DB, behalten Auswahl) error {
	tx, err := neu.Begin(true)
	if err != nil {
		return err
	}
	defer func() {
		if tx != nil {
			tx.Rollback()
		}
	}()
	const block = 48 << 20
	var groesse int
	err = src.ForEach(func(name []byte, b *bolt.Bucket) error {
		ziel, err := tx.CreateBucket(name)
		if err != nil {
			return err
		}
		if err := ziel.SetSequence(b.Sequence()); err != nil {
			return err
		}
		return b.ForEach(func(k, v []byte) error {
			if v == nil { // Unbekannte verschachtelte Struktur nie überschreiben.
				return Nichts
			}
			if behalten != nil && !behalten(name, k, v) {
				return nil
			}
			if groesse != 0 && groesse+len(k)+len(v) > block {
				if err := tx.Commit(); err != nil {
					return err
				}
				tx, err = neu.Begin(true)
				if err != nil {
					return err
				}
				ziel = tx.Bucket(name)
				groesse = 0
			}
			groesse += len(k) + len(v)
			ziel.FillPercent = 1
			return ziel.Put(k, v)
		})
	})
	if err != nil {
		return err
	}
	return tx.Commit()
}

// Ersetzen hält alte und neue Datenbank über den atomaren Austausch
// hinweg gesperrt. Der Aufrufer sperrt seine Zugriffe auf db und identity.
// Vor dem Austausch bleibt das Original auch bei einem Schreibfehler intakt.
func Ersetzen(db **bolt.DB, path string, identity *Datei, behalten Auswahl, vorAustausch func() error) (bool, error) {
	return schreiben(db, path, identity, behalten, vorAustausch, nil)
}

// Aendern führt eine gewöhnliche Schreibtransaktion aus. Gibt aendern true
// zurück, werden die Änderungen ausschliesslich in der neuen Datei wirksam.
// So bleibt unter anderem beim Erreichen der Grössengrenze auch das Einfügen
// des nächsten Eintrags mit dem Entfernen des ältesten unteilbar.
func Aendern(db **bolt.DB, path string, identity *Datei, aendern func(*bolt.Tx) (bool, error)) (bool, error) {
	return schreiben(db, path, identity, nil, nil, aendern)
}

func schreiben(db **bolt.DB, path string, identity *Datei, behalten Auswahl, vorAustausch func() error, aendern func(*bolt.Tx) (bool, error)) (ersetzt bool, err error) {
	if *db == nil || (*db).IsReadOnly() || !dieselbeDatei(path, identity.FileInfo) {
		return false, Nichts
	}
	defer func() {
		if recover() != nil {
			err = Nichts
			if ersetzt {
				err = Unklar
			}
		}
	}()
	defer debug.SetPanicOnFault(debug.SetPanicOnFault(true))
	src, err := (*db).Begin(true)
	if err != nil {
		return false, Nichts
	}
	defer src.Rollback()
	if aendern != nil {
		wechsel, err := aendern(src)
		if err != nil {
			return false, err
		}
		if !wechsel {
			return false, src.Commit()
		}
	}
	dir, err := os.OpenFile(filepath.Dir(path), os.O_RDONLY|syscall.O_DIRECTORY|syscall.O_NOFOLLOW, 0)
	if err != nil {
		return false, Nichts
	}
	defer dir.Close()
	ordner, err := dir.Stat()
	if err != nil || ordner.Sys().(*syscall.Stat_t).Uid != uint32(os.Geteuid()) || ordner.Mode().Perm()&0222 != 0200 {
		return false, Nichts
	}
	rest := aufraeumen(path, identity.FileInfo)
	tmp, err := os.CreateTemp(dir.Name(), ".compact-alpe-*")
	if err != nil {
		return false, Nichts
	}
	info, err := tmp.Stat()
	if err != nil {
		tmp.Close()
		return false, Nichts
	}
	defer func() {
		if !ersetzt && dieselbeDatei(tmp.Name(), info) {
			os.Remove(tmp.Name())
		}
	}()
	// Nur die unfertige Kopie darf zwischen den Blöcken auf die Synchronisation
	// verzichten. Vor dem Umbenennen muss die gesamte Datei geschrieben sein.
	neu, err := bolt.Open(tmp.Name(), 0600, &bolt.Options{
		NoSync:     true,
		NoGrowSync: true,
		OpenFile:   func(string, int, os.FileMode) (*os.File, error) { return tmp, nil },
	})
	if err != nil {
		return false, Nichts
	}
	defer func() {
		if !ersetzt {
			neu.Close()
		}
	}()
	if kopieren(src, neu, behalten) != nil || src.Rollback() != nil {
		return false, Nichts
	}
	neu.NoSync, neu.NoGrowSync = false, false
	if neu.Sync() != nil || (vorAustausch != nil && vorAustausch() != nil) {
		return false, Nichts
	}
	jetzt, err := os.Lstat(dir.Name())
	if err != nil || !os.SameFile(ordner, jetzt) || !dieselbeDatei(path, identity.FileInfo) || !dieselbeDatei(tmp.Name(), info) {
		return false, Nichts
	}
	if os.Rename(tmp.Name(), path) != nil {
		return false, Nichts
	}
	alt, datei := *db, *identity
	*db, *identity, ersetzt = neu, Datei{info, tmp}, true
	if errors.Join(dir.Sync(), datei.schliessen(alt)) != nil || rest == Unklar {
		return true, Unklar
	}
	return true, aufraeumen(path, info)
}
