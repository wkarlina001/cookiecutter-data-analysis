"""Trend & insight plots: time series with optional band, seasonal profile,
small multiples, and contribution bars. Each optionally saves via `save=`.

    from {{ cookiecutter.package_name }}.visualization import trends as tviz
    tviz.plot_trend(daily, rolling=7, save="signups_trend")
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from {{ cookiecutter.package_name }}.visualization.palette import CATEGORICAL, GREY
from {{ cookiecutter.package_name }}.visualization.plots import save_fig


def _maybe_save(name):
    if name:
        save_fig(name)


def plot_trend(series: pd.Series, rolling: int | None = None, band=None, save: str | None = None):
    """Line chart of a time series, with an optional rolling overlay, an optional
    (lo, hi) confidence band, and an emphasized final point."""
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(
        series.index,
        series.values,
        color=CATEGORICAL[0],
        linewidth=1.4,
        alpha=0.5 if rolling else 1.0,
        label="actual",
    )
    if rolling:
        sm = series.rolling(rolling, min_periods=max(1, rolling // 2)).mean()
        ax.plot(sm.index, sm.values, color=CATEGORICAL[0], linewidth=2.2, label=f"{rolling}-pt avg")
    if band is not None:
        lo, hi = band
        ax.fill_between(series.index, lo, hi, color=CATEGORICAL[0], alpha=0.15, label="band")
    ax.scatter([series.index[-1]], [series.iloc[-1]], color=CATEGORICAL[0], zorder=5, s=28)
    ax.annotate(
        f"{series.iloc[-1]:,.0f}",
        (series.index[-1], series.iloc[-1]),
        textcoords="offset points",
        xytext=(6, 0),
        fontsize=9,
        va="center",
    )
    ax.legend(frameon=False, fontsize=9)
    ax.set_title("Trend")
    _maybe_save(save)
    return ax


def plot_seasonal(series: pd.Series, period: int, labels=None, save: str | None = None):
    """Average value by position in the seasonal cycle (e.g. day-of-week), with spread."""
    pos = np.arange(len(series)) % period
    g = pd.DataFrame({"pos": pos, "v": series.to_numpy()}).groupby("pos")["v"]
    mean, std = g.mean(), g.std()
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.fill_between(mean.index, mean - std, mean + std, color=CATEGORICAL[1], alpha=0.18)
    ax.plot(mean.index, mean.values, "o-", color=CATEGORICAL[1], linewidth=2)
    ax.set_xticks(range(period))
    if labels:
        ax.set_xticklabels(labels)
    ax.set_title("Seasonal profile")
    ax.set_ylabel("mean ± sd")
    _maybe_save(save)
    return ax


def plot_small_multiples(df_wide: pd.DataFrame, save: str | None = None, sharey: bool = False):
    """One mini time-series panel per column — compare segment shapes side by side."""
    cols = list(df_wide.columns)
    ncol = min(3, len(cols))
    nrow = int(np.ceil(len(cols) / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(4 * ncol, 2.6 * nrow), sharey=sharey)
    axes = np.atleast_1d(axes).ravel()
    for i, (ax, col) in enumerate(zip(axes, cols, strict=False)):
        ax.plot(
            df_wide.index,
            df_wide[col].values,
            color=CATEGORICAL[i % len(CATEGORICAL)],
            linewidth=1.6,
        )
        ax.set_title(str(col), fontsize=10)
    for ax in axes[len(cols) :]:
        ax.axis("off")
    _maybe_save(save)
    return fig


def plot_contribution(movers: pd.DataFrame, column: str = "delta", save: str | None = None):
    """Horizontal bars of each segment's contribution to a change (gains vs losses)."""
    s = movers[column].iloc[::-1]
    colors = [CATEGORICAL[2] if v >= 0 else CATEGORICAL[3] for v in s.values]
    fig, ax = plt.subplots(figsize=(7, max(2, 0.45 * len(s) + 1)))
    ax.barh(s.index.astype(str), s.values, color=colors)
    ax.axvline(0, color=GREY, linewidth=1)
    ax.set_title(f"Contribution to change ({column})")
    _maybe_save(save)
    return ax
