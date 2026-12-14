import pandas as pd

from src.validate_dataframe import validate_dataframe


def build_characteristics_table(df):
    """Build average bridge characteristics grouped by rehabilitation status.

    Parameters
    ----------
    df : pd.DataFrame
        Input dataset containing `rehab_soon` and bridge measurement columns
        (`age`, `years_since_last_rehab_major`, `width_m`, `length_m`).

    Returns
    -------
    pd.DataFrame
        Summary table of mean bridge characteristics indexed by
        `"Needs rehabilitation soon"` (`"No"`, `"Yes"`), rounded to 1 decimal
        place.

    Raises
    ------
    TypeError
        If `df` is not a pandas DataFrame.
    ValueError
        If `df` is empty or `rehab_soon` contains values outside `{0, 1}` or NaN.
    KeyError
        If one or more required columns are missing from `df`.
    """
    metric_cols = ["age", "years_since_last_rehab_major", "width_m", "length_m"]
    validate_dataframe(df, ["rehab_soon", *metric_cols])

    valid_values = {0, 1}
    observed = set(df["rehab_soon"].dropna().unique())
    if df["rehab_soon"].isna().any() or not observed.issubset(valid_values):
        raise ValueError("`rehab_soon` must contain only 0 and 1 without NaN values.")

    table = df.groupby("rehab_soon")[metric_cols].mean().reindex([0, 1]).round(1)
    table.index = ["No", "Yes"]
    table.index.name = "Needs rehabilitation soon"
    table.columns = [
        "Age (years)",
        "Years since last major rehab",
        "Width (m)",
        "Length (m)",
    ]
    return table
