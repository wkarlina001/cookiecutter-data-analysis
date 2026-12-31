"""Data-contract tests. Skipped if the `validate` extra (pandera) isn't installed."""

import pytest

pytest.importorskip("pandera")

from {{ cookiecutter.package_name }}.data.make_dataset import generate  # noqa: E402
from {{ cookiecutter.package_name }}.validation.schema import EXAMPLE_SCHEMA, validate  # noqa: E402


def test_example_data_satisfies_contract():
    df = generate(n=300, seed=1)
    validate(df, EXAMPLE_SCHEMA)  # should not raise


def test_contract_catches_bad_values():
    import pandera as pa

    df = generate(n=100, seed=1)
    df.loc[0, "churned"] = 9  # out of the allowed {0, 1}
    with pytest.raises(pa.errors.SchemaErrors):
        validate(df, EXAMPLE_SCHEMA)
