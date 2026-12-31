"""The tracking helpers must be safe to call whether or not MLflow is installed."""

import pandas as pd

from {{ cookiecutter.package_name }}.models import tracking


def test_tracking_is_noop_safe(tmp_path, monkeypatch):
    # Keep any real MLflow runs inside the temp dir (sqlite backend; MLflow 3.x
    # rejects the legacy file store).
    monkeypatch.setenv("MLFLOW_TRACKING_URI", f"sqlite:///{tmp_path}/mlflow.db")
    monkeypatch.chdir(tmp_path)

    # None of these should raise, with or without MLflow present.
    with tracking.start_run(run_name="test", experiment="unit") as run:
        tracking.log_params({"alpha": 1, "model": "dummy"})
        tracking.log_metrics({"score": 0.5, "skipped": None})
        tracking.log_metric("single", 0.9)
        tracking.log_cv_result(
            pd.DataFrame(
                [
                    {"estimator": "baseline", "mean": 0.5, "std": 0.0},
                    {"estimator": "model", "mean": 0.8, "std": 0.02},
                ]
            )
        )

    assert isinstance(tracking.is_enabled(), bool)
    # When MLflow is installed, a run was actually created and then closed.
    if tracking.is_enabled():
        assert run is not None
        assert tracking.active_run() is None
    else:
        assert run is None
