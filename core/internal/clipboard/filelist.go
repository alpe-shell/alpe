package clipboard

import (
	"errors"
	"io"
	"os"
	"slices"
	"time"

	"github.com/duxlabs-dev/dux-go/wayland/ext_data_control"
)

var errUnknownSelection = errors.New("file selection unavailable")

func fileListType(mimes []string) (string, error) {
	for _, mime := range []string{"text/uri-list", "x-special/gnome-copied-files"} {
		if slices.Contains(mimes, mime) {
			if slices.Contains(mimes, "x-kde-passwordManagerHint") {
				return "", errUnknownSelection
			}
			return mime, nil
		}
	}
	return "", nil
}

// CurrentFileList fragt nur das aktuelle Dateiangebot ab. Bei ausgeschaltetem
// Verlauf weder Texte und Bilder anfordern noch weitere Angebote beobachten.
func CurrentFileList() ([]byte, string, error) {
	end := time.Now().Add(2 * time.Second)
	s, err := connectUntil(end)
	if err != nil {
		return nil, "", err
	}
	defer s.Close()
	mgr, err := s.requireDataControl()
	if err != nil {
		return nil, "", err
	}
	device, err := mgr.GetDataDevice(s.seat)
	if err != nil {
		return nil, "", err
	}
	defer device.Destroy()
	types := make(map[*ext_data_control.ExtDataControlOfferV1][]string)
	device.SetDataOfferHandler(func(e ext_data_control.ExtDataControlDeviceV1DataOfferEvent) {
		if e.Id == nil {
			return
		}
		e.Id.SetOfferHandler(func(me ext_data_control.ExtDataControlOfferV1OfferEvent) {
			types[e.Id] = append(types[e.Id], me.MimeType)
		})
	})
	var offer *ext_data_control.ExtDataControlOfferV1
	received := false
	device.SetSelectionHandler(func(e ext_data_control.ExtDataControlDeviceV1SelectionEvent) {
		offer, received = e.Id, true
	})
	if s.display.Roundtrip() != nil || !received {
		return nil, "", errUnknownSelection
	}
	if offer == nil {
		return nil, "", nil
	}
	defer offer.Destroy()
	mime, err := fileListType(types[offer])
	if err != nil || mime == "" {
		return nil, "", err
	}
	r, w, err := os.Pipe()
	if err != nil {
		return nil, "", err
	}
	defer r.Close()
	err = offer.Receive(mime, int(w.Fd()))
	w.Close()
	if err != nil || r.SetReadDeadline(end) != nil {
		return nil, "", errUnknownSelection
	}
	const limit = 1 << 20
	data, err := io.ReadAll(io.LimitReader(r, limit+1))
	if err != nil || len(data) == 0 || len(data) > limit {
		return nil, "", errUnknownSelection
	}
	return data, mime, nil
}
