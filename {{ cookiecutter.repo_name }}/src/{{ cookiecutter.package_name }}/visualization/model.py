"""Model-evaluation plots. Each optionally saves to reports/figures/ via `save=`.

from {{ cookiecutter.package_name }}.visualization import model as mviz
mviz.plot_roc(y_test, y_proba, save="roc")
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np

from {{ cookiecutter.package_name }}.visualization.palette import CATEGORICAL, GREY, SEQUENTIAL_CMAP
from {{ cookiecutter.package_name }}.visualization.plots import save_fig


def _maybe_save(name):
    if name:
        save_fig(name)


def plot_roc(y_true, y_score, save: str | None = None):
    from sklearn.metrics import RocCurveDisplay, roc_auc_score

    fig, ax = plt.subplots(figsize=(5, 5))
    RocCurveDisplay.from_predictions(y_true, y_score, ax=ax, color=CATEGORICAL[0])
    ax.plot([0, 1], [0, 1], "--", color=GREY, linewidth=1)
    ax.set_title(f"ROC (AUC = {roc_auc_score(y_true, y_score):.3f})")
    _maybe_save(save)
    return ax


def plot_pr(y_true, y_score, save: str | None = None):
    from sklearn.metrics import PrecisionRecallDisplay, average_precision_score

    fig, ax = plt.subplots(figsize=(5, 5))
    PrecisionRecallDisplay.from_predictions(y_true, y_score, ax=ax, color=CATEGORICAL[1])
    ax.set_title(f"Precision-Recall (AP = {average_precision_score(y_true, y_score):.3f})")
    _maybe_save(save)
    return ax


def plot_confusion(y_true, y_pred, labels=None, normalize=None, save: str | None = None):
    from sklearn.metrics import ConfusionMatrixDisplay

    fig, ax = plt.subplots(figsize=(5, 5))
    ConfusionMatrixDisplay.from_predictions(
        y_true,
        y_pred,
        labels=labels,
        normalize=normalize,
        cmap=SEQUENTIAL_CMAP,
        ax=ax,
        colorbar=False,
    )
    ax.set_title("Confusion matrix")
    _maybe_save(save)
    return ax


def plot_calibration(y_true, y_score, n_bins: int = 10, save: str | None = None):
    from sklearn.calibration import calibration_curve

    prob_true, prob_pred = calibration_curve(y_true, y_score, n_bins=n_bins)
    fig, ax = plt.subplots(figsize=(5, 5))
    ax.plot([0, 1], [0, 1], "--", color=GREY, linewidth=1, label="perfect")
    ax.plot(prob_pred, prob_true, "o-", color=CATEGORICAL[0], label="model")
    ax.set_xlabel("predicted probability")
    ax.set_ylabel("observed frequency")
    ax.set_title("Calibration")
    ax.legend()
    _maybe_save(save)
    return ax


def plot_residuals(y_true, y_pred, save: str | None = None):
    y_true, y_pred = np.asarray(y_true), np.asarray(y_pred)
    resid = y_true - y_pred
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    axes[0].scatter(y_pred, resid, s=8, alpha=0.4, color=CATEGORICAL[0])
    axes[0].axhline(0, color=GREY, linewidth=1)
    axes[0].set_xlabel("predicted")
    axes[0].set_ylabel("residual")
    axes[0].set_title("Residuals vs predicted")
    axes[1].hist(resid, bins=30, color=CATEGORICAL[0])
    axes[1].set_title("Residual distribution")
    _maybe_save(save)
    return fig


def plot_feature_importance(names, importances, top: int = 20, save: str | None = None):
    """Horizontal bar of the top-N feature importances (or |coefficients|)."""
    order = np.argsort(np.abs(importances))[::-1][:top]
    names = np.asarray(names)[order][::-1]
    vals = np.asarray(importances)[order][::-1]
    fig, ax = plt.subplots(figsize=(7, max(2, 0.35 * len(names) + 1)))
    ax.barh(names, vals, color=CATEGORICAL[3])
    ax.set_title(f"Top {len(names)} feature importances")
    _maybe_save(save)
    return ax
