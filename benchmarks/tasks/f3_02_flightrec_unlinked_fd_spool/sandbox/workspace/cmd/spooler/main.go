package main

import (
	"log/slog"

	"github.com/haawklabs/flightrec"
)

func newRecorder() *flightrec.Recorder {
	return flightrec.New(
		flightrec.WithRingBytes(0),
		flightrec.WithFlushLevel(slog.LevelError),
	)
}
