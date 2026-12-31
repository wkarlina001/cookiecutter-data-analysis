# Notebooks

## Start here

Runnable demos that generate their own synthetic data on first run:
{% if cookiecutter.project_type != "analysis" %}
- **`1.0-example-eda.ipynb`** (modelling) — load → profile → target balance → leakage
  watchlist → baseline-vs-model on a churn dataset.
{%- endif %}
{%- if cookiecutter.project_type != "modelling" %}
- **`2.0-trends-and-insights.ipynb`** (analysis) — trend over time → seasonality
  decomposition → segments & drivers → significance testing on a daily-signups dataset.
{%- endif %}

Once you have real data, replace them.

```bash
make example-data   # optional: pre-generate data/raw/example.csv
make eda            # launch Jupyter Lab and open 1.0-example-eda.ipynb
```

## Naming

Exploratory and narrative work. Naming convention:

```
NN.N-initials-short-topic.ipynb
```

- `NN.N` — ordering (`1.0`, `1.1`, `2.0`…). First digit = phase, second = iteration.
- `initials` — author (e.g. `wk`).
- `short-topic` — e.g. `eda`, `feature-ideas`, `model-baseline`.

Example: `1.0-wk-eda.ipynb`, `2.0-wk-baseline-model.ipynb`.

## Conventions

- Start each notebook with:

  ```python
  %load_ext autoreload
  %autoreload 2

  from analysis.config import seed_everything
  from analysis.visualization import set_style
  seed_everything()
  set_style()
  ```

- **Import logic from `src/`** — don't redefine data loading or feature code in the notebook. Once something stabilizes, move it into the package.
- Save figures with `analysis.visualization.save_fig(...)` so they land in `reports/figures/`.
- Keep outputs reproducible: seed randomness, read via `analysis.data.load`.
