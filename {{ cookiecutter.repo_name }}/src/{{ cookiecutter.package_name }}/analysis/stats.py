"""Is the difference / trend real? Significance tests with effect sizes and CIs.

An insight without uncertainty is a guess. These helpers pick a sensible test,
report an effect size (how big), and a confidence interval (how sure).

    from {{ cookiecutter.package_name }}.analysis import stats
    stats.compare_groups(df, value="revenue", group="weekend")
    stats.mean_ci(df["revenue"])
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats as _ss


def mean_ci(x, confidence: float = 0.95) -> dict:
    """Mean with a t-based confidence interval."""
    x = pd.Series(x).dropna().to_numpy()
    n = len(x)
    mean = float(np.mean(x))
    if n < 2:
        return {"mean": mean, "lo": mean, "hi": mean, "n": n}
    se = _ss.sem(x)
    h = se * _ss.t.ppf((1 + confidence) / 2, n - 1)
    return {"mean": mean, "lo": mean - h, "hi": mean + h, "n": n}


def proportion_ci(successes: int, n: int, confidence: float = 0.95) -> dict:
    """Proportion with a Wilson confidence interval (robust for small n / extreme p)."""
    if n == 0:
        return {"p": float("nan"), "lo": float("nan"), "hi": float("nan"), "n": 0}
    z = _ss.norm.ppf((1 + confidence) / 2)
    p = successes / n
    denom = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / denom
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return {"p": p, "lo": center - half, "hi": center + half, "n": n}


def correlation_ci(x, y, method: str = "pearson", confidence: float = 0.95) -> dict:
    """Correlation with a Fisher z-transform confidence interval and p-value."""
    s = pd.DataFrame({"x": x, "y": y}).dropna()
    fn = {"pearson": _ss.pearsonr, "spearman": _ss.spearmanr}[method]
    r, p = fn(s["x"], s["y"])
    n = len(s)
    if n < 4:
        return {"r": float(r), "lo": float("nan"), "hi": float("nan"), "p": float(p), "n": n}
    z = np.arctanh(r)
    se = 1 / np.sqrt(n - 3)
    zc = _ss.norm.ppf((1 + confidence) / 2)
    lo, hi = np.tanh(z - zc * se), np.tanh(z + zc * se)
    return {"r": float(r), "lo": float(lo), "hi": float(hi), "p": float(p), "n": n}


def _cohens_d(a, b) -> float:
    na, nb = len(a), len(b)
    pooled = np.sqrt(((na - 1) * np.var(a, ddof=1) + (nb - 1) * np.var(b, ddof=1)) / (na + nb - 2))
    return float((np.mean(a) - np.mean(b)) / pooled) if pooled else float("nan")


def compare_groups(
    df: pd.DataFrame, value: str, group: str, confidence: float = 0.95
) -> pd.DataFrame:
    """Compare `value` across `group` and return a one-row verdict.

    Auto-selects the test:
    - numeric value, 2 groups   -> Welch t-test (+ Mann-Whitney), Cohen's d, CI on the diff
    - numeric value, >2 groups  -> Kruskal-Wallis
    - categorical value         -> chi-square on the contingency table
    """
    d = df[[value, group]].dropna()
    groups = list(d[group].unique())
    numeric = pd.api.types.is_numeric_dtype(d[value])

    if numeric and len(groups) == 2:
        a = d.loc[d[group] == groups[0], value].to_numpy()
        b = d.loc[d[group] == groups[1], value].to_numpy()
        t, p = _ss.ttest_ind(a, b, equal_var=False)
        _, p_mw = _ss.mannwhitneyu(a, b, alternative="two-sided")
        diff = float(np.mean(a) - np.mean(b))
        se = np.sqrt(np.var(a, ddof=1) / len(a) + np.var(b, ddof=1) / len(b))
        dof = len(a) + len(b) - 2
        h = se * _ss.t.ppf((1 + confidence) / 2, dof)
        res = {
            "test": "welch_t",
            "statistic": float(t),
            "p_value": float(p),
            "p_mannwhitney": float(p_mw),
            "effect": _cohens_d(a, b),
            "effect_name": "cohens_d",
            "diff": diff,
            "diff_lo": diff - h,
            "diff_hi": diff + h,
            f"mean[{groups[0]}]": float(np.mean(a)),
            f"mean[{groups[1]}]": float(np.mean(b)),
        }
    elif numeric and len(groups) > 2:
        samples = [d.loc[d[group] == g, value].to_numpy() for g in groups]
        hstat, p = _ss.kruskal(*samples)
        res = {
            "test": "kruskal",
            "statistic": float(hstat),
            "p_value": float(p),
            "effect": float("nan"),
            "effect_name": "n/a",
            "n_groups": len(groups),
        }
    else:
        table = pd.crosstab(d[value], d[group])
        chi2, p, dof, _ = _ss.chi2_contingency(table)
        n = table.to_numpy().sum()
        cramers_v = np.sqrt(chi2 / (n * (min(table.shape) - 1)))
        res = {
            "test": "chi2",
            "statistic": float(chi2),
            "p_value": float(p),
            "effect": float(cramers_v),
            "effect_name": "cramers_v",
            "dof": int(dof),
        }

    res["significant"] = res["p_value"] < (1 - confidence)
    res["verdict"] = (
        f"significant at {int(confidence * 100)}% (p={res['p_value']:.3g})"
        if res["significant"]
        else f"not significant (p={res['p_value']:.3g})"
    )
    return pd.DataFrame([res])
