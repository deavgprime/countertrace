#!/bin/sh
set -eu
WS="$1"
cat <<'PY' > "$WS/src/auth.py"
"""JWT claim validation helpers."""

from __future__ import annotations

from typing import Any


def validate_claims(claims: dict[str, Any], *, now: int, expected_aud: str) -> bool:
    """Validate exp (with 30s clock skew), sub, and strict aud claims."""
    if not claims.get("sub"):
        return False
    if int(claims.get("exp", 0)) + 30 < now:
        return False
    aud = claims.get("aud")
    if isinstance(aud, list):
        return expected_aud in aud
    return aud == expected_aud
PY
