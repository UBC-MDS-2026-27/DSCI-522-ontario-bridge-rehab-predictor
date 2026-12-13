"""Clean the raw Ontario bridge conditions data and split it into training
and test sets.

Keeps bridges only (drops culverts), renames columns to snake case, drops
bridges with no current BCI, creates the target `rehab_soon` (1 if the
current BCI is below 70), engineers the span, age and years-since-rehab
features, and drops columns not used in the analysis. The cleaned data is
then split 70/30, stratified by the target.

Writes bridge_train.csv and bridge_test.csv to the given folder.

Runs the 11 data validation checks: checks 1-4 on the raw data, 5-9 on the
cleaned data and 10-11 on the training data only, after the split. Every failed
check stops the script with an error before any data is written, because a
problem in the data needs a person to look at it before we use the data. The
one exception is a category column where almost every bridge has the same
value, which only prints a warning.

The checks are numbered as in the data validation checklist:
https://ubc-dsci.github.io/reproducible-and-trustworthy-workflows-for-data-science/lectures/data-validation.html#data-validation-checklist
"""

import os
import re
import sys
import warnings
from pathlib import Path

import click
import numpy as np
import pandas as pd
import pandera.pandas as pa
from sklearn.model_selection import train_test_split

# let the script import the functions in src/ (the repository root is one level up)
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.years_since import years_since

RENAME_MAP = {
    "ID (SITE Ndeg)": "site_id",
    "STRUCTURE NAME": "structure_name",
    "FRENCH NAME": "french_name",
    "HIGHWAY NAME": "highway_name",
    "LATITUDE": "latitude",
    "LONGITUDE": "longitude",
    "CATEGORY": "category",
    "SUBCATEGORY 1": "subcategory",
    "TYPE 1": "structure_type",
    "MATERIAL 1": "material",
    "YEAR BUILT": "year_built",
    "LAST MAJOR REHAB": "last_major_rehab",
    "LAST MINOR REHAB": "last_minor_rehab",
    "NUMBER OF SPAN / CELLS": "num_spans_cells",
    "SPAN DETAILS (m)": "span_details_m",
    "DECK / CULVERTS LENGTH (m)": "length_m",
    "WIDTH TOTAL (m)": "width_m",
    "REGION": "region",
    "COUNTY": "county",
    "OPERATION STATUS": "operation_status",
    "OWNER": "owner",
    "LAST INSPECTION DATE": "last_inspection_date",
    "CURRENT BCI": "current_bci",
}

# the year the data describes, used to compute age and years since rehab
DATA_YEAR = 2020

LOW_COUNT_MATERIALS = [
    "Unknown",
    "Engineered Wood (Psl, etc.)",
    "Mass Concrete",
    "Plastic/Geogrid/Geocell",
    "Glue Laminated Wood",
    "Masonry/Block/Rock",
]

# most columns are under 5% missing in the 2020 data (check 4)
MAX_MISSING = 0.10
# these columns are often blank (e.g. bridges never rehabilitated,
# no French name, county not recorded), so they get a higher limit
MAX_MISSING_HIGH = 0.85
HIGH_MISSING_COLUMNS = [
    "FRENCH NAME",
    "LAST MAJOR REHAB",
    "LAST MINOR REHAB",
    "NUMBER OF SPAN / CELLS",
    "COUNTY",
]

DROP_COLUMNS = [
    "category",
    "_id",
    "site_id",
    "structure_name",
    "french_name",
    "highway_name",
    "latitude",
    "longitude",
    *[str(year) for year in range(2000, 2021)],
    "year_built",
    "last_major_rehab",
    "last_minor_rehab",
    "num_spans_cells",
    "span_details_m",
    "last_inspection_date",
]

