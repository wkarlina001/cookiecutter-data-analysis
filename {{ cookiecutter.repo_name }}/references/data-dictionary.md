# Data Dictionary

Document every field in your datasets here. Keep it current — it's the shared
source of truth for what columns mean and when they're available.

## <dataset-name>

Source: _where it comes from_ · Grain: _one row = ?_ · Refresh: _cadence_

| Column | Type | Description | Available at prediction time? | Notes / valid range |
|--------|------|-------------|-------------------------------|---------------------|
| id | str | Unique record id | yes | primary key |
| target | — | What we predict | NO (label) | — |
|  |  |  |  |  |

> The **"available at prediction time?"** column is your first line of defense
> against target/future leakage. If it's "no", the feature cannot be used.
