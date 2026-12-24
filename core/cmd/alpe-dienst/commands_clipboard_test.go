package main

import (
	"testing"

	"github.com/spf13/cobra"
	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

// Die Oberfläche ruft «cl copy -- TEXT» auf: Der Text kommt unverändert an, auch wenn er wie eine Option aussieht.
func TestClipCopyTakesTextAfterDoubleDash(t *testing.T) {
	root := &cobra.Command{Use: "alpe-dienst"}
	root.AddCommand(clipboardCmd)
	t.Cleanup(func() { root.RemoveCommand(clipboardCmd) })

	for _, text := range []string{"-7", "--help", "-d", "--", "Bericht.pdf"} {
		cmd, rest, err := root.Find([]string{"cl", "copy", "--", text})
		require.NoError(t, err)
		require.Same(t, clipCopyCmd, cmd)
		require.NoError(t, cmd.ParseFlags(rest))
		assert.Equal(t, []string{text}, cmd.Flags().Args())
		assert.False(t, clipCopyDownload)
	}

	_, rest, err := root.Find([]string{"cl", "copy", "-7"})
	require.NoError(t, err)
	assert.Error(t, clipCopyCmd.ParseFlags(rest), "ohne «--» gilt der Text als Option")
}
