---
description: Break a metric down by segment and find what drives a change
argument-hint: <dataset> <metric> by <dimension>
---

Segment analysis on `$ARGUMENTS` (ask for the metric and dimension if unclear). Use the **trend-analyst** agent and `{{ cookiecutter.package_name }}.analysis.segments`.

1. **Breakdown** — `segment_summary(df, by=<dim>, value=<metric>)`: total, share of whole, and index vs the average segment. Highlight over/under-indexing segments.
2. **Drivers of change** — if two periods are available, `top_movers(current, previous)` to show which segments contributed most to the delta (contribution sums to 100%). Visualize with `visualization.trends.plot_contribution`.
3. **Cohorts** — if the data has an id + date, `cohort_retention` for retention over time.
4. **Simpson's paradox check** — verify the overall story holds within segments; flag any reversal.

Quantify each segment's share and contribution. Save figures and a short note to `reports/`.
