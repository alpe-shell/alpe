package network

import (
	"crypto/ed25519"
	"crypto/rand"
	"crypto/x509"
	"crypto/x509/pkix"
	"encoding/json"
	"encoding/pem"
	"math/big"
	"os"
	"path/filepath"
	"testing"
	"time"

	"github.com/Wifx/gonetworkmanager/v2"
	mock_gonetworkmanager "github.com/alpe-shell/alpe/core/internal/mocks/github.com/Wifx/gonetworkmanager/v2"
	"github.com/duxlabs-dev/dux-go/ipc"
	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/mock"
	"github.com/stretchr/testify/require"
)

func probeCA(t *testing.T, name string, asPEM bool) string {
	t.Helper()
	public, private, err := ed25519.GenerateKey(rand.Reader)
	require.NoError(t, err)
	template := &x509.Certificate{
		SerialNumber: big.NewInt(1), Subject: pkix.Name{CommonName: "Probe-Zertifizierungsstelle"},
		NotBefore: time.Now().Add(-time.Hour), NotAfter: time.Now().Add(time.Hour), IsCA: true, BasicConstraintsValid: true,
	}
	data, err := x509.CreateCertificate(rand.Reader, template, template, public, private)
	require.NoError(t, err)
	if asPEM {
		data = pem.EncodeToMemory(&pem.Block{Type: "CERTIFICATE", Bytes: data})
	}
	path := filepath.Join(t.TempDir(), name)
	require.NoError(t, os.WriteFile(path, data, 0o644))
	return path
}

func enterpriseSettings(t *testing.T, req ConnectionRequest) (map[string]map[string]any, error) {
	t.Helper()
	var settings map[string]map[string]any
	nm := mock_gonetworkmanager.NewMockNetworkManager(t)
	nm.EXPECT().AddAndActivateConnection(mock.Anything, mock.Anything).Run(func(connection map[string]map[string]any, _ gonetworkmanager.Device) {
		settings = connection
	}).Return(nil, nil).Maybe()
	req.SSID, req.Hidden, req.Username, req.Password = "probe-netz", true, "probe-benutzer", "probe-passwort"
	err := (&NetworkManagerBackend{nmConn: nm}).createAndConnectWiFiOnDevice(req, &wifiDeviceInfo{device: mock_gonetworkmanager.NewMockDevice(t)})
	return settings, err
}

// Der Kern der Zusage: Kein neues Firmen-WLAN entsteht, das den Server nicht prüft.
func TestEnterpriseWiFiNeverSkipsTheServerCheck(t *testing.T) {
	no, yes := false, true
	for name, req := range map[string]ConnectionRequest{
		"ohne Angabe":                       {},
		"TTLS ohne Angabe":                  {EAPMethod: "ttls", Phase2Auth: "pap"},
		"TLS ohne Angabe":                   {EAPMethod: "tls"},
		"Stellen des Systems ohne Domain":   {UseSystemCACerts: &yes},
		"Prüfung ausdrücklich abgeschaltet": {DomainSuffixMatch: "radius.example.org", UseSystemCACerts: &no},
		"Domain nur Leerzeichen":            {DomainSuffixMatch: "  "},
		// Die Datei kann die einer öffentlichen Stelle sein: Dann bestünde ein Zertifikat für irgendeine Domain
		"Datei ohne Domain": {CACertPath: probeCA(t, "stelle.crt", true)},
	} {
		t.Run(name, func(t *testing.T) {
			settings, err := enterpriseSettings(t, req)
			assert.ErrorIs(t, err, ErrServerCheckMissing)
			assert.Nil(t, settings, "das Profil wurde trotzdem angelegt")
		})
	}
}

func TestEnterpriseWiFiChecksTheServerByDomain(t *testing.T) {
	settings, err := enterpriseSettings(t, ConnectionRequest{DomainSuffixMatch: " .Radius.Example.org. "})
	require.NoError(t, err)
	x := settings["802-1x"]
	assert.Equal(t, true, x["system-ca-certs"])
	assert.Equal(t, "radius.example.org", x["domain-suffix-match"])
	assert.NotContains(t, x, "ca-cert")
	assert.Equal(t, []string{"peap"}, x["eap"])
	assert.Equal(t, "mschapv2", x["phase2-auth"])
	assert.Equal(t, "probe-passwort", x["password"])
}

func TestEnterpriseWiFiChecksTheServerByFile(t *testing.T) {
	for _, asPEM := range []bool{true, false} {
		path := probeCA(t, "stelle mit leerzeichen.crt", asPEM)
		settings, err := enterpriseSettings(t, ConnectionRequest{CACertPath: path, DomainSuffixMatch: "radius.example.org"})
		require.NoError(t, err)
		x := settings["802-1x"]
		assert.Equal(t, false, x["system-ca-certs"], "sonst ginge der Speicher des Systems der Datei vor")
		assert.Equal(t, []byte("file://"+path+"\x00"), x["ca-cert"], "NetworkManager verlangt das Nullbyte")
		assert.Equal(t, "radius.example.org", x["domain-suffix-match"])
	}
}

