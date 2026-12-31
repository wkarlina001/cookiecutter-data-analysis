"""Smoke tests for the fast-validation helpers."""

import pandas as pd

from {{ cookiecutter.package_name }}.data.make_dataset import TARGET, generate
from {{ cookiecutter.package_name }}.models.validate import (
    detect_task,
    quick_check,
    sniff_leakage,
)


def _xy():
    df = generate(n=400, seed=0)
    X = df.drop(columns=[TARGET, "customer_id", "signup_date"])
    return X, df[TARGET]


def test_detect_task():
    assert detect_task(pd.Series([0, 1, 1, 0])) == "classification"
    assert detect_task(pd.Series([0.1, 2.5, 3.9, 7.2])) == "regression"


def test_quick_check_beats_baseline():
    X, y = _xy()
    res = quick_check(X, y, n_splits=3)
    assert set(res["estimator"]) == {"baseline", "model"}
    model = res.loc[res.estimator == "model", "mean"].iloc[0]
    base = res.loc[res.estimator == "baseline", "mean"].iloc[0]
    assert model >= base  # synthetic signal should be learnable


def test_sniff_leakage_flags_injected_leak():
    X, y = _xy()
    X = X.copy()
    X["leaky"] = y  # a copy of the target must be flagged
    out = sniff_leakage(X, y, n_splits=3)
    assert "leaky" in out.loc[out.suspicious, "feature"].tolist()
