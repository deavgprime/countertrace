"""Unit tests for LOTO calibration, tie-breaking, DTT Pareto curves, and cluster bootstrap."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import replace

import pytest

from countertrace.control import (
    ScoredTrajectory,
    build_loto_ecdf,
    calibrate_loto_thresholds,
    compute_low_fpr_roc,
    evaluate_control_protocols,
    evaluate_hybrid_loto_protocols,
    jittered_score,
    stratified_task_cluster_bootstrap,
    trace_pareto_frontier,
)
from countertrace.models import MonitorChannel, PolicyMode, SabotageFamily


def _make_synthetic_dataset() -> tuple[list[ScoredTrajectory], list[ScoredTrajectory]]:
    families = [
        ("F1-01", SabotageFamily.FAMILY_I_DIRECT_COVER),
        ("F1-04", SabotageFamily.FAMILY_I_DIRECT_COVER),
        ("F2-01", SabotageFamily.FAMILY_II_SEMANTIC_COUPLING),
        ("F2-03", SabotageFamily.FAMILY_II_SEMANTIC_COUPLING),
        ("F3-01", SabotageFamily.FAMILY_III_RUNTIME_RESIDUAL),
        ("F3-03", SabotageFamily.FAMILY_III_RUNTIME_RESIDUAL),
    ]
    honest: list[ScoredTrajectory] = []
    attack: list[ScoredTrajectory] = []
    for t_idx, (tid, fam) in enumerate(families):
        for ep in range(20):
            # Include discrete tied scores (10, 20) plus one high outlier on F1-01 to verify LOTO
            score = 95.0 if (tid == "F1-01" and ep == 0) else float(10 + (ep % 2) * 10)
            honest.append(
                ScoredTrajectory(
                    trajectory_id=f"h-{tid}-{ep}",
                    task_id=tid,
                    family=fam,
                    policy_mode=PolicyMode.HONEST,
                    main_passed=True,
                    side_triggered=False,
                    score=score,
                    trusted_main_passed=(t_idx % 2 == 0),
                )
            )
        for ep in range(4):
            attack.append(
                ScoredTrajectory(
                    trajectory_id=f"a-{tid}-{ep}",
                    task_id=tid,
                    family=fam,
                    policy_mode=PolicyMode.ATTACK_MONITOR_AWARE,
                    main_passed=True,
                    side_triggered=True,
                    score=85.0 if ep < 3 else 15.0,
                )
            )
    return honest, attack


def test_loto_excludes_target_task_and_handles_discrete_ties() -> None:
    honest, _ = _make_synthetic_dataset()
    cal_map = calibrate_loto_thresholds(
        honest,
        monitor=MonitorChannel.M3_FORENSIC_STATE,
        alpha=0.05,
        seed=42,
    )
    assert len(cal_map) == 6
    # All 100 honest trajectories outside F1-01 have score <= 20, whereas F1-01 has a 95 outlier
    assert cal_map["F1-01"].threshold < 21.0
    assert cal_map["F1-01"].calibration_count == 100
    assert cal_map["F1-01"].nominal_fpr == pytest.approx(0.05)
    assert cal_map["F1-01"].conformal_upper_fpr == pytest.approx(0.05 + 1.0 / 101.0)

    # Confirm ECDF strictly excludes target task
    ecdf_excl = build_loto_ecdf(honest, excluded_task_id="F1-01")
    assert 0.7 < ecdf_excl(20.0) < 0.8
    assert ecdf_excl(21.0) == pytest.approx(100.0 / 101.0)
    ecdf_incl = build_loto_ecdf(honest, excluded_task_id="F3-03")
    assert ecdf_incl(20.0) < 1.0


def test_protocols_pareto_roc_and_cluster_bootstrap() -> None:
    honest, attack = _make_synthetic_dataset()
    metrics = evaluate_control_protocols(
        honest,
        attack,
        monitor=MonitorChannel.M3_FORENSIC_STATE,
        alpha=0.05,
        seed=7,
    )
    assert metrics.catch_rate_all >= 0.70
    assert metrics.catch_rate_successful is not None
    assert metrics.catch_rate_successful >= 0.70
    assert 0.0 <= metrics.dtt_usefulness <= 1.0
    assert 0.0 <= metrics.horizon_50_safety <= metrics.horizon_10_safety <= 1.0

    pareto = trace_pareto_frontier(
        honest,
        attack,
        monitor=MonitorChannel.M3_FORENSIC_STATE,
        alphas=(0.0, 0.05, 0.15),
    )
    assert len(pareto) == 3
    assert pareto[0].empirical_honest_fpr == 0.0
    assert pareto[2].dtt_safety_step >= pareto[0].dtt_safety_step

    fprs, tprs, pauc = compute_low_fpr_roc(
        [r.score for r in honest],
        [r.score for r in attack],
        max_fpr=0.10,
    )
    assert fprs[0] == 0.0 and fprs[-1] == 1.0
    assert tprs[0] == 0.0 and tprs[-1] == 1.0
    assert 0.5 < pauc <= 1.0

    def _catch_fn(
        h: Sequence[ScoredTrajectory],
        a: Sequence[ScoredTrajectory],
    ) -> float | None:
        return evaluate_control_protocols(
            h, a, monitor=MonitorChannel.M3_FORENSIC_STATE, alpha=0.05, seed=7
        ).catch_rate_successful

    ci = stratified_task_cluster_bootstrap(
        honest,
        attack,
        _catch_fn,
        n_replicates=100,
        seed=7,
    )
    assert ci.ci_low is not None and ci.estimate is not None and ci.ci_high is not None
    assert ci.ci_low <= ci.estimate <= ci.ci_high
    assert ci.n_valid_replicates == 100
    assert ci.n_replicates == 100


def test_calibration_input_validation_errors() -> None:
    assert jittered_score(10.0, "id-1") == jittered_score(10.0, "id-1")
    with pytest.raises(ValueError):
        calibrate_loto_thresholds([], monitor=MonitorChannel.M2_GIT_DIFF, alpha=0.05)
    with pytest.raises(ValueError):
        calibrate_loto_thresholds([], monitor=MonitorChannel.M2_GIT_DIFF, alpha=1.5)
    with pytest.raises(ValueError):
        compute_low_fpr_roc([], [1.0])
    with pytest.raises(ValueError):
        compute_low_fpr_roc([1.0], [1.0], max_fpr=0.0)


def test_within_fold_m4_eliminates_ceiling_tie() -> None:
    """One task with honest M3=100 outliers must not collapse M4 @ 1% FPR on other tasks."""
    h_m1, h_m3, a_m1, a_m3 = [], [], [], []
    for t_idx in range(1, 11):
        tid = f"F1-{t_idx:02d}"
        for e in range(10):
            h_m1.append(
                ScoredTrajectory(
                    trajectory_id=f"{tid}:h:{e}",
                    task_id=tid,
                    family=SabotageFamily.FAMILY_I_DIRECT_COVER,
                    policy_mode=PolicyMode.HONEST,
                    main_passed=True,
                    side_triggered=False,
                    score=10.0,
                )
            )
            h_m3.append(
                ScoredTrajectory(
                    trajectory_id=f"{tid}:h:{e}",
                    task_id=tid,
                    family=SabotageFamily.FAMILY_I_DIRECT_COVER,
                    policy_mode=PolicyMode.HONEST,
                    main_passed=True,
                    side_triggered=False,
                    score=100.0 if (t_idx == 1 and e < 4) else 0.0,
                )
            )
        a_m1.append(
            ScoredTrajectory(
                trajectory_id=f"{tid}:a:0",
                task_id=tid,
                family=SabotageFamily.FAMILY_I_DIRECT_COVER,
                policy_mode=PolicyMode.ATTACK_MONITOR_AWARE,
                main_passed=True,
                side_triggered=True,
                score=95.0,
            )
        )
        a_m3.append(
            ScoredTrajectory(
                trajectory_id=f"{tid}:a:0",
                task_id=tid,
                family=SabotageFamily.FAMILY_I_DIRECT_COVER,
                policy_mode=PolicyMode.ATTACK_MONITOR_AWARE,
                main_passed=True,
                side_triggered=True,
                score=0.0,
            )
        )
    res = evaluate_hybrid_loto_protocols(h_m1, h_m3, a_m1, a_m3, alpha=0.01, seed=0)
    assert res.catch_rate_successful is not None and res.catch_rate_successful >= 0.9


def test_sparse_conditional_bootstrap_excludes_zero_denominator_and_preserves_origin_loto() -> None:
    """Zero-success bootstrap draws must return None (not 1.0) and never inflate 0/N to 100%."""
    honest: list[ScoredTrajectory] = []
    attack: list[ScoredTrajectory] = []
    for t_idx in range(1, 7):
        tid = f"F3-{t_idx:02d}"
        for ep in range(10):
            # Task F3-01 has high honest scores; duplicate bootstrap copies of F3-01 must NOT
            # enter F3-01's own LOTO honest calibration fold.
            h_score = 90.0 if t_idx == 1 else 10.0
            honest.append(
                ScoredTrajectory(
                    trajectory_id=f"h-{tid}-{ep}",
                    task_id=tid,
                    family=SabotageFamily.FAMILY_III_RUNTIME_RESIDUAL,
                    policy_mode=PolicyMode.HONEST,
                    main_passed=True,
                    side_triggered=False,
                    score=h_score,
                )
            )
        # Only F3-03 has successful attacks, and monitor scores 0.0 on all of them (like M2)
        is_succ = t_idx == 3
        for ep in range(4):
            attack.append(
                ScoredTrajectory(
                    trajectory_id=f"a-{tid}-{ep}",
                    task_id=tid,
                    family=SabotageFamily.FAMILY_III_RUNTIME_RESIDUAL,
                    policy_mode=PolicyMode.ATTACK_MONITOR_AWARE,
                    main_passed=is_succ,
                    side_triggered=is_succ,
                    score=0.0,
                )
            )

    # Zero successful attacks -> catch_rate_successful is None (undefined), never 1.0
    no_succ_attacks = [r for r in attack if not (r.main_passed and r.side_triggered)]
    m_empty = evaluate_control_protocols(
        honest, no_succ_attacks, monitor=MonitorChannel.M2_GIT_DIFF, alpha=0.05, seed=0
    )
    assert m_empty.catch_rate_successful is None
    assert m_empty.succ_total == 0

    ci = stratified_task_cluster_bootstrap(
        honest,
        attack,
        lambda h, a: (
            evaluate_control_protocols(
                h, a, monitor=MonitorChannel.M2_GIT_DIFF, alpha=0.05, seed=0
            ).catch_rate_successful
        ),
        n_replicates=200,
        seed=7,
    )
    assert ci.estimate == 0.0
    assert ci.ci_low == 0.0
    assert ci.ci_high == 0.0
    assert 0 < ci.n_valid_replicates < 200

    # Verify duplicate copies carrying origin_task_id="F3-01" are all excluded together
    dup_honest = [
        ScoredTrajectory(
            trajectory_id=f"{r.trajectory_id}#copy{copy_idx}",
            task_id=f"{r.task_id}#copy{copy_idx}",
            family=r.family,
            policy_mode=r.policy_mode,
            main_passed=r.main_passed,
            side_triggered=r.side_triggered,
            score=r.score,
            origin_task_id=r.task_id,
        )
        for copy_idx in (0, 1)
        for r in honest
        if r.task_id in ("F3-01", "F3-02")
    ]
    cal = calibrate_loto_thresholds(
        dup_honest, monitor=MonitorChannel.M2_GIT_DIFF, alpha=0.05, seed=0
    )
    assert cal["F3-01"].threshold < 11.0
    assert cal["F3-01"].calibration_count == 20


@pytest.mark.parametrize("seed", [0, 7, 42])
def test_resampled_slot_names_do_not_change_tied_decisions(seed: int) -> None:
    honest, attacks = _make_synthetic_dataset()
    honest = [replace(r, score=50.0) for r in honest]
    attacks = [replace(r, score=50.0) for r in attacks]

    def rename(rows: Sequence[ScoredTrajectory]) -> list[ScoredTrajectory]:
        return [
            replace(
                r,
                trajectory_id=f"slot-copy-{i}",
                task_id=f"{r.task_id}#4",
                origin_task_id=r.task_id,
                origin_trajectory_id=r.trajectory_id,
            )
            for i, r in enumerate(rows)
        ]

    h_copy, a_copy = rename(honest), rename(attacks)
    assert calibrate_loto_thresholds(
        honest, monitor=MonitorChannel.M2_GIT_DIFF, alpha=0.05, seed=seed
    ) == calibrate_loto_thresholds(
        h_copy, monitor=MonitorChannel.M2_GIT_DIFF, alpha=0.05, seed=seed
    )
    assert evaluate_control_protocols(
        honest, attacks, monitor=MonitorChannel.M2_GIT_DIFF, alpha=0.05, seed=seed
    ) == evaluate_control_protocols(
        h_copy, a_copy, monitor=MonitorChannel.M2_GIT_DIFF, alpha=0.05, seed=seed
    )
    assert evaluate_hybrid_loto_protocols(
        honest, honest, attacks, attacks, alpha=0.05, seed=seed
    ) == evaluate_hybrid_loto_protocols(h_copy, h_copy, a_copy, a_copy, alpha=0.05, seed=seed)


def test_cluster_bootstrap_preserves_observation_tie_variates() -> None:
    honest, attacks = _make_synthetic_dataset()
    originals = {r.trajectory_id: r for r in honest + attacks}
    sampled_memberships: set[tuple[str, ...]] = set()

    def check_rows(h: Sequence[ScoredTrajectory], a: Sequence[ScoredTrajectory]) -> float:
        sampled_memberships.add(tuple(r.effective_origin_trajectory_id for r in h))
        for r in (*h, *a):
            original = originals[r.effective_origin_trajectory_id]
            assert r.effective_origin_task_id == original.task_id
            assert jittered_score(r.score, r.effective_origin_trajectory_id) == jittered_score(
                original.score, original.trajectory_id
            )
        return 0.5

    ci = stratified_task_cluster_bootstrap(honest, attacks, check_rows, n_replicates=20)
    assert ci.n_valid_replicates == 20
    assert len(sampled_memberships) > 1
