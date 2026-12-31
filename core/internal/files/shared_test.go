package files

import (
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"testing"
	"testing/synctest"
	"time"

	"github.com/fsnotify/fsnotify"
	"github.com/stretchr/testify/require"
	"golang.org/x/sys/unix"
)

// quelle steht für den Beobachter des Systems.
type quelle struct {
	events  chan fsnotify.Event
	errs    chan error
	haengt  chan struct{}
	beendet chan struct{}
}

func (q *quelle) Add(string) error              { return nil }
func (q *quelle) Events() <-chan fsnotify.Event { return q.events }
func (q *quelle) Errors() <-chan error          { return q.errs }

func (q *quelle) Close() error {
	if q.haengt != nil {
		<-q.haengt
	}
	close(q.events)
	close(q.beendet)
	return nil
}

type verteilung struct {
	*sharer
	quellen []*quelle
	haengt  chan struct{}
	// gleich liegt schon an, wenn der Beobachter des Systems entsteht.
	gleich []fsnotify.Event
}

func neueVerteilung() *verteilung {
	v := &verteilung{}
	v.sharer = newSharer(func() (notifier, error) {
		q := &quelle{make(chan fsnotify.Event, len(v.gleich)), make(chan error), v.haengt, make(chan struct{})}
		for _, event := range v.gleich {
			q.events <- event
		}
		v.quellen = append(v.quellen, q)
		return q, nil
	})
	return v
}

func (v *verteilung) dazu(t *testing.T, ordner string) notifier {
	t.Helper()
	n, err := v.notifier()
	require.NoError(t, err)
	require.NoError(t, n.Add(ordner))
	return n
}

// Eine Meldung, die sich wiederholt, geht nicht jedes Mal einzeln weiter.
func TestGleicheMeldungenZusammengefasst(t *testing.T) {
	ordner := t.TempDir()
	synctest.Test(t, func(t *testing.T) {
		v := neueVerteilung()
		n := v.dazu(t, ordner)
		for range 1000 {
			v.quellen[0].events <- fsnotify.Event{Name: filepath.Join(ordner, "a"), Op: fsnotify.Write}
		}
		zahl, erste := 0, time.Duration(-1)
		anfang, ende := time.Now(), time.After(time.Second)
		for offen := true; offen; {
			select {
			case <-n.Events():
				if zahl++; erste < 0 {
					erste = time.Since(anfang)
				}
			case <-ende:
				offen = false
			}
		}
		require.Zero(t, erste, "die erste geht sofort")
		require.Equal(t, 2, zahl)
		require.NoError(t, n.Close())
	})
}

// Wer nicht liest, hält weder die anderen noch das Lesen beim System auf.
func TestStehenderEmpfaengerHaeltNiemandenAuf(t *testing.T) {
	ordner := t.TempDir()
	synctest.Test(t, func(t *testing.T) {
		v := neueVerteilung()
		steht, liest := v.dazu(t, ordner), v.dazu(t, ordner)
		require.Len(t, v.quellen, 1)
		for i := range 2 * shareLimit {
			name := filepath.Join(ordner, fmt.Sprint(i))
			v.quellen[0].events <- fsnotify.Event{Name: name, Op: fsnotify.Create}
			if i%1000 == 0 {
				time.Sleep(sharePauseMax)
				for gelesen := ""; gelesen != name; {
					gelesen = (<-liest.Events()).Name
				}
			}
		}
		// Der erste Name war schon unterwegs, der Rest ist ein Überlauf.
		time.Sleep(sharePauseMax)
		synctest.Wait()
		<-steht.Events()
		require.ErrorIs(t, <-steht.Errors(), fsnotify.ErrEventOverflow)
		require.NoError(t, steht.Close())
		require.NoError(t, liest.Close())
	})
}

func TestUeberlaufErreichtAlle(t *testing.T) {
	ordner := t.TempDir()
	synctest.Test(t, func(t *testing.T) {
		v := neueVerteilung()
		a, b := v.dazu(t, ordner), v.dazu(t, ordner)
		v.quellen[0].errs <- errors.New("etwas anderes")
		v.quellen[0].errs <- fsnotify.ErrEventOverflow
		require.ErrorIs(t, <-a.Errors(), fsnotify.ErrEventOverflow)
		require.ErrorIs(t, <-b.Errors(), fsnotify.ErrEventOverflow)
		require.NoError(t, a.Close())
		require.NoError(t, b.Close())
	})
}

