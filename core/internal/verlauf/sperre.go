package verlauf

import (
	"errors"
	"os"
	"time"

	bolt "go.etcd.io/bbolt"
	"golang.org/x/sys/unix"
)

// Datei hält die Identität und den von bbolt gesperrten Deskriptor zusammen.
// Nur bbolt öffnet und schliesst den Deskriptor.
type Datei struct {
	os.FileInfo
	file *os.File
}

const sperrfrist = time.Second

// Ältere Dienste öffnen zuerst den Pfad und warten dann bis zu einer
// Sekunde auf flock. Nach dem Umbenennen dürfen sie die entsperrte, nun
// namenlose Datei nicht zum Schreiben übernehmen. Eine Schreib-Lease auf
// genau dieser alten Datei gelingt nur, wenn kein zweiter Öffner mehr da
// ist. Ohne konkurrierenden Zugriff kann bbolt sie sofort schliessen.
func (alt Datei) schliessen(db *bolt.DB) error {
	if alt.file != nil {
		ende := time.Now().Add(sperrfrist + 250*time.Millisecond)
		for {
			_, err := unix.FcntlInt(alt.file.Fd(), unix.F_SETLEASE, unix.F_WRLCK)
			if err == nil {
				_, _ = unix.FcntlInt(alt.file.Fd(), unix.F_SETLEASE, unix.F_UNLCK)
				break
			}
			rest := time.Until(ende)
			if rest <= 0 {
				break
			}
			if !errors.Is(err, unix.EAGAIN) {
				// Ohne Unterstützung des Dateisystems die ganze Frist halten.
				time.Sleep(rest)
				break
			}
			time.Sleep(min(rest, 25*time.Millisecond))
		}
	}
	return db.Close()
}

// Frühere Fassungen geben vor dem Umbenennen von db.compact bereits die
// Sperre frei. Eine gerade geschriebene Arbeitsdatei erst nach der Frist
// als verwaist behandeln und die ursprüngliche Identität erneut prüfen.
func alterAustausch(path string, info os.FileInfo) bool {
	arbeit := path + ".compact"
	ende := time.Now().Add(sperrfrist)
	for time.Now().Before(ende) {
		f, err := os.Lstat(arbeit)
		if err != nil || !eigeneDatei(f) || time.Since(f.ModTime()) > 2*sperrfrist {
			break
		}
		time.Sleep(25 * time.Millisecond)
	}
	return !dieselbeDatei(path, info)
}
