import pandas as pd


def years_since(year, reference_year, fallback_year=None):
    """Count the years from an event to a reference year.

    For each bridge, subtract the year of an event (ie., the last
    major rehabilitation) from the reference year (the year the data
    describes). Where the event year is missing, the fallback year is used
    instead (for example, a bridge that has never been rehabilitated counts
    from the year it was built).

    Parameters
    ----------
    year : pandas.Series
        Year of the event for each bridge. Missing values are allowed.
    reference_year : int
        Year to count to, such as the year the data was collected.
    fallback_year : pandas.Series, optional
        Year to use where `year` is missing, with the same index as `year`.
        If not given, missing years give a missing result.

    Returns
    -------
    pandas.Series
        Number of years from the event (or the fallback) to `reference_year`,
        with the same index as `year`. Missing where both `year` and
        `fallback_year` are missing.

    Raises
    ------
    TypeError
        If `year` or `fallback_year` is not a numeric pandas Series, or
        `reference_year` is not a whole number.
    ValueError
        If `fallback_year` does not have the same index as `year`, or any
        year (after filling in the fallback) is later than `reference_year`.

    Examples
    --------
    >>> last_rehab = pd.Series([2010, None, 1995])
    >>> built = pd.Series([1980, 1990, 1960])
    >>> years_since(last_rehab, 2020, fallback_year=built).tolist()
    [10.0, 30.0, 25.0]
    """

    for name, series in [("year", year), ("fallback_year", fallback_year)]:
        if series is None:
            continue
        if not isinstance(series, pd.Series) or not pd.api.types.is_numeric_dtype(
            series
        ):
            raise TypeError(f"`{name}` must be a pandas Series of numbers.")

    if isinstance(reference_year, bool) or not isinstance(reference_year, int):
        raise TypeError(
            f"`reference_year` must be a whole number, such as 2020, "
            f"but got {reference_year!r}."
        )

    if fallback_year is not None:
        if not year.index.equals(fallback_year.index):
            raise ValueError("`year` and `fallback_year` must have the same index.")
        year = year.fillna(fallback_year)

    too_late = year[year > reference_year]
    if not too_late.empty:
        raise ValueError(
            f"{len(too_late)} year(s) are after the reference year "
            f"{reference_year} (latest: {too_late.max():.0f}). Check the data "
            "or the reference year."
        )

    return reference_year - year
