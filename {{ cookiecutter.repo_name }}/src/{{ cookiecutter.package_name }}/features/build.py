"""Feature construction.

Rule: any statistic used to transform features (means, scalers, encoders,
imputation values) must be computed on the TRAINING split only, then applied to
validation/test. Prefer scikit-learn Pipelines / ColumnTransformers so this is
enforced automatically rather than by hand.
"""

from __future__ import annotations

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def make_preprocessor(
    numeric_cols: list[str],
    categorical_cols: list[str],
) -> ColumnTransformer:
    """Build a leakage-safe preprocessing ColumnTransformer.

    Fit it inside a Pipeline (or on the training split only) so imputation and
    scaling statistics never see the test data.
    """
    numeric = Pipeline(
        steps=[
            ("impute", SimpleImputer(strategy="median")),
            ("scale", StandardScaler()),
        ]
    )
    categorical = Pipeline(
        steps=[
            ("impute", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("num", numeric, numeric_cols),
            ("cat", categorical, categorical_cols),
        ],
        remainder="drop",
    )


def infer_column_types(
    df: pd.DataFrame, target: str | None = None
) -> tuple[list[str], list[str]]:
    """Best-effort split of columns into (numeric, categorical), excluding target."""
    cols = [c for c in df.columns if c != target]
    numeric = df[cols].select_dtypes(include="number").columns.tolist()
    categorical = [c for c in cols if c not in numeric]
    return numeric, categorical
