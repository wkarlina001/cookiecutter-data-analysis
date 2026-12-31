"""Consistent plotting style and a helper to save figures into reports/figures/."""

from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from cycler import cycler

from {{ cookiecutter.package_name }}.config import FIGURES_DIR
from {{ cookiecutter.package_name }}.utils import get_logger
from {{ cookiecutter.package_name }}.visualization.palette import CATEGORICAL, DARK, LIGHT

logger = get_logger(__name__)


def set_style(dark: bool = False) -> None:
    """Apply a clean, colorblind-safe style. Call once at the top of a notebook."""
    theme = DARK if dark else LIGHT
    try:
        import seaborn as sns

        sns.set_theme(context="notebook", style="whitegrid")
    except ImportError:
        plt.style.use("seaborn-v0_8-whitegrid")

    mpl.rcParams.update(
        {
            "figure.dpi": 110,
            "savefig.dpi": 200,
            "figure.autolayout": True,
            "axes.prop_cycle": cycler(color=CATEGORICAL),
            "axes.grid": True,
            "grid.color": theme["grid"],
            "grid.linewidth": 0.6,
            "axes.edgecolor": theme["grid"],
            "axes.facecolor": theme["surface"],
            "figure.facecolor": theme["surface"],
            "savefig.facecolor": theme["surface"],
            "text.color": theme["ink"],
            "axes.labelcolor": theme["ink"],
            "xtick.color": theme["muted"],
            "ytick.color": theme["muted"],
            "axes.titlecolor": theme["ink"],
        }
    )


def save_fig(name: str, fig=None, ext: str = "png") -> Path:
    """Save the current (or given) figure into reports/figures/."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig = fig or plt.gcf()
    path = FIGURES_DIR / f"{name}.{ext}"
    fig.savefig(path, bbox_inches="tight")
    logger.info("Saved figure %s", path.name)
    return path
