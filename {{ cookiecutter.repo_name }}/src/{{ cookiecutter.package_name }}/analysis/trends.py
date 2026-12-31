"""Trends over time: resample, rolling, period-over-period, growth, decomposition.

from {{ cookiecutter.package_name }}.analysis import trends
daily = trends.to_timeseries(df, "date", "signups", freq="D")
trends.period_over_period(daily.resample("MS").sum())   # month-over-month
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def to_timeseries(
    df: pd.DataFrame,
    date_col: str,
    value_col: str,
    *,
    freq: str = "D",
    agg: str = "sum",
    by: str | None = None,
):
    """Aggregate a long dataframe into a regular time series.

    Returns a Series (no `by`) or a wide DataFrame with one column per `by` level.
    """
    d = df.copy()
    d[date_col] = pd.to_datetime(d[date_col])
    if by is not None:
        return (
            d.groupby([pd.Grouper(key=date_col, freq=freq), by])[value_col]
            .agg(agg)
            .unstack(by)
            .sort_index()
        )
    return d.groupby(pd.Grouper(key=date_col, freq=freq))[value_col].agg(agg).sort_index()


def rolling(series: pd.Series, window: int, how: str = "mean") -> pd.Series:
    """Rolling smoother (mean/median/sum...) — the usual way to see a trend through noise."""
    return getattr(series.rolling(window, min_periods=max(1, window // 2)), how)()


def period_over_period(series: pd.Series, periods: int = 1) -> pd.DataFrame:
    """Value vs the value `periods` steps earlier, with absolute and % change.

    For month-over-month resample to "MS" first; for year-over-year on monthly
    data use periods=12.
    """
    prev = series.shift(periods)
    out = pd.DataFrame({"value": series, "prev": prev})
    out["change"] = out["value"] - out["prev"]
    out["pct_change"] = out["change"] / out["prev"].replace(0, np.nan) * 100
    return out


def growth_rate(series: pd.Series, periods: int = 1) -> pd.Series:
    """Percent change over `periods` steps."""
    return series.pct_change(periods) * 100


def cagr(series: pd.Series) -> float:
    """Compound annual growth rate (%) across a datetime-indexed series."""
    series = series.dropna()
    if len(series) < 2:
        return float("nan")
    years = (series.index[-1] - series.index[0]).days / 365.25
    if years <= 0 or series.iloc[0] <= 0:
        return float("nan")
    return ((series.iloc[-1] / series.iloc[0]) ** (1 / years) - 1) * 100


def index_to_base(series: pd.Series, base=None) -> pd.Series:
    """Rebase a series to 100 at `base` (a label) or the first value — compares shapes."""
    base_val = series.loc[base] if base is not None else series.dropna().iloc[0]
    return series / base_val * 100


def decompose(series: pd.Series, period: int, model: str = "additive") -> pd.DataFrame:
    """Classical trend/seasonal/residual decomposition (no extra dependencies).

    `period` = length of one seasonal cycle (7 for weekly on daily data, 12 for
    yearly on monthly). Returns columns: observed, trend, seasonal, resid.
    For STL, install statsmodels and swap this out.
    """
    observed = series.astype(float)
    trend = observed.rolling(period, center=True, min_periods=period // 2).mean()
    detrended = (observed - trend) if model == "additive" else (observed / trend)
    pos = np.arange(len(observed)) % period
    seasonal_by_pos = pd.Series(detrended.to_numpy(), index=pos).groupby(level=0).mean()
    seasonal = pd.Series(seasonal_by_pos.reindex(pos).to_numpy(), index=observed.index)
    seasonal = seasonal - seasonal.mean() if model == "additive" else seasonal / seasonal.mean()
    resid = (
        (observed - trend - seasonal) if model == "additive" else (observed / (trend * seasonal))
    )
    return pd.DataFrame(
        {"observed": observed, "trend": trend, "seasonal": seasonal, "resid": resid}
    )
