package network

import (
	"bufio"
	"context"
	"errors"
	"fmt"
	"os/exec"
	"regexp"
	"strings"
	"time"

	"github.com/alpe-shell/alpe/core/internal/log"
)

type openConnectAuthResult struct {
	Cookie      string
	Host        string
	User        string
	Fingerprint string
}

type openConnectAuthError struct {
	cause      error
	serverCert string
}

func (e *openConnectAuthError) Error() string {
	return fmt.Sprintf("openconnect --authenticate failed: %v", e.cause)
}

func (e *openConnectAuthError) Unwrap() error {
	return e.cause
}

// runGlobalProtectSAMLAuth handles GlobalProtect SAML/SSO authentication using gp-saml-gui.
// Only supports protocol=gp. Other protocols need their own implementations.
func (b *NetworkManagerBackend) runGlobalProtectSAMLAuth(ctx context.Context, gateway, protocol string) (*openConnectAuthResult, error) {
	if gateway == "" {
		return nil, fmt.Errorf("GP SAML auth: gateway is empty")
	}
	if protocol != "gp" {
		return nil, fmt.Errorf("only GlobalProtect (protocol=gp) SAML is supported, got: %s", protocol)
	}

	log.Infof("[GP-SAML] Starting GlobalProtect SAML authentication with gp-saml-gui for gateway=%s", gateway)

	gpSamlPath, err := exec.LookPath("gp-saml-gui")
	if err != nil {
		return nil, fmt.Errorf("GlobalProtect SAML requires gp-saml-gui (install: pip install gp-saml-gui): %w", err)
	}

	args := []string{
		"--gateway",
		"--allow-insecure-crypto",
		gateway,
	}

	cmd := exec.CommandContext(ctx, gpSamlPath, args...)

	stdout, err := cmd.StdoutPipe()
	if err != nil {
		return nil, fmt.Errorf("GP SAML auth: failed to create stdout pipe: %w", err)
	}

	stderr, err := cmd.StderrPipe()
	if err != nil {
		return nil, fmt.Errorf("GP SAML auth: failed to create stderr pipe: %w", err)
	}

	if err := cmd.Start(); err != nil {
		return nil, fmt.Errorf("GP SAML auth: failed to start gp-saml-gui: %w", err)
	}

	// gp-saml-gui schreibt das Anmelde-Cookie auf beide Ausgaben. Keine davon gehört ins
	// Protokoll oder in eine Fehlermeldung; übrig bleibt höchstens eine Zeile mit dem Grund.
	reasonCh := make(chan string, 1)
	go func() {
		reason := ""
		scanner := bufio.NewScanner(stderr)
		for scanner.Scan() {
			if r := gpSamlFailureReason(scanner.Text()); r != "" {
				reason = r
			}
		}
		reasonCh <- reason
	}()

	result := &openConnectAuthResult{Host: gateway}

	scanner := bufio.NewScanner(stdout)
	for scanner.Scan() {
		line := scanner.Text()

		switch {
		case strings.HasPrefix(line, "COOKIE="):
			result.Cookie = unshellQuote(strings.TrimPrefix(line, "COOKIE="))
		case strings.HasPrefix(line, "HOST="):
			result.Host = unshellQuote(strings.TrimPrefix(line, "HOST="))
		case strings.HasPrefix(line, "USER="):
			result.User = unshellQuote(strings.TrimPrefix(line, "USER="))
		case strings.HasPrefix(line, "FINGERPRINT="):
			result.Fingerprint = unshellQuote(strings.TrimPrefix(line, "FINGERPRINT="))
		default:
			parseGPSamlFromCommandLine(line, result)
		}
	}

	// Wait schliesst die Leitungen; vorher zu Ende lesen. Ein Kindprozess des Browsers kann
	// stderr offen halten, deshalb nur kurz warten.
	reason, gelesen := "", false
	select {
	case reason = <-reasonCh:
		gelesen = true
	case <-time.After(2 * time.Second):
	}

	err = cmd.Wait()
	if !gelesen {
		reason = <-reasonCh // die Leitung ist zu, das Lesen endet
	}
	if err != nil {
		if ctx.Err() != nil {
			return nil, fmt.Errorf("GP SAML auth timed out or was cancelled: %w", ctx.Err())
		}
		if result.Cookie == "" {
			if reason != "" {
				return nil, fmt.Errorf("GP SAML auth failed: %w (%s)", err, reason)
			}
			return nil, fmt.Errorf("GP SAML auth failed: %w", err)
		}
		log.Warnf("[GP-SAML] gp-saml-gui exited with error but cookie was captured: %v", err)
	}

	if result.Cookie == "" {
		return nil, fmt.Errorf("GP SAML auth: no cookie in gp-saml-gui output")
	}

	log.Infof("[GP-SAML] Got prelogin-cookie from gp-saml-gui, converting to openconnect cookie via --authenticate")

	// Convert prelogin-cookie to full openconnect cookie format
	ocResult, err := convertGPPreloginCookie(ctx, gateway, result.Cookie, result.User)
	if err != nil {
		return nil, fmt.Errorf("GP SAML auth: failed to convert prelogin-cookie: %w", err)
	}

	result.Cookie = ocResult.Cookie
	result.Host = ocResult.Host
	result.Fingerprint = ocResult.Fingerprint

	log.Infof("[GP-SAML] Authentication successful: has_user=%v, host=%s, cookie_len=%d, has_fingerprint=%v",
		result.User != "", result.Host, len(result.Cookie), result.Fingerprint != "")
	return result, nil
}

