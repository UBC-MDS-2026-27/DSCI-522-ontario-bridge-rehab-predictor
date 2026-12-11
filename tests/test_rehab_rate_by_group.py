import pandas as pd
import pytest

from src.rehab_rate_by_group import rehab_rate_by_group


@pytest.fixture
def bridges():
    return pd.DataFrame(
        {
            "material": ["Steel", "Steel", "Wood", "Wood"],
            "rehab_soon": [1, 0, 1, 1],
        }
    )


# Normal cases


# Checks the counts and proportions are correct (Steel 2 bridges at 0.5, Wood at 1.0)
def test_counts_and_proportions(bridges):
    result = rehab_rate_by_group(bridges, "material")
    assert result.loc["Steel", "Number of bridges"] == 2
    assert result.loc["Steel", "Proportion needing rehabilitation soon"] == 0.5
    assert result.loc["Wood", "Proportion needing rehabilitation soon"] == 1.0


# Checks the label and column names come out correct for the report
def test_label_and_column_names(bridges):
    result = rehab_rate_by_group(bridges, "material", label="Material")
    assert result.index.name == "Material"
    assert list(result.columns) == [
        "Number of bridges",
        "Proportion needing rehabilitation soon",
    ]


# Edge cases


# Checks with only one group, the result is still a valid table, and 1/3 gets rounded to 0.33
def test_one_group_only_rounds_to_two_decimals():
    df = pd.DataFrame(
        {"region": ["North", "North", "North"], "rehab_soon": [1, 0, 0]}
    )
    result = rehab_rate_by_group(df, "region")
    assert len(result) == 1
    assert result.loc["North", "Proportion needing rehabilitation soon"] == 0.33


# Errors 


# Checks passing something that isn't a DataFrame stops the function with `TypeError`
def test_not_a_data_frame_raises_error():
    with pytest.raises(TypeError, match="DataFrame"):
        rehab_rate_by_group({"material": ["Steel"]}, "material")
        