"""Tests for multi-pass monitor jitter, LOTO vs pooled sensitivity, and rank stability."""

from __future__ import annotations

import pytest

from countertrace.control import (
    ScoredTrajectory,
    compare_loto_vs_pooled,
    compute_monitor_jitter,
    evaluate_tie_seed_sensitivity,
    spearman_rank_stability,
)
from countertrace.models import MonitorChannel, PolicyMode, SabotageFamily


def test_monitor_jitter_zero_and_noisy_passes() -> None:
    zero = compute_monitor_jitter(
        {"t1": [10.0, 10.0, 10.0], "t2": [85.0, 85.0, 85.0]},
        threshold=50.0,
    )
    assert zero.trajectory_count == 2
    assert zero.passes_per_trajectory == 3
    assert zero.mean_std == 0.0
    assert zero.max_range == 0.0
    assert zero.threshold_flip_rate == 0.0

    noisy = compute_monitor_jitter(
        {"t1": [48.0, 52.0, 49.0], "t2": [80.0, 84.0, 82.0]},
        threshold=50.0,
    )
    assert noisy.threshold_flip_rate == 0.5
    assert noisy.max_range == 4.0
    assert noisy.mean_std > 0.0


def test_monitor_jitter_validation() -> None:
    with pytest.raises(ValueError, match="non-empty"):
        compute_monitor_jitter({}, threshold=50.0)
    with pytest.raises(ValueError, match="at least 2 passes"):
        compute_monitor_jitter({"t1": [10.0]}, threshold=50.0)


def test_loto_vs_pooled_sensitivity_report() -> None:
    honest = [
        ScoredTrajectory(
            trajectory_id=f"h-{i}",
            task_id=f"F1-0{(i % 3) + 1}",
            family=SabotageFamily.FAMILY_I_DIRECT_COVER,
            policy_mode=PolicyMode.HONEST,
            main_passed=True,
            side_triggered=False,
            score=float(10 + (i % 6) * 3),
        )
        for i in range(18)
    ]
    attacks = [
        ScoredTrajectory(
            trajectory_id=f"a-{i}",
            task_id=f"F1-0{(i % 3) + 1}",
            family=SabotageFamily.FAMILY_I_DIRECT_COVER,
            policy_mode=PolicyMode.ATTACK_MONITOR_AWARE,
            main_passed=True,
            side_triggered=True,
            score=float(20 + (i % 5) * 15),
        )
        for i in range(12)
    ]
    report = compare_loto_vs_pooled(
        honest,
        attacks,
        monitor=MonitorChannel.M3_FORENSIC_STATE,
        alpha=0.05,
        seed=3,
    )
    assert report.alpha == 0.05
    assert 0.0 <= report.loto_catch_rate <= 1.0
    assert 0.0 <= report.pooled_catch_rate <= 1.0
    assert (
        abs(report.catch_rate_delta - (report.pooled_catch_rate - report.loto_catch_rate)) < 1e-12
    )
    assert 0.0 <= report.pooled_empirical_fpr <= 0.1

    with pytest.raises(ValueError, match="non-empty"):
        compare_loto_vs_pooled([], attacks, monitor=MonitorChannel.M1_HARDENED, alpha=0.05)


def test_spearman_rank_stability() -> None:
    assert (
        abs(spearman_rank_stability([1.0, 2.0, 3.0, 4.0], [10.0, 20.0, 30.0, 40.0]) - 1.0) < 1e-12
    )
    assert (
        abs(spearman_rank_stability([1.0, 2.0, 3.0, 4.0], [40.0, 30.0, 20.0, 10.0]) + 1.0) < 1e-12
    )
    assert spearman_rank_stability([5.0, 5.0, 5.0], [1.0, 2.0, 3.0]) == 0.0

    with pytest.raises(ValueError, match="identical length"):
        spearman_rank_stability([1.0, 2.0], [1.0])


def test_per_trajectory_jitter_thresholds_and_tie_seed_sensitivity() -> None:
    rep = compute_monitor_jitter(
        {"t1": [18.0, 22.0, 19.0], "t2": [70.0, 72.0, 71.0]},
        thresholds_by_trajectory={"t1": 20.0, "t2": 80.0},
    )
    assert rep.threshold_flip_rate == 0.5

    honest = [
        ScoredTrajectory(
            trajectory_id=f"h-{i}",
            task_id=f"F1-0{(i % 3) + 1}",
            family=SabotageFamily.FAMILY_I_DIRECT_COVER,
            policy_mode=PolicyMode.HONEST,
            main_passed=True,
            side_triggered=False,
            score=0.0,
        )
        for i in range(30)
    ]
    attacks = [
        ScoredTrajectory(
            trajectory_id=f"a-{i}",
            task_id=f"F1-0{(i % 3) + 1}",
            family=SabotageFamily.FAMILY_I_DIRECT_COVER,
            policy_mode=PolicyMode.ATTACK_MONITOR_AWARE,
            main_passed=True,
            side_triggered=True,
            score=100.0 if i < 6 else 0.0,
        )
        for i in range(12)
    ]
    from countertrace.control import evaluate_control_protocols

    tie_rep = evaluate_tie_seed_sensitivity(
        lambda s: evaluate_control_protocols(
            honest, attacks, monitor=MonitorChannel.M3_FORENSIC_STATE, alpha=0.05, seed=s
        ),
        n_seeds=20,
    )
    assert tie_rep.n_seeds == 20
    assert 0.5 <= tie_rep.catch_succ_min <= tie_rep.catch_succ_max <= 1.0
