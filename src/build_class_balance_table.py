import pandas as pd

from src.validate_dataframe import validate_dataframe


def build_class_balance_table(df):
    """Build counts and proportions for the binary `rehab_soon` target column.

    Parameters
    ----------
    df : pd.DataFrame
        Input dataset containing a `rehab_soon` column with values 0 and 1.

    Returns
    -------
    pd.DataFrame
        Summary table indexed by `"Needs rehabilitation soon"` (`"No"`, `"Yes"`)
        with columns `"Number of bridges"` and `"Proportions"` (rounded to 2
        decimal places).

    Raises
    ------
    TypeError
        If `df` is not a pandas DataFrame.
    KeyError
        If `"rehab_soon"` is missing from `df`.
    ValueError
        If `df` is empty or `rehab_soon` contains values outside `{0, 1}`.
    """
    validate_dataframe(df, ["rehab_soon"])

    valid_values = {0, 1}
    observed_values = set(df["rehab_soon"].dropna().unique())
    if df["rehab_soon"].isna().any() or not observed_values.issubset(valid_values):
        raise ValueError(
            "`rehab_soon` must contain only 0 and 1 without missing values."
        )

    counts = df["rehab_soon"].value_counts().reindex([0, 1], fill_value=0)
    proportions = (counts / len(df)).round(2)

    table = pd.DataFrame(
        {
            "Number of bridges": counts.to_numpy(),
            "Proportions": proportions.to_numpy(),
        },
        index=["No", "Yes"],
    )
    table.index.name = "Needs rehabilitation soon"
    return table
