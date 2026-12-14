"""Generate exploratory data analysis tables and figures from training data."""

from pathlib import Path

import altair as alt
import click
import pandas as pd
import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.rehab_rate_by_group import rehab_rate_by_group


@click.command()
@click.option(
    "--training-data",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the processed training dataset.",
)
@click.option(
    "--output-dir-tables",
    type=click.Path(file_okay=False),
    required=True,
    help="Directory to save EDA tables.",
)
@click.option(
    "--output-dir-figures",
    type=click.Path(file_okay=False),
    required=True,
    help="Directory to save EDA figures.",
)
def main(training_data, output_dir_tables, output_dir_figures):
    """Generate and save exploratory data analysis outputs."""
    train_df = pd.read_csv(training_data)
    output_dir_tables = Path(output_dir_tables)
    output_dir_tables.mkdir(parents=True, exist_ok=True)
    output_dir_figures = Path(output_dir_figures)
    output_dir_figures.mkdir(parents=True, exist_ok=True)
    # Table 1: Class balance
    table_1 = train_df["rehab_soon"].value_counts().sort_index().to_frame()
    table_1["Proportion"] = (table_1["count"] / len(train_df)).round(2)

    table_1.index = ["No", "Yes"]
    table_1.index.name = "Needs rehabilitation soon"
    table_1.columns = ["Number of bridges", "Proportions"]

    table_1.to_csv(output_dir_tables / "class_balance.csv")
    # Table 2: Average bridge characteristics
    table_2 = (
        train_df.groupby("rehab_soon")[
            ["age", "years_since_last_rehab_major", "width_m", "length_m"]
        ]
        .mean()
        .round(1)
    )

    table_2.index = ["No", "Yes"]
    table_2.index.name = "Needs rehabilitation soon"
    table_2.columns = [
        "Age (years)",
        "Years since last major rehab",
        "Width (m)",
        "Length (m)",
    ]

    table_2.to_csv(output_dir_tables / "bridge_characteristics.csv")

    # Tables 3-5: Rehabilitation by material, structure type and region
    table_3 = rehab_rate_by_group(train_df, "material", label="Material")
    table_3.to_csv(output_dir_tables / "rehab_by_material.csv")

    # Table 4: Rehabilitation by structure type
    # Types with fewer than
    # MIN_BRIDGES_PER_TYPE bridges are grouped into one "Other" row.
    MIN_BRIDGES_PER_TYPE = 20
    type_counts = train_df["structure_type"].value_counts()
    rare_types = type_counts[type_counts < MIN_BRIDGES_PER_TYPE].index
    other_label = f"Other (fewer than {MIN_BRIDGES_PER_TYPE} bridges each)"
    grouped_df = train_df.assign(
        structure_type=train_df["structure_type"].where(
            ~train_df["structure_type"].isin(rare_types), other_label
        )
    )

    table_4 = rehab_rate_by_group(grouped_df, "structure_type", label="Structure type")
    table_4 = table_4.sort_values("Number of bridges", ascending=False)

    # move the grouped row to the bottom (only if any types were grouped)
    if other_label in table_4.index:
        table_4 = pd.concat(
            [table_4.drop(index=other_label), table_4.loc[[other_label]]]
        )

    table_4.to_csv(output_dir_tables / "rehab_by_structure.csv")

    table_5 = rehab_rate_by_group(train_df, "region", label="Region")
    table_5.to_csv(output_dir_tables / "rehab_by_region.csv")

    # Figure 1: Bridge age by rehabilitation status
    age_plot = (
        alt.Chart(train_df)
        .mark_boxplot()
        .encode(
            x=alt.X(
                "rehab_soon:N",
                title="Rehabilitation Status",
                axis=alt.Axis(
                    labelExpr="datum.value == 0 ? 'No Rehab' : 'Rehab Needed'",
                    labelAngle=0,
                ),
            ),
            y=alt.Y(
                "age:Q",
                title="Bridge Age (years)",
            ),
        )
        .properties(
            title="Ontario Bridge Rehabilitation Needs",
            width=450,
            height=300,
        )
    )

    age_plot.save(str(output_dir_figures / "bridge_age.png"))
    # Figure 2: Rehabilitation rate by material
    top_materials = train_df["material"].value_counts().head(5).index
    material_df = train_df[train_df["material"].isin(top_materials)].copy()

    # Shorten material names
    material_df["material_short"] = material_df["material"].replace(
        {
            "Reinforced Cast-In-Place Concrete": "Reinforced concrete (cast-in-place)",
            "Prestressed Precast Concrete": "Prestressed concrete (precast)",
            "Post-Tensioned Cast-In-Place Concrete": "Post-tensioned concrete (cast-in-place)",
        }
    )

    material_plot = (
        alt.Chart(material_df)
        .mark_bar()
        .encode(
            x=alt.X(
                "mean(rehab_soon):Q",
                title="Bridges Needing Rehabilitation",
                axis=alt.Axis(format=".0%"),
            ),
            y=alt.Y(
                "material_short:N",
                title="Material",
                sort="-x",
            ),
            tooltip=[
                alt.Tooltip("material:N", title="Full Material Name"),
                alt.Tooltip(
                    "mean(rehab_soon):Q",
                    title="Rehabilitation Rate",
                    format=".1%",
                ),
                alt.Tooltip("count():Q", title="Number of Bridges"),
            ],
        )
        .properties(
            title="Ontario Bridge Rehabilitation Needs by Material",
            width=450,
            height=250,
        )
    )

    material_plot.save(str(output_dir_figures / "material_rehab.png"))
    # Figure 3: Bridge length by rehabilitation status
    length_df = train_df[["length_m", "rehab_soon"]].dropna().copy()

    length_df = length_df[(length_df["length_m"] > 0) & (length_df["length_m"] <= 300)]

    length_df["Rehabilitation Status"] = length_df["rehab_soon"].map(
        {
            0: "No Rehab Needed",
            1: "Rehab Needed",
        }
    )

    violin_plot = (
        alt.Chart(length_df)
        .transform_density(
            "length_m",
            as_=["Bridge Length", "Density"],
            groupby=["Rehabilitation Status"],
        )
        .mark_area(orient="horizontal")
        .encode(
            x=alt.X(
                "Density:Q",
                stack="center",
                axis=None,
                title=None,
            ),
            y=alt.Y(
                "Bridge Length:Q",
                title="Bridge Length (m)",
            ),
            column=alt.Column(
                "Rehabilitation Status:N",
                title=None,
            ),
            color=alt.Color(
                "Rehabilitation Status:N",
                legend=None,
            ),
        )
        .properties(
            title="Ontario Bridge Length by Rehabilitation Status",
            width=200,
            height=350,
        )
    )

    violin_plot.save(str(output_dir_figures / "bridge_length.png"))
    # Figure 4: BCI density distribution
    bci_density = (
        alt.Chart(train_df)
        .transform_density(
            "current_bci",
            as_=["BCI", "Density"],
        )
        .mark_area(
            color="#929292",
            opacity=0.6,
            line={"color": "#333333"},
        )
        .encode(
            x=alt.X(
                "BCI:Q",
                title="Bridge Condition Index (BCI)",
                axis=alt.Axis(values=[0, 20, 40, 60, 80, 100]),
                scale=alt.Scale(domain=[0, 100]),
            ),
            y=alt.Y(
                "Density:Q",
                title="Density",
            ),
        )
    )

    # Add rehabilitation threshold at BCI = 70
    threshold = (
        alt.Chart(pd.DataFrame({"BCI": [70]}))
        .mark_rule(
            color="#333333",
            strokeDash=[6, 4],
            strokeWidth=2,
        )
        .encode(x="BCI:Q")
    )

    # Combine density plot and threshold
    bci_plot = (bci_density + threshold).properties(
        title="Ontario Bridge Condition Index Distribution",
        width=550,
        height=300,
    )

    bci_plot.save(str(output_dir_figures / "bci_distribution.png"))
    # Figure 5: Rehabilitation rate by region
    region_plot = (
        alt.Chart(table_5.reset_index())
        .mark_bar()
        .encode(
            x=alt.X(
                "Proportion needing rehabilitation soon:Q",
                title="Bridges Needing Rehabilitation",
                axis=alt.Axis(format=".0%"),
            ),
            y=alt.Y("Region:N", title="Region", sort="-x"),
        )
        .properties(
            title="Ontario Bridge Rehabilitation Needs by Region",
            width=450,
            height=200,
        )
    )

    region_plot.save(str(output_dir_figures / "region_rehab.png"))


if __name__ == "__main__":
    main()
