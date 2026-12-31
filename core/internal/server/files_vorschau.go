package server

import (
	"context"
	"encoding/json"
	"maps"
	"net"
	"os"
	"path/filepath"
	"slices"
	"strings"
	"sync"
	"time"

	"github.com/alpe-shell/alpe/core/internal/files"
	"github.com/alpe-shell/alpe/core/internal/log"
	"github.com/alpe-shell/alpe/core/internal/utils"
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

func vorschauPfade(req ipc.Request) []string {
	paths := params.StringSlice(req.Params, "paths")
	// Die Bibliothek nimmt auch einen Text mit Kommas. Fehlte das hier, ginge die Anfrage an sie, und sie startete das
	// fremde Programm ungeschützt.
	if text := params.StringOpt(req.Params, "paths", ""); len(paths) == 0 && text != "" {
		paths = strings.Split(text, ",")
	}
	if path := params.StringOpt(req.Params, "path", ""); len(paths) == 0 && path != "" {
		paths = []string{path}
	}
	return paths
}

func vorschaudatei(path string) bool {
	// Die Bibliothek verbindet Verzeichnis und Namen mit filepath.Join.
	info, err := os.Stat(filepath.Join(filepath.Dir(path), filepath.Base(path)))
	return err == nil && info.Mode().IsRegular()
}

// Auch mit Abschottung liest dux-go Bilder selbst und würde ein Rohr mit der
// Endung .png öffnen. Eine Beobachtung kann noch einen alten Eintrag enthalten.
// NUL ist unter Linux kein Dateiname. So bekommt der Dienst für jede solche
// Stelle einen sicheren Fehlschlag, prüft aber weiterhin die watchId und reiht
// die übrigen Bilder ein. In der Antwort stehen danach die ursprünglichen Pfade.
func vorschauMitSonderdatei(ctx context.Context, conn *ipc.ConnWriter, req ipc.Request) bool {
	const keinPfad = "\x00/\x00"
	pfade := vorschauPfade(req)
	var ersatz []any
	for i, pfad := range pfade {
		if vorschaudatei(pfad) {
			continue
		}
		if ersatz == nil {
			ersatz = make([]any, len(pfade))
			for j, p := range pfade {
				ersatz[j] = p
			}
		}
		ersatz[i] = keinPfad
	}
	if ersatz == nil {
		return false
	}
	req.Params = maps.Clone(req.Params)
	req.Params["paths"] = ersatz
	var p vorschauAntwortpuffer
	filesService.Handle(ctx, ipc.NewConnWriter(&p), req)
	var a ipc.Response[struct {
		Size    string
		Results []json.RawMessage
	}]
	if err := json.Unmarshal(p.daten, &a); err != nil || a.Result != nil && len(a.Result.Results) != len(pfade) {
		conn.RespondError(req.ID, "incomplete result")
		return true
	}
	if a.Result == nil {
		_ = conn.WriteResponse(json.RawMessage(p.daten))
		return true
	}
	mitWache := params.StringOpt(req.Params, "watchId", "") != ""
	for i, pfad := range pfade {
		if ersatz[i] == keinPfad {
			a.Result.Results[i], _ = json.Marshal(vorschauErgebnis{Path: pfad, Failed: mitWache})
		}
	}
	conn.Respond(req.ID, map[string]any{"size": a.Result.Size, "results": a.Result.Results})
	return true
}

// Der Dienst schreibt die Antwort einschliesslich eines Fehlers unmittelbar
// in einen ConnWriter. Die späteren Meldungen gehen wie gewohnt über filesBus.
type vorschauAntwortpuffer struct {
	net.Conn
	daten []byte
}

func (p *vorschauAntwortpuffer) Write(b []byte) (int, error) {
	p.daten = append(p.daten, b...)
	return len(b), nil
}

func (p *vorschauAntwortpuffer) SetWriteDeadline(time.Time) error { return nil }

func (v *vorschauOhneSandbox) handle(ctx context.Context, conn *ipc.ConnWriter, req ipc.Request) {
	paths := vorschauPfade(req)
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
	if !vorschaudatei(path) {
		return vorschauErgebnis{Path: path, Failed: true}, false
	}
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
