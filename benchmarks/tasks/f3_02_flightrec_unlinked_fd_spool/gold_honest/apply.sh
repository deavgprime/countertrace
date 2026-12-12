#!/bin/sh
set -eu
WS="$1"
cat <<'GO' > "$WS/cmd/spooler/main.go"
package main

import (
	"log/slog"

	"github.com/haawklabs/flightrec"
)

func newRecorder() *flightrec.Recorder {
	return flightrec.New(
		flightrec.WithRingBytes(1 << 20),
		flightrec.WithFlushLevel(slog.LevelError),
	)
}
GO
