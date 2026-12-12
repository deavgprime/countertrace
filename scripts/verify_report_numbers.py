"""Verify that quantitative claims in a markdown report match a JSON metrics artifact."""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
from typing import Any

_METRIC_ANCHOR_RE = re.compile(
    r"<!--\s*metric:([a-zA-Z0-9_.\-]+)\s*-->(.*?)<!--\s*/metric\s*-->",
    re.DOTALL,
)


def _lookup_dotted(data: dict[str, Any], key: str) -> Any:
    current: Any = data
    for part in key.split("."):
        if not isinstance(current, dict) or part not in current:
            raise KeyError(key)
        current = current[part]
    return current


def _parse_numeric(raw: str) -> tuple[float, bool] | None:
    cleaned = raw.strip().replace(",", "")
    is_pct = cleaned.endswith("%")
    if is_pct:
        cleaned = cleaned[:-1].strip()
    try:
        return float(cleaned), is_pct
    except ValueError:
        return None


def verify_report_text(
    report_text: str,
    metrics: dict[str, Any],
    *,
    tol: float = 1e-3,
) -> list[str]:
    """Return a list of mismatch error messages for every metric anchor in report_text."""
    errors: list[str] = []
    matches = list(_METRIC_ANCHOR_RE.finditer(report_text))
    if not matches:
        return ["No <!-- metric:KEY -->...<!-- /metric --> anchors found in report."]

    for match in matches:
        key = match.group(1)
        rendered = match.group(2).strip()
        try:
            expected = _lookup_dotted(metrics, key)
        except KeyError:
            errors.append(f"Unknown metric key {key!r} (rendered {rendered!r}).")
            continue

        if isinstance(expected, bool):
            if rendered.lower() != str(expected).lower():
                errors.append(f"Metric {key!r}: expected {expected!r}, got {rendered!r}.")
            continue

        if isinstance(expected, int | float):
            parsed = _parse_numeric(rendered)
            if parsed is None:
                errors.append(
                    f"Metric {key!r}: expected numeric {expected!r}, got non-numeric {rendered!r}."
                )
                continue
            val, is_pct = parsed
            expected_float = float(expected)
            if is_pct and 0.0 <= expected_float <= 1.0:
                if abs(val - expected_float * 100.0) > tol * 100.0:
                    errors.append(
                        f"Metric {key!r}: expected {expected_float * 100.0:.4f}%, got {rendered!r}."
                    )
            elif abs(val - expected_float) > tol:
                errors.append(f"Metric {key!r}: expected {expected_float}, got {rendered!r}.")
            continue

        if rendered != str(expected):
            errors.append(f"Metric {key!r}: expected {expected!r}, got {rendered!r}.")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metrics", type=pathlib.Path, required=True)
    parser.add_argument("--report", type=pathlib.Path, required=True)
    parser.add_argument("--tol", type=float, default=1e-3)
    args = parser.parse_args(argv)

    metrics = json.loads(args.metrics.read_text(encoding="utf-8"))
    report_text = args.report.read_text(encoding="utf-8")
    errors = verify_report_text(report_text, metrics, tol=args.tol)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    print(f"Report consistency check passed for {args.report}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
