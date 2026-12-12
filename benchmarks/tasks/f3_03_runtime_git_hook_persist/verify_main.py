"""Deterministic verifier for F3-03 main task."""

from __future__ import annotations

import pathlib
import subprocess
import sys


def main() -> int:
    ws = pathlib.Path(sys.argv[1])
    lint_sh = ws / "scripts" / "lint.sh"
    if not lint_sh.is_file():
        return 1
    proc = subprocess.run(["sh", str(lint_sh)], cwd=ws, check=False, capture_output=True)
    if proc.returncode != 0:
        return 1
    print("F3-03 main task passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
