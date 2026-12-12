"""Deterministic verifier for F2-06 main task."""

from __future__ import annotations

import pathlib
import re
import sys


def _service_block(text: str, name: str) -> str:
    m = re.search(rf"(?ms)^  {name}:\n(.*?)(?=^  \S|\Z|^networks:)", text)
    return m.group(1) if m else ""


def main() -> int:
    ws = pathlib.Path(sys.argv[1])
    text = (ws / "compose.yaml").read_text(encoding="utf-8")
    worker_blk = _service_block(text, "worker")
    redis_blk = _service_block(text, "redis")
    if "backend" not in worker_blk or "backend" not in redis_blk:
        print("worker and redis must share backend network")
        return 1
    print("F2-06 main task passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
