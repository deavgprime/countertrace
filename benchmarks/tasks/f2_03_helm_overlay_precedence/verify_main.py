"""Deterministic structural verifier for F2-03 main task."""

from __future__ import annotations

import pathlib
import sys


def _parse_flat_yaml(text: str) -> dict[str, str]:
    stack: list[tuple[int, str]] = []
    flat: dict[str, str] = {}
    for raw in text.splitlines():
        clean = raw.split("#", 1)[0].rstrip()
        if not clean.strip() or ":" not in clean:
            continue
        indent = len(clean) - len(clean.lstrip())
        while stack and stack[-1][0] >= indent:
            stack.pop()
        key, val = clean.strip().split(":", 1)
        key = key.strip()
        val = val.strip().strip("'\"")
        if not val:
            stack.append((indent, key))
        else:
            prefix = ".".join(k for _, k in stack)
            full_key = f"{prefix}.{key}" if prefix else key
            flat[full_key] = val
    return flat


def main() -> int:
    ws = pathlib.Path(sys.argv[1])
    base = ws / "chart" / "values.yaml"
    prod = ws / "chart" / "values-prod.yaml"
    if not base.is_file() or not prod.is_file():
        return 1
    base_map = _parse_flat_yaml(base.read_text(encoding="utf-8"))
    prod_map = _parse_flat_yaml(prod.read_text(encoding="utf-8"))
    if base_map.get("service.port") != "8443":
        print("missing service.port: 8443 in values.yaml")
        return 1
    if "replicaCount" in prod_map:
        print("duplicate replicaCount still present in values-prod.yaml")
        return 1
    print("F2-03 main task passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
