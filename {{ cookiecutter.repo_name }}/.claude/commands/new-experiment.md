---
description: Create a tracked experiment entry with config, metrics, and notes
argument-hint: <short-experiment-name>
---

Create a new experiment record for `$ARGUMENTS`.

1. Create `reports/experiments/<NNN>-<name>.md` where `<NNN>` is the next zero-padded sequence number (look at existing files; start at `001`).
2. Pre-fill it with this template and today's date:

```markdown
# Experiment <NNN>: <name>

- **Date:** <today>
- **Author:** <user>
- **MLflow run:** `<NNN>-<name>` in experiment `{{ cookiecutter.package_name }}` (if MLflow is installed)
- **Hypothesis:** What do we expect to improve and why?
- **Change from previous:** The ONE thing that differs from the last run.

## Setup
- Dataset / version:
- Validation strategy:
- Features:
- Model & hyperparameters:
- Seed:

## Results
| Metric | Baseline | This run | Δ |
|--------|----------|----------|---|
|        |          |          |   |

(CV mean ± std, not a single number.)

## Observations
- What happened? Error analysis, where it's weak.

## Decision
- Keep / revert / iterate. Next experiment:
```

3. Wire the run to MLflow so the markdown log and the tracked run share one name
   (`<NNN>-<name>`). Run the experiment's work inside:

   ```python
   from {{ cookiecutter.package_name }}.models import tracking
   with tracking.start_run(run_name="<NNN>-<name>", experiment="{{ cookiecutter.package_name }}"):
       quick_check(X, y, track=True)          # logs CV scores
       # ... train ...
       save_model(model, "<name>", metadata={...}, track=True)
   ```

   This is a no-op without MLflow, so it's safe to include regardless. After running,
   paste the resulting metrics back into the Results table above. Browse runs with `make mlflow-ui`.

4. Remind me to change only one meaningful thing per experiment and to record CV spread, not just a point estimate.
