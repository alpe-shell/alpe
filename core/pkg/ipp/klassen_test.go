package ipp

import (
	"bytes"
	"errors"
	"fmt"
	"io"
	"net/http"
	"slices"
	"testing"
)

type klassenAntwort []byte

func (a klassenAntwort) RoundTrip(req *http.Request) (*http.Response, error) {
	req.Body.Close()
	return &http.Response{StatusCode: http.StatusOK, Body: io.NopCloser(bytes.NewReader(a))}, nil
}

func TestGetClassesPrueftAntwort(t *testing.T) {
	gruppe := []Attributes{{AttributePrinterName: {{Tag: TagName, Value: "Gruppe"}}}}
	for _, fall := range []struct {
		name          string
		status        int16
		id            int32
		gruppen       []Attributes
		abgeschnitten bool
	}{
		{"leer", StatusErrorNotFound, 1, nil, false},
		{"vorhanden", StatusOk, 1, gruppe, false},
		{"widersprüchlich", StatusErrorNotFound, 1, gruppe, false},
		{"fremde Nummer", StatusErrorNotFound, 1789, nil, false},
		{"ohne Ende", StatusErrorNotFound, 1, nil, true},
	} {
		t.Run(fall.name, func(t *testing.T) {
			antwort := NewResponse(fall.status, fall.id)
			antwort.PrinterAttributes = fall.gruppen
			daten, err := antwort.Encode()
			if err != nil {
				t.Fatal(err)
			}
			if fall.abgeschnitten {
				daten = daten[:len(daten)-1]
			}
			adapter := NewHttpAdapter("probe", 631, "", "", false)
			adapter.client.Transport = klassenAntwort(daten)
			klassen, err := NewCUPSClientWithAdapter("probe", adapter).GetClasses(nil)
			switch fall.name {
			case "leer":
				if !IsNotExistsError(err) {
					t.Fatalf("Status 1030 fehlt: %v", err)
				}
			case "vorhanden":
				if err != nil || len(klassen) != 1 || klassen["Gruppe"] == nil {
					t.Fatalf("Klasse fehlt: %v, %v", klassen, err)
				}
			default:
				if err == nil || IsNotExistsError(err) {
					t.Fatalf("ungültige Antwort als Klassenliste erkannt: %v", err)
				}
			}
		})
	}
}

type klassenProbe struct {
	Adapter
	antwort       []Attributes
	lesefehler    error
	schreibfehler error
	spur          []int16
	gesendet      []string
}

func (p *klassenProbe) GetHttpUri(string, any) string { return "/" }

func (p *klassenProbe) SendRequest(_ string, req *Request, _ io.Writer) (*Response, error) {
	p.spur = append(p.spur, req.Operation)
	if req.Operation == OperationGetPrinterAttributes {
		return &Response{PrinterAttributes: p.antwort}, p.lesefehler
	}
	p.gesendet, _ = req.PrinterAttributes[AttributeMemberURIs].([]string)
	return &Response{}, p.schreibfehler
}

func TestKlassenstatus(t *testing.T) {
	const lesen, schreiben = OperationGetPrinterAttributes, OperationCupsAddModifyClass
	fehlt := fmt.Errorf("IPP: %w", IPPError{Status: StatusErrorNotFound, Message: "Ziel fehlt"})
	verboten := IPPError{Status: StatusErrorNotAuthorized, Message: "The printer or class does not exist."}
	for _, fall := range []struct {
		name                string
		leseErr, schreibErr error
		spur                []int16
		erfolg              bool
	}{
		{"neue Klasse", fehlt, nil, []int16{lesen, schreiben}, true},
		{"Lesen verweigert", verboten, nil, []int16{lesen}, false},
		{"HTTP 404", HTTPError{Code: 404}, nil, []int16{lesen}, false},
		{"nur Wortlaut", errors.New("The printer or class does not exist."), nil, []int16{lesen}, false},
		{"Ziel beim Schreiben weg", fehlt, fehlt, []int16{lesen, schreiben}, false},
		{"Schreiben verweigert", fehlt, verboten, []int16{lesen, schreiben}, false},
	} {
		t.Run(fall.name, func(t *testing.T) {
			p := &klassenProbe{lesefehler: fall.leseErr, schreibfehler: fall.schreibErr}
			err := NewCUPSClientWithAdapter("probe", p).AddPrinterToClass("Gruppe", "neu")
			if (err == nil) != fall.erfolg || !slices.Equal(p.spur, fall.spur) {
				t.Fatalf("Fehler %v, Aufrufe %#x", err, p.spur)
			}
			if fall.schreibErr != nil && !errors.Is(err, fall.schreibErr) {
				t.Errorf("Schreibfehler verändert: %v", err)
			}
		})
	}
}

