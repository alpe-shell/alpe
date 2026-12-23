package network

import (
	"bytes"
	"context"
	"errors"
	"os"
	"path/filepath"
	"testing"

	"github.com/alpe-shell/alpe/core/internal/log"
	"github.com/stretchr/testify/assert"
)

func TestUnshellQuote(t *testing.T) {
	tests := []struct {
		name     string
		input    string
		expected string
	}{
		{
			name:     "single quoted",
			input:    "'hello world'",
			expected: "hello world",
		},
		{
			name:     "double quoted",
			input:    `"hello world"`,
			expected: "hello world",
		},
		{
			name:     "unquoted",
			input:    "hello",
			expected: "hello",
		},
		{
			name:     "empty single quotes",
			input:    "''",
			expected: "",
		},
		{
			name:     "single quote only",
			input:    "'",
			expected: "'",
		},
		{
			name:     "mismatched quotes",
			input:    "'hello\"",
			expected: "'hello\"",
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			result := unshellQuote(tt.input)
			assert.Equal(t, tt.expected, result)
		})
	}
}

func TestParseGPSamlFromCommandLine(t *testing.T) {
	tests := []struct {
		name           string
		line           string
		initialResult  *openConnectAuthResult
		expectedCookie string
		expectedUser   string
		expectedFP     string
	}{
		{
			name:           "full openconnect command",
			line:           "openconnect --protocol=gp --cookie=AUTH123 --servercert=pin-sha256:ABC --user=john",
			initialResult:  &openConnectAuthResult{},
			expectedCookie: "AUTH123",
			expectedUser:   "john",
			expectedFP:     "pin-sha256:ABC",
		},
		{
			name:           "with equals signs in cookie",
			line:           "openconnect --cookie=authcookie=xyz123&portal=GATE --user=jane",
			initialResult:  &openConnectAuthResult{},
			expectedCookie: "authcookie=xyz123&portal=GATE",
			expectedUser:   "jane",
			expectedFP:     "",
		},
		{
			name:           "non-openconnect line",
			line:           "some other output",
			initialResult:  &openConnectAuthResult{},
			expectedCookie: "",
			expectedUser:   "",
			expectedFP:     "",
		},
		{
			name:           "preserves existing values",
			line:           "openconnect --user=newuser",
			initialResult:  &openConnectAuthResult{Cookie: "existing", Fingerprint: "existing-fp"},
			expectedCookie: "existing",
			expectedUser:   "newuser",
			expectedFP:     "existing-fp",
		},
		{
			name:           "real gp-saml-gui output",
			line:           "openconnect --protocol=gp --user=john.doe@example.com --os=linux-64 --usergroup=gateway:prelogin-cookie --passwd-on-stdin",
			initialResult:  &openConnectAuthResult{},
			expectedCookie: "",
			expectedUser:   "john.doe@example.com",
			expectedFP:     "",
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			result := tt.initialResult
			parseGPSamlFromCommandLine(tt.line, result)

			assert.Equal(t, tt.expectedCookie, result.Cookie, "cookie mismatch")
			assert.Equal(t, tt.expectedUser, result.User, "user mismatch")
			assert.Equal(t, tt.expectedFP, result.Fingerprint, "fingerprint mismatch")
		})
	}
}

func TestRunOpenConnectAuthenticateSanitizesFailure(t *testing.T) {
	binDir := t.TempDir()
	openConnectPath := filepath.Join(binDir, "openconnect")
	script := "#!/bin/sh\nprintf '%s\\n' 'Cookie: should-not-leak' 'Add --servercert pin-sha256:TEST-FINGERPRINT' >&2\nexit 1\n"
	assert.NoError(t, os.WriteFile(openConnectPath, []byte(script), 0o755))
	t.Setenv("PATH", binDir)

	_, err := runOpenConnectAuthenticate(context.Background(), []string{"--authenticate", "vpn.example.test"}, "password")
	assert.Error(t, err)
	assert.NotContains(t, err.Error(), "should-not-leak")

	var authErr *openConnectAuthError
	assert.True(t, errors.As(err, &authErr))
	assert.Equal(t, "pin-sha256:TEST-FINGERPRINT", authErr.serverCert)
}

