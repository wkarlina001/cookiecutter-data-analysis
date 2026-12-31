---
description: Test whether an observed difference or relationship is statistically real
argument-hint: <dataset> <value> vs <group> (or <x> vs <y>)
---

Validate an insight in `$ARGUMENTS` (ask for the value and grouping/variables if unclear). Use the **trend-analyst** agent and `{{ cookiecutter.package_name }}.analysis.stats`.

1. **Pick the question** — a group difference (value across groups) or a relationship (two variables).
2. **Test it** — `compare_groups(df, value, group)` auto-selects t-test / Mann-Whitney / chi-square and reports an effect size; or `correlation_ci(x, y)` for a relationship. For a single estimate use `mean_ci` / `proportion_ci`.
3. **Report honestly**:
   - direction and magnitude (the effect size, with units),
   - uncertainty (confidence interval) and significance (p-value),
   - **practical** vs **statistical** significance — a tiny effect can be significant at scale yet not matter.
4. **Caveats** — confounders, multiple-comparison risk if testing many things, and that correlation ≠ causation.

State the verdict plainly in one sentence, then the evidence. Write it to `reports/`.
