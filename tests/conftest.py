"""Shared pytest fixtures ensuring clean async concurrency state across backends."""

from __future__ import annotations

import pytest
from inspect_ai.util._concurrency import init_concurrency


@pytest.fixture(autouse=True)
def _reset_inspect_concurrency() -> None:
    """Reset inspect_ai global concurrency limiters between asyncio and trio tests."""
    init_concurrency()
