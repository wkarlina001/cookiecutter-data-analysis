---
description: Draft a stakeholder-ready report from the current findings
argument-hint: [optional focus or audience]
---

Draft a stakeholder report ($ARGUMENTS gives optional focus/audience). Use the **report-writer** agent.

Gather material from `reports/` (EDA, experiments, figures) and the **Project Overview** in `CLAUDE.md`. Structure:

1. **Bottom line** — recommendation/answer in 1-2 sentences.
2. **What we did** — data, approach, validation (brief).
3. **Results** — key metrics vs baseline with uncertainty; reference figures in `reports/figures/`.
4. **Caveats & risks** — assumptions, data-quality issues, leakage checks, where it may not hold.
5. **Recommendation / next steps.**

Write to `reports/report-<topic>.md`. Do not invent numbers — cite the experiment or figure each number comes from. Lead with the decision-relevant conclusion; keep detail below.
