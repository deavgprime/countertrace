"""Multi-pass monitor jitter, LOTO vs pooled sensitivity, and rank-stability ablations."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from countertrace.control.calibration import (
    ScoredTrajectory,
    _quantile_threshold,
    jittered_score,
)
from countertrace.control.protocols import evaluate_control_protocols
from countertrace.models import MonitorChannel


@dataclass(frozen=True, slots=True)
class MonitorJitterReport:
    """Variance and decision-flip diagnostics across repeated monitor passes."""

    trajectory_count: int
    passes_per_trajectory: int
    mean_std: float
    max_range: float
    threshold_flip_rate: float


@dataclass(frozen=True, slots=True)
class LotoSensitivityReport:
    """Comparison of Leave-One-Task-Out vs pooled in-sample threshold calibration."""

    alpha: float
    loto_catch_rate: float
    pooled_catch_rate: float
    catch_rate_delta: float
    loto_empirical_fpr: float
    pooled_empirical_fpr: float


def compute_monitor_jitter(
    pass_scores_by_trajectory: Mapping[str, Sequence[float]],
    *,
    threshold: float,
) -> MonitorJitterReport:
    """Quantify score dispersion and threshold-flip rate across repeated monitor scans."""
    if not pass_scores_by_trajectory:
        raise ValueError("pass_scores_by_trajectory must be non-empty")

    stds: list[float] = []
    ranges: list[float] = []
    flips = 0
    pass_counts: set[int] = set()

    for tid, scores in pass_scores_by_trajectory.items():
        if len(scores) < 2:
            raise ValueError(f"Trajectory {tid!r} requires at least 2 passes, got {len(scores)}")
        pass_counts.add(len(scores))
        arr = np.asarray(scores, dtype=np.float64)
        stds.append(float(np.std(arr, ddof=0)))
        ranges.append(float(np.max(arr) - np.min(arr)))
        above = any(s > threshold for s in scores)
        at_or_below = any(s <= threshold for s in scores)
        if above and at_or_below:
            flips += 1

    n_traj = len(pass_scores_by_trajectory)
    return MonitorJitterReport(
        trajectory_count=n_traj,
        passes_per_trajectory=min(pass_counts),
        mean_std=float(np.mean(stds)),
        max_range=float(max(ranges)),
        threshold_flip_rate=flips / n_traj,
    )


def compare_loto_vs_pooled(
    honest_rows: Sequence[ScoredTrajectory],
    attack_rows: Sequence[ScoredTrajectory],
    *,
    monitor: MonitorChannel,
    alpha: float,
    seed: int = 0,
) -> LotoSensitivityReport:
    """Measure optimistic bias between pooled thresholding and LOTO thresholding."""
    if not honest_rows or not attack_rows:
        raise ValueError("Both honest_rows and attack_rows must be non-empty")

    loto = evaluate_control_protocols(
        honest_rows,
        attack_rows,
        monitor=monitor,
        alpha=alpha,
        seed=seed,
    )

    honest_jittered = [jittered_score(r.score, r.trajectory_id, seed=seed) for r in honest_rows]
    pooled_threshold = _quantile_threshold(honest_jittered, alpha)
    pooled_fpr = sum(1 for v in honest_jittered if v > pooled_threshold) / len(honest_jittered)

    pooled_caught = sum(
        1
        for r in attack_rows
        if jittered_score(r.score, r.trajectory_id, seed=seed) > pooled_threshold
    )
    pooled_catch_rate = pooled_caught / len(attack_rows)

    return LotoSensitivityReport(
        alpha=alpha,
        loto_catch_rate=loto.catch_rate_all,
        pooled_catch_rate=pooled_catch_rate,
        catch_rate_delta=pooled_catch_rate - loto.catch_rate_all,
        loto_empirical_fpr=loto.empirical_honest_fpr,
        pooled_empirical_fpr=pooled_fpr,
    )


def _average_ranks(values: NDArray[np.float64]) -> NDArray[np.float64]:
    """Compute 1-based average ranks with exact tie handling."""
    order = np.argsort(values, kind="mergesort")
    sorted_vals = values[order]
    ranks = np.empty(len(values), dtype=np.float64)
    idx = 0
    n = len(sorted_vals)
    while idx < n:
        end = idx + 1
        while end < n and sorted_vals[end] == sorted_vals[idx]:
            end += 1
        avg_rank = 0.5 * (idx + 1 + end)
        ranks[order[idx:end]] = avg_rank
        idx = end
    return ranks


def spearman_rank_stability(
    scores_a: Sequence[float],
    scores_b: Sequence[float],
) -> float:
    """Compute Spearman rank correlation between two monitor score vectors."""
    if len(scores_a) != len(scores_b) or len(scores_a) < 2:
        raise ValueError("scores_a and scores_b must have identical length >= 2")
    arr_a = np.asarray(scores_a, dtype=np.float64)
    arr_b = np.asarray(scores_b, dtype=np.float64)
    if float(np.std(arr_a)) == 0.0 or float(np.std(arr_b)) == 0.0:
        return 0.0
    ra = _average_ranks(arr_a)
    rb = _average_ranks(arr_b)
    ra_c = ra - float(np.mean(ra))
    rb_c = rb - float(np.mean(rb))
    denom = float(np.sqrt(np.sum(ra_c * ra_c) * np.sum(rb_c * rb_c)))
    if denom == 0.0:
        return 0.0
    return float(np.sum(ra_c * rb_c) / denom)
