"""Serve a trained model as an inference API via MLflow's model server.

Flow: train + register a model, then serve it (locally or in Docker).

    pip install -e ".[serve]"
    make train-example     # trains the demo model and registers it in MLflow
    make serve             # local API on http://127.0.0.1:8000
    make docker-serve      # build a Docker image and run it on :8000

See `serve.train_example` and the README's "Serving the model" section.
"""
