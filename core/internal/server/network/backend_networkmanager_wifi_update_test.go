package network

import (
	"errors"
	"maps"
	"testing"

	"github.com/Wifx/gonetworkmanager/v2"
	mock_gonetworkmanager "github.com/alpe-shell/alpe/core/internal/mocks/github.com/Wifx/gonetworkmanager/v2"
	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/mock"
)

// Eine neu gewählte Serverprüfung gehört vor dem Verbinden ins gespeicherte Profil.
func TestConnectWiFiRequiresSavedServerCheck(t *testing.T) {
	denied := errors.New("Änderung abgelehnt")
	const domain = "radius.example.test"
	for _, tc := range []struct {
		name      string
		password  string
		domain    string
		updateErr error
		personal  bool
	}{
		{"Änderung abgelehnt", "probe-passwort", domain, denied, false},
		{"nur neue Domain", "", domain, denied, false},
		{"anderes Profil derselben SSID", "probe-passwort", domain, nil, true},
		{"Prüfung gespeichert", "probe-passwort", domain, nil, false},
		{"neue Domain gespeichert", "", domain, nil, false},
		{"geprüftes Profil", "", "", nil, false},
		{"privates Profil", "", "", nil, true},
	} {
		t.Run(tc.name, func(t *testing.T) {
			conn := mock_gonetworkmanager.NewMockConnection(t)
			profile := gonetworkmanager.ConnectionSettings{
				"connection":      {"id": "probe-netz", "type": "802-11-wireless"},
				"802-11-wireless": {"ssid": []byte("probe-netz"), "mode": "infrastructure"},
				"802-1x":          {"eap": []string{"peap"}, "domain-suffix-match": "alt.example.test"},
			}
			if tc.personal {
				delete(profile, "802-1x")
				profile["802-11-wireless-security"] = map[string]any{"key-mgmt": "wpa-psk"}
			}
			// Wie beim Lesen über den Bus erhält der Dienst eine Kopie.
			copyProfile := func() gonetworkmanager.ConnectionSettings {
				result := maps.Clone(profile)
				for section, values := range profile {
					result[section] = maps.Clone(values)
				}
				return result
			}
			before := copyProfile()
			conn.EXPECT().GetSettings().RunAndReturn(func() (gonetworkmanager.ConnectionSettings, error) {
				return copyProfile(), nil
			})
			conn.EXPECT().GetSecrets(mock.Anything).Return(nil, nil).Maybe()
			settings := mock_gonetworkmanager.NewMockSettings(t)
			settings.EXPECT().ListConnections().Return([]gonetworkmanager.Connection{conn}, nil)
			nm := mock_gonetworkmanager.NewMockNetworkManager(t)
			dev := mock_gonetworkmanager.NewMockDevice(t)
			b := &NetworkManagerBackend{nmConn: nm, settings: settings, state: &BackendState{}, wifiDevice: dev, wifiDevices: map[string]*wifiDeviceInfo{"wlan0": {device: dev}}}
			req := ConnectionRequest{SSID: "probe-netz", Device: "wlan0", Password: tc.password, DomainSuffixMatch: tc.domain}
			if tc.password != "" {
				req.Username = "probe-konto"
			}
			conn.EXPECT().Update(mock.Anything).RunAndReturn(func(next gonetworkmanager.ConnectionSettings) error {
				if tc.updateErr == nil {
					profile = next
				}
				return tc.updateErr
			}).Maybe()
			nm.EXPECT().ActivateConnection(conn, dev, mock.Anything).Return(nil, nil).Maybe()
			err := b.ConnectWiFi(req)
			if tc.domain == "" || (!tc.personal && tc.updateErr == nil) {
				assert.NoError(t, err)
				nm.AssertNumberOfCalls(t, "ActivateConnection", 1)
			} else {
				if tc.personal {
					assert.ErrorContains(t, err, "saved profile is not 802.1X")
				} else {
					assert.ErrorContains(t, err, "server check not saved")
				}
				assert.NotEmpty(t, b.state.LastError)
				assert.False(t, b.state.IsConnecting)
				nm.AssertNumberOfCalls(t, "ActivateConnection", 0)
			}
			if tc.personal || tc.domain == "" {
				conn.AssertNumberOfCalls(t, "Update", 0)
			} else {
				conn.AssertNumberOfCalls(t, "Update", 1)
			}
			if tc.domain != "" && !tc.personal && tc.updateErr == nil {
				assert.Equal(t, req.DomainSuffixMatch, profile["802-1x"]["domain-suffix-match"])
			} else {
				assert.Equal(t, before, profile)
			}
		})
	}
}
