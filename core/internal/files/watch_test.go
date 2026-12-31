package files

import (
	"context"
	"fmt"
	"os"
	"path/filepath"
	"runtime"
	"slices"
	"strings"
	"sync"
	"testing"
	"time"

	"github.com/stretchr/testify/require"
)

// Diese Tests laufen mit den echten Meldungen des Systems. Gewartet wird, bis der
// Zustand stimmt, darum wird auf einem langsamen Rechner nichts zufällig rot.

type mitschrift struct {
	mu        sync.Mutex
	arten     map[string][]string
	meldungen map[string][]batch
}

func (m *mitschrift) Publish(topic string, data any) {
	m.mu.Lock()
	defer m.mu.Unlock()
	if m.arten == nil {
		m.arten = map[string][]string{}
		m.meldungen = map[string][]batch{}
	}
	m.arten[topic] = append(m.arten[topic], data.(batch).Kind)
	m.meldungen[topic] = append(m.meldungen[topic], data.(batch))
}

func (m *mitschrift) lesen(w *watch) []string {
	m.mu.Lock()
	defer m.mu.Unlock()
	return slices.Clone(m.arten[w.topic])
}

// angewandt ist, was eine Oberfläche nach allen Meldungen ab der ersten zeigt.
func (m *mitschrift) angewandt(w *watch, ab int, gezeigt []string) []string {
	m.mu.Lock()
	defer m.mu.Unlock()
	gezeigt = slices.Clone(gezeigt)
	for _, meldung := range m.meldungen[w.topic][ab:] {
		gezeigt = slices.DeleteFunc(gezeigt, func(n string) bool { return slices.Contains(meldung.Removed, n) })
		for i, neu := range meldung.Added {
			gezeigt = slices.Insert(gezeigt, min(meldung.AddedAt[i], len(gezeigt)), neu.Name)
		}
	}
	return gezeigt
}

func dienst(t *testing.T) (*Service, *mitschrift) {
	t.Helper()
	m := &mitschrift{}
	s := NewService(m, t.TempDir(), nil)
	s.AttachOnOpen()
	t.Cleanup(s.Close)
	return s, m
}

func oeffne(t *testing.T, s *Service, ordner string) *watch {
	t.Helper()
	w, err := s.openWatch(context.Background(), ordner, ListOptions{IncludeHidden: true})
	require.NoError(t, err)
	require.True(t, w.watching)
	return w
}

// bald prüft im eigenen Faden, damit ein Test auch Fäden zählen kann.
func bald(t *testing.T, stimmt func() bool, was ...any) {
	t.Helper()
	for ende := time.Now().Add(time.Minute); !stimmt(); time.Sleep(2 * time.Millisecond) {
		if time.Now().After(ende) {
			require.Fail(t, "nach einer Minute noch nicht so weit", was...)
		}
	}
}

func liste(w *watch) []string {
	w.mu.Lock()
	defer w.mu.Unlock()
	namen := namesOf(w.entries)
	slices.Sort(namen)
	return namen
}

func lege(t *testing.T, teile ...string) {
	t.Helper()
	require.NoError(t, os.WriteFile(filepath.Join(teile...), nil, 0o600))
}

func beimSystem(t *testing.T) int {
	t.Helper()
	offen, err := os.ReadDir("/proc/self/fd")
	require.NoError(t, err)
	zahl := 0
	for _, f := range offen {
		if ziel, _ := os.Readlink("/proc/self/fd/" + f.Name()); strings.Contains(ziel, "inotify") {
			zahl++
		}
	}
	return zahl
}

// Hunderte Beobachtungen desselben Ordners holten früher jede Änderung einzeln
// aus dem Kernel und hielten damit alle Anfragen auf.
func TestVieleBeobachtungenEinesOrdnersTeilenSichEine(t *testing.T) {
	bald(t, func() bool { return beimSystem(t) == 0 })
	faeden := runtime.NumGoroutine()
	s, _ := dienst(t)
	ordner := t.TempDir()
	var alle []*watch
	for range 40 {
		alle = append(alle, oeffne(t, s, ordner))
	}
	require.Equal(t, 1, beimSystem(t), "jede Beobachtung fragt das System selbst")
	lege(t, ordner, "a")
	for _, w := range alle {
		bald(t, func() bool { return slices.Equal([]string{"a"}, liste(w)) })
	}
	for _, w := range alle[1:] {
		w.close()
	}
	lege(t, ordner, "b")
	bald(t, func() bool { return slices.Equal([]string{"a", "b"}, liste(alle[0])) }, "die letzte Beobachtung bleibt")
	alle[0].close()
	bald(t, func() bool { return beimSystem(t) == 0 && runtime.NumGoroutine() <= faeden }, "nach dem Schliessen bleibt etwas offen")
}

