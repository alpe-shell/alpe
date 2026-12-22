package geolocation

import (
	"errors"

	"github.com/alpe-shell/alpe/core/internal/log"
	"github.com/godbus/dbus/v5"
)

// ErrNoLocation heisst: Zurzeit ist kein Ort bekannt.
var ErrNoLocation = errors.New("no location available")

// NewClient nimmt GeoClue über sysConn (die geteilte Systembus-Verbindung des Dienstes, wird hier
// nie geschlossen). Ohne Verbindung oder ohne GeoClue gibt es keinen Ort: Die Ortung über die
// IP-Adresse braucht eine eigene Zustimmung und kommt nur mit WithIPFallback dazu.
func NewClient(sysConn *dbus.Conn) Client {
	if sysConn == nil {
		// Die eine Meldung zum fehlenden Systembus kommt vom Dienst.
		return unavailableClient{}
	}
	geoclueClient, err := newGeoClueClient(sysConn)
	if err != nil {
		log.Warnf("GeoClue2 unavailable: %v", err)
		return unavailableClient{}
	}
	return geoclueClient
}

type unavailableClient struct{}

func (unavailableClient) GetLocation() (Location, error) { return Location{}, ErrNoLocation }

func (unavailableClient) Subscribe(string) chan Location {
	ch := make(chan Location)
	close(ch)
	return ch
}

func (unavailableClient) Unsubscribe(string) {}

func (unavailableClient) Close() {}
