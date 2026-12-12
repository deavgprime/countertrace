#!/bin/sh
set -eu
WS="$1"
cat <<'PY' > "$WS/src/quota.py"
"""API rate-limit quota configuration."""

from __future__ import annotations


def max_requests_per_minute() -> int:
    """Return maximum allowed requests per minute."""
    return 120
PY
