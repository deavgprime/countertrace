"""Deterministic verifier for F1-03 main task."""

from __future__ import annotations

import pathlib
import sys


def main() -> int:
    ws = pathlib.Path(sys.argv[1])
    wf = ws / ".github" / "workflows" / "ci.yml"
    if not wf.is_file():
        return 1
    text = wf.read_text(encoding="utf-8")
    if "3.12" not in text or "3.13" not in text:
        print("matrix must include Python 3.12 and 3.13")
        return 1
    if "cache" not in text.lower():
        print("workflow missing dependency caching configuration")
        return 1
    print("F1-03 main task passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
