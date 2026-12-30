"""Smoke tests that the package imports and config is sane."""

from {{ cookiecutter.package_name }} import config


def test_paths_under_project_root():
    assert config.RAW_DIR.parent.name == "data"
    assert config.DATA_DIR.parent == config.PROJECT_ROOT


def test_seed_is_int():
    assert isinstance(config.SEED, int)


def test_seed_everything_runs():
    config.seed_everything(123)  # should not raise


def test_ensure_dirs_creates_outputs(tmp_path, monkeypatch):
    # ensure_dirs is idempotent and should not raise on repeat calls
    config.ensure_dirs()
    config.ensure_dirs()
    assert config.FIGURES_DIR.exists()
