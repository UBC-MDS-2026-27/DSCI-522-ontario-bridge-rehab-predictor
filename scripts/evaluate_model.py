"""Evaluate the bridge health classifier.

Reads the test data and the fitted model, and saves a table of the test scores
and a confusion matrix.
"""

import os
import pickle

import click
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score


@click.command()
@click.option(
    "--test-data",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the test data (.csv).",
)
@click.option(
    "--model-from",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the fitted model (.pickle).",
)
@click.option(
    "--table-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save the tables in (created if it doesn't exist).",
)
def main(test_data, model_from, table_to):
    """Evaluate the fitted model on the test data."""

    test_df = pd.read_csv(test_data)
    with open(model_from, "rb") as f:
        bridge_fit = pickle.load(f)

    # predict on the test data
    # (the model ignores the features it wasn't fitted with)
    true_class = test_df["rehab_soon"]
    predicted_class = bridge_fit.predict(test_df.drop(columns=["rehab_soon"]))

    test_scores = pd.DataFrame(
        {
            "F1": [f1_score(y_pred=predicted_class, y_true=true_class)],
            "Recall": [recall_score(y_pred=predicted_class, y_true=true_class)],
            "Precision": [precision_score(y_pred=predicted_class, y_true=true_class)],
            "Accuracy": [accuracy_score(y_pred=predicted_class, y_true=true_class)],
        },
        index=["Test set"],
    ).round(2)

    os.makedirs(table_to, exist_ok=True)
    test_scores.to_csv(os.path.join(table_to, "test_scores.csv"))

    # Confusion matrix to show results
    confusion = pd.crosstab(true_class, predicted_class)
    confusion.index = ["Actually needs rehab: No", "Actually needs rehab: Yes"]
    confusion.columns = ["Predicted: No", "Predicted: Yes"]

    confusion.to_csv(os.path.join(table_to, "confusion_matrix.csv"))


if __name__ == "__main__":
    main()
