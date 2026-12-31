package network

import (
	"errors"
	"go/ast"
	"go/parser"
	"go/token"
	"path/filepath"
	"strings"
	"testing"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

func TestOhneNetznamen(t *testing.T) {
	assert.Equal(t, "network not found: …", ohneNetznamen(errors.New("network not found: Probe Netz"), "Probe Netz"))
	assert.Equal(t, "timeout", ohneNetznamen(errors.New("timeout"), ""))
}

// Netznamen verraten Ort und Person. Kein Protokollaufruf dieses Pakets gibt einen weiter, ausser über ohneNetznamen.
func TestLogCallsDoNotNameTheNetwork(t *testing.T) {
	dateien, err := filepath.Glob("*.go")
	require.NoError(t, err)
	aufrufe := 0
	for _, datei := range dateien {
		if strings.HasSuffix(datei, "_test.go") {
			continue
		}
		satz := token.NewFileSet()
		baum, err := parser.ParseFile(satz, datei, nil, 0)
		require.NoError(t, err)
		ast.Inspect(baum, func(knoten ast.Node) bool {
			aufruf, ok := knoten.(*ast.CallExpr)
			if !ok || !istProtokollaufruf(aufruf) {
				return true
			}
			aufrufe++
			for _, argument := range aufruf.Args {
				// connName ist überall der Name der Verbindung, bei WLANs also des Netzes. Namen von VPN bleiben zur Fehlersuche
				if name := netzname(argument); name != "" && !(name == "connName" && datei == "backend_networkmanager_vpn.go") {
					t.Errorf("%s: %s steht im Protokoll", satz.Position(aufruf.Pos()), name)
				}
			}
			return false
		})
	}
	assert.Greater(t, aufrufe, 100, "die Suche muss die Protokollaufrufe finden")
}

func istProtokollaufruf(aufruf *ast.CallExpr) bool {
	auswahl, ok := aufruf.Fun.(*ast.SelectorExpr)
	if !ok {
		return false
	}
	paket, ok := auswahl.X.(*ast.Ident)
	return ok && paket.Name == "log"
}

func netzname(argument ast.Expr) (gefunden string) {
	ast.Inspect(argument, func(knoten ast.Node) bool {
		switch teil := knoten.(type) {
		case *ast.CallExpr:
			if name, ok := teil.Fun.(*ast.Ident); ok && (name.Name == "ohneNetznamen" || name.Name == "len") {
				return false
			}
		case *ast.Ident:
			if klein := strings.ToLower(teil.Name); strings.HasSuffix(klein, "ssid") || klein == "displayname" || klein == "connname" {
				gefunden = teil.Name
			}
		}
		return true
	})
	return gefunden
}
