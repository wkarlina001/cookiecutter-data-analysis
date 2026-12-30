---
description: Finalize a freshly generated project (fill overview, verify environment)
---

This project was generated from the cookiecutter template — the package is already
named and git may already be initialized. Finalize setup:

1. Fill in the **Project Overview** section of `CLAUDE.md`: goal, audience, success metric, data sources. Set `status` to `scaffolding`. Use `$ARGUMENTS` as the goal if provided.
2. Confirm the environment works: suggest `make setup`, then run `make lint` and `make test` and report results.
3. If git isn't initialized yet, offer to `git init` and make an initial commit (respecting `.gitignore`).
4. Remind the user to place raw data in `data/raw/` (immutable) and then run `/eda`.

Keep edits surgical; don't remove the template's helper modules or docs.
