"""Central configuration: paths, seeds, and environment.

Import paths from here rather than hardcoding them anywhere else.

    from {{ cookiecutter.package_name }}.config import RAW_DIR, PROCESSED_DIR, SEED
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# Load .env from the project root if present.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

# ---- Reproducibility ----
SEED = int(os.getenv("RANDOM_SEED", "42"))

# ---- Data directories ----
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
INTERIM_DIR = DATA_DIR / "interim"
PROCESSED_DIR = DATA_DIR / "processed"
EXTERNAL_DIR = DATA_DIR / "external"

# ---- Output directories ----
MODELS_DIR = PROJECT_ROOT / "models"
REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
EXPERIMENTS_DIR = REPORTS_DIR / "experiments"

# ---- Misc ----
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")


def ensure_dirs() -> None:
    """Create all project output directories if they don't exist."""
    for d in (
        RAW_DIR,
        INTERIM_DIR,
        PROCESSED_DIR,
        EXTERNAL_DIR,
        MODELS_DIR,
        FIGURES_DIR,
        EXPERIMENTS_DIR,
    ):
        d.mkdir(parents=True, exist_ok=True)


def seed_everything(seed: int = SEED) -> None:
    """Seed Python, NumPy (and torch if available) for reproducibility."""
    import random

    random.seed(seed)
    os.environ["PYTHONHASHSEED"] = str(seed)
    try:
        import numpy as np

        np.random.seed(seed)
    except ImportError:
        pass
    try:
        import torch

        torch.manual_seed(seed)
    except ImportError:
        pass
