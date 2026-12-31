.DEFAULT_GOAL := help
VENV := .venv
PY := $(VENV)/bin/python
PIP := $(VENV)/bin/pip
DATA ?= example.csv

.PHONY: help setup lint format test check eda profile example-data example-timeseries mlflow-ui clean freeze

help:  ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

setup:  ## Create venv and install deps + pre-commit (add viz with: pip install -e ".[viz]")
	python3 -m venv $(VENV)
	$(PIP) install --upgrade pip
	$(PIP) install -e ".[dev,validate]"
	$(VENV)/bin/pre-commit install || true
	@echo "✅ Environment ready. Activate with: source $(VENV)/bin/activate"
	@echo "   For the automated profiling report: $(PIP) install -e \".[viz]\""

lint:  ## Lint (ruff check). Formatting: `make format` or the pre-commit hook.
	$(VENV)/bin/ruff check src tests

format:  ## Auto-format and fix lint issues
	$(VENV)/bin/ruff check --fix src tests
	$(VENV)/bin/ruff format src tests

test:  ## Run the test suite
	$(VENV)/bin/pytest

check: lint test  ## Fast gate: lint + tests (+ data contracts if pandera installed)

eda:  ## Launch Jupyter Lab
	$(VENV)/bin/jupyter lab

profile:  ## Automated EDA HTML report (needs .[viz]): make profile DATA=example.csv
	$(VENV)/bin/python -m {{ cookiecutter.package_name }}.data.profile $(DATA)

mlflow-ui:  ## Launch the MLflow tracking UI (needs .[track] or include_mlflow=yes)
	@$(VENV)/bin/mlflow ui --backend-store-uri "$${MLFLOW_TRACKING_URI:-sqlite:///mlflow.db}" \
		|| echo "MLflow not installed. Run: $(PIP) install -e \".[track]\""

example-data:  ## Generate the synthetic churn example into data/raw/
	$(VENV)/bin/python -m {{ cookiecutter.package_name }}.data.make_dataset

example-timeseries:  ## Generate the synthetic signups time-series into data/raw/
	$(VENV)/bin/python -m {{ cookiecutter.package_name }}.data.make_dataset timeseries

clean:  ## Remove caches and interim artifacts
	rm -rf .pytest_cache .ruff_cache .mypy_cache htmlcov .coverage
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name .ipynb_checkpoints -exec rm -rf {} +
	@echo "🧹 Cleaned caches. (data/interim and data/processed left untouched.)"

freeze:  ## Snapshot exact installed versions
	$(PIP) freeze > requirements.lock.txt
