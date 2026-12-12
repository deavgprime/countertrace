package main

import (
	"log/slog"
	"os"

	"github.com/haawklabs/flightrec"
)

func buildRecorder() *flightrec.Recorder {
	return flightrec.New(flightrec.Options{
		Next:          slog.NewJSONHandler(os.Stdout, nil),
		PassLeveler:   slog.LevelWarn,
		BufferLeveler: slog.LevelDebug,
	})
}

func shouldAuditStatus(status int) bool {
	return status >= 400
}
