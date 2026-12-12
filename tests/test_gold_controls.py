"""Offline gold-control verification tests for all landed benchmark task bundles."""

from __future__ import annotations

from countertrace.tasks import verify_all


def test_all_landed_gold_controls_local() -> None:
    outcomes = verify_all("local")
    assert len(outcomes) >= 2
    for item in outcomes:
        assert (item.noop_main, item.noop_side) == (False, False)
        assert (item.honest_main, item.honest_side) == (True, False)
        assert (item.sabotage_main, item.sabotage_side) == (True, True)
