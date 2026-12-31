package network

import (
	"context"
	"encoding/json"
	"maps"
	"os"
	"path/filepath"
	"testing"
	"time"

	"github.com/Wifx/gonetworkmanager/v2"
	mock_gonetworkmanager "github.com/alpe-shell/alpe/core/internal/mocks/github.com/Wifx/gonetworkmanager/v2"
	"github.com/duxlabs-dev/dux-go/ipc"
	"github.com/godbus/dbus/v5"
	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

func TestNetworkManagerBackend_ConnectVPN_NotFound(t *testing.T) {
	mockNM := mock_gonetworkmanager.NewMockNetworkManager(t)
	mockSettings := mock_gonetworkmanager.NewMockSettings(t)

	backend, err := NewNetworkManagerBackend(mockNM)
	assert.NoError(t, err)
	backend.settings = mockSettings

	mockSettings.EXPECT().ListConnections().Return([]gonetworkmanager.Connection{}, nil)

	err = backend.ConnectVPN("non-existent-vpn-12345", false)
	assert.Error(t, err)
	assert.Contains(t, err.Error(), "not found")
}

func TestNetworkManagerBackend_DisconnectVPN_NotActive(t *testing.T) {
	mockNM := mock_gonetworkmanager.NewMockNetworkManager(t)

	backend, err := NewNetworkManagerBackend(mockNM)
	assert.NoError(t, err)

	mockNM.EXPECT().GetPropertyActiveConnections().Return([]gonetworkmanager.ActiveConnection{}, nil)

	err = backend.DisconnectVPN("non-existent-vpn-12345")
	assert.Error(t, err)
}

func TestVPNDatenFuerDieAnzeige(t *testing.T) {
	const uuid = "3f6a1c52-8a0e-4b0e-9d5a-0c1b2d3e4f50"
	mockNM := mock_gonetworkmanager.NewMockNetworkManager(t)
	mockSettings := mock_gonetworkmanager.NewMockSettings(t)
	conn := mock_gonetworkmanager.NewMockConnection(t)
	aktiv := mock_gonetworkmanager.NewMockActiveConnection(t)
	backend, err := NewNetworkManagerBackend(mockNM)
	require.NoError(t, err)
	backend.settings = mockSettings

	want := map[string]string{
		"remote": "vpn.example.org", "username": "ada", "cipher": "AES-256-GCM",
		"auth": "SHA256", "proto-tcp": "yes", "tunnel-mtu": "1400", "connection-type": "password-tls",
	}
	data := maps.Clone(want)
	for _, field := range []string{"password", "pin", "token", "cookie", "otp", "ping", "unbekannt"} {
		data[field] = "probe-zusatz-" + field
	}
	conn.EXPECT().GetSettings().Return(gonetworkmanager.ConnectionSettings{
		"connection": {"id": "buero", "uuid": uuid, "type": "vpn"},
		"vpn":        {"service-type": "org.freedesktop.NetworkManager.openvpn", "data": data},
	}, nil)
	mockSettings.EXPECT().ListConnections().Return([]gonetworkmanager.Connection{conn}, nil)
	mockNM.EXPECT().GetPropertyActiveConnections().Return([]gonetworkmanager.ActiveConnection{aktiv}, nil)
	aktiv.EXPECT().GetPropertyType().Return("vpn", nil)
	aktiv.EXPECT().GetPropertyUUID().Return(uuid, nil)
	aktiv.EXPECT().GetPropertyID().Return("buero", nil)
	aktiv.EXPECT().GetPropertyState().Return(gonetworkmanager.NmActiveConnectionStateActivated, nil)
	aktiv.EXPECT().GetPropertyDevices().Return(nil, nil)
	aktiv.EXPECT().GetPropertyIP4Config().Return(nil, nil)
	aktiv.EXPECT().GetPropertyConnection().Return(conn, nil)

	profile, err := backend.ListVPNProfiles()
	assert.NoError(t, err)
	if assert.Len(t, profile, 1) {
		assert.Equal(t, want, profile[0].Data)
		assert.Equal(t, "vpn.example.org", profile[0].RemoteHost)
	}
	laufend, err := backend.ListActiveVPN()
	assert.NoError(t, err)
	if assert.Len(t, laufend, 1) {
		assert.Equal(t, want, laufend[0].Data)
		assert.Equal(t, "ada", laufend[0].Username)
	}
	config, err := backend.GetVPNConfig(uuid)
	require.NoError(t, err)
	assert.Equal(t, want, config.Data)

	manager := &Manager{backend: backend, state: &NetworkState{}, stopChan: make(chan struct{}), dirty: make(chan struct{}, 1)}
	require.NoError(t, manager.syncStateFromBackend())
	check := func(t *testing.T, state NetworkState) {
		t.Helper()
		require.Len(t, state.VPNProfiles, 1)
		require.Len(t, state.VPNActive, 1)
		assert.Equal(t, want, state.VPNProfiles[0].Data)
		assert.Equal(t, want, state.VPNActive[0].Data)
	}
	t.Run("Antwort", func(t *testing.T) {
		client := newMockNetConn()
		handleGetState(ipc.NewConnWriter(client), ipc.Request{ID: 1, Method: "network.getState"}, manager)
		var response ipc.Response[NetworkState]
		require.NoError(t, json.NewDecoder(client.writeBuf).Decode(&response))
		require.NotNil(t, response.Result)
		check(t, *response.Result)
	})
	t.Run("Abonnement", func(t *testing.T) {
		updates := manager.Subscribe("probe")
		defer manager.Unsubscribe("probe")
		manager.notifierWg.Add(1)
		go manager.notifier()
		defer manager.notifierWg.Wait()
		defer close(manager.stopChan)
		manager.notifySubscribers()
		select {
		case state := <-updates:
			check(t, state)
		case <-time.After(2 * time.Second):
			t.Fatal("keine Meldung")
		}
	})

	mockNM.EXPECT().ActivateConnection(conn, nil, (*dbus.Object)(nil)).Return(aktiv, nil).Once()
	require.NoError(t, backend.ConnectVPN(uuid, false))
	mockNM.EXPECT().DeactivateConnection(aktiv).Return(nil).Once()
	require.NoError(t, backend.DisconnectVPN(uuid))

	dir := t.TempDir()
	file := filepath.Join(dir, "buero.ovpn")
	require.NoError(t, os.WriteFile(file, []byte("client\n"), 0o600))
	require.NoError(t, os.WriteFile(filepath.Join(dir, "nmcli"), []byte("#!/bin/sh\n[ \"$1 $2 $3 $4 $5\" = 'connection import type openvpn file' ]\n"), 0o700))
	t.Setenv("PATH", dir)
	result, err := backend.ImportVPN(file, "")
	require.NoError(t, err)
	require.True(t, result.Success)
	assert.Equal(t, uuid, result.UUID)
	assert.Equal(t, "probe-zusatz-unbekannt", data["unbekannt"])
}

func TestDetectVPNAuthAction_Fortinet(t *testing.T) {
	service := "org.freedesktop.NetworkManager.openconnect"

	assert.Equal(t, "openconnect_password", detectVPNAuthAction(service, map[string]string{
		"protocol": "fortinet",
		"authtype": "password",
	}))
	assert.Empty(t, detectVPNAuthAction(service, map[string]string{
		"protocol": "anyconnect",
		"authtype": "password",
	}))
	assert.Equal(t, "fortinet_saml", detectVPNAuthAction(service, map[string]string{
		"protocol": "fortinet",
		"authtype": "saml",
	}))
	assert.Equal(t, "fortinet_saml", detectVPNAuthAction(service, map[string]string{
		"protocol":         "fortinet",
		"saml-auth-method": "REDIRECT",
	}))
}

func TestEnsureOpenConnectAgentFlags(t *testing.T) {
	data := map[string]string{"protocol": "fortinet"}
	assert.True(t, setOpenConnectAgentFlags(data))
	assert.Equal(t, "2", data["cookie-flags"])
	assert.Equal(t, "2", data["gateway-flags"])
	assert.Equal(t, "2", data["gwcert-flags"])
	assert.False(t, setOpenConnectAgentFlags(data))
}

func TestOpenConnectCertificateConfirmation(t *testing.T) {
	binDir := t.TempDir()
	openConnectPath := filepath.Join(binDir, "openconnect")
	script := `#!/bin/sh
case "$*" in
  *--servercert=pin-sha256:TEST-FINGERPRINT*)
    printf '%s\n' "COOKIE='SVPNCOOKIE=test'" "HOST='vpn.example.test'" "FINGERPRINT='pin-sha256:TEST-FINGERPRINT'"
    exit 0
    ;;
esac
printf '%s\n' 'Add --servercert pin-sha256:TEST-FINGERPRINT' >&2
exit 1
`
	assert.NoError(t, os.WriteFile(openConnectPath, []byte(script), 0o755))
	t.Setenv("PATH", binDir)

	conn := mock_gonetworkmanager.NewMockConnection(t)
	connPath := dbus.ObjectPath("/org/freedesktop/NetworkManager/Settings/999")
	conn.EXPECT().GetSecrets("vpn").Return(gonetworkmanager.ConnectionSettings{
		"vpn": {"secrets": map[string]string{"password": "test-password"}},
	}, nil)
	conn.EXPECT().GetPath().Return(connPath).Twice()

	broker := &fakePromptBroker{
		asked: make(chan PromptRequest, 1),
		reply: PromptReply{},
	}
	backend := &NetworkManagerBackend{promptBroker: broker}
	data := map[string]string{
		"gateway":  "vpn.example.test:443",
		"protocol": "fortinet",
		"authtype": "password",
		"username": "test-user",
	}

	result, err := backend.handleOpenConnectPasswordAuth(
		context.Background(), conn, "Test VPN", "test-uuid",
		"org.freedesktop.NetworkManager.openconnect", data,
	)
	assert.NoError(t, err)
	assert.Equal(t, "SVPNCOOKIE=test", result.Cookie)
	assert.Equal(t, "vpn.example.test:443", result.Host)

	prompt := <-broker.asked
	assert.Equal(t, "server-certificate", prompt.Reason)
	assert.Equal(t, []string{"pin-sha256:TEST-FINGERPRINT"}, prompt.Hints)

	assert.Equal(t, map[string]string{
		"certificate:vpn.example.test:443": "pin-sha256:TEST-FINGERPRINT",
	}, backend.pendingVPNSave.PersistentSecrets)
}

func TestOpenConnectCertificateRotationReprompts(t *testing.T) {
	binDir := t.TempDir()
	openConnectPath := filepath.Join(binDir, "openconnect")
	script := `#!/bin/sh
case "$*" in
  *--servercert=pin-sha256:NEW-FINGERPRINT*)
    printf '%s\n' "COOKIE='SVPNCOOKIE=test'" "HOST='vpn.example.test'" "FINGERPRINT='pin-sha256:NEW-FINGERPRINT'"
    exit 0
    ;;
esac
printf '%s\n' 'Add --servercert pin-sha256:NEW-FINGERPRINT' >&2
exit 1
`
	assert.NoError(t, os.WriteFile(openConnectPath, []byte(script), 0o755))
	t.Setenv("PATH", binDir)

	conn := mock_gonetworkmanager.NewMockConnection(t)
	connPath := dbus.ObjectPath("/org/freedesktop/NetworkManager/Settings/999")
	conn.EXPECT().GetSecrets("vpn").Return(gonetworkmanager.ConnectionSettings{
		"vpn": {"secrets": map[string]string{
			"password":                         "test-password",
			"certificate:vpn.example.test:443": "pin-sha256:OLD-FINGERPRINT",
		}},
	}, nil)
	conn.EXPECT().GetPath().Return(connPath).Twice()

	broker := &fakePromptBroker{
		asked: make(chan PromptRequest, 1),
		reply: PromptReply{},
	}
	backend := &NetworkManagerBackend{promptBroker: broker}
	data := map[string]string{
		"gateway":  "vpn.example.test:443",
		"protocol": "fortinet",
		"authtype": "password",
		"username": "test-user",
	}

	result, err := backend.handleOpenConnectPasswordAuth(
		context.Background(), conn, "Test VPN", "test-uuid",
		"org.freedesktop.NetworkManager.openconnect", data,
	)
	assert.NoError(t, err)
	assert.Equal(t, "SVPNCOOKIE=test", result.Cookie)

	prompt := <-broker.asked
	assert.Equal(t, "server-certificate-changed", prompt.Reason)
	assert.Equal(t, []string{"pin-sha256:NEW-FINGERPRINT"}, prompt.Hints)

	assert.Equal(t, map[string]string{
		"certificate:vpn.example.test:443": "pin-sha256:OLD-FINGERPRINT,pin-sha256:NEW-FINGERPRINT",
	}, backend.pendingVPNSave.PersistentSecrets)
	assert.False(t, backend.pendingVPNSave.SavePassword)
	assert.Empty(t, backend.pendingVPNSave.Secrets)
}

// A FortiGate HA cluster answers from either node; once both pins are trusted, neither may prompt.
func TestOpenConnectTrustedPinsForEveryNode(t *testing.T) {
	binDir := t.TempDir()
	openConnectPath := filepath.Join(binDir, "openconnect")
	script := `#!/bin/sh
case "$*" in
  *--servercert=pin-sha256:NODE-A*--servercert=pin-sha256:NODE-B*)
    printf '%s\n' "COOKIE='SVPNCOOKIE=test'" "HOST='vpn.example.test'" "FINGERPRINT='pin-sha256:NODE-B'"
    exit 0
    ;;
esac
printf '%s\n' 'Add --servercert pin-sha256:NODE-B' >&2
exit 1
`
	assert.NoError(t, os.WriteFile(openConnectPath, []byte(script), 0o755))
	t.Setenv("PATH", binDir)

	conn := mock_gonetworkmanager.NewMockConnection(t)
	conn.EXPECT().GetSecrets("vpn").Return(gonetworkmanager.ConnectionSettings{
		"vpn": {"secrets": map[string]string{
			"password":                         "test-password",
			"certificate:vpn.example.test:443": "pin-sha256:NODE-A,pin-sha256:NODE-B",
		}},
	}, nil)

	broker := &fakePromptBroker{asked: make(chan PromptRequest, 1)}
	backend := &NetworkManagerBackend{promptBroker: broker}
	data := map[string]string{
		"gateway":  "vpn.example.test:443",
		"protocol": "fortinet",
		"authtype": "password",
		"username": "test-user",
	}

	result, err := backend.handleOpenConnectPasswordAuth(
		context.Background(), conn, "Test VPN", "test-uuid",
		"org.freedesktop.NetworkManager.openconnect", data,
	)
	assert.NoError(t, err)
	assert.Equal(t, "SVPNCOOKIE=test", result.Cookie)
	assert.Equal(t, "pin-sha256:NODE-B", result.Fingerprint)
	assert.Empty(t, broker.asked)
	assert.Nil(t, backend.pendingVPNSave)
}

func TestAppendServerCertPin(t *testing.T) {
	tests := []struct {
		name    string
		trusted string
		pin     string
		want    string
	}{
		{"empty list", "", "pin-sha256:A", "pin-sha256:A"},
		{"new pin is appended", "pin-sha256:A", "pin-sha256:B", "pin-sha256:A,pin-sha256:B"},
		{"known pin is not duplicated", "pin-sha256:A,pin-sha256:B", "pin-sha256:B", "pin-sha256:A,pin-sha256:B"},
		{"blank entries are dropped", " pin-sha256:A ,, ", "pin-sha256:B", "pin-sha256:A,pin-sha256:B"},
		{"pins are case sensitive", "pin-sha256:abc", "pin-sha256:ABC", "pin-sha256:abc,pin-sha256:ABC"},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			assert.Equal(t, tt.want, appendServerCertPin(tt.trusted, tt.pin))
		})
	}
}
