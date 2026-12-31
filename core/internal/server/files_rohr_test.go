package server

import (
	"context"
	"encoding/json"
	"net"
	"os"
	"path/filepath"
	"testing"
	"time"

	"github.com/duxlabs-dev/dux-go/files"
	"github.com/duxlabs-dev/dux-go/ipc"
	"github.com/stretchr/testify/require"
	"golang.org/x/sys/unix"
)

// Eine Gegenseite gibt es erst nach einem Fehlschlag, damit der Leser im roten Test zurückkommt.
func ohneSchreiber(t *testing.T, rohr, methode string, angaben map[string]any) []byte {
	t.Helper()
	fertig := make(chan []byte, 1)
	go func() {
		conn := &mockConn{}
		RouteRequest(context.Background(), ipc.NewConnWriter(conn), ipc.Request{ID: 1, Method: methode, Params: angaben})
		fertig <- conn.written
	}()
	select {
	case antwort := <-fertig:
		return antwort
	case <-time.After(2 * time.Second):
		f, err := os.OpenFile(rohr, os.O_RDWR|unix.O_NONBLOCK, 0)
		require.NoError(t, err)
		require.NoError(t, f.Close())
		select {
		case <-fertig:
			t.Fatal(methode + " wartete auf die Gegenseite des Rohrs")
		case <-time.After(time.Second):
			t.Fatal(methode + " kam auch mit der Gegenseite nicht zurück")
		}
		return nil
	}
}

func TestVorschauRohrMitBeobachtung(t *testing.T) {
	u := vorschauOrdner(t)
	u.programm(t, "bwrap")
	vorschauDienst(t)
	rohr := u.bild(t, "alt.png")
	w := ohneSchreiber(t, rohr, "files.watch", map[string]any{"path": u.dateien})
	var a ipc.Response[struct{ WatchID string }]
	require.NoError(t, json.Unmarshal(w, &a))
	require.NotNil(t, a.Result, string(w))
	require.NotEmpty(t, a.Result.WatchID)
	require.NoError(t, os.Remove(rohr))
	require.NoError(t, unix.Mkfifo(rohr, 0o600))
	pfade := []any{rohr, os.DevNull, rohr + ".fehlt", rohr}
	antwort := ohneSchreiber(t, rohr, "files.thumbnail", map[string]any{"paths": pfade, "watchId": a.Result.WatchID})
	var b ipc.Response[vorschauAntwort]
	require.NoError(t, json.Unmarshal(antwort, &b))
	require.NotNil(t, b.Result, string(antwort))
	require.Len(t, b.Result.Results, len(pfade))
	for i, pfad := range pfade {
		require.Equal(t, vorschauErgebnis{Path: pfad.(string), Failed: true}, b.Result.Results[i])
	}
	ohneSchreiber(t, rohr, "files.unwatch", map[string]any{"watchId": a.Result.WatchID})
	antwort = ohneSchreiber(t, rohr, "files.thumbnail", map[string]any{"path": rohr, "watchId": a.Result.WatchID})
	var fehler struct{ Code, Error string }
	require.NoError(t, json.Unmarshal(antwort, &fehler))
	require.Equal(t, "EINVAL", fehler.Code)
	require.Equal(t, "unknown watch: "+a.Result.WatchID, fehler.Error)
}

func TestDateiartOhneSchreiber(t *testing.T) {
	u := vorschauOrdner(t)
	vorschauDienst(t)
	rohr := filepath.Join(u.dateien, "rohr")
	require.NoError(t, unix.Mkfifo(rohr, 0o600))
	link := rohr + ".txt"
	require.NoError(t, os.Symlink(rohr, link))
	socket := filepath.Join(u.dateien, "sock")
	l, err := net.Listen("unix", socket)
	require.NoError(t, err)
	defer l.Close()
	for _, fall := range []struct{ pfad, art string }{
		{rohr, "inode/fifo"}, {link, "inode/fifo"}, {socket, "inode/socket"}, {os.DevNull, "inode/chardevice"}, {u.bild(t, "ohne Endung"), "image/png"},
	} {
		t.Run(filepath.Base(fall.pfad), func(t *testing.T) {
			antwort := ohneSchreiber(t, rohr, "files.stat", map[string]any{"path": fall.pfad})
			var a ipc.Response[struct{ Entry struct{ Path, Mime string } }]
			require.NoError(t, json.Unmarshal(antwort, &a))
			require.NotNil(t, a.Result, string(antwort))
			require.Equal(t, fall.pfad, a.Result.Entry.Path)
			require.Equal(t, fall.art, a.Result.Entry.Mime)
		})
	}
	require.NoError(t, os.Remove(rohr))
	_, err = filesService.Stat(rohr)
	require.ErrorIs(t, err, os.ErrNotExist)
	e, err := filesService.Stat(link)
	require.NoError(t, err)
	require.True(t, e.SymlinkBroken)
}

