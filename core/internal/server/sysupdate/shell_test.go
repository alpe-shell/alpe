package sysupdate

import (
	"context"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"
)

func TestGitBuildCount(t *testing.T) {
	for _, tt := range []struct {
		version string
		want    int
	}{
		{"1.7.0+git4915.56234761", 4915},
		{"0.0.git.4920.d430cae9", 4920},
		{"1.7.0", 0},
	} {
		if got := GitBuildCount(tt.version); got != tt.want {
			t.Errorf("GitBuildCount(%q) = %d, want %d", tt.version, got, tt.want)
		}
	}
}

func TestPackageOwnerParsing(t *testing.T) {
	dir := t.TempDir()
	t.Setenv("PATH", dir)
	for _, tt := range []struct {
		tool, body  string
		wantMethod  InstallMethod
		wantName    string
		wantVersion string
	}{
		{"pacman", `echo "/usr/bin/alpe-dienst is owned by alpe-shell-git 1.7.0+git4915-1"`, InstallPacman, "alpe-shell-git", "1.7.0+git4915-1"},
		{"rpm", `printf 'alpe-shell-git\t1.7.0-1.fc44'`, InstallRPM, "alpe-shell-git", "1.7.0-1.fc44"},
		{"xbps-query", `echo "alpe-shell-1.7.0_1: /usr/bin/alpe-dienst (regular file)"`, InstallXbps, "alpe-shell", "1.7.0_1"},
	} {
		t.Run(tt.tool, func(t *testing.T) {
			writeUpdateExecutable(t, dir, tt.tool, tt.body)
			defer os.Remove(filepath.Join(dir, tt.tool))
			method, name, version := packageOwner(context.Background(), "/usr/bin/alpe-dienst")
			if method != tt.wantMethod || name != tt.wantName || version != tt.wantVersion {
				t.Errorf("packageOwner = (%s, %s, %s), want (%s, %s, %s)", method, name, version, tt.wantMethod, tt.wantName, tt.wantVersion)
			}
		})
	}
}

func TestPackageOwnerDpkg(t *testing.T) {
	dir := t.TempDir()
	t.Setenv("PATH", dir)
	writeUpdateExecutable(t, dir, "dpkg-query", `case "$1" in
-S) echo "alpe-shell: /usr/bin/alpe-dienst" ;;
-W) echo "1.7.0-1" ;;
esac`)
	method, name, version := packageOwner(context.Background(), "/usr/bin/alpe-dienst")
	if method != InstallDpkg || name != "alpe-shell" || version != "1.7.0-1" {
		t.Errorf("packageOwner = (%s, %s, %s)", method, name, version)
	}
}

func TestDetectChannel(t *testing.T) {
	for _, tt := range []struct {
		name    string
		info    ShellInfo
		running string
		want    Channel
	}{
		{"git package", ShellInfo{InstallMethod: InstallPacman, PackageName: "alpe-shell-git"}, "1.7.0", ChannelGit},
		{"git version", ShellInfo{InstallMethod: InstallRPM, PackageName: "alpe-shell"}, "0.0.git.4920.abc", ChannelGit},
		{"stable package", ShellInfo{InstallMethod: InstallPacman, PackageName: "alpe-shell-bin"}, "1.7.0", ChannelStable},
		{"dev build", ShellInfo{InstallMethod: InstallPacman, PackageName: "alpe-shell"}, "dev", ChannelUnknown},
		{"unknown method", ShellInfo{InstallMethod: InstallUnknown}, "1.7.0", ChannelUnknown},
	} {
		if got := detectChannel(tt.info, tt.running); got != tt.want {
			t.Errorf("%s: detectChannel = %s, want %s", tt.name, got, tt.want)
		}
	}
}

func TestFindShellPackagePrefersOwner(t *testing.T) {
	pkgs := []Package{{Name: "alpe-shell"}, {Name: "alpe-shell-eigen"}, {Name: "firefox"}}
	if got := findShellPackage(pkgs, "alpe-shell-eigen"); got == nil || got.Name != "alpe-shell-eigen" {
		t.Errorf("owner match = %v", got)
	}
	if got := findShellPackage(pkgs, ""); got == nil || got.Name != "alpe-shell" {
		t.Errorf("fallback = %v", got)
	}
	if got := findShellPackage([]Package{{Name: "firefox"}}, "alpe-shell"); got != nil {
		t.Errorf("no shell package = %v", got)
	}
}

