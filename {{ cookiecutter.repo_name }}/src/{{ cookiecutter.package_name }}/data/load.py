"""Data loading helpers. Keep all raw reads behind functions here so paths and
parsing live in one place.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from {{ cookiecutter.package_name }}.config import PROCESSED_DIR, RAW_DIR
from {{ cookiecutter.package_name }}.utils import get_logger

logger = get_logger(__name__)


def load_raw(filename: str, **read_kwargs) -> pd.DataFrame:
    """Load a file from data/raw/. Supports .csv and .parquet by extension."""
    path = RAW_DIR / filename
    df = _read(path, **read_kwargs)
    logger.info("Loaded raw %s: %d rows x %d cols", filename, len(df), df.shape[1])
    return df


def load_processed(filename: str, **read_kwargs) -> pd.DataFrame:
    """Load a model-ready dataset from data/processed/."""
    path = PROCESSED_DIR / filename
    df = _read(path, **read_kwargs)
    logger.info("Loaded processed %s: %d rows x %d cols", filename, len(df), df.shape[1])
    return df


def save_processed(df: pd.DataFrame, filename: str) -> Path:
    """Write a dataset to data/processed/ (parquet preferred)."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    path = PROCESSED_DIR / filename
    if path.suffix == ".parquet":
        df.to_parquet(path, index=False)
    elif path.suffix == ".csv":
        df.to_csv(path, index=False)
    else:
        raise ValueError(f"Unsupported extension: {path.suffix}")
    logger.info("Saved %s: %d rows", filename, len(df))
    return path


def _read(path: Path, **kwargs) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"{path} not found. Did you place the data there?")
    if path.suffix == ".csv":
        return pd.read_csv(path, **kwargs)
    if path.suffix == ".parquet":
        return pd.read_parquet(path, **kwargs)
    raise ValueError(f"Unsupported extension: {path.suffix}")
