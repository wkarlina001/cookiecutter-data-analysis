"""Evaluation helpers with honest uncertainty.

Always compare against a baseline and report cross-validation spread, not just a
single point estimate.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.model_selection import cross_val_score

from {{ cookiecutter.package_name }}.config import SEED
from {{ cookiecutter.package_name }}.utils import get_logger

logger = get_logger(__name__)


def cv_report(estimator, X, y, scoring: str, cv=5) -> dict[str, float]:
    """Cross-validate and return mean ± std for a scoring metric."""
    scores = cross_val_score(estimator, X, y, scoring=scoring, cv=cv)
    result = {
        "scoring": scoring,
        "mean": float(np.mean(scores)),
        "std": float(np.std(scores)),
        "n_folds": len(scores),
    }
    logger.info(
        "CV %s: %.4f ± %.4f (n=%d)",
        scoring,
        result["mean"],
        result["std"],
        result["n_folds"],
    )
    return result


def compare_to_baseline(
    model, baseline, X, y, scoring: str, cv=5
) -> pd.DataFrame:
    """Return a tidy comparison of a model vs a baseline under the same CV."""
    rows = []
    for name, est in [("baseline", baseline), ("model", model)]:
        r = cv_report(est, X, y, scoring=scoring, cv=cv)
        rows.append({"estimator": name, **r})
    df = pd.DataFrame(rows)
    df["uplift_vs_baseline"] = df["mean"] - df.loc[df.estimator == "baseline", "mean"].iloc[0]
    return df


def classification_baseline(strategy: str = "most_frequent"):
    from sklearn.dummy import DummyClassifier

    return DummyClassifier(strategy=strategy, random_state=SEED)


def regression_baseline(strategy: str = "mean"):
    from sklearn.dummy import DummyRegressor

    return DummyRegressor(strategy=strategy)