// LEAP und MD5 kennen kein TLS: Die Domain im Profil prüfte nichts.
func TestEnterpriseWiFiRejectsOtherMethods(t *testing.T) {
	for _, method := range []string{"leap", "md5", "fast", "PEAP", "erfunden"} {
		settings, err := enterpriseSettings(t, ConnectionRequest{EAPMethod: method, DomainSuffixMatch: "radius.example.org"})
		assert.ErrorIs(t, err, ErrEAPMethod, method)
		assert.Nil(t, settings, method)
	}
}

func TestEnterpriseWiFiRejectsUnusableFiles(t *testing.T) {
	dir := t.TempDir()
	text := filepath.Join(dir, "text.pem")
	require.NoError(t, os.WriteFile(text, []byte("kein Zertifikat"), 0o644))
	key := filepath.Join(dir, "schluessel.pem")
	require.NoError(t, os.WriteFile(key, pem.EncodeToMemory(&pem.Block{Type: "PRIVATE KEY", Bytes: []byte("x")}), 0o644))
	big := filepath.Join(dir, "gross.pem")
	require.NoError(t, os.WriteFile(big, make([]byte, maxCACertSize+1), 0o644))

	for path, want := range map[string]error{
		filepath.Join(dir, "fehlt.pem"): ErrCACertUnreadable,
		dir:                             ErrCACertUnreadable,
		"relativ.pem":                   ErrCACertUnreadable,
		text + "\x00":                   ErrCACertUnreadable,
		text:                            ErrCACertInvalid,
		key:                             ErrCACertInvalid,
		big:                             ErrCACertInvalid,
	} {
		settings, err := enterpriseSettings(t, ConnectionRequest{CACertPath: path})
		assert.ErrorIs(t, err, want, "%q", path)
		assert.Nil(t, settings)
	}
}

func TestServerDomain(t *testing.T) {
	for raw, want := range map[string]string{
		"":                              "",
		"radius.example.org":            "radius.example.org",
		"example.org":                   "example.org",
		"EXAMPLE.org.":                  "example.org",
		"a.example.org;b.example.org; ": "a.example.org;b.example.org",
		"radius.firma.intern":           "radius.firma.intern",
	} {
		got, err := serverDomain(raw)
		assert.NoError(t, err, raw)
		assert.Equal(t, want, got, raw)
	}
	// Zu weit, kein Name oder ein Platzhalter
	for _, raw := range []string{"ch", ".ch", "com", "co.uk", "example.org;ch", "*.example.org", "exa mple.org", "https://example.org", "-a.example.org", ";", "example.org/x"} {
		_, err := serverDomain(raw)
		assert.ErrorIs(t, err, ErrServerDomain, raw)
	}
}

func TestEnterpriseWiFiPwdNeedsNoCertificate(t *testing.T) {
	settings, err := enterpriseSettings(t, ConnectionRequest{EAPMethod: "pwd"})
	require.NoError(t, err)
	assert.NotContains(t, settings["802-1x"], "phase2-auth")
}

func TestUpdateServerValidation(t *testing.T) {
	bestehend := func() map[string]any { return map[string]any{"eap": []string{"peap"}, "system-ca-certs": false} }

	x := bestehend()
	require.NoError(t, updateServerValidation(x, ConnectionRequest{Password: "neu"}))
	assert.Equal(t, bestehend(), x, "ohne neue Angabe bleibt das Profil unberührt")

	require.NoError(t, updateServerValidation(x, ConnectionRequest{DomainSuffixMatch: "radius.example.org"}))
	assert.Equal(t, true, x["system-ca-certs"], "eine Domain allein prüft nichts")

	x = bestehend()
	x["ca-cert"] = nmFileURI("/etc/stelle.pem")
	require.NoError(t, updateServerValidation(x, ConnectionRequest{DomainSuffixMatch: "radius.example.org"}))
	assert.Equal(t, false, x["system-ca-certs"], "die hinterlegte Stelle bleibt massgebend")
	assert.Equal(t, "radius.example.org", x["domain-suffix-match"])

	// Eine neue Datei: mit der schon hinterlegten Domain, aber nicht ohne eine
	path := probeCA(t, "neu.crt", true)
	require.NoError(t, updateServerValidation(x, ConnectionRequest{CACertPath: path}))
	assert.Equal(t, nmFileURI(path), x["ca-cert"])
	assert.Equal(t, "radius.example.org", x["domain-suffix-match"])
	x = bestehend()
	assert.ErrorIs(t, updateServerValidation(x, ConnectionRequest{CACertPath: path}), ErrServerCheckMissing)
	assert.Equal(t, bestehend(), x, "nach einem Fehler bleibt das Profil unberührt")

	assert.ErrorIs(t, updateServerValidation(bestehend(), ConnectionRequest{CACertPath: "/gibt/es/nicht"}), ErrCACertUnreadable)
}