// Am alten Pfad kann schon ein anderer Ordner liegen. Neu zu lesen genügt dann
// nicht, der Empfänger muss erfahren, dass seiner weg ist.
func TestOrdnerWegUeberstehtJedenUeberlauf(t *testing.T) {
	for _, ueberlauf := range []string{"zu viele Namen", "vom System davor", "vom System danach"} {
		t.Run(ueberlauf, func(t *testing.T) {
			ordner := t.TempDir()
			synctest.Test(t, func(t *testing.T) {
				v := neueVerteilung()
				n, q := v.dazu(t, ordner), v.quellen[0]
				q.events <- fsnotify.Event{Name: filepath.Join(ordner, "unterwegs"), Op: fsnotify.Create}
				synctest.Wait()
				switch ueberlauf {
				case "zu viele Namen":
					for i := range shareLimit + 1 {
						q.events <- fsnotify.Event{Name: filepath.Join(ordner, fmt.Sprint(i)), Op: fsnotify.Create}
					}
				case "vom System davor":
					q.errs <- fsnotify.ErrEventOverflow
				}
				q.events <- fsnotify.Event{Name: ordner, Op: fsnotify.Rename}
				if ueberlauf == "vom System danach" {
					q.errs <- fsnotify.ErrEventOverflow
				}
				time.Sleep(time.Second)
				require.Equal(t, "unterwegs", filepath.Base((<-n.Events()).Name))
				require.Equal(t, fsnotify.Event{Name: ordner, Op: fsnotify.Rename}, <-n.Events())
				require.NoError(t, n.Close())
			})
		})
	}
}

// Der Ordner verschwindet, bevor der Erste richtig angemeldet ist.
func TestOrdnerWegGleichBeimAnmelden(t *testing.T) {
	ordner := t.TempDir()
	synctest.Test(t, func(t *testing.T) {
		v := neueVerteilung()
		weg := fsnotify.Event{Name: ordner, Op: fsnotify.Rename}
		v.gleich = []fsnotify.Event{weg}
		n := v.dazu(t, ordner)
		require.Equal(t, weg, <-n.Events())
		select {
		case event := <-n.Events():
			require.Fail(t, "noch eine Meldung", event)
		case <-time.After(time.Second):
		}
		require.NoError(t, n.Close())
		<-v.quellen[0].beendet
		require.Empty(t, v.dirs)
	})
}

// Bleibt das Schliessen beim System hängen, geht alles andere weiter, auch
// derselbe Ordner.
func TestHaengendesSchliessenHaeltNichtsAuf(t *testing.T) {
	ordner, anderer := t.TempDir(), t.TempDir()
	synctest.Test(t, func(t *testing.T) {
		v := neueVerteilung()
		v.haengt = make(chan struct{})
		require.NoError(t, v.dazu(t, ordner).Close())
		synctest.Wait()
		for i, pfad := range []string{ordner, anderer} {
			n := v.dazu(t, pfad)
			require.Len(t, v.quellen, i+2)
			v.quellen[i+1].events <- fsnotify.Event{Name: filepath.Join(pfad, "a"), Op: fsnotify.Create}
			require.Equal(t, "a", filepath.Base((<-n.Events()).Name))
			require.NoError(t, n.Close())
		}
		require.Empty(t, v.dirs)
		close(v.haengt)
		for _, q := range v.quellen {
			<-q.beendet
		}
	})
}

// Ein neuer Ordner kann die Nummer eines gelöschten bekommen. Dann unterscheidet
// sie nur die Entstehungszeit, und die alte Beobachtung meldet nichts mehr.
func TestGleicheNummerAndereEntstehungszeit(t *testing.T) {
	ordner := t.TempDir()
	jetzt, err := identify(ordner)
	require.NoError(t, err)
	mit := func(zeit *unix.StatxTimestamp) *identity { return &identity{jetzt.info, zeit} }
	frueher, spaeter := &unix.StatxTimestamp{Sec: 1, Nsec: 1}, &unix.StatxTimestamp{Sec: 1, Nsec: 2}
	require.False(t, mit(frueher).same(mit(spaeter)))
	require.True(t, mit(frueher).same(mit(&unix.StatxTimestamp{Sec: 1, Nsec: 1})))
	require.True(t, mit(nil).same(mit(spaeter)), "ohne Zeit zählt die Nummer")
	require.True(t, mit(frueher).same(mit(nil)), "ohne Zeit zählt die Nummer")
	if jetzt.born == nil {
		t.Skip("dieses Dateisystem kennt keine Entstehungszeit")
	}

	verweis := filepath.Join(t.TempDir(), "verweis")
	require.NoError(t, os.Symlink(ordner, verweis))
	ziel, err := identify(verweis)
	require.NoError(t, err)
	require.Equal(t, jetzt.born, ziel.born, "beim Verweis zählt das Ziel")

	v := neueVerteilung()
	alt := v.dazu(t, ordner)
	require.Equal(t, jetzt.born, v.dirs[ordner].info.born)
	v.dirs[ordner].info.born = frueher
	neu := v.dazu(t, ordner)
	require.Len(t, v.quellen, 2, "hängt an der alten Beobachtung")
	dritte := v.dazu(t, ordner)
	require.Len(t, v.quellen, 2)
	for _, n := range []notifier{alt, neu, dritte} {
		require.NoError(t, n.Close())
	}
	for _, q := range v.quellen {
		<-q.beendet
	}
	require.Empty(t, v.dirs)
}