func TestGPSamlFailureReason(t *testing.T) {
	for line, expected := range map[string]string{
		"ERROR: login window closed":                 "ERROR: login window closed",
		"gp-saml-gui: error: unknown option":         "gp-saml-gui: error: unknown option",
		"KeyError: 'geheim-1'":                       "KeyError: …",
		"ERROR: SAMLResponse=geheim-2 rejected":      "ERROR: SAMLResponse… rejected",
		"ValueError: https://h.test/x#token=geheim3": "ValueError: https://h.test/x…",
		`ValueError: bad value "geheim 4`:            "ValueError: bad value …",
		"ERROR: Z2VoZWltLWdlaGVpbS1nZWhlaW0tNQ":      "ERROR: …",
		"ERROR: token = geheim rejected":             "ERROR: token … rejected",
		"ERROR: token='geheim 6' rejected":           "ERROR: token… rejected",
		"ERROR: prelogin-Cookie geheim":              "",

		"Login window closed without producing SAML cookies.": "Login window closed without producing SAML cookies.",
		"Login window closed by user.":                        "Login window closed by user.",
		"Didn't get an expected cookie. Got geheim":           "Didn't get an expected cookie.",
		// so schreibt argparse sie wirklich
		"gp-saml-gui: error: Login window closed without producing SAML cookies.":         "Login window closed without producing SAML cookies.",
		"gp-saml-gui: error: Didn't get an expected cookie. Something went wrong. geheim": "Didn't get an expected cookie.",
		"gp-saml-gui: error: prelogin-cookie geheim, Login window closed by user.":        "",

		"Got all required SAML headers, done.": "",
	} {
		assert.Equal(t, expected, gpSamlFailureReason(line), line)
	}
}

// Das Anmelde-Cookie darf weder im Protokoll noch in einer Fehlermeldung stehen, auf keiner Stufe.
func TestGlobalProtectSAMLKeepsCookieOut(t *testing.T) {
	const geheim = "should-not-leak"

	run := func(t *testing.T, guiScript, openconnectScript string) (*openConnectAuthResult, error, string) {
		t.Helper()
		binDir := t.TempDir()
		assert.NoError(t, os.WriteFile(filepath.Join(binDir, "gp-saml-gui"), []byte("#!/bin/sh\n"+guiScript), 0o755))
		assert.NoError(t, os.WriteFile(filepath.Join(binDir, "openconnect"), []byte("#!/bin/sh\n"+openconnectScript), 0o755))
		t.Setenv("PATH", binDir)

		var protokoll bytes.Buffer
		logger := log.GetLogger()
		level := logger.GetLevel()
		logger.SetOutput(&protokoll)
		log.SetLevel("debug")
		defer func() {
			logger.SetOutput(os.Stderr)
			logger.SetLevel(level)
		}()

		result, err := (&NetworkManagerBackend{}).runGlobalProtectSAMLAuth(context.Background(), "vpn.example.test", "gp")
		assert.Contains(t, protokoll.String(), "[GP-SAML] Starting", "die Aufzeichnung muss greifen")
		return result, err, protokoll.String()
	}

	t.Run("successful login", func(t *testing.T) {
		result, err, protokoll := run(t,
			"echo \"COOKIE='"+geheim+"'\"\necho \"USER='probe-benutzer'\"\necho \"prelogin-cookie: "+geheim+"\" >&2\n",
			"read -r c\necho \"COOKIE='final-$c'\"\necho \"HOST='vpn.example.test'\"\n")
		assert.NoError(t, err)
		if assert.NotNil(t, result) {
			assert.Equal(t, "final-"+geheim, result.Cookie)
			assert.Equal(t, "probe-benutzer", result.User)
		}
		assert.NotContains(t, protokoll, geheim)
		assert.Contains(t, protokoll, "has_user=true")
		assert.NotContains(t, protokoll, "probe-benutzer", "der Benutzername gehört nicht ins Journal")
	})

	t.Run("failed login keeps the reason", func(t *testing.T) {
		_, err, protokoll := run(t,
			"echo 'saml response "+geheim+"'\n"+
				"echo 'ERROR: prelogin-cookie "+geheim+"' >&2\n"+
				"echo 'requests.exceptions.ConnectionError: no route to https://vpn.example.test/x?id="+geheim+"' >&2\n"+
				"echo 'trailing "+geheim+"' >&2\nexit 1\n", "exit 1\n")
		assert.ErrorContains(t, err, "exit status 1")
		assert.ErrorContains(t, err, "requests.exceptions.ConnectionError: no route to https://vpn.example.test/x…")
		assert.NotContains(t, err.Error(), geheim)
		assert.NotContains(t, protokoll, geheim)
	})

	t.Run("reason survives a child that keeps stderr open", func(t *testing.T) {
		_, err, _ := run(t, "/usr/bin/sleep 6 >/dev/null &\necho 'ERROR: login window closed' >&2\nexit 1\n", "exit 1\n")
		assert.EqualError(t, err, "GP SAML auth failed: exit status 1 (ERROR: login window closed)")
	})

	t.Run("failed login without a known reason", func(t *testing.T) {
		_, err, protokoll := run(t, "echo '"+geheim+"'\necho '"+geheim+"' >&2\nexit 3\n", "exit 1\n")
		assert.EqualError(t, err, "GP SAML auth failed: exit status 3")
		assert.NotContains(t, protokoll, geheim)
	})
}
