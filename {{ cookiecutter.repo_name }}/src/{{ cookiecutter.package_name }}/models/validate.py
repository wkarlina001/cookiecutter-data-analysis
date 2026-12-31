"""Fast sanity checks: is there signal, and is the approach sound — in seconds.

from {{ cookiecutter.package_name }}.models.validate import quick_check, sniff_leakage
quick_check(X, y)        # baseline vs a cheap model, right CV auto-chosen
sniff_leakage(X, y)      # flag features that are suspiciously predictive
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.model_selection import (
    GroupKFold,
    KFold,
    StratifiedKFold,
    TimeSeriesSplit,
    cross_val_score,
)
from sklearn.pipeline import Pipeline

from {{ cookiecutter.package_name }}.features.build import infer_column_types, make_preprocessor
from {{ cookiecutter.package_name }}.models.evaluate import classification_baseline, regression_baseline
from {{ cookiecutter.package_name }}.utils import get_logger

logger = get_logger(__name__)


def detect_task(y) -> str:
    """Return 'classification' or 'regression' from the target."""
    y = pd.Series(y)
    if y.dtype.kind in "Ob" or (y.dtype.kind in "iu" and y.nunique() <= 20):
        return "classification"
    return "regression"


def _default_model(task: str):
    if task == "classification":
        from sklearn.linear_model import LogisticRegression

        return LogisticRegression(max_iter=1000)
    from sklearn.linear_model import Ridge

    return Ridge()


def _default_scoring(task: str, y) -> str:
    if task == "classification":
        return "roc_auc" if pd.Series(y).nunique() == 2 else "accuracy"
    return "r2"


def _cv(task: str, groups, time_col, n_splits: int):
    if time_col is not None:
        return TimeSeriesSplit(n_splits=n_splits)
    if groups is not None:
        return GroupKFold(n_splits=n_splits)
    return (
        StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=0)
        if task == "classification"
        else KFold(n_splits=n_splits, shuffle=True, random_state=0)
    )


def quick_check(
    X: pd.DataFrame,
    y,
    *,
    task: str | None = None,
    model=None,
    scoring: str | None = None,
    groups=None,
    time_col: str | None = None,
    n_splits: int = 5,
    track: bool = False,
) -> pd.DataFrame:
    """Baseline vs a cheap model under a leakage-safe pipeline and the right CV.

    Returns a tidy DataFrame (estimator, mean, std, uplift). If the model barely
    beats the baseline, the approach/features likely lack signal.

    Set ``track=True`` to log params and scores to MLflow (a no-op unless MLflow
    is installed — see ``{{ cookiecutter.package_name }}.models.tracking``).
    """
    task = task or detect_task(y)
    scoring = scoring or _default_scoring(task, y)
    model = model or _default_model(task)
    baseline = classification_baseline() if task == "classification" else regression_baseline()

    num, cat = infer_column_types(X)
    pre = make_preprocessor(num, cat)
    pipe = Pipeline([("pre", pre), ("est", model)])

    cv = _cv(task, groups, time_col, n_splits)
    rows = []
    for name, est in [("baseline", baseline), ("model", pipe)]:
        scores = cross_val_score(est, X, y, scoring=scoring, cv=cv, groups=groups)
        rows.append(
            {
                "estimator": name,
                "scoring": scoring,
                "mean": float(np.mean(scores)),
                "std": float(np.std(scores)),
            }
        )
    df = pd.DataFrame(rows)
    df["uplift_vs_baseline"] = df["mean"] - df.loc[df.estimator == "baseline", "mean"].iloc[0]
    logger.info(
        "quick_check (%s, %s): model=%.4f baseline=%.4f",
        task,
        scoring,
        df.loc[1, "mean"],
        df.loc[0, "mean"],
    )

    if track:
        from {{ cookiecutter.package_name }}.models import tracking

        with tracking.start_run(run_name="quick_check"):
            tracking.log_params(
                {
                    "task": task,
                    "scoring": scoring,
                    "n_splits": n_splits,
                    "model": type(model).__name__,
                }
            )
            tracking.log_cv_result(df)
    return df


def sniff_leakage(
    X: pd.DataFrame,
    y,
    *,
    task: str | None = None,
    threshold: float = 0.95,
    n_splits: int = 3,
) -> pd.DataFrame:
    """Score each feature *alone* via a tiny CV pipeline; flag suspiciously strong ones.

    A single feature that nearly predicts the target is the classic sign of leakage
    (an id, a post-outcome field, a near-duplicate of the label).
    """
    task = task or detect_task(y)
    scoring = _default_scoring(task, y)
    model = _default_model(task)
    cv = (
        StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=0)
        if task == "classification"
        else KFold(n_splits=n_splits, shuffle=True, random_state=0)
    )

    rows = []
    for col in X.columns:
        num, cat = infer_column_types(X[[col]])
        pipe = Pipeline([("pre", make_preprocessor(num, cat)), ("est", model)])
        try:
            score = float(np.mean(cross_val_score(pipe, X[[col]], y, scoring=scoring, cv=cv)))
        except Exception as exc:  # noqa: BLE001  -- a bad column shouldn't kill the sniff
            logger.warning("skip %s: %s", col, exc)
            continue
        rows.append(
            {
                "feature": col,
                "solo_score": score,
                "scoring": scoring,
                "suspicious": score >= threshold,
            }
        )
    out = pd.DataFrame(rows).sort_values("solo_score", ascending=False).reset_index(drop=True)
    flagged = out[out.suspicious].feature.tolist()
    if flagged:
        logger.warning("Possible leakage — features alone score >= %.2f: %s", threshold, flagged)
    return out


def check_drift(train: pd.DataFrame, test: pd.DataFrame, *, psi_warn: float = 0.2) -> pd.DataFrame:
    """Per-column distribution drift between two samples (e.g. train vs test/new).

    Numeric: Kolmogorov-Smirnov statistic. Categorical: Population Stability Index.
    """
    from scipy.stats import ks_2samp

    rows = []
    for col in [c for c in train.columns if c in test.columns]:
        is_dt = pd.api.types.is_datetime64_any_dtype(train[col])
        if pd.api.types.is_numeric_dtype(train[col]) or is_dt:
            # Datetimes compare on their underlying int64 (nanoseconds).
            a = train[col].dropna().astype("int64") if is_dt else train[col].dropna()
            b = test[col].dropna().astype("int64") if is_dt else test[col].dropna()
            stat = float(ks_2samp(a, b).statistic)
            rows.append({"column": col, "metric": "ks", "value": stat, "drift": stat > 0.1})
        else:
            a = train[col].value_counts(normalize=True)
            b = test[col].value_counts(normalize=True)
            cats = a.index.union(b.index)
            pa = a.reindex(cats).fillna(1e-6)
            pb = b.reindex(cats).fillna(1e-6)
            psi = float(((pa - pb) * np.log(pa / pb)).sum())
            rows.append({"column": col, "metric": "psi", "value": psi, "drift": psi > psi_warn})
    return pd.DataFrame(rows).sort_values("value", ascending=False).reset_index(drop=True)


def plot_learning_curve(
    estimator, X, y, *, scoring: str | None = None, cv: int = 5, save: str | None = None
):
    """Train vs validation score across training-set sizes — spots over/under-fit fast."""
    import matplotlib.pyplot as plt
    from sklearn.model_selection import learning_curve

    from {{ cookiecutter.package_name }}.visualization.palette import CATEGORICAL
    from {{ cookiecutter.package_name }}.visualization.plots import save_fig

    scoring = scoring or _default_scoring(detect_task(y), y)
    sizes, train, val = learning_curve(
        estimator, X, y, cv=cv, scoring=scoring, train_sizes=np.linspace(0.1, 1.0, 5)
    )
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(sizes, train.mean(1), "o-", color=CATEGORICAL[0], label="train")
    ax.plot(sizes, val.mean(1), "o-", color=CATEGORICAL[1], label="validation")
    ax.set_xlabel("training examples")
    ax.set_ylabel(scoring)
    ax.set_title("Learning curve")
    ax.legend()
    if save:
        save_fig(save)
    return ax
