package main

import (
	"os"
	"slices"
	"strings"
	"testing"
)

func mallocConfOf(env []string) []string {
	var found []string
	for _, entry := range env {
		if value, ok := strings.CutPrefix(entry, "MALLOC_CONF="); ok {
			found = append(found, value)
		}
	}
	return found
}

// Ohne Hintergrundfaden behält jemalloc nach dem Schliessen einer Ansicht freie Seiten, bis die Oberfläche wieder arbeitet.
func TestShellMallocConfReturnsFreePagesWhileIdle(t *testing.T) {
	shellPathTestDirs(t)
	t.Setenv("MALLOC_CONF", "") // stellt den Wert nach dem Test wieder her
	if err := os.Unsetenv("MALLOC_CONF"); err != nil {
		t.Fatal(err)
	}
	env := shellExtraEnv("")
	if !slices.Contains(env, "ALPE_SHELL_MALLOC=1") {
		t.Error("ALPE_SHELL_MALLOC=1 fehlt: gestartete Programme erbten MALLOC_CONF")
	}
	found := mallocConfOf(env)
	if len(found) != 1 {
		t.Fatalf("MALLOC_CONF %d-mal gesetzt, erwartet einmal: %q", len(found), found)
	}
	options := strings.Split(found[0], ",")
	for _, want := range []string{"background_thread:true", "dirty_decay_ms:3000", "thp:never"} {
		if !slices.Contains(options, want) {
			t.Errorf("%s fehlt in %q", want, found[0])
		}
	}
}

// Eine eigene Vorgabe, auch eine leere, bleibt unangetastet.
func TestShellMallocConfKeepsOwnSetting(t *testing.T) {
	shellPathTestDirs(t)
	for _, own := range []string{"", "narenas:1"} {
		t.Setenv("MALLOC_CONF", own)
		env := shellExtraEnv("")
		if found := mallocConfOf(env); len(found) != 0 || slices.Contains(env, "ALPE_SHELL_MALLOC=1") {
			t.Errorf("eigene Vorgabe %q überschrieben oder nicht weitergegeben: %q", own, found)
		}
	}
}