// Scheitert die verlangte Prüfung, darf das alte Profil nicht trotzdem verbinden.
func TestConnectWiFiStopsWhenTheRequestedCheckIsUnusable(t *testing.T) {
	conn := mock_gonetworkmanager.NewMockConnection(t)
	profile := gonetworkmanager.ConnectionSettings{
		"connection":      {"id": "probe-netz", "type": "802-11-wireless"},
		"802-11-wireless": {"ssid": []byte("probe-netz"), "mode": "infrastructure"},
		"802-1x":          {"eap": []string{"peap"}},
	}
	conn.EXPECT().GetSettings().Return(profile, nil)
	conn.EXPECT().GetSecrets(mock.Anything).Return(nil, nil).Maybe()
	settings := mock_gonetworkmanager.NewMockSettings(t)
	settings.EXPECT().ListConnections().Return([]gonetworkmanager.Connection{conn}, nil)

	backend := &NetworkManagerBackend{nmConn: mock_gonetworkmanager.NewMockNetworkManager(t), settings: settings, state: &BackendState{}}
	backend.wifiDevices = map[string]*wifiDeviceInfo{"wlan0": {device: mock_gonetworkmanager.NewMockDevice(t)}}
	backend.wifiDevice = backend.wifiDevices["wlan0"].device

	err := backend.ConnectWiFi(ConnectionRequest{SSID: "probe-netz", Device: "wlan0", Password: "x", Username: "y", CACertPath: "/gibt/es/nicht"})
	assert.ErrorIs(t, err, ErrCACertUnreadable)
	assert.False(t, backend.state.IsConnecting)
}

type capturingBackend struct {
	*IWDBackend
	request ConnectionRequest
}

func (b *capturingBackend) ConnectWiFi(req ConnectionRequest) error {
	b.request = req
	return nil
}

func TestHandleConnectWiFiReadsHidden(t *testing.T) {
	for _, hidden := range []bool{true, false} {
		iwd, err := NewIWDBackend()
		require.NoError(t, err)
		backend := &capturingBackend{IWDBackend: iwd}
		mc := newMockNetConn()
		request := map[string]any{"ssid": "probe-netz", "password": "probe-passwort", "interactive": false, "caCertPath": "/a.pem"}
		if hidden {
			request["hidden"] = true
		}
		handleConnectWiFi(ipc.NewConnWriter(mc), ipc.Request{ID: 1, Method: "network.wifi.connect", Params: request}, NewTestManager(backend, &NetworkState{}))
		var response ipc.Response[any]
		require.NoError(t, json.NewDecoder(mc.writeBuf).Decode(&response))
		assert.Empty(t, response.Error)
		assert.Equal(t, hidden, backend.request.Hidden)
		assert.Equal(t, "/a.pem", backend.request.CACertPath)
	}
}

// Versteckte Netze gehen ohne Zugangspunkt an NetworkManager, das selbst danach sucht.
func TestHiddenWiFiProfiles(t *testing.T) {
	for name, probe := range map[string]struct {
		password string
		security string
	}{"mit Passwort": {"probe-passwort", "wpa-psk"}, "offen": {"", ""}} {
		t.Run(name, func(t *testing.T) {
			var settings map[string]map[string]any
			nm := mock_gonetworkmanager.NewMockNetworkManager(t)
			nm.EXPECT().AddAndActivateConnection(mock.Anything, mock.Anything).Run(func(connection map[string]map[string]any, _ gonetworkmanager.Device) {
				settings = connection
			}).Return(nil, nil).Once()
			err := (&NetworkManagerBackend{nmConn: nm}).createAndConnectWiFiOnDevice(ConnectionRequest{SSID: "probe-netz", Hidden: true, Password: probe.password},
				&wifiDeviceInfo{device: mock_gonetworkmanager.NewMockDevice(t)})
			require.NoError(t, err)
			assert.Equal(t, true, settings["802-11-wireless"]["hidden"])
			if probe.security == "" {
				assert.NotContains(t, settings, "802-11-wireless-security")
				return
			}
			assert.Equal(t, probe.security, settings["802-11-wireless-security"]["key-mgmt"])
			assert.Equal(t, probe.password, settings["802-11-wireless-security"]["psk"])
		})
	}
}
