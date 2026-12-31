"""Save/load models together with metadata for reproducibility."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import joblib

from {{ cookiecutter.package_name }}.config import MODELS_DIR
from {{ cookiecutter.package_name }}.utils import get_logger

logger = get_logger(__name__)


def save_model(model: Any, name: str, metadata: dict | None = None, track: bool = False) -> Path:
    """Persist a model to models/<name>.joblib plus a <name>.json sidecar.

    metadata should capture everything needed to reproduce: data version,
    feature list, hyperparameters, CV scores, git commit, etc.

    Set ``track=True`` (inside a ``tracking.start_run(...)`` block) to also log the
    model and metadata to the active MLflow run. No-op without MLflow.
    """
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    model_path = MODELS_DIR / f"{name}.joblib"
    joblib.dump(model, model_path)

    meta = {
        "name": name,
        "saved_at": datetime.now(UTC).isoformat(),
        **(metadata or {}),
    }
    meta_path = MODELS_DIR / f"{name}.json"
    meta_path.write_text(json.dumps(meta, indent=2, default=str))
    logger.info("Saved model '%s' + metadata", name)

    if track:
        from {{ cookiecutter.package_name }}.models import tracking

        if tracking.is_enabled() and tracking.active_run() is None:
            logger.warning(
                "save_model(track=True) but no active MLflow run; "
                "wrap the call in tracking.start_run(...)."
            )
        else:
            tracking.log_model(model, name)
            tracking.log_params(
                {
                    k: v
                    for k, v in (metadata or {}).items()
                    if isinstance(v, str | int | float | bool)
                }
            )
            tracking.log_artifact(meta_path)
    return model_path


def load_model(name: str) -> tuple[Any, dict]:
    """Load a model and its metadata sidecar."""
    model = joblib.load(MODELS_DIR / f"{name}.joblib")
    meta_path = MODELS_DIR / f"{name}.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    return model, meta
