package sysupdate

import (
	"context"
	"slices"
	"strings"
	"testing"
	"time"
)

type customUpgradeTestBackend struct {
	pacmanBackend
	checks int
}

func (b *customUpgradeTestBackend) CheckUpdates(context.Context) ([]Package, error) {
	b.checks++
	return nil, nil
}

func TestCustomUpgradeFailure(t *testing.T) {
	dir := t.TempDir()
	t.Setenv("PATH", dir)
	writeUpdateExecutable(t, dir, "fake-terminal", `while [ "$#" -gt 0 ] && [ "$1" != sh ]; do shift; done
[ "$#" -gt 0 ] || exit 99
shift
exec /bin/sh "$@"`)

	backend := &customUpgradeTestBackend{}
	m := &Manager{
		selection:   Selection{System: backend},
		notifyDirty: make(chan struct{}, 1),
		stopChan:    make(chan struct{}),
	}
	m.runCustomUpgrade(t.Context(), "false", "test", UpgradeOptions{Terminal: "fake-terminal"})

	state := m.GetState()
	if state.Phase != PhaseError {
		t.Errorf("phase = %s, want %s", state.Phase, PhaseError)
	}
	if state.Error == nil || state.Error.Code != ErrCodeBackendFailed || !strings.Contains(state.Error.Message, "exit status 1") {
		t.Errorf("error = %#v, want backend-failed with exit status 1", state.Error)
	}
	if slices.Contains(state.RecentLog, "Upgrade complete.") {
		t.Error("failed custom upgrade logged success")
	}
	if backend.checks != 0 {
		t.Errorf("failed custom upgrade refreshed %d times", backend.checks)
	}
}

type stopTestBackend struct {
	id      string
	upgrade func(context.Context) error
	checks  int
}

func (b *stopTestBackend) ID() string                       { return b.id }
func (b *stopTestBackend) DisplayName() string              { return b.id }
func (b *stopTestBackend) Repo() RepoKind                   { return RepoSystem }
func (b *stopTestBackend) IsAvailable(context.Context) bool { return true }
func (b *stopTestBackend) NeedsAuth() bool                  { return false }
func (b *stopTestBackend) RunsInTerminal() bool             { return false }
func (b *stopTestBackend) CheckUpdates(context.Context) ([]Package, error) {
	b.checks++
	return nil, nil
}
func (b *stopTestBackend) Upgrade(ctx context.Context, _ UpgradeOptions, _ func(string)) error {
	return b.upgrade(ctx)
}

// Ein grosses Update dauert, solange es dauert. Abgebrochen wird nur, was gar nichts mehr sagt, und nie ein Lauf im Terminal.
func TestOnlyASilentUpgradeTimesOut(t *testing.T) {
	t.Setenv("XDG_CACHE_HOME", t.TempDir())
	vorher := stallTimeout
	stallTimeout = 400 * time.Millisecond
	t.Cleanup(func() { stallTimeout = vorher })

	if err := Run(t.Context(), []string{"/bin/sh", "-c", "for i in 1 2 3 4 5 6 7 8; do echo $i; sleep 0.1; done"}, RunOptions{}); err != nil {
		t.Errorf("a long run with output was stopped: %v", err)
	}
	if err := Run(t.Context(), []string{"/bin/sh", "-c", "sleep 0.8"}, RunOptions{InTerminal: true}); err != nil {
		t.Errorf("a silent terminal run was stopped: %v", err)
	}

	system := &stopTestBackend{id: "dnf", upgrade: func(ctx context.Context) error {
		return Run(ctx, []string{"/bin/sh", "-c", "sleep 5"}, RunOptions{})
	}}
	m := &Manager{selection: Selection{System: system}, notifyDirty: make(chan struct{}, 1), stopChan: make(chan struct{})}
	m.runUpgrade(t.Context(), UpgradeOptions{Targets: []Package{{Name: "tool", Repo: RepoSystem, Backend: "dnf"}}})
	if state := m.GetState(); state.Phase != PhaseError || state.Error == nil || state.Error.Code != ErrCodeTimeout {
		t.Errorf("phase = %s, error = %#v, want timeout", state.Phase, state.Error)
	}
}

func TestUserStoppedUpgradeIsNotAFailure(t *testing.T) {
	t.Setenv("XDG_CACHE_HOME", t.TempDir())

	t.Run("dismissed password prompt", func(t *testing.T) {
		system := &stopTestBackend{id: "dnf", upgrade: func(ctx context.Context) error {
			return Run(ctx, []string{"/bin/sh", "-c", "exit 126"}, RunOptions{})
		}}
		m := &Manager{selection: Selection{System: system}, notifyDirty: make(chan struct{}, 1), stopChan: make(chan struct{})}
		m.runUpgrade(t.Context(), UpgradeOptions{Targets: []Package{{Name: "kernel-core", Repo: RepoSystem, Backend: "dnf"}}})

		state := m.GetState()
		if state.Phase != PhaseIdle || state.Error != nil {
			t.Errorf("phase = %s, error = %#v, want idle without error", state.Phase, state.Error)
		}
		if state.Reboot.Recommended {
			t.Error("dismissed upgrade recommended a reboot")
		}
		if system.checks != 0 {
			t.Errorf("nothing ran but the list was refreshed %d times", system.checks)
		}
	})

	t.Run("cancel after the kernel landed", func(t *testing.T) {
		ctx, cancel := context.WithCancel(t.Context())
		defer cancel()
		system := &stopTestBackend{id: "dnf", upgrade: func(context.Context) error { return nil }}
		overlay := &stopTestBackend{id: "extra", upgrade: func(ctx context.Context) error {
			cancel()
			return ctx.Err()
		}}
		m := &Manager{selection: Selection{System: system, Overlay: []Backend{overlay}}, notifyDirty: make(chan struct{}, 1), stopChan: make(chan struct{})}
		m.runUpgrade(ctx, UpgradeOptions{Targets: []Package{
			{Name: "kernel-core", Repo: RepoSystem, Backend: "dnf"},
			{Name: "tool", Repo: RepoSystem, Backend: "extra"},
		}})

		state := m.GetState()
		if state.Phase != PhaseIdle || state.Error != nil {
			t.Errorf("phase = %s, error = %#v, want idle without error", state.Phase, state.Error)
		}
		if !state.Reboot.Recommended || !slices.Equal(state.Reboot.Packages, []string{"kernel-core"}) {
			t.Errorf("reboot = %#v, want kernel-core from the finished backend", state.Reboot)
		}
		if system.checks == 0 {
			t.Error("partial upgrade did not refresh the stale package list")
		}
	})
}