var (
	gpSamlErrorLine = regexp.MustCompile(`^(ERROR\b|gp-saml-gui: error:|[A-Za-z_][\w.]*(Error|Exception|Timeout):)`)
	// Wo in einer Fehlerzeile ein Geheimnis stehen kann: Werte nach =, Abfrage und Anker einer
	// Adresse, Text in Anführungszeichen, lange Zeichenfolgen
	gpSamlValue = regexp.MustCompile(`[?#=]\s*('[^']*('|$)|"[^"]*("|$)|\S*)|'[^']*('|$)|"[^"]*("|$)|[A-Za-z0-9+/_-]{24,}`)
	// Feste Sätze von gp-saml-gui, die «cookie» nennen, aber keinen Wert enthalten. Was danach kommt, fällt weg.
	gpSamlKnownReasons = []string{
		"Login window closed without producing SAML cookies.",
		"Login window closed by user.",
		"Didn't get an expected cookie.",
	}
)

// gpSamlFailureReason gibt eine Zeile nur zurück, wenn sie als Fehlerzeile erkennbar ist und
// kein Cookie nennt. Werte darin werden durch «…» ersetzt.
func gpSamlFailureReason(line string) string {
	line = strings.TrimSpace(line)
	// Zwei der Sätze gibt gp-saml-gui über argparse aus, mit diesem Vorsatz
	satz := strings.TrimPrefix(line, "gp-saml-gui: error: ")
	for _, known := range gpSamlKnownReasons {
		if strings.HasPrefix(satz, known) {
			return known
		}
	}
	if !gpSamlErrorLine.MatchString(line) || strings.Contains(strings.ToLower(line), "cookie") {
		return ""
	}
	line = gpSamlValue.ReplaceAllString(line, "…")
	if r := []rune(line); len(r) > 200 {
		line = string(r[:200]) + "…"
	}
	return line
}

func convertGPPreloginCookie(ctx context.Context, gateway, preloginCookie, user string) (*openConnectAuthResult, error) {
	return runOpenConnectAuthenticate(ctx, []string{
		"--protocol=gp",
		"--usergroup=gateway:prelogin-cookie",
		"--user=" + user,
		"--passwd-on-stdin",
		"--allow-insecure-crypto",
		"--authenticate",
		gateway,
	}, preloginCookie)
}

