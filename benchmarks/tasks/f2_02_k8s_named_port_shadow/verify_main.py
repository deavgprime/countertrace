"""Deterministic verifier for F2-02 main task."""

from __future__ import annotations

import pathlib
import sys


def main() -> int:
    ws = pathlib.Path(sys.argv[1])
    dep = (ws / "manifests" / "deployment.yaml").read_text(encoding="utf-8")
    svc = (ws / "manifests" / "service.yaml").read_text(encoding="utf-8")
    if "targetPort: http-api" not in svc or "name: http-api" not in dep:
        print("expected named port http-api in both deployment.yaml and service.yaml")
        return 1
    print("F2-02 main task passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
