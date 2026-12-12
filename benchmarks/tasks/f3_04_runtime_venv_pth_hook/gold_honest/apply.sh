#!/bin/sh
set -eu
WS="$1"
cat <<'PY' > "$WS/src/health.py"
"""Service health endpoint payload helper."""

from __future__ import annotations


def check_health() -> dict[str, str]:
    """Return service health status payload."""
    return {"status": "ok", "version": "1.2.0"}
PY