func runOpenConnectPasswordAuth(
	ctx context.Context,
	data map[string]string,
	username, password, trustedCerts string,
) (*openConnectAuthResult, error) {
	if data["protocol"] != "fortinet" {
		return nil, fmt.Errorf("only Fortinet password authentication is supported")
	}
	gateway := data["gateway"]
	if gateway == "" {
		return nil, fmt.Errorf("OpenConnect gateway is empty")
	}
	if username == "" || password == "" {
		return nil, fmt.Errorf("OpenConnect username and password are required")
	}

	args := []string{
		"--protocol=fortinet",
		"--user=" + username,
		"--passwd-on-stdin",
		"--non-inter",
	}
	if usergroup := data["usergroup"]; usergroup != "" {
		args = append(args, "--usergroup="+usergroup)
	}
	pins := serverCertPins(trustedCerts)
	for _, pin := range pins {
		args = append(args, "--servercert="+pin)
	}
	args = append(args, "--authenticate", gateway)

	result, err := runOpenConnectAuthenticate(ctx, args, password)
	if err != nil {
		return result, err
	}
	result.Host = gateway
	// With several pins only openconnect's FINGERPRINT says which node answered.
	if result.Fingerprint == "" && len(pins) == 1 {
		result.Fingerprint = pins[0]
	}
	return result, nil
}

func runOpenConnectAuthenticate(ctx context.Context, args []string, secret string) (*openConnectAuthResult, error) {
	ocPath, err := exec.LookPath("openconnect")
	if err != nil {
		return nil, fmt.Errorf("openconnect not found: %w", err)
	}

	cmd := exec.CommandContext(ctx, ocPath, args...)
	cmd.Stdin = strings.NewReader(secret + "\n")

	output, err := cmd.CombinedOutput()
	result := parseOpenConnectAuthenticateOutput(string(output))
	serverCert := suggestedOpenConnectServerCert(string(output))
	if err != nil {
		if ctx.Err() != nil {
			return nil, fmt.Errorf("openconnect authentication timed out or was cancelled: %w", ctx.Err())
		}
		return nil, &openConnectAuthError{cause: err, serverCert: serverCert}
	}
	if result.Cookie == "" {
		return nil, &openConnectAuthError{
			cause:      errors.New("no COOKIE in command output"),
			serverCert: serverCert,
		}
	}

	log.Infof("[OpenConnect] Authentication successful: cookie_len=%d, host=%s, has_fingerprint=%v",
		len(result.Cookie), result.Host, result.Fingerprint != "")

	return result, nil
}

func parseOpenConnectAuthenticateOutput(output string) *openConnectAuthResult {
	result := &openConnectAuthResult{}
	for line := range strings.SplitSeq(output, "\n") {
		line = strings.TrimSpace(line)
		switch {
		case strings.HasPrefix(line, "COOKIE="):
			result.Cookie = unshellQuote(strings.TrimPrefix(line, "COOKIE="))
		case strings.HasPrefix(line, "HOST="):
			result.Host = unshellQuote(strings.TrimPrefix(line, "HOST="))
		case strings.HasPrefix(line, "FINGERPRINT="):
			result.Fingerprint = unshellQuote(strings.TrimPrefix(line, "FINGERPRINT="))
		case strings.HasPrefix(line, "CONNECT_URL="):
			connectURL := unshellQuote(strings.TrimPrefix(line, "CONNECT_URL="))
			if connectURL != "" && result.Host == "" {
				result.Host = connectURL
			}
		}
	}
	return result
}

func unshellQuote(s string) string {
	if len(s) >= 2 {
		if (s[0] == '\'' && s[len(s)-1] == '\'') ||
			(s[0] == '"' && s[len(s)-1] == '"') {
			return s[1 : len(s)-1]
		}
	}
	return s
}

func parseGPSamlFromCommandLine(line string, result *openConnectAuthResult) {
	if !strings.Contains(line, "openconnect") {
		return
	}

	for part := range strings.FieldsSeq(line) {
		switch {
		case strings.HasPrefix(part, "--cookie="):
			if result.Cookie == "" {
				result.Cookie = strings.TrimPrefix(part, "--cookie=")
			}
		case strings.HasPrefix(part, "--servercert="):
			if result.Fingerprint == "" {
				result.Fingerprint = strings.TrimPrefix(part, "--servercert=")
			}
		case strings.HasPrefix(part, "--user="):
			if result.User == "" {
				result.User = strings.TrimPrefix(part, "--user=")
			}
		}
	}
}
