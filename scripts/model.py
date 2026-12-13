"""Fit the bridge health classifier.

Reads the training data, fits a Dummy model, Logistic Regression, and a RBF SVC model,
performs cross-validation.
"""

import os
import pickle

import click
import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import SVC


@click.command()
@click.option(
    "--training-data",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the training data (.csv).",
)
@click.option(
    "--columns-to-drop",
    type=str,
    default="",
    help="Comma-separated names of the features to leave out of the model.",
)
@click.option(
    "--model-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save the fitted model in (created if it doesn't exist).",
)
@click.option(
    "--table-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save the table in (created if it doesn't exist).",
)
def main(training_data, columns_to_drop, model_to, table_to):
    "Load train data, drop columns, fit model and save to file"

    # Load the train data
    train_df = pd.read_csv(training_data)

    # The model only uses the features listed below, so these columns would be
    # left out anyway. Dropping them here makes the choice explicit:
    # - current_bci: the target is calculated from it, so it must never be a
    #   feature; if it were added to the lists by mistake, fitting would fail
    #   instead of leaking the target into the model
    # - county: often missing and has many categories; region is used instead
    if columns_to_drop:
        train_df = train_df.drop(columns=columns_to_drop.split(","))

    # Feature groups
    numeric_features = [
        "age",
        "years_since_last_rehab_major",
        "years_since_last_rehab_minor",
        "length_m",
        "width_m",
        "span_total_m",
        "span_count",
        "span_max_m",
        "span_mean_m",
        "span_std_m",
    ]

    categorical_features = [
        "material",
        "structure_type",
        "subcategory",
        "region",
        "owner",
        "operation_status",
    ]

    # Make numeric and categorical pipelines
    num_pipe = make_pipeline(SimpleImputer(strategy="median"), StandardScaler())

    cat_pipe = make_pipeline(
        SimpleImputer(strategy="most_frequent"),
        OneHotEncoder(handle_unknown="ignore", sparse_output=False),
    )

    bridge_preprocessor = make_column_transformer(
        (num_pipe, numeric_features),
        (cat_pipe, categorical_features),
        verbose_feature_names_out=False,
    )

    models = {
        "Baseline (most frequent)": (
            DummyClassifier(strategy="most_frequent"),
            {},
        ),
        "Logistic Regression": (
            LogisticRegression(max_iter=1000),
            {
                "logisticregression__C": [0.01, 0.1, 1, 10, 100],
                "logisticregression__class_weight": [None, "balanced"],
            },
        ),
        "RBF SVC": (
            SVC(),
            {
                "svc__C": [0.1, 1, 10, 100],
                "svc__gamma": [0.001, 0.01, 0.1, 1],
                "svc__class_weight": [None, "balanced"],
            },
        ),
    }

    grid_searches = {}
    rows = []

    for name, (model, grid) in models.items():
        search = GridSearchCV(
            make_pipeline(bridge_preprocessor, model),
            grid,
            cv=5,
            scoring="f1",
            return_train_score=True,
            n_jobs=-1,
        )
        search.fit(train_df.drop(columns=["rehab_soon"]), train_df["rehab_soon"])
        grid_searches[name] = search

        best = search.best_index_
        rows.append(
            {
                "Model": name,
                "Mean train F1": search.cv_results_["mean_train_score"][best],
                "Mean validation F1": search.cv_results_["mean_test_score"][best],
                "SD validation F1": search.cv_results_["std_test_score"][best],
                "Best settings": search.best_params_,
            }
        )

    results = pd.DataFrame(rows).set_index("Model")
    best_name = results["Mean validation F1"].idxmax()
    best_model = grid_searches[best_name]

    # save the model with the highest mean f1
    os.makedirs(model_to, exist_ok=True)
    with open(os.path.join(model_to, "bridge_classifier.pickle"), "wb") as f:
        pickle.dump(best_model.best_estimator_, f)

    # Save the results of GridSearch to a table
    os.makedirs(table_to, exist_ok=True)

    comparison = results.drop(columns="Best settings").round(2)
    comparison.to_csv(os.path.join(table_to, "grid_results.csv"), index=True)


if __name__ == "__main__":
    main()
