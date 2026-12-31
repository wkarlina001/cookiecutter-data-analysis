"""Optional MLflow experiment tracking — a safe no-op when MLflow isn't installed.

Enable it by installing the extra (and optionally pointing at a tracking server):

    pip install -e ".[track]"
    export MLFLOW_TRACKING_URI=...   # optional; defaults to local sqlite:///mlflow.db

Every function here is safe to call unconditionally: when MLflow is unavailable
they do nothing, so your modelling code doesn't branch on whether tracking is on.

    from {{ cookiecutter.package_name }}.models import tracking
    from {{ cookiecutter.package_name }}.models.validate import quick_check
    from {{ cookiecutter.package_name }}.models.persist import save_model

    with tracking.start_run(run_name="exp-001", experiment="churn"):
        res = quick_check(X, y)
        tracking.log_cv_result(res)
        save_model(model, "churn_v1", metadata={...}, track=True)

Then `make mlflow-ui` to browse runs.
"""

from __future__ import annotations

import contextlib
import os

from {{ cookiecutter.package_name }}.utils import get_logger

logger = get_logger(__name__)

try:
    import mlflow as _mlflow
except ImportError:  # MLflow is optional
    _mlflow = None

# MLflow 3.x refuses the legacy ./mlruns file store, so default to a local SQLite
# backend (works on 2.x and 3.x). An explicit MLFLOW_TRACKING_URI always wins.
_DEFAULT_URI = "sqlite:///mlflow.db"


def _apply_uri() -> None:
    if _mlflow:
        _mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI") or _DEFAULT_URI)


def is_enabled() -> bool:
    """True if MLflow is importable (tracking will actually record)."""
    return _mlflow is not None


def active_run():
    """The active MLflow run, or None (also None when MLflow isn't installed)."""
    return _mlflow.active_run() if _mlflow else None


def set_experiment(name: str) -> None:
    if _mlflow:
        _apply_uri()
        _mlflow.set_experiment(name)


@contextlib.contextmanager
def start_run(run_name: str | None = None, experiment: str | None = None, tags: dict | None = None):
    """Context manager for a tracked run. A null context when MLflow is absent."""
    if not _mlflow:
        logger.debug("MLflow not installed; tracking.start_run() is a no-op.")
        yield None
        return
    _apply_uri()
    if experiment:
        _mlflow.set_experiment(experiment)
    with _mlflow.start_run(run_name=run_name, tags=tags) as run:
        yield run


def log_params(params: dict) -> None:
    if _mlflow and params:
        _mlflow.log_params(params)


def log_metrics(metrics: dict) -> None:
    if _mlflow and metrics:
        _mlflow.log_metrics({k: float(v) for k, v in metrics.items() if v is not None})


def log_metric(key: str, value: float) -> None:
    if _mlflow and value is not None:
        _mlflow.log_metric(key, float(value))


def log_artifact(path) -> None:
    if _mlflow:
        _mlflow.log_artifact(str(path))


def log_figure(fig, filename: str) -> None:
    if _mlflow:
        _mlflow.log_figure(fig, filename)


def log_model(model, name: str = "model") -> None:
    """Log a fitted scikit-learn model to the active run (no-op without MLflow).

    Uses cloudpickle to sidestep MLflow 3.x's skops serializer (which rejects
    common sklearn/numpy types), and supports both the new ``name`` and the
    legacy ``artifact_path`` argument.
    """
    if not _mlflow:
        return
    try:
        import mlflow.sklearn

        try:
            mlflow.sklearn.log_model(model, name=name, serialization_format="cloudpickle")
        except TypeError:  # older MLflow uses artifact_path
            mlflow.sklearn.log_model(model, artifact_path=name, serialization_format="cloudpickle")
    except Exception as exc:  # noqa: BLE001 -- never let logging crash a training run
        logger.warning("Could not log model '%s': %s", name, exc)


def log_cv_result(df, prefix: str = "cv") -> None:
    """Log a quick_check / compare_to_baseline result frame as metrics."""
    if not _mlflow:
        return
    for _, row in df.iterrows():
        est = row.get("estimator", "model")
        for col in ("mean", "std", "uplift_vs_baseline"):
            if col in row and row[col] is not None:
                _mlflow.log_metric(f"{prefix}_{est}_{col}", float(row[col]))