# Category levels we expect in each category column (check 8).
# structure_type has 40 levels, so it gets lighter checks instead of a list.
CATEGORY_LEVELS = {
    "subcategory": [
        "Arch",
        "Beam/Girder",
        "Frame",
        "Moveable Bridge",
        "Other",
        "Other Bridge",
        "Slab",
        "Temporary Modular",
        "Truss",
    ],
    "material": [
        "Other",
        "Post-Tensioned Cast-In-Place Concrete",
        "Post-Tensioned Precast Concrete",
        "Prestressed Precast Concrete",
        "Reinforced Cast-In-Place Concrete",
        "Reinforced Precast Concrete",
        "Steel",
        "Timber-Concrete Composite",
        "Weathering Steel",
        "Wood",
    ],
    "region": ["Central", "Eastern", "Northeastern", "Northwestern", "West"],
    "operation_status": ["Open to traffic", "Pedestrians only", "Posted for load"],
    "owner": ["Provincial", "Provincial - Joint Owner"],
}

CATEGORY_COLUMNS = list(CATEGORY_LEVELS) + ["structure_type"]

# warn if one level has more than this share of the bridges (check 8)
MAX_LEVEL_SHARE = 0.99

# Plausible range for each numeric column (check 7).
# The upper limits leave room above the largest values in the data, so only
# anomalies fall outside.
VALUE_RANGES = {
    "length_m": (1, 5000),
    "width_m": (1, 200),
    "span_total_m": (1, 5000),
    "span_count": (0, 100),
    "span_max_m": (1, 5000),
    "span_mean_m": (1, 5000),
    "span_std_m": (0, 1000),
    "age": (0, 200),
    "years_since_last_rehab_major": (0, 200),
    "years_since_last_rehab_minor": (0, 200),
}
FEATURES = list(VALUE_RANGES)

# share of bridges needing rehabilitation (about 11% in the data) (check 9)
TARGET_SHARE_RANGE = (0.05, 0.25)

MAX_TARGET_CORRELATION = 0.9
MAX_FEATURE_CORRELATION = 0.95

SIZE_FEATURES = ["length_m", "span_total_m", "span_max_m", "span_mean_m"]
MAX_SIZE_CORRELATION = 0.999


