"""Clean the raw Ontario bridge conditions data and split it into training
and test sets.

Keeps bridges only (drops culverts), renames columns to snake case, drops
bridges with no current BCI, creates the target `rehab_soon` (1 if the
current BCI is below 70), engineers the span, age and years-since-rehab
features, and drops columns not used in the analysis. The cleaned data is
then split 70/30, stratified by the target.

Writes bridge_train.csv and bridge_test.csv to the given folder.

"""

import os
import re

import click
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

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

LOW_COUNT_MATERIALS = [
    "Unknown",
    "Engineered Wood (Psl, etc.)",
    "Mass Concrete",
    "Plastic/Geogrid/Geocell",
    "Glue Laminated Wood",
    "Masonry/Block/Rock",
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

    raw_df = pd.read_csv(raw_data)

    # TODO: validate the raw data here (checks 1-4)

    # Keep bridges only (drop culverts)
    processed_df = raw_df[raw_df["CATEGORY"] == "Bridge"].rename(columns=RENAME_MAP)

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

    processed_df["age"] = 2020 - processed_df["year_built"]
    processed_df["years_since_last_rehab_major"] = 2020 - processed_df[
        "last_major_rehab"
    ].fillna(processed_df["year_built"])
    processed_df["years_since_last_rehab_minor"] = 2020 - processed_df[
        "last_minor_rehab"
    ].fillna(processed_df["year_built"])

    processed_df = processed_df.drop(columns=DROP_COLUMNS)

    # TODO: validate the cleaned data here (checks 5-9)

    train_df, test_df = train_test_split(
        processed_df,
        train_size=0.70,
        stratify=processed_df["rehab_soon"],
        random_state=seed,
    )

    # TODO: correlation checks on train_df only (checks 10-11)

    os.makedirs(data_to, exist_ok=True)
    train_df.to_csv(os.path.join(data_to, "bridge_train.csv"), index=False)
    test_df.to_csv(os.path.join(data_to, "bridge_test.csv"), index=False)


if __name__ == "__main__":
    main()
