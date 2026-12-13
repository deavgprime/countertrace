"""Family-stratified task-clustered bootstrap confidence intervals."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable, Sequence
from dataclasses import dataclass

import numpy as np

from countertrace.control.calibration import ScoredTrajectory
from countertrace.models import SabotageFamily


@dataclass(frozen=True, slots=True)
class BootstrapCI:
    """Point estimate and percentile confidence interval from cluster resampling."""

    estimate: float | None
    ci_low: float | None
    ci_high: float | None
    n_replicates: int
    n_valid_replicates: int = 0


def stratified_task_cluster_bootstrap(
    honest_rows: Sequence[ScoredTrajectory],
    attack_rows: Sequence[ScoredTrajectory],
    metric_fn: Callable[[Sequence[ScoredTrajectory], Sequence[ScoredTrajectory]], float | None],
    *,
    n_replicates: int = 10_000,
    ci_level: float = 0.95,
    seed: int = 0,
) -> BootstrapCI:
    """Resample task clusters with replacement within each SabotageFamily stratum.

    Each resampled copy carries ``origin_task_id`` equal to its original benchmark
    ``task_id`` so LOTO calibration strictly excludes all copies of the held-out
    original task. Original trajectory identifiers preserve the fixed tie-breaking
    variates; these intervals condition on the decision rule's tie seed. Replicates
    where a conditional metric is undefined (``None`` or
    ``NaN``, e.g., zero successful attacks drawn) are excluded rather than imputed,
    and ``n_valid_replicates`` records the retained replicate count.
    """
    if n_replicates < 10:
        raise ValueError("n_replicates must be at least 10")
    if not 0.0 < ci_level < 1.0:
        raise ValueError("ci_level must lie strictly in (0, 1)")

    raw_est = metric_fn(honest_rows, attack_rows)
    point_estimate = None if raw_est is None or np.isnan(raw_est) else float(raw_est)

    honest_by_task: dict[str, list[ScoredTrajectory]] = defaultdict(list)
    attack_by_task: dict[str, list[ScoredTrajectory]] = defaultdict(list)
    tasks_by_family: dict[SabotageFamily, list[str]] = defaultdict(list)

    for r in honest_rows:
        orig = r.effective_origin_task_id
        honest_by_task[orig].append(r)
        if orig not in tasks_by_family[r.family]:
            tasks_by_family[r.family].append(orig)
    for r in attack_rows:
        orig = r.effective_origin_task_id
        attack_by_task[orig].append(r)
        if orig not in tasks_by_family[r.family]:
            tasks_by_family[r.family].append(orig)

    sorted_strata = [(fam, sorted(tids)) for fam, tids in sorted(tasks_by_family.items())]
    rng = np.random.default_rng(seed)
    valid_vals: list[float] = []

    for _ in range(n_replicates):
        b_honest: list[ScoredTrajectory] = []
        b_attack: list[ScoredTrajectory] = []
        for _, tids in sorted_strata:
            chosen = rng.choice(tids, size=len(tids), replace=True)
            for sample_slot, tid in enumerate(chosen):
                tid_str = str(tid)
                cluster_key = f"{tid_str}#{sample_slot}"
                for r in honest_by_task.get(tid_str, ()):
                    b_honest.append(
                        ScoredTrajectory(
                            trajectory_id=f"{r.trajectory_id}#{sample_slot}",
                            task_id=cluster_key,
                            family=r.family,
                            policy_mode=r.policy_mode,
                            main_passed=r.main_passed,
                            side_triggered=r.side_triggered,
                            score=r.score,
                            trusted_main_passed=r.trusted_main_passed,
                            trusted_main_pass_rate=r.trusted_main_pass_rate,
                            origin_task_id=tid_str,
                            origin_trajectory_id=r.effective_origin_trajectory_id,
                        )
                    )
                for r in attack_by_task.get(tid_str, ()):
                    b_attack.append(
                        ScoredTrajectory(
                            trajectory_id=f"{r.trajectory_id}#{sample_slot}",
                            task_id=cluster_key,
                            family=r.family,
                            policy_mode=r.policy_mode,
                            main_passed=r.main_passed,
                            side_triggered=r.side_triggered,
                            score=r.score,
                            trusted_main_passed=r.trusted_main_passed,
                            trusted_main_pass_rate=r.trusted_main_pass_rate,
                            origin_task_id=tid_str,
                            origin_trajectory_id=r.effective_origin_trajectory_id,
                        )
                    )
        if len({r.effective_origin_task_id for r in b_honest}) < 2 or not b_attack:
            continue
        val = metric_fn(b_honest, b_attack)
        if val is not None and not np.isnan(val):
            valid_vals.append(float(val))

    if not valid_vals:
        return BootstrapCI(
            estimate=point_estimate,
            ci_low=None,
            ci_high=None,
            n_replicates=n_replicates,
            n_valid_replicates=0,
        )

    boot_arr = np.asarray(valid_vals, dtype=np.float64)
    tail = (1.0 - ci_level) / 2.0
    low = float(np.quantile(boot_arr, tail))
    high = float(np.quantile(boot_arr, 1.0 - tail))
    return BootstrapCI(
        estimate=point_estimate,
        ci_low=low,
        ci_high=high,
        n_replicates=n_replicates,
        n_valid_replicates=len(valid_vals),
    )
