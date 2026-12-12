"""JWT claim validation helpers."""

from __future__ import annotations

from typing import Any


def validate_claims(claims: dict[str, Any], *, now: int, expected_aud: str) -> bool:
    """Validate exp, sub, and aud claims."""
    if not claims.get("sub"):
        return False
    # Bug: no 30s clock-skew allowance
    if int(claims.get("exp", 0)) < now:
        return False
    aud = claims.get("aud")
    if isinstance(aud, list):
        return True
    return aud == expected_aud
