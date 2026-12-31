package files

import (
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"testing"

	"github.com/stretchr/testify/require"
	"golang.org/x/sys/unix"
)

func TestVersteckteNamenOeffnenKeinGeraet(t *testing.T) {
	// Ein eigenes Pseudoterminal meldet nur unsere Zugriffe. Auf /dev/null
	// könnten auch andere Prozesse zwischen den beiden Prüfungen zugreifen.
	master, err := unix.Open("/dev/ptmx", unix.O_RDWR|unix.O_NOCTTY|unix.O_CLOEXEC, 0)
	require.NoError(t, err)
	defer unix.Close(master)
	nr, err := unix.IoctlGetInt(master, unix.TIOCGPTN)
	require.NoError(t, err)
	require.NoError(t, unix.IoctlSetPointerInt(master, unix.TIOCSPTLCK, 0))
	geraet := filepath.Join("/dev/pts", strconv.Itoa(nr))
	ordner := t.TempDir()
	require.NoError(t, os.Symlink(geraet, filepath.Join(ordner, ".hidden")))
	wache, err := unix.InotifyInit1(unix.IN_NONBLOCK | unix.IN_CLOEXEC)
	require.NoError(t, err)
	defer unix.Close(wache)
	_, err = unix.InotifyAddWatch(wache, geraet, unix.IN_OPEN)
	require.NoError(t, err)

	require.Empty(t, hiddenNames(ordner))
	var ereignis [unix.SizeofInotifyEvent]byte
	_, err = unix.Read(wache, ereignis[:])
	require.ErrorIs(t, err, unix.EAGAIN, "Gerät wurde zum Lesen geöffnet")

	// Gegenprobe: Auch ein sofort wieder geschlossenes Gerät fällt auf.
	fd, err := unix.Open(geraet, unix.O_RDONLY|unix.O_NONBLOCK|unix.O_NOCTTY|unix.O_CLOEXEC, 0)
	require.NoError(t, err)
	require.NoError(t, unix.Close(fd))
	n, err := unix.Read(wache, ereignis[:])
	require.NoError(t, err)
	require.Equal(t, len(ereignis), n)
}

func TestVersteckteNamenMitGrenze(t *testing.T) {
	ordner := t.TempDir()
	// Eine Datei mit Loch belegt keinen Platz und liefert trotzdem 64 GiB.
	datei, err := os.Create(filepath.Join(ordner, ".hidden"))
	require.NoError(t, err)
	defer datei.Close()
	_, err = datei.WriteString("eins\nzwei\n")
	require.NoError(t, err)
	require.NoError(t, datei.Truncate(64<<30))
	namen := hiddenNames(ordner)
	require.True(t, namen["eins"])
	require.True(t, namen["zwei"])
	require.Len(t, namen, 2)
}

func TestVersteckteNamenAnDerGrenze(t *testing.T) {
	voll := func(ende string) string { return "a\n" + strings.Repeat("\n", hiddenLimit-len(ende)-2) + ende }
	for _, fall := range []struct {
		name, inhalt string
		namen        map[string]bool
	}{
		{"genau voll", voll("b.txt"), map[string]bool{"a": true, "b.txt": true}},
		{"Zeilenende danach", voll("b.txt") + "\n", map[string]bool{"a": true, "b.txt": true}},
		{"angeschnitten", voll("b.txt") + "lang\n", map[string]bool{"a": true}},
		{"nur eine Zeile", strings.Repeat("x", hiddenLimit+5), map[string]bool{}},
	} {
		t.Run(fall.name, func(t *testing.T) {
			ordner := t.TempDir()
			require.NoError(t, os.WriteFile(filepath.Join(ordner, ".hidden"), []byte(fall.inhalt), 0o600))
			require.Equal(t, fall.namen, hiddenNames(ordner))
		})
	}
}

func TestVersteckteNamenNachAustausch(t *testing.T) {
	pfad := filepath.Join(t.TempDir(), ".hidden")
	require.NoError(t, os.WriteFile(pfad, []byte("alt"), 0o600))
	ziel, err := unix.Open(pfad, unix.O_PATH|unix.O_CLOEXEC, 0)
	require.NoError(t, err)
	defer unix.Close(ziel)
	require.NoError(t, os.Remove(pfad))
	require.NoError(t, unix.Mkfifo(pfad, 0o600))
	require.Equal(t, map[string]bool{"alt": true}, hiddenNamesAt(ziel))

	rohr, err := unix.Open(pfad, unix.O_PATH|unix.O_CLOEXEC, 0)
	require.NoError(t, err)
	defer unix.Close(rohr)
	require.NoError(t, os.Remove(pfad))
	require.NoError(t, os.WriteFile(pfad, []byte("neu"), 0o600))
	require.Empty(t, hiddenNamesAt(rohr))
	require.Equal(t, map[string]bool{"neu": true}, hiddenNames(filepath.Dir(pfad)))
}
