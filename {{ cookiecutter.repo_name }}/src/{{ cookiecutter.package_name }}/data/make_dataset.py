"""Generate a small, reproducible **synthetic** example dataset.

This exists so a freshly generated project has something to run immediately,
without committing any data to git (raw data stays gitignored and regenerable).
Replace this with your real data loading once you have a dataset.

The data mimics a customer-churn problem: mixed numeric/categorical features,
some missingness, an ID column (that should be dropped), and a learnable signal.

    python -m {{ cookiecutter.package_name }}.data.make_dataset   # writes data/raw/example.csv
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from {{ cookiecutter.package_name }}.config import RAW_DIR, SEED
from {{ cookiecutter.package_name }}.utils import get_logger

logger = get_logger(__name__)

TARGET = "churned"
DEFAULT_FILENAME = "example.csv"


def generate(n: int = 2000, seed: int = SEED) -> pd.DataFrame:
    """Return a synthetic churn dataset with a learnable (but noisy) signal."""
    rng = np.random.default_rng(seed)

    contract = rng.choice(
        ["month-to-month", "one-year", "two-year"],
        size=n,
        p=[0.55, 0.25, 0.20],
    )
    payment = rng.choice(
        ["card", "bank-transfer", "e-check", "mailed-check"],
        size=n,
        p=[0.35, 0.25, 0.25, 0.15],
    )
    region = rng.choice(["north", "south", "east", "west"], size=n)

    tenure_months = rng.integers(1, 72, size=n)
    monthly_charges = np.round(rng.normal(70, 25, size=n).clip(15, 150), 2)
    total_charges = np.round(monthly_charges * tenure_months * rng.uniform(0.9, 1.1, n), 2)
    num_support_tickets = rng.poisson(1.2, size=n)
    has_internet = rng.choice(["yes", "no"], size=n, p=[0.8, 0.2])

    # --- Latent churn signal ---------------------------------------------
    logit = (
        -1.2
        + 1.4 * (contract == "month-to-month")
        - 0.9 * (contract == "two-year")
        + 0.03 * (monthly_charges - 70)
        - 0.04 * (tenure_months - 36)
        + 0.35 * num_support_tickets
        + 0.4 * (payment == "e-check")
    )
    prob = 1 / (1 + np.exp(-logit))
    churned = (rng.uniform(size=n) < prob).astype(int)

    df = pd.DataFrame(
        {
            "customer_id": [f"C{idx:05d}" for idx in range(n)],
            "signup_date": pd.Timestamp("2021-01-01") + pd.to_timedelta(
                rng.integers(0, 1000, size=n), unit="D"
            ),
            "contract_type": contract,
            "payment_method": payment,
            "region": region,
            "has_internet": has_internet,
            "tenure_months": tenure_months,
            "monthly_charges": monthly_charges,
            "total_charges": total_charges,
            "num_support_tickets": num_support_tickets,
            TARGET: churned,
        }
    )

    # Inject realistic missingness so EDA/cleaning has something to find.
    miss_idx = rng.choice(n, size=int(0.04 * n), replace=False)
    df.loc[miss_idx, "total_charges"] = np.nan
    miss_region = rng.choice(n, size=int(0.02 * n), replace=False)
    df.loc[miss_region, "region"] = np.nan

    return df


def write_example(filename: str = DEFAULT_FILENAME, n: int = 2000, seed: int = SEED) -> Path:
    """Generate the example dataset and write it to data/raw/."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    df = generate(n=n, seed=seed)
    path = RAW_DIR / filename
    df.to_csv(path, index=False)
    logger.info(
        "Wrote synthetic example to %s (%d rows, churn rate %.1f%%)",
        path,
        len(df),
        100 * df[TARGET].mean(),
    )
    return path


if __name__ == "__main__":
    write_example()