// Die Oberfläche lädt image/svg+xml direkt aus der Datei. Ein Rohr mit dieser
// Endung hielte dort das Laden aller Bilder auf.
func TestSonderdateiIstNieEinBild(t *testing.T) {
	u := vorschauOrdner(t)
	vorschauDienst(t)
	arten := map[string]string{"echt.svg": "image/svg+xml", "echt.png": "image/png"}
	for _, endung := range []string{".svg", ".png", ".desktop"} {
		rohr := filepath.Join(u.dateien, "rohr"+endung)
		require.NoError(t, unix.Mkfifo(rohr, 0o700))
		require.NoError(t, os.Symlink(rohr, filepath.Join(u.dateien, "verweis"+endung)))
		require.NoError(t, os.Symlink("/dev/zero", filepath.Join(u.dateien, "null"+endung)))
		arten["rohr"+endung], arten["verweis"+endung], arten["null"+endung] = "inode/fifo", "inode/fifo", "inode/chardevice"
	}
	u.bild(t, "echt.png")
	require.NoError(t, os.WriteFile(filepath.Join(u.dateien, "echt.svg"), []byte("<svg/>"), 0o600))
	for _, methode := range []string{"files.list", "files.watch"} {
		t.Run(methode, func(t *testing.T) {
			roh := ohneSchreiber(t, filepath.Join(u.dateien, "rohr.desktop"), methode, map[string]any{"path": u.dateien})
			var a ipc.Response[struct{ Entries []files.Entry }]
			require.NoError(t, json.Unmarshal(roh, &a))
			require.NotNil(t, a.Result, string(roh))
			ist := map[string]string{}
			for _, e := range a.Result.Entries {
				ist[e.Name] = e.Mime
				if e.Name[:4] != "echt" {
					require.False(t, e.Thumbnailable, e.Name)
				}
			}
			require.Equal(t, arten, ist)
		})
	}
}

func TestDateiartWieBisher(t *testing.T) {
	u := vorschauOrdner(t)
	vorschauDienst(t)
	alt := files.NewService(nil, t.TempDir(), nil)
	defer alt.Close()
	pruefen := func(pfad string) {
		t.Helper()
		vorher, err := alt.Stat(pfad)
		require.NoError(t, err)
		jetzt, err := filesService.Stat(pfad)
		require.NoError(t, err)
		require.Equal(t, vorher.Mime, jetzt.Mime, pfad)
		require.Equal(t, vorher.IconName, jetzt.IconName, pfad)
		require.Equal(t, vorher.Thumbnailable, jetzt.Thumbnailable, pfad)
	}
	for _, endung := range []string{"7z", "appimage", "avif", "conf", "desktop", "go", "heic", "jxl", "log", "md", "mkv", "opus", "qml", "rs", "sh", "toml", "ts", "webp", "zst"} {
		pruefen(u.bild(t, "bild."+endung))
	}
	for _, name := range []string{"ohne", "Bild.JPEG", "Ton.wav", "Text.txt", "test.bin", "fremd.dksj", ".png"} {
		pruefen(u.bild(t, name))
	}
	for i, inhalt := range []string{"", "Abc\n", "%PDF-1.5", "#!/bin/sh\n", "\x00\x01"} {
		name := filepath.Join(u.dateien, string(rune('a'+i)))
		require.NoError(t, os.WriteFile(name, []byte(inhalt), 0o600))
		pruefen(name)
	}
}

