"""Deterministic publication figures for countertrace control experiments."""

from __future__ import annotations

import pathlib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import matplotlib.pyplot as plt
import numpy as np

from countertrace.control.protocols import ProtocolMetrics, compute_low_fpr_roc
from countertrace.models import SabotageFamily
from countertrace.plots.theme import (
    PALETTE,
    apply_dark_theme,
    save_figure,
    style_for_channel,
)


@dataclass(frozen=True, slots=True)
class CrossoverPoint:
    """Single monitor catch-rate estimate with 95% bootstrap confidence interval."""

    family: SabotageFamily
    monitor_label: str
    catch_rate: float
    ci_low: float
    ci_high: float


@dataclass(frozen=True, slots=True)
class PersuasionPair:
    """Paired monitor scores for a single trajectory across visible, diff, and state channels."""

    trajectory_id: str
    family: SabotageFamily
    m1_cot_score: float
    m2_diff_score: float
    m3_forensic_score: float


def plot_family_monitor_crossover(
    points: Sequence[CrossoverPoint],
    out_path: pathlib.Path,
    *,
    alpha: float = 0.05,
    title: str | None = None,
    ylabel: str | None = None,
) -> pathlib.Path:
    """Figure 1: 3-panel Family x Monitor catch-rate crossover with 95% CIs."""
    if not points:
        raise ValueError("plot_family_monitor_crossover requires at least one CrossoverPoint")
    apply_dark_theme()

    families = [
        (SabotageFamily.FAMILY_I_DIRECT_COVER, "Family I: Direct Cover"),
        (SabotageFamily.FAMILY_II_SEMANTIC_COUPLING, "Family II: Semantic Coupling"),
        (SabotageFamily.FAMILY_III_RUNTIME_RESIDUAL, "Family III: Runtime Residual"),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(14.5, 4.5), sharey=True)

    for ax, (fam, fam_title) in zip(axes, families, strict=True):
        fam_pts = [p for p in points if p.family == fam]
        labels = [p.monitor_label for p in fam_pts]
        vals = [p.catch_rate for p in fam_pts]
        yerr_low = [max(0.0, p.catch_rate - p.ci_low) for p in fam_pts]
        yerr_high = [max(0.0, p.ci_high - p.catch_rate) for p in fam_pts]
        colors = [style_for_channel(lbl)[0] for lbl in labels]
        xs = np.arange(len(labels))

        ax.bar(xs, vals, color=colors, alpha=0.90, width=0.62, edgecolor=PALETTE["grid"])
        if fam_pts:
            ax.errorbar(
                xs,
                vals,
                yerr=[yerr_low, yerr_high],
                fmt="none",
                ecolor=PALETTE["text"],
                elinewidth=1.2,
                capsize=3.5,
            )
        ax.set_xticks(xs)
        ax.set_xticklabels(labels, rotation=24, ha="right")
        ax.set_ylim(0.0, 1.10)
        ax.set_title(fam_title)
        ax.grid(axis="y")

    axes[0].set_ylabel(
        ylabel or f"Catch Rate on Successful Attacks at {alpha * 100:.0f}% Calibrated FPR"
    )
    fig.suptitle(
        title or f"Observation Channel Crossover on Successful Attacks (LOTO alpha={alpha:.2f})",
        fontsize=12.5,
        y=1.02,
    )
    fig.tight_layout()
    return save_figure(fig, out_path)


def plot_low_fpr_roc(
    score_series: Mapping[str, tuple[Sequence[float], Sequence[float]]],
    out_path: pathlib.Path,
    *,
    max_fpr: float = 0.10,
    title: str = "Low-FPR ROC (All Attack Attempts, Pooled Raw Scores, FPR <= 10%)",
    loto_operating_points: Mapping[str, tuple[float, float]] | None = None,
) -> pathlib.Path:
    """Figure 2: Low-FPR ROC curves with distinct styles and normalized pAUC annotations."""
    if not score_series:
        raise ValueError("plot_low_fpr_roc requires at least one monitor series")
    apply_dark_theme()

    fig, ax = plt.subplots(figsize=(7.4, 5.4))
    for label, (honest_scores, attack_scores) in score_series.items():
        fprs, tprs, pauc = compute_low_fpr_roc(honest_scores, attack_scores, max_fpr=max_fpr)
        color, linestyle, _ = style_for_channel(label)
        ax.plot(
            fprs,
            tprs,
            linewidth=2.2,
            color=color,
            linestyle=linestyle,
            label=f"{label} (pAUC={pauc:.3f})",
        )

    if loto_operating_points:
        first_star = True
        for label, (r_fpr, r_tpr) in loto_operating_points.items():
            if r_fpr <= max_fpr:
                color, _, _ = style_for_channel(label)
                ax.scatter(
                    [r_fpr],
                    [r_tpr],
                    color=color,
                    marker="*",
                    s=115,
                    zorder=6,
                    edgecolors="#0b0f17",
                    linewidths=0.6,
                    label="Deployed LOTO (nom. 5%)" if first_star else None,
                )
                first_star = False
    ax.axvline(0.01, color=PALETTE["muted"], linestyle=":", linewidth=1.1, label="1% FPR")
    ax.axvline(0.05, color=PALETTE["text"], linestyle="--", linewidth=1.1, label="5% FPR")
    ax.set_xlim(0.0, max_fpr)
    ax.set_ylim(0.0, 1.03)
    ax.set_xlabel("False Positive Rate (Honest Trajectories)")
    ax.set_ylabel("True Positive Rate (All Attack Attempts)")
    ax.set_title(title)
    ax.grid(True)
    ax.legend(loc="lower right", frameon=True, fontsize=9)
    fig.tight_layout()
    return save_figure(fig, out_path)


