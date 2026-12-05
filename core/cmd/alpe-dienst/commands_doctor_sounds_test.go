package main

import (
	"errors"
	"os"
	"path/filepath"
	"reflect"
	"strings"
	"testing"
)

// E4.14c (Plan 0.8 Nr. 147 (5)): hints for matugen before 4.1 and for a missing freedesktop sound theme.

func TestMatugenPreferResult(t *testing.T) {
	ok := matugenPreferResult("4.2.0", true, nil)
	if len(ok) != 1 || ok[0].status != statusOK || ok[0].category != catOptionalFeatures {
		t.Fatalf("4.2.0: want one OK result in Optional Features, got %+v", ok)
	}
	old := matugenPreferResult("4.0.1", false, nil)
	if len(old) != 1 || old[0].status != statusInfo || !strings.Contains(old[0].message, "4.0.1") ||
		old[0].details != "Quellwahl des Designs nicht verfügbar – matugen ab 4.1 nötig" {
		t.Fatalf("4.0.1: want an info hint naming the version and «Quellwahl des Designs nicht verfügbar», got %+v", old)
	}
	broken := matugenPreferResult("", false, errors.New("unexpected matugen version format"))
	if len(broken) != 1 || broken[0].status != statusInfo || !strings.Contains(broken[0].details, "unexpected matugen version format") {
		t.Fatalf("error: want an info hint with the error, got %+v", broken)
	}
}

func TestXDGDataDirs(t *testing.T) {
	if got, want := xdgDataDirs(""), []string{"/usr/local/share", "/usr/share"}; !reflect.DeepEqual(got, want) {
		t.Errorf("empty XDG_DATA_DIRS: got %v, want %v", got, want)
	}
	if got, want := xdgDataDirs("/a::/b:"), []string{"/a", "/b"}; !reflect.DeepEqual(got, want) {
		t.Errorf("XDG_DATA_DIRS with empty parts: got %v, want %v", got, want)
	}
}

func TestFreedesktopSoundsResult(t *testing.T) {
	tmp := t.TempDir()
	first := filepath.Join(tmp, "eins")
	second := filepath.Join(tmp, "zwei")
	write := func(dir, name string) {
		t.Helper()
		path := filepath.Join(dir, "sounds", "freedesktop", "stereo", name)
		if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(path, []byte("klang"), 0o644); err != nil {
			t.Fatal(err)
		}
	}

	none := freedesktopSoundsResult([]string{first, second}, fileExists)
	if none.status != statusWarn || none.message != "Missing: audio-volume-change, message, message-new-instant" ||
		!strings.Contains(none.details, "sound-theme-freedesktop") {
		t.Fatalf("no sounds: want a warning naming all three events and the package, got %+v", none)
	}

	write(second, "audio-volume-change.oga")
	write(second, "message.ogg")
	part := freedesktopSoundsResult([]string{first, second}, fileExists)
	if part.status != statusWarn || part.message != "Missing: message-new-instant" {
		t.Fatalf("two of three (oga, ogg): want a warning for message-new-instant only, got %+v", part)
	}

	// The first directory in XDG_DATA_DIRS order wins, oga before wav, like AudioService.qml.
	write(second, "message-new-instant.wav")
	write(first, "message-new-instant.oga")
	all := freedesktopSoundsResult([]string{first, second}, fileExists)
	want := strings.Join([]string{
		filepath.Join(second, "sounds", "freedesktop", "stereo", "audio-volume-change.oga"),
		filepath.Join(second, "sounds", "freedesktop", "stereo", "message.ogg"),
		filepath.Join(first, "sounds", "freedesktop", "stereo", "message-new-instant.oga"),
	}, ", ")
	if all.status != statusOK || all.details != want {
		t.Fatalf("all three: want OK with the files found first, got %+v (want details %q)", all, want)
	}

	// A directory with the event name is not a sound file.
	dirOnly := filepath.Join(tmp, "drei")
	if err := os.MkdirAll(filepath.Join(dirOnly, "sounds", "freedesktop", "stereo", "message.oga"), 0o755); err != nil {
		t.Fatal(err)
	}
	if r := freedesktopSoundsResult([]string{dirOnly}, fileExists); r.status != statusWarn ||
		!strings.Contains(r.message, "message") {
		t.Fatalf("directory instead of file: want a warning, got %+v", r)
	}
}
