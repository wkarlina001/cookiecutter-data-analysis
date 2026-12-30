"""Save/load models together with metadata for reproducibility."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib

from {{ cookiecutter.package_name }}.config import MODELS_DIR
from {{ cookiecutter.package_name }}.utils import get_logger

logger = get_logger(__name__)


def save_model(model: Any, name: str, metadata: dict | None = None) -> Path:
    """Persist a model to models/<name>.joblib plus a <name>.json sidecar.

    metadata should capture everything needed to reproduce: data version,
    feature list, hyperparameters, CV scores, git commit, etc.
    """
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    model_path = MODELS_DIR / f"{name}.joblib"
    joblib.dump(model, model_path)

    meta = {
        "name": name,
        "saved_at": datetime.now(timezone.utc).isoformat(),
        **(metadata or {}),
    }
    (MODELS_DIR / f"{name}.json").write_text(json.dumps(meta, indent=2, default=str))
    logger.info("Saved model '%s' + metadata", name)
    return model_path


def load_model(name: str) -> tuple[Any, dict]:
    """Load a model and its metadata sidecar."""
    model = joblib.load(MODELS_DIR / f"{name}.joblib")
    meta_path = MODELS_DIR / f"{name}.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    return model, meta
