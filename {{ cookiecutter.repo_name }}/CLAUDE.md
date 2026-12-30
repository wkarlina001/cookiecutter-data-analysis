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
make setup        # create venv + install deps (incl. dev + pre-commit)
make lint         # ruff + format check
make format       # auto-format (ruff)
make test         # pytest
make eda          # launch Jupyter Lab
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

## Specialized Agents

Delegate focused work to these subagents (in `.claude/agents/`):

- **data-explorer** — profiling, EDA, data-quality checks.
- **feature-engineer** — designing/implementing feature transforms with leakage checks.
- **model-builder** — training, tuning, validation, experiment design.
- **report-writer** — turning results into clear written analysis for stakeholders.

## Slash Commands

- `/init-project` — scaffold a fresh project from this template (rename package, set metadata).
- `/eda <dataset>` — structured exploratory data analysis.
- `/new-experiment <name>` — create a tracked experiment entry.
- `/data-quality <dataset>` — run a data-quality audit.
- `/report` — draft a stakeholder report from current findings.

## Gotchas / Anti-patterns to Avoid

- Target leakage (features computed using the target or future information).
- Evaluating on data seen during feature selection / tuning.
- Imputing/scaling with statistics computed over the full dataset before the train/test split.
- Reporting a single metric without a baseline or variance.
- Mutating `data/raw/`.
