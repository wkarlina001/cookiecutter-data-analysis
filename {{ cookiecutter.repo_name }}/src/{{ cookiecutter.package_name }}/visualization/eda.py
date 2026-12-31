"""Reusable EDA plots. Each returns the Matplotlib Axes/Figure and optionally
saves to reports/figures/ when `save=<name>` is given.

    from {{ cookiecutter.package_name }}.visualization import eda
    eda.plot_missingness(df, save="missingness")
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from {{ cookiecutter.package_name }}.visualization.palette import (
    CATEGORICAL,
    DIVERGING_CMAP,
)
from {{ cookiecutter.package_name }}.visualization.plots import save_fig


def _maybe_save(name: str | None):
    if name:
        save_fig(name)


def plot_missingness(df: pd.DataFrame, save: str | None = None):
    """Horizontal bar of missing-value percentage per column (only >0 shown)."""
    miss = df.isna().mean().mul(100).sort_values()
    miss = miss[miss > 0]
    fig, ax = plt.subplots(figsize=(8, max(2, 0.4 * len(miss) + 1)))
    if miss.empty:
        ax.text(0.5, 0.5, "No missing values", ha="center", va="center")
        ax.axis("off")
    else:
        ax.barh(miss.index, miss.values, color=CATEGORICAL[0])
        ax.set_xlabel("% missing")
        ax.set_title("Missing values by column")
        for y, v in enumerate(miss.values):
            ax.text(v, y, f" {v:.1f}%", va="center", fontsize=8)
    _maybe_save(save)
    return ax


def plot_numeric_distributions(
    df: pd.DataFrame, cols: list[str] | None = None, bins: int = 30, save: str | None = None
):
    """Grid of histograms for numeric columns."""
    cols = cols or df.select_dtypes("number").columns.tolist()
    if not cols:
        raise ValueError("No numeric columns to plot.")
    ncol = min(3, len(cols))
    nrow = int(np.ceil(len(cols) / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(4 * ncol, 3 * nrow))
    axes = np.atleast_1d(axes).ravel()
    for ax, col in zip(axes, cols, strict=False):
        ax.hist(df[col].dropna(), bins=bins, color=CATEGORICAL[0])
        ax.set_title(col, fontsize=10)
    for ax in axes[len(cols) :]:
        ax.axis("off")
    fig.suptitle("Numeric distributions")
    _maybe_save(save)
    return fig


def plot_categorical_counts(
    df: pd.DataFrame, cols: list[str] | None = None, max_cats: int = 20, save: str | None = None
):
    """Grid of bar charts for categorical/object columns (top categories)."""
    cols = cols or df.select_dtypes(include=["object", "category", "bool"]).columns.tolist()
    if not cols:
        raise ValueError("No categorical columns to plot.")
    ncol = min(2, len(cols))
    nrow = int(np.ceil(len(cols) / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(5 * ncol, 3 * nrow))
    axes = np.atleast_1d(axes).ravel()
    for ax, col in zip(axes, cols, strict=False):
        vc = df[col].value_counts(dropna=False).head(max_cats)
        ax.barh(vc.index.astype(str)[::-1], vc.values[::-1], color=CATEGORICAL[1])
        ax.set_title(f"{col} (top {min(max_cats, vc.size)})", fontsize=10)
    for ax in axes[len(cols) :]:
        ax.axis("off")
    _maybe_save(save)
    return fig


def plot_correlation(
    df: pd.DataFrame,
    cols: list[str] | None = None,
    method: str = "spearman",
    save: str | None = None,
):
    """Correlation heatmap for numeric columns (diverging palette, neutral midpoint)."""
    num = df[cols] if cols else df.select_dtypes("number")
    corr = num.corr(method=method)
    fig, ax = plt.subplots(figsize=(1 + 0.6 * len(corr), 1 + 0.6 * len(corr)))
    im = ax.imshow(corr, vmin=-1, vmax=1, cmap=DIVERGING_CMAP)
    ax.set_xticks(range(len(corr)))
    ax.set_xticklabels(corr.columns, rotation=90, fontsize=8)
    ax.set_yticks(range(len(corr)))
    ax.set_yticklabels(corr.columns, fontsize=8)
    ax.set_title(f"{method.title()} correlation")
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    _maybe_save(save)
    return ax


def plot_target_relationship(
    df: pd.DataFrame, target: str, cols: list[str] | None = None, save: str | None = None
):
    """Relationship between features and the target.

    - Classification target: churn/positive rate by category, box-by-class for numeric.
    - Regression target: scatter for numeric, box-by-category otherwise.
    """
    cols = cols or [c for c in df.columns if c != target]
    is_class = df[target].nunique() <= 10 and df[target].dtype != "float64"
    ncol = min(3, len(cols))
    nrow = int(np.ceil(len(cols) / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(4.5 * ncol, 3.2 * nrow))
    axes = np.atleast_1d(axes).ravel()
    for ax, col in zip(axes, cols, strict=False):
        is_num = pd.api.types.is_numeric_dtype(df[col])
        if is_class and not is_num:
            rate = df.groupby(col, observed=True)[target].mean().sort_values()
            ax.barh(rate.index.astype(str), rate.values, color=CATEGORICAL[2])
            ax.set_xlabel(f"mean({target})")
        elif is_class and is_num:
            groups = [df.loc[df[target] == k, col].dropna() for k in sorted(df[target].unique())]
            ax.boxplot(groups, tick_labels=[str(k) for k in sorted(df[target].unique())])
            ax.set_xlabel(target)
            ax.set_ylabel(col)
        elif is_num:
            ax.scatter(df[col], df[target], s=8, alpha=0.4, color=CATEGORICAL[0])
            ax.set_xlabel(col)
            ax.set_ylabel(target)
        else:
            means = df.groupby(col, observed=True)[target].mean().sort_values()
            ax.barh(means.index.astype(str), means.values, color=CATEGORICAL[2])
        ax.set_title(col, fontsize=10)
    for ax in axes[len(cols) :]:
        ax.axis("off")
    fig.suptitle(f"Features vs target ({target})")
    _maybe_save(save)
    return fig