func TestKlassenmitglieder(t *testing.T) {
	const lesen, schreiben, loeschen = OperationGetPrinterAttributes, OperationCupsAddModifyClass, OperationCupsDeleteClass
	const a, b, neu = "ipps://server:631/printers/B%C3%BCro", "ipp://ort/printers/Probe%2541", "ipp://localhost/printers/neu"
	liste := Attributes{
		AttributeMemberURIs:  {{Tag: TagUri, Value: a}, {Tag: TagUri, Value: b}},
		AttributeMemberNames: {{Tag: TagName, Value: "Büro"}, {Tag: TagName, Value: "Probe%41"}},
	}
	allein := Attributes{AttributeMemberURIs: liste[AttributeMemberURIs][:1], AttributeMemberNames: liste[AttributeMemberNames][:1]}
	for _, fall := range []struct {
		stand      Attributes
		hinzu      bool
		name       string
		spur       []int16
		mitglieder []string
	}{
		{liste, true, "neu", []int16{lesen, schreiben}, []string{a, b, neu}},
		{liste, true, "Büro", []int16{lesen}, nil},
		{liste, false, "Probe%41", []int16{lesen, schreiben}, []string{a}},
		{allein, false, "Büro", []int16{lesen, loeschen}, nil},
	} {
		p := &klassenProbe{antwort: []Attributes{fall.stand}}
		c := NewCUPSClientWithAdapter("probe", p)
		aendern := c.DeletePrinterFromClass
		if fall.hinzu {
			aendern = c.AddPrinterToClass
		}
		err := aendern("Gruppe", fall.name)
		if err != nil || !slices.Equal(p.spur, fall.spur) || !slices.Equal(p.gesendet, fall.mitglieder) {
			t.Errorf("%s: %v, Aufrufe %#x, Mitglieder %v", fall.name, err, p.spur, p.gesendet)
		}
	}
}

func TestUnsichereKlasseBleibtUnveraendert(t *testing.T) {
	uri := Attribute{Tag: TagUri, Value: "ipp://localhost/printers/eins"}
	name := Attribute{Tag: TagName, Value: "eins"}
	stand := Attributes{AttributeMemberURIs: {uri}, AttributeMemberNames: {name}}
	for fall, gruppen := range map[string][]Attributes{
		"kein Ziel":        nil,
		"mehrere Ziele":    {stand, stand},
		"keine Mitglieder": {{}},
		"ohne Namen":       {{AttributeMemberURIs: {uri}}},
		"ohne Adressen":    {{AttributeMemberNames: {name}}},
		"unvollständig":    {{AttributeMemberURIs: {uri}, AttributeMemberNames: {name, {Tag: TagName, Value: "zwei"}}}},
		"widersprüchlich":  {{AttributeMemberURIs: {uri}, AttributeMemberNames: {{Tag: TagName, Value: "zwei"}}}},
		"doppelt":          {{AttributeMemberURIs: {uri, uri}, AttributeMemberNames: {name, name}}},
		"falscher Typ":     {{AttributeMemberURIs: {{Tag: TagName, Value: uri.Value}}, AttributeMemberNames: {name}}},
		"kein Text":        {{AttributeMemberURIs: {{Tag: TagInteger, Value: 7}}, AttributeMemberNames: {name}}},
		"falscher Name":    {{AttributeMemberURIs: {uri}, AttributeMemberNames: {{Tag: TagUri, Value: "eins"}}}},
		"zweite URI leer":  {{AttributeMemberURIs: {uri, {Tag: TagUri, Value: ""}}, AttributeMemberNames: {name, name}}},
		"falsches Ziel":    {{AttributeMemberURIs: {{Tag: TagUri, Value: "ipp://localhost/jobs/eins"}}, AttributeMemberNames: {name}}},
		"falsche Klasse":   {{AttributeMemberURIs: {uri}, AttributeMemberNames: {name}, AttributePrinterName: {{Tag: TagName, Value: "andere"}}}},
	} {
		t.Run(fall, func(t *testing.T) {
			for _, hinzu := range []bool{false, true} {
				p := &klassenProbe{antwort: gruppen}
				c := NewCUPSClientWithAdapter("probe", p)
				aendern := c.DeletePrinterFromClass
				if hinzu {
					aendern = c.AddPrinterToClass
				}
				if err := aendern("Gruppe", "eins"); err == nil || !slices.Equal(p.spur, []int16{OperationGetPrinterAttributes}) {
					t.Errorf("Hinzufügen %t: Fehler %v, Aufrufe %#x", hinzu, err, p.spur)
				}
			}
		})
	}
}
