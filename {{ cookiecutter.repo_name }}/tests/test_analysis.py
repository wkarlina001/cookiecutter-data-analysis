"""Smoke + correctness tests for the analysis (trends/segments/stats) track."""

import numpy as np
import pandas as pd

from {{ cookiecutter.package_name }}.analysis import segments, stats, trends
from {{ cookiecutter.package_name }}.data.make_dataset import generate_timeseries


def _ts():
    return generate_timeseries(days=400, seed=0)


def test_to_timeseries_and_pop():
    df = _ts()
    daily = trends.to_timeseries(df, "date", "signups", freq="D")
    assert isinstance(daily, pd.Series) and daily.index.is_monotonic_increasing
    monthly = daily.resample("MS").sum()
    pop = trends.period_over_period(monthly)
    assert {"value", "prev", "change", "pct_change"} <= set(pop.columns)


def test_decompose_reconstructs():
    df = _ts()
    daily = trends.to_timeseries(df, "date", "signups", freq="D")
    dec = trends.decompose(daily, period=7)
    recon = dec["trend"] + dec["seasonal"] + dec["resid"]
    mask = dec["trend"].notna()
    assert np.allclose(recon[mask], daily[mask], atol=1e-6)


def test_segment_summary_shares_sum_100():
    df = _ts()
    out = segments.segment_summary(df, by="channel", value="revenue")
    assert abs(out["share_pct"].sum() - 100) < 1e-6
    assert "index_vs_avg" in out.columns


def test_top_movers_contribution_sums_100():
    cur = pd.Series({"a": 120, "b": 90, "c": 60})
    prev = pd.Series({"a": 100, "b": 100, "c": 50})
    mv = segments.top_movers(cur, prev)
    assert abs(mv["contribution_pct"].sum() - 100) < 1e-6


def test_compare_groups_detects_real_difference():
    rng = np.random.default_rng(0)
    df = pd.DataFrame(
        {
            "value": np.concatenate([rng.normal(10, 2, 300), rng.normal(13, 2, 300)]),
            "group": ["a"] * 300 + ["b"] * 300,
        }
    )
    res = stats.compare_groups(df, "value", "group")
    assert res.loc[0, "test"] == "welch_t"
    assert bool(res.loc[0, "significant"]) is True


def test_mean_and_proportion_ci():
    ci = stats.mean_ci([1, 2, 3, 4, 5])
    assert ci["lo"] < ci["mean"] < ci["hi"]
    p = stats.proportion_ci(30, 100)
    assert 0 < p["lo"] < p["p"] < p["hi"] < 1
