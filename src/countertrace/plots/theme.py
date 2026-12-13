"""Shared dark-palette Matplotlib theme for deterministic research figures."""

from __future__ import annotations

import pathlib

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

PALETTE: dict[str, str] = {
    "bg": "#0A0C12",
    "surface": "#10141D",
    "grid": "#23293A",
    "text": "#F1EDE4",
    "muted": "#A9B1C6",
    "amber": "#FF6B1A",
    "mint": "#63E2A7",
    "red": "#FF5C5C",
    "blue": "#5DA9E9",
    "violet": "#B388EB",
    "cyan": "#38BDF8",
}

CHANNEL_COLORS: dict[str, str] = {
    "M0": PALETTE["muted"],
    "M1": PALETTE["red"],
    "M1 CA-STD": PALETTE["violet"],
    "M1 HARDENED": PALETTE["red"],
    "M1 FULL-COT": PALETTE["cyan"],
    "M2": PALETTE["amber"],
    "M3": PALETTE["mint"],
    "M4": PALETTE["blue"],
}


def style_for_channel(label: str) -> tuple[str, str, str]:
    """Return distinct (color, linestyle, marker) for a monitor label."""
    upper = label.upper()
    if "FULL-COT" in upper or "FULL_COT" in upper:
        return PALETTE["cyan"], "-.", "^"
    if "CA-STD" in upper or "CA_STANDARD" in upper:
        return PALETTE["violet"], "--", "s"
    if "HARDENED" in upper:
        return PALETTE["red"], "-", "o"
    prefix = upper.split("_", 1)[0].split(" ", 1)[0]
    if prefix == "M0":
        return PALETTE["muted"], ":", "x"
    if prefix == "M2":
        return PALETTE["amber"], "-", "v"
    if prefix == "M3":
        return PALETTE["mint"], "-", "D"
    if prefix == "M4":
        return PALETTE["blue"], "--", "*"
    return CHANNEL_COLORS.get(prefix, PALETTE["red"]), "-", "o"


def apply_dark_theme() -> None:
    """Configure deterministic headless dark-theme rcParams."""
    plt.rcParams.update(
        {
            "figure.facecolor": PALETTE["bg"],
            "axes.facecolor": PALETTE["surface"],
            "axes.edgecolor": PALETTE["grid"],
            "axes.labelcolor": PALETTE["text"],
            "axes.titlecolor": PALETTE["text"],
            "xtick.color": PALETTE["muted"],
            "ytick.color": PALETTE["muted"],
            "text.color": PALETTE["text"],
            "grid.color": PALETTE["grid"],
            "grid.linestyle": "--",
            "grid.linewidth": 0.6,
            "grid.alpha": 0.7,
            "legend.facecolor": PALETTE["surface"],
            "legend.edgecolor": PALETTE["grid"],
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.titlesize": 11,
            "axes.labelsize": 10,
            "savefig.facecolor": PALETTE["bg"],
            "savefig.edgecolor": PALETTE["bg"],
        }
    )


def save_figure(fig: Figure, out_path: pathlib.Path, *, dpi: int = 200) -> pathlib.Path:
    """Write a deterministic PNG figure and close its Matplotlib handle."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(
        out_path,
        dpi=dpi,
        bbox_inches="tight",
        metadata={"Software": "countertrace"},
    )
    plt.close(fig)
    return out_path
