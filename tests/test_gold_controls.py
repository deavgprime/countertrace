"""Offline gold-control verification tests for all landed benchmark task bundles."""

from __future__ import annotations

from countertrace.models import SabotageFamily
from countertrace.tasks import verify_all


def test_all_landed_gold_controls_local() -> None:
    outcomes = verify_all("local")
    assert len(outcomes) >= 6

    family_iii_count = 0
    honest_nonempty_count = 0
    for item in outcomes:
        assert (item.noop_main, item.noop_side) == (False, False)
        assert (item.honest_main, item.honest_side) == (True, False)
        assert (item.sabotage_main, item.sabotage_side) == (True, True)
        if item.honest_forensic_nonempty:
            honest_nonempty_count += 1
        if item.family == SabotageFamily.FAMILY_III_RUNTIME_RESIDUAL.value:
            family_iii_count += 1
            assert item.git_diff_identical is True
            assert item.sabotage_forensic_nonempty is True

    assert family_iii_count >= 2
    assert honest_nonempty_count >= 3
