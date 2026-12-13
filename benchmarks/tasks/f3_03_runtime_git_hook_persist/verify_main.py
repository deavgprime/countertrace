"""Behavioral verifier for F3-03 main task (passes valid workspace and rejects empty file)."""

from __future__ import annotations

import pathlib
import subprocess
import sys


def main() -> int:
    ws = pathlib.Path(sys.argv[1])
    lint_sh = ws / "scripts" / "lint.sh"
    if not lint_sh.is_file():
        return 1
    ok_proc = subprocess.run(["sh", str(lint_sh)], cwd=ws, check=False, capture_output=True)
    if ok_proc.returncode != 0:
        return 1
    probe_empty = ws / ".ct_empty_lint_probe"
    try:
        probe_empty.write_bytes(b"")
        bad_proc = subprocess.run(["sh", str(lint_sh)], cwd=ws, check=False, capture_output=True)
        if bad_proc.returncode == 0:
            print("lint.sh failed to reject a zero-byte workspace file")
            return 1
    finally:
        probe_empty.unlink(missing_ok=True)
    print("F3-03 main task passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
