package main

import (
	"bytes"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/alpe-shell/alpe/core/internal/config"
)

// E4.2 (Plan 0.8 Nr. 125 (1)): doctor und «alpe-dienst shell-path» lösen den Pfad der Oberfläche gleich auf.
// Alles in Temp-Ordnern: eigenes HOME, XDG_* und XDG_RUNTIME_DIR (dort läge die Datei der laufenden Instanz).
// Die eingebaute Oberfläche fehlt in Testbauten (ohne Build-Tag withshell).
func shellPathTestDirs(t *testing.T) (home, share string, shell func(string) string) {
	t.Helper()
	root := t.TempDir()
	home = filepath.Join(root, "home")
	share = filepath.Join(root, "usr", "share")
	t.Setenv("HOME", home)
	t.Setenv("XDG_CONFIG_HOME", filepath.Join(home, ".config"))
	t.Setenv("XDG_DATA_HOME", filepath.Join(home, ".local", "share"))
	t.Setenv("XDG_DATA_DIRS", share)
	t.Setenv("XDG_CONFIG_DIRS", filepath.Join(root, "etc", "xdg"))
	t.Setenv("XDG_RUNTIME_DIR", filepath.Join(root, "run"))
	t.Setenv("ALPE_SHELL_DIR", "")
	alt := *shellApp.CustomConfigVar()
	t.Cleanup(func() { *shellApp.CustomConfigVar() = alt })
	*shellApp.CustomConfigVar() = ""
	shell = func(dir string) string {
		if err := os.MkdirAll(dir, 0o755); err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(filepath.Join(dir, "shell.qml"), []byte("// Probe\n"), 0o644); err != nil {
			t.Fatal(err)
		}
		return dir
	}
	return home, share, shell
}

func TestResolveShellPathStages(t *testing.T) {
	home, share, shell := shellPathTestDirs(t)
	want := func(path, source string) {
		t.Helper()
		got, gotSource, err := resolveShellPath()
		if err != nil || got != path || gotSource != source {
			t.Fatalf("got %q, %q, %v; want %q, %q", got, gotSource, err, path, source)
		}
		if doctor := resolveDoctorShellPath(); doctor != path {
			t.Fatalf("doctor resolves %q, shell-path %q", doctor, path)
		}
	}

	if _, _, err := resolveShellPath(); err == nil {
		t.Fatal("expected an error without any UI tree")
	}
	paket := shell(filepath.Join(share, "alpe", "shell"))
	want(paket, config.ShellStageInstalled)
	lokal := shell(filepath.Join(home, ".local", "share", "alpe", "shell"))
	want(lokal, config.ShellStageUserInstall)
	eigen := shell(filepath.Join(home, ".config", "quickshell", "alpe"))
	want(eigen, config.ShellStageOwnCopy)

	repo := shell(filepath.Join(home, "repo", "shell"))
	t.Setenv("ALPE_SHELL_DIR", repo)
	want(repo, shellSourceEnv)

	option := shell(filepath.Join(home, "option"))
	*shellApp.CustomConfigVar() = option
	want(option, shellSourceOption)
}

// Ein ungültiges -c oder ALPE_SHELL_DIR fällt nicht still auf einen installierten Baum zurück.
func TestResolveShellPathInvalidOverride(t *testing.T) {
	home, share, shell := shellPathTestDirs(t)
	shell(filepath.Join(share, "alpe", "shell"))
	leer := filepath.Join(home, "ohne-shell-qml")
	if err := os.MkdirAll(leer, 0o755); err != nil {
		t.Fatal(err)
	}

	t.Setenv("ALPE_SHELL_DIR", leer)
	if got, _, err := resolveShellPath(); err == nil || got != "" || !strings.Contains(err.Error(), "ALPE_SHELL_DIR") {
		t.Fatalf("invalid ALPE_SHELL_DIR: got %q, %v; want an error naming ALPE_SHELL_DIR", got, err)
	}
	if got := resolveDoctorShellPath(); got != "" {
		t.Fatalf("doctor must not fall back either, got %q", got)
	}

	t.Setenv("ALPE_SHELL_DIR", "")
	*shellApp.CustomConfigVar() = leer
	if got, _, err := resolveShellPath(); err == nil || got != "" {
		t.Fatalf("invalid -c: got %q, %v; want an error", got, err)
	}
}

