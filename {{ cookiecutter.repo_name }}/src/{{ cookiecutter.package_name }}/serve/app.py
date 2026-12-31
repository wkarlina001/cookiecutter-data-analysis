"""Custom FastAPI inference API — full control over endpoints, validation, and docs.

Use this instead of MLflow's model server when you want typed request/response,
your own routes, auth, or extra endpoints. It loads a joblib model saved by
`save_model` / `make train-example` (no MLflow needed at serve time).

    pip install -e ".[serve-api]"
    make train-example      # writes models/churn.joblib
    make serve-api          # http://127.0.0.1:8000  (interactive docs at /docs)

Endpoints: GET /health, GET /model/info, POST /predict. Adapt `CustomerFeatures`
and the endpoints to your own model's features.
"""

from __future__ import annotations

import os
from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from {{ cookiecutter.package_name }}.utils import get_logger

logger = get_logger(__name__)

app = FastAPI(
    title="{{ cookiecutter.package_name }} inference API",
    version="0.1.0",
    description="Churn predictions. Swap the schema and endpoints for your own model.",
)

_cache: dict = {}


def _model_path() -> Path:
    return Path(os.getenv("MODEL_PATH", "models/churn.joblib"))


def _get_model():
    """Load (and cache) the model from MODEL_PATH. Returns None if not trained yet."""
    if "pipe" not in _cache:
        path = _model_path()
        _cache["pipe"] = joblib.load(path) if path.exists() else None
        if _cache["pipe"] is None:
            logger.warning("No model at %s — train it with: make train-example", path)
    return _cache["pipe"]


def _reset() -> None:
    """Clear the cached model (used by tests)."""
    _cache.clear()


# --- Request / response schemas (adapt these to your own features) -----------
class CustomerFeatures(BaseModel):
    contract_type: str = Field(examples=["month-to-month"])
    payment_method: str = Field(examples=["e-check"])
    region: str | None = Field(default=None, examples=["north"])
    has_internet: str = Field(examples=["yes"])
    tenure_months: int = Field(ge=0, examples=[3])
    monthly_charges: float = Field(ge=0, examples=[95.0])
    total_charges: float | None = Field(default=None, examples=[285.0])
    num_support_tickets: int = Field(ge=0, examples=[4])


class PredictRequest(BaseModel):
    records: list[CustomerFeatures]


class PredictResponse(BaseModel):
    predictions: list[int]
    probabilities: list[float] | None = None


# --- Endpoints ---------------------------------------------------------------
@app.get("/health")
def health() -> dict:
    """Liveness + whether a model is loaded."""
    return {"status": "ok", "model_loaded": _get_model() is not None}


@app.get("/model/info")
def model_info() -> dict:
    pipe = _get_model()
    return {
        "model_path": str(_model_path()),
        "loaded": pipe is not None,
        "type": type(pipe).__name__ if pipe is not None else None,
    }


@app.post("/predict", response_model=PredictResponse)
def predict(req: PredictRequest) -> PredictResponse:
    """Predict churn for a batch of customers (preprocessing runs inside the pipeline)."""
    pipe = _get_model()
    if pipe is None:
        raise HTTPException(status_code=503, detail="Model not loaded. Run: make train-example")
    X = pd.DataFrame([r.model_dump() for r in req.records])
    preds = [int(p) for p in pipe.predict(X)]
    probs = None
    if hasattr(pipe, "predict_proba"):
        probs = [round(float(p), 4) for p in pipe.predict_proba(X)[:, 1]]
    return PredictResponse(predictions=preds, probabilities=probs)
