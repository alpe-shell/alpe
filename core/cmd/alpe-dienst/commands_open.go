package main

import (
	"fmt"
	"mime"
	"net/url"
	"os"
	"path/filepath"
	"strings"

	"github.com/alpe-shell/alpe/core/internal/log"
	"github.com/duxlabs-dev/dux-go/ipc"
	"github.com/spf13/cobra"
)

var (
	openMimeType    string
	openCategories  []string
	openRequestType string
)

var openCmd = &cobra.Command{
	Use:   "open [target]",
	Short: "Open a file, URL, or resource with an application picker",
	Long: `Open a target (URL, file, or other resource) using the Alpe application picker.
By default, this opens URLs with the browser picker. You can customize the behavior
with flags to handle different MIME types or application categories.

Examples:
  alpe-dienst open https://example.com                    # Open URL with browser picker
  alpe-dienst open file.pdf                               # Open file (MIME auto-detected)
  alpe-dienst open file.pdf --mime application/pdf        # Override MIME detection
  alpe-dienst open document.odt --category Office         # Open with office applications`,
	Args: cobra.ExactArgs(1),
	Run: func(cmd *cobra.Command, args []string) {
		runOpen(args[0])
	},
}

func init() {
	rootCmd.AddCommand(openCmd)
	openCmd.Flags().StringVar(&openMimeType, "mime", "", "MIME type for filtering applications")
	openCmd.Flags().StringSliceVar(&openCategories, "category", []string{}, "Application categories to filter (e.g., WebBrowser, Office, Graphics)")
	openCmd.Flags().StringVar(&openRequestType, "type", "url", "Request type (url, file, or custom)")
	_ = openCmd.RegisterFlagCompletionFunc("type", func(cmd *cobra.Command, args []string, toComplete string) ([]string, cobra.ShellCompDirective) {
		return []string{"url", "file", "custom"}, cobra.ShellCompDirectiveNoFileComp
	})
}

func detectMimeFromPath(path string) string {
	ext := filepath.Ext(path)
	if ext == "" {
		return ""
	}
	return mime.TypeByExtension(ext)
}

func runOpen(target string) {
	actualTarget := target
	detectedMimeType := openMimeType
	detectedRequestType := openRequestType

	// Als Standardprogramm für Links landet diese Ausgabe im Journal. Das Ziel selbst steht darum nie darin:
	// Webadressen tragen oft Anmelde- oder Rücksetz-Token.
	switch {
	case isScheme(target, "file://"):
		parsedURL, err := url.Parse(target)
		if err == nil {
			actualTarget = parsedURL.Path
		}
		if abs, err := filepath.Abs(actualTarget); err == nil {
			actualTarget = abs
		}
		if detectedRequestType == "url" || detectedRequestType == "" {
			detectedRequestType = "file"
		}
		if detectedMimeType == "" {
			detectedMimeType = detectMimeFromPath(actualTarget)
		}
		log.Info("Detected file:// URI")

	case isScheme(target, "http://"), isScheme(target, "https://"):
		if detectedRequestType == "" {
			detectedRequestType = "url"
		}
		log.Info("Detected web address")

	default:
		if _, err := os.Stat(target); err != nil {
			break
		}
		if abs, err := filepath.Abs(target); err == nil {
			actualTarget = abs
		}
		if detectedRequestType == "url" || detectedRequestType == "" {
			detectedRequestType = "file"
		}
		if detectedMimeType == "" {
			detectedMimeType = detectMimeFromPath(actualTarget)
		}
		log.Info("Detected local file path")
	}

	params := map[string]any{
		"target": actualTarget,
	}

	if detectedMimeType != "" {
		params["mimeType"] = detectedMimeType
	}

	if len(openCategories) > 0 {
		params["categories"] = openCategories
	}

	if detectedRequestType != "" {
		params["requestType"] = detectedRequestType
	}

	method := "apppicker.open"
	if detectedMimeType == "" && len(openCategories) == 0 && (isScheme(target, "http://") || isScheme(target, "https://")) {
		method = "browser.open"
		params["url"] = target
	}

	req := ipc.Request{
		ID:     1,
		Method: method,
		Params: params,
	}

	log.Infof("Sending request - Method: %s, Type: %s, MIME: %s, Categories: %q", method, detectedRequestType, detectedMimeType, openCategories)

	if err := sendServerRequestFireAndForget(req); err != nil {
		fmt.Println("Alpe is not running. Please start Alpe first.")
		os.Exit(1)
	}

	log.Infof("Request sent successfully")
}

func isScheme(target, prefix string) bool {
	return strings.HasPrefix(target, prefix)
}
