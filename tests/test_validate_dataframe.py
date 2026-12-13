import pandas as pd
import pytest

from src.validate_dataframe import validate_dataframe


def test_validate_dataframe_normal_single_and_multiple_columns():
    """Verify valid DataFrames with single and multiple required columns pass."""
    df = pd.DataFrame(
        {
            "age": [25, 40],
            "material": ["Steel", "Concrete"],
            "rehab_soon": [0, 1],
        }
    )

    assert validate_dataframe(df, ["age"]) is None
    assert validate_dataframe(df, ["age", "rehab_soon"]) is None


def test_validate_dataframe_normal_empty_columns_list():
    """Verify an empty list of required columns passes on a non-empty DataFrame."""
    df = pd.DataFrame({"age": [10, 20]})

    assert validate_dataframe(df, []) is None


def test_validate_dataframe_allow_empty_edge_case():
    """Verify an empty DataFrame with matching columns passes when allow_empty=True."""
    empty_df = pd.DataFrame(columns=["age", "rehab_soon"])

    assert validate_dataframe(empty_df, ["age", "rehab_soon"], allow_empty=True) is None


@pytest.mark.parametrize(
    ("bad_df", "required_columns", "allow_empty", "expected_error"),
    [
        ("not_a_dataframe", ["age"], False, TypeError),
        (pd.DataFrame({"age": [10]}), ["missing_col"], False, KeyError),
        (pd.DataFrame(columns=["age"]), ["age"], False, ValueError),
        (pd.DataFrame(columns=["age"]), ["missing_col"], True, KeyError),
    ],
)
def test_validate_dataframe_invalid_inputs(
    bad_df, required_columns, allow_empty, expected_error
):
    """Verify invalid types, missing columns, and empty DataFrames raise expected errors."""
    with pytest.raises(expected_error):
        validate_dataframe(bad_df, required_columns, allow_empty=allow_empty)
