# Example — Churn (modelling track)

Real output from [`notebook.ipynb`](notebook.ipynb), run on the template's synthetic
churn dataset (2,000 customers, 47% churn). Open the notebook to see every cell,
table, and the `quick_check` output inline.

## What the notebook does

1. **Load** synthetic churn data (generated on first run — nothing to download).
2. **Profile** — shape, dtypes, missingness.
3. **Target balance** and **numeric distributions**.
4. **Leakage watchlist** — flag id / date / post-outcome columns.
5. **Baseline vs model** — a leakage-safe `Pipeline` scored against a dummy baseline
   with cross-validated uncertainty (ROC-AUC **0.81 ± 0.01** vs baseline 0.50).
6. **Experiment tracking** — logs params, CV scores, and the model to MLflow (via
   `tracking.start_run` + `save_model(track=True)`); a no-op if MLflow isn't installed.

## Figures

**Target balance**

![Target balance](figures/target_balance.png)

**Numeric distributions**

![Numeric distributions](figures/numeric_distributions.png)

> The model-evaluation plots (ROC, confusion, calibration, feature importance) live
> in `visualization.model` — call them once you've fit a model on your own data.
