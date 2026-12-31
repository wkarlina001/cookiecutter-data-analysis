"""FastAPI serving test. Skipped unless the serve-api extra (fastapi + httpx) is installed."""

import joblib
import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")  # required by Starlette's TestClient

from fastapi.testclient import TestClient  # noqa: E402

from {{ cookiecutter.package_name }}.data.make_dataset import TARGET, generate  # noqa: E402
from {{ cookiecutter.package_name }}.features.build import (  # noqa: E402
    infer_column_types,
    make_preprocessor,
)


def _train_tiny(path):
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline

    df = generate(n=300, seed=0)
    X = df.drop(columns=[TARGET, "customer_id", "signup_date"])
    y = df[TARGET]
    num, cat = infer_column_types(X)
    pipe = Pipeline(
        [("pre", make_preprocessor(num, cat)), ("clf", LogisticRegression(max_iter=1000))]
    ).fit(X, y)
    joblib.dump(pipe, path)


def _client(tmp_path, monkeypatch):
    model_path = tmp_path / "churn.joblib"
    _train_tiny(model_path)
    monkeypatch.setenv("MODEL_PATH", str(model_path))
    from {{ cookiecutter.package_name }}.serve import app as appmod

    appmod._reset()  # reload the model under the test's MODEL_PATH
    return TestClient(appmod.app)


def test_health_and_predict(tmp_path, monkeypatch):
    client = _client(tmp_path, monkeypatch)

    assert client.get("/health").json() == {"status": "ok", "model_loaded": True}

    payload = {
        "records": [
            {"contract_type": "month-to-month", "payment_method": "e-check", "region": "north",
             "has_internet": "yes", "tenure_months": 3, "monthly_charges": 95.0,
             "total_charges": 285.0, "num_support_tickets": 4}
        ]
    }
    r = client.post("/predict", json=payload)
    assert r.status_code == 200
    body = r.json()
    assert body["predictions"][0] in (0, 1)
    assert len(body["probabilities"]) == 1


def test_invalid_payload_is_rejected(tmp_path, monkeypatch):
    client = _client(tmp_path, monkeypatch)
    # tenure_months must be >= 0 — Pydantic should return 422
    bad = {"records": [{"contract_type": "x", "payment_method": "y", "has_internet": "no",
                        "tenure_months": -5, "monthly_charges": 10.0, "num_support_tickets": 0}]}
    assert client.post("/predict", json=bad).status_code == 422
