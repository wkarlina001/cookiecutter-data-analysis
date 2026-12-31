"""Colorblind-safe palette and theme.

Categorical colors use the Okabe-Ito palette (Okabe & Ito, 2008) — the de-facto
standard for colour-vision-deficiency-safe qualitative colours. Assign them in
this fixed order; never cycle a 9th hue (fold extra series into "Other").

Rules of thumb:
- Categorical (identity): CATEGORICAL, in order.
- Sequential (magnitude): SEQUENTIAL_CMAP (single hue, light->dark).
- Diverging (polarity): DIVERGING_CMAP (two hues + neutral midpoint).
"""

from __future__ import annotations

# Okabe-Ito, reordered so the most-separable hues come first.
CATEGORICAL = [
    "#0072B2",  # blue
    "#E69F00",  # orange
    "#009E73",  # bluish green
    "#D55E00",  # vermillion
    "#56B4E9",  # sky blue
    "#CC79A7",  # reddish purple
    "#F0E442",  # yellow
    "#999999",  # grey
]

GREY = "#999999"

SEQUENTIAL_CMAP = "viridis"      # single-hue, perceptually uniform, CVD-safe
DIVERGING_CMAP = "RdBu_r"        # two hues + neutral midpoint

# Theme surfaces + ink (light / dark).
LIGHT = {"surface": "#ffffff", "ink": "#1a1a1a", "muted": "#6b6b6b", "grid": "#e0e0e0"}
DARK = {"surface": "#15181c", "ink": "#e8e8e8", "muted": "#9aa0a6", "grid": "#2c3036"}
