"""Serving test: train + register, then load via the registry and predict.

Verifies the full serving artifact path (log -> register -> load -> predict)
without starting an HTTP server. Skipped if MLflow isn't installed.
"""

import pytest

pytest.importorskip("mlflow")


def test_train_register_and_predict(tmp_path, monkeypatch):
    # Isolate MLflow's store in a temp sqlite db (registry needs a DB backend).
    monkeypatch.setenv("MLFLOW_TRACKING_URI", f"sqlite:///{tmp_path}/mlflow.db")
    monkeypatch.chdir(tmp_path)

    from {{ cookiecutter.package_name }}.data.make_dataset import TARGET, generate
    from {{ cookiecutter.package_name }}.serve.train_example import (
        DROP_COLS,
        REGISTERED_MODEL,
        train_and_register,
    )

    name = train_and_register()
    assert name == REGISTERED_MODEL

    import mlflow.pyfunc

    model = mlflow.pyfunc.load_model(f"models:/{name}/latest")
    X = generate(n=5, seed=1).drop(columns=[TARGET, *DROP_COLS])
    preds = model.predict(X)
    assert len(preds) == 5
