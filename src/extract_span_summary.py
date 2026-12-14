import re

import numpy as np
import pandas as pd


def extract_span_summary(val):
    """Parse bridge span details into five numerical summary features.

    Parameters
    ----------
    val : str or float
        Bridge span description, numeric span length, or missing value.

    Returns
    -------
    pandas.Series
        Five values in the following order:
        - Total span length: combined length of all bridge spans.
        - Span count: number of individual spans identified.
        - Maximum span length: length of the longest span.
        - Mean span length: average length of individual spans.
        - Population standard deviation: variation in span lengths,
          calculated with ddof=0.

        Missing or unparseable inputs return missing summary values
        and a span count of zero. An explicit total is retained
        when available.

    Examples
    --------
    >>> extract_span_summary("Total = 30 (1) = 10 (2) = 20")
    0    30.0
    1     2.0
    2    20.0
    3    15.0
    4     5.0
    dtype: float64
    """
    if (
        not isinstance(val, (str, int, float, np.integer, np.floating))
        and val is not None
        and val is not pd.NA
    ):
        raise TypeError("Expected a string, numeric span length, or missing value.")

    if pd.isna(val):
        return pd.Series([np.nan, 0.0, np.nan, np.nan, np.nan])

    txt = str(val).strip()

    t_match = re.search(
        r"Total\s*=\s*([+-]?\d+(?:\.\d+)?)",
        txt,
        re.IGNORECASE,
    )

    spans = [
        float(m.group(2))
        for m in re.finditer(
            r"\(\s*(\d+)\s*\)\s*=\s*([+-]?\d+(?:\.\d+)?)",
            txt,
        )
    ]

    if spans:
        arr = np.array(spans, dtype=float)

        total_val = (
            float(t_match.group(1))
            if t_match and float(t_match.group(1)) > 0
            else float(arr.sum())
        )

        return pd.Series(
            [
                total_val,
                float(len(arr)),
                float(arr.max()),
                float(arr.mean()),
                float(arr.std(ddof=0)),
            ]
        )

    try:
        num = float(txt.rstrip("mM "))
        return pd.Series([num, 1.0, num, num, 0.0])

    except ValueError:
        total_val = float(t_match.group(1)) if t_match else np.nan
        return pd.Series([total_val, 0.0, np.nan, np.nan, np.nan])
