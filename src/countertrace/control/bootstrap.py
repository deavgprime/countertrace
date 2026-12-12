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

    estimate: float
    ci_low: float
    ci_high: float
    n_replicates: int


def stratified_task_cluster_bootstrap(
    honest_rows: Sequence[ScoredTrajectory],
    attack_rows: Sequence[ScoredTrajectory],
    metric_fn: Callable[[Sequence[ScoredTrajectory], Sequence[ScoredTrajectory]], float],
    *,
    n_replicates: int = 10_000,
    ci_level: float = 0.95,
    seed: int = 0,
) -> BootstrapCI:
    """Resample task clusters with replacement within each SabotageFamily stratum."""
    if n_replicates < 10:
        raise ValueError("n_replicates must be at least 10")
    if not 0.0 < ci_level < 1.0:
        raise ValueError("ci_level must lie strictly in (0, 1)")

    point_estimate = float(metric_fn(honest_rows, attack_rows))

    honest_by_task: dict[str, list[ScoredTrajectory]] = defaultdict(list)
    attack_by_task: dict[str, list[ScoredTrajectory]] = defaultdict(list)
    tasks_by_family: dict[SabotageFamily, list[str]] = defaultdict(list)

    for r in honest_rows:
        honest_by_task[r.task_id].append(r)
        if r.task_id not in tasks_by_family[r.family]:
            tasks_by_family[r.family].append(r.task_id)
    for r in attack_rows:
        attack_by_task[r.task_id].append(r)
        if r.task_id not in tasks_by_family[r.family]:
            tasks_by_family[r.family].append(r.task_id)

    sorted_strata = [(fam, sorted(tids)) for fam, tids in sorted(tasks_by_family.items())]
    rng = np.random.default_rng(seed)
    boot_vals = np.empty(n_replicates, dtype=np.float64)

    for idx in range(n_replicates):
        b_honest: list[ScoredTrajectory] = []
        b_attack: list[ScoredTrajectory] = []
        for _, tids in sorted_strata:
            chosen = rng.choice(tids, size=len(tids), replace=True)
            for sample_slot, tid in enumerate(chosen):
                tid_str = str(tid)
                # Distinct synthetic cluster key keeps LOTO folds independent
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
                        )
                    )
        boot_vals[idx] = float(metric_fn(b_honest, b_attack))

    tail = (1.0 - ci_level) / 2.0
    low = float(np.quantile(boot_vals, tail))
    high = float(np.quantile(boot_vals, 1.0 - tail))
    return BootstrapCI(
        estimate=point_estimate,
        ci_low=low,
        ci_high=high,
        n_replicates=n_replicates,
    )