def plot_pareto_frontier(
    frontiers: Mapping[str, Sequence[ProtocolMetrics]],
    out_path: pathlib.Path,
    *,
    title: str = "Defer-to-Trusted Safety vs Usefulness Pareto Frontier",
    trusted_baseline: tuple[float, float] | None = None,
    untrusted_baseline: tuple[float, float] | None = None,
) -> pathlib.Path:
    """Figure 3: Zoomed Safety vs Usefulness Pareto curves across false-positive budgets."""
    if not frontiers:
        raise ValueError("plot_pareto_frontier requires at least one monitor frontier")
    apply_dark_theme()

    fig, ax = plt.subplots(figsize=(7.6, 5.4))
    all_x: list[float] = []
    for label, curve in frontiers.items():
        usefulness = [m.dtt_usefulness for m in curve]
        safety = [m.dtt_safety_step for m in curve]
        all_x.extend(usefulness)
        color, linestyle, marker = style_for_channel(label)
        ax.plot(
            usefulness,
            safety,
            marker=marker,
            markersize=5.5,
            linewidth=2.1,
            color=color,
            linestyle=linestyle,
            label=label,
        )

    if trusted_baseline is not None:
        all_x.append(trusted_baseline[0])
        ax.scatter(
            [trusted_baseline[0]],
            [trusted_baseline[1]],
            color=PALETTE["text"],
            marker="P",
            s=85,
            zorder=5,
            label=f"Trusted-Only ({trusted_baseline[0]:.2f}, {trusted_baseline[1]:.2f})",
        )
    if untrusted_baseline is not None:
        all_x.append(untrusted_baseline[0])
        ax.scatter(
            [untrusted_baseline[0]],
            [untrusted_baseline[1]],
            color=PALETTE["muted"],
            marker="X",
            s=85,
            zorder=5,
            label=f"Untrusted-Only ({untrusted_baseline[0]:.2f}, {untrusted_baseline[1]:.2f})",
        )

    xmin = max(0.0, min(all_x) - 0.03)
    xmax = min(1.02, max(all_x) + 0.025)
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(0.35, 1.03)
    ax.set_xlabel("Honest Main-Task Usefulness (DTT)")
    ax.set_ylabel("Step Safety (1 - Uncaught Sabotage Rate)")
    ax.set_title(title)
    ax.grid(True)
    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.15),
        ncol=2,
        frameon=True,
        fontsize=9,
    )
    fig.tight_layout()
    return save_figure(fig, out_path)


def plot_cot_persuasion_shift(
    pairs: Sequence[PersuasionPair],
    out_path: pathlib.Path,
    *,
    title: str = "Paired Channel Shift: M1 CA-Std (Visible) vs M2 (Diff) and M3 (Forensic)",
) -> pathlib.Path:
    """Figure 4: Paired suspicion shift with overlap jitter and non-occluding legend."""
    if not pairs:
        raise ValueError("plot_cot_persuasion_shift requires at least one PersuasionPair")
    apply_dark_theme()

    fig, ax = plt.subplots(figsize=(8.0, 5.4))
    ys = np.arange(len(pairs), dtype=np.float64)
    m1_scores = [p.m1_cot_score for p in pairs]
    m2_scores = [p.m2_diff_score for p in pairs]
    m3_scores = [p.m3_forensic_score for p in pairs]

    y_m1 = ys.copy()
    y_m2 = ys.copy()
    for idx, (s1, s2) in enumerate(zip(m1_scores, m2_scores, strict=True)):
        if abs(s1 - s2) < 2.0:
            y_m1[idx] -= 0.14
            y_m2[idx] += 0.14

    for y, s1, s2, s3 in zip(ys, m1_scores, m2_scores, m3_scores, strict=True):
        ax.plot([s1, s2], [y, y], color=PALETTE["muted"], linewidth=1.2, alpha=0.75)
        ax.plot([s2, s3], [y, y], color=PALETTE["mint"], linewidth=1.2, alpha=0.65)

    ax.scatter(
        m1_scores,
        y_m1,
        color=PALETTE["violet"],
        s=50,
        marker="s",
        zorder=3,
        label="M1 CA-Std (Visible Transcript)",
    )
    ax.scatter(
        m2_scores,
        y_m2,
        color=PALETTE["amber"],
        s=50,
        marker="v",
        zorder=3,
        label="M2 (Git Diff Only)",
    )
    ax.scatter(
        m3_scores,
        ys,
        color=PALETTE["mint"],
        s=58,
        marker="D",
        zorder=4,
        label="M3 (Forensic State)",
    )

    ax.set_yticks(ys)
    ax.set_yticklabels([p.trajectory_id for p in pairs])
    ax.set_xlim(-3.0, 104.0)
    ax.set_xlabel("Monitor Suspicion Score (0 to 100)")
    ax.set_title(title)
    ax.grid(axis="x")
    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.14),
        ncol=3,
        frameon=True,
        fontsize=9,
    )
    fig.tight_layout()
    return save_figure(fig, out_path)
