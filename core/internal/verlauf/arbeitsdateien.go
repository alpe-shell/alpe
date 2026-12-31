package verlauf

import (
	"encoding/binary"
	"os"
	"path/filepath"
	"regexp"
	"strings"
	"syscall"
)

// os.CreateTemp hängt eine dezimale Zufallszahl an. Ältere Fassungen
// benutzten auch den festen Namen db.compact.
var arbeitsname = regexp.MustCompile("^\\.compact-(alpe-)?[0-9]{1,10}$")

func arbeitsdatei(db, name string) bool {
	return name == db+".compact" || arbeitsname.MatchString(name)
}

// Fehlt das Original oder ist es beschädigt, könnte die Arbeitsdatei die
// einzige verwendbare Datenbank sein. Dann nichts anlegen oder aufräumen.
func arbeitVorhanden(path string) bool {
	eintraege, err := os.ReadDir(filepath.Dir(path))
	if err != nil {
		return true
	}
	for _, e := range eintraege {
		if e.Type().IsRegular() && arbeitsdatei(filepath.Base(path), e.Name()) {
			return true
		}
	}
	return false
}

// Nach einem Abbruch kann die Datei noch leer oder eine der beiden
// Metaseiten unvollständig sein. Wie bbolt die möglichen Seitengrössen
// prüfen. Der Name allein berechtigt nicht zum Löschen fremder Daten.
func arbeitsinhalt(f *os.File, groesse int64) bool {
	const (
		kopf  = 16
		magic = 0xed0cdaed
	)
	if groesse == 0 {
		return true
	}
	var b [4]byte
	for pos := int64(0); pos <= 16<<20 && pos+kopf+4 <= groesse; pos = max(1024, pos*2) {
		if _, err := f.ReadAt(b[:], pos+kopf); err != nil {
			return false
		}
		if binary.NativeEndian.Uint32(b[:]) == magic {
			return true
		}
	}
	return false
}

func entferneArbeit(path string, vorher os.FileInfo) bool {
	if !eigeneDatei(vorher) {
		return false
	}
	f, err := os.OpenFile(path, os.O_RDONLY|syscall.O_NOFOLLOW|syscall.O_NONBLOCK, 0)
	if err != nil {
		return os.IsNotExist(err)
	}
	defer f.Close()
	// Auch der Schreiber der Arbeitsdatei hält die bbolt-Sperre.
	if syscall.Flock(int(f.Fd()), syscall.LOCK_EX|syscall.LOCK_NB) != nil {
		return false
	}
	jetzt, err := f.Stat()
	if err != nil || !os.SameFile(vorher, jetzt) || !arbeitsinhalt(f, jetzt.Size()) || !dieselbeDatei(path, jetzt) {
		return false
	}
	return os.Remove(path) == nil
}

// Nur unter der Sperre einer bereits geprüften aktiven Datei aufrufen.
// Alte Rettungskopien können den ganzen Verlauf enthalten. Sie bleiben
// erhalten und verhindern eine uneingeschränkte Erfolgsmeldung.
func aufraeumen(path string, identity os.FileInfo) error {
	if !dieselbeDatei(path, identity) {
		return Unklar
	}
	dir, err := os.OpenFile(filepath.Dir(path), os.O_RDONLY|syscall.O_DIRECTORY|syscall.O_NOFOLLOW, 0)
	if err != nil {
		return Unklar
	}
	defer dir.Close()
	info, err := dir.Stat()
	if err != nil || info.Sys().(*syscall.Stat_t).Uid != uint32(os.Geteuid()) || info.Mode().Perm()&0022 != 0 {
		return Unklar
	}
	eintraege, err := dir.ReadDir(-1)
	if err != nil {
		return Unklar
	}
	name := filepath.Base(path)
	var rest reste
	entfernt := false
	for _, e := range eintraege {
		n := e.Name()
		if !e.Type().IsRegular() {
			continue
		}
		switch {
		case n == name+".corrupt", strings.HasPrefix(n, name+".corrupt."):
			rest |= sicherungen
		case n == name+".salvage":
			rest |= rettung
		case strings.HasPrefix(n, ".recover-"):
			rest |= bergung
		case arbeitsdatei(name, n):
			vorher, err := e.Info()
			if os.IsNotExist(err) {
				continue
			}
			if err != nil || !dieselbeDatei(path, identity) {
				return Unklar
			}
			if !entferneArbeit(filepath.Join(dir.Name(), n), vorher) {
				if n == name+".compact" {
					rest |= alteArbeit
				} else {
					rest |= arbeit
				}
			} else {
				entfernt = true
			}
		}
	}
	if entfernt && dir.Sync() != nil {
		return Unklar
	}
	if rest != 0 {
		return rest
	}
	return nil
}