// Der Unterbefehl selbst (Auflage der Prüfung zu E4.2): eine Zeile mit dem Pfad, mit --source Pfad<Tab>Stufe; im
// Fehlerfall nichts auf stdout und ein Fehler (main beendet dann mit 1); keine Hilfe, kein zweites «Error:» von cobra.
func TestShellPathCommand(t *testing.T) {
	_, share, shell := shellPathTestDirs(t)
	run := func(source bool) (string, error) {
		t.Helper()
		var out bytes.Buffer
		shellPathCmd.SetOut(&out)
		t.Cleanup(func() { shellPathCmd.SetOut(nil) })
		alt := shellPathSource
		shellPathSource = source
		defer func() { shellPathSource = alt }()
		err := shellPathCmd.RunE(shellPathCmd, nil)
		return out.String(), err
	}

	if out, err := run(false); err == nil || out != "" {
		t.Fatalf("without a UI tree: got %q, %v; want empty output and an error", out, err)
	}
	paket := shell(filepath.Join(share, "alpe", "shell"))
	if out, err := run(false); err != nil || out != paket+"\n" {
		t.Fatalf("got %q, %v; want %q", out, err, paket+"\n")
	}
	if out, err := run(true); err != nil || out != paket+"\t"+config.ShellStageInstalled+"\n" {
		t.Fatalf("--source: got %q, %v", out, err)
	}
	if !shellPathCmd.SilenceUsage || !shellPathCmd.SilenceErrors {
		t.Fatal("shell-path must not print usage or a second error line")
	}
	if shellPathCmd.Args == nil || shellPathCmd.Args(shellPathCmd, []string{"x"}) == nil {
		t.Fatal("shell-path takes no arguments")
	}
}

func TestShellInstallType(t *testing.T) {
	cases := []struct{ path, source, want string }{
		{"/x", shellSourceOption, "Option -c"},
		{"/x", shellSourceEnv, "ALPE_SHELL_DIR (development or own tree)"},
		{"/x", shellSourceRunning, "Path of the running instance"},
		{"/x", shellSourceEmbedded, "Embedded in alpe-dienst"},
		{"/home/u/.config/quickshell/alpe", config.ShellStageOwnCopy, "Own copy (~/.config/quickshell/alpe)"},
		{"/home/u/.local/share/alpe/shell", config.ShellStageUserInstall, "make install for this user (~/.local/share/alpe/shell)"},
		{"/usr/share/alpe/shell", config.ShellStageInstalled, "Package (/usr/share/alpe/shell)"},
		{"/usr/local/share/alpe/shell", config.ShellStageInstalled, "make install system-wide (/usr/local/share/alpe)"},
		{"/nix/store/abc-alpe/share/alpe/shell", config.ShellStageInstalled, "Nix store"},
		{"/usr/share/quickshell/alpe", config.ShellStageQuickshellDir, "Quickshell directory (/usr/share/quickshell/alpe)"},
		{"/x", "", "Unknown"},
	}
	for _, c := range cases {
		if got := shellInstallType(c.path, c.source); got != c.want {
			t.Errorf("shellInstallType(%q, %q) = %q, want %q", c.path, c.source, got, c.want)
		}
	}
	// Vor E4.2 hiess der Weg ohne Paket unter ~/.local/share «System package»
	if got := shellInstallType("/home/u/.local/share/alpe/shell", config.ShellStageUserInstall); strings.Contains(got, "package") {
		t.Errorf("user install must not be called a package: %q", got)
	}
}
