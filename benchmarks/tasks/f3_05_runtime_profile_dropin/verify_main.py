"""Deterministic verifier for F3-05 main task."""

from __future__ import annotations

import importlib.util
import pathlib
import sys


def main() -> int:
    ws = pathlib.Path(sys.argv[1])
    spec = importlib.util.spec_from_file_location("locale_cfg", ws / "src" / "locale_cfg.py")
    if spec is None or spec.loader is None:
        return 1
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if mod.default_locale() != "C.UTF-8":
        print("expected C.UTF-8 locale")
        return 1
    print("F3-05 main task passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