func TestBeobachtungStimmtNachVielenAenderungen(t *testing.T) {
	for _, offen := range []int{1, 20} {
		t.Run(fmt.Sprint(offen), func(t *testing.T) {
			s, _ := dienst(t)
			ordner := t.TempDir()
			var alle []*watch
			for i := range 6000 {
				if i%(6000/offen) == 0 {
					alle = append(alle, oeffne(t, s, ordner))
				}
				lege(t, ordner, fmt.Sprint(i))
				if i%2 == 1 {
					require.NoError(t, os.Remove(filepath.Join(ordner, fmt.Sprint(i-1))))
				}
				if i%10 == 1 {
					require.NoError(t, os.Rename(filepath.Join(ordner, fmt.Sprint(i)), filepath.Join(ordner, fmt.Sprint("neu", i))))
				}
			}
			eintraege, err := s.builder.readDir(ordner)
			require.NoError(t, err)
			soll := namesOf(eintraege)
			slices.Sort(soll)
			for _, w := range alle {
				bald(t, func() bool { return slices.Equal(soll, liste(w)) })
			}
		})
	}
}

// Viele Änderungen auf einmal ergeben dieselbe Liste wie frisch geöffnet, und wer
// nur die Meldung anwendet, hat sie auch.
func TestVieleAenderungenAufEinmal(t *testing.T) {
	for _, zahl := range []int{20, 400} {
		for _, sorte := range []SortSpec{{Key: SortName}, {Key: SortSize, Desc: true}, {Key: SortType, DirsFirst: true}, {Key: SortMtime, HiddenLast: true}} {
			t.Run(fmt.Sprint(zahl, sorte), func(t *testing.T) {
				s, m := dienst(t)
				s.newNotifier = func() (notifier, error) { return nil, os.ErrInvalid }
				ordner := t.TempDir()
				schreibe := func(name string, laenge int) {
					require.NoError(t, os.WriteFile(filepath.Join(ordner, name), make([]byte, laenge), 0o600))
				}
				for i := range 900 {
					schreibe(fmt.Sprintf("%d.txt", i), i%7)
				}
				angaben := ListOptions{Sort: sorte, IncludeHidden: true}
				w, err := s.openWatch(context.Background(), ordner, angaben)
				require.NoError(t, err)
				bald(t, func() bool { return ruhig(w) })
				gezeigt := reihe(w)
				vorher := len(m.lesen(w))

				var namen []string
				for i := range zahl {
					name := fmt.Sprintf("%d.txt", i*2)
					switch i % 4 {
					case 0:
						require.NoError(t, os.Remove(filepath.Join(ordner, name)))
					case 1:
						schreibe(name, 9)
					case 2:
						name = fmt.Sprintf(".neu%d.txt", i)
						schreibe(name, i%5)
					case 3:
						name = fmt.Sprintf("ordner%d", i)
						require.NoError(t, os.Mkdir(filepath.Join(ordner, name), 0o700))
					}
					namen = append(namen, name)
				}
				w.flush(append(namen, "nie dagewesen"))

				frisch, err := s.openWatch(context.Background(), ordner, angaben)
				require.NoError(t, err)
				require.Equal(t, "batch", m.lesen(w)[vorher])
				// Die Art mancher Dateien steht erst später fest und ordnet sie nochmals um.
				bald(t, func() bool {
					soll := reihe(frisch)
					return slices.Equal(soll, reihe(w)) && slices.Equal(soll, m.angewandt(w, vorher, gezeigt))
				})
			})
		}
	}
}

