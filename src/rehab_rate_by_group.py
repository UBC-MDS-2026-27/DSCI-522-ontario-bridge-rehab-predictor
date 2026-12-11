import pandas as pd


def rehab_rate_by_group(df, group_column, label=None, target_column="rehab_soon"):
    """Summarize how many bridges need rehabilitation soon in each group.

    For each value of `group_column` (for example, each material), count the 
    bridges and find the proportion that need rehabilitation soon.

    Parameters
    ----------
    df : pandas.DataFrame
        The data: bridge data with a group column and a 0/1 target column.
    group_column : str
        Column to group by, such as "material" or "region".
    label : str, optional
        Name for the table's index, shown in the report (for example, "Material"). 
        Defaults to `group_column`.
    target_column : str, optional
        0/1 column saying whether a bridge needs rehabilitation soon. 
        Default is "rehab_soon".

    Returns
    -------
    pandas.DataFrame
        One row per group, with columns "Number of bridges" and 
        "Proportion needing rehabilitation soon" (rounded to 2 decimals).

    Raises
    ------
    TypeError
        If `df` is not a pandas DataFrame.
    KeyError
        If `group_column` or `target_column` is not in `df`.

    Examples
    --------
    >>> import pandas as pd
    >>> df = pd.DataFrame(
    ...     {"material": ["Steel", "Steel", "Wood"], "rehab_soon": [1, 0, 1]}
    ... )
    >>> rehab_rate_by_group(df, "material", label="Material")
              Number of bridges  Proportion needing rehabilitation soon
    Material
    Steel                     2                                     0.5
    Wood                      1                                     1.0
    """