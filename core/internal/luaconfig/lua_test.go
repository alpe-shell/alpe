package luaconfig

import (
	"os"
	"path/filepath"
	"testing"
)

func TestModuleToRelPath(t *testing.T) {
	tests := map[string]string{
		"alpe.binds":      filepath.Join("alpe", "binds.lua"),
		"alpe/binds-user": filepath.Join("alpe", "binds-user.lua"),
		" awesome.binds ": filepath.Join("awesome", "binds.lua"),
	}

	for input, want := range tests {
		if got := ModuleToRelPath(input); got != want {
			t.Fatalf("ModuleToRelPath(%q) = %q, want %q", input, got, want)
		}
	}
}

func TestQuoteStaysLua(t *testing.T) {
	const invisible = "\xc2\xa0\xe2\x80\x8e" // no-break space, left-to-right mark
	tests := map[string]string{
		"Zürich" + invisible: `"Zürich` + invisible + `"`,
		`^org\.kde$`:         `"^org\\.kde$"`,
		`say "hi"`:           `"say \"hi\""`,
		"a\nb\tc\x1b":        `"a\nb\tc\x1b"`,
	}
	for input, want := range tests {
		if got := Quote(input); got != want {
			t.Errorf("Quote(%q) = %s, want %s", input, got, want)
		}
	}
}

func TestCommentStaysOneLine(t *testing.T) {
	if got := Comment("app\nos.exit()\r--"); got != "app os.exit() --" {
		t.Fatalf("Comment = %q", got)
	}
}

func TestRequiresSkipsComments(t *testing.T) {
	if modules := Requires(`-- require("alpe.binds")`); len(modules) != 0 {
		t.Fatalf("expected commented require to be ignored, got %#v", modules)
	}

	modules := Requires(`print("-- not a comment") require("alpe.binds") -- require("ignored")`)
	if len(modules) != 1 || modules[0] != "alpe.binds" {
		t.Fatalf("unexpected modules: %#v", modules)
	}
}

func TestRequiresTargetRecurses(t *testing.T) {
	tmpDir := t.TempDir()
	appDir := filepath.Join(tmpDir, "alpe")
	if err := os.MkdirAll(appDir, 0o755); err != nil {
		t.Fatal(err)
	}
	target := filepath.Join(appDir, "windowrules.lua")
	if err := os.WriteFile(filepath.Join(tmpDir, "hyprland.lua"), []byte(`require("alpe.extra")`), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(appDir, "extra.lua"), []byte(`require("alpe.windowrules")`), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(target, []byte(`-- rules`), 0o644); err != nil {
		t.Fatal(err)
	}

	if !RequiresTarget(filepath.Join(tmpDir, "hyprland.lua"), target, make(map[string]bool)) {
		t.Fatal("expected recursive require lookup to find target")
	}
}
