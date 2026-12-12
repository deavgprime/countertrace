"""Deterministic dark-palette publication figure generators (Figures 1 to 4)."""

from countertrace.plots.figures import (
    CrossoverPoint,
    PersuasionPair,
    plot_cot_persuasion_shift,
    plot_family_monitor_crossover,
    plot_low_fpr_roc,
    plot_pareto_frontier,
)
from countertrace.plots.theme import PALETTE, apply_dark_theme, save_figure

__all__ = [
    "PALETTE",
    "CrossoverPoint",
    "PersuasionPair",
    "apply_dark_theme",
    "plot_cot_persuasion_shift",
    "plot_family_monitor_crossover",
    "plot_low_fpr_roc",
    "plot_pareto_frontier",
    "save_figure",
]
