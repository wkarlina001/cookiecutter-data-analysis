---
description: Analyze trends over time in a dataset (growth, seasonality, decomposition)
argument-hint: <dataset> [date column] [value column]
---

Analyze trends in `$ARGUMENTS` (if unclear, ask which dataset, date column, and value column). Use the **trend-analyst** agent and `{{ cookiecutter.package_name }}.analysis.trends`.

Cover:
1. **Series** — aggregate to a sensible frequency (`to_timeseries`), show the raw line plus a rolling average (`visualization.trends.plot_trend`).
2. **Change** — period-over-period and growth (`period_over_period`, `growth_rate`), and overall `cagr`.
3. **Seasonality vs trend** — `decompose` into trend/seasonal/residual; show the seasonal profile. Don't call a seasonal bump a trend.
4. **Breaks** — call out step-changes, outliers, or regime shifts and when they happened.

Save figures to `reports/figures/` and write a short findings note to `reports/`. Report direction, magnitude, and uncertainty — not just "it went up".
