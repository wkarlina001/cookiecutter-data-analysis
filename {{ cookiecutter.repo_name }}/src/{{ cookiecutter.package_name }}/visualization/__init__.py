"""Plotting: consistent styling, figure saving, and reusable EDA / model plots.

    from {{ cookiecutter.package_name }}.visualization import set_style, save_fig
    from {{ cookiecutter.package_name }}.visualization import eda, model
"""

from {{ cookiecutter.package_name }}.visualization import eda
{%- if cookiecutter.project_type != "analysis" %}
from {{ cookiecutter.package_name }}.visualization import model
{%- endif %}
{%- if cookiecutter.project_type != "modelling" %}
from {{ cookiecutter.package_name }}.visualization import trends
{%- endif %}
from {{ cookiecutter.package_name }}.visualization.plots import save_fig, set_style

__all__ = ["save_fig", "set_style", "eda"{% if cookiecutter.project_type != "analysis" %}, "model"{% endif %}{% if cookiecutter.project_type != "modelling" %}, "trends"{% endif %}]
