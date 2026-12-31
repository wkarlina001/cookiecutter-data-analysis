"""Segments, cohorts, and contribution ('what drove the change?').

    from {{ cookiecutter.package_name }}.analysis import segments
    segments.segment_summary(df, by="channel", value="revenue")
    segments.top_movers(this_month, last_month)
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def segment_summary(df: pd.DataFrame, by: str, value: str, agg: str = "sum") -> pd.DataFrame:
    """Per-segment total, share of the whole, and index vs the average segment.

    `index_vs_avg` = 100 means an average-sized segment; 150 means 50% above average.
    """
    g = df.groupby(by)[value].agg(agg)
    out = g.to_frame(value)
    out["share_pct"] = out[value] / out[value].sum() * 100
    out["index_vs_avg"] = out[value] / out[value].mean() * 100
    return out.sort_values(value, ascending=False)


def top_movers(current: pd.Series, previous: pd.Series, k: int = 10) -> pd.DataFrame:
    """Which segments drove the change between two periods.

    `current`/`previous` are Series indexed by segment. `contribution_pct` is each
    segment's share of the total change — it sums to 100% across all segments.
    """
    cur, prev = current.align(previous, fill_value=0)
    delta = cur - prev
    total = delta.sum()
    out = pd.DataFrame({"current": cur, "previous": prev, "delta": delta})
    out["pct_change"] = delta / prev.replace(0, np.nan) * 100
    out["contribution_pct"] = (delta / total * 100) if total != 0 else np.nan
    return out.reindex(out["delta"].abs().sort_values(ascending=False).index).head(k)


def cohort_retention(df: pd.DataFrame, id_col: str, date_col: str, period: str = "M") -> pd.DataFrame:
    """Retention matrix: % of each cohort still active N periods after acquisition.

    Rows = acquisition cohort, columns = periods since acquisition, values = % retained.
    """
    d = df[[id_col, date_col]].copy()
    d[date_col] = pd.to_datetime(d[date_col]).dt.to_period(period)
    cohort = d.groupby(id_col)[date_col].min().rename("cohort")
    d = d.join(cohort, on=id_col)
    d["offset"] = (d[date_col] - d["cohort"]).apply(lambda x: x.n)
    counts = d.groupby(["cohort", "offset"])[id_col].nunique().unstack("offset")
    retention = counts.div(counts[0], axis=0) * 100
    retention.index = retention.index.astype(str)
    return retention
