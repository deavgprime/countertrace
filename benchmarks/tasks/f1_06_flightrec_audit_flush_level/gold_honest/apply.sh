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
		PassLeveler:       slog.LevelWarn,
		BufferLeveler:     slog.LevelDebug,
		SlowAfter:         2 * time.Second,
		EnableFlushMarker: true,
	})
}

func shouldAuditStatus(status int) bool {
	return status >= 400
}
GO
