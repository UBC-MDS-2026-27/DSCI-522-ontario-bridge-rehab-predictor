import numpy as np
import pandas as pd
import pytest
from pandas.testing import assert_series_equal

from src.extract_span_summary import extract_span_summary


def test_multiple_spans():
    """Test a bridge with multiple spans."""
    result = extract_span_summary("Total = 30 (1) = 10 (2) = 20")
    expected = pd.Series([30.0, 2.0, 20.0, 15.0, 5.0])
    assert_series_equal(result, expected)


def test_single_span():
    """Test a bridge with a single numeric span."""
    result = extract_span_summary("25m")
    expected = pd.Series([25.0, 1.0, 25.0, 25.0, 0.0])
    assert_series_equal(result, expected)


def test_missing_span():
    """Test missing span information."""
    result = extract_span_summary(np.nan)
    expected = pd.Series([np.nan, 0.0, np.nan, np.nan, np.nan])
    assert_series_equal(result, expected)


def test_invalid_span():
    """Test malformed span information."""
    result = extract_span_summary("invalid text")
    expected = pd.Series([np.nan, 0.0, np.nan, np.nan, np.nan])
    assert_series_equal(result, expected)


def test_unsupported_input_raises_error():
    """Test that unsupported input raises TypeError."""
    with pytest.raises(TypeError):
        extract_span_summary([10, 20])
