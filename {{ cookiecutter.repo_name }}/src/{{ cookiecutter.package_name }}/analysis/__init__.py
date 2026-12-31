"""Descriptive analytics: trends over time, segments/cohorts, and significance.

The counterpart to `models/` — for understanding and explaining data rather than
predicting. Every insight helper reports uncertainty, not just a point estimate.

    from {{ cookiecutter.package_name }}.analysis import trends, segments, stats
"""

from {{ cookiecutter.package_name }}.analysis import segments, stats, trends

__all__ = ["trends", "segments", "stats"]
