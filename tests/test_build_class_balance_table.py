import pandas as pd
import pytest

from src.build_class_balance_table import build_class_balance_table


def test_build_class_balance_table_normal_case():
    """Verify counts and proportions on a standard dataset."""
    df = pd.DataFrame({"rehab_soon": [0, 0, 0, 1]})

    result = build_class_balance_table(df)

    assert result.index.name == "Needs rehabilitation soon"
    assert list(result.index) == ["No", "Yes"]
    assert list(result.columns) == ["Number of bridges", "Proportions"]
    assert result.loc["No", "Number of bridges"] == 3
    assert result.loc["Yes", "Number of bridges"] == 1
    assert result.loc["No", "Proportions"] == 0.75
    assert result.loc["Yes", "Proportions"] == 0.25


def test_build_class_balance_table_rounding_and_columns():
    """Verify proportions round to two decimal places and extra columns are ignored."""
    df = pd.DataFrame(
        {
            "rehab_soon": [0, 1, 1],
            "bridge_id": [101, 102, 103],
        }
    )

    result = build_class_balance_table(df)

    assert result.loc["No", "Proportions"] == 0.33
    assert result.loc["Yes", "Proportions"] == 0.67


def test_build_class_balance_table_single_class_edge_case():
    """Verify edge case where only one target class appears in the data."""
    df = pd.DataFrame({"rehab_soon": [0, 0]})

    result = build_class_balance_table(df)

    assert list(result.index) == ["No", "Yes"]
    assert result.loc["No", "Number of bridges"] == 2
    assert result.loc["No", "Proportions"] == 1.0
    assert result.loc["Yes", "Number of bridges"] == 0
    assert result.loc["Yes", "Proportions"] == 0.0


@pytest.mark.parametrize(
    ("bad_df", "expected_error"),
    [
        ("not_a_dataframe", TypeError),
        (pd.DataFrame({"other_col": [0, 1]}), KeyError),
        (pd.DataFrame({"rehab_soon": []}), ValueError),
        (pd.DataFrame({"rehab_soon": [0, 2]}), ValueError),
    ],
)
def test_build_class_balance_table_invalid_inputs(bad_df, expected_error):
    """Verify invalid inputs raise an explicit error instead of silently misbehaving."""
    with pytest.raises(expected_error):
        build_class_balance_table(bad_df)