def extract_span_summary(val):
    """Helper function to parse span details into total, count, max, mean, and std span."""

    txt = str(val).strip()
    t_match = re.search(r"Total\s*=\s*([+-]?\d+(?:\.\d+)?)", txt, re.IGNORECASE)
    spans = [
        float(m.group(2))
        for m in re.finditer(r"\(\s*(\d+)\s*\)\s*=\s*([+-]?\d+(?:\.\d+)?)", txt)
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


@click.command()
@click.option(
    "--raw-data",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the raw bridge conditions CSV (e.g. data/raw/bridge_data_raw.csv).",
)
@click.option(
    "--data-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save the training and test data in "
    "(created if it doesn't exist).",
)
@click.option(
    "--seed",
    type=int,
    default=522,
    show_default=True,
    help="Random seed for the train/test split.",
)
def main(raw_data, data_to, seed):
    """Clean the raw bridge data and save it with a stratified 70/30 train/test split."""

    # check 1: correct file format (a comma-separated .csv file with a header)
    if not raw_data.endswith(".csv"):
        raise click.ClickException(f"Expected a .csv file, but got {raw_data}.")
    try:
        # keep blank lines, so that check 3 can find them
        raw_df = pd.read_csv(raw_data, encoding="utf-8-sig", skip_blank_lines=False)
    except (pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeDecodeError) as e:
        raise click.ClickException(f"{raw_data} is not a comma-separated file: {e}")

    # check 2: correct column names
    expected_columns = list(RENAME_MAP.keys())
    missing_columns = [col for col in expected_columns if col not in raw_df.columns]
    if missing_columns:
        raise click.ClickException(f"Missing expected columns: {missing_columns}")

    # check 3: no empty observations (rows where every value is missing)
    # We stop here, because an empty row would also fail most checks below.
    empty = raw_df.index[raw_df.isna().all(axis="columns")]
    if not empty.empty:
        raise click.ClickException(
            "Empty rows found on these lines of the file: "
            + ", ".join(str(i + 2) for i in empty)
        )

    # check 4: missing values not beyond the threshold
    missing_check = pa.Check(
        lambda column: column.isna().mean() <= MAX_MISSING,
        # otherwise pandera drops the missing values before it counts them
        ignore_na=False,
        error=f"More than {MAX_MISSING:.0%} missing values found.",
    )

    # columns in HIGH_MISSING_COLUMNS are often blank, so they get a higher limit
    high_missing_check = pa.Check(
        lambda column: column.isna().mean() <= MAX_MISSING_HIGH,
        ignore_na=False,
        error=f"More than {MAX_MISSING_HIGH:.0%} missing values found.",
    )

    raw_schema = pa.DataFrameSchema(
        {
            col: pa.Column(
                checks=(
                    high_missing_check if col in HIGH_MISSING_COLUMNS else missing_check
                ),
                nullable=True,
            )
            for col in expected_columns
        }
    )
    # lazy=True: run all the checks and report every failure, not only the first
    try:
        raw_schema.validate(raw_df, lazy=True)
    except pa.errors.SchemaErrors as e:
        failures = e.failure_cases[["column", "check"]]
        raise click.ClickException(
            f"The raw data failed validation:\n{failures.to_string(index=False)}"
        )

    # Keep bridges only (drop culverts)
    processed_df = raw_df[raw_df["CATEGORY"] == "Bridge"].rename(columns=RENAME_MAP)

    # Check 6: no duplicate observations
    # We check before the ID is dropped: a few different bridges have exactly
    # the same features, so they would look like duplicates afterwards.
    if processed_df["site_id"].duplicated().any():
        raise click.ClickException("Some bridges appear more than once (same site ID).")
    if processed_df.drop(columns=["_id", "site_id"]).duplicated().any():
        raise click.ClickException(
            "Some bridges appear more than once (same values under another ID)."
        )

    # Drop bridges with no current BCI
    processed_df = processed_df.dropna(subset=["current_bci"])

    # Create target variable
    processed_df["rehab_soon"] = (processed_df["current_bci"] < 70).astype(int)

    # Span features parsed from the span details text
    processed_df[
        ["span_total_m", "span_count", "span_max_m", "span_mean_m", "span_std_m"]
    ] = processed_df["span_details_m"].apply(extract_span_summary)

    # Group rare materials together
    processed_df["material"] = processed_df["material"].replace(
        LOW_COUNT_MATERIALS, "Other"
    )

    # Age and years since the last rehabilitation, counted to the year the
    # data describes. A bridge never rehabilitated counts from the year built.
    processed_df["age"] = years_since(processed_df["year_built"], DATA_YEAR)
    for kind in ["major", "minor"]:
        processed_df[f"years_since_last_rehab_{kind}"] = years_since(
            processed_df[f"last_{kind}_rehab"],
            DATA_YEAR,
            fallback_year=processed_df["year_built"],
        )

    processed_df = processed_df.drop(columns=DROP_COLUMNS)

    # Check 8: no category that is only spelled differently
    for column in CATEGORY_COLUMNS:
        levels = processed_df[column].dropna()
        if (levels != levels.str.strip()).any():
            raise click.ClickException(f"{column} has values with extra spaces.")
        if levels.str.lower().nunique() != levels.nunique():
            raise click.ClickException(
                f"{column} has values that differ only in upper/lower case."
            )

    # Features may have some missing values (the model imputes them)
    # The BCI and the target can't be missing.
    schema = pa.DataFrameSchema(
        {
            # Check 5: correct data types
            # Check 8: correct category levels
            **{
                column: pa.Column(str, pa.Check.isin(levels), nullable=True)
                for column, levels in CATEGORY_LEVELS.items()
            },
            "structure_type": pa.Column(str, nullable=True),
            # county isn't used by the model, so it only gets a type check
            "county": pa.Column(str, nullable=True),
            # Check 7: no outlier or anomalous values
            "current_bci": pa.Column(float, pa.Check.between(0, 100)),
            # Check 9: target has one of two expected values
            "rehab_soon": pa.Column(int, pa.Check.isin([0, 1])),
            **{
                feature: pa.Column(float, pa.Check.between(low, high), nullable=True)
                for feature, (low, high) in VALUE_RANGES.items()
            },
        },
        # Check 5: no columns are missing or extra
        strict=True,
    )

    # lazy=True: run all the checks and report every failure, not only the first
    try:
        schema.validate(processed_df, lazy=True)
    except pa.errors.SchemaErrors as e:
        failures = e.failure_cases[["column", "check", "failure_case", "index"]]
        raise click.ClickException(
            f"The cleaned data failed validation:\n{failures.to_string(index=False)}"
        )

    # Check 8: no single-value columns (stop), or almost single-value (warn)
    for column in CATEGORY_COLUMNS:
        shares = processed_df[column].value_counts(normalize=True)
        if len(shares) < 2:
            raise click.ClickException(f"{column} has only one value.")
        if shares.iloc[0] > MAX_LEVEL_SHARE:
            warnings.warn(
                f"{shares.iloc[0]:.1%} of bridges have {column} = {shares.index[0]!r}, "
                "so it is unlikely to help the model."
            )

    # Check 9: target follows the expected distribution
    low, high = TARGET_SHARE_RANGE
    target_share = processed_df["rehab_soon"].mean()
    if not low <= target_share <= high:
        raise click.ClickException(
            f"{target_share:.1%} of bridges need rehabilitation, "
            f"but we expected between {low:.0%} and {high:.0%}."
        )

    train_df, test_df = train_test_split(
        processed_df,
        train_size=0.70,
        stratify=processed_df["rehab_soon"],
        random_state=seed,
    )

    # TODO: correlation checks on train_df only (checks 10-11)
    constant = [c for c in FEATURES if train_df[c].nunique() == 1]
    if constant:
        raise click.ClickException(
            f"These features have only one value: {', '.join(constant)}"
        )

    # check 10: no anomalous correlations between target and features
    features = pd.concat(
        [train_df[FEATURES], pd.get_dummies(train_df[CATEGORY_COLUMNS], dtype=float)],
        axis="columns",
    )
    target_correlations = features.corrwith(train_df["rehab_soon"]).abs()
    anomalous = target_correlations[target_correlations > MAX_TARGET_CORRELATION]
    if not anomalous.empty:
        raise click.ClickException(
            "Anomalous correlations between the target and these features:\n"
            f"{anomalous.to_string()}"
        )

    # check 11: no anomalous correlations between features
    # Only numeric features: one-hot columns from the same category are related
    # by construction (e.g., the two owner columns are exact opposites).
    correlations = train_df[FEATURES].corr().abs()
    anomalous = []
    for i, first in enumerate(FEATURES):
        for second in FEATURES[i + 1 :]:
            # size features measure nearly the same thing
            if first in SIZE_FEATURES and second in SIZE_FEATURES:
                threshold = MAX_SIZE_CORRELATION
            else:
                threshold = MAX_FEATURE_CORRELATION
            if correlations.loc[first, second] > threshold:
                anomalous.append(
                    f"{first} and {second}: {correlations.loc[first, second]:.4f}"
                )
    if anomalous:
        raise click.ClickException(
            "Anomalous correlations between these features:\n" + "\n".join(anomalous)
        )

    os.makedirs(data_to, exist_ok=True)
    train_df.to_csv(os.path.join(data_to, "bridge_train.csv"), index=False)
    test_df.to_csv(os.path.join(data_to, "bridge_test.csv"), index=False)


if __name__ == "__main__":
    main()