func TestVorschauOhneSchreiber(t *testing.T) {
	for _, art := range []string{"mit", "ohne"} {
		t.Run(art, func(t *testing.T) {
			u := vorschauOrdner(t)
			if art == "mit" {
				u.programm(t, "bwrap")
			}
			vorschauDienst(t)
			rohr := filepath.Join(u.dateien, "rohr.png")
			require.NoError(t, unix.Mkfifo(rohr, 0o600))
			link := filepath.Join(u.dateien, "rohr")
			require.NoError(t, os.Symlink(rohr, link))
			bild := u.bild(t, "ohne Endung")
			for _, sonder := range []string{rohr, link} {
				t.Run(filepath.Base(sonder), func(t *testing.T) {
					antwort := ohneSchreiber(t, rohr, "files.thumbnail", map[string]any{"paths": []any{sonder, bild}})
					var a ipc.Response[vorschauAntwort]
					require.NoError(t, json.Unmarshal(antwort, &a))
					require.NotNil(t, a.Result, string(antwort))
					require.Len(t, a.Result.Results, 2)
					require.Equal(t, vorschauErgebnis{Path: sonder, Failed: art == "ohne"}, a.Result.Results[0])
					require.Equal(t, bild, a.Result.Results[1].Path)
					require.FileExists(t, a.Result.Results[1].Thumbnail)
				})
			}
			// Eine ungeeignete Liste hält gesunde Bilder nicht auf.
			liste := filepath.Join(u.dateien, ".hidden")
			for _, anlegen := range []func() error{
				func() error { return unix.Mkfifo(liste, 0o600) },
				func() error { return os.Mkdir(liste, 0o700) },
				func() error { return os.Symlink("/dev/zero", liste) },
			} {
				require.NoError(t, anlegen())
				antwort := ohneSchreiber(t, liste, "files.thumbnail", map[string]any{"path": bild})
				var a ipc.Response[vorschauAntwort]
				require.NoError(t, json.Unmarshal(antwort, &a))
				require.NotNil(t, a.Result, string(antwort))
				require.Len(t, a.Result.Results, 1)
				require.FileExists(t, a.Result.Results[0].Thumbnail)
				require.NoError(t, os.Remove(liste))
			}
		})
	}
}

// Eine Sonderdatei namens .hidden verbirgt nur sich selbst. Auch nach
// Verweisen richtet sich der Leser nach dem Typ des tatsächlichen Ziels.
func TestVersteckteNamen(t *testing.T) {
	for _, art := range []string{"Rohr", "Verweis auf Rohr", "Gerät", "Ordner", "Datei", "Verweis auf Datei"} {
		t.Run(art, func(t *testing.T) {
			u := vorschauOrdner(t)
			vorschauDienst(t)
			bild := u.bild(t, "a.png")
			liste := filepath.Join(u.dateien, ".hidden")
			ziel := liste
			if art == "Verweis auf Rohr" || art == "Verweis auf Datei" {
				ziel = filepath.Join(t.TempDir(), "ziel")
				require.NoError(t, os.Symlink(ziel, liste))
			}
			verborgen := false
			switch art {
			case "Rohr", "Verweis auf Rohr":
				require.NoError(t, unix.Mkfifo(ziel, 0o600))
			case "Gerät":
				require.NoError(t, os.Symlink(os.DevNull, liste))
			case "Ordner":
				require.NoError(t, os.Mkdir(liste, 0o700))
			default:
				require.NoError(t, os.WriteFile(ziel, []byte("\n a.png \r\n"), 0o600))
				verborgen = true
			}

			for _, methode := range []string{"files.list", "files.stat", "files.watch"} {
				t.Run(methode, func(t *testing.T) {
					pfad := u.dateien
					if methode == "files.stat" {
						pfad = bild
					}
					roh := ohneSchreiber(t, liste, methode, map[string]any{"path": pfad})
					var a ipc.Response[struct {
						Entry   files.Entry
						Entries []files.Entry
						Hidden  int
						WatchID string
					}]
					require.NoError(t, json.Unmarshal(roh, &a))
					require.NotNil(t, a.Result, string(roh))
					if methode == "files.stat" {
						require.Equal(t, bild, a.Result.Entry.Path)
						require.Equal(t, verborgen, a.Result.Entry.Hidden)
						return
					}
					if methode == "files.watch" {
						require.NotEmpty(t, a.Result.WatchID)
					}
					if verborgen {
						require.Empty(t, a.Result.Entries)
						require.Equal(t, 2, a.Result.Hidden)
					} else {
						require.Len(t, a.Result.Entries, 1)
						require.Equal(t, bild, a.Result.Entries[0].Path)
						require.Equal(t, 1, a.Result.Hidden)
					}
				})
			}
		})
	}
}
