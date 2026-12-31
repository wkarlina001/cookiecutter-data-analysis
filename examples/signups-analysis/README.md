# Example — Signups (analysis track)

Real output from [`notebook.ipynb`](notebook.ipynb), run on the template's synthetic
daily-signups dataset (2 years × 3 channels × 2 regions). Open the notebook to see
the full tables and the significance output inline.

## What the notebook does

1. **Trend** — aggregate to a daily series, smooth it, quantify growth (**CAGR ≈ 42%/yr**).
2. **Trend vs seasonality** — `decompose()` separates the campaign step-change (trend)
   from the weekly cycle (seasonal) so a weekend dip isn't mistaken for growth.
3. **Segments & drivers** — revenue by channel, and `top_movers` for what drove the
   latest monthly change (contributions sum to 100%).
4. **Is it real?** — `compare_groups` tests the weekend effect: significant (p < 0.001),
   Cohen's d ≈ −0.54.

## Figures

**Trend (with 7-day average + campaign step-change)**

![Trend](figures/signups_trend.png)

**Decomposition — observed / trend / seasonal / residual**

![Decomposition](figures/signups_decomposition.png)

**Revenue by channel (small multiples)**

![Revenue by channel](figures/revenue_by_channel.png)

**What drove the monthly change (contribution)**

![Movers](figures/revenue_movers.png)
