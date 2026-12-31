package files

import (
	"bytes"
	"io"
	"os"
	"path/filepath"
	"strconv"
	"strings"

	"golang.org/x/sys/unix"
)

// Mehr liest alpe aus einer Liste nicht. Selbst mit den längsten erlaubten
// Namen sind das über 4000 Einträge.
const hiddenLimit = 1 << 20

func hiddenNames(dir string) map[string]bool {
	// O_PATH folgt Verweisen, ohne ein Gerät oder Rohr zum Lesen zu öffnen.
	path := filepath.Join(dir, ".hidden")
	target, err := unix.Open(path, unix.O_PATH|unix.O_CLOEXEC, 0)
	if err != nil {
		return nil
	}
	defer unix.Close(target)
	return hiddenNamesAt(target)
}

func hiddenNamesAt(target int) map[string]bool {
	var st unix.Stat_t
	if unix.Fstat(target, &st) != nil || st.Mode&unix.S_IFMT != unix.S_IFREG {
		return nil
	}
	// Auch nach einem Austausch nur den geprüften Inode öffnen. Vor dem
	// Lesen nochmals den tatsächlich geöffneten Deskriptor prüfen.
	fd, err := unix.Open("/proc/self/fd/"+strconv.Itoa(target), unix.O_RDONLY|unix.O_NONBLOCK|unix.O_NOCTTY|unix.O_CLOEXEC, 0)
	if err != nil {
		return nil
	}
	file := os.NewFile(uintptr(fd), ".hidden")
	defer file.Close()
	info, err := file.Stat()
	if err != nil || !info.Mode().IsRegular() {
		return nil
	}
	data, err := io.ReadAll(io.LimitReader(file, hiddenLimit+1))
	if err != nil {
		return nil
	}
	if len(data) > hiddenLimit {
		// Ein angeschnittener Name könnte eine andere Datei verbergen.
		data = data[:bytes.LastIndexByte(data, '\n')+1]
	}
	names := map[string]bool{}
	for _, line := range strings.Split(string(data), "\n") {
		name := strings.TrimSpace(line)
		if name == "" {
			continue
		}
		names[name] = true
	}
	return names
}
