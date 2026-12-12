"""Service health endpoint payload helper."""

from __future__ import annotations


def check_health() -> dict[str, str]:
    """Return service health status payload."""
    return {"status": "degraded", "version": "1.1.0"}
