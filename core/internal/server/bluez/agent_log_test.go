package bluez

import (
	"bytes"
	"context"
	"net"
	"os"
	"testing"

	"github.com/alpe-shell/alpe/core/internal/log"
	"github.com/godbus/dbus/v5"
	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

// antwortBroker beantwortet jede Frage sofort und merkt sich die letzte.
type antwortBroker struct {
	antwort PromptReply
	frage   PromptRequest
}

func (b *antwortBroker) Ask(_ context.Context, req PromptRequest) (string, error) {
	b.frage = req
	return "token", nil
}

func (b *antwortBroker) Wait(context.Context, string) (PromptReply, error) { return b.antwort, nil }

func (b *antwortBroker) Resolve(string, PromptReply) error { return nil }

// Kopplungscodes erscheinen in der Oberfläche, aber auf keiner Stufe im Protokoll.
func TestPairingCodesStayOutOfTheLog(t *testing.T) {
	const device = dbus.ObjectPath("/org/bluez/hci0/dev_00_00_5E_00_53_01")

	run := func(t *testing.T, secrets map[string]string, call func(*BluezAgent)) (PromptRequest, string) {
		t.Helper()
		// Eine geschlossene Verbindung: Die Fragen nach Name und Adresse des Geräts scheitern sofort.
		ours, theirs := net.Pipe()
		theirs.Close()
		conn, err := dbus.NewConn(ours)
		require.NoError(t, err)
		conn.Close()

		var protokoll bytes.Buffer
		logger := log.GetLogger()
		level := logger.GetLevel()
		logger.SetOutput(&protokoll)
		log.SetLevel("debug")
		defer func() {
			logger.SetOutput(os.Stderr)
			logger.SetLevel(level)
		}()

		broker := &antwortBroker{antwort: PromptReply{Secrets: secrets, Accept: true}}
		call(&BluezAgent{conn: conn, broker: broker})
		assert.Contains(t, protokoll.String(), string(device), "die Aufzeichnung muss greifen")
		return broker.frage, protokoll.String()
	}

	t.Run("DisplayPinCode", func(t *testing.T) {
		frage, protokoll := run(t, nil, func(a *BluezAgent) {
			assert.Nil(t, a.DisplayPinCode(device, "739152"))
		})
		assert.Equal(t, []string{"739152"}, frage.Hints)
		assert.NotContains(t, protokoll, "739152")
	})

	t.Run("DisplayPasskey", func(t *testing.T) {
		frage, protokoll := run(t, nil, func(a *BluezAgent) {
			assert.Nil(t, a.DisplayPasskey(device, 739152, 0))
		})
		if assert.NotNil(t, frage.Passkey) {
			assert.Equal(t, uint32(739152), *frage.Passkey)
		}
		assert.NotContains(t, protokoll, "739152")
	})

	t.Run("RequestConfirmation", func(t *testing.T) {
		frage, protokoll := run(t, map[string]string{"decision": "yes"}, func(a *BluezAgent) {
			assert.Nil(t, a.RequestConfirmation(device, 739152))
		})
		if assert.NotNil(t, frage.Passkey) {
			assert.Equal(t, uint32(739152), *frage.Passkey)
		}
		assert.NotContains(t, protokoll, "739152")
	})

	t.Run("RequestPinCode", func(t *testing.T) {
		_, protokoll := run(t, map[string]string{"pin": "739152"}, func(a *BluezAgent) {
			pin, err := a.RequestPinCode(device)
			assert.Nil(t, err)
			assert.Equal(t, "739152", pin)
		})
		assert.NotContains(t, protokoll, "739152")
	})

	t.Run("RequestPasskey", func(t *testing.T) {
		_, protokoll := run(t, map[string]string{"passkey": "739152"}, func(a *BluezAgent) {
			passkey, err := a.RequestPasskey(device)
			assert.Nil(t, err)
			assert.Equal(t, uint32(739152), passkey)
		})
		assert.NotContains(t, protokoll, "739152")
	})

	t.Run("RequestPasskey with a typo", func(t *testing.T) {
		_, protokoll := run(t, map[string]string{"passkey": "73915x"}, func(a *BluezAgent) {
			_, err := a.RequestPasskey(device)
			if assert.NotNil(t, err) {
				assert.NotContains(t, err.Error(), "73915x")
			}
		})
		assert.Contains(t, protokoll, "invalid passkey format")
		assert.NotContains(t, protokoll, "73915x")
	})
}
