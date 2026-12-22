package geolocation

type Location struct {
	Latitude  float64
	Longitude float64
}

// known: GeoClue und ip-api.com melden 0/0, wenn sie keinen Ort haben.
func (l Location) known() bool {
	return l.Latitude != 0 || l.Longitude != 0
}

type Client interface {
	GetLocation() (Location, error)

	Subscribe(id string) chan Location
	Unsubscribe(id string)

	Close()
}
