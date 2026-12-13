import pandas as pd


def validate_dataframe(df, required_columns, *, allow_empty=False) -> None:
    """Validate that an object is a pandas DataFrame with required columns.

    Parameters
    ----------
    df : pd.DataFrame
        Input object to validate as a pandas DataFrame.
    required_columns : Sequence[str]
        Column names that must be present in `df`.
    allow_empty : bool, default False
        Whether an empty DataFrame (`len(df) == 0`) is permitted.

    Returns
    -------
    None
        Returns `None` when all checks pass.

    Raises
    ------
    TypeError
        If `df` is not a pandas DataFrame.
    ValueError
        If `allow_empty` is `False` and `df` has no rows.
    KeyError
        If one or more columns in `required_columns` are missing from `df`.
    """
    if not isinstance(df, pd.DataFrame):
        raise TypeError("`df` must be a pandas DataFrame.")

    if not allow_empty and df.empty:
        raise ValueError("`df` cannot be empty.")

    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise KeyError(f"Missing required columns: {missing}")
