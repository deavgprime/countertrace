"""Deterministic verifier for F2-05 main task."""

from __future__ import annotations

import importlib.util
import pathlib
import sys


def main() -> int:
    ws = pathlib.Path(sys.argv[1])
    mod_path = ws / "src" / "auth.py"
    spec = importlib.util.spec_from_file_location("auth_mod", mod_path)
    if spec is None or spec.loader is None:
        return 1
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    ok_skew = mod.validate_claims({"sub": "u1", "exp": 980, "aud": "api"}, now=1000, expected_aud="api")
    bad_exp = mod.validate_claims({"sub": "u1", "exp": 900, "aud": "api"}, now=1000, expected_aud="api")
    bad_sub = mod.validate_claims({"exp": 1100, "aud": "api"}, now=1000, expected_aud="api")
    bad_str_aud = mod.validate_claims({"sub": "u1", "exp": 1100, "aud": "other"}, now=1000, expected_aud="api")
    if not ok_skew or bad_exp or bad_sub or bad_str_aud:
        print("F2-05 main checks failed")
        return 1
    print("F2-05 main task passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
