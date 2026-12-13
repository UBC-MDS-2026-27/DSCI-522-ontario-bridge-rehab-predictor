import pandas as pd
import pytest
from pandas.testing import assert_series_equal

from src.years_since import years_since


@pytest.fixture
def bridges_data():
    """Three bridges: one rehabilitated in 2005, one never rehabilitated
    (missing rehab year), and one with no recorded build year either."""
    return pd.DataFrame(
        {
            "year_built": [1975.0, 1990.0, None],
            "last_major_rehab": [2005.0, None, None],
        },
        index=[10, 11, 12],
    )


# Normal cases


def test_age_from_year_built(bridges_data):
    """Age is the reference year minus the year built. The index is kept."""
    result = years_since(bridges_data["year_built"], 2020)
    expected = pd.Series([45.0, 30.0, None], index=[10, 11, 12], name="year_built")
    assert_series_equal(result, expected)


def test_missing_rehab_year_counts_from_year_built(bridges_data):
    """A bridge never rehabilitated counts from the year it was built."""
    result = years_since(
        bridges_data["last_major_rehab"], 2020, fallback_year=bridges_data["year_built"]
    )
    assert result.loc[10] == 15  # 2020 - 2005, its own rehab year
    assert result.loc[11] == 30  # 2020 - 1990, falls back to year built


def test_does_not_change_the_input(bridges_data):
    """The original rehab years are not filled in by the function."""
    before = bridges_data.copy()
    years_since(
        bridges_data["last_major_rehab"], 2020, fallback_year=bridges_data["year_built"]
    )
    pd.testing.assert_frame_equal(bridges_data, before)


# Edge cases


def test_missing_year_and_fallback_stays_missing(bridges_data):
    """Without a rehab year or build year, the result is missing,
    not 0 or 2020."""
    result = years_since(
        bridges_data["last_major_rehab"], 2020, fallback_year=bridges_data["year_built"]
    )
    assert pd.isna(result.loc[12])


def test_event_in_reference_year_gives_zero():
    """A bridge rehabilitated in the reference year itself is 0 years since."""
    result = years_since(pd.Series([2020]), 2020)
    assert result.tolist() == [0]


# Errors


def test_year_after_reference_year_raises_error():
    with pytest.raises(ValueError, match="after the reference year 2020"):
        years_since(pd.Series([1999.0, 2023.0]), 2020)


def test_fallback_with_different_index_raises_error(bridges_data):
    shifted = bridges_data["year_built"].reset_index(drop=True)
    with pytest.raises(ValueError, match="same index"):
        years_since(bridges_data["last_major_rehab"], 2020, fallback_year=shifted)


def test_text_years_raise_error():
    with pytest.raises(TypeError, match="Series of numbers"):
        years_since(pd.Series(["1990", "2005"]), 2020)


def test_reference_year_not_whole_number_raises_error(bridges_data):
    with pytest.raises(TypeError, match="whole number"):
        years_since(bridges_data["year_built"], "2020")
