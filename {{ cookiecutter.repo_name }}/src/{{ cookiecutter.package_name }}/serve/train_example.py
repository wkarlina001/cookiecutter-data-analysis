"""Train the demo churn model and log + register it to MLflow, ready to serve.

    pip install -e ".[serve]"
    make train-example      # runs this: trains, logs, and registers the model
    make serve              # serves it locally on :8000
    make docker-serve       # builds a Docker image and runs it

MLflow's model server exposes `POST /invocations` and `GET /ping`. Example call
(the request shape is MLflow's standard — records of feature name -> value):

    curl -X POST http://127.0.0.1:8000/invocations \
      -H 'Content-Type: application/json' \
      -d '{"dataframe_records": [
            {"contract_type": "month-to-month", "payment_method": "e-check",
             "region": "north", "has_internet": "yes", "tenure_months": 3,
             "monthly_charges": 95.0, "total_charges": 285.0,
             "num_support_tickets": 4}
          ]}'
    # -> {"predictions": [1]}

Registry note: this needs a database-backed MLflow store (the template defaults to
sqlite:///mlflow.db) — the legacy ./mlruns file store cannot register models.
"""

from __future__ import annotations

from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from {{ cookiecutter.package_name }}.config import SEED
from {{ cookiecutter.package_name }}.data.make_dataset import TARGET, generate
from {{ cookiecutter.package_name }}.features.build import infer_column_types, make_preprocessor
from {{ cookiecutter.package_name }}.models import tracking
from {{ cookiecutter.package_name }}.utils import get_logger

logger = get_logger(__name__)

REGISTERED_MODEL = "{{ cookiecutter.package_name }}-churn"
DROP_COLS = ["customer_id", "signup_date"]


def train_and_register() -> str:
    """Train the demo model and register it in MLflow. Returns the registered name."""
    if not tracking.is_enabled():
        raise SystemExit('MLflow is not installed. Run:  pip install -e ".[serve]"')
    import mlflow.sklearn

    df = generate(seed=SEED)
    X = df.drop(columns=[TARGET, *DROP_COLS])
    y = df[TARGET]
    num, cat = infer_column_types(X)
    pipe = Pipeline(
        [("pre", make_preprocessor(num, cat)), ("clf", LogisticRegression(max_iter=1000))]
    ).fit(X, y)

    with tracking.start_run(run_name="serve-example", experiment=REGISTERED_MODEL):
        kwargs = {
            "serialization_format": "cloudpickle",  # MLflow 3.x skops serializer rejects numpy types
            "registered_model_name": REGISTERED_MODEL,
        }
        try:
            mlflow.sklearn.log_model(pipe, name="model", **kwargs)
        except TypeError:  # older MLflow uses artifact_path
            mlflow.sklearn.log_model(pipe, artifact_path="model", **kwargs)

    logger.info("Registered model '%s'. Serve it with:  make serve", REGISTERED_MODEL)
    return REGISTERED_MODEL


if __name__ == "__main__":
    train_and_register()
