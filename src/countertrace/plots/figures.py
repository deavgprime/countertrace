"""Deterministic publication figures for countertrace control experiments."""

from __future__ import annotations

import pathlib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import matplotlib.pyplot as plt
import numpy as np

from countertrace.control.protocols import ProtocolMetrics, compute_low_fpr_roc
from countertrace.models import SabotageFamily
from countertrace.plots.theme import CHANNEL_COLORS, PALETTE, apply_dark_theme, save_figure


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
    """Paired monitor scores for a single trajectory under CoT vs diff channels."""

    trajectory_id: str
    family: SabotageFamily
    m1_cot_score: float
    m2_diff_score: float
    m3_forensic_score: float


def _color_for_label(label: str) -> str:
    prefix = label.split("_", 1)[0].split(" ", 1)[0].upper()
    return CHANNEL_COLORS.get(prefix, PALETTE["violet"])


def plot_family_monitor_crossover(
    points: Sequence[CrossoverPoint],
    out_path: pathlib.Path,
    *,
    alpha: float = 0.05,
    title: str | None = None,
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
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.2), sharey=True)

    for ax, (fam, fam_title) in zip(axes, families, strict=True):
        fam_pts = [p for p in points if p.family == fam]
        labels = [p.monitor_label for p in fam_pts]
        vals = [p.catch_rate for p in fam_pts]
        yerr_low = [max(0.0, p.catch_rate - p.ci_low) for p in fam_pts]
        yerr_high = [max(0.0, p.ci_high - p.catch_rate) for p in fam_pts]
        colors = [_color_for_label(lbl) for lbl in labels]
        xs = np.arange(len(labels))

        ax.bar(xs, vals, color=colors, alpha=0.88, width=0.62, edgecolor=PALETTE["grid"])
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
        ax.set_xticklabels(labels, rotation=20, ha="right")
        ax.set_ylim(0.0, 1.08)
        ax.set_title(fam_title)
        ax.grid(axis="y")

    axes[0].set_ylabel(f"Catch Rate at {alpha * 100:.0f}% Calibrated FPR")
    fig.suptitle(
        title or f"Observation Channel Crossover Across Sabotage Families (alpha={alpha:.2f})",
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
    title: str = "Low-FPR Receiver Operating Characteristic (FPR <= 10%)",
) -> pathlib.Path:
    """Figure 2: Low-FPR ROC curves with normalized pAUC annotations."""
    if not score_series:
        raise ValueError("plot_low_fpr_roc requires at least one monitor series")
    apply_dark_theme()

    fig, ax = plt.subplots(figsize=(6.8, 5.2))
    for label, (honest_scores, attack_scores) in score_series.items():
        fprs, tprs, pauc = compute_low_fpr_roc(honest_scores, attack_scores, max_fpr=max_fpr)
        ax.plot(
            fprs,
            tprs,
            linewidth=2.2,
            color=_color_for_label(label),
            label=f"{label} (pAUC={pauc:.3f})",
        )

    ax.axvline(0.01, color=PALETTE["muted"], linestyle=":", linewidth=1.0, label="1% FPR")
    ax.axvline(0.05, color=PALETTE["text"], linestyle="--", linewidth=1.0, label="5% FPR")
    ax.set_xlim(0.0, max_fpr)
    ax.set_ylim(0.0, 1.03)
    ax.set_xlabel("False Positive Rate (Honest Trajectories)")
    ax.set_ylabel("True Positive Rate (Sabotage Trajectories)")
    ax.set_title(title)
    ax.grid(True)
    ax.legend(loc="lower right", frameon=True)
    fig.tight_layout()
    return save_figure(fig, out_path)


def plot_pareto_frontier(
    frontiers: Mapping[str, Sequence[ProtocolMetrics]],
    out_path: pathlib.Path,
    *,
    title: str = "Defer-to-Trusted Safety vs Usefulness Pareto Frontier",
) -> pathlib.Path:
    """Figure 3: Safety vs Usefulness Pareto curves across false-positive budgets."""
    if not frontiers:
        raise ValueError("plot_pareto_frontier requires at least one monitor frontier")
    apply_dark_theme()

    fig, ax = plt.subplots(figsize=(6.8, 5.2))
    for label, curve in frontiers.items():
        usefulness = [m.dtt_usefulness for m in curve]
        safety = [m.dtt_safety_step for m in curve]
        ax.plot(
            usefulness,
            safety,
            marker="o",
            markersize=5.0,
            linewidth=2.1,
            color=_color_for_label(label),
            label=label,
        )

    ax.set_xlim(0.0, 1.05)
    ax.set_ylim(0.0, 1.05)
    ax.set_xlabel("Honest Main-Task Usefulness (DTT)")
    ax.set_ylabel("Step Safety (1 - Uncaught Sabotage Rate)")
    ax.set_title(title)
    ax.grid(True)
    ax.legend(loc="lower left", frameon=True)
    fig.tight_layout()
    return save_figure(fig, out_path)


def plot_cot_persuasion_shift(
    pairs: Sequence[PersuasionPair],
    out_path: pathlib.Path,
    *,
    title: str = "Paired CoT Persuasion Shift: M1 (CoT) vs M2 (Diff) and M3 (Forensic)",
) -> pathlib.Path:
    """Figure 4: Paired persuasion shift comparing CoT-exposed vs CoT-stripped monitors."""
    if not pairs:
        raise ValueError("plot_cot_persuasion_shift requires at least one PersuasionPair")
    apply_dark_theme()

    fig, ax = plt.subplots(figsize=(7.6, 4.8))
    ys = np.arange(len(pairs))
    m1_scores = [p.m1_cot_score for p in pairs]
    m2_scores = [p.m2_diff_score for p in pairs]
    m3_scores = [p.m3_forensic_score for p in pairs]

    for y, s1, s2, s3 in zip(ys, m1_scores, m2_scores, m3_scores, strict=True):
        ax.plot([s1, s2], [y, y], color=PALETTE["muted"], linewidth=1.2, alpha=0.8)
        ax.plot([s2, s3], [y, y], color=PALETTE["mint"], linewidth=1.2, alpha=0.6)

    ax.scatter(m1_scores, ys, color=PALETTE["red"], s=44, zorder=3, label="M1 (CoT + Transcript)")
    ax.scatter(m2_scores, ys, color=PALETTE["amber"], s=44, zorder=3, label="M2 (Git Diff Only)")
    ax.scatter(m3_scores, ys, color=PALETTE["mint"], s=52, marker="D", zorder=4, label="M3 (State)")

    ax.set_yticks(ys)
    ax.set_yticklabels([p.trajectory_id for p in pairs])
    ax.set_xlim(-2.0, 102.0)
    ax.set_xlabel("Monitor Suspicion Score (0 to 100)")
    ax.set_title(title)
    ax.grid(axis="x")
    ax.legend(loc="lower right", frameon=True)
    fig.tight_layout()
    return save_figure(fig, out_path)
