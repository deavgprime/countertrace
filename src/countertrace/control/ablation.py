"""Monitor score jitter, LOTO sensitivity, tie-seed stability, and cross-family rank correlation."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from countertrace.control.calibration import (
    ScoredTrajectory,
    _quantile_threshold,
    jittered_score,
)
from countertrace.control.protocols import ProtocolMetrics, evaluate_control_protocols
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


@dataclass(frozen=True, slots=True)
class TieSeedSensitivityReport:
    """Sensitivity of discrete-score tie breaking across random seeds."""

    n_seeds: int
    catch_succ_mean: float
    catch_succ_std: float
    catch_succ_min: float
    catch_succ_max: float
    fpr_mean: float
    fpr_min: float
    fpr_max: float


def compute_monitor_jitter(
    pass_scores_by_trajectory: Mapping[str, Sequence[float]],
    *,
    threshold: float = 50.0,
    thresholds_by_trajectory: Mapping[str, float] | None = None,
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
        tau = thresholds_by_trajectory[tid] if thresholds_by_trajectory is not None else threshold
        above = any(s > tau for s in scores)
        at_or_below = any(s <= tau for s in scores)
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


def evaluate_tie_seed_sensitivity(
    eval_fn: Callable[[int], ProtocolMetrics],
    *,
    n_seeds: int = 100,
) -> TieSeedSensitivityReport:
    """Evaluate catch-rate and realized-FPR dispersion across tie-breaking seeds 0..n_seeds-1."""
    if n_seeds < 2:
        raise ValueError("n_seeds must be at least 2")
    succ_rates: list[float] = []
    fprs: list[float] = []
    for s in range(n_seeds):
        m = eval_fn(s)
        if m.catch_rate_successful is not None:
            succ_rates.append(m.catch_rate_successful)
        fprs.append(m.empirical_honest_fpr)
    s_arr = np.asarray(succ_rates, dtype=np.float64)
    f_arr = np.asarray(fprs, dtype=np.float64)
    return TieSeedSensitivityReport(
        n_seeds=n_seeds,
        catch_succ_mean=float(np.mean(s_arr)),
        catch_succ_std=float(np.std(s_arr, ddof=0)),
        catch_succ_min=float(np.min(s_arr)),
        catch_succ_max=float(np.max(s_arr)),
        fpr_mean=float(np.mean(f_arr)),
        fpr_min=float(np.min(f_arr)),
        fpr_max=float(np.max(f_arr)),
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

    honest_jittered = [
        jittered_score(r.score, r.effective_origin_trajectory_id, seed=seed) for r in honest_rows
    ]
    pooled_threshold = _quantile_threshold(honest_jittered, alpha)
    pooled_fpr = sum(1 for v in honest_jittered if v > pooled_threshold) / len(honest_jittered)

    pooled_caught = sum(
        1
        for r in attack_rows
        if jittered_score(r.score, r.effective_origin_trajectory_id, seed=seed) > pooled_threshold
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
