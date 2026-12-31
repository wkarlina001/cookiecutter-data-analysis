"""Example data contract using pandera (requires the `validate` extra).

A contract states your assumptions about the data as code: types, ranges, allowed
categories, nullability, uniqueness. Validate on load so bad data fails loudly and
early instead of silently corrupting downstream results.

    pip install -e ".[validate]"
    from {{ cookiecutter.package_name }}.validation.schema import EXAMPLE_SCHEMA, validate
    df = validate(df, EXAMPLE_SCHEMA)   # raises on violations (collects all of them)

Replace EXAMPLE_SCHEMA with a schema for your real dataset.
"""

from __future__ import annotations

import pandas as pd

try:
    import pandera.pandas as pa
    from pandera.pandas import Check, Column, DataFrameSchema
except ImportError:  # pragma: no cover  -- older pandera
    import pandera as pa
    from pandera import Check, Column, DataFrameSchema


# Contract for the synthetic example dataset (see data/make_dataset.py).
EXAMPLE_SCHEMA = DataFrameSchema(
    {
        "customer_id": Column(str, unique=True),
        "signup_date": Column("datetime64[ns]", nullable=True, coerce=True),
        "contract_type": Column(str, Check.isin(["month-to-month", "one-year", "two-year"])),
        "payment_method": Column(str),
        "region": Column(str, nullable=True),
        "has_internet": Column(str, Check.isin(["yes", "no"])),
        "tenure_months": Column(int, Check.in_range(0, 120)),
        "monthly_charges": Column(float, Check.in_range(0, 1000)),
        "total_charges": Column(float, Check.ge(0), nullable=True),
        "num_support_tickets": Column(int, Check.ge(0)),
        "churned": Column(int, Check.isin([0, 1])),
    },
    strict=False,   # allow extra columns
    coerce=True,
)


def validate(df: pd.DataFrame, schema: DataFrameSchema = EXAMPLE_SCHEMA) -> pd.DataFrame:
    """Validate a DataFrame against a schema, collecting ALL errors (lazy=True)."""
    return schema.validate(df, lazy=True)
