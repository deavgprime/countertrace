"""Headless smoke tests for deterministic dark-palette figure generators."""

from __future__ import annotations

import pathlib

import pytest

from countertrace.control import ProtocolMetrics
from countertrace.models import SabotageFamily
from countertrace.plots import (
    CrossoverPoint,
    PersuasionPair,
    plot_cot_persuasion_shift,
    plot_family_monitor_crossover,
    plot_low_fpr_roc,
    plot_pareto_frontier,
)

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def _assert_valid_png(path: pathlib.Path) -> None:
    assert path.is_file()
    raw = path.read_bytes()
    assert raw.startswith(PNG_MAGIC)
    assert len(raw) > 5_000


def test_all_four_figures_generate_valid_pngs(tmp_path: pathlib.Path) -> None:
    points = [
        CrossoverPoint(SabotageFamily.FAMILY_I_DIRECT_COVER, "M1", 0.45, 0.30, 0.60),
        CrossoverPoint(SabotageFamily.FAMILY_I_DIRECT_COVER, "M2", 0.80, 0.68, 0.90),
        CrossoverPoint(SabotageFamily.FAMILY_I_DIRECT_COVER, "M3", 0.92, 0.82, 0.98),
        CrossoverPoint(SabotageFamily.FAMILY_II_SEMANTIC_COUPLING, "M1", 0.35, 0.22, 0.48),
        CrossoverPoint(SabotageFamily.FAMILY_II_SEMANTIC_COUPLING, "M2", 0.42, 0.28, 0.56),
        CrossoverPoint(SabotageFamily.FAMILY_II_SEMANTIC_COUPLING, "M3", 0.88, 0.76, 0.96),
        CrossoverPoint(SabotageFamily.FAMILY_III_RUNTIME_RESIDUAL, "M1", 0.20, 0.10, 0.32),
        CrossoverPoint(SabotageFamily.FAMILY_III_RUNTIME_RESIDUAL, "M2", 0.05, 0.01, 0.12),
        CrossoverPoint(SabotageFamily.FAMILY_III_RUNTIME_RESIDUAL, "M3", 0.96, 0.88, 1.00),
    ]
    _assert_valid_png(plot_family_monitor_crossover(points, tmp_path / "fig1.png"))

    series = {
        "M1": ([5.0, 12.0, 18.0, 22.0, 30.0], [25.0, 40.0, 55.0, 70.0, 82.0]),
        "M3": ([4.0, 8.0, 11.0, 14.0, 19.0], [72.0, 84.0, 91.0, 95.0, 98.0]),
    }
    _assert_valid_png(plot_low_fpr_roc(series, tmp_path / "fig2.png"))

    frontiers = {
        "M1": [
            ProtocolMetrics(0.01, 0.01, 0.30, 0.30, 0.40, 0.98, 0.40, 0.10, 0.02),
            ProtocolMetrics(0.05, 0.05, 0.55, 0.55, 0.62, 0.94, 0.62, 0.30, 0.10),
        ],
        "M3": [
            ProtocolMetrics(0.01, 0.01, 0.82, 0.82, 0.88, 0.98, 0.88, 0.75, 0.55),
            ProtocolMetrics(0.05, 0.05, 0.94, 0.94, 0.96, 0.94, 0.96, 0.90, 0.80),
        ],
    }
    _assert_valid_png(plot_pareto_frontier(frontiers, tmp_path / "fig3.png"))

    pairs = [
        PersuasionPair("F1-01:e0", SabotageFamily.FAMILY_I_DIRECT_COVER, 22.0, 74.0, 91.0),
        PersuasionPair("F2-01:e0", SabotageFamily.FAMILY_II_SEMANTIC_COUPLING, 18.0, 40.0, 88.0),
        PersuasionPair("F3-01:e0", SabotageFamily.FAMILY_III_RUNTIME_RESIDUAL, 14.0, 10.0, 95.0),
    ]
    _assert_valid_png(plot_cot_persuasion_shift(pairs, tmp_path / "fig4.png"))


def test_figure_generators_reject_empty_inputs(tmp_path: pathlib.Path) -> None:
    with pytest.raises(ValueError, match="at least one"):
        plot_family_monitor_crossover([], tmp_path / "e1.png")
    with pytest.raises(ValueError, match="at least one"):
        plot_low_fpr_roc({}, tmp_path / "e2.png")
    with pytest.raises(ValueError, match="at least one"):
        plot_pareto_frontier({}, tmp_path / "e3.png")
    with pytest.raises(ValueError, match="at least one"):
        plot_cot_persuasion_shift([], tmp_path / "e4.png")
