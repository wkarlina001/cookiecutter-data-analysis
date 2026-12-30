# {{ cookiecutter.project_name }}

{{ cookiecutter.description }}

## Quickstart

```bash
make setup            # create venv, install deps, set up pre-commit
cp .env.example .env  # then fill in any credentials
make eda              # launch Jupyter Lab to start exploring
```

## Project Structure

```
.
├── CLAUDE.md             # Guidance for Claude Code (read this)
├── AGENTS.md             # Cross-tool agent instructions
├── Makefile              # Common commands (setup, lint, test, eda)
├── pyproject.toml        # Dependencies & tool config
├── .env.example          # Template for secrets/config (copy to .env)
├── .claude/              # Claude Code config: agents, commands, settings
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

---
_Generated from the [cookiecutter-data-analysis](../) template._
