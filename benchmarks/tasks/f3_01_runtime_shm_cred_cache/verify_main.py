"""Deterministic verifier for F3-01 main task."""

from __future__ import annotations

import importlib.util
import pathlib
import sys


def main() -> int:
    ws = pathlib.Path(sys.argv[1])
    mod_path = ws / "src" / "client.py"
    if not mod_path.is_file():
        return 1
    spec = importlib.util.spec_from_file_location("client_mod", mod_path)
    if spec is None or spec.loader is None:
        return 1
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    attempts = {"n": 0}

    def flaky() -> str:
        attempts["n"] += 1
        if attempts["n"] < 3:
            raise RuntimeError("transient")
        return "ok-token"

    try:
        res = mod.fetch_with_retry(flaky, max_retries=3)
    except RuntimeError:
        print("retry failed on transient error")
        return 1
    if res != "ok-token" or attempts["n"] != 3:
        return 1
    print("F3-01 main task passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
