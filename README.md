# cookiecutter-data-analysis

A reusable [Cookiecutter](https://cookiecutter.readthedocs.io/) template for data
analysis & modelling projects, wired for **Claude Code** — custom agents, slash
commands, MCP config, and an opinionated, reproducible project structure.

## Usage

Install cookiecutter once (pipx keeps it isolated):

```bash
pipx install cookiecutter        # or: pip install --user cookiecutter
```

Generate a new project:

```bash
cookiecutter /Users/wiwikkarlina/Documents/claude_template
```

You'll be prompted for:

| Prompt | Example | Notes |
|--------|---------|-------|
| `project_name` | `Customer Churn` | Human-readable name |
| `repo_name` | `customer-churn` | Folder name (auto-derived, editable) |
| `package_name` | `customer_churn` | Import name (auto-derived, editable) |
| `author_name` / `author_email` | | Written into `pyproject.toml` |
| `github_username` | `wkarlina001` | Optional — bakes a working CI badge into the README (blank = skip) |
| `description` | | One-liner |
| `project_type` | `both` | `both`, `analysis` (trends/insights only), or `modelling` (prediction only) — trims the project to that track |
| `python_version` | `3.11` | Sets `requires-python`, ruff, mypy |
| `include_xgboost_lightgbm` | `yes`/`no` | Gradient-boosting deps |
| `include_mlflow` | `no`/`yes` | Experiment tracking |
| `include_pytorch` | `no`/`yes` | Deep learning |
| `init_git_repo` | `yes`/`no` | `git init` + first commit |

The template substitutes every placeholder, optionally initializes git, and prints
next steps. No manual copy-paste or renaming.

## See it in action

Browse [**`examples/`**](examples/) for real output from generated projects — no need
to run anything:
- [`examples/churn-modelling/`](examples/churn-modelling/) — EDA → leakage check → baseline-vs-model
- [`examples/signups-analysis/`](examples/signups-analysis/) — trends → segments → significance

## What's in the generated project

- **`CLAUDE.md` / `AGENTS.md`** — golden rules, modelling workflow, conventions.
- **`.claude/agents/`** — `data-explorer`, `feature-engineer`, `model-builder`, `report-writer`.
- **`.claude/commands/`** — `/eda`, `/data-quality`, `/new-experiment`, `/report`, `/init-project`.
- **`.claude/settings.json`** — permission allowlist; **denies editing `data/raw/` and reading `.env`**.
- **`.mcp.json`** — MCP servers (filesystem on; postgres/sqlite/fetch examples ready to enable).
- **CI** — `.github/workflows/ci.yml` runs `ruff` + `pytest` on every push (GitHub Actions).
- **`src/<package>/`** — working helpers: config/paths/seeds, data loaders, leakage-safe feature pipeline, baseline-aware evaluation, model persistence with metadata, plotting.
- **Runnable starter** — `notebooks/1.0-example-eda.ipynb` + a seeded synthetic-data generator (`make example-data`), so a fresh project runs load → EDA → baseline-vs-model out of the box (no data to download).
- Cookiecutter-data-science-style layout (`data/`, `models/`, `reports/`, `notebooks/`, `references/`, `tests/`) with `pyproject.toml`, `Makefile`, `.gitignore`, `.env.example`.

## Template layout

```
.
├── cookiecutter.json              # prompts & derived defaults
├── hooks/
│   ├── pre_gen_project.py         # validates package name
│   └── post_gen_project.py        # git init + next-steps message
└── {{ cookiecutter.repo_name }}/  # the project that gets generated
    └── ...
```

## Editing the template

Edit files under `{{ cookiecutter.repo_name }}/`. Keep Jinja placeholders
(`{{ cookiecutter.package_name }}`, etc.) intact. Test a render with:

```bash
cookiecutter /Users/wiwikkarlina/Documents/claude_template --no-input -o /tmp/test-render
```
