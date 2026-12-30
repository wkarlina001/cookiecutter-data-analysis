# AGENTS.md

Cross-tool agent instructions (the open convention used by many AI coding tools).
This project's full guidance lives in **[CLAUDE.md](./CLAUDE.md)** — read it.

## TL;DR for any agent working here

- **Raw data is immutable** (`data/raw/`); never edit it. Everything downstream is derived reproducibly.
- **Never commit data or secrets.** `data/`, `models/*`, and `.env` are gitignored.
- **Notebooks explore, `src/` persists.** Stable logic belongs in the `analysis` package.
- **Baseline before models; validate before leakage.** Report metrics with uncertainty, not point estimates.
- Use `make setup | lint | format | test | eda`. Format with `ruff` before committing.
- Paths and seeds come from `src/{{ cookiecutter.package_name }}/config.py`.

## Specialized subagents (`.claude/agents/`)

| Agent | Use it for |
|-------|-----------|
| `data-explorer` | Profiling, EDA, data-quality audits |
| `feature-engineer` | Leakage-safe feature transforms & pipelines |
| `model-builder` | Baselines, CV strategy, training, tuning, evaluation |
| `report-writer` | Stakeholder-ready written summaries |

## Slash commands (`.claude/commands/`)

`/init-project` · `/eda` · `/data-quality` · `/new-experiment` · `/report`