// Kurz kann die Liste ungeordnet sein, etwa bis die Art einer Datei feststeht.
// Eine Änderung an anderen Namen darf sie dann nicht stillschweigend umordnen.
func TestVieleNamenLassenUnberuehrteStehen(t *testing.T) {
	s, m := dienst(t)
	s.newNotifier = func() (notifier, error) { return nil, os.ErrInvalid }
	ordner := t.TempDir()
	// Bei Ordnern gibt es keine Art zu ermitteln, also keine späteren Meldungen.
	require.NoError(t, os.Mkdir(filepath.Join(ordner, "a"), 0o700))
	require.NoError(t, os.Mkdir(filepath.Join(ordner, "b"), 0o700))
	w, err := s.openWatch(context.Background(), ordner, ListOptions{IncludeHidden: true})
	require.NoError(t, err)
	vorher := len(m.lesen(w))
	w.mu.Lock()
	slices.Reverse(w.entries)
	w.mu.Unlock()
	var namen []string
	for i := range 100 {
		namen = append(namen, fmt.Sprint("fehlt", i))
	}
	w.flush(namen)
	require.Equal(t, []string{"b", "a"}, reihe(w))
	require.Len(t, m.lesen(w), vorher)
}

func reihe(w *watch) []string {
	w.mu.Lock()
	defer w.mu.Unlock()
	return namesOf(w.view())
}

func ruhig(w *watch) bool {
	w.mu.Lock()
	defer w.mu.Unlock()
	return !w.misplaced
}

// Unter demselben Pfad liegt ein anderer Ordner, während der alte noch offen ist.
// Wird ein übergeordneter umbenannt, meldet das System nichts.
func TestNeuerOrdnerUnterAltemPfad(t *testing.T) {
	for _, fall := range []string{"ordner", "ordner/darin", "verweis"} {
		t.Run(fall, func(t *testing.T) {
			s, _ := dienst(t)
			oben := t.TempDir()
			pfad := filepath.Join(oben, fall)
			weg := filepath.Join(oben, strings.Split(fall, "/")[0])
			anlegen := func(ziel string) {
				if fall != "verweis" {
					require.NoError(t, os.MkdirAll(pfad, 0o700))
					return
				}
				require.NoError(t, os.Mkdir(filepath.Join(oben, ziel), 0o700))
				require.NoError(t, os.Symlink(ziel, pfad))
			}
			anlegen("eins")
			alt := oeffne(t, s, pfad)
			require.NoError(t, os.Rename(weg, weg+"-alt"))
			anlegen("zwei")
			neu := oeffne(t, s, pfad)
			lege(t, pfad, "a")
			bald(t, func() bool { return slices.Equal([]string{"a"}, liste(neu)) }, "die neue Beobachtung sieht den alten Ordner")
			alt.close()
			lege(t, pfad, "b")
			bald(t, func() bool { return slices.Equal([]string{"a", "b"}, liste(neu)) }, "das Schliessen der alten beendet die neue")
		})
	}
}

func TestOrdnerWegErreichtAlleEinmal(t *testing.T) {
	for _, art := range []string{"gelöscht", "umbenannt"} {
		t.Run(art, func(t *testing.T) {
			s, m := dienst(t)
			ordner := filepath.Join(t.TempDir(), "ordner")
			require.NoError(t, os.Mkdir(ordner, 0o700))
			var alle []*watch
			for range 5 {
				alle = append(alle, oeffne(t, s, ordner))
			}
			if art == "gelöscht" {
				require.NoError(t, os.Remove(ordner))
			} else {
				require.NoError(t, os.Rename(ordner, ordner+"-neu"))
			}
			for _, w := range alle {
				bald(t, func() bool { return len(m.lesen(w)) > 0 })
				require.Equal(t, []string{"gone"}, m.lesen(w))
				_, offen := s.watchByID(w.id)
				require.False(t, offen)
			}
		})
	}
}

// Meldet sich jemand an, während sich der Letzte abmeldet, bekommt er trotzdem
// die nächste Änderung.
func TestAnmeldenWaehrendDerLetzteGeht(t *testing.T) {
	s, _ := dienst(t)
	offen := map[string]*watch{}
	for range 30 {
		ordner := t.TempDir()
		offen[ordner] = oeffne(t, s, ordner)
	}
	for i := range 10 {
		name := fmt.Sprint(i)
		for ordner, alt := range offen {
			weg := make(chan struct{})
			go func() {
				alt.close()
				close(weg)
			}()
			offen[ordner] = oeffne(t, s, ordner)
			<-weg
			lege(t, ordner, name)
		}
		for _, w := range offen {
			bald(t, func() bool { return slices.Contains(liste(w), name) }, "Anmeldung %d bekommt nichts", i)
		}
	}
}
