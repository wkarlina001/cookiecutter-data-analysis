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

3. Remind me to change only one meaningful thing per experiment and to record CV spread, not just a point estimate.