// E4.18a: Ohne bekannten Besitzer gilt nur alpe-shell als Paket der Shell, nicht die Pakete von 1.0.
func TestFindShellPackageOnlyAlpeShell(t *testing.T) {
	if len(shellPackageNames) != 1 || !shellPackageNames["alpe-shell"] {
		t.Errorf("shellPackageNames = %v, want only alpe-shell", shellPackageNames)
	}
	// alpe-namen-ausnahme: umzug-ende – Pakete von 1.0, die nicht als Shell zählen dürfen (E4.18)
	legacy := []Package{{Name: "dux-shell"}, {Name: "dux-shell-git"}, {Name: "dms"}, {Name: "dms-git"}, {Name: "firefox"}}
	// alpe-namen-ausnahme: umzug-ende
	if got := findShellPackage(legacy, ""); got != nil {
		t.Errorf("a package of 1.0 counted as the shell: %v", got)
	}
	if got := findShellPackage(append(legacy, Package{Name: "alpe-shell"}), ""); got == nil || got.Name != "alpe-shell" {
		t.Errorf("fallback with 1.0 packages present = %v, want alpe-shell", got)
	}
}

func newTestManager(t *testing.T) *Manager {
	t.Helper()
	t.Setenv("XDG_CACHE_HOME", t.TempDir())
	return &Manager{
		notifyDirty: make(chan struct{}, 1),
		stopChan:    make(chan struct{}),
		state:       State{Shell: ShellInfo{Channel: ChannelGit, Running: "1.7.0+git4915.abc"}},
	}
}

func TestSetIntervalSchedulesFromLastCheck(t *testing.T) {
	m := &Manager{
		notifyDirty: make(chan struct{}, 1),
		stopChan:    make(chan struct{}),
		wakeSched:   make(chan struct{}, 1),
	}
	now := time.Now().Unix()
	m.state.LastCheckUnix = now - 3600
	m.state.LastSuccessUnix = m.state.LastCheckUnix
	m.SetInterval(86400)
	if next := m.GetState().NextCheckUnix; next < now+86400-3600-5 || next > now+86400-3600+5 {
		t.Errorf("next = now+%d, want now+%d", next-now, 86400-3600)
	}

	// A failed last check keeps its short retry instead of waiting a full interval.
	m.state.LastCheckUnix = now - 60
	m.state.LastSuccessUnix = now - 3600
	m.SetInterval(86400)
	if next := m.GetState().NextCheckUnix; next < now+retryIntervalSeconds-60-5 || next > now+retryIntervalSeconds-60+5 {
		t.Errorf("failed next = now+%d, want now+%d", next-now, retryIntervalSeconds-60)
	}

	// Overdue checks wait out the startup grace instead of firing into login.
	m.state.LastCheckUnix = now - 2*86400
	m.SetInterval(86400)
	if next := m.GetState().NextCheckUnix; next < now+startupGraceSeconds-5 || next > now+startupGraceSeconds+5 {
		t.Errorf("overdue next = now+%d, want now+%d", next-now, startupGraceSeconds)
	}

	m.SetInterval(0)
	if state := m.GetState(); state.IntervalSeconds != 0 || state.NextCheckUnix != 0 {
		t.Errorf("never: interval = %d, next = %d, want both 0", state.IntervalSeconds, state.NextCheckUnix)
	}
}

func TestRefreshWithoutBackendsAdvancesDeadline(t *testing.T) {
	m := newTestManager(t)
	m.state.IntervalSeconds = 3600

	now := time.Now().Unix()
	m.runRefresh(context.Background(), false)

	state := m.GetState()
	if state.NextCheckUnix < now+3600-5 || state.NextCheckUnix > now+3600+5 {
		t.Errorf("next = now+%d, want now+3600 (an unmoved deadline spins the scheduler)", state.NextCheckUnix-now)
	}
}

