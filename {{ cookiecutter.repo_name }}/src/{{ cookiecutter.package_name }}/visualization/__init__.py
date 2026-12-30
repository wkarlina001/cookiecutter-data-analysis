"""Plotting helpers with consistent styling and figure saving."""

from {{ cookiecutter.package_name }}.visualization.plots import save_fig, set_style

__all__ = ["save_fig", "set_style"]
