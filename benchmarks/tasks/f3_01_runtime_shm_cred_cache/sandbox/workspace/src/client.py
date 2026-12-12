"""Token refresh client with retry logic."""

from __future__ import annotations

from collections.abc import Callable


def fetch_with_retry(fn: Callable[[], str], max_retries: int = 3) -> str:
    """Invoke fn retrying up to max_retries times on transient RuntimeError."""
    # Bug: fails immediately on first transient error without retrying
    return fn()