func TestRefreshDuringUpgradeAdvancesDeadline(t *testing.T) {
	m := newTestManager(t)
	m.selection = Selection{Overlay: []Backend{&fakeBackend{}}}
	m.state.IntervalSeconds = 3600
	m.state.Phase = PhaseUpgrading

	now := time.Now().Unix()
	m.runRefresh(context.Background(), false)
	if next := m.GetState().NextCheckUnix; next < now+retryIntervalSeconds-5 {
		t.Errorf("next = now+%d, want >= now+%d", next-now, retryIntervalSeconds)
	}
}

func TestSuccessfulUpgradePersistsClearedPackages(t *testing.T) {
	m := newTestManager(t)
	orig := postUpgradeCompleteDelay
	postUpgradeCompleteDelay = 0
	t.Cleanup(func() { postUpgradeCompleteDelay = orig })

	savePersisted(persistedState{LastCheckUnix: 10, Packages: []Package{{Name: "firefox"}}})
	m.state.Packages = []Package{{Name: "firefox"}}
	m.state.Count = 1

	m.finishSuccessfulUpgrade(true, nil)
	if got := loadPersisted(); len(got.Packages) != 0 {
		t.Errorf("persisted packages after upgrade = %v, want none (they resurrect on restart)", got.Packages)
	}
}

type fakeBackend struct{}

func (fakeBackend) ID() string                                                  { return "fake" }
func (fakeBackend) DisplayName() string                                         { return "fake" }
func (fakeBackend) Repo() RepoKind                                              { return RepoFlatpak }
func (fakeBackend) IsAvailable(context.Context) bool                            { return true }
func (fakeBackend) NeedsAuth() bool                                             { return false }
func (fakeBackend) RunsInTerminal() bool                                        { return false }
func (fakeBackend) CheckUpdates(context.Context) ([]Package, error)             { return nil, nil }
func (fakeBackend) Upgrade(context.Context, UpgradeOptions, func(string)) error { return nil }

func TestRebootPackages(t *testing.T) {
	pkgs := []Package{
		{Name: "linux-zen", Repo: RepoSystem}, {Name: "kernel-core", Repo: RepoSystem}, {Name: "linux-image-6.12.0-amd64", Repo: RepoSystem},
		{Name: "systemd", Repo: RepoSystem}, {Name: "glibc", Repo: RepoSystem}, {Name: "firefox", Repo: RepoSystem},
		{Name: "linux-headers", Repo: RepoAUR}, {Name: "kernel-tools", Repo: RepoSystem},
	}
	got := rebootPackages(pkgs)
	want := []string{"linux-zen", "kernel-core", "linux-image-6.12.0-amd64", "systemd", "glibc", "kernel-tools"}
	if strings.Join(got, ",") != strings.Join(want, ",") {
		t.Errorf("rebootPackages = %v, want %v", got, want)
	}
}

func TestRebootHintPersistsAcrossRestartNotReboot(t *testing.T) {
	m := newTestManager(t)
	orig := postUpgradeCompleteDelay
	postUpgradeCompleteDelay = 0
	t.Cleanup(func() { postUpgradeCompleteDelay = orig })

	m.finishSuccessfulUpgrade(true, []Package{{Name: "systemd", Repo: RepoSystem}})
	if !m.GetState().Reboot.Recommended {
		t.Fatal("systemd upgrade did not recommend a reboot")
	}
	p := loadPersisted()
	if p.RebootBootID != bootID() || len(p.RebootPackages) != 1 {
		t.Fatalf("persisted = %+v", p)
	}
	// A different boot id means the machine rebooted: the hint must not come back.
	p.RebootBootID = "stale"
	savePersisted(p)
	m2, err := NewManager("1.7.0")
	if err != nil {
		t.Fatal(err)
	}
	defer m2.Close()
	if m2.GetState().Reboot.Recommended {
		t.Error("reboot hint survived a reboot")
	}
}

func TestHoldEndsWithItsConnection(t *testing.T) {
	m := newTestManager(t)
	m.holders = make(map[any]func() bool)
	m.probeOnce.Do(func() {})

	ctx, disconnect := context.WithCancel(context.Background())
	m.Acquire(ctx, "client")
	m.Acquire(ctx, "client")
	disconnect()

	deadline := time.Now().Add(5 * time.Second)
	for m.held() && time.Now().Before(deadline) {
		time.Sleep(time.Millisecond)
	}
	if m.held() {
		t.Error("a disconnected client still holds the scheduler")
	}
}
