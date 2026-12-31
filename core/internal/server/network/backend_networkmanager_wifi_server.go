package network

import (
	"crypto/x509"
	"encoding/pem"
	"errors"
	"io"
	"maps"
	"os"
	"path/filepath"
	"regexp"
	"strings"

	"golang.org/x/net/publicsuffix"
)

// Ein Firmen- oder Hochschul-WLAN gibt das Passwort erst heraus, wenn der Anmeldeserver sich ausgewiesen hat. Ohne diese
// Prüfung nähme ein nachgemachtes Netz mit demselben Namen es entgegen. Ein neues Profil entsteht darum nur mit der Domain
// des Servers, denn ein gültiges Zertifikat für irgendeine Domain bekommt jeder. Das gilt auch, wenn die Datei der
// Zertifizierungsstelle dabei ist: Viele Hochschulen geben die einer öffentlichen Stelle ab, und der Datei ist nicht sicher
// anzusehen, ob sie eine eigene ist. Mit der Datei gilt nur diese Stelle, ohne sie gelten die des Systems.
//
// Bei «pwd» beweisen sich beide Seiten das Passwort gegenseitig, da gibt es kein Zertifikat. Andere Verfahren legt alpe
// nicht an: LEAP und MD5 etwa kennen kein TLS, eine Domain bewirkte dort nichts.
//
// Die Oberfläche übersetzt die Fehler (BackendNetworkService.qml), darum bleiben die Texte fest.
var (
	ErrServerCheckMissing  = errors.New("enterprise-wifi: server check missing (domainSuffixMatch)")
	ErrServerCheckNotSaved = errors.New("enterprise-wifi: server check not saved")
	ErrEAPMethod           = errors.New("enterprise-wifi: EAP method not supported")
	ErrProfileNotEAP       = errors.New("enterprise-wifi: saved profile is not 802.1X")
	ErrServerDomain        = errors.New("enterprise-wifi: server domain invalid")
	ErrCACertUnreadable    = errors.New("enterprise-wifi: CA file unreadable")
	ErrCACertInvalid       = errors.New("enterprise-wifi: CA file holds no certificate")
)

const maxCACertSize = 1 << 20

var domainPattern = regexp.MustCompile(`^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+$`)

// NetworkManager verlangt am Ende eines Dateiverweises ein Nullbyte und weist das Profil sonst ab.
func nmFileURI(path string) []byte {
	return append([]byte("file://"+path), 0)
}

// serverValidation liefert die Angaben zur Serverprüfung für ein neues 802.1X-Profil.
func serverValidation(eapMethod string, req ConnectionRequest) (map[string]any, error) {
	switch eapMethod {
	case "pwd":
		return map[string]any{}, nil
	case "peap", "ttls", "tls":
	default:
		return nil, ErrEAPMethod
	}

	domain, err := serverDomain(req.DomainSuffixMatch)
	if err != nil {
		return nil, err
	}
	if req.CACertPath != "" {
		if err := checkCACert(req.CACertPath); err != nil {
			return nil, err
		}
	}
	if domain == "" || (req.CACertPath == "" && req.UseSystemCACerts != nil && !*req.UseSystemCACerts) {
		return nil, ErrServerCheckMissing
	}

	out := map[string]any{"domain-suffix-match": domain, "system-ca-certs": true}
	if req.CACertPath != "" {
		// system-ca-certs ginge der Datei vor
		out["system-ca-certs"] = false
		out["ca-cert"] = nmFileURI(req.CACertPath)
	}
	return out, nil
}

// updateServerValidation trägt eine neu genannte Datei oder Domain in ein bestehendes 802.1X-Profil ein. Ohne neue Angabe
// bleibt das Profil, wie es ist, auch wenn es den Server nicht prüft: Es kann aus den Systemeinstellungen stammen.
func updateServerValidation(dot1x map[string]any, req ConnectionRequest) error {
	if !req.requestsServerCheck() {
		return nil
	}
	// Eine neue Datei allein genügt nur, wenn das Profil die Domain schon kennt
	if known, _ := dot1x["domain-suffix-match"].(string); strings.TrimSpace(req.DomainSuffixMatch) == "" {
		req.DomainSuffixMatch = known
	}
	check, err := serverValidation("peap", req)
	if err != nil {
		return err
	}
	if _, pinned := dot1x["ca-cert"]; pinned && req.CACertPath == "" {
		delete(check, "system-ca-certs")
	}
	maps.Copy(dot1x, check)
	return nil
}

func (req ConnectionRequest) requestsServerCheck() bool {
	return req.CACertPath != "" || strings.TrimSpace(req.DomainSuffixMatch) != ""
}

// serverDomain prüft eine oder mehrere Domains (mit «;» getrennt). Eine Endung wie «ch» oder «co.uk» ist zu weit: Darunter
// bekommt jeder ein Zertifikat.
func serverDomain(raw string) (string, error) {
	if strings.TrimSpace(raw) == "" {
		return "", nil
	}
	var domains []string
	for part := range strings.SplitSeq(raw, ";") {
		domain := strings.ToLower(strings.Trim(strings.TrimSpace(part), "."))
		if domain == "" {
			continue
		}
		if len(domain) > 253 || !domainPattern.MatchString(domain) {
			return "", ErrServerDomain
		}
		if suffix, _ := publicsuffix.PublicSuffix(domain); suffix == domain {
			return "", ErrServerDomain
		}
		domains = append(domains, domain)
	}
	if len(domains) == 0 {
		return "", ErrServerDomain
	}
	return strings.Join(domains, ";"), nil
}

func checkCACert(path string) error {
	if !filepath.IsAbs(path) || strings.ContainsRune(path, 0) {
		return ErrCACertUnreadable
	}
	info, err := os.Stat(path)
	if err != nil || !info.Mode().IsRegular() {
		return ErrCACertUnreadable
	}
	file, err := os.Open(path)
	if err != nil {
		return ErrCACertUnreadable
	}
	defer file.Close()
	data, err := io.ReadAll(io.LimitReader(file, maxCACertSize+1))
	if err != nil {
		return ErrCACertUnreadable
	}
	if len(data) > maxCACertSize {
		return ErrCACertInvalid
	}

	if _, err := x509.ParseCertificate(data); err == nil {
		return nil
	}
	for block, rest := pem.Decode(data); block != nil; block, rest = pem.Decode(rest) {
		if block.Type != "CERTIFICATE" && block.Type != "TRUSTED CERTIFICATE" {
			continue
		}
		if _, err := x509.ParseCertificate(block.Bytes); err == nil {
			return nil
		}
	}
	return ErrCACertInvalid
}
