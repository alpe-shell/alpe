package verlauf

import (
	"path/filepath"
	"strings"

	"github.com/duxlabs-dev/dux-go/ipc"
)

type reste uint8

const (
	sicherungen reste = 1 << iota
	rettung
	bergung
	alteArbeit
	arbeit
	bilder
)

func (reste) Error() string { return Teilweise.Error() }
func (reste) Unwrap() error { return Teilweise }

// MitBildresten bewahrt auch den Hinweis auf eine alte Rettungskopie.
func MitBildresten(err error) error {
	r, _ := err.(reste)
	return r | bilder
}

// MeldeFehler nennt dem aufrufenden Client bei Teilerfolg den Ordner und
// feste Dateimuster. Nie Inhalte, einzelne Dateinamen oder den privaten
// Pfad ins Protokoll schreiben (RespondError würde ihn mitprotokollieren).
func MeldeFehler(conn *ipc.ConnWriter, id int, err error, path string) {
	meldung := err.Error()
	if r, ok := err.(reste); ok {
		var arten []string
		for i, art := range []string{"db.corrupt*", "db.salvage", ".recover-*", "db.compact", ".compact-*", "image copies"} {
			if r&(1<<i) != 0 {
				arten = append(arten, art)
			}
		}
		meldung += ": " + strings.Join(arten, ", ") + " in " + filepath.Dir(path)
	}
	_ = conn.WriteResponse(ipc.Response[any]{ID: id, Error: meldung})
}
