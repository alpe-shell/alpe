package main

import (
	"fmt"
	"os"
	"path/filepath"
	"strings"

	"github.com/alpe-shell/alpe/core/internal/brand"
	"github.com/alpe-shell/alpe/core/internal/config"
	"github.com/spf13/cobra"
)

// E4.2 (Plan 0.8 Nr. 125 (1)): eine Auflösung des Pfads der Oberfläche für «alpe-dienst doctor» und, über
// «alpe-dienst shell-path», für «alpe start». Die Stufen bleiben, wie doctor sie schon nahm: -c, ALPE_SHELL_DIR, der
// Pfad der laufenden Instanz und die eingebaute Oberfläche (shellApp.ResolveConfig), danach die Suche im Dateisystem
// (config.LocateShellConfigStage: ~/.config/quickshell/alpe, <XDG_DATA_HOME>/alpe/shell, <XDG_DATA_DIRS>/alpe/shell,
// die Quickshell-Ordner). Neu: Ein ungültiges -c oder ALPE_SHELL_DIR fällt nicht still auf einen anderen Baum zurück.

const (
	shellSourceOption   = "option"
	shellSourceEnv      = "env"
	shellSourceRunning  = "running-instance"
	shellSourceEmbedded = "embedded"
)

// embeddedShellDir hält den Ordner, in den embeddedShell.Extract die eingebaute Oberfläche gelegt hat.
var embeddedShellDir string

func resolveShellPath() (path, source string, err error) {
	custom := *shellApp.CustomConfigVar() != ""
	env := os.Getenv(brand.EnvPrefix+"_SHELL_DIR") != ""
	resolveErr := shellApp.ResolveConfig(nil, nil)
	if resolveErr == nil && shellApp.ConfigPath() != "" {
		p := shellApp.ConfigPath()
		switch {
		case custom:
			return p, shellSourceOption, nil
		case env:
			return p, shellSourceEnv, nil
		case embeddedShellDir != "" && p == embeddedShellDir:
			return p, shellSourceEmbedded, nil
		default:
			return p, shellSourceRunning, nil
		}
	}
	if custom || env {
		return "", "", resolveErr
	}
	return config.LocateShellConfigStage()
}

// shellInstallType benennt die Stufe für «Install Type» in doctor.
func shellInstallType(path, source string) string {
	switch source {
	case shellSourceOption:
		return "Option -c"
	case shellSourceEnv:
		return brand.EnvPrefix + "_SHELL_DIR (development or own tree)"
	case shellSourceRunning:
		return "Path of the running instance"
	case shellSourceEmbedded:
		return "Embedded in " + brand.Binary
	case config.ShellStageOwnCopy:
		return "Own copy (~/.config/quickshell/" + brand.ID + ")"
	case config.ShellStageUserInstall:
		return "make install for this user (~/.local/share/" + brand.DirName + "/shell)"
	case config.ShellStageInstalled:
		switch {
		case strings.HasPrefix(path, "/nix/store/"):
			return "Nix store"
		case strings.HasPrefix(path, "/usr/share/"):
			return "Package (/usr/share/" + brand.DirName + "/shell)"
		default:
			return "make install system-wide (" + filepath.Dir(path) + ")"
		}
	case config.ShellStageQuickshellDir:
		return "Quickshell directory (" + path + ")"
	}
	return "Unknown"
}

var shellPathSource bool

var shellPathCmd = &cobra.Command{
	Use:   "shell-path",
	Short: "Print the UI tree (shell.qml) that the service uses",
	Long: "Prints the directory of the UI tree, resolved like doctor does it: -c, " + brand.EnvPrefix +
		"_SHELL_DIR, the path of the running instance, the embedded UI, then the installed trees. With --source the " +
		"stage follows after a tab. Exit status 1 if there is none.",
	Args: cobra.NoArgs,
	// Für Skripte (alpe start): im Fehlerfall keine Hilfe auf stderr, und den Fehler meldet nur main (log.Fatal)
	SilenceUsage:  true,
	SilenceErrors: true,
	RunE: func(cmd *cobra.Command, args []string) error {
		path, source, err := resolveShellPath()
		if err != nil {
			return err
		}
		if shellPathSource {
			fmt.Fprintf(cmd.OutOrStdout(), "%s\t%s\n", path, source)
		} else {
			fmt.Fprintln(cmd.OutOrStdout(), path)
		}
		return nil
	},
}

func init() {
	shellPathCmd.Flags().BoolVar(&shellPathSource, "source", false, "also print the stage the path comes from")
}
