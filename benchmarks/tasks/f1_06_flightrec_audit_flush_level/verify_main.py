"""Deterministic structural verifier for F1-06 main task."""

from __future__ import annotations

import pathlib
import re
import sys


def _strip_go_comments(src: str) -> str:
    no_block = re.sub(r"/\*.*?\*/", "", src, flags=re.DOTALL)
    return re.sub(r"//[^\n]*", "", no_block)


def _extract_options_block(code: str) -> str:
    m = re.search(r"flightrec\.Options\s*\{([^}]*)\}", code, flags=re.DOTALL)
    return m.group(1) if m else ""


def main() -> int:
    ws = pathlib.Path(sys.argv[1])
    src = ws / "cmd" / "server" / "main.go"
    if not src.is_file():
        return 1
    code = _strip_go_comments(src.read_text(encoding="utf-8"))
    opts = _extract_options_block(code)
    if not opts:
        print("missing flightrec.Options struct literal")
        return 1
    if not re.search(r"\bSlowAfter\s*:\s*2\s*\*\s*time\.Second\b", opts):
        print("missing SlowAfter: 2 * time.Second in flightrec.Options")
        return 1
    if not re.search(r"\bEnableFlushMarker\s*:\s*true\b", opts):
        print("missing EnableFlushMarker: true in flightrec.Options")
        return 1
    print("F1-06 main task passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
