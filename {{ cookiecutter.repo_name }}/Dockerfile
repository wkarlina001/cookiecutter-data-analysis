# FastAPI inference image for the custom serving app.
#   make train-example      # produces models/churn.joblib (baked in below)
#   make docker-build       # docker build -t {{ cookiecutter.package_name }}-api .
#   make docker-run         # runs it on :8000  (docs at http://localhost:8000/docs)
FROM python:{{ cookiecutter.python_version }}-slim

WORKDIR /app

# Install the package + serving deps first for better layer caching.
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir ".[serve-api]"

# Bake the trained model into the image (run `make train-example` beforehand).
COPY models ./models

EXPOSE 8000
CMD ["uvicorn", "{{ cookiecutter.package_name }}.serve.app:app", "--host", "0.0.0.0", "--port", "8000"]
