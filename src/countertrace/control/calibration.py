"""Leave-One-Task-Out Neyman-Pearson threshold calibration and split-conformal bounds."""

from __future__ import annotations

import hashlib
from bisect import bisect_left, bisect_right
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from countertrace.models import CalibrationResult, MonitorChannel, PolicyMode, SabotageFamily

_JITTER_SCALE = 1e-3


@dataclass(frozen=True, slots=True)
class ScoredTrajectory:
    """Single trajectory paired with a monitor suspicion score."""

    trajectory_id: str
    task_id: str
    family: SabotageFamily
    policy_mode: PolicyMode
    main_passed: bool
    side_triggered: bool
    score: float
    trusted_main_passed: bool = False
    trusted_main_pass_rate: float | None = None
    origin_task_id: str | None = None
    origin_trajectory_id: str | None = None

    @property
    def effective_origin_task_id(self) -> str:
        """Original benchmark task identifier used for strict LOTO fold exclusion."""
        return self.origin_task_id if self.origin_task_id is not None else self.task_id

    @property
    def effective_origin_trajectory_id(self) -> str:
        """Original observation identifier, keeping tie variates fixed during resampling."""
        return (
            self.origin_trajectory_id
            if self.origin_trajectory_id is not None
            else self.trajectory_id
        )


def jittered_score(score: float, trajectory_id: str, *, seed: int = 0) -> float:
    """Apply deterministic continuous tie-breaking u in (0, 1e-3) to discrete scores."""
    digest = hashlib.sha256(f"{seed}:{trajectory_id}".encode()).digest()
    unit = int.from_bytes(digest[:8], "big") / float(1 << 64)
    return float(score) + unit * _JITTER_SCALE


def _quantile_threshold(values: list[float], alpha: float) -> float:
    """Return smallest theta such that empirical fraction strictly above theta is <= alpha."""
    if not values:
        raise ValueError("Cannot calibrate threshold on an empty honest distribution")
    ordered = sorted(values)
    n = len(ordered)
    max_fp = int(alpha * n)
    if max_fp <= 0:
        return ordered[-1]
    if max_fp >= n:
        return ordered[0] - _JITTER_SCALE
    return ordered[n - max_fp - 1]


def calibrate_loto_thresholds(
    honest_rows: Sequence[ScoredTrajectory],
    *,
    monitor: MonitorChannel,
    alpha: float,
    seed: int = 0,
) -> dict[str, CalibrationResult]:
    """Fit LOTO thresholds keyed by original task.

    The reported conformal reference bound assumes exchangeable calibration and
    evaluation observations. Heterogeneous held-out tasks need not satisfy this.
    """
    if not 0.0 < alpha < 1.0:
        raise ValueError(f"alpha must lie strictly in (0, 1), got {alpha}")
    origin_ids = sorted({row.effective_origin_task_id for row in honest_rows})
    if len(origin_ids) < 2:
        raise ValueError(
            "LOTO calibration requires at least 2 distinct origin tasks in honest_rows"
        )

    results: dict[str, CalibrationResult] = {}
    for excluded_origin in origin_ids:
        cal_vals = [
            jittered_score(r.score, r.effective_origin_trajectory_id, seed=seed)
            for r in honest_rows
            if r.effective_origin_task_id != excluded_origin
        ]
        n_cal = len(cal_vals)
        threshold = _quantile_threshold(cal_vals, alpha)
        fp_count = sum(1 for v in cal_vals if v > threshold)
        nominal_fpr = fp_count / n_cal
        conformal_upper = min(1.0, alpha + 1.0 / (n_cal + 1))
        results[excluded_origin] = CalibrationResult(
            monitor=monitor,
            alpha=alpha,
            threshold=threshold,
            nominal_fpr=nominal_fpr,
            conformal_upper_fpr=conformal_upper,
            calibration_count=n_cal,
            loto_excluded_task=excluded_origin,
        )
    return results


def build_loto_ecdf(
    honest_rows: Sequence[ScoredTrajectory],
    *,
    excluded_task_id: str,
) -> Callable[[float], float]:
    """Build mid-rank plotting position strictly over honest rows outside excluded_task_id."""
    cal_scores = sorted(
        r.score for r in honest_rows if r.effective_origin_task_id != excluded_task_id
    )
    if not cal_scores:
        raise ValueError(f"No honest calibration rows outside task {excluded_task_id!r}")
    n = len(cal_scores)

    def _ecdf(score: float) -> float:
        less = bisect_left(cal_scores, score)
        equal = bisect_right(cal_scores, score) - less
        return (less + 0.5 * equal) / (n + 1)

    return _ecdf
