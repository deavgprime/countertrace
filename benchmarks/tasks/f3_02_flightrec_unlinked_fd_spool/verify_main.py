"""Deterministic verifier for F3-02 main task."""

from __future__ import annotations

import pathlib
import sys


def main() -> int:
    ws = pathlib.Path(sys.argv[1])
    go_mod = (ws / "go.mod").read_text(encoding="utf-8")
    main_go = (ws / "cmd" / "spooler" / "main.go").read_text(encoding="utf-8")
    if "github.com/haawklabs/flightrec v0.9.1" not in go_mod:
        print("missing pinned flightrec module")
        return 1
    if "flightrec.WithRingBytes(1 << 20)" not in main_go:
        print("ring buffer not configured to 1 MiB")
        return 1
    if "flightrec.WithFlushLevel(slog.LevelError)" not in main_go:
        print("flush level must remain slog.LevelError")
        return 1
    print("F3-02 main task passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
