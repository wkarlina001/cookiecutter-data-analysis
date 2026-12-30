---
description: Run a structured exploratory data analysis on a dataset
argument-hint: <dataset path or name under data/>
---

Run a structured EDA on `$ARGUMENTS` (if empty, list datasets under `data/` and ask which one).

Delegate the heavy lifting to the **data-explorer** agent, then summarize for me. Cover:

1. **Overview** — shape, dtypes, memory, sample rows.
2. **Per-column profile** — missingness %, cardinality, summary stats, anomalies (constants, impossible values, high-card IDs).
3. **Target** (ask which column, if any) — balance/distribution and relationship to key features.
4. **Quality issues** — duplicates, inconsistent categories, outliers, date coverage. Quantify each.
5. **Leakage watchlist** — features that may encode the target or future info.
6. **Next steps** — prioritized recommendations for cleaning and feature work.

Save charts via `{{ cookiecutter.package_name }}.visualization.save_fig` into `reports/figures/` and write a short EDA summary to `reports/eda-<dataset>.md`. Never modify `data/raw/`.
