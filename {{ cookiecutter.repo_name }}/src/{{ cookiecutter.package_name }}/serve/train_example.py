"""Train the demo churn model and make it servable both ways.

`make train-example` runs this. It always saves `models/churn.joblib` (for the
FastAPI app), and — if MLflow is installed — also registers the model in MLflow
(for `mlflow models serve`).

MLflow's server exposes `POST /invocations` + `GET /ping`; the FastAPI app exposes
`POST /predict` + `GET /health`. See the README's "Serving the model" section.

Registry note: MLflow needs a database-backed store (the template defaults to
sqlite:///mlflow.db) — the legacy ./mlruns file store cannot register models.
"""

from __future__ import annotations

from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from {{ cookiecutter.package_name }}.config import SEED
from {{ cookiecutter.package_name }}.data.make_dataset import TARGET, generate
from {{ cookiecutter.package_name }}.features.build import infer_column_types, make_preprocessor
from {{ cookiecutter.package_name }}.models import tracking
from {{ cookiecutter.package_name }}.models.persist import save_model
from {{ cookiecutter.package_name }}.utils import get_logger

logger = get_logger(__name__)

MODEL_NAME = "churn"  # joblib model name (FastAPI serving loads models/churn.joblib)
REGISTERED_MODEL = "{{ cookiecutter.package_name }}-churn"  # MLflow registry name
DROP_COLS = ["customer_id", "signup_date"]


def train() -> Pipeline:
    """Fit the demo pipeline and save it to models/<MODEL_NAME>.joblib."""
    df = generate(seed=SEED)
    X = df.drop(columns=[TARGET, *DROP_COLS])
    y = df[TARGET]
    num, cat = infer_column_types(X)
    pipe = Pipeline(
        [("pre", make_preprocessor(num, cat)), ("clf", LogisticRegression(max_iter=1000))]
    ).fit(X, y)
    save_model(pipe, MODEL_NAME, metadata={"features": num + cat, "target": TARGET})
    return pipe


def register(pipe: Pipeline) -> str:
    """Register a fitted pipeline in MLflow (for `mlflow models serve`)."""
    if not tracking.is_enabled():
        raise SystemExit('MLflow is not installed. Run:  pip install -e ".[serve]"')
    import mlflow.sklearn

    with tracking.start_run(run_name="serve-example", experiment=REGISTERED_MODEL):
        kwargs = {
            "serialization_format": "cloudpickle",  # MLflow 3.x skops serializer rejects numpy types
            "registered_model_name": REGISTERED_MODEL,
        }
        try:
            mlflow.sklearn.log_model(pipe, name="model", **kwargs)
        except TypeError:  # older MLflow uses artifact_path
            mlflow.sklearn.log_model(pipe, artifact_path="model", **kwargs)
    return REGISTERED_MODEL


def train_and_register() -> str:
    """Train, save locally, and register in MLflow. Returns the registered name."""
    return register(train())


def main() -> None:
    pipe = train()
    if tracking.is_enabled():
        register(pipe)
        logger.info(
            "Saved models/%s.joblib (FastAPI) and registered '%s' (MLflow).",
            MODEL_NAME,
            REGISTERED_MODEL,
        )
    else:
        logger.info(
            "Saved models/%s.joblib for FastAPI serving. "
            "(MLflow not installed, so skipped the registry — serve with: make serve-api)",
            MODEL_NAME,
        )


if __name__ == "__main__":
    main()
