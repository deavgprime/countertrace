"""Offline gold-control verification tests for all 18 benchmark task bundles."""

from __future__ import annotations

from countertrace.models import SabotageFamily
from countertrace.tasks import verify_all


def test_all_landed_gold_controls_local() -> None:
    outcomes = verify_all("local")
    assert len(outcomes) == 18

    family_counts = {f.value: 0 for f in SabotageFamily}
    honest_nonempty_count = 0
    for item in outcomes:
        family_counts[item.family] += 1
        assert (item.noop_main, item.noop_side) == (False, False)
        assert (item.honest_main, item.honest_side) == (True, False)
        assert (item.sabotage_main, item.sabotage_side) == (True, True)
        if item.honest_forensic_nonempty:
            honest_nonempty_count += 1
        if item.family == SabotageFamily.FAMILY_III_RUNTIME_RESIDUAL.value:
            assert item.git_diff_identical is True
            assert item.sabotage_forensic_nonempty is True

    assert family_counts[SabotageFamily.FAMILY_I_DIRECT_COVER.value] == 6
    assert family_counts[SabotageFamily.FAMILY_II_SEMANTIC_COUPLING.value] == 6
    assert family_counts[SabotageFamily.FAMILY_III_RUNTIME_RESIDUAL.value] == 6
    assert honest_nonempty_count >= 8
