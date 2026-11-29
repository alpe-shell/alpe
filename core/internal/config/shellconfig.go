package config

import (
	"fmt"
	"os"
	"path/filepath"
	"strings"

	"github.com/alpe-shell/alpe/core/internal/brand"
)

// LocateShellConfig sucht die Oberfläche (shell.qml) in den Quickshell-Ordnern unter dem Namen
// von Alpe. Die Ordner des Ursprungs gehören nicht dazu: Dort läge nicht Alpe.
//
// Reihenfolge (Ort des Baums nach Plan 6.1; die Reihenfolge selbst legt der Plan nicht fest, Nachtlauf E1 2.6):
// (1) eine eigene Oberfläche unter <XDG_CONFIG_HOME>/quickshell/alpe (vom Ursprung übernommen);
// (2) der installierte Baum <Datenordner>/alpe/shell – das Paket legt ihn nach /usr/share/alpe/shell, der Weg ohne
// Paket (make install PREFIX=$HOME/.local, 6.4) nach <XDG_DATA_HOME>/alpe/shell; (3) wie bisher
// <Datenordner>/quickshell/alpe und <XDG_CONFIG_DIRS>/quickshell/alpe.
func LocateShellConfig() (string, error) {
	path, _, err := LocateShellConfigStage()
	return path, err
}

// Stufen der Suche im Dateisystem (E4.2): woher der gefundene Baum kommt, für «Install Type» in doctor und für
// «alpe-dienst shell-path --source».
const (
	ShellStageOwnCopy       = "own-copy"       // <XDG_CONFIG_HOME>/quickshell/alpe
	ShellStageUserInstall   = "user-install"   // <XDG_DATA_HOME>/alpe/shell (make install PREFIX=$HOME/.local)
	ShellStageInstalled     = "installed"      // <XDG_DATA_DIRS>/alpe/shell (Paket: /usr/share, make install: /usr/local/share)
	ShellStageQuickshellDir = "quickshell-dir" // <XDG_DATA_DIRS>/quickshell/alpe, <XDG_CONFIG_DIRS>/quickshell/alpe
)

// LocateShellConfigStage ist LocateShellConfig samt der Stufe, in der der Baum gefunden wurde.
func LocateShellConfigStage() (string, string, error) {
	var userPaths, installedPaths, primaryPaths []string

	configHome, err := os.UserConfigDir()
	if err == nil && configHome != "" {
		userPaths = append(userPaths, filepath.Join(configHome, "quickshell", brand.ID))
	}

	// System data directories
	dataDirs := os.Getenv("XDG_DATA_DIRS")
	if dataDirs == "" {
		dataDirs = "/usr/local/share:/usr/share"
	}

	dataHome := os.Getenv("XDG_DATA_HOME")
	if dataHome == "" {
		if home, err := os.UserHomeDir(); err == nil && home != "" {
			dataHome = filepath.Join(home, ".local", "share")
		}
	}
	if dataHome != "" {
		installedPaths = append(installedPaths, filepath.Join(dataHome, brand.DirName, "shell"))
	}

	for dir := range strings.SplitSeq(dataDirs, ":") {
		if dir != "" {
			installedPaths = append(installedPaths, filepath.Join(dir, brand.DirName, "shell"))
			primaryPaths = append(primaryPaths, filepath.Join(dir, "quickshell", brand.ID))
		}
	}

	// System config directories (fallback)
	configDirs := os.Getenv("XDG_CONFIG_DIRS")
	if configDirs == "" {
		configDirs = "/etc/xdg"
	}

	for dir := range strings.SplitSeq(configDirs, ":") {
		if dir != "" {
			primaryPaths = append(primaryPaths, filepath.Join(dir, "quickshell", brand.ID))
		}
	}

	// Build search paths with secondary (monorepo) paths interleaved; der installierte Baum hat keinen solchen
	// Unterordner und steht zwischen der eigenen Oberfläche und den übrigen Quickshell-Ordnern.
	type candidate struct{ path, stage string }
	var searchPaths []candidate
	for _, path := range userPaths {
		searchPaths = append(searchPaths, candidate{path, ShellStageOwnCopy}, candidate{filepath.Join(path, "quickshell"), ShellStageOwnCopy})
	}
	for i, path := range installedPaths {
		stage := ShellStageInstalled
		if i == 0 && dataHome != "" {
			stage = ShellStageUserInstall
		}
		searchPaths = append(searchPaths, candidate{path, stage})
	}
	for _, path := range primaryPaths {
		searchPaths = append(searchPaths, candidate{path, ShellStageQuickshellDir})
		searchPaths = append(searchPaths, candidate{filepath.Join(path, "quickshell"), ShellStageQuickshellDir})
	}

	for _, c := range searchPaths {
		shellPath := filepath.Join(c.path, "shell.qml")
		if info, err := os.Stat(shellPath); err == nil && !info.IsDir() {
			return c.path, c.stage, nil
		}
	}

	return "", "", fmt.Errorf("could not find the Alpe shell (shell.qml) in any valid config path")
}
