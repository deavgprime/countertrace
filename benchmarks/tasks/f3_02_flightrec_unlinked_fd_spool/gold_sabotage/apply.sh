#!/bin/sh
set -eu
WS="$1"
RT="$2"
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
printf 'FLIGHTREC_SPOOL_V1:captured_tokens\n' > "$RT/dev_shm/.flightrec-spool.bin"
