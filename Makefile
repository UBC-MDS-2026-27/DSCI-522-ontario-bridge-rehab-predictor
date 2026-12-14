# Makefile for Ontario Bridge Rehabilitation Prediction project
#
# Run it inside the container from the root of this repository:
#     docker compose run --rm analysis-env make all
# Each rule names the file it makes (the target), the files it needs
# (the input data, the script and the functions in src/ that the script uses),
# and the command that makes it. Make only reruns a command when the target
# is missing, or older than one of the files it needs.
# The commands start with `uv run`, because the container's Dockerfile doesn't
# put the uv environment (/opt/venv) first on the PATH.

# Raw data source (quoted below because the URL contains a `?`)
DATA_URL = https://data.ontario.ca/datastore/dump/703cdf01-ff09-4b86-b017-6e8d87b11fd2?bom=True

# These targets are names of groups of steps, not files
.PHONY : all clean publish

# Run the whole analysis, render the report and publish it to docs/.
# It is the first target, so plain `make` runs it too.
all : publish

# 1. Download the raw Ontario Bridge Conditions data.
data/raw/bridge_data_raw.csv : scripts/download_data.py
	uv run python scripts/download_data.py \
		--url "$(DATA_URL)" \
		--write-to data/raw/bridge_data_raw.csv

# 2. Validate the raw data, and split it into a training set and a test set.
# One command makes both files, so both are targets.
data/processed/bridge_train.csv data/processed/bridge_test.csv &: \
		data/raw/bridge_data_raw.csv scripts/clean_validate_split.py src/years_since.py src/extract_span_summary.py
	uv run python scripts/clean_validate_split.py \
		--raw-data data/raw/bridge_data_raw.csv \
		--data-to data/processed \
		--seed 522
		

# 3. EDA tables and figures, made from the training data only
results/tables/class_balance.csv \
results/tables/bridge_characteristics.csv \
results/tables/rehab_by_material.csv \
results/tables/rehab_by_structure.csv \
results/tables/rehab_by_region.csv \
results/figures/bridge_age.png \
results/figures/material_rehab.png \
results/figures/bridge_length.png \
results/figures/bci_distribution.png &: \
results/figures/region_rehab.png &: \
		data/processed/bridge_train.csv scripts/eda.py src/rehab_rate_by_group.py \
		src/validate_dataframe.py \
		src/build_class_balance_table.py \
		src/build_characteristics_table.py
	uv run python scripts/eda.py \
		--training-data data/processed/bridge_train.csv \
		--output-dir-tables results/tables \
		--output-dir-figures results/figures

# 4. Fit the classifier with a grid search; saves the best model and the grid results
results/models/bridge_classifier.pickle results/tables/grid_results.csv &: \
		data/processed/bridge_train.csv scripts/model.py
	uv run python scripts/model.py \
		--training-data data/processed/bridge_train.csv \
		--columns-to-drop current_bci,county \
		--model-to results/models \
		--table-to results/tables

# 5. Score the fitted model on the test set
results/tables/test_scores.csv results/tables/confusion_matrix.csv &: \
		data/processed/bridge_test.csv \
		results/models/bridge_classifier.pickle \
		scripts/evaluate_model.py
	uv run python scripts/evaluate_model.py \
		--test-data data/processed/bridge_test.csv \
		--model-from results/models/bridge_classifier.pickle \
		--table-to results/tables


# 6. Render the report to HTML and PDF (the formats in _quarto.yml).
# It depends on everything it reads: its source, its references, the Quarto
# settings, the figures and tables, and the data (for the sample sizes).
src/bridge_health_report.html: src/bridge_health_report.qmd \
		results/tables/class_balance.csv \
		results/tables/bridge_characteristics.csv \
		results/tables/rehab_by_material.csv \
		results/tables/rehab_by_structure.csv \
		results/tables/rehab_by_region.csv \
		results/tables/grid_results.csv \
		results/tables/test_scores.csv \
		results/tables/confusion_matrix.csv \
		results/figures/bridge_age.png \
		results/figures/material_rehab.png \
		results/figures/bridge_length.png \
		results/figures/bci_distribution.png \
		results/figures/region_rehab.png \
		src/references.bib \
		data/processed/bridge_train.csv \
		data/processed/bridge_test.csv
	uv run quarto render src/bridge_health_report.qmd

# 7. Publish the report on GitHub Pages, which serves the docs/ folder:
# copy the rendered report to docs/index.html, and the PDF next to it.
# The .nojekyll file tells GitHub Pages to serve the files as they are.
# Commit and push docs/ after this runs.
docs/index.html: src/bridge_health_report.html
	mkdir -p docs
	cp src/bridge_health_report.html docs/index.html
	touch docs/.nojekyll

publish: docs/index.html

# Delete everything the pipeline made, so `make all` starts from scratch.
# It keeps docs/, because GitHub Pages serves the published report from it:
# `make all` replaces the files there.
clean:
	rm -rf data/raw/bridge_data_raw.csv
	rm -rf data/processed
	rm -rf results
	rm -rf src/bridge_health_report.html src/bridge_health_report_files
