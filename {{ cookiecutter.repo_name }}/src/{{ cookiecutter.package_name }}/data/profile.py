"""One-command automated EDA report (requires the `viz` extra: ydata-profiling).

    pip install -e ".[viz]"
    python -m {{ cookiecutter.package_name }}.data.profile example.csv
    # -> reports/example-profile.html

Great for a fast first pass; it does not replace a thought-through EDA.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from {{ cookiecutter.package_name }}.config import REPORTS_DIR
from {{ cookiecutter.package_name }}.data.load import load_raw
from {{ cookiecutter.package_name }}.utils import get_logger

logger = get_logger(__name__)


def profile(df: pd.DataFrame, name: str, minimal: bool = True) -> Path:
    """Write an interactive HTML profiling report to reports/<name>-profile.html."""
    try:
        from ydata_profiling import ProfileReport
    except ImportError as exc:  # pragma: no cover
        raise ImportError(
            "ydata-profiling is not installed. Install the viz extra:\n"
            '    pip install -e ".[viz]"'
        ) from exc

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    out = REPORTS_DIR / f"{name}-profile.html"
    ProfileReport(df, title=f"{name} profile", minimal=minimal).to_file(out)
    logger.info("Wrote profiling report to %s", out)
    return out


def _main() -> None:
    if len(sys.argv) < 2:
        print("usage: python -m {{ cookiecutter.package_name }}.data.profile <file-in-data/raw>")
        raise SystemExit(2)
    filename = sys.argv[1]
    # Convenience: generate the synthetic example on demand.
    if filename == "example.csv":
        from {{ cookiecutter.package_name }}.config import RAW_DIR
        from {{ cookiecutter.package_name }}.data.make_dataset import write_example

        if not (RAW_DIR / "example.csv").exists():
            write_example()
    df = load_raw(filename)
    profile(df, Path(filename).stem)


if __name__ == "__main__":
    _main()
