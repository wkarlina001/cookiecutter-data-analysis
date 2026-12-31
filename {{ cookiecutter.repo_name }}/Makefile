.DEFAULT_GOAL := help
VENV := .venv
PY := $(VENV)/bin/python
PIP := $(VENV)/bin/pip
DATA ?= example.csv
MODEL ?= models:/{{ cookiecutter.package_name }}-churn/latest
TRACKING_URI ?= sqlite:///mlflow.db

.PHONY: help setup lint format test check eda profile example-data example-timeseries mlflow-ui train-example serve docker-serve serve-api docker-build docker-run clean freeze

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

train-example:  ## Train + register the demo model in MLflow, ready to serve (needs .[serve])
	$(VENV)/bin/python -m {{ cookiecutter.package_name }}.serve.train_example

serve:  ## Serve the registered model locally on :8000 (MLflow). Override MODEL=... if needed
	MLFLOW_TRACKING_URI="$${MLFLOW_TRACKING_URI:-$(TRACKING_URI)}" PATH="$(abspath $(VENV))/bin:$$PATH" \
		$(VENV)/bin/mlflow models serve -m "$(MODEL)" -p 8000 --host 127.0.0.1 --env-manager local

docker-serve:  ## [MLflow] Build a Docker image serving the model and run it on :8000
	MLFLOW_TRACKING_URI="$${MLFLOW_TRACKING_URI:-$(TRACKING_URI)}" \
		$(VENV)/bin/mlflow models build-docker -m "$(MODEL)" -n {{ cookiecutter.package_name }}-serve --env-manager local
	docker run --rm -p 8000:8080 {{ cookiecutter.package_name }}-serve

serve-api:  ## [FastAPI] Serve the custom API on :8000 (needs .[serve-api]; docs at /docs)
	$(VENV)/bin/uvicorn {{ cookiecutter.package_name }}.serve.app:app --host 127.0.0.1 --port 8000

docker-build:  ## [FastAPI] Build the serving image (run `make train-example` first)
	docker build -t {{ cookiecutter.package_name }}-api .

docker-run:  ## [FastAPI] Run the serving image on :8000
	docker run --rm -p 8000:8000 {{ cookiecutter.package_name }}-api

clean:  ## Remove caches and interim artifacts
	rm -rf .pytest_cache .ruff_cache .mypy_cache htmlcov .coverage
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name .ipynb_checkpoints -exec rm -rf {} +
	@echo "🧹 Cleaned caches. (data/interim and data/processed left untouched.)"

freeze:  ## Snapshot exact installed versions
	$(PIP) freeze > requirements.lock.txt
