package server

import (
	"context"
	"os"
	"path/filepath"
	"slices"
	"strings"
	"sync"

	"github.com/alpe-shell/alpe/core/internal/log"
	"github.com/alpe-shell/alpe/core/internal/utils"
	"github.com/duxlabs-dev/dux-go/files"
	"github.com/duxlabs-dev/dux-go/ipc"
	"github.com/duxlabs-dev/dux-go/ipc/params"
)

// Vorschauen von Videos, PDF und Dokumenten erzeugen fremde Programme aus fremden Dateien. dux-go sperrt sie mit
// bubblewrap ein, startet sie ohne bubblewrap aber ungeschützt und ohne Hinweis. Darum geht files.thumbnail dann nicht an
// dux-go: Es entstehen nur noch Vorschauen der Bilder, die der Dienst selbst liest, und die Antwort trägt «restricted».
const sandboxCapability = "thumbnail.sandboxed"

// Muss eine Teilmenge von nativeImages in dux-go/files sein: Für jede andere Art suchte es ein fremdes Programm.
// TestVorschauOhneAbschottungKenntNurEigeneBilder hält das fest.
var eigeneBildarten = []string{"image/png", "image/jpeg", "image/gif", "image/bmp", "image/x-ms-bmp", "image/tiff", "image/webp"}

type vorschauOhneSandbox struct {
	service *files.Service
	thumbs  *files.Thumbs
	// Ein eigenes Vorschauprogramm des Benutzers geht in dux-go auch bei Bildern vor
	fremdeBilder bool
}

type vorschauErgebnis struct {
	Path      string `json:"path"`
	Thumbnail string `json:"thumbnail,omitempty"`
	Failed    bool   `json:"failed,omitempty"`
}

// neueVorschauOhneSandbox liefert nil, wenn die Abschottung da ist.
func neueVorschauOhneSandbox(service *files.Service, cacheHome string) *vorschauOhneSandbox {
	if slices.Contains(service.Capabilities(), sandboxCapability) {
		return nil
	}
	log.Warn("bubblewrap fehlt: Vorschauen von Videos, PDF und Dokumenten sind aus")
	return &vorschauOhneSandbox{
		service:      service,
		thumbs:       files.NewThumbs(cacheHome),
		fremdeBilder: eigeneVorschauprogramme(filepath.Join(utils.XDGDataHome(), "thumbnailers")),
	}
}

// Nur «den Ordner gibt es nicht» gilt als leer; was sich nicht lesen lässt, zählt als vorhanden.
func eigeneVorschauprogramme(dir string) bool {
	entries, err := os.ReadDir(dir)
	if err != nil {
		return !os.IsNotExist(err)
	}
	return slices.ContainsFunc(entries, func(entry os.DirEntry) bool {
		return strings.HasSuffix(entry.Name(), ".thumbnailer")
	})
}

func (v *vorschauOhneSandbox) handle(ctx context.Context, conn *ipc.ConnWriter, req ipc.Request) {
	paths := params.StringSlice(req.Params, "paths")
	if path := params.StringOpt(req.Params, "path", ""); len(paths) == 0 && path != "" {
		paths = []string{path}
	}
	if len(paths) == 0 {
		// Die Fehlermeldung soll dieselbe sein wie sonst
		v.service.Handle(ctx, conn, req)
		return
	}

	size := files.ParseThumbSize(params.StringOpt(req.Params, "size", "normal"))
	results := make([]vorschauErgebnis, len(paths))
	restricted := make([]bool, len(paths))
	slots := make(chan struct{}, 4)
	var wg sync.WaitGroup
	for i, path := range paths {
		slots <- struct{}{}
		wg.Go(func() {
			defer func() { <-slots }()
			results[i], restricted[i] = v.erzeugen(path, size)
		})
	}
	wg.Wait()

	conn.Respond(req.ID, map[string]any{"size": size, "results": results, "restricted": slices.Contains(restricted, true)})
}

// erzeugen gibt die geprüfte Art mit der Datei weiter. Tauscht jemand die Datei dazwischen aus, sucht dux-go darum
// trotzdem kein fremdes Programm.
func (v *vorschauOhneSandbox) erzeugen(path, size string) (vorschauErgebnis, bool) {
	entry, err := v.service.Stat(path)
	if err != nil {
		return vorschauErgebnis{Path: path, Failed: true}, false
	}
	if v.fremdeBilder || !slices.Contains(eigeneBildarten, entry.Mime) {
		return vorschauErgebnis{Path: path, Failed: true}, entry.Thumbnailable
	}
	if v.thumbs.Failed(entry.Path, entry.MtimeMs) {
		return vorschauErgebnis{Path: path, Failed: true}, false
	}
	thumbnail, err := v.thumbs.Generate(entry, size)
	if err != nil {
		return vorschauErgebnis{Path: path, Failed: true}, false
	}
	return vorschauErgebnis{Path: path, Thumbnail: thumbnail}, false
}
