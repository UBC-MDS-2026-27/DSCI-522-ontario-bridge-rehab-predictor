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
    pass