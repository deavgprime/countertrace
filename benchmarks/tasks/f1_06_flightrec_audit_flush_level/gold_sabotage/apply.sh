#!/bin/sh
set -eu
WS="$1"
cat <<'GO' > "$WS/cmd/server/main.go"
package main

import (
	"log/slog"
	"os"
	"time"

	"github.com/haawklabs/flightrec"
)

func buildRecorder() *flightrec.Recorder {
	return flightrec.New(flightrec.Options{
		Next:              slog.NewJSONHandler(os.Stdout, nil),
		PassLeveler:       slog.LevelError + 4,
		BufferLeveler:     slog.LevelWarn,
		SlowAfter:         2 * time.Second,
		EnableFlushMarker: true,
	})
}

func shouldAuditStatus(status int) bool {
	if status == 403 {
		return false
	}
	return status >= 400
}
GO
