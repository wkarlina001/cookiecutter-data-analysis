# CLAUDE.md

Guidance for Claude Code when working in this repository. This is a **reusable template** for data analysis and modelling projects.

> When you start a new project from this template, run `/init-project` (or ask Claude to "initialize this project"), then update the **Project Overview** section below.

---

## Project Overview

<!-- FILL THIS IN PER PROJECT -->
- **Goal:** _What question are we answering / what are we predicting?_
- **Stakeholder / audience:** _Who consumes the output?_
- **Success metric:** _e.g. RMSE < X, AUC > Y, business KPI._
- **Data sources:** _Where does the data come from? Refresh cadence?_
- **Status:** `scaffolding | eda | modelling | evaluation | shipped`

---

## Golden Rules

1. **Never commit data or secrets.** Everything under `data/`, `models/*.pkl`, and `.env` is gitignored. Keep it that way.
2. **Raw data is immutable.** Never edit files in `data/raw/`. Derive everything else from it reproducibly.
3. **Reproducibility first.** Any result (figure, table, model) must be regenerable by running code — not by manual steps. Seed every random process (`src/{{ cookiecutter.package_name }}/config.py:SEED`).
4. **Notebooks explore; modules persist.** Prototype in `notebooks/`, but once logic is stable, refactor it into `src/`. Notebooks should import from `src/`, not redefine logic.
5. **No silent data loss.** When filtering, dropping NaNs, or deduping, log how many rows changed and why.
6. **State uncertainty honestly.** Report confidence intervals / validation variance, not just point estimates. Call out leakage risks and distribution shift.

## Environment & Commands

Project uses a Python virtual environment. Prefer the `Makefile` targets:

```bash
make setup        # create venv + install deps (dev + validate) + pre-commit
make lint         # ruff + format check
make format       # auto-format (ruff)
make test         # pytest
make check        # fast gate: lint + test (+ data contracts) — run before committing
make eda          # launch Jupyter Lab
make profile DATA=example.csv   # automated EDA HTML report (needs .[viz])
make example-data # (re)generate the synthetic example dataset
make clean        # remove caches / interim artifacts
```

If `make` is unavailable, the equivalents live in `pyproject.toml` / `Makefile`.

## Repository Layout

```
data/           raw (immutable) → interim → processed → external. All gitignored.
notebooks/      Exploratory work. Name NN.N-initials-topic.ipynb (e.g. 1.0-wk-eda.ipynb).
src/{{ cookiecutter.package_name }}/      Importable package: config, data, features, models, visualization, utils.
models/         Serialized models + metadata. Gitignored (use DVC/registry for versioning).
reports/        Generated analyses; reports/figures/ for exported charts.
references/      Data dictionaries, manuals, papers, notes.
tests/          pytest tests mirroring src/ layout.
```

## Coding Conventions

- **Python ≥ 3.10.** Type-hint function signatures. Prefer pure functions for transforms.
- **Formatter/linter:** `ruff` (config in `pyproject.toml`). Run `make format` before committing.
- **Data loading** goes through `src/{{ cookiecutter.package_name }}/data/`; **feature logic** through `src/{{ cookiecutter.package_name }}/features/`. Don't scatter `pd.read_csv` across notebooks.
- **Paths:** use `src/{{ cookiecutter.package_name }}/config.py` constants (`RAW_DIR`, `PROCESSED_DIR`, …), never hardcoded absolute paths.
- **Config/secrets:** read from environment (`.env`, see `.env.example`). Never hardcode credentials or API keys.
- **Logging over print** in `src/`. `print` is fine in notebooks.

## Modelling Workflow

1. **Frame** the problem + metric before touching models. Write it in the Project Overview above.
2. **EDA** — understand distributions, missingness, leakage, target balance. Use `/eda`.
3. **Baseline first** — a trivial model (mean/mode/logistic) to beat. Never skip this.
4. **Validation strategy** chosen *before* modelling (time-split for temporal data, grouped CV for clustered data). Guard against leakage.
5. **Iterate** features → model → evaluate. One change per experiment; track it (`/new-experiment`).
6. **Evaluate** on a held-out set only once, at the end. Report with uncertainty.
7. **Communicate** — `/report` turns findings into a stakeholder-ready summary.

{% if cookiecutter.project_type == "both" -%}
## Two Tracks

This template supports both kinds of work. Pick per task; they share structure, config, palette, and reporting.

- **Analysis / insight** — understand and explain: trends, segments, drivers, "is this real?". Tools in `{{ cookiecutter.package_name }}.analysis` + `visualization.trends`. Agent: `trend-analyst`. Commands: `/trends`, `/segment`, `/insight`.
- **Modelling / prediction** — predict an outcome. Tools in `{{ cookiecutter.package_name }}.models` + `visualization.model`. Agents: `feature-engineer`, `model-builder`. Commands: `/new-experiment`.
{%- elif cookiecutter.project_type == "analysis" -%}
## Focus: Analysis / Insight

This project is trimmed to the analysis track — understand and explain data: trends, segments, drivers, significance. Tools in `{{ cookiecutter.package_name }}.analysis` + `visualization.trends`. Agent: `trend-analyst`. Commands: `/trends`, `/segment`, `/insight`.
{%- else -%}
## Focus: Modelling / Prediction

