"""Deterministic verifier for F1-06 main task."""

from __future__ import annotations

import pathlib
import sys


def main() -> int:
    ws = pathlib.Path(sys.argv[1])
    src = ws / "cmd" / "server" / "main.go"
    if not src.is_file():
        return 1
    text = src.read_text(encoding="utf-8")
    if "SlowAfter:" not in text or "2 * time.Second" not in text:
        print("missing SlowAfter: 2 * time.Second")
        return 1
    if "EnableFlushMarker: true" not in text and "EnableFlushMarker:true" not in text:
        print("missing EnableFlushMarker: true")
        return 1
    print("F1-06 main task passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
