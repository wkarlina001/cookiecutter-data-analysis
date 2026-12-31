# {{ cookiecutter.project_name }}

{% if cookiecutter.github_username -%}
[![CI](https://github.com/{{ cookiecutter.github_username }}/{{ cookiecutter.repo_name }}/actions/workflows/ci.yml/badge.svg)](https://github.com/{{ cookiecutter.github_username }}/{{ cookiecutter.repo_name }}/actions/workflows/ci.yml)
{% else -%}
<!-- CI badge: once this repo is on GitHub, replace USERNAME and uncomment:
[![CI](https://github.com/USERNAME/{{ cookiecutter.repo_name }}/actions/workflows/ci.yml/badge.svg)](https://github.com/USERNAME/{{ cookiecutter.repo_name }}/actions/workflows/ci.yml)
-->
{% endif %}
{{ cookiecutter.description }}

## Quickstart

```bash
make setup            # create venv, install deps, set up pre-commit
cp .env.example .env  # then fill in any credentials
make eda              # launch Jupyter Lab to start exploring
```

## How to actually use this

**The main thing you do is open a notebook and write code. Everything else is optional.**

1. Run `make setup` once, then `make eda` to launch Jupyter.
2. Open the starter notebook — {% if cookiecutter.project_type == "analysis" %}`notebooks/2.0-trends-and-insights.ipynb`{% elif cookiecutter.project_type == "modelling" %}`notebooks/1.0-example-eda.ipynb`{% else %}`notebooks/1.0-example-eda.ipynb` (modelling) or `notebooks/2.0-trends-and-insights.ipynb` (analysis){% endif %}. It runs end-to-end on built-in demo data so you can see the whole workflow.
3. Swap in your own data: drop a file in `data/raw/`, then adapt the notebook.

That's the core loop. The reusable code lives in `src/{{ cookiecutter.package_name }}/` — **import it in your notebooks** (data loading, plots, {% if cookiecutter.project_type != "modelling" %}trends, stats{% else %}validation, models{% endif %}) instead of rewriting it.

### Optional helpers — use them or ignore them

- **Slash commands** — type these *to Claude Code* to have it do a chore for you: {% if cookiecutter.project_type != "modelling" %}`/trends`, `/segment`, `/insight`, {% endif %}`/eda`, `/report`{% if cookiecutter.project_type != "analysis" %}, `/new-experiment`{% endif %}. You never *have* to use them — they just save you typing a request.
- **Agents** — specialist assistants Claude can delegate to (`data-explorer`{% if cookiecutter.project_type != "modelling" %}, `trend-analyst`{% endif %}{% if cookiecutter.project_type != "analysis" %}, `model-builder`{% endif %}, `report-writer`).
{%- if cookiecutter.project_type != "analysis" %}
- **Experiment tracking (MLflow)** — only if you're comparing lots of model versions. Most work doesn't need it; skip it until you do.
{%- endif %}

- **CI** — `.github/workflows/ci.yml` automatically runs `ruff` (lint) + `pytest` on every push to GitHub, so you find out immediately if a change breaks something. Nothing to set up; it runs once the repo is on GitHub.

> Rule of thumb: if you're not sure whether you need one of the optional helpers, you don't. Start with the notebook.

## Project Structure

```
.
├── CLAUDE.md             # Guidance for Claude Code (read this)
├── AGENTS.md             # Cross-tool agent instructions
├── Makefile              # Common commands (setup, lint, test, eda)
├── pyproject.toml        # Dependencies & tool config
├── .env.example          # Template for secrets/config (copy to .env)
├── .claude/              # Claude Code config: agents, commands, settings
├── .github/workflows/    # CI: lint + tests run on every push
├── .mcp.json             # MCP server configuration
├── data/
│   ├── raw/              # Immutable original data (gitignored)
│   ├── interim/          # Intermediate transformed data
│   ├── processed/        # Final, model-ready datasets
│   └── external/         # Third-party / reference data
├── notebooks/            # Jupyter notebooks (NN.N-initials-topic.ipynb)
├── src/
│   └── {{ cookiecutter.package_name }}/   # Importable package
│       ├── config.py     # Paths, constants, seeds
│       ├── data/         # Loading & cleaning
│       ├── features/     # Feature engineering
│       ├── models/       # Training, prediction, evaluation
│       ├── visualization/# Plotting helpers
│       └── utils/        # Shared utilities (logging, io)
├── models/               # Serialized models + metadata (gitignored)
├── reports/
│   ├── figures/          # Generated charts
│   └── experiments/      # Tracked experiment log
├── references/           # Data dictionaries, papers, notes
└── tests/                # pytest tests
```

## Workflow

1. Frame the problem and success metric (see `CLAUDE.md` → Project Overview).
2. Explore the data (`/eda`, the `data-explorer` agent).
3. Build a baseline, then iterate with tracked experiments (`/new-experiment`).
4. Evaluate on a held-out set with honest uncertainty.
5. Communicate results (`/report`, the `report-writer` agent).

See `CLAUDE.md` for coding conventions, golden rules, and the full modelling workflow.
{% if cookiecutter.project_type != "analysis" %}
## Experiment tracking

Experiments are logged two ways that stay in sync via a shared name:

- **Markdown log** — `/new-experiment <name>` writes a record to `reports/experiments/`
  (hypothesis, setup, results, decision).
- **MLflow** (optional) — wrap work in `tracking.start_run(...)` and pass `track=True`
  to `quick_check` / `save_model` to log params, metrics, and the model. Install with
  `pip install -e ".[track]"` (or generate with `include_mlflow=yes`); browse with
  `make mlflow-ui`. Defaults to a local `sqlite:///mlflow.db`; set `MLFLOW_TRACKING_URI`
  to share runs.

```python
from {{ cookiecutter.package_name }}.models import tracking
from {{ cookiecutter.package_name }}.models.validate import quick_check

with tracking.start_run(run_name="001-baseline", experiment="{{ cookiecutter.package_name }}"):
    quick_check(X, y, track=True)
```

## Serving the model

Turn a trained model into an inference API. `make train-example` trains the demo model
and makes it servable both ways. Pick the one that fits:

### Option A — Custom FastAPI app (full control)

Typed request/response, your own routes, auth hooks, and interactive docs at `/docs`.

```bash
pip install -e ".[serve-api]"
make train-example   # writes models/churn.joblib
make serve-api       # http://127.0.0.1:8000  (open /docs to click-test)
make docker-build && make docker-run   # containerize (uses the Dockerfile)
```

```bash
curl -X POST http://127.0.0.1:8000/predict \
  -H 'Content-Type: application/json' \
  -d '{"records": [
        {"contract_type": "month-to-month", "payment_method": "e-check",
         "region": "north", "has_internet": "yes", "tenure_months": 3,
         "monthly_charges": 95.0, "total_charges": 285.0, "num_support_tickets": 4}
      ]}'
# -> {"predictions": [1], "probabilities": [0.78]}
```

Edit `serve/app.py` to change the schema (`CustomerFeatures`), add endpoints, or add auth.

### Option B — MLflow model server (zero code)

MLflow gives you the server; you just register and serve. Standard `/invocations` shape.

```bash
pip install -e ".[serve]"
make serve           # http://127.0.0.1:8000 (GET /ping, POST /invocations)
make docker-serve    # mlflow build-docker + run
```

```bash
curl -X POST http://127.0.0.1:8000/invocations \
  -H 'Content-Type: application/json' \
  -d '{"dataframe_records": [ { ...same features... } ]}'
# -> {"predictions": [1]}
```

Point at your own model with `make serve MODEL=models:/<name>/latest`.

| | FastAPI (A) | MLflow (B) |
|---|---|---|
| Custom routes / response shape | ✅ | ❌ (`/invocations` only) |
| Typed validation + Swagger `/docs` | ✅ | ❌ |
| Auth / middleware | ✅ (add it) | ❌ |
| Zero code to write | ❌ | ✅ |
| Model versioning built in | ❌ (use a path) | ✅ (registry) |
{% endif %}
---
_Generated from the [cookiecutter-data-analysis](../) template._
