import pandas as pd
import pytest

from src.build_characteristics_table import build_characteristics_table


def test_build_characteristics_table_normal_case():
    """Verify group means, labels, and rounding on a standard dataset."""
    df = pd.DataFrame(
        {
            "rehab_soon": [0, 0, 1, 1],
            "age": [10, 20, 40, 60],
            "years_since_last_rehab_major": [2, 4, 10, 20],
            "width_m": [8.0, 10.0, 12.0, 14.0],
            "length_m": [20.0, 40.0, 60.0, 80.0],
        }
    )

    result = build_characteristics_table(df)

    assert result.index.name == "Needs rehabilitation soon"
    assert list(result.index) == ["No", "Yes"]
    assert list(result.columns) == [
        "Age (years)",
        "Years since last major rehab",
        "Width (m)",
        "Length (m)",
    ]
    assert result.loc["No", "Age (years)"] == 15.0
    assert result.loc["Yes", "Length (m)"] == 70.0


def test_build_characteristics_table_rounding_and_extra_columns():
    """Verify rounding to 1 decimal place and tolerance of extra columns."""
    df = pd.DataFrame(
        {
            "rehab_soon": [0, 0, 0, 1, 1],
            "age": [10, 10, 11, 50, 51],
            "years_since_last_rehab_major": [1, 2, 2, 10, 11],
            "width_m": [9.0, 9.0, 10.0, 11.0, 11.0],
            "length_m": [15.0, 15.0, 16.0, 30.0, 31.0],
            "bridge_id": [1, 2, 3, 4, 5],
        }
    )

    result = build_characteristics_table(df)

    assert result.loc["No", "Age (years)"] == 10.3
    assert result.loc["Yes", "Length (m)"] == 30.5


def test_build_characteristics_table_single_class_edge_case():
    """Verify edge case where only one rehabilitation status appears."""
    df = pd.DataFrame(
        {
            "rehab_soon": [0, 0],
            "age": [20, 30],
            "years_since_last_rehab_major": [5, 5],
            "width_m": [10.0, 12.0],
            "length_m": [25.0, 35.0],
        }
    )

    result = build_characteristics_table(df)

    assert list(result.index) == ["No", "Yes"]
    assert result.loc["No", "Age (years)"] == 25.0
    assert pd.isna(result.loc["Yes", "Age (years)"])


@pytest.mark.parametrize(
    ("bad_df", "expected_error"),
    [
        ("not_a_dataframe", TypeError),
        (pd.DataFrame(), ValueError),
        (pd.DataFrame({"rehab_soon": [0, 1], "age": [10, 20]}), KeyError),
        (
            pd.DataFrame(
                {
                    "rehab_soon": [0, 2],
                    "age": [10, 20],
                    "years_since_last_rehab_major": [1, 2],
                    "width_m": [8.0, 9.0],
                    "length_m": [15.0, 20.0],
                }
            ),
            ValueError,
        ),
    ],
)
def test_build_characteristics_table_invalid_inputs(bad_df, expected_error):
    """Verify invalid inputs raise an explicit error."""
    with pytest.raises(expected_error):
        build_characteristics_table(bad_df)
