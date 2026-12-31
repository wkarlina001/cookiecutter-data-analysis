"""Plotting: consistent styling, figure saving, and reusable EDA / model plots.

    from {{ cookiecutter.package_name }}.visualization import set_style, save_fig
    from {{ cookiecutter.package_name }}.visualization import eda, model
"""

from {{ cookiecutter.package_name }}.visualization import eda, model, trends
from {{ cookiecutter.package_name }}.visualization.plots import save_fig, set_style

__all__ = ["save_fig", "set_style", "eda", "model", "trends"]