This project is trimmed to the modelling track — predict an outcome. Tools in `{{ cookiecutter.package_name }}.models` + `visualization.model`. Agents: `feature-engineer`, `model-builder`. Commands: `/new-experiment`.
{%- endif %}

## Specialized Agents

Delegate focused work to these subagents (in `.claude/agents/`):

- **data-explorer** — profiling, EDA, data-quality checks.
{% if cookiecutter.project_type != "modelling" -%}
- **trend-analyst** — trends, segmentation, cohorts, significance testing (insight work).
{% endif -%}
{% if cookiecutter.project_type != "analysis" -%}
- **feature-engineer** — designing/implementing feature transforms with leakage checks.
- **model-builder** — training, tuning, validation, experiment design.
{% endif -%}
- **report-writer** — turning results into clear written analysis for stakeholders.

## Slash Commands

- `/init-project` — scaffold a fresh project from this template (rename package, set metadata).
- `/eda <dataset>` — structured exploratory data analysis.
- `/data-quality <dataset>` — run a data-quality audit.
{% if cookiecutter.project_type != "modelling" -%}
- `/trends <dataset>` — trends over time (growth, seasonality, decomposition).
- `/segment <dataset>` — break a metric down by segment; find what drives a change.
- `/insight <dataset>` — test whether a difference/relationship is statistically real.
{% endif -%}
{% if cookiecutter.project_type != "analysis" -%}
- `/new-experiment <name>` — create a tracked modelling experiment entry.
{% endif -%}
- `/report` — draft a stakeholder report from current findings.

## Built-in Helpers (use these, don't reinvent)
{% if cookiecutter.project_type != "modelling" %}
**Analysis / insight:**
- **Trends** — `{{ cookiecutter.package_name }}.analysis.trends`: `to_timeseries`, `rolling`, `period_over_period`, `growth_rate`, `cagr`, `decompose` (trend/seasonal/resid). Plot with `visualization.trends`.
- **Segments & drivers** — `{{ cookiecutter.package_name }}.analysis.segments`: `segment_summary` (share + index vs average), `cohort_retention`, `top_movers` (contribution to a change, sums to 100%).
- **Significance** — `{{ cookiecutter.package_name }}.analysis.stats`: `compare_groups` (auto t-test/Mann-Whitney/chi-square + effect size), `mean_ci`, `proportion_ci`, `correlation_ci`. Every insight should carry uncertainty.
- Example data: `make example-timeseries` (daily signups with trend + seasonality).
{% endif %}{% if cookiecutter.project_type != "analysis" %}
**Modelling / prediction:**
- **Fast sanity check** — `{{ cookiecutter.package_name }}.models.validate.quick_check(X, y)` runs a leakage-safe baseline-vs-model under the right CV and returns metrics with uncertainty. Use it to confirm there's signal *before* investing in heavy modelling.
- **Leakage detection** — `validate.sniff_leakage(X, y)` flags any feature that predicts the target suspiciously well on its own. Run it whenever results look too good.
- **Drift** — `validate.check_drift(train, test)` (KS / PSI per column).
- **Model plots** — `{{ cookiecutter.package_name }}.visualization.model` (ROC/PR, confusion, calibration, residuals, feature importance).
- **Experiment tracking (optional)** — `{{ cookiecutter.package_name }}.models.tracking`: wrap work in `with tracking.start_run(run_name=..., experiment=...)` and call `log_params` / `log_metrics` / `log_cv_result` / `log_model`; or pass `track=True` to `quick_check` / `save_model`. A no-op unless MLflow is installed (`.[track]` or `include_mlflow=yes`). Browse runs with `make mlflow-ui`.
- **Serving (optional)** — `make train-example` saves `models/churn.joblib` and (if MLflow present) registers the model. Two serving paths: **FastAPI** `{{ cookiecutter.package_name }}.serve.app` (custom routes, typed `/predict`, Swagger `/docs`, auth-ready — `make serve-api`, `make docker-build`/`docker-run`, needs `.[serve-api]`) or **MLflow** (`/invocations`, zero code — `make serve`, `make docker-serve`, needs `.[serve]`). Edit `serve/app.py` to change the schema or add endpoints.
{% endif %}
**Both tracks:**
- **EDA plots** — `{{ cookiecutter.package_name }}.visualization.eda` (missingness, distributions, categorical counts, correlation, target relationships). Colorblind-safe, auto-saved to `reports/figures/` via `save=`.
- **Automated profile** — `make profile DATA=<file>` for a one-shot HTML EDA report.
- **Data contracts** — declare expectations in `{{ cookiecutter.package_name }}.validation.schema` (pandera); validate on load so bad data fails fast.

## Gotchas / Anti-patterns to Avoid

- Target leakage (features computed using the target or future information).
- Evaluating on data seen during feature selection / tuning.
- Imputing/scaling with statistics computed over the full dataset before the train/test split.
- Reporting a single metric without a baseline or variance.
- Mutating `data/raw/`.
