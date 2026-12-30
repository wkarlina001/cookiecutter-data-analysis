---
description: Run a focused data-quality audit on a dataset
argument-hint: <dataset path or name under data/>
---

Run a data-quality audit on `$ARGUMENTS` (if empty, ask which dataset). Use the **data-explorer** agent. Produce a checklist with pass/fail and counts:

- **Completeness** — missingness per column; rows that are entirely/mostly null.
- **Uniqueness** — duplicate rows; duplicate keys where a key should be unique.
- **Validity** — out-of-range / impossible values; type mismatches; invalid categories.
- **Consistency** — contradictory fields; inconsistent category spellings/casing; unit mismatches.
- **Timeliness** — date ranges, gaps, future-dated records.
- **Distribution** — unexpected skew, zero-inflation, or sudden shifts vs. prior loads.

For each issue: quantify (count + %), show an example, and recommend a fix. Write the audit to `reports/data-quality-<dataset>.md`. Do not modify `data/raw/`.
