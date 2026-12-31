package network

import "strings"

// ohneNetznamen liefert den Fehlertext fürs Journal ohne den Netznamen, der oft Ort oder Person verrät.
func ohneNetznamen(err error, ssid string) string {
	if ssid == "" {
		return err.Error()
	}
	return strings.ReplaceAll(err.Error(), ssid, "…")
}
