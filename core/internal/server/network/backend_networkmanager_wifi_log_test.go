package network

import (
	"bytes"
	"os"
	"testing"

	"github.com/Wifx/gonetworkmanager/v2"
	"github.com/alpe-shell/alpe/core/internal/log"
	mock_gonetworkmanager "github.com/alpe-shell/alpe/core/internal/mocks/github.com/Wifx/gonetworkmanager/v2"
	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/mock"
)

// Konto und Passwort eines Firmen- oder Hochschul-WLANs gehen an NetworkManager, aber nicht ins Protokoll.
func TestEnterpriseWiFiKeepsTheAccountOutOfTheLog(t *testing.T) {
	var settings map[string]map[string]any
	mockNM := mock_gonetworkmanager.NewMockNetworkManager(t)
	mockNM.EXPECT().AddAndActivateConnection(mock.Anything, mock.Anything).Run(func(connection map[string]map[string]any, _ gonetworkmanager.Device) {
		settings = connection
	}).Return(nil, nil).Once()

	var protokoll bytes.Buffer
	logger := log.GetLogger()
	level := logger.GetLevel()
	logger.SetOutput(&protokoll)
	log.SetLevel("debug")
	defer func() {
		logger.SetOutput(os.Stderr)
		logger.SetLevel(level)
	}()

	backend := &NetworkManagerBackend{nmConn: mockNM}
	err := backend.createAndConnectWiFiOnDevice(ConnectionRequest{
		SSID:              "probe-netz",
		Hidden:            true,
		Username:          "probe-benutzer@example.test",
		AnonymousIdentity: "probe-aussen@example.test",
		Password:          "probe-passwort",
		DomainSuffixMatch: "radius.example.test",
	}, &wifiDeviceInfo{device: mock_gonetworkmanager.NewMockDevice(t)})

	assert.NoError(t, err)
	assert.Equal(t, "probe-benutzer@example.test", settings["802-1x"]["identity"])
	assert.Contains(t, protokoll.String(), "WPA-EAP settings", "die Aufzeichnung muss greifen")
	assert.Contains(t, protokoll.String(), "has_identity=true")
	for _, geheim := range []string{"probe-benutzer", "probe-aussen", "probe-passwort"} {
		assert.NotContains(t, protokoll.String(), geheim)
	}
}
